#!/usr/bin/env python3
"""Native Windows-only DACL and private Job Object proof; tiny local fixtures."""
import argparse
import hashlib
import json
import os
import queue
import threading
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import gui_windows_host as win


def close(child):
    if child:
        try:
            child.close()
        finally:
            if child.stdout:
                child.stdout.close()


def ready_line(child):
    result=queue.Queue(1)
    threading.Thread(target=lambda:result.put(child.stdout.readline()),daemon=True).start()
    return result.get(timeout=5).strip()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe",type=Path)
    parser.add_argument("--native-sha256")
    args=parser.parse_args()
    parent=Path(tempfile.gettempdir()).resolve(strict=True)
    root=parent/("wang-gui-win-proof-"+secrets.token_hex(12))
    win.create_private_directory(root)
    children=[]
    try:
        win.verify_private(root,directory=True,protected=True)
        run=win.create_private_directory(root/"run")
        token=run/"token"
        fd=os.open(token,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"w",encoding="ascii") as stream:
            win.verify_private(token,directory=False)
            stream.write(secrets.token_hex(32))
        win.verify_private(token,directory=False)
        # An inherited (not explicitly protected) directory should not be
        # accepted as a new private session root, regardless of current ACL.
        inherited=run/"inherited"
        inherited.mkdir()
        try:
            win.verify_private(inherited,directory=True,protected=True)
        except OSError:
            pass
        else:
            raise AssertionError("unprotected directory unexpectedly accepted")
        # Never repair an existing root or overwrite its content.
        try:
            win.create_private_directory(run)
        except OSError:
            pass
        else:
            raise AssertionError("existing directory unexpectedly accepted")
        assert token.stat().st_size==64

        def start(code):
            child=win.Child([sys.executable,"-c",code],root)
            children.append(child)
            return child

        simple=start("print('windows-job-output',flush=True)")
        assert simple.wait(timeout=5)==0
        assert simple.stdout.read(128).replace(b"\r\n",b"\n")==b"windows-job-output\n"
        close(simple);children.remove(simple)

        old=start("import time;print('old-ready',flush=True);time.sleep(60)")
        assert ready_line(old)==b"old-ready"
        old_count=old.active_count()
        assert old_count>=1
        failed=start("raise SystemExit(3)")
        assert failed.wait(timeout=5)==3
        close(failed);children.remove(failed)
        assert old.poll() is None and old.active_count()==old_count

        candidate=start("import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);print('candidate-ready',flush=True);time.sleep(60)")
        assert ready_line(candidate)==b"candidate-ready"
        deadline=time.monotonic()+5
        while candidate.active_count()<old_count+1 and time.monotonic()<deadline:
            time.sleep(.02)
        candidate_count=candidate.active_count()
        assert candidate_count>=old_count+1, "child not in exact job"
        assert old.poll() is None and old.active_count()==old_count
        # Closing the old instance cannot terminate independent candidate.
        close(old);children.remove(old)
        assert candidate.poll() is None and candidate.active_count()==candidate_count
        candidate.terminate()
        candidate.wait(timeout=5)
        deadline=time.monotonic()+5
        while candidate.active_count() and time.monotonic()<deadline:
            time.sleep(.02)
        assert candidate.active_count()==0
        close(candidate);children.remove(candidate)
        native=False
        if args.native_exe:
            native_path=args.native_exe.resolve(strict=True)
            if native_path.stat().st_size>128<<20 or hashlib.sha256(native_path.read_bytes()).hexdigest()!=args.native_sha256:
                raise AssertionError("native executable hash mismatch")
            child=win.Child([str(native_path)],root)
            children.append(child)
            assert child.wait(timeout=5)==0
            assert b"wang-windows-host-proof" in child.stdout.read(128)
            close(child);children.remove(child)
            native=True
        print(json.dumps({"ok":True,"ownerDacl":True,"inheritedFileDacl":True,
                          "unprotectedRejected":True,"existingRootRejected":True,
                          "capturedChildOutput":True,"failedCandidateRetainedIndependentChild":True,
                          "independentJobCleanup":True,"descendantsTerminated":True,
                          "nativeWangArtifact":native,"baselineJobProcesses":old_count,"candidateJobProcesses":candidate_count}))
    finally:
        for child in children:
            close(child)
        assert root.parent==parent and root.name.startswith("wang-gui-win-proof-") and win.verify_private(root,directory=True,protected=True)==root
        shutil.rmtree(root)



if __name__=="__main__":
    main()
