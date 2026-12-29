#!/usr/bin/env python3
"""Actual external native two-process bounded read-only semantic batch proof."""
import json
import sys
from pathlib import Path
import tempfile
from VerifyProtocol import launch, request, wire


def stamp(frame):
    return dict(frame=frame["frame"], fingerprint=frame["fingerprint"])


def main(binary):
    with tempfile.TemporaryDirectory(prefix="wang-batch-native-") as tmp:
        root = Path(tmp)
        children = []
        try:
            a, pa, ta = launch(binary, root, "A"); children.append(a)
            b, pb, tb = launch(binary, root, "B"); children.append(b)
            first = request(pa, "A", ta, "inspect"); other = request(pb, "B", tb, "inspect")
            def batch(selectors, frame=first):
                return request(pa, "A", ta, "query-batch", selectors=selectors, **stamp(frame))
            selectors = [
                {"op": "query", "id": "group", "limit": 1},
                {"op": "children", "id": "group", "limit": 1},
                {"op": "children", "id": "group", "ordinal": 0, "role": "treeitem", "offset": 1, "limit": 2},
                {"op": "children", "id": "absent"},
                {"op": "query", "id": "missing"},
            ]
            r = batch(selectors); assert r["ok"] and stamp(r) == stamp(first)
            assert "context" not in r and "context-not-in-batch" not in json.dumps(r)
            p, amb, child, absent, empty = r["results"]
            assert p["total"] == 2 and p["nextOffset"] == 1 and p["truncated"] and not p["budgetLimited"] and p["controls"][0]["ordinal"] == 0
            assert amb["code"] == "ambiguous-parent" and not amb["ok"] and amb["candidateTotal"] == 2 and len(amb["candidates"]) == 1 and amb["truncated"]
            assert child["total"] == 80 and [x["id"] for x in child["controls"]] == ["item:2", "item:4"] and child["nextOffset"] == 3
            assert absent["code"] == "unknown-parent" and empty["total"] == 0 and not empty["truncated"]
            assert r["returnedControls"] == 4
            # Each selector is independently validated; no malformed partial result.
            invalid = [[], [{"op":"query"}], [{"op":"action", "id":"bump"}], [{"op":"query","id":"group","ordinal":0}], [{"op":"query","role":"bogus"}], [{"op":"query","id":"group","limit":33}], [{"op":"query","id":"group","offset":True}], [{"op":"query","id":"group","limit":1.0}], [{"op":"query","id":"group","frame":1}], [{"op":"query","id":"group"}]*17]
            for bad in invalid:
                denied = batch(bad); assert not denied["ok"] and denied["code"] == "invalid-request", denied
            duplicate = ('{"instance":"A","token":"'+ta+'","op":"query-batch","frame":'+str(first['frame'])+',"fingerprint":"'+first['fingerprint']+'","selectors":[{"op":"query","id":"group","\\u0069d":"bump"}]}\n').encode()
            assert wire(pa,duplicate)["code"] == "invalid-request"
            assert request(pa,"A",ta,"query-batch",selectors=selectors)["code"] == "invalid-request"
            assert request(pa,"A",ta,"query",selectors=selectors,role="tab")["code"] == "invalid-request"
            assert request(pb,"B",ta,"query-batch",selectors=selectors,**stamp(other))["code"] == "unauthorized"
            # 16 short selectors hit the aggregate 128-row cap.
            many = batch([{"op":"query","role":"treeitem","limit":32}]*16)
            assert many["ok"] and len(many["results"]) == 16 and many["returnedControls"] == 128
            assert many["results"][4]["budgetLimited"] and many["results"][4]["nextOffset"] == 0 and many["results"][4]["total"] == 160
            # Long labels hit the serialized byte cap before row limit.
            large = batch([{"op":"query","role":"listitem","limit":32}]*16)
            assert large["ok"] and 0 < large["returnedControls"] < 128 and any(x.get("budgetLimited") for x in large["results"])
            assert len(json.dumps(large,separators=(",",":"),ensure_ascii=False).encode())+1 <= large["byteLimit"] == 65536
            assert request(pa,"A",ta,"inspect") == first and request(pb,"B",tb,"inspect") == other
            assert request(pa,"A",ta,"action",id="bump",**stamp(first))["ok"]
            assert batch(selectors)["code"] == "stale-frame"
            changed = request(pa,"A",ta,"inspect"); assert batch(selectors,changed)["ok"]
            for port,name,token,proc in [(pa,"A",ta,a),(pb,"B",tb,b)]:
                frame = request(port,name,token,"inspect")
                assert request(port,name,token,"close",**stamp(frame))["ok"] and proc.wait(timeout=5)==0
            print(f"batch-native-ok instances=2 selectors=16 row-cap={many['returnedControls']} byte-cap={large['returnedControls']} exact-frame=pass malformed/ambiguity/stale/auth=pass isolation=pass close=pass")
        finally:
            for proc in children:
                if proc.poll() is None:
                    proc.terminate()
                    try: proc.wait(timeout=2)
                    except Exception: proc.kill(); proc.wait()


if __name__ == "__main__": main(str(Path(sys.argv[1]).resolve(strict=True)))
