#!/usr/bin/env python3
"""Actual official Git-installed canonical Dev supervisor + ordinary Release.
Synthetic no-window CPU framebuffer only; exact reviewed package source authority required.
"""
import argparse,contextlib,hashlib,importlib.util,json,os,re,shutil,struct,subprocess,sys,tempfile,time,tomllib
from pathlib import Path
TOOL=Path(__file__).resolve().parents[2]/"scripts"/"gui_dev.py"
assert hashlib.sha256(TOOL.read_bytes()).hexdigest()=="930520237f62552fa7df7288787e0b116e74f7b753361994396c6b13dd55d6d5"
spec=importlib.util.spec_from_file_location("gui_canonical_actual",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
FIXTURE=Path(__file__).with_name("CanonicalCaptureProbe.wang");RELEASE=Path(__file__).with_name("CanonicalReleaseProbe.wang")
COMPILER_SHA="da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b"
ORIGIN="https://github.com/neko233-com/wang-gui"

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def gitblob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--compiler',type=Path,required=True);parser.add_argument('--git-only',type=Path,required=True,help='Explicit directory containing only an executable git or git symlink');parser.add_argument('--dev-authority',type=Path,required=True);parser.add_argument('--input-authority',type=Path,required=True);parser.add_argument('--selector',choices=('branch','tag'),required=True);parser.add_argument('--ref',required=True);parser.add_argument('--evidence',type=Path,required=True);args=parser.parse_args()
    compiler=args.compiler.resolve(strict=True);git_only=args.git_only.resolve(strict=True);assert git_only.is_dir() and sorted(p.name for p in git_only.iterdir())==['git'] and (git_only/'git').is_file() and os.access(git_only/'git',os.X_OK);assert sha(compiler)==COMPILER_SHA;assert sha(FIXTURE)=='9083f7e76d45a0a80da9a52e54bcfdd5ece091512aa83c570216bd772ec87f53' and sha(RELEASE)=='494a2168c4898fce6c42fcbeb9b3ef24c5397d76b537fee498a5c9f720300998'
    dev=json.loads(args.dev_authority.read_text());inp=json.loads(args.input_authority.read_text());assert dev['prefix']=='dev' and inp['prefix']=='input' and inp['version']=='0.3.0' and inp['commit']=='7f2dc1a7251d2b079fca32d0c7e5d4ff4824b546'
    assert args.selector=='tag' and args.ref=='dev-v0.12.0' and dev['version']=='0.12.0' and len(dev['rows'])==64 and dev['commit']=='bdd9b8124a34b53ebe3ac171560d381596f2b3f6'
    assert all(re.fullmatch('[0-9a-f]{40}',v[k]) for v in (dev,inp) for k in ('commit','tree'))
    E=args.evidence.resolve();E.mkdir();records=[]
    with tempfile.TemporaryDirectory(prefix='wang-canonical-dev-tool-') as temp:
        root=Path(temp).resolve();home=root/'home';user=root/'user';home.mkdir();user.mkdir();env=dict(os.environ,PATH=str(git_only),WANG_HOME=str(home),HOME=str(user),CWANG='0',GIT_ALLOW_PROTOCOL='',PYTHONDONTWRITEBYTECODE='1')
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
        tokens=[];packs=[]
        def stamp(frame):return ["--generation",frame["generation"],"--frame",frame["frame"],"--fingerprint",frame["fingerprint"]]
        def bmp(seed):
            # Independent struct-based header, explicit bottom-up full BGRA oracle.
            return struct.pack("<2sIHHI",b"BM",102,0,0,54)+struct.pack("<IiiHHIIiiII",40,4,3,1,32,0,48,0,0,0,0)+bytes(c for y in reversed(range(3)) for x in range(4) for c in ((seed+13*x+17*y)%256,(2*seed+7*x+19*y)%256,(3*seed+11*x+23*y)%256,255))
        def proof(label,result,previous,seed,owned_run):
            assert result["captureVerified"] is True and result["frame"]==previous["frame"] and result["fingerprint"]==previous["fingerprint"]
            receipt=result["captureReceipt"];assert receipt["frame"]==previous["frame"] and receipt["fingerprint"]==previous["fingerprint"] and receipt["width"]==4 and receipt["height"]==3 and receipt["byteLength"]==102
            assert Path(result["run"])==owned_run and re.fullmatch(r"Capture[1-9][0-9]*\.bmp",receipt["name"])
            path=owned_run/receipt["name"];data=path.read_bytes();reference=bmp(seed)
            assert data==reference and len(data)==102 and hashlib.sha256(reference).hexdigest()==receipt["sha256"]
            (E/(label+".bmp")).write_bytes(data)
            print(label,"exact full BMP",receipt["sha256"],flush=True);return receipt["sha256"]
        @contextlib.contextmanager
        def supervisor(label,instance):
            output=root/("dev-output-"+label);log=root/("supervisor-"+label+".log")
            with log.open("wb") as stream:
                cmd=[sys.executable,str(TOOL),"dev",*flags(devp,"dev",output),"--instance",instance,"--offscreen"]
                child=subprocess.Popen(cmd,env=env,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
                try:
                    deadline=time.monotonic()+90
                    while not (output/"control.json").is_file():
                        if child.poll() is not None:raise AssertionError(log.read_text(errors="replace")[-4000:])
                        assert time.monotonic()<deadline,"supervisor startup timeout";time.sleep(.05)
                    def call(test,op,*options,ok=True):
                        raw=run(label+"-"+test,[sys.executable,str(TOOL),op,"--output-root",str(output),*map(str,options)],expect=0 if ok else 1,timeout=90);v=json.loads(raw);assert v["ok"] is ok and all(t.encode() not in raw for t in tokens);return v
                    status=call("status","status");assert status["surface"]=="offscreen";owned_run=Path(status["run"]);assert owned_run.parent==output and owned_run.name.startswith("run-")
                    new_tokens=[(owned_run/"token").read_text(),(output/"control-token").read_text()];assert all(re.fullmatch("[0-9a-f]{64}",t) for t in new_tokens);tokens.extend(new_tokens)
                    artifact=Path(status["artifact"]);assert sha(artifact)==status["sha256"]
                    pack=json.loads((artifact.parent/"wang.pack.json").read_text());receipt=json.loads((artifact.parent/"receipt.json").read_text())
                    assert gui.verify_inspector_retention(pack,"dev") is True and pack["compiler_version"]=="1.0.11" and receipt["inspector"] and receipt["compilerSha256"]==COMPILER_SHA and receipt["lockSha256"]==dl
                    (E/(label+"-pack.json")).write_bytes((artifact.parent/"wang.pack.json").read_bytes());(E/(label+"-package-receipt.json")).write_bytes((artifact.parent/"receipt.json").read_bytes())
                    packs.append(dict(instance=instance,artifact_sha256=status["sha256"]))
                    yield call,owned_run
                    assert call("stop","stop")["code"]=="stopped" and child.wait(timeout=15)==0
                    assert not (output/"control.json").exists() and not (output/"control-token").exists() and not owned_run.exists() and not list(output.glob("run-*"))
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
        def snapshot_evidence(call,label,frame):
            projected=[{k:row[k] for k in ("id","ordinal","role","states","parent")} for row in frame["controls"]]
            full=call(label+"-full","semantic-snapshot","--limit",32,*stamp(frame));assert full["total"]==7 and full["offset"]==0 and full["nextOffset"]==-1 and full["controls"]==projected
            for at in (0,3,6):
                page=call(label+"-part-"+str(at),"semantic-snapshot","--offset",at,"--limit",3,*stamp(frame))
                assert page["total"]==7 and page["offset"]==at and page["controls"]==projected[at:at+3] and page["nextOffset"]==(at+3 if at+3<7 else -1)
        def erows(page):return [(x["sequence"],x["revision"],x["kind"],x["outcome"]) for x in page["events"]]
        def check_capture_event(call,label,frame,before,outcome):
            page=call(label,"events","--after",before,*stamp(frame));rows=erows(page);captures=[x for x in rows if x[2]=="capture"]
            assert len(captures)==2 and captures[0][3]=="admitted" and captures[1][3]==outcome
            return rows
        with supervisor("A","A") as (a,arun), supervisor("B","B") as (b,brun):
            ia=a("inspect","inspect");ib=b("inspect","inspect");assert ia["verifiedCapture"] and ib["verifiedCapture"] and ia["fingerprint"]!=ib["fingerprint"] and arun!=brun
            assert erows(a("initial-events","events","--after",0,*stamp(ia)))==[(1,1,"publication","advanced")]
            assert erows(b("initial-events","events","--after",0,*stamp(ib)))==[(1,1,"publication","advanced")]
            snapshot_evidence(a,"evidence-initial",ia)
            snapshot_evidence(b,"evidence-initial",ib)
            gold_a=hashlib.sha256(bmp(11)).hexdigest();gold_b=hashlib.sha256(bmp(53)).hexdigest()
            for label,opts in (("no-verified",["--expect-sha256",gold_a]),("uppercase",["--verified","--expect-sha256",gold_a.upper()]),("short",["--verified","--expect-sha256",gold_a[:-1]])):
                refusal=a("expect-"+label,"capture",*opts,*stamp(ia),ok=False);assert refusal["code"]=="refused" and "requires --verified" in refusal["message"]
            assert not list(arun.glob("*.bmp")) and a("expect-unchanged","inspect")==ia
            assert not erows(a("expect-events-unchanged","events","--after",1,*stamp(ia)))
            ra=a("capture","capture","--verified","--expect-sha256",gold_a,*stamp(ia));rb=b("capture","capture","--verified","--expect-sha256",gold_b,*stamp(ib))
            assert ra["captureExpectation"]==rb["captureExpectation"]=="matched"
            ha=proof("A-positive",ra,ia,11,arun);hb=proof("B-positive",rb,ib,53,brun);assert ha!=hb
            assert check_capture_event(a,"capture-events",ia,1,"queued-ok")==[(2,1,"capture","admitted"),(3,1,"capture","queued-ok")]
            assert check_capture_event(b,"capture-events",ib,1,"queued-ok")==[(2,1,"capture","admitted"),(3,1,"capture","queued-ok")]
            assert a("after-capture","inspect")==ia and b("after-capture","inspect")==ib
            assert a("change","action","--id","change",*stamp(ia))["ok"]
            current=a("new-frame","inspect");assert current["frame"]>ia["frame"] and current["fingerprint"]!=ia["fingerprint"]
            before=a("before-stale-events","events","--after",0,*stamp(current));latest=before["latestSequence"]
            assert a("stale","capture","--verified","--expect-sha256",gold_a,*stamp(ia),ok=False)["code"]=="stale-frame"
            assert not erows(a("after-stale-events","events","--after",latest,*stamp(current))) and len(list(arun.glob("*.bmp")))==1
            snapshot_evidence(a,"evidence-changed",current)
            q=a("capture-changed","capture","--verified",*stamp(current));assert proof("A-changed",q,current,97,arun)!=ha
            assert "captureExpectation" not in q and len(list(arun.glob("*.bmp")))==2
            before=a("expect-before-mismatch","events","--after",0,*stamp(current))
            mismatch=a("expect-mismatch","capture","--verified","--expect-sha256",gold_b,*stamp(current),ok=False)
            assert mismatch["code"]=="capture-sha256-mismatch" and mismatch["captureExpectation"]=="mismatch" and mismatch["captureVerified"] is True
            assert proof("A-mismatch-actual",mismatch,current,97,arun)==q["captureReceipt"]["sha256"]
            assert a("expect-after-mismatch","inspect")==current and len(list(arun.glob("*.bmp")))==3
            check_capture_event(a,"expect-mismatch-events",current,before["latestSequence"],"queued-ok")
            for mode,code,outcome in (("invalidate","capture-stale","queued-error"),("legacy","capture-receipt-required","queued-error"),("unsafe","capture-invalid","queued-error"),("reuse","capture-invalid","queued-error"),("badfile","refused","queued-ok"),("badheader","refused","queued-ok")):
                st=a(mode+"-before","inspect");assert a(mode+"-mode","action","--id",mode,*stamp(st))["ok"]
                current=a(mode+"-current","inspect");before=a(mode+"-events-before","events","--after",0,*stamp(current))
                f=a(mode+"-refusal","capture","--verified",*stamp(current),ok=False);assert f["code"]==code and "captureReceipt" not in f and not f.get("captureVerified")
                if mode=="badfile":assert "bounded BMP" in f["message"] and (arun/"Bad.bmp").read_bytes()==bytes(5)
                if mode=="badheader":assert "BMP header" in f["message"] and (arun/"BadHeader.bmp").read_bytes()==bytes(102)
                post=a(mode+"-after","inspect");rows=check_capture_event(a,mode+"-events-after",post,before["latestSequence"],outcome)
                if mode=="invalidate":assert post["frame"]>current["frame"] and any(x[2]=="publication" for x in rows)
                else:assert post==current
            assert (arun/"Capture1.bmp").read_bytes()==bmp(11) and (arun/"Capture2.bmp").read_bytes()==bmp(97) and (arun/"Capture3.bmp").read_bytes()==bmp(97)
            assert {p.name for p in arun.glob("*.bmp")}=={"Capture1.bmp","Capture2.bmp","Capture3.bmp","Bad.bmp","BadHeader.bmp"} and not (arun/"Never.bmp").exists() and not (arun.parent/"escape.bmp").exists()
            assert b("isolation","inspect")==ib and list(brun.glob("*.bmp"))==[brun/"Capture1.bmp"] and (brun/"Capture1.bmp").read_bytes()==bmp(53)
        with supervisor("no-opt-in","no-capture") as (call,run_root):
            f=call("inspect","inspect");assert not f["verifiedCapture"];q=call("refusal","capture","--verified","--expect-sha256",hashlib.sha256(bmp(11)).hexdigest(),*stamp(f),ok=False);assert q["code"]=="capture-unavailable" and "captureReceipt" not in q
            assert call("unchanged","inspect")==f and erows(call("events","events","--after",0,*stamp(f)))==[(1,1,"publication","advanced")] and not list(run_root.glob("*.bmp"))
        custody();assert sha(devp/"src/Main.wang")==sha(FIXTURE) and sha(relp/"src/Main.wang")==sha(RELEASE)
        receipt=dict(compiler_sha256=COMPILER_SHA,dev_authority_sha256=sha(args.dev_authority),input_authority_sha256=sha(args.input_authority),dev_commit=dev["commit"],dev_tree=dev["tree"],dev_version=dev["version"],selector=args.selector,ref=args.ref,dev_lock_sha256=dl,input_lock_sha256=rl,dev_source_files=len(dev["rows"]),input_source_files=len(inp["rows"]),dev_strict=ds,release_strict=rs,packed=packs,actual="canonical native own synthetic CPU framebuffer and compact semantic snapshot pages exact same frame evidence, actual verified BMP, prior expected SHA/controls; no GPU or physical",records=records)
        (E/"ActualReceipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n");print("canonical-packaged-cpu-capture-ok",sha(E/"ActualReceipt.json"),flush=True)
if __name__=="__main__":main()
