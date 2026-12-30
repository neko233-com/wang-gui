#!/usr/bin/env python3
"""Actual official Git-installed canonical Dev supervisor + ordinary Release.
Synthetic no-window app only; exact reviewed package source authority required.
"""
import argparse,hashlib,importlib.util,json,os,re,shutil,subprocess,sys,tempfile,time,tomllib
from pathlib import Path
TOOL=Path(__file__).resolve().parents[2]/"scripts"/"gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_canonical_actual",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
FIXTURE=Path(__file__).with_name("CanonicalEventProbe.wang");RELEASE=Path(__file__).with_name("CanonicalReleaseProbe.wang")
COMPILER_SHA="da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b"
ORIGIN="https://github.com/neko233-com/wang-gui"

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def gitblob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--compiler',type=Path,required=True);parser.add_argument('--git-only',type=Path,required=True,help='Explicit directory containing only an executable git or git symlink');parser.add_argument('--dev-authority',type=Path,required=True);parser.add_argument('--input-authority',type=Path,required=True);parser.add_argument('--selector',choices=('branch','tag'),required=True);parser.add_argument('--ref',required=True);parser.add_argument('--evidence',type=Path,required=True);args=parser.parse_args()
    compiler=args.compiler.resolve(strict=True);git_only=args.git_only.resolve(strict=True);assert git_only.is_dir() and sorted(p.name for p in git_only.iterdir())==['git'] and (git_only/'git').is_file() and os.access(git_only/'git',os.X_OK);assert sha(compiler)==COMPILER_SHA;assert sha(FIXTURE)=='8acbc52913eb323937ba7afe49513c522ee5dd5b5e8964445d14b6fe7351106d' and sha(RELEASE)=='494a2168c4898fce6c42fcbeb9b3ef24c5397d76b537fee498a5c9f720300998'
    dev=json.loads(args.dev_authority.read_text());inp=json.loads(args.input_authority.read_text());assert dev['prefix']=='dev' and inp['prefix']=='input' and inp['version']=='0.3.0' and inp['commit']=='7f2dc1a7251d2b079fca32d0c7e5d4ff4824b546'
    assert (args.selector=='branch' and args.ref=='main' and dev['version']=='0.3.0') or (args.selector=='tag' and args.ref=='dev-v0.4.0' and dev['version']=='0.4.0')
    assert all(re.fullmatch('[0-9a-f]{40}',v[k]) for v in (dev,inp) for k in ('commit','tree'))
    E=args.evidence.resolve();E.mkdir();records=[]
    with tempfile.TemporaryDirectory(prefix='wang-canonical-dev-tool-') as temp:
        root=Path(temp);home=root/'home';user=root/'user';home.mkdir();user.mkdir();env=dict(os.environ,PATH=str(git_only),WANG_HOME=str(home),HOME=str(user),CWANG='0',GIT_ALLOW_PROTOCOL='',PYTHONDONTWRITEBYTECODE='1')
        def run(name,argv,cwd=None,network=False,expect=0,timeout=60):
            e=dict(env,GIT_ALLOW_PROTOCOL='https' if network else '')
            x=subprocess.run(argv,cwd=cwd or root,env=e,capture_output=True,timeout=timeout)
            (E/(name+'.out')).write_bytes(x.stdout);(E/(name+'.err')).write_bytes(x.stderr);records.append(dict(label=name,exit=x.returncode,stdout_sha256=sha(E/(name+'.out')),stderr_sha256=sha(E/(name+'.err'))));print(name,x.returncode,flush=True);assert x.returncode==expect,(name,x.returncode,x.stdout.decode(errors='replace')[-2000:],x.stderr.decode(errors='replace')[-2000:]);return x.stdout
        def project(name,alias,auth,selector,ref,fixture):
            p=root/name;(p/'src').mkdir(parents=True);(p/'src/Main.wang').write_bytes(fixture.read_bytes());(p/'wang-toolchain.toml').write_text('schema = "wang-toolchain/1"\n\n[wang]\nversion = "1.0.11"\ntag = "v1.0.11"\n');(p/'wang.toml').write_text('[package]\nname="'+name+'"\nversion="0.1.0"\nentry="src/Main.wang"\n[dependencies]\n'+alias+'={git_package={origin="'+ORIGIN+'",subdir="'+auth['prefix']+'",'+selector+'="'+ref+'"}}\n')
            cmd=[str(compiler),'get','.','--install',alias,'--commit',auth['commit']]+(['--reachable'] if selector=='branch' else [])
            run(name+'-get',cmd,p,network=True);l=p/'wang.lock';h=sha(l);t=tomllib.loads(l.read_text());assert t['version']==3 and t['packages']==[dict(name=alias,git=ORIGIN,selector=selector,tag=ref,subdir=auth['prefix'],commit=auth['commit'])],t
            run(name+'-locked',[str(compiler),'get','.'],p);assert sha(l)==h;run(name+'-strict',[str(compiler),'check','.','--ownership','--json'],p)
            strict=json.loads((E/(name+'-strict.out')).read_text());assert strict['ok'] and strict['ownership']=='strict' and not strict['diagnostics']
            (E/(name+'-wang.lock')).write_bytes(l.read_bytes());(E/(name+'-wang.toml')).write_bytes((p/'wang.toml').read_bytes());return p,h,strict
        devp,dl,ds=project('canonical-dev-probe','GuiDev',dev,args.selector,args.ref,FIXTURE)
        relp,rl,rs=project('canonical-release-probe','Input',inp,'tag','input-v0.3.0',RELEASE)
        def git(repo,*opts):return subprocess.check_output([str(git_only/'git'),'-C',str(repo),*opts],env=dict(env,GIT_OPTIONAL_LOCKS='0'),timeout=10).decode().strip()
        def custody():
            installs=list((home/'pkg'/'installed-v1').glob('*/repo'));assert len(installs)==2,installs
            for auth in (dev,inp):
                matches=[r for r in installs if git(r,'rev-parse','HEAD')==auth['commit']];assert len(matches)==1;repo=matches[0];assert git(repo,'rev-parse','HEAD^{tree}')==auth['tree'] and git(repo,'status','--porcelain','--untracked-files=all')==''
                assert tomllib.loads((repo/auth['prefix']/'wang.toml').read_text())['package']['version']==auth['version']
                for row in auth['rows']:
                    b=(repo/row['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha256'] and gitblob(b)==row['blob'] and len(b)==row['bytes'],row['path']
            assert sha(devp/'wang.lock')==dl and sha(relp/'wang.lock')==rl
        custody()
        def flags(project,profile,out):return ['--project',str(project),'--compiler',str(compiler),'--compiler-sha256',COMPILER_SHA,'--profile',profile,'--manifest','wang.toml','--lock','wang.lock','--entry','src/Main.wang','--source','src','--output-root',str(out),'--mode','app','--timeout','60']
        # Same actual Dev project must be refused under Release before packaging.
        refused_root=root/'release-refusal';raw=run('release-refusal',[sys.executable,str(TOOL),'build',*flags(devp,'release',refused_root)],expect=1);v=json.loads(raw);assert v['code']=='refused' and 'Release cannot declare or lock GuiDev' in v['message'] and not (refused_root/'current.json').exists()
        ordinary=root/'release-output';v=json.loads(run('release-build',[sys.executable,str(TOOL),'build',*flags(relp,'release',ordinary)],timeout=90));assert v['ok'] and not v['inspector'];binary=Path(v['artifact']);assert sha(binary)==v['sha256'];rp=json.loads((binary.parent/'wang.pack.json').read_text());assert gui.verify_inspector_retention(rp,'release') is False and rp['compiler_version']=='1.0.11'
        (E/'release-pack.json').write_bytes((binary.parent/'wang.pack.json').read_bytes());(E/'release-package-receipt.json').write_bytes((binary.parent/'receipt.json').read_bytes());assert run('release-marker',[str(binary)])==b'canonical-ordinary-release-ok\n'
        output=root/'dev-output';log=root/'supervisor.log';tokens=[];pack=None;dev_receipt=None
        with log.open('wb') as stream:
            child=subprocess.Popen([sys.executable,str(TOOL),'dev',*flags(devp,'dev',output),'--instance','canonical-probe'],env=env,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                deadline=time.monotonic()+90
                while not (output/'control.json').is_file():
                    if child.poll() is not None:raise AssertionError(log.read_text(errors='replace')[-4000:])
                    assert time.monotonic()<deadline,'supervisor startup timeout';time.sleep(.05)
                def call(label,op,*options,ok=True):
                    raw=run(label,[sys.executable,str(TOOL),op,'--output-root',str(output),*map(str,options)],expect=0 if ok else 1,timeout=30);v=json.loads(raw);assert v['ok'] is ok and all(t.encode() not in raw for t in tokens);return v
                status=call('dev-status','status');tokens=[(Path(status['run'])/'token').read_text(),(output/'control-token').read_text()];assert all(re.fullmatch('[0-9a-f]{64}',t) for t in tokens);artifact=Path(status['artifact']);assert sha(artifact)==status['sha256'];pack=json.loads((artifact.parent/'wang.pack.json').read_text());dev_receipt=json.loads((artifact.parent/'receipt.json').read_text());assert gui.verify_inspector_retention(pack,'dev') is True and pack['compiler_version']=='1.0.11' and dev_receipt['inspector'] and dev_receipt['compilerSha256']==COMPILER_SHA and dev_receipt['lockSha256']==dl
                (E/'dev-pack.json').write_bytes((artifact.parent/'wang.pack.json').read_bytes());(E/'dev-package-receipt.json').write_bytes((artifact.parent/'receipt.json').read_bytes())
                first=call('dev-inspect','inspect');assert len(first['controls'])==75
                def stamp(x):return ['--generation',x['generation'],'--frame',x['frame'],'--fingerprint',x['fingerprint']]
                fields=stamp(first)
                projected=[{k:c[k] for k in ("id","ordinal","role","states","parent")} for c in first["controls"]]
                snapshots=[]
                for offset,count,next_offset in ((0,32,32),(32,32,64),(64,11,-1)):
                    page=call("dev-snapshot-"+str(offset),"semantic-snapshot","--offset",offset,*fields)
                    assert page["total"]==75 and len(page["controls"])==count and page["nextOffset"]==next_offset and "synthetic-canonical" not in json.dumps(page);snapshots.extend(page["controls"])
                assert snapshots==projected and len({(c["id"],c["ordinal"]) for c in snapshots})==75
                assert call("dev-snapshot-end","semantic-snapshot","--offset",75,*fields)["controls"]==[]
                assert call("dev-snapshot-beyond","semantic-snapshot","--offset",76,*fields,ok=False)["code"]=="offset-out-of-range"
                def events(v):return [(x['sequence'],x['revision'],x['kind'],x['outcome']) for x in v['events']]
                initial=call('dev-events-initial','events',*fields);assert events(initial)==[(1,1,'publication','advanced')]
                assert call('dev-capture-refusal','capture',*fields,ok=False)['code']=='synthetic-no-capture'
                twice=call('dev-events-capture','events','--after',1,*fields);assert events(twice)==[(2,1,'capture','admitted'),(3,1,'capture','queued-error')]
                anc=call('dev-ancestors','ancestors','--id','chain','--ordinal',70,'--limit',32,*fields);assert anc['total']==70 and anc['nextOffset']==32 and anc['ancestors'][0]['ordinal']==69
                second=call('dev-ancestors-end','ancestors','--id','chain','--ordinal',70,'--offset',64,*fields);assert [r['ordinal'] for r in second['ancestors']]==list(range(5,-1,-1))
                assert call('dev-ancestor-ambiguity','ancestors','--id','chain','--limit',2,*fields,ok=False)['code']=='ambiguous-target'
                hit=call('dev-hit-label','hit','--x',3,'--y',3,*fields);assert hit['hit']['id']=='label';assert call('dev-hit-disabled','hit','--x',2,'--y',2,*fields)['hit']['id']=='disabled';assert call('dev-hit-miss','hit','--x',9,'--y',9,*fields)['hit'] is None
                state=call('dev-state-focused','query-state','--state','focused',*fields);assert [x['ordinal'] for x in state['matches']]==[0,2];selected=call('dev-state-selected','query-state','--state','selected','--offset',32,*fields);assert [x['ordinal'] for x in selected['matches']]==[64,66,68]
                for v in (anc,second,hit,state,selected):assert 'synthetic-canonical-label-excluded' not in json.dumps(v) and 'synthetic-canonical-context-excluded' not in json.dumps(v)
                # Existing read-only query/batch and exact action/stale frame remain coherent.
                assert call('dev-old-query','query','--id','label')['controls'][0]['label']=='synthetic-canonical-label-excluded'
                assert call('dev-old-batch','query-batch','--selectors','[{"op":"query","id":"label"}]',*fields)['returnedControls']==1
                assert call('dev-stale-generation','hit','--x',3,'--y',3,'--generation','0'*32,'--frame',first['frame'],'--fingerprint',first['fingerprint'],ok=False)['code']=='refused'
                assert call('dev-action-bump','action','--id','bump',*fields)['data']=='changed';assert call('dev-stale-frame','query-state','--state','focused',*fields,ok=False)['code']=='stale-frame'
                assert call('dev-event-stale','events',*fields,ok=False)['code']=='stale-frame'
                assert call('dev-snapshot-stale','semantic-snapshot','--offset',32,*fields,ok=False)['code']=='stale-frame'
                fresh=call('dev-inspect-fresh','inspect');after=call('dev-events-action','events','--after',3,*stamp(fresh));assert events(after)==[(4,1,'action','admitted'),(5,2,'publication','advanced'),(6,1,'action','queued-ok')]
                assert call('dev-action-fill','action','--id','bump',*stamp(fresh))['data']=='changed'
                final=call('dev-inspect-final','inspect');assert final['frame']==72
                assert call("dev-snapshot-final","semantic-snapshot","--offset",64,*stamp(final))["controls"]==projected[64:]
                gap=call('dev-events-gap','events',*stamp(final),ok=False);assert gap['code']=='event-gap' and gap['firstSequence']==15 and gap['latestSequence']==78
                head=call('dev-events-first','events','--after',14,'--limit',32,*stamp(final));tail=call('dev-events-tail','events','--after',46,'--through',78,*stamp(final))
                assert head['nextAfter']==46 and tail['nextAfter']==-1 and events(head)+events(tail)==[(seq,seq-5,'publication','advanced') for seq in range(15,78)]+[(78,2,'action','queued-ok')]
                assert call('dev-events-repeat','events','--after',14,'--limit',32,*stamp(final))==head
                for v in (initial,twice,after,head,tail,gap):assert 'synthetic-canonical' not in json.dumps(v) and 'bump' not in json.dumps(v)
                assert call('dev-stop','stop')['code']=='stopped' and child.wait(timeout=15)==0;assert not (output/'control.json').exists() and not (output/'control-token').exists()
            finally:
                if child.poll() is None:
                    if (output/'control.json').is_file():
                        try:subprocess.run([sys.executable,str(TOOL),'stop','--output-root',str(output)],env=env,capture_output=True,timeout=10)
                        except Exception:pass
                    if child.poll() is None:
                        child.terminate()
                        try:child.wait(timeout=5)
                        except subprocess.TimeoutExpired:child.kill();child.wait()
        raw=log.read_bytes();assert all(t.encode() not in raw for t in tokens);(E/'supervisor.log').write_bytes(raw);custody();assert sha(devp/'src/Main.wang')==sha(FIXTURE) and sha(relp/'src/Main.wang')==sha(RELEASE)
        edges=[dict(importer=m['id'],target=edge[1]) for m in pack['retention']['modules'] if not m['excluded'] for edge in m['packages'] if edge[0]=='GuiDev'];assert edges
        receipt=dict(compiler_sha256=COMPILER_SHA,dev_authority_sha256=sha(args.dev_authority),input_authority_sha256=sha(args.input_authority),dev_commit=dev['commit'],dev_tree=dev['tree'],dev_version=dev['version'],selector=args.selector,ref=args.ref,dev_lock_sha256=dl,input_lock_sha256=rl,dev_source_files=len(dev['rows']),input_source_files=len(inp['rows']),dev_strict=ds,release_strict=rs,actual_dev_edges=edges,dev_image_sha256=dev_receipt['sha256'],release_image_sha256=v['sha256'] if 'sha256' in v else None,actual='packaged canonical native Dev compact snapshot and existing event/semantic queries, capture refusal only, ordinary Release positive and exact Dev Release refused, own headless app, no physical/window/GPU claim',records=records)
        # Read the preserved actual Release package receipt rather than reuse a CLI variable.
        receipt['release_image_sha256']=json.loads((E/'release-package-receipt.json').read_text())['sha256'];(E/'ActualReceipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print('canonical-packaged-snapshot-ok',sha(E/'ActualReceipt.json'),'Dev files',len(dev['rows']),'Release files',len(inp['rows']),flush=True)

if __name__=='__main__':main()
