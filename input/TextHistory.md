# Bounded text edit history

`TextDocument.ConfigureHistory(revision, maxEntries, maxBytes)` explicitly
starts an empty history for this owned document and exact current revision.
Choose `1..64` entries and `1..8,388,608` UTF-8 retained bytes; `0,0`
disables history and clears the journal. Existing documents are disabled by
default, and invalid/stale/pending/preedit configuration preserves state.
This is designed for bounded editable text fields, not a huge editor rope.

`HistoryStatus(revision)` returns detached status: whether enabled, whether
editing is available now, undo/redo counts, exact retained text-byte charge,
configured bounds and most recent outcome. `Available` means the exact
owned document is neither pending nor composing; check each count for its
respective operation. Stale revision returns `Ok=false` and zero counts.

- `PlanUndo(revision, serial)` / `PlanRedo(revision, serial)` return the
  existing `EditPlan` shape, with a whole-document replacement, exact
  expected bytes and a single fresh caller serial. They do not move the
  selection, advance journal position or mutate app-owned text themselves.
- The app applies only the exact admitted plan, then calls existing
  `CompleteEdit(segmenter, newerRevision, newerSegmentationRevision,
  actualText, serial)`. Exact byte content and both saved directional EGC
  offsets are verified before selection and journal move together. Wrong
  content/serial/revision leaves the plan pending; `AbortPlan(serial)` before
  app mutation retires the plan without advancing history. Later retries need
  a new action serial after abort. A combining sequence may have merged an
  EGC across a previous splice: undo is deliberately not a raw inverse splice.
- A verified normal changed-content `CompleteEdit` (including routed actual
  IME commit) records one before/after snapshot; preedit preview, cancellation,
  selection movement, plan and abort never create entries. Identical committed
  text records no entry and preserves an existing redo branch. A newly
  committed changed text drops redo only on successful completion. A successful
  external `BindDocument` clears both histories. Existing exact text revision,
  segmentation, input retarget, pending and IME authority continue to apply.
- A fixed-size ring evicts oldest committed entries first as count or byte cap
  requires. Charge is the sum of before and after UTF-8 text lengths, even if
  two entries contain the same text. No full-list copy or unbounded journal.
  Fixed metadata is count-bounded separately; map, pending replacement, app
  storage and underlying allocator overhead are outside this retained-text
  charge. A new edit whose pair alone exceeds the budget still commits the
  real text but clears the history (`entry_exceeds_budget`) so no unusable
  earlier chain can be replayed. Status distinguishes `recorded`,
  `recorded_evicted`, `undone`, `redone`, `unchanged`, `external_bind`,
  `configured` and `disabled`.

No automatic typing coalescing, persisted history, clipboard, visual/bidi
layout, system shortcut or physical keyboard/IME acceptance is claimed.
The app decides when to invoke semantic undo/redo and controls actual text
mutation. Larger documents can use a separately designed bounded splice or
rope journal only if boundary and ownership proofs remain exact.
