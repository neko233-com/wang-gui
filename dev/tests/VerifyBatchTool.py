#!/usr/bin/env python3
"""Actual paired native packaged Dev sessions with supervisor query-batch CLI."""
from __future__ import annotations
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[2]
TOOL=ROOT/'scripts/gui_dev.py'
spec=importlib.util.spec_from_file_location('gui_dev',TOOL)
module=importlib.util.module_from_spec(spec);assert spec.loader;sys.dont_write_bytecode=True;spec.loader.exec_module(module)


def fixture():
    s=(ROOT/'dev/tests/BatchQueryProbe.wang').read_text().replace('import "../src/Dev.wang" as dev;','import gui_dev as dev;')
    old='const args=os.args();AssertEq(args.Len(),2);const token=fs.read_text("token");const s=dev.Open(args.Get(0),token,args.Get(1));'
    new='const args=os.args();AssertEq(args.Len(),6);AssertEq(args.Get(0),"--session-root");AssertEq(args.Get(2),"--instance");AssertEq(args.Get(4),"--address");const token=fs.read_text("token");const s=dev.Open(args.Get(3),token,args.Get(5));'
    assert s.count(old)==1;s=s.replace(old,new)
    old='Io.Println("ready "+s.Address());'
    new='const ready=Json.Object();ready.Put("schema",Json.FromString("batch-probe"));ready.Put("instance",Json.FromString(args.Get(3)));ready.Put("address",Json.FromString(s.Address()));Assert(Json.AsBool(Json.Get(Sys.FsWriteTextNewAtomic("ready.json",Json.Stringify(ready)),"ok")));'
    assert s.count(old)==1;return s.replace(old,new).replace('Time.NowUs()+30000000','Time.NowUs()+120000000')


def invoke(output,op,*flags,ok=True):
    p=subprocess.run([sys.executable,str(TOOL),op,'--output-root',str(output),*map(str,flags)],capture_output=True,text=True,timeout=20)
    r=json.loads(p.stdout);assert bool(r.get('ok'))==ok, (op,r)
    if ok: assert p.returncode==0
    return r


def stamp(f):return ['--generation',f['generation'],'--frame',f['frame'],'--fingerprint',f['fingerprint']]


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--compiler',required=True,type=Path);ap.add_argument('--gui-commit',required=True);args=ap.parse_args();assert re.fullmatch('[0-9a-f]{40}',args.gui_commit)
    with tempfile.TemporaryDirectory(prefix='wang-batch-supervisor-') as temp:
        root=Path(temp);compiler=root/'wang';os.link(args.compiler.resolve(strict=True),compiler);sha=hashlib.sha256(compiler.read_bytes()).hexdigest()
        project=root/'project';src=project/'src';src.mkdir(parents=True);(src/'Main.wang').write_text(fixture())
        (project/'wang.toml').write_text('[package]\nname="batch-supervisor-probe"\nversion="0.1.0"\nentry="src/Main.wang"\n[dependencies]\ngui_dev={git_package={origin="https://github.com/neko233-com/wang-gui",branch="main",subdir="dev"}}\n')
        subprocess.run([str(compiler),'get',str(project),'--install','gui_dev','--commit',args.gui_commit],check=True,timeout=120)
        children=[]
        try:
            for name in ('A','B'):
                output=root/name;log=(root/(name+'.log')).open('w+',encoding='utf-8')
                flags=['--project',str(project),'--compiler',str(compiler),'--compiler-sha256',sha,'--profile','dev','--manifest','wang.toml','--lock','wang.lock','--entry','src/Main.wang','--source','src','--output-root',str(output),'--instance',name]
                child=subprocess.Popen([sys.executable,str(TOOL),'dev',*flags],stdout=log,stderr=subprocess.STDOUT,start_new_session=True);children.append((child,output,log))
                deadline=time.monotonic()+120
                while not (output/'control.json').is_file():
                    if child.poll() is not None:log.seek(0);raise AssertionError(log.read()[-4096:])
                    assert time.monotonic()<deadline,'native package startup timeout';time.sleep(.1)
            a,b=root/'A',root/'B';first=invoke(a,'inspect');other=invoke(b,'inspect')
            def batch(rows,frame=first,ok=True):return invoke(a,'query-batch','--selectors',json.dumps(rows,separators=(',',':')),*stamp(frame),ok=ok)
            selectors=[{'op':'query','id':'group','limit':1},{'op':'children','id':'group','limit':1},{'op':'children','id':'group','ordinal':0,'role':'treeitem','limit':2},{'op':'children','id':'absent'}]
            r=batch(selectors);assert r['results'][0]['nextOffset']==1 and r['results'][1]['code']=='ambiguous-parent' and r['results'][2]['total']==80 and r['results'][3]['code']=='unknown-parent' and 'context' not in r
            many=batch([{'op':'query','role':'treeitem','limit':32}]*16);assert many['returnedControls']==128 and many['results'][4]['budgetLimited']
            big=batch([{'op':'query','role':'listitem','limit':32}]*16);assert big['returnedControls']<128 and any(x['budgetLimited'] for x in big['results'])
            # The outer host independently rejects tampered success metadata and leaked context.
            fake=copy.deepcopy(r);fake.pop('generation');fake['results'][0]['controls'][0]['context']='not-a-control-field'
            try:module.verify_batch_response({'instance':'A'},{'frame':first['frame'],'fingerprint':first['fingerprint'],'selectors':selectors},fake)
            except module.Refused:pass
            else:raise AssertionError('bad control metadata accepted')
            for bad in ([],[{'op':'action','id':'bump'}],[{'op':'query','id':'group','limit':True}],[{'op':'query','id':'group'}]*17):
                assert batch(bad,ok=False)['code']=='refused'
            assert invoke(a,'query-batch','--selectors','[{"op":"query","id":"group","\\u0069d":"bump"}]',*stamp(first),ok=False)['code']=='refused'
            stale=dict(first,generation='0'*32);assert 'stale generation' in batch(selectors,stale,ok=False)['message']
            assert invoke(a,'inspect')==first and invoke(b,'inspect')==other
            assert invoke(a,'action','--id','bump',*stamp(first))['ok']
            assert batch(selectors,ok=False)['code']=='stale-frame'
            assert batch(selectors,invoke(a,'inspect'))['ok'] and invoke(b,'inspect')==other
            for child,output,log in children:
                assert invoke(output,'stop')['code']=='stopped' and child.wait(timeout=15)==0
                assert not (output/'control.json').exists() and not list(output.glob('run-*'))
            print(f'batch-supervisor-ok instances=2 row-cap={many["returnedControls"]} byte-cap={big["returnedControls"]} exact-frame=pass stale-generation=pass invalid=pass no-context=pass cleanup=pass')
        finally:
            for child,output,log in children:
                if child.poll() is None:
                    if (output/'control.json').exists():
                        try:invoke(output,'stop')
                        except Exception:pass
                    if child.poll() is None:
                        child.terminate()
                        try:child.wait(timeout=5)
                        except subprocess.TimeoutExpired:child.kill();child.wait()
                log.close()

if __name__=='__main__':main()
