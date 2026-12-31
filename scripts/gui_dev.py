#!/usr/bin/env python3
"""Bounded, local Wang GUI Dev/Release packaging. No GUI runtime bridge."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import tomllib

SCHEMA = "wang-gui-tool/1"
MAX_FILES = 4096
MAX_SOURCE = 64 << 20
MAX_FILE = 8 << 20
MAX_ARTIFACT = 128 << 20
MAX_DIAGNOSTIC = 64 << 10
GEN = re.compile(r"[0-9a-f]{32}\Z")
SHA = re.compile(r"[0-9a-f]{64}\Z")
NAME = re.compile(r"[A-Za-z0-9_-]{1,64}\Z")


class Refused(Exception):
    pass


def fail(message):
    raise Refused(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_digest(path, limit=MAX_ARTIFACT):
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode) or st.st_size > limit:
        fail("expected bounded regular file")
    with path.open("rb") as stream:
        hasher = hashlib.sha256()
        size = 0
        for chunk in iter(lambda: stream.read(65536), b""):
            size += len(chunk)
            if size > limit:
                fail("file limit")
            hasher.update(chunk)
    return hasher.hexdigest()


def local_file(root, relative):
    if not relative or "\\" in relative:
        fail("project paths must be slash-relative")
    path = Path(relative)
    if path.is_absolute() or any(part in ("", ".", "..") for part in relative.split("/")):
        fail("invalid relative path")
    current = root
    for part in path.parts:
        current = current / part
        st = current.lstat()
        if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
            fail("symlinks/reparse points are not snapshot inputs")
    return current


def read_bounded(path, cap):
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode) or st.st_size > cap:
        fail("invalid or oversized file")
    with path.open("rb") as stream:
        data = stream.read(cap + 1)
    if len(data) > cap:
        fail("file limit")
    return data


def json_read(path, cap=MAX_FILE):
    return json.loads(read_bounded(path, cap))


def atomic_json(path, value):
    data = (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".pending-", delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def windows_host():
    # Use native Win32 owner DACL/job helpers, never chmod as Windows ACL.
    # The script directory is explicit even when imported by a test harness.
    import importlib.util
    spec = importlib.util.spec_from_file_location("_wang_gui_windows_host", Path(__file__).with_name("gui_windows_host.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_WINDOWS = windows_host() if os.name == "nt" else None


def private_dir(path, create=False):
    if _WINDOWS:
        return _WINDOWS.create_private_directory(path) if create else _WINDOWS.verify_private(path, directory=True, protected=True)
    if os.name != "posix":
        fail("private directory proof unavailable on this host")
    if create:
        path.mkdir(mode=0o700)
    st = path.lstat()
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077:
        fail("private owner directory required")
    return path.resolve(strict=True)


def private_file(path):
    if _WINDOWS:
        _WINDOWS.verify_private(path, directory=False)
    else:
        st = path.lstat()
        if not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077:
            fail("invalid private capability file")


@contextmanager
def owned_temp(root):
    path = private_dir(root / (".candidate-" + secrets.token_hex(16)), create=True)
    try:
        yield path
    finally:
        # Verify exact owned path before recursive removal on both platforms.
        if path.parent != root or not path.name.startswith(".candidate-") or private_dir(path) != path:
            fail("changed candidate area; cleanup refused")
        shutil.rmtree(path)


def owned_child(argv, cwd, env=None):
    if _WINDOWS:
        return _WINDOWS.Child(argv, cwd, env)
    return subprocess.Popen(argv, cwd=cwd, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, start_new_session=True)


def signal_child(child, force=False):
    if _WINDOWS:
        child.terminate()  # private job, never a PID lookup
    elif child.poll() is None:
        import signal
        try:
            os.killpg(child.pid, signal.SIGKILL if force else signal.SIGTERM)
        except ProcessLookupError:
            pass


def finish_child(child, tail):
    try:
        if _WINDOWS:
            child.close()  # includes remaining job children and active-count check
        else:
            child.wait(timeout=5)
    finally:
        if tail:
            tail.finish()


def owned_root(raw, profile):
    path = Path(raw).expanduser().absolute()
    if path.exists():
        root = private_dir(path)
        mark = json_read(root / "owner.json", 4096)
        if mark != {"schema": SCHEMA, "profile": profile}:
            fail("output root not owned by this profile")
    else:
        root = private_dir(path, create=True)
        atomic_json(root / "owner.json", {"schema": SCHEMA, "profile": profile})
    return root


DEV_ORIGIN="https://github.com/neko233-com/wang-gui"
DEV_ALIAS="GuiDev"
DEV_TAG=re.compile(r"dev-v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\Z")


def reserved_inspector_alias(name):
    return isinstance(name,str) and name.casefold() in ("guidev","gui_dev")


def official_dev_origin(origin,subdir):
    # Recognize known equivalent origin spellings only to REFUSE alternate
    # inspector declarations. Dev admission below requires the exact literal.
    if not isinstance(origin,str) or subdir!="dev":return False
    value=origin.rstrip("/").lower().removesuffix(".git")
    return value in (DEV_ORIGIN,"git@github.com:neko233-com/wang-gui","ssh://git@github.com/neko233-com/wang-gui","git://github.com/neko233-com/wang-gui")


def validate_manifest(manifest, lock, profile, entry):
    doc=tomllib.loads(manifest.decode("utf-8"));pinned=tomllib.loads(lock.decode("utf-8"))
    package=doc.get("package",{})
    if profile not in ("dev","release") or not isinstance(package,dict) or package.get("entry")!=entry:
        fail("manifest entry/profile mismatch")
    if type(pinned.get("version")) is not int or pinned["version"]!=3:
        fail("exact v3 lock required")
    deps=doc.get("dependencies",{});packages=pinned.get("packages",[])
    if not isinstance(deps,dict) or not isinstance(packages,list) or not all(isinstance(row,dict) for row in packages):
        fail("invalid dependency/lock graph")
    def source(dependency):
        value=dependency.get("git_package",{}) if isinstance(dependency,dict) else {}
        return value if isinstance(value,dict) else {}
    dev_keys={key for key,value in deps.items() if official_dev_origin(source(value).get("origin"),source(value).get("subdir"))}
    locked_dev=[row for row in packages if official_dev_origin(row.get("git"),row.get("subdir"))]
    aliases=set(deps)|{row.get("name") for row in packages if isinstance(row.get("name"),str)}
    if any(reserved_inspector_alias(name) and name!=DEV_ALIAS for name in aliases):
        fail("retired inspector alias refused; use canonical GuiDev")
    if profile=="dev":
        if dev_keys!={DEV_ALIAS} or len(locked_dev)!=1 or locked_dev[0].get("name")!=DEV_ALIAS or sum(row.get("name")==DEV_ALIAS for row in packages)!=1:
            fail("Dev requires one exact locked canonical GuiDev package")
        dependency=deps[DEV_ALIAS];declared=source(dependency)
        if dependency.keys()!={"git_package"} or declared.get("origin")!=DEV_ORIGIN or declared.get("subdir")!="dev":
            fail("invalid canonical GuiDev origin/subdir")
        if declared.keys()=={"origin","subdir","branch"} and declared.get("branch")=="main":
            selector="branch";name="main"
        elif declared.keys()=={"origin","subdir","tag"} and isinstance(declared.get("tag"),str) and DEV_TAG.fullmatch(declared["tag"]):
            selector="tag";name=declared["tag"]
        else:fail("GuiDev requires explicit main branch or dev-vX.Y.Z tag")
        row=locked_dev[0];commit=row.get("commit")
        if row.keys()!={"name","git","selector","tag","subdir","commit"} or row["git"]!=DEV_ORIGIN or row["subdir"]!="dev" or row["selector"]!=selector or row["tag"]!=name or not isinstance(commit,str) or not re.fullmatch(r"[0-9a-f]{40}",commit):
            fail("canonical GuiDev manifest/lock selector or exact commit mismatch")
    elif dev_keys or locked_dev or DEV_ALIAS in aliases:
        fail("Release cannot declare or lock GuiDev inspector")
    for package in packages:
        commit=package.get("commit","")
        if not isinstance(commit,str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}",commit):
            fail("lock package lacks exact commit")
    return doc


def verify_inspector_retention(report,profile):
    # Actual compiler report schema: exact entry and graph of module IDs,
    # imports and named package edges. The manifest+v3 lock independently
    # binds canonical Git origin/ref; the report proves retained reachability.
    if profile not in ("dev","release") or not isinstance(report,dict) or report.get("format")!="wang-pack/1":
        fail("invalid native package retention report")
    retention=report.get("retention")
    if not isinstance(retention,dict) or retention.get("format")!="wang-retention/1" or retention.get("plugins") is not False:
        fail("invalid native no-plugin retention report")
    modules=retention.get("modules");entry=report.get("entry_module")
    if not isinstance(modules,list) or not 1<=len(modules)<=16384 or not exact_integer(entry,0,2147483647):
        fail("invalid native module inventory")
    by_id={}
    for m in modules:
        if not isinstance(m,dict) or not exact_integer(m.get("id"),0,2147483647) or m["id"] in by_id or type(m.get("excluded")) is not bool or not isinstance(m.get("file"),str) or not 1<=len(m["file"])<=4096 or not isinstance(m.get("imports"),list) or not isinstance(m.get("packages"),list):
            fail("invalid or duplicate native module")
        if not all(exact_integer(i,0,2147483647) for i in m["imports"]) or not all(isinstance(edge,list) and len(edge)==2 and isinstance(edge[0],str) and exact_integer(edge[1],0,2147483647) for edge in m["packages"]):
            fail("invalid native module edge")
        by_id[m["id"]]=m
    if entry not in by_id or by_id[entry]["excluded"]:
        fail("native entry not retained")
    for m in modules:
        if any(i not in by_id for i in m["imports"]) or any(edge[1] not in by_id for edge in m["packages"]):
            fail("dangling native module edge")
    reachable=set();pending=[entry]
    while pending:
        i=pending.pop()
        if i in reachable or by_id[i]["excluded"]:continue
        reachable.add(i);pending.extend(by_id[i]["imports"])
    targets=set()
    for m in modules:
        file=m["file"].replace("\\","/").lower();parts=file.split("/")
        if len(parts)>=2 and parts[-2] in ("gui_dev","guidev") and parts[-1]=="dev.wang" and not m["excluded"] and profile=="release":
            fail("Release retained inspector module path")
        for alias,target in m["packages"]:
            if not reserved_inspector_alias(alias):continue
            if alias!=DEV_ALIAS:fail("retired inspector retention alias refused")
            if profile=="release":fail("Release contains inspector import edge")
            target_module=by_id[target];target_file=target_module["file"].replace("\\","/").split("/")[-1]
            if target_file!="Dev.wang" or target not in m["imports"]:
                fail("canonical GuiDev edge does not name Dev.wang")
            if m["id"] in reachable and target in reachable:targets.add(target)
    if profile=="dev" and len(targets)!=1:
        fail("Dev requires one reachable retained canonical GuiDev Dev.wang")
    return profile=="dev"


def snapshot(project, source_roots, entry, dest):
    seen = set()
    files = []
    visited = 0
    for rel in source_roots:
        source = local_file(project, rel)
        if source.is_file():
            paths = [source]
        elif source.is_dir():
            paths = []
            for directory, dirs, names in os.walk(source, followlinks=False):
                for name in sorted(dirs + names):
                    visited += 1
                    if visited > MAX_FILES * 2:
                        fail("source directory entry limit")
                    child = Path(directory) / name
                    st = child.lstat()
                    if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
                        fail("symlink/reparse point in source root")
                    if name.startswith(".") or name in ("build", "dist", "__pycache__"):
                        fail("hidden/generated source input refused")
                paths.extend(Path(directory) / name for name in sorted(names) if name.endswith(".wang"))
                if len(paths) > MAX_FILES:
                    fail("source file limit")
        else:
            fail("source input is not regular file or directory")
        for file in paths:
            if file.suffix != ".wang":
                fail("only explicit Wang source snapshot is supported")
            relative = file.relative_to(project).as_posix()
            if relative in seen:
                fail("overlapping source roots")
            seen.add(relative)
            files.append((relative, file))
            if len(files) > MAX_FILES:
                fail("source file limit")
    if entry not in seen:
        fail("entry not in source snapshot")
    hasher = hashlib.sha256()
    total = 0
    for relative, file in sorted(files):
        data = read_bounded(file, MAX_FILE)
        total += len(data)
        if total > MAX_SOURCE:
            fail("source byte budget")
        name = relative.encode("utf-8")
        hasher.update(len(name).to_bytes(4, "big"))
        hasher.update(name)
        hasher.update(len(data).to_bytes(8, "big"))
        hasher.update(data)
        target = dest / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return hasher.hexdigest(), len(files), total


def run_build(args, root):
    compiler = Path(args.compiler).expanduser().resolve(strict=True)
    if not SHA.fullmatch(args.compiler_sha256) or file_digest(compiler, 512 << 20) != args.compiler_sha256:
        fail("compiler SHA-256 mismatch")
    project = Path(args.project).expanduser().resolve(strict=True)
    if not project.is_dir():
        fail("project directory required")
    manifest = read_bounded(local_file(project, args.manifest), MAX_FILE)
    lock = read_bounded(local_file(project, args.lock), MAX_FILE)
    validate_manifest(manifest, lock, args.profile, args.entry)
    # Build into an owned sibling temp directory; never remove or replace an
    # existing published generation until an independent candidate succeeds.
    with owned_temp(root) as scratch:
        source = scratch / "source"
        private_dir(source, create=True)
        source_hash, count, size = snapshot(project, args.source, args.entry, source)
        (source / "wang.toml").write_bytes(manifest)
        (source / "wang.lock").write_bytes(lock)
        out = scratch / "out"
        command = [str(compiler), "build", str(source), "--target", "native", "--mode", args.mode,
                   "--no-plugins", "--error-format", "json", "-o", str(out)]
        # One bounded memory-only drain on both POSIX and Windows, no pipe
        # selector on Windows (anonymous pipes are not socket-selectable).
        build_env=dict(os.environ,CWANG="0")
        child = owned_child(command, source, build_env)
        tail = AppTail(child.stdout)
        try:
            child.wait(timeout=args.timeout)
        except subprocess.TimeoutExpired:
            signal_child(child, force=True)
            fail("build timeout")
        except BaseException:
            signal_child(child, force=True)
            raise
        finally:
            finish_child(child, tail)
        if child.returncode != 0:
            return {"ok": False, "code": "build-failed", "exit": child.returncode,
                    "diagnostics": tail.text()}
        if file_digest(compiler, 512 << 20) != args.compiler_sha256:
            fail("compiler changed during candidate")
        if (source/"wang.toml").read_bytes() != manifest or (source/"wang.lock").read_bytes() != lock:
            fail("build changed pinned manifest or lock")
        report = json_read(out / "wang.pack.json")
        if report.get("target") != "bin-aot" or report.get("mode") != args.mode:
            fail("candidate not expected native profile")
        used_inspector=verify_inspector_retention(report,args.profile)
        image=report["retention"].get("image",{})
        name = image.get("file", "")
        if not name or Path(name).name != name or "/" in name or "\\" in name:
            fail("invalid image path in package report")
        executable = out / name
        image_hash = file_digest(executable)
        if image.get("bytes") != executable.lstat().st_size:
            fail("package image size mismatch")
        # No objects, compiler caches, source tree or debug logs in the
        # published executable package. The report is the evidence receipt.
        generation = secrets.token_hex(16)
        candidate = scratch / "generation"
        private_dir(candidate, create=True)
        shutil.copy2(executable, candidate / name)
        shutil.copy2(out / "wang.pack.json", candidate / "wang.pack.json")
        receipt = {"schema": SCHEMA, "ok": True, "profile": args.profile,
                   "generation": generation, "executable": name, "sha256": image_hash,
                   "compilerSha256": args.compiler_sha256, "manifestSha256": digest(manifest),
                   "lockSha256": digest(lock), "sourceSha256": source_hash,
                   "sourceFiles": count, "sourceBytes": size, "entry": args.entry,
                   "inspector": used_inspector, "mode": args.mode}
        atomic_json(candidate / "receipt.json", receipt)
        final = root / generation
        candidate.rename(final)
        receipt["artifact"] = str(final / name)
        return receipt


def current(root):
    p = root / "current.json"
    if not p.exists():
        return None
    doc = json_read(p, 16384)
    value = doc.get("generation", "")
    if doc.get("schema") != SCHEMA or not GEN.fullmatch(value):
        fail("invalid current generation receipt")
    directory = private_dir(root / value)
    receipt = json_read(directory / "receipt.json", 16384)
    expected = {k:v for k,v in doc.items() if k != "artifact"}
    if receipt != expected or doc.get("artifact") != str(directory / doc["executable"]):
        fail("generation receipt mismatch")
    if file_digest(directory / doc["executable"]) != doc["sha256"]:
        fail("published image hash mismatch")
    return doc


def cleanup_generation(root, generation):
    if not GEN.fullmatch(generation):
        fail("invalid generation cleanup scope")
    directory = private_dir(root / generation)
    receipt = json_read(directory / "receipt.json", 16384)
    if receipt.get("schema") != SCHEMA or receipt.get("generation") != generation:
        fail("unowned generation cleanup refused")
    if set(p.name for p in directory.iterdir()) != {receipt["executable"], "wang.pack.json", "receipt.json"}:
        fail("generation contains unowned files")
    shutil.rmtree(directory)


def publish(root, receipt):
    previous = current(root)
    atomic_json(root / "current.json", receipt)
    # Retain only the currently published generation for standalone builds;
    # the supervisor calls publish after old owned process exits.
    if previous and previous["generation"] != receipt["generation"]:
        try:
            cleanup_generation(root, previous["generation"])
        except (Refused, OSError, ValueError, KeyError) as exc:
            receipt["cleanupWarning"] = str(exc)


def build(args):
    root = owned_root(args.output_root, args.profile)
    # Atomic owner-only lock, no stale PID guessing or unrelated process kill.
    lock = root / "build.lock"
    try:
        private_dir(lock, create=True)
    except FileExistsError:
        fail("output root already has an active build or session")
    try:
        receipt = run_build(args, root)
        if receipt["ok"]:
            publish(root, receipt)
        return receipt
    finally:
        lock.rmdir()


def build_options(parser):
    parser.add_argument("--project", required=True)
    parser.add_argument("--compiler", required=True)
    parser.add_argument("--compiler-sha256", required=True)
    parser.add_argument("--profile", required=True, choices=("dev", "release"))
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--lock", required=True)
    parser.add_argument("--entry", required=True)
    parser.add_argument("--source", action="append", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--mode", choices=("app", "server"), default="app")
    parser.add_argument("--timeout", type=int, choices=range(1, 181), default=90, metavar="1..180")


# Agent session commands. Each foreground supervisor owns exactly its child
# process handles, private loopback capability and per-generation directories.
# No process-name discovery, reused PID signalling, remote bind, or tokens in argv.
def private_secret(path):
    token = secrets.token_hex(32)
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w", encoding="ascii") as stream:
        private_file(path)
        stream.write(token)
    return token


def read_secret(path):
    private_file(path)
    token = read_bounded(path, 64).decode("ascii")
    if not SHA.fullmatch(token):
        fail("invalid capability")
    return token


def endpoint(address):
    match = re.fullmatch(r"127\.0\.0\.1:([1-9][0-9]{0,4})", address)
    if not match or int(match[1]) > 65535:
        fail("invalid private loopback address")
    return "127.0.0.1", int(match[1])


def read_line(sock, cap):
    data = bytearray()
    deadline = time.monotonic() + (sock.gettimeout() or 3)
    while len(data) <= cap:
        remaining = deadline-time.monotonic()
        if remaining <= 0:
            fail('protocol deadline')
        sock.settimeout(remaining)
        chunk = sock.recv(min(8192, cap+1-len(data)))
        if not chunk:
            break
        data.extend(chunk)
        if len(data)>cap:
            fail("oversized protocol line")
        if b"\n" in chunk:
            if data[-1] != 10 or data.count(b"\n") != 1:
                fail("one-line protocol required")
            def unique(pairs):
                result = {}
                for key, value in pairs:
                    if key in result:
                        fail("duplicate protocol key")
                    result[key] = value
                return result
            result = json.loads(data[:-1], object_pairs_hook=unique)
            if not isinstance(result, dict):
                fail("object protocol required")
            return result
    fail("missing or oversized protocol line")


def rpc(address, value, timeout, cap=2_200_000):
    import socket
    packet = (json.dumps(value, ensure_ascii=False, separators=(",", ":"))+"\n").encode()
    if len(packet) > 4096:
        fail("request limit")
    with socket.create_connection(endpoint(address), timeout=min(3, timeout)) as sock:
        sock.settimeout(timeout)
        sock.sendall(packet)
        return read_line(sock, cap)


def sanitized(result, *tokens):
    # An app must never echo a capability. Fail closed rather than forwarding
    # arbitrary plaintext returned by a misbehaving/debug application.
    raw = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    if any(token and token in raw for token in tokens):
        fail("secret in response refused")
    return result


def app_request(active, operation, fields=None):
    payload = {"instance": active["instance"], "token": active["token"], "op": operation}
    if fields:
        payload.update(fields)
    result = rpc(active["address"], payload, 5, cap=65536 if operation in ("query-batch","ancestors","hit","query-state","events","semantic-snapshot") else 2_200_000)
    return sanitized(result, active["token"])


def bounded_semantic_text(value, limit, empty=False):
    if not isinstance(value,str) or (not value and not empty):
        return False
    try:
        data=value.encode("utf-8",errors="strict")
    except UnicodeError:
        return False
    return len(data)<=limit and all(byte>=32 and byte!=127 for byte in data)


def exact_integer(value, lower, upper):
    return type(value) is int and lower<=value<=upper


def validate_stamp(fields, required=False):
    keys={"generation","frame","fingerprint"}
    present=keys & fields.keys()
    if (required and present != keys) or (present and present != keys):
        fail("generation, frame and fingerprint must be supplied together")
    if present and (not isinstance(fields["generation"],str) or not GEN.fullmatch(fields["generation"]) or
                    not exact_integer(fields["frame"],1,9007199254740990) or
                    not isinstance(fields["fingerprint"],str) or not SHA.fullmatch(fields["fingerprint"])):
        fail("invalid generation/frame fingerprint")


def validate_query_fields(op, fields):
    allowed={"id","role","offset","limit","generation","frame","fingerprint"}
    if op=="children": allowed.add("ordinal")
    if not fields.keys() <= allowed:
        fail("invalid semantic query fields")
    if "id" in fields and not bounded_semantic_text(fields["id"],256):
        fail("invalid semantic ID")
    if "role" in fields and not bounded_semantic_text(fields["role"],32):
        fail("invalid semantic role")
    if "ordinal" in fields and ("id" not in fields or not exact_integer(fields["ordinal"],0,4095)):
        fail("parent ordinal requires exact ID")
    offset=fields.get("offset",0);limit=fields.get("limit",32)
    if not exact_integer(offset,0,4096) or not exact_integer(limit,1,128):
        fail("query offset/limit out of range")
    validate_stamp(fields,required=offset>0)


BATCH_ROLES={"control","button","tab","treeitem","menuitem","slider","textfield","checkbox","link","canvas","splitter","listitem","label"}
SEMANTIC_STATES={"enabled","disabled","readonly","selected","expanded","collapsed","checked","unchecked","focused","busy","sensitive"}


def validate_ancestor_fields(fields):
    required={"generation","frame","fingerprint","id"}
    if not required<=fields.keys() or not fields.keys()<=required|{"ordinal","offset","limit"}:
        fail("invalid ancestor fields")
    validate_stamp(fields,required=True)
    if not bounded_semantic_text(fields["id"],256) or ("ordinal" in fields and not exact_integer(fields["ordinal"],0,4095)):
        fail("invalid ancestor identity")
    if not exact_integer(fields.get("offset",0),0,4096) or not exact_integer(fields.get("limit",32),1,32):
        fail("ancestor offset/limit out of range")


def valid_ancestor_identity(row):
    return isinstance(row,dict) and row.keys()=={"id","ordinal"} and bounded_semantic_text(row["id"],256) and exact_integer(row["ordinal"],0,4095)


def ancestor_identity(row):
    return {"id":row["id"],"ordinal":row["ordinal"]}


def valid_ancestor_row(row):
    if not isinstance(row,dict) or row.keys()!={"id","ordinal","role","states","parent"} or not valid_ancestor_identity(ancestor_identity(row)):
        return False
    if not isinstance(row["role"],str) or row["role"] not in BATCH_ROLES:
        return False
    valid_states=SEMANTIC_STATES
    states=row["states"]
    if not isinstance(states,list) or len(states)>8 or not all(isinstance(x,str) and x in valid_states for x in states) or len(set(states))!=len(states):
        return False
    if any(a in states and b in states for a,b in (("enabled","disabled"),("expanded","collapsed"),("checked","unchecked"))):
        return False
    return row["parent"] is None or valid_ancestor_identity(row["parent"])


def verify_ancestor_response(active, fields, result):
    # Independently enforce compact semantic-only shape and page linkage;
    # no value, label, coordinate/action metadata or arbitrary app context.
    common={"ok","code","instance","frame","fingerprint"}
    if not isinstance(result,dict):
        fail("invalid ancestor response")
    if result.get("ok") is False and result.keys()=={"ok","code"} and result.get("code") in ("invalid-request","unauthorized"):
        return result
    if result.get("instance")!=active["instance"] or not exact_integer(result.get("frame"),0,9007199254740990) or not isinstance(result.get("fingerprint"),str) or (result["frame"]==0 and result["fingerprint"]!="") or (result["frame"]>0 and not SHA.fullmatch(result["fingerprint"])):
        fail("invalid ancestor response identity")
    if result.get("ok") is False and result.get("code")!="ambiguous-target":
        if result.keys()!=common or result.get("code") not in ("invalid-request","frame-unavailable","stale-frame","unknown-target","offset-out-of-range","ancestor-response-limit","invalid-tree"):
            fail("invalid ancestor refusal")
        if result["code"] in ("unknown-target","offset-out-of-range","ancestor-response-limit","invalid-tree") and (result["frame"]!=fields["frame"] or result["fingerprint"]!=fields["fingerprint"]):
            fail("ancestor refusal stamp mismatch")
        return result
    if result["frame"]!=fields["frame"] or result["fingerprint"]!=fields["fingerprint"]:
        fail("ancestor frame receipt mismatch")
    limit=fields.get("limit",32)
    if result.get("ok") is False:
        if result.keys()!=common|{"candidates","candidateTotal","truncated"} or result.get("code")!="ambiguous-target" or "ordinal" in fields:
            fail("invalid ancestor ambiguity")
        candidates=result.get("candidates");total=result.get("candidateTotal")
        if not isinstance(candidates,list) or not exact_integer(total,2,4096) or not 1<=len(candidates)<=min(limit,total) or not all(valid_ancestor_identity(c) and c["id"]==fields["id"] for c in candidates) or any(a["ordinal"]>=b["ordinal"] for a,b in zip(candidates,candidates[1:])) or result.get("truncated") is not (len(candidates)<total):
            fail("invalid ancestor candidates")
    elif result.get("ok") is True:
        allowed=common|{"target","ancestors","total","offset","nextOffset","truncated","budgetLimited","rowLimit","byteLimit"}
        if result.keys()!=allowed or result.get("code")!="ok" or not exact_integer(result.get("rowLimit"),32,32) or not exact_integer(result.get("byteLimit"),65536,65536):
            fail("invalid ancestor page shape")
        target=result.get("target");page=result.get("ancestors");total=result.get("total");offset=result.get("offset")
        if not valid_ancestor_row(target) or target["id"]!=fields["id"] or ("ordinal" in fields and target["ordinal"]!=fields["ordinal"]) or not isinstance(page,list) or not exact_integer(total,0,4095) or not exact_integer(offset,fields.get("offset",0),fields.get("offset",0)) or offset>total or len(page)>min(limit,total-offset) or not all(valid_ancestor_row(c) for c in page):
            fail("invalid ancestor page bounds")
        more=offset+len(page)<total
        if result.get("truncated") is not more or not exact_integer(result.get("nextOffset"),offset+len(page) if more else -1,offset+len(page) if more else -1) or type(result.get("budgetLimited")) is not bool or (result["budgetLimited"] and not more) or (more and not page) or (len(page)<min(limit,total-offset) and not result["budgetLimited"]):
            fail("invalid ancestor continuation")
        identities=[(c["id"],c["ordinal"]) for c in [target,*page]]
        if len(set(identities))!=len(identities) or (total==0)!=(target["parent"] is None) or (offset==0 and page and target["parent"]!=ancestor_identity(page[0])) or any(a["parent"]!=ancestor_identity(b) for a,b in zip(page,page[1:])):
            fail("invalid ancestor chain")
        if page:
            last=page[-1]["parent"]
            if (last is not None)!=more or (last is not None and (last["id"],last["ordinal"]) in identities):
                fail("invalid ancestor terminal link")
    else:
        fail("invalid ancestor response status")
    if len((json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n").encode("utf-8"))>65536:
        fail("ancestor response limit")
    return result


def ancestor_request(active, fields):
    validate_ancestor_fields(fields)
    if fields["generation"]!=active["receipt"]["generation"]:
        fail("stale generation")
    query={k:v for k,v in fields.items() if k!="generation"}
    answer=verify_ancestor_response(active,query,app_request(active,"ancestors",query))
    return {**answer,"generation":active["receipt"]["generation"]}


def validate_hit_fields(fields):
    if fields.keys()!={"generation","frame","fingerprint","x","y"}:
        fail("invalid hit fields")
    validate_stamp(fields,required=True)
    if not exact_integer(fields["x"],0,16383) or not exact_integer(fields["y"],0,16383):
        fail("hit coordinates must be exact in admitted surface range")


def verify_hit_response(active, fields, result):
    common={"ok","code","instance","frame","fingerprint"}
    if not isinstance(result,dict):
        fail("invalid hit response")
    if result.get("ok") is False and result.keys()=={"ok","code"} and result.get("code") in ("invalid-request","unauthorized"):
        return result
    if result.get("instance")!=active["instance"] or not exact_integer(result.get("frame"),0,9007199254740990) or not isinstance(result.get("fingerprint"),str) or (result["frame"]==0 and result["fingerprint"]!="") or (result["frame"]>0 and not SHA.fullmatch(result["fingerprint"])):
        fail("invalid hit response identity")
    if result.get("ok") is False:
        if result.keys()!=common or result.get("code") not in ("invalid-request","frame-unavailable","stale-frame","outside-surface","hit-response-limit"):
            fail("invalid hit refusal")
        if result["code"] in ("outside-surface","hit-response-limit") and (result["frame"]!=fields["frame"] or result["fingerprint"]!=fields["fingerprint"]):
            fail("hit refusal stamp mismatch")
        return result
    if result.get("ok") is not True or result.keys()!=common|{"hit","rowLimit","byteLimit"} or result.get("code")!="ok" or result["frame"]!=fields["frame"] or result["fingerprint"]!=fields["fingerprint"] or not exact_integer(result.get("rowLimit"),1,1) or not exact_integer(result.get("byteLimit"),65536,65536):
        fail("invalid hit frame receipt")
    row=result["hit"]
    if row is not None and (not valid_ancestor_row(row) or row["parent"]==ancestor_identity(row)):
        fail("invalid compact hit row")
    if len((json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n").encode("utf-8"))>65536:
        fail("hit response limit")
    return result


def hit_request(active,fields):
    validate_hit_fields(fields)
    if fields["generation"]!=active["receipt"]["generation"]:
        fail("stale generation")
    query={k:v for k,v in fields.items() if k!="generation"}
    answer=verify_hit_response(active,query,app_request(active,"hit",query))
    return {**answer,"generation":active["receipt"]["generation"]}


def validate_state_fields(fields):
    required={"generation","frame","fingerprint","state"}
    if not required<=fields.keys() or not fields.keys()<=required|{"id","ordinal","role","offset","limit"}:
        fail("invalid state query fields")
    validate_stamp(fields,required=True)
    if not isinstance(fields["state"],str) or fields["state"] not in SEMANTIC_STATES:
        fail("invalid semantic state")
    if "id" in fields and not bounded_semantic_text(fields["id"],256):
        fail("invalid semantic identity")
    if "ordinal" in fields and ("id" not in fields or not exact_integer(fields["ordinal"],0,4095)):
        fail("ordinal requires exact ID")
    if "role" in fields and (not isinstance(fields["role"],str) or fields["role"] not in BATCH_ROLES):
        fail("invalid semantic role")
    if not exact_integer(fields.get("offset",0),0,4096) or not exact_integer(fields.get("limit",32),1,32):
        fail("state offset/limit out of range")


def verify_state_response(active,fields,result):
    common={"ok","code","instance","frame","fingerprint"}
    if not isinstance(result,dict):
        fail("invalid state response")
    if result.get("ok") is False and result.keys()=={"ok","code"} and result.get("code") in ("invalid-request","unauthorized"):
        return result
    if result.get("instance")!=active["instance"] or not exact_integer(result.get("frame"),0,9007199254740990) or not isinstance(result.get("fingerprint"),str) or (result["frame"]==0 and result["fingerprint"]!="") or (result["frame"]>0 and not SHA.fullmatch(result["fingerprint"])):
        fail("invalid state response identity")
    if result.get("ok") is False:
        if result.keys()!=common or result.get("code") not in ("invalid-request","frame-unavailable","stale-frame","offset-out-of-range","state-response-limit"):
            fail("invalid state refusal")
        if result["code"] in ("offset-out-of-range","state-response-limit") and (result["frame"]!=fields["frame"] or result["fingerprint"]!=fields["fingerprint"]):
            fail("state refusal stamp mismatch")
        return result
    allowed=common|{"state","matches","total","offset","nextOffset","truncated","budgetLimited","rowLimit","byteLimit"}
    if result.get("ok") is not True or result.keys()!=allowed or result.get("code")!="ok" or result["frame"]!=fields["frame"] or result["fingerprint"]!=fields["fingerprint"] or result.get("state")!=fields["state"] or not exact_integer(result.get("rowLimit"),32,32) or not exact_integer(result.get("byteLimit"),65536,65536):
        fail("invalid state frame receipt")
    rows=result["matches"];total=result["total"];offset=result["offset"];limit=fields.get("limit",32)
    if not isinstance(rows,list) or not exact_integer(total,0,4096) or not exact_integer(offset,fields.get("offset",0),fields.get("offset",0)) or offset>total or len(rows)>min(limit,total-offset):
        fail("invalid state page bounds")
    identities=set()
    for row in rows:
        if not valid_ancestor_row(row) or fields["state"] not in row["states"] or ("id" in fields and row["id"]!=fields["id"]) or ("ordinal" in fields and row["ordinal"]!=fields["ordinal"]) or ("role" in fields and row["role"]!=fields["role"]) or row["parent"]==ancestor_identity(row):
            fail("state row does not match selector")
        identity=(row["id"],row["ordinal"])
        if identity in identities:fail("duplicate state row")
        identities.add(identity)
    more=offset+len(rows)<total
    if result.get("truncated") is not more or not exact_integer(result.get("nextOffset"),offset+len(rows) if more else -1,offset+len(rows) if more else -1) or type(result.get("budgetLimited")) is not bool or (result["budgetLimited"] and not more) or (more and not rows) or (len(rows)<min(limit,total-offset) and not result["budgetLimited"]):
        fail("invalid state continuation")
    if len((json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n").encode("utf-8"))>65536:
        fail("state response limit")
    return result


def state_request(active,fields):
    validate_state_fields(fields)
    if fields["generation"]!=active["receipt"]["generation"]:
        fail("stale generation")
    query={k:v for k,v in fields.items() if k!="generation"}
    answer=verify_state_response(active,query,app_request(active,"query-state",query))
    return {**answer,"generation":active["receipt"]["generation"]}


def validate_snapshot_fields(fields):
    required={"generation","frame","fingerprint"}
    if not required<=fields.keys() or not fields.keys()<=required|{"offset","limit"}:
        fail("invalid semantic snapshot fields")
    validate_stamp(fields,required=True)
    if not exact_integer(fields.get("offset",0),0,4096) or not exact_integer(fields.get("limit",32),1,32):
        fail("snapshot offset/limit out of range")


def verify_snapshot_response(active,fields,result):
    common={"ok","code","instance","frame","fingerprint"}
    if not isinstance(result,dict):
        fail("invalid snapshot response")
    if result.get("ok") is False and result.keys()=={"ok","code"} and result.get("code") in ("invalid-request","unauthorized"):
        return result
    if result.get("instance")!=active["instance"] or not exact_integer(result.get("frame"),0,9007199254740990) or not isinstance(result.get("fingerprint"),str) or (result["frame"]==0 and result["fingerprint"]!="") or (result["frame"]>0 and not SHA.fullmatch(result["fingerprint"])):
        fail("invalid snapshot response identity")
    same=result["frame"]==fields["frame"] and result["fingerprint"]==fields["fingerprint"]
    if result.get("ok") is False:
        if result.keys()!=common or result.get("code") not in ("invalid-request","frame-unavailable","stale-frame","offset-out-of-range","snapshot-response-limit") or (result["code"] in ("offset-out-of-range","snapshot-response-limit") and not same):
            fail("invalid snapshot refusal")
        return result
    allowed=common|{"controls","total","offset","nextOffset","truncated","budgetLimited","rowLimit","byteLimit"}
    if result.get("ok") is not True or result.keys()!=allowed or result.get("code")!="ok" or not same or not exact_integer(result.get("rowLimit"),32,32) or not exact_integer(result.get("byteLimit"),65536,65536):
        fail("invalid snapshot frame receipt")
    rows=result["controls"];total=result["total"];offset=result["offset"];limit=fields.get("limit",32)
    if not isinstance(rows,list) or not exact_integer(total,0,4096) or not exact_integer(offset,fields.get("offset",0),fields.get("offset",0)) or offset>total or len(rows)>min(limit,total-offset):
        fail("invalid snapshot page bounds")
    identities=set()
    for row in rows:
        if not valid_ancestor_row(row) or row["parent"]==ancestor_identity(row):
            fail("invalid compact snapshot row")
        identity=(row["id"],row["ordinal"])
        if identity in identities:fail("duplicate snapshot row")
        identities.add(identity)
    more=offset+len(rows)<total
    if result.get("truncated") is not more or not exact_integer(result.get("nextOffset"),offset+len(rows) if more else -1,offset+len(rows) if more else -1) or type(result.get("budgetLimited")) is not bool or (result["budgetLimited"] is not (len(rows)<min(limit,total-offset))) or (more and not rows):
        fail("invalid snapshot continuation")
    if len((json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n").encode("utf-8"))>65536:
        fail("snapshot response limit")
    return result


def snapshot_request(active,fields):
    validate_snapshot_fields(fields)
    if fields["generation"]!=active["receipt"]["generation"]:
        fail("stale generation")
    query={k:v for k,v in fields.items() if k!="generation"}
    answer=verify_snapshot_response(active,query,app_request(active,"semantic-snapshot",query))
    return {**answer,"generation":active["receipt"]["generation"]}


MAX_DIFF_INPUT=16<<20
MAX_DIFF_ROWS=4096
MAX_DIFF_PAGE_BYTES=65536


def diff_json_bytes(value):
    return len((json.dumps(value,ensure_ascii=False,separators=(",",":"))+"\n").encode("utf-8",errors="strict"))


def read_semantic_input(stream,cap,label,keys,shape_message):
    data=stream.read(cap+1)
    if len(data)>cap:
        fail(label+" input limit")
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result:fail("duplicate "+label+" JSON key")
            result[k]=v
        return result
    try:
        value=json.loads(data.decode("utf-8",errors="strict"),object_pairs_hook=unique,parse_constant=lambda _:fail("nonfinite "+label+" JSON"))
    except (ValueError,RecursionError):
        fail("invalid "+label+" JSON")
    if not isinstance(value,dict) or value.keys()!=keys:
        fail(shape_message)
    return value


def read_diff_input(stream):
    return read_semantic_input(stream,MAX_DIFF_INPUT,"semantic diff",{"before","after"},"semantic diff requires before and after page sequences")


def snapshot_sequence(pages):
    if not isinstance(pages,list) or not 1<=len(pages)<=MAX_DIFF_ROWS:
        fail("invalid snapshot sequence length")
    rows=[];keys=set();ordinals={};identity=None;total=None
    for page in pages:
        if not isinstance(page,dict) or page.get("schema")!=SCHEMA or page.get("ok") is not True:
            fail("invalid snapshot page receipt")
        stamp={k:page.get(k) for k in ("generation","frame","fingerprint")}
        validate_stamp(stamp,required=True)
        instance=page.get("instance")
        if not isinstance(instance,str) or not NAME.fullmatch(instance):
            fail("invalid snapshot instance")
        current=(instance,stamp["generation"],stamp["frame"],stamp["fingerprint"])
        if identity is None:identity=current;total=page.get("total")
        elif identity!=current or page.get("total")!=total:
            fail("mixed snapshot page authority")
        if not exact_integer(total,0,MAX_DIFF_ROWS) or not exact_integer(page.get("offset"),len(rows),len(rows)) or (len(rows)==total and (rows or len(pages)!=1)):
            fail("incomplete or redundant snapshot pages")
        controls=page.get("controls")
        if not isinstance(controls,list) or len(controls)>32 or diff_json_bytes(page)>66048:
            fail("snapshot sequence page bounds")
        # Original requested page limit is not in the receipt. When the
        # source reports byte limitation, 32 is a valid upper witness;
        # otherwise the returned count is the exact feasible page limit.
        limit=32 if page.get("budgetLimited") is True else max(1,len(controls))
        raw={k:v for k,v in page.items() if k not in ("schema","generation")}
        verify_snapshot_response({"instance":instance},{"frame":stamp["frame"],"fingerprint":stamp["fingerprint"],"offset":len(rows),"limit":limit},raw)
        for row in controls:
            key=(row["id"],row["ordinal"])
            if key in keys or row["ordinal"]!=ordinals.get(row["id"],0):
                fail("duplicate or noncanonical snapshot identity")
            keys.add(key);ordinals[row["id"]]=row["ordinal"]+1;rows.append(row)
        if len(rows)>total:fail("snapshot sequence exceeds total")
    if len(rows)!=total:
        fail("incomplete snapshot sequence")
    # Independently prove full parent existence and acyclicity. Each
    # identity enters the iterative path at most once across the scan.
    parent={}
    for row in rows:
        key=(row["id"],row["ordinal"]);p=row["parent"]
        target=None if p is None else (p["id"],p["ordinal"])
        if target is not None and target not in keys:fail("missing snapshot parent")
        parent[key]=target
    marks={}
    for root in parent:
        if marks.get(root)==2:continue
        path=[];at=root
        while at is not None and marks.get(at,0)==0:
            marks[at]=1;path.append(at);at=parent[at]
        if at is not None and marks.get(at)==1:fail("cyclic snapshot parents")
        for key in path:marks[key]=2
    return identity,rows


def semantic_diff(value,offset=0,limit=32):
    if not exact_integer(offset,0,MAX_DIFF_ROWS*2) or not exact_integer(limit,1,32):
        fail("semantic diff offset/limit out of range")
    before_stamp,before=snapshot_sequence(value["before"]);after_stamp,after=snapshot_sequence(value["after"])
    if before_stamp[:2]!=after_stamp[:2]:
        fail("different snapshot instance or generation")
    if before_stamp[2]>after_stamp[2]:
        fail("snapshot frame order reversed")
    if before_stamp[2]==after_stamp[2] and (before_stamp!=after_stamp or before!=after):
        fail("contradictory same-frame snapshot")
    if before_stamp[2]!=after_stamp[2] and before_stamp[3]==after_stamp[3]:
        fail("contradictory distinct-frame fingerprint")
    old={(r["id"],r["ordinal"]):(i,r) for i,r in enumerate(before)}
    new={(r["id"],r["ordinal"]):(i,r) for i,r in enumerate(after)}
    changes=[]
    def add(key,kind,left,right,fields):
        changes.append({"id":key[0],"ordinal":key[1],"kind":kind,"beforePosition":-1 if left is None else left[0],"afterPosition":-1 if right is None else right[0],"before":None if left is None else left[1],"after":None if right is None else right[1],"fields":fields})
    for key,left in old.items():
        right=new.get(key)
        if right is None:add(key,"removed",left,None,[]);continue
        fields=[]
        if left[1]["role"]!=right[1]["role"]:fields.append("role")
        if set(left[1]["states"])!=set(right[1]["states"]):fields.append("states")
        if left[1]["parent"]!=right[1]["parent"]:fields.append("parent")
        if left[0]!=right[0]:fields.append("order")
        if fields:add(key,"changed",left,right,fields)
    for key,right in new.items():
        if key not in old:add(key,"added",None,right,[])
    total=len(changes)
    if offset>total:fail("semantic diff offset out of range")
    page=[];remaining=49152;limited=False
    for change in changes[offset:offset+limit]:
        size=diff_json_bytes(change)
        if size>remaining:limited=True;break
        page.append(change);remaining-=size
    more=offset+len(page)<total
    if more and not page:fail("semantic diff response limit")
    result={"ok":True,"code":"ok","instance":before_stamp[0],"generation":before_stamp[1],"beforeFrame":before_stamp[2],"beforeFingerprint":before_stamp[3],"afterFrame":after_stamp[2],"afterFingerprint":after_stamp[3],"changes":page,"total":total,"offset":offset,"nextOffset":offset+len(page) if more else -1,"truncated":more,"budgetLimited":limited,"rowLimit":32,"byteLimit":MAX_DIFF_PAGE_BYTES}
    if diff_json_bytes({**result,"schema":SCHEMA})>MAX_DIFF_PAGE_BYTES:fail("semantic diff response limit")
    return result


MAX_ASSERT_INPUT=8<<20
MAX_ASSERTIONS=16


def read_assert_input(stream):
    return read_semantic_input(stream,MAX_ASSERT_INPUT,"semantic assert",{"snapshot","expected","assertions"},"semantic assert requires snapshot, expected stamp and assertions")


def valid_assert_states(values):
    return isinstance(values,list) and len(values)<=8 and all(isinstance(x,str) and x in SEMANTIC_STATES for x in values) and len(set(values))==len(values)


def validate_assertions(assertions):
    if not isinstance(assertions,list) or not 1<=len(assertions)<=MAX_ASSERTIONS:
        fail("invalid semantic assertion count")
    for rule in assertions:
        if not isinstance(rule,dict) or not isinstance(rule.get("kind"),str):
            fail("invalid semantic assertion")
        kind=rule["kind"]
        if kind in ("present","absent"):
            required={"kind","id","ordinal"}
            allowed=required|{"role","statesAll","statesNone","parent"} if kind=="present" else required
            if not required<=rule.keys()<=allowed or not valid_ancestor_identity({"id":rule["id"],"ordinal":rule["ordinal"]}):
                fail("invalid semantic assertion identity")
            if "role" in rule and (not isinstance(rule["role"],str) or rule["role"] not in BATCH_ROLES):
                fail("invalid semantic assertion role")
            required_states=rule.get("statesAll",[]);forbidden_states=rule.get("statesNone",[])
            if not valid_assert_states(required_states) or not valid_assert_states(forbidden_states) or set(required_states)&set(forbidden_states) or any(a in required_states and b in required_states for a,b in (("enabled","disabled"),("expanded","collapsed"),("checked","unchecked"))):
                fail("invalid semantic assertion state flags")
            if "parent" in rule and rule["parent"] is not None and (not valid_ancestor_identity(rule["parent"]) or rule["parent"]=={"id":rule["id"],"ordinal":rule["ordinal"]}):
                fail("invalid semantic assertion parent")
        elif kind=="count":
            required={"kind","expected"}
            if not required<=rule.keys()<=required|{"role","state"} or not ({"role","state"}&rule.keys()) or not exact_integer(rule["expected"],0,MAX_DIFF_ROWS):
                fail("invalid semantic count assertion")
            if "role" in rule and (not isinstance(rule["role"],str) or rule["role"] not in BATCH_ROLES):
                fail("invalid semantic count role")
            if "state" in rule and (not isinstance(rule["state"],str) or rule["state"] not in SEMANTIC_STATES):
                fail("invalid semantic count state")
        elif kind=="order":
            if rule.keys()!={"kind","first","second"} or not valid_ancestor_identity(rule["first"]) or not valid_ancestor_identity(rule["second"]) or rule["first"]==rule["second"]:
                fail("invalid semantic order assertion")
        else:
            fail("unsupported semantic assertion kind")


def semantic_assert(value):
    if not isinstance(value,dict) or value.keys()!={"snapshot","expected","assertions"}:
        fail("invalid semantic assertion input")
    expected=value["expected"];rules=value["assertions"]
    if not isinstance(expected,dict) or expected.keys()!={"instance","generation","frame","fingerprint"} or not isinstance(expected["instance"],str) or not NAME.fullmatch(expected["instance"]):
        fail("invalid expected snapshot identity")
    validate_stamp(expected,required=True)
    # Validate whole rule list and complete compact receipt before evaluating.
    validate_assertions(rules)
    identity,rows=snapshot_sequence(value["snapshot"])
    if identity!=(expected["instance"],expected["generation"],expected["frame"],expected["fingerprint"]):
        fail("snapshot assertion stamp mismatch")
    index={(r["id"],r["ordinal"]):(i,r) for i,r in enumerate(rows)}
    results=[]
    for i,rule in enumerate(rules):
        kind=rule["kind"];result={"index":i,"kind":kind,"passed":False,"reason":"unknown"}
        if kind in ("present","absent"):
            item=index.get((rule["id"],rule["ordinal"]))
            if kind=="absent":reason="matched" if item is None else "unexpected-presence"
            elif item is None:reason="missing"
            else:
                row=item[1];flags=set(row["states"])
                if "role" in rule and row["role"]!=rule["role"]:reason="role-mismatch"
                elif not set(rule.get("statesAll",[]))<=flags:reason="required-state-missing"
                elif set(rule.get("statesNone",[]))&flags:reason="forbidden-state-present"
                elif "parent" in rule and row["parent"]!=rule["parent"]:reason="parent-mismatch"
                else:reason="matched"
        elif kind=="count":
            observed=sum(1 for r in rows if ("role" not in rule or r["role"]==rule["role"]) and ("state" not in rule or rule["state"] in r["states"]))
            result["observedCount"]=observed
            reason="matched" if observed==rule["expected"] else "count-mismatch"
        else:
            first=index.get((rule["first"]["id"],rule["first"]["ordinal"]));second=index.get((rule["second"]["id"],rule["second"]["ordinal"]))
            if first is None or second is None:reason="order-identity-missing"
            else:
                result["firstPosition"]=first[0];result["secondPosition"]=second[0]
                reason="matched" if first[0]<second[0] else "order-mismatch"
        result["reason"]=reason;result["passed"]=reason=="matched";results.append(result)
    passed=sum(r["passed"] for r in results)
    ok=passed==len(results)
    result={"ok":ok,"code":"ok" if ok else "assertion-failed","instance":identity[0],"generation":identity[1],"frame":identity[2],"fingerprint":identity[3],"assertionCount":len(results),"passedCount":passed,"failedCount":len(results)-passed,"results":results}
    if diff_json_bytes({**result,"schema":SCHEMA})>MAX_DIFF_PAGE_BYTES:
        fail("semantic assertion receipt limit")
    return result

EVENT_SEQ_MAX=9007199254740990
EVENT_OUTCOMES={"publication":{"advanced"},"action":{"admitted","queued-ok","queued-error","aborted"},"capture":{"admitted","queued-ok","queued-error","aborted"}}


def validate_event_fields(fields):
    required={"generation","frame","fingerprint"}
    if not required<=fields.keys() or not fields.keys()<=required|{"after","through","limit"}:
        fail("invalid event query fields")
    validate_stamp(fields,required=True)
    after=fields.get("after",0);through=fields.get("through",EVENT_SEQ_MAX)
    if not exact_integer(after,0,EVENT_SEQ_MAX) or not exact_integer(through,after,EVENT_SEQ_MAX) or not exact_integer(fields.get("limit",32),1,32):
        fail("invalid event cursor/limit")


def verify_event_response(active,fields,result):
    common={"ok","code","instance","frame","fingerprint"}
    if not isinstance(result,dict):
        fail("invalid event response")
    if result.get("ok") is False and result.keys()=={"ok","code"} and result.get("code") in ("invalid-request","unauthorized"):
        return result
    if result.get("instance")!=active["instance"] or not exact_integer(result.get("frame"),0,EVENT_SEQ_MAX) or not isinstance(result.get("fingerprint"),str) or (result["frame"]==0 and result["fingerprint"]!="") or (result["frame"]>0 and not SHA.fullmatch(result["fingerprint"])):
        fail("invalid event response identity")
    same=result["frame"]==fields["frame"] and result["fingerprint"]==fields["fingerprint"]
    after=fields.get("after",0)
    def bounds():
        latest=result.get("latestSequence");first=result.get("firstSequence")
        if not exact_integer(latest,0,EVENT_SEQ_MAX) or not exact_integer(first,max(1,latest-63) if latest else 0,max(1,latest-63) if latest else 0):
            fail("invalid event ring bounds")
        return first,latest
    if result.get("ok") is False:
        code=result.get("code")
        if code=="event-gap":
            if result.keys()!=common|{"firstSequence","latestSequence"} or not same:
                fail("invalid event gap receipt")
            first,latest=bounds();through=fields.get("through",latest)
            if not after<first-1 or not after<through<=latest:
                fail("invalid event gap cursor")
        elif result.keys()!=common or code not in ("invalid-request","frame-unavailable","stale-frame","events-unavailable","events-exhausted","event-cursor-invalid","event-response-limit") or (code in ("events-unavailable","events-exhausted","event-cursor-invalid","event-response-limit") and not same):
            fail("invalid event refusal")
        return result
    allowed=common|{"events","firstSequence","latestSequence","after","through","nextAfter","rowLimit","byteLimit"}
    if result.get("ok") is not True or result.keys()!=allowed or result.get("code")!="ok" or not same or not exact_integer(result.get("rowLimit"),32,32) or not exact_integer(result.get("byteLimit"),65536,65536):
        fail("invalid event frame receipt")
    first,latest=bounds();through=fields.get("through",latest);rows=result["events"]
    if not exact_integer(result.get("after"),after,after) or not exact_integer(result.get("through"),through,through) or not after<=through<=latest or (after<through and after<first-1) or not isinstance(rows,list) or len(rows)!=min(fields.get("limit",32),through-after):
        fail("invalid event page bounds")
    for seq,row in enumerate(rows,after+1):
        if not isinstance(row,dict) or row.keys()!={"sequence","revision","kind","outcome"} or not exact_integer(row["sequence"],seq,seq) or not exact_integer(row["revision"],1,result["frame"]) or not isinstance(row["kind"],str) or row["kind"] not in EVENT_OUTCOMES or not isinstance(row["outcome"],str) or row["outcome"] not in EVENT_OUTCOMES[row["kind"]]:
            fail("invalid compact event row")
    next_after=after+len(rows) if after+len(rows)<through else -1
    if not exact_integer(result.get("nextAfter"),next_after,next_after) or len((json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n").encode("utf-8"))>65536:
        fail("invalid event continuation or response size")
    return result


def event_request(active,fields):
    validate_event_fields(fields)
    if fields["generation"]!=active["receipt"]["generation"]:
        fail("stale generation")
    query={k:v for k,v in fields.items() if k!="generation"}
    answer=verify_event_response(active,query,app_request(active,"events",query))
    return {**answer,"generation":active["receipt"]["generation"]}


def parse_batch_selectors(text):
    if not isinstance(text,str):
        fail("selectors must be JSON array text")
    try:
        if len(text.encode("utf-8",errors="strict"))>4096:
            fail("selector input limit")
    except UnicodeError:
        fail("invalid UTF-8 selectors")
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result:
                fail("duplicate selector key")
            result[k]=v
        return result
    def invalid_constant(_):
        fail("non-JSON selector number")
    try:
        return json.loads(text,object_pairs_hook=unique,parse_constant=invalid_constant)
    except (ValueError,RecursionError):
        fail("invalid selector JSON")


def validate_batch_fields(fields):
    if fields.keys()!={"generation","frame","fingerprint","selectors"}:
        fail("invalid batch fields")
    validate_stamp(fields,required=True)
    selectors=fields["selectors"]
    if not isinstance(selectors,list) or not 1<=len(selectors)<=16:
        fail("batch requires 1–16 selectors")
    for row in selectors:
        if not isinstance(row,dict) or row.get("op") not in ("query","children") or not row.keys()<={"op","id","role","ordinal","offset","limit"}:
            fail("invalid read-only selector")
        if row["op"]=="query" and not ({"id","role"}&row.keys()):
            fail("query selector requires exact ID or role")
        if "id" in row and not bounded_semantic_text(row["id"],256):
            fail("invalid selector ID")
        if "role" in row and (not isinstance(row["role"],str) or row["role"] not in BATCH_ROLES):
            fail("invalid selector role")
        if "ordinal" in row and (row["op"]!="children" or "id" not in row or not exact_integer(row["ordinal"],0,4095)):
            fail("parent ordinal requires exact parent ID")
        if not exact_integer(row.get("offset",0),0,4096) or not exact_integer(row.get("limit",16),1,32):
            fail("batch selector offset/limit out of range")


def valid_batch_control(c):
    base={"id","ordinal","x","y","width","height","role","label","states","actions","parent"}
    if not isinstance(c,dict) or not base<=c.keys() or not c.keys()<=base|{"textMaxBytes","numeric"}:
        return False
    if not bounded_semantic_text(c["id"],256) or not bounded_semantic_text(c["label"],256) or not isinstance(c["role"],str) or c["role"] not in BATCH_ROLES or not exact_integer(c["ordinal"],0,4095):
        return False
    if not all(exact_integer(c[k],0,16384) for k in ("x","y")) or not all(exact_integer(c[k],1,16384) for k in ("width","height")):
        return False
    states={"enabled","disabled","readonly","selected","expanded","collapsed","checked","unchecked","focused","busy","sensitive"}
    actions={"activate","set-text","toggle","set-value","focus","focus-next","focus-previous"}
    for key,allowed,cap in (("states",states,8),("actions",actions,7)):
        items=c[key]
        if not isinstance(items,list) or len(items)>cap or not all(isinstance(x,str) and x in allowed for x in items) or len(set(items))!=len(items):
            return False
    if "textMaxBytes" in c and not exact_integer(c["textMaxBytes"],1,256):
        return False
    if "numeric" in c:
        n=c["numeric"]
        if not isinstance(n,dict) or n.keys()!={"minimum","maximum","step","value"} or not all(exact_integer(v,-9007199254740990,9007199254740990) for v in n.values()):
            return False
    parent=c["parent"]
    return parent is None or (isinstance(parent,dict) and parent.keys()=={"id","ordinal"} and bounded_semantic_text(parent["id"],256) and exact_integer(parent["ordinal"],0,4095))


def verify_batch_response(active, fields, result):
    # Read-only batch endpoints cannot return an app context or arbitrary
    # receipt. Check exact source stamp, result index/order/count and caps.
    common={"ok","code","instance","frame","fingerprint"}
    if result.get("ok") is not True:
        if result.get("ok") is not False or not result.keys()<=common:
            fail("invalid batch refusal")
        return result
    allowed=common|{"results","width","height","returnedControls","controlLimit","byteLimit"}
    if result.keys()!=allowed or result.get("code")!="ok" or result.get("instance")!=active["instance"] or not exact_integer(result.get("frame"),fields["frame"],fields["frame"]) or result.get("fingerprint")!=fields["fingerprint"]:
        fail("batch frame receipt mismatch")
    rows=result.get("results")
    if not isinstance(rows,list) or len(rows)!=len(fields["selectors"]) or not exact_integer(result.get("width"),1,16384) or not exact_integer(result.get("height"),1,16384) or not exact_integer(result.get("controlLimit"),128,128) or not exact_integer(result.get("byteLimit"),65536,65536):
        fail("invalid batch response bounds")
    count=0
    for i,(row,selector) in enumerate(zip(rows,fields["selectors"])):
        if not isinstance(row,dict) or not exact_integer(row.get("index"),i,i) or row.get("op")!=selector["op"]:
            fail("invalid batch result order")
        base={"index","op","ok","code"};limit=selector.get("limit",16)
        if row.get("ok") is True:
            if row.keys()!=base|{"controls","total","offset","nextOffset","truncated","budgetLimited"} or row.get("code")!="ok":
                fail("invalid batch page")
            controls=row.get("controls");total=row.get("total");offset=row.get("offset")
            if not isinstance(controls,list) or len(controls)>limit or not all(valid_batch_control(c) for c in controls) or not exact_integer(total,0,4096) or not exact_integer(offset,selector.get("offset",0),selector.get("offset",0)) or len(controls)>max(0,total-offset):
                fail("invalid batch page bounds")
            more=offset+len(controls)<total
            if row.get("truncated") is not more or not exact_integer(row.get("nextOffset"),offset+len(controls) if more else -1,offset+len(controls) if more else -1) or type(row.get("budgetLimited")) is not bool or (row["budgetLimited"] and not more):
                fail("invalid batch continuation")
            count+=len(controls)
        elif row.get("ok") is False and row.get("code")=="ambiguous-parent":
            if row.keys()!=base|{"candidates","candidateTotal","truncated","budgetLimited"} or selector["op"]!="children" or "id" not in selector or "ordinal" in selector:
                fail("invalid batch ambiguity")
            candidates=row.get("candidates");total=row.get("candidateTotal")
            if not isinstance(candidates,list) or len(candidates)>limit or not all(valid_batch_control(c) for c in candidates) or not exact_integer(total,2,4096) or len(candidates)>total or row.get("truncated") is not (len(candidates)<total) or type(row.get("budgetLimited")) is not bool:
                fail("invalid batch candidate bounds")
            count+=len(candidates)
        elif row.get("ok") is False and row.get("code")=="unknown-parent" and row.keys()==base and selector["op"]=="children" and "id" in selector:
            pass
        else:
            fail("invalid batch selector result")
    if not exact_integer(result.get("returnedControls"),count,count) or count>128 or len((json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n").encode())>65536:
        fail("batch response limit")
    return result


def validate_action_fields(op, fields):
    required={"frame","fingerprint","generation"}
    allowed=required|{"verified"} if op=="capture" else required|{"id","ordinal","x","y","action","value"}
    if not required<=fields.keys() or not fields.keys()<=allowed or (op=="action" and "id" not in fields):
        fail("invalid action fields")
    validate_stamp(fields,required=True)
    if op=="capture":
        if "verified" in fields and type(fields["verified"]) is not bool:
            fail("invalid verified capture flag")
        return
    if not bounded_semantic_text(fields["id"],256):
        fail("invalid semantic ID")
    if "ordinal" in fields and not exact_integer(fields["ordinal"],0,4095):
        fail("invalid control ordinal")
    action=fields.get("action","activate")
    if action not in ("activate","set-text","toggle","set-value","focus","focus-next","focus-previous"):
        fail("unsupported semantic action")
    if ("x" in fields)!=("y" in fields):
        fail("provide both action coordinates")
    if "x" in fields and (action!="activate" or not exact_integer(fields["x"],-(1<<63),(1<<63)-1) or not exact_integer(fields["y"],-(1<<63),(1<<63)-1)):
        fail("coordinates are for activation only")
    if action=="set-text":
        if "value" not in fields or not bounded_semantic_text(fields["value"],256,empty=True):
            fail("set-text requires bounded non-sensitive single-line text")
    elif action=="set-value":
        if "value" not in fields or not exact_integer(fields["value"],-9007199254740990,9007199254740990):
            fail("set-value requires an exact safe integer")
    elif "value" in fields:
        fail("value is for set-text or set-value only")
    # Preserve the old protocol for explicit/default activation by omitting its
    # new field when forwarding; typed actions require the new app capability.
    if action=="activate": fields.pop("action",None)


MAX_TEST_SEQUENCE_STEPS=4
MAX_TEST_SEQUENCE_SECONDS=60
MAX_TEST_SEQUENCE_BYTES=65536


def validate_test_sequence_fields(fields):
    if fields.keys()!={"generation","frame","fingerprint","steps"}:
        fail("invalid test sequence fields")
    validate_stamp(fields,required=True)
    steps=fields["steps"]
    if not isinstance(steps,list) or not 1<=len(steps)<=MAX_TEST_SEQUENCE_STEPS:
        fail("invalid test sequence step count")
    stamp={k:fields[k] for k in ("generation","frame","fingerprint")}
    for step in steps:
        if not isinstance(step,dict) or step.keys()!={"id","ordinal","before","after","expectCode"} or step["expectCode"]!="ok":
            fail("invalid activate-only test sequence step")
        if not valid_ancestor_identity({"id":step["id"],"ordinal":step["ordinal"]}):
            fail("invalid test sequence target")
        before=step["before"];after=step["after"]
        if not isinstance(before,dict) or not {"state"}<=before.keys()<= {"state","role"}:
            fail("invalid test sequence precondition")
        if not isinstance(after,dict) or not {"id","ordinal","state"}<=after.keys()<= {"id","ordinal","state","role"}:
            fail("invalid test sequence postcondition")
        validate_state_fields({**stamp,"id":step["id"],"ordinal":step["ordinal"],**before})
        validate_state_fields({**stamp,**after})
        validate_action_fields("action",{**stamp,"id":step["id"],"ordinal":step["ordinal"]})
    # Exact whole plan bound before any app operation (reserve token/op).
    if diff_json_bytes(fields)>3900:
        fail("test sequence plan bytes exceeded")


def validate_toggle_test_sequence_fields(fields):
    # Separate closed toggle-only plan; no value, arbitrary action, role or
    # postcondition identity supplied by the caller. The same checkbox must
    # change to its exact opposite state.
    if fields.keys()!={"generation","frame","fingerprint","steps"}:
        fail("invalid toggle test sequence fields")
    validate_stamp(fields,required=True)
    steps=fields["steps"]
    if not isinstance(steps,list) or not 1<=len(steps)<=MAX_TEST_SEQUENCE_STEPS:
        fail("invalid toggle test sequence step count")
    stamp={k:fields[k] for k in ("generation","frame","fingerprint")}
    normalized=[]
    for step in steps:
        if not isinstance(step,dict) or step.keys()!={"id","ordinal","before","after"} or not valid_ancestor_identity({"id":step["id"],"ordinal":step["ordinal"]}):
            fail("invalid toggle test sequence step")
        before=step["before"];after=step["after"]
        if before not in ("checked","unchecked") or after not in ("checked","unchecked") or before==after:
            fail("toggle test sequence requires opposite checkbox states")
        identity={"id":step["id"],"ordinal":step["ordinal"]}
        validate_action_fields("action",{**stamp,**identity,"action":"toggle"})
        normalized.append({**identity,"before":{"state":before,"role":"checkbox"},"after":{**identity,"state":after,"role":"checkbox"},"expectCode":"ok"})
    if diff_json_bytes(fields)>3900:
        fail("toggle test sequence plan bytes exceeded")
    result={**stamp,"steps":normalized}
    validate_test_sequence_fields(result)
    return result


def parse_test_steps(text):
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result:fail("duplicate test sequence JSON key")
            result[k]=v
        return result
    try:
        return json.loads(text,object_pairs_hook=unique,parse_constant=lambda _:fail("nonfinite test sequence JSON"))
    except (ValueError,RecursionError):
        fail("invalid test sequence JSON")


def sequence_rpc(active,operation,fields,deadline):
    # Reuse the same authenticated app protocol but with one absolute budget
    # for connect/send/read. Never retry or expose the untrusted response.
    import socket
    end=min(deadline,time.monotonic()+5)
    def remaining():
        seconds=end-time.monotonic()
        if seconds<=0:fail("test sequence RPC deadline")
        return seconds
    payload={"instance":active["instance"],"token":active["token"],"op":operation,**fields}
    packet=(json.dumps(payload,ensure_ascii=False,separators=(",",":"))+"\n").encode("utf-8")
    if len(packet)>4096:fail("test sequence RPC bytes exceeded")
    with socket.create_connection(endpoint(active["address"]),timeout=min(3,remaining())) as sock:
        sock.settimeout(remaining());sock.sendall(packet)
        sock.settimeout(remaining());result=read_line(sock,MAX_TEST_SEQUENCE_BYTES)
    return sanitized(result,active["token"])


def sequence_condition(active,stamp,condition,deadline,require_mutable=False):
    query={k:v for k,v in stamp.items() if k!="generation"}
    query.update(condition);query["limit"]=1
    result=verify_state_response(active,query,sequence_rpc(active,"query-state",query,deadline))
    if result.get("ok") is not True:
        return "stale-frame" if result.get("code")=="stale-frame" else "state-refused"
    if result["total"]!=1 or len(result["matches"])!=1:
        return "state-mismatch"
    if require_mutable and any(state in result["matches"][0]["states"] for state in ("disabled","readonly","busy","sensitive")):
        return "state-mismatch"
    return "matched"


def test_sequence_request(active,fields,host_enabled):
    # Full syntax admission and explicit host/app enable precede any effect.
    validate_test_sequence_fields(fields)
    if host_enabled is not True or active.get("testSequences") is not True:
        fail("test sequences require explicit host and app readiness opt-in")
    return _execute_test_sequence(active,fields)


def toggle_test_sequence_request(active,fields,host_enabled):
    normalized=validate_toggle_test_sequence_fields(fields)
    if host_enabled is not True or active.get("toggleTestSequences") is not True:
        fail("toggle test sequences require explicit host and app readiness opt-in")
    result=_execute_test_sequence(active,normalized,toggle=True)
    return {**result,"sequenceKind":"toggle"}


def _execute_test_sequence(active,fields,toggle=False):
    # Internal executor only; callers above enforce distinct closed plans
    # and distinct opt-ins. No caller-controlled generic action.
    if fields["generation"]!=active["receipt"]["generation"]:
        fail("stale generation")
    stamp={k:fields[k] for k in ("generation","frame","fingerprint")}
    steps=fields["steps"];rows=[];completed=0
    deadline=time.monotonic()+MAX_TEST_SEQUENCE_SECONDS
    errors=(Refused,OSError,ValueError,KeyError,RecursionError,TypeError)
    for i,step in enumerate(steps):
        row={"step":i,"beforeFrame":stamp["frame"],"beforeFingerprint":stamp["fingerprint"],"dispatchAttempted":False,"replyAcknowledged":False,"afterFrame":None,"afterFingerprint":None,"outcome":"pre-unavailable"}
        rows.append(row)
        if time.monotonic()>=deadline:
            row["outcome"]="deadline";break
        try:
            condition={"id":step["id"],"ordinal":step["ordinal"],**step["before"]}
            pre=sequence_condition(active,stamp,condition,deadline,require_mutable=True) if toggle else sequence_condition(active,stamp,condition,deadline)
        except errors:
            break
        if pre!="matched":
            row["outcome"]="pre-"+pre;break
        if time.monotonic()>=deadline:
            row["outcome"]="deadline";break
        # Attempt is marked before the one permitted dispatch. Any transport,
        # malformed reply or secret refusal leaves effect unverified.
        row["dispatchAttempted"]=True;row["outcome"]="dispatch-unknown"
        query={k:v for k,v in stamp.items() if k!="generation"}
        query.update(id=step["id"],ordinal=step["ordinal"])
        if toggle:query["action"]="toggle"
        try:
            reply=sequence_rpc(active,"action",query,deadline)
        except errors:
            break
        if reply.get("ok") is False:
            common={"ok","code","instance","frame","fingerprint"}
            code=reply.get("code");frame=reply.get("frame");fingerprint=reply.get("fingerprint")
            anonymous=reply.keys()=={"ok","code"} and code in ("invalid-request","unauthorized")
            exact_refusal=(reply.keys()==common or reply.keys()==common|{"data"}) and isinstance(code,str) and NAME.fullmatch(code) and reply.get("instance")==active["instance"] and exact_integer(frame,0,9007199254740990) and isinstance(fingerprint,str) and ((frame==0 and fingerprint=="") or (frame>0 and SHA.fullmatch(fingerprint))) and ("data" not in reply or isinstance(reply["data"],str))
            row["outcome"]="action-refused" if anonymous or exact_refusal else "reply-invalid";break
        if reply.get("ok") is not True or reply.keys()!={"ok","code","instance","frame","fingerprint","data"} or reply.get("code")!=step["expectCode"] or reply.get("instance")!=active["instance"] or not exact_integer(reply.get("frame"),stamp["frame"]+1,9007199254740990) or not isinstance(reply.get("fingerprint"),str) or not SHA.fullmatch(reply["fingerprint"]) or reply["fingerprint"]==stamp["fingerprint"] or not isinstance(reply.get("data"),str):
            row["outcome"]="reply-invalid";break
        row["replyAcknowledged"]=True
        stamp={"generation":stamp["generation"],"frame":reply["frame"],"fingerprint":reply["fingerprint"]}
        row["afterFrame"]=stamp["frame"];row["afterFingerprint"]=stamp["fingerprint"];row["outcome"]="post-unavailable"
        try:
            post=sequence_condition(active,stamp,step["after"],deadline)
        except errors:
            break
        if post!="matched":
            row["outcome"]="post-"+post;break
        row["outcome"]="passed";completed+=1
    ok=completed==len(steps)
    result={"ok":ok,"code":"ok" if ok else "sequence-stopped","instance":active["instance"],"generation":stamp["generation"],"requestedSteps":len(steps),"completedSteps":completed,"nextStep":-1 if ok else completed,"steps":rows,"lastAcknowledgedFrame":stamp["frame"],"lastAcknowledgedFingerprint":stamp["fingerprint"]}
    if diff_json_bytes({**result,"schema":SCHEMA})>MAX_TEST_SEQUENCE_BYTES:
        fail("test sequence receipt limit")
    return result


def verify_test_sequence_receipt(fields,instance,result):
    # Existing live CLI admits only the two explicit pre-effect refusal shapes.
    return verify_sequence_receipt_shape(fields,instance,len(fields["steps"]),result,allow_refused=True)


def verify_toggle_test_sequence_receipt(fields,instance,result):
    if not isinstance(result,dict) or result.get("schema")!=SCHEMA:
        fail("invalid toggle test sequence receipt")
    if result.get("ok") is False and result.keys()=={"ok","code","message","schema"} and result.get("code")=="refused":
        if result.get("message") in ("stale generation","toggle test sequences require explicit host and app readiness opt-in"):
            return result
        fail("unconfirmed toggle sequence refusal")
    if result.get("sequenceKind")!="toggle":
        fail("invalid toggle test sequence kind")
    plain={key:value for key,value in result.items() if key!="sequenceKind"}
    verify_sequence_receipt_shape(fields,instance,len(fields["steps"]),plain)
    if diff_json_bytes(result)>MAX_TEST_SEQUENCE_BYTES:
        fail("toggle sequence receipt limit")
    return result


def verify_sequence_receipt_shape(fields,instance,n,result,allow_refused=False):
    # Sole exact compact receipt shape for live CLI and offline suite report.
    # Never infer activation effects or expose application response content.
    if not isinstance(result,dict) or result.get("schema")!=SCHEMA:
        fail("invalid test sequence receipt")
    if allow_refused and result.get("ok") is False and result.keys()=={"ok","code","message","schema"} and result.get("code")=="refused":
        if result.get("message") in ("stale generation","test sequences require explicit host and app readiness opt-in"):
            return {"ok":False,"code":"refused","message":result["message"],"schema":SCHEMA}
        fail("unconfirmed sequence refusal")
    allowed={"ok","code","instance","generation","requestedSteps","completedSteps","nextStep","steps","lastAcknowledgedFrame","lastAcknowledgedFingerprint","schema"}
    if result.keys()!=allowed or type(result["ok"]) is not bool or result["instance"]!=instance or result["generation"]!=fields["generation"]:
        fail("invalid test sequence receipt identity")
    completed=result["completedSteps"];rows=result["steps"];ok=result["ok"]
    if not exact_integer(result["requestedSteps"],n,n) or not exact_integer(completed,0,n) or not isinstance(rows,list) or (completed==n)!=ok or len(rows)!=(n if ok else completed+1) or result["code"]!=("ok" if ok else "sequence-stopped") or not exact_integer(result["nextStep"],-1 if ok else completed,-1 if ok else completed):
        fail("invalid test sequence progress")
    pre={"pre-unavailable","pre-state-refused","pre-stale-frame","pre-state-mismatch","deadline"}
    dispatched={"dispatch-unknown","action-refused","reply-invalid"}
    acknowledged={"post-unavailable","post-state-refused","post-stale-frame","post-state-mismatch","passed"}
    frame=fields["frame"];fingerprint=fields["fingerprint"]
    for i,row in enumerate(rows):
        if not isinstance(row,dict) or row.keys()!={"step","beforeFrame","beforeFingerprint","dispatchAttempted","replyAcknowledged","afterFrame","afterFingerprint","outcome"} or not exact_integer(row["step"],i,i) or not exact_integer(row["beforeFrame"],frame,frame) or row["beforeFingerprint"]!=fingerprint or type(row["dispatchAttempted"]) is not bool or type(row["replyAcknowledged"]) is not bool:
            fail("invalid test sequence step receipt")
        outcome=row["outcome"]
        if not isinstance(outcome,str) or outcome not in pre|dispatched|acknowledged or (outcome=="passed")!=(i<completed):
            fail("invalid test sequence outcome")
        if row["dispatchAttempted"]!=(outcome in dispatched|acknowledged) or row["replyAcknowledged"]!=(outcome in acknowledged):
            fail("invalid test sequence attempt receipt")
        if row["replyAcknowledged"]:
            if not exact_integer(row["afterFrame"],frame+1,9007199254740990) or not isinstance(row["afterFingerprint"],str) or not SHA.fullmatch(row["afterFingerprint"]) or row["afterFingerprint"]==fingerprint:
                fail("invalid test sequence acknowledged stamp")
            frame=row["afterFrame"];fingerprint=row["afterFingerprint"]
        elif row["afterFrame"] is not None or row["afterFingerprint"] is not None:
            fail("unacknowledged test sequence stamp")
    if not exact_integer(result["lastAcknowledgedFrame"],frame,frame) or result["lastAcknowledgedFingerprint"]!=fingerprint or diff_json_bytes(result)>MAX_TEST_SEQUENCE_BYTES:
        fail("invalid test sequence final receipt")
    return result


MAX_SUITE_INPUT=1<<20
MAX_SUITE_CASES=32


def read_suite_input(stream):
    return read_semantic_input(stream,MAX_SUITE_INPUT,"test suite",{"cases"},"test suite requires cases")


def verify_assertion_receipt(expected,result):
    allowed={"ok","code","instance","generation","frame","fingerprint","assertionCount","passedCount","failedCount","results","schema"}
    if not isinstance(result,dict) or result.keys()!=allowed or result["schema"]!=SCHEMA or type(result["ok"]) is not bool:
        fail("invalid assertion receipt shape")
    if result["instance"]!=expected["instance"] or result["generation"]!=expected["generation"] or not exact_integer(result["frame"],expected["frame"],expected["frame"]) or result["fingerprint"]!=expected["fingerprint"]:
        fail("assertion receipt stamp mismatch")
    n=expected["count"];rows=result["results"];passed=result["passedCount"];failed=result["failedCount"];ok=result["ok"]
    if not exact_integer(result["assertionCount"],n,n) or not exact_integer(passed,0,n) or not exact_integer(failed,n-passed,n-passed) or (passed==n)!=ok or not isinstance(rows,list) or len(rows)!=n or result["code"]!=("ok" if ok else "assertion-failed"):
        fail("invalid assertion receipt totals")
    reasons={"present":{"matched","missing","role-mismatch","required-state-missing","forbidden-state-present","parent-mismatch"},"absent":{"matched","unexpected-presence"},"count":{"matched","count-mismatch"},"order":{"matched","order-mismatch","order-identity-missing"}}
    actual_passed=0
    for i,row in enumerate(rows):
        common={"index","kind","passed","reason"}
        if not isinstance(row,dict) or not common<=row.keys() or not exact_integer(row["index"],i,i) or not isinstance(row["kind"],str) or row["kind"] not in reasons or not isinstance(row["reason"],str) or row["reason"] not in reasons[row["kind"]] or type(row["passed"]) is not bool or row["passed"]!=(row["reason"]=="matched"):
            fail("invalid assertion receipt row")
        kind=row["kind"];reason=row["reason"]
        if kind=="count":
            if row.keys()!=common|{"observedCount"} or not exact_integer(row["observedCount"],0,MAX_DIFF_ROWS):
                fail("invalid assertion count receipt")
        elif kind=="order" and reason!="order-identity-missing":
            if row.keys()!=common|{"firstPosition","secondPosition"} or not exact_integer(row["firstPosition"],0,MAX_DIFF_ROWS-1) or not exact_integer(row["secondPosition"],0,MAX_DIFF_ROWS-1) or row["firstPosition"]==row["secondPosition"] or (row["firstPosition"]<row["secondPosition"])!=(reason=="matched"):
                fail("invalid assertion order receipt")
        elif row.keys()!=common:
            fail("unexpected assertion receipt fields")
        actual_passed+=row["passed"]
    if actual_passed!=passed or diff_json_bytes(result)>MAX_DIFF_PAGE_BYTES:
        fail("invalid assertion receipt consistency")
    return result


def test_suite_report(value):
    if not isinstance(value,dict) or value.keys()!={"cases"} or not isinstance(value["cases"],list) or not 1<=len(value["cases"])<=MAX_SUITE_CASES:
        fail("invalid test suite case count")
    names=set();results=[]
    # Each receipt is closed, validated, and bound to explicit caller-declared
    # authority. The sole transport-unknown envelope has no stamp and remains
    # unbound indeterminate, never a verified result or retry instruction.
    uncertain={"pre-unavailable","pre-state-refused","pre-stale-frame","deadline","dispatch-unknown","reply-invalid","post-unavailable","post-state-refused","post-stale-frame"}
    for case in value["cases"]:
        if not isinstance(case,dict) or case.keys()!={"case","kind","expected","receipt"} or not isinstance(case["case"],str) or not NAME.fullmatch(case["case"]) or case["case"] in names or not isinstance(case["kind"],str) or case["kind"] not in ("sequence","assertion"):
            fail("invalid or duplicate test suite case")
        names.add(case["case"]);kind=case["kind"];expected=case["expected"];receipt=case["receipt"]
        if not isinstance(expected,dict) or expected.keys()!={"instance","generation","frame","fingerprint","count"} or not isinstance(expected["instance"],str) or not NAME.fullmatch(expected["instance"]) or not exact_integer(expected["count"],1,MAX_TEST_SEQUENCE_STEPS if kind=="sequence" else MAX_ASSERTIONS):
            fail("invalid test suite expected case authority")
        validate_stamp(expected,required=True)
        bound=True;requested=expected["count"];passed=None
        if kind=="sequence":
            if isinstance(receipt,dict) and receipt.keys()=={"ok","code","dispatchMayHaveOccurred","schema"} and receipt.get("ok") is False and receipt.get("code")=="sequence-transport-unknown" and receipt.get("dispatchMayHaveOccurred") is True and receipt.get("schema")==SCHEMA:
                bound=False;status="indeterminate";reason="transport-unknown-unbound"
            else:
                checked=verify_sequence_receipt_shape(expected,expected["instance"],requested,receipt)
                passed=checked["completedSteps"]
                reason="passed" if checked["ok"] else checked["steps"][-1]["outcome"]
                status="passed" if checked["ok"] else "indeterminate" if reason in uncertain else "failed"
        else:
            checked=verify_assertion_receipt(expected,receipt);passed=checked["passedCount"]
            status="passed" if checked["ok"] else "failed"
            reason="passed" if checked["ok"] else next(r["reason"] for r in checked["results"] if not r["passed"])
        results.append({"case":case["case"],"kind":kind,"status":status,"reason":reason,"receiptBound":bound,"requestedCount":requested,"passedCount":passed})
    passed_cases=sum(r["status"]=="passed" for r in results);failed_cases=sum(r["status"]=="failed" for r in results);unknown_cases=len(results)-passed_cases-failed_cases
    ok=passed_cases==len(results)
    result={"ok":ok,"code":"ok" if ok else "suite-not-passed","caseCount":len(results),"passedCases":passed_cases,"failedCases":failed_cases,"indeterminateCases":unknown_cases,"cases":results}
    if diff_json_bytes({**result,"schema":SCHEMA})>MAX_DIFF_PAGE_BYTES:fail("test suite report limit")
    return result



MAX_SHARD_INPUT=2<<20
MAX_SHARDS=32
SUITE_SEQUENCE_UNCERTAIN=frozenset(("pre-unavailable","pre-state-refused","pre-stale-frame","deadline","dispatch-unknown","reply-invalid","post-unavailable","post-state-refused","post-stale-frame"))
SUITE_SEQUENCE_FAILED=frozenset(("pre-state-mismatch","action-refused","post-state-mismatch"))
SUITE_ASSERTION_FAILED=frozenset(("missing","role-mismatch","required-state-missing","forbidden-state-present","parent-mismatch","unexpected-presence","count-mismatch","order-mismatch","order-identity-missing"))


def read_shard_input(stream):
    return read_semantic_input(stream,MAX_SHARD_INPUT,"test shards",{"shards"},"test shards require shards")


def suite_report_digest(report):
    # Closed ASCII JSON shape, sorted keys, compact separators, no newline.
    return digest(json.dumps(report,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("ascii"))


def verify_compact_suite_report(expected,report):
    keys={"ok","code","caseCount","passedCases","failedCases","indeterminateCases","cases","schema"}
    if not isinstance(report,dict) or report.keys()!=keys or report["schema"]!=SCHEMA or type(report["ok"]) is not bool:
        fail("invalid compact suite report shape")
    count=expected["caseCount"];rows=report["cases"]
    if not exact_integer(report["caseCount"],count,count) or not isinstance(rows,list) or len(rows)!=count:
        fail("compact suite report case count mismatch")
    rows_keys={"case","kind","status","reason","receiptBound","requestedCount","passedCount"}
    counts={"passed":0,"failed":0,"indeterminate":0}
    for name,row in zip(expected["cases"],rows):
        if not isinstance(row,dict) or row.keys()!=rows_keys or row["case"]!=name or not isinstance(row["kind"],str) or row["kind"] not in ("sequence","assertion") or not isinstance(row["status"],str) or row["status"] not in counts or not isinstance(row["reason"],str) or type(row["receiptBound"]) is not bool:
            fail("invalid compact suite row")
        kind=row["kind"];status=row["status"];reason=row["reason"];bound=row["receiptBound"];n=row["requestedCount"];passed=row["passedCount"]
        if not exact_integer(n,1,MAX_TEST_SEQUENCE_STEPS if kind=="sequence" else MAX_ASSERTIONS):
            fail("invalid compact suite requested count")
        if not bound:
            if not (kind=="sequence" and status=="indeterminate" and reason=="transport-unknown-unbound" and passed is None):
                fail("invalid unbound compact suite row")
        elif status=="passed":
            if reason!="passed" or not exact_integer(passed,n,n):
                fail("invalid passed compact suite row")
        else:
            if not exact_integer(passed,0,n-1):
                fail("invalid nonpassing compact suite count")
            if kind=="assertion":
                if status!="failed" or reason not in SUITE_ASSERTION_FAILED:
                    fail("invalid assertion compact suite outcome")
            elif (status=="failed" and reason not in SUITE_SEQUENCE_FAILED) or (status=="indeterminate" and reason not in SUITE_SEQUENCE_UNCERTAIN):
                fail("invalid sequence compact suite outcome")
        counts[status]+=1
    ok=counts["passed"]==count
    if report["ok"] is not ok or report["code"]!=("ok" if ok else "suite-not-passed") or any(not exact_integer(report[k],counts[v],counts[v]) for k,v in (("passedCases","passed"),("failedCases","failed"),("indeterminateCases","indeterminate"))):
        fail("invalid compact suite report totals")
    if diff_json_bytes(report)>MAX_DIFF_PAGE_BYTES or suite_report_digest(report)!=expected["sha256"]:
        fail("compact suite report digest or size mismatch")
    return counts


def test_shard_report(value):
    if not isinstance(value,dict) or value.keys()!={"shards"} or not isinstance(value["shards"],list) or not 1<=len(value["shards"])<=MAX_SHARDS:
        fail("invalid test shard count")
    shards=set();cases=set();results=[];totals={"passed":0,"failed":0,"indeterminate":0}
    for entry in value["shards"]:
        if not isinstance(entry,dict) or entry.keys()!={"shard","expected","report"} or not isinstance(entry["shard"],str) or not NAME.fullmatch(entry["shard"]) or entry["shard"] in shards:
            fail("invalid or duplicate test shard")
        expected=entry["expected"]
        if not isinstance(expected,dict) or expected.keys()!={"sha256","caseCount","cases"} or not isinstance(expected["sha256"],str) or not SHA.fullmatch(expected["sha256"]) or not exact_integer(expected["caseCount"],1,MAX_SUITE_CASES) or not isinstance(expected["cases"],list) or len(expected["cases"])!=expected["caseCount"]:
            fail("invalid expected shard authority")
        for name in expected["cases"]:
            if not isinstance(name,str) or not NAME.fullmatch(name) or name in cases:
                fail("invalid or duplicate expected shard case")
            cases.add(name)
        counts=verify_compact_suite_report(expected,entry["report"])
        shards.add(entry["shard"])
        for status in totals:totals[status]+=counts[status]
        status="passed" if counts["passed"]==expected["caseCount"] else "indeterminate" if counts["indeterminate"] else "failed"
        results.append({"shard":entry["shard"],"status":status,"caseCount":expected["caseCount"],"passedCases":counts["passed"],"failedCases":counts["failed"],"indeterminateCases":counts["indeterminate"]})
    ok=totals["passed"]==len(cases)
    result={"ok":ok,"code":"ok" if ok else "shards-not-passed","shardCount":len(results),"caseCount":len(cases),"passedCases":totals["passed"],"failedCases":totals["failed"],"indeterminateCases":totals["indeterminate"],"shards":results}
    if diff_json_bytes({**result,"schema":SCHEMA})>MAX_DIFF_PAGE_BYTES:fail("test shard report limit")
    return result



MAX_CAPTURE_DIFF_INPUT=24<<20
MAX_CAPTURE_DIFF_PIXELS=2097152


def read_capture_diff_input(stream):
    return read_semantic_input(stream,MAX_CAPTURE_DIFF_INPUT,"capture diff",{"before","after"},"capture diff requires before and after")


def capture_diff_side(side):
    import base64,binascii,struct
    if not isinstance(side,dict) or side.keys()!={"expected","verified","bmpBase64"}:
        fail("invalid capture diff side")
    expected=side["expected"];verified=side["verified"]
    if (not isinstance(expected,dict) or expected.keys()!={"instance","generation","frame","fingerprint","sha256"} or
        not isinstance(expected["instance"],str) or not NAME.fullmatch(expected["instance"]) or
        not isinstance(expected["sha256"],str) or not SHA.fullmatch(expected["sha256"])):
        fail("invalid capture diff expected authority")
    validate_stamp(expected,required=True)
    if (not isinstance(verified,dict) or verified.keys()!={"instance","generation","frame","fingerprint","captureVerified","captureReceipt"} or
        verified["captureVerified"] is not True or verified["instance"]!=expected["instance"] or verified["generation"]!=expected["generation"] or
        not exact_integer(verified["frame"],expected["frame"],expected["frame"]) or verified["fingerprint"]!=expected["fingerprint"]):
        fail("capture diff verified stamp mismatch")
    receipt=verified["captureReceipt"]
    keys={"schema","name","width","height","byteLength","frame","fingerprint","sha256"}
    if (not isinstance(receipt,dict) or receipt.keys()!=keys or receipt["schema"]!="wang-gui-capture/v1" or
        not exact_integer(receipt["frame"],expected["frame"],expected["frame"]) or receipt["fingerprint"]!=expected["fingerprint"] or
        receipt["sha256"]!=expected["sha256"] or not isinstance(receipt["name"],str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}\.bmp",receipt["name"]) or
        not exact_integer(receipt["width"],1,2048) or not exact_integer(receipt["height"],1,1536) or receipt["width"]*receipt["height"]>MAX_CAPTURE_DIFF_PIXELS):
        fail("invalid capture diff receipt")
    base=receipt["name"][:-4].upper()
    if base in {"CON","PRN","AUX","NUL"} or re.fullmatch(r"(?:COM|LPT)[1-9]",base):
        fail("invalid capture diff device name")
    width=receipt["width"];height=receipt["height"];size=54+width*height*4
    if not exact_integer(receipt["byteLength"],size,size):
        fail("capture diff byte length mismatch")
    encoded=side["bmpBase64"]
    if not isinstance(encoded,str) or len(encoded)!=4*((size+2)//3) or not encoded.isascii():
        fail("invalid capture diff base64 length")
    try:
        data=base64.b64decode(encoded,validate=True)
    except (ValueError,binascii.Error):
        fail("invalid capture diff base64")
    # Canonical pad bits and exact encoding, not just a permissive decoder.
    if len(data)!=size or base64.b64encode(data).decode("ascii")!=encoded:
        fail("noncanonical capture diff base64")
    if digest(data)!=expected["sha256"]:
        fail("capture diff SHA-256 mismatch")
    if (data[:2]!=b"BM" or struct.unpack_from("<I",data,2)[0]!=size or struct.unpack_from("<I",data,10)[0]!=54 or
        struct.unpack_from("<I",data,14)[0]!=40 or struct.unpack_from("<iiHHII",data,18)!=(width,height,1,32,0,size-54)):
        fail("capture diff BMP dimensions/format mismatch")
    return width,height,data



def scan_capture_rect(before,after,width,height,x0,y0,x1,y1):
    count=0;maximum=0;min_x=x1;min_y=y1;max_x=-1;max_y=-1
    # BI_RGB32 with positive height: wire rows bottom-up, report absolute
    # top-left half-open coordinates. Include every stored BGRA channel.
    for y in range(y0,y1):
        row=height-1-y
        for x in range(x0,x1):
            at=54+(row*width+x)*4
            if before[at:at+4]==after[at:at+4]:
                continue
            count+=1
            min_x=min(min_x,x);min_y=min(min_y,y);max_x=max(max_x,x);max_y=max(max_y,y)
            maximum=max(maximum,abs(before[at]-after[at]),abs(before[at+1]-after[at+1]),abs(before[at+2]-after[at+2]),abs(before[at+3]-after[at+3]))
    bbox=None if count==0 else {"x0":min_x,"y0":min_y,"x1":max_x+1,"y1":max_y+1}
    return count,bbox,maximum


def capture_diff_pair(value):
    width,height,before=capture_diff_side(value["before"])
    w,h,after=capture_diff_side(value["after"])
    if (width,height)!=(w,h):
        fail("capture diff geometry mismatch")
    return width,height,before,after


def capture_diff(value):
    if not isinstance(value,dict) or value.keys()!={"before","after"}:
        fail("invalid capture diff input")
    width,height,before,after=capture_diff_pair(value)
    header_equal=before[:54]==after[:54];byte_identical=before==after
    count,bbox,maximum=(0,None,0) if byte_identical else scan_capture_rect(before,after,width,height,0,0,width,height)
    equal=count==0
    return {"ok":equal,"code":"ok" if equal else "capture-pixel-mismatch","width":width,"height":height,"pixelCount":width*height,"changedPixels":count,"bbox":bbox,"maxChannelDelta":maximum,"headerEqual":header_equal,"byteIdentical":byte_identical}


MAX_CAPTURE_REGIONS=16
MAX_CAPTURE_REGION_PIXELS=2097152


def read_capture_region_input(stream):
    return read_semantic_input(stream,MAX_CAPTURE_DIFF_INPUT,"capture region assertion",{"before","after","regions"},"capture region assertion requires before, after and regions")


def capture_region_assert(value):
    if not isinstance(value,dict) or value.keys()!={"before","after","regions"} or not isinstance(value["regions"],list) or not 1<=len(value["regions"])<=MAX_CAPTURE_REGIONS:
        fail("invalid capture region assertion count")
    width,height,before,after=capture_diff_pair(value)
    names=set();plan=[];charge=0
    # Complete bounded plan before any pixel comparisons. Overlap is allowed
    # but its area is charged again to the same total logical work cap.
    for region in value["regions"]:
        if (not isinstance(region,dict) or region.keys()!={"region","x0","y0","x1","y1","expect"} or
            not isinstance(region["region"],str) or not NAME.fullmatch(region["region"]) or region["region"] in names or
            not isinstance(region["expect"],str) or region["expect"] not in ("equal","different") or
            not exact_integer(region["x0"],0,width-1) or not exact_integer(region["y0"],0,height-1) or
            not exact_integer(region["x1"],region["x0"]+1,width) or not exact_integer(region["y1"],region["y0"]+1,height)):
            fail("invalid or duplicate capture region assertion")
        area=(region["x1"]-region["x0"])*(region["y1"]-region["y0"])
        if area>MAX_CAPTURE_REGION_PIXELS-charge:
            fail("capture region comparison budget exceeded")
        names.add(region["region"]);charge+=area;plan.append((region,area))
    identical=before==after;results=[];passed=0
    for region,area in plan:
        count,bbox,maximum=(0,None,0) if identical else scan_capture_rect(before,after,width,height,region["x0"],region["y0"],region["x1"],region["y1"])
        equal=count==0;expect_equal=region["expect"]=="equal";success=equal==expect_equal
        reason=("matched-equal" if equal else "matched-different") if success else ("unexpected-equality" if equal else "unexpected-difference")
        passed+=success
        results.append({"region":region["region"],"expect":region["expect"],"passed":success,"reason":reason,"pixelCount":area,"changedPixels":count,"bbox":bbox,"maxChannelDelta":maximum})
    ok=passed==len(results)
    return {"ok":ok,"code":"ok" if ok else "capture-region-assertion-failed","width":width,"height":height,"regionCount":len(results),"passedCount":passed,"failedCount":len(results)-passed,"comparedPixels":charge,"headerEqual":before[:54]==after[:54],"byteIdentical":identical,"results":results}



MAX_CAPTURE_SEQUENCE_FRAMES=8
MAX_CAPTURE_SEQUENCE_PIXELS=2097152


def read_capture_sequence_input(stream):
    return read_semantic_input(stream,MAX_CAPTURE_DIFF_INPUT,"capture sequence assertion",{"frames","steps"},"capture sequence assertion requires frames and steps")


def capture_sequence_assert(value):
    if (not isinstance(value,dict) or value.keys()!={"frames","steps"} or not isinstance(value["frames"],list) or
        not 2<=len(value["frames"])<=MAX_CAPTURE_SEQUENCE_FRAMES or not isinstance(value["steps"],list) or
        len(value["steps"])!=len(value["frames"])-1):
        fail("invalid capture sequence assertion count")
    for step in value["steps"]:
        if (not isinstance(step,dict) or step.keys()!={"frame","pixels"} or not isinstance(step["frame"],str) or
            step["frame"] not in ("same","advance") or not isinstance(step["pixels"],str) or step["pixels"] not in ("equal","different")):
            fail("invalid capture sequence transition expectation")
    # Validate every complete receipt, exact bytes, geometry, generation and
    # temporal identity before performing any adjacent pixel comparison.
    frames=[];observed=[];previous=None
    width=height=0;instance=generation=None;charge=0
    for side in value["frames"]:
        w,h,data=capture_diff_side(side);stamp=side["expected"]
        if previous is None:
            width,height=w,h;instance=stamp["instance"];generation=stamp["generation"]
            charge=(len(value["frames"])-1)*width*height
            if charge>MAX_CAPTURE_SEQUENCE_PIXELS:
                fail("capture sequence comparison budget exceeded")
        else:
            if (w,h)!=(width,height) or stamp["instance"]!=instance or stamp["generation"]!=generation:
                fail("capture sequence geometry or generation mismatch")
            advance=stamp["frame"]>previous["frame"]
            if stamp["frame"]<previous["frame"] or (stamp["fingerprint"]!=previous["fingerprint"])!=advance:
                fail("capture sequence contradictory revision or fingerprint")
            observed.append("advance" if advance else "same")
        frames.append(data);previous=stamp
    results=[];passed=0
    for index,step in enumerate(value["steps"]):
        before,after=frames[index],frames[index+1]
        identical=before==after
        count,bbox,maximum=(0,None,0) if identical else scan_capture_rect(before,after,width,height,0,0,width,height)
        pixels="equal" if count==0 else "different"
        frame_pass=observed[index]==step["frame"];pixels_pass=pixels==step["pixels"];success=frame_pass and pixels_pass
        passed+=success
        results.append({"transition":index,"passed":success,"framePassed":frame_pass,"pixelPassed":pixels_pass,"frameReason":("matched-" if frame_pass else "unexpected-")+observed[index],"pixelReason":("matched-" if pixels_pass else "unexpected-")+pixels,"changedPixels":count,"bbox":bbox,"maxChannelDelta":maximum,"headerEqual":before[:54]==after[:54],"byteIdentical":identical})
    ok=passed==len(results)
    return {"ok":ok,"code":"ok" if ok else "capture-sequence-assertion-failed","width":width,"height":height,"frameCount":len(frames),"transitionCount":len(results),"passedCount":passed,"failedCount":len(results)-passed,"comparedPixels":charge,"results":results}



def read_frame_evidence_input(stream):
    return read_semantic_input(stream,MAX_CAPTURE_DIFF_INPUT,"frame evidence",{"snapshot","capture"},"frame evidence requires snapshot and capture")


def frame_evidence_digest(domain,value):
    # Stable canonical ASCII JSON object/array encoding. Array order is
    # semantic paint order; page boundaries and object key order are not.
    raw=json.dumps(value,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("ascii")
    return digest(domain+b"\0"+raw)


def frame_evidence(value):
    if not isinstance(value,dict) or value.keys()!={"snapshot","capture"}:
        fail("invalid frame evidence input")
    identity,rows=snapshot_sequence(value["snapshot"])
    width,height,data=capture_diff_side(value["capture"])
    stamp=value["capture"]["expected"]
    if identity!=(stamp["instance"],stamp["generation"],stamp["frame"],stamp["fingerprint"]):
        fail("frame evidence snapshot and capture stamp mismatch")
    semantic_hash=frame_evidence_digest(b"wang-gui-semantic-rows/1",rows)
    # capture_diff_side already recomputed the exact BMP hash and matched it
    # against this explicit expected receipt; do not fetch or reopen any file.
    bmp_hash=stamp["sha256"]
    authority={"instance":stamp["instance"],"generation":stamp["generation"],"frame":stamp["frame"],"fingerprint":stamp["fingerprint"],"semanticCount":len(rows),"semanticSha256":semantic_hash,"bmpSha256":bmp_hash,"width":width,"height":height,"byteLength":len(data)}
    evidence_hash=frame_evidence_digest(b"wang-gui-frame-evidence/1",authority)
    return {"ok":True,"code":"ok","semanticCount":len(rows),"width":width,"height":height,"byteLength":len(data),"semanticSha256":semantic_hash,"bmpSha256":bmp_hash,"evidenceSha256":evidence_hash}


def verify_capture_response(active, request, result):
    if result.get("ok") is not True:
        return result
    receipt=result.get("captureReceipt")
    if receipt is None:
        if request.get("verified",False):
            fail("verified capture receipt required")
        # Older apps may redraw/version during capture: do not imply exact
        # requested-frame or file verification for that legacy response.
        return {**result,"captureVerified":False}
    keys={"schema","name","width","height","byteLength","frame","fingerprint"}
    if not isinstance(receipt,dict) or receipt.keys()!=keys or receipt.get("schema")!="wang-gui-capture/v1":
        fail("invalid capture receipt")
    if (not exact_integer(receipt["frame"],1,9007199254740990) or receipt["frame"]!=request["frame"] or receipt["fingerprint"]!=request["fingerprint"] or
        not exact_integer(result.get("frame"),1,9007199254740990) or result["frame"]!=request["frame"] or result.get("fingerprint")!=request["fingerprint"]):
        fail("capture frame/fingerprint mismatch")
    name=receipt["name"];width=receipt["width"];height=receipt["height"]
    if (not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}\.bmp",name) or
        not exact_integer(width,1,2048) or not exact_integer(height,1,1536) or width*height>2097152):
        fail("capture bounds or name refused")
    base=name[:-4].upper()
    if base in {"CON","PRN","AUX","NUL"} or re.fullmatch(r"(?:COM|LPT)[1-9]",base):
        fail("capture device basename refused")
    expected=54+width*height*4
    if not exact_integer(receipt["byteLength"],expected,expected):
        fail("capture byte length mismatch")
    root=active["run"]
    if private_dir(root)!=root: fail("changed capture root")
    path=local_file(root,name);before=path.lstat()
    def identity(st): return (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_nlink)
    if not stat.S_ISREG(before.st_mode) or before.st_size!=expected or before.st_nlink!=1:
        fail("expected exact bounded BMP file with one link")
    # Private root limits traversal; reject hardlinks and non-owner files
    # before opening even when an app can create names inside that root.
    if _WINDOWS:
        _WINDOWS.verify_private(path,directory=False)
    elif os.name!="posix" or before.st_uid!=os.getuid():
        fail("capture owner refused")
    # Same opened regular file for BMP header and streamed digest. Reject
    # changed path or file identity after read; no client-provided path.
    flags=os.O_RDONLY|getattr(os,"O_BINARY",0)|getattr(os,"O_NOFOLLOW",0)
    fd=os.open(path,flags)
    import struct
    with os.fdopen(fd,"rb") as stream:
        start=os.fstat(stream.fileno())
        if not stat.S_ISREG(start.st_mode) or identity(start)!=identity(before) or (os.name=="posix" and start.st_uid!=os.getuid()):
            fail("changed capture file")
        header=stream.read(54)
        if len(header)!=54 or header[:2]!=b"BM": fail("invalid capture BMP header")
        if (struct.unpack_from("<I",header,2)[0]!=expected or struct.unpack_from("<I",header,10)[0]!=54 or
            struct.unpack_from("<I",header,14)[0]!=40 or struct.unpack_from("<iiHHII",header,18)!=(width,height,1,32,0,expected-54)):
            fail("capture BMP dimensions/format mismatch")
        hasher=hashlib.sha256(header);remaining=expected-54
        while remaining>0:
            chunk=stream.read(min(65536,remaining))
            if not chunk: fail("truncated capture BMP")
            hasher.update(chunk);remaining-=len(chunk)
        if stream.read(1) or identity(os.fstat(stream.fileno()))!=identity(start):
            fail("changed capture bytes")
    after=local_file(root,name).lstat()
    if not stat.S_ISREG(after.st_mode) or identity(after)!=identity(before): fail("changed capture path")
    if _WINDOWS: _WINDOWS.verify_private(path,directory=False)
    elif after.st_uid!=os.getuid(): fail("capture owner refused")
    return {**result,"captureVerified":True,"captureReceipt":{**receipt,"sha256":hasher.hexdigest()}}


class AppTail:
    """Drain private app stdout/stderr continuously into bounded memory."""
    def __init__(self, stream):
        import threading
        self.stream=stream
        self.data=bytearray()
        self.lock=threading.Lock()
        self.thread=threading.Thread(target=self.drain,daemon=True)
        self.thread.start()

    def drain(self):
        try:
            while True:
                chunk=os.read(self.stream.fileno(),8192)
                if not chunk:
                    break
                with self.lock:
                    self.data.extend(chunk)
                    if len(self.data)>MAX_DIAGNOSTIC:
                        del self.data[:-MAX_DIAGNOSTIC]
        except (OSError, ValueError):
            pass

    def text(self, *tokens):
        with self.lock:
            value=bytes(self.data).decode("utf-8",errors="replace")
        if any(token and token in value for token in tokens):
            return "[redacted capability-bearing log]"
        return value

    def finish(self):
        self.thread.join(timeout=1)
        self.stream.close()


def close_child(active):
    child = active["child"]
    try:
        if child.poll() is None:
            try:
                previous = app_request(active, "inspect")
                if previous.get("ok"):
                    app_request(active, "close", {"frame":previous["frame"], "fingerprint":previous["fingerprint"]})
            except (Refused, ValueError, OSError, KeyError):
                pass
            try:
                child.wait(timeout=2)
            except subprocess.TimeoutExpired:
                signal_child(child)
                try:
                    child.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    signal_child(child, force=True)
                    child.wait(timeout=5)
    finally:
        finish_child(child, active.get("tail"))


def drop_run(active):
    path = active["run"]
    # The private run root is created exclusively, only the app owns contents.
    private_dir(path)
    shutil.rmtree(path)


def launch(root, receipt, instance, offscreen=False):
    run = root / ("run-" + secrets.token_hex(16))
    private_dir(run, create=True)
    try:
        token = private_secret(run / "token")
        for name in ("data", "cache", "tmp"):
            private_dir(run / name, create=True)
        env = dict(os.environ)
        env.update({"XDG_DATA_HOME":str(run/"data"), "XDG_CACHE_HOME":str(run/"cache"),
                    "TMPDIR":str(run/"tmp"), "TEMP":str(run/"tmp"), "TMP":str(run/"tmp"), "WANG_SANDBOX":str(run), "WANG_GUI_DATA_ROOT":str(run/"data"),
                    "WANG_GUI_CACHE_ROOT":str(run/"cache"), "WANG_GUI_INSTANCE":instance})
        argv = [receipt["artifact"], "--session-root", str(run),
                "--instance", instance, "--address", "127.0.0.1:0"]
        if offscreen:
            argv.append("--offscreen")
        child = owned_child(argv, run, env)
    except BaseException:
        if private_dir(run)!=run:
            fail('changed run root; cleanup refused')
        shutil.rmtree(run)
        raise
    active = {"child":child, "run":run, "token":token, "instance":instance,
              "receipt":receipt, "address":"", "tail":AppTail(child.stdout),
              "surface":"offscreen" if offscreen else "default"}
    try:
        deadline = time.monotonic()+15
        while time.monotonic() < deadline:
            if child.poll() is not None:
                fail("candidate app exited before ready: "+str(child.returncode))
            try:
                ready = json_read(run/"ready.json", 4096)
            except FileNotFoundError:
                time.sleep(.05)
                continue
            if ready.get("instance") != instance or not isinstance(ready.get("schema"), str):
                fail("candidate readiness identity mismatch")
            if offscreen and ready.get("surface") != "offscreen":
                fail("candidate did not acknowledge requested offscreen surface")
            active["testSequences"] = ready.get("testSequences") is True
            active["toggleTestSequences"] = ready.get("toggleTestSequences") is True
            active["address"] = ready["address"]
            endpoint(active["address"])
            answer = app_request(active, "inspect")
            if (not answer.get("ok") or answer.get("instance") != instance or
                not isinstance(answer.get("frame"), int) or answer["frame"] < 1 or
                not SHA.fullmatch(answer.get("fingerprint", ""))):
                fail("candidate inspector readiness proof failed")
            return active
        fail("candidate app readiness timeout")
    except BaseException as exc:
        close_child(active)
        logs=active["tail"].text(token)
        drop_run(active)
        if isinstance(exc,(Refused,ValueError,OSError,KeyError,subprocess.SubprocessError)) and logs:
            fail(str(exc)+"; app tail: "+logs[-4096:])
        raise


def active_status(active):
    if not active:
        return {"ok":True,"running":False}
    exit_code = active["child"].poll()
    return {"ok":True, "running":exit_code is None,
            "instance":active["instance"], "run":str(active["run"]),
            "generation":active["receipt"]["generation"],
            "artifact":active["receipt"]["artifact"], "sha256":active["receipt"]["sha256"],
            "exit":exit_code, "surface":active.get("surface", "default")}


def supervise(args):
    import hmac
    import signal
    import socket
    if args.profile != "dev" or not NAME.fullmatch(args.instance):
        fail("foreground dev requires valid Dev instance")
    root = owned_root(args.output_root,"dev")
    lock = root/"build.lock"
    try:
        private_dir(lock, create=True)
    except FileExistsError:
        fail("output root already has active build/session")
    active = None
    secret = None
    listener = None
    old_handlers = {}
    def interrupted(signum, frame):
        raise KeyboardInterrupt()
    try:
        for sig in (signal.SIGINT, signal.SIGTERM):
            old_handlers[sig] = signal.signal(sig, interrupted)
        candidate = run_build(args, root)
        if not candidate["ok"]:
            return candidate
        try:
            active = launch(root, candidate, args.instance, args.offscreen)
            publish(root, candidate)
        except BaseException:
            if active:
                close_child(active)
                drop_run(active)
                active = None
            # If publishing failed before changing the pointer, discard only
            # our exact never-published generation.
            if not (root/"current.json").exists() or current(root)["generation"] != candidate["generation"]:
                cleanup_generation(root, candidate["generation"])
            raise
        secret = private_secret(root/"control-token")
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        listener.bind(("127.0.0.1",0))
        listener.listen(4)
        listener.settimeout(.2)
        address = "127.0.0.1:"+str(listener.getsockname()[1])
        atomic_json(root/"control.json", {"schema":SCHEMA,"address":address,"instance":args.instance})
        print(json.dumps({"schema":SCHEMA,"ok":True,"code":"ready", **active_status(active)},separators=(",",":")),flush=True)
        stop = False
        while not stop:
            try:
                peer,_ = listener.accept()
            except socket.timeout:
                continue
            with peer:
                peer.settimeout(3)
                try:
                    req = read_line(peer,4096)
                    auth = req.pop("token","")
                    if not isinstance(auth,str) or not hmac.compare_digest(auth,secret):
                        fail("authentication refused")
                    op = req.pop("op", "")
                    if op in ("status","rebuild","stop","inspect","logs") and req:
                        fail("unexpected command fields")
                    if op == "status":
                        result=active_status(active)
                    elif op == "logs":
                        result={"ok":True,"generation":active["receipt"]["generation"],"diagnostics":active["tail"].text(active["token"],secret)}
                    elif op == "inspect":
                        result={**app_request(active,"inspect"), "generation":active["receipt"]["generation"], "run":str(active["run"])}
                    elif op=="query-batch":
                        validate_batch_fields(req)
                        if req.pop("generation") != active["receipt"]["generation"]:
                            fail("stale generation")
                        answer=verify_batch_response(active,req,app_request(active,op,req))
                        result={**answer,"generation":active["receipt"]["generation"]}
                    elif op=="ancestors":
                        result=ancestor_request(active,req)
                    elif op=="hit":
                        result=hit_request(active,req)
                    elif op=="query-state":
                        result=state_request(active,req)
                    elif op=="events":
                        result=event_request(active,req)
                    elif op=="semantic-snapshot":
                        result=snapshot_request(active,req)
                    elif op=="test-sequence":
                        result=test_sequence_request(active,req,args.test_sequences)
                    elif op=="toggle-test-sequence":
                        result=toggle_test_sequence_request(active,req,args.toggle_test_sequences)
                    elif op in ("query","children"):
                        validate_query_fields(op,req)
                        if "generation" in req and req.pop("generation") != active["receipt"]["generation"]:
                            fail("stale generation")
                        result={**app_request(active,op,req), "generation":active["receipt"]["generation"]}
                    elif op in ("action","capture"):
                        validate_action_fields(op,req)
                        if req.pop("generation") != active["receipt"]["generation"]:
                            fail("stale generation")
                        answer=app_request(active,op,req)
                        if op=="capture": answer=verify_capture_response(active,req,answer)
                        result={**answer, "generation":active["receipt"]["generation"], "run":str(active["run"])}
                    elif op == "rebuild":
                        # Compile a new immutable candidate while the old app
                        # continues to serve. Only successful readiness commits.
                        try:
                            candidate=run_build(args,root)
                        except (Refused, ValueError, OSError, KeyError, subprocess.SubprocessError) as exc:
                            candidate={"ok":False,"code":"build-refused","message":str(exc)}
                        if not candidate["ok"]:
                            result={**candidate,"previous":active_status(active)}
                        else:
                            fresh=None
                            try:
                                fresh=launch(root,candidate,args.instance,args.offscreen)
                                previous=current(root)
                                atomic_json(root/"current.json",candidate)
                            except (Refused,ValueError,OSError,KeyError,subprocess.SubprocessError) as exc:
                                if fresh:
                                    close_child(fresh); drop_run(fresh)
                                cleanup_generation(root,candidate["generation"])
                                result={"ok":False,"code":"candidate-not-ready","message":str(exc),"previous":active_status(active)}
                            else:
                                old=active
                                active=fresh
                                close_child(old); drop_run(old)
                                result={"ok":True,"code":"restarted",**active_status(active)}
                                if previous and previous["generation"]!=candidate["generation"]:
                                    try:
                                        cleanup_generation(root,previous["generation"])
                                    except (Refused,OSError,ValueError,KeyError) as exc:
                                        result["cleanupWarning"]=str(exc)
                    elif op == "stop":
                        stop=True
                        close_child(active)
                        result={"ok":True,"code":"stopped","instance":args.instance}
                    else:
                        fail("unknown command")
                    result=sanitized(result,secret,active["token"])
                except (Refused,ValueError,OSError,KeyError,RecursionError,subprocess.SubprocessError) as exc:
                    result={"ok":False,"code":"refused","message":str(exc)}
                result["schema"]=SCHEMA
                try:
                    peer.settimeout(5)
                    peer.sendall((json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n").encode())
                except OSError:
                    pass
        return {"ok":True,"code":"stopped","instance":args.instance}
    except KeyboardInterrupt:
        return {"ok":True,"code":"interrupted","instance":args.instance}
    finally:
        if listener:
            listener.close()
        if active:
            close_child(active)
            drop_run(active)
        if secret is not None:
            (root/"control-token").unlink(missing_ok=True)
            (root/"control.json").unlink(missing_ok=True)
        for sig,handler in old_handlers.items():
            signal.signal(sig,handler)
        lock.rmdir()



def validate_capture_expectation(args):
    expected=getattr(args,"expect_sha256",None)
    if expected is None:
        return None
    if args.command!="capture" or getattr(args,"verified",False) is not True or not isinstance(expected,str) or not SHA.fullmatch(expected):
        fail("capture expectation requires --verified and 64 lowercase hexadecimal SHA-256")
    return expected


def compare_capture_expectation(expected,fields,instance,result):
    if not isinstance(result,dict) or type(result.get("ok")) is not bool:
        return {"ok":False,"code":"capture-expectation-unverified","captureExpectation":"unverified","captureMayHaveOccurred":True}
    if not result["ok"]:
        return result
    receipt=result.get("captureReceipt")
    # The supervisor has already checked the owned file and streamed its hash.
    # Only compare that exact frame-bound receipt; do not reopen or redispatch.
    keys={"schema","name","width","height","byteLength","frame","fingerprint","sha256"}
    if (result.get("code")!="captured" or result.get("captureVerified") is not True or result.get("instance")!=instance or
        result.get("generation")!=fields["generation"] or not exact_integer(result.get("frame"),fields["frame"],fields["frame"]) or result.get("fingerprint")!=fields["fingerprint"] or
        not isinstance(receipt,dict) or receipt.keys()!=keys or receipt["schema"]!="wang-gui-capture/v1" or
        not exact_integer(receipt["frame"],fields["frame"],fields["frame"]) or receipt["fingerprint"]!=fields["fingerprint"] or
        not isinstance(receipt["name"],str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}\.bmp",receipt["name"]) or
        not exact_integer(receipt["width"],1,2048) or not exact_integer(receipt["height"],1,1536) or receipt["width"]*receipt["height"]>2097152 or
        not exact_integer(receipt["byteLength"],54+receipt["width"]*receipt["height"]*4,54+receipt["width"]*receipt["height"]*4) or
        not isinstance(receipt["sha256"],str) or not SHA.fullmatch(receipt["sha256"])):
        return {"ok":False,"code":"capture-expectation-unverified","captureExpectation":"unverified","captureMayHaveOccurred":True}
    base=receipt["name"][:-4].upper()
    if base in {"CON","PRN","AUX","NUL"} or re.fullmatch(r"(?:COM|LPT)[1-9]",base):
        return {"ok":False,"code":"capture-expectation-unverified","captureExpectation":"unverified","captureMayHaveOccurred":True}
    if receipt["sha256"]==expected:
        return {**result,"captureExpectation":"matched"}
    return {**result,"ok":False,"code":"capture-sha256-mismatch","captureExpectation":"mismatch"}


def command(args):
    expected_capture_sha=validate_capture_expectation(args)
    root=private_dir(Path(args.output_root).expanduser().absolute())
    info=json_read(root/"control.json",4096)
    if info.get("schema")!=SCHEMA:
        fail("invalid supervisor endpoint")
    secret=read_secret(root/"control-token")
    payload={"token":secret,"op":args.command}
    if args.command in ("test-sequence","toggle-test-sequence"):
        raw=sys.stdin.buffer.read(3901)
        if len(raw)>3900:fail("test sequence stdin bytes exceeded")
        fields={"generation":args.generation,"frame":args.frame,"fingerprint":args.fingerprint,"steps":parse_test_steps(raw.decode("utf-8",errors="strict"))}
        if args.command=="toggle-test-sequence":validate_toggle_test_sequence_fields(fields)
        else:validate_test_sequence_fields(fields)
        payload.update(fields)
    if args.command=="query-batch":
        fields={"generation":args.generation,"frame":args.frame,"fingerprint":args.fingerprint,"selectors":parse_batch_selectors(args.selectors)}
        validate_batch_fields(fields)
        payload.update(fields)
    if args.command=="ancestors":
        fields={key:getattr(args,key) for key in ("id","ordinal","offset","limit","generation","frame","fingerprint") if getattr(args,key) is not None}
        validate_ancestor_fields(fields);payload.update(fields)
    if args.command=="hit":
        fields={key:getattr(args,key) for key in ("x","y","generation","frame","fingerprint")}
        validate_hit_fields(fields);payload.update(fields)
    if args.command=="semantic-snapshot":
        fields={key:getattr(args,key) for key in ("offset","limit","generation","frame","fingerprint") if getattr(args,key) is not None}
        validate_snapshot_fields(fields);payload.update(fields)
    if args.command=="events":
        fields={key:getattr(args,key) for key in ("after","through","limit","generation","frame","fingerprint") if getattr(args,key) is not None}
        validate_event_fields(fields);payload.update(fields)
    if args.command=="query-state":
        fields={key:getattr(args,key) for key in ("state","id","ordinal","role","offset","limit","generation","frame","fingerprint") if getattr(args,key) is not None}
        validate_state_fields(fields);payload.update(fields)
    if args.command in ("query","children"):
        fields={key:getattr(args,key) for key in ("id","role","offset","limit","generation","frame","fingerprint") if getattr(args,key) is not None}
        if args.command=="children" and args.ordinal is not None:
            fields["ordinal"]=args.ordinal
        validate_query_fields(args.command,fields)
        payload.update(fields)
    if args.command in ("action","capture"):
        fields={"frame":args.frame,"fingerprint":args.fingerprint,"generation":args.generation}
        if args.command=="capture" and args.verified:
            fields["verified"]=True
        if args.command=="action":
            fields.update({key:getattr(args,key) for key in ("id","ordinal","x","y","action","value") if getattr(args,key) is not None})
        if args.command=="action" and args.action=="set-value" and "value" in fields:
            text=fields["value"]
            if len(text)>17 or not re.fullmatch(r"-?(?:0|[1-9][0-9]*)",text):
                fail("set-value requires an exact decimal integer")
            fields["value"]=int(text)
        validate_action_fields(args.command,fields)
        payload.update(fields)
    if args.command in ("test-sequence","toggle-test-sequence"):
        try:
            result=sanitized(rpc(info["address"],payload,75,cap=MAX_TEST_SEQUENCE_BYTES),secret)
            if args.command=="toggle-test-sequence":return verify_toggle_test_sequence_receipt(fields,info["instance"],result)
            return verify_test_sequence_receipt(fields,info["instance"],result)
        except (Refused,OSError,ValueError,KeyError,RecursionError,TypeError):
            code="toggle-sequence-transport-unknown" if args.command=="toggle-test-sequence" else "sequence-transport-unknown"
            return {"ok":False,"code":code,"dispatchMayHaveOccurred":True}
    result=sanitized(rpc(info["address"],payload,210 if args.command=="rebuild" else 25 if args.command=="stop" else 10, cap=66048 if args.command in ("query-batch","ancestors","hit","query-state","events","semantic-snapshot") else 2_200_000),secret)
    if expected_capture_sha is not None:
        return compare_capture_expectation(expected_capture_sha,fields,info["instance"],result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build_options(commands.add_parser("build", help="build and publish one exact isolated profile"))
    commands.add_parser("semantic-assert",help="offline assert one complete compact snapshot against bounded declarative rules from stdin only")
    commands.add_parser("test-suite-report",help="offline aggregate bounded compact sequence and assertion receipts from stdin only")
    commands.add_parser("test-shard-report",help="offline aggregate bounded compact suite reports from stdin only")
    commands.add_parser("capture-diff",help="offline exact compare two supplied verified BMP byte receipts from stdin only")
    commands.add_parser("capture-region-assert",help="offline exact assert bounded regions on two supplied verified BMP byte receipts from stdin only")
    commands.add_parser("capture-sequence-assert",help="offline exact assert bounded adjacent verified BMP receipt transitions from stdin only")
    commands.add_parser("frame-evidence",help="offline bind complete compact semantic snapshot and verified BMP receipt to one exact supplied frame")
    diff=commands.add_parser("semantic-diff",help="offline compare two complete compact snapshot page sequences from stdin only")
    diff.add_argument("--offset",type=int,default=0)
    diff.add_argument("--limit",type=int,default=32)
    dev_parser = commands.add_parser("dev", help="foreground owned Dev session and explicit batch rebuild")
    build_options(dev_parser)
    dev_parser.add_argument("--instance",required=True)
    dev_parser.add_argument("--test-sequences",action="store_true",help="explicit synthetic app-owned test opt-in; requires app readiness acknowledgement")
    dev_parser.add_argument("--toggle-test-sequences",action="store_true",help="explicit synthetic checkbox-only test opt-in; requires separate app readiness acknowledgement")
    dev_parser.add_argument("--offscreen",action="store_true",help="explicit app-supported no-window Dev surface; require ready acknowledgement")
    for name in ("status","inspect","query","children","ancestors","hit","query-state","events","semantic-snapshot","test-sequence","toggle-test-sequence","query-batch","logs","rebuild","stop","action","capture"):
        control = commands.add_parser(name)
        control.add_argument("--output-root",required=True)
        if name in ("action","capture","query","children","ancestors","hit","query-state","events","semantic-snapshot","test-sequence","toggle-test-sequence","query-batch"):
            required=name in ("action","capture","ancestors","hit","query-state","events","semantic-snapshot","test-sequence","toggle-test-sequence","query-batch")
            control.add_argument("--frame",required=required,type=int)
            control.add_argument("--fingerprint",required=required)
            control.add_argument("--generation",required=required)
        if name=="query-batch":
            control.add_argument("--selectors",required=True,help="bounded JSON array of exact read-only selectors")
        if name in ("action","query","children","ancestors","query-state"):
            control.add_argument("--id",required=name in ("action","ancestors"))
        if name in ("action","children","ancestors","query-state"):
            control.add_argument("--ordinal",type=int)
        if name in ("query","children","query-state"):
            control.add_argument("--role")
        if name in ("query","children","ancestors","query-state","semantic-snapshot"):
            control.add_argument("--offset",type=int,default=0)
            control.add_argument("--limit",type=int,default=32)
        if name=="capture":
            control.add_argument("--verified",action="store_true",help="require exact frame-bound BMP receipt and streamed SHA-256")
            control.add_argument("--expect-sha256",help="with --verified, compare exact already-streamed BMP SHA-256; mismatch is nonpassing, capture may exist")
        if name=="events":
            control.add_argument("--after",type=int,default=0)
            control.add_argument("--through",type=int)
            control.add_argument("--limit",type=int,default=32)
        if name=="query-state":
            control.add_argument("--state",required=True)
        if name=="hit":
            control.add_argument("--x",required=True,type=int)
            control.add_argument("--y",required=True,type=int)
        if name=="action":
            control.add_argument("--x",type=int)
            control.add_argument("--y",type=int)
            control.add_argument("--action",choices=("activate","set-text","toggle","set-value","focus","focus-next","focus-previous"),default="activate")
            control.add_argument("--value",help="non-sensitive single-line text (empty clears) or exact decimal slider integer")
    args = parser.parse_args()
    try:
        if args.command=="build":
            result=build(args)
        elif args.command=="dev":
            result=supervise(args)
        elif args.command=="semantic-diff":
            result=semantic_diff(read_diff_input(sys.stdin.buffer),args.offset,args.limit)
        elif args.command=="semantic-assert":
            result=semantic_assert(read_assert_input(sys.stdin.buffer))
        elif args.command=="test-suite-report":
            result=test_suite_report(read_suite_input(sys.stdin.buffer))
        elif args.command=="test-shard-report":
            result=test_shard_report(read_shard_input(sys.stdin.buffer))
        elif args.command=="capture-diff":
            result=capture_diff(read_capture_diff_input(sys.stdin.buffer))
        elif args.command=="capture-region-assert":
            result=capture_region_assert(read_capture_region_input(sys.stdin.buffer))
        elif args.command=="capture-sequence-assert":
            result=capture_sequence_assert(read_capture_sequence_input(sys.stdin.buffer))
        elif args.command=="frame-evidence":
            result=frame_evidence(read_frame_evidence_input(sys.stdin.buffer))
        else:
            result=command(args)
    except (Refused, OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        result = {"ok": False, "code": "refused", "message": str(exc)}
    result.setdefault("schema", SCHEMA)
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
