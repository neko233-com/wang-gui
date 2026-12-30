#!/usr/bin/env python3
"""Synthetic native Dev ancestor wire + actual CLI/shared handler; no OS focus."""
import copy
import hmac
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
from VerifyProtocol import launch, request, wire

TOOL=Path(__file__).resolve().parents[2]/"scripts"/"gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_ancestor_tool",TOOL)
gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)


def stamp(frame):return dict(frame=frame["frame"],fingerprint=frame["fingerprint"])

def refused(fn):
    try:fn()
    except gui.Refused:return
    raise AssertionError("expected concrete refusal")


def cli_handler(root,active,frame):
    # The private candidate is not a published Git dependency. Exercise actual
    # CLI command/transport and the exact shared production request handler
    # through an owned synthetic loopback supervisor endpoint. No claim of
    # complete packaged Dev launcher/retention qualification in this test.
    out=gui.private_dir(root/"cli",create=True);secret=gui.private_secret(out/"control-token")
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
                    if not isinstance(auth,str) or not hmac.compare_digest(auth,secret) or op!="ancestors":gui.fail("authentication/operation refused")
                    handled.append(op);answer=gui.ancestor_request(active,req)
                except gui.Refused as e:answer={"ok":False,"code":"refused","message":str(e)}
                except Exception as e:errors.append(type(e).__name__);return
                peer.sendall((json.dumps(answer,separators=(",",":"),ensure_ascii=False)+"\n").encode())
    th=threading.Thread(target=serve,daemon=True);th.start()
    def call(*args,ok=True,generation=None):
        cmd=[sys.executable,str(TOOL),"ancestors","--output-root",str(out),"--generation",generation or active["receipt"]["generation"],"--frame",str(frame["frame"]),"--fingerprint",frame["fingerprint"],*map(str,args)]
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1");p=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=10);v=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and v["ok"] is ok,(p.returncode,v,p.stderr);assert secret not in p.stdout and active["token"] not in p.stdout;return v
    try:
        r=call("--id","chain","--ordinal",70,"--limit",32);assert r["generation"]==active["receipt"]["generation"] and r["nextOffset"]==32 and r["ancestors"][0]["ordinal"]==69
        r=call("--id","chain","--ordinal",70,"--offset",64,"--limit",32);assert [c["ordinal"] for c in r["ancestors"]]==list(range(5,-1,-1))
        r=call("--id","chain","--limit",2,ok=False);assert r["code"]=="ambiguous-target" and r["candidateTotal"]==71
        before=len(handled);assert call("--id","chain","--limit",33,ok=False)["code"]=="refused" and len(handled)==before
        assert call("--id","root-only",ok=False,generation="0"*32)["code"]=="refused"
        assert not errors and len(handled)==4,(errors,handled)
    finally:
        stop.set();listener.close();th.join(timeout=2);assert not th.is_alive()


