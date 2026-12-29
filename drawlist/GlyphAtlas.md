# Exact physical glyph atlas generation and batching

Pure same-package API, no system font or rasterizer dependency in drawlist.
Actual font engine supplies independently admitted grayscale masks and
physical quarter-phase layout (current pinned own `font/`; future custom
face provider). `atlas/` supplies validated exact page placements and
immutable copied straight RGBA8. Page upload/backend must independently
validate actual resources. This is one explicit face layer, not shaping,
font fallback, arbitrary custom-font parser or native permission authority.

`GlyphFontSelection` canonical raw `ContentSha256` lower hex64 (verified
actual raw font bytes by font provider, **not** self-trust), `FaceIndex`,
physical `DevicePpemQuarter` 32..256 (8..64 device px), explicit `HintMode`
Unhinted/NativeNormal/AutoNormal/AutoLight, ASCII `StyleKey`, optional exact
`VariationSha256` and ordered-fallback digest `FallbackSha256` (empty means
none). `FontSelectionKey` validates and hashes those identity fields; it
cannot certify a hinting engine/font available. `GlyphAtlasKey` adds exact
nonzero glyph ID and quarter `PhaseX`/`PhaseY` 0..3, not Unicode scalar or
file path. Empty/invalid glyph ID rejected, missing glyph needs explicit
fallback selection and separate layer, never silently substitute system font.

`GlyphPageBinding` contiguous page index, bounded dimensions, exact page
content digest (current lower-hex RGBA hash convention), actual backend
resource handle. `GlyphAtlasDraw` uses exact key/glyph ID/phase, page
placement, physical `Width/Height` equal to raster, screen X/Y integral
physical backing pixels (quarter phase already rasterized), RGB/opacity.
No scaling/stretch parameter. Page max8, individual≤8MiB aggregate32MiB,
≤1024 glyph draws, mask each1..128 dimensions; exact nearest UV from page
rect. `TextureFrame.AppendGlyphAtlas(selection,atlasPlanSha256,pages,glyphs)`
preflights whole batch, command budget2 triangles per glyph, no partial
append on invalid key, range, alias/duplicate page, conflicting same key
placement or capacity. Different occurrences of same glyph key may move on
screen, never change atlas placement. Distinct keys cannot claim same exact
page rectangle. Caller must use independently verified canonical atlas plan
and actual uploaded content (advisory metadata is not resource authority).

`GlyphBatchReceipt.SelectionKey` and `AtlasGenerationSha256` bind exact
selection, canonical atlas plan fingerprint, page dimensions and content
fingerprints (not backend numeric handles). Thus the same actual atlas
generation has same identity across CPU/Metal/future D3D12/WARP. Packet
resource handles are correctly backend-specific. One immutable atlas page
shared by many quads; 2 ordered triangle records each. **Not** a claim of
one GPU draw call; consecutive-record batching provider work separate.

## Actual native four-DPI atlas and transactional switch

`surface/examples/OwnGlyphAtlasDpi.wang`, licensed existing OFL pinned Noto
SansSC raw SHA `d45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16`,
exact current own quarter-phase/cache engine from GUI47eedbe. No external
font download, whole font allocation, system text raster or image fixture.
Actual stock0 compiler `454d33da279383ff1a10bf77bdf90ec0e17f8f60696655c9139491e3f5e98a4e`,
strict15 modules/507 functions/95 structs ownership0. Native SHA
`3c7aea886449524acc701e981ae459c43e9704215c9eb9a0d9a2ee965cb53aa9`,
source `766d2350683577d0270cdd83b2a89bb831051d423c1da5b214c02687f798d457`.
Every DPI actual 320×80 CPU v2 texture atlas is **byte-exact** direct own
CPU grayscale `AlphaMask` v1 and actual Metal full102,400 RGBA bytes max0;
tiled CPU exact as well. Seven nonempty glyph occurrences/14 triangle
records one page, actual own CJK+Latin kerning layout and fractional phase.

| DPI | physical ppem | text width px | atlas dims | actual RGBA lower-hex SHA256 | generation SHA256 |
|---|---:|---:|---|---|---|
|100%|12|69|78×14|26b0c975b5cb01a9face6ae404be133dee836a1ddb18d1e781cf7a7d6a35ae2e|1a2cc931fbe6c89da9a697aa7b7184f2cd61e12979324d34db2cd444c89cb9f8|
|125%|15|86|94×17|4ce7564af2141ec8fbfcac094153181c80929af459870b80fe4209ece0df7f13|c6c7f7a112c09047baae0f2860d0ee34705596559b059df696a2002f0e2eb7b1|
|150%|18|103|109×19|23001106e972cf84f9162e6eacd455df7fb794efd00934b8c8a6fe24d3dd9bd8|984e44073bc982367359e82316e69e196fd3a3df9c1134ed1cfcac706d1a1c29|
|200%|24|137|121×41|7894cb24253e59e06209a4f88829dd8ab8aa4b1a38d33e3de7d30dd1b0fabffe|d2072f80ead41a2d603b1745b0338788718f1831bbd5979d1e8098849aaa3c22|

Actual repeated candidate creation 8.197/9.507/9.690/10.047ms incl layout,
raster misses and atlas materialization; 36 glyph cache entries, peak alpha
5666B. Candidate invalid face key leaves accepted CPU tiled revision and
old texture live; close refused while referenced; only after new candidate
render+commit release previous immutable atlas. Actual exact generation
and width change with DPI (not stretched text); CPU/Metal and CPU tiled
unchanged old frame on rejected candidate. Explicit resources close and
font held cache releases. Generic identity/whole-batch negative VM/native2/2
including final same-key placement conflict and alias refusal.

**Scope**: same pinned font face at four physical DPI/size selections,
not arbitrary custom font switch acceptance, not hinted raster/full shaping,
not WARP/Windows texture provider or native visible window. Future font
provider custom face parse/content verification/hints/shaping/fallback uses
same generation keys and app transaction; old font selection/page preserved
on provider failure. No fake font selection or hidden OS substitution.
