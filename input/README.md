# WGIE/1 ordered window observations

Independent pure Wang package `wang-gui-input` (typed Git subdir `input`).
Used for portable window/input event admission into Wang-owned layout,
semantic controls and event router, not for OS input injection. No raw Ptr,
provider discovery, system widget rendering, desktop focus/key/mouse writes
or implicit GUI opening. No actual AppKit, Win32/X11/Wayland event provider
is implemented by this package.

`Decode(raw,expectedSurface,expectedSequence,previousTimeMicros)` validates
entire packet before returning owned records or an empty typed error. The
caller binds the exact provider-issued window/surface generation (not a
bare integer as an authority). `CreateCursor(handle).Accept(raw)` updates
only on complete valid input, rejects stale and foreign batches. Explicit
overflow reset blocks later batches through `ResetPending` until exact
`AcknowledgeReset(sequence)`; the app must cancel pressed keys/buttons,
focus-dependent actions, pointer capture, drag and preedit before acknowledging.
There is no silently invented click or previous key state. Empty poll is a
valid no-op and does not advance sequence/time. `Encode`/`EncodeReset` create
synthetic observation fixtures only, never native injection.

## Canonical little-endian wire

Header48 bytes: `WGIE`, u16 version1, u16 header48; u32 eventCount (≤64),
u32 stride64, u32 payloadBytes (≤16384), u32 flags (0 ordinary, 1 overflow
reset); i64 positive exact surface generation, i64 previous acknowledged
sequence≥0, i64 last sequence. Normal `last-base=count` (checked without
overflow); reset count=payload=0, last>base. Exact total length ≤20528.
Reset may skip sequence only explicitly. Monotonic nonnegative signed64
microseconds from provider's session-local monotonic clock, not wall time.

Record64 bytes:
- offset0 u8 kind, 1 flags (1 repeat only key-down), 2 u16 modifiers
  Shift1/Ctrl2/Alt4/Super8/Caps16, 4 u32 reserved0;
- 8 i64 sequence exactly contiguous base+index+1, 16 i64 time monotone
  (equal timestamps legitimate);
- 24/28 i32 signed top-left **backing-pixel Q8** x/y (capture may go outside),
  32/36/40/44 i32 kind-specific A/B/C/D; 48/52 u32 contiguous relative text
  offset/length; 56 u64 reserved0. Non-pointer x/y are zero.
- Payload after records, canonical contiguous ranges including zero length,
  ≤1024 bytes/event, actual UTF8 (no invalid/control except TAB/LF/CR).
  Selection ranges are UTF8 byte boundaries, not UTF16 code units.

Kinds (unused fields zero; no pointer or key injection API):

| Kind | Observation | A/B/C/D |
|---|---|---|
|1|PointerMove|zero|
|2/3|PointerDown/Up|A button 1 left,2 right,3 middle,4/5 extras|
|4|Scroll|A/B signed pixel deltas Q8, nonzero, bounded ±65536px|
|5/6|KeyDown/Up|A physical USB HID keyboard usage 4..231, 0 unknown; B platform native diagnostic 0..65535; no OS action from B|
|7|CommitText|nonempty UTF8; independent from key event|
|8|CompositionUpdate|A/B selected preedit byte start/length, empty allowed|
|9|CompositionCancel|zero|
|10|Focus|A 0 lost,1 gained|
|11|Resize|A/B backing pixel w/h, C/D logical point extent Q8; backing 1..4096, ≤8,388,608 visible pixels (offscreen cap unchanged)|
|12|CloseRequested|zero, advisory until app explicitly closes|
|13|Visibility|A 0 hidden/minimized,1 visible; no fake zero-sized drawable|
|14|PointerCancel|zero, app cancels capture/drag|

Mods zero on lifecycle/cancel; explicit status if future provider cannot
map a capability. `KeyDown` is physical key position, not produced text;
IME committed/preedit are separately observed and must not double-insert.
No claim physical IME/keyboard, drag capture, DPI or native event parity.

## Future official native provider boundary

AppKit main-thread owned `NSWindow` + custom content/Metal surface (no system
widgets), Win32 D3D12 hardware/WARP with raw input messages only to own
window, Linux respective OS window service. Bounded ring per generation;
no event tap/global hook or system-wide injection. Poll by explicit
app loop, bounded count/time; coalesce only disposable move/resize if
explicitly specified before assigning sequence, never key/button/IME edges.
On queue overflow, report reset and actual latest extent/visibility/focus
snapshot as separate post-ack observations, never synthesize lost press.
Do not close a requested window before app decides; close invalidates
surface generation and child textures. Convert resize/backing metrics on
the UI owner thread and reject unsupported oversized drawable explicitly;
no guessed scale. For macOS IME implement `NSTextInputClient` own view,
translate verified UTF16 NSRange to UTF8 byte boundaries; candidate placement
requests supply bounded own field rect; if unsupported report explicit status.
Do not open an actual visible window or OS modal on user's desktop just to test
pure packet; maintainer-owned isolated app/nonactivating window separately.

