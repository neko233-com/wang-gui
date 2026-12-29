#!/usr/bin/env python3
"""Two actual native app-owned keyboard routers and Metal focus ring receipts."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
sys.dont_write_bytecode=True
from VerifyCaptureProtocol import launch, request, stamp, _wrapper


def ring(home,result,expected_stamp,selected_x,other_x):
    assert result['ok'] and stamp(result)==expected_stamp
    verified=_wrapper.verify_capture_response({'run':home},{**expected_stamp,'verified':True},result);assert verified['captureVerified']
    data=(home/result['captureReceipt']['name']).read_bytes();w=128;h=96
    def pixel(x,y):
        at=54+((h-1-y)*w+x)*4;return tuple(data[at:at+3])
    assert pixel(selected_x+1,11)==(0x88,0xcc,0x44) and pixel(other_x+1,11)==(0x99,0x88,0x77)
    assert verified['captureReceipt']['sha256']==hashlib.sha256(data).hexdigest()
    return verified['captureReceipt']['sha256']


def main(binary):
    processes=[]
    with tempfile.TemporaryDirectory(prefix='wang-focus-native-') as temp:
        root=Path(temp).resolve()
        try:
            a,pa,ta,ha=launch(binary,root,'A');processes.append(a);b,pb,tb,hb=launch(binary,root,'B');processes.append(b)
            def inspect(port,name,token):return request(port,name,token,'inspect')
            ia=inspect(pa,'A',ta);ib=inspect(pb,'B',tb);assert ia['context']==ib['context']=='focused=first,modal=false'
            assert request(pa,'A',tb,'action',action='focus',id='second',**stamp(ia))['code']=='unauthorized'
            assert request(pa,'A',ta,'action',action='focus',id='disabled',**stamp(ia))['code']=='action-unavailable'
            assert request(pa,'A',ta,'action',action='focus-next',id='second',**stamp(ia))['code']=='action-unavailable'
            first=request(pa,'A',ta,'query',id='first')['controls'][0];assert first['actions']==['focus','focus-next','focus-previous'] and 'focused' in first['states']
            def act(action,id,expected):
                before=inspect(pa,'A',ta);result=request(pa,'A',ta,'action',action=action,id=id,**stamp(before));assert result['ok'] and result['data']==expected;return before
            old=act('focus-next','first','second')
            assert request(pa,'A',ta,'action',action='focus-next',id='first',**stamp(old))['code']=='stale-frame'
            act('focus-previous','second','first');act('focus','readonly','readonly');act('focus-next','readonly','first')
            act('focus','second','second');act('activate','open-modal','modal-first')
            now=inspect(pa,'A',ta);assert 'modal=true' in now['context'];assert request(pa,'A',ta,'action',action='focus',id='first',**stamp(now))['code']=='action-unavailable'
            act('focus-next','modal-first','modal-second');act('focus-previous','modal-second','modal-first');act('activate','close-modal','second')
            now=inspect(pa,'A',ta);assert now['context']=='focused=second,modal=false'
            ra=request(pa,'A',ta,'capture',verified=True,**stamp(now));rb=request(pb,'B',tb,'capture',verified=True,**stamp(ib))
            assert ring(ha,ra,stamp(now),52,4)!=ring(hb,rb,stamp(ib),4,52)
            assert inspect(pb,'B',tb)==ib
            for proc,port,name,token in [(a,pa,'A',ta),(b,pb,'B',tb)]:
                current=inspect(port,name,token);assert request(port,name,token,'close',**stamp(current))['ok'];assert proc.wait(timeout=5)==0,proc.stderr.read().decode()
            print('semantic-focus-native-ok instances=2 local-router=pass disabled-skip=pass readonly=pass modal=pass restore=pass stale=pass actual-focus-ring=pass no-os-injection')
        finally:
            for proc in processes:
                if proc.poll() is None:
                    proc.terminate()
                    try:proc.wait(timeout=2)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()
if __name__=='__main__':main(str(Path(sys.argv[1]).resolve()))
