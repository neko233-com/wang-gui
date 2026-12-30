#!/usr/bin/env python3
"""Owned native synthetic app and actual CLI/shared sequence handler."""
import copy,hmac,json,os,socket,subprocess,sys,tempfile,threading
from pathlib import Path
from VerifyAncestors import gui,TOOL,stamp,refused
from VerifyProtocol import launch,request

def step(target,post="selected",pre="enabled",after=None):
    return {"id":target,"ordinal":0,"before":{"state":pre,"role":"button"},"after":{"id":after or target,"ordinal":0,"state":post,"role":"button"},"expectCode":"ok"}

def check_fields(v,completed,requested,ok):
    assert v["ok"] is ok and v["completedSteps"]==completed and v["requestedSteps"]==requested
    assert len(v["steps"])==(requested if ok else completed+1)
    assert not any(x in json.dumps(v) for x in ("synthetic-sequence-private","coords","value","data","label"))
    return v["steps"][-1]

class Bridge:
    def __init__(self,root,active,host_enabled):
        self.active=active;self.enabled=host_enabled;self.drop=False;self.errors=[];self.handled=0
        self.out=gui.private_dir(root,create=True);self.secret=gui.private_secret(self.out/"control-token")
        self.listener=socket.socket(socket.AF_INET,socket.SOCK_STREAM);self.listener.bind(("127.0.0.1",0));self.listener.listen(4);self.listener.settimeout(.1)
        self.address="127.0.0.1:"+str(self.listener.getsockname()[1])
        gui.atomic_json(self.out/"control.json",{"schema":gui.SCHEMA,"address":self.address,"instance":active["instance"]})
        self.stop=threading.Event();self.thread=threading.Thread(target=self.serve,daemon=True);self.thread.start()
    def serve(self):
        while not self.stop.is_set():
            try:peer,_=self.listener.accept()
            except socket.timeout:continue
            except OSError:return
            with peer:
                peer.settimeout(3)
                try:
                    req=gui.read_line(peer,4096);auth=req.pop("token","");op=req.pop("op","")
                    if not isinstance(auth,str) or not hmac.compare_digest(auth,self.secret) or op!="test-sequence":gui.fail("authentication refused")
                    self.handled+=1
                    if self.drop:self.drop=False;continue
                    result=gui.test_sequence_request(self.active,req,self.enabled)
                except gui.Refused as e:result={"ok":False,"code":"refused","message":str(e)}
                except Exception as e:self.errors.append(type(e).__name__);return
                result["schema"]=gui.SCHEMA
                peer.sendall((json.dumps(result,separators=(",",":"))+"\n").encode())
    def call(self,frame,steps,ok=True,generation=None,raw=None):
        argv=[sys.executable,str(TOOL),"test-sequence","--output-root",str(self.out),"--generation",generation or self.active["receipt"]["generation"],"--frame",str(frame["frame"]),"--fingerprint",frame["fingerprint"]]
        p=subprocess.run(argv,input=raw if raw is not None else json.dumps(steps,separators=(",",":")).encode(),env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,timeout=15)
        v=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and v["ok"] is ok,(p.returncode,v,p.stderr)
        assert self.secret.encode() not in p.stdout and self.active["token"].encode() not in p.stdout
        return v
    def close(self):
        self.stop.set();self.listener.close();self.thread.join(timeout=2);assert not self.thread.is_alive() and not self.errors

