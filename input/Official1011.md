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
