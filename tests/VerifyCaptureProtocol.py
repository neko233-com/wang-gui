#!/usr/bin/env python3
"""Two actual packaged native Metal offscreen apps, frame-bound BMP receipts."""
import hashlib
import importlib.util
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

sys.dont_write_bytecode=True
_tool=Path(__file__).resolve().parents[1]/"scripts/gui_dev.py"
_spec=importlib.util.spec_from_file_location("capture_wrapper",_tool);_wrapper=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_wrapper)


def request(port,name,token,op,**fields):
    packet=json.dumps(dict(instance=name,token=token,op=op,**fields),separators=(',',':')).encode()+b'\n'
    with socket.create_connection(('127.0.0.1',port),timeout=5) as conn:
        conn.sendall(packet)
        with conn.makefile('rb') as stream:
            response=stream.readline(2_100_001)
            assert response.endswith(b'\n')
            return json.loads(response)


def stamp(response): return dict(frame=response['frame'],fingerprint=response['fingerprint'])


def launch(binary,root,name):
    home=root/name;home.mkdir(mode=0o700);token=secrets.token_hex(32)
    with os.fdopen(os.open(home/'token',os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'w') as out:out.write(token)
    proc=subprocess.Popen([binary,name,'127.0.0.1:0'],cwd=home,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        with selectors.DefaultSelector() as sel:
            sel.register(proc.stdout,selectors.EVENT_READ)
            assert sel.select(timeout=8),'ready timeout'
        line=proc.stdout.readline().decode().strip();assert line.startswith('ready 127.0.0.1:'),line
        return proc,int(line.rsplit(':',1)[-1]),token,home
    except BaseException:
        proc.kill();proc.wait();raise


def bmp_proof(home,response,expected_stamp,color):
    assert response['ok'] and response['code']=='captured' and stamp(response)==expected_stamp
    receipt=response['captureReceipt'];assert receipt['schema']=='wang-gui-capture/v1' and stamp(receipt)==expected_stamp
    name=receipt['name'];assert Path(name).name==name and name.endswith('.bmp')
    width,height=receipt['width'],receipt['height'];data=(home/name).read_bytes()
    assert (width,height)==(128,96) and receipt['byteLength']==len(data)==54+width*height*4
    assert data[:2]==b'BM' and struct.unpack_from('<iiHHII',data,18)==(128,96,1,32,0,128*96*4)
    pixel=54+((height-1-50)*width+50)*4;assert tuple(data[pixel:pixel+3])==(color&255,(color>>8)&255,(color>>16)&255)
    digest=hashlib.sha256(data).hexdigest()
    verified=_wrapper.verify_capture_response({"run":home},{**expected_stamp,"verified":True},response)
    assert verified["captureVerified"] and verified["captureReceipt"]["sha256"]==digest
    return digest


def main(binary):
    processes=[]
    with tempfile.TemporaryDirectory(prefix='wang-gui-capture-') as scratch:
        root=Path(scratch).resolve()
        try:
            a,pa,ta,ha=launch(binary,root,'A');processes.append(a)
            b,pb,tb,hb=launch(binary,root,'B');processes.append(b)
            def inspect(port,name,token):return request(port,name,token,'inspect')
            ia=inspect(pa,'A',ta);ib=inspect(pb,'B',tb)
            assert ia['verifiedCapture'] and ib['verifiedCapture'] and ia['fingerprint']!=ib['fingerprint']
            assert request(pa,'A',tb,'capture',verified=True,**stamp(ia))=={'ok':False,'code':'unauthorized'}
            ra=request(pa,'A',ta,'capture',verified=True,**stamp(ia));rb=request(pb,'B',tb,'capture',verified=True,**stamp(ib))
            da=bmp_proof(ha,ra,stamp(ia),0x123456);db=bmp_proof(hb,rb,stamp(ib),0x654321);assert da!=db
            assert inspect(pa,'A',ta)==ia and inspect(pb,'B',tb)==ib
            changed=request(pa,'A',ta,'action',id='change',**stamp(ia));assert changed['ok']
            assert request(pa,'A',ta,'capture',verified=True,**stamp(ia))['code']=='stale-frame'
            assert len(list(ha.glob('*.bmp')))==1
            next_a=inspect(pa,'A',ta);rc=request(pa,'A',ta,'capture',verified=True,**stamp(next_a));assert bmp_proof(ha,rc,stamp(next_a),0xabcdef)!=da
            for mode,code in [('invalidate','capture-stale'),('legacy','capture-receipt-required'),('unsafe','capture-invalid'),('reuse','capture-invalid')]:
                st=inspect(pa,'A',ta);assert request(pa,'A',ta,'action',id=mode,**stamp(st))['ok']
                current=inspect(pa,'A',ta);refused=request(pa,'A',ta,'capture',verified=True,**stamp(current))
                assert refused['ok'] is False and refused['code']==code and 'captureReceipt' not in refused
                assert len(list(ha.glob('*.bmp')))==2
            assert inspect(pb,'B',tb)==ib and len(list(hb.glob('*.bmp')))==1
            for proc,port,name,token in [(a,pa,'A',ta),(b,pb,'B',tb)]:
                current=inspect(port,name,token);assert request(port,name,token,'close',**stamp(current))['ok'];assert proc.wait(timeout=5)==0,proc.stderr.read().decode()
            print('verified-capture-native-ok instances=2 actual-metal=pass exact-stamp=pass stale=pass changed-redraw=pass receipt=pass path/reuse=pass isolation=pass')
        finally:
            for proc in processes:
                if proc.poll() is None:
                    proc.terminate()
                    try:proc.wait(timeout=2)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()

if __name__=='__main__':main(str(Path(sys.argv[1]).resolve()))
