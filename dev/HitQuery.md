# Exact stamped semantic hit query

`op:"hit"` is a read-only Dev-only request using the existing authenticated
instance/token and exact currently published `frame` and `fingerprint`, plus
integer `x` and `y` in the application's own published surface coordinates.
The point is not a physical OS or global pointer position. No `id`, ordinal,
role, pagination, action, value, selector or capture flags are admitted.
Unknown/duplicate fields and non-integer coordinates fail closed; points
outside the actual surface are explicit `outside-surface`, not a hit/miss.

Hit selection uses the same existing half-open `Inside` rectangle authority
and reverse published paint order as action occlusion. The highest row that
contains the point wins, even when disabled, readonly, a label, or otherwise
not actionable. It never falls through to lower controls. A point within the
surface with no containing control returns `hit:null`. A hit returns the
same compact semantic row contract as `ancestors`: only stable id/ordinal,
role, admitted state flags and exact parent key/null. No labels, raw values,
coordinates, action metadata, app context or private credentials. The app
owns the clipped published geometry and semantic IDs; this is not a visual
pixel proof or automatic action admission. A bounded scan of at most 4096
already published controls, at most one compact row, and 64KiB full response
cap need no tree rebuild or action callback. The exact frame remains current
unless the application independently publishes a new one.

CLI: `python3 scripts/gui_dev.py hit --output-root ROOT --generation GEN
--frame FRAME --fingerprint HASH --x X --y Y`. The supervisor independently
checks exact fields, generation, response stamp and compact shape/cap;
coordinates must be exact integers in 0..16383, then the app enforces actual
surface width/height. There is no fallback to inspect or action, and no
physical movement/click/focus. Use current generation/frame/fingerprint and
separately explicit app-authorized actions when needed. Prior pinned endpoints
without this query reject unsupported operation. Normal GUI and Release do not
import the Dev inspector.

## Actual scoped qualification

Official Wang 1.0.11 Mac ARM64 SHA256
`da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`,
CWANG=0 and empty PATH. Strict Dev 162 functions/5 modules and probe 255/7,
zero diagnostics. Actual native `HitProbe.wang` image SHA256
`1ac21bf7d51dfddb3a30aef3369b48dd68af4a9a15dd0896987bb29f4dccd4f7`,
`VerifyHit.py` two independent own localhost instances, 12 exact synthetic
points including topmost disabled/label, half-open edges and in-surface
miss, duplicate exact ordinal, stale/auth/duplicate-key/compact shape
refusals, actual CLI command and shared production per-command handler with
private synthetic supervisor endpoint, no extra content or read-only state
mutation. Both own sessions acknowledged close.

Affected unchanged ancestor probe rebuilt on this exact source (native SHA
`99ab6a57acf86e613a2be1012088a710365266892296908e4311a14b88a312df`),
actual two localhost instances depth70 parent pages32/32/6 and existing CLI
handler/refusal regression green. No full packaged Dev launcher/retention,
WBC native socket, physical accessibility/keyboard/IME or window claim.
