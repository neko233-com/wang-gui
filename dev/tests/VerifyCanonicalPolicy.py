#!/usr/bin/env python3
"""Synthetic exact canonical Dev manifest/retention policy negatives."""
import copy,importlib.util,json
from pathlib import Path
TOOL=Path(__file__).resolve().parents[2]/"scripts"/"gui_dev.py"
spec=importlib.util.spec_from_file_location("gui_canonical_policy",TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
ORIGIN="https://github.com/neko233-com/wang-gui";ENTRY="src/Main.wang";COMMIT="a"*40

def manifest(alias="GuiDev",origin=ORIGIN,subdir="dev",selector="branch",name="main",extra=""):
    prefix='[package]\nname="fixture"\nversion="0.1.0"\nentry="src/Main.wang"\n'
    if alias is None:return prefix.encode()
    return (prefix+'[dependencies]\n'+alias+'={git_package={origin='+json.dumps(origin)+',subdir='+json.dumps(subdir)+','+selector+'='+json.dumps(name)+extra+'}}\n').encode()

def row(alias="GuiDev",origin=ORIGIN,subdir="dev",selector="branch",name="main",commit=COMMIT):
    r=dict(name=alias,git=origin,selector=selector,tag=name,commit=commit)
    if subdir is not None:r["subdir"]=subdir
    return r

def lock(*rows,version=3):
    text="version = "+str(version)+"\n"
    for r in rows:
        text+="\n[[packages]]\n"+"".join(k+" = "+json.dumps(v)+"\n" for k,v in r.items())
    return text.encode()

def check(m,l,profile="dev"):return gui.validate_manifest(m,l,profile,ENTRY)

def refused(fn):
    try:fn()
    except gui.Refused:return
    raise AssertionError("expected exact canonical policy refusal")

def mod(i,file,imports=(),packages=(),excluded=False):return dict(id=i,file=file,imports=list(imports),packages=[list(x) for x in packages],excluded=excluded)

def report(modules,entry=0,plugins=False):return dict(format="wang-pack/1",entry_module=entry,retention=dict(format="wang-retention/1",plugins=plugins,modules=list(modules)))

def main():
    assert check(manifest(),lock(row()))["package"]["entry"]==ENTRY
    assert check(manifest(selector="tag",name="dev-v0.2.0"),lock(row(selector="tag",name="dev-v0.2.0")))
    assert check(manifest(alias="Input",subdir="input",selector="tag",name="input-v0.3.0"),lock(row(alias="Input",subdir="input",selector="tag",name="input-v0.3.0")),"release")
    assert check(manifest(alias=None),lock(),"release")
    bad=[(manifest(),lock(row(),version=2)),(manifest(),lock(row(),version=1)),(manifest(),lock()),(manifest(),lock(row(),row())),(manifest(),lock(row(),row(origin="https://github.com/foreign/wang-gui"))),
         (manifest(),lock(row(selector="tag",name="dev-v0.2.0"))),(manifest(),lock(row(name="different"))),(manifest(),lock(row(origin="https://github.com/foreign/wang-gui"))),
         (manifest(origin="https://github.com/foreign/wang-gui"),lock(row(origin="https://github.com/foreign/wang-gui"))),
         (manifest(origin=ORIGIN+".git"),lock(row(origin=ORIGIN+".git"))),(manifest(subdir="other"),lock(row(subdir="other"))),
         (manifest(),lock(row(subdir=None))),(manifest(),lock(row(commit="a"*39))),(manifest(),lock(row(commit="a"*64))),
         (manifest(alias="gui_dev"),lock(row(alias="gui_dev"))),(manifest(alias="Inspector"),lock(row(alias="Inspector"))),
         (manifest(name="feature"),lock(row(name="feature"))),(manifest(selector="tag",name="v0.7.0"),lock(row(selector="tag",name="v0.7.0"))),
         (manifest(selector="tag",name="dev-v00.2.0"),lock(row(selector="tag",name="dev-v00.2.0"))),
         (manifest(extra=',tag="dev-v0.2.0"'),lock(row())),(manifest(),b'version = 3\npackages="invalid"\n'),(b'package="invalid"',lock(row()))]
    for m,l in bad:refused(lambda m=m,l=l:check(m,l))
    for m,l in ((manifest(),lock(row())),(manifest(alias="Other"),lock(row(alias="Other"))),(manifest(alias=None),lock(row(alias="Other"))),(manifest(alias="gui_dev",origin="https://github.com/other/pkg",subdir="x"),lock(row(alias="gui_dev",origin="https://github.com/other/pkg",subdir="x"))),(manifest(alias="Other",origin=ORIGIN+".git"),lock(row(alias="Other",origin=ORIGIN+".git"))),(manifest(alias="Other",origin="git@github.com:neko233-com/wang-gui.git"),lock(row(alias="Other",origin="git@github.com:neko233-com/wang-gui.git")))):refused(lambda m=m,l=l:check(m,l,"release"))
    good=report([mod(0,"Main.wang",[1],[("GuiDev",1)]),mod(1,"Dev.wang")]);assert gui.verify_inspector_retention(good,"dev") is True
    ordinary=report([mod(0,"Main.wang",[1],[("Input",1)]),mod(1,"Dev.wang")]);assert gui.verify_inspector_retention(ordinary,"release") is False # basename alone not package identity
    refused(lambda:gui.verify_inspector_retention(good,"release"));refused(lambda:gui.verify_inspector_retention(ordinary,"dev"))
    mutations=[lambda x:x["retention"].update(plugins=True),lambda x:x.update(format="other"),lambda x:x.update(entry_module=99),lambda x:x["retention"]["modules"][0].update(excluded=True),lambda x:x["retention"]["modules"][1].update(excluded=True),lambda x:x["retention"]["modules"][0].update(packages=[["gui_dev",1]]),lambda x:x["retention"]["modules"][0].update(packages=[["GuiDev",99]]),lambda x:x["retention"]["modules"][0].update(imports=[]),lambda x:x["retention"]["modules"][1].update(file="Other.wang"),lambda x:x["retention"]["modules"][1].update(id=0)]
    for modify in mutations:
        v=copy.deepcopy(good);modify(v);refused(lambda v=v:gui.verify_inspector_retention(v,"dev"))
    unreachable=report([mod(0,"Main.wang"),mod(1,"Other.wang",[2],[("GuiDev",2)]),mod(2,"Dev.wang")]);refused(lambda:gui.verify_inspector_retention(unreachable,"dev"))
    two=report([mod(0,"Main.wang",[1,2],[("GuiDev",1),("GuiDev",2)]),mod(1,"Dev.wang"),mod(2,"Dev.wang")]);refused(lambda:gui.verify_inspector_retention(two,"dev"))
    retired=report([mod(0,"Main.wang",[1]),mod(1,"/old/gui_dev/Dev.wang")]);refused(lambda:gui.verify_inspector_retention(retired,"release"))
    disguised=report([mod(0,"Main.wang",[1],[("gui_dev",1)]),mod(1,"Dev.wang",excluded=True)]);refused(lambda:gui.verify_inspector_retention(disguised,"release"))
    print("canonical-policy-ok dev=branch/tag v3 exact origin/ref/commit and reachable edge; retired/v2/spoof/dangling/Release refusals; ordinary Release positive")

if __name__=="__main__":main()
