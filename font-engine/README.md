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


## Dense CJK candidate stage (unqualified)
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

The separate fixed mask cache draft replaces linear source scan/Remove(0) with
fixed FIFO slots and ≤1024 open-address scalar buckets, backward-shift deletion,
unique reverse slot ownership, and checked packed keys scoped to the private
immutable face/default style+variation. It still returns owned copies; collisions
have a bounded probe count, no measured O(1), no allocation-free or latency claim.
Shape cache remains existing bounded FIFO. IndexedMaskCache and CjkCacheBench are
future actual native verification, not measured evidence. The existing historical
font-only and Mac offscreen receipts above do not qualify this new path.

Qualification only with exact released official v1.0.11, declared in adjacent
wang-toolchain.toml (maintainer gate until compiler-native enforcement). First
strict source check and pure LabelSegments/MaskIndex tests; then actual licensed
Noto Sans/Serif native examples CjkDenseLabel, IndexedMaskCache, CjkCacheBench.
CjkDenseLabel uses the dense inspector label at logical11–14px and 100/125/150/200%,
exact cold/repeat mask/metrics and direct CPU grayscale vs CPU atlas RGBA pixels.
No regional locl parity, visible GPU/CPU/WARP desktop, physical IME, allocation
measurement, or cross-platform font support claimed until independent actual gates.
No legacy version retry.
