# Wang-owned pinned TrueType glyphs

Independent pure Wang typed subpackage:
    Font = { git_package = { origin = "https://github.com/neko233-com/wang-gui", branch = "main", subdir = "font" } }
Provision exact reviewed named commit. Caller explicitly supplies an authorized
path to the existing publicly bundled OFL NotoSansSC-Regular.ttf, not a
system font family or arbitrary download. Preserve the existing
[font and license notice](../fonts/README.md) and
[OFL text](../fonts/OFL-NotoSansSC.txt) in distribution. No new font files
or derivative binary published here.

OpenNotoSansSC requires exact original static TrueType font, size 10,559,284
bytes, full SHA-256 d45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16
independently verified against existing notice. The embedded 41 SHA-256
block digests were derived by streaming that exact licensed file.
One held no-follow reader verifies all 41 SHA-256 block pins on admission.
Every subsequent cache miss checks the exact read length and the digest
again using the typed byte-stream SHA-256 API. The verified bytes stay
private to that Face. Pages 0 and 1 cover the directory, hmtx and loca of
this exact font. Five FIFO slots hold other pages. The seven 256 KiB pages
retain at most 1,835,008 bytes. The separate cmap and lazy GPOS tables use
17,699 and 41,080 bytes respectively. Scalar metrics and loca entries are
read directly on page hits. Cross-page reads join only the requested
window, capped at 256 KiB. No whole-font buffer or path reopen is needed.

`Face.PageStatus()` returns counters for resident pages, their bytes,
successful page verifications, cache hits and evictions. It exposes no
file handle, pins or page data. A held descriptor does not freeze external
file changes. Previously verified pages remain immutable to callers and
new reads fail closed on a mismatch. Call `Close()` to drop the resident
pages, tables and held reader. Failed or closed faces cannot supply glyphs.

### Windows x64 page regression

From the repository root, use the pinned Wang 1.0.11 and original OFL font.

```powershell
$env:CWANG = '0'
$w = & ./scripts/resolve-wang.ps1
& $w check font
& $w test font/tests --strict -j 1
& $w test font/tests --strict --native -j 1
& $w build font/tests/PageWorkload.wang -o build/Pages --mode server --no-plugins
& ./build/Pages/wang-gui-font.exe
```

The focused suite passed 10/10 in the VM and 10/10 natively. It exercises
the exact A and 中 mask hashes, glyph 9620 crossing pages 12 and 13, mutation
of a returned outline, eviction and revalidation, wrong-size input and close.
The repository source boundary passed 9/9 in each mode.

On Windows x64 with Wang SHA-256
`8f8adccfaf6247f1e721398d661f41ace7775c055b944ca0f88915602d89016b`,
the same native workload ran three times per version, alternating the
single-page implementation from `c33e8b2` and this implementation. Each
process opened one face and ran three passes of kerned layout, metrics
and outline reads on `Il1 AV To 资源管理器 骨骼网格`, 60 glyph occurrences
with checksum 42840. Medians were measured with one CPU affinity and
below-normal priority.

| Measurement | Single page | Seven pages |
|---|---:|---:|
| Open and verify | 79,779 µs | 40,756 µs |
| Layout, metrics and outlines | 307,485 µs | 20,207 µs |
| Observed peak process working set | 300.43 MiB | 52.43 MiB |

The working set was sampled from Windows `PeakWorkingSet64` while each
process was live, so brief peaks at exit can be missed. These figures cover
the focused workload only. Full application frames, GPU memory and atlas
uploads require separate measurements.

## Scope

- Exact TrueType sfnt directory/required table bounds and nonoverlap, head/
  maxp/hhea, hmtx advance/bearing, loca short/long, cmap4 and cmap12 Unicode
  table validation and lookup. Prefer format12, else4, no guessing unknown
  glyphs. Metrics expose glyph ID, advance and left bearing in font units,
  units/em, ascender/descender/line gap.
- MeasureScalars sums simple explicit scalar advances, limited to ≤256
  scalars/1024 UTF-8 bytes and ASCII graphic/space plus basic CJK
  Unified and CJK punctuation. Not full shaping, kerning, ligatures,
  bidi, emoji, combining marks, variation selectors or script fallback.
- Simple glyph outlines parse endpoints, repeat flags, signed delta
  coordinates/short values and bounded instructions (unhinted), reject
  invalid/truncated data, composite outlines/over-limit geometry, unknown
  reserved flags. Deterministic own raster: quadratic implied midpoints
  and 8 subdivisions in fixed 1/64 font units, nonzero winding, 4×4
  integer supersample, coverage alpha; ppem 8..64, masks ≤128×128,
  max128 contours/4096 points/8192 edges and explicit 20M edge-sample
  work bound. Whitespace is successful empty mask; baseline offsets are
  signed screen pixels. No hinting or exact system-raster pixel match.
