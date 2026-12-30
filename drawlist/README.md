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

### Actual hinted custom-font CPU atlas generation switching

`examples/CustomFontCpuAtlasSwitch.wang` uses the optional stock0
`font-engine` child (public source `478ba13eb0ed2d29d4f0af2b5ee766362b752c53`),
actual pinned OFL local NotoSansSC-Regular.ttf and NotoSerifSC-Regular.ttf,
explicit Latin/Han script runs, HarfBuzz shaped Q6 advances and
FreeType NativeNormal grayscale quarter-phase masks. Actual native
compiler SHA256 `66f643d9e8a0f6449a9965459c538d1dc9e08b9457c0ca366a8f54a3fe899721`,
strict11 modules/476 functions/88 structs ownership0; executable SHA256
`0375ace8ae19fd91cae148f9e5af7870d5aae8908d86e4a97ba00e0be765dc8f`,
only libSystem/libc++ dynamically imported (no app GPU or OS font engine).
Each of four candidates uses one immutable128×128 atlas, 11 nonempty
glyphs/22 textured triangles with original mask size, no stretching,
320×80 RGBA. Direct CPU grayscale spans and atlas CPU are exact over
all102400 bytes, all changed tiled regions also exact; each newly
accepted generation has different layout and output.

| Face / DPI | Physical ppem ×4 | Max run advance Q6 | Raw RGBA SHA256 |
|---|---:|---:|---|
| Sans / 125% | 60 | 4582 | `dfd19b10cfe933bb0f2614eb77daf5aeccb6b4627784102cad8e3fe9140c1846` |
| Sans / 150% | 72 | 5331 | `c85f65ca9abf0700413301c5de95339778d78636456aa5fbdbdf8e1f2336e593` |
| Serif / 150% | 72 | 6182 | `db279d670964173615aeefa701c3eada13164b712130e81cc5a7789735bbc252` |
| Serif / 125% | 60 | 5131 | `b6919edcd18df4280649194d6b0c05703c703f4d820069313689e975e7e70d50` |

Actual invalid font digest during face switch and wrong face-key atlas
proposal refuse; prior readback, revision and active tile texture hold
remain unchanged, then old texture references can close after new
commit. Bounded each cache1MiB; both native faces and CPU surfaces close.
No font copied into a new public asset. Run from the repo root using the
exact compiler and existing licensed fonts:

```sh
CWANG=0 wang check drawlist/examples/CustomFontCpuAtlasSwitch.wang
CWANG=0 wang build drawlist/examples/CustomFontCpuAtlasSwitch.wang --target native --no-plugins -o <owned-scratch>
CWANG=0 <owned-scratch>/wang-gui-drawlist
```

This is actual CPU-only native custom face/physical DPI switching,
not same-executable Metal/font profile, visible window, all Unicode
segmentation or physical-display quality/throughput claim. Existing
Noto-only Metal mask proof is separate.

### Explicit declared mixed-label fallback (actual native CPU)

`examples/CustomFontDeclaredSegments.wang` demonstrates caller-defined
script-safe segments in one known editor label `骨骼𥫗网格\nÁö`, not
general automatic grapheme/script segmentation or unsafe mid-cluster
fallback. Uses actual hinted stock0 `font-engine`, at150% physical
18px / ppemQ72. Serif primary and explicit Sans fallback, separate
ordered atlas batches preserve source run order, with one immutable
page per effective face. The explicit fallback policy digest commits to
both ordered face contents. Actual effective runs and global UTF8 clusters:

| UTF8 offset + length | Text | Effective face | Global glyph clusters |
|---|---|---|---|
| 0 + 6 | 骨骼 | Serif | 0,3 |
| 6 + 4 | 𥫗 | Sans (glyph30105) | 6 |
| 10 + 6 | 网格 | Serif | 10,13 |
| 17 + 6 | Áö | Serif | 17,20 |

Byte16 is the newline; combining marks stay in their own explicit
script run. Both adjacent Han spans keep Serif when only the declared
middle run chooses Sans. This differs from the wrapper's whole-run
fallback on an unsplit string, which correctly reshapes the entire
declared run in Sans. A subsequent primary Sans candidate has one page
and all four effective runs use Sans. Seven glyphs,14 textured triangles,
direct grayscale CPU and atlas match all102400 RGBA bytes at320×80,
tiled dirty regions also exact. Prior accepted CPU readback unchanged
before candidate commit and two old tiled atlas texture references refuse
close until new candidate accepted, then retire successfully.

