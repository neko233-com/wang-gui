# Wang GUI acceptance plan

Track independent implementation, native evidence and platform boundaries. A screenshot is not physical input proof, a cross-link is not execution, and a scoped fixture is not a full application acceptance.

## Current implementation and local acceptance

- [x] Compact controls, original vector icons, transparent text coverage, sampled blurred/lens/rim GPU materials and explicit reduced-transparency fallback. Real M4 Metal/CGL identical bounded snapshot count; no system Apple material claim.
- [x] Reusable timeline axis, splitter capture/release reducer, virtual rows and tree projection (depth 512); dock generational handles, transactional restore and iterative layout.
- [x] Native PNG opaque/partial-alpha/transparent rigid and projective color parity on M4 Metal/CGL; CGL straight alpha, Metal premultiplied BGRA.
- [x] Full GUI standalone strict ownership: 592 initial diagnostics have been removed in scoped owner-receiver stages, no suppressions. `wang check src/gui.wang` 16 modules, 1065 functions, 57 structs, zero ownership diagnostics. Existing function APIs retained.
- [x] One integrated 85/85 source VM and 85/85 native semantic test suite, 22 files, zero skips/unsupported. Prior stale projective tests reproduced against previous exact source; fixture now provides matching nonnull allocated owner identity solely on transparent no-driver path, and rejects null/foreign owners.
- [x] Actual M4 Metal+CGL 640px probes: compact icons20, splitter native-unfocused fail-closed, glass one snapshot/647 lens pixels, glyph mask cached once/562-563-562 changed pixels, PNG rigid+mesh exact RGB/alpha. Native Metal 1920×953 widget capture 494 glyph pixels using packaged public font; CGL shader compile/error/link/uniform `#3366cc` and release/System font lifecycle passed. Dock CGL 1360×840 readback passed prior stage.
- [x] Isolated Linux x86_64 static native `tests/GuiHeadlessContract.wang` actual Kiri execution on existing local image, no network, bounded memory/CPU; identity/clip/hit/search/dock/projective owner checks. No Linux GL display evidence from this run. Windows x64 PE cross-link same source verified; no Windows runtime evidence from that link.
- [x] Separate Dev-only `dev/` subpackage, bounded local loopback semantic inspect/action/capture/close; strict source and actual two-process native headless external client gate passed, with auth/instance, stale frame, duplicate ordinal, bounds/topmost, timeout and clean close. Normal GUI root has no Dev import.

## Remaining final gates

- [x] External packaged Dev/Release supervisor: copied OpenSpine native Mac arm64 actual gate passed atomic candidate, failed rebuild retaining running old generation, fresh independent token/run on successful restart, stale generation refusal, GPU BMP capture, exact owned process cleanup, separate Release inspector/argument rejection. [Receipt and bounds](dev/README.md#candidate-safety-and-resource-limits). Windows DACL and process supervision remain unverified and fail closed.
- [ ] Final consumer pin coherence (GUI/style/OpenSpine), actual OpenSpine texture/render/material/Dev integration, packaged Release opens/saves with no inspector listener or debug flag. Keep exact previously verified pins until the new frozen gate is ready.
- [ ] Actual final-source Windows x64 native display/input/texture/material support and fallback proof (not PE cross-link). Linux x64 GLX final-source display if suitable owned X server available; headless acceptance is a separate passed lane, not physical GPU.
- [ ] Physical focus, pointer/grab/release and accessibility/user input where actual environment permits; fail-closed when focus unavailable. No fake physical acceptance.
- [ ] Wider platform support (mobile and unsupported native materials) remains explicitly bounded; avoid claiming platform/API compatibility without execution.

Run bounded local incremental checks during changes; one frozen integrated gate after the feature set closes, no GitHub Actions dependency and no synthetic giant data. Clean only owned temporary probe distributions and terminate only their child processes.
