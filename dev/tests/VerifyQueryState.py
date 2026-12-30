#!/usr/bin/env python3
"""Actual native own Dev query-state and actual CLI shared-handler fixture."""
import copy,hmac,json,os,socket,subprocess,sys,tempfile,threading
from pathlib import Path
from VerifyAncestors import gui, TOOL, stamp, refused
from VerifyProtocol import launch, request, wire


def state_cli(root,active,frame):
    out=gui.private_dir(root/"state-cli",create=True);secret=gui.private_secret(out/"control-token")
    listener=socket.socket(socket.AF_INET,socket.SOCK_STREAM);listener.bind(("127.0.0.1",0));listener.listen(4);listener.settimeout(.1)
    gui.atomic_json(out/"control.json",{"schema":gui.SCHEMA,"address":"127.0.0.1:"+str(listener.getsockname()[1]),"instance":active["instance"]})
    stop=threading.Event();errors=[];handled=[]
    def serve():
        while not stop.is_set():
            try:peer,_=listener.accept()
            except socket.timeout:continue
            except OSError:return
            with peer:
                peer.settimeout(3)
                try:
                    req=gui.read_line(peer,4096);auth=req.pop("token","");op=req.pop("op","")
                    if not isinstance(auth,str) or not hmac.compare_digest(auth,secret) or op!="query-state":gui.fail("authentication/operation refused")
                    handled.append(op);answer=gui.state_request(active,req)
                except gui.Refused as e:answer={"ok":False,"code":"refused","message":str(e)}
                except Exception as e:errors.append(type(e).__name__);return
                peer.sendall((json.dumps(answer,separators=(",",":"),ensure_ascii=False)+"\n").encode())
    th=threading.Thread(target=serve,daemon=True);th.start()
    def call(*args,ok=True,generation=None):
        cmd=[sys.executable,str(TOOL),"query-state","--output-root",str(out),"--generation",generation or active["receipt"]["generation"],"--frame",str(frame["frame"]),"--fingerprint",frame["fingerprint"],*map(str,args)]
        p=subprocess.run(cmd,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,text=True,timeout=10);v=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and v["ok"] is ok,(p.returncode,v,p.stderr);assert secret not in p.stdout and active["token"] not in p.stdout;return v
    try:
        r=call("--state","focused");assert r["generation"]==active["receipt"]["generation"] and [c["ordinal"] for c in r["matches"]]==[0,2]
        r=call("--state","selected","--offset",32,"--limit",32);assert [c["ordinal"] for c in r["matches"]]==[64,66,68]
        r=call("--state","disabled","--id","row","--ordinal",1,"--role","listitem");assert r["total"]==1
        before=len(handled);assert call("--state","bad",ok=False)["code"]=="refused" and len(handled)==before
        assert call("--state","focused",ok=False,generation="0"*32)["code"]=="refused";assert not errors and len(handled)==4,(errors,handled)
    finally:
        stop.set();listener.close();th.join(timeout=2);assert not th.is_alive()


