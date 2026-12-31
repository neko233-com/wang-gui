#!/usr/bin/env python3
"""Tiny offline exact temporal frame/pixel assertions, no live or files."""
import copy,importlib.util,io,json,os,subprocess,sys,tempfile
from pathlib import Path
from unittest.mock import patch
D=Path(__file__).resolve().parent;TOOL=D.parents[1]/"scripts/gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_sequence_capture_test",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
spec=importlib.util.spec_from_file_location("diff_fixture",D/"VerifyCaptureDiff.py");fix=importlib.util.module_from_spec(spec);spec.loader.exec_module(fix)
def step(frame,pixels):return dict(frame=frame,pixels=pixels)
def stamp(side,frame,fingerprint):
    for key in ("expected","verified"):
        side[key]["frame"]=frame;side[key]["fingerprint"]=fingerprint
    side["verified"]["captureReceipt"]["frame"]=frame;side["verified"]["captureReceipt"]["fingerprint"]=fingerprint
def main():
    p=[(5,10,15,255),(6,11,16,255),(7,12,17,255),(8,13,18,255),(9,14,19,255),(10,15,20,255)]
    q=p.copy();q[2]=(7,12,17,254)
    a=fix.side(fix.bmp(3,2,p),3,2);b=fix.side(fix.bmp(3,2,q),3,2,frame=2);c=copy.deepcopy(b)
    d=fix.side(fix.bmp(3,2,p),3,2,frame=2)
    # Same semantic revision may have different pixels; explicit caller
    # expectation, never infer wall-clock motion or redraw.
    value=dict(frames=[a,b,c,d],steps=[step("advance","different"),step("same","equal"),step("same","different")])
    with tempfile.TemporaryDirectory(prefix="wang-capture-sequence-test-") as tmp:
        def call(v=None,ok=True,raw=None):
            data=raw if raw is not None else json.dumps(v,separators=(",",":")).encode()
            p=subprocess.run([sys.executable,str(TOOL),"capture-sequence-assert"],input=data,cwd=tmp,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,timeout=10)
            result=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and result["ok"] is ok,(p.returncode,result,p.stderr)
            assert not p.stderr and len(p.stdout)<8192;return result
        r=call(value);assert (r["frameCount"],r["transitionCount"],r["passedCount"],r["failedCount"],r["comparedPixels"])==(4,3,3,0,18)
        assert [(x["transition"],x["frameReason"],x["pixelReason"],x["changedPixels"],x["bbox"],x["maxChannelDelta"],x["headerEqual"],x["byteIdentical"]) for x in r["results"]]==[
            (0,"matched-advance","matched-different",1,dict(x0=2,y0=0,x1=3,y1=1),1,True,False),
            (1,"matched-same","matched-equal",0,None,0,True,True),
            (2,"matched-same","matched-different",1,dict(x0=2,y0=0,x1=3,y1=1),1,True,False)]
        assert call(value)==r
        bad=copy.deepcopy(value);bad["steps"][0]=step("same","equal");bad["steps"][1]=step("advance","different");v=call(bad,False)
        assert v["code"]=="capture-sequence-assertion-failed" and (v["passedCount"],v["failedCount"])==(1,2)
        assert [(x["framePassed"],x["pixelPassed"],x["frameReason"],x["pixelReason"]) for x in v["results"]]==[(False,False,"unexpected-advance","unexpected-different"),(False,False,"unexpected-same","unexpected-equal"),(True,True,"matched-same","matched-different")]
        # Skipped logical revisions are allowed, not inferred contiguous frames.
        gap=copy.deepcopy(a);stamp(gap,9,"d"*64)
        assert call(dict(frames=[a,gap],steps=[step("advance","equal")]))["results"][0]["byteIdentical"]
        metadata=fix.side(fix.bmp(3,2,p,3780),3,2)
        z=call(dict(frames=[a,metadata],steps=[step("same","equal")]))["results"][0]
        assert not z["headerEqual"] and not z["byteIdentical"] and z["changedPixels"]==0
        assert call(dict(frames=[a]*8,steps=[step("same","equal")]*7))["comparedPixels"]==42
        def refusal(q):
            z=call(q,False);assert z["code"]=="refused" and "results" not in z
        for edit in (
            lambda x:x.update(frames=[]),lambda x:x.update(frames=[a]),lambda x:x.update(frames=[a]*9,steps=[step("same","equal")]*8),
            lambda x:x["steps"].pop(),lambda x:x["steps"][0].update(frame="next"),lambda x:x["steps"][0].update(pixels="similar"),lambda x:x["steps"][-1].update(tolerance=1),
            lambda x:x.update(file="private"),lambda x:x["frames"][-1]["verified"].update(captureVerified=False),
            lambda x:stamp(x["frames"][-1],1,"a"*64),lambda x:stamp(x["frames"][-1],2,"c"*64),lambda x:stamp(x["frames"][-1],3,"b"*64),
            lambda x:x["frames"][-1]["expected"].update(sha256="0"*64),
        ):
            q=copy.deepcopy(value);edit(q);refusal(q)
        other=fix.side(fix.bmp(3,2,p),3,2,"synthetic-B",2);refusal(dict(frames=[a,other],steps=[step("advance","equal")]))
        gen=copy.deepcopy(b);gen["expected"]["generation"]=gen["verified"]["generation"]="3"*32;refusal(dict(frames=[a,gen],steps=[step("advance","different")]))
        geometry=fix.side(fix.bmp(2,3,p),2,3,frame=2);refusal(dict(frames=[a,geometry],steps=[step("advance","equal")]))
        # Invalid late step/receipt/contradiction must never reach scan.
        for mutation in (lambda x:x["steps"][-1].update(frame="invalid"),lambda x:stamp(x["frames"][-1],1,"a"*64),lambda x:x["frames"][-1]["expected"].update(sha256="0"*64)):
            q=copy.deepcopy(value);mutation(q)
            with patch.object(gui,"scan_capture_rect",side_effect=AssertionError("scan before full sequence preflight")):
                try:gui.capture_sequence_assert(q);raise AssertionError("invalid late sequence admitted")
                except gui.Refused:pass
        cap=gui.MAX_CAPTURE_SEQUENCE_PIXELS;assert cap==2097152;gui.MAX_CAPTURE_SEQUENCE_PIXELS=17
        try:
            with patch.object(gui,"scan_capture_rect",side_effect=AssertionError("scan exceeds budget")):
                try:gui.capture_sequence_assert(value);raise AssertionError("oversized comparisons admitted")
                except gui.Refused as e:assert "budget" in str(e)
            gui.MAX_CAPTURE_SEQUENCE_PIXELS=18;assert gui.capture_sequence_assert(value)["comparedPixels"]==18
        finally:gui.MAX_CAPTURE_SEQUENCE_PIXELS=cap
        cap=gui.MAX_CAPTURE_DIFF_INPUT;gui.MAX_CAPTURE_DIFF_INPUT=32
        try:
            try:gui.read_capture_sequence_input(io.BytesIO(b"x"*33));raise AssertionError("oversized admitted")
            except gui.Refused as e:assert "limit" in str(e)
        finally:gui.MAX_CAPTURE_DIFF_INPUT=cap
        assert call(raw=b'{"frames":[],"frames":[],"steps":[]}',ok=False)["code"]=="refused"
        assert list(Path(tmp).iterdir())==[]
    print("capture-sequence-assert-host-cli-ok logical same/advance exact alpha/pixel and contradictions/8cap/no-scan/no-files")
if __name__=="__main__":main()
