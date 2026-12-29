# Wang GUI deterministic draw list (host-independent)

Pure standalone package, no OS windows, native widget, font or graphics
imports. Root GUI convenience PaintControl/paint functions reference this
exact source; no second implementation.

For a separate pure consumer, declare an exact reviewed Git module:
    paint = { git_package = { origin = "https://github.com/neko233-com/wang-gui", branch = "main", subdir = "drawlist" } }
Review and retain the installed commit lock; use import paint and
paint.Create(width,height,clearRGB,commandBudget,hitBudget). The pure path
is valid for stock0 independent of the pending official native GUI provider.

## WGDL/v1 bounded paint wire

All fields little endian. Pixel coordinates are logical client coordinates,
straight RGB and integer opacity 1–255, authored submission order.
No font shaping, texture, arbitrary shader, raw handles, OS widget appearance,
input or file paths in this version. Complete validation precedes any future
provider drawing. Header 32 bytes:

| Offset | Field |
|---:|---|
| 0 | ASCII WGDL |
| 4 | u16 version 1 |
| 6 | u16 header size 32 |
| 8,12 | u32 width,height 1..4096 inclusive |
| 16 | u32 record count 0..4096 |
| 20 | u32 clear RGB ≤0xFFFFFF |
| 24,28 | zero u32 reserved |

Exact total = 32 + 48×count, ≤196,640 bytes. Each record:

| Offset | Field |
|---:|---|
| 0 | u8 kind: 1 rectangle or 2 triangle |
| 1 | u8 opacity 1..255 |
| 2 | zero u16 reserved |
| 4 | u32 RGB ≤0xFFFFFF |
| 8..28 | six signed i32 coordinates AX,AY,BX,BY,CX,CY each ±1,000,000 |
| 32..44 | u32 clip x,y,width,height, nonempty and within surface |

Rectangles are already clipped half-open [AX,BX) × [AY,BY), CX=CY=0,
nonempty, within clip. Triangle must have nonzero signed area; bounding
box intersects the clip. Native clipping is independently enforced by
the future renderer. Unknown commands, invalid lengths, fields, bounds
and nonzero reserved fields refuse the whole packet via InspectPacket.
Native provider repeats validation independently, not trusting a Wang
producer/hash. No resource submission occurs here.

PushClip/PopClip intersect up to 16 nested clips. Rectangle, Triangle,
RoundedRect, Switch, Checkbox and Radio record pure integer geometry
with bounded transactional admission. Rounded corners use discrete
nonoverlapping pixel-center spans, including alpha. Switch/checkbox/radio
are geometry only, no native controls or text glyphs. App owns state,
palette, actions and focus; enabled controls register clipped semantic hits,
disabled ones do not. Visible repeated IDs have zero-based occurrence
ordinal; TopHit returns latest hit in half-open bounds. IDs are bounded
one-line UTF-8, 1..128 bytes. Hits are separate from renderer wire and have
their own deterministic digest. CommandAt/HitAt return owned copies; Packet
requires balanced clips and revalidates records/hits, returns independent
byte snapshot and SHA-256. Any later byte mutation changes the digest.
Whole packet validation, not a digest alone, is the admission rule.

## Evidence

Source/ownership and VM geometry/negative cases, plus actual detached Apple
arm64 stock0 fixture. This verifies paint/semantic packet equivalence,
not actual GPU pixels, physical input, window system, system fonts or old
raw FFI hosts in stock0. Those need the separately bundled checked typed
GUI provider.

Actual independent installed consumer at public commit
be081ad1ece7bcd2bac7c2ed12a6fa6355420965 used
wang get PROJECT --install paint --commit <exact SHA>, ordinary v3
subdir drawlist package, strict 4 modules/120 functions/15 structs.
Explicit CWANG=0 compiler f53016a392856729590194a02263f88c58ca3fbe30e0b8d2163335134beb3e18,
actual Apple arm64 Mach-O SHA
436c7513c52b42a4f1369fbb48cd2765606b7a95d5c5d083e51e8f56aad91d8e,
VM/native both emitted paint
d7d88bb83d1947c31f39fe915bcddfaf1f2d04ad5ff1d89bb743d1d77525c343
and hit 08f2c00a82170c238cb148165b184492c88616755b316f16178443e789c903eb
(182 commands, 3 hits). The sample wrapper is tests/DrawListStockProbe.wang;
for the installed consumer replace its relative import with import paint
and use paint.Create/InspectPacket.

Small AlphaMask(x,y,w,h,alpha,rgb,opacity) utility accepts owned/resident
coverage mask 1..128 each dimension, exact width*height bytes. It converts
coverage×opacity to rounded 8-bit alpha, coalesces equal adjacent horizontal
coverage runs, emits only nonzero clipped half-open rectangle quads using
the existing straight alpha WGDL protocol. Preflight total command budget
before any mutation; no overlapping spans/double-blend, no full-frame
CPU raster fallback, no per-glyph texture or atlas claim. Intended for
small masks/debug and first own glyph integration; efficient GPU texture
atlas remains a typed provider extension.

Actual licensed pinned own Noto A/中 VM and Apple stock0 native fixture
font/examples/OwnGlyphPaint.wang recorded exact matching paint
676a03db76d307bbdb9d74e4261b15e6816eacb4e49710eac9dc4d74da172ed5
(130 commands, no hits), compiler f53016a392856729590194a02263f88c58ca3fbe30e0b8d2163335134beb3e18,
Mach-O SHA aacf474813c1509a17fc1b585c5ea4c0f7d88485866002e9d3b5b2929bd9aff2.
Coverage/paint command byte evidence, not actual GPU pixels.

Initial [typed stock0 offscreen provider contract](SurfaceProviderV1.md):
explicit backend/mode, ≤2,097,152 pixels/8MiB RGBA, independent pure owned
frame admission and exact readback shape. No GPU provider yet; these checks
are not a native handle or a render receipt. Includes exact tiny packet and
expected actual GPU pixel/ownership/negative acceptance fixture.

Explicit [WGDL/v2 texture protocol](TextureProviderV2.md): immutable bounded
straight RGBA8 upload shape, opaque resource handles, mixed ordered v1 layers
and textured triangle/rect Q8 XY/Q16 UV, exact 96B records, nearest or
premultiplied-linear reconstruction, tint/opacity and independent semantic
hits. Pure canonical parser/admission3/3 VM/native stock0 and existing v1
VM5/5 unchanged; native v2 provider pending and v1 rejects v2.

Explicit [portable CPU backend](CpuBackend.md): actual stock0 v1 offscreen
RGBA, same canonical packet and geometry, no GPU dependencies; v2/v3 CPU
resource/material and visible window separate.

[Exact physical glyph atlas generation/batch](GlyphAtlas.md): actual native
100/125/150/200% own font CPU/direct alpha/Metal exact, explicit immutable
DPI switch; custom arbitrary font provider separate.
