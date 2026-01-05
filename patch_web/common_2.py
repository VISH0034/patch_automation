#!/usr/bin/pythonMDMS
"""
Utility to organize patch payload, normalize files, and generate build/driver scripts.
"""
from __future__ import annotations

import argparse
import subprocess
import shutil
from pathlib import Path
from datetime import datetime
import zipfile
from typing import List, Optional


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate build SQL and organize files for a patch (optional process date)"
    )
    parser.add_argument(
        "-d",
        "--process-date",
        metavar="PROCESS_DATE (DD-MON-YY)",
        dest="inProcessDate",
        help="Override the default process date. Provide in format DD-MON-YY (e.g., 03-JUN-25).",
    )
    parser.add_argument(
        "-b",
        "--base",
        required=True,
        help="Base directory Path",
    )
    parser.add_argument(
        "-f",
        "--files",
        nargs="+",
        required=True,
        help="List of file paths to organize.",
    )
    return parser.parse_args()


def create_dir_structure(base: Path, l1: str, l2: List[str]) -> None:
    for subfolder in l2:
        path = base / l1 / subfolder
        path.mkdir(parents=True, exist_ok=True)
        print(f"Created: {path}")


def is_wrapped(file_path: Path) -> bool:
    """Check if a .pkb file is already wrapped by scanning the entire file."""
    try:
        with file_path.open("r", encoding="utf-8", errors="ignore") as f:
            content = f.read().lower()
            return "wrapped" in content
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return False


def move_files_with_wrap_check(base: Path, files: List[str]) -> List[str]:
    new_paths = []

    for file in files:
        src = Path(file).resolve()
        if not src.exists():
            print(f"Skipping (not found): {src}")
            continue

        if src.suffix == ".pkb":
            dest_folder = base / "source" / "packages"
            dest_folder.mkdir(parents=True, exist_ok=True)

            iname = src.name                       # final desired name in destination
            oname = f"{src.stem}_wrapped{src.suffix}"  # temporary wrapped output name
            original_unwrapped = src               # keep reference to original

            if not is_wrapped(src):
                print(f"Wrapping {iname}...")
                subprocess.run(["wrap", f"iname={iname}", f"oname={oname}"], cwd=src.parent, check=False)
                wrapped_path = src.parent / oname

                if wrapped_path.exists():
                    # Move wrapped artifact to destination (rename to iname on the way)
                    final_dest = dest_folder / iname
                    shutil.move(str(wrapped_path), str(final_dest))
                    print(f"Moved (wrapped): {wrapped_path} → {final_dest}")

                    # Delete the original unwrapped file after successful movement
                    if original_unwrapped.exists():
                        try:
                            original_unwrapped.unlink()
                            print(f"Deleted original unwrapped: {original_unwrapped}")
                        except Exception as e:
                            print(f"Warning: failed to delete {original_unwrapped}: {e}")
                else:
                    # Fallback: wrap did not create output; move original as-is
                    final_dest = dest_folder / iname
                    shutil.move(str(original_unwrapped), str(final_dest))
                    print(f"Wrap output missing; moved original: {original_unwrapped} → {final_dest}")
            else:
                # Already wrapped: just move to packages with final name = iname
                final_dest = dest_folder / iname
                shutil.move(str(src), str(final_dest))
                print(f"Moved (already wrapped): {src} → {final_dest}")
        
        elif src.suffix == ".sql":
            s = src.as_posix().lower()
            if ("definitions" in s) or ("driver" in s):
                dest_folder = base
            else:
                dest_folder = base / "source" / "ddl"
                
            dest_folder.mkdir(parents=True, exist_ok=True)
            final_dest = dest_folder / src.name
            shutil.move(str(src), str(final_dest))
            print(f"Moved: {src} → {final_dest}")
            
        elif src.suffix == ".sh":
            dest_folder = base / "source" / "bin"
            dest_folder.mkdir(parents=True, exist_ok=True)
            final_dest = dest_folder / src.name
            shutil.move(str(src), str(final_dest))
            print(f"Moved: {src} → {final_dest}")
            
        elif src.suffix == ".pks":
            dest_folder = base / "source" / "packages"
            dest_folder.mkdir(parents=True, exist_ok=True)
            final_dest=dest_folder / src.name
            shutil.move(str(src), str(final_dest))
            print(f"Moved: {src} → {final_dest}")

        else:
            dest_folder = base / "source" / "data"
            dest_folder.mkdir(parents=True, exist_ok=True)
            final_dest = dest_folder / src.name
            shutil.move(str(src), str(final_dest))
            print(f"Moved: {src} → {final_dest}")

        new_paths.append(str(final_dest))

    return new_paths


