# Official Wang 1.0.11 input source qualification

Target: macOS ARM64, scoped official v1.0.11 release; CWANG=0.
Product source commit `4491d07a67493b749f6df4d2ac8d5968e13a9c49`,
tree `aba8acaa1ce650a5173fcc442d4eef744216a291`;
official [release](https://github.com/neko233-com/wang-mig/releases/tag/v1.0.11).

- Official target archive SHA256:
  `52794ae8dfbdb3f8c918f30527ae519508f6cc568188345e8b7e51e99fb1a455`.
- Target checksum file SHA256:
  `7517d27e6877ff6f83470bca938e73c0626d3047f8d1c56d5ef6ae46758dfe4f`.
- Target qualification receipt SHA256:
  `7515e74d6a7ef41d7eb8e1fe5eaf632147aa6381407702826cabdab5a163d860`.
- Extracted compiler SHA256:
  `da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`.

Exact input package sources in this checkpoint, including the independently
reviewed synthetic interaction test, ran with `wang test tests --strict
--result-json -j1` from the isolated input directory. 61/61 actual source-VM
tests in eight files, zero failed, skipped, unsupported or diagnostics.
All 766 official Unicode 17.0 extended grapheme cases ran in 32 test batches.

| Test file | Passed |
|---|---:|
| Grapheme | 2 |
| GraphemeConformance | 32 |
| Input | 6 |
| Interaction | 1 |
| Keyboard | 6 |
| KeyboardSelection | 1 |
| ScrollMotion | 6 |
| TextSelection | 7 |

Source-VM raw JSON SHA256:
`049df916371967c86ac54975e02805c9d00a37beaabd8696daac54f9b7e6149f`;
stderr empty. The initial run refused exact generic-close/assignment token
adjacency. The second ran all grapheme and pure selection tests but exposed
a stray scroll receiver in the text-selection facade. This checkpoint
corrects the declarations and restores the original positive surface
validation, retains model-owned selection and scroll surface identity, and
adds a wrong-surface rejection case. A subsequent strict ownership check identified borrowed event/map retention.
This checkpoint detaches delivered event records and makes the application
document own immutable boundary maps; the selection retains only scalar
identity/revisions/offsets and bounded edit state. Exact strict
`wang check src/Input.wang --ownership --json` exited zero, no diagnostics,
SHA256 `fdf482bfe141f9c53093f669d4bf5354d43517e330c0c3908cacd0a130d620e2`.
Exact recursive root source-provenance test ran 9/9 in source VM, SHA256
`cff042942a87acd0861f205b04bf87927f67bf52c4c353cd0da9717749381238`.
A bounded 129 one-byte document replacement control confirms rejection
preserves pending old state, successful replacement and stale replay refusal.
This is semantic lifecycle evidence, not measured allocation/heap retirement
or a general fix to Rc. No test expectations were weakened.

The same exact eight test files executed in WBC with
`wang test tests --strict --result-json -j1 --wbc --wbc-timeout-ms 10000`:
61/61, zero failed, skipped, unsupported or diagnostics; raw WBC JSON SHA256
`11d814cc45a6ae03b1ba08e62a55b8f819c50ca6fe56eb2bd53481a91542b02d`,
stderr empty. All 766 official grapheme vectors passed both engines.

The same exact eight files ran actual native CWANG=0 with an empty tool
PATH: `wang test tests --native --strict -v -j1 --native-timeout-ms 30000`
returned 61 passed, 0 failed, 0 unsupported, 8 files. Raw native output
SHA256 `34a0735e40357701e42fac5fd560519cc47992852f3e4e2e30e4cfd3353f4bc2`,
stderr empty. All 766 grapheme vectors passed all three engines.

These are actual source-VM, WBC and native pure input-reducer results.
The interaction fixture uses synthetic, admitted ordered WGIE observations
and an explicit application capture state. No physical pointer, multitouch,
IME/device provider, native window, clipboard or animation performance claim.
Other target packages and backend qualification remain independent.

## Separate hard-line navigation source checkpoint

Exact independent pure input phase on public base cb86c5af using the same official
compiler SHA above and CWANG=0. Strict ownership root252 functions/7 modules and
new test255/8, zero diagnostics. Actual new HardLineNavigation 3, unchanged
TextSelection 7, KeyboardSelection 1: 11/11 each Source VM, WBC and native
(empty PATH), zero failed/unsupported/skipped. No physical keyboard or IME,
visual wrapping, bidi movement or provider claim.

Private actual receipt SHA256: d1e55940b91a5d59864f49833f3d964b6287122efaf9f16fcc8ae4fae1b207b6. Exact raw reports (SHA256):

- StrictRoot.json: 59a16b75e6a7ef92e579d39f92668fd8b4c32a5eac9a5477093ef7d9b6797ee0
- StrictTest.json: 62feaf48f122c6cc6a0063dd857198a7e0b9cd1aa1c505ca972897f7a43f2c8d
- HardLineNavigation-Source.json: cef3544f9cb211165f53474c9e72296ca4698b76a8ef87d827662f8c94f01e83
- HardLineNavigation-Wbc.json: 7c044d64a2a6a77d82106c06958bcb56726dd8c18fc7e5c5f3d27061b02be3a8
- HardLineNavigation-Native.out: 0a6f7712c177304b69842df6738bae18455ed12ba958222fdc73999bc3d92af4
- TextSelection-Source.json: 96867029c33cde98ce9f5234adfd4475c65cb8096b225540dc95977aea9e9dc9
- TextSelection-Wbc.json: bbd1d02dd5336ce96149b9941a677e25f4ded634d95f400acecee7ca6b75a806
- TextSelection-Native.out: 933a4a873de4c80d15340240cbeeb4d7fd67b0bec01c484fb95cdb7e380d1a71
- KeyboardSelection-Source.json: f78e39172540c4dd08db8d233ac2c8e9f68e6dab20d4a5a7092f0548aa6c9c94
- KeyboardSelection-Wbc.json: 96041dbf1f73f9f930a4a7134f85b90f166d5bde3be55059eb833aabb399d3af
- KeyboardSelection-Native.out: cef4a115fdcdc582ee434ddd8b9436660d2e7c9d8337bf41a8c04f6546d38acb

## Separate Unicode17 default word-boundary source checkpoint

Exact pure default UAX29 revision47 word segmentation on hard-line source
base bc08aa98 using same official compiler SHA above and CWANG=0. Strict root
276/9, focused278/10, conformance141/4 functions/modules, zero diagnostics.
Actual focused2 + full81 compact batches containing all1944 official vectors
=83/83 each Source VM, WBC and native (empty PATH), zero failed/unsupported/skipped.
Independent maintainer codepoint oracle 1944/1944; compact property table1258
rows /8806 bytes, exact pinned licensed data. No actual TextDocument word editing,
locale/dictionary, visual bidi or physical input claim.

Private actual receipt SHA256: c5e96deae5a01b39872c49246ccb817c862e647b578bf37c6cd936bf878f0de7. Exact raw SHA256:

- StrictRoot.out: 7d2a71d45e5e66c19bd37acb13a8cc865765fd56080efb2ef53de323cd795793
- StrictFocused.out: bc01ad216088ec906a786902445ca68b15335e75924a1cd5de2e745f62f4044d
- StrictConformance.out: f9c00c3b67798f87c0cb0a5470954ba4e09bfa1c0c234d018dda3796736706dc
- WordBoundary-Source.out: dacce2c66281ab18df9f89d158465e064737b652fc6efd54d05e17e88b89626c
- WordBoundary-Wbc.out: 3017f920e7e72d2a7f2aae00528014a2e2531ffb71fe7def77c66a8670600fe3
- WordBoundary-Native.out: d808e62b7657cf2e93eb41e45392b9b784556a8847428f1745a57d07a17bf061
- WordConformance-Source.out: 124de6ff9638a9572655853847826f0df38f3276b43a60eb4190388e81207067
- WordConformance-Wbc.out: 7bcb4b89b4ca5ca1717500783dbaf125b470d4bc3c65bce40cf6da37f8e26351
- WordConformance-Native.out: 5384930178ce49d4de8964e8a8cf9b3c63e3a8fbf50779efe879e8cb07f4257e

## Separate EGC-aligned word editing source checkpoint

Pure TextDocument logical word navigation on exact prior source f8504560,
raw WordBoundary segmenter/data unchanged. Official Wang1.0.11 CWANG=0 strict
root288 functions/9 modules and new291/10 zero diagnostics. Actual new3 plus
unchanged TextSelection7, KeyboardSelection1, HardLineNavigation3 and
WordBoundary focused2 =16/16 each Source VM, WBC, native (empty PATH); no
failed/unsupported/skipped. Actual U+0600 + U+4E00 raw UTF8 boundaries [0,2,5],
EGC [0,5]; editor intersection refuses interior byte2. No locale dictionary,
visual bidi/wrap or physical keyboard claim. Raw default conformance remains
the prior exact1944 vectors, unchanged and not repeated here.

Private actual receipt SHA256: 843c89bb3ff08337751ec976c384a62e2028044a8fbd95ee5f0b370d3726f4fd. Exact raw reports (SHA256):

- StrictRoot.out: 49b86fecd36407b0da18f6a0fe9ca680df6e5f73be6d7d3e3d69743421ea3686
- StrictNew.out: 2c996e32711d6005f4993c05885cc78f7683990bf7cd777cd2597ff47f60a60b
- WordSelection-Source.out: 8d8d52804994c927bb72d5588643d24537a49848dfa07b33a28edbc0a282d622
- WordSelection-Wbc.out: 7929b7688f325de18aad90200d5c449852946b37f920a3d985b3e7e2c58e92c2
- WordSelection-Native.out: 50ed4ada1a0adf05cf421519ea91190c77a77e7d73c0b68dcad16a73a6dfddf4
- TextSelection-Source.out: 4945ba8e0263a8a6989e0b7740386ccd2eb35ac88c0118752385fef5214c92c4
- TextSelection-Wbc.out: c370ae5bab84ef71114266d468b1beeb5b5a3a858978fa726548ded25421936d
- TextSelection-Native.out: 933a4a873de4c80d15340240cbeeb4d7fd67b0bec01c484fb95cdb7e380d1a71
- KeyboardSelection-Source.out: 27ced2cf03521f81ae49885a919528cc16f278be9fe734505a12b7c96b3a60ae
- KeyboardSelection-Wbc.out: d8e3ce4cdd0339b62824273c0de591f4693b4d606d06378731d52c129010e656
- KeyboardSelection-Native.out: cef4a115fdcdc582ee434ddd8b9436660d2e7c9d8337bf41a8c04f6546d38acb
- HardLineNavigation-Source.out: 3958cd127ceaad5f2d3e152d63c2a79a1ab35d826d8fbd0941d4ae328852ad6a
- HardLineNavigation-Wbc.out: 8bf8c6d3a9221206b95bf6ef470a8b877a4b6589e28a4685a98af5a2444d488b
- HardLineNavigation-Native.out: 0a6f7712c177304b69842df6738bae18455ed12ba958222fdc73999bc3d92af4
- WordBoundary-Source.out: 84757453df1e4ec494b4f1ebfb74d3fb3c641f8348e3d343cd6c14efd5946d95
- WordBoundary-Wbc.out: 7b6d008f68d86184b8e85cb28fdad2faa1aaabadb047dddc7093af73d4a929b7
- WordBoundary-Native.out: d808e62b7657cf2e93eb41e45392b9b784556a8847428f1745a57d07a17bf061

## Bounded text edit history (source phase after input 0.2)

Exact official Wang 1.0.11 Mac ARM64 compiler SHA256
`da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`,
CWANG=0, empty PATH and Git transport disabled. Strict root 299 functions/9
modules and new test 305/10, zero diagnostics. Six new history cases and
unchanged TextSelection7, KeyboardSelection1, HardLineNavigation3 and
WordSelection3: 20/20 each Source/WBC/native, no failed, skipped or
unsupported. Actual 65 one-byte edits exercise the full 64-entry ring and
128-byte retained charge. Initial four of six Source cases passed; two
Unicode acknowledgements exposed scalar-length vs raw UTF-8 byte count in
the new history plan. The narrowly corrected raw byte count passes explicit
non-ASCII ExpectedBytes controls and exact directional EGC undo/redo. The
logical retained text/count caps are not a native allocator memory/RSS proof.
No physical keyboard/IME/OS window or shortcut claim.

## Logical focus order (source phase after input 0.2)

Exact official Wang 1.0.11 Mac ARM64, SHA256
`da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`,
CWANG=0, empty PATH and disabled Git transport. Strict root 308 functions/9
modules, new test 316/10, zero diagnostics. Five new FocusOrder cases and
unchanged Keyboard6, Input6, KeyboardSelection1, Interaction1: 19/19 each
Source/WBC/native, zero failed/skipped/unsupported. Actual max1024 copied
rows, scope/surface/revision identity, hidden/disabled/non-tab row rules,
no-wrap/single/empty, fresh Tab/Shift/Caps and real reducer host/clock repeats,
IME suppression, stale/forged/replay and exact app confirmation. No physical
keyboard/IME/OS accessibility-tree or window claim.
