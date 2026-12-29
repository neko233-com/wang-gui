#!/usr/bin/env python3
"""Actual native no-window GUID reflow/refactor proof with tiny shared atlas."""
import binascii
import hashlib
import json
import os
from pathlib import Path
import secrets
import selectors
import socket
import struct
import subprocess
import sys
import tempfile
import zlib

GUID='f123456789abcdef0123456789abcdef'

def png(width,height,rgba):
    def chunk(kind,data):return struct.pack('>I',len(data))+kind+data+struct.pack('>I',binascii.crc32(kind+data)&0xffffffff)
    raw=b''.join(b'\0'+rgba[y*width*4:(y+1)*width*4] for y in range(height))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')


def main(binary,backend):
    with tempfile.TemporaryDirectory(prefix='wang-guid-atlas-') as tmp:
        root=Path(tmp);assets=root/'Assets';assets.mkdir();moved=assets/'Moved';moved.mkdir();atlas=assets/'Atlas.png';dst=moved/'Atlas.png'
        atlas.write_bytes(png(2,1,bytes([255,20,147,255,20,173,255,255])));(assets/'Icon.png').write_bytes(png(1,1,bytes([20,252,31,255])))
        digest=hashlib.sha256(atlas.read_bytes()).hexdigest();token=secrets.token_hex(32);fd=os.open(root/'token',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as f:f.write(token)
        proc=subprocess.Popen([binary,backend,'asset-browser','127.0.0.1:0'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            with selectors.DefaultSelector() as sel:
                sel.register(proc.stdout,selectors.EVENT_READ);assert sel.select(timeout=8),'native readiness timeout'
            ready=proc.stdout.readline().decode().strip();assert ready.startswith('ready 127.0.0.1:');port=int(ready.rsplit(':',1)[1])
            def req(op,**fields):
                raw=(json.dumps(dict(instance='asset-browser',token=token,op=op,**fields),separators=(',',':'))+'\n').encode();assert len(raw)<=4096
                with socket.create_connection(('127.0.0.1',port),timeout=4) as conn:
                    conn.sendall(raw)
                    with conn.makefile('rb') as f:
                        line=f.readline(2_100_001);assert line.endswith(b'\n');return json.loads(line)
            def stamp(r):return dict(frame=r['frame'],fingerprint=r['fingerprint'])
            def proof(frame):
                r=req('capture',verified=True,**stamp(frame));assert r['ok'];c=r['captureReceipt'];assert stamp(c)==stamp(frame) and (c['width'],c['height'])==(320,200)
                path=root/c['name'];assert path.parent==root;data=path.read_bytes();assert data[:2]==b'BM' and len(data)==c['byteLength']==256054
                def pixel(x,y):p=54+((199-y)*320+x)*4;return tuple(data[p:p+3][::-1])
                assert pixel(50,120)==(255,20,147) and pixel(170,120)==(20,173,255) and pixel(5,5)==(23,25,28)
                return hashlib.sha256(data).hexdigest()
            first=req('inspect');assert first['ok'] and first['verifiedCapture'];ctx=json.loads(first['context']);assert ctx['manifest']==1 and ctx['projection']==1 and ctx['wingPath']==ctx['tailPath']=='Assets/Atlas.png'
            q=req('query',id='asset:'+GUID,**stamp(first));assert q['ok'] and q['total']==1
            original=q['controls'][0];assert original['label']=='Assets/Atlas.png' and 'selected' in original['states']
            attachments=req('query',role='canvas',**stamp(first));assert {c['id'] for c in attachments['controls']}=={'attachment:wing','attachment:tail'} and all(c['label'].endswith('asset:'+GUID) for c in attachments['controls'])
            before=proof(first)
            assert req('action',id='action:filter-atlas',**stamp(first))['ok'];filtered=req('inspect');now=req('query',id='asset:'+GUID,**stamp(filtered))['controls'][0]
            assert now['id']==original['id'] and now['x']!=original['x'] and 'selected' in now['states'] and json.loads(filtered['context'])['projection']==2
            # Move only the tiny synthetic caller-owned atlas; GUI model accepts a new lexical page.
            atlas.rename(dst);assert not atlas.exists() and hashlib.sha256(dst.read_bytes()).hexdigest()==digest
            assert req('action',id='action:reload-manifest',**stamp(filtered))['ok'];final=req('inspect');ctx=json.loads(final['context'])
            assert ctx['manifest']==2 and ctx['projection']==3 and ctx['wingPath']==ctx['tailPath']=='Assets/Moved/Atlas.png' and ctx['atlasGuid']==GUID and ctx['staleGuard']=='stale_manifest' and ctx['pathGuard']=='path_mismatch'
            new=req('query',id='asset:'+GUID,**stamp(final))['controls'][0];assert new['id']==original['id'] and new['label']=='Assets/Moved/Atlas.png' and 'selected' in new['states']
            assert req('capture',verified=True,**stamp(first))['code']=='stale-frame';after=proof(final)
            assert req('close',**stamp(final))['ok'] and proc.wait(timeout=5)==0
            print(f'asset-browser-native-ok backend={backend} shared-atlas=1 attachments=2 same-guid=pass filter/reflow=pass actual-move/guard=pass exact-GPU=pass before={before} after={after} atlas={digest}')
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=2)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()

if __name__=='__main__':main(str(Path(sys.argv[1]).resolve(strict=True)),sys.argv[2])