def write_paths_to_driver(file_paths: List[str], driver_file: Path) -> None:
    """Write paths into driver.sql using @./source/... normalization.

    This implementation is robust for Windows and POSIX paths. If a path
    contains a 'source' segment (case-insensitive) the tail starting at
    'source' is written as '@./source/...'. Otherwise the path is
    normalized to forward-slashes and written as-is.
    """
    import re

    src_re = re.compile(r"source[\\/].*", flags=re.IGNORECASE)

    with driver_file.open("w", encoding="utf-8") as f:
        # --- Static header ---
        f.write("--" + "-" * 98 + "\n")
        f.write("-- Copyright (C) 2021 Landis+Gyr. All rights reserved.\n")
        f.write("--" + "-" * 98 + "\n\n")
        f.write("-- Create or replace objects (DDL)\n")
        f.write("-- Placing ddl first, so if dml depends on it there won't be issues.\n\n")
        f.write("@./definitions_custom.sql\n")

        printed_packages = False
        printed_ddl = False

        for raw in file_paths:
            m = src_re.search(raw)
            if m:
                rel = m.group(0).replace("\\", "/")  # forward slashes
                low = rel.lower()
                if low.startswith("source/packages"):
                    if not printed_packages:
                        f.write("--" + "-" * 20 + "Packages" + "-" * 20 + "\n")
                        printed_packages = True
                    f.write("@./" + rel + "\n")
                elif low.startswith("source/ddl"):
                    if not printed_ddl:
                        f.write("--" + "-" * 20 + "DDL" + "-" * 20 + "\n")
                        printed_ddl = True
                    f.write("@./" + rel + "\n")
                else:
                    f.write("@./" + rel + "\n")
            else:
                # No 'source' in path: write normalized path using forward slashes
                s_norm = raw.replace("\\", "/")
                f.write(s_norm + "\n")

    print(f"Paths written to {driver_file}")



def _format_process_date(arg_date: Optional[str]) -> str:
    if arg_date:
        dt = datetime.strptime(arg_date, "%d-%b-%y")
    else:
        dt = datetime.now()
    return dt.strftime("%d%m%Y")


