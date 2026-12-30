#!/usr/bin/env python3
"""Own native loopback receipt witness; no physical capture or content."""
import copy,hmac,json,os,socket,subprocess,sys,tempfile,threading
from pathlib import Path
from VerifyAncestors import gui,TOOL,stamp,refused
from VerifyProtocol import launch,request,wire

def check_cli(root,active,frame,first,latest):
    out=gui.private_dir(root/"event-cli",create=True);secret=gui.private_secret(out/"control-token")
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
                    if not isinstance(auth,str) or not hmac.compare_digest(auth,secret) or op!="events":gui.fail("authentication/operation refused")
                    handled.append(op);answer=gui.event_request(active,req)
                except gui.Refused as e:answer={"ok":False,"code":"refused","message":str(e)}
                except Exception as e:errors.append(type(e).__name__);return
                peer.sendall((json.dumps(answer,separators=(",",":"))+"\n").encode())
    th=threading.Thread(target=serve,daemon=True);th.start()
    def call(*args,ok=True,generation=None):
        cmd=[sys.executable,str(TOOL),"events","--output-root",str(out),"--generation",generation or active["receipt"]["generation"],"--frame",str(frame["frame"]),"--fingerprint",frame["fingerprint"],*map(str,args)]
        p=subprocess.run(cmd,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,text=True,timeout=10);v=json.loads(p.stdout)
        assert p.returncode==(0 if ok else 1) and v["ok"] is ok,(p.returncode,v,p.stderr)
        assert secret not in p.stdout and active["token"] not in p.stdout;return v
    try:
        gap=call(ok=False);assert gap["code"]=="event-gap" and gap["firstSequence"]==first
        p=call("--after",first-1,"--limit",32);assert p["through"]==latest and p["nextAfter"]==first+31
        r=call("--after",p["nextAfter"],"--through",p["through"]);assert r["nextAfter"]==-1 and r["events"][-1]["sequence"]==latest
        before=len(handled);assert call("--limit",33,ok=False)["code"]=="refused" and len(handled)==before
        assert call("--after",first-1,ok=False,generation="0"*32)["code"]=="refused";assert not errors and len(handled)==4
    finally:
        stop.set();listener.close();th.join(timeout=2);assert not th.is_alive()

