#!/usr/bin/env python3
"""Tiny exact capture-region assertion controls, no file or live app input."""
import copy,importlib.util,io,json,os,subprocess,sys,tempfile
from pathlib import Path
from unittest.mock import patch
D=Path(__file__).resolve().parent;TOOL=D.parents[1]/"scripts/gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_region_test",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
spec=importlib.util.spec_from_file_location("diff_fixture",D/"VerifyCaptureDiff.py");fix=importlib.util.module_from_spec(spec);spec.loader.exec_module(fix)
def rect(name,x0,y0,x1,y1,expect):
    return dict(region=name,x0=x0,y0=y0,x1=x1,y1=y1,expect=expect)
def main():
    pixels=[(5,10,15,255),(6,11,16,255),(7,12,17,255),(8,13,18,255),(9,14,19,255),(10,15,20,255)]
    after=pixels.copy();after[0]=(5,10,15,0);after[5]=(20,25,30,255)
    a=fix.side(fix.bmp(3,2,pixels),3,2);b=fix.side(fix.bmp(3,2,after),3,2,"synthetic-B",2)
    regions=[rect("alpha",0,0,1,1,"different"),rect("middle",1,0,2,2,"equal"),rect("bottom",2,1,3,2,"different"),rect("overlap",0,0,3,2,"different")]
    value=dict(before=a,after=b,regions=regions)
    with tempfile.TemporaryDirectory(prefix="wang-capture-region-test-") as tmp:
        def call(v=None,ok=True,raw=None):
            data=raw if raw is not None else json.dumps(v,separators=(",",":")).encode()
            p=subprocess.run([sys.executable,str(TOOL),"capture-region-assert"],input=data,cwd=tmp,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,timeout=10)
            result=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and result["ok"] is ok,(p.returncode,result,p.stderr)
            assert not p.stderr and len(p.stdout)<8192;return result
        r=call(value);assert (r["regionCount"],r["passedCount"],r["failedCount"],r["comparedPixels"])==(4,4,0,10)
        assert r["headerEqual"] and not r["byteIdentical"]
        assert [(x["region"],x["passed"],x["reason"],x["pixelCount"],x["changedPixels"],x["bbox"],x["maxChannelDelta"]) for x in r["results"]]==[
            ("alpha",True,"matched-different",1,1,dict(x0=0,y0=0,x1=1,y1=1),255),
            ("middle",True,"matched-equal",2,0,None,0),
            ("bottom",True,"matched-different",1,1,dict(x0=2,y0=1,x1=3,y1=2),10),
            ("overlap",True,"matched-different",6,2,dict(x0=0,y0=0,x1=3,y1=2),255)]
        assert call(value)==r
        q=copy.deepcopy(value);q["regions"][0]["expect"]="equal";q["regions"][1]["expect"]="different";f=call(q,False)
        assert f["code"]=="capture-region-assertion-failed" and (f["passedCount"],f["failedCount"])==(2,2) and [x["reason"] for x in f["results"]]==["unexpected-difference","unexpected-equality","matched-different","matched-different"]
        assert call(dict(before=a,after=fix.side(fix.bmp(3,2,pixels,3780),3,2),regions=[rect("metadata-only",0,0,3,2,"equal")]))["headerEqual"] is False
        assert call(dict(before=a,after=a,regions=[rect("r"+str(i),0,0,1,1,"equal") for i in range(16)]))["comparedPixels"]==16
        def refusal(q):
            r=call(q,False);assert r["code"]=="refused" and "results" not in r
        for edit in (
            lambda q:q.update(regions=[]),lambda q:q.update(regions=[rect("r"+str(i),0,0,1,1,"equal") for i in range(17)]),
            lambda q:q["regions"].append(copy.deepcopy(q["regions"][0])),lambda q:q["regions"][0].update(region="bad/name"),lambda q:q["regions"][0].update(expect="similar"),
            lambda q:q["regions"][0].update(x0=-1),lambda q:q["regions"][0].update(y0=True),lambda q:q["regions"][0].update(x1=4),lambda q:q["regions"][0].update(y1=3),
            lambda q:q["regions"][0].update(x1=0),lambda q:q["regions"][1].update(x1=0),lambda q:q["regions"][0].update(tolerance=1),
            lambda q:q["regions"][3].pop("x1"),lambda q:q["before"]["expected"].update(sha256="0"*64),lambda q:q["after"]["verified"].update(captureVerified=False),
            lambda q:q.update(file="private"),lambda q:q["after"].update(bmpBase64=q["after"]["bmpBase64"][:-1]),
        ):
            q=copy.deepcopy(value);edit(q);refusal(q)
        # Reusing the exact receipt decoder also rejects a valid but unequal
        # geometry before region comparisons.
        refusal(dict(before=a,after=fix.side(fix.bmp(2,3,pixels),2,3),regions=[rect("geometry",0,0,1,1,"equal")]))
        assert gui.MAX_CAPTURE_REGIONS==16 and gui.MAX_CAPTURE_REGION_PIXELS==2097152
        # Virtual shared charge. Make a late failure and prove scan never runs.
        saved=gui.MAX_CAPTURE_REGION_PIXELS;gui.MAX_CAPTURE_REGION_PIXELS=5
        try:
            q=dict(before=a,after=b,regions=[rect("first",0,0,3,1,"different"),rect("late",0,0,3,1,"different")])
            with patch.object(gui,"scan_capture_rect",side_effect=AssertionError("scan before full plan preflight")):
                try:gui.capture_region_assert(q);raise AssertionError("charged overlap admitted")
                except gui.Refused as e:assert "budget" in str(e)
            q["regions"][1]=rect("late",0,0,2,1,"different");assert gui.capture_region_assert(q)["comparedPixels"]==5
        finally:gui.MAX_CAPTURE_REGION_PIXELS=saved
        q=copy.deepcopy(value);q["regions"][-1]["x1"]=4
        with patch.object(gui,"scan_capture_rect",side_effect=AssertionError("scan before invalid last region")):
            try:gui.capture_region_assert(q);raise AssertionError("invalid late region admitted")
            except gui.Refused:pass
        cap=gui.MAX_CAPTURE_DIFF_INPUT;gui.MAX_CAPTURE_DIFF_INPUT=32
        try:
            try:gui.read_capture_region_input(io.BytesIO(b"x"*33));raise AssertionError("oversized input accepted")
            except gui.Refused as e:assert "limit" in str(e)
        finally:gui.MAX_CAPTURE_DIFF_INPUT=cap
        assert call(raw=b'{"before":null,"after":null,"regions":[],"regions":[]}',ok=False)["code"]=="refused"
        assert list(Path(tmp).iterdir())==[]
    print("capture-region-assert-host-cli-ok exact4 BGRA regions alpha overlap/preflight/shared charge/16cap no files")
if __name__=="__main__":main()
