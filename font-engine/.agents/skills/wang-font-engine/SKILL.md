---
name: wang-font-engine
description: Consume the exact optional stock0 typed custom font face, shaping/raster, immutable caches and explicit fallback in Wang GUI.
---

Read `font-engine/README.md`, `font-engine/AGENTS.md` and `font/PLAN.md`. Use `OpenCachedFont(path,pin,faceIndex,maskEntryCap,maskByteCap)` and `Shape/Raster/CloseCache` for actual Apple arm64 font-only stock0. Shape glyph IDs and clusters plus signed Q6 offsets, raster exact physical quarter ppem and quarter origin phases. Explicit fallback `ShapeWithFallback` one certified whole run only; no OS lookup, no hidden font/style or bitmap stretch. Independent candidate and renderer's own immutable frame/atlas lifetime, then close exact retired face. Mixed Metal/secure and other targets currently fail closed. Pure pinned Noto is independent `font/`, not an implicit fallback.

## CJK label and fixed-mask cache development

Require adjacent wang-toolchain.toml exact official v1.0.11 and verify artifact/checksum; fail closed on legacy. No compiler-native field claim. Keep LabelSegments strict one-line Han/Latin/common punctuation, paired UTF8/UTF16 admitted caret stops separate from general IME; LabelLayout typed existing hints/fallback/Q6, zero-alpha advance and bounded dedup. LabelAtlas exact padded physical masks and ordered face batches. Fixed cache uses one immutable owner face/default styles with scalar packed key and bounded open-address table; FIFO slot retirement, no claim general O(1) or no allocation. Test pure boundaries plus actual licensed dense CJK four DPI mask/metrics/direct CPU vs atlas and old snapshot lifecycle, then measured batch timings on latest official free hosted runner. GPU/visible/physical IME and cross-target providers separate.
