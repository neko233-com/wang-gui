#!/usr/bin/env python3
"""Actual native no-window command catalog search, semantic selection and receipts."""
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

def main(binary,backend):
    with tempfile.TemporaryDirectory(prefix='wang-command-palette-') as tmp:
        root=Path(tmp);token=secrets.token_hex(32);fd=os.open(root/'token',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as f:f.write(token)
        proc=subprocess.Popen([binary,backend,'command-palette','127.0.0.1:0'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            with selectors.DefaultSelector() as sel:
                sel.register(proc.stdout,selectors.EVENT_READ);assert sel.select(timeout=8),'native readiness timeout'
            ready=proc.stdout.readline().decode().strip();assert ready.startswith('ready 127.0.0.1:'),ready;port=int(ready.rsplit(':',1)[1])
            def req(op,**fields):
                raw=(json.dumps(dict(instance='command-palette',token=token,op=op,**fields),separators=(',',':'))+'\n').encode();assert len(raw)<=4096
                with socket.create_connection(('127.0.0.1',port),timeout=4) as conn:
                    conn.sendall(raw)
                    with conn.makefile('rb') as f:
                        line=f.readline(2_100_001);assert line.endswith(b'\n');return json.loads(line)
            def stamp(r):return dict(frame=r['frame'],fingerprint=r['fingerprint'])
            def context(r,phase,applied,revision):
                assert r['ok'];c=json.loads(r['context']);assert (c['phase'],c['applied'],c['contextRevision'])==(phase,applied,revision);return c
            def query(r,id):
                out=req('query',id=id,**stamp(r));assert out['ok'] and out['total']==1;return out['controls'][0]
            def action(frame,id,**kwargs):return req('action',id=id,**stamp(frame),**kwargs)
            def proof(frame,sample,rgb):
                r=req('capture',verified=True,**stamp(frame));assert r['ok'];c=r['captureReceipt'];assert stamp(c)==stamp(frame) and (c['width'],c['height'])==(320,200)
                path=root/c['name'];assert path.parent==root;data=path.read_bytes();assert data[:2]==b'BM' and len(data)==c['byteLength']==256054
                def pixel(x,y):p=54+((199-y)*320+x)*4;return tuple(data[p:p+3][::-1])
                assert pixel(*sample)==rgb and pixel(5,5)==(23,25,28);return hashlib.sha256(data).hexdigest()
            first=req('inspect');context(first,'idle',0,1);disabled=query(first,'command:editor:save');assert 'disabled' in disabled['states'] and 'activate' not in disabled['actions'];assert action(first,'command:editor:save')['code']=='action-unavailable';a=proof(first,(10,80),(64,46,50))
            shortcut=action(first,'palette:shortcut');assert not shortcut['ok'] and shortcut['code']=='disabled-shadow';blocked=req('inspect');assert context(blocked,'idle',0,1)['lastCode']=='disabled-shadow'
            assert action(blocked,'palette:search',action='set-text',value='open')['ok'];opened=req('inspect');assert context(opened,'idle',0,1)['query']=='open';visible=query(opened,'command:editor:open');assert visible['label']=='Open Scene / File' and visible['y']==78
            assert action(opened,'command:editor:open')['ok'];pending=req('inspect');assert context(pending,'pending',0,1)['selected']=='editor:open';assert 'selected' in query(pending,'command:editor:open')['states'];b=proof(pending,(10,80),(39,137,200))
            assert action(pending,'palette:search',action='set-text',value='scene')['ok'];filtered=req('inspect');assert context(filtered,'pending',0,1)['selected']=='editor:open';moved=query(filtered,'command:editor:open');assert moved['id']==visible['id'] and moved['y']==48;assert 'selected' in moved['states'];c=proof(filtered,(10,50),(39,137,200));assert req('capture',verified=True,**stamp(pending))['code']=='stale-frame'
            assert action(filtered,'palette:context')['ok'];modal=req('inspect');assert context(modal,'idle',0,2)['lastCode']=='stale-command';assert req('query',id='command:editor:open',**stamp(modal))['total']==0;assert query(modal,'command:modal:close')['label']=='Close Dialog / Dialog'
            assert action(modal,'command:modal:close')['ok'];modal_pending=req('inspect');context(modal_pending,'pending',0,2);assert action(modal_pending,'palette:commit')['data']=='modal:close';final=req('inspect');assert context(final,'idle',1,2)['lastCommand']=='modal:close';d=proof(final,(10,50),(39,137,200));assert not action(final,'palette:commit')['ok'];after=req('inspect');context(after,'idle',1,2)
            assert len({a,b,c,d})==4 and req('close',**stamp(after))['ok'] and proc.wait(timeout=5)==0
            print(f'command-palette-native-ok backend={backend} disabled-shadow=pass typed-search=pass stable-id-reflow=pass pending-no-execution=pass stale-context=pass one-shot=pass GPU={a}/{b}/{c}/{d}')
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=2)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()

if __name__=='__main__':main(str(Path(sys.argv[1]).resolve(strict=True)),sys.argv[2])
