# Typed stock0 v1-only surface facade

Independent nested same-repo typed package `surface/v1` (ordinary named Git
module). Canonical four checked compiler-owned surface operations, no raw
Ptr, foreign ABI, texture import, native system widget or hidden fallback.

```toml
surface_v1 = { git_package = { origin = "https://github.com/neko233-com/wang-gui", branch = "main", subdir = "surface/v1" } }
```

`OpenOffscreen(w,h,backend)->Result<int64,string>`, `Submit(handle,packet)`,
`Readback(handle,maxBytes)`, `Close(handle)` forward typed provider result
and exact owned packet. `WireVersion(packet)` is advisory WGDL magic/version
shape; actual provider validates complete packet and lifecycle. Backend 1
Apple Metal v1 (also supports v2 through texture-capable parent on Apple),
2 Windows D3D12 hardware, 4 explicit Windows D3D12 WARP software, 3 reserved
OpenGL unsupported current stock. Native `Close` invalidates generation;
never copy capability into other ownership/thread, close all exits. Native
Win v1 rejects texture/v2/v3 before mutation, no automatic downgrade.
Use pure `drawlist.BackendSupportsFrame`/`ChooseBackendForFrame` explicit
policy with actual measured available backends; fixed incompatible request
fails, Auto can route CPU/WARP only if caller allowed and report reason.
CPU backend is pure `drawlist`, not native handle.

The texture-capable Apple `surface/` parent composes exactly this canonical
child `OpenHandle/SubmitHandle/ReadbackHandle/CloseHandle`, retains public
class `SurfaceSession` convenience and `TextureSession` v2. Do not import
parent on scoped Windows current compiler, because checked project sees
unsupported texture resolutions even if runtime branch wouldn't use them.
This child intentionally uses ordinary scalar handle/Result, not class or
manual Result wrapper construction: current scoped Win PE provider lacks
`wang_obj_get/new`, `wang_cancel_check`, `wang_result_new` generated helper
exports. That's a provider runtime closure gap, not a restriction of the
Wang language itself; future actual export closure/native v2 enables unified
higher-level class API. Native provider owns actual error receipt.

## Actual crosslink + native neighboring profile

Exact compiler core `500e4b590056acedee81aaf244815919c7c47aaf`, binary SHA
`2574e48de603dd4fda95a8ba49db9922d2d9322a3d7fb1df4acb31c7370b9af5`.
`surface/examples/WindowsV1FacadeProbe.wang` strict2 modules/11 functions/
0 structs ownership0, actual stock0 AMD64 MSVC crosslink both explicit
hardware2 and WARP4, v1 clear/readback samples and v2 rejection in one
57,034-byte PE `5a98e92a0defa8d027013fb6a96208e454047255b1fe81394e9b3e092d47deaf`.
This is crosslink only, not executed physical Windows here. Core actual
maintainer NVIDIA and WARP pixels independently verified, typed runtime
physical acceptance separate. Existing texture-capable parent import
crosslink explicitly refused before output. Separate class/loop/Result
closure probe refused unsupported runtime helper; do not bypass.

Actual Apple v1 availability VM/native1/1. Apple parent actual typed Metal
v2 ownership/readback standalone still passes after nested composition
(native SHA `f1e7ce8bc60a342a66d2a6512b6ea9c107634386d7c4c501de9ba1a2e86bee85`),
focused v2 native1/1, pure frame compatibility VM/native3/3 and source
guard1/1. No physical Windows texture/window/IME/GPU parity claim.

Independent newly installed typed Git v3 consumers at exact public GUI
`53d0cb490d35f4deb240153725c6b62180b56a24`: nested `surface/v1` named alias
`s`, lock SHA `34977f940f6348f44bd6aa7538055215015ee08cb89702b5cab777ff66e00fb0`,
strict2 modules/11 functions/0 types ownership0, stock0 Windows crosslinked
`cfe40a972f61716c9d022b9b6b5a57ffa489e2173571fb66ebacd73ff1cf9939` (no
execution). Separate named parent `surface` same commit and normal typed
lock SHA `fba9caf59186b82d02841722afc985df209cbb1794aacb8ab12875b60c72dbe2`,
strict3 modules/18 functions/3 types ownership0, actual Mac native
`65b51303c984342e0b75f6371fc0db8a33e721832c998af0856c1535cf0fdd68` opens,
uploads and closes actual texture/surface through canonical child. Both
ordinary exact `wang get --install ... --commit ... --reachable`; no relative
source/scope bypass or floating lock. Temporary source/builds cleaned.
