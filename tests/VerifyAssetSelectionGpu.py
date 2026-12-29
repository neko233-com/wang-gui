#!/usr/bin/env python3
"""Native no-window actual selected-state semantic action + frame BMP pixels."""
from pathlib import Path
import hashlib
import json
import os
import secrets
import selectors
import socket
import struct
import subprocess
import sys
import tempfile


def main(binary, backend):
    with tempfile.TemporaryDirectory(prefix='wang-asset-selection-gpu-') as tmp:
        root=Path(tmp);token=secrets.token_hex(32);fd=os.open(root/'token',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as f:f.write(token)
        proc=subprocess.Popen([binary,backend,'asset-selection','127.0.0.1:0'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            with selectors.DefaultSelector() as sel:
                sel.register(proc.stdout,selectors.EVENT_READ);assert sel.select(timeout=8),'native readiness timeout'
            ready=proc.stdout.readline().decode().strip();assert ready.startswith('ready 127.0.0.1:');port=int(ready.rsplit(':',1)[1])
            def req(op,**fields):
                raw=(json.dumps(dict(instance='asset-selection',token=token,op=op,**fields),separators=(',',':'))+'\n').encode()
                assert len(raw)<=4096
                with socket.create_connection(('127.0.0.1',port),timeout=4) as conn:
                    conn.sendall(raw)
                    with conn.makefile('rb') as f:
                        line=f.readline(2_100_001);assert line.endswith(b'\n');return json.loads(line)
            def stamp(r):return dict(frame=r['frame'],fingerprint=r['fingerprint'])
            def proof(r,wanted):
                capture=req('capture',verified=True,**stamp(r));assert capture['ok'];receipt=capture['captureReceipt'];assert stamp(receipt)==stamp(r) and receipt['width']==320 and receipt['height']==200
                path=root/receipt['name'];assert path.parent==root;data=path.read_bytes();assert len(data)==receipt['byteLength']==256054 and data[:2]==b'BM' and struct.unpack_from('<ii',data,18)==(320,200)
                def pixel(x,y):
                    p=54+((199-y)*320+x)*4;return tuple(data[p:p+3][::-1])
                assert pixel(15,35)==(40,95,153) and pixel(71,35)==wanted and pixel(63,20)==(32,34,36)
                return hashlib.sha256(data).hexdigest()
            first=req('inspect');assert first['ok'] and first['context']=='selectedCount=999999998' and first['verifiedCapture']
            q=req('query',role='listitem',**stamp(first));assert q['ok'] and q['total']==25 and 'context' not in q
            first_item,second=q['controls'][:2];assert first_item['id']=='asset-guid-fixture-'+str(900000000*17+233) and 'selected' in first_item['states'] and 'selected' not in second['states']
            a=proof(first,(85,88,92));assert req('action',id=second['id'],ordinal=0,**stamp(first))['ok']
            stale=req('capture',verified=True,**stamp(first));assert stale['code']=='stale-frame'
            changed=req('inspect');assert changed['context']=='selectedCount=999999999' and 'selected' in changed['controls'][1]['states'] and changed['controls'][1]['id']==second['id'];b=proof(changed,(40,95,153));assert a!=b
            assert req('close',**stamp(changed))['ok'] and proc.wait(timeout=5)==0
            print(f'asset-selection-native-semantic-ok backend={backend} logical=1000000000 hits=25 exact-receipt/states=pass stale=pass selected-before={a} selected-after={b}')
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=2)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()

if __name__=='__main__':main(str(Path(sys.argv[1]).resolve(strict=True)),sys.argv[2])
