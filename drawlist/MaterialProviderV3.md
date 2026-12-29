# Planned typed sampled backdrop material (WGDL/v3)

Original Apple-inspired material, not Apple's proprietary implementation or a
claim of iOS-version pixel parity. Existing style theme's historical sampled
host path is separate. Actual current stock0 GPU provider v1/v2 remains unchanged, GPU v3 compiler
integration not yet available. CPU v3 single-surface now actual separately.

## Real material, not opaque tint approximation

Draw Wang content behind glass first. At the first material record create
**one** immutable GPU snapshot of the already rendered color target via GPU
copy, end current pass and continue with target load/store. Each later pane
samples that same base (no sampling its own/earlier glass). Draw foreground
captions/controls/overlays later. No CPU framebuffer read or per-pane full
copy. Snapshot lifecycle per frame, ≤one extra 8 MiB on initial surface
profile; complete frame remains transactional like v1/v2. Validate all
records and texture handles before material/GPU commands. Bound first profile
≤8 panes, sum of clipped pane areas ≤2×surface pixels, fixed 9 samples per
fragment; fail before mutation when over budget. Explicit reduced
transparency draws solid Wang rounded rect/semantic controls, no material
record; unsupported material explicit (no silent renderer switching).

First proposed v3 uses same 32B header/96B record stride as v2, version3,
kind1–3 exact v2 encoding. **Not** reinterpret v2 reserved bytes. New kind4:

| offset | meaning |
| --- | --- |
| 0 | kind4 sampled rounded rect |
| 1 | tint opacity u8 0..255 (zero allowed; glass still samples) |
| 2..3 | reserved zero |
| 4 | tint RGB u24 |
| 8..23 | original integer logical x0,y0,x1,y1 with positive extent, bounded ±1,000,000 |
| 24..31 | reserved zero |
| 32..47 | half-open valid surface clip |
| 48 | u32 round radius 0..32 logical px, ≤half rect extent |
| 52 | u32 blur tap spacing 0..12 px |
| 56 | u32 refraction Q8 0..1024 (≤4px) |
| 60 | u32 rim width Q8 0..512 (≤2px) |
| 64 | u32 rim RGB u24 |
| 68 | rim opacity u8 |
| 69..95 | reserved zero |

Original rectangle geometry remains for rounded signed-distance mask even if
clip crops it; native scissor limits actual draw. No arbitrary shader source,
OS widget, texture pointer, or external asset. First material kernel: rounded
SDF pixel center outside discard; bounded outward radial refractive offset
weighted near boundary; 3×3 separable weights 1/2/1 with explicit tap spacing,
clamp-to-edge normalized sample of immutable RGBA8 snapshot; tint blend, rim
highlight stronger toward top. Opaque clear/source-over alpha, no system
material and no proprietary artwork. Quality upgrades (antialias/stronger
separable blur/temporal/polished shapes) separate measured acceptance.

## Actual isolated GPU feasibility, not stock0 v3 acceptance

Maintainer-only independent actual M4 Metal 64×32 offscreen probe with
striped red/green-X/blue-Y gradient, exact immutable GPU copy, original MSL
fragment blur/refraction/rounded mask/tint/rim. Identity material preserved
entire original byte buffer. Blur-only interior pixel Manhattan RGB diff38;
refraction-only edge diff60; combined 1104 changed pixels inside rounded
shape with outside/corner unchanged and alpha255. Overlapping second clear
pane reproduced original sampled background exactly despite first red pane
(render order, no glass-on-glass). Actual isolated source SHA256
`b704b300a108b1122ac878c90ca90138bc11512e381588326d53dcd4181a4e27`,
probe `1f73f5281dece08b190d616dd625f75cfed1d660b2f139eed1ca760dbe4d0095`.
Direct maintainer system Metal compile only, no shared compiler integration,
no displayed user window, no claim of packaged Wang v3 or iOS parity. Source
will accompany actual typed provider integration, not foreign code in this
pure Wang GUI library. Future exact parser/actual generated Wang stock0 GPU
sample and platform-specific receipts required.

## Canonical pure v3 writer/reader now available

`CreateMaterialFrame`, `AppendTextureLayer` / `AppendPaint` (balanced matching
layer at root clip and exact ordered paint/semantic copies), `Glass` with
explicit tint/blur/refraction/rim and preserved original rounded rectangle
geometry, `Hit`, clip, `PacketV3()`, independent `InspectPacketV3` and
`PrepareSurfaceFrameV3`. Conservative pane count8 and aggregate clipped area
≤2 surface areas, exact reserved/shape/radius/UV/work/version rejection;
no provider/execution authority. Existing v1/v2 stay explicit and reject v3.
Actual focused stock0 VM/native pure2/2, existing v2 VM3/3 and exact original
v2 packet/hit SHA unchanged. Canonical `examples/MaterialProtocolProbe.wang`
64×32 striped gradient built from 64 rects plus material (65 records/1 hit),
packet SHA `7cee987033da0d8f2b96029bb1f5b8ca53c902eaadc2c2078fbe9558c99c7c1b`,
hit `969da373cc5d2c68b63e7eee4692c5c8ba7eb630b8937fa8e9a394a9248b7b49`.
This pure packet remains a future actual integrated GPU fixture, not the
above isolated shader result itself. No native v3 provider yet.


Actual pure stock0 [CPU v3 implementation](CpuBackend.md#actual-cpu-wgdlv3-sampled-material-single-bounded-surface)
uses this sampled kernel and one immutable opaque base copy. Exact public
64×32 canonical packet unchanged, VM/native digest e70d96b7…, 1104 changed
rounded pixels, all opaque, actual identity and overlapping immutable base
proof; no GPU dylib. This is distinct from earlier isolated Metal prototype
and does not certify native typed GPU v3. Tiled halo and visible material
performance separate; explicit reduced solid only when app chooses.


Actual CPU tiled v3 now reconstructs each material tile's same immutable
pre-first-pane base in 17px bounded halo, no full framebuffer. Exact dirty
halo dependency and seam evidence in [CPU backend](CpuBackend.md#actual-high-dpi-tiled-wgdlv3-material-halo):
2560×1440 60 native tiles, four material tiles, all320 pane pixels exact
against translated independent small CPU frame; actual 336,400B halo
scratch bound. This does not certify official typed GPU v3.
