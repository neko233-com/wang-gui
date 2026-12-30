# 平台宿主边界

## 投影纹理颜色回归

`projective_region` 和 `projective_triangle` 必须逐个传递 0 至 255 的颜色分量。Apple M4 上，修复前白色贴图的白色调制读回 `#FF0000`，三角形 `#247AC9` 读回 `#240000`。修复后分别读回 `#FFFFFF`、`#247AC9`，半透明青色叠黑为 `#008080`，同批普通贴图仍为白色。Windows 和 Linux 尚未复验此项。

在本库根目录用 PowerShell 7 执行。探针创建白纹理和独立窗口，以默认 OpenGL 宿主渲染并保存 `build/tint/colors.png`。

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w build-bin tests/ProjectiveTint.wang --backend native --no-plugins -o build/tint
if ($LASTEXITCODE -ne 0) { throw 'ProjectiveTint build failed' }
$name = if ($IsWindows) { 'wang-gui.exe' } else { 'wang-gui' }
& (Join-Path './build/tint' $name)
if ($LASTEXITCODE -ne 0) { throw 'ProjectiveTint readback failed' }
```

## 宿主实现

兼容 GUI 入口通过 `src/windows.wang` 访问系统服务。Metal 和 D3D12 的独立宿主分别在 `src/metal_host.wang` 与 `src/dx12_host.wang`。`tests/source.test.wang` 检查纯 Wang 边界和允许的系统库清单。

`gui.window(title,w,h)` 默认使用 WGL、CGL 或 GLX。要显式选择原生后端，Windows x64 使用 `gui.window_backend(title,w,h,false,"d3d12")`，macOS arm64 使用 `gui.window_backend(title,w,h,false,"metal")`。传入空字符串选择默认后端。无法使用所选后端时调用失败。用 `gui.backend(view)` 读取实际后端。

下表汇总各宿主已有的验证记录。各项证据适用于当时测试的版本与设备，未覆盖 v0.7.0 的全部平台和物理输入。

| 平台 | 状态 | 系统库 | 说明 |
| --- | --- | --- | --- |
| Windows x64 | 已实测 | Win32、WGL、GDI、GDI+、DWM | OpenGL 兼容上下文，字形用 GDI 栅格化，PNG 用 GDI+。 |
| Windows x64 | 已实测 | D3D12、DXGI、D3DCompiler_47、Win32、GDI、GDI+ | 原生 Direct3D 12 窗口与离屏绘制。下文列出窗口探针范围。 |
| macOS arm64 | 已实测 | AppKit、OpenGL.framework、CoreText、CoreGraphics、libobjc、libSystem | AppKit 窗口 + `NSOpenGLView` legacy profile；文字用 CoreText 栅格化后合成为 RGBA 上传；PNG 用 CoreGraphics 解码；鼠标/键盘/剪贴板/回读均已接入。只验证 arm64。 |
| macOS arm64 | 已实测 | Metal、QuartzCore、AppKit、CoreText、CoreGraphics | 原生 Metal 窗口与离屏绘制，通过 CAMetalLayer 提交。 |
| Linux x86_64 | Xvfb + llvmpipe 实测，未真实 GPU 实测 | libX11、libGL（GLX）、libXft、libfontconfig、libgdk_pixbuf、libgobject、libglib、libc | 每窗口独立 X11 Display + GLX 上下文；Xft + fontconfig 字形；gdk-pixbuf 解码 PNG；X11 键鼠与指针抓取；剪贴板暂用 X11 cut buffer，未接入 CLIPBOARD/IME。arm64 未验证。 |

## macOS 验证记录（2026-12-19）

- 机器：Mac mini，macOS 15.6，`Darwin 24.6.0 arm64`，Apple M4。
- `wang check src/gui.wang` 通过。
- `wang test tests`：53 passed；`wang test tests --native`：53 passed。
- `examples/hello.wang`、`workbench.wang`、`docking.wang`、`batch.wang`、`mesh.wang` 均以 `--backend native --no-plugins` 构建并开启独立窗口，写出可查看的 BMP；batch 断言 20 个合批，hello 显示 Apple M4 且文本/中文/列表/图片像素正确。
- Windows 专用的 `*_hwnd.wang` 探针仍是 Win32 消息 harness，未在 macOS 运行。

## Linux 验证记录（2026-12-19，x86_64 / Xvfb + llvmpipe）

- 环境：Linux x86_64，`DISPLAY=:99.0` Xvfb，OpenGL 为 llvmpipe（LLVM 15.0.7，256 bits）软件光栅化；未在真实独显/驱动上实测。
- `wang check src/gui.wang` 通过；`wang test tests`：53 passed；`wang test tests --native`：53 passed。
- 探针 `tests/linux_host_probe.wang` 在 Xvfb 下开启独立窗口，外部 xdotool 注入输入，实测：左键按下/抬起、右键按下/抬起、字母键 `a/b/c` 及文本回传、滚轮上×3/下×2、指针移动 hover 坐标；窗口 move/resize 后客户区读回 640×420；client→root 与 root→client 坐标翻译；cut buffer 剪贴板写入/读回一致；指针 grab/ungrab 状态；切换 Noto Serif SC 命中仓库 bundled 字体；gdk-pixbuf PNG 解码；两帧 BMP 回读。
- `examples/hello.wang`、`workbench.wang`、`docking.wang`、`batch.wang`、`mesh.wang` 均开启独立窗口并写出 BMP；mesh 深度/叠加回读 `(121,121)=FF50D698`、`(99,85)=FF9676FF`，与 Windows 参考一致。
- 未验证：真实 GPU/驱动路径、arm64、IME、X11 CLIPBOARD 协议、多窗口原生拖拽与高 DPI。

## Linux 注意事项

- Linux 运行路径已在 Xvfb + llvmpipe 下跑通探针与共享逻辑；软件光栅化不等于生产 GPU 支持，真实显卡与 arm64 仍需补测。
- 依赖桌面常见的 X11/GLX/Xft/fontconfig/gdk-pixbuf 动态库；无这些库时 `Ptr.Resolve` 会失败。
- 不支持 IME 与 X11 CLIPBOARD 协议；剪贴板仅使用旧 cut buffer。

## macOS depth buffer fix (2026-12-19)

- `NSOpenGLPFAAccelerated`, `NSOpenGLPFADoubleBuffer` and `NSOpenGLPFADepthSize` are now emitted as a valid attribute list; previously a zero value terminated the list early, leaving no depth buffer and single-buffered output. The mesh depth/overlay probe now passes on Apple M4 (`near=0x50d698`, `UI=0x9676ff`).

## Native Metal host (`src/metal_host.wang`, macOS)

Pure Wang Metal backend (`import OperatingSystem;` + `Ptr.Resolve` only; no C/Rust/extern bridge, no OpenGL or software fallback).
- A `gui.window_backend(..., "metal")` frame can call `gui.backdrop` after drawing the background and before drawing foreground controls. It takes one reusable GPU snapshot before the first pane in the frame and applies a clipped weighted blur and tint. Unsupported backends return `false`.
- Create `gui.frosted_glass()` once for a UI container and call its `paint` method before drawing the controls. `configure(radius, tint, opacity)` accepts a radius from 1 to 24 pixels, RGB24 tint, and opacity from 0 to 256. Setting `enabled=false` skips the effect.
- An Apple M4 offscreen microbenchmark with a 1280×720 target and a 680×240 pane measured 656–687 μs per submission without glass and 843–864 μs with glass. The input had 40 colored rectangles and used two measured batches of 96 frames per mode after warmup.
- `gui.start_gpu_trace` and `gui.stop_gpu_trace` capture the window's Metal queue to an absolute Xcode `.gputrace` path. On macOS 14 and later, launch the development process with `MTL_CAPTURE_ENABLED=1`. The caller selects which frame(s) to commit while capture is active.
- API: `MetalHost` / `MetalImage` (`open`, `new_offscreen`, `begin`/`end`/`present`, `quad`, `rgba`, `triangle`, `line`, `clip`, `label` via CoreText/CoreGraphics, `png`, `blit`, `region`, `capture` BMP, `read_bgra`/`free_pixels`, `poll` with resize + `CAMetalLayer` drawable size update, `close`, `dispose_image`).
- Presentation renders to a shared BGRA8Unorm texture with alpha blending and scissor clipping. The same Metal command buffer copies that texture to the layer drawable and submits it for presentation. A later frame waits before reusing the upload buffer.
- Explicit non-fallback contract: `supports_glsl()` returns `false`; custom GLSL `mesh_shader` is not provided on Metal.
- `new_scene` creates a native color and depth target on the host command queue. `upload_mesh` copies packed positions and triangle indices into GPU buffers. `scene_mesh` takes a column-major matrix in Metal clip space and a flat RGB color. Use `scene_rgb` for an explicit object ID readback and `draw_scene` to composite the completed target. The same queue orders rendering and compositing.
- Call `begin_scene` or `begin_overlay_scene`, add meshes through `scene_mesh` or borrowed vertex streams through `scene_draw_stream`, then call `end_scene`. The matrix is 16 column-major float64 values and uses Metal clip-space depth. Positions are float32 XYZ. The stream accepts byte strides plus optional unsigned 16-bit or 32-bit triangle indices. It copies the borrowed bytes before returning. After a pass begins, `scene_viewport` and `scene_scissor` control its pixel bounds.
- Call `draw_scene` between the originating host's `begin` and `end`. It returns `true` if the composite is queued. The host retains the target through submission, so the caller can release the scene after a successful queue operation. For picking or diagnostics, `scene_read` copies a completed region into a caller-owned top-down BGRA8 buffer of at least `width × height × 4` bytes. Calls that read pixels wait for the GPU and belong outside the normal compositing path.
- `tests/metal_scene.test.wang` verifies depth order, clear color, invalid indices, exact RGB readback and compositing after the caller releases the scene. The updated window probe verifies drawable submission and scene pixels on Apple M4. Its requested 1920×1080 window had a 1920×953 client on this display.
- The existing 2D host tests cover clear color, clipping, triangles, and CoreText CJK and Latin text. The indexed scene and 2D host GPU reads both passed with Wang Release 1.0.0 native on Apple M4 for this change.
- Note: automated OS-level window screenshot via `screencapture` on the build host is blocked by Screen Recording (TCC) permission for the shell session; pixel verification uses Metal GPU readback (`getBytes:bytesPerRow:...`) and drawable presentation.
## Native DX12 host (`src/dx12_host.wang`, Windows x64)

Pure Wang Direct3D 12 backend (`import OperatingSystem;` + `Ptr` FFI + GDI text rasterization only; zero C/Rust/`extern` bridge, no OpenGL or software rendering fallback).
- API: `Dx12Host` / `Dx12Image` (`open`, `new_offscreen`, `begin`/`end`/`present`, `quad`, `rgba`, `triangle`, `line`, `clip`, `label`, `png`, `blit`, `region`, `capture` BMP, `read_bgra`/`free_pixels`, `poll` with resize, `close`, `dispose_image`). `supports_glsl()` returns `false`. The host compiles its own shaders using `D3DCompile`.
- Render path: root-signature 32-bit constants (`b0`, 16 DWORDs) + pixel-shader SRV descriptor table (`t0`) in a shader-visible `CBV_SRV_UAV` heap; separate solid / triangle / textured `D3D12_PIPELINE_STATE` objects (`D3D12_FILL_MODE_SOLID`, `CULL_MODE_NONE`, alpha blend); renders to an offscreen `B8G8R8A8_UNORM` texture and blits to the swap-chain back buffers (`FLIP_DISCARD`) with fence sync, or directly offscreen.
- Lifetime safety: textures referenced by in-flight draw batches are `IUnknown::AddRef`-pinned into `refsToRelease` and released only after `end()` has waited on the submission fence (and at `begin`/`close`), so disposing or reusing images right after drawing never causes GPU use-after-free or TDR (`DEVICE_HUNG`).
- Previous Windows x64 verification (NVIDIA RTX GPU via D3D12 hardware adapter) with Wang compiler containing the MSVC `HOSTED_C_OPTIONS` / git config fixes, across all three execution modes:
  - Pure AOT (`wang build-bin tests/dx12_window_probe.wang --no-plugins`): exit 0, `DX12_WINDOW_PROBE_OK`.
  - Hybrid AOT (`wang build-bin tests/dx12_window_probe.wang` with plugins): exit 0, `DX12_WINDOW_PROBE_OK`.
  - Interpreter (`wang run tests/dx12_window_probe.wang`): exit 0, `DX12_WINDOW_PROBE_OK`.
  - `tests/dx12_window_probe.wang` opens a real 640×360 window, renders 30 frames (solid quads, scissor-clipped quad, thick line, triangle, Latin+CJK `label` uploaded as SRV texture, `blit` + `dispose_image` before `end()` to stress lifetime pinning), checks 6 pixel assertions via `read_bgra`, and writes `build/dx12-window-probe.bmp` (`921654` bytes).
