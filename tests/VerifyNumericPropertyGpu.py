#!/usr/bin/env python3
"""Actual native offscreen mixed property inspector and external Dev typed proof."""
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

PROPERTY='property:transform/x'
SET_ALL='property:set-all'

def main(binary,backend):
    with tempfile.TemporaryDirectory(prefix='wang-numeric-property-') as tmp:
        root=Path(tmp);token=secrets.token_hex(32);fd=os.open(root/'token',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as f:f.write(token)
        proc=subprocess.Popen([binary,backend,'numeric-property','127.0.0.1:0'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            with selectors.DefaultSelector() as sel:
                sel.register(proc.stdout,selectors.EVENT_READ);assert sel.select(timeout=8),'native readiness timeout'
            ready=proc.stdout.readline().decode().strip();assert ready.startswith('ready 127.0.0.1:'),ready;port=int(ready.rsplit(':',1)[1])
            def req(op,**fields):
                raw=(json.dumps(dict(instance='numeric-property',token=token,op=op,**fields),separators=(',',':'))+'\n').encode();assert len(raw)<=4096
                with socket.create_connection(('127.0.0.1',port),timeout=4) as conn:
                    conn.sendall(raw)
                    with conn.makefile('rb') as f:
                        line=f.readline(2_100_001);assert line.endswith(b'\n');return json.loads(line)
            def stamp(r):return dict(frame=r['frame'],fingerprint=r['fingerprint'])
            def context(r,phase,applied,revision,current,preview):
                assert r['ok'];c=json.loads(r['context']);assert (c['phase'],c['applied'],c['revision'])==(phase,applied,revision);assert (c['currentLow'],c['currentHigh'])==current and (c['previewLow'],c['previewHigh'])==preview;return c
            def query(r,id):
                out=req('query',id=id,**stamp(r));assert out['ok'] and out['total']==1;return out['controls'][0]
            def action(frame,id,**kwargs):return req('action',id=id,**stamp(frame),**kwargs)
            def proof(frame,row_color,old_bar):
                r=req('capture',verified=True,**stamp(frame));assert r['ok'];c=r['captureReceipt'];assert stamp(c)==stamp(frame) and (c['width'],c['height'])==(320,200)
                path=root/c['name'];assert path.parent==root;data=path.read_bytes();assert data[:2]==b'BM' and len(data)==c['byteLength']==256054
                def pixel(x,y):p=54+((199-y)*320+x)*4;return tuple(data[p:p+3][::-1])
                assert pixel(12,14)==row_color and pixel(55,76)==old_bar and pixel(5,5)==(23,25,28);return hashlib.sha256(data).hexdigest()
            first=req('inspect');assert context(first,'idle',0,1,(100,300),(100,300))['mixed'];initial=query(first,PROPERTY);assert initial['label']=='Mixed (2 selected)' and 'numeric' not in initial and 'set-value' not in initial['actions']
            explicit=query(first,SET_ALL);assert explicit['numeric']=={'minimum':0,'maximum':500,'step':50,'value':200};assert action(first,SET_ALL,action='set-value',value=225)['code']=='invalid-value'
            initial_bmp=proof(first,(105,85,131),(38,40,44))
            assert action(first,SET_ALL,action='set-value',value=250)['ok'];absolute=req('inspect');context(absolute,'preview',0,1,(100,300),(250,250));assert query(absolute,PROPERTY)['id']==initial['id'];preview_bmp=proof(absolute,(39,137,200),(38,40,44))
            assert action(absolute,'property:stage')['ok'];pending=req('inspect');context(pending,'pending',0,1,(100,300),(250,250));pending_bmp=proof(pending,(198,146,37),(38,40,44));assert req('capture',verified=True,**stamp(absolute))['code']=='stale-frame'
            assert action(pending,'property:cancel')['ok'];cancelled=req('inspect');context(cancelled,'idle',0,1,(100,300),(100,300));assert proof(cancelled,(105,85,131),(38,40,44))==initial_bmp
            assert action(cancelled,'property:scrub')['ok'];relative=req('inspect');context(relative,'preview',0,1,(100,300),(250,450));assert action(relative,'property:stage')['ok'];relative_pending=req('inspect');context(relative_pending,'pending',0,1,(100,300),(250,450))
            assert action(relative_pending,'property:commit')['ok'];relative_applied=req('inspect');context(relative_applied,'idle',1,2,(250,450),(250,450));relative_bmp=proof(relative_applied,(105,85,131),(112,190,128))
            assert action(relative_applied,SET_ALL,action='set-value',value=350)['ok'];absolute2=req('inspect');context(absolute2,'preview',1,2,(250,450),(350,350));assert action(absolute2,'property:stage')['ok'];pending2=req('inspect');assert action(pending2,'property:commit')['ok'];final=req('inspect');assert not context(final,'idle',2,3,(350,350),(350,350))['mixed'];uniform=query(final,PROPERTY);assert uniform['id']==initial['id'] and uniform['numeric']=={'minimum':0,'maximum':500,'step':50,'value':350};final_bmp=proof(final,(43,154,97),(112,190,128))
            assert not action(final,'property:commit')['ok'];after=req('inspect');context(after,'idle',2,3,(350,350),(350,350));assert req('close',**stamp(after))['ok'] and proc.wait(timeout=5)==0
            assert len({initial_bmp,preview_bmp,pending_bmp,relative_bmp,final_bmp})==5
            print(f'numeric-property-native-ok backend={backend} mixed-no-fake-scalar=pass typed-absolute=pass cancel=pass relative-difference=pass pending-no-mutation=pass one-shot=pass GPU={initial_bmp}/{preview_bmp}/{pending_bmp}/{relative_bmp}/{final_bmp}')
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=2)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()

if __name__=='__main__':main(str(Path(sys.argv[1]).resolve(strict=True)),sys.argv[2])