Actual exact stock0 native compiler66f643d9 (full SHA above), strict
11 modules/480 funcs/89 structs ownership0. Executable SHA256
`26a36b1d952e29e28c98b036f07268c19b95e68cca3623984bf33acffc4749e0`.
Mixed raw RGBA SHA256
`792a5da9c387d446e1de12c93c436ba896432226f693d8c591dc7b0619bd507e`;
Sans primary raw RGBA
`57ade61f554d3ba91e9874f891fbae138a0e2fd769ac432919d9f7bff2259720`.

One measured local native run (µs, small bounded specimen, not steady
state application FPS): two held font face preparations105770; mixed
candidate shape/raster/pack4293, texture upload + packet397, CPU render +
readback152, tiled validate/render/check/commit1530. Switch with loaded
faces prepare1198, upload+packet487, render+readback142, tiled451, prior
atlas retirement2; final surface/face close37. These intervals are
separate and include the stated operations; font load is not charged
to every rendered frame. No real visible window, GPU or physical
display claim. Both existing licensed font files remain unchanged.

## Pointer-free ViewState (official 1.0.11 Mac scoped actual)
`Gui.CreateView` (or `DrawList.CreateView`) creates a pure private
window-independent frame builder with bounded hit/resize lists, absolute
origin, clip stack, and normalized caller pointer observations. It uses
the existing WGDL/v1 DrawList and CPU renderer, not a duplicate renderer.
Frame reset reuses the builder and clears paint/hits/resize zones while
leaving the last routed interaction and drag opt-in separate; returned
packet bytes, hit records, and observation text are independently owned.
Passive hover never grants input/capture authority or replaces the last
routed interaction. Resize hints use one reverse hit-index lookup and one
reverse resize-zone lookup, exact half-open clipped bounds and later-hit
occlusion; no allocation-free or global timing claim.

Actual stock0 tests `tests/ViewState.test.wang`: strict ownership0
(32 modules,1784 functions), source VM4/4 and native Mac arm64 4/4,
official v1.0.11 compiler
`da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`,
release source `4491d07a67493b749f6df4d2ac8d5968e13a9c49`, empty PATH
and isolated HOME. Exact 256 RGBA bytes of clipped alpha blending, old
packet survival across reset, geometry/overflow/budget refusal without
mutation, and hover/drag/occlusion/origin behavior passed.
Strict receipt SHA256 `4d61431c043bbb1423dd511580baabf0046c20e653d848bd4779a7d2b0e2a37c`;
VM receipt `5b9f1815ee8cbb9c0af1336db2b70e22d3433fc6c5ea1567d3490ff814a0e20b`;
native stdout `ef9fbbdbf1ca212f656f8255102185a6cd05be449549bad9cdd65c6dd21ba0da`.
This is the new typed CPU/headless route; existing raw-FFI Ui and legacy
host-dependent tests remain unsupported in stock0 AOT until migrated.
No visible desktop, GPU, physical OS input or other-platform claim.

### Typed virtual-grid and GUID asset-browser registration

`Gui.RegisterGridCell(view, grid, index, id, viewportX, viewportY)` and
`Gui.RegisterAssetBrowserCell(view, browser, grid, index, manifest,
projection, viewportX, viewportY)` use the existing bounded VirtualGrid
and AssetBrowser models with the pointer-free ViewState. Exact visible
cell/half-open view clipping, DrawList 128-byte UTF-8 ID limit, positive
hit-count increment, and manifest/projection guard determine successful
registration; fully clipped, stale, malformed or over-budget cells are
refused without adding an action. Repeated stable GUID IDs retain their
own per-frame semantic ordinals. No second grid model or renderer.

Public Grid values are mutable data, not a proof of canonical origin.
The scalar arithmetic envelope now checks bounded dimensions, count and
ranges, positive computed columns, rows/extent and clamped offset before
cell/hit/reveal/anchor division and products. This is constant work,
no item scan or temporary range allocation. The guard prevents forged
zero columns and extreme values from triggering arithmetic; it does
not authenticate every caller-provided layout-metadata field.

