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
This fallback currently accepts **v1 only**, v2/v3 are explicit unsupported
packet versions for this first stage, not silently flattened into solids.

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

Next: v2 immutable CPU texture resource ownership and normalized UV/
nearest/premultiplied-linear, v3 sampled immutable backdrop, own text atlas
cache and high-DPI performance separately. Actual Windows/Linux native CPU
and visible presentation remain unchecked, WARP is not this CPU renderer.
