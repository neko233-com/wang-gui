#!/usr/bin/env python3
"""Exact synthetic native app-local toggle sequence and actual CLI/shared handler."""
import copy,hmac,json,os,socket,subprocess,sys,tempfile,threading
from pathlib import Path
from VerifyAncestors import gui,TOOL,stamp,refused
from VerifyProtocol import launch,request


def step(identity,before="unchecked",after="checked"):
    return {"id":identity,"ordinal":0,"before":before,"after":after}


class Bridge:
    # This test-only loopback bridge dispatches the exact production handler.
    # It is not an independently packaged supervisor or an OS input system.
    def __init__(self,root,active,host_enabled):
        self.active=active;self.enabled=host_enabled;self.drop=False;self.errors=[];self.handled=0
        self.out=gui.private_dir(root,create=True);self.secret=gui.private_secret(self.out/"control-token")
        self.listener=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        self.listener.bind(("127.0.0.1",0));self.listener.listen(4);self.listener.settimeout(.1)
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
                    if not isinstance(auth,str) or not hmac.compare_digest(auth,self.secret) or op!="toggle-test-sequence":gui.fail("authentication refused")
                    self.handled+=1
                    if self.drop:self.drop=False;continue
                    result=gui.toggle_test_sequence_request(self.active,req,self.enabled)
                except gui.Refused as exc:result={"ok":False,"code":"refused","message":str(exc)}
                except Exception as exc:self.errors.append(type(exc).__name__);return
                result["schema"]=gui.SCHEMA
                peer.sendall((json.dumps(result,separators=(",",":"))+"\n").encode())

    def call(self,frame,steps,ok=True,generation=None,raw=None):
        argv=[sys.executable,str(TOOL),"toggle-test-sequence","--output-root",str(self.out),"--generation",generation or self.active["receipt"]["generation"],"--frame",str(frame["frame"]),"--fingerprint",frame["fingerprint"]]
        p=subprocess.run(argv,input=raw if raw is not None else json.dumps(steps,separators=(",",":")).encode(),env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,timeout=15)
        v=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and v["ok"] is ok and p.stderr==b"", (p.returncode,v,p.stderr)
        assert self.secret.encode() not in p.stdout and self.active["token"].encode() not in p.stdout
        assert b"synthetic-toggle-private" not in p.stdout and b'"id"' not in p.stdout and b'"value"' not in p.stdout and b'"data"' not in p.stdout and b'"label"' not in p.stdout
        return v

    def close(self):
        self.stop.set();self.listener.close();self.thread.join(timeout=2)
        assert not self.thread.is_alive() and not self.errors


def last(v,completed,requested,ok):
    assert v["sequenceKind"]=="toggle" and v["ok"] is ok and v["completedSteps"]==completed and v["requestedSteps"]==requested
    return v["steps"][-1]


