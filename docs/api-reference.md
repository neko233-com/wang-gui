# API reference / API 参考

This is a locally generated, English-first bilingual reference for the checked public **entry declarations** of `wang-gui` and its separate optional `wang-gui-dev` package. Generate with an explicitly reviewed Wang compiler (the same one used by consumers):

```powershell
$w = & ./scripts/resolve-wang.ps1
python3 -B scripts/build_api_reference.py --wang $w
python3 -B scripts/build_api_reference.py --wang $w --check
python3 -B tests/VerifyApiReference.py $w
```

Open `build/api-reference/index.html` locally, or query `build/api-reference/search.json` by `id`, `name`, `package`, or `family`. Outputs are ignored, never automatically deployed or committed. Only the generator and reviewed metadata are tracked. The generator executes `wang symbols` on each package; it does not build or launch any application, install modules, run examples, contact the network, or use GitHub Actions. The fixed four output files contain no machine paths, timestamps, transient module IDs or secrets. Check mode compares exact bytes without writing.

## Scope and provenance / 范围与来源

- Compiler checked declarations and their UTF-8 byte spans supply exact source signatures. Visibility follows explicit `pub` and capitalized declarations in the current language; capitalized member functions must belong to a public entry type. The four current declaration kinds are checked; changed compiler schemas or duplicate qualified names fail closed. IDs are `package::name` (member names include owner); SHA-256 of the exact ID gives an identical anchor in both languages. Overloads would require an explicit ID schema upgrade before generation.
- Root package and optional Dev entry remain separate. This inventory does **not** include fields, imported transitive modules, host primitives, synthesized declarations, or the internal implementation bodies of classes. Some capitalized helpers are visible by language convention; structural inventory is not a promise of supported public usage. Do not use low-level helpers to evade the entry contract.
- `curated-family` means an exact member of an explicitly enumerated reviewed bilingual API family, with shared behavior/bounds and no claim of individual API comments. `structural-only` is a compiler-backed signature without reviewed semantic guidance. New or renamed API names are not automatically counted as curated; obsolete, unknown, or duplicate metadata names fail generation.
- Reviewed usage and native evidence live in [components](components.md), [platforms](platforms.md), [Dev protocol](../dev/README.md), [AGENTS skill](../.agents/skills/wang-gui/SKILL.md), and [PLAN](../PLAN.md). This generator does not certify platform execution or package deployment.

## 中文

使用以上命令从当前真实编译器和两份独立入口源码自动生成双语 HTML/JSON。输出固定在已忽略的 `build/api-reference/`，不自动提交或发布，不运行示例、安装依赖或调用 GitHub Actions。签名来自编译器已检查源码的 UTF-8 字节区间；链接用精确包名与声明名计算 SHA-256，双语锚点完全一致。

`curated-family` 是明确列出成员的审阅过的双语 API 族说明，不等于逐签名独立注释；`structural-only` 只展示真实结构签名，不编造行为。公共入口字段、传递模块、宿主原语及合成声明不在本次范围。大写约定可能使内部帮助函数可见，不代表稳定业务 API。正常 Release 不应导入 Dev 包；语义、平台和真实设备证据以组件、Dev 文档与 PLAN 中的对应记录为准。