## Actual pure stock0 receipt

Exact stock0 compiler SHA256
`454d33da279383ff1a10bf77bdf90ec0e17f8f60696655c9139491e3f5e98a4e`,
strict 3 modules/97 functions/13 structs ownership0, focused VM/native4/4.
`examples/OrderedWire.wang` strict5 modules/104 functions/13 structs,
actual Mac AOT and VM byte-identical output: canonical 1015-byte packet
SHA256 (lowercase wire hex) `119ec00140763f98527a4479aecfea0c735751f20d6d34f4d48069f8f6656e1a`,
native Mach-O `3e792ec85848e7ba1bbd465849ae2a1d86e07e31d5874ff75dd1266a7083f5a6`.
15 ordered resize/focus/pointer/key/scroll/preedit/commit/cancel/close events,
foreign/stale/malformed no mutation, input copy, explicit overflow ack,
64 records/16KiB text and exact max signed sequence boundaries. Tiny
synthetic observations only; native window/provider remains unchecked.


[Actual isolated AppKit window provider feasibility and cross-platform typed
window design](WindowProvider.md): real own nonkey lifecycle resize and
CAMetalLayer drawable GPU readback; present callback not observed, direct
IME/overflow callback fixtures synthetic. Actual stock0 parser VM/native
identical. Pure WGIE resize visible cap expanded, old offscreen unchanged.

[Actual own CPU-native window tile presentation](CpuWindowPresentation.md)
uses stock0 Wang CPU tiles and isolated AppKit/CoreGraphics exact own-view
readback, no GPU API; Windows DIB/BitBlt explicit design and typed native
provider still separate.

## Keyboard and text composition

`CreateKeyboard` and sequential keyboard reducer in this same WGIE/1 entry
consume only admitted observations. See [KeyboardReducer.md](KeyboardReducer.md)
for bounded held state, explicit target revisions, reset/focus/visibility,
repeat clock policy and required native text retarget barrier. Pure reducer and five sequence test cases passed actual official 1.0.11
VM, WBC and native; physical provider input remains unqualified. The package declares
exact `wang-toolchain.toml` for external release verification; do not use old
compiler compatibility or treat metadata as native compiler enforcement.

## Logical Tab focus navigation

[FocusNavigation.md](FocusNavigation.md) defines bounded active-scope order,
fresh semantic Tab plan and app-confirmed logical focus transition. This is
not OS focus or accessibility provider qualification.

## Unicode17 default word boundaries

