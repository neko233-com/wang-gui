#!/usr/bin/env python3
"""Actual official Git-installed canonical Dev supervisor + ordinary Release.
Synthetic no-window app only; exact reviewed package source authority required.
"""
import argparse,contextlib,hashlib,importlib.util,json,os,re,shutil,subprocess,sys,tempfile,time,tomllib
from pathlib import Path
TOOL=Path(__file__).resolve().parents[2]/"scripts"/"gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_canonical_actual",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
FIXTURE=Path(__file__).with_name("CanonicalSequenceProbe.wang");RELEASE=Path(__file__).with_name("CanonicalReleaseProbe.wang")
COMPILER_SHA="da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b"
ORIGIN="https://github.com/neko233-com/wang-gui"

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def gitblob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--compiler',type=Path,required=True);parser.add_argument('--git-only',type=Path,required=True,help='Explicit directory containing only an executable git or git symlink');parser.add_argument('--dev-authority',type=Path,required=True);parser.add_argument('--input-authority',type=Path,required=True);parser.add_argument('--selector',choices=('branch','tag'),required=True);parser.add_argument('--ref',required=True);parser.add_argument('--evidence',type=Path,required=True);args=parser.parse_args()
    compiler=args.compiler.resolve(strict=True);git_only=args.git_only.resolve(strict=True);assert git_only.is_dir() and sorted(p.name for p in git_only.iterdir())==['git'] and (git_only/'git').is_file() and os.access(git_only/'git',os.X_OK);assert sha(compiler)==COMPILER_SHA;assert sha(FIXTURE)=='bcbe0ffe7fca67f6ab200fedd7973102adb3194e6fe8cc50a9b3aafc86ad474b' and sha(RELEASE)=='494a2168c4898fce6c42fcbeb9b3ef24c5397d76b537fee498a5c9f720300998'
    dev=json.loads(args.dev_authority.read_text());inp=json.loads(args.input_authority.read_text());assert dev['prefix']=='dev' and inp['prefix']=='input' and inp['version']=='0.3.0' and inp['commit']=='7f2dc1a7251d2b079fca32d0c7e5d4ff4824b546'
    assert (args.selector=='branch' and args.ref=='main' and dev['version']=='0.4.0') or (args.selector=='tag' and args.ref=='dev-v0.5.0' and dev['version']=='0.5.0')
    assert all(re.fullmatch('[0-9a-f]{40}',v[k]) for v in (dev,inp) for k in ('commit','tree'))
    E=args.evidence.resolve();E.mkdir();records=[]
    with tempfile.TemporaryDirectory(prefix='wang-canonical-dev-tool-') as temp:
        root=Path(temp);home=root/'home';user=root/'user';home.mkdir();user.mkdir();env=dict(os.environ,PATH=str(git_only),WANG_HOME=str(home),HOME=str(user),CWANG='0',GIT_ALLOW_PROTOCOL='',PYTHONDONTWRITEBYTECODE='1')
        def run(name,argv,cwd=None,network=False,expect=0,timeout=60,data=None):
            e=dict(env,GIT_ALLOW_PROTOCOL='https' if network else '')
            x=subprocess.run(argv,cwd=cwd or root,env=e,input=data,capture_output=True,timeout=timeout)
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
        tokens=[];pack=None;dev_receipt=None
        def step(target,post="selected",pre="enabled"):
            return {"id":target,"ordinal":0,"before":{"state":pre,"role":"button"},"after":{"id":target,"ordinal":0,"state":post,"role":"button"},"expectCode":"ok"}
        def stamp(frame):return ["--generation",frame["generation"],"--frame",frame["frame"],"--fingerprint",frame["fingerprint"]]
        def clean(result):assert not any(x in json.dumps(result) for x in ("synthetic-sequence-private","label","coords","data","value"))
        @contextlib.contextmanager
        def supervisor(label,instance,enable):
            nonlocal pack,dev_receipt
            output=root/("dev-output-"+label);log=root/("supervisor-"+label+".log")
            with log.open("wb") as stream:
                cmd=[sys.executable,str(TOOL),"dev",*flags(devp,"dev",output),"--instance",instance]
                if enable:cmd.append("--test-sequences")
                child=subprocess.Popen(cmd,env=env,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
                try:
                    deadline=time.monotonic()+90
                    while not (output/"control.json").is_file():
                        if child.poll() is not None:raise AssertionError(log.read_text(errors="replace")[-4000:])
                        assert time.monotonic()<deadline,"supervisor startup timeout";time.sleep(.05)
                    def call(test,op,*options,ok=True,steps=None):
                        data=None if steps is None else json.dumps(steps,separators=(",",":")).encode()
                        raw=run(label+"-"+test,[sys.executable,str(TOOL),op,"--output-root",str(output),*map(str,options)],expect=0 if ok else 1,timeout=90,data=data);v=json.loads(raw)
                        assert v["ok"] is ok and all(t.encode() not in raw for t in tokens);return v
                    def verify_status(test):
                        nonlocal pack,dev_receipt
                        status=call(test,"status");new_tokens=[(Path(status["run"])/"token").read_text(),(output/"control-token").read_text()]
                        assert all(re.fullmatch("[0-9a-f]{64}",t) for t in new_tokens);tokens.extend(new_tokens)
                        artifact=Path(status["artifact"]);assert sha(artifact)==status["sha256"]
                        pack=json.loads((artifact.parent/"wang.pack.json").read_text());dev_receipt=json.loads((artifact.parent/"receipt.json").read_text())
                        assert gui.verify_inspector_retention(pack,"dev") is True and pack["compiler_version"]=="1.0.11" and dev_receipt["inspector"] and dev_receipt["compilerSha256"]==COMPILER_SHA and dev_receipt["lockSha256"]==dl
                        (E/(label+"-"+test+"-pack.json")).write_bytes((artifact.parent/"wang.pack.json").read_bytes());(E/(label+"-"+test+"-package-receipt.json")).write_bytes((artifact.parent/"receipt.json").read_bytes());return status
                    verify_status("status")
                    yield call,verify_status
                    assert call("stop","stop")["code"]=="stopped" and child.wait(timeout=15)==0
                    assert not (output/"control.json").exists() and not (output/"control-token").exists()
                finally:
                    if child.poll() is None:
                        if (output/"control.json").is_file():
                            try:subprocess.run([sys.executable,str(TOOL),"stop","--output-root",str(output)],env=env,capture_output=True,timeout=10)
                            except Exception:pass
                        if child.poll() is None:
                            child.terminate()
                            try:child.wait(timeout=5)
                            except subprocess.TimeoutExpired:child.kill();child.wait()
            raw=log.read_bytes();assert all(t.encode() not in raw for t in tokens);(E/(label+"-supervisor.log")).write_bytes(raw)
        with supervisor("host-off","seq-host-off",False) as (call,status):
            f=call("inspect","inspect");r=call("disabled","test-sequence",*stamp(f),ok=False,steps=[step("first")]);assert r["code"]=="refused" and call("unchanged","inspect")==f
        with supervisor("app-off","no-app-ack",True) as (call,status):
            f=call("inspect","inspect");r=call("disabled","test-sequence",*stamp(f),ok=False,steps=[step("first")]);assert r["code"]=="refused" and call("unchanged","inspect")==f
        with supervisor("enabled","seq-enabled",True) as (call,status):
            f=call("initial","inspect");assert f["context"].endswith("0/0/0/0")
            bad=[step("first"),dict(step("second"),expectCode="other")];assert call("invalid-plan","test-sequence",*stamp(f),ok=False,steps=bad)["code"]=="refused" and call("invalid-unchanged","inspect")==f
            positive=call("positive","test-sequence",*stamp(f),steps=[step("first"),step("second")]);clean(positive);assert positive["completedSteps"]==2 and positive["steps"][-1]["afterFrame"]==3
            current=call("fresh","inspect");assert current["context"].endswith("1/1/0/0")
            stale=call("stale-frame","test-sequence",*stamp(f),ok=False,steps=[step("third")]);clean(stale);assert stale["steps"][0]["outcome"]=="pre-stale-frame" and not stale["steps"][0]["dispatchAttempted"]
            mid=call("mid-failure","test-sequence",*stamp(current),ok=False,steps=[step("third"),step("first"),step("second")]);clean(mid);assert mid["completedSteps"]==1 and len(mid["steps"])==2 and mid["steps"][-1]["outcome"]=="post-state-mismatch"
            after=call("after-mid","inspect");assert after["frame"]==5 and after["context"].endswith("2/1/1/0")
            assert call("rebuild","rebuild")["code"]=="restarted";status("rebuilt-status");fresh=call("rebuilt-inspect","inspect");assert fresh["generation"]!=after["generation"] and fresh["context"].endswith("0/0/0/0")
            assert call("stale-generation","test-sequence",*stamp(after),ok=False,steps=[step("third")])["code"]=="refused"
            prove=call("reack-positive","test-sequence",*stamp(fresh),steps=[step("first")]);clean(prove);assert prove["completedSteps"]==1
            # Rebuild only this owned synthetic source with readiness marker
            # disabled. Host remains opted in, but new app must re-ack.
            target=devp/"src/Main.wang";old=target.read_bytes();marker=b'name!="B"&&name!="no-app-ack"';assert old.count(marker)==1
            try:
                target.write_bytes(old.replace(marker,b"false"));assert call("rebuild-no-ack","rebuild")["code"]=="restarted";status("no-ack-status");noack=call("no-ack-inspect","inspect")
                assert noack["generation"]!=fresh["generation"] and noack["context"].endswith("0/0/0/0")
                assert call("no-ack-refusal","test-sequence",*stamp(noack),ok=False,steps=[step("first")])["code"]=="refused" and call("no-ack-unchanged","inspect")==noack
            finally:
                target.write_bytes(old)
        custody();assert sha(devp/"src/Main.wang")==sha(FIXTURE) and sha(relp/"src/Main.wang")==sha(RELEASE)
        edges=[dict(importer=m['id'],target=edge[1]) for m in pack['retention']['modules'] if not m['excluded'] for edge in m['packages'] if edge[0]=='GuiDev'];assert edges
        receipt=dict(compiler_sha256=COMPILER_SHA,dev_authority_sha256=sha(args.dev_authority),input_authority_sha256=sha(args.input_authority),dev_commit=dev['commit'],dev_tree=dev['tree'],dev_version=dev['version'],selector=args.selector,ref=args.ref,dev_lock_sha256=dl,input_lock_sha256=rl,dev_source_files=len(dev['rows']),input_source_files=len(inp['rows']),dev_strict=ds,release_strict=rs,actual_dev_edges=edges,dev_image_sha256=dev_receipt['sha256'],release_image_sha256=v['sha256'] if 'sha256' in v else None,actual='packaged canonical native dual-opt-in own synthetic test sequence, positive/mid-failure/stale/rebuild re-ack, ordinary Release positive and exact Dev Release refused, no physical/window/GPU claim',records=records)
        # Read the preserved actual Release package receipt rather than reuse a CLI variable.
        receipt['release_image_sha256']=json.loads((E/'release-package-receipt.json').read_text())['sha256'];(E/'ActualReceipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print('canonical-packaged-sequence-ok',sha(E/'ActualReceipt.json'),'Dev files',len(dev['rows']),'Release files',len(inp['rows']),flush=True)

if __name__=='__main__':main()
