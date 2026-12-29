---
name: wang-gui
description: Build or extend native Wang GPU interfaces, editor panels, virtual tree rows, docking, timelines and captured splitters with the wang-gui package. Use for Wang-native UI composition and scoped GUI verification; not for web UI or other host toolkits.
---

# Wang GUI

Use the public package entry (`import gui;`). Pin an exact reviewed Git commit in the consumer `wang.lock`; current canonical `const`/`var` and PascalCase annotations need a compatible Wang compiler. See [README](../../../README.md) and [component contracts](../../../docs/components.md) for exact argument types and bounds. Do not use a private native host module to bypass the package entry or add a C/C++/Rust/JS host bridge.

## Compose an editor

- Per window: `window_backend` or `window`, `poll`, process input, `begin` → draw → `present`, `shutdown`. `origin`, `clip`, `push_view`/`pop_view` apply physical pixel transforms; hits are clipped, topmost registration wins. Keep one balanced frame and view stack.
- GPU glass: `glass_material` samples actual underlying GPU content once per frame. Draw all content before first material, then floating controls; do not stack glass. Return false on unsupported/invalid host; use explicit solid reduced-transparency fallback. See material bounds in component docs. Metal and CGL tested, not a native Apple/iOS API.
- Transparent text over sampled material: `label_mask_sized` blends cached glyph coverage on Metal/GL; false means use readable opaque label fallback. Use `alpha_box` for a local contrast scrim, not a second scene snapshot. No native DX12 glyph-mask claim.
- Dense chrome: `label_sized`, `button_sized`, `draw_icon` provide compact text/buttons and asset-free geometric icons; standard `label`/`button` defaults remain available. Text sizing scales the existing raster; do not claim new text shaping/IME functionality.
- Hierarchy: keep a `gui.TreeControl` in a session field via `tree_control()`. Pass `.model` to `tree_add`, `tree_prepare`, `tree_expand`, `tree_select`, `tree_window`, `tree_row`, `tree_draw`. Stable string IDs survive filter/collapse/rebuild; do not save row indexes across projection changes. `tree_draw` emits exact `prefix+"row/"+id` / `prefix+"toggle/"+id` hits; app owns dispatch and selection.
- Timeline: `timeline_axis`, `timeline_view`, `timeline_pixel`, `timeline_unit`, `timeline_zoom`, `timeline_pan`, `timeline_ticks`, `timeline_snap`, `timeline_ruler` use caller-selected integer units. The app owns keyframes and playback.
- Splitter: `splitter_create`, `splitter_draw`, `splitter_begin`, `splitter_update`, `splitter_cancel`. Begin only on matching primary-down and actual focused native window. `pointer_focused` is read-only. Process update before shutdown; rollback on lost focus/grab or Escape, commit delivered release coordinate. Never simulate focus in application code.
- Layout: use `tracks_axis`, `rows_uniform`/`rows_variable`, viewport scroll handles, `dock_*`, `events_*`, `cache_*`, `text_*` for their respective geometry/state. Preserve stable IDs and owner methods; do not return borrowed class/list elements across edits or frames.

## Verify narrowly

