#!/usr/bin/env python3
"""Actual headless native Dev wrapper query/typed-action fixture; own scratch only."""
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

TOOL=Path(__file__).resolve().parents[2]/"scripts"/"gui_dev.py"
FIXTURE=Path(__file__).with_name("DevProtocolProbe.wang")


def digest(path):
    with path.open('rb') as stream: return hashlib.file_digest(stream,'sha256').hexdigest()


def invoke(*args, ok=True, timeout=120):
    proc=subprocess.run([sys.executable,str(TOOL),*map(str,args)],capture_output=True,text=True,timeout=timeout)
    data=json.loads(proc.stdout)
    assert proc.returncode==(0 if ok else 1) and data["ok"] is ok,(data,proc.stderr)
    return data


def wrapper_source():
    # Same audited protocol fixture, with only launch/public-package adaptation.
    source=FIXTURE.read_text(encoding='utf-8')
    old='import "../src/Dev.wang" as dev;'
    assert source.count(old)==1; source=source.replace(old,'import gui_dev as dev;')
    old='const args=os.args();AssertEq(args.Len(),2);const token=fs.read_text("token");const s=dev.Open(args.Get(0),token,args.Get(1));Assert(s.IsOpen());'
    new='const args=os.args();AssertEq(args.Len(),6);AssertEq(args.Get(0),"--session-root");AssertEq(args.Get(2),"--instance");AssertEq(args.Get(4),"--address");const token=fs.read_text("token");const s=dev.Open(args.Get(3),token,args.Get(5));Assert(s.IsOpen());'
    assert source.count(old)==1;source=source.replace(old,new)
    old='Io.Println("ready "+s.Address());'
    new='const ready=Json.Object();ready.Put("instance",Json.FromString(args.Get(3)));ready.Put("address",Json.FromString(s.Address()));ready.Put("schema",Json.FromString("semantic-probe"));const result=Sys.FsWriteTextNewAtomic("ready.json",Json.Stringify(ready));Assert(Json.AsBool(Json.Get(result,"ok")));'
    assert source.count(old)==1;source=source.replace(old,new)
    return source.replace('Time.NowUs()+30000000','Time.NowUs()+120000000')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compiler',type=Path,required=True);parser.add_argument('--gui-commit',required=True)
    args=parser.parse_args();assert re.fullmatch(r'[0-9a-f]{40}',args.gui_commit)
    with tempfile.TemporaryDirectory(prefix='wang-gui-semantic-tool-') as temp:
        root=Path(temp);compiler=root/'wang';original=args.compiler.resolve(strict=True)
        os.link(original,compiler);compiler_sha=digest(compiler)
        project=root/'project';(project/'src').mkdir(parents=True)
        (project/'src/Main.wang').write_text(wrapper_source(),encoding='utf-8')
        (project/'wang.toml').write_text('[package]\nname="semantic-supervisor-probe"\nversion="0.1.0"\nentry="src/Main.wang"\n[dependencies]\ngui_dev={git_package={origin="https://github.com/neko233-com/wang-gui",branch="main",subdir="dev"}}\n',encoding='utf-8')
        subprocess.run([str(compiler),'get',str(project),'--install','gui_dev','--commit',args.gui_commit],check=True,timeout=120)
        output=root/'dev';flags=['--project',str(project),'--compiler',str(compiler),'--compiler-sha256',compiler_sha,'--profile','dev','--manifest','wang.toml','--lock','wang.lock','--entry','src/Main.wang','--source','src','--output-root',str(output),'--mode','app','--instance','semantic-tool']
        with (root/'supervisor.log').open('w+',encoding='utf-8') as log:
            child=subprocess.Popen([sys.executable,str(TOOL),'dev',*flags],stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                deadline=time.monotonic()+120
                while not (output/'control.json').is_file():
                    if child.poll() is not None:
                        log.seek(0);raise AssertionError(log.read()[-4096:])
                    assert time.monotonic()<deadline,'supervisor startup timeout';time.sleep(.1)
                def call(op,*opts,ok=True):return invoke(op,'--output-root',output,*opts,ok=ok)
                roots=call('children','--limit',1);assert roots['total']==2 and roots['nextOffset']==1
                def stamp(data):return ['--generation',data['generation'],'--frame',data['frame'],'--fingerprint',data['fingerprint']]
                page=call('children','--offset',1,'--limit',1,*stamp(roots));assert page['controls'][0]['ordinal']==1
                tabs=call('query','--role','tab','--limit',1);assert tabs['total']==2 and tabs['controls'][0]['label']=='First choice'
                assert call('query','--offset',1,ok=False)['code']=='refused'
                ambiguity=call('children','--id','choice',ok=False);assert ambiguity['code']=='ambiguous-parent'
                legacy=call('action','--id','choice','--ordinal',1,*stamp(tabs));assert legacy['data'].startswith('choice:1:')
                field=call('query','--id','field');assert field['controls'][0]['actions']==['set-text']
                assert call('action','--id','secret','--action','set-text','--value','no',*stamp(field),ok=False)['code']=='action-unavailable'
                written=call('action','--id','field','--action','set-text','--value','hello汉',*stamp(field));assert written['data']=='text-bytes=8'
                assert call('query','--offset',1,'--limit',1,*stamp(field),ok=False)['code']=='stale-frame'
                inspect=call('inspect');assert inspect['context'].endswith('textHash='+hashlib.sha256('hello汉'.encode()).hexdigest())
                fresh=call('query','--id','checkbox');assert fresh['controls'][0]['states']==['unchecked']
                toggled=call('action','--id','checkbox','--action','toggle',*stamp(fresh));assert toggled['data']=='checked=true'
                assert call('query','--id','checkbox')['controls'][0]['states']==['checked']
                slider=call('query','--id','slider');assert slider['controls'][0]['numeric']=={'minimum':-10,'maximum':10,'step':5,'value':0}
                assert call('action','--id','slider','--action','set-value','--value','7',*stamp(slider),ok=False)['code']=='invalid-value'
                assert call('action','--id','slider','--action','set-value','--value','1.5',*stamp(slider),ok=False)['code']=='refused'
                assert call('action','--id','slider','--action','set-value','--value','-5',*stamp(slider))['data']=='value=-5'
                assert call('query','--id','slider')['controls'][0]['numeric']['value']==-5
                status=call('status');direct_token=(Path(status['run'])/'token').read_text();control_token=(output/'control-token').read_text()
                for packet in (roots,page,tabs,field,written,toggled,slider):
                    encoded=json.dumps(packet);assert direct_token not in encoded and control_token not in encoded
                assert 'stale generation' in call('query','--generation','0'*32,'--frame',fresh['frame'],'--fingerprint',fresh['fingerprint'],ok=False)['message']
                assert call('stop')['code']=='stopped';assert child.wait(timeout=15)==0
                assert not (output/'control.json').exists() and not (output/'control-token').exists()
                print('semantic-supervisor-ok query=pass children=pass typed-actions=pass numeric=pass stale-generation=pass cleanup=pass')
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
