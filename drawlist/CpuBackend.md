# Explicit portable CPU backend (stock0)

Wang-only CPU renderer in canonical same-package `DrawList.wang`, no native
GPU, system widgets, third-party renderer, raw ABI or compiler fallback.
The user can explicitly select CPU backend5 on GPU-less computers. Actual
surface/window presentation is separate from the CPU offscreen byte buffer.

`ChooseBackend(request,available,allowWarp,allowCpu)` is policy over caller-
observed supported backends, not a provider probe and not a successful open:
0 Auto, 1 Metal, 2 hardware D3D12, 3 OpenGL, 4 OS D3D12 WARP, 5 CPU. A fixed
request never falls back; `Auto` prioritizes caller-order hardware then
explicitly allowed WARP then explicitly allowed CPU, with `Reason` visible.
No unknown/duplicate backend, no silently chosen software. If the chosen
actual open fails, the app reports that and explicitly reevaluates policy;
never claim success based on this pure chooser.

## WGDL/v1 renderer

`RenderCpuV1(packet,width,height,maxWorkPixels)` admits the exact existing
canonical WGDL/v1 parser, same half-open clips, ordered rectangle and triangle
paint, pixel-center top-left triangle edges (either winding), straight RGB +
opacity source-over on opaque clear. Integer rounding `(src*a + dst*(255-a)
+127)/255`, RGBA8 top-left and alpha255. No float, SDF, GPU or OS calls.
`AlphaMask` is existing nonoverlapping paint spans; it uses identical alpha
coverage. No GPU shader or native widget style hidden. Geometry and semantic
hit list remain separate; actual input model is not renderer-dependent.

Limits before allocating pixels: width,height1..4096, ≤2,097,152 pixels and
≤8MiB RGBA, max4096 records, work budget includes clear pixels and each
conservative clipped bounding box (≤16,777,216). Entire packet and work
preflight first. Pixel buffer allocated only afterward, private local single
owner raster, incremental signed64 edge functions and half-open clipping;
paint failure does not publish any new frame. No promise unbounded 4K or
real-time on arbitrary hardware.

`CreateCpuSurface` stores one explicit owned last-successful frame. `SubmitV1`
returns empty code only on complete success, otherwise old frame untouched;
`Readback(maxBytes)` copies bounded exact bytes, `Close()` retires local
storage. Do not mutate backing fields directly or mix CPU frame storage with
opaque native GPU handles. No frame on start, failed/stale close rejected.
The exact v1 API remains unchanged; `SubmitV2` below accepts v2 separately.
V3 single-buffer and tiled immutable material below; never silently flatten to solids.

## Actual proof

Exact stock0 compiler SHA256
`454d33da279383ff1a10bf77bdf90ec0e17f8f60696655c9139491e3f5e98a4e`.
`tests/CpuRaster.test.wang` scoped VM/native4/4 and existing v1 VM5/5.
`examples/CpuRasterProbe.wang` strict5 modules/185 funcs/25 structs,
ownership0. Actual 8×8 CPU native (only `/usr/lib/libSystem.B.dylib`, **no
GPU/AppKit dependency**) and VM canonical byte-identical result:
RGBA lowercase-hex SHA `50adbd39a40fbe96eced16f1033a8ec4c9ee74041287953c830a2e4a308e064e`,
work208, packet `67d964496ccd1dd4bdcec4775b880f7f7ab5a120824cd804fcaf2e8abcdcec99`.
Native artifact `137866a939b9e5c96adf91f78be2564158ccbaad00141cbb954a66f40336e589`.
`surface/examples/CpuMetalCompare.wang` distinct actual Metal native binary
`2a254f76dcc2eb38bb3ab561aa25fa44ac7d4219898f7e870d373abfbee3bc19`: all256
RGBA bytes match CPU **exactly** max channel diff0 for shared-edge opposite
winding, clip and alpha overlap. Final readback-bound tightening separately passed the affected VM/native
transactional test1/1. This is one fixture, not cross-platform
all-raster equivalence. CPU path itself independent of GPU availability.

## Actual WGDL/v2 texture path

`CreateCpuTextureSurface(width,height,maxWorkPixels,ownerId)` creates the
same explicit CPU surface with immutable texture context. Owner IDs must be
caller-allocated unique 1..2,147,483,647 per live CPU surface, never reused
while old receipts remain. CPU handles are ownerId×2^32 + monotonic unsigned
32-bit serial, positive int64. They are pure local resource IDs, **not**
compiler GPU handles/security authority, and cannot be mixed between
backends. No arbitrary caller handle injection. `UploadTexture(w,h,rgba)`
validates exact top-left straight RGBA8 size and cap then copies; max16 live
textures, ≤2,097,152 pixels/8MiB each, ≤8,388,608 pixels/32MiB per surface.
App owns aggregate cross-surface budget. `CloseTexture(handle)` invalidates
only exact local generation, reuse slot never reuses ID; parent close clears
all. Existing frame readback remains stable after close/invalid submit.

