# 随应用分发的简体中文 / 英文字体

两款均来自 Google Fonts 官方下载清单中的 **static / Regular**，未做本地转换、改名、裁字或字形编辑。字体共 25,366,920 字节（约 24.19 MiB），不依赖在线下载。分发时将下面两份 TTF 和各自的许可证一同放入应用目录下的 `fonts/`。不要分发验证源码。

| 字体文件 | GDI 家族名 | 版本 | 重量 | 字形数 | 字节数 |
| --- | --- | --- | --- | ---: | ---: |
| [NotoSansSC-Regular.ttf](https://fonts.gstatic.com/s/notosanssc/v41/k3kCo84MPvpLmixcA63oeAL7Iqp5IZJF9bmaG9_FnYxNbPzS5HE.ttf) | Noto Sans SC | 2.004-H2 | 400 | 30898 | 10,559,284 |
| [NotoSerifSC-Regular.ttf](https://fonts.gstatic.com/s/notoserifsc/v36/H4cyBXePl9DZ0Xe7gG9cyOj7uK2-n-D2rd4FY7SCqyWv847hdDWC.ttf) | Noto Serif SC | 2.003-H1 | 400 | 30920 | 14,807,636 |

2026-12-12 获取；发现入口：[Noto Sans SC 清单](https://fonts.google.com/download/list?family=Noto+Sans+SC)、[Noto Serif SC 清单](https://fonts.google.com/download/list?family=Noto+Serif+SC)。精确二进制链接在上表，原始清单随上游更新，复查请优先对照 SHA-256：

```text
D45F67F0A7C0CA3F256950777CE6A61CC7CE5F9696D02900CBBAAC25F8AA7D16  NotoSansSC-Regular.ttf
C358A69DE3DF5F423A8946A7B03E3126FB6BA116F1130A463455B4E39E1F0742  NotoSerifSC-Regular.ttf
```

两份许可证在 `fonts/` 与 `fonts/private/` 中内容相同。Git 检出可能改变文本行尾，按实际行尾核对 SHA-256。

| 许可证 | LF | CRLF |
| --- | --- | --- |
| OFL-NotoSansSC.txt | `2053744949540E32C4BC1E2CEA901EDF80102D694FE52B424F2769AA8FE8BEC2` | `92C343F7E7CAEBFF8BACE350BC091B79755F4D0C8B70BB0DF21570A1828917B8` |
| OFL-NotoSerifSC.txt | `0C11AA93C1B77391D66C6014458E5A14873AFFC44842FB5F9BF655E3B84CD119` | `F7933A8D153874EB029B1B74EB9BAA002543CABFD4E3388BE5F9158055468D71` |

## 许可

均为 SIL Open Font License 1.1，可免费用于商业应用并与软件捆绑再分发。保留各自版权声明及完整许可证，不单独出售字体，不把字体文件改为其他许可。分发修改版本时需另查保留字体名称等限制。两份许可分别从上游清单中 `OFL.txt` 提取，改用不同文件名以防安装时相互覆盖。

- Noto Sans SC：[随附 OFL](OFL-NotoSansSC.txt)，版权方 Adobe，2014–2021，保留名 Source。[上游许可](https://github.com/google/fonts/blob/main/ofl/notosanssc/OFL.txt)
- Noto Serif SC：[随附 OFL](OFL-NotoSerifSC.txt)，版权方 Google Inc.，2012。[上游许可](https://github.com/google/fonts/blob/main/ofl/notoserifsc/OFL.txt)

## Windows 复验

在 wang-gui 根目录用 PowerShell 7 执行。解析脚本默认使用 PATH 中的用户全局 Wang。`fonts/make-private.ps1 -Verify` 也使用该脚本，可用原有的 `-Wang` 参数（别名 `-WangExe`）或 `WANG_EXE` 环境变量指定编译器文件路径。参数优先，指定无效时在写入字体前终止。省略 `-Verify` 时生成字体无需编译器。

```powershell
Get-FileHash fonts/*.ttf,fonts/OFL-*.txt -Algorithm SHA256
$w = & ./scripts/resolve-wang.ps1
& $w test fonts/Verify.test.wang -j 1
& $w test fonts/Verify.test.wang --native -j 1
```

2026-12-12，Windows x64，解释器和 native 各 1/1 通过。Wang 探针调用 GDI `AddFontResourceExW(FR_PRIVATE)` 仅注册到当前进程；两款均返回 2。以 `GetTextFaceW` 核对实际家族、`GetFontData` 检查字体表、`GetGlyphIndicesW` 标记缺字；各自覆盖 95 个可打印 ASCII 与 6763 个 GB 2312 汉字，缺失均为 0。关闭 DC 并撤销私有注册，不写系统字体目录。

**同名系统字体**：本机两家族都已装有可变版。实际 Sans 选中包内静态版（head.checkSumAdjustment=2667027122），Serif 选中同名系统可变版（1651725110，含 fvar），并非包内静态版（1685406965）。不能将家族名相同表述为选择了指定文件。另直接读取包内两个静态 TTF：均含 glyf / loca、无 fvar；cmap format 4 分别映射 30445 / 30486 个非零 BMP 字符，均独立覆盖上述 95 + 6763 字。并非全 Unicode 覆盖，也未实测其他平台或未预装同名字体的机器。若要求精确文件渲染，应改为基于文件的私有字体集合或独立字体面，另做无同名字体的干净环境验证，不应替换系统字体。