def create_build_sql(filename: str, args: argparse.Namespace) -> None:
    """
    Build the SQL*Plus script content and write to `filename`.
    `args.inProcessDate` can be None or DD-MON-YY. The script will embed DDMMYYYY.
    """
    indate = _format_process_date(args.inProcessDate)
    lines = [
        "-" * 110,
        "-- Copyright (C) 2016 Landis+Gyr. All rights reserved.",
        "-" * 110,
        "col today new_value mydate",
        "select to_char(sysdate,'DD-MON-YY_HHMMSS') today from dual;",
        "set escape off",
        "",
        "spool build.log_&mydate",
        "",
        "@$MDM_HOME/patch/definitions.sql",
        "@./definitions_custom.sql",
        "set echo &&MDM_echo",
        "set verify &&MDM_verify",
        "",
        "undefine MDM_schema_upper",
        "undefine ksh_script_name",
        "col MDM_schema_upper noprint new_value MDM_schema_upper",
        "col ksh_script_name noprint new_value ksh_script_name",
        "set termout off",
        "select upper(user) MDM_schema_upper from dual;",
        "set termout on",
        "set serveroutput on",
        "set timing on",
        "",
        "whenever oserror exit failure rollback",
        "whenever sqlerror exit failure rollback",
        "",
        "exec dbms_output.enable(1000000);",
        "",
        "variable wacs_module_mdms varchar2(20);",
        "variable version_mdms varchar2(50);",
        "variable release_type varchar2(30);",
        "",
        "-- Configuration of patch variables",
        f"exec :wacs_module_mdms := 'SVCS_MDMS_{indate}';",
        f"exec :version_mdms := '{indate}';",
        "exec :release_type := 'SUPP_PATCH';",
        "",
        "-- Apply the DB portion of the patch",
        "@./driver.sql",
        "commit;",
        "",
        "-- Run UNIX section of Patch",
        "!chmod 744 $PWD/MDM_Patch.ksh",
        "!$PWD/MDM_Patch.ksh > $PWD/MDM_Patch.log 2>>$PWD/MDM_Patch.log",
        "",
        "!exit",
        "",
        "-- Post-patch section of the patch",
        "execute pkg_wacs_version.recompile_invalid_objects;",
        "commit;",
        "execute pkg_wacs_version.partial_refresh_mat_views;",
        "commit;",
        "exec update_wacs_read_only('WACS_READ_ONLY');",
        "commit;",
        "execute pkg_manage_operator.refresh_operator;",
        "commit;",
        "",
        "set echo off",
        "",
        "merge into wacs_version_history a",
        (
            "using (select 'SVCS_MDMS_" + indate + "' wacs_module, '" + indate + "' version, sysdate updated_on, "
            "'SUPP_PATCH' release_type, 'Y' is_hot_patch from dual) b"
        ),
        " on (",
        "  a.wacs_module = b.wacs_module",
        "  and a.version = b.version",
        "  and a.release_type = b.release_type",
        " )",
        "when not matched then",
        "insert (wacs_module, version, updated_on, release_type, is_hot_patch)",
        "values (b.wacs_module, b.version, sysdate, b.release_type, b.is_hot_patch);",
        "",
        "commit;",
        "",
        "spool off",
        "",
        "!cat $PWD/MDM_Patch.log >> $PWD/build.log_&mydate 2>>$PWD/build.log_&mydate",
        "!exit",
        "",
        "set timing off",
        "show errors",
        "exit",
    ]

    with open(filename, "w", encoding="utf-8") as file:
        for line in lines:
            file.write(line + "\n")


def create_definitions(filename: str) -> None:
    lines = [
        "-" * 110,
        "-- Copyright (C) 2021 Landis+Gyr. All rights reserved.",
        "-" * 110,
        'define MDM_schema_upper="WACSMDMS"',
        'define PLD_MAXVALUE="MISC_MAXVALUE"',
        'define PLD_SML_DATA="DYN_SML_TAB"',
        'define PLD_SML_IDX="DYN_SML_IDX"',
        'define PLD_MED_DATA="DYN_MED_TAB"',
        'define PLD_MED_IDX="DYN_MED_IDX"',
        'define DYN_PLD_DATA="DYN_MED_TAB"',
        'define DYN_PLD_IDX="DYN_MED_IDX"',
        'define PLD_LRG_DATA="DYN_LRG_TAB"',
        'define PLD_LRG_IDX="DYN_LRG_IDX"',
    ]
    with open(filename, "w", encoding="utf-8") as file:
        for line in lines:
            file.write(line + "\n")


