# wang-gui

本库公开维护。只将本库的通用源码、许可资产、示例、规格和验证资料发布到 `neko233-com/wang-gui` 的 `main`。推送前核对公开远端、默认分支与授权，验收后发布新版本标签。已发布标签不移动。使用方以最新稳定 Release 标签和 wang.lock 中审核过的完整提交为准。

纯 Wang 库，唯一实现目录 src/。禁止 C/C++/Rust/C#/JS 桥、生成其他语言代码、外部插件、浏览器或软件后端回退。布局、控件与宿主隔离；平台 ABI 边界：src/windows.wang 提供 Win32/WGL、AppKit/NSOpenGLView、X11/GLX 宿主（均用 Ptr 动态调用）；src/metal_host.wang 是纯 Wang 原生 Metal 宿主（AppKit + CAMetalLayer + MSL 管线，仅 import os 与 Ptr.Resolve，不支持 GLSL mesh_shader 且不静默回退）。Windows x64 的 src/dx12_host.wang 负责显式 Direct3D 12 宿主。控件模块只通过公开入口连接宿主。其他平台或未验证能力不可宣称支持。规范与记录在 openspec/changes/gpu-toolkit。

PowerShell 7。用 `$w = & ./scripts/resolve-wang.ps1` 选择 PATH 上用户全局安装的最新 Wang，显式 `-WangExe` 优先于 `WANG_EXE`，指定无效时终止。使用 `const` / `var` 和 PascalCase 注解（如 `@Version`、`@Test`）。执行 README 的解释器和 --native 检查。渲染改动必须通过独立窗口验证真实 GPU 回读。按授权直接在 main 开发和提交，不新建 worktree 或开发分支，不推送生成目录和用户数据。

- tests/source.test.wang 是纯 Wang 源码边界的回归检查，须在库根目录用解释器及 --native 运行。新增平台只接受 Wang 编写的宿主，先评审绑定清单和硬件证据；不得将辅助语言代码移到构建阶段规避检查。

## Agent 协作与交付

可独立任务必须并行派发子 Agent，先明确独占路径、输入输出与验收证据，公共接口先协商。每次获授权 push **之前**，主 Agent 汇总本仓及关联仓的 AGENTS.md、OpenSpec、README、测试入口与未验证边界；核对相对路径、版本、依赖方向、失败恢复和运行证据，清除失效指令、重复上下文与敏感信息。仅描述实测能力；没有授权不执行提交、打标签或推送。

同级 Hub 与 Editor 均以纯 Wang 调用本库，Hub 交付仅 Windows MSI 和 macOS ARM64；别将 Hub 发行范围当作已支持平台矩阵。
