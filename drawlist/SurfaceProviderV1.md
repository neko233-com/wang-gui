# Typed stock0 GPU surface provider contract (initial offscreen profile)

The following is the accepted **protocol and independent pure admission**.
Actual typed Apple v1/v2 and scoped Windows v1 now have separate receipts. No raw Ptr allowlisting or implicit CWANG=1.
Compiler-owned bundled provider uses only native GPU/OS surface services;
Wang owns layout, widgets, semantics, text, paint commands. No native
widgets/system theme, silent software renderer, browser or external installed toolkit.
Explicit Windows WARP and separate pure stock0 CPU fallback are independent choices.

## ABI intent (reserved IDs are not assigned here)

- `Sys.GuiSurfaceOpen(width:int32,height:int32,backend:int32,mode:int32)`
  returns `Result<int64,string>`: opaque generation-tagged instance handle.
- `Sys.GuiSubmitFrame(handle:int64,packet:bytes)` returns
  `Result<bool,string>`, true only after complete GPU frame has committed.
- `Sys.GuiReadback(handle:int64,maxBytes:int64)` returns
  `Result<bytes,string>`: exact top-left row-major, tightly packed RGBA8.
- `Sys.GuiSurfaceClose(handle:int64)` returns `Result<bool,string>`.

Explicit mode 0=offscreen only. Backend 1=Metal, 2=D3D12 hardware, 3=reserved OpenGL, 4=explicit D3D12 WARP;
unsupported backend/OS/mode is recoverable error (never auto switch). No
visible window/event loop, resize or physical input in this first profile.
Dimensions 1…4096 each, pixel product ≤2,097,152, exact RGBA bytes ≤8 MiB;
1920×1080 and 1280×800 fit. At most four live surfaces per process; aggregate
admission ≤8,388,608 surface pixels before GPU allocation, and bounded
transient copies/attachments within documented provider limits. Surface
handle rejects stale/closed/forged/cross-instance handle, wrong thread/owner,
never arbitrary addresses. Close retires generation once, releases owned
texture/context, no stale access. No readback before successful frame.

`PlanOffscreenSurface`, `PrepareSurfaceFrame`, `SurfaceReadbackAllowed` and
`InspectOpaqueReadback` are pure advisory helpers; caller cannot use their
shape/boolean/hash as trust, access authority or actual provider receipt.
Prepare freezes owned bytes, strict WGDL reparse and exact dimensions.
Native independently repeats packet checks and dimensions, counts, reserved
bytes, coords, clip, RGB and opacity, rectangle/triangle geometry before
any GPU submission, no unknown op. Submit processes record order, clears
opaque RGB, uses linear UNORM RGBA8 (not sRGB conversion) with straight-alpha
source-over and half-open top-left clip. Atomic frame publication: invalid or
failed submit must not expose partly drawn frame; if device no longer usable
return explicit device loss rather than pretend previous readback is current.
Readback cap checked before allocation; exactly width×height×4 bytes; alpha
255 for opaque clear + source-over. GPU texture origin/stride normalized,
no output path or arbitrary native pointer. No screenshot file creation,
OS focus or input injection. Future window/present/input, own textures,
font atlas, system-native picker permission lease separate typed operations.

## Reproducible first actual GPU gate

`tests/SurfaceContract.test.wang` produces exact 24×16, 3 records and one
semantic hit (hits are separate and never passed to host). Packet SHA256
`aab841e5c0605e7d20ffffceb8090cc3e611f5929735b97093ab67f0e9417fdd`;
hit digest `109772149ddb0b90a8315522677e933863bea4a545f4d403a3292a0ed7e20c72`.
Exact hex (176 bytes):
```
5747444c0100200018000000100000000300000030201000000000000000000001ff00000000ff00010000000100000009000000090000000000000000000000000000000000000018000000100000000180000000ff000004000000040000000c0000000c00000000000000000000000000000000000000180000001000000002ff0000ffffff000c0000000200000014000000020000000c0000000a0000000e000000020000000500000007000000
```
Read actual GPU RGBA (pixel center, sample strictly away from triangle edges,
opaque exact; blended channel tolerance ±1 for integer UNORM rounding):

| x,y | expected RGBA | reason |
| --- | --- | --- |
| 0,0 | 16,32,48,255 | clear |
| 2,2 | 255,0,0,255 | opaque rectangle |
| 6,6 | 127,128,0,255 | half-alpha overlap |
| 10,10 | 8,144,24,255 | half-alpha over clear |
| 14,3 | 255,255,255,255 | clipped white triangle interior |
| 13,3 | 16,32,48,255 | outside clip |
| 23,15 | 16,32,48,255 | asymmetric bottom-right clear |

Mandatory negative/ownership gates: wrong mode/backend/dimensions and
pixel cap, readback before first successful frame, malformed magic/reserved/
command/length and dimension mismatch, submit does not change previous
successful pixels on reject, cap too small, second independent surface
unaffected, closed/stale handle rejected, close owned surface. Use tiny
actual offscreen GPU, no physical display, external commands, huge buffers or
software stand-ins. GPU proof address only tested backend/OS; cross-platform
semantic/pixel consistency requires same actual gate on each. Compiler asset
manifest, selection, exact bundled symbols and no CWANG1 fallback are
independent acceptance requirements.

Pure admission actual verification: VM and Apple stock0 native 2/2 each
(`f53016a392856729590194a02263f88c58ca3fbe30e0b8d2163335134beb3e18`),
existing affected canonical DrawList VM5/5. Synthetic readback bytes prove
shape/bounds only. Later actual native provider/consumer receipts below.


Current pure `BackendSupportsFrame` + `ChooseBackendForFrame` maps stock0
implemented frame versions (Metal1 v1/v2; hardware2/WARP4 v1; CPU5 v1/v2/v3;
OpenGL3 reserved) independently of actual app-observed availability. Fixed
unsupported version refuses even when CPU allowed, Auto may explicitly route
compatible backend and observable reason `AutoCpuFrameCompatibility` etc;
never reinterpret v2/v3 as v1 or fake GPU. Explicit reduced material is a
separate app policy, not fallback. Windows current scoped v1 uses independent
[surface/v1](../surface/v1/README.md) canonical four checked calls, actual
HW/WARP combined probe crosslink (not physical execution), Apple parent
composes child for actual v2. Current class/helper export closure pending on
scoped Windows native provider. CPU renderer independent.