Run the affected test file in VM and native from the repository root with PowerShell 7. The resolver requires current syntax support and uses the user-wide Wang on PATH by default. An explicit `-WangExe` takes precedence over `WANG_EXE`. Invalid pins stop the check.

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w test tests/TreeRows.test.wang -j 1 --strict
& $w test tests/TreeRows.test.wang --native -j 1 --strict
& $w test tests/source.test.wang -j 1 --strict
& $w test tests/source.test.wang --native -j 1 --strict
```

Use `wang check` on the actual named package consumer with ownership enabled. The standalone whole GUI ownership remediation and platform sign-off are separate from a clean pure module or focused test. For rendering changes, build the corresponding `*Gpu.wang` probe with `build-bin --backend native --no-plugins`, run Metal/CGL (Mac) or an available real host, and assert actual pixel readback. Use an owned temporary working directory and relative capture file for native FS scope; clean only your artifacts. Unfocused runners can validate geometry/refusal, not physical focus/drag. No full regression or external push unless the user-specified stage requires it.

## Opt-in Dev agent loopback

For a separate Dev entry only, use the independent `dev/` Git subpackage documented in `dev/README.md`, not normal `gui`. The launcher owns private per-instance token/session root; never echo/pass token in argv. Publish actual clipped visible hits after draw/present and bounded semantic context, require current frame fingerprint and per-ID ordinal when ambiguous, route only explicit application actions, fixed owned capture path, and flush scoped close. Run the external `dev/tests/VerifyProtocol.py` against the packaged native fixture; the app separately verifies real packaged Dev and Release with no inspector import/listener in Release. No arbitrary eval, public listener or physical input claim.

### CLI-driven Dev packaging

Use [the version-pinned Dev/Release wrapper](../../../dev/README.md#version-pinned-dev--release-tool) for native POSIX development and the verified Windows x64 NTFS owner/job host adapter. Separate app manifests/locks/entrypoints; explicit compiler SHA and source roots. Launch `gui_dev.py dev` in foreground, inspect actual controls, and send `action`/`capture` only against exact generation, frame, and fingerprint. Complete an Agent edit batch then call `rebuild`: failed candidate keeps prior running app; successful candidate must be ready before replacing it. `logs` is bounded redacted memory-only diagnostics; `stop` owns exact child cleanup. Copy wanted capture before stop. Release `build` independently retains no inspector; Windows native DACL/job/headless launch is proven; full current-compiler Windows build/rebuild/Release and physical input remain separate. Do not assume state-preserving HMR. Run the scoped actual consumer `dev/tests/VerifyDevTool.py` for wrapper changes.

For lower token use, Dev publishes optional `PublishSemanticContext` metadata keyed by exact ID and ordinal (roles, labels, state, activation capability). `query` takes exact ID/role, `limit` 1–128, `offset`; later pages must pass current frame/fingerprint and stop at `nextOffset=-1`. Disabled/readonly/busy controls cannot activate. No arbitrary evaluation, text injection or OS accessibility claim.

`PublishTreeContext` takes optional exact `SemanticLink` parent pairs. Use `children` to read bounded roots or one parent node’s direct children (exact ordinal if duplicate), page with the same frame fingerprint. No recursive tree dump or inferred OS accessibility; publish only app-owned visible geometry and explicit semantic links. Invalid duplicate/cyclic/unknown links refuse publication.

For typed Dev mutations opt in exact `SemanticCapability` via `PublishActionContext`: `set-text` only non-sensitive single-line textfield with max bytes, `toggle` only checkbox with checked/unchecked state. Dispatch returned `Request.Operation` explicitly and use `Value` only for bounded text, then redraw and publish; never treat text as command/path, echo secrets, or auto-replay stale actions.

`PublishNumericContext` optionally declares exact safe integer slider bounds/step/current via `SemanticNumeric`; send `set-value` with a JSON integer and dispatch `Request.NumericValue` only to that opted control. Refuse float/string/off-step values and stale frames; no arbitrary pointer movement.

Supervisor CLI: `python3 scripts/gui_dev.py query|children --output-root ... --id ... --role ... --limit 16`; use returned generation/frame/fingerprint with `--offset` for continuation. `action --action set-text --value <non-sensitive text>`, `toggle` no value, `set-value --value <exact integer>` require current stamp and advertised capability. No token arguments, no arbitrary eval, no replay. Run `dev/tests/VerifySemanticTool.py` with exact reviewed GUI commit and compiler for actual headless native packaged command proof.

Verified capture: opt in before first frame, check `CaptureCurrent()` and `CaptureNameAvailable()` around actual native GPU draw/readback. Use stable publication only when byte-identical semantic state is valid and the app confirms actual visual state; changed redraw refuses old request. `ReplyCapture` sends exact bounded private BMP receipt, never a client path; generic success forbidden in verified mode.

Use supervisor `capture --verified` for exact app-confirmed frame+fingerprint and bounded BMP receipt. It streams actual private file SHA-256 after header/size/path, owner/ACL and single-link validation; rejects hardlinks, symlinks/reparse points and changed identity. A legacy capture is explicitly unverified; do not treat it as requested-frame evidence. `dev/tests/VerifyCaptureTool.py` exercises two real native offscreen GPU packages without visible windows.

Logical keyboard accessibility: opt `SemanticCapability` `focus` and `focus-navigation` (MaxBytes=0) only for actual eligible controls, navigation on the current focused control. Dispatch `focus`, `focus-next` or `focus-previous` through the app-owned event router (`gui.events_focus/tab`), respect modal/disabled scope, redraw/publish focused state. No OS keyboard injection or OS accessibility claim. Readonly fields may focus but cannot accept typed edits.

Agent CLI logical focus: `action --action focus` on an advertised control; refresh current stamp, then `focus-next`/`focus-previous` on the currently focused navigation control. No coordinates/value or OS key injection. Use verified capture to confirm actual app focus ring when available; `dev/tests/VerifyFocusTool.py` proves native packaged local-router path.

Stable publication validates complete input first, then compares the exact ordered typed snapshot before serializing; do not replace with a hash-only shortcut. Use `dev/tests/SemanticPerfProbe.wang` for bounded 128/1024/4096 RAM-only native measurements. Unchanged valid snapshot can preserve stamp, but mutation/invalid publish and changed visual context require new frame.

- For bounded native no-desktop synthetic rendering, call `gui.offscreen_supported(w,h,backend)` then `gui.offscreen(w,h,"metal"|"d3d12")` (max 2048×1536 and 2,097,152 pixels), `gui.poll` (no OS event reads), normal drawing/hits, `gui.capture_next(view,ownedRelativeFile)` / `gui.present`, `gui.shutdown`. Exact no-window native tests are `tests/GuiOffscreenProbe.wang`; actual Mac and Windows readback proved, no physical input or alternate unsupported renderer claim. Preserve normal window defaults and app-specific Dev authentication.

- Linux x64 headless transport verification is independent of GPU/visible rendering: native `dev/tests/DevProtocolProbe.wang` and separate `LinuxHeadlessProtocolClient.wang` plus exact app-mode Release/Dev binaries, `dev/tests/VerifyLinuxHeadless.sh` in cached isolated x64 Kiri, no network/pull and bounded scratch. Actual transport/argument boundary pass does not establish Linux GLX/X11 rendering; unsupported GPU-only Linux mode must refuse explicitly.

- Dev protocol `query-batch` is read-only on one exact authenticated frame/fingerprint: 1–16 exact query/children selectors, per selector 1–32, aggregate 128 rows/64 KiB wire. Each result preserves original index and explicit ambiguity/truncation/continuation; no context/action/replay. Resolve ambiguous parent ordinal explicitly, continue only on current stamp. Actual native M4 323-control dual-process budget, refusal and isolation gate passed.

- Agent CLI batching: `python3 scripts/gui_dev.py query-batch --output-root ROOT --generation GEN --frame FRAME --fingerprint HASH --selectors '[{"op":"query","role":"tab","limit":8}]'`. Use exact current stamp, at most16 bounded read-only selectors, handle per-item `truncated`/`budgetLimited`/`nextOffset` and explicit ambiguity; never replay as an action or fall back to full context. Host independently verifies ordered receipt/caps, actual two native packages and old single-query/action compatibility verified.

- For large asset-browser grids, `grid_layout` computes responsive row-major count/columns/extent and query `[First,End)` / admitted `[Start,Stop)` with visible-priority budget; enumerate only admitted visible `grid_cell`s and explicitly register caller-owned stable domain ID using `grid_register` after clip. `grid_hit_index` rejects gaps/padding/partial tail/truncated cells, `grid_reveal_offset` / `grid_anchor_offset` preserve selection/anchor. No actual item/model allocation even at 2^30 logical items. Actual Metal/DX12 1B logical 320×200 32 admitted/25 hits proof, focused VM/native5/5. No implicit filesystem enumeration, texture cache or physical input claim.

- Use `gui.SelectionControl.Model` for virtual asset grid/tree multi-selection: explicit immutable model order revision, stable caller anchor/focus IDs, select all one sparse interval, replace/toggle/range/add/subtract; exact `selection_contains` for visible controls, bounded pages. Preserve same ordered prefix via `selection_resize_prefix`; reorder only with complete caller identity remap ≤4096 or canonical compact mapped spans + explicit removed count. Never reuse positional indices under new revision or enumerate a billion IDs; caps/mismatches fail without change. Actual M4 native no-window inspector verified selected metadata/action/receipt and before/after pixels on billion logical domain, 25 visible hits, strict VM/native6/6.

- Read-only stable asset browser `gui.AssetBrowserControl`: canonical Fs GUID page ≤4096, exact manifest/projected view revision, `asset_browser_resolve` and `asset_browser_refactor_guard(guid,manifest,expectedNormalizedKey)`, `asset_browser_replace` whole caller manifest with exact old/new revisions, filter/reflow `asset_browser_row` and `asset_browser_grid_register` derive `asset:<canonical-guid>`. Asset GUID is not attachment ID/display position/path; shared refs may resolve one atlas. App owns persistent mapping/file refactor and global uniqueness, never scan arbitrary directories or assume model writes. Actual tiny native Metal moved atlas and two attachment refs retained same Agent identity/readback, stale guard/capture refused; strict VM/native4/4.
- Asset refactor: `asset_browser_plan_rename` exact immutable GUID/old key/new member + independent manifest/binding revisions and complete bounded stable attachment-ID list; `asset_browser_validate_rename` recomputes exact ordered affected receipt, `asset_browser_preflight_rename` adds advisory non-followed source/destination metadata checks. Empty code means preflight passed, never authorization/atomicity; do not use overwriting `fs.rename` as an exclusive move. App owns full cross-page references and persistence/rollback; no file operations by GUI.
- `gui.alpha_tri(v,x0,y0,x1,y1,x2,y2,rgb,opacity)` straight-alpha solid triangle, 24-bit RGB and 0…255 opacity, current origin/clip, bounded coordinates, zero no-op. Existing opaque `tri` unchanged. Actual M4 Metal/CGL and Windows x64 DX12 offscreen overlap/clip readback; no physical window/input claim. Use for RGBA slot-tinted untextured geometry; texture tint remains its distinct API.