def main(binary):
    with tempfile.TemporaryDirectory(prefix="wang-state-native-") as tmp:
        root=Path(tmp);children=[]
        try:
            a,pa,ta=launch(binary,root,"A");children.append(a);b,pb,tb=launch(binary,root,"B");children.append(b)
            first=request(pa,"A",ta,"inspect");other=request(pb,"B",tb,"inspect");assert first["ok"] and other["ok"] and len(first["controls"])==72
            active={"instance":"A","address":"127.0.0.1:"+str(pa),"token":ta,"receipt":{"generation":"1"*32}}
            def query(**extra):return request(pa,"A",ta,"query-state",**stamp(first),**extra)
            base=dict(stamp(first),state="selected",id="row",role="treeitem",limit=32);page=gui.verify_state_response(active,base,query(state="selected",id="row",role="treeitem",limit=32));assert page["ok"] and page["total"]==35 and page["nextOffset"]==32
            full=[]
            for offset in (0,32):
                fields=dict(base,offset=offset);r=gui.verify_state_response(active,fields,query(state="selected",id="row",role="treeitem",offset=offset,limit=32));full.extend(c["ordinal"] for c in r["matches"]);assert len(r["matches"])<=32 and len((json.dumps(r,separators=(",",":"),ensure_ascii=False)+"\n").encode())<=65536
                assert all(c.keys()=={"id","ordinal","role","states","parent"} and c["parent"]=={"id":"root","ordinal":0} for c in r["matches"]);text=json.dumps(r);assert "synthetic-state-label-excluded" not in text and "synthetic-state-context-excluded" not in text and ta not in text
            assert full==list(range(0,70,2))
            for flag,ordinals in (("focused",[0,2]),("disabled",[1]),("busy",[3]),("sensitive",[4]),("checked",[])):
                r=gui.verify_state_response(active,dict(stamp(first),state=flag),query(state=flag));assert [c["ordinal"] for c in r["matches"]]==ordinals and r["total"]==len(ordinals)
            assert query(state="focused",id="row",ordinal=2)["total"]==1 and query(state="focused",id="row",ordinal=3)["matches"]==[]
            assert query(state="selected",role="listitem")["total"]==0 and query(state="selected",id="absent")["matches"]==[] and query(state="selected",offset=35)["matches"]==[]
            assert query(state="selected",offset=36)["code"]=="offset-out-of-range"
            for invalid in ({},{"state":"bad"},{"state":""},{"state":True},{"state":"selected","ordinal":0},{"state":"selected","limit":33},{"state":"selected","offset":True},{"state":"selected","role":"bad"},{"state":"selected","x":0},{"state":"selected","value":"x"},{"state":"selected","verified":False},{"state":"selected","selectors":[]}):assert query(**invalid)["code"]=="invalid-request",invalid
            assert request(pa,"A",ta,"query-state",state="selected")["code"]=="invalid-request"
            # New parameter must be rejected by each existing operation and nested batch, before effects.
            for op,fields in (("inspect",{}),("query",{}),("children",{}),("ancestors",{"id":"root"}),("hit",{"x":1,"y":1}),("action",{"id":"bump"}),("capture",{}),("close",{}),("query-batch",{"selectors":[{"op":"query","id":"row"}]})):
                assert request(pa,"A",ta,op,state="selected",**stamp(first),**fields)["code"]=="invalid-request",op
            assert request(pa,"A",ta,"inspect",state="selected")["code"]=="invalid-request"
            assert request(pa,"A",ta,"query",state="selected")["code"]=="invalid-request"
            assert request(pa,"A",ta,"query-batch",selectors=[{"op":"query","id":"row","state":"selected"}],**stamp(first))["code"]=="invalid-request"
            duplicate=(json.dumps(dict(instance="A",token=ta,op="query-state",state="selected",**stamp(first)),separators=(",",":"))[:-1]+',"\\u0073tate":"focused"}\n').encode();assert wire(pa,duplicate)["code"]=="invalid-request"
            assert request(pb,"B",ta,"query-state",state="focused",**stamp(other))=={"ok":False,"code":"unauthorized"}
            assert request(pa,"A",ta,"inspect")==first and request(pb,"B",tb,"inspect")==other
            edits=[lambda x:x.update(context="private"),lambda x:x["matches"][0].update(label="private"),lambda x:x["matches"][0].update(x=0),lambda x:x["matches"][0].update(actions=[]),lambda x:x["matches"][0].update(value="private"),lambda x:x["matches"][0].update(states=["enabled"]),lambda x:x["matches"][0].update(role="listitem"),lambda x:x["matches"][0].update(id="other"),lambda x:x["matches"].__setitem__(1,x["matches"][0]),lambda x:x.update(nextOffset=0),lambda x:x.update(frame=first["frame"]+1),lambda x:x.update(total=True),lambda x:x.update(state="focused")]
            for edit in edits:
                v=copy.deepcopy(page);edit(v);refused(lambda:gui.verify_state_response(active,base,v))
            for fields in (dict(base,generation="1"*32,limit=33),dict(base,generation="1"*32,offset=True),dict(base,generation="1"*32,state="bad"),dict(base,generation="1"*32,role="bad"),dict(base,generation="1"*32,ordinal=False)):
                refused(lambda:gui.validate_state_fields(fields))
            state_cli(root,active,first);assert request(pa,"A",ta,"inspect")==first
            assert request(pa,"A",ta,"action",id="bump",**stamp(first))["ok"];assert query(state="selected")["code"]=="stale-frame";fresh=request(pa,"A",ta,"inspect");assert request(pa,"A",ta,"query-state",state="focused",**stamp(fresh))["total"]==2;assert request(pb,"B",tb,"inspect")==other
            for port,name,token,proc in ((pa,"A",ta,a),(pb,"B",tb,b)):
                frame=request(port,name,token,"inspect");assert request(port,name,token,"close",**stamp(frame))["ok"] and proc.wait(timeout=5)==0
            print("query-state-native-cli-ok instances=2 selected=35 pages=32/3 multiple-focused=2 empty/filters/stale/auth/duplicate/old-op-refusal/CLI/generation=pass no-content-no-mutation")
        finally:
            for proc in children:
                if proc.poll() is None:
                    proc.terminate()
                    try:proc.wait(timeout=2)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()

if __name__=="__main__":main(str(Path(sys.argv[1]).resolve(strict=True)))
