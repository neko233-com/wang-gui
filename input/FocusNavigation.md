# Logical Tab focus order

`CreateFocusOrder(surface, scope, layoutRevision, rows, maxRows)` creates a
private owned snapshot of app-authored logical focus order for **one** active
surface generation and scope. Positive stable IDs are unique, including any
ineligible row; every row must match the scope. Revision and surface are
positive; scope0 is explicit root scope. The caller supplies authoritative row
order and current layout revision. `maxRows` is `0..1024`. Visible, enabled,
TabStop must all be true to receive a Tab step. The model copies scalars, not
caller row references, and frames exact order identity (surface, scope,
revision, ordered IDs, flags) as SHA256.

A bounded linear construction creates an ID index and previous/next eligible
row arrays. Logical traversal uses an indexed current row and constant-size
array access; it never rebuilds or scans rows for a key. A current positive ID
must exist in the order, even if it is not itself a Tab target (e.g. pointer
focus). Current target0 starts first/last by direction. No target, unknown
current target, single current target, and no-wrap edge are explicit
refusals without mutation. The caller opts into wrap; no cross-scope fallback.

Call `KeyboardInput.PlanTabFocus(order, currentLayoutRevision, allowWrap)`
immediately after `Next` reduces a fresh USB HID Tab (43) press. Only the
reducer's internal exact last semantic sequence is authority, not a caller's
modifiable detached KeyboardAction. Shift reverses; Caps does not change
navigation. Ctrl, Alt and Super chords, host/clock repeat, duplicate/unpaired
press, active preedit, stale observation, focus loss/hide/close/reset, exhausted
target revision and foreign surface/scope/layout fail closed. A new accepted
batch or observation, target transition or clock frame invalidates the stamp.
A detached plan does not mutate any focus state; an app may choose not to
apply it.

After app-owned logical focus changes to the exact target, call
`ConfirmTabFocus(order, currentLayoutRevision, plan, actualTarget,
newTargetRevision)`. The reducer recomputes and checks the whole plan from its
current state and exact immutable order; altered target, identity, revision,
sequence, direction/wrap, wrong actual target, replay or non-new revision
refuse. Exact copies of the semantic plan are not cryptographic credentials:
the actual current reducer stamp and recomputation are required, and success
is one-shot because the established `SetTarget` transition clears input and
the stamp. The application owns layout/focus truth; it must not pass an old
layout revision as if current. The existing independent `SetTarget` API is
unchanged. `ConfirmTabFocus` only changes this pure reducer's logical target;
it neither makes nor confirms an OS focus request. The existing text-arm
drain and verified provider cancel/retarget barrier remain mandatory before
new native text events may be accepted.

No spatial arrow navigation, visual/bidi order, OS accessibility tree,
physical keyboard/IME or window qualification is claimed. This is a reusable
pure app-level focus contract with explicit modal scope.
