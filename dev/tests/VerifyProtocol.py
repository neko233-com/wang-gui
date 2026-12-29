#!/usr/bin/env python3
"""Bounded external-client proof for the Dev-only protocol; no real project data."""
import json
import hashlib
import os
from pathlib import Path
import secrets
import selectors
import socket
import subprocess
import sys
import tempfile
import time


def launch(binary, root, name):
    home = root / name
    home.mkdir(mode=0o700)
    token = secrets.token_hex(32)
    fd = os.open(home / "token", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w") as out:
        out.write(token)
    proc = subprocess.Popen([binary, name, "127.0.0.1:0"], cwd=home, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    with selectors.DefaultSelector() as selector:
        selector.register(proc.stdout, selectors.EVENT_READ)
        if not selector.select(timeout=5):
            proc.kill(); proc.wait(); raise RuntimeError("probe did not become ready")
    ready = proc.stdout.readline().decode().strip()
    assert ready.startswith("ready 127.0.0.1:"), ready
    return proc, int(ready.rsplit(":", 1)[-1]), token


def wire(port, raw, split=False):
    with socket.create_connection(("127.0.0.1", port), timeout=4) as conn:
        if split:
            conn.sendall(raw[:17]); time.sleep(0.02); conn.sendall(raw[17:])
        else:
            conn.sendall(raw)
        with conn.makefile("rb") as stream:
            line = stream.readline(2_100_001)
            assert line.endswith(b"\n"), "missing response"
            return json.loads(line)


def request(port, instance, token, op, **extra):
    raw = json.dumps(dict(instance=instance, token=token, op=op, **extra), ensure_ascii=False, separators=(",", ":")).encode()+b"\n"
    return wire(port, raw, split=True)


def main(binary):
    with tempfile.TemporaryDirectory(prefix="wang-gui-dev-") as tmp:
        root = Path(tmp)
        processes = []
        try:
            a, pa, ta = launch(binary, root, "A"); processes.append(a)
            b, pb, tb = launch(binary, root, "B"); processes.append(b)
            initial = request(pa, "A", ta, "inspect")
            other = request(pb, "B", tb, "inspect")
            assert initial["ok"] and initial["context"] == "count=0" and len(initial["controls"]) == 10
            assert other["context"] == "count=0" and pa != pb and initial["fingerprint"] != other["fingerprint"]
            assert request(pa,"A",tb,"inspect") == {"ok":False,"code":"unauthorized"}
            assert request(pb,"A",ta,"inspect") == {"ok":False,"code":"unauthorized"}
            stamp = dict(frame=initial["frame"], fingerprint=initial["fingerprint"])
            page = request(pa,"A",ta,"query",role="tab",limit=1)
            assert page["ok"] and page["total"]==2 and page["offset"]==0 and page["nextOffset"]==1 and "context" not in page
            assert page["controls"][0]["label"]=="First choice" and page["controls"][0]["states"]==["selected"] and page["controls"][0]["actions"]==["activate"]
            second_page=request(pa,"A",ta,"query",role="tab",offset=1,limit=1,**stamp)
            assert second_page["controls"][0]["ordinal"]==1 and second_page["nextOffset"]==-1
            assert request(pa,"A",ta,"query",id="choice")["total"]==2
            assert request(pa,"A",ta,"query",role="link")["controls"]==[]
            assert request(pa,"A",ta,"query",role="invalid")["code"]=="invalid-request"
            assert request(pa,"A",ta,"query",offset=1)["code"]=="invalid-request"
            assert request(pa,"A",ta,"query",limit=129)["code"]=="invalid-request"
            assert request(pa,"A",ta,"inspect",limit=1)["code"]=="invalid-request"
            assert request(pa,"A",ta,"action",id="disabled",**stamp)["code"]=="action-unavailable"
            disabled=request(pa,"A",ta,"query",id="disabled")["controls"][0]
            assert disabled["states"]==["disabled"] and disabled["actions"]==[]
            default=request(pa,"A",ta,"query",id="edit/汉")["controls"][0]
            assert default["role"]=="control" and default["label"]=="edit/汉" and default["actions"]==["activate"]
            assert request(pb,"B",ta,"query")=={"ok":False,"code":"unauthorized"}
            roots=request(pa,"A",ta,"children",limit=1)
            assert roots["total"]==2 and roots["nextOffset"]==1 and roots["controls"][0]["parent"] is None
            roots2=request(pa,"A",ta,"children",offset=1,limit=1,**stamp)
            assert roots2["controls"][0]["id"]=="choice" and roots2["controls"][0]["ordinal"]==1
            assert request(pa,"A",ta,"children",id="choice")["code"]=="ambiguous-parent"
            assert request(pa,"A",ta,"children",id="choice",ordinal=2)["code"]=="unknown-parent"
            children=request(pa,"A",ta,"children",id="choice",ordinal=1)
            assert [node["id"] for node in children["controls"]]==["edit/汉","disabled"] and children["total"]==2
            assert all(node["parent"]=={"id":"choice","ordinal":1} for node in children["controls"])
            assert request(pa,"A",ta,"children",id="under")["controls"][0]["id"]=="over"
            assert request(pa,"A",ta,"children",id="choice",ordinal=1,role="button")["controls"][0]["id"]=="disabled"
            assert request(pa,"A",ta,"children",ordinal=0)["code"]=="invalid-request"


            ambiguous = request(pa,"A",ta,"action",id="choice",**stamp)
            assert ambiguous["code"] == "ambiguous-control" and [c["ordinal"] for c in ambiguous["candidates"]] == [0,1]
            assert request(pa,"A",ta,"action",id="choice",ordinal=2,**stamp)["code"] == "unknown-control"
            assert request(pa,"A",ta,"action",id="choice",ordinal=1,x=99,y=10,**stamp)["code"] == "outside-control"
            assert request(pa,"A",ta,"action",id="under",x=10,y=80,**stamp)["code"] == "occluded-control"
            assert request(pa,"A",ta,"action",id="choice",ordinal=0,x=10,**stamp)["code"] == "invalid-request"
            assert request(pa,"A",ta,"action",id="choice",ordinal=0,frame=1.0,fingerprint=stamp["fingerprint"])["code"] == "invalid-request"
            assert request(pa,"A",ta,"inspect",unexpected="x")["code"] == "invalid-request"
            duplicate = ('{"instance":"A","token":"'+ta+'","op":"inspect","op":"close"}\n').encode()
            assert wire(pa,duplicate)["code"] == "invalid-request"
            assert wire(pa,b"x"*4097)["code"] == "request-too-large"
            assert request(pa,"A",ta,"capture",**stamp)["code"] == "unsupported"
            assert request(pa,"A",ta,"capture",verified=True,**stamp)["code"] == "capture-unavailable"
            action = request(pa,"A",ta,"action",id="choice",ordinal=1,**stamp)
            assert action["ok"] and action["data"] == "choice:1:140:20"
            assert request(pa,"A",ta,"action",id="choice",ordinal=0,**stamp)["code"] == "stale-frame"
            assert request(pa,"A",ta,"query",role="tab",offset=1,limit=1,**stamp)["code"]=="stale-frame"
            assert request(pa,"A",ta,"children",offset=1,limit=1,**stamp)["code"]=="stale-frame"
            after = request(pa,"A",ta,"inspect"); assert after["context"] == "count=1"
            assert request(pb,"B",tb,"inspect") == other
            second = request(pa,"A",ta,"action",id="edit/汉",frame=after["frame"],fingerprint=after["fingerprint"])
            assert second["ok"] and second["data"] == "edit/汉:0:140:80"
            current=request(pa,"A",ta,"inspect"); stamp2=dict(frame=current["frame"],fingerprint=current["fingerprint"])
            field=request(pa,"A",ta,"query",id="field")["controls"][0]
            assert field["actions"]==["set-text"] and field["textMaxBytes"]==12 and "value" not in field
            assert request(pa,"A",ta,"action",id="field",**stamp2)["code"]=="action-unavailable"
            assert request(pa,"A",ta,"action",id="field",action="set-text",**stamp2)["code"]=="invalid-request"
            assert request(pa,"A",ta,"action",id="field",action="set-text",value="a"*13,**stamp2)["code"]=="invalid-value"
            assert request(pa,"A",ta,"action",id="field",action="set-text",value="a\nb",**stamp2)["code"]=="invalid-value"
            assert request(pa,"A",ta,"action",id="field",action="set-text",value="x",x=10,y=135,**stamp2)["code"]=="invalid-request"
            assert request(pa,"A",ta,"action",id="secret",action="set-text",value="not allowed",**stamp2)["code"]=="action-unavailable"
            assert request(pa,"A",ta,"action",id="choice",ordinal=0,action="invoke",**stamp2)["code"]=="unknown-action"
            text_result=request(pa,"A",ta,"action",id="field",action="set-text",value="hello汉",**stamp2)
            assert text_result["ok"] and text_result["data"]=="text-bytes=8" and "hello" not in json.dumps(text_result)
            assert request(pa,"A",ta,"action",id="field",action="set-text",value="",**stamp2)["code"]=="stale-frame"
            latest=request(pa,"A",ta,"inspect"); assert latest["context"].endswith("textHash="+hashlib.sha256("hello汉".encode()).hexdigest()); stamp3=dict(frame=latest["frame"],fingerprint=latest["fingerprint"])
            cleared=request(pa,"A",ta,"action",id="field",action="set-text",value="",**stamp3); assert cleared["ok"] and cleared["data"]=="text-bytes=0"
            latest=request(pa,"A",ta,"inspect"); assert latest["context"].endswith("textHash="+hashlib.sha256(b"").hexdigest()); stamp3=dict(frame=latest["frame"],fingerprint=latest["fingerprint"])
            box=request(pa,"A",ta,"query",id="checkbox")["controls"][0]; assert box["actions"]==["toggle"] and box["states"]==["unchecked"]
            assert request(pa,"A",ta,"action",id="checkbox",action="toggle",value="true",**stamp3)["code"]=="invalid-request"
            toggled=request(pa,"A",ta,"action",id="checkbox",action="toggle",**stamp3); assert toggled["ok"] and toggled["data"]=="checked=true"
            assert request(pa,"A",ta,"query",id="checkbox")["controls"][0]["states"]==["checked"]
            slider=request(pa,"A",ta,"query",id="slider"); num=slider["controls"][0]; stamp4=dict(frame=slider["frame"],fingerprint=slider["fingerprint"])
            assert num["actions"]==["set-value"] and num["numeric"]=={"minimum":-10,"maximum":10,"step":5,"value":0}
            assert request(pa,"A",ta,"action",id="slider",action="set-value",value=7,**stamp4)["code"]=="invalid-value"
            assert request(pa,"A",ta,"action",id="slider",action="set-value",value=15,**stamp4)["code"]=="invalid-value"
            assert request(pa,"A",ta,"action",id="slider",action="set-value",value="5",**stamp4)["code"]=="invalid-request"
            assert request(pa,"A",ta,"action",id="slider",action="set-value",value=5.0,**stamp4)["code"]=="invalid-request"
            assert request(pa,"A",ta,"action",id="slider",action="set-value",value=True,**stamp4)["code"]=="invalid-request"
            assert request(pa,"A",ta,"action",id="field",action="set-value",value=5,**stamp4)["code"]=="action-unavailable"
            changed=request(pa,"A",ta,"action",id="slider",action="set-value",value=-5,**stamp4);assert changed["ok"] and changed["data"]=="value=-5"
            current=request(pa,"A",ta,"query",id="slider");assert current["controls"][0]["numeric"]["value"]==-5
            assert request(pa,"A",ta,"action",id="slider",action="set-value",value=10,**stamp4)["code"]=="stale-frame"
            final=request(pa,"A",ta,"action",id="slider",action="set-value",value=10,frame=current["frame"],fingerprint=current["fingerprint"]);assert final["ok"]
            assert request(pa,"A",ta,"query",id="slider")["controls"][0]["numeric"]["value"]==10
            assert request(pb,"B",tb,"inspect") == other
            # Do not monopolize the GUI loop with partial clients. Timeout releases lane.
            with socket.create_connection(("127.0.0.1",pa),timeout=4) as stalled:
                stalled.sendall(b'{'); time.sleep(2.15); assert stalled.recv(1) == b''
            for port, name, token, proc in [(pa,"A",ta,a),(pb,"B",tb,b)]:
                frame = request(port,name,token,"inspect")
                assert request(port,name,token,"close",frame=frame["frame"],fingerprint=frame["fingerprint"])["ok"]
                assert proc.wait(timeout=4)==0, proc.stderr.read().decode()
            print("dev-protocol-ok instances=2 split=pass auth=pass ambiguity=pass occlusion=pass stale=pass timeout=pass close=pass semantics=pass query=pass hierarchy=pass typed-actions=pass numeric=pass")
        finally:
            for proc in processes:
                if proc.poll() is None:
                    proc.terminate()
                    try: proc.wait(timeout=2)
                    except subprocess.TimeoutExpired: proc.kill(); proc.wait()

if __name__ == "__main__": main(str(Path(sys.argv[1]).resolve()))