`SubmitV2` canonical v2 parser and every referenced texture preflight before
allocation; no missing/foreign/stale resource, no partial render. Same
clip and v1 painter records; textured signed Q8 XY and normalized Q16 UV,
integer top-left edge scan, affine interpolation with float64, nearest
and alpha-safe premultiplied-linear four samples, tint and straight-alpha
source-over only once. Linear work charges four samples per conservative
bounding pixel; no giant allocations. Nearest boundaries snap only numeric
error ≤1e-9 texels; GPU boundary tie/tolerance and cross-target floating
parity remain measured, not assumed. CPU v2 is **not** native GPU fallback
for a fixed request and does not emulate an unavailable window system.

Actual focused VM/native3/3, existing CPU v1 VM4/4 and canonical texture
wire VM3/3. Strict 3 modules/195 functions/27 structs ownership0. Pure probe
strict5 modules/203 functions/27 structs, VM/native byte-identical; native
SHA `64bda3171134a6ac508e3881b464240c85cc5b3f22a3b62c8d61d117a3bd3786`
links only libSystem. Actual 32×16 2×2 texture/alpha/flip/clip/overlay, work
1348, RGBA SHA `fb962b5621ac0250a6245a45392b527df0c9ab8e27d88f038c9cfc8d540d11f5`,
CPU packet `b0df4680d9a17d066d12e3af6cf26f03b84a19e7d52ce81440f63a426fa32736`.
Independent actual Metal `surface/examples/CpuMetalTextureCompare.wang`
native SHA `635ac84aaf12c8a3bdefb62e99ea18d81001c723bb7b9d462fbd241a333875eb`:
all2048 RGBA bytes exact CPU/Metal, max difference0. Actual exact copied/foreign/
stale/limits/work failure preserving previous output. No huge fixture.

## High-DPI tiled/dirty offscreen CPU

`CreateCpuTiledSurface(width,height,tileExtent,tileWorkLimit,frameWorkLimit,
ownerId)` is independent from the single-buffer surface limit. Physical
backing 1..4096 each dimension, extent128 or256, ≤256 tiles (logical surface
up to 16,777,216 pixels), one output tile ≤256×256×4 = 262,144B. Limits
≤4,194,304 work/tile, ≤33,554,432 work/frame, ≤65,536 references, ≤4096 paint
records; work includes clear, clipped bounds and four samples for linear.
The exact canonical v1/v2 packet is owned once per active/pending plan.
No whole-window RGBA allocation, no upscale or stretching backing text.
Caller may stream tiles to its own CPU window/presentation buffer (not yet
implemented). Resource limits unchanged, caller-unique owner IDs and
immutable texture generations. Active/pending texture references prevent
closing the resource until a new plan is committed or pending canceled.

`Prepare(packet,expectedActiveRevision)` validates all records, all texture
handles and total tile/work before changing the candidate. One pending
candidate only; revisions strictly increasing even after cancel (no replay).
`Tile(index,revision)` supplies exact backing rectangle, digest, Dirty and
work; fingerprints include version/extent/clear and ordered relevant exact
record bytes (resource handles are immutable generations). Hash equality is
followed by exact bytes comparison, no guessed positional identity. Same
packet yields zero dirty tiles; conservative bbox selection can safely
redraw more but not miss a touched tile. `Render(index,revision,digest)`
returns owned tile RGBA with global pixel centers and original clipping;
wrong candidate/digest rejects, previous accepted plan unchanged.
`CommitPrepared(revision)` requires every dirty tile actually rendered,
then app explicitly acknowledges its presentation; `CancelPrepared`
preserves previous accepted plan. **This is not an OS atomic framebuffer
swap or full-frame tile cache**. App owns visible/tile cache and should only
ack after complete successful presentation, or cancel. Close releases both
plans and resources.