See [UnicodeWord.md](UnicodeWord.md) for the pure word segmenter, exact
UTF8/UTF16 offsets, pinned licensed data and full official conformance,
including transactional `PlanWordDelete` using the exact prepared EGC-safe
word boundaries and existing edit acknowledgement/history.
Layout-aware text primary shortcuts may explicitly opt into a trusted logical
adapter token mode; see [Logical primary mode](KeyboardReducer.md#explicit-logical-primary-adapter-mode).
Bound fresh keyboard word navigation/deletion uses explicit Ctrl or Alt policy; see
[Pure bound word commands](KeyboardReducer.md#pure-bound-word-commands).
This is not dictionary segmentation or physical keyboard/IME support.

## Grapheme selection

See [UnicodeSelection.md](UnicodeSelection.md) for the pinned Unicode 17
segmenter, exact UTF-8/UTF-16 cluster offsets, revisioned selection and
IME observation routing, plus 766 official conformance vectors. All 766 vectors passed actual official 1.0.11 VM, WBC and native; physical
provider acceptance remains pending.
Caller-measured LTR visual rows, caret hits and bounded selection rectangles
are described in [Visual text geometry](UnicodeSelection.md#caller-measured-visual-text-geometry-monotone-ltr).
Bound fresh pointer click/drag selection is described in
[Visual pointer selection](UnicodeSelection.md#bound-visual-pointer-selection).

## Text edit history

[TextHistory.md](TextHistory.md) describes opt-in bounded exact undo/redo plans,
app acknowledgement, IME commit history and directional EGC restoration. No
physical shortcut, clipboard or native input claim.

## Pure primary text shortcuts

`KeyboardInput.DispatchPrimaryShortcut(document,policy,scope,documentRevision,serial)` binds a fresh internally reduced WGIE A/Z/Y key press to the already armed exact app-owned text document. Caller explicitly chooses `Ctrl` (Ctrl+A, Ctrl+Z, Ctrl+Shift+Z or Ctrl+Y) or `Super` (Super+A, Super+Z, Super+Shift+Z); Caps ignored, no Alt/other modifier, no repeat. Physical HID A=4, Z=29, Y=28 are provider observations, not a platform key mapping. Wrong owner/surface/target revision/scope/document revision/serial, inactive/reset/disarmed/preedit/pending, unsupported chord, or stale/replayed observation refuses. The route does not take a caller-supplied KeyboardAction: a detached action mutated by the app cannot forge a fresh press. Fresh observation is cleared on next observation/batch, target reset, text disarm or explicit clock frame; recognized and admitted dispatch retires once even if history has no applicable entry.

SelectAll reuses exact EGC selection and returns consumed with no edit/commit; Undo/Redo return the existing exact whole snapshot EditPlan in a PrimaryShortcutResult and require **existing** CompleteEdit/AbortPlan; no implicit document text or history movement. History unavailable returns a consumed refusal, without selection/history change; new admitted press required. Existing direct history APIs unchanged. The low-level document RoutePrimaryShortcut is a trusted app-route helper with bound input sequence and serial guards, like RoutedCommit, not authentication of arbitrary caller-provided OS events; use the keyboard dispatch for fresh reducer authority. No clipboard, native focus/key mapping, global hotkeys, or physical input claim.

Actual Wang1.0.11 Apple ARM64 stock CWANG=0 strict312/9 and317/10 zero diagnostics, three new primary shortcut cases and 25 unchanged related Keyboard6/KeyboardSelection1/TextHistory6/FocusOrder5/TextSelection7 each Source/WBC/native green (84 executions). Unicode EGC select-all exact bytes0→6 and UTF16 0→3, actual reducer action mutation ignored, duplicate/host+clock repeat, Ctrl/Super/Alt and owner/modal/IME/reset guards, exact directional undo/redo whole text acknowledgement and abort no replay.

## Scroll motion

See [ScrollMotion.md](ScrollMotion.md) for deterministic Q8 motion, exact
nested residuals, explicitly captured drag and bounded constant-deceleration
inertia. Routed WGIE observations use a lifetime surface binding and observed
cancellation high-water; reduced motion is explicit. Actual official 1.0.11 VM, WBC and native pure tests pass; physical
touch/capture acceptance remains pending.

[Official Wang 1.0.11 input qualification](Official1011.md): exact Mac ARM64
stock compiler, 61/61 each VM/WBC/native across eight files, including one
ordered interaction fixture and all 766 Unicode vectors. No physical input.

## IME composition display projection

See [UnicodeSelection.md](UnicodeSelection.md#read-only-ime-composition-projection)
for a bounded read-only projected display string and original/projected
UTF8/UTF16 scalar ranges, exact active revision and composition serial,
without document mutation, candidate geometry, rendering or physical IME.
Actual stock1.0.11 new3+prior45 each Source/WBC/native.

## Selection copy and cut seam

See [UnicodeSelection.md](UnicodeSelection.md#pure-committed-selection-copy-and-cut):
bounded detached selected text, exact directional EGC byte/UTF16 ranges and
trusted app copy-ack recheck before existing acknowledged cut plan. No system
clipboard access or keyboard shortcut; paste remains existing Replace.
Actual stock1.0.11 new3+prior48 each Source/WBC/native.

## Measured visual row navigation

See [UnicodeSelection.md](UnicodeSelection.md#measured-visual-vertical-navigation-and-row-edge):
explicit actual caret row/wrap affinity, caller-owned preferred measured Q8 X,
wide/short row movement and exact measured row start/end; no keyboard mapping,
shaping or system input. Actual stock1.0.11 new3+prior51 each Source/WBC/native.

## Atomic multi-range edit plan

See [UnicodeSelection.md](UnicodeSelection.md#bounded-atomic-multi-range-edit):
up to64 sorted disjoint exact old-document EGC edits with expected original
text, full byte/range/cap validation, detached smallest enclosing one-splice
transaction with exact completion/abort and directional undo. No file editing
or scripts/system input. Actual stock1.0.11 new3+prior54 each Source/WBC/native.

## Literal document search

See [UnicodeSelection.md](UnicodeSelection.md#bounded-literal-search-and-exact-egc-pages):
bounded case-sensitive UTF8 literal search, exact EGC/UTF16 result spans,
nonoverlapping accepted hits and explicit cursor paging with bounded lookahead.
No raw text echo or mutation; existing batch planner separately revalidates
expected text and ranges. Actual stock1.0.11 new3+prior57 each Source/WBC/native.

## Document inspection and text pages

See [UnicodeSelection.md](UnicodeSelection.md#exact-document-inspection-and-bounded-text-pages):
exact owned byte/UTF16/ordinal coordinate lookup with optional prepared logical
hard line, and explicit bounded whole-EGC text slices (64KiB/256) with exact
endpoints and oversized required-byte refusal. No text echo in coordinate query
or implicit access/mutation. Actual stock1.0.11 new3+prior60 each Source/WBC/native.

## IME composition clause projection

See [UnicodeSelection.md](UnicodeSelection.md#explicit-composition-clause-style-projection):
explicit trusted app Raw/Converted/Target style ranges over current active
composition, exact complete scalar partition and bounded projected byte/UTF16
coordinates, no raw echo, retained metadata or native candidate geometry.
Actual stock1.0.11 new3+prior63 each Source/WBC/native.
