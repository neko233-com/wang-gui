# Official stock0 font engine (historical design and independent proof)

Follow-up: core [39880b12](https://github.com/neko233-com/wang-mig/blob/39880b125e12553bc15225dfc279e18118bbf984/docs/font-stock-provider.md) now ships actual typed Apple arm64 font-only stock0. The implementation uses exact derived thread owner, bounded sequential upload, tighter HB/custom allocator, verified native CFF/TTF and direct TTC. Its current API/remaining limitations are recorded in the core doc and [optional pure GUI wrapper](../font-engine/README.md); the proposal below is historical where superseded. Subsequent exact Apple GUI+Font typed AOT offscreen custom Sans/Serif mask-to-Metal frame switch and explicit fallback receipt: [font-engine/README.md](../font-engine/README.md). Full onscreen GUI, actual VM font and other targets remain separate.

## Exact independently executed maintainer feasibility

The intended engine is compiler-owned FreeType 2.15.0 + HarfBuzz 15.2.0
from official source releases, no system font search or user toolchain.
An isolated Apple arm64 maintainer prototype built the actual minimal static
libraries from these exact verified source archives:

| input | official integrity |
|---|---|
| [FreeType 2.15.0 source](https://download.savannah.gnu.org/releases/freetype/freetype-2.15.0.tar.xz) | `93cd47eb719c325107f2d3cf087d06299e944c3b48a40b55537302304dea1dd5` (matches [official project SHA-256](https://sourceforge.net/projects/freetype/files/freetype2/2.15.0/freetype-2.15.0.tar.xz/download)); maintainer SHA1 `1cddd9a66c8ce2972c20890c07b7a75231c21787`; detached issuer E30674707856409FF1948010BE6C3AAC63AD8E3F inspected, signature not independently verified |
| [HarfBuzz 15.2.0 source](https://github.com/harfbuzz/harfbuzz/releases/download/15.2.0/harfbuzz-15.2.0.tar.xz) | [official release asset digest](https://api.github.com/repos/harfbuzz/harfbuzz/releases/tags/15.2.0) `e2ec49090744383cdbe7df808c1cedaafba06a97be8dc4211fe546ba585f12cb`, 20,761,992 bytes |

Verified source-only extraction omitted upstream test/perf bulk. Release-time
Apple clang21.0.0/arm64 minimum macOS12 declaration (not physical12 proof),
CMake4.5.2/Ninja1.13.2, `-O2 -g0` canonical prefix mapping, one worker.
FreeType external ZLIB/BZIP2/PNG/Brotli/HVF, file stream support and dynamic
HarfBuzz disabled; restrict internal LZW/ZLIB/Mac font resource/SVG and module
registration to TT, CFF, SFNT, autofit, PS auxiliary/hints/names, grayscale/
monochrome renderer. Exact original/restricted source hashes of
`ftoption.h`: `2115ceb051433d1596a63649923ace29441debd9f10de43c4c61259fc7b81384`
/ `9d1a44111c66736ac3cba9ae98d5f30cca95753dfd5b605024943672e6280e24`;
`ftmodule.h`: `f695657e4a8b02427296414d144d9dafc5b073538718d5e0c4290ba9d318c579`
/ `f7161fc43a39175c4f2353c743cf2d6fc194220675b5090aef1b353b37edb3b9`.
First FreeType bootstrap static without HB, HarfBuzz static with exact
bootstrap FT, then final FT with exact static HB autohinter/OT support.
HarfBuzz CoreText/GLib/Graphite2/ICU/Cairo/GObject/introspection, utilities,
subset/vector/GPU/raster extensions disabled. Font parsing is explicitly
from provisioned memory bytes, never OS font families. Final static
FreeType archive `7e60da25e8a3662dfc535628a9f48833c286c1ac772613ac7ecfe132bf2dc609`,
HarfBuzz `c9ceea2e3fd5a997bba50c4e9cea3a759879e89c4cb90211e1c8ac497d14fb7c`.
Actual 1.9MiB standalone prototype Mach-O
`7425db806add308cda51a59646821ca03cfa80988aeef64499e3697364d72b1f`,
only OS libSystem and libc++ imports, no third-party dylib, Homebrew/private
source paths, CoreText/HVF/Graphite/GLib dependency. Repeat link using same
canonical basename byte-identical; independent strict signature verify.
One source compilation, not yet independently repeated source compilation.
No binaries or native source bridge redistributed in this GUI repository.
Earlier system-installed dynamic reference was maintainer-only; actual
source-built static result below is separate.

Actual two existing public OFL font inputs, Sans
`d45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16`,
Serif `c358a69de3df5f423a8946a7b03e3126fb6ba116f1130a463455b4e39e1f0742`:
explicit same-byte digest/face selection, invalid digest, invalid face and
malformed byte rejection; candidate switched only after successful parse;
old retained reference continues exact previous grayscale coverage after
new active face. Latin combining run `Il1 AV To Á` and Han run
`资源管理器 骨骼网格` shaped via explicitly selected OT, script/language/LTR.
Distinct Latin record hashes Sans `b396b269783a365cb87fa7adcf894d419ec5d6a29ad522df049e90eeb946022a`,
Serif `169edc8bef79604c1a6584d42822ca4ff07befb9f7c7e8ea02dc59cc70dfbd10`;
Han Sans `44bed4670e445456e8f82fc92fd06fea15d6eff032ffbe4f39a2e328bf7bf598`,
Serif `08f4a2d6c87cf1ae7533922a31863081d3ccbab5ab597779f9bdd31c19556271`.
Actual U+F900 absent in Serif, present in explicit Sans fallback and shaped
with Sans (no system lookup). Source-built hinted 中12.5 physical px,
quarter x phase: Sans mask SHA `950489d5c5b1939289c58259ca9dc80f86216492ef590066e36279da60ab9220`,
Serif `4e8fa64f4ae9a5070a588c52bad8a1028d083035d9469c4e71dc621916cb498b`.
Temporary test-only TTC constructed from these same licensed original
tables, 25,366,940 bytes, SHA `0f53c5803b8aa0ba0d4e10934892159c7c2b132e50083181dd58952289c0bd96`;
faces0/1 reproduce exact corresponding masks, invalid face2 rejected.
No collection or derivative font redistributed. OTF/CFF build module is
present; real OTF/variable-font fixture not yet verified.

Hint comparison (actual Sans source-built native normal = forced auto-normal
on these glyphs, auto-light differs): at14px I unhinted fully covered0 vs
normal11, H0→22, 中0→37, 骨4→8. At10/12 some thin/dense glyphs retain zero
fully covered pixels, and light differs; not a blanket contrast/quality
superiority. First available mode NativeNormal, explicit alternatives
AutoNormal/AutoLight/Unhinted. No LCD/subpixel-color assumption. Exact
HarfBuzz/FT output matches the prior independent reference for tested
cases. The prototype has custom per-face FT heap accounting (peak
209,989/154,392 bytes excluding explicit source bytes, HB heap and runtime);
this is not a full process memory bound. Do not confuse native engine
feasibility with a Wang stock0 provider or user GUI acceptance.

License custody for eventual compiler release: FreeType License (FTL,
explicit project attribution in product documentation), original license
selector, embedded compatible X11/fthash and Old MIT portions; HarfBuzz Old
MIT, `src/ms-use/COPYING`, Unicode generated data license V3. Exact notices
FTL `5a5ee54c5001bbad1cdc1a57cc3dd4c42199b2da09d39c7ee41fab002d02967f`,
FT selector `bd36c8b474855fa294c2ec5c184544478ef3720aad37d65a6296a4f264fd2d3b`,
HB COPYING `ba8f810f2455c2f08e2d56bb49b72f37fcf68f1f4fade38977cfd7372050ad64`,
MS USE `c2cfccb812fe482101a8f04597dfc5a9991a6b2748266c47ac91b6a5aae15383`,
[Unicode license V3](https://www.unicode.org/license.txt)
`e7a93b009565cfce55919a381437ac4db883e9da2126fa28b91d12732bc53d96`.
Final asset requires exact full notice text including relevant embedded
source-specific notices and reproducible independent source rebuild,
verified asset/source/ABI hashes. Original OFL font licenses separate.

## Proposed checked typed host contract (names subject to core admission)

Only compiler-owned `CWANG=0` provider with exact target/asset/source/notice/
physical ABI manifest. No user C archive, Ptr, SDK or system font lookup.
No native code in this pure Wang GUI package. Initial Apple ARM64 native
text-only profile usable by pure CPU renderer; then exact verified font+Metal
union, Windows font+D3D12/WARP, Linux x64 and secure mixes separately. No
arbitrary provider-prefix authority or unsupported profile fallback.
Default ordinary assets unchanged; do not multiply arbitrary combinations.

- `FontFaceBegin(byteCount:int64, expectedSha256:string, faceIndex:int32)`
  returns an opaque upload capability. Exact lowercase raw-byte SHA-256,
  12 bytes..32MiB, face index0..63; ≤4 combined live uploads/faces and
  aggregate font bytes≤64MiB. No caller-supplied owner authority. Native
  internal thread/session owner plus tagged monotonic generation and
  unpredictable token component; current owner/stale/forged/overflow/
  wrong-mode rejection. `FontFaceAppend(upload:int64, offset:int64,
  data:bytes)` copies one exact sequential chunk≤1MiB into owned buffer;
  no holes, out-of-order/replay, length growth or caller buffer alias.
  `FontFaceFinish(upload)` consumes upload after exact complete length,
  raw SHA256 over owned bytes, strict sfnt magic/face bounds and parser/
  Unicode-charmap admission. Transfers immutable buffer into FT memory
  face without a second huge copy. Failure discards upload; `Abort` closes
  unfinished upload, `Close` closes face; close/terminal failure always
  releases exact resources, no reopen. Initial TTF/TTC and OTF/CFF
  candidate allowed only after each actual format fixture; WOFF/WOFF2,
  SVG/color bitmap, OS resource fonts, unverified variation/named instance,
  unsupported style explicitly refuse. No magic guess or extension policy.
- Pure Wang caller opens checked held reader for explicit authorized file,
  obtains bounded initial size, appends ≤1MiB windows under current read
  grant, validates length/EOF, closes on all paths. Provider never accepts
  filesystem path. Exact digest validates final owned bytes, NOT an immutable
  path snapshot before finish; root/permission revoke or changed bytes
  abort. No all-font `Fs.ReadBytes` over cap or hex-doubled buffer.
- `FontFaceInfo(face)` returns bounded owned canonical intrinsic metrics
  record, exact glyph/face index/count/units/em/ascender/descender/line gap,
  digest and actual format/capability flags, not arbitrary font names as
  trusted UI. Variation axes/style only when actual supported typed API.
- `FontFaceShape(face, physicalPpemQuarter, direction, scriptTag,
  language, featureRecords, text, hintMode)` returns bounded owned `WFS1`
  little-endian header (magic/count/recordSize=28/flags/input UTF8 bytes)
  and records `{glyphId:u32, clusterByteOffset:u32, flags:u32,
  xAdvanceQ6:i32,yAdvanceQ6:i32,xOffsetQ6:i32,yOffsetQ6:i32}`.
  UTF8 valid, ≤4096 bytes/1024 scalars, explicit script/language/direction,
  ≤16 declared features with valid byte-aligned ranges, ≤1024 output
  glyphs, checked monotone grapheme-cluster boundaries/order according to
  direction. Glyph0 explicit missing, never invisible substitution. No
  unchecked shaped span or overflow. Initial explicit script runs; the
  caller owns segmentation/bidi/line break/fallback policy. Only certified
  whole-run/single-scalar fallback initially; complex cluster/context
  fallback, bidi and full Unicode line breaking need independent gates.
- `FontFaceRaster(face, glyphId, physicalPpemQuarter, phaseX, phaseY,
  hintMode)` returns owned `WFM1` (magic, u16 width/height, i32 baseline
  offsets X/Y and advance Q6 X/Y, u32 byte count, exact grayscale bytes).
  Device quarter ppem32..256, x right/y down phases0..3, ≤128² mask and
  exact stride/extent checks. NativeNormal default, AutoNormal/AutoLight/
  Unhinted explicit; grayscale only, no implicit bitmap upsampling,
  platform raster or LCD. Whitespace exact empty mask, nonempty unsupported
  mode/format fails without sample output.
- Native parser/shape/raster budgets: bounded single-owner registry, exact
  heap caps for font bytes + FT custom allocator and HB supported
  `HB_CUSTOM_MALLOC` aggregate accounting; native thread lifecycle cleanup,
  no unbounded worker. Existing HB default internal expansion/work bounds
  are too large for this API: configure tighter reviewed compile-time
  `HB_BUFFER_MAX_LEN_*` / `HB_BUFFER_MAX_OPS_*` (initial candidate e.g.
  max scalar1024, len factor8/min1024/default8192, ops factor8192/min524288/
  default8388608), verify actual malformed/expansion/allocator-limit tests,
  require both shape success and `hb_buffer_allocation_successful` before
  output. Those tighter caps/custom HB allocator not in current prototype;
  no claim of arbitrary malicious-font time or total memory signoff. FT
  interpreter/native renderer resource bounds and unsupported outline types
  targeted separately. VM/WBC and non-admitted native target fail closed
  until independently implemented; no hidden fallback.

## GUI/atlas generation and user font switch

Key glyph mask by exact content SHA + face index + glyph ID + physical
quarter ppem/phase + hint mode + approved variation coordinates/style.
Shaped run key additionally declared text/script/language/direction/
features/fallback chain. Physical DPI change rekeys and rerasterizes, not
bitmap scaling; identical physical key may reuse exact bytes. Font set
candidate and explicit ordered fallback faces validated completely before
an immutable new generation. CPU/Metal/WARP renderer atlas texture IDs are
separate from native font face handles. Prepare candidate bounded atlas
and batched exact alpha glyph quads, submit matching generation, commit
new active font only after frame acceptance; failure leaves old font/
active frame intact. Old generation and texture refs stay alive until
all old active/pending/inflight frames release; close exact old face/cache/
texture only then. No caller-supplied success flags or arbitrary owner ID
as authority, no stale generation reuse. Actual custom font switch with
CPU/no GPU and Metal/D3D12/WARP scope gates separate, plus same-size DPI
specimens and cold/warm parse/layout/raster/miss/upload/batch metrics.
