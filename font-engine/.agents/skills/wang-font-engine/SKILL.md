---
name: wang-font-engine
description: Consume the exact optional stock0 typed custom font face, shaping/raster, immutable caches and explicit fallback in Wang GUI.
---

Read `font-engine/README.md`, `font-engine/AGENTS.md` and `font/PLAN.md`. Use `OpenCachedFont(path,pin,faceIndex,maskEntryCap,maskByteCap)` and `Shape/Raster/CloseCache` for actual Apple arm64 font-only stock0. Shape glyph IDs and clusters plus signed Q6 offsets, raster exact physical quarter ppem and quarter origin phases. Explicit fallback `ShapeWithFallback` one certified whole run only; no OS lookup, no hidden font/style or bitmap stretch. Independent candidate and renderer's own immutable frame/atlas lifetime, then close exact retired face. Mixed Metal/secure and other targets currently fail closed. Pure pinned Noto is independent `font/`, not an implicit fallback.
