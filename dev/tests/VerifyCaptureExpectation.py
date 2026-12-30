#!/usr/bin/env python3
"""Host-only exact expectation shape/one request checks; no app or files."""
import argparse,copy,importlib.util,hashlib,json,subprocess,sys
from pathlib import Path
from unittest.mock import patch
TOOL=Path(__file__).resolve().parents[2]/"scripts/gui_dev.py"
assert hashlib.sha256(TOOL.read_bytes()).hexdigest()=="4231813d31899a9d1d515c9b119148fba3bbf820a89de4396f14bb41540b44ca"
spec=importlib.util.spec_from_file_location("gui_expect_test",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
FP="a"*64;GEN="b"*32;DIGEST="c"*64
fields=dict(frame=1,fingerprint=FP,generation=GEN,verified=True)
receipt=dict(schema="wang-gui-capture/v1",name="Capture1.bmp",width=4,height=3,byteLength=102,frame=1,fingerprint=FP,sha256=DIGEST)
good=dict(ok=True,code="captured",data="",instance="synthetic",frame=1,fingerprint=FP,generation=GEN,run="owned-run",captureVerified=True,captureReceipt=receipt,schema=gui.SCHEMA)
def main():
    v=gui.compare_capture_expectation(DIGEST,fields,"synthetic",good);assert v=={**good,"captureExpectation":"matched"}
    v=gui.compare_capture_expectation("d"*64,fields,"synthetic",good);assert v=={**good,"ok":False,"code":"capture-sha256-mismatch","captureExpectation":"mismatch"} and v["captureVerified"] and v["captureReceipt"]==receipt and good["ok"]
    refusal=dict(ok=False,code="stale-frame");assert gui.compare_capture_expectation(DIGEST,fields,"synthetic",refusal)==refusal
    for edit in (
        lambda q:q.update(captureVerified=False),lambda q:q.pop("captureReceipt"),lambda q:q.update(generation="d"*32),lambda q:q.update(frame=True),lambda q:q.update(instance="wrong"),lambda q:q.update(fingerprint="d"*64),lambda q:q["captureReceipt"].update(sha256="x"*64),lambda q:q["captureReceipt"].update(frame=2),lambda q:q["captureReceipt"].update(byteLength=101),lambda q:q["captureReceipt"].update(width=True),lambda q:q["captureReceipt"].update(name="NUL.bmp"),lambda q:q["captureReceipt"].update(name="../bad.bmp"),lambda q:q["captureReceipt"].update(extra="private"),
    ):
        q=copy.deepcopy(good);edit(q);assert gui.compare_capture_expectation(DIGEST,fields,"synthetic",q)==dict(ok=False,code="capture-expectation-unverified",captureExpectation="unverified",captureMayHaveOccurred=True)
    def args(expected,verified=True):
        return argparse.Namespace(command="capture",expect_sha256=expected,verified=verified,output_root="not-opened",frame=1,fingerprint=FP,generation=GEN)
    for expected,verified in ((DIGEST,False),("C"*64,True),("c"*63,True),("c"*65,True),("g"*64,True)):
        with patch.object(gui,"private_dir",side_effect=AssertionError("preflight touched root")),patch.object(gui,"rpc",side_effect=AssertionError("preflight dispatched")):
            try:gui.command(args(expected,verified));raise AssertionError("invalid expectation admitted")
            except gui.Refused as e:assert "requires --verified" in str(e)
    with patch.object(gui,"private_dir",return_value=Path("owned")),patch.object(gui,"json_read",return_value=dict(schema=gui.SCHEMA,address="local",instance="synthetic")),patch.object(gui,"read_secret",return_value="token"),patch.object(gui,"rpc",return_value=good) as rpc:
        result=gui.command(args(DIGEST));assert result["captureExpectation"]=="matched" and rpc.call_count==1
        assert rpc.call_args.args[1]==dict(token="token",op="capture",**fields)
        rpc.reset_mock();result=gui.command(args("d"*64));assert result["code"]=="capture-sha256-mismatch" and rpc.call_count==1
        rpc.reset_mock();result=gui.command(args(None));assert result==good and rpc.call_count==1
    print("capture-expectation-host-cli-ok exact match/mismatch preflight one dispatch no reread")
if __name__=="__main__":main()
