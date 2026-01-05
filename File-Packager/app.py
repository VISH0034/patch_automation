from flask import Flask, request, send_from_directory, redirect, url_for, render_template_string, jsonify
import tempfile
import shutil
import subprocess
import sys
from pathlib import Path
import os
import threading
import uuid
import time
from typing import Dict, Any

app = Flask(__name__)

# Try to locate the script to run. Defaults to the user's Downloads folder common_1.py
DEFAULT_SCRIPT = Path.home() / "Downloads" / "common_1.py"

INDEX_HTML = "index.html"

HOME_TEMPLATE = """
<!doctype html>
<html>
  <head>
    <meta charset="utf-8">
    <title>File-Packager — Web UI</title>
    <style>
      body { font-family: Arial, sans-serif; margin: 40px; }
      form { max-width: 720px; }
      .row { margin-bottom: 12px; }
      label { display:block; margin-bottom:4px; font-weight:600 }
      input[type="text"], input[type="file"] { width:100%; }
      textarea { width:100%; height:300px; }
    </style>
  </head>
  <body>
    <h1>File-Packager — Web UI</h1>
    <form action="/process" method="post" enctype="multipart/form-data">
      <div class="row">
        <label for="process_date">Process Date (optional, DD-MON-YY)</label>
        <input id="process_date" name="process_date" type="text" placeholder="03-JUN-25" />
      </div>
      <div class="row">
        <label for="base">Base directory (optional) — if blank a temporary base will be used</label>
        <input id="base" name="base" type="text" placeholder="(leave empty for temp base)" />
      </div>
      <div class="row">
        <label for="files">Files to include in patch (choose one or more)</label>
        <input id="files" name="files" type="file" multiple />
      </div>
      <div class="row">
        <label for="script_path">Path to script (optional) — defaults to Downloads/common_1.py</label>
        <input id="script_path" name="script_path" type="text" placeholder="C:\\path\\to\\common_1.py" />
      </div>
      <div class="row">
        <button type="submit">Run</button>
      </div>
    </form>
    <hr />
    <p>After running, you'll get a page with stdout/stderr and download links for generated artifacts (if they are under the temporary base).</p>
  </body>
</html>
"""

RESULT_TEMPLATE = """
<!doctype html>
<html>
  <head>
    <meta charset="utf-8">
    <title>File-Packager — Results</title>
    <style>body{font-family:Arial;margin:20px}pre{background:#f7f7f7;padding:12px;border:1px solid #ddd;overflow:auto}</style>
  </head>
  <body>
    <h1>Run Results</h1>
    <h2>Command</h2>
    <pre>{{cmd}}</pre>
    <h2>Stdout</h2>
    <pre>{{stdout}}</pre>
    <h2>Stderr</h2>
    <pre>{{stderr}}</pre>
    {% if downloads %}
    <h2>Downloads</h2>
    <ul>
      {% for name, link in downloads %}
        <li><a href="{{link}}">{{name}}</a></li>
      {% endfor %}
    </ul>
    {% endif %}
    <p><a href="/">Back</a></p>
  </body>
</html>
"""

# Simple in-memory job store. For production use a persistent store.
JOBS: Dict[str, Dict[str, Any]] = {}


def run_job(jobid: str, cmd: list[str], workdir: Path) -> None:
  """Run the command and capture live output into the JOBS store."""
  job = JOBS[jobid]
  job["status"] = "running"
  job["stdout"] = ""
  job["stderr"] = ""
  job["cmd"] = " ".join(cmd)

  try:
    # Use Popen so we can stream output
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, cwd=str(workdir))
    if proc.stdout:
      for line in proc.stdout:
        job["stdout"] += line
    proc.wait()
    job["returncode"] = proc.returncode
    job["status"] = "finished"
  except Exception as e:
    job["stderr"] += str(e)
    job["status"] = "error"

  # collect downloads (zip and driver.sql) if present
  downloads = []
  # search for any .zip or driver.sql inside the workdir
  for p in workdir.rglob('*'):
    if p.suffix == '.zip' or p.name == 'driver.sql':
      downloads.append(p.name)
  job["downloads"] = downloads



@app.route('/')
def index():
  # Serve the interactive index.html file (keeps JS in one place)
  static_dir = Path(__file__).parent
  return send_from_directory(directory=str(static_dir), filename='index.html')


@app.route('/start', methods=['POST'])
def start():
  """Start a packaging job asynchronously. Returns a job id."""
  # Create a temporary working folder for this run
  workdir = Path(tempfile.mkdtemp(prefix='file_pack_'))

  # Save uploaded files
  uploaded = request.files.getlist('files')
  saved_files = []
  for up in uploaded:
    if up and up.filename:
      dest = workdir / up.filename
      up.save(dest)
      saved_files.append(str(dest))

  # Determine base directory to use (inside workdir)
  base_input = request.form.get('base', '').strip()
  if base_input:
    base_dir = Path(base_input)
    if not base_dir.is_absolute():
      base_dir = (workdir / base_dir).resolve()
  else:
    base_dir = (workdir / 'base').resolve()
  base_dir.mkdir(parents=True, exist_ok=True)

  # Determine script path
  script_input = request.form.get('script_path', '').strip()
  if script_input:
    script_path = Path(script_input)
  else:
    script_path = DEFAULT_SCRIPT

  if not script_path.exists():
    return jsonify({"error": f"Script not found at {script_path}."}), 400

  # Build command
  cmd = [sys.executable, str(script_path), '-b', str(base_dir), '-f'] + saved_files
  proc_date = request.form.get('process_date', '').strip()
  if proc_date:
    cmd += ['-d', proc_date]

  # Create job record
  jobid = uuid.uuid4().hex
  JOBS[jobid] = {
    "status": "queued",
    "cmd": "",
    "stdout": "",
    "stderr": "",
    # store base_dir as the job workdir so downloads are served from where outputs are written
    "workdir": str(base_dir),
    "root_workdir": str(workdir),
    "downloads": [],
  }

  # Run in background thread
  thread = threading.Thread(target=run_job, args=(jobid, cmd, base_dir), daemon=True)
  thread.start()

  return jsonify({"jobid": jobid}), 202


@app.route('/status/<jobid>')
def status(jobid: str):
  job = JOBS.get(jobid)
  if not job:
    return jsonify({"error": "job not found"}), 404
  # return current stdout (last 20000 chars) to keep payload reasonable
  stdout = job.get("stdout", "")
  tail = stdout[-20000:]
  return jsonify({
    "status": job.get("status"),
    "cmd": job.get("cmd"),
    "stdout": tail,
    "stderr": job.get("stderr", ""),
    "downloads": job.get("downloads", []),
    "workdir": job.get("workdir"),
  })


@app.route('/download/<jobid>/<path:filename>')
def download(jobid, filename):
  job = JOBS.get(jobid)
  if not job:
    return "Not found", 404
  workdir = Path(job.get("workdir"))
  target = workdir / filename
  if not target.exists():
    return "Not found", 404
  return send_from_directory(directory=str(workdir), filename=filename, as_attachment=True)


if __name__ == '__main__':
    # Run dev server
    app.run(host='127.0.0.1', port=5000, debug=True)
