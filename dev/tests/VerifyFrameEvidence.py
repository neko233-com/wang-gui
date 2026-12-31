#!/usr/bin/env python3
"""Offline exact synthetic frame evidence, no live queries or file input."""
import base64,copy,hashlib,importlib.util,io,json,os,subprocess,sys,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent;TOOL=D.parents[1]/"scripts/gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_frame_evidence_test",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
spec=importlib.util.spec_from_file_location("diff_fixture",D/"VerifyCaptureDiff.py");fix=importlib.util.module_from_spec(spec);spec.loader.exec_module(fix)
def ident(name,ordinal=0):return dict(id=name,ordinal=ordinal)
def row(name,ordinal=0,role="button",states=None,parent=None):return {**ident(name,ordinal),"role":role,"states":["enabled"] if states is None else states,"parent":parent}
def pages(rows,stamp,limit):
    return [dict(ok=True,code="ok",instance=stamp["instance"],generation=stamp["generation"],frame=stamp["frame"],fingerprint=stamp["fingerprint"],controls=rows[i:i+limit],total=len(rows),offset=i,nextOffset=i+limit if i+limit<len(rows) else -1,truncated=i+limit<len(rows),budgetLimited=False,rowLimit=32,byteLimit=65536,schema=gui.SCHEMA) for i in (range(0,len(rows),limit) if rows else (0,))]
