# Native-density CPU window presentation (official provider design)

The CPU renderer is Wang-owned, no GPU API needed. An OS window/compositor
service is still required to display a desktop window; that does not mean
the app imports Metal/D3D or delegates font/widget style to OS. Exact
backing pixel dimensions and per-tile RGBA, no scaling old frame or glyph.
This is actual isolated feasibility, not yet a bundled Wang typed window.

## Actual Wang tiles → own native AppKit/CoreGraphics view

`surface/examples/CpuWindowTiles.wang` real stock0 pure CPU tiled v1,
initial160×96 two tiles, one dirty right tile, resize176×100 two tiles.
Exact new-only bounded `fs.write_byte_buf_new_atomic_result` fixture names
in caller-owned empty scratch. No whole-window Wang RGBA carrier or user
project. Compiler SHA `454d33da279383ff1a10bf77bdf90ec0e17f8f60696655c9139491e3f5e98a4e`.
Strict5 modules/332 funcs/49 structs ownership0; native SHA
`bcb9711f64aad8f579c2a6ce92aa268112a65492a9387b0385c1bc68a4f7d78b`,
only libSystem (no GPU/graphics dependency). Actual raw RGBA SHA256:

| Tile | Bytes | SHA256 |
|---|---:|---|
|Initial0|49152|c5183046a72cb9c1b0a2dde7fb34dcdc1c7b3d1d8357fdad0d701e880e8eb4e1|
|Initial1|12288|9aee8fe4ac56ee6a03efb25b0789b01139cc1721ee47576e82b60bd60a645a22|
|Dirty1|12288|8735aa8965a8750da5d1aea1b5e69ea4283dbfc1957cb93c8bfb61cb61007eed|
|Resize0|51200|b6aa346b6a5f1d0e97f234949272bf47da3fc7b9b7cb12f9dd747879dab1347e|
|Resize1|19200|0f38f46d5b1da3d899c43269fb024d77007d5d56a7c83fcc75b4b8a388f17a63|

Isolated maintainer native prototype source
`90108a8cbd60969e74be4d400f5dbef3b2c0eb44587706cb9e5078ec73e3bb7d`,
binary `66afc553d91e019e68c79de2bef412ba7b0593741548652682e7f4e9a92f62f3`.
Own tiny accessory AppKit window ordered behind, never key, ignores mouse,
no activation or global input/desktop capture. Actual own custom NSView
CPU CoreGraphics `CGImage` device RGB RGBA8, no antialias/scale interpolation,
exact native backing pixels, own view `cacheDisplayInRect` bitmap readback
(not screenshot of desktop or another window). Direct imports only AppKit,
Foundation, CoreGraphics, CoreFoundation, libobjc, libSystem; **no app
Metal/D3D GPU API**. OS compositor implementation/hardware and physical
screen presentation not claimed. Actual direct own drawRect called10 times.

- Initial actual 160×96 all15,360 own-view RGBA pixels equal independent
  Wang tile data, max channel delta0. Duplicate/malformed length/incomplete
  commit refused before accepted backing updated.
- One changed right tile staged, actual old view readback unchanged until
  explicit whole candidate commit. New view all pixels exact, max0.
- Actual OS own-window resize176×100 increments epoch; old-sized image
  excluded, actual clear all pixels exact, no stretch. Stale old epoch and
  partial initial resize manifest reject. New full backing commit all17,600
  pixels exact max0. Nonkey and closed, buffers released.

Native OS-presentation backing necessarily full but bounded (actual
70,400B max extent each; active/pending and short immutable accepted copy
may coexist). Wang renderer emits only bounded tiles (actual largest
51,200B), no full RGBA Wang allocation. Future provider can own two native
backings/swap without extra copy, account separate aggregate/transient cap.
Source retained as maintainer prototype for compiler integration, no foreign
bridge published in this pure GUI repository; fixture source reproducible.
No sustained application FPS or integrated typed Windows/Linux CPU
presentation yet. Subsequent actual isolated Windows own-view evidence below.

## Future bounded official typed presentation ABI

Use provider-owned HWND/NSWindow/OS surface generation + exact actual
`resizeEpoch` (new backing requires complete new frame). `BeginCpuFrame`
requires expected active revision, fresh monotonic candidate revision,
canonical declared dirty-tile manifest across 128/256 tile grid (≤256),
actual backing dimensions ≤4096 each/8,388,608 px, explicit process cap;
no pending overlap. First frame/resize requires every tile; unchanged content
can preserve current native backing. `WriteCpuTile` exact expected index,
rectangle and owned RGBA, all opaque alpha255, validate full bounds/length
before copy/convert, no duplicate/stale/foreign. Writes only candidate.
`CommitCpuFrame` after all expected tiles and exact revision/epoch; native
atomically activates staged backing and schedules own paint. `Cancel` leaves
accepted prior backing, old-size backing never stretched to new view. Actual
present state distinct from CPU commit/paint completion. No arbitrary file
path/pointer from Wang, no OS input injection. Readback optional explicitly
owned view/tile, never global screen capture.