Actual stock0 Mac pure native (no GPU dylib): strict4 modules/215 functions/
33 structs ownership0, `examples/CpuHighDpiTiles.wang` native SHA
`1df66a7efa133b4e531aa7ca51fc0b58c80df19d9c5875c08662a3aa9e8217d0`,
actual full 2560×1440 backing = 3,686,400 pixels, all60 sequential tiles,
max tile RGBA262,144B, bounded work3,725,127, aggregate of ordered tile RGBA
hashes `9157161c6ffb2935bf32bafb658d2b178cf5efed68f5634d2b9920f2902c4f15`.
Old single-image API explicitly rejects same extent. Exact far corner/alpha
mask and cross-tile primitives, next unchanged frame0 dirty, one changed
far-corner tile actual verified green. Measured one run full prepare/render/
per-tile hash 113.417ms and single dirty render/commit 0.570ms on M4. This is
not sustained FPS, locked latency or all-app text throughput. Tiled seam
v1/v2 linear exact vs non-tiled CPU, stale/foreign/work/cancel and active
texture lifetime scoped VM/native3/3, existing v1/v2 VM4/4+3/3. Final
nonreused canceled revision strengthening affected VM/native1/1; prior
full native receipt is before that internal cursor guard, same pixel path.

Command-bin/cache optimization and v3 immutable halo are now documented
below. Own text atlas/custom font switching remain separate. Actual Windows/
Linux native CPU and visible presentation remain unchecked, WARP is not
this CPU renderer.


## Binned planning, reusable scratch and opt-in tile cache

Current planner builds exact clipped command bins directly from bounding tile
ranges in record order, rather than scanning every record per tile. Same
canonical tile digest, exact-byte equality after hash and work/reference caps.
One reusable owner scratch buffer grows to at most262,144B; edge tiles reuse
it without exposing unused bytes. Returned pixels are owned copies. Cache
default disabled (0). `ConfigureCache(maxEntries,maxBytes)` with no pending
candidate, ≤32 tiles and ≤8MiB retained pixels; explicit bounded LRU. Cache
hit for exact current revision/digest or unchanged tile of committed plan
proved by exact bytes, never cross-backend. Returned copy prevents mutation
of cache. Commit retags exact unchanged items, removes invalidated items;
cancel drops candidate items, keeps valid accepted entries where not evicted;
cache-only eviction is not a display mutation. `CacheStats` entries/bytes/
hits/misses/evictions/scratch bytes. Close releases cache and scratch. It is
not a full window pixel cache or proof of OS presentation.

Actual stock0 native `dde18d138f18592ac1a3ce15a58cf0dbb565e814abfac15d5cbd2c7b38ac63fe`,
strict4 modules/223 funcs/36 structs ownership0, native only libSystem.
Focused tile VM/native4/4 including cache hit+copy, LRU eviction, stale
candidate/cancel and scratch reuse. Same actual 2560×1440 60-tile digest
`9157161c6ffb2935bf32bafb658d2b178cf5efed68f5634d2b9920f2902c4f15`.
One M4 measurement (cache disabled native output): prepare149µs,
render-only42.130ms (includes owned tile copy; ~24 synthetic full frames/s,
not sustained), validation hash62.829ms, total105.149ms, single dirty
render/commit0.706ms. Prior full113.417ms includes hashing. Do not infer
whole application/OS presentation throughput. Peak reusable scratch262KiB
plus one owned returned tile (and explicit optional ≤8MiB cache), no full
frame image on heap/disk. Native cache test retains one 2KiB tile then
32B edge tile while same 2KiB scratch; no hidden retained data on close.


## Existing checked SIMD clear/opaque spans

CPU renderer now uses existing stock0 `Simd.Int32x4` / `Simd.Store` checked
unaligned 16-byte store of four identical RGBA8 pixels, signed little-endian
lane and exact scalar tail; clear and opaque rectangle spans only, blended
pixels retain existing exact arithmetic. No foreign C, no new compiler
builtin or SDK. Whole work/clip admission first, no extra buffer. Existing
`binary.copy`/`copy_rows` stdlib already provide checked overlap-safe SIMD
copy, not duplicated; generic pattern fill can be pure on top separately.

Actual same 1440p native sample, exact digest9157161c… and work3,725,127,
VM/native11/11 affected CPU v1/v2/tile, strict3 modules/221 funcs/36 types,
stock0 native SHA `35299276ddba55edafac275afbbe745b7e46b76561764d5b916a572e1fd7019a`
only libSystem. One run prepare337µs, render-only **3.793ms vs 42.130ms**
prior (11.1× for this synthetic mostly-clear/opaque workload), validation
hash76.363ms, total80.529ms; one dirty render+commit54µs vs prior706µs.
This is not sustained application FPS, complex textured/translucent scene,
OS presentation or text shaping rate; the real render-only time excludes
test hashing. No full image, same bounded scratch/cache policy.


## Actual CPU WGDL/v3 sampled material (single bounded surface)

