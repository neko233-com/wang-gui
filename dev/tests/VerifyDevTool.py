#!/usr/bin/env python3
"""Actual Dev supervisor + Release package consumer acceptance in tiny owned scratch."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
TOOL = Path(__file__).resolve().parents[2] / "scripts" / "gui_dev.py"
spec = importlib.util.spec_from_file_location("gui_tool", TOOL)
gui = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gui)


def invoke(*args, ok=True, timeout=220):
    proc = subprocess.run([sys.executable, str(TOOL), *map(str,args)], capture_output=True,
                          text=True, timeout=timeout, check=False)
    data = json.loads(proc.stdout)
    assert proc.returncode == (0 if ok else 1), (data,proc.stderr)
    assert data["ok"] is ok, data
    return data


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project",required=True,type=Path)
    parser.add_argument("--compiler",required=True,type=Path)
    parser.add_argument("--dev-manifest",default="profiles/Dev/wang.toml")
    parser.add_argument("--dev-lock",default="profiles/Dev/wang.lock")
    parser.add_argument("--release-manifest",default="profiles/Release/wang.toml")
    parser.add_argument("--release-lock",default="wang.lock")
    parser.add_argument("--dev-entry",default="src/EditorDevMain.wang")
    parser.add_argument("--release-entry",default="src/EditorMain.wang")
    args=parser.parse_args()
    project=args.project.resolve(strict=True)
    compiler=args.compiler.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="wang-gui-tool-test-") as temporary:
        root=Path(temporary)
        frozen=root/"wang"
        shutil.copy2(compiler,frozen)
        compiler_sha=gui.file_digest(frozen,512<<20)
        copy=root/"project"
        copy.mkdir()
        gui.snapshot(project,["src"],args.dev_entry,copy)
        for relative in (args.dev_manifest,args.dev_lock,args.release_manifest,args.release_lock):
            target=copy/relative
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(gui.read_bounded(gui.local_file(project,relative),gui.MAX_FILE))
        dev=root/"dev"
        release=root/"release"
        def flags(profile,output):
            manifest,lock,entry=(args.dev_manifest,args.dev_lock,args.dev_entry) if profile=="dev" else (args.release_manifest,args.release_lock,args.release_entry)
            return ["--project",str(copy),"--compiler",str(frozen),"--compiler-sha256",compiler_sha,
                    "--profile",profile,"--manifest",manifest,"--lock",lock,"--entry",entry,
                    "--source","src","--output-root",str(output),"--timeout","90"]
        process=subprocess.Popen([sys.executable,str(TOOL),"dev",*flags("dev",dev),"--instance","wrapper-proof"],
                                 stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
        entry=copy/args.dev_entry
        original=entry.read_bytes()
        try:
            until=time.monotonic()+120
            while not (dev/"control.json").exists():
                assert process.poll() is None, process.communicate()
                assert time.monotonic()<until,"Dev start timeout"
                time.sleep(.1)
            first=invoke("status","--output-root",dev)
            assert first["running"] and first["instance"]=="wrapper-proof"
            run=Path(first["run"])
            token=(run/"token").read_text()
            control=(dev/"control-token").read_text()
            assert len(token)==len(control)==64 and token!=control
            assert os.stat(run).st_mode & 0o077==0 and os.stat(run/"token").st_mode & 0o077==0
            observed=invoke("inspect","--output-root",dev)
            assert observed["generation"]==first["generation"] and observed["controls"]
            capture=invoke("capture","--output-root",dev,"--generation",observed["generation"],
                           "--frame",observed["frame"],"--fingerprint",observed["fingerprint"])
            captured=json.loads(capture["data"])["capture"]
            assert Path(captured).name==captured
            with (run/captured).open("rb") as bmp:
                assert bmp.read(2)==b"BM"
            logs=invoke("logs","--output-root",dev)
            assert token not in logs["diagnostics"] and control not in logs["diagnostics"]
            for packet in (first,observed,capture):
                assert token not in json.dumps(packet) and control not in json.dumps(packet)
            # Failed compiler candidate cannot replace or stop existing app.
            entry.write_bytes(original+b"\nfn BROKEN_\n")
            rejected=invoke("rebuild","--output-root",dev,ok=False)
            assert rejected["code"]=="build-failed" and rejected["previous"]["running"]
            same=invoke("status","--output-root",dev)
            assert same["generation"]==first["generation"] and same["run"]==first["run"]
            assert (dev/"current.json").is_file() and not list(dev.glob(".candidate-*"))
            # Successful complete batch gets a fresh generation+private root.
            entry.write_bytes(original+b"\n// complete agent batch\n")
            fresh=invoke("rebuild","--output-root",dev)
            assert fresh["code"]=="restarted" and fresh["running"] and fresh["generation"]!=first["generation"]
            assert fresh["run"]!=first["run"] and not run.exists()
            assert not (dev/first["generation"]).exists()
            new=Path(fresh["run"])
            assert (new/"token").read_text()!=token
            stale=invoke("capture","--output-root",dev,"--generation",observed["generation"],
                         "--frame",observed["frame"],"--fingerprint",observed["fingerprint"],ok=False)
            assert "stale generation" in stale["message"]
            after=invoke("inspect","--output-root",dev)
            assert after["generation"]==fresh["generation"]
            invoke("stop","--output-root",dev)
            stdout,stderr=process.communicate(timeout=15)
            assert process.returncode==0,(stdout,stderr)
            assert token not in stdout and control not in stdout
            assert not new.exists() and not (dev/"control-token").exists() and not (dev/"build.lock").exists()
            assert not list(dev.glob("run-*")) and not list(dev.glob(".candidate-*"))
            # Direct Release package is independent and never receives a
            # control token, run root, inspector dependency, or Dev argument.
            conflict=invoke("build",*flags("release",dev),ok=False)
            assert conflict["code"]=="refused"
            built=invoke("build",*flags("release",release))
            assert built["profile"]=="release" and not built["inspector"]
            assert not (release/"control.json").exists() and not (release/"control-token").exists()
            exe=Path(built["artifact"])
            help_result=subprocess.run([str(exe),"--help"],cwd=root,capture_output=True,text=True,timeout=5)
            assert help_result.returncode==0 and "--session-root" not in help_result.stdout
            debug_result=subprocess.run([str(exe),"--agent"],cwd=root,capture_output=True,text=True,timeout=5)
            assert debug_result.returncode!=0 and "--session-root" not in debug_result.stdout
            print(json.dumps({"ok":True,"compilerSha256":compiler_sha,"failedBatchRetained":True,
                              "successRestart":True,"staleGenerationRejected":True,"privateCleanup":True,
                              "nativeCapture":True,"releaseInspectorAbsent":True,"releaseDebugRejected":True,
                              "devGeneration":fresh["generation"],"releaseSha256":built["sha256"]}))
        finally:
            entry.write_bytes(original)
            if process.poll() is None:
                try:
                    invoke("stop","--output-root",dev,timeout=15)
                except Exception:
                    process.terminate()
                process.wait(timeout=20)


if __name__=="__main__":
    main()