def main(binary):
    with tempfile.TemporaryDirectory(prefix="wang-sequence-native-") as tmp:
        root=Path(tmp);children=[];bridges=[]
        try:
            a,pa,ta=launch(binary,root,"A");children.append(a);b,pb,tb=launch(binary,root,"B");children.append(b)
            def active(name,port,token,generation):
                ready=json.loads((root/name/"ready.json").read_text());assert ready["instance"]==name
                return {"instance":name,"address":"127.0.0.1:"+str(port),"token":token,"receipt":{"generation":generation},"testSequences":ready.get("testSequences") is True}
            aa=active("A",pa,ta,"1"*32);bb=active("B",pb,tb,"2"*32);assert aa["testSequences"] is True and bb["testSequences"] is False
            bridge=Bridge(root/"a-cli",aa,False);bridges.append(bridge);other=Bridge(root/"b-cli",bb,True);bridges.append(other)
            def inspect():return request(pa,"A",ta,"inspect")
            initial=inspect();empty=request(pb,"B",tb,"inspect");assert initial["context"].endswith("0/0/0/0")
            assert bridge.call(initial,[step("first")],ok=False)["code"]=="refused" and inspect()==initial
            assert other.call(empty,[step("first")],ok=False)["code"]=="refused" and request(pb,"B",tb,"inspect")==empty
            bridge.enabled=True
            before_count=bridge.handled;invalid=[step("first"),dict(step("second"),expectCode="other")]
            assert bridge.call(initial,invalid,ok=False)["code"]=="refused" and bridge.handled==before_count and inspect()==initial
            # Bypass only the CLI parser to verify server whole-plan admission.
            raw=gui.rpc(bridge.address,{"token":bridge.secret,"op":"test-sequence","generation":"1"*32,**stamp(initial),"steps":invalid},3)
            assert raw["code"]=="refused" and inspect()==initial
            assert bridge.call(initial,[step("first")]*5,ok=False)["code"]=="refused"
            assert bridge.call(initial,[],ok=False)["code"]=="refused"
            assert bridge.call(initial,[],ok=False,raw=b'[{"id":"first","id":"second"}]')["code"]=="refused"
            assert bridge.call(initial,[step("first")],ok=False,generation="0"*32)["code"]=="refused" and inspect()==initial
            plan=[step("first"),step("second")];positive=bridge.call(initial,plan);last=check_fields(positive,2,2,True)
            assert last["dispatchAttempted"] and last["replyAcknowledged"] and last["afterFrame"]==3
            fresh=inspect();assert fresh["frame"]==3 and fresh["context"].endswith("1/1/0/0")
            stale=bridge.call(initial,[step("third")],ok=False);last=check_fields(stale,0,1,False);assert last["outcome"]=="pre-stale-frame" and not last["dispatchAttempted"] and inspect()==fresh
            # Second step dispatches and acknowledges, but postcondition fails;
            # third step is never dispatched (exact internal counters).
            mid=bridge.call(fresh,[step("third"),step("first"),step("second")],ok=False)
            last=check_fields(mid,1,3,False);assert last["outcome"]=="post-state-mismatch" and last["dispatchAttempted"] and last["replyAcknowledged"]
            after=inspect();assert after["frame"]==5 and after["context"].endswith("2/1/1/0")
            pre=bridge.call(after,[step("first",pre="selected"),step("second")],ok=False);last=check_fields(pre,0,2,False);assert last["outcome"]=="pre-state-mismatch" and not last["dispatchAttempted"] and inspect()==after
            blocked=bridge.call(after,[step("blocked",pre="disabled"),step("second")],ok=False);last=check_fields(blocked,0,2,False);assert last["outcome"]=="action-refused" and last["dispatchAttempted"] and not last["replyAcknowledged"] and inspect()==after
            timeout=bridge.call(after,[step("stall"),step("second")],ok=False);last=check_fields(timeout,0,2,False);assert last["outcome"]=="dispatch-unknown" and last["dispatchAttempted"] and not last["replyAcknowledged"]
            now=inspect();assert now["frame"]==6 and now["context"].endswith("2/1/1/1")
            bridge.drop=True;lost=bridge.call(now,[step("second")],ok=False);assert lost["code"]=="sequence-transport-unknown" and lost["dispatchMayHaveOccurred"] and inspect()==now
            fields={"generation":"1"*32,**stamp(initial),"steps":plan}
            for edit in (lambda v:v.update(data="private"),lambda v:v["steps"][0].update(replyAcknowledged=False),lambda v:v["steps"][1].update(beforeFrame=1),lambda v:v["steps"][0].update(afterFrame=1),lambda v:v.update(completedSteps=1),lambda v:v.update(lastAcknowledgedFrame=9),lambda v:v["steps"][0].update(outcome="dispatch-unknown"),lambda v:v["steps"][0].update(step=True)):
                v=copy.deepcopy(positive);edit(v);refused(lambda:gui.verify_test_sequence_receipt(fields,"A",v))
            assert request(pb,"B",tb,"inspect")==empty
            for port,name,token,proc in ((pa,"A",ta,a),(pb,"B",tb,b)):
                frame=request(port,name,token,"inspect");assert request(port,name,token,"close",**stamp(frame))["ok"] and proc.wait(timeout=5)==0
            print("test-sequence-native-cli-ok max4 dual-opt-in whole-plan/stale/pre/mid-post/disabled/abort/unknown no-later-effect no-content")
        finally:
            for bridge in bridges:bridge.close()
            for proc in children:
                if proc.poll() is None:proc.terminate();proc.wait(timeout=5)
if __name__=="__main__":main(sys.argv[1])