def digest(domain,value):
    return hashlib.sha256(domain+b"\0"+json.dumps(value,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("ascii")).hexdigest()
def oracle(rows,capture):
    s=capture["expected"];r=capture["verified"]["captureReceipt"];semantic=digest(b"wang-gui-semantic-rows/1",rows)
    authority=dict(instance=s["instance"],generation=s["generation"],frame=s["frame"],fingerprint=s["fingerprint"],semanticCount=len(rows),semanticSha256=semantic,bmpSha256=s["sha256"],width=r["width"],height=r["height"],byteLength=r["byteLength"])
    return dict(ok=True,code="ok",semanticCount=len(rows),width=r["width"],height=r["height"],byteLength=r["byteLength"],semanticSha256=semantic,bmpSha256=s["sha256"],evidenceSha256=digest(b"wang-gui-frame-evidence/1",authority),schema=gui.SCHEMA)
def main():
    pixels=[(5,10,15,255),(6,11,16,255),(7,12,17,255),(8,13,18,255)]
    side=fix.side(fix.bmp(2,2,pixels),2,2);stamp=side["expected"];root=ident("root-private")
    rows=[row("root-private",role="control",states=[],parent=None),row("dup-private",parent=root),row("dup-private",1,states=["enabled","selected"],parent=root),row("label-中",role="label",states=["readonly"],parent=root)]
    v=dict(snapshot=pages(rows,stamp,2),capture=side)
    with tempfile.TemporaryDirectory(prefix="wang-frame-evidence-test-") as tmp:
        def call(value=None,ok=True,raw=None):
            data=raw if raw is not None else json.dumps(value,separators=(",",":")).encode()
            p=subprocess.run([sys.executable,str(TOOL),"frame-evidence"],input=data,cwd=tmp,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,timeout=10)
            r=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and r["ok"] is ok and not p.stderr and len(p.stdout)<1024,(p.returncode,r,p.stderr)
            assert not any(x in p.stdout for x in (b"root-private",b"dup-private",b"synthetic-A",stamp["fingerprint"].encode(),stamp["generation"].encode(),b"bmpBase64"))
            return r
        got=call(v);assert got==oracle(rows,side)
        for limit in (1,3,4,32):assert call(dict(snapshot=pages(rows,stamp,limit),capture=side))==got
        alt=copy.deepcopy(v);alt["snapshot"][0]=dict(reversed(list(alt["snapshot"][0].items())));assert call(alt)==got
        changed=copy.deepcopy(rows);changed[1]["states"]=["disabled"];r=call(dict(snapshot=pages(changed,stamp,3),capture=side))
        assert r==oracle(changed,side) and r["semanticSha256"]!=got["semanticSha256"] and r["evidenceSha256"]!=got["evidenceSha256"] and r["bmpSha256"]==got["bmpSha256"]
        reordered=[rows[0],rows[3],rows[1],rows[2]];assert call(dict(snapshot=pages(reordered,stamp,2),capture=side))["semanticSha256"]!=got["semanticSha256"]
        changed_pixels=pixels.copy();changed_pixels[0]=(5,10,15,254);other=fix.side(fix.bmp(2,2,changed_pixels),2,2)
        r=call(dict(snapshot=pages(rows,stamp,2),capture=other));assert r["semanticSha256"]==got["semanticSha256"] and r["bmpSha256"]!=got["bmpSha256"] and r["evidenceSha256"]!=got["evidenceSha256"]
        assert call(dict(snapshot=pages([],stamp,1),capture=side))==oracle([],side)
        # Same rows/bytes but different exact instance/generation/stamp produces
        # same component digests but distinct domain-bound evidence identity.
        alt=fix.side(fix.bmp(2,2,pixels),2,2,"synthetic-B",2);r=call(dict(snapshot=pages(rows,alt["expected"],2),capture=alt))
        assert r["semanticSha256"]==got["semanticSha256"] and r["bmpSha256"]==got["bmpSha256"] and r["evidenceSha256"]!=got["evidenceSha256"]
        def refusal(q):
            z=call(q,False);assert z["code"]=="refused" and "evidenceSha256" not in z
        # Same stamp is insufficient for invalid BMP hash or malformed snapshot.
        for edit in (
            lambda q:q.update(run="private"),lambda q:q.pop("capture"),lambda q:q["snapshot"].pop(),
            lambda q:q["snapshot"].append(copy.deepcopy(q["snapshot"][0])),
            lambda q:q["snapshot"][1].update(offset=0),lambda q:q["snapshot"][0].update(total=5),
            lambda q:q["snapshot"][0]["controls"][0].update(label="private"),
            lambda q:q["snapshot"][1]["controls"][0].update(ordinal=0),
            lambda q:q["snapshot"][0]["controls"][0].update(parent=ident("missing")),
            lambda q:q["snapshot"][0]["controls"][0].update(parent=ident("dup-private")),
            lambda q:q["snapshot"][0].update(generation="f"*32),lambda q:q["snapshot"][1].update(frame=2),
            lambda q:q["capture"]["verified"].update(captureVerified=False),
            lambda q:q["capture"]["expected"].update(sha256="0"*64),
            lambda q:q["capture"].update(bmpBase64=q["capture"]["bmpBase64"][:-1]),
        ):
            q=copy.deepcopy(v);edit(q);refusal(q)
        q=copy.deepcopy(v);data=bytearray(base64.b64decode(q["capture"]["bmpBase64"]));data[-1]^=1;q["capture"]["bmpBase64"]=base64.b64encode(data).decode("ascii");refusal(q)
        stale={**stamp,"frame":2,"fingerprint":"f"*64};refusal(dict(snapshot=pages(rows,stale,2),capture=side))
        wrong_gen={**stamp,"generation":"f"*32};refusal(dict(snapshot=pages(rows,wrong_gen,2),capture=side))
        wrong_instance={**stamp,"instance":"synthetic-B"};refusal(dict(snapshot=pages(rows,wrong_instance,2),capture=side))
        for raw in (b'{"snapshot":[],"snapshot":[],"capture":null}',b'{"snapshot":NaN,"capture":null}',b'\xff'):
            assert call(raw=raw,ok=False)["code"]=="refused"
        cap=gui.MAX_CAPTURE_DIFF_INPUT;assert cap==24<<20;gui.MAX_CAPTURE_DIFF_INPUT=32
        try:
            try:gui.read_frame_evidence_input(io.BytesIO(b"x"*33));raise AssertionError("oversized accepted")
            except gui.Refused as e:assert "limit" in str(e)
        finally:gui.MAX_CAPTURE_DIFF_INPUT=cap
        assert list(Path(tmp).iterdir())==[]
    print("frame-evidence-host-cli-ok exact domain digest pagination independence shared receipt validators no-files")
if __name__=="__main__":main()