### Windows GPU-less native DIB/BitBlt

Own HWND UI thread, per-monitor-v2 DPI awareness for app only (no system
setting), `GetClientRect` actual backing, `WM_DPICHANGED` suggested own
window rect and `WM_SIZE` generation. Native top-down 32-bit `BI_RGB`
DIBSection (negative height), exact RGBA→BGRA per admitted opaque tile;
separate active/pending native bitmap and complete commit. `WM_PAINT`
`BeginPaint`/`EndPaint`, own compatible memory DC, `SelectObject` DIB and
`BitBlt` 1:1 exact coordinates, **never StretchBlt or system font/widget**;
restore previous object, DeleteObject/DeleteDC on owned cleanup. `WM_PRINTCLIENT`
into separately owned test DIB/DC with same 1:1 paint to read actual own
client pixels (not screenshot/screen DC/other-window capture); all RGB
exact, native alpha format explicitly BGRX if GDI ignores alpha, canonical
input alpha255. No D3D/DXGI GPU dependency required on this CPU path.
Prototype test small owned nonactivating HWND (`WS_EX_NOACTIVATE`,
`WS_EX_TOOLWINDOW`, SW_SHOWNOACTIVATE/HWND_BOTTOM) no focus/global hooks;
actual DIB paint, dirty/stale/resize transaction with same Wang tile fixture.
Physical Windows actual isolated own-view prototype now separately verified below.

### Apple / Linux

Apple own AppKit/CoreGraphics custom view as actual above, no Metal import
needed for CPU-only app. Linux use explicit available OS window service
(X11 own `XPutImage`, Wayland own `wl_shm`) with exact backing and native
commit/paint status; no GTK/Qt/browser fallback. If unavailable explicit
Unsupported; headless pure CPU renderer remains independent.


## Actual physical Windows own CPU view feasibility

NEKO233 physical Windows x64, current window DPI144 (150%). Tiny own
`WS_EX_NOACTIVATE|WS_EX_TOOLWINDOW` HWND ordered at bottom with explicit
SWP_NOACTIVATE; `IsWindowVisible=True`, never foreground. Own WM_PAINT plus
WM_PRINTCLIENT **own memory DIB DC** only, 1:1 native BitBlt, top-down BGRA32
(no screen DC/global/other-window capture). Actual GDI CreateDIBSection/
SelectObject/BitBlt/DestroyWindow, no app D3D/Metal GPU API. Independent
in-memory maintainer PowerShell/PInvoke source SHA
`5464fb5993f314a7e0a59bcbf8f8da495956476bb0034a1b8c683a794f91a058`;
synthetic local RGBA tiles (not actual Wang Windows PE), no persisted
test source/artifact or installed SDK. Exact own HWND/DIB/DC cleanup,
thread-local DPI context restored, no machine setting change or user input.

- Initial160×96 physical pixels, all15360 RGB exact max0, all alpha255
  preserved through DIB/BitBlt. Duplicate, wrong tile length and incomplete
  candidate commit rejected.
- One dirty tile staged; actual readback old unchanged before new commit,
  new all RGB exact max0, all15360 alpha255 preserved. Stale epoch refused.
- Actual WM_SIZE176×100 physical pixels; old-size backing excluded and
  clear all RGB exact max0, GDI clear alpha0 (not app RGBA output); partial
  new resize manifest refused. Full new frame all17600 RGB exact max0,
  all17600 alpha255 preserved through 1:1 BitBlt. Own paint calls10,
  visible but nonforeground, destroyed. This is own native view/readback,
  not a physical screen presentation or OS compositor hardware claim.

Both actual Mac and Windows isolated OS CPU native paths feasible, portable
Wang CPU renderer proven separately. Shared official typed owner/window/
revision/CPU tile ABI, Windows actual Wang provider/PE integration and
Linux physical path remain open. User never must install .NET/C/SDK for the
final application; maintainer-only diagnostic not shipped runtime.

[WGCP/1 shared CPU presentation manifest and cursor](../presentation/README.md)
now provides exact stock0 pure app/native contract and reproducible 96-byte
wire (VM/native4/4); actual bundled OS native ABI implementation is next.

## Actual shared WGCP validation and Wang-generated view frames

The same portable native validator candidate consumes WGCP/1 as emitted by
`surface/examples/CpuWindowTiles.wang` under stock0. This isolated maintainer
proof is not yet a compiler-bundled window provider. The pure fixture
writes three 96-byte packets and five opaque RGBA tiles new-only. Native
Wang executable SHA256
`25c8bdaebd1a74b29fd3abe98b622205a5da053cdfe35c0d2b79a9d709c981b7`,
strict6 modules/355 functions/54 structs, ownership0, libSystem only.

