# Unicode 17 grapheme and selection foundation

Targets Wang 1.0.11 only. Independent static review and actual official Mac
ARM64 VM/WBC/native input tests passed, including all 766 conformance vectors.
See [Official1011.md](Official1011.md). No native input/IME provider claim.

The pure Wang segmenter uses Unicode 17.0 extended grapheme clusters, UAX #29
revision 47, GB3–GB13 and default break. It validates UTF-8 before scanning and
keeps exact UTF-8 byte and UTF-16 unit boundary offsets without normalizing
text. It uses an ASCII path, the Hangul syllable formula and 833 packed scalar
property ranges. All 766 official GraphemeBreakTest cases are present in 32
bounded test functions. The Unicode license and source/output SHA-256 pins
are in UNICODE-LICENSE.txt and UNICODE-PROVENANCE.json. The optional Python
maintainer generator uses already acquired, exact pinned Unicode data;
it is not a consumer build/runtime dependency. See
[UAX #29](https://www.unicode.org/reports/tr29/tr29-47.html).

The application/document owns the authoritative immutable boundary map.
Selection retains only owner, document/segmentation revisions, map kind,
fixed identity, anchor/caret and bounded edit/composition state. Low-level
operations that read geometry or complete an edit explicitly accept the
old exact map; no borrowed map escapes or deep copy is made on selection
movement. Same owner/revision with different text or boundaries is refused.

A map computes its identity once from framed UTF-8 bytes and both boundary
arrays, using bounded SHA-256 streaming (up to 1 MiB text chunks and 64 KiB
offset chunks). The accepted next offset and final total are verified.
Owner/revisions/kind are checked separately. The digest is content identity,
not authentication of an arbitrary native provider. This costs O(text bytes
+ boundary count) at map creation, not on each selection read; exact offset
lookup is binary search and movement uses existing indices. Full map
resegmentation on document replacement is explicit, not an incremental
editing performance claim.

For ergonomic ordinary editors, `Input.CreateTextDocument(...)` owns the
initial map and selection, exposes `Span`, `MoveLogical`, `PlanEdit`,
`CompleteEdit` and other operations, and builds a new map once from the
caller-supplied committed document before a validated swap. The ordered
keyboard façade accepts this document directly. Advanced editors can use
`CreateTextSelection(map, caret)` with their own retained map and pass it
explicitly; they may provide externally certified editing boundaries.
Stale revision/serial is refused before the document builds a new candidate.

Selection remains a logical model, not native text input. Fractional visual layout, bidirectional text, visual wrapping, locale-tailored
word segmentation, shaping, clipboard and OS input remain separate. Default
EGC-aligned word editing is described in [UnicodeWord.md](UnicodeWord.md). External certified
boundary maps are accepted only as caller-supplied cluster boundaries;
scalar-boundary checks alone do not establish UAX #29 conformance. Map kinds
cannot be silently substituted within an existing selection.

The application plans one bounded edit, performs its own storage update,
then completes with the exact resulting newer map or committed document. Wrong revision,
ambiguous/replayed or tampered edit completion cannot mutate selection.
The resulting caret snaps to the next cluster boundary when new text joins
a cluster. Composition preview is distinct from committing an edit.

BindKeyboardSelection only binds a drained, armed keyboard target. Routed
preedit/cancel/commit preserve a surface and target-revision identity plus a
strict provider-sequence high-water mark. The action must match its
observation text/time/modifiers and preedit scalar range. A fresh
application edit serial cannot replay an already routed observation.
Applications must release the selection's input binding on focus, target,
visibility, close and reset transitions; releasing also cancels preview.
Native provider cancellation/retarget barriers and authentic observation
custody are still external. This model is not authentication of fabricated
caller objects or authority to inject system input.

Reproduce qualification with exact official 1.0.11 and CWANG=0; report
compiler/runtime failures rather than using an older fallback.

## Logical hard-line navigation

The owned TextDocument exposes these pure semantic operations:

- `PrepareHardLines(revision,maxLines)` optionally preflights a bounded index.
  Other hard-line operations prepare lazily once per exact owned EGC map.
  The cache contains only line start/end ordinals plus the exact map identity;
  up to 1,048,576 grapheme clusters and 65,536 lines, or a smaller explicit
  line budget. A refused preparation does not change selection or old cache.
- `HardLinePosition(revision)` returns a detached location with zero-based
  Line/Count/Column/PreferredColumn and exact StartByte/EndByte. Column is
  a grapheme ordinal, not a pixel width or UTF-16 unit.
- `MoveHardLineEdge(revision,end,extend)` moves the caret to logical line start
  or end (before its terminator). `MoveHardLines(revision,delta,extend)` moves
  between logical rows from the caret; the desired grapheme column is restored
  after passing through shorter/empty lines. Signed delta clamps at first/last
  line. Extend preserves anchor; otherwise the destination becomes both
  anchor and caret. Successful horizontal/caret, line-edge, document
  replacement, or input focus/composition transition resets desired column.
- CRLF is one break; lone CR and LF also break. Empty and trailing lines
  are preserved. Other Unicode separators, visual wrapping, bidi visual
  movement, glyph metrics and physical keyboard bindings are separate. This hard-line
  index does not implement word segmentation; see [UnicodeWord.md](UnicodeWord.md). Stale revisions, preedit and pending edits fail before caret
  mutation. Successful document replacement invalidates the old hard-line index.

For example, on three hard lines with lengths 4/1/4, moving down from column 3
lands at column 1 and then restores column 3; no provider key injection or
native editing authority is involved. Call these commands from your own
approved keyboard routing/hit/layout layer.

## Optional bounded undo/redo

[TextHistory.md](TextHistory.md) documents exact acknowledged whole-document
replacement, directional EGC selection restoration and bounded opt-in history.
History never substitutes a raw inverse splice that could split a merged grapheme.
Actual six new and fourteen unchanged affected cases passed official Wang 1.0.11
Source, WBC and native; no system shortcut or physical input claim.

## Caller-measured visual text geometry (monotone LTR)

The text document already owns the exact Unicode17 EGC byte/UTF16 boundary
map. An editor may supply its own measured visual row/stop geometry with
`Input.CreateVisualRows()`, `Input.CreateVisualRow(startByte,endByte,topQ8,heightQ8)`
and a flat ordered `List<int64>` of X stops, then call
`doc.PrepareVisualLayout(revision,layoutRevision,rows,stops,maxRows,maxStops)`.
This is not shaping, line breaking, font/raster metrics or visual bidi. The
caller chooses rows and coordinates based on its own measured layout.

- Each row covers a contiguous nonempty interval of exact EGC boundaries;
  all rows partition the entire document. The empty document alone has one
  empty row with one stop. Every row carries one X stop per covered editing
  ordinal including both endpoints, so shared wrap boundary appears in both
  rows. X nondecreasing (zero advance valid), rows ordered in Y with positive
  height and no overlap. Q8 coordinates and extents bounded ±256,000,000.
  Explicit caps 1..65,536 rows, 1..1,114,112 stops (up to 1,048,576 EGCs
  plus row endpoints); full validation before retained row/stop list allocation,
  then detached copy. No retained caller objects; invalid plan preserves old
  geometry and highwater. New layoutRevision strictly increases on successful
  publish across document edits; accepted newer text/segmentation invalidates
  geometry. No geometry inference after reflow.
- `HitVisualCaret(revision,layoutRevision,xQ8,yQ8)` returns current exact
  row/ordinal/byte/UTF16 and measured x/top/height. Half-open Y rows, gaps and
  outside Y refuse; X strictly beyond row endpoints clamps to first/last
  ordinal. Inside row nearest stop, ties (including equal x) choose earliest
  logical ordinal. Binary row/stop lookup, no scan or resegmentation per hit.
  `SetCaretFromVisualHit(...,extend)` recomputes against current owned geometry
  and sets exact caret/anchor via existing EGC selection; no detached hit
  argument can forge selection. No pointer-session or native input injection.
- `VisualCaretRect(revision,layoutRevision,preferPrevious,caretWidthQ8)`
  returns current measured caret rectangle using caller stroke width1..4096
  Q8 and bounded extent. At shared wrap endpoint explicit affinity chooses
  prior row or following row. Hit exposes its row so caller can choose affinity.
  No implicit bidi direction or glyph ink bounds.
- `VisualSelectionRects(revision,layoutRevision,offset,limit)` returns
  directional selection's interval intersected with measured rows, up to32
  rectangles per page in row order, exact byte/UTF16 interval and X/Y/W/H
  including zero-width geometry (not fake ink). Offset indexes intersecting
  rows, explicit total/next offset; collapsed selection empty. Caller keeps
  selection stable across pages; layout revision is geometry authority, not
  a selection snapshot. Stale document/layout, invalid caps, pending edit
  or active preedit refuse all geometry calls without changing selection.

Actual official Wang1.0.11 Mac ARM64 CWANG=0 new3 and prior32 affected
Source/WBC/native cases all green. Synthetic mixed combining Latin/Han/ZWJ
emoji, soft wrap same byte with two measured positions, zero advance,
nearest ties/clamp, directional selection same rectangle geometry, detached
caller mutation, invalid/reflow/IME/pending and tiny33-row paging verified.
Only virtual over-cap checks; no giant actual allocation, glyph/physical
rendering, shaping, bidi, IME caret provider or system input claims.

## Bound visual pointer selection

After the application has focused, armed and bound the text document on the
exact active target and prepared current visual layout, call
`keyboard.DispatchVisualPointer(doc,scope,documentRevision,layoutRevision,serial,session,captureOwned)`
only for the latest actually reduced pointer observation. No caller X/Y or
detached action is accepted; the method reads the matching current internal
WGIE observation in the reducer's owned batch. The app already owns the hit
target and must supply its trusted capture state, not a native capture proof.
First-click focus routing remains application policy.

- Fresh button1 down (no duplicate held edge), plain or Shift with Caps
  ignored: plain collapses to measured hit, Shift extends existing anchor.
  Valid bound down consumes a strictly increasing app session, exact input
  observation and, only on successful hit, selection serial. Drag ownership
  begins only on successful hit and captureOwned=true. No guessed mutation,
  no arbitrary pointer coordinates.
- Captured move and actual primary release use the same session, document
  owner/target/scope/revision/layout and exact previous anchor/caret. Recompute
  measured hit and extend from the retained anchor; successful selection
  consumes the serial, with no text/history mutation. Bound gap/outside Y
  consumes event but not serial, preserves selection; move remains active,
  release always closes. An unhandled delivered release closes before the
  next batch/observation/frame. X clamp and row affinity remain the measured
  layout contract; no automatic scroll/drag auto-pan or visual bidi.
- Wrong scope/session/caller stamp/serial before admission refuses without
  effect; same fresh observation cannot be dispatched twice once admitted.
  Actual current document/reflow or anchor/caret mismatch closes the session
  and retires the original observation in the document when its original
  binding/availability and serial still permit (never mutate a newer or
  unbound document). This compares current selection endpoints, not hidden
  history of an arbitrary caller changing and restoring them.
- Capture loss and actual pointer cancel (kind14) close without rollback;
  explicit `CancelVisualPointer(session)` allows proactive app cancellation.
  `ActiveVisualPointerSession()` exposes current session or zero. Focus/hide,
  reset/close/retarget/disarm, key/composition/commit/window resize and other
  button activity cancel before further routing. Existing keyboard/action/
  WGIE and scroll behavior unchanged. Trusted low-level document helpers are
  not authentication or native input authority.

Actual official Wang1.0.11 Mac ARM64 CWANG=0 new3 and prior44 affected
Source/WBC/native cases all green. Synthetic plain/Shift-click, forward and
reverse drag across measured wrap rows, exact UTF8/UTF16 and same selection
rectangles, detached observation mutation, stale/reflow/selection/IME/pending,
capture loss/cancel/dropped release/retarget/reset and prior keyboard/scroll
regressions. No physical pointer or system capture, focus, user data, shaping,
bidi or renderer claim.

## Read-only IME composition projection

`TextDocument.CompositionPreview(revision,compositionSerial,maxPreviewBytes)`
returns a detached display-only string for an exact active composition over
the existing owned document and selection. The original text is replaced
virtually on the current selected EGC range (including reverse selection).
There is no new composition state and no mutation of document, selection,
history, serial or provider sequence. Repeated reads are allowed.

- Original replacement, projected composing text and projected composing
  selection each expose half-open start/end byte and UTF16 offsets.
  Composition-local selection remains the provider's UTF8 scalar boundary
  range, not EGC, glyph, ink, bidi or candidate geometry.
- Stale document revision or composition serial, inactive/cancelled/committed
  or pending edit refuse without state change. Empty active composition is
  distinct from cancellation. Wrong cap refuses without a partial projection.
- Output cap is the minimum of caller limit, owned document max and 8MiB.
  Scalar lower bound rejects impossible output before the temporary UTF8 copy
  (at most 32MiB); exact byte extent checked before the projected allocation.
  The returned string and ranges are detached from all owned state.
- Existing `UpdatePreedit`, `CancelPreedit`, commit, exact acknowledgement,
  abort and directional undo remain the sole mutation/transaction authorities.
  This does not calculate the OS IME candidate anchor or perform rendering.

Actual official Wang1.0.11 Mac ARM64 CWANG=0 strict363/9 and366/10 zero
diagnostics, new3 + prior45 affected each Source/WBC/native (144 actual).
Mixed Han/emoji exact UTF8 and UTF16, combining scalar, empty active preview,
reverse selection, detached result, stale/cap/cancel, refused edit ack/abort
and one exact committed undo. Initial input byte-length trap retained in
local raw evidence and fixed using exact UTF8 length before output allocation;
no test weakened. No physical input or system IME/native rendering claim.

## Pure committed selection copy and cut

`TextDocument.SelectedText(revision,maxBytes)` returns a detached plain text
snapshot of the current nonempty committed EGC selection, with exact owner,
document/segmentation revisions, direction (anchor/caret) and half-open range
in UTF8 bytes and UTF16 code units. The byte cap (caller and 8MiB) is checked
before copying. Stale, collapsed, active preedit and pending edit refuse.
No selection, edit serial, history or clipboard mutation.

`PlanCutAfterCopy(revision,serial,owner,segmentationRevision,anchorByte,caretByte,anchorUtf16,caretUtf16,acknowledgedText,maxCopyBytes,maxResultBytes)`
is a separate trusted app assertion that its copy operation succeeded. It
does not perform or authenticate clipboard access. The actual current owner,
revisions, directional offsets and exact selected UTF8 bytes are rechecked;
a detached snapshot is not authority. Copy/result caps are checked before
the bounded temporary acknowledged UTF8 conversion (at most 4×8MiB).
Only an admitted exact match invokes the existing empty-replacement
PlanSplice transaction. No speculative deletion or selection mutation;
existing CompleteEdit/AbortPlan and directional undo remain authoritative.
Refusals leave state and serial unchanged; admitted plan cannot replay
with the same serial even after abort. Existing paste is PlanEdit Replace,
not a separate clipboard or keyboard dispatcher.

Actual Wang1.0.11 Mac ARM64 CWANG=0 strict366/9 and369/10, new3+prior48
each Source/WBC/native (153 executions), no failed/skipped/unsupported.
Synthetic reverse Han+ZWJ emoji+combining selection, exact copy bytes/UTF16,
wrong owner/revision/segmentation/direction/payload/caps, detached mutation,
stale/IME/pending/abort and exact cut acknowledgement + undo restoration;
existing Replace paste path separately retained. No actual clipboard,
physical key or user input, provider authentication or system integration.

## Measured visual vertical navigation and row edge

`TextDocument.MoveVisualRows(revision,layoutRevision,fromRow,delta,extend,usePreferredX,preferredXQ8)`
moves from the actual caret in an exact previously prepared caller-measured
LTR visual row. The explicit source row must contain the current EGC ordinal;
at a shared wrap stop the caller chooses earlier/later row, not an invented
implicit affinity. Reuses the same measured nearest stop, tie to earliest
ordinal, zero advance and out-of-row X clamp as existing visual hit testing.
The row delta clamps with overflow-safe arithmetic. Zero delta refuses, and
a nonzero delta clamped to the same row returns actual current position
without altering selection (even if extend=false).

- On the first move usePreferredX=false and preferredXQ8=0; the initial
  preferred X is the actual source measured caret X. Carry returned Row and
  PreferredXQ8 explicitly with usePreferredX=true on subsequent moves.
  The caller owns continuity, restarting after unrelated selection, edit or
  reflow; no hidden preferred X state. The preferred X survives shorter
  rows and restores the nearest stop on wider rows. Both X values are Q8.
- On successful row movement use the existing exact EGC selection apply:
  extend=true preserves anchor, false collapses. Returned Row, Ordinal,
  ByteOffset, Utf16Offset, XQ8, YQ8, HeightQ8 and PreferredXQ8 are detached
  display information; not a receipt of native input.
- `MoveVisualRowEdge(revision,layoutRevision,fromRow,end,extend)` moves to
  exact measured row start/end, even where duplicate X stops exist. Returns
  actual measured X as new preferred X. This is not a logical hard-line
  edge or keyboard Home/End mapping.
- Stale document/layout, wrong row, invalid preferred X, active composition
  or pending edit refuse without selection changes. Existing hard-line
  column model, visual hit and selection rectangles remain separate.

Actual Wang1.0.11 Mac ARM64 CWANG=0 strict371/9 and376/10, new3+prior51
each Source/WBC/native (162 executions) green. Tiny mixed Han/ZWJ/combining
wide-short-wide rows, reverse selection, shared wrap row, tie/duplicate X,
huge positive/negative delta clamp, same-row outward no mutation, stale/
reflow/IME/pending/edit and original hard-line regressions. No actual large
allocation, keyboard dispatch, shaping/bidi, native provider/renderer or
physical input claim.

## Bounded atomic multi-range edit

`TextDocument.PlanBatchEdits(revision,segmentationRevision,owner,serial,edits,maxEdits,maxBytes)`
accepts 1..64 caller-owned `BatchTextEdit` rows in exact original-document
EGC byte coordinates. Build rows with `Input.CreateBatchEdits()` and
`Input.CreateBatchEdit(startByte,endByte,expectedText,replacement)`.
Each row uses old-document coordinates, required exact old UTF8 payload
(empty for insert) and valid UTF8 replacement (empty for delete).
The rows must have strictly increasing starts and no overlap. Touching
is deterministic; identical starts including duplicate insertion locations,
empty no-op insertion and interior EGC endpoints refuse. This API does
not search, refactor source files, evaluate scripts or infer any ranges.

- Exact current owner, document/segmentation revisions, fresh serial,
  no preedit or pending edit. Complete structural range/order validation
  before converting payloads; compare required expected UTF8 bytes against
  the actual owned map. Scalar lower bounds cap temporary UTF8 copies
  (at most 4×8MiB); exact replacement sum, original enclosing span,
  stitched span and final result are bounded by caller, document and
  8MiB. All validation before one stitched replacement allocation.
  ReadOnlyList is synchronous caller-owned input, never retained.
- Assemble only the smallest enclosing splice (first start through last
  end), preserving exact untouched middle bytes. Call existing PlanSplice
  once; no extra pending state or journal. No speculative selection or
  document/history mutation. A late invalid row does not publish any edit
  or consume serial. Accepted plan uses one serial and the existing
  exact app CompleteEdit/AbortPlan. Final caret after last replacement
  uses existing first actual EGC boundary at/after insertion end; undo
  restores exact pre-existing directional selection. One actual changed
  committed document records one history entry within existing budget.
- Rejected acknowledgements preserve pending state until exact completion
  or abort; aborted serial cannot replay. Caller row mutation after plan
  cannot alter retained plan bytes. Same text still follows existing
  unchanged-history policy.

Actual official Wang1.0.11 Mac ARM64 CWANG=0 strict374/9 and377/10,
new3 + prior54 affected each Source/WBC/native (171 executions) green.
Tiny disjoint Han/emoji/combining exact replacement and preserved middle,
reverse selection, detached rows, exact one ack/undo/redo, touching and
combining seam, stale/late wrong expected/range/order/duplicate/cap/
IME/pending/abort controls. No large actual allocation, file editing,
system input, provider or core changes.

## Bounded literal search and exact EGC pages

`TextDocument.FindLiteral(revision,segmentationRevision,owner,needle,fromByte,maxScanBytes,maxHits)`
is read-only, exact case-sensitive UTF8 search on the current owned committed
document. Nonempty needle at most4096 UTF8 bytes; scalar lower bound before
bounded temporary conversion (at most16KiB). Exact current owner, document
and segmentation revisions, no pending edit or active preedit, and cursor
must be an actual EGC byte boundary. No regex, normalization, case-folding,
word/dictionary inference or text echo.

- Candidate starts belong to half-open [fromByte,cut), where cut is the
  smaller of document length and fromByte+maxScanBytes (1..1MiB).
  Exact checked lookahead at most needle byte length minus one ensures a
  hit straddling the candidate-start budget is not lost. KMP prefix table
  at most4096 entries and linear byte traversal; candidate endpoints are
  independently checked against the existing EGC map. Only both exact
  endpoints can yield a hit. Accepted hits are nonoverlapping, while a
  rejected interior candidate uses normal prefix fallback so it does
  not suppress a valid overlapping candidate. At most32 returned spans.
- Detached result includes owner/revisions, each half-open UTF8/UTF16
  range, actual ScannedBytes (including lookahead) and NextByte.
  When hit cap reached, resume at accepted end; otherwise resume at first
  EGC at/after cut or last accepted end if beyond cut. NextByte strictly
  advances or is -1 at EOF, including empty pages and empty document.
  Same needle/revisions and returned cursor give continuous nonoverlapping
  traversal, not a promise about edited or differently queried text.
- No selection, serial, document or history mutation. A detached search
  hit is not edit authority. Apps may pass exact ranges with expected old
  text to existing PlanBatchEdits, which must independently revalidate.

Actual official Wang1.0.11 Mac ARM64 CWANG=0 strict376/9 and379/10, new3
+ prior57 each Source/WBC/native (180 executions) green. Tiny mixed Han,
ZWJ emoji, combining selection, byte budget crossing/empty advance/EOF,
nonoverlap and U+0600 Prepend rejected-interior overlap fallback, exact
UTF16 offsets, stale/owner/cap/IME/pending, detached result and existing
verified batch edit. No giant actual allocation, file or system access.

## Exact document inspection and bounded text pages

`TextDocument.LocateDocumentBoundary(revision,segmentationRevision,owner,kind,value,includeHardLine)`
queries the exact current owned committed map without moving the caret.
Kind is Byte, Utf16 or Ordinal; an exact EGC boundary is required (no snap
inside a Unicode scalar, surrogate pair, combining cluster, ZWJ or CRLF).
Detached result returns owner/revisions, ordinal, UTF8 byte and UTF16
offset plus total clusters/bytes/UTF16. No text echo.

- Optional hard-line information requires the existing exact index from
  `PrepareHardLines`; no hidden build. Returns zero-based line and EGC
  column, line count and byte/UTF16 line range excluding CR/LF/CRLF
  terminator. The old hard-line model is reused, not soft wrapping or
  glyph positions; omitted line information uses line/column -1.
- `ReadDocumentPage(revision,segmentationRevision,owner,fromByte,endByte,maxBytes,maxClusters)`
  explicitly requests a half-open old-document EGC byte range. Both
  endpoints must be exact. Caps1..64KiB and1..256 EGC, maximal whole
  prefix under both caps via existing map offsets; copy only that
  requested admitted slice. Returns detached text, start/end ordinal,
  UTF8 byte and UTF16 offsets and NextByte (or -1 at requested end).
  Empty range succeeds empty EOF. If the first requested EGC cannot
  fit, fixed page_cluster_limit with exact RequiredBytes, empty text,
  same cursor/no advance and no partial copy.
- Exact current owner/revisions and committed state required, stale,
  foreign, active preedit or pending edits refuse. No document, selection,
  serial, history or line-cache mutation. Detached coordinates are not
  edit authority, and pages never infer additional text requests.

Actual stock Wang1.0.11 Mac ARM64 CWANG=0 strict380/9 and383/10,
new3+prior60 each Source/WBC/native (189 executions) first-run green.
Tiny mixed Han/emoji/combining/CRLF byte/UTF16/ordinal and line ranges,
interior refusal, explicit whole-cluster page byte/cluster caps,
oversized required bytes, empty/EOF, detached text and stale after
acknowledged edit/IME/pending/foreign controls. No actual giant allocation,
system access or file editing.

## Explicit composition clause style projection

`TextDocument.ProjectCompositionClauses(revision,segmentationRevision,owner,compositionSerial,rows,maxClauses,maxPreeditBytes,maxPreviewBytes)`
projects explicit trusted app annotations over the existing owned active
composition. Build rows with `Input.CreateCompositionClauses()` and
`Input.CreateCompositionClause(startByte,endByte,style)`. Closed style
labels Raw, Converted and Target are caller declarations; no inference
of linguistic conversion, provider authentication or native metadata.

- Exact current owner, document/segmentation revisions and active
  composition serial, no pending edit. A nonempty current preedit requires
  1..64 contiguous positive-length clauses covering its entire local UTF8
  byte range, exact scalar boundaries. Empty active preedit requires zero
  clauses; not equivalent to cancelled composition. Gaps, overlap,
  unknown styles, split UTF8 scalars, stale or invalid caps refuse.
  Complete partition admission before detached result allocation.
- Cap caller preedit at 64KiB, scalar lower bound before UTF8 temporary
  (max256KiB), exact UTF8 extent and existing projected preview bound
  min caller/document/8MiB. Single UTF16 scalar pass over preedit, not a
  second segmentation authority. Combining scalar splits are explicit
  metadata, not invented EGC or glyph boundaries.
- Each detached style record returns original preedit-local and projected
  half-open byte/UTF16 ranges. Map them to existing CompositionPreview;
  its composing selection remains independent of clause styles. No text
  echo, retained descriptors or mutation of selection, serial, document,
  preedit or history. Existing UpdatePreedit/CancelPreedit/commit/ack/
  abort/undo and WGIE wire unchanged. No actual candidate-window geometry.

Actual official Wang1.0.11 Mac ARM64 CWANG=0 strict385/9 and388/10,
new3+prior63 each Source/WBC/native (198 executions) first-run green.
Tiny reversed Han/emoji/combining projected clause and independent
selection offsets, detached caller/result mutation, invalid partition/
style/caps/stale/empty/cancel and existing routed commit/abort/directional
undo. No native provider, shaping, system/physical input or core changes.