def main(binary):
    with tempfile.TemporaryDirectory(prefix="wang-toggle-sequence-native-") as tmp:
        root=Path(tmp);children=[];bridges=[]
        try:
            a,pa,ta=launch(binary,root,"A");children.append(a);b,pb,tb=launch(binary,root,"B");children.append(b)
            def active(name,port,token,generation):
                ready=json.loads((root/name/"ready.json").read_text());assert ready["instance"]==name
                return {"instance":name,"address":"127.0.0.1:"+str(port),"token":token,"receipt":{"generation":generation},"testSequences":ready.get("testSequences") is True,"toggleTestSequences":ready.get("toggleTestSequences") is True}
            aa=active("A",pa,ta,"1"*32);bb=active("B",pb,tb,"2"*32)
            assert aa["toggleTestSequences"] is True and bb["testSequences"] is True and bb["toggleTestSequences"] is False
            bridge=Bridge(root/"a-cli",aa,False);bridges.append(bridge);other=Bridge(root/"b-cli",bb,True);bridges.append(other)
            def inspect():return request(pa,"A",ta,"inspect")
            initial=inspect();empty=request(pb,"B",tb,"inspect");assert initial["context"].endswith("0/0/0/0")
            assert bridge.call(initial,[step("first")],ok=False)["code"]=="refused" and inspect()==initial
            assert other.call(empty,[step("first")],ok=False)["code"]=="refused" and request(pb,"B",tb,"inspect")==empty
            bridge.enabled=True
            before_count=bridge.handled
            invalid=[step("first"),{**step("second"),"action":"set-text"}]
            for bad in (invalid,[step("first","checked","checked")],[step("first")]*5,[],[{**step("first"),"ordinal":True}],[{**step("first"),"value":"not allowed"}]):
                assert bridge.call(initial,bad,ok=False)["code"]=="refused"
            assert bridge.call(initial,[],ok=False,raw=b'[{"id":"first","id":"second"}]')["code"]=="refused"
            assert bridge.handled==before_count and inspect()==initial
            raw=gui.rpc(bridge.address,{"token":bridge.secret,"op":"toggle-test-sequence","generation":"1"*32,**stamp(initial),"steps":invalid},3)
            assert raw["code"]=="refused" and inspect()==initial
            assert bridge.call(initial,[step("first")],ok=False,generation="0"*32)["code"]=="refused" and inspect()==initial
            # The old sequence still issues activation only, not toggle,
            # even for a checkbox and a valid explicit opposite predicate.
            old={"generation":"1"*32,**stamp(initial),"steps":[{"id":"first","ordinal":0,"before":{"state":"unchecked","role":"checkbox"},"after":{"id":"first","ordinal":0,"state":"checked","role":"checkbox"},"expectCode":"ok"}]}
            old_result=gui.test_sequence_request(aa,old,True)
            assert old_result["steps"][0]["outcome"]=="action-refused" and "sequenceKind" not in old_result and inspect()==initial
            plan=[step("first"),step("second")]
            positive=bridge.call(initial,plan);row=last(positive,2,2,True)
            assert row["dispatchAttempted"] and row["replyAcknowledged"] and row["afterFrame"]==3
            fresh=inspect();assert fresh["frame"]==3 and fresh["context"].endswith("1/1/0/0")
            stale=bridge.call(initial,[step("first")],ok=False);row=last(stale,0,1,False)
            assert row["outcome"]=="pre-stale-frame" and not row["dispatchAttempted"] and inspect()==fresh
            mismatch=bridge.call(fresh,[step("first")],ok=False);row=last(mismatch,0,1,False)
            assert row["outcome"]=="pre-state-mismatch" and not row["dispatchAttempted"] and inspect()==fresh
            sensitive=bridge.call(fresh,[step("sensitive")],ok=False);row=last(sensitive,0,1,False)
            assert row["outcome"]=="pre-state-mismatch" and not row["dispatchAttempted"] and inspect()==fresh
            unavailable=bridge.call(fresh,[step("unavailable")],ok=False);row=last(unavailable,0,1,False)
            assert row["outcome"]=="action-refused" and row["dispatchAttempted"] and not row["replyAcknowledged"] and inspect()==fresh
            mid=bridge.call(fresh,[step("first","checked","unchecked"),step("unchanged"),step("second","checked","unchecked")],ok=False)
            row=last(mid,1,3,False);assert row["outcome"]=="post-state-mismatch" and row["replyAcknowledged"]
            after=inspect();assert after["frame"]==5 and after["context"].endswith("2/1/0/1")
            lost=bridge.call(after,[step("stall"),step("second","checked","unchecked")],ok=False);row=last(lost,0,2,False)
            assert row["outcome"]=="dispatch-unknown" and row["dispatchAttempted"] and not row["replyAcknowledged"]
            now=inspect();assert now["frame"]==6 and now["context"].endswith("2/1/1/1")
            bridge.drop=True;unknown=bridge.call(now,[step("second","checked","unchecked")],ok=False)
            assert unknown=={"ok":False,"code":"toggle-sequence-transport-unknown","dispatchMayHaveOccurred":True,"schema":gui.SCHEMA} and inspect()==now
            fields={"generation":"1"*32,**stamp(initial),"steps":plan}
            refused(lambda:gui.validate_test_sequence_fields(fields))
            refused(lambda:gui.verify_test_sequence_receipt(fields,"A",positive))
            for edit in (lambda v:v.pop("sequenceKind"),lambda v:v.update(sequenceKind="activate"),lambda v:v.update(data="private"),lambda v:v["steps"][0].update(replyAcknowledged=False),lambda v:v["steps"][1].update(beforeFrame=1),lambda v:v.update(completedSteps=1)):
                v=copy.deepcopy(positive);edit(v);refused(lambda:gui.verify_toggle_test_sequence_receipt(fields,"A",v))
            assert request(pb,"B",tb,"inspect")==empty
            for port,name,token,proc in ((pa,"A",ta,a),(pb,"B",tb,b)):
                frame=request(port,name,token,"inspect");assert request(port,name,token,"close",**stamp(frame))["ok"] and proc.wait(timeout=5)==0
            print("toggle-test-sequence-native-cli-ok dual-opt-in exact-checkbox pre/post stale unavailable sensitive unknown no-later-effect no-content old-receipt-refusal")
        finally:
            for bridge in bridges:bridge.close()
            for proc in children:
                if proc.poll() is None:proc.terminate();proc.wait(timeout=5)


if __name__=="__main__":main(sys.argv[1])