- Actual typed GPU texture atlas/cache/placement and richer shaping are
  subsequent work. This independent module only yields metrics, outline
  and owned coverage bytes.

## Actual acceptance

Focused simple parser/raster tests VM/native3/3 (stock Apple arm64,
compiler f53016a392856729590194a02263f88c58ca3fbe30e0b8d2163335134beb3e18);
actual licensed pinned font VM and Apple stock0 native executable SHA
04f3f997d137f05fbe898f4b4634826c92eb7adfb4cd00c2b9998c4c93a0e4a8
match exact metrics and alpha digests:

| Scalar | glyph | advance | bearing | ppem20 mask | alpha SHA-256 |
|---|---:|---:|---:|---|---|
| A | 34 | 608 | 4 | 13×15 | f0b70b2bcca0541f667a9c7771faa1682f83a6355bb4ede159a797dfc5e3e9fe |
| 中 | 8742 | 1000 | 96 | 18×19 | 03c4bd06d3bef5146c955861e91d475c680a66e80f7fb7dc294d18d659abcb26 |
| space | 1 | 224 | 0 | empty | empty bytes |

Both cmap4/12 A and 中 agree, scalar string A 中 advance 1832 units,
1000 units/em, 30,898 glyph count. Actual probe closes held reader and
rejects unsupported scalar layout. Run examples/ActualNoto.wang from
repository root with explicit CWANG=0 and existing font path. This is
actual native deterministic coverage/method evidence, not rendered
GPU/physical UI, full shaping or system-raster parity.

Root convenience OwnFontControl provides the same Face with explicit close
and own metrics/measure. paint_own_glyph reads owned glyph coverage and
records a bounded small-mask WGDL AlphaMask (debug/small-glyph path only).
No OS font raster and no implicit fallback. The sample
OwnGlyphPaint on actual pinned font produces exact VM/Apple stock0 native
WGDL 676a03db76d307bbdb9d74e4261b15e6816eacb4e49710eac9dc4d74da172ed5,
130 commands/0 hits. Efficient GPU atlas and actual displayed parity
remain distinct future provider work.

## Bounded horizontal line layout and kerning

`Face.LayoutScalars(text,maxWidthUnits,kerning)` (root `own_font_layout`)
returns owned glyph IDs, scalar, line, baseline X and advance in exact font
units, line widths and hhea line advance. Width 1..1,000,000 units, ≤256
scalars including explicit LF, ≤1024 UTF-8 bytes. Greedy scalar wrapping
keeps spaces and empty/trailing lines, resets pair adjustment on line
breaks; oversized individual glyph fails. This is scalar-break layout,
not locale line-breaking, word wrapping, shaping, bidi or fallback.
`MeasureScalars` retains its original unkerned single-line contract.
Opt-in kerning reuses the same pinned 41,080-byte GPOS table after its first
bounded read per face. It supports `kern` feature pair-position type 2 formats 1/2,
xAdvance of first glyph only, no optional palt/vkrn/mark features. Unsupported
lookup/value format fails closed. Coverage/classes and pair offsets are
range-checked; no claim of general arbitrary-font validation. Existing
pinned Noto's all 30,898 glyph headers contain no composite outline; other
fonts/composites remain unsupported rather than substitute system glyphs.

Actual `font/examples/NotoLineLayout.wang`, same compiler f53016..., VM
and Apple stock0 native output identical: AV −18, To −76, `A中\n\nAV`
line widths 1608/0/1165, line advance 1448 font units. Independently read
pinned GPOS pair values confirm −18 and −76. Native executable SHA
93d5f9d25aa66f99bd9d5eb166b0f997df82cd85510d4de549cc6bf4daf2bd4e.
Focused synthetic pair formats1/2 and truncated/out-of-range guards VM/native
2/2 each; source guard6/6. No GPU, full Unicode or shaping claim.

## Exact winding sweep (native raster efficiency)

`Raster` retains the same 4×4 coverage, offsets, integer quadratic
subdivision and admission caps. Each active edge contributes signed winding
until its first excluded horizontal sample, calculated from the exact strict
cross-product inequality; a bounded 513-entry delta row accumulates crossing
changes. No fractional sorting/division approximation, float or GPU dependency.
The old 20M edge-sample admission cap remains unchanged.

Focused VM/native 6/6 on exact stock0 compiler
`7d2766141bcb6353d5dfadce1af2f548d116951f08c81c26c629f91aa5345831`,
physical Apple arm64, including separate brute polygon oracle (negative
bounds, crossing ties, overlap, opposite contours, ppem8..12). On the
pinned Noto, `examples/NotoRasterSweep.wang` compares old vs new with the
same parsed outlines: A/I/l/中/国/田/鬱 at ppem8,12,20,32,48, all 34 admitted
mask digests, dimensions and offsets identical; 鬱48 retains
`raster_work_limit`. Same native compiler, alternating three runs per variant:

