#!/usr/bin/env python3
"""Build checked public-entry API indexes; no packages, examples or app executed."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
import stat
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "api-reference"
META = ROOT / "docs" / "api-families.json"
PACKAGES = (("wang-gui", ".", "src/gui.wang"), ("wang-gui-dev", "dev", "dev/src/Dev.wang"))
LOCALES = ("en", "zh-CN")
MAX_JSON = 4 * 1024 * 1024


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def digest(value):
    return hashlib.sha256(value).hexdigest()


def checked_inventory(wang):
    inventory = []
    for package, project, relative in PACKAGES:
        path = ROOT / relative
        source = path.read_bytes()
        if len(source) > MAX_JSON:
            raise ValueError("entry too large")
        checked = subprocess.run([str(wang), "symbols", project, "--json"], cwd=ROOT,
                                 capture_output=True, check=True, timeout=60).stdout
        if len(checked) > MAX_JSON:
            raise ValueError("compiler inventory too large")
        data = json.loads(checked, object_pairs_hook=unique_pairs)
        if data.get("format") != "wang-symbols/1" or data.get("ok") is not True or data.get("diagnostics"):
            raise ValueError("expected successful checked symbol inventory")
        modules = [m["id"] for m in data["modules"] if Path(m["file"]).resolve() == path]
        if len(modules) != 1:
            raise ValueError("entry module identity mismatch")
        module = modules[0]
        candidates = []
        for item in data["symbols"]:
            if not item["qualified_name"].startswith(module + "::"):
                continue
            name = item["name"]
            if item["qualified_name"] != module + "::" + name.replace(".", "::"):
                raise ValueError("unexpected qualified name")
            start, end = item["start"], item["end"]
            if not 0 <= start < end <= len(source):
                raise ValueError("invalid source byte span")
            span = source[start:end].decode("utf-8")
            # The current compiler span excludes the visibility modifier. Match
            # the token immediately preceding the declaration, not any comment.
            prefix = source[max(0, start-32):start].rsplit(b"\n", 1)[-1]
            explicit = bool(re.search(rb"\b(?:pub|public)[ \t]+$", prefix)) and b"//" not in prefix
            public = explicit or name.rsplit(".", 1)[-1][0].isupper()
            if item["kind"] not in ("fn", "class", "struct", "enum"):
                raise ValueError("new checked entry declaration kind needs review")
            expected = item["kind"] + " " + name.rsplit(".", 1)[-1]
            if not span.startswith(expected) or not re.match(r"^(fn|class|struct|enum)\s+\w+", span):
                raise ValueError("compiler span does not begin with named declaration")
            if not public:
                continue
            signature = span if item["kind"] == "fn" else span.split("{", 1)[0].rstrip()
            if explicit:
                signature = "pub " + signature
            candidates.append({"id": package + "::" + name, "package": package,
                               "name": name, "kind": item["kind"], "signature": signature,
                               "source": relative, "start": start, "end": end,
                               "visibility": "explicit" if explicit else "capitalized"})
        public_types = {c["name"] for c in candidates if c["kind"] != "fn"}
        for entry in candidates:
            if "." not in entry["name"] or entry["name"].split(".", 1)[0] in public_types:
                entry["anchor"] = "api-" + digest(entry["id"].encode("utf-8"))
                inventory.append(entry)
    inventory.sort(key=lambda e: (e["package"], e["name"], e["kind"]))
    if len(inventory) > 4096 or len({e["id"] for e in inventory}) != len(inventory):
        raise ValueError("duplicate ID or inventory cap exceeded; overload IDs require review")
    return inventory


def annotate(entries):
    data = json.loads(META.read_text(encoding="utf-8"), object_pairs_hook=unique_pairs)
    if data.get("format") != "wang-gui-api-families/1":
        raise ValueError("wrong metadata schema")
    index = {e["id"]: e for e in entries}
    families = data["families"]
    names = set()
    for family in families:
        if family["id"] in names:
            raise ValueError("duplicate family")
        names.add(family["id"])
        if not family["members"] or any(not family[locale].strip() for locale in LOCALES):
            raise ValueError("empty family metadata")
        for member in family["members"]:
            entry = index.get(member)
            if entry is None or "family" in entry:
                raise ValueError(f"unknown or duplicate curated API: {member}")
            entry["family"] = family["id"]
            entry["documentation"] = "curated-family"
            entry["behavior"] = {locale: family[locale] for locale in LOCALES}
    for entry in entries:
        entry.setdefault("documentation", "structural-only")
        entry["links"] = {locale: f"{locale}/index.html#{entry['anchor']}" for locale in LOCALES}
    return families


def render(entries, locale, stats):
    e = html.escape
    zh = locale == "zh-CN"
    title = "Wang GUI API 参考" if zh else "Wang GUI API reference"
    scope = ("入口源码的已检查公共声明；不包含字段、传递模块、宿主 API 或合成符号。"
             "按族整理的说明不等于每个签名已独立注释。Dev 是独立的可选包，Release 不应导入。"
             if zh else "Checked public entry declarations only; excludes fields, transitive modules, host APIs and synthesized symbols. "
             "Curated family guidance is not individual declaration documentation. Dev is a separate opt-in package; Release must not import it.")
    structural = "仅结构信息；尚无审阅语义说明。" if zh else "Structural only; behavior not yet curated."
    curated = "已审阅的 API 族说明：" if zh else "Reviewed API family guidance:"
    parts = [f'<!doctype html><html lang="{locale}"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
             f'<title>{title}</title><style>body{{font:16px system-ui;max-width:70rem;margin:2rem auto;padding:0 1rem}}'
             'section{border-bottom:1px solid #aaa;padding:1rem 0}code{overflow-wrap:anywhere}small{display:block}nav{margin:1rem 0}</style>',
             f'<h1>{title}</h1><nav><a href="../index.html">Locales / 语言</a> · <a href="../search.json">JSON</a></nav><p>{e(scope)}</p>',
             f'<p>{stats["total"]} total / {stats["curatedFamily"]} curated-family / {stats["structuralOnly"]} structural-only</p>',
             '<nav><a href="#wang-gui">wang-gui</a> · <a href="#wang-gui-dev">wang-gui-dev</a></nav>']
    previous = None
    for row in entries:
        if previous != row["package"]:
            previous = row["package"]
            parts.append(f'<h2 id="{e(previous)}">{e(previous)}</h2>')
        detail = row.get("behavior", {}).get(locale)
        parts.append(f'<section id="{row["anchor"]}"><h3>{e(row["name"])} <a href="#{row["anchor"]}">#</a></h3>'
                     f'<code>{e(row["signature"])}</code><small>{e(row["source"])} [{row["start"]}, {row["end"]}) UTF-8</small>'
                     f'<p>{e(curated + " " + detail if detail else structural)}</p></section>')
    return ("\n".join(parts) + "\n</html>\n").encode()


def generate(wang):
    entries = checked_inventory(wang)
    annotate(entries)
    curated = sum(e["documentation"] == "curated-family" for e in entries)
    stats = {"total": len(entries), "curatedFamily": curated, "structuralOnly": len(entries)-curated}
    data = {"format": "wang-gui-api-reference/1", "scope": "checked-public-entry-declarations", "coverage": stats,
            "entries": entries}
    results = {"search.json": (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2)+"\n").encode(),
               "index.html": '<!doctype html><html lang="en"><meta charset="utf-8"><title>Wang GUI API</title><h1>Wang GUI API</h1><a href="en/index.html">English</a> | <a href="zh-CN/index.html">中文</a> | <a href="search.json">JSON</a></html>\n'.encode()}
    for locale in LOCALES:
        results[f"{locale}/index.html"] = render(entries, locale, stats)
    for locale in LOCALES:
        page = results[f"{locale}/index.html"].decode()
        anchors = re.findall(r'<section id="(api-[a-f0-9]{64})">', page)
        if anchors != [row["anchor"] for row in entries]:
            raise ValueError("rendered anchor mismatch")
    return results, stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wang", required=True, type=Path, help="exact reviewed compiler executable")
    parser.add_argument("--check", action="store_true", help="compare existing four outputs, never write")
    args = parser.parse_args()
    wang = args.wang.resolve(strict=True)
    outputs, stats = generate(wang)
    # Fixed ignored output scope; no symlink traversal or arbitrary output path.
    paths = [ROOT / "build", OUT, *(OUT / loc for loc in LOCALES), *(OUT / name for name in outputs)]
    for path in paths:
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400):
            raise ValueError("refuse linked/reparse output path")
    for relative, payload in outputs.items():
        path = OUT / relative
        if args.check:
            if not path.is_file() or path.read_bytes() != payload:
                raise ValueError(f"stale output: {relative}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".api-", delete=False) as tmp:
                temporary = Path(tmp.name)
                try:
                    tmp.write(payload)
                    tmp.close()
                    temporary.replace(path)
                finally:
                    temporary.unlink(missing_ok=True)
    print(json.dumps(stats, sort_keys=True))


if __name__ == "__main__":
    main()
