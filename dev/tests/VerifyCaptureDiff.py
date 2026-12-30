#!/usr/bin/env python3
"""Tiny independent exact BMP pixel-diff fixture; stdin only, no live app."""
import base64,copy,hashlib,importlib.util,io,json,os,struct,subprocess,sys,tempfile
from pathlib import Path
TOOL=Path(__file__).resolve().parents[2]/"scripts/gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_capture_diff_test",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
def bmp(w,h,pixels,dpi=0):
    # pixels in top-down logical order; independent struct-based wire oracle.
    size=54+w*h*4
    return struct.pack("<2sIHHI",b"BM",size,0,0,54)+struct.pack("<IiiHHIIiiII",40,w,h,1,32,0,size-54,dpi,dpi,0,0)+b"".join(bytes(p) for y in reversed(range(h)) for p in pixels[y*w:(y+1)*w])
def side(data,w,h,instance="synthetic-A",frame=1):
    fp=("a" if frame==1 else "b")*64;gen=("1" if instance=="synthetic-A" else "2")*32;sha=hashlib.sha256(data).hexdigest()
    return dict(expected=dict(instance=instance,generation=gen,frame=frame,fingerprint=fp,sha256=sha),verified=dict(instance=instance,generation=gen,frame=frame,fingerprint=fp,captureVerified=True,captureReceipt=dict(schema="wang-gui-capture/v1",name="Capture1.bmp",width=w,height=h,byteLength=len(data),frame=frame,fingerprint=fp,sha256=sha)),bmpBase64=base64.b64encode(data).decode("ascii"))
def rewire(s,data):
    s["bmpBase64"]=base64.b64encode(data).decode("ascii");sha=hashlib.sha256(data).hexdigest();s["expected"]["sha256"]=sha;s["verified"]["captureReceipt"]["sha256"]=sha