| Manifest | Epoch / revision | Dirty tiles | Raw SHA256 |
|---|---|---|---|
| Initial.wgcp | 1 / 1 | 0,1 | `9bfc5c18123dbbc77f33657e9bf1165bc82b35b33e6e3370d866a5517098b9cb` |
| Dirty.wgcp | 1 / 2 | 1 | `6ee1ad225fbe8def426d3b93657db0b21459ae03066c0b78733fb80e43f471bf` |
| Resize.wgcp | 2 / 3 | 0,1 | `f7a2869867e8094f8e2637c05a6757565a71ca0c81fae888e753757ef2d15b56` |

Owner77, exact initial160×96 and resize176×100. Five tile payload digests
remain identical to the earlier pure Wang proof. The portable isolated C
contract implementation (SHA256
`238617ed95b96643a7769b727df085b11982bbc49a8c7948e4b39e2e51bb43c2`)
validated the actual Wang packet under ASan/UBSan. Foreign/stale,
duplicate, nonopaque, wrong length, incomplete/full/zero-dirty, cancel and
resize checks passed. Failed allocation does not issue the revision,
failed native copy does not mark written, and failed native publication
does not change the active revision. The host still owns/checks the
thread and keeps the prior active backing until successful commit.

One isolated AppKit/CoreGraphics own CPU view then used that same
portable validator and all three exact Wang manifests with their tiles.
Native adapter SHA256
`c1f2f3d2c63b15edae5233189f50a59d32c84ecc7665563280a628b3f9c946a1`,
executable
`138db32ddd45025a8eed5ee2fde9ebfc4f754147961576ac9d396dab5c7befd4`.
Initial15360 and resized17600 RGBA pixels exact (maximum channel delta0);
one dirty tile leaves old accepted view unchanged until commit, then
matches all pixels. Actual resize clears old-size backing without
stretch. Ten own draws; accessory nonkey window closed, no app GPU API
imports, focus change or desktop capture. Readback is the own view
memory bitmap, not a physical presentation or compositor claim. Windows
legacy isolated DIB feasibility above remains separate; Windows use of
shared validator and actual typed stock0 native provider are pending.

## Actual immutable native page backing (no whole dirty-frame copy)

A separate portable native backing candidate uses immutable refcounted
per-tile RGBA pages, sharing every unchanged page between accepted and
pending arrays. Begin preflights all requested dirty bytes against one
process-wide ≤64MiB unique page budget (two maximum backing equivalents).
Each successful tile write copies only that page; commit swaps the complete
ordered page array, then releases the old array. Cancel frees candidate
references only. New-size epoch requires a full new page set; old-size
pages never stretch. Deferred OS image-provider page releases use atomic
refcounts and live counters, with all allocation/staging owner-thread only.

Actual ASan/UBSan and optimized native C bounded synthetic 2560×1440:
60 active pages, 14,745,600B accepted; one 256×256 dirty tile262,144B,
peak15,007,744B unique page bytes, 59 unchanged identical page pointers.
Optimized one-shot WGCP alpha validation/copy+commit70µs (sanitized73µs);
not frame render, draw, compositor or application FPS. Cancel restores
prior array, second process-budget admission fails without issuing a
revision, all native pages released. Exact native candidate source SHA256
`c75697fe8c7a57dedc8fb51f00fb6651e3489571933901aa0f6d4ff1081bb2f7`,
header `8670422021a796ae55352eed757d2e2cb59cd18e45c302b8c1ece389019e971d`,
test `b9302ebe2f10dd330cea2c9d541ce97ef5ee10696c005b15bea6ff150750d96a`.

The same native pages then drove the actual tiny own AppKit view, using
the three exact Wang manifest/tile sets above. Draw each intersecting
tile at actual backing scale with CoreGraphics interpolation disabled;
no full-image native dirty copy. Initial15360 and resized17600 RGBA max0,
dirty old unchanged then exact, resize old clear/no stretch; all nonkey
own view draw callbacks10. OS image providers may defer release (observed),
so dropping own window content, draining scoped autorelease pools and
bounded ≤250ms runloop wait reclaimed all page bytes and counts to zero.
Exact native adapter SHA256
`4dc3b36d7ae4bfead4eebc763e9c153ed06a62175f93361edde5c010044f7156`,
executable `2f7291820500d95f5f36d4d8d6f1094fe1e5c74581e7bf3b7853ae328fd8f7de`.
No app GPU API, desktop capture, OS-compositor hardware claim or physical
screen-present proof. Shared native source remains a compiler maintainer
candidate pending bundled provider integration.
