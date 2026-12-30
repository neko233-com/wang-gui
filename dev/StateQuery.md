# Exact stamped semantic state query

Dev-only `op:"query-state"` requires the existing authenticated instance/token
and exact currently published `frame` and `fingerprint`, even on the first
page. Supply one existing semantic flag as `state`: enabled, disabled,
readonly, selected, expanded, collapsed, checked, unchecked, focused, busy,
or sensitive. Optional `id`, exact `ordinal` (requires `id`) and `role` filters
are conjunctive. Offset0..4096, limit1..32 (default32); an exact end offset is
an empty terminal page, beyond the matching total refuses. No coordinates,
action, value, selectors or verified-capture flag are admitted. The new state
parameter is explicitly refused by every old operation; nested batch selectors
remain unchanged and do not admit this parameter.

The server scans up to 4096 already published controls in stable paint order
and returns only matching compact `matches` rows, exact `state`, `total`,
`offset`, `nextOffset`, `truncated`, `budgetLimited`, fixed rowLimit32 and
byteLimit65536. Each row has only stable id/ordinal, existing semantic role,
admitted state flags and exact parent key/null, same compact contract as
`ancestors` and `hit`. No labels, raw values, coordinates, actions or arbitrary
app context. Empty is explicit; multiple focused controls are returned as
multiple app-authored semantic states, never fabricated singular OS focus.
No action callback or published-state mutation. The application owns semantic
identity and state authority; do not place private values in stable IDs.

CLI: `python3 scripts/gui_dev.py query-state --output-root ROOT --generation GEN
--frame FRAME --fingerprint HASH --state focused --limit 32`. Optional `--id`,
`--ordinal`, `--role`, `--offset`, `--limit`. The supervisor validates exact
field set, state/identity/role, current generation, exact stamped receipt,
matching row membership and unique identity, continuation/row/64KiB app wire
cap, and rejects arbitrary extra content. Only current published source is
used; no automatic inspect fallback or native focus/accessibility claim.
Normal GUI and Release imports remain unchanged.

## Actual scoped qualification

Official Wang 1.0.11 Mac ARM64 SHA256
`da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`,
CWANG=0 and empty PATH. Strict Dev 163 functions/5 modules and probe256/7,
zero diagnostics. Actual native `StateProbe.wang` image SHA256
`52c100645ff74439bc74f161a0a64a37170b135a495ff3894b363d433d894e58`,
`VerifyQueryState.py`: two independent own localhost instances, selected35
rows pages32/3, two explicit focused rows, exact identity/role/ordinal, empty,
wrong/stale/auth/duplicate-key and old-operation state argument refusal,
compact shape/content/continuation verification, actual CLI and shared
production handler via private synthetic supervisor endpoint, unchanged
state/second instance and acknowledged close. Affected unchanged hit probe
rebuilt SHA `c00326c8c9eb022407603b4f53088b298b148260b165e0a2fc89939d3e528957`
and ancestor probe SHA
`6c346d23d07269d5487de7d9a02b151c42a03a9afe6f645fca57e9e4879a2dd3`,
both actual native own localhost two-instance and CLI handler regressions
green (12 logical hit points; depth70 ancestor pages32/32/6).
No full packaged Dev launcher/retention, WBC native socket, physical OS
focus/keyboard/IME, native window or accessibility API claim.
