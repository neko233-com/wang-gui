# WGCP/1 shared CPU window presentation transaction

Independent Wang-only same-repo typed module `presentation`; pure manifest
and state reference for actual AppKit/CoreGraphics and Win32/GDI CPU-native
window providers. No OS/window/FFI call, actual backing mutation, physical
present or font raster. Actual native provider must independently validate
and copy the owned bytes before marking a native tile accepted; this pure
cursor is a **contract reference**, not a native success/authority receipt.

## Exact 96-byte little-endian manifest

| Offset | Field |
|---|---|
|0..3|`WGCP` magic|
|4..5|u16 version1|
|6..7|u16 header96|
|8/12|u32 physical backing width/height 1..4096, product≤8,388,608|
|16|u32 tile extent128 or256|
|20|u32 exact complete grid tile count≤256, row-major|
|24|u32 exact dirty bit population (0..tile count)|
|28|u32 reserved0|
|32|positive i64 exact window generation (provider-owned)|
|40|positive i64 actual resize epoch|
|48|i64 expected active revision≥0|
|56|i64 candidate revision>expected, never reuse issued revision|
|64..95|32-byte bitset, tile index bit(index%8) of byte(index/8), zero out-of-grid|

`Encode(owner,epoch,expectedRevision,revision,width,height,extent,dirtyIndices)`
checks exact shape and canonical mask independent input enumeration; duplicate
or out-of-grid index rejected. `Decode` validates full wire including reserved
and mask population, owns copy. `Tile(width,height,extent,index)` yields exact
row-major partial edge rectangle and byte length≤262,144 RGBA8; `IsDirty`,
`ValidateTile(manifest,index,rgba)` rejects missing/out-of-mask/wrong length,
nonopaque alpha (255 required). No per-pixel SHA required by native fast path;
manifest overhead fixed96, digest optional audit, not content/permission proof.

`CreateCursor(owner,epoch,width,height,extent)` reference owner state:
`Begin(raw)` exact generation, epoch/shape and expected accepted revision,
strictly increasing candidate (including canceled generations), one pending.
Full grid required initial/new resize epoch; zero dirty allowed only same
accepted epoch (no pixel copy), whole dirty mask otherwise. `MarkTile` pure
validates and tracks accepted expected tile, exact epoch/revision, duplicate
and opaque payload reject; no native copying here. `Commit` only exact
all dirty indices marked, previous accepted revision unchanged until commit.
`Cancel` discards pending without reusing revision; `Resize` strictly newer
epoch cancels pending, keeps prior accepted revision but `CanPresentCurrent`
false until fresh complete frame. No stretch; old extent never represents
new backing. `Close` retires cursor. Renderer plan revision and provider
native presentation revision are different namespaces across renderer resize;
app binds exact current renderer tile plan to one native presentation candidate.

## Proposed checked compiler-owned native ABI (no numeric IDs reserved)

Use typed `Sys.GuiCpuWindowOpen(logicalWidth,logicalHeight,title,showPolicy)`
positive opaque handle, UI-thread ownership and actual backing info; shared
`GuiWindowInfo/Poll/Close` event/lifecycle (WGIE pure observation wire).
Separate provider profile CPU window imports only AppKit/CoreGraphics on Mac
or Win32/GDI on Windows, never Metal/D3D and no external user SDK/toolchain.
`CpuWindowBegin(handle,ownedManifest:bytes)->Result<bool,string>` revalidate
whole WGCP/1 and owner/thread/resize/expected revision before native pending
allocation. `CpuWindowWriteTile(handle,epoch,revision,index,ownedRgba:bytes)`
whole exact geometry/length/opaque validation, no raw pointer; copy BGRA/RGBA
according to OS internal storage, mark only after native copy success.
`CpuWindowCommit(handle,epoch,revision)` complete exact dirty mask and native
backing accepted; returns commit status, OS actual presentation status
separate, no fake physical present. `CpuWindowCancel` exact candidate,
optional owned small `CpuWindowReadbackTile` (never global screen scrape).

First scoped native backing bounds: per window visible≤8,388,608 pixels;
explicit process aggregate/transient active/pending backing allocation
before creation, no Wang whole image (tiles≤262KiB). Native OS backing may be
full, count it separately; actual swap/presentation and old resource release
must be bounded. Zero dirty same active extent updates revision without
allocating new backing. OS close/resize cancellation failclosed, window and
candidate generations nonreused. Native validation cannot trust pure plan or
hash metadata. CPU-only app can use bundled font provider when coherent
profile supported, no implicit mixed asset or toolkit fallback.

Actual isolated OS view paths already proved [separately](../input/CpuWindowPresentation.md):
Mac actual Wang tiles→AppKit/CoreGraphics own view, Windows actual own
DIB/BitBlt synthetic tiles, exact dirty and resize/no stretch. Neither
currently implements this integrated typed wire or physical-present receipt.

## Actual pure stock0 gate

Exact compiler SHA `454d33da279383ff1a10bf77bdf90ec0e17f8f60696655c9139491e3f5e98a4e`,
strict2 modules/70 functions/9 structs ownership0, focused VM/native4/4.
`examples/ManifestWire.wang` actual native/VM byte-identical 96B canonical
2560×1440 full60 tiles manifest, edge tile163840B, SHA
`08a1d6951b22362b5362de05fb353137086629ee5c8f442515bfcecf44682266`, native
`a18df842eba5bc5ff9af23ae9ff2df3f821574c9e9e9c74a7eb0946f951e7578`,
strict3 modules/71 funcs/9 structs, only libSystem. Exact wire:

```
5747435001006000000a0000a0050000000100003c0000003c000000000000004d00000000000000020000000000000004000000000000000700000000000000ffffffffffffff0f000000000000000000000000000000000000000000000000
```

Actual small owner/foreign/resize/full/zero-dirty/partial/stale/cancel/
nonopaque/duplicates/malformed cap and exact committed cursor checks; no
large image, actual native window not opened by this package.

### Actual portable native consumer feasibility

The isolated portable C WGCP validator and its own AppKit/CoreGraphics
adapter now accept three actual stock0 Wang-emitted manifests and five
tiles from `surface/examples/CpuWindowTiles.wang`. The candidate validated
allocation/copy/publication callback failures, foreign/stale/duplicate/
incomplete/nonopaque packets and resize/full/cancel under ASan/UBSan.
Actual own nonkey CPU view readback initial15360 and resized17600 RGBA
pixels exact, dirty candidate not visible until commit, old-size backing
cleared without stretch. See [exact source/packet/readback receipt](
../input/CpuWindowPresentation.md#actual-shared-wgcp-validation-and-wang-generated-view-frames).
This is a maintainer-only isolated adapter proof, not yet a bundled typed
Wang native window provider or physical display proof.
