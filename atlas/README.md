# Deterministic bounded texture atlas

Independent Wang-only `atlas/` same-repo typed submodule. `BuildAtlas` sorts
unique explicit ASCII stable IDs by height/width descending and ID ascending
using bounded merge sort, deterministic next-fit shelf packing, padding1..4,
≤4096 items, ≤8 pages and ≤8 MiB RGBA per page / 32 MiB aggregate logical
page bytes. Actual used page extents, stable canonical plan fingerprint
independent input enumeration, not globally optimal bin packing.
`MaterializePage` re-derives canonical plan and checks exact page payload IDs,
shapes and lengths before allocating only the selected owned page; edge pad
copies nearest pixel incl straight alpha, no mutation of source pixels. Empty
space transparent. `TileUVs` bulk exact rounded normalized Q16 boundaries;
`TileUV` convenience revalidates one lookup. No GPU resource/permission grant.
`MakeGlyphTile` converts bounded ≤128² own mask to white straight RGBA.

`DecodePngTile` reuses Wang's actual bounded RGBA8 compressed PNG+zlib
builtin (no system decoder), caps encoded/decoded each 8MiB, decode work
≤200M, optional exact encoded SHA256, rejects unsupported format and CRC/
digest/size/work errors. `ReadPngTile` uses existing checked native bounded
read for one caller-authorized path only, no directory search/fallback.
Do not imply arbitrary-format decode, streaming huge texture, installed
GPU upload or actual user-project read; those scopes remain separate.

Actual focused VM/native3/3 exact stock0 compiler
0e5cca784e06c41dea1f259b2ca2af40bf61fbf2220c4f8d932457198c9f61b9:
canonical reorder, padding/corner/transparent extrusion and UV, multi-page
caps, missing/extra/shape/duplicate payload failclosed; real synthetic
compressed RGBA PNG encoded SHA256
9e11cc1794fc960393092b378019032792a96fa1b8db03aa9a3d6347a7f4fd3a,
actual decoded 2×2 pixel bytes and negative digest/CRC/input/output/work
limits. No actual file-reading in that scoped gate. Subsequent real own font
page upload/CPU+Metal atlas exact four-DPI [consumer](../drawlist/GlyphAtlas.md)
uses this canonical layout/materialization; typed Metal v2 actual separately.