def main(binary):
    with tempfile.TemporaryDirectory(prefix="wang-ancestor-native-") as tmp:
        root=Path(tmp);children=[]
        try:
            a,pa,ta=launch(binary,root,"A");children.append(a);b,pb,tb=launch(binary,root,"B");children.append(b)
            first=request(pa,"A",ta,"inspect");other=request(pb,"B",tb,"inspect");assert first["ok"] and other["ok"] and len(first["controls"])==73 and "synthetic-label-excluded" in json.dumps(first)
            active={"instance":"A","address":"127.0.0.1:"+str(pa),"token":ta,"receipt":{"generation":"1"*32}}
            def anc(**extra):return request(pa,"A",ta,"ancestors",**stamp(first),**extra)
            base=dict(stamp(first),id="chain",ordinal=70,limit=32)
            page=gui.verify_ancestor_response(active,base,anc(id="chain",ordinal=70,limit=32));assert page["ok"] and page["total"]==70 and page["nextOffset"]==32 and page["target"]["states"]==["enabled","sensitive"]
            full=[]
            for offset in (0,32,64):
                fields=dict(base,offset=offset);r=gui.verify_ancestor_response(active,fields,anc(id="chain",ordinal=70,offset=offset,limit=32));full.extend(c["ordinal"] for c in r["ancestors"]);assert len(r["ancestors"])<=32 and len((json.dumps(r,separators=(",",":"),ensure_ascii=False)+"\n").encode())<=65536
                text=json.dumps(r);assert "synthetic-label-excluded" not in text and "synthetic-context-excluded" not in text and ta not in text
            assert full==list(range(69,-1,-1))
            assert anc(id="root-only")["ancestors"]==[] and anc(id="chain",ordinal=70,offset=70)["nextOffset"]==-1
            assert anc(id="chain",ordinal=70,offset=71)["code"]=="offset-out-of-range"
            amb=gui.verify_ancestor_response(active,dict(stamp(first),id="chain",limit=2),anc(id="chain",limit=2));assert amb["code"]=="ambiguous-target" and amb["candidateTotal"]==71 and amb["candidates"]==[{"id":"chain","ordinal":0},{"id":"chain","ordinal":1}] and amb["truncated"]
            assert anc(id="absent")["code"]=="unknown-target" and anc(id="chain",ordinal=99)["code"]=="unknown-target"
            for bad in ({},{"id":"chain","role":"treeitem"},{"id":"chain","limit":33},{"id":"chain","offset":True},{"id":"chain","x":0},{"id":"chain","value":"x"},{"id":"chain","selectors":[]},{"id":"chain","verified":False}):
                assert anc(**bad)["code"]=="invalid-request",bad
            assert request(pa,"A",ta,"ancestors",id="chain")["code"]=="invalid-request"
            duplicate=(json.dumps(dict(instance="A",token=ta,op="ancestors",id="chain",**stamp(first)),separators=(",",":"))[:-1]+',"\\u0069d":"root-only"}\n').encode();assert wire(pa,duplicate)["code"]=="invalid-request"
            assert request(pb,"B",ta,"ancestors",id="chain",**stamp(other))=={"ok":False,"code":"unauthorized"}
            assert request(pa,"A",ta,"inspect")==first and request(pb,"B",tb,"inspect")==other
            # Independent reply shape/chain/receipt validator negatives.
            edits=[lambda x:x.update(context="private"),lambda x:x["target"].update(label="private"),lambda x:x["ancestors"][0].update(x=0),lambda x:x["ancestors"][0].update(actions=[]),lambda x:x["ancestors"][1].update(parent=None),lambda x:x["ancestors"].__setitem__(1,x["ancestors"][0]),lambda x:x.update(nextOffset=0),lambda x:x.update(frame=first["frame"]+1),lambda x:x.update(offset=True),lambda x:x.update(total=4096),lambda x:x["target"].update(ordinal=69),lambda x:x["ancestors"][0].update(role=[])]
            for edit in edits:
                v=copy.deepcopy(page);edit(v);refused(lambda:gui.verify_ancestor_response(active,base,v))
            for fields in (dict(base,generation="1"*32,limit=33),dict(base,generation="1"*32,offset=True),dict(base,generation="1"*32,role="treeitem"),dict(base,generation="1"*32,ordinal=False)):
                refused(lambda:gui.validate_ancestor_fields(fields))
            # Both raw 64KiB cap and duplicate key decoder are the existing actual CLI wire parser.
            for raw,cap in ((b"x"*65537,65536),(b'{"id":1,"id":2}\n',65536)):
                left,right=socket.socketpair()
                def send_raw():
                    try:left.sendall(raw);left.shutdown(socket.SHUT_WR)
                    except OSError:pass
                writer=threading.Thread(target=send_raw,daemon=True)
                with left,right:
                    writer.start();right.settimeout(2);refused(lambda:gui.read_line(right,cap))
                writer.join(timeout=2);assert not writer.is_alive()
            cli_handler(root,active,first)
            assert request(pa,"A",ta,"inspect")==first
            assert request(pa,"A",ta,"action",id="bump",**stamp(first))["ok"]
            assert anc(id="chain",ordinal=70)["code"]=="stale-frame";fresh=request(pa,"A",ta,"inspect");assert request(pa,"A",ta,"ancestors",id="chain",ordinal=70,**stamp(fresh))["ok"]
            assert request(pb,"B",tb,"inspect")==other
            for port,name,token,proc in ((pa,"A",ta,a),(pb,"B",tb,b)):
                frame=request(port,name,token,"inspect");assert request(port,name,token,"close",**stamp(frame))["ok"] and proc.wait(timeout=5)==0
            print("ancestors-native-cli-ok instances=2 depth=70 pages=32/32/6 ambiguity/stale/auth/duplicate/cap/linkage/CLI/generation=pass no-label-no-context")
        finally:
            for proc in children:
                if proc.poll() is None:
                    proc.terminate()
                    try:proc.wait(timeout=2)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()

if __name__=="__main__":main(str(Path(sys.argv[1]).resolve(strict=True)))
