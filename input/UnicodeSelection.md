# Unicode 17 grapheme and selection foundation

Development source targeting Wang 1.0.11 only. Independent static review is
complete; the actual current Wang compiler and full conformance execution have
not yet qualified this stage. No native input/IME provider claim.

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

Selection holds an explicit owner, document revision, segmentation revision,
anchor and caret. Fractional visual layout, bidirectional text, word/line
breaks, shaping, clipboard and OS input remain separate. External certified
boundary maps are accepted only as caller-supplied cluster boundaries;
scalar-boundary checks alone do not establish UAX #29 conformance. Map kinds
cannot be silently substituted within an existing selection.

The application plans one bounded edit, performs its own storage update,
then completes with the exact resulting newer map. Wrong revision,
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

Actual qualification: run the input package tests with the exact official
1.0.11 and CWANG=0 on approved free runners; report compiler/runtime failures
rather than using an older fallback.
