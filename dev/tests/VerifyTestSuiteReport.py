#!/usr/bin/env python3
"""Offline synthetic compact receipt aggregation; no app queries or files."""
import copy,importlib.util,io,json,os,subprocess,sys,tempfile
from pathlib import Path
TOOL=Path(__file__).resolve().parents[2]/"scripts"/"gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_suite_test",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
INSTANCE="synthetic";GEN="1"*32;FP="a"*64
def expected(count):return {"instance":INSTANCE,"generation":GEN,"frame":1,"fingerprint":FP,"count":count}
def seq_row(i,frame,fp,outcome,ack=False,attempt=False,after=None,afterfp=None):
    return dict(step=i,beforeFrame=frame,beforeFingerprint=fp,dispatchAttempted=attempt,replyAcknowledged=ack,afterFrame=after,afterFingerprint=afterfp,outcome=outcome)
def sequence(rows,count,completed,last,fp):
    ok=completed==count
    return dict(ok=ok,code="ok" if ok else "sequence-stopped",instance=INSTANCE,generation=GEN,requestedSteps=count,completedSteps=completed,nextStep=-1 if ok else completed,steps=rows,lastAcknowledgedFrame=last,lastAcknowledgedFingerprint=fp,schema=gui.SCHEMA)
def assertion_row(i,kind,reason,**more):return dict(index=i,kind=kind,passed=reason=="matched",reason=reason,**more)
def assertion(rows):
    passed=sum(x["passed"] for x in rows);ok=passed==len(rows)
    return dict(ok=ok,code="ok" if ok else "assertion-failed",instance=INSTANCE,generation=GEN,frame=1,fingerprint=FP,assertionCount=len(rows),passedCount=passed,failedCount=len(rows)-passed,results=rows,schema=gui.SCHEMA)
