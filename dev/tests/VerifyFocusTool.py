#!/usr/bin/env python3
"""Actual native packaged logical keyboard focus CLI (offscreen, no OS keys)."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
sys.dont_write_bytecode=True
from VerifyCaptureTool import REPO,TOOL,gui,invoke,stamp


def wrapper_main():
    source=(REPO/'tests/VerifiedFocusProbe.wang').read_text(encoding='utf-8')
    source=source.replace('import "../src/events.wang" as events;','import "Events.wang" as events;').replace('import "../src/metal_host.wang" as metal;','import "MetalHost.wang" as metal;').replace('import "../dev/src/Dev.wang" as dev;','import gui_dev as dev;')
    old='const args=os.args();AssertEq(args.Len(),2);AssertEq(os.platform(),"macos");const s=dev.Open(args.Get(0),fs.read_text("token"),args.Get(1));'
    new='const args=os.args();AssertEq(args.Len(),6);AssertEq(args.Get(0),"--session-root");AssertEq(args.Get(2),"--instance");AssertEq(args.Get(4),"--address");AssertEq(os.platform(),"macos");const s=dev.Open(args.Get(3),fs.read_text("token"),args.Get(5));'
    assert source.count(old)==1;source=source.replace(old,new)
    old='Io.Println("ready "+s.Address());'
    new='const ready=Json.Object();ready.Put("schema",Json.FromString("focus-probe"));ready.Put("instance",Json.FromString(args.Get(3)));ready.Put("address",Json.FromString(s.Address()));Assert(Json.AsBool(Json.Get(Sys.FsWriteTextNewAtomic("ready.json",Json.Stringify(ready)),"ok")));'
    assert source.count(old)==1;return source.replace(old,new).replace('Time.NowUs()+30000000','Time.NowUs()+120000000')


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--compiler',required=True,type=Path);ap.add_argument('--gui-commit',required=True);args=ap.parse_args();assert re.fullmatch('[0-9a-f]{40}',args.gui_commit)
    with tempfile.TemporaryDirectory(prefix='wang-focus-tool-') as temp:
        root=Path(temp);compiler=root/'wang';os.link(args.compiler.resolve(strict=True),compiler);sha=gui.file_digest(compiler,512<<20)
        project=root/'project';src=project/'src';src.mkdir(parents=True);(src/'Main.wang').write_text(wrapper_main(),encoding='utf-8');(src/'MetalHost.wang').write_bytes((REPO/'src/metal_host.wang').read_bytes());(src/'Events.wang').write_bytes((REPO/'src/events.wang').read_bytes())
        (project/'wang.toml').write_text('[package]\nname="verified-focus-probe"\nversion="0.1.0"\nentry="src/Main.wang"\n[dependencies]\ngui_dev={git_package={origin="https://github.com/neko233-com/wang-gui",branch="main",subdir="dev"}}\n',encoding='utf-8')
        subprocess.run([str(compiler),'get',str(project),'--install','gui_dev','--commit',args.gui_commit],check=True,timeout=120)
        output=root/'dev';flags=['--project',str(project),'--compiler',str(compiler),'--compiler-sha256',sha,'--profile','dev','--manifest','wang.toml','--lock','wang.lock','--entry','src/Main.wang','--source','src','--output-root',str(output),'--instance','focus-tool']
        with (root/'supervisor.log').open('w+',encoding='utf-8') as log:
            child=subprocess.Popen([sys.executable,str(TOOL),'dev',*flags],stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            def call(op,*opts,ok=True):return invoke(op,'--output-root',output,*opts,ok=ok)
            try:
                deadline=time.monotonic()+120
                while not (output/'control.json').exists():
                    if child.poll() is not None:log.seek(0);raise AssertionError(log.read()[-4096:])
                    assert time.monotonic()<deadline,'focus supervisor startup timeout';time.sleep(.1)
                def act(action,id,expected):
                    state=call('inspect');assert call('action','--action',action,'--id',id,*stamp(state))['data']==expected;return state
                initial=call('query','--id','first');assert initial['controls'][0]['actions']==['focus','focus-next','focus-previous']
                assert call('action','--action','focus','--id','disabled',*stamp(initial),ok=False)['code']=='action-unavailable'
                assert call('action','--action','focus','--id','first','--value','bad',*stamp(initial),ok=False)['code']=='refused'
                assert call('action','--action','focus','--id','first','--x',1,'--y',1,*stamp(initial),ok=False)['code']=='refused'
                old=act('focus-next','first','second');assert call('action','--action','focus-next','--id','first',*stamp(old),ok=False)['code']=='stale-frame'
                act('focus-previous','second','first');act('focus','readonly','readonly');act('focus-next','readonly','first');act('focus','second','second')
                act('activate','open-modal','modal-first');modal=call('inspect');assert call('action','--action','focus','--id','first',*stamp(modal),ok=False)['code']=='action-unavailable'
                act('focus-next','modal-first','modal-second');act('focus-previous','modal-second','modal-first');act('activate','close-modal','second')
                current=call('inspect');captured=call('capture','--verified',*stamp(current));assert captured['captureVerified'] and captured['frame']==current['frame'];data=(Path(captured['run'])/captured['captureReceipt']['name']).read_bytes()
                def pixel(x,y):i=54+((96-1-y)*128+x)*4;return tuple(data[i:i+3])
                assert pixel(53,11)==(0x88,0xcc,0x44) and pixel(5,11)==(0x99,0x88,0x77);assert captured['captureReceipt']['sha256']==hashlib.sha256(data).hexdigest()
                token=(Path(captured['run'])/'token').read_text();control=(output/'control-token').read_text();assert token not in json.dumps(captured) and control not in json.dumps(captured)
                assert call('stop')['code']=='stopped';assert child.wait(timeout=15)==0;assert not list(output.glob('run-*'))
                print('semantic-focus-supervisor-ok local-router=pass modal=pass stale=pass typed-CLI=pass native-ring-hash=pass cleanup=pass')
            finally:
                if child.poll() is None:
                    if (output/'control.json').exists():
                        try:call('stop')
                        except Exception:pass
                    if child.poll() is None:
                        child.terminate()
                        try:child.wait(timeout=5)
                        except subprocess.TimeoutExpired:child.kill();child.wait()
if __name__=='__main__':main()
