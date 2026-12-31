# Wang GUI acceptance plan

Track independent implementation, native evidence and platform boundaries. A screenshot is not physical input proof, a cross-link is not execution, and a scoped fixture is not a full application acceptance.

## Current implementation and local acceptance

- [x] Compact controls, original vector icons, transparent text coverage, sampled blurred/lens/rim GPU materials and explicit reduced-transparency fallback. Real M4 Metal/CGL identical bounded snapshot count; no system Apple material claim.
- [x] Reusable timeline axis, splitter capture/release reducer, virtual rows and tree projection (depth 512); dock generational handles, transactional restore and iterative layout.
- [x] Native PNG opaque/partial-alpha/transparent rigid and projective color parity on M4 Metal/CGL; CGL straight alpha, Metal premultiplied BGRA.
- [x] Full GUI standalone strict ownership: 592 initial diagnostics have been removed in scoped owner-receiver stages, no suppressions. `wang check src/Gui.wang` 16 modules, 1065 functions, 57 structs, zero ownership diagnostics. Existing function APIs retained.
- [x] One integrated 85/85 source VM and 85/85 native semantic test suite, 22 files, zero skips/unsupported. Prior stale projective tests reproduced against previous exact source; fixture now provides matching nonnull allocated owner identity solely on transparent no-driver path, and rejects null/foreign owners.
- [x] Actual M4 Metal+CGL 640px probes: compact icons20, splitter native-unfocused fail-closed, glass one snapshot/647 lens pixels, glyph mask cached once/562-563-562 changed pixels, PNG rigid+mesh exact RGB/alpha. Native Metal 1920×953 widget capture 494 glyph pixels using packaged public font; CGL shader compile/error/link/uniform `#3366cc` and release/System font lifecycle passed. Dock CGL 1360×840 readback passed prior stage.
- [x] Isolated Linux x86_64 static native `tests/GuiHeadlessContract.wang` actual Kiri execution on existing local image, no network, bounded memory/CPU; identity/clip/hit/search/dock/projective owner checks. No Linux GL display evidence from this run. Windows x64 cross-link and subsequent actual no-window tests independently recorded below.
- [x] Actual Windows x64 native no-window gate on exact runtime source `732e2d385e73516fd624e354d42961cf7bb292ca` (unchanged in GUI runtime through `3d10db2`): `GuiHeadlessContract` PE SHA `2757b12c176fd08c6ec94bef36c27ca1e1a17fc455a6da9960723b829284a6fd` exit 0, `gui-headless-contract-ok`; independent DX12 offscreen executable from existing `Dx12Host.test.wang` and `Dx12Scene.test.wang` (their five test bodies called once by a scratch `main`, no source modifications) PE SHA `a36d95245deeb67107e46d1b3a07057a2610ef306cb6ba7887f863055b6352db` exit 0, `dx12-offscreen-contract-ok 5 tests`. Cross-build compiler SHA `a077aa5df9724651987e8bc60b615a3c2861c5a292fe5cd9a86f8575d989887d`. Actual Windows GPU offscreen readback/depth/clip/composition and borrowed GDI font release; hidden bounded child processes and temporary distribution removed. No foreground window, WGL, physical input, Windows Dev supervisor or full app acceptance claim.
- [x] Separate Dev-only `dev/` subpackage, bounded local loopback semantic inspect/action/capture/close; strict source and actual two-process native headless external client gate passed, with auth/instance, stale frame, duplicate ordinal, bounds/topmost, timeout and clean close. Normal GUI root has no Dev import.

- [x] Additive Dev-only semantic metadata (role, label, states, explicit activation capability, exact per-ID ordinal) and bounded 128-control query pages with exact frame/fingerprint on continuation; actual two independent packaged Mac native process external test passes role/ID query, immutable metadata, stale page, auth and disabled action. Pure metadata validation strict VM/native 1/1 each. Normal GUI/Release imports unchanged; application-level semantic adoption and supervisor query command separate.

- [x] Optional Dev-only semantic parent links per exact ID/ordinal, linear iterative cycle validation and paged roots/direct-child `children` query. Strict VM/native 2/2 including 512-node chain, invalid links/duplicate parent/cycle; actual two native package external process test passes duplicate-parent ambiguity, exact children, parent role filter and stale pages. Paint order/action admission unchanged; no OS accessibility-tree claim.

- [x] Explicit Dev-only typed `set-text` (non-sensitive single-line textfield, max 256 bytes/per-field cap, empty clear) and `toggle` (checkbox state) capability, exact current stamp/ID/ordinal/topmost and distinct app dispatch; no arbitrary input/eval. Strict VM/native 1/1; actual native two-process test mutates owned text with digest proof/clear, toggles actual checkbox state, rejects sensitive/wrong role/stale/invalid payload and isolates second instance. Ordinary GUI/Release and existing activate unchanged.

- [x] Explicit enabled non-sensitive slider `set-value` exact interoperable signed integer range/step/current, no rounding/clamping/injection; distinct app dispatch. Strict VM/native 1/1 range/step/current/role/state; actual native two-process slider mutation -5/max10, invalid type/off-step/range/stale rejection and second-instance isolation.

- [x] Actual packaged Mac semantic Dev supervisor CLI using exact public `gui_dev` source 2c5eb5a: bounded `query`/`children` pages with generation+frame fingerprint, legacy activation compatibility, explicit text/toggle/numeric dispatch, non-sensitive text and exact integer admission, stale generation/frame rejection before mutation, no token in structured replies, clean owned shutdown. `dev/tests/VerifySemanticTool.py` native headless external package test passed; Windows host adapter prior independent receipt unchanged.

- [x] Exact verified capture transport opt-in: live pending frame/fingerprint, stable publication only on identical valid semantic snapshot, app-confirmed actual draw, bounded new BMP basename/size receipt, generic success/stale/redraw/path/device/reuse refusal. `StablePublication` strict VM/native 1/1; actual two independent native offscreen M4 Metal package tests assert real pixels, exact receipt, stale-before-capture, changed-redraw refusal, legacy refusal and isolation without visible windows. Host streamed file verification independently checked below.

- [x] Actual two independently packaged Mac offscreen Metal Dev supervisor `capture --verified` on exact transport 9cc2d45. Requested frame/fingerprint receipt, actual distinct framebuffer pixels, private bounded BGRA BMP file/header/dimensions, streamed SHA-256, identity and owner/single-link checks; tiny synthetic hardlink/symlink/device/traversal rejection and actual dual native receipts through the same verifier; stale/redraw/generic/path/device/reuse refusal, malformed BMP size/header rejection and owned two-instance cleanup. Legacy success explicitly `captureVerified:false`. No visible windows or arbitrary file path; app must confirm actual drawing.

- [x] Explicit Dev-only logical keyboard focus/navigation (`focus`, `focus-next`, `focus-previous`) bound to opted focusable roles and at most one current focused navigation control, disabled/busy/stale/occluded refused. Strict VM/native 1/1; two actual native packaged app-owned event routers verify next/previous, disabled skip, readonly, modal scope/restore, stale and independent instance, actual offscreen Metal focus-ring pixels with verified receipt/hash. No OS key injection or physical focus claim.

- [x] Actual native packaged Mac semantic CLI proof of logical focus/navigation (`focus`, `focus-next`, `focus-previous`) on reviewed transport 3e55646. Local event router modal/disabled/readonly/restoration, stale and no coordinates/value; actual offscreen Metal ring pixel/verified capture SHA, token-free reply and exact owned cleanup. Physical OS input remains separate.

- [x] Exact semantic stable redraw optimization after full validation (field/order/context equality; no hash shortcut). Same frozen compiler paired native Mac 128/1024/4096 controls measured stable median ~0.55→0.27 / 5.15→2.26 / 22.0→9.75 ms; changed 4096 remains ~21–24 ms, no full-frame FPS claim. Strict exact field-change VM/native 2/2 and real native verified capture/focus dual-instance regressions passed.

## Remaining final gates

