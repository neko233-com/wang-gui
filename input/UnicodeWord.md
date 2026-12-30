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

Next editing integration is separate: intersect certified raw word boundaries
with the exact owned EGC map so caret movement/selection never splits a
grapheme, bind cache to exact document and segmentation revisions, refuse
stale/pending/preedit, and explicitly specify separator selection behavior.
No physical key binding or visual bidi movement is implied by this segmenter.
