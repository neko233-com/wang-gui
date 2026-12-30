#!/usr/bin/env python3
"""Actual native own Dev hit query and actual CLI per-command handler probe."""
import copy
import hmac
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
from VerifyAncestors import gui, TOOL, stamp, refused
from VerifyProtocol import launch, request, wire


def hit_cli(root,active,frame):
    # Same production hit_request as the supervisor, with private synthetic
    # loopback endpoint while unpublished candidate cannot be Git-installed.
    out=gui.private_dir(root/"hit-cli",create=True);secret=gui.private_secret(out/"control-token")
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
                    if not isinstance(auth,str) or not hmac.compare_digest(auth,secret) or op!="hit":gui.fail("authentication/operation refused")
                    handled.append(op);answer=gui.hit_request(active,req)
                except gui.Refused as e:answer={"ok":False,"code":"refused","message":str(e)}
                except Exception as e:errors.append(type(e).__name__);return
                peer.sendall((json.dumps(answer,separators=(",",":"),ensure_ascii=False)+"\n").encode())
    th=threading.Thread(target=serve,daemon=True);th.start()
    def call(x,y,ok=True,generation=None):
        cmd=[sys.executable,str(TOOL),"hit","--output-root",str(out),"--generation",generation or active["receipt"]["generation"],"--frame",str(frame["frame"]),"--fingerprint",frame["fingerprint"],"--x",str(x),"--y",str(y)]
        p=subprocess.run(cmd,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,text=True,timeout=10);v=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and v["ok"] is ok,(p.returncode,v,p.stderr);assert secret not in p.stdout and active["token"] not in p.stdout;return v
    try:
        r=call(3,3);assert r["generation"]==active["receipt"]["generation"] and r["hit"]["id"]=="label"
        assert call(9,9)["hit"] is None;assert call(10,0,ok=False)["code"]=="outside-surface"
        before=len(handled);assert call(-1,0,ok=False)["code"]=="refused" and len(handled)==before
        assert call(1,1,ok=False,generation="0"*32)["code"]=="refused";assert not errors and len(handled)==4,(errors,handled)
    finally:
        stop.set();listener.close();th.join(timeout=2);assert not th.is_alive()


def main(binary):
    with tempfile.TemporaryDirectory(prefix="wang-hit-native-") as tmp:
        root=Path(tmp);children=[]
        try:
            a,pa,ta=launch(binary,root,"A");children.append(a);b,pb,tb=launch(binary,root,"B");children.append(b)
            first=request(pa,"A",ta,"inspect");other=request(pb,"B",tb,"inspect");assert first["ok"] and other["ok"] and len(first["controls"])==7
            active={"instance":"A","address":"127.0.0.1:"+str(pa),"token":ta,"receipt":{"generation":"1"*32}}
            def hit(**extra):return request(pa,"A",ta,"hit",**stamp(first),**extra)
            expected=[(0,0,"surface",0),(1,1,"under",0),(2,2,"disabled",0),(3,3,"label",0),(4,4,"label",0),(5,4,"surface",0),(6,1,"duplicate",0),(6,3,"duplicate",1),(7,3,"surface",0),(8,0,"bump",0),(8,8,None,None),(9,9,None,None)]
            for x,y,id_,ordinal in expected:
                r=gui.verify_hit_response(active,dict(stamp(first),x=x,y=y),hit(x=x,y=y));assert r["ok"] and r["rowLimit"]==1 and r["byteLimit"]==65536
                if id_ is None:assert r["hit"] is None
                else:
                    row=r["hit"];assert (row["id"],row["ordinal"])==(id_,ordinal) and row.keys()=={"id","ordinal","role","states","parent"}
                    if id_=="disabled":assert row["role"]=="button" and row["states"]==["disabled"] and row["parent"]=={"id":"under","ordinal":0}
                    if id_=="label":assert row["role"]=="label" and row["states"]==["readonly"] and row["parent"]=={"id":"under","ordinal":0}
                text=json.dumps(r);assert "synthetic-hit-label-excluded" not in text and "synthetic-hit-context-excluded" not in text and ta not in text
            for x,y in ((-1,0),(0,-1),(10,0),(0,10),(9223372036854775807,0)):
                assert hit(x=x,y=y)["code"]=="outside-surface"
            for bad in ({},{"x":1},{"x":True,"y":1},{"x":1.5,"y":1},{"x":1,"y":1,"id":"under"},{"x":1,"y":1,"ordinal":0},{"x":1,"y":1,"offset":0},{"x":1,"y":1,"role":"button"},{"x":1,"y":1,"value":"x"},{"x":1,"y":1,"action":"activate"},{"x":1,"y":1,"selectors":[]}):assert hit(**bad)["code"]=="invalid-request",bad
            assert request(pa,"A",ta,"hit",x=1,y=1)["code"]=="invalid-request"
            duplicate=(json.dumps(dict(instance="A",token=ta,op="hit",x=1,y=1,**stamp(first)),separators=(",",":"))[:-1]+',"\\u0078":9}\n').encode();assert wire(pa,duplicate)["code"]=="invalid-request"
            assert request(pb,"B",ta,"hit",x=1,y=1,**stamp(other))=={"ok":False,"code":"unauthorized"}
            assert request(pa,"A",ta,"inspect")==first and request(pb,"B",tb,"inspect")==other
            base=dict(stamp(first),x=3,y=3);row=hit(x=3,y=3)
            edits=[lambda x:x.update(context="private"),lambda x:x.update(x=3),lambda x:x["hit"].update(label="private"),lambda x:x["hit"].update(actions=[]),lambda x:x["hit"].update(value="private"),lambda x:x["hit"].update(parent={"id":"label","ordinal":0}),lambda x:x["hit"].update(ordinal=True),lambda x:x.update(frame=first["frame"]+1),lambda x:x.update(rowLimit=2),lambda x:x.update(hit=[]),lambda x:x.update(byteLimit=65537)]
            for edit in edits:
                v=copy.deepcopy(row);edit(v);refused(lambda:gui.verify_hit_response(active,base,v))
            for fields in (dict(base,generation="1"*32,x=-1),dict(base,generation="1"*32,x=True),dict(base,generation="1"*32,y=1.5),dict(base,generation="1"*32,id="under"),dict(base,generation="1"*32,x=16384)):
                refused(lambda:gui.validate_hit_fields(fields))
            hit_cli(root,active,first);assert request(pa,"A",ta,"inspect")==first
            assert request(pa,"A",ta,"action",id="bump",**stamp(first))["ok"]
            assert hit(x=3,y=3)["code"]=="stale-frame";fresh=request(pa,"A",ta,"inspect");assert request(pa,"A",ta,"hit",x=3,y=3,**stamp(fresh))["hit"]["id"]=="label";assert request(pb,"B",tb,"inspect")==other
            for port,name,token,proc in ((pa,"A",ta,a),(pb,"B",tb,b)):
                frame=request(port,name,token,"inspect");assert request(port,name,token,"close",**stamp(frame))["ok"] and proc.wait(timeout=5)==0
            print("hit-native-cli-ok instances=2 points=12 topmost-disabled-label half-open miss duplicate-ordinal stale/auth/duplicate/shape/CLI/generation=pass no-mutation-no-content")
        finally:
            for proc in children:
                if proc.poll() is None:
                    proc.terminate()
                    try:proc.wait(timeout=2)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()

if __name__=="__main__":main(str(Path(sys.argv[1]).resolve(strict=True)))