def main(binary):
    with tempfile.TemporaryDirectory(prefix="wang-event-native-") as tmp:
        root=Path(tmp);children=[]
        try:
            a,pa,ta=launch(binary,root,"A");children.append(a);b,pb,tb=launch(binary,root,"B");children.append(b)
            initial=request(pa,"A",ta,"inspect");other=request(pb,"B",tb,"inspect")
            active={"instance":"A","address":"127.0.0.1:"+str(pa),"token":ta,"receipt":{"generation":"1"*32}}
            def read(frame,**extra):
                fields=dict(stamp(frame),**extra);return gui.verify_event_response(active,fields,request(pa,"A",ta,"events",**fields))
            def tuples(page):return [(r["sequence"],r["revision"],r["kind"],r["outcome"]) for r in page["events"]]
            p=read(initial);assert tuples(p)==[(1,1,"publication","advanced")] and read(initial)==p and request(pa,"A",ta,"inspect")==initial
            assert request(pb,"B",tb,"events",**stamp(other))["code"]=="events-unavailable"
            assert request(pb,"B",ta,"events",**stamp(other))=={"ok":False,"code":"unauthorized"}
            for invalid in ({"limit":33},{"after":-1},{"after":True},{"through":9007199254740991},{"id":"private"},{"x":0},{"offset":0},{"value":"private"},{"verified":False},{"state":"selected"},{"selectors":[]}):
                assert request(pa,"A",ta,"events",**stamp(initial),**invalid)["code"]=="invalid-request",invalid
            assert request(pa,"A",ta,"events",after=1)["code"]=="invalid-request"
            assert read(initial,after=2)["code"]=="event-cursor-invalid"
            for op,extra in (("query",{}),("inspect",{}),("hit",{"x":0,"y":0}),("ancestors",{"id":"synthetic-bump-private"}),("query-state",{"state":"enabled"}),("action",{"id":"synthetic-bump-private"}),("capture",{}),("close",{}),("query-batch",{"selectors":[{"op":"query","id":"synthetic-bump-private"}]})):
                assert request(pa,"A",ta,op,after=0,**stamp(initial),**extra)["code"]=="invalid-request",op
            dup=(json.dumps(dict(instance="A",token=ta,op="events",after=0,**stamp(initial)),separators=(",",":"))[:-1]+',"\\u0061fter":0}\n').encode();assert wire(pa,dup)["code"]=="invalid-request"
            assert read(initial)==p
            # Synthetic refused capture: no pixels or actual capture.
            assert request(pa,"A",ta,"capture",**stamp(initial))["code"]=="synthetic-no-capture"
            page=read(initial,limit=2);assert page["through"]==3 and page["nextAfter"]==2 and tuples(page)==[(1,1,"publication","advanced"),(2,1,"capture","admitted")]
            assert request(pa,"A",ta,"capture",**stamp(initial))["code"]=="synthetic-no-capture"
            assert tuples(read(initial,after=2,through=3))==[(3,1,"capture","queued-error")]
            assert tuples(read(initial,after=3))==[(4,1,"capture","admitted"),(5,1,"capture","queued-error")]
            assert request(pa,"A",ta,"action",id="synthetic-bump-private",**stamp(initial))["ok"];f2=request(pa,"A",ta,"inspect");assert read(initial)["code"]=="stale-frame"
            assert tuples(read(f2,after=5))==[(6,1,"action","admitted"),(7,2,"publication","advanced"),(8,1,"action","queued-ok")]
            assert not request(pa,"A",ta,"action",id="synthetic-error-private",**stamp(f2))["ok"];f3=request(pa,"A",ta,"inspect")
            assert tuples(read(f3,after=8))==[(9,2,"action","admitted"),(10,3,"publication","advanced"),(11,2,"action","queued-error")]
            raw=json.dumps(dict(instance="A",token=ta,op="action",id="synthetic-stall-private",**stamp(f3)),separators=(",",":")).encode()+b"\n"
            with socket.create_connection(("127.0.0.1",pa),timeout=4) as sock:
                sock.settimeout(4);sock.sendall(raw);assert sock.recv(1)==b""
            f4=request(pa,"A",ta,"inspect");assert tuples(read(f4,after=11))==[(12,3,"action","admitted"),(13,4,"publication","advanced"),(14,3,"action","aborted")]
            assert request(pa,"A",ta,"action",id="synthetic-fill-private",**stamp(f4))["ok"];f74=request(pa,"A",ta,"inspect");assert f74["frame"]==74
            gap=read(f74);assert gap["code"]=="event-gap" and gap["firstSequence"]==23 and gap["latestSequence"]==86
            head=read(f74,after=22,limit=32);tail=read(f74,after=54,through=86);assert head["nextAfter"]==54 and tail["nextAfter"]==-1
            expected=[(seq,seq-11,"publication","advanced") for seq in range(23,86)]+[(86,4,"action","queued-ok")]
            assert tuples(head)+tuples(tail)==expected and read(f74,after=22)==head
            for response in (head,tail,gap):
                text=json.dumps(response);assert not any(x in text for x in ("synthetic-",ta,"label","context","value","timestamp"))
            base=dict(stamp(f74),after=22,limit=32)
            for edit in (lambda v:v.update(context="private"),lambda v:v["events"][0].update(id="private"),lambda v:v["events"][0].update(sequence=True),lambda v:v["events"][0].update(kind="action",outcome="advanced"),lambda v:v["events"][0].update(revision=75),lambda v:v.update(nextAfter=1),lambda v:v.update(firstSequence=22),lambda v:v.update(through=85),lambda v:v["events"].pop()):
                v=copy.deepcopy(head);edit(v);refused(lambda:gui.verify_event_response(active,base,v))
            check_cli(root,active,f74,23,86)
            assert read(f74,after=22)==head and request(pb,"B",tb,"inspect")==other
            for port,name,token,proc in ((pa,"A",ta,a),(pb,"B",tb,b)):
                frame=request(port,name,token,"inspect");assert request(port,name,token,"close",**stamp(frame))["ok"] and proc.wait(timeout=5)==0
            print("event-receipts-native-cli-ok ring=64 first=23 latest=86 pages=32/32 opt-in/unauthorized/stale/abort/queued-error/eviction/no-query-mutation pass")
        finally:
            for proc in children:
                if proc.poll() is None:proc.terminate();proc.wait(timeout=5)

if __name__=="__main__":main(sys.argv[1])