def create_MDM_file(filename: str) -> None:
    lines = [
        "#!/bin/ksh",
        "# --------------------------------------------------------------",
        "# File: MDM_Patch.ksh",
        "# Desc: Deploy UNIX files from this patch to the necessary directories while making",
        "#       backup copies of the files first.",
        "# 02-NOV-11 DME  Added sections for l10nFiles, deprecatedL10nFiles, newMDMHomeDirs",
        "# 08-DEC-11 DME  Added sections for lploaderFiles, deprecatedLploaderFiles",
        "# --------------------------------------------------------------",
        "",
        "pgm=`basename $0`",
        "print '*******************************************************'",
        "print Starting $pgm ...",
        "",
        "backupSuffix=pre_patch_01052021",
        "",
        "homeDir=${MDM_HOME}",
        "interfaceDir=${WACS_INTERFACES}",
        "",
        "binFiles=",
        "deprecatedBinFiles=",
        "ctlFiles=",
        "deprecatedCtlFiles=",
        "l10nFiles=",
        "deprecatedL10nFiles=",
        "lploaderFiles=",
        "deprecatedLploaderFiles=",
        "dbaFiles=",
        "deprecatedDbaFiles=",
        "newInterfaceDirs=",
        "newMDMHomeDirs=",
        "",
        "function abortnow {",
        "  echo Aborting now for the following reason:",
        "  echo $*",
        "  exit 1",
        "}",
        "",
        "function bkupDeprecatedBinFiles {",
        "  deprecatedBinFiles=$*",
        "  if [ -f ${homeDir}/bin/${deprecatedBinFiles} ]; then",
        "    print '* ' ${homeDir}/bin/${deprecatedBinFiles} ' is to be deprecated.'",
        "    cp ${homeDir}/bin/${deprecatedBinFiles} ${homeDir}/bin/${deprecatedBinFiles}_${backupSuffix}",
        "    [ $? -ne 0 ] && abortnow Error backing up file ${deprecatedBinFiles}",
        "    print '* ' Backed up deprecated file to ${homeDir}/bin/${deprecatedBinFiles}_${backupSuffix}.",
        "    rm ${homeDir}/bin/${deprecatedBinFiles}",
        "    print '* ' Removed deprecated file ${homeDir}/bin/${deprecatedBinFiles}.",
        "  fi",
        "}",
        "",
        "function bkupDeprecatedCtlFiles {",
        "  deprecatedCtlFiles=$*",
        "  if [ -f ${homeDir}/ldr/ctl/${deprecatedCtlFiles} ]; then",
        "    print '* ' ${homeDir}/ldr/ctl/${deprecatedCtlFiles} ' is to be deprecated.'",
        "    cp ${homeDir}/ldr/ctl/${deprecatedCtlFiles} ${homeDir}/ldr/ctl/${deprecatedCtlFiles}_${backupSuffix}",
        "    [ $? -ne 0 ] && abortnow Error backing up file ${deprecatedCtlFiles}",
        "    print '* ' Backed up deprecated file to ${homeDir}/ldr/ctl/${deprecatedCtlFiles}_${backupSuffix}.",
        "    rm ${homeDir}/ldr/ctl/${deprecatedCtlFiles}",
        "    print '* ' Removed deprecated file ${homeDir}/ldr/ctl/${deprecatedCtlFiles}.",
        "  fi",
        "}",
        "",
        "function bkupDeprecatedL10nFiles {",
        "  deprecatedL10nFiles=$*",
        "  if [ -f ${homeDir}/l10n/common/${deprecatedL10nFiles} ]; then",
        "    print '* ' ${homeDir}/l10n/common/${deprecatedL10nFiles} ' is to be deprecated.'",
        "    cp ${homeDir}/l10n/common/${deprecatedL10nFiles} ${homeDir}/l10n/common/${deprecatedL10nFiles}_${backupSuffix}",
        "    [ $? -ne 0 ] && abortnow Error backing up file ${deprecatedL10nFiles}",
        "    print '* ' Backed up deprecated file to ${homeDir}/l10n/common/${deprecatedL10nFiles}_${backupSuffix}.",
        "    rm ${homeDir}/l10n/common/${deprecatedL10nFiles}",
        "    print '* ' Removed deprecated file ${homeDir}/l10n/common/${deprecatedL10nFiles}.",
        "  fi",
        "}",
        "",
        "function bkupDeprecatedLploaderFiles {",
        "  deprecatedLploaderFiles=$*",
        "  if [ -f ${homeDir}/LPLoader/${deprecatedLploaderFiles} ]; then",
        "    print '* ' ${homeDir}/LPLoader/${deprecatedLploaderFiles} ' is to be deprecated.'",
        "    cp ${homeDir}/LPLoader/${deprecatedLploaderFiles} ${homeDir}/LPLoader/${deprecatedLploaderFiles}_${backupSuffix}",
        "    [ $? -ne 0 ] && abortnow Error backing up file ${deprecatedLploaderFiles}",
        "    print '* ' Backed up deprecated file to ${homeDir}/LPLoader/${deprecatedLploaderFiles}_${backupSuffix}.",
        "    rm ${homeDir}/LPLoader/${deprecatedLploaderFiles}",
        "    print '* ' Removed deprecated file ${homeDir}/LPLoader/${deprecatedLploaderFiles}.",
        "  fi",
        "}",
        "",
        "function bkupDeprecatedDbaFiles {",
        "  deprecatedDbaFiles=$*",
        "  if [ -f ${homeDir}/dba/${deprecatedDbaFiles} ]; then",
        "    print '* ' ${homeDir}/dba/${deprecatedDbaFiles} ' is to be deprecated.'",
        "    cp ${homeDir}/dba/${deprecatedDbaFiles} ${homeDir}/dba/${deprecatedDbaFiles}_${backupSuffix}",
        "    [ $? -ne 0 ] && abortnow Error backing up file ${deprecatedDbaFiles}",
        "    print '* ' Backed up deprecated file to ${homeDir}/dba/${deprecatedDbaFiles}_${backupSuffix}.",
        "    rm ${homeDir}/dba/${deprecatedDbaFiles}",
        "    print '* ' Removed deprecated file ${homeDir}/dba/${deprecatedDbaFiles}.",
        "  fi",
        "}",
        "",
        "function deployBinFiles {",
        "  binFiles=$*",
        "  print '* ' ${homeDir}/bin/${binFiles} ' is to be deployed.'",
        "  if [ -f ${homeDir}/bin/${binFiles} ]; then",
        "    cp ${homeDir}/bin/${binFiles} ${homeDir}/bin/${binFiles}_${backupSuffix}",
        "    [ $? -ne 0 ] && abortnow Error backing up file ${binFiles}",
        "    print '* ' Backed up file to ${homeDir}/bin/${binFiles}_${backupSuffix}.",
        "  fi",
        "  cp source/bin/${binFiles} ${homeDir}/bin",
        "  [ $? -ne 0 ] && abortnow Error copying file ${binFiles}",
        "  print '* ' Deployed source/bin/${binFiles} to ${homeDir}/bin.",
        "}",
        "",
        "function deployCtlFiles {",
        "  ctlFiles=$*",
        "  print '* ' ${homeDir}/ldr/ctl/${ctlFiles} ' is to be deployed.'",
        "  if [ -f ${homeDir}/ldr/ctl/${ctlFiles} ]; then",
        "    cp ${homeDir}/ldr/ctl/${ctlFiles} ${homeDir}/ldr/ctl/${ctlFiles}_${backupSuffix}",
        "    [ $? -ne 0 ] && abortnow Error backing up file ${ctlFiles}",
        "    print '* ' Backed up file to ${homeDir}/ldr/ctl/${ctlFiles}_${backupSuffix}.",
        "  fi",
        "  cp source/ldr/ctl/${ctlFiles} ${homeDir}/ldr/ctl",
        "  [ $? -ne 0 ] && abortnow Error copying file ${ctlFiles}",
        "  print '* ' Deployed source/ldr/ctl/${ctlFiles} to ${homeDir}/ldr/ctl.",
        "}",
        "",
        "function deployL10nFiles {",
        "  l10nFiles=$*",
        "  print '* ' ${homeDir}/l10n/common/${l10nFiles} ' is to be deployed.'",
        "  if [ -f ${homeDir}/l10n/common/${l10nFiles} ]; then",
        "    cp ${homeDir}/l10n/common/${l10nFiles} ${homeDir}/l10n/common/${l10nFiles}_${backupSuffix}",
        "    [ $? -ne 0 ] && abortnow Error backing up file ${l10nFiles}",
        "    print '* ' Backed up file to ${homeDir}/l10n/common/${l10nFiles}_${backupSuffix}.",
        "  fi",
        "  cp source/l10n/common/${l10nFiles} ${homeDir}/l10n/common",
        "  [ $? -ne 0 ] && abortnow Error copying file ${l10nFiles}",
        "  print '* ' Deployed source/l10n/common/${l10nFiles} to ${homeDir}/l10n/common.",
        "}",
        "",
        "function deployLploaderFiles {",
        "  lploaderFiles=$*",
        "  print '* ' ${homeDir}/LPLoader/${lploaderFiles} ' is to be deployed.'",
        "  if [ -f ${homeDir}/LPLoader/${lploaderFiles} ]; then",
        "    cp ${homeDir}/LPLoader/${lploaderFiles} ${homeDir}/LPLoader/${lploaderFiles}_${backupSuffix}",
        "    [ $? -ne 0 ] && abortnow Error backing up file ${lploaderFiles}",
        "    print '* ' Backed up Static LPLoader file to ${homeDir}/LPLoader/${lploaderFiles}_${backupSuffix}.",
        "  fi",
        "  cp source/LPLoader/${lploaderFiles} ${homeDir}/LPLoader",
        "  [ $? -ne 0 ] && abortnow Error copying file ${lploaderFiles}",
        "  print '* ' Deployed Static LPLoader source/LPLoader/${lploaderFiles} to ${homeDir}/LPLoader.",
        "}",
        "",
        "function deployDbaFiles {",
        "  dbaFiles=$*",
        "  print '* ' ${homeDir}/dba/${dbaFiles} ' is to be deployed.'",
        "  if [ -f ${homeDir}/dba/${dbaFiles} ]; then",
        "    cp ${homeDir}/dba/${dbaFiles} ${homeDir}/dba/${dbaFiles}_${backupSuffix}",
        "    [ $? -ne 0 ] && abortnow Error backing up file ${dbaFiles}",
        "    print '* ' Backed up file to ${homeDir}/dba/${dbaFiles}_${backupSuffix}.",
        "  fi",
        "  cp source/dba/${dbaFiles} ${homeDir}/dba",
        "  [ $? -ne 0 ] && abortnow Error copying file ${dbaFiles}",
        "  print '* ' Deployed source/dba/${dbaFiles} to ${homeDir}/dba.",
        "}",
        "",
        "print '* Checking Variables Used in Deployment'",
        "[ -z \"${homeDir}\" ] && abortnow Error - the UNIX variable $${MDM_HOME} is not set.",
        "[ ! -d ${homeDir}/bin ] && abortnow Error - the directory ${MDM_HOME}/bin does not exist.",
        "[ ! -d ${homeDir}/ldr/ctl ] && abortnow Error - the directory ${MDM_HOME}/ldr/ctl does not exist.",
        "[ ! -d ${homeDir}/dba ] && abortnow Error - the directory ${MDM_HOME}/dba does not exist.",
        "",
        "print '* '",
        "print '* Creating $MDM_HOME Directories'",
        "for bDir in `echo ${newMDMHomeDirs}`",
        "do",
        "  mkdir -p ${homeDir}/${bDir}",
        "  print '* ' ${homeDir}/${bDir}",
        "  [ $? -ne 0 ] && abortnow Error Creating Directory ${homeDir}/${bDir}",
        "done",
        "",
        "print '* '",
        "print '* Deploying Unix Files'",
        "",
        "print '* Deprecate Bin Files'",
        "for aFile in `echo ${deprecatedBinFiles}`",
        "do",
        "  bkupDeprecatedBinFiles ${aFile}",
        "done",
        "",
        "print '* '",
        "print '* Deprecate Ctl Files'",
        "for aFile in `echo ${deprecatedCtlFiles}`",
        "do",
        "  bkupDeprecatedCtlFiles ${aFile}",
        "done",
        "",
        "print '* '",
        "print '* Deprecate l10n Files'",
        "for aFile in `echo ${deprecatedL10nFiles}`",
        "do",
        "  bkupDeprecatedL10nFiles ${aFile}",
        "done",
        "",
        "print '* '",
        "print '* Deprecate Static LPLoader Files'",
        "for aFile in `echo ${deprecatedLploaderFiles}`",
        "do",
        "  bkupDeprecatedLploaderFiles ${aFile}",
        "done",
        "",
        "print '* '",
        "print '* Deprecate Dba Files'",
        "for aFile in `echo ${deprecatedDbaFiles}`",
        "do",
        "  bkupDeprecatedDbaFiles ${aFile}",
        "done",
        "",
        "print '* '",
        "print '* Deploy Bin Files'",
        "for aFile in `echo ${binFiles}`",
        "do",
        "  deployBinFiles ${aFile}",
        "done",
        "",
        "print '* '",
        "print '* Deploy Ctl Files'",
        "for aFile in `echo ${ctlFiles}`",
        "do",
        "  deployCtlFiles ${aFile}",
        "done",
        "",
        "print '* '",
        "print '* Deploy l10n Files'",
        "for aFile in `echo ${l10nFiles}`",
        "do",
        "  deployL10nFiles ${aFile}",
        "done",
        "",
        "print '* '",
        "print '* Deploy Static LPLoader Files'",
        "for aFile in `echo ${lploaderFiles}`",
        "do",
        "  deployLploaderFiles ${aFile}",
        "done",
        "",
        "print '* '",
        "print '* Deploy Dba Files'",
        "for aFile in `echo ${dbaFiles}`",
        "do",
        "  deployDbaFiles ${aFile}",
        "done",
        "",
        "print '* '",
        "print '* Chmod ksh files'",
        "chmod 744 ${MDM_HOME}/bin/*.ksh",
        "dos2unix ${MDM_HOME}/bin/*.ksh",
        "",
        "print '* '",
        "print '* Creating Interface Directories'",
        "for aDir in `echo ${newInterfaceDirs}`",
        "do",
        "  mkdir -p ${interfaceDir}/${aDir}/outgoing/history",
        "  print '* ' ${interfaceDir}/${aDir}/outgoing/history created.",
        "  [ $? -ne 0 ] && abortnow Error Creating Directory ${interfaceDir}/${aDir}/outgoing/history",
        "  mkdir -p ${interfaceDir}/${aDir}/incoming/history",
        "  print '* ' ${interfaceDir}/${aDir}/incoming/history created.",
        "  [ $? -ne 0 ] && abortnow Error Creating Directory ${interfaceDir}/${aDir}/incoming/history",
        "  print '* Manually establish the proper security permissions for the new directories created above '",
        "  print '* to conform to your security policies.'",
        "done",
        "",
        "print '* '",
        "print Finished $pgm.",
        "print '*******************************************************'",
        "exit 0",
        "",
    ]
    with open(filename, "w", encoding="utf-8") as file:
        for line in lines:
            file.write(line + "\n")


