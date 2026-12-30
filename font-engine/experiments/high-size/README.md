# High-size text: tested development preview only

This is an **isolated source patch** for a future released compiler; it
must not be applied to or imported by current Wang 1.0.11 normal
font-engine builds. Released1.0.11 remains 8–64 physical px. No fake
toolchain manifest or duplicate font-engine authority is installed here.
When the next official compiler supports the exact new ABI, integrate
the patch into normal source and remove this separate preview.

Patch base wang-gui commit `97f2fbfe40b931b7c1521336bcfa2b3a2397c576`,
exact patch SHA256
`f780a77bbbfce1d3cb52fd72025bf2bc35062339fd532e6d40d3cac2d8ff81fe`.
Independently checked patch applies to that base and reproduces all five
source file bytes. Use only a disposable checkout of the exact base;
do not apply to working source or current official compiler. No candidate
binary downloadable from this package.
Compiler development actual source
`5d81089b5d613349f112ca504d4e123512fcfdea`, tree
`aa4098c5e9528808a91e4030f9f52c208de51619`,
protected tested CLI SHA256
`3d497e479c3dad96b4b16e7b5eab27038ef9aa6875e2c3fb87e5986acc2082ec`.
Apple ARM64 stock0 four font profile development scope only.

The actual candidate preserves old 64px Shape/Raster and adds distinct
ShapeAtSize and RasterRegion. Exact physical ppem/quarter-phase are
recomputed from rational logical/DPI/zoom. Existing Han/Latin segmentation,
explicit whole-run fallback and source cluster/advance copied once.
Conservative control box is measured with one-pixel region probe,
then clipped with existing GlyphRegions; tile crop/size/face/phase
identities are checked and metrics must agree. Candidate local tile
reuse, at most 256 tiles/2MiB alpha and independently bounded draw pixels.
Atlas uses the existing deterministic Atlas and WGDL/v2 texture packet
authority with nearest 1:1 destination-size data, not upsampled masks.
The provider has bounded 8–512 px; this is not unlimited bitmap or
vector outline rendering. No persistent cache/performance claim.

Actual candidate strict ownership zero, 538 functions/17 modules.
Native on Apple ARM64, independent uncached shape and 61×59 clip-compositing
reference compared to the 128-grid region-layout + existing CPU atlas
renderer, each full 640×96 RGBA crop byte-exact. Pinned OFL Noto Sans SC
and Serif SC existing licensed bytes, SHA256 respectively
`d45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16`
and `c358a69de3df5f423a8946a7b03e3126fb6ba116f1130a463455b4e39e1f0742`.
No new font files bundled in this patch; obtain the same licensed bytes
through the existing font-engine instructions. Exact fixture source
SHA256 `8eea7fde1c9d61bdbfee6dd2cea5771d105b71edaa9eb0f9f88d8b2343e42def`.

| Actual physical size | Tiles / unique | Alpha bytes | RGBA SHA256 |
|---|---:|---:|---|
|62.5 px, same older small-size oracle|10/9|22095|`6495f43958fd2acbe6f9b0eeb14443f73014c2367180f935c0e328265de34654`|
|64.75 px|9/8|22294|`5e63e8ed9920e8e41110682536fbb4485efab0c9e1d8e16c8f715f5c006cf025`|
|96 px|6/5|28452|`305557bdb792d490049dd1a0734ce3daf50f615934df07fed2097b9705fe426e`|
|512 px, separate bounded Han/Latin tile seam case|8/8|41568|`ca533f6f173c20e90cad62d9a49f91a4f0e4a4c5101a6216ef6eab604ebdef3e`|

First three use the exact mixed editor-like row
`骨骼 · 变换 · 齿轮  AV  Il1  é  00:12.5`
at logical12px, DPI200%, zoom260/270/400%, clipped viewport. At512 px
the separate text is `骨 AV`. Original old API refuses >64, new API
refuses >512. Actual native stdout SHA256
`628178c4c78776b4dbfad12237c0843df13f2ef30d484264ed2574a5ddab93e2`;
native executable SHA256
`65ccc7ce2f3523bcfc2d9c8e7a6682385500ac2a3251e007f57451317699a259`.
This is candidate actual local CPU offscreen proof only, not visible
editor/window, physical IME, GPU framebuffer/readback, other-platform or
released1.0.11 provider qualification.
