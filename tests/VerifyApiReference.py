#!/usr/bin/env python3
"""Check deterministic public-entry API artifacts without running any Wang code."""
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_api_reference as api


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sections = []
        self.links = []
        self.code = []
        self.in_code = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section":
            self.sections.append(attrs["id"])
        if tag == "a":
            self.links.append(attrs["href"])
        if tag == "code":
            self.code.append("")
            self.in_code = True

    def handle_endtag(self, tag):
        if tag == "code":
            self.in_code = False

    def handle_data(self, data):
        if self.in_code:
            self.code[-1] += data


def main():
    compiler = Path(sys.argv[1]).resolve(strict=True)
    first, coverage = api.generate(compiler)
    second, second_coverage = api.generate(compiler)
    assert first == second and coverage == second_coverage
    data = json.loads(first["search.json"])
    entries = data["entries"]
    assert len(entries) == coverage["total"]
    assert coverage["curatedFamily"] + coverage["structuralOnly"] == len(entries)
    assert coverage["structuralOnly"] > 0  # no fake semantic completion
    by_id = {e["id"]: e for e in entries}
    assert len(by_id) == len(entries)
    for key in ("wang-gui::command_search", "wang-gui::grid_layout", "wang-gui::selection_all",
                "wang-gui::asset_browser_plan_rename", "wang-gui::asset_drag_consume",
                "wang-gui::numeric_property_consume", "wang-gui::offscreen",
                "wang-gui-dev::Session.ReplyCapture"):
        assert by_id[key]["documentation"] == "curated-family"
    assert "wang-gui::Session.ReplyCapture" not in by_id
    for row in entries:
        assert hashlib.sha256(row["id"].encode()).hexdigest() == row["anchor"][4:]
        raw = (ROOT / row["source"]).read_bytes()[row["start"]:row["end"]].decode()
        signature = row["signature"].removeprefix("pub ")
        assert raw.startswith(signature)
        assert row["source"] in ("src/Gui.wang", "dev/src/Dev.wang")
        if row["documentation"] == "curated-family":
            assert all(row["behavior"][locale] for locale in api.LOCALES)
        else:
            assert "behavior" not in row
    for locale in api.LOCALES:
        filename = f"{locale}/index.html"
        parser = Anchors()
        parser.feed(first[filename].decode())
        assert parser.sections == [row["anchor"] for row in entries]
        assert parser.code == [row["signature"] for row in entries]
        for row in entries:
            assert row["links"][locale] == f"{filename}#{row['anchor']}"
            assert "#" + row["anchor"] in parser.links
    # Generated output must match exact source inventory without leaking build roots.
    assert str(ROOT).encode() not in first["search.json"]
    for filename, contents in first.items():
        assert (api.OUT / filename).read_bytes() == contents
    print(f"api-reference-ok {len(entries)} entries; {coverage['curatedFamily']} curated-family; {coverage['structuralOnly']} structural-only")


if __name__ == "__main__":
    main()