Actual official Wang v1.0.11 Mac stock0, same compiler and isolation
as ViewState above: strict ownership 0 on both 32-module graphs
(1788/1790 functions), source VM10/10, native10/10 across
VirtualGrid.test.wang and AssetBrowser.test.wang (all existing semantic
cases preserved plus exact overflow, clipping/capacity, stable hit
routing and 128/129 ID boundaries). Two previously native-unsupported
root test files now execute successfully. Native stdout SHA256:
grid `e594bfd3285e9a3ad36bcb24a2aaa3441f815bc2ccc746aa17cb7ca5f407e9f1`;
asset `ea046ddc4fa20f3419eca2a8897896100db602d9d7dfbfbacb9315ad0a68d50c`.
Source VM receipt SHA256 grid
`e3e44e4391a349bee03c744222759d1d1fd7391ae29a6e5151c3f8b488d62088`,
asset `94d6b56710c8c152d52dfd189d721e3555eb00f648f0debd0128b13e471d8184`.

WBC actual refusal: both root Gui test archives report E_WBC_INCOMPLETE,
0 executed / 10 unsupported; whole root archive still contains legacy
window/host methods (318 unresolved methods and 129 skipped functions).
Exact WBC receipts grid
`760ce10b2642cc906bedd7214333ec73d7a557288e7d47d58b2f3fad8992d31f`,
asset `ab373aa19bbc706963d165237108c6827426b12d06b1a67df46f51c73ad38ecf`.
No fallback or skipped-method qualification. Pure typed module/legacy
host closure migration, visible provider and physical input are separate.

### Allocation-free texture tint and pure DrawList WBC closure

`TextureTriangle` takes a checked packed RGBA8 tint as its final scalar
argument, e.g. `DrawList.TextureTint(rgb, opacity)`. The helper accepts
RGB0..0xffffff and opacity0..255; invalid returns -1, and the triangle
method independently rejects values outside 0..0xffffffff before effects.
Valid opacity zero remains a no-op. The rectangle API is unchanged and
packs internally; decoded wire RGB/opacity, triangle order, clipping,
sampler and UV remain identical. This avoids a heap command and the
receiver-inclusive 16-argument WBC register signature limit; no compiler
cap change or fallback.

Actual official Wang v1.0.11 Mac stock0, same isolation/compiler:
strict0 in all four affected graphs. TextureFrame source VM3/WBC3/native3,
CpuTexture VM3/native3, GlyphAtlasBatch VM2/native2. Exact independently
constructed mixed WGDL/v2 packet 512-byte SHA256
`d1f43ac5ad58385aa2fb0908191cf77e14edcf0c34a466a97f16117b2d5abfc2`
verified in all three execution modes, alongside invalid tint, zero-opacity,
atomic capacity and existing CPU/atlas controls.

Private direct ViewState diagnostic (same exact four tests, only replacing
root Gui constructor/import with DrawList.CreateView): WBC4/4, previously
zero executed due exactly two unresolved high-arity TextureFrame methods.
WBC receipt SHA256 `0deda06c698d85b5954c7719bf792140e0a711facbb93a12cfa67b9f603a2f82`;
TextureFrame WBC receipt
`fa0272faa9cd9159167bba9c9d06d27f4849923b247c77f726317b91869f3dbe`;
native stdout `b375d33ac00197684904feb11669ffecb1102c200307a241e572910a9b7f518e`;
CpuTexture native stdout `361494d0a435ceb9f189e763ae8473ba2b3d70f459c1c949157ccf2e670a8633`;
GlyphAtlasBatch native stdout `59bd8b1910d70f33817f88d3de79158bb7576a84adbdab49fd54df405e98c899`.
The direct pure DrawList closure now works; the current root Gui archive
still has raw legacy host methods and is not WBC qualified. Transition
to a same-root typed-only entry is a separate actual migration. No
physical device, visible GPU, hardware latency or other-target claim.

### Same-root pure TypedGui entry

