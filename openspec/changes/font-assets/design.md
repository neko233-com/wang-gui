## Context
A family name alone does not establish that Windows can select the bundled font or render Chinese without fallback.

## Goals / Non-Goals
Select two complete upstream static TrueType instances, not locally converted or subset copies. No global installation or registry change. Other platforms and every Unicode code point are outside this evidence.

## Decisions
- Use the official Google Fonts download manifest, select the static regular files and include the corresponding full OFL text.
- Check font metadata and glyph availability through GDI with process-local registration. Document exact release URLs, byte sizes and hashes for reproducibility.

## Risks / Trade-offs
Fonts increase installer size. Include only two regular weights and preserve both attribution files. Upstream manifests may change; use the documented URLs and checksums to identify these exact files.