def case(name,kind,receipt,count):return dict(case=name,kind=kind,expected=expected(count),receipt=receipt)
def main():
    p1=seq_row(0,1,FP,"passed",True,True,2,"b"*64);p2=seq_row(1,2,"b"*64,"passed",True,True,3,"c"*64)
    seq=sequence([p1,p2],2,2,3,"c"*64)
    mid=sequence([p1,seq_row(1,2,"b"*64,"post-state-mismatch",True,True,3,"c"*64)],3,1,3,"c"*64)
    unknown=sequence([seq_row(0,1,FP,"dispatch-unknown",False,True)],2,0,1,FP)
    pre=sequence([seq_row(0,1,FP,"pre-state-mismatch")],1,0,1,FP)
    stale=sequence([seq_row(0,1,FP,"pre-stale-frame")],1,0,1,FP)
    action_refused=sequence([seq_row(0,1,FP,"action-refused",False,True)],1,0,1,FP)
    ap=assertion([assertion_row(0,"present","matched"),assertion_row(1,"count","matched",observedCount=3),assertion_row(2,"order","matched",firstPosition=0,secondPosition=2)])
    af=assertion([assertion_row(0,"absent","matched"),assertion_row(1,"present","parent-mismatch"),assertion_row(2,"order","order-identity-missing")])
    unbound=dict(ok=False,code="sequence-transport-unknown",dispatchMayHaveOccurred=True,schema=gui.SCHEMA)
    cases=[case("seq-pass","sequence",seq,2),case("assert-pass","assertion",ap,3),case("seq-mid","sequence",mid,3),case("assert-fail","assertion",af,3),case("seq-unknown","sequence",unknown,2),case("seq-pre","sequence",pre,1),case("seq-stale","sequence",stale,1),case("seq-refused","sequence",action_refused,1),case("seq-unbound","sequence",unbound,2)]
    value={"cases":cases}
    with tempfile.TemporaryDirectory(prefix="wang-suite-test-") as tmp:
        def call(v=None,ok=True,raw=None):
            data=raw if raw is not None else json.dumps(v,separators=(",",":")).encode()
            p=subprocess.run([sys.executable,str(TOOL),"test-suite-report"],input=data,cwd=tmp,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,timeout=10)
            result=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and result["ok"] is ok,(p.returncode,result,p.stderr)
            assert len(p.stdout)<=65536 and not p.stderr;return result
        r=call(value,ok=False);assert r["code"]=="suite-not-passed" and r["caseCount"]==9 and (r["passedCases"],r["failedCases"],r["indeterminateCases"])==(2,4,3)
        assert [(x["case"],x["status"],x["reason"],x["receiptBound"],x["requestedCount"],x["passedCount"]) for x in r["cases"]]==[
            ("seq-pass","passed","passed",True,2,2),("assert-pass","passed","passed",True,3,3),("seq-mid","failed","post-state-mismatch",True,3,1),("assert-fail","failed","parent-mismatch",True,3,1),("seq-unknown","indeterminate","dispatch-unknown",True,2,0),("seq-pre","failed","pre-state-mismatch",True,1,0),("seq-stale","indeterminate","pre-stale-frame",True,1,0),("seq-refused","failed","action-refused",True,1,0),("seq-unbound","indeterminate","transport-unknown-unbound",False,2,None)]
        assert all(set(x)=={"case","kind","status","reason","receiptBound","requestedCount","passedCount"} for x in r["cases"])
        assert call(value,ok=False)==r and call({"cases":cases[:2]})["passedCases"]==2
        assert call({"cases":[case("case-"+str(i),"assertion",ap,3) for i in range(32)]})["caseCount"]==32
        # Existing live CLI wrapper still validates exact same receipt shape,
        # with its historical two fixed refusal messages; no app dispatch.
        fields={"generation":GEN,"frame":1,"fingerprint":FP,"steps":[{},{}]}
        assert gui.verify_test_sequence_receipt(fields,INSTANCE,seq)==seq
        assert gui.verify_test_sequence_receipt(fields,INSTANCE,dict(ok=False,code="refused",message="stale generation",schema=gui.SCHEMA))["code"]=="refused"
        for edit in (
            lambda v:v.update(cases=[]),lambda v:v.update(cases=[case("case-"+str(i),"assertion",ap,3) for i in range(33)]),
            lambda v:v["cases"].append(copy.deepcopy(v["cases"][0])),lambda v:v["cases"][0].update(case="unsafe/name"),
            lambda v:v["cases"][0].update(kind="script"),lambda v:v["cases"][0].update(file="private"),
            lambda v:v["cases"][0]["expected"].update(count=True),lambda v:v["cases"][0]["expected"].update(count=5),
            lambda v:v["cases"][0]["expected"].update(frame=2),lambda v:v["cases"][0]["expected"].update(generation="2"*32),
            lambda v:v["cases"][0]["receipt"].update(completedSteps=1),lambda v:v["cases"][0]["receipt"]["steps"][0].update(data="private"),
            lambda v:v["cases"][0]["receipt"]["steps"][1].update(beforeFrame=1),
            lambda v:v["cases"][0]["receipt"]["steps"][0].update(replyAcknowledged=False),
            lambda v:v["cases"][0].update(receipt={"ok":False,"code":"refused","message":"stale generation","schema":gui.SCHEMA}),
            lambda v:v["cases"][8]["receipt"].update(generation=GEN),lambda v:v["cases"][8]["receipt"].update(dispatchMayHaveOccurred=False),
            lambda v:v["cases"][1]["receipt"].update(passedCount=2),lambda v:v["cases"][1]["receipt"].update(frame=True),
            lambda v:v["cases"][1]["receipt"]["results"][0].update(reason="missing"),lambda v:v["cases"][1]["receipt"]["results"][0].update(id="private"),
            lambda v:v["cases"][1]["receipt"]["results"][1].update(observedCount=True),lambda v:v["cases"][1]["receipt"]["results"][2].update(firstPosition=3),
            lambda v:v["cases"][3]["receipt"]["results"][2].update(firstPosition=1),
        ):
            q=copy.deepcopy(value);edit(q);v=call(q,ok=False);assert v["code"]=="refused" and "cases" not in v
        for raw in (b'{"cases":[],"cases":[]}',b'{"cases":NaN}',b'\xff',b'{"cases":[],"script":"private"}'):
            assert call(ok=False,raw=raw)["code"]=="refused"
        original=gui.MAX_SUITE_INPUT;gui.MAX_SUITE_INPUT=32
        try:
            try:gui.read_suite_input(io.BytesIO(b"x"*33));raise AssertionError("oversized accepted")
            except gui.Refused as e:assert "limit" in str(e)
        finally:gui.MAX_SUITE_INPUT=original
        assert list(Path(tmp).iterdir())==[]
    print("test-suite-report-host-cli-ok mixed=2pass/4fail/3indeterminate unbound/32cap/complete-preflight/shape/no-files")
if __name__=="__main__":main()
