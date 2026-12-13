# Editor 私有字体

本目录两款 TrueType 是 [上游静态原版](../README.md) 的 **OFL 1.1 改名衍生版**，保留原版权、商标、许可证、字形及覆盖范围。BlackEngine 是本地衍生家族名，不表示原作者背书。使用不同的家族名避免 GDI 匹配同名系统可变字体；旧文件名只为安装协议保留。Hub 仍使用原版，本目录文件仅提供给 Editor。

| 文件 | 内部家族 | 修改 |
|---|---|---|
| NotoSansSC-Regular.ttf | BlackEngine Sans | 以 Noto Sans SC Regular 为基础 |
| NotoSerifSC-Regular.ttf | BlackEngine Serif | 以 Noto Serif SC Regular 为基础 |

仅改 name 表（家族、全名、PostScript、实例别名、唯一 ID 与修改说明）和必要的 sfnt 偏移、校验字段，无字形或排版设计改动。必须同时保留 [Sans 许可证](OFL-NotoSansSC.txt) 和 [Serif 许可证](OFL-NotoSerifSC.txt)。原始和派生 SHA-256 见 [manifest.json](manifest.json)。

在 wang-gui 根执行 `pwsh -NoProfile -File fonts/make-private.ps1 -Verify`。从固定摘要原件可复现生成；GDI 探针只注册到当前进程，核对 GetTextFaceW、GetFontData 全字节 SHA-256、sfnt 校验和 0xB1B0AFBA、95 个可打印 ASCII 与 GB 2312 的 6763 个汉字，结束后注销。测试产物在 build/private-*/selection.log。
