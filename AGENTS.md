# wang-gui

## 文字超高清与 Git / push 硬性规范

- 文字质量优先于帧率、内存、功耗、带宽和包体，所有控件、菜单、图表、编辑器及辅助小字一视同仁。性能优化应减少重复工作、合批、复用同质量缓存或简化非文字特效，绝不能降低字形分辨率、相位精度、抗锯齿、字重、字号、对比度或整形质量。资源不足必须明确拒绝，不能静默降低画质。
- 背景特效和文字分开合成；按目标物理密度和相位重新生成遮罩，保持原生笔画和灰度覆盖，不放大低清图集、不二次模糊、不跨字格采样。高 DPI、缩放、切换字体和动画均不得复用不匹配的字图。具体门禁见 [font](font/AGENTS.md) 和 [font-engine](font-engine/AGENTS.md)。
- 授权 push 前核对仓库、可见性、分支和暂存范围，执行 `git diff --cached --check`。渲染或性能改动需记录字体身份、DPI/缩放、字号、后端与实测范围，原尺寸对照小字、中日韩混排、拉丁数字和符号，区分冷/热缓存、离屏、真实窗口及打包结果。不得靠刷新基线掩盖回归；仅文档更新核对链接与边界，不冒充渲染实测。禁止强推、移动已发布标签、混入私有资料或未授权资产。推送后核对远端提交，未经单独授权不打标签或发布。

## 仓库与发布边界

本库公开维护。只将本库的通用源码、许可资产、示例、规格和验证资料发布到 `neko233-com/wang-gui` 的 `main`。推送前核对公开远端、默认分支与授权，验收后发布新版本标签。已发布标签不移动。使用方以最新稳定 Release 标签和 wang.lock 中审核过的完整提交为准。

纯 Wang 库，主实现目录 src/，仅显式独立模块 drawlist/src/、picker/src/、updater/src/、font/src/、font-engine/src/、surface/src/、surface/v1/src/、atlas/src/、input/src/、presentation/src/、window/src/、dev/src/、graphics/src/ 作为同仓受控子包。禁止 C/C++/Rust/C#/JS 桥、生成其他语言代码、外部插件、浏览器或静默软件后端回退；显式 CPU 软件渲染和 Windows WARP 是目标能力。布局、控件与宿主隔离；平台 ABI 边界：src/Windows.wang 提供 Win32/WGL、AppKit/NSOpenGLView、X11/GLX 宿主（均用 Ptr 动态调用）；src/MetalHost.wang 是纯 Wang 原生 Metal 宿主（AppKit + CAMetalLayer + MSL 管线，仅 import os 与 Ptr.Resolve，不支持 GLSL mesh_shader 且不静默回退）。Windows x64 的 src/Dx12Host.wang 负责显式 Direct3D 12 宿主。控件模块只通过公开入口连接宿主。其他平台或未验证能力不可宣称支持。规范与记录在 openspec/changes/gpu-toolkit。

PowerShell 7。用 `$w = & ./scripts/resolve-wang.ps1` 选择 PATH 上用户全局安装的最新 Wang，显式 `-WangExe` 优先于 `WANG_EXE`，指定无效时终止。使用 `const` / `var` 和 PascalCase 注解（如 `@Version`、`@Test`）。 新增代码可见模块和导入别名必须使用 PascalCase（如 `OperatingSystem`、`Drawing`）；Git 分发 ID 和既有锁定来源不是代码别名，不能大小写折叠或隐式重写。执行 README 的解释器和 --native 检查。渲染改动必须通过独立窗口验证真实 GPU 回读。按授权直接在 main 开发和提交，不新建 worktree 或开发分支，不推送生成目录和用户数据。

- 泛型闭合符与赋值必须留空格，例如 `const rows:List<int32> = List.New();`；不要写成 `List<int32>=...`（当前正式 Wang 1.0.11 会解析为 `>=`）。这是正式版本的规范写法，不是旧版兼容回退。

- tests/Source.test.wang 是纯 Wang 源码边界的回归检查，须在库根目录用解释器及 --native 运行。新增平台只接受 Wang 编写的宿主，先评审绑定清单和硬件证据；不得将辅助语言代码移到构建阶段规避检查。

## Agent 协作与交付

可独立任务必须并行派发子 Agent，先明确独占路径、输入输出与验收证据，公共接口先协商。每次获授权 push **之前**，主 Agent 汇总本仓及关联仓的 AGENTS.md、OpenSpec、README、测试入口与未验证边界；核对相对路径、版本、依赖方向、失败恢复和运行证据，清除失效指令、重复上下文与敏感信息。仅描述实测能力；没有授权不执行提交、打标签或推送。

同级 Hub 与 Editor 均以纯 Wang 调用本库，Hub 交付仅 Windows MSI 和 macOS ARM64；别将 Hub 发行范围当作已支持平台矩阵。