| exact outline-only workload | previous µs | sweep µs |
|---|---|---|
| first 中20 raster, before other raster calls | 682 / 659 / 636 | 62 / 58 / 56 |
| 105 requests (102 masks, 3 cap refusals) after warmup | 466675 / 467702 / 467939 | 13535 / 13396 / 13925 |
| warm median | 467702 | 13535 |

Warm median 34.55× in this bounded native outline-raster workload only.
Font I/O, initial parsing, layout, text cache, composition and display costs
excluded. No general app FPS, GPU throughput or other-platform claim.
Exact old/new Mach-O hashes `4cdc66646ca01dedd51fdc030da956e814977651506089049b65e5be0a805caf`
/ `b7364274093c494e9685db2a9de229822d24b04c3c866081b568543446a04b11`.

## Device-pixel DPI and bounded mask cache

`DevicePpemQuarter(logicalPixels,dpiPercent)` returns exact physical ppem
in quarters (8..64 physical px; unrepresentable quarter values return 0).
`DevicePositionFromUnits` quantizes the absolute original font-unit baseline
position to the nearest quarter physical pixel, with a signed integral
pixel and phase in 0..3. Do not accumulate rounded per-glyph advances.
`Face.RasterScalarDevice` / `glyph.RasterDeviceQuarter` rerasterize the
outline at that physical size and right/down quarter phase, never stretch
or filter a cached mask. Old integer-size/zero-phase coverage is unchanged.
`OpenCachedNotoSansSC(path,entryCap,byteCap)` owns one exact pinned Face,
1..512 entries, 1 byte..2 MiB byte cap, deterministic
FIFO, key = pinned font identity + glyph ID + exact physical quarter ppem +
x/y quarter phases. Copies are independent in both directions; no caller
can change resident alpha. Oversized masks return without admission;
invalid/closed cache cannot read. `Status` exposes hit/miss/eviction and
exact resident/peak alpha bytes (not total runtime/metadata RSS). `Close`
clears resident bytes and closes the held face. Single owner only; no
GPU upload, atlas allocation, text hinting or native system font fallback.

`examples/NotoDpiSpecimen.wang` actual stock0 native physical Apple arm64
with exact compiler 7d276614…: 12 combinations (100/125/150/200% × logical
10/12/14px), `Il1 AV To 资源管理器 骨骼网格`, 240 glyph occurrences, 205
unique masks, 205 misses + 275 hits, peak 38,424 resident alpha bytes, no
large image allocation. Native glyph+kerning 8/8, focused new VM 2/2;
old Noto A/中 exact digests unchanged. Actual cache eviction/phase/DPI key,
returned-mask mutation isolation, invalid-cap and close checks pass.
One bounded run: open 68,091µs, 12 layouts 68,081µs, first requests (mixed
hits/misses including held reads and raster) 252,871µs, 240 immediately
repeated hits 297µs total. No GPU upload, frame, RSS or real application
throughput implied. Artifact `bfe40c0fa048bf45156bb7eaebb321ff219ec61603a62984783c2791f44c42b5`.

Optional maintainer `CompareNotoDpi.py` consumes exact native stdout and
existing licensed pin, using Pillow/FreeType 2.14.3 as independent grayscale
reference with the same Wang baseline/phase (not the reference engine's
own text layout). Produces 96 new lossless native-density PNG crops,
coverage/light/dark/translucent for both engines, no runtime dependency.
At 100%/12px, own coverage raw digest
`7a556100975e9d49d3350976743b6837bfadf843f6199fbdc0177512473fa1f5`,
reference differs (support-pixel MAE 48.437 on 0..255; fully covered own 38
vs reference 68). That difference is actual evidence that unhinted coverage
is a transition, not a small-font hinting or visual equivalence signoff.
125%/12px and 150%/10px have identical 15px physical output/digest, as
expected. Other fonts, full shaping, hinting and atomic custom-font
switch are hard gates listed in [PLAN.md](PLAN.md), not silently supported.

The next [official font-provider design and independent static prototype receipt](ProviderDesign.md) records actual two-font/TTC explicit-memory/OT/hint evidence from verified upstream source, exact release and remaining bounded typed `CWANG=0` integration gates. It is not a GUI package native bridge or consumer dependency.

Follow-up core39880b12 now provides actual Apple arm64 stock0 font-only typed engine, and independent [font-engine](../font-engine/README.md) wrapper adds optional custom faces and explicit owned shape/mask cache. The original pure pinned package above remains separate. GPU mixed/complex fallback/atlas frame gates remain explicit.
