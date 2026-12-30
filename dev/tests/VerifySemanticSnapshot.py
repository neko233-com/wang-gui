#!/usr/bin/env python3
"""Own native compact whole semantic snapshot and actual CLI shared handler."""
import copy,hmac,json,os,socket,subprocess,sys,tempfile,threading
from pathlib import Path
from VerifyAncestors import gui,TOOL,stamp,refused
from VerifyProtocol import launch,request,wire

def compact(row):return {k:row[k] for k in ("id","ordinal","role","states","parent")}

def check_cli(root,active,frame):
    out=gui.private_dir(root/"snapshot-cli",create=True);secret=gui.private_secret(out/"control-token")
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
                    if not isinstance(auth,str) or not hmac.compare_digest(auth,secret) or op!="semantic-snapshot":gui.fail("authentication/operation refused")
                    handled.append(op);answer=gui.snapshot_request(active,req)
                except gui.Refused as e:answer={"ok":False,"code":"refused","message":str(e)}
                except Exception as e:errors.append(type(e).__name__);return
                peer.sendall((json.dumps(answer,separators=(",",":"))+"\n").encode())
    th=threading.Thread(target=serve,daemon=True);th.start()
    def call(*args,ok=True,generation=None):
        cmd=[sys.executable,str(TOOL),"semantic-snapshot","--output-root",str(out),"--generation",generation or active["receipt"]["generation"],"--frame",str(frame["frame"]),"--fingerprint",frame["fingerprint"],*map(str,args)]
        p=subprocess.run(cmd,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,text=True,timeout=10);v=json.loads(p.stdout)
        assert p.returncode==(0 if ok else 1) and v["ok"] is ok,(p.returncode,v,p.stderr)
        assert secret not in p.stdout and active["token"] not in p.stdout;return v
    try:
        outrows=[]
        for offset in (0,32,64):
            r=call("--offset",offset);assert r["total"]==72 and r["generation"]==active["receipt"]["generation"];outrows.extend(r["controls"])
        assert outrows==[compact(c) for c in frame["controls"]]
        before=len(handled);assert call("--limit",33,ok=False)["code"]=="refused" and len(handled)==before
        assert call(ok=False,generation="0"*32)["code"]=="refused";assert not errors and len(handled)==4
    finally:
        stop.set();listener.close();th.join(timeout=2);assert not th.is_alive()

def main(binary):
    with tempfile.TemporaryDirectory(prefix="wang-snapshot-native-") as tmp:
        root=Path(tmp);children=[]
        try:
            a,pa,ta=launch(binary,root,"A");children.append(a);b,pb,tb=launch(binary,root,"B");children.append(b)
            initial=request(pa,"A",ta,"inspect");other=request(pb,"B",tb,"inspect");assert len(initial["controls"])==72 and other["controls"]==[]
            active={"instance":"A","address":"127.0.0.1:"+str(pa),"token":ta,"receipt":{"generation":"1"*32}}
            def query(frame,**extra):
                fields=dict(stamp(frame),**extra);return gui.verify_snapshot_response(active,fields,request(pa,"A",ta,"semantic-snapshot",**fields))
            expected=[compact(c) for c in initial["controls"]];full=[]
            for offset,count,nxt in ((0,32,32),(32,32,64),(64,8,-1)):
                r=query(initial,offset=offset,limit=32);assert r["total"]==72 and len(r["controls"])==count and r["nextOffset"]==nxt;full.extend(r["controls"])
                text=json.dumps(r);assert "synthetic-state" not in text and ta not in text and all(set(c)=={"id","ordinal","role","states","parent"} for c in r["controls"])
            assert full==expected and len({(c["id"],c["ordinal"]) for c in full})==72
            assert full[0]["id"]=="root" and [(c["id"],c["ordinal"]) for c in full[1:-1]]==[("row",i) for i in range(70)] and full[-1]["id"]=="bump"
            assert all(c["parent"]=={"id":"root","ordinal":0} for c in full[1:-1])
            assert query(initial,offset=72)["controls"]==[] and query(initial,offset=73)["code"]=="offset-out-of-range"
            assert query(initial,offset=31,limit=1)["controls"]==expected[31:32]
            other_active={"instance":"B"};zero=gui.verify_snapshot_response(other_active,stamp(other),request(pb,"B",tb,"semantic-snapshot",**stamp(other)));assert zero["total"]==0 and zero["controls"]==[] and zero["nextOffset"]==-1
            assert request(pb,"B",ta,"semantic-snapshot",**stamp(other))=={"ok":False,"code":"unauthorized"}
            for extra in ({"id":"row"},{"ordinal":0},{"role":"button"},{"state":"enabled"},{"x":0},{"y":0},{"value":"private"},{"action":"activate"},{"verified":False},{"selectors":[]},{"after":0},{"through":1},{"offset":True},{"offset":-1},{"limit":33}):
                assert request(pa,"A",ta,"semantic-snapshot",**stamp(initial),**extra)["code"]=="invalid-request",extra
            assert request(pa,"A",ta,"semantic-snapshot")["code"]=="invalid-request"
            dup=(json.dumps(dict(instance="A",token=ta,op="semantic-snapshot",offset=0,**stamp(initial)),separators=(",",":"))[:-1]+',"\\u006fffset":1}\n').encode()
            assert wire(pa,dup)["code"]=="invalid-request"
            page=query(initial);fields=stamp(initial)
            for edit in (lambda v:v.update(context="private"),lambda v:v["controls"][0].update(label="private"),lambda v:v["controls"][0].update(x=0),lambda v:v["controls"][0].update(actions=[]),lambda v:v["controls"][0].update(value="private"),lambda v:v["controls"][0].update(parent={"id":"root","ordinal":0}),lambda v:v["controls"].__setitem__(1,v["controls"][0]),lambda v:v.update(nextOffset=1),lambda v:v.update(budgetLimited=True),lambda v:v.update(total=True),lambda v:v.update(frame=2),lambda v:v["controls"].pop()):
                v=copy.deepcopy(page);edit(v);refused(lambda:gui.verify_snapshot_response(active,fields,v))
            check_cli(root,active,initial);assert query(initial)==page and request(pa,"A",ta,"inspect")==initial
            assert request(pa,"A",ta,"action",id="bump",**stamp(initial))["ok"];fresh=request(pa,"A",ta,"inspect");assert query(initial,offset=32)["code"]=="stale-frame" and query(fresh)["controls"]==expected[:32]
            assert request(pb,"B",tb,"inspect")==other
            for port,name,token,proc in ((pa,"A",ta,a),(pb,"B",tb,b)):
                frame=request(port,name,token,"inspect");assert request(port,name,token,"close",**stamp(frame))["ok"] and proc.wait(timeout=5)==0
            print("semantic-snapshot-native-cli-ok total=72 pages=32/32/8 empty/paint-order/duplicate-ID-ordinal/parent/stale/auth/shape/CLI/no-mutation")
        finally:
            for proc in children:
                if proc.poll() is None:proc.terminate();proc.wait(timeout=5)
if __name__=="__main__":main(sys.argv[1])
