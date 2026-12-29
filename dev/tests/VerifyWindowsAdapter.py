#!/usr/bin/env python3
"""Actual native Windows headless executable through the GUI supervisor adapter."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import secrets
import shutil
import sys
import tempfile

sys.dont_write_bytecode=True
TOOL=Path(__file__).resolve().parents[2]/"scripts"/"gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_tool",TOOL)
gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dev-exe",type=Path,required=True)
    parser.add_argument("--dev-sha256",required=True)
    parser.add_argument("--refuse-exe",type=Path,required=True)
    parser.add_argument("--refuse-sha256",required=True)
    args=parser.parse_args()
    assert os.name=="nt" and gui._WINDOWS is not None
    exe=args.dev_exe.resolve(strict=True);refuse=args.refuse_exe.resolve(strict=True)
    assert gui.file_digest(exe)==args.dev_sha256 and gui.file_digest(refuse)==args.refuse_sha256
    parent=Path(tempfile.gettempdir()).resolve(strict=True)
    root=gui.owned_root(str(parent/("wang-gui-adapter-proof-"+secrets.token_hex(12))),"dev")
    active=other=None
    def receipt(path,sha):
        return {"artifact":str(path),"generation":secrets.token_hex(16),"sha256":sha}
    try:
        active=gui.launch(root,receipt(exe,args.dev_sha256),"first")
        status=gui.active_status(active)
        assert status["running"] and active["child"].active_count()>=1
        gui._WINDOWS.verify_private(active["run"],directory=True,protected=True)
        gui._WINDOWS.verify_private(active["run"]/"token",directory=False)
        inspect=gui.app_request(active,"inspect")
        assert inspect["ok"] and inspect["instance"]=="first" and inspect["context"]=="count=0"
        reply=gui.app_request(active,"action",{"frame":inspect["frame"],"fingerprint":inspect["fingerprint"],"id":"probe"})
        assert reply["ok"] and reply["data"]=="count=1"
        failed=False
        try:
            gui.launch(root,receipt(refuse,args.refuse_sha256),"failed")
        except gui.Refused as exc:
            assert "exited before ready" in str(exc)
            failed=True
        assert failed and gui.active_status(active)["running"]
        assert len(list(root.glob("run-*")))==1
        other=gui.launch(root,receipt(exe,args.dev_sha256),"second")
        assert active["token"]!=other["token"] and active["run"]!=other["run"]
        assert gui.app_request(other,"inspect")["context"]=="count=0"
        first_run=active["run"]
        gui.close_child(active);gui.drop_run(active);active=None
        assert not first_run.exists() and gui.active_status(other)["running"]
        second_run=other["run"]
        gui.close_child(other);gui.drop_run(other);other=None
        assert not second_run.exists() and not list(root.glob("run-*"))
        print(json.dumps({"ok":True,"nativeWindowsDevLaunch":True,"ownerDacl":True,
                          "actualInspectorAction":True,"failedLaunchRetained":True,
                          "independentInstance":True,"ownedCleanup":True,
                          "devSha256":args.dev_sha256,"refuseSha256":args.refuse_sha256}))
    finally:
        for child in (active,other):
            if child:
                gui.close_child(child);gui.drop_run(child)
        assert root.parent==parent and root.name.startswith("wang-gui-adapter-proof-") and gui.private_dir(root)==root
        shutil.rmtree(root)


if __name__=="__main__":
    main()