`src/TypedGui.wang` exposes pointer-free ViewState, VirtualGrid and
AssetBrowser controls using only DrawList, VirtualGrid and AssetBrowser
pure dependencies. The single nominal AssetBrowserControl lives there.
The existing root Gui delegates those typed calls temporarily during
consumer migration; root package entry and raw native host paths remain
unchanged and are not WBC-qualified.

Actual official Wang v1.0.11 Apple ARM64 (compiler SHA256
`da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`),
CWANG=0, empty PATH: eight strict ownership checks with zero diagnostics;
VirtualGrid5, AssetBrowser5 and ViewState4 each pass14/14 in VM, WBC and
native (42 executions). Root transition facade1, AssetDrag5 and source
provenance9 each pass15/15 in VM and native (30 executions). The two GPU
example graphs pass strict source only; no GPU/window/device invocation.
The prior root-archive refusal is not concealed: the tests now import the
explicit pure entry, not a runtime fallback. No stable full-GUI or physical
provider claim. Exact pure WBC raw receipt SHA256 values:
- `AssetBrowser.wbc.json`: `8aa976021dd6c0e031f1da1117fd90589cb77540f46e7e1288c1e10e61ec34ab`
- `ViewState.wbc.json`: `7df2e5915b59fb22a0e2fa2980845b5d9e351fe93514ea58ae1c3f41018faaf7`
- `VirtualGrid.wbc.json`: `fd49f4d674c27d04595281cd4352a152a72027ec90c9d3025c4d2c3b550dea57`

### DrawList source package 0.2.0 qualification

Package-specific tag `drawlist-v0.2.0` is scoped to `drawlist/` with
entry `src/DrawList.wang`; required Wang v1.0.11 and exact sidecar.
The root GUI, window/input providers and default repository release are
not promoted by this source-only package revision. A provider contract
test validates metadata/bounds, not hardware GPU or OS-visible surfaces.

Actual official Wang 1.0.11 Apple ARM64, CWANG=0, empty PATH, compiler
SHA256 `da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`.
Exact package strict ownership zero diagnostics (3 modules, 264 functions),
plus ten direct pure suite strict checks zero diagnostics. All 32 tests
passed independently in Source VM, WBC and native (96 executions; zero
failed, skipped or unsupported). Source bytes unchanged SHA256
`e94705b9958da561a11e183243ac4086c1dc36ce98f899d1bab05026c517f200`.
Package manifest SHA256 `b80b1d41cfb1697a354947f649a6397590307a2d8f22fe4be6591ceafc89f8c8`.

| Suite | Each mode passed | WBC raw SHA256 |
|---|---:|---|
| CpuMaterial | 3 | `d3246f47877a442e4e33f6550c0cf8277b118fa1b6ddc9074570ed533a1488dd` |
| CpuMaterialTiles | 2 | `0db2d9526567272c42127fb3cc50aa964034c4b940d83ba208888f5c2a7b426d` |
| CpuRaster | 4 | `8b9f612576d997956905bcb9c35ff01ce29b36db38c4c0360f637c0e4fa55f78` |
| CpuTexture | 3 | `da6009b93f26c0f21376856aa271c817f081eade3ea8e000f46f3fa81a597691` |
| CpuTiles | 4 | `dad80c859efba5e5f025757c5258d5c406084cef3c63f41522f141c25667f9b5` |
| DrawList | 5 | `10aba2704ef9465e2f7f82417d63c560fdb22eb4e6d453e1422f368bbea2a20d` |
| GlyphAtlasBatch | 2 | `db8117af0018db71da10de865ea0727be401d509b3e4923c534cdee49dbf3c44` |
| MaterialFrame | 3 | `28ca15367da7d57798ff74f4e301bf5c5ce21a565ca51b3f63ebc62ba37fedc0` |
| SurfaceContract | 3 | `6637182c777d16e0b798e63728e55bf732f11d66898e341f6a19f6080f04a079` |
| TextureFrame | 3 | `8c52af56f26512f29df0787de409801f886b4bfa7ea5f775b866c46287db9536` |

Existing independent OpenSpine typed-preview CPU Main/Scene consumer of
identical DrawList source at `7f4a92ae244e644515f46a5d27bddaf282774dac`
passed strict ownership and Source/native byte-identical golden output.
This is actual source-package scope on the stated Mac platform only;
other targets and physical provider execution are separate.
