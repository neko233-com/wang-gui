## 1. Toolkit

- [x] 1.1 Implement pure Wang host bindings, textures, capture, event routing, controls.
- [x] 1.2 Verify filtering, visible ranges and standalone hardware rendering.


- [x] 1.3 Exercise the Wang-only source and OS binding policy in interpreter and native tests, including negative examples.
- [x] 1.4 Replace escaping GUI references with checked indices or owner operations. Exercise dock, retained, tracks, viewport, text_flow and package in VM and native.
- [x] 1.5 Resolve read-only borrow writes in the standalone library. Wang 1.0.10 passed `wang check src/gui.wang --ownership` for v0.7.0.

- [x] 1.6 Add bounded compact raster labels, exact clipped button hits and asset-free vector editor icons; verify Mac VM/native and actual Metal/CGL readback. Windows/Linux and full release acceptance remain separate.

- [x] 1.7 Implement bounded integer timeline view, pointer mapping, pan/zoom, nice ticks, endpoint snap and exact GPU ruler; Mac VM/native and Metal/CGL readback checked. Full editor/platform acceptance remains open.

- [x] 1.8 Implement bounded captured separator geometry/lifecycle, strict native focus gate, exact registered hits and Mac GPU readback; synthetic lifecycle verified and non-interactive native focus refusal observed.
- [ ] 1.9 Interactive native focus-transfer/physical pointer capture proof and focused splitter drag on supported hosts.

- [x] 1.10 Implement stable-ID parent-first tree projection, preserved expansion/selection, filtered ancestor paths, keyboard navigation math and bounded virtual row painting; pure ownership check, Mac VM/native, actual Metal/CGL (1001 projected / 4 rendered / 5 hits) passed.

- [x] 1.11 Route pure timeline/splitter mutations through owners; strict standalone checks zero, affected VM/native 9/9 each. See 1.5 for the final library check.

- [x] 1.12 Route viewport/tracks/virtual-list mutations through owners; 86 diagnostics removed, standalone modules clean, affected VM/native 19/19 per lane and real native tree viewport proof retained; the full GUI had 484 diagnostics at this stage.

- [x] 1.13 Route text-flow/retained cache writes through owners; 56 diagnostics removed, standalone modules clean, affected VM/native 15/15 per lane and strict named consumer; the full GUI had 428 diagnostics at this stage.

- [x] 1.14 Route event router mutations through owners; 83 diagnostics removed, standalone module clean, VM/native 7/7 per lane and strict named package consumer; the full GUI had 345 diagnostics at this stage.

- [x] 1.15 Implement original bounded sampled GPU material with rounded mask, blur/lens/rim and one immutable scene snapshot on Metal/CGL; exact native pixel/frame count proof and legacy backdrop tests pass. Unsupported DX12 requires explicit fallback; Windows/Linux material execution and native iOS behavior are not claimed.

- [x] 1.16 Implement cached transparent GPU glyph mask on Metal/CGL and local alpha scrim; actual varied-background pixel proof, one raster across colors and one material snapshot, opaque-label fallback for unsupported backend.