def create_readme(filename: str) -> None:
    lines = [
        "-" * 110,
        "-- Copyright (C) 2024 Landis+Gyr. All rights reserved.",
        "-" * 110,
        "",
        "Patch Installation Instructions:",
        "--------------------------------",
        " * Copy this hot patch to the database server directory $MDM_HOME/patch, unzip the file,",
        "   remove the zip file, and then change directories to the hot patch directory.",
        " * Verify $MDM_HOME/patch/definitions.sql are accurate for the target MDMS environment the patch is",
        "   being applied to.",
        " * Log into SQLPlus using the following command: sqlplus /@$MDMS_OWNER",
        " * Apply the Hot Patch by running build.sql.",
        " * Check build.log_<DD-MON-YY_HHMMSS> for any ORA- and SP2- errors.",
        " * After the script has been applied in the MDMS schema, check the spool file for errors.",
        "",
        "Troubleshooting Help:",
        "---------------------",
        "When running build.sql, if an 'ORA-20001: ERROR: Partition values in definitions.sql do not match schema build'",
        "is returned, update $MDM_HOME/patch/definitions.sql so that the variable mentioned in the error matches the number",
        "of physical partitions on the table mentioned in the error.",
    ]
    with open(filename, "w", encoding="utf-8") as file:
        for line in lines:
            file.write(line + "\n")


