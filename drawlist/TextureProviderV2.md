# WGDL/v2 typed immutable RGBA texture and mixed painter protocol

Pure Wang protocol plus actual stock0 Apple Metal v2 integration in compiler
`2687a4bb978ebe3caae5696e5c030978fbe8f467`. No implicit conversion/fallback;
VM/WBC explicitly unsupported and other target provider parity remains open.

## Resource contract

Exact compiler-owned typed `Sys.GuiTextureUpload(surface:int64,
width:int32,height:int32,rgba:bytes)` returns `Result<int64,string>`
opaque texture generation handle tied to that exact live surface and owner
thread. `Sys.GuiTextureClose(surface:int64,texture:int64)` returns
`Result<bool,string>`. Native host independently validates signed extents,
owned bytes, exact length, provider caps and texture/parent generation
before allocation; public pure `PrepareTextureUpload` is advisory owned
copy of top-left row-major RGBA8 **straight** unpremultiplied, including RGB
when alpha0. Width,height 1..4096, ≤2,097,152 pixels and ≤8MiB per upload,
max16 live textures per surface; max8,388,608 texture pixels per
surface (32MiB), max16,777,216 process (64MiB), preflight aggregate BEFORE
native allocation. No arbitrary path, shader, texture pointer or OS input;
no update in place first. Close exact texture once; stale, unknown,
cross-surface, wrong owner, closed parent rejected. Surface close retires
all child texture generations and GPU resources. Last successfully completed
rendered framebuffer remains independent of later texture close. Invalid
mixed resource frame rejects whole submit; no partial publication. Device
loss explicitly invalid/lost, no stale claimed current frame.

## Exact wire

Header32 little-endian identical v1 magic `WGDL`, version2, header size32,
width/height, count≤4096, opaque clear RGB, offset24 u32 **record stride96**,
offset28 reserved0. Exact total `32+96*count`≤393248. No v1 modification.
Each record first48 as v1 for fill rectangle kind1 and solid triangle kind2;
reserved byte2/3 zero and remaining48 zero. Textured triangle kind3:

| offset | encoding |
| --- | --- |
| 0 | u8 kind3 |
| 1 | u8 opacity 1..255 |
| 2 | u8 sampler 0 nearest, 1 premultiplied-linear reconstruction |
| 3 | reserved0 |
| 4 | u32 RGB tint ≤0xffffff |
| 8..31 | six signed i32 XY, **Q8** screen pixels (raw ±256,000,000) |
| 32..47 | four u32 half-open clip in whole client pixels |
| 48..55 | positive signed i64 exact texture generation handle |
| 56..79 | six u32 UV normalized **Q16 [0..65536]** top-left, clamp to edge |
| 80..95 | sixteen reserved zero bytes |

Non-degenerate triangles and clip intersection using bounded exact integer
preflight, same surface dimensions/command cap. No perspective/depth: UV
is screen-affine (2D animation). Q8 supports subpixel positions. Nearest
samples normalized clamp-to-edge; linear reconstructs each of four texels
from straight RGBA as `(rgb*a,a)`, bilinear interpolation, converts to
straight RGB when alpha>0, else RGB0. This avoids transparent-color fringe;
shader tint RGB then opacity×texture alpha, source-over exactly once on
linear UNORM RGBA8 target with opaque clear. No sRGB transfer/filter or
premultiplied source mode in first scope. Render record order and same
half-open clipping. GPU host validates entire packet + each texture handle
including all mixed resources before any draw/publish. Texture records
never include semantic IDs and hit ownership remains separate.

## Pure builders

`CreateTextureFrame`, `AppendPaint(layer:DrawList)` (balanced independently
validated v1 layer with matched extent/clear, root clip; no reordering and
one final clear; preserve hit occurrence order), `TextureTriangle` signed
Q8 XY/normalized Q16 UV with final checked packed RGBA8 tint from
`TextureTint(rgb, opacity)` (RGB0..0xffffff, opacity0..255; no heap command;
invalid packed range refuses before append). `TextureRectangle` retains
its separate rgb/opacity inputs and integer pixel rectangle/full or
cropped/flipped UV (two triangles, conservative capacity precheck), `Hit`,
`PushClip`/`PopClip`, `PacketV2()`. `InspectPacketV2` independent shape,
`PrepareSurfaceFrameV2` copies + exact reparse/dimensions. Current v1
`InspectPacket`/`PrepareSurfaceFrame` deliberately do not admit v2. Pure
handle shape is never resource existence or access grant.

`examples/TextureProtocolProbe.wang` simple saved packet with **placeholder
handle1 to replace with actual provider-issued texture handle in each
kind3**; exact pure packet `a5e03c6b51a23f56516e6bc1205ca5af950a788415688654bb951e82b84533f7`,
hits `777bffdb319fea63da930dee0f658bc99ad527567bac8e68c5cf4986cfb65cf7`,
32×16, 9 records/1 semantic hit. Use owned 2×2 straight RGBA red opaque,
green opaque, blue alpha128, transparent yellow. Actual GPU required:

- nearest (1,1) red, (6,1) green, (1,6) RGBA8 8/16/152/255, (6,6) clear;
- linear (11,6) blue contribution, no transparent-yellow bleed: expected
  11/22/113/255 ±1; tint/opacity (17,1) 72/16/24/255 ±1;
- flipped UV (25,1) green, clipped (29,1) clear; later opaque blue overlay
  (3,3) exact 0/0/255/255, asymmetric bottom clear.
- actual texture upload malformed length/cap reject, invalid sampler/UV/
  reserved/unknown opcode/zero/closed/foreign texture handles; submit mixed
  valid+foreign handle must preserve previous completed framebuffer. Second
  surface unaffected, texture close invalidates future uses only; parent
  close retires child resources. No big fixtures/physical display.

Pure actual VM/native3/3 for shape/ownership/negative/version boundary,
existing v1 exact VM5/5, compiler stock0 `0e5cca784e06c41dea1f259b2ca2af40bf61fbf2220c4f8d932457198c9f61b9`.
Actual stock0 M4 Metal compiler `454d33da279383ff1a10bf77bdf90ec0e17f8f60696655c9139491e3f5e98a4e`
passes 32×16 pixel/readback, mixed valid+foreign/no mutation, stale, limits,
clip, tint and independent alpha filtering. Actual RGBA lowercase-hex
SHA256 `fb962b5621ac0250a6245a45392b527df0c9ab8e27d88f038c9cfc8d540d11f5`.
The [surface facade](../surface/README.md) now exposes checked texture lifetime.
Actual OpenSpine consumer `9a0e901686790f4a689ad7aae09ed0014b927bee` verifies
368 cropped atlas GPU pixels, shared GUID overlap and distinct animated frames.
Future own font atlas incremental updates,
texture cache, sampled backdrop material, visible windows/event/IME remain
separate scopes.
