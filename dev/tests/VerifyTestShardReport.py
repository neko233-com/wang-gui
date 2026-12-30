#!/usr/bin/env python3
"""Independent synthetic compact shard aggregation; no live app or file output."""
import copy,hashlib,importlib.util,io,json,os,subprocess,sys,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent;TOOL=D.parents[1]/"scripts/gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_shard_test",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
spec=importlib.util.spec_from_file_location("suite_fixture",D/"VerifyTestSuiteReport.py");fix=importlib.util.module_from_spec(spec);spec.loader.exec_module(fix)
def sha(v):
    return hashlib.sha256(json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode("ascii")).hexdigest()
def shard(name,report):
    return {"shard":name,"expected":{"sha256":sha(report),"caseCount":report["caseCount"],"cases":[x["case"] for x in report["cases"]]},"report":report}
def main():
    p=fix.assertion([fix.assertion_row(0,"present","matched")]);f=fix.assertion([fix.assertion_row(0,"present","missing")])
    unbound=dict(ok=False,code="sequence-transport-unknown",dispatchMayHaveOccurred=True,schema=gui.SCHEMA)
    unknown=fix.sequence([fix.seq_row(0,1,fix.FP,"dispatch-unknown",False,True)],2,0,1,fix.FP)
    assert_fail=fix.case("fail","assertion",f,1);assert_pass=fix.case("pass","assertion",p,1)
    with tempfile.TemporaryDirectory(prefix="wang-shard-test-") as tmp:
        def call(command,value=None,ok=True,raw=None):
            data=raw if raw is not None else json.dumps(value,separators=(",",":")).encode()
            p=subprocess.run([sys.executable,str(TOOL),command],input=data,cwd=tmp,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,timeout=10)
            v=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and v["ok"] is ok and not p.stderr and len(p.stdout)<=65536,(p.returncode,v,p.stderr)
            return v
        def suite(cases,ok=True):return call("test-suite-report",{"cases":cases},ok)
        a=suite([assert_pass]);b=suite([assert_fail],False);c=suite([fix.case("unbound","sequence",unbound,2),fix.case("unknown","sequence",unknown,2)],False)
        v={"shards":[shard("green",a),shard("red",b),shard("unknown",c)]};r=call("test-shard-report",v,False)
        assert (r["caseCount"],r["shardCount"],r["passedCases"],r["failedCases"],r["indeterminateCases"])==(4,3,1,1,2)
        assert r["code"]=="shards-not-passed" and [(x["shard"],x["status"]) for x in r["shards"]]==[("green","passed"),("red","failed"),("unknown","indeterminate")]
        assert all(set(x)=={"shard","status","caseCount","passedCases","failedCases","indeterminateCases"} for x in r["shards"])
        assert call("test-shard-report",v,False)==r
        assert call("test-shard-report",{"shards":[shard("green",a)]})["passedCases"]==1
        # All 1024 logical cases using actual leaf report function; independently
        # pinned canonical digest scheme is insensitive to JSON object key order.
        all_shards=[]
        for i in range(32):
            cases=[fix.case("case-%d-%d"%(i,j),"assertion",p,1) for j in range(32)]
            leaf=gui.test_suite_report({"cases":cases});leaf["schema"]=gui.SCHEMA
            all_shards.append(shard("shard-%d"%i,leaf))
        large=call("test-shard-report",{"shards":all_shards})
        assert large["caseCount"]==1024 and large["passedCases"]==1024 and large["shardCount"]==32
        mixed=suite([fix.case("mix-fail","assertion",f,1),fix.case("mix-unknown","sequence",unbound,2)],False)
        m=call("test-shard-report",{"shards":[shard("mixed",mixed)]},False)
        assert m["shards"][0]["status"]=="indeterminate" and m["failedCases"]==m["indeterminateCases"]==1
        def refusal(q):
            result=call("test-shard-report",q,False);assert result["code"]=="refused" and "shards" not in result
        for edit in (
            lambda q:q.update(shards=[]),lambda q:q.update(shards=all_shards+[shard("extra",a)]),
            lambda q:q["shards"].append(copy.deepcopy(q["shards"][0])),
            lambda q:q["shards"][0].update(shard="unsafe/name"),lambda q:q["shards"][0].update(file="private"),
            lambda q:q["shards"][0].pop("report"),lambda q:q["shards"][0]["expected"].update(caseCount=33,cases=["x-"+str(i) for i in range(33)]),
            lambda q:q["shards"][0]["expected"].update(sha256="0"*64),lambda q:q["shards"][0]["expected"].update(caseCount=True),
            lambda q:q["shards"][1]["expected"].update(cases=["pass"]),lambda q:q["shards"][2]["expected"].update(cases=["unknown","unbound"]),
            lambda q:q["shards"][2]["expected"].update(cases=["unbound"]),lambda q:q["shards"][2]["report"]["cases"].pop(),
            lambda q:q["shards"][2]["expected"].update(cases=["unbound","unbound"]),
            lambda q:q["shards"][0]["report"].update(schema="other"),
            lambda q:q["shards"][0]["report"]["cases"][0].update(raw="private"),
        ):
            q=copy.deepcopy(v);edit(q);refusal(q)
        # A matching newly declared digest cannot bless an impossible compact
        # result. Rehash each altered report to isolate structural validation.
        for ix,edit in (
            (0,lambda x:x.update(passedCases=True)),(0,lambda x:x.update(ok=False)),(0,lambda x:x.update(code="suite-not-passed")),
            (0,lambda x:x["cases"][0].update(passedCount=0)),(0,lambda x:x["cases"][0].update(requestedCount=17)),
            (1,lambda x:x["cases"][0].update(reason="dispatch-unknown")),
            (1,lambda x:x["cases"][0].update(status="indeterminate")),
            (2,lambda x:x["cases"][0].update(receiptBound=True)),
            (2,lambda x:x["cases"][0].update(passedCount=0)),
            (2,lambda x:x["cases"][0].update(status="passed",reason="passed",passedCount=2)),
            (2,lambda x:x["cases"][1].update(reason="parent-mismatch")),
            (2,lambda x:x["cases"][1].update(requestedCount=5)),
            (2,lambda x:x.update(indeterminateCases=0,failedCases=2)),
            (2,lambda x:x["cases"][1].update(passedCount=True)),
        ):
            q=copy.deepcopy(v);entry=q["shards"][ix];edit(entry["report"]);entry["expected"]["sha256"]=sha(entry["report"]);refusal(q)
        q=copy.deepcopy(v);q["shards"][0]["report"]=dict(reversed(list(q["shards"][0]["report"].items())));assert call("test-shard-report",q,False)==r
        for raw in (b'{"shards":[],"shards":[]}',b'{"shards":NaN}',b'\xff'):
            assert call("test-shard-report",raw=raw,ok=False)["code"]=="refused"
        cap=gui.MAX_SHARD_INPUT;assert cap==2<<20
        try:
            gui.MAX_SHARD_INPUT=32
            try:gui.read_shard_input(io.BytesIO(b"x"*33));raise AssertionError("oversized accepted")
            except gui.Refused as e:assert "limit" in str(e)
        finally:gui.MAX_SHARD_INPUT=cap
        assert list(Path(tmp).iterdir())==[]
    print("test-shard-report-host-cli-ok logical1024 mixed1pass/1fail/2indeterminate exact digest and closed preflight no-files")
if __name__=="__main__":main()