## Owner self-drawn GUI / stock0 policy

- Default all first-party Wang GUI, controls/layout/input routing, draw lists,
  themes, text metrics/glyph rasterization and required official libraries
  (including optional TLS/HTTP2/HTTP3) must work in explicit CWANG=0.
  No system/native widget rendering, GTK/Qt/Electron/browser toolkit or
  platform style fallback. Use Wang-owned semantic controls and consistent
  geometry across platforms; OS ABI only for necessary windows/input/IME,
  accessibility, clipboard, GPU surfaces and explicit user-selected native
  file picker service.
- File/folder picker offers explicit WangSelfDrawn and SystemNative modes;
  OpenFile/SaveFile/ChooseFolder, bounded selection counts/paths/filter and
  cancellation. SystemNative uses typed OS service only, no raw Ptr or
  installed third-party toolkit. If unavailable, return Unsupported; the
  caller explicitly chooses self-drawn mode, never silent mode switch.
  Selection does not imply file write/delete or permission escalation. Native permission-dependent selection must return bounded opaque exact access lease/URL (not path-string authority), explicit close/revoke/cancel; persistent bookmark only separate authorization. Selfdraw already-authorized root browsing, never an implicit sandbox prompt.
- Current raw Ptr system-host calls and platform font raster/decode are
  migration evidence only. The legacy visible GUI stock0 gate remains blocked; the separate typed offscreen Metal surface is actual native verified;
  replace arbitrary raw calls with a narrow typed compiler-owned provider
  and bundled exact symbols/assets. Never whitelist arbitrary Ptr calls,
  require user C toolchain, or quietly fall back to mode1. CWANG=1 only
  explicit user-supplied foreign C ABI/external provider, not official
  modules. Existing hosted receipts are historical, not stock0.
- Every ordinary build/test/check/CI uses explicit CWANG=0. Validate canonical
  WGDL/v1 commands and semantic hit geometry independently, then real stock0
  GPU frames with stated raster pixel tolerances across platforms. No fake
  physical pointer/OS accessibility claims or disruptive system picker modal
  in automated agents. Do not repeat historical hosted1 gates.

- Installed app updates: use updater pure model over the exact typed wang-pc-installer manifest/transcript/dry-run planner. Installed PC MSI/DMG user/system management is the installer provider responsibility. Default AOT full signed generation replacement only on restart; optional VM WBC exact ABI/schema and independent signed compatibility verification only. Never live patch loaded native binary, self-trust arbitrary manifest digest, accept caller verified bool, auto-download/install or execute a dry-run. Manual check default, explicit optional preferences; actual auto apply disabled until real stock Ed25519 + trusted receipt + transactional provider. Conditional rollback/repair preview preserves user data, App Store/notarization separate.

- Pinned own font metrics/unhinted simple-glyph raster: use existing public OFL original NotoSansSC with license/notice, exact held block pins, no new download, whole-font allocation or implicit system font. Bounded scalar-line layout with optional exact pinned GPOS xAdvance pair kerning; no full Unicode shaping, composite or platform-raster equivalence claim. Typed atlas/texture provider remains separate.


- Official GUI rendering must include Windows D3D12 hardware, explicit OS
  WARP software when available, and an independent bounded stock0 portable
  CPU renderer for computers without GPU/D3D12. Backend `Auto` may fall back
  only by explicit app policy, reporting actual chosen backend/reason/status;
  fixed requests fail closed, never require user C/SDK or disguise a CPU
  surface as GPU. WGDL/v1/v2/v3 geometry, resources, clip, straight alpha,
  material snapshot and canonical RGBA contracts shared; verify with exact
  offscreen reference and tolerance per hardware, not assumed parity. Native
  Windows/D3D12/WARP and portable CPU window acceptance remain distinct.
- Text is a hard visual/performance gate: own high-DPI fractional metrics,
  hinted small-size grayscale coverage (not SDF-only), stable font/glyph/scale
  atlas cache with bounded eviction, batched quads, proper fallback and
  shaping/kerning/UTF8 CJK. Rotated/transparent/composited text must retain
  grayscale alpha; no guessed LCD subpixel order. Tiny licensed font pixel
  and bounded repeat-layout throughput evidence, no large allocation or
  implicit OS font/style. Current unhinted Noto simple contours/kerning
  are limited transition, not complete crisp text or shaping acceptance.
- Window input uses independently typed `input/` WGIE observations; never
  arbitrary OS injection. Provider-owned main-thread event queues and
  monotonic ordering/backing vs logical extent, explicit reset/cancel on
  overflow, text commit/preedit separate, no synthetic physical proof.

- User custom font switch is mandatory: only explicitly authorized exact
  font bytes/face/style/DPI/fallback keys, no automatic OS font substitution.
  Validate candidate and prepare immutable new glyph atlas generation;
  failed font change leaves old selection/frame/resources intact, release
  prior generation only after successful new frame and no reference. Same
  high-DPI grayscale masks on GPU/WARP/CPU; native backing pixels, no glyph
  stretch. CPU high-DPI uses bounded tiled offscreen and explicit dirty
  revision, app-owned presentation separate from actual OS swap.

