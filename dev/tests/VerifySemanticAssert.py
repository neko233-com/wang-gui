#!/usr/bin/env python3
"""Synthetic complete compact receipts via stdin; no live app or files."""
import copy,importlib.util,io,json,os,subprocess,sys,tempfile
from pathlib import Path
TOOL=Path(__file__).resolve().parents[2]/"scripts"/"gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_assert_test",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
GEN="1"*32;FRAME=7;FP="a"*64;INSTANCE="synthetic"
def identity(name,ordinal=0):return {"id":name,"ordinal":ordinal}
def row(name,ordinal=0,role="button",states=None,parent=None):return {**identity(name,ordinal),"role":role,"states":["enabled"] if states is None else states,"parent":parent}
def pages(rows,limit=2):
    return [{"ok":True,"code":"ok","instance":INSTANCE,"generation":GEN,"frame":FRAME,"fingerprint":FP,"controls":rows[i:i+limit],"total":len(rows),"offset":i,"nextOffset":i+limit if i+limit<len(rows) else -1,"truncated":i+limit<len(rows),"budgetLimited":False,"rowLimit":32,"byteLimit":65536,"schema":gui.SCHEMA} for i in (range(0,len(rows),limit) if rows else (0,))]
def payload(rows,rules):return {"snapshot":pages(rows),"expected":{"instance":INSTANCE,"generation":GEN,"frame":FRAME,"fingerprint":FP},"assertions":rules}
def present(name,ordinal=0,**rest):return {"kind":"present",**identity(name,ordinal),**rest}
def absent(name,ordinal=0):return {"kind":"absent",**identity(name,ordinal)}
def count(expected,**rest):return {"kind":"count","expected":expected,**rest}
def order(first,second):return {"kind":"order","first":first,"second":second}
def main():
    root=identity("root-private");x=identity("row-private")
    rows=[row(root["id"],role="control",states=[]),row(x["id"],states=["enabled","selected"],parent=root),row(x["id"],1,states=["enabled"],parent=root),row("label-private",role="label",states=["readonly"],parent=x),row("button-private",parent=root)]
    positives=[present(root["id"],role="control",statesNone=["enabled"],parent=None),present(x["id"],role="button",statesAll=["selected","enabled"],statesNone=["disabled"],parent=root),present(x["id"],1,statesAll=["enabled"],statesNone=["selected"]),absent(x["id"],2),count(3,role="button"),count(1,state="selected"),count(1,role="button",state="selected"),order(root,x),order(x,identity("label-private"))]
    negatives=[present("missing-private"),absent(x["id"]),present(x["id"],role="label"),present(x["id"],statesAll=["focused"]),present(x["id"],statesNone=["selected"]),present(x["id"],parent=None),count(2,role="button"),order(x,root),order(root,identity("missing-private"))]
    with tempfile.TemporaryDirectory(prefix="wang-assert-test-") as tmp:
        def call(value=None,ok=True,raw=None):
            data=raw if raw is not None else json.dumps(value,separators=(",",":")).encode()
            p=subprocess.run([sys.executable,str(TOOL),"semantic-assert"],input=data,cwd=tmp,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,timeout=10)
            v=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and v["ok"] is ok,(p.returncode,v,p.stderr)
            assert len(p.stdout)<=65536 and not p.stderr and "-private" not in p.stdout.decode()
            return v
        v=call(payload(rows,positives));assert v["assertionCount"]==9 and v["passedCount"]==9 and v["failedCount"]==0
        assert [(r["index"],r["kind"],r["passed"],r["reason"]) for r in v["results"]]==[(i,r["kind"],True,"matched") for i,r in enumerate(positives)]
        assert v["results"][4]["observedCount"]==3 and v["results"][7]["firstPosition"]==0 and v["results"][7]["secondPosition"]==1
        assert set(v)=={"ok","code","instance","generation","frame","fingerprint","assertionCount","passedCount","failedCount","results","schema"}
        assert all(set(r)<= {"index","kind","passed","reason","observedCount","firstPosition","secondPosition"} for r in v["results"])
        test=payload(rows,[positives[0],*negatives,positives[-1]])
        n=call(test,ok=False);assert n["code"]=="assertion-failed" and n["assertionCount"]==11 and n["passedCount"]==2 and n["failedCount"]==9
        assert [r["reason"] for r in n["results"]]==["matched","missing","unexpected-presence","role-mismatch","required-state-missing","forbidden-state-present","parent-mismatch","count-mismatch","order-mismatch","order-identity-missing","matched"]
        assert n["results"][7]["observedCount"]==3 and n["results"][8]["firstPosition"]==1 and n["results"][8]["secondPosition"]==0
        assert call(test,ok=False)==n
        assert call(payload([], [absent("missing-private"),count(0,role="button"),count(0,state="selected")]))["passedCount"]==3
        assert call(payload([], [present("missing-private")]),ok=False)["results"][0]["reason"]=="missing"
        assert call(payload(rows,[present(root["id"])]*16))["assertionCount"]==16
        base=payload(rows,positives)
        # Invalid schema/plan or complete snapshot must refuse without partial result.
        for edit in (
            lambda v:v.update(assertions=[]),lambda v:v.update(assertions=[present(root["id"])]*17),
            lambda v:v["assertions"].append({"kind":"regex","pattern":".*"}),lambda v:v["assertions"][-1].update(action="activate"),
            lambda v:v["assertions"].append(present(x["id"],statesAll=["enabled","disabled"])),
            lambda v:v["assertions"].append(present(x["id"],statesAll=["enabled"],statesNone=["enabled"])),
            lambda v:v["assertions"].append(present(x["id"],statesAll=["enabled","enabled"])),
            lambda v:v["assertions"].append(present(x["id"],parent=x)),
            lambda v:v["assertions"].append(present(x["id"],role="bogus")),
            lambda v:v["assertions"].append(absent(x["id"],True)),
            lambda v:v["assertions"].append(count(4097,role="button")),
            lambda v:v["assertions"].append(count(1)),lambda v:v["assertions"].append(count(True,state="enabled")),
            lambda v:v["assertions"].append(order(root,root)),lambda v:v["assertions"].append(order(root,{"id":"x"})),
            lambda v:v["snapshot"].pop(),lambda v:v["snapshot"].reverse(),lambda v:v["snapshot"][1].update(offset=1),
            lambda v:v["snapshot"][1].update(frame=8),lambda v:v["snapshot"][1].update(generation="2"*32),
            lambda v:v["snapshot"][1]["controls"].__setitem__(0,v["snapshot"][0]["controls"][0]),
            lambda v:v["snapshot"][1]["controls"][0].update(ordinal=2),
            lambda v:v["snapshot"][0]["controls"][0].update(parent=x),
            lambda v:v["snapshot"][1]["controls"][0].update(parent=identity("missing-private")),
            lambda v:v["snapshot"][0]["controls"][0].update(label="private"),
            lambda v:v["expected"].update(frame=8),lambda v:v["expected"].update(generation="2"*32),
            lambda v:v["expected"].update(instance="other"),lambda v:v["expected"].update(fingerprint="b"*64),
        ):
            q=copy.deepcopy(base);edit(q);r=call(q,ok=False);assert r["code"]=="refused" and "results" not in r
        for raw in (b'{"snapshot":[],"snapshot":[],"expected":{},"assertions":[]}',b'{"snapshot":NaN,"expected":{},"assertions":[]}',b'\xff',b'{"snapshot":[],"expected":{},"assertions":[],"file":"private"}'):
            assert call(ok=False,raw=raw)["code"]=="refused"
        original=gui.MAX_ASSERT_INPUT;gui.MAX_ASSERT_INPUT=32
        try:
            try:gui.read_assert_input(io.BytesIO(b"x"*33));raise AssertionError("oversized accepted")
            except gui.Refused as e:assert "limit" in str(e)
        finally:gui.MAX_ASSERT_INPUT=original
        assert list(Path(tmp).iterdir())==[]
    print("semantic-assert-host-cli-ok 9 positives/9 negatives all-results/16 cap/empty/stamp/duplicate/parent-cycle/order/invalid-plan/no-files")
if __name__=="__main__":main()
