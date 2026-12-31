# WGIE keyboard/IME semantic reducer (unqualified source draft)

The existing standalone `wang-gui-input` entry validates WGIE/1 ordered records and exact surface generation. Extend that same entry without another wire or OS API. `KeyboardInput.Begin(raw)` uses its own `EventCursor`; it refuses a new batch until all previous records are consumed, validates whole packet before any action. `Next()` consumes one original observation plus semantic action; the app can route pointer/hit/focus between observations in one batch. No direct dependency on legacy `Gui` or `Events` tree, no desktop global hooks or input injection. `Observation` always diagnostic even for ignored events; only Action/ShortcutEligible/Text is semantic. Existing HID USB usage and native B diagnostic are separate from produced text. Consumers binding commands should use canonical usage, never infer logical text from B/physical key or convert platform virtual codes without explicit map.

- Physical HID4..231 fixed232 slot index; unknown usage0 remains diagnostic not held or actionable. Separate original press, matching release, duplicate/unpaired edges, observed host repeat. Modifiers exact Shift1/Ctrl2/Alt4/Super8/Caps16. Modifier change records event sequence epoch so held old chord cannot resume after changing and restoring modifiers. No repeats by default; app explicitly allows a held nonmodifier after routing the original press, repeat mode none/host/clock. Host mode honors admitted repeat flag only; clock mode ignores host repeats, explicit monotonic session frame micros, positive checked delay/interval and max1..64/frame, fair round-robin at most one/key/frame, coalesces overdue pulses instead of a burst. Repeat eligibility idempotent, no timer wrap, no synthetic characters. Clock uses observed held state and event delivery order, so do not claim real OS repeat timing when events arrive late; use host mode for actual host repeat. `SkippedClockRepeats` counts coalesced pulses for emitted key, not dropped OS events. No per-frame allocation claim; state arrays preallocated, action objects still values.
- Surface Focus/Visibility observations and app widget `SetTarget` separate. Target and modal/scope IDs explicit positive identity or0 surface scope, revision must increase when changing identity. Same exact revision/identity is idempotent. Focus loss, hide, target change, overflow reset, explicit Close clear held/preedit and disable repeat; no invented key-ups or releases. Hidden does not change actual observed Focused (not inferred); visible does not imply focus. `CloseRequested` remains advisory and only app `Close` terminates model. Overflow reset invalidates focus and blocks new WGIE until exact cursor AcknowledgeReset, after app cancels its pointer capture/drag; no synthetic lost event. Key state and composition do not leak across surface/revision.
- Committed text is separate kind7, not synthesized by KeyDown/Repeat. CompositionUpdate8 preserves exact preedit and provider UTF8 byte selection (validated scalar boundary by existing wire, not full grapheme guarantee); preedit is never committed until actual kind7. Cancel9 clears only active preedit. While preedit active shortcuts and all old repeat are suppressed. Focus/target changes cancel and disarm composition. WGIE/1 has no native widget/IME target serial: `ArmText(revision,drainedSequence)` requires a fully drained admitted batch and exact current positive widget and revision; caller may arm ONLY after a verified provider barrier cancelling/retargeting previous native text client, which current pure reducer cannot prove. Without native target/barrier support leave unarmed; do not treat late commit as newly focused target. `DisarmText` explicit. Text edit/selection model and UAX29 grapheme boundaries separate, not inferred from codepoints or glyph IDs. Delivered KeyboardAction contains a detached bounded observation snapshot; use the authoritative TextDocument façade to route preedit/commit without retaining a borrowed map.
- Synthetic tiny tests: sequential pointer focus and host repeat/modifier transitions; unknown/unpaired key; exact composition commit once/late old target suppressed; reset/focus loss; bounded round-robin clock and near-int64 timing overflow; hide/close advisory. Actual official Mac ARM64 Wang 1.0.11 CWANG=0 VM/WBC/native passed, see [Official1011.md](Official1011.md). Prior WGIE receipt is separate. Future production host needs exact HID down/up/modifier/IME ordered provider, target barrier + native lifecycle verification. No user-local input or physical provider test.

## Logical Tab focus order

[FocusNavigation.md](FocusNavigation.md) specifies the owned bounded active
scope order, exact fresh semantic Tab stamp, Shift direction, optional wrap,
app-confirmed logical target revision and one-shot reducer transition. No
repeat, preedit or stale/foreign layout admits focus change; SetTarget and
verified provider text retarget/drain barrier remain unchanged. Actual five
new and fourteen unchanged related cases passed official Wang 1.0.11 all
three modes. No physical keyboard, OS focus or accessibility-tree claim.

