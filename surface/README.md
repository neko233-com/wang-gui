# Typed stock0 GPU surface facade

Independent Wang-only subpackage. Declare an exact reviewed typed Git
module (same repo as `drawlist` and `font`, use consistent exact commit):

```toml
surface = { git_package = { origin = "https://github.com/neko233-com/wang-gui", branch = "main", subdir = "surface" } }
```

`OpenOffscreen(width:int32,height:int32,backend:int32)` returns
`SurfaceSession` with `Ok`, `Code` and explicit owned handle. Backend1
Metal on Apple. For scoped stock Windows v1 hardware2 or explicit WARP4,
use independently typed nested [surface/v1](v1/README.md), because current
Windows provider does not admit the root texture capability. The parent
composes the exact four checked child calls; texture v2 only Apple.
`Submit(session,packet:bytes)->Result<bool,string>`,
`Readback(session,maxBytes:int64)->Result<bytes,string>`,
`Close(session)->Result<bool,string>` use only checked compiler
builtins, no arbitrary system call, foreign ABI, plugin, installed tool
or substitute renderer. Close retires local session handle only after
provider success. Always explicitly close on all application exits; don't
copy/forge handles or treat the pure drawlist shape as GPU trust. Current
first provider Mac arm64 Metal AOT stock0, VM/WBC explicit Unsupported;
other target builds of this texture-capable parent fail closed. See actual compiler-owned [provider
receipt](https://github.com/neko233-com/wang-mig/blob/cee7e757488e254e74eba83eadd17db6b3847001/docs/gui-stock-surface.md).

`drawlist` and `font` remain separate pure same-repo modules (hostless
pure controls/semantic hit model and own licensed font masks). Pass
actual `DrawPacket.Data` or independently admitted owned frame bytes;
provider validates canonical WGDL again. No visible window/input/IME, sampled liquid glass render, platform widget
or legacy raw GUI entrypoint migration yet. Do not silently use `CWANG=1` or legacy host.

## Actual native glyph/readback proof

`surface/examples/OwnGlyphGpu.wang` uses exact licensed pinned NotoSansSC
own A/中 masks (stored font under repo `fonts/` with original OFL notice),
WGDL `AlphaMask`, transparent straight-alpha and a separate semantic hit.
Actual 64×40 Metal native surface, **compare every pixel in both actual
mask bounding rectangles** to expected integer source-over (±1 channel),
including zero alpha, full/partial coverage, opacity255/160 and opaque
clear. 87/132 nonzero glyph coverage pixels. Actual RGBA SHA256
`234acf1599a57c59f4bc0794e06e5960dae4027651aaa20d2927ce558a28a3a7`,
WGDL `30bd25f0c14091eba46ec1e5518aea715ff61d82161931e68780255005fad176`,
hit `c1ab3707cf1ccb6c1e08fb9ae45530b5124931d6e9999306850d1795279046a0`.
Closed session rejects use. Exact compiler stock0 SHA
`0e5cca784e06c41dea1f259b2ca2af40bf61fbf2220c4f8d932457198c9f61b9`,
native Mach-O `6b027916968f459c38183737562512ad703854e7e26caf14b175bad482cf0224`.
Strict source10 modules/281 funcs/40 types, ownership0; availability close
VM/native1/1, source guard7/7. This is actual GPU own text coverage, not
full text shaping, system raster, native visible GUI or OS parity.

Independent installed same-origin consumer (not relative source imports):
`examples/InstalledGlyphConsumer.{wang,toml,lock}` exact pinned public GUI
`7d359bf275413b0fa60e0ee995401f4c50408db3` all three typed subdirs, lock v3 SHA
`aa0273deba48c8b12b03ceb49331fc0a3fe5359397d9effd0993e73237654256`,
ordinary `wang get --install ... --commit ...` Git installation and strict
10 modules/281 funcs/40 types ownership0. Native Mach-O
`67bd61ec07a0994f1fa8a19249c5cc95bb18a2d6a9335472dc2840932742aac1` actual same
RGBA/WGDL/hit/coverage values as direct-source gate. Run consumer from repo
root for existing licensed font path; no native system font/fallback.

## Actual immutable textures and WGDL/v2

Core source [2687a4bb](https://github.com/neko233-com/wang-mig/blob/2687a4bb978ebe3caae5696e5c030978fbe8f467/docs/gui-stock-surface.md)
implements the exact typed v2 texture ABI. `UploadTexture(session,w,h,rgba)`
returns a `TextureSession` owned metadata with `Ok`, `Code`, dimensions,
`SurfaceHandle` and opaque `Handle`. `CloseTexture(session,texture)` rejects
wrong owner locally and closes the specific native generation; only native
success retires the local handle. Never use or forge a copied handle as an
authority. Close textures before their parent on all exits. If parent closed
first, native retires its children; local child metadata is stale and must be
abandoned. The facade does not track or mutate other copies. `Submit` accepts
canonical v1 or v2 bytes, but the provider independently verifies all handles
before publishing. Use `drawlist.CreateTextureFrame` and `PacketV2`.

Actual core compiler SHA256
`454d33da279383ff1a10bf77bdf90ec0e17f8f60696655c9139491e3f5e98a4e`.
Mac arm64 Metal: 2×1 immutable copied texture, 8×4 actual RGBA8 readback,
opaque red and half-alpha blue, foreign owner/length/closed rejection,
prior readback exact after stale submit, parent invalidation. Strict pure
facade 8 functions/3 structs ownership0, scoped VM/native tests 2/2. Run
`CWANG=0 wang build surface/examples/TextureOwnershipProbe.wang -o /owned/scratch/texture-probe`
and execute `/owned/scratch/texture-probe/wang-gui-surface`. Actual standalone
strict6 modules/175 functions/24 structs, ownership0; native SHA256
`311360913c182f92ca91f6d4d3ba570e251e77f109e0b8725d7d5b4ee1b143c8`.
The source guard passed VM/native1/1. The standalone probe
requires actual provider success, never accepts Unsupported. VM/WBC remain
explicit Unsupported; other native platforms not certified. No fallback,
raw pointer or window. `surface/tests/TextureSession.test.wang` contains the
same verified assertions and treats VM's explicit unsupported lane separately.

Current canonical installed glyph example pin GUI `76485c6d5b0c9fb47ea6d399579cf9ae1219ac9d` across Font/Paint/Surface, exact normal v3 lock and actual clean stock0 Apple arm64 artifact `36cdd8addc69e8baeef02cd2948319817023804890be4b2278cad4030e5e8872`. Strict11m/423f/68types; licensed Noto A/中 coverage87/132; RGBA SHA `234acf1599a57c59f4bc0794e06e5960dae4027651aaa20d2927ce558a28a3a7`, WGDL `30bd25f0c14091eba46ec1e5518aea715ff61d82161931e68780255005fad176`. No system font or visible window. Older pin receipts above historical.