- Follow the independent [font/AGENTS.md](font/AGENTS.md) and [font/PLAN.md](font/PLAN.md) for exact custom font content/face/physical-size/phase/style/variation/fallback cache keys, bounded parser/shaping, atomic generation custody and mature stock0 provider provenance. Current fractional physical pinned Noto/cache and independent reference are scoped, not custom-font/hinting acceptance.

- Shared CPU native window presentation uses typed WGCP/1 fixed96-byte dirty mask
  manifest with owner/resize epoch/monotonic revision and exact tile length/alpha,
  no caller hash authority or global capture. Pure reference cursor is not
  actual OS copy/present; native independently validates and owns backing.
  The independent `window/` controller composes these local Input and
  Presentation packages only, with exact receipt/epoch/revision preflight
  and synthetic acknowledgement checks. It is not a native provider. No
  actual window, input, pixels, or OS presentation claim until separately
  qualified typed stock0 compiler-owned operations are available.

- `font-engine/` 是独立纯 Wang typed optional stock0 字体 wrapper，Apple arm64 font-only 和精确 offscreen Metal+Font typed AOT 实际已证实；授权 held bytes + 独立 SHA/face、自有 shaped-run/glyph cache 和显式 whole-run fallback。两款真实自定义字体 hint mask 逐像素渲染、旧帧保护/切换已验证；完整 onscreen GUI、真实 VM/WBC 字体、Windows/Linux、自动上下文 fallback 仍独立验收。详见 font-engine/AGENTS.md 和 README。

## 跨平台换行、原始文本与坐标（2026-12-31 用户规范）

- 源码和通用文本输入须同时接受 LF/CRLF，逻辑语义一致；混合换行、孤立 CR、有无末尾换行依各格式明确接受、保留或拒绝。普通生成源码、脚本和文档默认 LF；明确的调用方或协议换行要求优先。禁止全仓自动换行转换或静默修改原始字面量。
- 文本编辑只以原始 UTF-8 字节为权威，绝不为排版、选择、剪贴板、撤销/重做、IME 投影或搜索更改换行。现有 `input/src/TextSelection.wang` 的 hard-line index 以已核验 EGC 边界建立 CR/LF/CRLF 逻辑行：CRLF 是一个终止簇，孤立 CR/LF 各是一个换行，末尾换行保留最终空行；不可把 CRLF 中间或半个 UTF-16 代理对当作新编辑位置。区分原始 UTF-8 字节、UTF-16 单元、EGC/逻辑列及真实视觉行；不混用。WGIE 的文本范围、二进制事件/绘制包、摘要和签名保持原字节，不做 EOL 归一化。
- 脚本、CI、测试夹具及 Git checkout 采用明确 EOL 契约，以规范 Git blob 和实际 checkout 字节分别核验；仅对明确允许的文本转换，禁止修改签名输入或二进制。受影响路径用很小的 LF/CRLF、混合/孤立 CR、带/不带末尾换行、汉字/补充平面字符和偏移/hash 正反例定向验证，不重复历史全量。根 [PLAN.md](PLAN.md) 中 input 记录、[UnicodeSelection](input/UnicodeSelection.md) 与 [Official1011](input/Official1011.md) 里的 1.0.11 逻辑行及坐标测试仅证明其记录的纯语义范围，不证明 1.1.0 或实际物理输入/IME/像素。

## Required Wang toolchain

每个 tracked wang.toml 同目录必须携带 wang-toolchain.toml（schema wang-toolchain/1）。既有模块仍固定官方 v1.0.11；新独立 graphics 包固定官方 v1.1.0，已完成对应 Apple ARM64 的纯源码与 native 测试。构建/检查/测试前校验正式发行版和官方校验和，任何其他版本拒绝；这是维护侧要求，当前不是编译器原生 manifest 字段。不得兼容旧语法或预填尚未发布的 artifact hash。

后续升级验证优先采用最新已发布的 Wang 1.1.0 对应目标：Linux x64/ARM64 使用 `v1.1.0`，Apple ARM64 使用独立的 `v1.1.0-macos-arm64`，两者源码冻结点不同。只按各自正式 Release 的目标包、对应校验和和实际资格记录锁定准确编译器；不得把部分发行当作全局 Latest，也不能直接把既有 1.0.11 验收标为 1.1.0。使用独立受控验证阶段迁移并通过受影响测试后同步各真实包声明、锁和文档，普通发布仍必须遵守其精确工具链门禁。尚未验证的目标明确标记；新增 graphics 是独立 1.1.0 验收，既有包版本、工具链声明、WGDL 和原有 provider ABI 不变。
