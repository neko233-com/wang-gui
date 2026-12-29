#!/usr/bin/env python3
"""Actual native offscreen drag reducer + external bounded Dev semantic query/capture.
All data is synthetic; no OS pointer actions or asset filesystem mutation."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import selectors
import socket
import subprocess
import sys
import tempfile

GUID='f123456789abcdef0123456789abcdef'
TARGET='attachment:wing'

def main(binary,backend):
    with tempfile.TemporaryDirectory(prefix='wang-guid-drag-') as tmp:
        root=Path(tmp);token=secrets.token_hex(32);fd=os.open(root/'token',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as f:f.write(token)
        proc=subprocess.Popen([binary,backend,'asset-drag','127.0.0.1:0'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            with selectors.DefaultSelector() as sel:
                sel.register(proc.stdout,selectors.EVENT_READ);assert sel.select(timeout=8),'native readiness timeout'
            ready=proc.stdout.readline().decode().strip();assert ready.startswith('ready 127.0.0.1:'),ready;port=int(ready.rsplit(':',1)[1])
            def req(op,**fields):
                raw=(json.dumps(dict(instance='asset-drag',token=token,op=op,**fields),separators=(',',':'))+'\n').encode();assert len(raw)<=4096
                with socket.create_connection(('127.0.0.1',port),timeout=4) as conn:
                    conn.sendall(raw)
                    with conn.makefile('rb') as f:
                        line=f.readline(2_100_001);assert line.endswith(b'\n');return json.loads(line)
            def stamp(r):return dict(frame=r['frame'],fingerprint=r['fingerprint'])
            def context(r,phase,applied):
                assert r['ok'];c=json.loads(r['context']);assert c['phase']==phase and c['applied']==applied and c['manifest']==1 and c['sourceKey']=='Assets/Atlas.png';return c
            def query(r,id):
                out=req('query',id=id,**stamp(r));assert out['ok'] and out['total']==1;return out['controls'][0]
            def proof(frame,rgb):
                r=req('capture',verified=True,**stamp(frame));assert r['ok'];c=r['captureReceipt'];assert stamp(c)==stamp(frame) and (c['width'],c['height'])==(320,200)
                path=root/c['name'];assert path.parent==root;data=path.read_bytes();assert data[:2]==b'BM' and len(data)==c['byteLength']==256054
                def pixel(x,y):p=54+((199-y)*320+x)*4;return tuple(data[p:p+3][::-1])
                assert pixel(205,34)==rgb and pixel(5,5)==(23,25,28);return hashlib.sha256(data).hexdigest()
            first=req('inspect');context(first,'idle',0);source=query(first,'asset:'+GUID);assert source['label']=='Assets/Atlas.png' and query(first,TARGET)['role']=='canvas'
            assert req('action',id='drag:start',**stamp(first))['ok'];armed=req('inspect');context(armed,'armed',0)
            assert req('action',id='drag:move',**stamp(armed))['ok'];hover=req('inspect');assert context(hover,'dragging',0)['projection']==2
            moved=query(hover,'asset:'+GUID);target=query(hover,TARGET);assert moved['id']==source['id'] and moved['x']!=source['x'] and 'selected' in target['states']
            a=proof(hover,(39,137,200));assert req('action',id='drag:release',**stamp(hover))['ok'];pending=req('inspect');context(pending,'pending',0);b=proof(pending,(198,146,37))
            assert req('capture',verified=True,**stamp(hover))['code']=='stale-frame';assert req('action',id='drag:consume',**stamp(pending))['ok'];final=req('inspect');context(final,'idle',1);c=proof(final,(43,154,97))
            replay=req('action',id='drag:consume',**stamp(final));assert not replay['ok'];after_replay=req('inspect');context(after_replay,'idle',1)
            assert len({a,b,c})==3 and req('close',**stamp(after_replay))['ok'] and proc.wait(timeout=5)==0
            assert not (root/'Assets').exists(),'unexpected asset filesystem operation'
            print(f'asset-drag-native-ok backend={backend} stable-guid-reflow=pass target-semantic=pass pending-no-commit=pass app-one-shot=pass stale-capture=pass GPU={a}/{b}/{c}')
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=2)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()

if __name__=='__main__':main(str(Path(sys.argv[1]).resolve(strict=True)),sys.argv[2])
