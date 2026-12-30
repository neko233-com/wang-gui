# wang-gui

原生 Wang GPU 界面库。库源码、事件循环、控件、文本缓存、绘制和平台入口均为 `.wang`，不加载自定义插件，不用 WebView 或其他语言的 UI 宿主。Windows x64 与 macOS arm64 已实测；Linux X11/GLX/Xft 宿主已实现但尚未硬件验证。兼容 OpenGL 宿主集中在 `src/Windows.wang`；此外新增纯 Wang 原生 Metal 宿主 `src/MetalHost.wang`（macOS，不经 OpenGL）。Windows x64 也可显式选择 `src/Dx12Host.wang` 的 Direct3D 12 后端。控件通过宿主接口绘制。API 不是 GPUI 的二进制或源码兼容层。详见 [docs/platforms.md](docs/platforms.md)。

[Agent skill / Agent 开发指南](.agents/skills/wang-gui/SKILL.md) · [Generated API reference / 双语 API 参考](docs/api-reference.md)

## 使用

`v0.7.0` 使用 Wang 1.0.10 的 `const` / `var` 和 PascalCase 注解（如 `@Version`、`@Test`）。用 PowerShell 7 在仓库根目录执行下文命令。[`scripts/resolve-wang.ps1`](scripts/resolve-wang.ps1) 默认从 PATH 选择用户全局安装的最新 Wang，并通过 `wang refactor migrate-syntax --help` 检查语法支持。可通过 `-WangExe` 参数或 `WANG_EXE` 环境变量指定编译器文件路径，参数优先，指定无效时终止。

在 `wang.toml` 中指定稳定发布标签，通过 `wang.lock` 固定标签指向的完整提交。首次安装或升级时运行 `wang get --update .`，核对并验证后将清单与锁文件一起提交。缓存就绪后使用 `wang get .`。历史标签 `v0.6.0` 保持不变，需配套旧版编译器。

```toml
[dependencies]
gui = { git = "https://github.com/neko233-com/wang-gui", tag = "v0.7.0" }
```

### v0.7.0 升级

从旧版迁移时，先升级编译器和依赖。用 `wang refactor migrate-syntax <文件.wang>` 查看只读预览，再审核源码和字符串反射键。不可变绑定写成 `const`，可变绑定写成 `var`，注解的每段使用 PascalCase。若需回滚，同时恢复原编译器、工程清单、依赖锁和对应源码。

新增的虚拟网格、资产多选、重命名检查和拖放沿用稳定 GUID。拖放只产生待处理结果，由应用复核后执行实际修改。Wang 1.0.11 的 Dev 检查器须独立声明规范别名 `GuiDev`、官方仓库 `dev` 子目录及精确 v3 锁定版本，普通 GUI 与 Release 不启动或保留检查器；旧别名及 v2 锁明确拒绝。源码测试按包内真实 Wang 文件检查控件依赖，继续拒绝路径越界、控件直接调用平台绑定和外部桥接。

### Sampled GPU glass / GPU 采样玻璃（v0.7.0）