def main():
    old=[(5,10,15,255),(6,11,16,255),(7,12,17,255),(8,13,18,255),(9,14,19,255),(10,15,20,255)]
    new=old.copy();new[0]=(5,10,15,0);new[5]=(20,25,30,255)
    a=side(bmp(3,2,old),3,2);b=side(bmp(3,2,new),3,2,"synthetic-B",2);v=dict(before=a,after=b)
    with tempfile.TemporaryDirectory(prefix="wang-capture-diff-test-") as tmp:
        def call(value=None,ok=True,raw=None):
            data=raw if raw is not None else json.dumps(value,separators=(",",":")).encode()
            p=subprocess.run([sys.executable,str(TOOL),"capture-diff"],input=data,cwd=tmp,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,timeout=10)
            result=json.loads(p.stdout);assert p.returncode==(0 if ok else 1) and result["ok"] is ok,(p.returncode,result,p.stderr)
            assert not p.stderr and len(p.stdout)<1024;return result
        r=call(v,False)
        assert r==dict(ok=False,code="capture-pixel-mismatch",width=3,height=2,pixelCount=6,changedPixels=2,bbox=dict(x0=0,y0=0,x1=3,y1=2),maxChannelDelta=255,headerEqual=True,byteIdentical=False,schema=gui.SCHEMA)
        assert call(v,False)==r and call(dict(before=b,after=a),False)==r
        same=call(dict(before=a,after=copy.deepcopy(a)))
        assert same==dict(ok=True,code="ok",width=3,height=2,pixelCount=6,changedPixels=0,bbox=None,maxChannelDelta=0,headerEqual=True,byteIdentical=True,schema=gui.SCHEMA)
        metadata=side(bmp(3,2,old,3780),3,2)
        assert call(dict(before=a,after=metadata))=={**same,"headerEqual":False,"byteIdentical":False}
        # One isolated alpha-only top-right mismatch proves top-left coordinates
        # and half-open non-full bounding box.
        alpha=old.copy();alpha[2]=(7,12,17,254)
        r=call(dict(before=a,after=side(bmp(3,2,alpha),3,2)),False)
        assert r["changedPixels"]==1 and r["bbox"]==dict(x0=2,y0=0,x1=3,y1=1) and r["maxChannelDelta"]==1
        def refusal(q):
            z=call(q,False);assert z["code"]=="refused" and "bbox" not in z and "changedPixels" not in z
        refusal(dict(before=a,after=side(bmp(2,3,old),2,3)))
        for edit in (
            lambda q:q.pop("after"),lambda q:q.update(file="private"),lambda q:q["before"].update(run="private"),
            lambda q:q["before"]["expected"].update(generation="f"*32),lambda q:q["before"]["expected"].update(frame=True),
            lambda q:q["before"]["expected"].update(sha256="0"*64),lambda q:q["before"]["verified"].update(captureVerified=False),
            lambda q:q["before"]["verified"].update(instance="different"),lambda q:q["before"]["verified"].update(data="private"),
            lambda q:q["before"]["verified"]["captureReceipt"].update(name="../no.bmp"),lambda q:q["before"]["verified"]["captureReceipt"].update(name="NUL.bmp"),
            lambda q:q["before"]["verified"]["captureReceipt"].update(width=2049),lambda q:q["before"]["verified"]["captureReceipt"].update(width=2048,height=1536),
            lambda q:q["before"]["verified"]["captureReceipt"].update(byteLength=True),lambda q:q["before"]["verified"]["captureReceipt"].update(frame=2),
            lambda q:q["before"].update(bmpBase64=q["before"]["bmpBase64"][:-1]),lambda q:q["before"].update(bmpBase64="!" + q["before"]["bmpBase64"][1:]),
            lambda q:q["before"].update(bmpBase64="中" + q["before"]["bmpBase64"][1:]),
        ):
            q=copy.deepcopy(v);edit(q);refusal(q)
        # Even with caller-redeclared matching digests, malformed wire headers
        # are rejected independently.
        for offset,fmt,value in ((0,"<2s",b"ZZ"),(2,"<I",999),(10,"<I",58),(14,"<I",108),(18,"<i",2),(22,"<i",-2),(26,"<H",2),(28,"<H",24),(30,"<I",3),(34,"<I",0)):
            q=copy.deepcopy(v);data=bytearray(base64.b64decode(q["before"]["bmpBase64"]));struct.pack_into(fmt,data,offset,value);rewire(q["before"],data);refusal(q)
        q=copy.deepcopy(v);data=bytearray(base64.b64decode(q["before"]["bmpBase64"]));data[-1]^=1;q["before"]["bmpBase64"]=base64.b64encode(data).decode("ascii");refusal(q)
        # 58-byte 1x1 BMP has two pad characters. Change unused pad bits without
        # changing decoded bytes, requiring canonical encoding refusal.
        one=side(bmp(1,1,[old[0]]),1,1);text=one["bmpBase64"];assert text.endswith("==")
        alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
        ix=alphabet.index(text[-3]);assert ix%16==0;bad=text[:-3]+alphabet[ix+1]+"==";assert base64.b64decode(bad,validate=True)==base64.b64decode(text)
        z=copy.deepcopy(one);z["bmpBase64"]=bad;refusal(dict(before=one,after=z))
        for raw in (b'{"before":null,"before":null,"after":null}',b'{"before":NaN,"after":null}',b'\xff'):
            assert call(raw=raw,ok=False)["code"]=="refused"
        # Virtual byte bound, no maximum-size allocation.
        assert gui.MAX_CAPTURE_DIFF_INPUT==24<<20 and gui.MAX_CAPTURE_DIFF_PIXELS==2097152
        size=54+2097152*4;assert 2*4*((size+2)//3)+4096<gui.MAX_CAPTURE_DIFF_INPUT
        saved=gui.MAX_CAPTURE_DIFF_INPUT;gui.MAX_CAPTURE_DIFF_INPUT=32
        try:
            try:gui.read_capture_diff_input(io.BytesIO(b"x"*33));raise AssertionError("oversized accepted")
            except gui.Refused as e:assert "limit" in str(e)
        finally:gui.MAX_CAPTURE_DIFF_INPUT=saved
        assert list(Path(tmp).iterdir())==[]
    print("capture-diff-host-cli-ok exact BGRA pixels top-left half-open bbox alpha metadata-only canonical bytes/no-files")
if __name__=="__main__":main()