- [x] External packaged Dev/Release supervisor: copied OpenSpine native Mac arm64 actual gate passed atomic candidate, failed rebuild retaining running old generation, fresh independent token/run on successful restart, stale generation refusal, GPU BMP capture, exact owned process cleanup, separate Release inspector/argument rejection. [Receipt and bounds](dev/README.md#candidate-safety-and-resource-limits).
- [x] Windows x64 native private Dev host adapter: actual NEKO233 protected current-user DACL and inherited token ACL, suspended private Job Object assignment, independent failed candidate job, descendant cleanup count zero, native current cross-linked headless Wang inspector/action and failed launch retaining prior live instance, separate token/run roots and bounded owned cleanup. Mac full wrapper regression repeated. [Exact Windows receipt](dev/README.md#windows-x64-private-host-adapter).
- [ ] Full Windows current-compiler Dev/Release build/rebuild/Release omission and actual application window gate (installed CLI on NEKO233 was old 1.0.0; headless native adapter signoff does not replace this end-to-end gate).
- [ ] Final consumer pin coherence (GUI/style/OpenSpine), actual OpenSpine texture/render/material/Dev integration, packaged Release opens/saves with no inspector listener or debug flag. Keep exact previously verified pins until the new frozen gate is ready.
- [ ] Actual final-source Windows x64 native display/input/texture/material support and fallback proof (not PE cross-link). Linux x64 GLX final-source display if suitable owned X server available; headless acceptance is a separate passed lane, not physical GPU.
- [ ] Physical focus, pointer/grab/release and accessibility/user input where actual environment permits; fail-closed when focus unavailable. No fake physical acceptance.
- [ ] Wider platform support (mobile and unsupported native materials) remains explicitly bounded; avoid claiming platform/API compatibility without execution.

Run bounded local incremental checks during changes; one frozen integrated gate after the feature set closes, no GitHub Actions dependency and no synthetic giant data. Clean only owned temporary probe distributions and terminate only their child processes.

- [x] High-level bounded `gui.offscreen`, `is_offscreen`, `offscreen_supported` and owner-side `capture_next` on existing Metal/DX12 no-window GPU paths. Strict GUI 16 modules/1073 functions/57 structs; compact VM/native 2/2 each, actual normal M4 Metal/CGL compact icons20. Actual high-level M4 Metal and NEKO233 Windows x64 DX12 two independent 320×200 surfaces, exact three distinct backgrounds and glyph readback (432/286 pixels), close first then redraw second, pointer/focus/move refusal and invalid caps. Frozen compiler SHA-256 `00aae01ec353ad9bf0728fdcaa2d81e0350b18163161b94c8034444933801a45`, Win PE `04c8f3010533bcd6c18a10bef6829042eefc96966a177d234fd2e5ac0127a23e`; actual Win BMP SHA-256 A `165f44a94b6f6e7b78528054994478e02b37b1f87703e5fd7bc3f80d0159afed`, B `08374961fedbeb2ef573f9254df5df43dd9a036831b4a504cdd362f0bbf2d0e1`, C `15dfd84b91ca6e6ee96835fdb6de90ee83f3021c4cdf6f6316a39bb21610cda2`. Exact scoped test processes closed and temporary files cleaned. No visible Windows app or physical-input claim; app-side Dev ACL admission remains separate.

- [x] Independent native Dev app-side Windows private-session owner DACL self-check and one held token read: local NTFS/no reparse ancestry, protected root/data/cache/tmp, exactly owner allow full-access ACE, no-write/delete share, single-link regular 64-byte lower-hex token. Actual NEKO233 x64 11/11 synthetic cases incl inherited ACL/root/child, short/nonhex/missing, hardlink, actual junction and extra ACE, correct token read then refusal, no real secrets/desktop, exact cleanup. Compiler `0f590264dd981e5ed89134564013dd07202814c3530a22d99e8da4943820d84b`, PE `f5928cf810c10c2da432506d083ad6cc82070739d76776abe76216b471384598`. Mac existing dual native protocol regression all query/hierarchy/typed/numeric/auth/stale/close passed; non-Windows native helper explicitly refuses. Native app-specific Windows offscreen Dev admission still separate.

- [x] Explicit Dev-only supervisor `--offscreen` sends one fixed app launch flag, requires `surface:offscreen` readiness acknowledgement, reports mode and retains it across candidate rebuild; no Release flag/default change. Native M4 two packaged Metal offscreen capture gate with exact typed Dev e0f8902 passed both statuses, exact frame/streamed hash and real distinct pixels, stale/unsafe/malformed/reuse and owned cleanup. Windows actual app path remains independent.

- [x] Actual Linux x86_64 native headless dual Dev protocol/Release admission: cached `blackengine-kiri-linux:local` no graphics/display libraries or device, no downloads/network, 128 MiB/1CPU/48PIDs/read-only+16 MiB tmpfs. Four statically linked native ELF from compiler `03887cea65437659de5353711e527cf0f9e20fe32ae8a10c558485a8681774da`: Dev fixture `130005578b9e62153b5fe0f25e6748be23664c5a2e8462556b4248790ab8b1c6`, separate native Wang client `70cceed91ff77431c57eaff5aa1b1157b2751662993b103465685953cf606de4`, exact public OpenSpine `e4e130d` Release `3ca3a1de61675d8f8dc0d11201f5c1066036d0bcd5d6a4b67a3442fdcc6d8881` and Dev `86f3ac94f8e1e649094d837d51e84e5b2fc60a8814a9a16d7e85d8f8a3423bf2`. Actual split/role pages/parent/duplicate/occlusion/typed/auth/stale/timeout/isolation/close passed; verified capture unsupported explicitly; app Release retained 30 modules and no Dev marker/inspector, app Dev 32 incl inspector, actual help/debug/offscreen refusals as intended. Both fixture processes exited, ephemeral container removed, owned scratch cleaned. No Linux GPU/GLX/visible/physical input or host compiler full package gate.

- [x] Read-only exact-frame native semantic batch `query-batch`, maximum16 validated selectors with exact id/role/parent ordinal, bounded per-page count32, aggregate rows128, conservative serialized row budget48 KiB and wire cap64 KiB; explicit per-selector ambiguity/unknown/empty/continuation/truncation, stale/auth/duplicate/unknown/mutation fields refused, no app context/action. Actual two native M4 app-mode 323-control fixture: 16 short selectors hit128 rows and 16 long hit byte budget120 rows, exact stable stamp, B unchanged, acknowledged close; legacy native protocol typed/query/stale/timeout regression also passed. Compiler `abd2cf4a27d82b7b302a1d3ef65206443a989156a9d6f833920939f9d02309a3`, fixture `462c00ddee217ee6100e5eaa78ffdd3145aa9cd149971070336ba67eed939b7b`. Host CLI exposure separately gated.

- [x] Supervisor CLI `query-batch --selectors JSON` with exact generation/frame/fingerprint, strict duplicate/unknown fields, read-only selector admission, no fallback, 64 KiB app wire cap and independent ordered rectangle/result/receipt/count validation rejecting arbitrary context. Actual two separately packaged M4 native sessions exact typed Dev `8f7e29c`, 323 controls, row128/byte120 bounds, stale generation/frame, invalid selector/tampered context, B unchanged, exact stop/cleanup. Actual legacy packaged single semantic query/children/typed actions/numeric/stale-generation regression passed. App pin adoption and cross-platform latest batch execution separate.

- [x] Dev-only read-only exact stamped `ancestors` breadcrumb: authenticated current frame/fingerprint required even first page; explicit ID/ordinal ambiguity, leaf-excluded immediate parent→root, 32 compact identity/role/state/parent rows and 64KiB cap, no labels/raw values/coordinates/actions/context. CLI strict shape, linkage, current generation and continuation. Actual official1.0.11 CWANG0 strict Dev161/5 and probe254/7 zero, two native own localhost instances depth70 32/32/6, exact malformed/duplicate/stale/auth/cap/CLI shared handler controls and unchanged tree Source/native2 each. No full packaged launcher, native WBC socket or OS accessibility/physical proof.

- [x] Dev-only read-only exact stamped `hit` query: integer app-surface point, reverse published paint order and half-open geometry shared with action occlusion, topmost disabled/label included, in-surface miss explicit null, compact identity/role/states/parent only, one row/64KiB cap. Current frame/generation CLI receipt, no labels/value/action/coords/context. Actual official1.0.11 strict Dev162/5 probe255/7 zero, two native own localhost sessions 12 exact points, stale/auth/duplicate/shape/CLI and unchanged-state controls; prior ancestor native+CLI depth70 regression repeated. No physical pointer/OS accessibility or whole packaged launcher claim.

- [x] Dev-only read-only exact stamped `query-state`: one existing flag, optional exact ID/ordinal/role, stable paint order, 32 compact rows/64KiB, explicit multiple focused/selected/empty, no labels/value/action/coords/context. New state field rejected on all old/batch ops, exact generation/filter/identity/continuation CLI verification. Actual official1.0.11 strict Dev163/5 probe256/7 zero, native two own synthetic instances selected35 pages32/3 and focused2 explicit, stale/auth/duplicate/old-op/CLI controls and prior hit+ancestor native/CLI regressions. No OS focus/accessibility, physical input or full packaged launcher claim.

- [x] Model-less responsive 2D virtual asset grid with O(1) logical count geometry ≤2^30 entries, bounded visible/overscan ≤4096, explicit visible/overscan truncation, padding/gap/partial tail exact hit, reveal and resize anchor, current viewport-clipped caller stable domain IDs. Strict GUI17 modules/1087 functions/60 structs; focused VM/native 5/5 each incl 24-case independent rectangle sweep. Actual M4 Metal and NEKO233 Windows x64 DX12 no-window 320×200 proof: one billion logical entries only32 admitted/25 actual semantic hits; exact cell/gap/background pixels, resize anchor and bounded depth. Compiler `5d4e2654b1fda3f98000ae75c226d3db8092ffc348e247af926615ffed91a780`, Mac binary `c76c7f0295411dfde030fd09b96fd3942d8b0f01db0c60dbb8f0fbda270da6e1`, BMP `46f293300663972bbda648a07ae46f7be8f564c38c60f736e083429bd9cf1d04`; Win PE `b4ed35a5b35dea46cd26337f871ec31b8b3fb2942ff6c705557a99f100389d9d`, BMP `4ad5fd494821cdf5cf3fcaa0fa353d9c037e38a0277fbd4b61212bbe7dba8dfc`. Tiny 256-layout loop measured 84/103µs once, no editor FPS claim. No per-item model allocation or big files; actual native scratch cleaned; Linux GPU and physical input not claimed.

- [x] Sparse stable-domain anchor/focus multi-selection over exact immutable order revision, up to 2^30 logical entries, ≤1024 configurable canonical selected spans, select-all one span, replace/toggle/shift-range/add/subtract, transactional fragment refusal, exact selected count and ≤128 paged indices. Same-prefix resize preserves surviving prefix; bounded complete selected identity remap ≤4096 or explicit compact caller-mapped intervals + removed count, validates shape/coverage/known identity/anchor/focus and refuses stale/duplicate/conflicting/over-fragmented output, cannot infer arbitrary permutations. Strict GUI18 modules/1133 functions/66 structs; focused VM/native 6/6 each incl reference sweep. Actual M4 Metal 320×200 GPU-only native inspector: billion logical initial3 spans/999999998 selected and only25 visible stable IDs, real authenticated toggle updates exact selected state/count, stale verified capture refusal, exact before/after selected/unselected/gap pixel proof. Compiler `79251bf5f36cb1ff54f16182f518d38103c456a23763c7a124bf640db4c7e2b2`, native fixture `1652d57f6cddf0ddef46f234a6c412949701236a79eb6744b51f1ee73a27d740`, BMP before `d7f1fc59ad63a115d02a3acfd29bf3c2d868bf1b1f8fc908500faaf13c7e4ba6`, after `c3b7b2e3e44329a73968c62e1b6afd305c0714f95c5670af2a8c740ab6a26309`. No per-item model allocation, no Windows selection-specific/physical input claim; all own scratch cleaned.

- [x] Read-only `gui.AssetBrowserControl` over Wang Fs canonical GUID page ≤4096, path/key budgets and immutable input snapshots, independent monotonic manifest/projection revision, exact stale guard and transactional complete replacement, filter/reflow preserving selected typed stable `asset:<canonical-guid>`, clipped actual grid hit not display index. Separate attachment IDs can share one asset GUID; app owns persistent manifest/rename transaction and cross-page uniqueness, no scanning/writes in model. Strict GUI20 modules/1238 functions/80 structs; focused VM/native4/4 each. Actual native M4 Metal 320×200 no-window external tiny 2×1 RGBA atlas move/reordered lexical manifest (same GUID and bytes), two distinct attachment refs resolve new path and one loaded native texture, filter/reflow actual stable semantic ID/selected state, exact before/after two-color attachment GPU pixels plus verified receipts and stale guard/frame refusal. Frozen compiler `f9ea0fc28a1f58e8e5eb2f7cd89ec2563f19428b0724673b7f190b3a569d0504`, fixture `1834912911827f2bfddab0a3fb77ec8fa77a51b92298bc13915289cc5cc94569`, BMP `674438ac22e5f6769f2cd7faaf26d1725c999be68423e23036bfd4cb5cac9163` → `09f4666ba06c7ac3bc89dcc4982d8f9be86c5fc21edfc6e5e0e745588b605c4c`, unchanged tiny atlas SHA `873d25db47b16495bb954b46caafd9b33afe707f7fec65d92b5c3acec539d055`. Actual Windows/Linux GPU and application persistent asset contract remain separate.
- [x] Bounded read-only stable GUID rename dry run, exact immutable manifest/binding revisions and affected attachment IDs, lexical target collision/case-only alias/traversal refusal and independent projection, actual advisory non-followed source/destination guard. Strict GUI20 modules/1246 functions/81 structs, focused5/5 VM/native; actual native synthetic source and occupied destination remain unchanged and stale manifest/binding/missing source refuse. Compiler `f9ea0fc28a1f58e8e5eb2f7cd89ec2563f19428b0724673b7f190b3a569d0504`. `fs.rename` currently overwrites and text-only exclusive publication is not a binary rename; no actual apply/atomically coupled manifest, host alias or concurrent mutation guarantee. Application persistence/transaction separate.
- [x] Add bounded straight-alpha solid `gui.alpha_tri` for original editor slot tint/fill, existing opaque triangle unchanged. GUI strict20 modules/1251 functions/81 structs; focused VM/native1/1 each, actual M4 Metal offscreen and CGL 320×200 exact synthetic straight-alpha overlapping RGB, clip, unchanged background and opaque order, ±1/channel. Compiler `e79bf831907ec668aafbf2b2ed370856615ab03842ad2e8462fe093981b28387`. DX12 native code shares existing pipeline, actual Windows readback separate pending refreshed compiler.

- [x] Actual Windows x64 NEKO233 DX12 320×200 no-window alpha triangle readback for exact GUI `e75f29db5300cafbbf40a13573464f21afa45f18`: same straight-alpha overlap/clip/opaque/bounds assertions pass. Cross-linked compiler `ae473d204a784c79e6071f6f8b3e3c1236a7878a59f65476538f250bfc3e83c9`, Types COFF `71c6b0c369cd5d246dcbde3d0fc694d8e2c2bc12a69ce546b2468cd418594301`, PE `f882e0af6c33252d2a8c1b5c6247b10fdbf33f7b76503861e2a11e4f1293bbf5`, BMP `c45350c0550eb654a61909b3475d83508f8727160ead9bd66507ac105d5bcdee`. Exact owned scratch cleaned; no visible/input or full Windows host build claim.
- [x] Stable GUID `gui.AssetDragControl` on existing Event router: ≤128 copied canonical IDs, ≤64KiB key receipt, explicit source context/manifest and anchor, monotonic session, bounded threshold/coords, focus/capture cancellation, active routed target stable ID/kind/revision/operation/policy, exact release→pending then one-shot consume revalidation (no file operation/app commit; projections independent). Stale/disabled/self/ambiguous snapshot/old session/cap/refusal tests. Strict GUI21 modules/1281 functions/84 structs; focused5/5 VM/native; actual M4 Metal offscreen native Dev external query/capture synthetic router gesture: source stable GUID reflows, target state/pixels distinct hover→pending→app-only in-memory apply, stale frame and replay rejected, original lexical asset key unchanged/no asset directory created. Compiler `a8fc3a07379ba3a10f11ef987bf60c45a7c3ac60bcbd9b97c313472514d9b536`, fixture `e6e49d85580b5abca05541a50506a253ecdb2b06b5ec151b4962e19f84607cf1`, verified BMP `e96cebf2af469632004df1aa62bd410918c072744ea571a28cc5d233da855389` / `ce13671490d2f1b35aaf8597f420f20cb81d4c16a8d81d68812bfe72e7a0e87d` / `ac568ce24850b4d98a71314c1ea9b02f2c5fbfed1398ea408a76913e3a0f266e`. Own scratch/processes cleaned, no Windows/Linux GPU, physical OS input, application persistence or implicit asset move claim.
- [x] Bounded mixed numeric property transaction `gui.NumericPropertySnapshot/Control`: stable IDs/ordered authoritative selection ≤128 (128 UTF-8 bytes each), exact domain/property/revision/original fixed-point aligned ±10^12 grid, no fake mixed scalar, absolute/common relative preserving differences, bounded scrub common-delta clamp/overflow/focus/capture, stage pending only and exact one-shot before/after receipt for app-owned transaction/Undo, no-op/cancel/stale refusal. Strict GUI22 modules/1325 functions/91 structs; focused5/5 VM/native. Actual native M4 Metal 320×200 offscreen Dev external query and typed numeric absolute action, mixed semantic no numeric fabricated, invalid grid refusal, preview/pending original app pixels unchanged, cancel byte-identical capture, relative shared delta preserving gap after app-only commit, uniform real numeric value final, stale frame/replay refusal. Compiler `a8fc3a07379ba3a10f11ef987bf60c45a7c3ac60bcbd9b97c313472514d9b536`, fixture `e10ecd4a50e2c87dd0a5c80852549325bdd5eaffb3ef5224486c49605ec0c93c`, verified BMP initial `9cfa8861037826d1f87e9f65ed11b8e971830e3f6b657ddd94fd1129c0a3f964`, preview `65d7868bf1569768e4f711bc1ee9d874fd5cf133cbe537c0582daa2caa7f7aca`, pending `e99209f72da098ea4816566b3a7b894cf393ab2df7ec1afc251f772fe7b95bb0`, relative `892788609713a202e995104d75a485b0f88cfd73fa8ac2b296aa6097eb9d4b1a`, final `7e68c74c0f402bf86d9851f19a83ac7785132a26e917d395f850ca3d23682762`. Exact owned scratch/process cleaned; no physical OS input, cross-property atomic transaction, Windows/Linux native or app persistence claim.
- [x] Bounded immutable stable local command catalog/optional palette row `gui.CommandCatalogSnapshot`, `CommandSpec`, `CommandControl`: ≤4096 exact IDs/≤1MiB input text, ≤16 explicit ordered active scopes, normalized single Ctrl/Alt/Shift/Meta chord with explicit platform Primary, same-scope duplicate/conflict refusal, disabled local shadow (no global fallback), deterministic AND ranked search/paging≤64, stable command semantic ID, pending→one-shot receipt exact context/catalog revisions/scope/platform/record/chord and explicit app policy. No OS hotkeys/input/eval/callbacks. Strict GUI23 modules/1374 functions/102 structs, focused5/5 VM/native. Actual M4 Metal no-window 320×200 external Dev typed search, disabled row/action/shortcut shadow refusal, selected ID reflow with actual verified pixels, pending no execution, stale context/scope rejection and app-only memory command dispatch one-shot. Compiler `c9920faadccf02bb16526f75d3e7483bac4bf053b89dbb042debaea0174c9652`, fixture `8a47bdfabab40def121421c245ba82a36eabce5e22c7bc487c42666321341662`, BMP hashes `a93f5db7f4316d957c172c3edc7fa64eca1ea1e11afe64f088ccad74174e390a` / `f95b5acd8d2199d789206a421cc27b6be3a1a2c2a1d7e59b05920ab7ebe3c5ef` / `868624c1c9945857dcf0052799c0d3f4d107bd417535a4f06ec93a9935bfe08b` / `06df4c6d78bf567dae793202abfd2054a9bb9894674793e45933512db78a6f5f`. Exact own scratch/process cleaned; no Windows/Linux native/physical input or opaque action claim.

- [x] Source-backed bilingual local API reference for separate GUI and optional Dev public entry declarations. Checked compiler `wang symbols` source spans, exact signatures, case visibility, SHA-256 anchor IDs, four deterministic ignored HTML/JSON outputs and tracked reviewed family metadata. Current compiler `c9920faadccf02bb16526f75d3e7483bac4bf053b89dbb042debaea0174c9652`: 409 exact declarations, 119 curated-family (11 reviewed families), 290 structural-only; no claim of individually translated or complete transitive API. Independent generation twice, read-only Check, exact source signature and both 409-anchor HTML/JSON crosslinks pass. Search SHA `4906acd94030706d1557427996352d5d26e593eab5df213ebe1bd73cec3373bd`, EN HTML `3379a58f063203d3cf66f725832387fc12e361254950ffd2fbad5b38ff3335d9`, ZH HTML `3e3375f4d2cd029f8db076d916e2a3adb4463796839628bfbac37b6a1e0ae5ae`. No runtime/deployment/Actions, no generated output committed. See [reference generator](docs/api-reference.md).


## Self-drawn stock0 GUI migration

- [x] Independent pure typed same-repository drawlist module; WGDL/v1 exact
  bounded LE paint protocol (32+48n bytes, n≤4096; surfaces≤4096²), RGB +
  straight alpha, half-open clip, independent strict parser (unknown,
  reserved, length, count, geometry), deterministic integer rounded rect,
  switch, checkbox/mixed, radio, separate clipped ordered semantic hits +
  stable occurrence ordinals and exact digests. Root facade consumes the
  single source; strict ownership0 and VM4/4 plus boundary4/4. Detached
  Apple arm64 actual stock0 compiler SHA f53016a392856729590194a02263f88c58ca3fbe30e0b8d2163335134beb3e18,
  pre-relocation same source native Mach-O SHA
  883e07af3149fe38258c023b6267db97686d8a4006777ddcfafe3b4dde6da66c,
  exact VM/native d7d88bb83d1947c31f39fe915bcddfaf1f2d04ad5ff1d89bb743d1d77525c343
  paint and 08f2c00a82170c238cb148165b184492c88616755b316f16178443e789c903eb
  hits, 182 commands/3 registered hits. No OS/system GUI imports; no
  actual GPU/pixel claim from this pure detached proof.
- [ ] Typed compiler-owned stock0 GUI provider: validated bounded surface
  handle generation/close/frame submit/present/readback and OS window/input
  ABI, bundled exact provider symbols, no arbitrary Ptr or user external
  C toolchain. Actual OpenSpine rotation native stock0 compile using
  integrated compiler037f6ff failed closed Ptr.CallVoid external C FFI
  requires CWANG=1; no hosted fallback. Existing legacy platform GPU
  bridges transition-only until typed provider succeeds.
- [ ] Shared deterministic own licensed-font shaping/metrics/rasterization
  and cache, image decode/upload, texture/material/scene protocol extension
  with exact resource lifetime. Current system CoreText/GDI/Xft raster
  and system image decode historical host-dependent paths, not final
  cross-platform self-drawn parity or stock0 acceptance.
- [x] Pure standalone typed picker subpackage and root facade, explicit
  WangSelfDrawn/SystemNative, OpenFile/SaveFile/ChooseFolder/multiple≤64,
  canonical portable scope path≤1024 UTF-8, complete ordered one-level
  snapshot≤4096/1MiB, filters≤16, stable lexical SHA IDs and exact
  revisions, filtered selections retained, safe child/parent/refresh,
  redirect/other disabled, stale selection/refusal/cancel, Save existing
  exact review not write authorization, typed explicit Unsupported when
  SystemNative provider absent. Root draws bounded shared WGDL row geometry
  and stable semantic hits (owned text labels separately). Source ownership
  zero picker2mod69fn12types, root27/1550/126; focused picker VM4/4 and
  actual Apple arm64 stock0 compiler f53016a392856729590194a02263f88c58ca3fbe30e0b8d2163335134beb3e18
  native4/4 zero unsupported, facade VM1/1 and source guard5/5.
  No filesystem scanning, OS modal, grant, physical or GPU claim.
- [ ] Actual file picker adapter: bound one-level held nofollow
  filesystem snapshot for already authorized root (no recursive walk).
  Optional SystemNative typed native selection service, recoverable
  OpenFile/SaveFile/ChooseFolder with bounded safe selection/filter/cancel;
  Wang-owned pure picker model and app-owned file actions. Optional system
  NSOpenPanel/NSSavePanel, IFileDialog COM, XDG portal only via shipped
  typed provider under CWANG0, no third-party toolkit/raw Ptr; unsupported
  service returns explicit Unsupported, no silent alternate path or
  permission escalation. Actual system modal/physical evidence separate.
- [ ] Exact cross-platform semantic/draw geometry and actual native GPU
  pixel-tolerance gates, window/input/IME/accessibility/clipboard adapters,
  OpenSpine real application stock0; physical interaction separate. Native permission-scoped selection requires an opaque exact operation-bound lease/URL, explicit close/revoke/cancel, no path-only privilege; persistent bookmark only with separate authorization.
  All official optional modules stock0; mode1 explicit user foreign C only.

## Installed PC app update model
- [x] Independently typed updater package exact installer root v3 pin
  cb3653704d43c15dfbd3b08244ef902e03239963; actual manifest shape/version/
  Ed25519 transcript and ownership dry-run plan, no duplicate verifier/
  caller verified bool. Manual default, explicit auto preference but
  effective auto apply false; exact sequence/channel/manifest/identity and
  stale/downgrade/same-version mismatch refusals. AOT restart only; optional
  WBC metadata match still awaiting signed runtime proof, mismatch explicit
  reinstall/restart pending, no loaded-code patch. Repair/reinstall,
  conditional rollback and conflict preview, exact semantic GUI layout
  fingerprint/action IDs, Stage/Apply always disabled. Strict ownership
  zero4 modules/133 functions/33 structs, scoped VM5/5. Actual stock0 Apple
  native full updater test file with compiler f53016 refused bounded Mach-O
  fixed slot capacity (0 pass/1 unsupported, no hosted fallback). Separate
  small installed ordinary sample and scalability/typed provider remain
  gates. No actual downloads, mutations, restart or installation.
- [ ] Real stock Ed25519 verification with opaque trusted installer receipt,
  signed channel update check, verified bounded staged generation,
  installer MSI/DMG install/repair/uninstall/rollback preserving nonowned
  user data, AOT replacement-on-restart or independently verified compatible
  WBC activation. Real app GUI/Agent action acceptance and no silent
  mode1. Mac managed .app DMG receipt, App Store/notarization separate.

## Own pinned font metrics and simple glyph masks
- [x] Independent font package, existing OFL original NotoSansSC exact
  size/whole SHA d45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16,
  41 independently pinned ≤256KiB held verified blocks, no whole-font
  allocation/path reopen/system font; verify all pins initially and evicted
  chunk reads. Bounded own TrueType sfnt/cmap4/12/units/hmtx/loca/glyf
  simple contours, repeat flags/signed delta/unhinted quadratic implied
  midpoints and deterministic integer nonzero winding 4×4 mask, ppem8..64,
  ≤128² mask/128 contours/4096 points/8192 edges/20M edge-sample steps.
  Explicit composite/complex scalar layout unsupported. VM/native3/3
  synthetic outline tests. Actual existing pinned Noto VM + Apple stock0
  native compiler f53016 exact Mach-O
  04f3f997d137f05fbe898f4b4634826c92eb7adfb4cd00c2b9998c4c93a0e4a8,
  A glyph34 advance608 bearing4, 13×15 SHA
  f0b70b2bcca0541f667a9c7771faa1682f83a6355bb4ede159a797dfc5e3e9fe,
  中 glyph8742 advance1000 bearing96, 18×19 SHA
  03c4bd06d3bef5146c955861e91d475c680a66e80f7fb7dc294d18d659abcb26,
  cmap4/12 agree, A 中 advance1832, whitespace blank, closed reader refused.
  No native GPU, system-raster or full shaping claim.
- [x] Exact integer winding crossing sweep: old/new 34 admitted Noto masks
  and offsets identical across seven characters at ppem8/12/20/32/48,
  unchanged dense limit, VM/native6/6, paired Apple native warm median
  467702→13535µs (34.55× raster-only). Public source929f7ba + receipt74b6382.
- [x] Exact quarter physical ppem/quarter device phase and bounded pinned
  glyph mask cache. Actual native 12 DPI frames 100/125/150/200% × logical
  10/12/14, 240 glyph placements, 205 unique masks/275 hits, 38424B peak
  resident alpha; original masks unchanged. Independent FreeType reference
  crops differ; not hint or renderer parity. [Font gates](font/PLAN.md).
- [ ] Efficient own glyph atlas typed texture provider, broader composite/
  shaping and CJK/Unicode coverage, deterministic actual renderer pixel
  tolerance across platforms. Existing system font raster is a transition.

- [x] Small deterministic AlphaMask on canonical WGDL buffer, cap128²
  exact byte count, integer coverage×opacity, compressed adjacent equal
  horizontal runs, nonoverlap/half-open clipping, whole command cap
  preflight, transparent alpha and exact digest. Root OwnFontControl + own
  glyph→paint facade, existing platform font never used by this path. Pure
  DrawList VM5/5 and source boundary6/6, strict GUI root30mod1607fn136types
  ownership0. Actual pinned Noto A/中 at ppem20 native→WGDL byte-exact VM/
  actual Apple stock0 f53016 compiler, Mach-O SHA
  aacf474813c1509a17fc1b585c5ea4c0f7d88485866002e9d3b5b2929bd9aff2,
  paint SHA 676a03db76d307bbdb9d74e4261b15e6816eacb4e49710eac9dc4d74da172ed5
  130 commands/0 hits. Small/debug glyph bridge only; not texture atlas,
  full-frame software render, actual GPU pixels, full shaping or OS parity.

- [x] Exact pinned Noto horizontal GPOS kern type2 pair formats1/2, xAdvance
  only, bounded raw table and validated indexed reads. Explicit scalar-wrap
  `LayoutScalars` LF/empty lines, per-line widths and exact baseline positions;
  no word/locale shaping/bidi. Actual stock0 Apple and VM AV−18 To−76,
  line widths1608/0/1165, hhea line advance1448; focused2/2 each. Pinned
  glyph headers contain zero composite glyphs, unsupported other fonts not
  silently substituted. Full shaping/composites remain open.

- [x] Earlier pure installed updater Apple fixed-slot capacity blocker
  superseded by exact scalable compiler SHA
  4cbf3d6fc4c6be2be0097baa5301ec66750ab8fe5ea922af9f2a20d4e21d5295.
  Original unchanged DryRunConsumer v3 exact locked GUI a2cf066 + installer
  cb365370: native 419KiB Mach-O SHA
  7a2712c80ff7657f3308a3aadcfb3c72add9328fed8866f1e2239edaf0beffdd;
  empty PATH/fresh HOME/CWANG=0 same actual VM WGDL/hit/dialog digests and
  four enabled actions, `ReplacementOnRestart`. Previously unsupported
  updater native tests now 5/5. No real signature trust/install/download,
  GPU rendering or window shown; official typed GUI provider still open.

- [x] Pure typed initial offscreen request profile and independent frame
  admission (explicit backend 1 Metal/2 DX12/3 OpenGL, mode0, pixels≤2,097,152,
  8MiB RGBA cap), owned WGDL freeze and reparse, exact readback shape. Actual
  VM/native stock0 2/2; canonical existing DrawList VM5/5. [Native ABI and
  tiny actual GPU acceptance contract](drawlist/SurfaceProviderV1.md) with
  exact packet and sample coordinates; no native provider/render claim.

- [x] Initial actual Apple arm64 compiler-owned typed GPU offscreen provider
  public Wang [cee7e757](https://github.com/neko233-com/wang-mig/commit/cee7e757488e254e74eba83eadd17db6b3847001),
  independent Wang-only `surface/` wrapper, strict/no raw imports, explicit
  actual native Metal/VM-WBC Unsupported, exact owned close. Own pinned Noto
  A/中 real 64×40 GPU alpha coverage all pixels compared (±1 channel),
  RGBA234acf1599a57c59f4bc0794e06e5960dae4027651aaa20d2927ce558a28a3a7,
  WGDL30bd25f0... hitc1ab3707..., 87/132 coverage, VM/native wrapper1/1,
  source7/7. Actual compiler0e5cca78, native6b027916. This resolves only
  typed offscreen primitive/text path; visible window/input/IME, full texture
  atlas/material/Glass, Windows/Linux, Dev/Release OpenSpine migration open.

- [x] Independent pure WGDL/v2 canonical textured triangle/rect protocol and
  bounded owned RGBA upload shape, mixed ordered v1 layers with stable hit
  semantics, Q8 XY/Q16 normalized UV, nearest/premultiplied-linear intent,
  strict independent 96B record parser and version boundary. Actual stock0
  VM/native3/3, v1 unchanged existing VM5/5; exact tiny packet and future
  GPU/ownership gate [TextureProviderV2](drawlist/TextureProviderV2.md).
  Native texture lifetime now verified separately below.

- [x] Pure independent atlas packing canonical sort/shelf, stable ID and plan
  fingerprint, ≤8 pages/8MiB page/32MiB aggregate, only selected owned page,
  exact edge extrusion and UV Q16 bulk, glyph mask RGBA, own bounded
  compressed RGBA8 PNG decode and one authorized-path loader. Actual stock0
  VM/native3/3 including tiny real compressed synthetic decode and negative
  digest/CRC/budgets. [Scope](atlas/README.md); real file/own font page/native
  texture atlas and larger incremental pages remain distinct acceptance.

- [ ] Typed sampled material WGDL/v3 [plan](drawlist/MaterialProviderV3.md):
  one immutable GPU backdrop copy, rounded mask, bounded weighted blur,
  refraction, tint/rim, explicit reduced transparency and clip/order. Actual
  isolated M4 Metal64×32 feasibility identity exact, blur RGB diff38,
  refraction60, 1104 changed interior pixels, outside/corners unchanged,
  overlapping second pane samples original. Not integrated Wang stock0 v3,
  no iOS/physical parity claim. Actual typed v2 texture provider first.

- [x] Independent pure WGDL/v3 `MaterialFrame` canonical sampled shape,
  mixed ordered v1/v2 layers, exact original rect+clip, ≤8 panes and ≤2×
  surface aggregate clipped area, independent parser/owned admission;
  stock0 pure VM/native2/2, affected v2 VM3/3 and exact v2 hash unchanged.
  Actual pure 64×32 gradient packet7cee9870… 65 records/1 hit. Native
  material integration remains unchecked (separate actual isolated proof).


## Owner GUI backend, text and window acceptance (new scope)

- [x] Actual typed stock0 Apple Metal WGDL/v2 immutable texture resource
  integration in Wang `2687a4bb978ebe3caae5696e5c030978fbe8f467`, exact
  compiler454d33da. Surface facade `895e368c9f1e9e218163203263b24f0bdf07d585`
  actual 8×4 copied resource/alpha/foreign-close/stale preserved, native
  standalone31136091; focused2/2 VM/native and guard1/1. Real OpenSpine
  `9a0e901686790f4a689ad7aae09ed0014b927bee` verifies 368 independent rotated
  trim-crop pixels, foreign resource whole-frame refusal unchanged, GUID
  alpha overlap, distinct actual Flap frames. Mac arm64 offscreen only.
- [x] Pure independent [WGIE/1 input](input/README.md) canonical 48B header,
  64B records, ≤64 records/16KiB UTF8, exact monotonic sequence and explicit
  reset ack, backing Q8 pointer/scroll, key usage separate commit/preedit,
  actual VM/native4/4, canonical 1015B output identical119ec001…, binary
  3e792ec8. Native window/input/IME not yet implemented by this package.
- [x] Independent pure input logical hard-line navigation (CR/LF/CRLF,
  grapheme column and desired-column restoration, bounded lazy identity cache,
  stale/preedit/pending guards). Actual official Wang1.0.11 strict0, new3 plus
  unchanged selection7 and keyboard-selection1 =11/11 each Source/WBC/native
  empty PATH. [Logical scope](input/UnicodeSelection.md), [receipt](input/Official1011.md).
  No visual wrap/bidi or physical keyboard/provider claim.
- [x] Pure Unicode17 default word boundaries (UAX29 revision47): exact pinned
  Word_Break/EP property table, full1944 official vectors in81 batches plus
  focused2 =83/83 each actual Wang1.0.11 Source/WBC/native, independent maintainer
  oracle1944/1944. [Word API](input/UnicodeWord.md), [receipt](input/Official1011.md).
  TextDocument EGC-safe word editing integration separate; no dictionary/locale
  tailoring, visual movement or physical keyboard claim.
- [x] EGC-aligned TextDocument logical word navigation/selection (exact raw
  boundary intersection, explicit segment affinity, bounded revision cache).
  Actual U+0600+Han raw boundary2 inside EGC removed; stale/preedit/pending
  refusal and atomic range, desired hard-line column reset. Official1.0.11
  strict0, new3 plus affected unchanged13=16/16 each Source/WBC/native.
  [Word editing API](input/UnicodeWord.md); no dictionary or physical input claim.
- [x] Pure opt-in bounded text undo/redo `TextDocument.ConfigureHistory`,
  `HistoryStatus`, `PlanUndo`/`PlanRedo`, existing exact app acknowledgement.
  Whole snapshot plans preserve directional EGC selection even after combining
  splice; no record on preedit/abort, exact commit only, redo invalidated on
  changed commit, external bind clears, oldest count/byte eviction 64/8MiB
  with explicit oversize committed-edit status. Actual official1.0.11 strict0
  and 6 new +14 related cases each Source/WBC/native, full64 ring wrap.
  No native allocator/RSS guarantee, auto coalescing, physical shortcut/input.
- [x] Pure logical Tab focus order `CreateFocusOrder`,
  `KeyboardInput.PlanTabFocus/ConfirmTabFocus`: explicit single active scope,
  bounded unique ordered IDs≤1024, identity and next/previous eligible arrays,
  exact fresh semantic Tab observation, Shift direction and explicit wrap.
  Refuse hidden/disabled destinations, foreign/stale/forged/replay, active
  IME and host/clock repeats; app-confirmed target revision via existing
  SetTarget and text retarget barrier. Actual official1.0.11 strict0,
  5 new +14 related cases each Source/WBC/native. No OS accessibility/focus.
- [x] Pure primary Ctrl/Super A/Z/Y shortcut route: fresh actually reduced key, exact text owner/surface/target/scope/revision/sequence/serial, admitted once, SelectAll EGC and Ack/Abort existing Undo/Redo; repeat/Alt/IME/retarget/disarm/reset stale refusal. Actual stock1.0.11 strict312/9 and317/10, new3+prior25 each Source/WBC/native. No clipboard/native mapping/physical. [Scope](input/README.md#pure-primary-text-shortcuts).

- [x] Isolated actual AppKit own nonactivating visible lifecycle, custom
  NSView/CAMetalLayer real drawable GPU clear/readback BGRA64/32/16/255,
  actual resize160×96→176×100, nonkey/closed; present scheduled/completed
  but callback not observed. Synthetic direct IME/preedit/overflow separate,
  no physical input injection. Actual native/VM WGIE reader identical,
  sequence74 reset/ack; VM/native4/4 pure, visible resize shape cap8,388,608
  (offscreen unchanged). [Provider design/evidence](input/WindowProvider.md).
- [ ] Integrated typed visible window host (AppKit then Windows + Linux),
  actual open/poll/present/close, resize epoch/backing, physical input/IME
  and optional system picker lease. Explicit backend and CPU tiled native
  presentation path; no native widgets/global injection/implicit focus.
  Visible legacy raw Ptr editor remains migration evidence only; actual
  typed OpenSpine window integration and accepted present callback pending.
- [x] Scoped stock0 Windows D3D12 hardware2/WARP4 v1 provider crosslink
  Wang500e4b59. Canonical nested `surface/v1` four checked calls, texture-
  capable Apple parent composes same source. Actual 57034B combined HW/WARP
  v1 facade PE5a98e92a (crosslink only), source strict2mod/11fn/0struct,
  current class/cancel/Result helpers refused not bypassed; texture-capable
  root unsupported Win. Explicit `ChooseBackendForFrame` version policy
  no silent downgrade, fixed reject, allowed AutoCPU/WARP and reason.
  Apple actual Metal v2 regression f1e7ce8b, v1 VM/native1/1, pure3/3.
- [ ] Actual typed Wang Windows D3D12 hardware2 and WARP4 physical runtime
  (separate current core maintainer OS pixels verified), complete class/
  loop/Result helper closure and texture v2/native window/presentation.
  No physical typed/runtime claim from crosslinked PE.
- [x] Independent portable CPU-only WGDL/v1 paint and explicit backend
  policy: stock0 actual Mac pure native links only libSystem (no GPU),
  VM/native4/4, existing v1 VM5/5, 8×8 CPU and real Metal all256 bytes match
  exactly max diff0, RGBA50adbd39…, native137866a9. Clipped work cap, exact
  integer top-left corners / straight alpha, owned transactional frames,
  hardware/allowedWARP/allowedCPU visible selection reason. [CPU contract](drawlist/CpuBackend.md).
- [x] Portable actual CPU WGDL/v2 immutable copied textures and generation
  lifecycle (caller-unique CPU owner namespace, no GPU handle mixing),
  nearest/premultiplied-linear RGB/alpha/clip/UV. Work/sample preflight,
  actual VM/native3/3; pure native64bda317 links only libSystem, 32×16
  CPU/Metal all2048 bytes exact max0, RGBAfb962b56…. Existing v1/v2 wire
  affected tests4/4+3/3. Whole-frame stale/foreign/malformed/work refusal.
- [x] High-DPI tiled/dirty CPU beyond first 2,097,152-pixel cap: actual
  native stock0 no GPU dylib, 2560×1440 all60 sequential tiles / 3,686,400
  pixels, ≤262,144B one tile, no full RGBA allocation/disk image, work
  3,725,127, exact aggregate9157161c…, binary1df66a7e. Full plan/render/hash
  113.417ms, unchanged0 dirty and single dirty render+commit0.570ms (one
  measured run, no FPS promise). Exact tile seam v1/v2 linear, transactional
  revision/texture lifetime, VM/native3/3 + final cursor1/1.
- [x] CPU tile direct clipped command bins, reusable scratch ≤262KiB and
  opt-in exact-revision LRU ≤32 tiles/8MiB; same 1440p aggregate digest,
  native dde18d13, VM/native4/4. Actual prepare149µs, render42.130ms,
  validation hashing62.829ms, total105.149ms, dirty single706µs, no GPU
  dylib. Cache hit/copy/eviction/cancel and exact active retag.
- [ ] Actual native CPU window presentation, representative sustained
  workload/throughput (no FPS promise from synthetic offscreen measurement).
- [x] Actual CPU v3 bounded single-surface sampled immutable backdrop,
  one base copy at first pane, 3×3 blur/radial refraction/tint/rim, exact
  original shape/clip, work bound. Public64×32 packet7cee9870 unchanged,
  pure VM/native identicale70d96b7…, 1104 rounded pixels, native954d87fe
  only libSystem; identity/blur/refract/overlap and prior preservation,
  actual explicit solid reduced transparency, VM/native3/3. No GPU v3
  parity claim.
- [x] Actual CPU v3 high-DPI tiled 17px immutable pre-first-pane halo,
  exact dirty dependencies and seam, work/ref cap; outside-own-tile change
  actually dirties affected neighbor and changes sampled pixels. Native
  2560×1440 all60 tiles, four material tiles, all320 pane RGBA exact vs
  independent translated80×80 CPU, halo336,400B/output262,144B, work4,045,428,
  native84fd5de9 only libSystem, aggregate8a910357…, one sparse pass15.358ms
  incl comparison/hash, no sustained/complex scene FPS claim. VM/native2/2,
  adjacent tile4/4 + material native3/3, reduced solid zero halo. Windows/
  Linux actual CPU and visible host, GPU v3 comparison separate.
- [ ] Crisp performant self-drawn text: high-DPI fractional positioning,
  deterministic hinted tiny glyph grayscale, bounded font/glyph/scale cache
  and incremental texture atlas/batched glyph quads; correct fallback,
  shaping, kerning/combining marks/UTF8 CJK; transparent/rotated composition
  safe. Tiny licensed own font pixel and repeat-layout throughput receipts.
  Existing own unhinted simple Noto glyph/GPOS pair metrics and alpha-mask
  actual GPU proof are partial, not full acceptance.

- [ ] Custom font selection/switch first-class: explicit authorized exact
  content fingerprint/face/style/DPI/fallback keys, no hidden system font,
  invalid candidate leaves old active font/frame/atlas unchanged. New
  immutable atlas resource generation and transactional accepted frame,
  old generations retained only while referenced and then released. Same
  text masks on GPU/CPU/WARP, actual changed layout/visual and high-DPI
  clarity/throughput; custom parser/shaping engine separate `font/`.

- [x] CPU clear/opaque row spans leverage existing checked stock0 SIMD
  four RGBA pixels per store, scalar tail and exact original output. Actual
  1440p same aggregate9157161c…, render-only3.793ms vs42.130ms (11.1× same
  synthetic mostly-clear/opaque fixture), one dirty render/commit54µs,
  prepare337µs/hash76.363ms/total80.529ms. Native35299276 no GPU dylib,
  affected VM/native11/11. No complex scene/visible or sustained FPS claim.

- [x] Generic exact font content/face/device ppem/hint/style/variation/fallback
  identity and glyph phase key, immutable page generation independent backend
  handle, physical mask-size batch no stretch, complete preflight. Actual
  licensed Noto 100/125/150/200% native 320×80: text widths69/86/103/137px,
  seven nonempty glyphs14 ordered triangle records one page each, CPU atlas
  exact own direct grayscale spans AND actual Metal all102400 RGBA bytes
  max0, tiled CPU exact. Four generation changes, invalid face-key candidate
  leaves active revision/old atlas, release only after commit. Cache36/peak
  5666B, candidate incl raster/layout/atlas8.2–10.0ms. Native3c7aea88; generic
  VM/native2/2. [Exact receipt](drawlist/GlyphAtlas.md). Same pinned Noto DPI
  switch, not arbitrary custom font provider/headless full shaping/hinting.

- [x] Actual GPU-less app native OS view feasibility on Mac: stock0 Wang CPU
  actual 5 bounded new-only tile buffers bcb9711f (only libSystem), initial
  160×96 all15360 own-view RGBA exact max0, dirty right tile commit old
  unchanged until acceptance, actual resize176×100 old clear/no stretch
  then all17600 pixels max0, nonkey/closed, isolated CoreGraphics native
  66afc553 no app Metal/D3D import. Not physical screen/compositor or
  bundled typed provider. [CPU window receipt and Win DIB design](input/CpuWindowPresentation.md).
- [ ] Actual typed CPU native window provider with bounded owned OS backing
  transaction, Windows DIBSection/BitBlt1:1 actual own HWND, Apple actual
  class/window provider integration, Linux explicit OS service. No GPU
  app dependency, no old-size stretch or hidden OS style; actual visible
  physical presentation and sustained FPS separate.

- [x] Actual physical Windows NEKO233 GPU-less app CPU native HWND/DIB/BitBlt
  feasibility, own nonactivating bottom window visible/nonforeground at
  DPI144 (150%). Initial160×96 all15360 RGB max0 alpha255, dirty one tile
  prior unchanged then max0, actual WM_SIZE176×100 old clear no stretch
  max0 (GDI clear alpha0), full17600 RGB max0/alpha255. Stale/duplicate/
  incomplete/length reject, own DIB/DC/HWND cleanup and thread DPI restored.
  Maintainer in-memory PInvoke source5464fb59, synthetic local tiles, no
  D3D app API/desktop capture/physical present or typed Wang PE claim.
  [Exact receipt](input/CpuWindowPresentation.md).

- [x] Shared typed CPU-native `presentation/` pure WGCP/1 fixed96B dirty
  mask/owner/resize epoch/expected+monotonic candidate revision, physical
  backing cap8M/≤256 tiles/128 or256 extent, exact tile length opaque alpha,
  initial/resize full, same epoch zero dirty, duplicate/stale/cancel/close
  failclosed, no per-pixel hash default. Actual stock0 pure VM/native4/4,
  canonical2560×1440 manifest08a1d695…, nativea18df842 only libSystem,
  independent actual Mac and Win isolated view receipts; integrated native
  backing/present provider pending. [WGCP/1](presentation/README.md).

- [x] Independent optional `font-engine` actual Apple stock0 held custom-font wrapper (core39880b12): typed WFI/WFS/WFM, bounded immutable shaped-run/glyph cache, device phase/hint, actual U+25AD7 declared Sans fallback from Serif, missing both explicit, invalid candidate preserves old exact mask, VM/native2/2. Subsequent consolidated core3f3aa825 exact actual typed Apple offscreen Metal+Font: both pinned custom faces, every 32x32 RGBA pixel exact, invalid frame preserves old then stale texture preserves new, artifact5c9a52a0; explicit whole-run fallback/combining actual f4ad9f0c. Full onscreen renderer, VM font provider, Windows/Linux and automatic contextual fallback remain distinct. [Scope](font-engine/README.md).

- [x] Actual shared portable WGCP/1 native validation candidate and own
  AppKit/CoreGraphics CPU view consumed three exact stock0 Wang-emitted
  96-byte manifests and five tiles. ASan/UBSan validation rejects
  stale/foreign/duplicate/incomplete/nonopaque and failed allocation/copy/
  publish without committing active state. Initial15360 and resized17600
  RGBA pixels max0, dirty staged old unchanged, resize old cleared without
  stretch, nonkey closed. No app GPU API, physical display or integrated
  typed native provider claim. [Exact receipt](input/CpuWindowPresentation.md#actual-shared-wgcp-validation-and-wang-generated-view-frames).

- [x] Actual stock0 compiler-owned hinted custom font→CPU atlas switch:
  two existing licensed Sans/Serif fonts, real HarfBuzz explicit Latin/Han
  Q6 shaping + FreeType NativeNormal quarter phase, four immutable
  125%/150% generations, 11 masks/22 atlas triangles one page, all102400
  direct grayscale vs atlas RGBA exact and changed tiling exact. Invalid
  font digest/face-key leaves prior accepted frame/revision/ref unchanged;
  old refs close after commit. Native0375ace8, strict ownership0, no GPU,
  visible or same-executable Metal+font claim.
  [Exact receipt](drawlist/README.md#actual-hinted-custom-font-cpu-atlas-generation-switching).

- [x] Actual native immutable CPU tile backing candidate, 1440p60 pages
  accepted14,745,600B + one dirty262,144B (peak15,007,744B), 59 shared
  page refs, optimized one-shot validation/copy/commit70µs (not render/
  visible FPS). Sanitized cap/cancel, actual Mac own-view all pixels
  exact dirty/resize, deferred OS image pages reclaimed on bounded close.
  [Receipt](input/CpuWindowPresentation.md#actual-immutable-native-page-backing-no-whole-dirty-frame-copy).
- [x] Actual isolated internal Mac CPU native window host ABI draft two
  nonkey generational windows, main-thread/capacity/foreign/stale/partial/
  small poll failclosed, WGCP exact native tiles, WGW1 info + WGIE actual
  lifecycle decoded identical stock0 VM/native; focused5/5 each. No app
  GPU import, physical input/present, actual compiler-bundled host or
  Windows/Linux mixed window claim.
  [Receipt](input/WindowProvider.md#actual-internal-cpu-window-host-abi-draft-isolated-no-core-builtin-ids-yet).

- [x] Actual explicit declared mixed editor-label fallback under stock0:
  Serif runs UTF8 0+6/10+6/17+6 (including combining marks), Sans fallback
  6+4 glyph30105, global clusters0/3/6/10/13/17/20, two immutable face
  atlas pages preserve ordered runs then Sans-primary switch one page.
  Direct grayscale vs atlas all102400 RGBA exact, prior frame/ref held
  until commit. Native26a36b1d, separated face prep105770µs, mixed
  prepare4293/upload397/render-readback152/tiled1530; switched
  prepare1198/upload487/render-readback142/tiled451/retire2. Scoped
  specimen, not universal segmentation, visible/GPU or production FPS.
  [Exact receipt](drawlist/README.md#explicit-declared-mixed-label-fallback-actual-native-cpu).

- [x] Shared portable native WGIE queue20,016B exact canonical LE/UTF8/
  cursor/payload/reset validation, ASan/UBSan and actual Mac internal
  host same pixel/lifecycle proof with shared C event code, pure reader
  sequence4; WGW1 bytes identical. Windows isolated CPU DIB/BitBlt
  adapter same WGCP/page/WGIE cross-compiled strict and linked x64
  test PE9b2fd8a7 (no actual Win execution/transfer), native DPI scope,
  immutable pages, bounded one tile scratch and no StretchBlt/GPU.
  [Receipt](input/WindowProvider.md#shared-portable-native-wgie-queue-and-windows-adapter-cross-link).

- [x] Explicit local text-edit focus/physical Q8 IME caret preflight
  exact owner metrics/epoch and focused enabled, canonical disabled0,
  no hidden clamping or system-wide IME status. Pure stock0 focused
  VM/native1/1, portable C sanitizer, actual Mac nonkey enable refused
  and direct synthetic caret/resize composition cancel nativea5214b4c;
  Windows matching x64 test9af9210f cross-link only. No physical IME/
  Pinyin, interactive or bundled native provider claim.
  [Receipt](input/WindowProvider.md#explicit-editable-focus-and-native-ime-caret-boundary).

- [x] Canonical Wang 1.0.11 packaged Dev supervisor: exact GuiDev official origin/subdir and explicit matching v3 branch/tag lock; reachable included package edge, retired aliases/v2 refused, Release rejects known inspector declarations/locks/retention. Actual two clean independent Git packages, Dev strict256/7 and Release309/10, true native own no-window supervisor ancestors/hit/query-state and previous query/batch/action/stale/close; ordinary Release marker and pre-package Dev Release refusal. Historical scripts retained as legacy receipts, not compatibility. [Exact scope](dev/README.md#current-canonical-packaged-supervisor-qualification).

- [x] Optional bounded Dev event receipts: generation-local 64 scalar-only rows, publication/operation lifecycle fixed outcomes, queued != delivery, exact stamped read pages32 with through cursor and explicit eviction gap, no content/IDs/timestamps or read/unauthorized recording. Actual native own two-instance 86 events/64 retained and timeout/queued errors, earlier state/hit/ancestor CLI affected green; no physical capture/history. [Scope](dev/README.md#optional-compact-event-receipts).

- [x] Compact whole semantic snapshot: current stamp, direct indexed paint-order pages32/64KiB, identity/role/states/parent only, explicit total/offset/continuation, empty/stale/invalid/no mutation. Actual native two-instance72 pages32/32/8 and empty, previous event/state/hit/ancestor CLI regressions green. No server history, OS accessibility or visual snapshot. [Scope](dev/README.md#compact-whole-semantic-snapshot).

- [x] Offline compact semantic diff, complete same-generation snapshot page sequences via bounded stdin only, per-ID ordinal/parent graph integrity and deterministic add/remove/role/state/parent/order changes, 32/64KiB output, no file/query/server history. Actual host synthetic malformed/cap/diff and prior real packaged75-row same-receipt replay zero changes. [Scope](dev/README.md#offline-complete-semantic-snapshot-diff).

- [x] Synthetic own-app activate-only test sequence, explicit host+app readiness opt-in, max4 whole plan prevalidated, exact current generation/frame and before/after state assertions, single existing activation per step, fresh acknowledged frame, stop on any failure/unknown without replay; compact receipt no app content or physical input. Actual native own two-instance and CLI shared handler positive/mid-failure/stale/abort/unknown controls exact. [Scope](dev/README.md#opt-in-synthetic-app-owned-activate-only-test-sequence).

- [x] Offline declarative semantic-assert: one complete compact snapshot sequence with exact expected stamp and 1–16 fixed present/absent/count/order assertions, entire plan validated, deterministic all-results fixed reasons/minimal counts/positions only, no raw IDs or files/live action. Actual synthetic positive/negative/empty/cap/malformed and prior diff actual regression; six prior real packaged75-row receipt assertions offline pass. [Scope](dev/README.md#offline-declarative-compact-semantic-assertions).

- [x] Offline compact test-suite report: bounded stdin1MiB/32 unique safe cases, exact caller stamp/count and closed existing sequence/assertion receipt shapes; deterministic passed/failed/indeterminate summary, exact unbound transport unknown never pass/replay. Actual nine synthetic mixed cases and exact prior immutable packaged sequence/assertion receipt replay2 pass/1 fail, no live dispatch, file or content. [Scope](dev/README.md#offline-bounded-test-suite-report).
- [x] Offline compact test-shard report: bounded stdin2MiB/32 shards×32 globally unique logical cases, exact caller-declared digest/order/count of complete existing compact reports and independently recomputed closed row/totals semantics. Actual 1024-case synthetic boundary, mixed indeterminate, malformed/tamper and prior immutable Dev0.7 actual report replay2 pass/1 fail expected exit1. No raw app content/files/live dispatch. [Scope](dev/README.md#offline-bounded-test-shard-report).
- [x] Current canonical app-owned verified BMP capture test-only proof: exact Dev0.8 tag57/independent Input0.3 tag41, native two isolated own 4×3 CPU offscreen framebuffers and changed frame, three full102-byte independent BMP SHA checks, exact stale/unsafe/reuse/legacy/malformed/no-opt refusal and app queued-ok vs host verification distinction, ordinary Release and teardown. No product change, physical/desktop/GPU/PNG/provider claim. [Scope](dev/README.md#local-one-line-json-protocol-utf-8).
- [x] Host verified capture expected SHA256: exact lowercase preflight before supervisor access, one existing capture RPC only, compare already streamed digest, captured verified mismatch explicit exit1 with receipt retained, malformed success unverified, old capture/Release unchanged. Actual own canonical A/B golden and deliberate full-BMP mismatch, no invalid-plan admission or redispatch. No physical/system/GPU/PNG claim.
- [x] Offline exact app-owned capture pixel diff: bounded stdin24MiB, two supplied compact stamped verified receipt + canonical BMP bytes, recompute exact SHA/BI_RGB32/equal geometry, all BGRA incl alpha, top-left half-open bbox/count/max delta, separate metadata/full-file equality. Actual tiny synthetic and prior exact Dev0.9 tagged A/B/changed 12px deltas126/172/124 and byte-identical zero. No new capture, files/live/physical/GPU. [Scope](dev/README.md#offline-exact-capture-pixel-diff).
- [x] Offline exact capture region assertions: same bounded supplied BMP receipt authority/shared BGRA scan, 1–16 unique top-left half-open regions exact equal/different including alpha, full plan preflight and overlap sum≤2,097,152 logical comparisons. Actual disjoint/overlap/corner/alpha and prior exact tagged full/corner delta126/172/124, one deliberate unmet exit1, identical0 pass, old whole diff green. No files/live/physical. [Scope](dev/README.md#offline-exact-capture-region-assertions).
- [x] Offline exact capture sequence assertions: same validated compact BMP sides 2–8/24MiB, same instance/gen/geometry, explicit adjacent logical revision same/advance and BGRA equal/different, rollback/contradiction and full-plan/total≤2,097,152 comparison preflight, all-results fixed counts/bbox/delta. Actual prior tagged A advance/different12 delta172 then same/equal0, deliberate unmet/rollback/mixed expected exit1, old diff/region regression. No timing/files/live/physical. [Scope](dev/README.md#offline-exact-capture-sequence-assertions).
- [x] Offline frame evidence binding: sole complete compact snapshot + exact BMP validators, exact same app instance/gen/frame/fingerprint, bounded stdin24MiB, domain-separated semantic/combined digest canonical pagination-independent, compact counts/dims/length/SHA only. Actual own exact tagged Dev0.12 A/B/changed each7 semantic rows full vs3/3/1 and verified full102-byte BMP, three distinct evidence hashes, stale/mixed/tampered refusals, no raw/live/timing/physical. [Scope](dev/README.md#offline-frame-evidence-binding).

- [x] Pure transactional word deletion: existing Unicode17 default word/EGC intersection and shared exact splice planner, explicit backward/forward adjacent segment or exact existing selection, no speculative selection mutation, exact app acknowledgement/abort and directional history. Actual new3 and affected23 each Source/WBC/native, including mixed Han/Latin/combining/ZWJ emoji and Prepend intersection, stale/IME/cap/edge controls. No dictionary/key mapping/physical input or core changes. [Scope](input/UnicodeWord.md#egc-safe-logical-editing).

- [x] Pure bound word navigation/deletion dispatch: same fresh internal text observation slot and existing document/sequence/serial binding as primary shortcuts, explicit Ctrl or Alt, logical adjacent word boundary and Shift extend, exact existing delete transaction and ack/abort. Edge/unprepared/cap consumed observation but not serial, success move or plan consumes serial; no repeats/stale/IME/OS mapping/dictionary/bidi/physical. Actual new3 and affected34 each Source/WBC/native. [Scope](input/KeyboardReducer.md#pure-bound-word-commands).

- [x] Explicit trusted logical-primary adapter mode: positive current layout revision + existing verified drain, fresh actual letter HID stamp/usage and closed A/Y/Z/Other token, same primary chord/binding/one-shot/ack, no positional fallback while logical armed. Correctly bound Other/unmatched retires event but not serial; synthetic QWERTY/AZERTY, stale/mode/IME/reset/repeat and word/old positional regressions. Actual new3 and prior33 each Source/WBC/native. WGIE/game HID unchanged, no OS mapping/auth/physical. [Scope](input/KeyboardReducer.md#explicit-logical-primary-adapter-mode).

- [x] Caller-measured monotone LTR visual geometry: complete exact EGC row/stop map and strict layout highwater, full bounds/coverage preflight before detached allocation, binary nearest caret hit with wrap affinity and recomputed apply, caller-width caret rect and row-intersection directional selection rectangles page32. Actual new3+prior32 each Source/WBC/native, mixed Unicode/zero advance/tie/clamp/detach/reflow/IME/pending and tiny33-row paging. No shaping/bidi/font/physical/core claim. [Scope](input/UnicodeSelection.md#caller-measured-visual-text-geometry-monotone-ltr).

- [x] Bound measured visual pointer selection: actual fresh internal WGIE button1/move/release/cancel, trusted app capture/session and already armed focused target, exact document/layout/anchor/caret and shared highwater, Shift-click/forward/reverse across wrap, gap/up/capture loss/reflow/IME/key/retarget/reset/drop cancellation with no rollback/replay. Actual new3+prior44 each Source/WBC/native. No physical/system capture, OS authentication, renderer/shaping/bidi/core. [Scope](input/UnicodeSelection.md#bound-visual-pointer-selection).

- [x] Read-only IME composition projection: exact active old document/map/serial, original and virtual composition/selection UTF8+UTF16 scalar ranges, detached projected string, bounded temporary and exact output allocation preflight, no history/selection mutation; existing cancel/ack/abort/undo retained. Actual new3+prior45 each Source/WBC/native, mixed Han/emoji/combining/empty/reverse selection and cap/stale/pending. No candidate geometry/native provider/shaping/physical/core. [Scope](input/UnicodeSelection.md#read-only-ime-composition-projection).

- [x] Pure committed selection copy/cut: detached bounded nonempty exact EGC text and directional owner/revision/segmentation byte+UTF16 range; trusted app copy-ack exact payload and current selection recheck before shared PlanSplice, existing CompleteEdit/AbortPlan/undo, no mutation on pending/IME/stale/cap/wrong payload. Actual new3+prior48 each Source/WBC/native, reverse Han/ZWJ/combining exact and paste existing Replace. No OS clipboard/shortcut/physical/provider authentication/core. [Scope](input/UnicodeSelection.md#pure-committed-selection-copy-and-cut).

- [x] Measured visual vertical motion and row edge: existing immutable LTR geometry, explicit source row/wrap affinity and actual EGC caret, caller-carried preferred Q8 X, safe row clamp and nearest tie/duplicate stop, directional extension, measured row endpoint, zero-delta refusal/same-row no mutation, stale/reflow/IME/pending. Actual new3+prior51 each Source/WBC/native, tiny mixed wide-short-wide/reverse and huge clamped delta; original hard-line/hit/selection preserved. No keyboard dispatch/shaping/bidi/system/physical/core. [Scope](input/UnicodeSelection.md#measured-visual-vertical-navigation-and-row-edge).

- [x] Pure bounded atomic batch edit: 1–64 sorted disjoint original EGC ranges and exact expected UTF8 old text/replacement, owner/revision/seg/serial and complete preflight/caps, stitch sole smallest enclosing splice preserving untouched middle. Existing pending/ack/abort/history and final EGC seam caret/directional undo, late invalid no partial effects. Actual new3+prior54 each Source/WBC/native, tiny mixed Han/emoji/combining/touching and duplicate/cap/IME/pending/undo. No file edits/system/provider/core. [Scope](input/UnicodeSelection.md#bounded-atomic-multi-range-edit).

- [x] Bounded pure literal document search: exact committed owner/rev/seg and EGC cursor, ≤4096 UTF8 needle, 1..1MiB candidate-start budget+needle-1 lookahead, KMP prefix with both EGC endpoints and rejected-interior fallback, accepted nonoverlap, ≤32 detached UTF8/UTF16 spans and strictly advancing cursor or EOF. Actual new3+prior57 each Source/WBC/native, tiny mixed Han/ZWJ/combining/prepend/overlap/page/EOF/caps/stale/IME/pending and separate existing batch revalidation. No regex/normalization/raw echo/files/system/core. [Scope](input/UnicodeSelection.md#bounded-literal-search-and-exact-egc-pages).

- [x] Pure committed document coordinates/pages: exact owned byte/UTF16/ordinal EGC lookup, optional already prepared CR/LF/CRLF hard line no hidden build, explicit requested bounded whole EGC page ≤64KiB/256 with maximal prefix, exact detached endpoints/next, oversized required bytes and no advance. Actual new3+prior60 each Source/WBC/native, tiny mixed Han/emoji/combining/CRLF/empty/EOF/stale/IME/pending. No hidden text, file/system/physical/core or mutation. [Scope](input/UnicodeSelection.md#exact-document-inspection-and-bounded-text-pages).

- [x] Pure composition clause styles: exact existing active owned rev/seg/serial and full trusted Raw/Converted/Target scalar partition, zero iff empty otherwise 1–64, bounded preedit/preview extent and one UTF16 pass, detached local/projected byte+UTF16 ranges, independent composing selection, no echo/mutation or WGIE change. Actual new3+prior63 each Source/WBC/native, mixed reversed Han/emoji/combining/caps/gap/overlap/stale/empty/cancel/commit/undo. No native provider/candidate window/system/physical/core. [Scope](input/UnicodeSelection.md#explicit-composition-clause-style-projection).