`CpuSurface.SubmitV3(packet)` admits existing canonical v3 parser and all
immutable v2 resources, exact sorted record order, work cap before pixel
allocating. On first kind4, copy the already rendered opaque base **once**
(≤8MiB extra); each later pane samples that same immutable base even if an
earlier pane/foreground overlay covered it. CPU rounded signed distance
mask uses original logical rectangle, half-open clip, radial edge-weighted
refraction, 3×3 separable 1/2/1 linear sample clamp to global image edges,
straight tint, top-weighted smooth rim, opaque output. Work charges 36
bilinear texel taps per conservative clipped pane pixel and one snapshot
copy area; same existing max16,777,216 default budget. Identity/tint or
reduced solid do not require a fake backend. Explicit `SolidRoundedRect`
produces no material records, uses pure solid paint/zero backdrop copy.
No silent reduction when material cannot fit; choose policy explicitly.

Actual pure Mac stock0 VM/native3/3, strict5 modules/235 funcs/37 types
ownership0. `examples/CpuMaterialProbe.wang` exact canonical existing WGDL
v3 packet `7cee987033da0d8f2b96029bb1f5b8ca53c902eaadc2c2078fbe9558c99c7c1b`,
actual 64×32 CPU VM/native identical RGBA lower-hex SHA
`e70d96b7a9cd71f9a7bd0959f4229127fd514c82c2d1a3e45c2943cee74f643e`,
base `269e54f1271fcc7a8553bd3c049a16fbc7ce6c6fd40f4f633b6a0b12c78c4fb7`,
1104 actual changed pixels inside rounded shape, corners/outside unchanged,
all alpha255, work47616. Native SHA
`954d87fe8791fc30e2e33f732f629b187e9bf12d807e0591af940a09a80ad945`,
links only libSystem. Independent tests identity exact, blur and refraction
change separately, second pane restores original base despite earlier red
pane and foreground, malformed/foreign/work refuse without prior mutation,
reduced solid exact v1; material/v2 adjacent VM3+3. CPU v3 now actual,
official GPU v3 integration and CPU/GPU exact sample comparison remain open
(the earlier isolated prototype uses a different gradient). No iOS fidelity
or broad high-DPI material FPS claim. Next tiled immutable per-tile halo.


## Actual high-DPI tiled WGDL/v3 material halo

Tiled v3 uses the same exact kernel and global coordinates as single CPU.
At first pane in canonical global record order, every material-affected tile
reconstructs the already rendered base in its own bounded immutable halo,
17px each edge (12px blur taps + ≤4px refraction + one bilinear neighbor),
clipped to global backing extent. Maximum halo290×290×4 = 336,400B plus
normal output scratch≤262,144B; no whole-window copy or glass-on-glass.
The pre-first-pane base records are binned into halo intersections in exact
record order. Work preflight charges local material36 conservative texel taps
per clipped pixel, halo clear and all halo base draws; reference/tile/frame
limits unchanged. After reconstructing halo, normal tile records replay with
material sampling only immutable halo; clip retains original pane geometry.
Dirty fingerprint includes exact ordered halo dependencies (hash filter +
exact bytes), so source change outside neighboring tile but inside sampled
halo triggers repaint. Existing cache/texture lifetime/revision constraints
unchanged. `Tile` reports HasMaterial, HaloWidth/Height and HaloWork;
`CacheStats.BackdropScratchBytes` actual reusable storage, released on close.
Explicit solid reduced transparency has no halo or sampled record; oversized
material work rejects, no automatic quality switch.

Actual stock0 focused seam/halo VM/native2/2; adjacent pure tile VM/native4/4
and single material native3/3. Standalone small tile digest
`9c3644bd05d5e4d396feb3ab0d14b9686006436b89749c5de4ce405c3c37c9b9`
(work10782), single v3 exact e70d96b7… reconfirmed after shared helper.
Small 140×8 v3 across tile seam exact full
CPU frame bytes; change at x136 (outside tile0 x0..127) dirties tile0 and
actually changes its sampled pixels; exact unchanged next dirty0, reduced
solid zero halo and invalid work leaves active plan. Actual Mac 2560×1440
all60 sequential native tiles, 3,686,400 pixels, one sparse pane crosses four
interior tiles with max refraction/blur/rim. All320 pane pixel RGBA values
exact to independent translated 80×80 single CPU reference across seams.
Actual maximum halo336,400B/output262,144B, work4,045,428, aggregate four
material tile RGBA digest `8a910357384781ef0b42a6d15af98ddbc7ccc80b395f03e003c04ec11b0ac09b`,
native `84fd5de98234b02b0853e282a179965c904d110879201e413ba863466ad9afea`,
strict4 modules/230 funcs/36 structs ownership0, only libSystem. One sparse
native pass 15.358ms incl four validation hashes/reference comparison; not
complex/full-window multi-pane or visible FPS claim. No full backing image
or GPU dependency, no iOS fidelity claim. Official GPU v3 sample comparison
and actual native CPU window presentation still separate.
