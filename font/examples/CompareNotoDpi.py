#!/usr/bin/env python3
"""Maintainer-only independent FreeType/Pillow visual oracle. Never needed by app.
Reads exact Wang NotoDpiSpecimen stdout and creates new, native-density crops.
Uses the same Wang positions/quarter phases for the reference, not Pillow layout.
"""
import argparse
from pathlib import Path
from hashlib import sha256
from PIL import Image, ImageChops, ImageFont


def put(canvas, coverage, size, x, y):
    w, h = size
    if not w or not h:
        return
    assert x >= 0 and y >= 0 and x + w <= canvas.width and y + h <= canvas.height
    a = Image.frombytes("L", (w, h), coverage)
    before = canvas.crop((x, y, x + w, y + h))
    canvas.paste(ImageChops.screen(before, a), (x, y))


def save(crop, dst):
    assert not dst.exists()
    crop.save(dst, format="PNG")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("receipt", type=Path)
    parser.add_argument("font", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    assert sha256(args.font.read_bytes()).hexdigest() == "d45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16"
    args.output.mkdir(exist_ok=False)
    frames = []
    for line in args.receipt.read_text().splitlines():
        parts = line.split()
        if parts[0] == "FRAME":
            frames.append((tuple(map(int, parts[1:])), []))
        elif parts[0] == "MASK":
            frames[-1][1].append((tuple(map(int, parts[1:8])), bytes.fromhex(parts[8]) if len(parts) == 9 else b""))
    assert len(frames) == 12
    print("FreeType", ImageFont.core.freetype2_version)
    for (dpi, logical, ppem_q, width, phase), masks in frames:
        own = Image.new("L", (width + 16, 2 * ((ppem_q + 3) // 4) + 16))
        ref = own.copy()
        baseline = ((ppem_q + 3) // 4) + 8
        face = ImageFont.truetype(str(args.font), ppem_q / 4)
        for (cp, origin, x_phase, ox, oy, w, h), data in masks:
            assert len(data) == w * h
            put(own, data, (w, h), origin + ox + 8, baseline + oy)
            bitmap, offset = face.getmask2(chr(cp), mode="L", anchor="ls", start=(x_phase / 4, 0))
            put(ref, bytes(bitmap), bitmap.size, origin + offset[0] + 8, baseline + offset[1])
        prefix = f"{dpi}-{logical}"
        for name, coverage in [("wang", own), ("freetype", ref)]:
            save(coverage, args.output / f"{prefix}-{name}-coverage.png")
            for theme, foreground, background, opacity in [("light", (21,23,30), (247,248,250),255),("dark",(230,235,246),(19,22,28),255),("translucent",(230,235,246),(69,83,107),128)]:
                a = coverage.point(lambda value: (value * opacity + 127) // 255)
                composite = Image.composite(Image.new("RGB", coverage.size, foreground), Image.new("RGB", coverage.size, background), a)
                save(composite, args.output / f"{prefix}-{name}-{theme}.png")
        a,b=own.tobytes(),ref.tobytes()
        support = sum(x!=0 or y!=0 for x,y in zip(a,b))
        print(prefix, ppem_q, own.size, sha256(a).hexdigest(), "support_MAE",round(sum(abs(x-y) for x,y in zip(a,b))/support,3), "own/ref_full",a.count(255),b.count(255))

if __name__ == "__main__":
    main()
