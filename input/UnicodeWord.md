# Unicode17 default word boundaries

Pure Wang default word-boundary segmentation, based on Unicode 17.0.0
[UAX #29 revision47](https://www.unicode.org/reports/tr29/tr29-47.html).
Not dictionary segmentation, locale tailoring, visual movement or physical
keyboard/IME support. Unicode default segmentation is not a Chinese, Japanese,
Thai or other lexical dictionary.

`Input.CreateWordSegmenter()` creates one owner-local immutable property
table; reuse it across text snapshots. `SegmentText(text,maxInputBytes,maxBoundaries)`
and `SegmentBytes(raw,maxInputBytes,maxBoundaries)` return detached boundary
results, exact UTF8 byte and UTF16 offsets from zero through text end (empty
text is one boundary). The input is validated UTF8 once, no normalization or
runtime foreign API. Input cap 1MiB, explicit output boundary cap, invalid UTF8
or exceeded bounds fail without partial accepted result. `SegmentCount()`
counts default segments including separators, not dictionary words.

The packed immutable table combines exact Word_Break and Extended_Pictographic
data from pinned Unicode sources, 1258 rows / 8806 bytes; no per-scalar class
allocation. Raw-neighbor exceptions precede ignored context, a two-significant
class history and RI parity track previous context, and punctuation lookahead
scans only disjoint following ignored runs (bounded linear input traversal,
fixed property binary lookup). Exact output arrays hold only accepted boundaries.
No runtime Python, ICU, system C, or Unicode download.

`tools/GenerateWordUnicode17.py` is a maintainer-only deterministic generator
from exact source hashes in `WORD-UNICODE-PROVENANCE.json`, with all 1944 official
WordBreakTest vectors in compact test batches and a separate maintainer
codepoint oracle. Unicode data license is already included in
`UNICODE-LICENSE.txt`; no reproduction of the annex text. The existing
Unicode17 grapheme table and selection contract are unchanged.

## EGC-safe logical editing

Use a reusable word segmenter to prepare the exact owned document cache:

- `doc.PrepareWordBoundaries(segmenter,revision,maxRawBoundaries)` computes
  default raw word boundaries and linearly intersects them with the exact
  current EGC map. Only accepted editing ordinals and map identity are
  cached; no raw text/segmenter retention, no resegmentation per key, and
  never an interior grapheme caret. The raw boundary budget applies before
  intersection (1..1,048,577; input cap remains 1MiB). A smaller later budget
  may refuse without replacing existing cache. Successful text replacement
  invalidates cache; prepare again for new revision.
- `doc.WordPosition(revision,preferPrevious)` returns a detached default
  segment location (zero-based segment, count, raw boundary count, exact
  byte/UTF16 start/end). At a shared boundary explicitly choose preceding
  segment or following (clamp at absolute document beginning/end).
  Empty document is valid, count0 and span0.
- `doc.MoveWordBoundaries(revision,delta,extend)` moves from actual caret
  to previous/next **accepted boundary**, including separators, clamped
  at document endpoints. Inside a segment one step moves to the adjacent
  boundary; at a boundary one step moves to adjacent boundary. Extending
  keeps anchor; otherwise destination becomes both anchor and caret.
- `doc.PlanWordDelete(revision,serial,direction,maxResultBytes)` makes an
  exact acknowledged delete plan using the already prepared current index.
  Direction must be -1 (backward) or +1 (forward). With an empty selection,
  the range extends to the same adjacent accepted default boundary as
  movement; separators count. With a nonempty selection, delete exactly
  the selected EGC interval regardless of direction, without extending it.
  No speculative caret/anchor mutation: `CompleteEdit` verifies the existing
  exact byte splice and records history only on commit; `AbortPlan` leaves
  the selection intact and consumes the serial of an admitted plan.
  Stale/unprepared, pending, preedit, invalid direction, no-change edge
  and output-cap failures leave the document and history unchanged.
  Reprepare the index after an acknowledged new revision. This is an
  app-owned document command, not a platform key mapping or dictionary
  word deletion policy.
- `doc.SelectWordSegment(revision,exactByteOffset,preferPrevious)` selects
  the segment at an exact EGC hit offset (same explicit affinity). No
  snapping interior bytes, no implicit skip-whitespace or platform key
  policy. Successful movement/selection clears preferred hard-line column.
  All reject stale revision, pending edit or active preedit before caret
  mutation; no automatic commit/injection.

Default word boundaries are not dictionary tokens. Some raw boundaries fall
inside a grapheme (for example the pinned Prepend + Han fixture); the editor
intersection deliberately removes that boundary rather than splitting the
EGC. This policy is distinct from the conformant raw segmenter. App-owned
routing can bind these commands, but no actual physical key/IME, locale
dictionary or bidi visual movement is claimed.
