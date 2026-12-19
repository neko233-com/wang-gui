# 平台宿主边界

全部系统 ABI 集中在 `src/windows.wang`。`gui.wang` 及其余源码只通过该模块的公开函数访问系统服务；`tests/source.test.wang` 检查纯 Wang 边界和允许的系统库清单。

| 平台 | 状态 | 系统库 | 说明 |
| --- | --- | --- | --- |
| Windows x64 | 已实测 | Win32、WGL、GDI、GDI+、DWM | 原宿主，OpenGL 兼容上下文；字形用 GDI 栅格化，PNG 用 GDI+。 |
| macOS arm64 | 已实测 | AppKit、OpenGL.framework、CoreText、CoreGraphics、libobjc、libSystem | AppKit 窗口 + `NSOpenGLView` legacy profile；文字用 CoreText 栅格化后合成为 RGBA 上传；PNG 用 CoreGraphics 解码；鼠标/键盘/剪贴板/回读均已接入。只验证 arm64。 |
| Linux x86_64 / arm64 | 已实现，未硬件实测 | libX11、libGL（GLX）、libXft、libfontconfig、libgdk_pixbuf、libgobject、libglib、libc | 每窗口独立 X11 Display + GLX 上下文；Xft + fontconfig 字形；gdk-pixbuf 解码 PNG；X11 键鼠与指针抓取；剪贴板暂用 X11 cut buffer，未接入 CLIPBOARD/IME。 |

## macOS 验证记录（2026-12-19）

- 机器：Mac mini，macOS 15.6，`Darwin 24.6.0 arm64`，Apple M4。
- `wang check src/gui.wang` 通过。
- `wang test tests`：53 passed；`wang test tests --native`：53 passed。
- `examples/hello.wang`、`workbench.wang`、`docking.wang`、`batch.wang`、`mesh.wang` 均以 `--backend native --no-plugins` 构建并开启独立窗口，写出可查看的 BMP；batch 断言 20 个合批，hello 显示 Apple M4 且文本/中文/列表/图片像素正确。
- Windows 专用的 `*_hwnd.wang` 探针仍是 Win32 消息 harness，未在 macOS 运行。

## Linux 注意事项

- Linux 分支已通过 `wang check` 类型检查并在 macOS 测试覆盖共享逻辑；Linux 运行路径尚未在 Linux 主机实测，不应宣称生产支持。
- 依赖桌面常见的 X11/GLX/Xft/fontconfig/gdk-pixbuf 动态库；无这些库时 `Ptr.Resolve` 会失败。
- 不支持 IME 与 X11 CLIPBOARD 协议；剪贴板仅使用旧 cut buffer。

## macOS depth buffer fix (2026-12-19)

- `NSOpenGLPFAAccelerated`, `NSOpenGLPFADoubleBuffer` and `NSOpenGLPFADepthSize` are now emitted as a valid attribute list; previously a zero value terminated the list early, leaving no depth buffer and single-buffered output. The mesh depth/overlay probe now passes on Apple M4 (`near=0x50d698`, `UI=0x9676ff`).