def mov_files_to_base_dir(base: Path, files: List[str]) -> None:
    """
    Move specified files from the current working directory to the base directory,
    then create a ZIP archive of the base directory.
    """
    # Ensure base directory exists
    base.mkdir(parents=True, exist_ok=True)
    current_dir = Path.cwd()
    # Move each file
    for file_name in files:
        src = current_dir / file_name
        if src.exists():
            dest = base / file_name
            shutil.move(str(src), str(dest))
            print(f"Moved: {src} → {dest}")
        else:
            print(f"File not found: {src}")
    # Create ZIP archive of the base directory
    zip_path = base.with_suffix('.zip')
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for item in base.rglob('*'):
            zipf.write(item, item.relative_to(base))
    print(f"Base directory zipped at: {zip_path}")



if __name__ == "__main__":
    args = parse_args()
    base = Path(args.base).resolve()
    create_dir_structure(base, "source", ["bin", "packages", "ddl", "data"])
    create_build_sql("build.sql", args)
    create_definitions("definitions_custom.sql")
    create_readme("README.txt")
    create_MDM_file("MDM_Patch.ksh")
    moved_file_paths = move_files_with_wrap_check(base, args.files)
    driver_file = base / "driver.sql"
    write_paths_to_driver(moved_file_paths, driver_file)
    mov_files_to_base_dir(base, ["definitions_custom.sql", "build.sql", "README.txt", "MDM_Patch.ksh"])
    print("Patch payload organization complete.")