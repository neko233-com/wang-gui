#!/usr/bin/env python3
"""Real two-package Mac Metal offscreen verified capture and supervisor byte check."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode=True
REPO=Path(__file__).resolve().parents[2];TOOL=REPO/'scripts/gui_dev.py';FIXTURE=REPO/'tests/VerifiedCaptureProbe.wang'
spec=importlib.util.spec_from_file_location('gui_capture_tool',TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)


def invoke(*args,ok=True):
    proc=subprocess.run([sys.executable,str(TOOL),*map(str,args)],capture_output=True,text=True,timeout=120)
    result=json.loads(proc.stdout);assert proc.returncode==(0 if ok else 1) and result['ok'] is ok,(result,proc.stderr)
    return result


def wrapper_main():
    source=FIXTURE.read_text(encoding='utf-8').replace('import "../src/metal_host.wang" as metal;','import "MetalHost.wang" as metal;').replace('import "../dev/src/Dev.wang" as dev;','import gui_dev as dev;')
    old='const args=os.args();AssertEq(args.Len(),2);AssertEq(os.platform(),"macos");const token=fs.read_text("token");const s=dev.Open(args.Get(0),token,args.Get(1));'
    new='const args=os.args();AssertEq(args.Len(),7);AssertEq(args.Get(6),"--offscreen");AssertEq(args.Get(0),"--session-root");AssertEq(args.Get(2),"--instance");AssertEq(args.Get(4),"--address");AssertEq(os.platform(),"macos");const token=fs.read_text("token");const s=dev.Open(args.Get(3),token,args.Get(5));'
    assert source.count(old)==1;source=source.replace(old,new).replace('if(args.Get(0)=="B")','if(args.Get(3)=="B")')
    old='Io.Println("ready "+s.Address());'
    new='const ready=Json.Object();ready.Put("schema",Json.FromString("capture-probe"));ready.Put("surface",Json.FromString("offscreen"));ready.Put("instance",Json.FromString(args.Get(3)));ready.Put("address",Json.FromString(s.Address()));Assert(Json.AsBool(Json.Get(Sys.FsWriteTextNewAtomic("ready.json",Json.Stringify(ready)),"ok")));'
    assert source.count(old)==1;return source.replace(old,new).replace('Time.NowUs()+30000000','Time.NowUs()+120000000')


def stamp(response):return ['--generation',response['generation'],'--frame',response['frame'],'--fingerprint',response['fingerprint']]
def proof(response,previous,expected_color):
    assert response['captureVerified'] is True and response['frame']==previous['frame'] and response['fingerprint']==previous['fingerprint']
    receipt=response['captureReceipt'];assert receipt['frame']==previous['frame'] and receipt['fingerprint']==previous['fingerprint']
    path=Path(response['run'])/receipt['name'];data=path.read_bytes();w,h=receipt['width'],receipt['height']
    assert (w,h)==(128,96) and len(data)==receipt['byteLength']==54+w*h*4
    assert hashlib.sha256(data).hexdigest()==receipt['sha256']
    assert struct.unpack_from('<iiHHII',data,18)==(w,h,1,32,0,w*h*4)
    point=54+((h-1-50)*w+50)*4;assert tuple(data[point:point+3])==(expected_color&255,(expected_color>>8)&255,(expected_color>>16)&255)
    return receipt['sha256']


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--compiler',required=True,type=Path);ap.add_argument('--gui-commit',required=True);args=ap.parse_args();assert re.fullmatch('[0-9a-f]{40}',args.gui_commit)
    # Legacy responses are visibly unverified; strict success without the receipt refuses.
    assert gui.verify_capture_response({}, {}, {'ok':True})['captureVerified'] is False
    try:gui.verify_capture_response({}, {'verified':True}, {'ok':True})
    except gui.Refused:pass
    else:raise AssertionError('strict receipt missing')
    with tempfile.TemporaryDirectory(prefix='wang-capture-tool-') as temp:
        root=Path(temp);compiler=root/'wang';os.link(args.compiler.resolve(strict=True),compiler);sha=gui.file_digest(compiler,512<<20)
        project=root/'project';src=project/'src';src.mkdir(parents=True)
        (src/'Main.wang').write_text(wrapper_main(),encoding='utf-8');(src/'MetalHost.wang').write_bytes((REPO/'src/metal_host.wang').read_bytes())
        (project/'wang.toml').write_text('[package]\nname="verified-capture-probe"\nversion="0.1.0"\nentry="src/Main.wang"\n[dependencies]\ngui_dev={git_package={origin="https://github.com/neko233-com/wang-gui",branch="main",subdir="dev"}}\n',encoding='utf-8')
        subprocess.run([str(compiler),'get',str(project),'--install','gui_dev','--commit',args.gui_commit],check=True,timeout=120)
        children=[]
        def call(output,op,*opts,ok=True):return invoke(op,'--output-root',output,*opts,ok=ok)
        try:
            for name in ('A','B'):
                output=root/name;log=(root/(name+'.log')).open('w+',encoding='utf-8')
                flags=['--project',str(project),'--compiler',str(compiler),'--compiler-sha256',sha,'--profile','dev','--manifest','wang.toml','--lock','wang.lock','--entry','src/Main.wang','--source','src','--output-root',str(output),'--instance',name,'--offscreen']
                child=subprocess.Popen([sys.executable,str(TOOL),'dev',*flags],stdout=log,stderr=subprocess.STDOUT,start_new_session=True);children.append((child,output,log))
                deadline=time.monotonic()+120
                while not (output/'control.json').exists():
                    if child.poll() is not None:log.seek(0);raise AssertionError(log.read()[-4096:])
                    assert time.monotonic()<deadline,'native package startup timeout';time.sleep(.1)
            a,b=root/'A',root/'B';assert call(a,'status')['surface']==call(b,'status')['surface']=='offscreen';ia=call(a,'inspect');ib=call(b,'inspect');assert ia['verifiedCapture'] and ib['verifiedCapture'] and ia['fingerprint']!=ib['fingerprint']
            ra=call(a,'capture','--verified',*stamp(ia));rb=call(b,'capture','--verified',*stamp(ib));ha=proof(ra,ia,0x123456);hb=proof(rb,ib,0x654321);assert ha!=hb
            assert call(a,'inspect')==ia and call(b,'inspect')==ib
            assert call(a,'action','--id','change',*stamp(ia))['ok']
            assert call(a,'capture','--verified',*stamp(ia),ok=False)['code']=='stale-frame'
            assert len(list(Path(ra['run']).glob('*.bmp')))==1
            i2=call(a,'inspect');r2=call(a,'capture','--verified',*stamp(i2));assert proof(r2,i2,0xabcdef)!=ha
            for mode,code in [('invalidate','capture-stale'),('legacy','capture-receipt-required'),('unsafe','capture-invalid'),('reuse','capture-invalid'),('badfile','refused'),('badheader','refused')]:
                st=call(a,'inspect');assert call(a,'action','--id',mode,*stamp(st))['ok'];current=call(a,'inspect');failure=call(a,'capture','--verified',*stamp(current),ok=False)
                assert failure['code']==code and 'captureReceipt' not in failure and not failure.get('captureVerified')
                if mode=='badfile':assert 'bounded BMP' in failure['message']
                if mode=='badheader':assert 'BMP header' in failure['message']
            assert call(b,'inspect')==ib and len(list(Path(rb['run']).glob('*.bmp')))==1
            for child,output,log in children:
                assert call(output,'stop')['code']=='stopped';assert child.wait(timeout=15)==0;assert not (output/'control.json').exists();assert not list(output.glob('run-*'))
            print('verified-capture-supervisor-ok instances=2 native-metal=pass exact-frame=pass streamed-sha256=pass malformed-bmp=pass stale/path/reuse=pass cleanup=pass')
        finally:
            for child,output,log in children:
                if child.poll() is None:
                    if (output/'control.json').exists():
                        try:call(output,'stop')
                        except Exception:pass
                    if child.poll() is None:
                        child.terminate()
                        try:child.wait(timeout=5)
                        except subprocess.TimeoutExpired:child.kill();child.wait()
                log.close()

if __name__=='__main__':main()