`glass_material` samples an immutable drawn GPU scene once per frame and applies bounded blur, a rounded mask, radial edge displacement and a directional rim. Actual M4 Metal **and CGL** verified 640×320, four panes / one copy / 647 lens-difference pixels on both; explicit solid fallback required on unsupported DX12 or reduced-transparency preference. [Material order, bounds and evidence](docs/components.md#gpu-glass-material). Independent custom material, not an Apple system API. `label_mask_sized` adds transparent cached glyph drawing over glass; local `alpha_box` scrims preserve readability without another snapshot. Actual Metal/CGL mask proof over light/dark/glass, DX12 uses explicit text fallback.

### Compact editor controls / 紧凑编辑器控件（v0.7.0）

`label_sized`, `button_sized` and `draw_icon` compose dense tree rows, tabs and timeline toolbars without a new native backend or image assets. Existing controls keep their original sizes. Synthetic native Metal and CGL GPU readback (640×240, Apple M4) passed, plus focused VM/native 8/8 each. See [compact controls and limits](docs/components.md#compact-controls). Scoped main increment; no Windows/Linux rerun or full release sign-off.

### Timeline axis / 时间轴（v0.7.0）

`timeline_axis`, `timeline_view`, `timeline_pixel`, `timeline_unit`, `timeline_zoom`, `timeline_pan`, `timeline_ticks`, `timeline_snap`, and `timeline_ruler` provide bounded integer timeline geometry and a themed, clipped native ruler. Scoped geometry/source tests 6/6 per VM/native lane and actual Metal/CGL pixel readback on Apple M4. See [timeline axis](docs/components.md#timeline-axis). Application-owned animation events and keyframes are unchanged.

### Captured splitter / 分隔条（v0.7.0）

Reusable bounded horizontal/vertical splitter geometry, exact hit/resize cursor, native focus gate, release-coordinate commit and rollback on focus/capture loss. Scoped VM/native 7/7 per lane; actual M4 Metal/CGL separator pixel readback and unfocused refusal passed. Focused physical drag remains unverified. [Splitter API and limits](docs/components.md#splitter-control).

### Stable tree rows / 层级虚拟列表（v0.7.0）

`tree_*` provides stable-ID hierarchy projection, expansion/filter ancestor paths, selection/rebuild preservation, visible-row navigation and clipped native row rendering. Synthetic 1001-node model rendered only **4** rows and **5** clipped hits; actual Metal/CGL BMP pixel proof, focused VM/native 7/7 each. [Tree API and bounds](docs/components.md#tree-rows). Large collections should be paged above the explicit per-tree cap.

### v0.6.0 Metal 场景

Metal 宿主支持带深度的离屏场景。渲染到独立目标后，可在原生窗口的 UI 绘制中合成，也可显式读回 RGB 对象 ID。接口覆盖固定索引网格、逐帧顶点流、视口、裁剪和局部 BGRA 读回。 [接口及验证](docs/platforms.md#native-metal-host-srcmetal_hostwang-macos)

### 从 v0.3.3 迁移

- 用 `dock_index(tree,id)`、`cache_index(cache,id)`、`cache_buffer_index(cache,id)` 查询槽位。无效句柄返回 -1。跨结构变动保存句柄，下次访问时重新查槽。见 [停靠树](docs/dock.md)。
- `tracks_append(axis,mode,value)` 代替创建再添加，返回的非负下标用于访问 `axis.items`。`tracks_append_detached` 复制解绑轨道的约束，失败返回 -1。缓存重放改为 `replay(window,cache,id)`。见 [布局和缓存](docs/components.md)。
- 直接导入 viewport 的调用方可在当前作用域内读取 `stack.frames.Get(stack.depth)`。不要在出栈或复用后保存旧引用。

该迁移阶段在 macOS arm64 验证了 dock、retained、tracks、viewport、text_flow、package 和 source 的 VM 与 native 用例，修复了 8 个借用逃逸。当时的只读借用写入问题已在后续阶段修复，见 [验收记录](PLAN.md)。升级失败时将依赖声明与锁文件一起恢复至原版本。

应用使用 `import gui;`。参照 `examples/Hello.wang` 把示例第一行改成包导入。入口 `gui.window` 返回窗口，循环调用 `poll`，有输入或需要重绘时用 `begin` → 组件 → `present`，关闭时调用 `shutdown`。每个窗口使用独立的 HWND、DC、WGL 上下文、命中区、字体纹理缓存和绘制队列。坐标统一使用物理像素。

## 多窗口和嵌套停靠

[Terrain Studio 示例](examples/Docking.wang) 演示独立窗口与[停靠树](docs/dock.md)。拖动页签到边缘进行水平或垂直分割，拖到中心合并，同组内可重排。拖出窗口创建浮窗，按住 Ctrl 拖动整组。拖动分隔条调整大小，Esc 取消，关闭浮窗将其内容送回主窗口。

- 在同一 UI 线程为每个窗口分别调用 `poll`，再处理输入并绘制脏窗口。输入按 HWND 分派。可用 `move_window(v,x,y,w,h)` 设置屏幕位置和外框尺寸，下次轮询后读取客户区尺寸。
- 框架在绘制提交时绑定目标上下文，可交错提交不同窗口的普通图元。纹理用 `texture_for(v,path)` 创建，`owns_texture(v,t)` 检查归属，`release_texture_for(v,t)` 拒绝释放其他窗口的纹理。旧版无窗口参数的资源接口使用当前上下文，先检查 `activate(v)` 返回值。切换窗口前结束网格、着色器和纹理绘制组。关闭前在原窗口释放应用创建的资源，每个窗口单独调用 `shutdown`。
- 用 `dock_create` 建树，`dock_add` 注册面板，`dock_layout` 按窗口计算布局。按下时用 `drag_start` 捕获鼠标，在源窗口每次轮询后调用 `drag_update`。有新样点时依次向候选窗口调用 `drag_over`，命中即停。松开时以最终坐标执行 `drag_drop`。捕获丢失或 Esc 会取消。应用负责创建和回收原生窗口。
- `dock_save` 和 `dock_restore` 以 WGD1 文本保存和恢复结构。应用单独保存内容和窗口位置。无效快照保留现有布局。已测试 40 组深层嵌套。
- 自行构造后端替身时参照 [Headless.wang](tests/Headless.wang) 初始化 Host 的 stream 和 current。直接构造 Image 或 Program 时需记录 owner。

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w build-bin examples/Docking.wang --backend native --no-plugins -o build/docking
& ./build/docking/wang-gui.exe
foreach ($test in 'multi_window_hwnd','studio_hwnd','dock_drag_hwnd') {
    & $w build-bin "tests/$test.wang" --backend native --no-plugins -o "build/$test"
    if ($test -eq 'dock_drag_hwnd') { & "./build/$test/wang-gui.exe" }
    else { & "./build/$test/wang-gui.exe" "$PWD/build/$test/main.bmp" "$PWD/build/$test/second.bmp" }
}
```

探针只向自己创建的窗口投递消息。运行时让测试窗口保持可见，避免遮挡影响跨窗命中。

- `box / tri / line / clip` 提交原生 OpenGL 几何和裁剪，`label / button` 使用字形纹理；`hit` 注册区域，按绘制逆序命中。`picture` 复用上一张 PNG 纹理。
- `gui.origin(v,x,y)` 将后续 2D 组件原点**设为**客户区物理像素 (x,y)，不是累加。几何、文字、图片、纹理目标、裁剪、点击区和分隔条都按此平移；宽高、纹理来源、网格矩阵、鼠标事件坐标不变。原点切换不会移动先前已注册的区域或裁剪框。离开面板时显式 `gui.clip(v,0,0,0,0);` 清除裁剪，再 `gui.origin(v,0,0);` 恢复全局原点。每次 begin 和 present 也会重置原点。用 Ui 字面量构造测试数据时需初始化 origin_x / origin_y 为零。
- `search / filter / scroll / select_index / list`：过滤后只保存原列表索引。活跃选择和键盘焦点分离。筛选或滚动不改变已选索引，重新排序数据后由调用者按业务 ID 映射回来。`list` 每次只构建一个搜索区域与可见行。
- 平台 ABI 边界：`src/Windows.wang`（Windows Win32 / WGL / GDI / GDI+，macOS AppKit / NSOpenGLView / CoreText / CoreGraphics，Linux X11 / GLX / Xft / fontconfig / gdk-pixbuf）、`src/Dx12Host.wang`（Windows x64 Direct3D 12 / DXGI / D3DCompiler）与 `src/MetalHost.wang`（macOS 原生 Metal：MTLDevice / MSL 运行期编译 / 管线状态 / Shared 纹理与裁剪 / CoreText 字形纹理 / CAMetalLayer `presentDrawable`）。仅字形栅格化和 PNG 解码走系统库；不向屏幕拷贝 CPU 合成的整帧。硬件像素格式不可用则报错，不改走软件模拟。`capture_path` 为一次性显式测试输出：写入当前 OpenGL backbuffer 的 BGRX/BGRA BMP，调用者指定可信路径。
- `Windows.wang` 宿主使用 OpenGL 兼容上下文。显式的 `d3d12` 由 `Dx12Host.wang` 提供，`MetalHost.wang` 使用原生 Metal（`supports_glsl()` 恒为 `false`，不提供 `mesh_shader` GLSL 入口、不静默回退 OpenGL/软件）；同线程多窗口、常规键鼠，支持系统字体和进程私有字体，不含无障碍树、富文本和完整 IME 编辑器。纹理缓存最多 320 条标签。未进行多小时资源压测。

## 组合视图

查看 [Wavebank 示例](examples/Workbench.wang)、[组件与缓存用法](docs/components.md)和[只导入包入口的测试](tests/Package.test.wang)。参考 [GPUI](https://docs.rs/gpui/latest/gpui/) 的滚动、列表和交互模型以及 [GPUI Fast](https://github.com/longbridge/gpui-fast) 的布局复用思路。这里的接口使用 Wang，宿主保留对输入和重绘时机的控制。

每个滚动区域创建一次 `const s=gui.scroll_handle();`。先处理输入，例如 `gui.scroll_by(s,0,-v.wheel*36);`，再在 begin 和 present 之间调用以下代码。滚动偏移为正数，内容坐标从零开始。

```wang
if(gui.push_view(v,s,20,40,300,200,300,1200,"hidden","auto")){
    gui.button(v,"save",10,180,240,"Save",0xffffff,0x217460);
    gui.pop_view(v);
    gui.scrollbars(v,s,20,40,6,0x192128,0x83ddbf);
}
```

- `push_view(v,s,x,y,w,h,contentW,contentH,modeX,modeY)` 每轴允许 visible、hidden、auto、scroll。visible 继承外层裁剪，hidden 只裁剪，auto 溢出时显示滚动条，scroll 始终显示。滚动条覆盖视口内边缘。成功入栈后即使完全不可见也需 pop。无效参数返回 false，栈保持原状。
- `scroll_to`、`reveal(s,x,y,w,h)` 支持跳转和焦点跟随。将 `s.restX/s.restY` 交给外层 scroll_by 即可继续滚动。拖动时给 `drag_thumb(s,vertical,start)` 传滑块起点相对轨道的像素值。滚动后重新布局。视口每轴最大 10⁹ px，内容最大 2⁶⁰ px，向 GPU 只提交可见附近的元素。
- `clip` 只替换当前范围内的裁剪。宽为零恢复当前范围。命中与光标区域都受裁剪影响。用 `push_popup(v,x,y,anchorH,w,h)` 在锚点下方打开弹层，可自动翻转并限制在窗口内。弹层应最后画，成功后以 `pop_view` 恢复。手工构造 Ui 时新增字段 `views:vp.stack()`，见 tests/Headless.wang。
- Git 用户只需 `import gui;`。文档中 tracks、virtual_list、text_flow、events、retained 的函数分别加 `tracks_`、`rows_`、`text_`、`events_`、`cache_` 前缀，参数顺序相同。例如 `gui.rows_uniform(1000000,48)`。需要呈现时用 `gui.replay(v,c,id)` 重放。缓存跳过未变更的布局和绘制命令构建，WGL 仍提交完整帧。

## 独立验证

以下命令在仓库根目录运行。Wavebank 展示百万条合成信号，支持滚轮、点击、Tab、方向键、Home、End 和翻页。去掉 BMP 参数可交互操作。Windows x64 在 RTX 2080 SUPER 上通过解释器与 native 各 53 项测试、真实窗口裁剪和弹层点击、两帧缓存重放与示例首帧回读。2026-12-19 macOS 15.6 arm64（Apple M4）通过解释器与 native 各 53 项测试，并实测 hello / workbench / docking / batch / mesh 的独立窗口与 BMP 回读；同日 Linux x86_64 在 Xvfb + llvmpipe 下通过解释器与 native 各 53 项测试，探针覆盖输入、指针抓取、缩放移动、字体切换、剪贴板、光标、PNG/BMP 回读，真实 GPU 与 arm64 尚未实测。

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w test tests
& $w test tests --native
& $w build-bin tests/OverflowHwnd.wang --backend native --no-plugins -o build/overflow
& ./build/overflow/wang-gui.exe "$PWD/build/overflow/frame.bmp"
& $w build-bin examples/Workbench.wang --backend native --no-plugins -o build/workbench
& ./build/workbench/wang-gui.exe "$PWD/build/workbench/frame.bmp"
```

Windows 可用 `gui.poll_shift_alt(v,65)` 代替本次 `gui.poll(v)`，仅为本窗口接收 Shift+Alt+A 的首次按下，按住不连发。字母参数限 65–90；默认 poll 不启用。不是系统热键，键盘布局切换等系统保留组合可能优先处理。

同一入口在字母参数有效时也接管本窗口的 **Shift+F10**（`v.key==121`）和 **Menu**（`v.key==93`），不含 Ctrl 或 Alt。只返回首次按下，已接管按键的重复和抬起不进入系统菜单，即使先松开 Shift 或下一轮切回普通 poll。单独 F10 仍走原生路径；子窗口自行处理这两个按键。手工构造 `gpu.Host` 的测试替身需将 `context_f10` 和 `context_apps` 初始化为 false。

独立探针仅向自己的窗口投递按键，要求客户区至少 1920×1080；若进入模态循环，独立任务约 12 秒后以退出码 124 结束探针。

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w run tests/ContextHwnd.wang
& $w build-bin tests/ContextHwnd.wang --backend native --no-plugins -o build/context
& ./build/context/wang-gui.exe
```

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w check src/Gui.wang
& $w test tests
& $w test tests --native
& $w build-bin tests/OriginHwnd.wang --backend native --no-plugins -o build/origin
& ./build/origin/wang-gui.exe "$pwd/../BlackEngine/assets/branding/default/icon-32.png" "$pwd/build/origin/panels.bmp"
& $w build-bin examples/Hello.wang --backend native --no-plugins -o build/demo
& ./build/demo/wang-gui.exe "$pwd/build/proof.bmp"
openspec validate --all --strict --no-interactive
```

不传最后的 BMP 路径为交互示例：滚轮移动，键入筛选，退格清空，点击输出匹配索引，Esc 退出。2026-12-12 Windows x64 / NVIDIA GeForce RTX 5070 Ti：解释器及 native 各 5/5（含纯 Wang 回归检查）；独立示例 1000 条数据仅 9 个命中区（8 行 + 搜索），GPU 回读见本机 `build/proof.bmp`。消费方 BlackEngine-Editor 的 `verify.ps1` 另测真实窗口消息、设备筛选、键鼠和多帧回读。

## 受信三角形批次（Windows x64）

`begin_mesh(v)`、任意次 `mesh(v, matrix, rgb, positions, stride, normals, normalStride, indices, code, count)`、`end_mesh()` 必须配对，位于 `begin` 与 `present` 之间，不可嵌套。矩阵是列主序 16 个 float64，输出屏幕像素坐标，深度 ±100000，z 大者在前。每帧清理深度，保留裁剪框，结束后恢复 2D 变换。位置与可选法线为 float32 三分量，步长是字节数；无索引用空指针，否则使用无符号 8/16/32 位索引（5121/5123/5125）。count 是提交的顶点或索引总数，必须为 3 的正整数倍。带法线使用方向光，否则只用 RGB。

这是底层借用指针 API，**调用者须保证生命周期、地址、长度、索引、步长及浮点合法**，不可直接传入文件内容。消费方 Editor 在提交前校验 GLB。实测独立示例先绘制绿色近三角，再用红色远三角覆盖，最后叠加紫色 UI；RTX 5070 Ti 回读像素 (121,121) 为 FF50D698，(99,85) 为 FF9676FF。

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w build-bin examples/Mesh.wang --backend native --no-plugins -o build/mesh
& ./build/mesh/wang-gui.exe "$pwd/build/mesh.bmp"
```


## 纯 Wang 2D 合批（Windows x64）

`src/Gui.wang` 实现布局、控件和缓存，`src/Windows.wang` 直接调用系统 Win32 / WGL。wang.toml 无外部依赖。库、示例和测试只有 Wang 源码；系统 DLL 和显卡驱动由操作系统提供，不是仓库内另写的宿主。这个边界不代表所有平台后端都已实现。

相邻、同图元类型的矩形、三角形或线共享一次 OpenGL begin/end，最多 4096 顶点；不按颜色排序、不拆图元。切换裁剪、贴图（含字形生成和销毁）、网格、回读或交换缓冲前结束当前批次。使用 gui.begin / gui.present 配对调用，期间不要插入原生 GL 命令。v.host.batches 是当前帧已结束的纯色批次数，不含纹理/3D，不等同于驱动实际绘制次数。

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w check examples/Batch.wang
& $w build-bin examples/Batch.wang --backend native --no-plugins -o build/batch
& ./build/batch/wang-gui.exe "$pwd/build/batch.bmp"
```

2026-12-12，Windows x64 / RTX 5070 Ti，固定面板含 16,384 格子、背景、裁剪、三角形、线、标签与尾部色块：16,389 个纯色图元合为 20 批。程序每帧断言批次数和尾部清空，最后一帧回读 GPU。新旧各跑 9 次、交替顺序，每次预热 5 帧后取 50 帧提交均值，这 9 个均值的中位数为 847 → 712 微秒。仅计 CPU 调用 panel 的时间，不含交换、回读，不是整帧 GPU 耗时或游戏 FPS。原型的交错客户端数组在此驱动上更慢，未采用。原始记录见本机 build/batch-final.json；新旧 batch、hello、mesh 三组 BMP 各自逐字节相同。

## 纯 Wang 边界检查

在库根目录运行上述两条测试命令。`tests/Source.test.wang` 自身也是 Wang，遍历 src，拒绝混入其他语言文件，检查包中没有新增依赖或构建钩子，并检查常见的外部宿主导入、控件越层绑定和非系统 DLL 调用。它按当前源码书写约定检查，不是语法解析器或安全沙箱。新增平台应同时评审新的 .wang 宿主、系统 API 清单与硬件实测，不能通过在工具脚本中生成宿主绕开检查。

2026-12-12：新编译器下不加载插件，batch 示例在 RTX 5070 Ti 上重新回读，和修复前 BMP 的 SHA-256 均为 CA8047FFB191EA8D4D7DAD5051EC1F41E51992C632901DFF64CCE7DBC00F6A13。

## 私有字族与图片区域

Editor 在首次绘制前调用 `gui.typeface(v,"BlackEngine Sans")`，也可切到 `"BlackEngine Serif"`。请按 [字体说明](fonts/private/README.md) 将对应 TTF 和许可放在应用 fonts 目录。切换失败返回 false，调用方应检查返回值。私有模式按字形索引绘制，不链接系统替代字体。Hub 原版 Noto 与 System 选项是另一种策略。原生区域采样、平铺和字体切换可运行相邻 Editor 的 `pwsh -NoProfile -File verify-review.ps1` 验证（在 Editor 仓库根目录）。

## 四角投影纹理批次（Windows x64）

在同一个 `gui.begin` / `gui.present` 帧内使用。先准备好纹理和裁剪，`regions_begin` 与 `regions_end` 必须配对、不可嵌套。中途只提交同纹理的 `region`、`projective_region`、`projective_triangle`，不切换裁剪、不插入其他绘制或释放纹理。换图时先结束当前批次。例：

```wang
gui.origin(v,100,100);
gui.clip(v,0,0,640,480);
gui.regions_begin(v,t,true);
const ok=gui.projective_region(v,t,0,0,t.width,t.height,
    0.0,0.0,1.0, 400.0,100.0,2.0,
    400.0,300.0,2.0, 0.0,400.0,1.0, 0xffffff,200);
gui.regions_end(v);
gui.clip(v,0,0,0,0);
gui.origin(v,0,0);
```

- 前四个 `int64` 是纹理源像素的 left、top、width、height。后面四组 `(x,y,w)` 均为 `float64`，对应源左上、右上、右下、左下。目标使用已投影的面板局部物理像素，自动加一次原点；w 是每角正相机深度，**不是倒数**，正交或普通 UI 用 1.0。四角须构成凸四边形，可顺时针或逆时针。按 0–2 对角线分为两三角形，由 GPU 按各角 1/w 权重插值 UV。
- 末尾两个 `int64` 分别是 `0xRRGGBB` 和 0–255 的不透明度，逐通道乘非预乘 RGBA 纹理，按提交顺序混合。w 不参与遮挡或排序，调用者负责相机近面处理。普通 `region` 不继承前一张的染色。批次结束恢复先前 GL 状态。
- `regions_begin` 第三个参数 true 为点采样，false 为线性采样。UV 使用源矩形边缘，线性采样的图集需要在相邻区域间预留扩边。
- `projective_region` 返回 `bool`。没有匹配批次、纹理无效、源越界或空、目标退化/非凸、颜色或不透明度越界、平移后的坐标绝对值超过 10¹²、w 不在 [10⁻¹², 10¹²] 或非有限数值均返回 false，不提交任何顶点；透明度为零的有效调用返回 true。

独立探针创建自己的 4×4 测试纹理，要求窗口客户区至少 1920×1080，直接回读 GPU，逐点比对透视采样、镜像、平移、裁剪、叠色、透明度、线性过滤与无效提交，并检查 GL 状态：

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w run tests/ProjectiveHwnd.wang
& $w build-bin tests/ProjectiveHwnd.wang --backend native --no-plugins -o build/projective
& ./build/projective/wang-gui.exe
```

2026-12-13，Windows x64 / NVIDIA GeForce RTX 5070 Ti，客户区 1978×1144。解释器与 native 各通过 100 个透视采样点（其中 42 个与仿射结果不同）、18 个其他像素和 GL 状态断言。点采样与纯色要求逐通道完全一致；半透明混合及线性采样允许每通道误差 1。探针不依赖外部资源，不测动画求值或模型遮挡。

### 自定义 UV 的透视三角形（Windows x64）

`gui.projective_triangle` 在同一批次内按顺序绘制一个纹理三角形，与普通矩形和透视四边形共用采样、裁剪和非预乘透明混合。示例：

```wang
gui.regions_begin(v,t,true);
const ok=gui.projective_triangle(v,t,0,0,t.width,t.height,
    0.0,0.0,1.0,0.25,0.25,
    480.0,0.0,2.0,1.0,0.25,
    0.0,480.0,4.0,0.25,1.0,
    0xffffff,255);
gui.regions_end(v);
```

- 源矩形 `left,top,width,height` 与末尾 `rgb,alpha` 均为 `int64`，含义和范围同四边形。中间三组 `(x,y,w,u,v)` 均为 `float64`；已投影的 x、y 只加一次面板原点。w 是相机深度，不是倒数；GPU 按 1/w 插值纹理坐标，不做深度排序。
- u、v 必须是 [0,1] 内的有限数，(0,0) 和 (1,1) 对应**所选源矩形**的左上与右下边缘，非整图、非纹素中心。精确取边或线性采样时注意图集扩边。允许固定 UV 和两种绕序；相邻三角形须复用相同的共享顶点坐标及深度，纹理连续时也复用 UV。
- 返回 `bool`。投影面积为零、UV 无效，或违反四边形的批次、源矩形、坐标、深度、颜色、透明度限制时返回 false，不提交任何顶点。通过校验且透明度为零时返回 true，不绘制。

独立探针使用 8×4 自建纹理，在至少 1920×1080 的客户区回读 GPU 像素。使用整数重心权重核对非仿射采样，逐点检查 438 组共享边及其左右邻点，并检查裁剪、半透明叠色、无效提交、普通矩形及线性采样。

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w run tests/ProjectiveTriangleHwnd.wang
& $w build-bin tests/ProjectiveTriangleHwnd.wang --backend native --no-plugins -o build/projective-triangle
& ./build/projective-triangle/wang-gui.exe
```

## Windows 视图启动与滚轮
`gui.maximized_window(name,w,h)` 按工作区最大化启动，w/h 为还原尺寸。普通 `gui.window` 保留窗口模式。滚轮残量按窗口累计，失去焦点时清除。Editor 用 verify-maximized.ps1、tests/scene.ps1 验证窗口还原与高精度滚轮。

## Windows 拖动消息（可选）

拖动开始且调用方已取得鼠标捕获时调用 `gui.drag_samples(v,true)`。随后 `gui.poll(v)` 可返回本窗口的移动（`v.key==512`）和左键弹起（`v.key==514`）。两者的 `v.host.x`、`v.host.y` 是消息携带的有符号客户区物理像素，可为负；不重新查询系统光标，也不命中控件，`v.target` 为空。结束位置应使用 514 的坐标，而不是上次移动样点。组合键应由调用方在拖动开始时记录。

默认关闭。松开、取消、失焦或丢失捕获时由调用方调用 `gui.drag_samples(v,false)` 并处理自己的捕获和重绘；本接口本身不捕获鼠标或改变系统输入状态。除 Windows 自身的移动合并外，每次 poll 最多合并 256 条连续、同 HWND 的移动，不越过本窗口的按键、弹起或子窗口消息，其他顶层窗口的消息留给各自的 poll。

Windows x64 独立验证（只向测试窗口和它的隐藏子窗口投递消息，不移动系统鼠标）：

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w build-bin tests/DragSamples.wang --backend native --no-plugins -o build/drag-samples
& ./build/drag-samples/wang-gui.exe
```

## 菜单悬停采样（Windows x64）

无需分隔条。在每次绘制弹层时，于 `gui.begin(v)` 之后调用 `gui.hover_samples(v,true)`；每次 begin 都会清除上一帧的请求。关闭弹层后不再登记即可。同一窗口内该开关共享，`false` 取消被动采样，不取消分隔条光标。

下一次 `gui.poll(v)` 后，仅在 `v.host.hover` 为真时读取 `v.host.hover_x`、`v.host.hover_y`，它们是该窗口移动消息的有符号客户区物理像素，不是点击坐标。采样不产生按键或点击，不强制重绘；控件按需设置 `v.dirty`。若同一次 poll 也有点击或键盘事件，优先处理该事件。拖动采样优先，暂停悬停。分隔条也可能启用此通道，只在控件可见时使用结果。下方 resize_hwnd 探针同时检查未注册分隔条的菜单。

## 分隔条悬停光标（Windows x64）

`gui.resize_zone(v,x,y,w,h,vertical)` 只提示可拖动方向，不增加命中区域。每次 `gui.begin` 都会清空上帧提示，在目标 `gui.hit` **之后**调用，弹层和遮罩的 `hit` 放在它们后面：

```wang
gui.hit(v,"ResizeLeft",left-1,56,6,bottom-56);
gui.resize_zone(v,left-1,56,6,bottom-56,false);
gui.hit(v,"ResizeDock",0,bottom-1,right,6);
gui.resize_zone(v,0,bottom-1,right,6,true);
```

`vertical` 表示移动方向：`false` 左右移动，`true` 上下移动。后注册的重叠提示优先，后注册的普通命中区覆盖其下的提示；仅画矩形而不注册 `hit` 不会遮挡。处理本窗口下次 `WM_MOUSEMOVE` 时，使用消息的有符号客户区坐标，不查询桌面指针位置，不增加输入事件。开启 `drag_samples` 期间悬停提示暂停。未注册的应用不接管光标。

独立验证仅向探针自身的窗口发消息，不移动鼠标：

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w build-bin tests/ResizeHwnd.wang --backend native --no-plugins -o build/resize-probe
& ./build/resize-probe/wang-gui.exe
```

## 可编程网格通道（Windows x64 / WGL）

在窗口创建后、没有开放绘制批次时调用一次 `const shader=gui.mesh_shader(vertex,fragment);`。只传应用自带的可信 GLSL 1.20 源码，不拼接外部项目或用户输入。顶点着色器可以使用 `gl_Vertex`、`gl_ModelViewProjectionMatrix`、`gl_Color` 和已提交的 `gl_Normal`；没有新增 UV 流。空占位值 `gui.blank_shader()` 不需要窗口。**先检查 `shader.error`**：空串才可绑定，非空表示未初始化、没有当前上下文、驱动入口缺失、编译或链接失败，或已释放。编译和链接错误含阶段和至多 4095 字节的驱动日志，不自动替换为固定管线。

```wang
gui.begin_mesh(v);
gui.begin_shader(shader,texture);
gui.mesh_uniform(shader,"tint",1.0,0.5,0.75,1.0);
gui.mesh(v,m,0xffffff,pos,12,normals,12,Ptr.Null(),0,3);
gui.end_shader(shader);
// 此处可继续普通 mesh，或开始下一组着色。
gui.end_mesh();
```

- 每组必须配对且不可嵌套；在原窗口、原线程使用。保持已有深度与裁剪，结束时恢复程序、纹理单元与采样参数、模型视图、客户顶点数组与颜色状态。无需着色的 ID 绘制直接调用原 `mesh`。
- `texture` 为借用的 `gui.Texture`，绑定至默认 `sampler2D` 单元 0，双向重复、缩放线性过滤，不翻转、不预乘、不做颜色空间转换。无图时传 `gui.blank()` 并让着色器跳过采样。结束前不得释放纹理。
- `mesh_uniform` 只设置 `vec4`，四个 `float64` 必须为有限且可转为有限 float32。按程序缓存位置，未激活或不存在的名称忽略。值保留至下次设置，使用方需为每种材质写全所需参数。
- 在组外、关闭窗口之前调用 `gui.release_shader(shader)`，可重复调用。纹理由拥有者单独释放。

独立探针在自己的窗口创建测试纹理，检查上下文缺失、编译与链接失败、位置缓存、GL 状态、多次绑定、着色与普通网格深度、裁剪和 UI 回读：

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w run tests/MeshShaderHwnd.wang
& $w build-bin tests/MeshShaderHwnd.wang --backend native --no-plugins -o build/mesh-shader
& ./build/mesh-shader/wang-gui.exe
```

2026-12-13 Windows x64 / NVIDIA GeForce RTX 5070 Ti，解释器与 native 各通过上述探针的 5 个像素断言、程序及纹理状态还原、浮点转换、错误和释放路径；库套件各 11/11，native 无 unsupported。已有 projective 探针两端仍通过，原生 mesh 示例的近处及 UI 像素仍为 FF50D698、FF9676FF。只验证了本机兼容上下文，不代表其他显卡或平台。

### macOS native PNG color/alpha parity

`tests/NativePngColor.wang` writes three tiny synthetic PNG swatches, then verifies actual rigid-region and projective-triangle framebuffer pixels on both Metal and CGL. The native Metal upload consumes premultiplied BGRA (`kCGImageByteOrder32Little`); CGL consumes straight RGBA and converts partial-alpha pixels once at load. With opaque `(20,173,255)`, half-alpha `(240,30,100,128)` and transparent inputs over `#284664`, both M4 native backends returned `#14adff`, `#8c3264`, `#284664` exactly on both draw routes. Run the native distribution executable from an owned scratch directory using `metal` or `default`; it writes its synthetic PNGs and BMP there. This is scoped macOS texture color/alpha evidence, not full editor renderer parity or a new default.

### Opt-in agent Dev inspector

Independent [`dev/`](dev/README.md) is a separately declared `wang-gui-dev` Git subpackage, deliberately absent from normal GUI imports. It provides bounded loopback inspect/action/capture/close with exact instance token, revision/fingerprint, per-ID ordinal and clipped/topmost rectangle validation. Apps supply actual visible hits, draw/action handlers, app-selected context and fixed capture path. Separate packaged Dev and Release entries are required; no arbitrary eval or public listener. Actual two-instance M4 packaged native external-client protocol fixture passed; normal GUI use requires no inspector import.

[Exact stamped ancestor breadcrumbs](dev/README.md#exact-stamped-ancestor-breadcrumbs) provide a read-only compact parent-to-root path for agents, with no labels, raw values, action or coordinate metadata. Actual independent synthetic native localhost/CLI handler qualified; not OS accessibility or full packaged-launcher proof.

[Exact stamped semantic hit lookup](dev/HitQuery.md) resolves one app-relative
point against the current published paint order (including disabled/label
topmost), with a compact read-only identity or explicit miss; never a click,
global pointer position or OS accessibility call.

[Exact stamped semantic state query](dev/StateQuery.md) gives agents compact
focused/selected/disabled/busy and other admitted state matches with optional
identity/role and bounded pages, explicit multiple/empty, no raw content.

The docking forest now routes recycling, removal, arrangement, probing and transactional restore through owner `Tree` methods and generation-bearing IDs rather than writable borrowed nodes. Standalone `src/Dock.wang` strict ownership passes; all nine scoped docking tests pass in VM and native, including deep iterative nesting, stale slots and malformed snapshot rollback. Actual CGL docking example 1360×840 framebuffer readback passed on M4. At that stage full GUI diagnostics fell from 342 to 277. The subsequent UI owner pass moves view/input/frame/texture/shader, search, dock drag, and splitter mutations onto their owner receivers without changing the free API. That stage reduced remaining diagnostics to 187 inherited host writes. Final host refactor routes platform event/resource/GL mutations through owning Host/Image/Program methods; that revision passed `wang check src/Gui.wang --ownership` with zero diagnostics (16 modules, 1065 functions, 57 structs). Affected search/resize/hover/splitter/dock VM/native each passed 23/23; actual Metal/CGL compact controls, splitters (unfocused fail-closed) and PNG rigid/mesh readback pass. Physical focus/drag still is not claimed. The earlier integration run passed 85/85 VM and 85/85 native across 22 test files, zero unsupported; actual M4 Metal/CGL compact, splitter, glass, transparent masks and PNG opaque/alpha probes pass, native Metal widgets 1920×953 and CGL shader compile/link/uniform draw/release pass. Linux x64 static Kiri portable headless contract passes; Windows x64 actual native headless contract and DX12 offscreen scene/depth/clip/GDI font lifecycle pass on source commit 732e2d3; Windows visible WGL/DX12 display/input and Linux GLX actual display remain pending. See [PLAN.md](PLAN.md).

### Explicit native offscreen GUI

`gui.offscreen_supported(width,height,backend)` checks bounded platform/backend admission without allocating a GPU or probing the desktop. `gui.offscreen(width,height,"metal"|"d3d12")` creates the ordinary `Ui` render/label/hit/clip surface without an NSWindow/HWND, capped at 2048×1536 and 2,097,152 pixels. Only Mac Metal and Windows DX12 are admitted; no implicit fallback. Device failure returns the existing native GUI failure exit. `gui.is_offscreen(view)` distinguishes a live GPU-only surface. `gui.poll` on it does not read OS events; focus, pointer capture and window movement refuse. Normal GPU drawing, `gui.capture_next(view,ownedRelativeBmpPath)`, `gui.present` and `gui.shutdown` use the same rendering lifecycle. Application code owns file provenance and registered action dispatch; explicit clipboard and other separate desktop APIs are not part of this surface contract.

Actual `tests/GuiOffscreenProbe.wang` gate: two independent 320×200 high-level surfaces, exact distinct synthetic backdrop pixels and text coverage, one released then the other continues drawing, native BMP readback and input refusal. M4 Metal glyph pixels 432 and actual NEKO233 Windows x64 DX12 286 on each frame. No visible window, physical input, Linux GLX or app-specific Dev session claim.

### Responsive virtual asset grid

`gui.grid_layout(count,cellWidth,cellHeight,gapX,gapY,padX,padY,viewportWidth,viewportHeight,offset,overscanPx,maxCells)` computes row-major responsive columns, total vertical pixel extent and exact visible `[First,End)` / bounded admitted `[Start,Stop)` without allocating an item list. Up to 2^30 logical items, dimensions/overscan ≤16384, at most 4096 admitted cells. It prioritizes actual visible cells over overscan and exposes `Truncated`/`VisibleTruncated` explicitly. For each admitted index use `gui.grid_cell(grid,index)` (actual geometry and viewport-clipped rectangle); `gui.grid_hit_index(grid,x,y)` rejects gap, padding, missing tail, offscreen and truncated indices. `gui.grid_reveal_offset(grid,index,"nearest"|"start"|"center"|"end")` or `gui.grid_anchor_offset(grid,index,within)` preserve logical selection and intra-cell scroll position on a responsive width/column change. Result is a layout snapshot; reconstruct it when viewport/model/offset changes.

Render only the admitted visible cells with the application's own previews and stable domain identities (e.g. asset GUID). `gui.grid_register(view,grid,index,stableID,viewportX,viewportY)` registers only the actual admitted visible cell clipped to the current GUI clip stack; no implicit index IDs, no data enumeration or filesystem scan. Agent inspection uses these actual registered IDs/bounds rather than pure geometry outside the current GUI clip. The reusable grid does not own the asset list, texture lifetimes, selection/drag policy or hidden item IDs.

`tests/VirtualGrid.test.wang` strict VM/native 5/5 including 24-case independent clipped-rectangle reference sweep. Real GPU `tests/VirtualGridGpu.wang` on M4 Metal and actual NEKO233 x64 DX12, no windows: logical 1,000,000,000 entries, only 32 admitted and 25 visible stable-ID hits, exact cell/gap/background pixels, partial bounds and responsive anchor, one 320×200 BMP each. One measured 256-layout loop took 84 µs (Metal host) and 103 µs (DX12 host); this is a tiny geometry loop, not a full editor FPS benchmark. No large assets allocated, no physical input/Linux GPU claim.

### Sparse multi-selection for asset browsers and trees

`gui.selection_control(count,orderRevision,maxSpans)` is directly nameable stored GUI state (`gui.SelectionControl.Model`). The model stores sorted nonoverlapping half-open selected intervals (≤1024 configurable), exact selected count and stable caller-supplied anchor/focus IDs. Up to 2^30 logical entries: `selection_all` is one interval, not a boolean array or asset-ID enumeration. All reads/mutations take the exact current order revision; stale operations fail without changing state. `selection_select(model,index,stableID,revision,"replace"|"toggle"|"range"|"add-range"|"subtract-range")` defines click/Ctrl/Shift and union/subtractive range behavior; range preserves the anchor, replace/toggle set it. Explicit `selection_edit_range(model,start,end,revision,"replace"|"union"|"subtract")` is a model range reducer without changing anchor/focus. Fragment caps fail transactionally. `selection_contains` checks advertised visible cells, `selection_page(offset,limit≤128)` reads bounded selected indices and continuation; the app resolves its own domain IDs and metadata, never assumes hidden/filtered view positions are canonical.

`selection_resize_prefix` preserves the identical ordered surviving prefix and does not silently select newly appended items. On a reorder/filter changing the model order, advance revision and provide explicit app-owned identity mapping, never reuse old positional selection. For small complete selected sets (≤4096), `selection_rebase_items` accepts every old selected index exactly once with unique stable caller identity, survivors sorted by unique new index and removed identities as -1; known anchor/focus IDs and positions are checked, as are all membership/count/fragment invariants. `selection_rebase` accepts compact canonical mapped intervals and an explicit removed-selected count, allowing select-all or range mappings at huge size without enumeration. The application must derive this mapping from its real stable identities; the sparse model cannot independently infer every identity in arbitrary permutations. It rejects incomplete/duplicate/mismatched known mappings or over-fragmented output, no silent loss. `gui.selection_remap` is a bounded directly nameable builder; clear/rebuild it between application transactions.

`tests/AssetSelection.test.wang` strict VM/native 6/6 (billion logical selection, holes/pages, stale/fragment rollback, prefix resize, explicit identity reorder/removal, compact mapping, reference sweep). Actual M4 native Metal no-window `tests/AssetSelectionGpu.wang` plus `VerifyAssetSelectionGpu.py`: 1,000,000,000 logical selected domain, initial 3 spans and 999999998 selected, only25 visible stable semantic hits; an actual authenticated Dev action updates the exact same selected-state ID and count, prior capture stamp refused, exact verified 320×200 selected/unselected/gap pixels before and after. No materialized large dataset, no physical input, no Windows selection-specific or Linux GPU claim.

### Read-only GUID asset browser page

`gui.asset_browser_control(base,members,guids,manifestRevision,projectionRevision,maxFiles,maxInputBytes,maxKeyBytes)` creates a directly nameable `gui.AssetBrowserControl`, using the Wang Fs `index_virtual_assets` canonical nonzero 128-bit GUID lookup and lexical case-consistent path validation. One page is at most **4,096** manifest members (not billions of loaded assets), with explicit Fs path input/key budgets (each ≤8 MiB). Inputs are copied by the Fs index. GUID is a stable opaque identifier, not a path, attachment ID, display index or UUID validation/generation. The model never scans or writes disk. Larger projects partition manifest pages and own global uniqueness/persistence separately.

`asset_browser_resolve(browser,guid,manifestRevision)` returns canonical GUID, normalized key, manifest ordinal, current visible index and stable `SemanticId="asset:"+guid`. `asset_browser_filter` changes only projection revision and visible order (substring of lowercased path or canonical GUID); `asset_browser_row` / `asset_browser_count` require exact manifest and projection revisions. `asset_browser_select` preserves stable selected GUID across filtering, even when hidden. Build a `grid_layout` for the current visible count and call `asset_browser_grid_register(view,browser,grid,index,manifestRevision,projectionRevision,x,y)` only on actual admitted visible cells. It derives exact stable semantic identity from the current manifest rather than app display ordinal.

`asset_browser_refactor_guard(browser,guid,expectedManifestRevision,expectedNormalizedOldKey)` is a read-only exact identity/path check before planning a refactor. `asset_browser_replace` validates a complete proposed caller-owned page, both expected revisions and monotonic next revisions before publication; same GUID/new path/reorder preserves selection if the GUID remains. An invalid path/duplicate GUID/limit/stale revision leaves old snapshot unchanged. The application owns a separate checked file move/rename transaction, persistent asset IDs and refs, and revalidation at commit; no implicit action or arbitrary filesystem path. Attachment/region/mesh IDs stay independent and may share one asset GUID.

Focused `tests/AssetBrowser.test.wang` VM/native 4/4. Actual native M4 Metal 320×200 no-window `AssetBrowserGpu.wang` + `VerifyAssetBrowserGpu.py`: external harness moves only a tiny synthetic shared two-color atlas, reloads reordered lexical manifest with same GUID, filters/reflows actual grid and observes unchanged Agent target ID/selected state, both distinct attachment IDs resolve new path to one native GPU texture and exact two-color region pixels before/after; stale manifest/path guard and stale capture refused. No real user assets, disk scanning, visible/physical input or Windows/Linux GPU claim.

### GUID rename dry run (no file operation)

`asset_browser_plan_rename(control,guid,manifestRevision,bindingRevision,expectedOldKey,newMember,attachmentIds,attachmentGuids)` returns an immutable `RenamePlan` with exact old/new normalized keys and ordered affected stable attachment IDs. Supply the complete authoritative binding list for this page (at most 4,096 attachment IDs, each at most 128 UTF-8 bytes); unknown page GUID, duplicate ID, traversal, destination lexical collision or case-only alias refuses without mutation. `asset_browser_validate_rename(control,plan,currentManifest,currentBindings,ids,guids)` returns an empty string only when the exact receipt is still valid. Projection/filter changes alone do not invalidate it. `asset_browser_preflight_rename` first performs that validation, then non-followed metadata checks: existing regular source and absent destination are required; occupied destination or other metadata error refuses. Empty return is an **advisory preflight**, not held handles, source-byte identity, atomic CAS or authority to rename. No source/destination bytes are modified by these functions. The caller owns complete cross-page reference coverage and persistence. Wang's ordinary `fs.rename` overwrites; `write_text_new_atomic_result` exclusively publishes new UTF-8 text, not arbitrary binary moves. Neither can safely stand in for a no-replace rename + manifest transaction; do not implement apply as check-then-overwrite. Application-specific no-overwrite publication, locking, recovery and host alias equivalence remain separate.

`gui.alpha_tri(v,x0,y0,x1,y1,x2,y2,rgb,opacity)` draws a solid straight-alpha triangle in current viewport coordinates, using `opacity` 0…255 and 24-bit RGB; zero is an admitted no-op, invalid channel/coordinate or missing renderer refuses. Metal and DX12 reuse the native color/triangle pipelines; OpenGL flushes the previous batch and restores blend/color/depth/texture state while keeping the active scissor. Normal opaque `gui.tri` is unchanged. Actual M4 Metal offscreen and CGL 320×200 readback confirms two overlapping 128-alpha triangles, unchanged background, clipped edge, zero/invalid no-op and opaque paint ordering, with per-channel tolerance one. Actual Windows x64 DX12 no-window readback passes the same pixel assertions (cross-linked PE; not a Windows compiler-host or physical-input proof).

### Stable GUID asset drag proposals

`gui.asset_drag_control()` returns a directly nameable `gui.AssetDragControl`. Use the **same caller-owned Event router** and stable source context across the gesture. `asset_drag_begin(d,b,router,session,sourceContext,manifest,sourceRoute,anchorGuid,guids,x,y,threshold,focused)` atomically snapshots 1…128 unique canonical asset GUIDs and their exact normalized keys (total key receipt ≤64 KiB; anchor must belong to selection). `session` must strictly increase, `threshold` is 1…64 host pixels, coordinates are bounded. Begin owns the numeric router capture but the payload never identifies assets by route/row number. The caller owns real OS capture/focus admission; the reducer neither injects input nor obtains a physical pointer.

Call `asset_drag_move` with current actual router hit, source context/manifest, normalized coordinates and focus. It clears any prior target and advances `armed` → `dragging` only after the router's threshold. `asset_drag_hover(d,router,session,targetRoute,targetId,kind,targetRevision,operation,admitted)` requires the admitted current hovered active route and a distinct stable target ID. Supported target kind strings are `folder`, `attachment`, `collection`; operation is `copy`, `move` or `link` and must be explicitly allowed by the application. Invalid/disabled/self-target admission clears the highlight. `asset_drag_release` requires the exact last admitted route/ID/kind/revision/operation, current source snapshot and explicit focus/policy, releases the owned router capture and enters `pending` **without committing**. Projection/filter reflow is independent while the captured source route remains active.

`asset_drag_consume(d,b,session,sourceContext,manifest,targetId,kind,targetRevision,operation,admitted)` revalidates the exact current payload GUID→key mapping, source revision/context and target receipt, then returns immutable `Proposal` with GUIDs/keys and explicit operation. It consumes once (including a same-session stale/denied attempt); no replay. A different stale session cannot invalidate a current proposal. `asset_drag_cancel(d,router,session)` releases only its own admitted route, never another owner's capture. Focus loss, missing capture, stale manifest or invalid normalized movement cancel. Callers must provide authentic router identity, source domain, complete selection and authoritative target revisions/policy; this is a reducer, not an OS or security boundary. It never mutates asset/browser state, copies/moves/links files, or applies application undo/transaction. Applications decide how to apply/reject the returned receipt and maintain durable project history. No giant selection enumeration or filesystem scan.

Focused `tests/AssetDrag.test.wang` VM/native 5/5. Actual `AssetDragGpu.wang` + `VerifyAssetDragGpu.py` no-window M4 Metal runs fixed synthetic normalized router events from an authenticated Dev fixture, external exact-frame stable GUID/target semantic queries through filter/reflow, verified hover/pending/app-accepted GPU readback, stale capture rejection and replay refusal. The fixture's application commits only an in-memory counter, never asset files. Physical input and other platform native execution remain separate.

### Fixed-point mixed numeric properties

`gui.numeric_property_snapshot(context,propertyId,revision,minimum,maximum,step,ids,values)` returns a directly nameable immutable `gui.NumericPropertySnapshot`. The application supplies exact authoritative ordered selection IDs (1…128 unique nonempty IDs, each ≤128 UTF-8 bytes), original values and property/domain revision. Values are signed fixed-point integer units in −10¹²…10¹², with aligned min/max/step; caller chooses units (e.g. milliseconds or thousandths of a position). No guessed float precision, silent snapping or ordinal identity. `numeric_property_summary` returns `Mixed`, `Count`, `Lowest`, `Highest` and a meaningful `Value` **only when `Mixed=false`**. `numeric_property_row` is a compact theme-neutral integer/Mixed display with the caller's stable unique property hit ID and optional preview fill; an app may instead format units/compound components itself.

`gui.numeric_property_control()` owns one transaction. `numeric_property_begin(d,s,session,mode,anchorPixel,pixelsPerStep,admitted)` requires monotonically increasing session and snapshots the exact selection/context/revision/original values. For `absolute` use zero anchor/scale and `numeric_property_set_value` (set all to one valid grid value). For `relative` use `numeric_property_set_delta` (one exact common step-aligned delta preserving differences; out-of-bounds refuses). For `scrub` supply bounded initial pointer pixel and 1…64 pixels/step; `numeric_property_scrub` receives caller-owned normalized pointer/focus/capture, truncates symmetrically to grid ticks and clamps **one common delta** for all selected values (no per-item clipping distortion). Coordinates ≤±10⁶ and integer scaling fit signed int64. It does not take OS capture or inject input. Invalid same-mode value clears preview; stale revision/identity/values or lost scrub focus/capture cancels. `numeric_property_preview` exposes draft summary without mutating the snapshot.

`numeric_property_stage` creates pending state only after a changed valid preview and app admission (scrub additionally requires actual focus/capture); unchanged/cancelled/invalid input creates no edit. `numeric_property_consume` revalidates the exact current snapshot and returns one immutable receipt containing stable IDs, before/after values, context, property, revision and mode. Consume once, including same-session stale/denied receipt; old unrelated sessions cannot steal a current transaction. `numeric_property_cancel` discards only that session. Application must perform its own atomic model validation, apply/Undo and revision increment; one receipt can become one Undo unit. Different components may use separate property IDs/controllers; no global multi-property atomic transaction claimed. For Agent UI, never publish a fabricated numeric current value for mixed selection. The Dev app may expose an independent explicitly named typed absolute draft control and actual `SemanticNumeric` on uniform properties only; the normal property model imports no Dev module.

Focused `tests/NumericProperty.test.wang` VM/native5/5. Actual no-window M4 Metal `NumericPropertyGpu.wang` + `VerifyNumericPropertyGpu.py` external authenticated typed set-value and exact semantic queries, mixed no fake scalar, invalid grid refusal, staged draft without app mutation, cancel identical readback, common relative delta then app-owned receipt, uniform numeric value and replay/stale capture refusal. The synthetic application commits only in-memory fixed-point fields. No physical OS input or Windows/Linux native property claim.

### Stable local command catalog and palette

`gui.command_spec(id,label,category,scope,chord,enabled)` and `command_catalog_snapshot(context,revision,contextRevision,platform,orderedActiveScopes,specs)` build a directly nameable immutable `gui.CommandCatalogSnapshot`. Exact command IDs are unique stable domain names, not row ordinals; labels/categories and scopes are caller-owned. At most 4,096 commands, 16 distinct active scopes, 1 MiB aggregate input text; IDs ≤128, labels ≤256, categories ≤128, scopes/chords ≤64 UTF-8 bytes, controls refused. Inputs are copied. `platform` is explicitly `windows`, `macos` or `linux`; no global binding is implied. Supply active scopes highest priority first (including `global` only when desired, e.g. absent inside a modal).

`command_normalize_chord(raw,platform)` accepts one local chord of one key and optional unique Ctrl/Alt/Shift/Meta modifiers, canonical order `Ctrl+Alt+Shift+Meta+Key`. Aliases Control, Option, Cmd/Command/Super map to their explicit modifiers; `Primary` maps to Meta on macOS and Ctrl on Windows/Linux. Key aliases normalize Escape/Enter/arrows/PageUp/PageDown; letters, digits, F1…F24 and named punctuation (`Plus`, `Minus`, `Comma`, etc.) supported. Modifier duplicates, unknown keys, malformed/multi-stroke chords and same-scope canonical conflicts are refused (including disabled bindings); across scopes intentional shadow is allowed. `command_shortcut` takes the first matching active scope; if disabled, it returns `disabled` rather than incorrectly falling through to another command. `command_lookup` checks the same exact context/revisions and active/enabled policy. This catalog handles local semantic chord text, not global hotkey registration or OS input. Existing Event router remains the app's normalized key/focus dispatch route.

`command_search(c,context,revision,contextRevision,query,offset,limit,includeDisabled)` returns immutable paged entries (≤64/page with Total/NextOffset); ≤128-byte query, ≤8 space-separated AND terms across normalized ID/label/category/canonical chord. Stable ranking exact ID/label, then label prefix, then other matches, registration order within each rank; no fuzzy or Unicode normalization guarantee. All rows keep `SemanticId="command:"+Id` through filtering/reflow. The optional `command_palette_row` draws the actual compact row and exact stable hit; disabled rows are visible but register no interactive hit (Dev app may explicitly describe actual disabled bounds read-only). Application owns selected stable ID and view geometry.

`gui.command_control()` owns a single pending invocation. `command_prepare_palette` or `command_prepare_shortcut` require increasing accepted session, exact catalog/context revisions, active/enabled command and explicit app admission. `command_consume` revalidates exact current context, scope order, platform, chosen entry metadata and (for a shortcut) the canonical chord resolution, then returns an immutable command ID/scope/trigger receipt once. Same-session stale/denied consume invalidates; old unrelated session cannot steal pending. `command_cancel` discards only that session. Application maps the returned ID to its own allowlisted local command handler, and owns side effects/Undo/confirmation. The library stores no executable callbacks, never evaluates strings, executes a shell command, injects OS input or dispatches an arbitrary action.

Focused `tests/CommandCatalog.test.wang` VM/native5/5. Actual no-window M4 Metal `CommandPaletteGpu.wang` + `VerifyCommandPaletteGpu.py` authenticated external Dev typed search, visible disabled row/action refusal and disabled local chord shadow, selected stable ID reflows, verified disabled/selected/context-change pixels, pending without execution, stale context receipt refusal and app-only in-memory one-shot dispatch. No actual OS shortcut injection or physical input; Windows/Linux native execution separate.

## Deterministic self-drawn stock0 paint protocol

The independent pure [drawlist subpackage](drawlist/README.md) provides WGDL/v1, exact checked command wire and separate clipped semantic hits, integer rounded geometry and switch/checkbox/radio. Root GUI convenience API references that exact source. Pure detached Mac stock0 VM/native packet fingerprints match; actual native GPU provider remains a distinct typed migration gate (no fallback external bridge1). All official Wang modules must finally use stock0, only explicit user foreign C/external providers use mode1. File picker modes WangSelfDrawn/SystemNative are explicit; native service is a future typed OS-provider capability, not native widget fallback.

[Pure file picker model](picker/README.md): explicit self-drawn/system-native modes, bounded typed selection, filter, navigation/cancel/Save review and stable lexical semantic IDs; shared WGDL row geometry. Pure stock0 selection tests pass, but actual system permission-lease service and checked directory listing adapter are distinct gates. No OS modal or I/O authority from path alone.

[Installed desktop update review](updater/README.md) is a pure typed model over the exact wang-pc-installer manifest, unsupported-verifier signature transcript and ownership dry-run plan. AOT replacement/restart only; optional verified compatible WBC future, manual default and explicit preferences. Stable Agent dialog actions only request review and dry-run preview; actual Stage/Apply disabled pending stock verifier, installer and native host. No auto-download or user data mutation.

[Own pinned font](font/README.md): independently installable stock0 Wang sfnt/cmap/hmtx/loca/glyf simple outline reader, bounded scalar-line layout/optional pinned GPOS xAdvance kerning and deterministic integer alpha masks from existing OFL NotoSansSC, verified held ≤256KiB windows, exact Latin/CJK VM/native tests without system font. Full shaping/composites and actual GPU atlas/render remain separate.

[Official custom font engine](font-engine/README.md): independent stock0 typed Apple arm64 font package (font-only and exact offscreen Metal+Font), authorized held TTF custom faces, shaped-run/glyph masks, bounded exact device phase/hint caches and explicit fallback. Actual original Sans/Serif and invalid-candidate old-face proof; actual both licensed faces -> hinted masks -> pixel-exact offscreen Metal frame switch; full onscreen GUI, VM font provider, other platforms and context-aware fallback remain separate.

Small owned font alpha masks can record deterministic shared WGDL nonoverlap alpha spans via AlphaMask/paint_own_glyph. Actual pinned Latin/CJK stock0 VM/native same byte packet; small/debug only, typed atlas/GPU provider separate.

[Typed stock0 GPU surface](surface/README.md): independent same-repo Wang
module `surface/`, exact compiler-owned Metal offscreen, no raw Ptr or
hosted fallback. Actual M4 native own Noto A/中 alpha mask WGDL full-pixel
comparison; legacy visible GUI entrypoint still awaits typed window/input/
texture/material migration. VM/WBC explicit Unsupported in first provider.
