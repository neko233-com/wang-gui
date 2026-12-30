# Typed custom font engine (independent optional stock0 package)

Install this reviewed same-repository child separately (not the pure
pinned Noto `font` package):

```toml
fontengine = { git_package = { origin = "https://github.com/neko233-com/wang-gui", branch = "main", subdir = "font-engine" } }
```

Pin the exact reviewed child commit. Requires the actual [Wang core stock0
font-only provider](https://github.com/neko233-com/wang-mig/blob/39880b125e12553bc15225dfc279e18118bbf984/docs/font-stock-provider.md)
(physical Apple arm64 native verified, compiler66f643d9). No raw pointer,
user C archive/tool, SDK, font discovery/download or silent system fallback.
VM/WBC font provider Unsupported; exact Apple Metal+Font has subsequent
actual typed AOT offscreen acceptance (below). Mixed font+secure, Windows/Linux
font provider and full onscreen renderer not admitted yet. The separate pure `font/`
package remains usable on its existing scope without this provider.

- `OpenFont(path, expectedRawSha256, faceIndex)` uses checked authorized
  held reader under current read grant, size12..32MiB, exact sequential
  windows≤1MiB, EOF and size check, close/abort on all failure paths, private
  provider handle. No full-file unbounded read or path-derived font lookup.
  Final digest is over immutable copied bytes, not an immutable path claim.
  `Ready()/Code()/Info()` explicit results; `Close(face)` returns checked
  status and invalidates only successfully closed owner. Info is a copied
  `FontInfo` (digest, face index/count, glyph count, units, metrics, format).
- `Face.Shape(text, physicalPpemQuarter, direction, scriptTag, language,
  features, hint)` returns `ShapedRun` / `ShapedGlyph` typed owned exact
  glyph IDs, UTF8 byte clusters, flags, missing glyph count and signed
  26.6 physical advances/offsets. ScriptTag("Latn"), ScriptTag("Hani"),
  DirectionLeftToRight/RightToLeft, explicitly admitted language. Features
  exact native 16-byte records (see core doc), `Bytes.New(0)` defaults.
  The caller owns segmentation, directional runs and line-breaking; no
  implicit whole-paragraph bidi or full context-sensitive fallback claim.
- `Face.Raster(glyphId,physicalPpemQuarter,phaseX,phaseY,hint)` returns owned
  `GlyphMask`: dimensions, signed baseline offsets, advance Q6, alpha bytes,
  exact digest/face/glyph/size/phase/mode identity. HintNativeNormal default,
  HintAutoNormal/AutoLight/Unhinted explicit. Physical quarter ppem and
  phase (right/down), `PhysicalPpemQuarter(logicalPixels,dpiPercent)` and
  `PositionFromQ6` helpers. Sum actual Q6 pen advances and signed offsets
  before quantizing final glyph origin; Y offsets in shaped runs are up,
  screen Y down. Do not stretch old cached bitmaps. Actual provider supports
  TTF/TTC/CFF scoped, this facade actual original two TTFs; other formats and
  variation/color modes explicitly unsupported by current provider.
- `OpenCachedFont(path,pin,faceIndex,maskEntryCap,maskByteCap)` owns a private
  face, mask FIFO ≤512 entries/2MiB resident alpha and shape FIFO≤64 runs/
  8192 stored glyphs (+ bounded text/feature metadata). Mask key exact face
  identity + glyph ID + physical quarter ppem + phase + hint. Shape key
  exact face + text/script/language/direction/features/ppem/hint. Input
  default style/variation only; future supported axes/style must key too.
  `Raster`/`Shape` return independent copied records on hit and miss;
  malformed result never cached. `Stats()` actual entries/alpha/glyph
  counters/peaks/hits/misses/eviction, not RSS. `CloseCache` closes exact
  owned face then clears resident data. No cross-face filename-based key.
- `ShapeWithFallback(primaryCache,explicitFallbackCache,...)` shapes one
  certified run on primary; only a successful result containing missing
  glyphs can try the explicitly declared second face. Whole run re-shaped;
  return FaceChoice0/1 + exact Run digest/face, or explicit MissingGlyph/
  underlying error. No glyph mixing without shaping context, no automatic
  OS fallback. Complex per-cluster fallback and variable/color fonts remain
  separate production gates.
- Custom font switching: create and validate candidate independently, retain
  old face/cache until renderer's actual new atlas/frame generation accepted,
  discard unsuccessful candidate. This package does not claim renderer
  acceptance or automatically close old shared frame resources. Use immutable
  renderer atlas/texture generation IDs and retire only when old frame refs
  release (CPU/Metal/D3D12 separate). No caller bool can grant provider owner
  authority. Keep actual rendered frame commit in renderer, not font status.

## Exact actual scope

`examples/ActualCustomFont.wang` runs from the repository root, existing
original licensed fonts `fonts/NotoSansSC-Regular.ttf` SHA
`d45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16`
(10,559,284B) and `fonts/NotoSerifSC-Regular.ttf` SHA
`c358a69de3df5f423a8946a7b03e3126fb6ba116f1130a463455b4e39e1f0742`
(14,807,636B); preserve [original OFL notices](../fonts/README.md), no font
redistribution. Physical Apple arm64 exact compiler
`66f643d9e8a0f6449a9965459c538d1dc9e08b9457c0ca366a8f54a3fe899721`,
explicit stock0, fresh HOME/empty PATH. Native artifact
`f5dc7fe3deb3d2a1da66789efcb9c2163572a11ac1de9348916edf3ad0164887`,
only OS libc++/libSystem; independent actual core provider exact source.

Actual hint grayscale 中 physical12.5px quarter x-phase1 mask SHA Sans
`950489d5c5b1939289c58259ca9dc80f86216492ef590066e36279da60ab9220`,
Serif `4e8fa64f4ae9a5070a588c52bad8a1028d083035d9469c4e71dc621916cb498b`.
Explicit actual supplementary Han U+25AD7 missing in Serif, chosen declared
Sans fallback1 glyph30105; U+10FFFF absent both → MissingGlyph. Caller
mutation of returned cached glyph/mask does not alter resident copy;
physical-size/phase/hint rekey and eviction, invalid full wrong SHA candidate
leaves both existing faces/masks intact, old close invalidates only its own
face. Actual device/invalid-cap tests VM/native2/2. No rendered frame is
claimed in this test.

One bounded measured native run: open two exact held fonts93,943µs; cold
Latin+combining run150µs; 50 warm copied shaped-run hits43µs aggregate
(checksum10,150); cold mask6µs; 200 warm copied mask hits21µs aggregate
(checksum64,800). Timer resolution/small workload, no extrapolation to
frame FPS, atlas uploads/batch or process-wide RSS. For actual small glyph
reference comparisons and engine provenance see [provider design](../font/ProviderDesign.md).

## Exact explicit fallback and combining receipt

`examples/ActualFallbackClusters.wang` strict ownership0 and actual stock0
exit0, consolidated compiler `b0b70e536c15cfb93a9718e68f0fd65470ee0edc696f9b744ae5f0246e9d0c5e`,
signed artifact `f4ad9f0c7cef4ceaf37b85c7fa303e7121c05b9ad8151b7f7eb44bc16cf663bc`,
fresh HOME/empty PATH, original Serif/Sans pins above, 12px native-normal.

| UTF-8 byte cluster | Serif primary glyph | Whole-run Sans fallback glyph | Advance Q6 |
|---:|---:|---:|---:|
| 0 | 28253 | 28243 | 768 |
| 3 | 28273 | 28263 | 768 |
| 6 | 0 (missing) | 30105 | 768 |
| 10 | 21287 | 21264 | 768 |
| 13 | 15403 | 15377 | 768 |

For `骨骼𥫗网格`, explicit second font re-shapes the **whole** certified run
(FaceChoice1, exact Sans digest); even nonmissing glyph IDs change. No
automatic per-grapheme segmentation, system substitution or universal
fallback claim. Caller-declared segmented layout is separate. Combining
`Áö` actual Sans gives glyph126/cluster0/advance448Q6 and
glyph179/cluster3/advance512Q6, zero offsets and missing glyphs.

[Core’s consolidated provider](https://github.com/neko233-com/wang-mig/blob/3f3aa8251f4b3e7d12450ec7fe82bc0de60fe297/docs/font-stock-provider.md) passed actual `GuiFontProbe.wang` both
licensed faces -> hinted grayscale 中 -> Metal texture -> exact all 32x32
RGBA pixels, old face closed/source cleared, invalid frame preserved old
image, new frame exact, stale old texture rejected preserving latest image.
Signed artifact `5c9a52a0a228c7d9b315838d6b4b4e1502b528d4bece650b00340b4aecb4c8fd`,
GUI+Font template `902799f970ef9851662ab5e663a931009a3f98d32d5043906808dfd931db041d`.
Scoped Apple offscreen typed AOT, not full VM GUI, onscreen renderer, other
targets, all Unicode shaping or general FPS throughput.


## Dense CJK layout and cache — qualified Apple arm64 stock0 subset
The new LabelSegments / LabelLayout / LabelAtlas path is a conservative one-line LTR
Han/Latin/common-punctuation cohort (explicit zh-cn / zh-tw and en). Exact UTF-8 byte
ranges and paired UTF-8/UTF-16 caret stops support admitted Han scalars and Latin
combining marks; do not confuse the stops with general grapheme, directional
paragraph, or HarfBuzz glyph-cluster editing. Unknown scalars, unsupported combining,
emoji/variation and newline refuse. Observe full IME transaction ownership separately.

PrepareLabel uses existing checked Face/CachedFont, explicit whole-run fallback,
Q6 physical pen and quarter-phase hinted glyph masks; space retains advance even
with an empty mask. Candidate-local exact face/glyph/phase mask deduplication, max
1024 glyphs / 2 MiB alpha, no stretching or OS font substitution. LabelAtlas uses
existing 1px padded exact physical Atlas and WGDL/v2 nearest texture batches in
original face order, max two faces × four 512² pages. Candidate data is independently
owned; caller may not modify the accepted renderer resources. Actual native/tiled
renderer generation commit and resource retirement remain the app's responsibility.

The fixed mask cache replaces linear source scan/Remove(0) with
fixed FIFO slots and ≤1024 open-address scalar buckets, backward-shift deletion,
unique reverse slot ownership, and checked packed keys scoped to the private
immutable face/default style+variation. It still returns owned copies; collisions
have a bounded probe count, no measured O(1), no allocation-free or latency claim.
Shape cache remains existing bounded FIFO. The new indexed cache and dense-label
path have the exact independent scoped actual qualification below.

### Official v1.0.11 actual qualification

Apple arm64, fresh isolated HOME, empty PATH, CWANG=0, no external C toolchain.
[Wang scoped stable release v1.0.11](https://github.com/neko233-com/wang-mig/releases/tag/v1.0.11),
source `4491d07a67493b749f6df4d2ac8d5968e13a9c49`; target receipt SHA256
`7515e74d6a7ef41d7eb8e1fe5eaf632147aa6381407702826cabdab5a163d860`
and compiler SHA256
`da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`.
The native provider remains experimental; this is a scoped package proof,
not full GUI/global language qualification.

Source baseline `2f85d7000f7e233130722de5b2d52d46df5cebe3` (unchanged
font engine, layout, index, atlas and fixtures), plus only the benchmark
readonly-borrow correction in this checkpoint. Actual strict ownership
diagnostics 0 in Device, LabelSegments, MaskIndex, CjkDenseLabel,
IndexedMaskCache and corrected CjkCacheBench. Pure VM 8/8 (2 Device,
4 segmentation/caret boundaries, 2 collision/recycle); native 3/3 exact
examples. All use the original two licensed Noto face pins above.

CjkDenseLabel: actual 16 size/DPI combinations (logical 11–14px at
100/125/150/200%) each compare all **245,760 RGBA bytes** from direct CPU hinted
grayscale masks vs CPU texture atlas, and compare cold/repeat masks, metrics
and pixels. Each label emitted 19 glyphs/11 unique nonempty mask records.
Physical quarter ppem 44–112, per-label alpha 1,279–6,942 bytes.
Supplementary Han fallback, whitespace advance, bounded alpha refusal,
unsupported emoji and missing-glyph refusal also passed. Example at logical
12px / 150%: exact RGBA SHA256
`ffdd1d76234bb6d63433e03eff07388349f630f3c780416aa6d5e5ab96b8a3e7`.
Actual single repeated-label preparations 8–13 µs in this run;
mask hits 195/misses 193, resident alpha 51,545 bytes. No fixed latency
guarantee or old/new A/B comparison.

IndexedMaskCache: exact FIFO eviction/reinsert, copy survival after eviction,
invalid phase, invalid candidate pin, independent face identity, byte-budget
bypass and close rejection passed, no resident size lie.

Corrected CjkCacheBench (source SHA256
`e8cbd78247857b40491fa5707b530be544b4563a88917563f57f4a8445d22d04`):
64 measured batches of 16 repeated labels after warmup for each capacity.

| Capacity | cold µs | batch p50 µs | p95 µs | p99 µs | warm hits/misses | resident alpha high water |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 1706 | 122 | 135 | 159 | 12288 / 0 | 2965 B |
| 512 | 1508 | 138 | 260 | 467 | 12288 / 0 | 2965 B |

Checksum 17,711,104 in both runs. These are bounded actual local batch timings,
not allocation, RSS, sustained FPS, desktop or hardware latency measurements.

Native binaries SHA256: IndexedMaskCache
`f0a2112997b9faef309520dd0fc6b5da91e22121435be0988a18f41043284a7d`;
CjkDenseLabel
`6f3f282972dce6bb2814387b53f8428c85c9f0398554a9948e63bdd77cdd03b7`;
CjkCacheBench
`ef31d104d3ca43c0ebeefb27dc8a6288ea656c054b61d120abd44d98f12b396f`.
Dense raw stdout SHA256 `6f64bb2cf9cf6a6f9193871dfc0a5789049eea625eebf770c2ae950f8af9d11f`;
benchmark stdout SHA256 `e0a55479ed350f7c50ad3f8e3fc1b1888adac7be98a6839b1853a4796b4ab170`.

No regional locl parity, visible GPU/CPU/WARP desktop, physical IME, allocation
measurement, or cross-platform font support claimed until independent actual gates.
Use the exact declared adjacent wang-toolchain.toml; no legacy version retry.

## Destination-scale typography and actual zoom proof

`DestinationPpemQuarter(logicalQ6, dpiPercent, zoomPercent)` computes one
checked rational physical quarter-pixel size (ties upward) before shaping
or rasterization. `PrepareScaledLabel` uses the same layout evaluator,
exact face/glyph/quarter-phase cache and physical atlas as `PrepareLabel`.
Pass the pen and baseline in physical Q6. Never magnify an old low-resolution
mask; rerasterize for the actual destination ppem or refuse. The current
typed provider admits physical 8..64px, DPI 100..400%, zoom 25..800%, and
logical font size 8..64px. Combinations outside physical bounds refuse
without publishing a layout. This is not unlimited bitmap zoom.

`FaceLineMetrics` and `CombinedLineMetrics` calculate outward-rounded
design-unit ascent, descent and line height in Q6, with an explicit maximum
of the two admitted face metrics and ascent+descent. These are baseline
planning metrics, not a guarantee every possible outline fits its design box.

Actual official Wang 1.0.11 Apple arm64 / stock0 native fixture, same exact
licensed Noto Sans/Serif above. Strict ownership 0 for Device and dense
example, source VM Device 3/3. All 16 historical dense DPI/size cases rerun
with exact prior RGBA hashes, plus six actual destinations for mixed label
`AV 骨é` at logical8px, DPI100%. The direct provider oracle re-shapes each
explicit run without cache and verifies glyph IDs, source byte clusters,
quarter-phase, offsets, advances and alpha bytes; CPU atlas output equals
direct mask CPU pixels (245,760 bytes each), including original ordering.

| Zoom | Physical quarter ppem | RGBA SHA256 |
|---:|---:|---|
| 100% | 32 | `864892e5128d906a51403069e7b6e1aab583607be7a2110b0a46acd055d6b5ac` |
| 125% | 40 | `7a73ff7ce6fcf8533880d3ef8d7d3354e34346693b690205a43bd85a759f4e73` |
| 150% | 48 | `025d94cca3e0be4e43349703c2e308dbcb0314272261dfc2232a01f22ed66ee4` |
| 200% | 64 | `2af5303cd7bc268ae386facc92c331268ea1e8b395f4858291b0a2923161c24c` |
| 400% | 128 | `bb1d92e3c98cf052b8d7d44f180ee19388c492aeb857dd0721b20b63cf531d74` |
| 800% | 256 | `03d76da10b0dd39cc634e034dc62facdf6f61a3776c4e836a6df201b84e3aa51` |

At logical12px x 800% the desired physical96px is explicitly unsupported;
no lower-resolution substitute. Whitespace, fallback and missing controls
remain. Actual combined old+new example: 225 mask hits, 223 misses, 63,469 B
resident alpha and 35 shape hits. Raw stdout SHA256
`09f3a410b534c2e7340fb32c62ca70c7799d2fdfe344172c20e7e0ea5d9d045b`.
This is exact scoped CPU/provider evidence rather than subjective display
quality, general Unicode shaping, full vector-outline/MSDF, physical
GPU/desktop, input, cross-platform or unlimited-scale qualification.

## Bounded destination glyph regions (pure planning only)

`GlyphRegions.Plan` intersects signed half-open physical ink and viewport
bounds before publication. The plan is a scalar descriptor, not a whole mask
or a retained tile array. `RegionAt` computes any row-major tile in bounded
constant-count arithmetic. Regions are anchored to the glyph ink origin at
128px boundaries and clipped to the exact visible area, with at most 64
regions, ink extent 1024x1024, and caller-specified region/pixel budgets.
A fully clipped glyph yields an empty plan; forged plans are rechecked before
index arithmetic, not treated as source or renderer authority.

`TileKey` distinguishes clipped local crop bounds. Full tiles retain the same
key when only the surrounding viewport clipping changes. `RasterKey` encodes
glyph, candidate physical quarter-ppem, phase and hint; a future provider
cache must also bind the exact immutable font content, face index and
generation, with default variation/style identity. Keys are candidate
identities, not authority to invoke the renderer. The current actual typed
font provider still refuses physical ppem beyond 64px. No outline, region
raster, interpolation or bitmap zoom is implemented by this pure module.

Actual Apple arm64 official Wang 1.0.11 stock0 strict0 (12 functions, 2
modules); 3/3 each source VM, WBC and native. Synthetic 96px planning and
257x129 clip witness produce exact signed geometry, 4 nonoverlapping regions
and 30,381 visible pixels; full tile reuse, clipped edge-key distinction,
1024-square/64-region upper boundary, invalid max int coordinate, forged
plan and raster-key limit refuse correctly. These are geometry and cache
identity checks only, not larger font masks/quality, performance timing,
visible GPU or other target acceptance.

## WFO1 outline wire decoder (pure candidate format)

`OutlineWire.DecodeOutline(raw,digest,faceIndex,glyph,units)` checks the
proposed canonical WFO1 80-byte header and exact 28-byte records, expected
immutable identity, signed design-unit control box, flags, max128 contours
and max4608 commands, exact Move/Line/Quadratic/Cubic/Close sequencing,
coordinate containment and zero unused pairs. Empty outline is distinct
from missing glyph. Degenerate contours are retained; the decoder validates
containment, not independent reconstruction of the original FreeType
control point extrema, tight curve/ink bounds or provider authentication.
It publishes one owned private byte copy; `CommandAt` returns scalar records
and refuses stale/out-of-range indices, no mutable provider wire escapes.
No vector rasterization or whole-glyph mask is implemented here.

Official Wang 1.0.11 Apple ARM64 CWANG=0 pure scope: strict ownership zero
(15 functions, two modules), 3/3 each VM, WBC and native. Independent
synthetic signed quadratic/CFF cubic/empty wire and malformed identity,
extent, reserved field, command, containment and closure controls; one
owned copy survives mutation of original input. Native `Sys.FontFaceOutline`
is not in released 1.0.11. This pure decoder is compatible with the proposed
format but does not claim actual provider availability, vector/region
rendering, larger raster or final editor quality.

## Mixed editor row at the released raster boundary

Actual official Wang 1.0.11 Apple ARM64 CWANG=0: strict ownership 0,
native fixture passes the prior 16 dense samples and six zoom ratios,
plus a clipped 640x96 mixed Chinese/English inspector row. Logical 12px,
DPI 200%, zoom 260% gives requested 62.4px and exact quantized 62.5px
(quarter-ppem 250). Direct uncached glyph reference and atlas CPU crop
are byte-identical, RGBA SHA256
`6495f43958fd2acbe6f9b0eeb14443f73014c2367180f935c0e328265de34654`.
The independent reference iterates visible alpha pixels directly with integer
code-value blending, not draw commands. Zoom 270% (64.8px, would quantize
to 64.75px) and 400% (96px) refuse before cache counters/bytes change.
The size/zoom boundary test passes source VM 3/3; no stretch, raised
command budget, physical editor/framebuffer, GPU or >64px support claim.

## Proposed WFR1 owned tile wire (pure parser)

`RegionWire.DecodeRegion(raw, request)` validates the exact 108-byte
header and bounded alpha extent, digest/face/glyph/ppem/phase/hint/crop
identity, signed conservative control rectangle and advances. Nonzero
alpha outside that rectangle refuses. A detached private alpha copy is
exposed only through scalar sampling or an owned copy. `SameRegionMetrics`
compares identity and control/advance metrics across distinct crops,
not tile authenticity or pixel equality. Synthetic 96px tile records
test signed crop, adjacent metrics, mutation isolation and malformed
extent/identity/reserved/foreign ink. Official Wang 1.0.11 Apple ARM64
strict 0 and 3/3 each VM/WBC/native; these are pure synthetic parser tests,
not a released native WFR1 provider, high-zoom shaping/rendering or
physical editor qualification. Current provider remains 8..64px.
