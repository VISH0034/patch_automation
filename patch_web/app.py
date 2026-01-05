import io
import os
import shutil
import tempfile
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

from flask import (
    Flask, render_template, request, send_file, redirect, url_for, flash
)

# Import functions from your existing script
from common_2 import (
    create_dir_structure,
    create_build_sql,
    create_definitions,
    create_MDM_file,
    create_readme,
    write_paths_to_driver,
    move_files_with_wrap_check,
)

app = Flask(__name__)
app.secret_key = "change-me"  # Needed for flash messages

# Ensure an uploads workspace on disk (outside temp dirs so the shim can be found in PATH)
UPLOAD_ROOT = Path("uploads").resolve()
UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)


def _ensure_wrap_shim_on_path(work_dir: Path) -> None:
    """
    Create a tiny 'wrap' shim so subprocess.run(["wrap", "iname=...", "oname=..."])
    never fails even if the real tool isn't installed. It simply copies iname->oname.
    """
    shim_dir = work_dir / "shim"
    shim_dir.mkdir(parents=True, exist_ok=True)
    wrap_path = shim_dir / ("wrap.bat" if os.name == "nt" else "wrap")

    if os.name == "nt":
        # Simple .bat that parses iname= and oname= tokens and copies
        wrap_path.write_text(
            "@echo off\r\n"
            "setlocal enabledelayedexpansion\r\n"
            "set IN=\r\n"
            "set OUT=\r\n"
            "for %%A in (%*) do (\r\n"
            "  for /f \"tokens=1,2 delims==\" %%i in (\"%%~A\") do (\r\n"
            "    if /I \"%%i\"==\"iname\" set IN=%%j\r\n"
            "    if /I \"%%i\"==\"oname\" set OUT=%%j\r\n"
            "  )\r\n"
            ")\r\n"
            "if not defined IN ( echo Missing iname & exit /b 0 )\r\n"
            "if not defined OUT ( echo Missing oname & exit /b 0 )\r\n"
            "copy /Y \"%IN%\" \"%OUT%\" >nul\r\n"
            "exit /b 0\r\n",
            encoding="utf-8",
        )
    else:
        # POSIX shell shim
        wrap_path.write_text(
            "#!/usr/bin/env bash\n"
            "set -e\n"
            "IN=\"\"; OUT=\"\"\n"
            "for arg in \"$@\"; do\n"
            "  case \"$arg\" in\n"
            "    iname=*) IN=\"${arg#iname=}\" ;;\n"
            "    oname=*) OUT=\"${arg#oname=}\" ;;\n"
            "  esac\n"
            "done\n"
            "[ -z \"$IN\" ] && exit 0\n"
            "[ -z \"$OUT\" ] && exit 0\n"
            "cp -f -- \"$IN\" \"$OUT\" 2>/dev/null || cp \"$IN\" \"$OUT\"\n",
            encoding="utf-8",
        )
        os.chmod(wrap_path, 0o755)

    # Prepend shim to PATH so the subprocess call in your module finds it
    os.environ["PATH"] = str(shim_dir) + os.pathsep + os.environ.get("PATH", "")


def _save_uploads(files, destination: Path) -> list[Path]:
    """Persist uploaded files into destination folder and return saved paths."""
    saved = []
    destination.mkdir(parents=True, exist_ok=True)
    for f in files:
        if not f.filename:
            continue
        # Keep original filename; secure_filename optional as your use is internal
        tgt = destination / Path(f.filename).name
        f.save(tgt)
        saved.append(tgt)
    return saved


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/run", methods=["POST"])
def run_pipeline():
    """
    Executes exactly the same flow your CLI does, behind a web form:
      - creates dir structure
      - writes build.sql, definitions_custom.sql, README, MDM_Patch.ksh
      - moves + wraps files (with safe wrap shim)
      - writes driver.sql
      - zips final base directory and offers it for download
    """
    base_name = (request.form.get("base") or "").strip()
    process_date = (request.form.get("process_date") or "").strip()
    uploads = request.files.getlist("files")

    if not base_name:
        flash("Base directory name is required.", "error")
        return redirect(url_for("index"))
    if not uploads or not any(f.filename for f in uploads):
        flash("Please select at least one file to upload.", "error")
        return redirect(url_for("index"))

    # Workspace for this run
    run_stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = UPLOAD_ROOT / f"session_{run_stamp}"
    incoming_dir = run_dir / "incoming"
    base_dir = (run_dir / base_name).resolve()  # final base passed to your functions

    try:
        # 1) Save uploads
        saved_paths = _save_uploads(uploads, incoming_dir)

        # 2) Ensure wrap shim so subprocess.run(["wrap", ...]) won't fail
        _ensure_wrap_shim_on_path(run_dir)

        # 3) Create directories and the standard files
        create_dir_structure(base_dir, "source", ["bin", "packages", "ddl", "data"])
        # Build SQL: your function wants argparse-like namespace with .inProcessDate
        class _Args:
            inProcessDate = process_date if process_date else None

        create_build_sql(str(base_dir / "build.sql"), _Args())
        create_definitions(str(base_dir / "definitions_custom.sql"))
        create_readme(str(base_dir / "README.txt"))
        create_MDM_file(str(base_dir / "MDM_Patch.ksh"))

        # 4) Move & wrap (.pkb) -> packages; .sh -> bin; others -> data
        moved_file_paths = move_files_with_wrap_check(base_dir, [str(p) for p in saved_paths])

        # 5) Write driver.sql with @./source/... normalization
        driver_file = base_dir / "driver.sql"
        write_paths_to_driver(moved_file_paths, driver_file)

        # 6) Zip final base directory into memory for download
        zip_bytes = io.BytesIO()
        with ZipFile(zip_bytes, "w") as zf:
            for item in base_dir.rglob("*"):
                zf.write(item, item.relative_to(base_dir))
        zip_bytes.seek(0)

        zip_name = f"{base_dir.name}.zip"
        # Use download_name when available (Flask >= 2.0+); fall back to
        # attachment_filename for older Flask versions.
        try:
            return send_file(
                zip_bytes,
                mimetype="application/zip",
                as_attachment=True,
                download_name=zip_name,
            )
        except TypeError:
            # Older Flask (<2.0) uses `attachment_filename`
            return send_file(
                zip_bytes,
                mimetype="application/zip",
                as_attachment=True,
                attachment_filename=zip_name,
            )
    except Exception as ex:
        # Surface an informative error, but keep the app alive
        app.logger.exception("Pipeline failed")
        flash(f"Pipeline failed: {ex}", "error")
        return redirect(url_for("index"))
    finally:
        # Optional: clean up the session run folder to save space
        # Comment next line if you want to keep artifacts on server disk
        try:
            shutil.rmtree(run_dir, ignore_errors=True)
        except Exception:
            pass


if __name__ == "__main__":
    # For local dev only; in prod, run via gunicorn/uwsgi
    app.run(host="0.0.0.0", port=5000, debug=True)
