#!/usr/bin/env python3
"""Pure host-only semantic diff tests: synthetic compact receipts via stdin."""
import copy,importlib.util,io,json,os,subprocess,sys,tempfile
from pathlib import Path
TOOL=Path(__file__).resolve().parents[2]/"scripts"/"gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_diff_test",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
GEN="1"*32
def identity(name,ordinal=0):return {"id":name,"ordinal":ordinal}
def row(name,ordinal=0,role="button",states=None,parent=None):return {**identity(name,ordinal),"role":role,"states":["enabled"] if states is None else states,"parent":parent}
def pages(rows,frame,limit=32,generation=GEN,instance="synthetic"):
    f=str(frame%10)*64
    return [{"ok":True,"code":"ok","instance":instance,"generation":generation,"frame":frame,"fingerprint":f,"controls":rows[i:i+limit],"total":len(rows),"offset":i,"nextOffset":i+limit if i+limit<len(rows) else -1,"truncated":i+limit<len(rows),"budgetLimited":False,"rowLimit":32,"byteLimit":65536,"schema":gui.SCHEMA} for i in (range(0,len(rows),limit) if rows else (0,))]
def main():
    root=identity("root")
    before=[row("root",role="control",states=[]),row("a",parent=root),row("dup",parent=root),row("dup",1,states=["enabled","selected"],parent=root),row("removed",parent=root),row("keep",parent=root)]
    after=[row("root",role="control",states=[]),row("dup",role="label",states=["readonly"],parent=identity("a")),row("a",parent=root),row("dup",1,states=["selected","enabled"],parent=root),row("keep",parent=root),row("added",parent=root)]
    value={"before":pages(before,1,2),"after":pages(after,2,3)}
    with tempfile.TemporaryDirectory(prefix="wang-diff-test-") as tmp:
        def call(v=None,*args,ok=True,raw=None):
            data=raw if raw is not None else json.dumps(v,separators=(",",":")).encode()
            p=subprocess.run([sys.executable,str(TOOL),"semantic-diff",*map(str,args)],input=data,cwd=tmp,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,timeout=10)
            result=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and result["ok"] is ok,(p.returncode,result,p.stderr)
            assert len(p.stdout)<=65536 and not p.stderr
            return result
        expected=[("a",0,"changed",1,2,["order"]),("dup",0,"changed",2,1,["role","states","parent","order"]),("removed",0,"removed",4,-1,[]),("keep",0,"changed",5,4,["order"]),("added",0,"added",-1,5,[])]
        full=[]
        for offset,count,nxt in ((0,2,2),(2,2,4),(4,1,-1)):
            r=call(value,"--offset",offset,"--limit",2);assert r["total"]==5 and len(r["changes"])==count and r["nextOffset"]==nxt;full.extend(r["changes"])
            assert r["instance"]=="synthetic" and r["generation"]==GEN and r["beforeFrame"]==1 and r["afterFrame"]==2
        assert [(r["id"],r["ordinal"],r["kind"],r["beforePosition"],r["afterPosition"],r["fields"]) for r in full]==expected
        assert full[1]["before"]==before[2] and full[1]["after"]==after[1] and full[2]["after"] is None and full[4]["before"] is None
        assert all(set(c)=={"id","ordinal","kind","beforePosition","afterPosition","before","after","fields"} and all(x is None or set(x)=={"id","ordinal","role","states","parent"} for x in (c["before"],c["after"])) for c in full)
        assert call(value,"--offset",5)["changes"]==[] and call(value,"--offset",6,ok=False)["code"]=="refused"
        assert call(value,"--limit",33,ok=False)["code"]=="refused"
        assert call({"before":pages([],1),"after":pages([],2)})["total"]==0
        same={"before":pages(before,1,1),"after":pages(before,1,3)};assert call(same)["total"]==0
        many={"before":pages([],1),"after":pages([row("item",i) for i in range(65)],2,32)}
        allrows=[]
        for offset,count,nxt in ((0,32,32),(32,32,64),(64,1,-1)):
            r=call(many,"--offset",offset);assert r["total"]==65 and len(r["changes"])==count and r["nextOffset"]==nxt;allrows.extend(r["changes"])
        assert [r["ordinal"] for r in allrows]==list(range(65))
        # Escape-heavy compact IDs and parents exercise the actual bounded
        # response bytes, defensively below the 64 KiB wire limit.
        prefix="\\"*250;large_root=identity(prefix+"000000")
        large_old=[row(large_root["id"],role="control",states=[])]+[row(prefix+f"{i:06d}",parent=large_root) for i in range(1,34)]
        large_new=[large_old[0]]+[row(prefix+f"{i:06d}",role="label",states=["readonly"],parent=large_root) for i in range(1,34)]
        large={"before":pages(large_old,1),"after":pages(large_new,2)}
        first=call(large);assert first["budgetLimited"] and 0<first["nextOffset"]<32 and first["total"]==33
        count=len(first["changes"]);nxt=first["nextOffset"]
        while nxt>=0:
            r=call(large,"--offset",nxt);count+=len(r["changes"]);nxt=r["nextOffset"]
        assert count==33
        # Every malformed sequence below reaches the actual CLI.
        for edit in (
            lambda v:v["before"].pop(),lambda v:v["before"].reverse(),lambda v:v["before"][1].update(offset=1),
            lambda v:v["before"][1].update(total=7),lambda v:v["before"][1].update(frame=3),
            lambda v:v["before"][1].update(fingerprint="3"*64),lambda v:v["before"][1].update(generation="2"*32),
            lambda v:v["before"][1].update(instance="other"),lambda v:v["before"][0].update(schema="bad"),
            lambda v:v["before"][0].update(total=4097),lambda v:v["after"][0]["controls"][0].update(label="synthetic-private"),
            lambda v:v["after"][0]["controls"][1].update(parent=identity("absent")),
            lambda v:v["after"][0]["controls"][0].update(parent=identity("dup")),
            lambda v:v["before"][1]["controls"].__setitem__(0,v["before"][0]["controls"][0]),
            lambda v:v["after"][1]["controls"][0].update(ordinal=2),
            lambda v:v["before"].append(copy.deepcopy(v["before"][-1])),
            lambda v:v.update(after=pages(after,2,generation="2"*32)),
            lambda v:v.update(after=pages(after,2,instance="different")),
            lambda v:v.update(after=pages(after,1)),
            lambda v:v.update(before=pages(before,3)),
            lambda v:v["after"][0].update(budgetLimited=True,nextOffset=0),
        ):
            v=copy.deepcopy(value);edit(v);assert call(v,ok=False)["code"]=="refused"
        assert call(ok=False,raw=b'{"before":[],"before":[],"after":[]}')["code"]=="refused"
        assert call(ok=False,raw=b'{"before":NaN,"after":[]}')["code"]=="refused"
        assert call(ok=False,raw=b'{"before":[],"after":[],"file":"private"}')["code"]=="refused"
        assert call(ok=False,raw=b'\xff')["code"]=="refused"
        # Exercise the actual bounded reader with a tiny lowered virtual cap,
        # without allocating the real 16 MiB boundary.
        original=gui.MAX_DIFF_INPUT;gui.MAX_DIFF_INPUT=32
        try:
            try:gui.read_diff_input(io.BytesIO(b"x"*33));raise AssertionError("oversized accepted")
            except gui.Refused as e:assert "limit" in str(e)
        finally:gui.MAX_DIFF_INPUT=original
        assert list(Path(tmp).iterdir())==[]
    print("semantic-diff-host-cli-ok deterministic-fields=5 pages=32/32/1 complete-authority/parent-cycle/cross-page-duplicate/stale-shape/byte-cap/no-files")
if __name__=="__main__":main()