## Pure primary text shortcut dispatch

See [Primary text shortcuts](README.md#pure-primary-text-shortcuts): fresh internal WGIE A/Z/Y with explicit Ctrl/Super policy, bound doc and monotonic input/serial, one-shot SelectAll or existing exact Undo/Redo plan requiring app acknowledgement. No caller action authority, clipboard/native key mapping/physical claim.

## Pure bound word commands

`keyboard.DispatchWordCommand(doc,wordModifier,scope,documentRevision,serial,maxResultBytes)`
shares the single fresh internal text press slot and the existing bound document
sequence/high-water/serial admission with primary shortcuts. The caller chooses
Ctrl or Alt word modifier independently of Ctrl/Super primary policy. The only
accepted fresh HID usages are Left80/Right79 (exact modifier, optionally Shift
to extend) and Backspace42/Delete76 (exact modifier, no Shift). Caps does not
change the chord. Mixed modifiers, repeats, stale scope/target/revision, unarmed
text/IME/reset/retarget and detached caller action do not authorize dispatch.
The primary A/Y/Z method retains its old behavior and error reason for other keys.

Navigation is logical default-boundary movement, not visual bidi or dictionary
segmentation. From the actual caret move one accepted default boundary; no Shift
collapses to destination, Shift retains anchor. At an unchanged edge return
`word_edge` without selection change; an existing selection may collapse to that
edge without Shift. Deletion delegates to `PlanWordDelete`; the app must apply the
exact edit and acknowledge with `CompleteEdit` or abort with `AbortPlan`, never
mutate guessed selection first. Result uses existing compact `PrimaryShortcutResult`
shape with Command WordPrevious/WordNext/WordBackspace/WordDelete.

Once a recognized, correctly bound observation admits, its sequence and internal
slot are consumed even if index unprepared, edge/no-change, or output cap refuses.
These operation refusals do not consume edit serial; a successful move or an
admitted edit plan consumes serial. Fresh new observation required to retry even
if same serial is still available; abort does not restore the old event or serial.
Invalid policy/chord/negative cap/stale binding before admission consumes neither.
Trusted document helpers are not OS authentication. No physical keyboard/IME, OS
key mapping, clipboard or automatic input injection. Actual official Wang1.0.11
Mac ARM64 CWANG=0 new3 and affected prior34 each Source/WBC/native, all green.

## Explicit logical-primary adapter mode

WGIE/1 remains physical HID observations and native diagnostic code, never a
layout-aware text command. Applications that need layout-aware primary text
shortcuts may explicitly opt in at the already drained, active text target
with `ArmLogicalPrimary(targetRevision,drainedSequence,layoutRevision)`
(layoutRevision > 0, caller-owned). Existing `ArmText` remains positional.
An already armed target accepts only the exact same mode/layout; to change
mode or layout, explicitly disarm then re-arm after the required verified
provider retarget/drain barrier. Focus/target/reset/close disarms and clears
mode and the latest text press. Existing held/action/game HID semantics and
WGIE bytes are unchanged. Word arrow/delete commands remain separate logical
default-boundary commands on their existing physical usages.

After a fresh actual reduced letter HID4..29 press in logical mode, the
trusted app adapter supplies exactly one logical token A/Y/Z/Other via
`DispatchLogicalPrimaryShortcut(doc,policy,scope,documentRevision,serial,layoutRevision,observationSequence,physicalUsage,logicalKey)`.
Exact current layout revision, fresh sequence, same physical usage and existing
owner/surface/focus/scope/document revision/serial binding are required. The
logical token is a caller assertion, not authenticated OS layout knowledge; no
arbitrary text or native key mapping is inferred. The same Ctrl/Super chord
mapper and existing SelectAll/Undo/Redo transaction apply. Positional primary
dispatch is closed while logical-armed: synthetic QWERTY HID4/A and AZERTY
HID20/A both select, AZERTY HID4/Other does not. No application/system quit
command exists in this route.

A valid correctly bound Other or unmatched logical chord retires the fresh
observation and document sequence with no edit serial, selection or history
effect; no later relabeling/replay of that observation. Invalid layout/token,
wrong stamp/usage/binding or invalid policy rejects before admission. A
recognized command uses the existing consumed/acknowledged transaction,
including abort/no replay. Repeat, IME and stale target barriers are unchanged.
These are pure synthetic adapter tests, not physical keyboards/IME, native
layout detection, OS input authentication or application commands outside the
text document. Actual official Wang1.0.11 Mac ARM64 CWANG=0 new3 and prior33
affected cases each Source/WBC/native green.

## Bound plain logical editing

After reducing a fresh press, call `DispatchLogicalEditCommand(document, scope,
documentRevision, serial, maxResultBytes)` on the same armed KeyboardInput.
It routes only logical HID Left/Right with no modifiers or Shift and
Backspace/Delete without modifiers. The same fresh press slot and exact
owner/surface/target revision, scope, sequence and serial guard used by existing
word/primary commands apply. No caller-supplied detached key action can authorize
routing; a word/primary chord remains available only to its proper dispatcher.

Left/Right moves one committed extended grapheme boundary (EGC), collapses an
existing selection toward the arrow without Shift, and extends directionally
with Shift. At an edge with no effect the observation is retired without an edit
serial. Backspace/Delete reuse the existing bounded EGC splice planner: selected
range or one adjacent grapheme; the app must acknowledge the exact resulting
text via CompleteEdit or abort. A refused edge/output cap retires only the
observation; no change to committed text/history and no replay. An admitted
splice or actual move consumes the edit serial. Existing undo/redo semantics
remain intact. Invalid chord/binding/limit, IME, repeat, reset and disarm reject;
no hidden system key mapping, native/physical input, visual bidi arrows,
clipboard or provider claim. Scoped actual released
Wang 1.1.0 macOS ARM64, CWANG=0: strict ownership check 393 functions/10
modules, zero diagnostics; the four new PlainEditCommand tests each passed
Source/WBC/native (4/4 each, zero failed/skipped/unsupported). Only the new
affected file was executed; no historical test rerun or package/platform
compatibility requalification. The existing package toolchain sidecar remains
unchanged at 1.0.11 pending separate migration review.

## Explicit hard-line keyboard navigation

For an editor whose navigation policy follows document hard lines (not wrapped
visual rows), call `DispatchHardLineEditCommand(document, scope, documentRevision,
serial, maxLines)` after the fresh armed HID Home/End/Up/Down press (74/77/82/81).
Only unmodified or Shift chords are admitted. Ctrl/Alt/Super, stale scope or
revision, IME, repeat, reset and detached action copies cannot enter this route.
The same one-shot observation and exact owner/surface/target/edit serial guards
apply, now with those four additional fresh keys captured by the reducer.

Home/End targets the current hard-line first/last EGC boundary; Up/Down
clamps the retained preferred EGC column to the adjacent hard line and restores
it on return. Shift retains the anchor; plain navigation collapses at the
computed caret. CRLF is one grapheme line break; isolated CR or LF each forms a
line break, including an empty terminal line. Horizontal/edge motion resets
the existing preference when it actually changes selection. No effective
anchor/caret change consumes only the observation, not serial or preference.
A caller cap of 1–65536 is checked before dispatch; an admitted observation
whose exact hard-line index exceeds the cap is retired without selection,
serial, text or history change. Cache construction is bounded and uses the
existing index; no layout, text replacement, GPU, native provider or OS mapping
is implied. The visual row APIs remain separate. Actual scoped qualification
on the new selected test file only. Actual official Wang 1.1.0 Mac ARM64,
CWANG=0, empty PATH, one worker: strict ownership 395 functions/10 modules,
zero diagnostics. All three new HardLineEditCommand tests passed each Source,
WBC and native (3/3 each, zero failed/skipped/unsupported); all four stderr
streams empty and owned scratch removed. The initial scratch path guard
stopped before compiler invocation; only canonical scratch root was corrected.
No old test rerun, physical input/visual/provider claim or package pin migration.

## Trusted app-owned atomic directional selection

`TextDocument.SetDocumentSelectionRange(revision, segmentationRevision, owner,
serial, kind, anchor, caret)` admits a single app-owned semantic operation.
The caller serializes document access and binds the command to the exact
committed document owner, text revision, segmentation revision and strictly
newer edit serial. The only coordinate kinds are `Byte` (UTF-8 offsets) and
`Utf16` (UTF-16 code-unit offsets). Both endpoints must independently match
certified EGC boundaries, no snapping or surrogate-half positions. Both are
resolved before a single exact range mutation; directional anchor and caret
are not reordered. Pending edits and active composition refuse.

The detached result is `Ok`, `Code`, `Changed`; a valid identical range is
`Ok=true, Code="no_change", Changed=false` and does not consume a serial or
reset the preferred hard-line column. Invalid/stale results never mutate
selection, committed text, history or preference. On an actual range change,
the same edit serial is retired and the existing preferred column reset; no
new history entry or text edit. Existing keyboard observation/input routing
is independent; this helper is trusted application code, not authentication
of OS events or permission for external automation. No Dev protocol,
visual-wrap/bidi layout, clipboard, physical provider, or text discovery
authority is added. Scoped actual official Wang 1.1.0 Mac ARM64,
CWANG=0, empty PATH, one worker: strict ownership 394 functions/10 modules,
zero diagnostics; the three new AtomicSelectionRange tests passed Source,
WBC and native (3/3 each, zero failures/skipped/unsupported). All four
stderr streams empty; exact seven source files and one new test in owned
scratch, cleaned after use. No prior tests rerun, installed-consumer or
platform/provider claim, nor toolchain sidecar migration.

## Trusted app-owned exact single-range edits

Use `TextDocument.PlanDocumentRangeEdit(revision, segmentationRevision, owner,
serial, kind, start, end, expectedText, replacement, maxResultBytes)` for one
explicit, ordered replacement/insertion/deletion without first changing the
live selection. The caller supplies the exact committed owner, revisions and
newer edit serial. Coordinate kind is `Byte` (UTF-8) or `Utf16`; both endpoints
must be existing EGC boundaries and start must not exceed end. The existing
`PlanBatchEdits` transaction validates the caller's exact expected source bytes,
replacement UTF-8 and bounded output. Equal supplied expected/replacement
texts are refused as a non-edit, not as proof of source equality.

This convenience builds one owned batch row and delegates the existing
planner; no alternate splice or history implementation. It does not mutate
selection while planning, and on refusal leaves committed text/selection/
history/serial unchanged. An admitted plan retires its serial and requires
the existing exact owner-provided `CompleteEdit` receipt (or `AbortPlan`).
Incorrect acknowledged bytes refuse while pending; successful completion
adopts committed text and preserves the original directional selection in
history for undo. No clipboard, physical input, network, arbitrary file or
Dev protocol operation is authorized. Scoped actual official Wang 1.1.0 Mac
ARM64, CWANG=0, empty PATH, one worker: strict ownership 395 functions/10
modules, zero diagnostics; new DocumentRangeEdit tests passed Source, WBC
and native (3/3 each, zero failures/skipped/unsupported; all four stderr
streams empty). Exact seven source files and only the new test in owned
scratch, cleaned after use. No old test rerun, installed-consumer, other
platform/provider claim or toolchain sidecar migration.

## Trusted app-owned bounded complete literal replace

`TextDocument.PlanDocumentLiteralReplaceAll(revision, segmentationRevision,
owner, serial, needle, replacement, maxScanBytes, maxHits, maxResultBytes)`
is an explicit whole-document, case-sensitive literal edit. It reuses existing
`FindLiteral` from byte zero with 1–1,048,576 candidate-start bytes, at most
32 nonoverlapping exact EGC hits, and its bounded needle lookahead (needle
UTF-8 length up to 4096 bytes). A page with a continuation is refused as
`search_incomplete`, even if there might be no later match. There is no partial
hit plan or automatic repeated page/committed-edit loop. A cap reached exactly
at terminal completion may succeed. Empty needle, equal needle/replacement, no match,
invalid owner/revisions/serial, IME or pending edit, and bounds fail closed.
An equal nonempty needle and replacement is refused as a non-edit, not proof
of source equality. An empty replacement is an explicit deletion.

Only after the complete admitted search creates a bounded ordered list of
new owned rows (exact expected needle), it calls existing `PlanBatchEdits`.
The same effective byte cap applies to the enclosing edit extent and final
document; no alternate splice/history or unbounded allocation. Refusal returns
neutral MatchCount/ScannedBytes and a refused plan without live state changes.
Successful result reports exact MatchCount and observed ScannedBytes plus
the existing admitted EditPlan. Caller acknowledges exact committed text or
aborts using existing ownership/serial semantics. Current directional
selection is untouched before acknowledgement. No raw search result payload
on refusal, no clipboard/Dev/CLI/network/device authority, no regular expression
or case-folding. Scoped actual official Wang 1.1.0 Linux x64 native cloud
compiler SHA256 `63412b8b59ceaf38681620231b38f37ca93f5346ed38fa10aa49f06042dce6fc`,
CWANG=0, empty PATH, one worker: strict ownership 397 functions/10 modules,
zero diagnostics; the three new LiteralReplaceAll tests each Source/WBC/native
3/3 (9 actual tests, no failures, skipped or unsupported). Exact seven source
files and only new test staged with Git/SHA/byte checks, all four stderr streams
empty, owned scratch and staging files cleaned. Old tests not rerun; toolchain
sidecar retained. No Kiri, Mac, other-platform, physical input, installed-consumer
or provider qualification claim.
