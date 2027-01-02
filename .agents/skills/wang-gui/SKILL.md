---
name: wang-gui
description: Build or extend native Wang GPU interfaces, editor panels, virtual tree rows, docking, timelines and captured splitters with the wang-gui package. Use for Wang-native UI composition and scoped GUI verification; not for web UI or other host toolkits.
---

# Wang GUI

Follow root AGENTS.md: normal check/build/test/CI explicit CWANG=0. All official optional Wang modules eventually stock0, mode1 only explicit user-supplied foreign C ABI/external provider. Current raw host and system text raster are transition evidence; no silent hosted fallback or native widget appearance. For pure paint use same-repo typed drawlist subpackage and [WGDL contract](../../../drawlist/README.md); root gui.PaintControl wraps single source. Packet equality is not actual GPU/pixel/input acceptance. SystemNative file picker is explicit optional typed OS service with recoverable Unsupported, WangSelfDrawn separate; no silent fallback.

Use the public package entry (`import gui;`). For the v0.7.0 release, declare `gui = { git = "https://github.com/neko233-com/wang-gui", tag = "v0.7.0" }` under `[dependencies]`. Run `wang get --update .` for an upgrade, review the exact commits in `wang.lock`, and keep both files together for rollback. Use `wang get .` for the locked installation. Wang 1.0.10 supports the package syntax (`const`/`var`, `@Version`, `@Test`). See [README](../../../README.md) and [component contracts](../../../docs/components.md) for exact argument types and bounds. Do not use a private native host module to bypass the package entry or add a C/C++/Rust/JS host bridge.

## Compose an editor

- For a native backend, call `gui.window_backend(title,w,h,false,"metal")` on macOS arm64 or `gui.window_backend(title,w,h,false,"d3d12")` on Windows x64. `gui.window` uses the platform OpenGL compatibility host. Unsupported explicit requests fail. See [platform coverage](../../../docs/platforms.md) for historical device evidence.
- Per window: `window_backend` or `window`, `poll`, process input, `begin` → draw → `present`, `shutdown`. `origin`, `clip`, `push_view`/`pop_view` apply physical pixel transforms; hits are clipped, topmost registration wins. Keep one balanced frame and view stack.
- GPU glass: `glass_material` samples actual underlying GPU content once per frame. Draw all content before first material, then floating controls; do not stack glass. Return false on unsupported/invalid host; use explicit solid reduced-transparency fallback. See material bounds in component docs. Metal and CGL tested, not a native Apple/iOS API.
- Transparent text over sampled material: `label_mask_sized` blends cached glyph coverage on Metal/GL; false means use readable opaque label fallback. Use `alpha_box` for a local contrast scrim, not a second scene snapshot. No native DX12 glyph-mask claim.
- Dense chrome: `label_sized`, `button_sized`, `draw_icon` provide compact text/buttons and asset-free geometric icons; standard `label`/`button` defaults remain available. Text sizing scales the existing raster; do not claim new text shaping/IME functionality.
- Hierarchy: keep a `gui.TreeControl` in a session field via `tree_control()`. Pass `.model` to `tree_add`, `tree_prepare`, `tree_expand`, `tree_select`, `tree_window`, `tree_row`, `tree_draw`. Stable string IDs survive filter/collapse/rebuild; do not save row indexes across projection changes. `tree_draw` emits exact `prefix+"row/"+id` / `prefix+"toggle/"+id` hits; app owns dispatch and selection.
- Timeline: `timeline_axis`, `timeline_view`, `timeline_pixel`, `timeline_unit`, `timeline_zoom`, `timeline_pan`, `timeline_ticks`, `timeline_snap`, `timeline_ruler` use caller-selected integer units. The app owns keyframes and playback.
- Splitter: `splitter_create`, `splitter_draw`, `splitter_begin`, `splitter_update`, `splitter_cancel`. Begin only on matching primary-down and actual focused native window. `pointer_focused` is read-only. Process update before shutdown; rollback on lost focus/grab or Escape, commit delivered release coordinate. Never simulate focus in application code.
- Layout: use `tracks_axis`, `rows_uniform`/`rows_variable`, viewport scroll handles, `dock_*`, `events_*`, `cache_*`, `text_*` for their respective geometry/state. Preserve stable IDs and owner methods; do not return borrowed class/list elements across edits or frames.

## Checked API reference

Generate the [bilingual checked API reference](../../../docs/api-reference.md) using the explicitly reviewed compiler. Query the ignored local `build/api-reference/search.json` by exact name/ID to avoid broad source reads. Root and Dev entries are separate. Family-curated guidance is not per-signature semantic completion; structural-only entries do not establish a supported workflow.

## Verify narrowly

Run the affected test file in VM and native from the repository root with PowerShell 7. The resolver requires current syntax support and uses the user-wide Wang on PATH by default. An explicit `-WangExe` takes precedence over `WANG_EXE`. Invalid pins stop the check.

```powershell
$w = & ./scripts/resolve-wang.ps1
& $w check src/Gui.wang --ownership
& $w test tests/TreeRows.test.wang -j 1 --strict
& $w test tests/TreeRows.test.wang --native -j 1 --strict
& $w test tests/Source.test.wang -j 1 --strict
& $w test tests/Source.test.wang --native -j 1 --strict
```

The v0.7.0 library entry passed ownership checks on Wang 1.0.10. Also run `wang check <entry> --ownership` in the consuming package. For rendering changes, build the corresponding `*Gpu.wang` probe with `build-bin --backend native --no-plugins`, run Metal/CGL (Mac) or an available real host, and assert actual pixel readback. Use an owned temporary working directory and relative capture file for native FS scope; clean only your artifacts. Unfocused runners can validate geometry/refusal, not physical focus/drag. No full regression or external push unless the user-specified stage requires it.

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

- Read-only stable asset browser `gui.AssetBrowserControl`: canonical Fs GUID page ≤4096, exact manifest/projected view revision, `asset_browser_resolve` and `asset_browser_refactor_guard(browser,guid,manifest,expectedNormalizedKey)`, `asset_browser_replace` whole caller manifest with exact old/new revisions, filter/reflow `asset_browser_row` and `asset_browser_grid_register` derive `asset:<canonical-guid>`. Asset GUID is not attachment ID/display position/path; shared refs may resolve one atlas. App owns persistent mapping/file refactor and global uniqueness, never scan arbitrary directories or assume model writes. Actual tiny native Metal moved atlas and two attachment refs retained same Agent identity/readback, stale guard/capture refused; strict VM/native4/4.
- Asset refactor: `asset_browser_plan_rename` exact immutable GUID/old key/new member + independent manifest/binding revisions and complete bounded stable attachment-ID list; `asset_browser_validate_rename` recomputes exact ordered affected receipt, `asset_browser_preflight_rename` adds advisory non-followed source/destination metadata checks. Empty code means preflight passed, never authorization/atomicity; do not use overwriting `fs.rename` as an exclusive move. App owns full cross-page references and persistence/rollback; no file operations by GUI.
- `gui.alpha_tri(v,x0,y0,x1,y1,x2,y2,rgb,opacity)` straight-alpha solid triangle, 24-bit RGB and 0…255 opacity, current origin/clip, bounded coordinates, zero no-op. Existing opaque `tri` unchanged. Actual M4 Metal/CGL and Windows x64 DX12 offscreen overlap/clip readback; no physical window/input claim. Use for RGBA slot-tinted untextured geometry; texture tint remains its distinct API.
- `gui.AssetDragControl` / `asset_drag_begin/move/hover/release/consume/cancel`: one bounded stable GUID gesture (1…128 canonical IDs, ≤64KiB aggregate keys), same app-owned Event router, strictly increasing session, exact source domain/manifest/keys and last admitted target stable ID/kind/revision/copy-move-link. Release creates pending receipt only; consume revalidates exact current state once, stale/denied same-session cannot replay, cancel never steals unrelated capture. App owns actual input/capture/focus/policy, durable application mutation/undo, no file operation by GUI. Pure VM/native5/5 and actual native M4 offscreen external Dev semantic/filter/reflow/pending/verified capture/replay proof.
- `gui.NumericPropertySnapshot` / `gui.NumericPropertyControl`: exact fixed-point selected IDs/values/context/property/revision/grid; ≤128 IDs, units ±10^12. Mixed summary never exposes a meaningful scalar; row stable property ID. Begin increasing session, set absolute or common relative delta, scrub with bounded normalized pixels/focus/capture and one shared clamped delta; stage pending only, consume exact snapshot once with before/after receipt; no-op/cancel/stale/denied never mutate app. Caller owns fixed-point formatting, actual model transaction/Undo and stable semantic ID. For Dev mixed fields expose separate explicitly named typed set-all draft rather than inventing current scalar; uniform can use existing SemanticNumeric. Actual M4 no-window external typed semantic/pixel/cancel/one-shot proof and VM/native5/5.
- `gui.CommandCatalogSnapshot`/`CommandSpec`/`CommandControl`: bounded immutable ≤4096 commands/≤1MiB input text, stable IDs/label/category, explicit ordered active scopes (no implicit global). Normalize one local chord Ctrl/Alt/Shift/Meta and explicit platform Primary; same-scope alias conflicts refuse; disabled local shadows global, no fallback. `command_search` AND ranked pages≤64; `command_palette_row` stable `command:<id>` hit, disabled visual no hit. `command_prepare_palette/shortcut` then `command_consume` exact context/catalog/scope/record/chord receipt once; app owns allowlisted dispatch/side effects, never OS hotkey injection/eval/callback. Actual M4 external Dev typed search, disabled/stale semantic and native selected pixels, VM/native5/5.

- File picker: use typed picker subpkg or gui.PickerControl over complete owned one-directory authorized snapshot, exact revisions; row IDs stable lexical SHA, not persistent GUID. Select explicit WangSelfDrawn or SystemNative, recoverable cancel/unsupported/denied/error; Save existing separate review, never infer write/delete authority. Future SystemNative permission lease bound exact selection/access, explicitly close/revoke; persistent bookmark only separate authorization. Do not run real system modal in automated checks; no recursive FsWalk as directory listing substitute.

- Installed PC app updater uses independent typed updater subpkg exact installer manifest/plan lock; no duplicate signature verifier or caller-verified boolean. Manual check default, explicit preference but effective auto-apply false, AOT restart-only signed replacement, WBC metadata compatibility not trust, Stage/Apply disabled. Agent actions exact semantic fingerprint/revision; review/preview/cancel only, never download/install or patch loaded code. Actual crypto/installer/native UI and platform receipt distinct gates.

- Own font: exact existing OFL NotoSansSC pinned block digests (≤256KiB held windows), explicit open/close, own scalar metrics/unhinted simple glyph alpha; reject composite/complex shaping rather than use system fallback. AlphaMask/paint_own_glyph small bounded nonoverlapping horizontal WGDL runs, not texture atlas or complete software frame. Typed atlas/GPU pixel gates remain separate.
- Own font line layout: `own_font_layout` / `Face.LayoutScalars(text,maxWidthUnits,kerning)` exact units, ≤256 scalars/1024 bytes, ASCII/basic CJK, LF + greedy scalar breaks, per-line widths/baseline positions, explicit optional pinned GPOS horizontal xAdvance pairs. Existing MeasureScalars unkerned; no general shaping, composites, bidi, word wrap or fallback. Actual Apple stock0 VM/native parity. Call exact Close. The previously fixed-slot blocked pure updater native dry-run now passes under scalable stock0 compiler4cbf3d6f (native5/5); actual signed install/provider/GPU gates remain separate.
- Typed GPU surface initial profile: drawlist `PlanOffscreenSurface`/`PrepareSurfaceFrame`/`SurfaceReadbackAllowed`/`InspectOpaqueReadback` are advisory pure shape checks only. Explicit backend Metal1/D3D12hardware2/reservedOpenGL3/D3D12WARP4, mode0 offscreen, max8MiB exact top-left RGBA8; no raw Ptr or implicit fallback. Native compiler-owned provider independently validates, owns generation handles, publishes complete GPU frame and releases resources. Exact tiny actual readback gate/negative expectations in `drawlist/SurfaceProviderV1.md`; pure tests are not GPU evidence.
- Actual typed GPU `surface` package: `OpenOffscreen(w:int32,h:int32,backend:int32)` backend1 Metal stock0 Apple AOT, `Submit(session,ownedWGDL)` / `Readback(session,maxBytes)` / `Close(session)` return Result, explicit owner close. VM/WBC Unsupported, other backend/target unavailable; no fallback/raw pointer. `OwnGlyphGpu` actual native all mask pixels match owned OFL Noto A/中 WGDL within ±1, no physical or full visible UI claim. Use independently typed `surface`, `drawlist`, `font` exact reviewed same-origin commits; don't import legacy root for stock0 until window/input/texture transition complete.
- Texture WGDL/v2 pure builder: `PrepareTextureUpload` bounded copied top-left straight RGBA8, `CreateTextureFrame` mixed ordered `AppendPaint` balanced v1 layer/root clip and `TextureTriangle` Q8 XY/Q16 UV, `TextureRectangle` integer pixels, explicit sampler 0 nearest/1 premultiplied-linear. Exact positive opaque handle shape only (native validates generation/parent/owner), separate semantic hits and `PacketV2`/`InspectPacketV2`/`PrepareSurfaceFrameV2`; v1 remains exact/rejects v2. Actual typed Apple Metal native v2 core2687a4bb; `surface.UploadTexture(session,w,h,rgba)` returns owned TextureSession and `CloseTexture(session,texture)` retires matching native generation on success. Pure tests3/3 and actual native crop/alpha/foreign/stale receipts; never fallback. See `drawlist/TextureProviderV2.md`.
- Independent pure `atlas`: canonical unique stable ASCII IDs, bounded merge-sort shelf, ≤8 pages/≤8MiB each/32MiB aggregate, explicit `BuildAtlas`, `MaterializePage` exact selected page payloads + edge extrusion, `TileUVs` Q16 bulk. `MakeGlyphTile` and actual own compressed RGBA8 `DecodePngTile` with optional SHA/input/output/work cap; `ReadPngTile` one authorized path, no automatic filesystem scan or system decoder. Actual focused VM/native3/3 incl tiny real PNG; no GPU/file-read/real glyph page proof yet.
- Future sampled material v3 design `drawlist/MaterialProviderV3.md`: real immutable GPU backdrop once per frame, rounded SDF/blur/refraction/tint/rim, bounded panes/area and reduced-transparency explicitly solid. Actual isolated maintainer Metal 64×32 proof, NOT integrated Wang v3, not iOS fidelity. Do not use v2 reserved bytes or pretend solid tint is sampled glass; integrate actual typed texture first.
- Pure v3 `CreateMaterialFrame`/`AppendTextureLayer`/`AppendPaint`/`Glass`/`PacketV3` and separate `InspectPacketV3`/`PrepareSurfaceFrameV3` validate exact preserved original rect + clip/rounded blur/refraction/rim/≤8 panes and aggregate≤2 surface areas. Reject v3 in v1/v2, no native v3 provider yet, pure VM/native2/2 + exact v2 compatibility. Canonical gradient fixture `drawlist/examples/MaterialProtocolProbe.wang` is for future actual typed GPU gate, not isolated shader proof.

- Window input: typed Git subdir `input`, `Decode(raw,expectedSurface,expectedSequence,previousTimeMicros)`, `CreateCursor(handle).Accept(raw)`, exact `AcknowledgeReset(sequence)` after application cancels capture/drag/focus/preedit/pressed keys. WGIE/1 ≤64 events/16KiB UTF8, ordered monotonic, Q8 backing coordinates, resize logical/backing distinct, physical key vs commit/preedit separate. Pure encoder observation fixtures only; no OS injection or native window/IME claim yet. Actual stock0 VM/native4/4, canonical119ec001….
- Backend hard requirements: Windows hardware D3D12, explicit WARP when available, independent pure CPU renderer for GPU-less computer. App chooses explicit backend or permits `Auto` with visible chosen backend/reason; do not silently switch. All stock0 canonical WGDL v1/v2/v3/RGBA/clip/alpha contracts; each native capability needs actual evidence. Current typed Apple Metal v1/v2 and pure independent CPU v1 actual; Windows stock0/WARP and CPU v3/high-DPI tiles pending.
- Crisp text gate: high-DPI fractional metrics, hinted small-size grayscale glyph and bounded cache/atlas batching, fallback/shaping/kerning/UTF8 CJK; transparent or rotated surfaces use grayscale coverage, no guessed LCD order. Existing own unhinted Noto and GPOS pair metrics partial; real tiny licensed test and bounded repeat-layout throughput, not fabricated performance.

- CPU-only v1 `paint.CreateCpuSurface(width,height,maxWorkPixels)`, `SubmitV1` empty success code, `Readback(maxBytes)` owned RGBA and `Close`, or `RenderCpuV1` pure result. Clear+clipped bounding work≤16,777,216, ≤8MiB RGBA, exact integer top-left edges/straight-alpha, old frame unchanged on rejection. Actual pure Mac binary no GPU dylib, VM/native4/4, CPU vs real Metal all256 RGBA bytes exact max0. `ChooseBackend(request,available,allowWarp,allowCpu)` advisory explicit policy only, actual open independent. V2 actual below; v3 CPU not yet supported, never silently convert.

- CPU v2 `CreateCpuTextureSurface(w,h,work,ownerId)` unique caller owner namespace, `UploadTexture` exact copied RGBA, `CloseTexture` monotonic local handle and `SubmitV2` canonical full preflight. Max16 live, each8MiB, ≤32MiB per surface; CPU handles are not native GPU handles nor global grants. Actual nearest, premult-linear, tint/clip/alpha, foreign/stale/work failure unchanged, VM/native3/3 and real CPU/Metal all2048 bytes exact max0. High-DPI tiled/v3 material separate pending; no stretching glyphs or implicit backend switch.

- High-DPI CPU `CreateCpuTiledSurface(w,h,tileExtent,perTileWork,frameWork,ownerId)`, `Prepare(packet,expectedActiveRevision)`, `Tile(index,revision)` exact dirty/digest/rect, `Render(index,revision,digest)` owned ≤262KiB RGBA, `CommitPrepared` only after every dirty tile rendered and app presentation acknowledged; `CancelPrepared` preserves active, generation never reused, active/pending texture refs guarded. Actual native 2560×1440 all60 tiles no full buffer, 113.417ms full prepare+render+hash and 0.570ms one dirty render+commit, not sustained FPS. Custom font changes must use exact explicit source/face/DPI/style/fallback immutable atlas generation, invalid candidate leaves old frame, never stretch or silent OS substitute. Native visible/cache optimization and v3 sampled halo separate.

- Own font fractional device API `DevicePpemQuarter`, `DevicePositionFromUnits`, `RasterScalarDevice`, `OpenCachedNotoSansSC`: exact quarter physical ppem and phase, pinned glyph IDs, bounded independent mask copies/FIFO, explicit Close; actual Mac 12 DPI frames. Do not stretch glyph bitmaps. See `font/AGENTS.md`, `font/PLAN.md`: custom font switching, mature hinted shaping/fallback and atomic immutable atlas generations are mandatory distinct gates, not implied by current Noto cache.

- CPU tiled `ConfigureCache(maxEntries,maxBytes)` opt-in ≤32/8MiB (zero default); exact current or byte-proved unchanged committed tile, owned copy, LRU/cancel/retag, `CacheStats`, one reusable ≤262KiB scratch. Direct clipped command bins preserve exact fingerprint. Actual VM/native4/4, 1440p same digest; prepare149µs, render42.130ms (includes owned copy), hash62.829ms, total105.149ms, dirty706µs one synthetic measurement. No sustained OS FPS claim.

- CPU clear/opaque spans existing checked `Simd.Int32x4/Store` four RGBA pixels, scalar tail, no new builtin or ABI. Actual same 1440p tile digest, render-only3.793ms vs42.130ms (11.1× synthetic mostly-clear/opaque), dirty54µs, hash76.363ms, affected VM/native11/11; no complex/sustained OS FPS claim. Existing `binary.copy/copy_rows` overlap-safe SIMD already canonical, don't duplicate.

- CPU single-surface `SubmitV3` actual sampled material: one immutable opaque base before first pane; 3×3 linear blur/radial refraction/tint/rim, 36 taps per clipped bbox + one ≤8MiB snapshot work/cap. Exact canonical64×32 packet, pure VM/native identicale70d96b7…, 1104 changed inside mask, immutable overlap actual3/3. Explicit solid reduced transparency no material copy; reject unsupported/overbudget rather than silently flatten. Tiled halo actual below; typed GPU v3 still pending, no iOS parity claim.

- CPU tiled v3 material uses immutable global pre-first-pane base reconstructed into 17px bounded halo (12 blur+4 refraction+1 bilinear), exact halo-record fingerprint+bytes dirty dependencies, no whole frame. `Tile.HasMaterial/HaloWidth/HaloHeight/HaloWork`, `CacheStats.BackdropScratchBytes`. Actual 1440p60 tiles, four material tiles, 320 pane RGBA all exact vs small translated CPU, halo336,400B/output262,144B, sparse one pass15.358ms inc comparison/hash, no visible/complex FPS claim. Outside-neighbor change truly dirties sampled tile; reduced solid zero halo, overbudget refuse.

- `paint.FontSelectionKey`/`GlyphAtlasKey` raw verified font content/face/physical ppemQ/hint/style/variation/fallback + glyphID/quarter phase; `TextureFrame.AppendGlyphAtlas` exact page placement and physical mask size, no stretch, bounded whole preflight and backend-independent atlas generation digest. Actual stock0 Noto100/125/150/200%, 320×80 CPU atlas exact direct grayscale spans and actual Metal all RGBA max0, tiled exact; seven glyphs14 ordered triangles one immutable page, four generations switch, invalid face key leaves old active/ref and release only after new commit. Native3c7aea88, VM/native2/2 generic. Not arbitrary custom font/hint/full shaping or one GPU draw call; future provider same identities.

- Scoped stock0 Windows current v1 only: exact typed nested `surface/v1` ordinary handle/Result `OpenOffscreen/Submit/Readback/Close`, no texture capability import; Apple `surface` parent composes same four checked native calls and retains class convenience. Current Win provider runtime helper class/cancel/Result exports gap, not language restriction. Actual HW2/WARP4 v1 combined crosslink57034B PE5a98e92a, no physical typed execution; Apple v2 real regression. `BackendSupportsFrame`/`ChooseBackendForFrame` static implemented version capability vs actual available flags: fixed unsupported refuses, explicit Auto allowed compatible WARP/CPU and reason, never v2/v3→v1 silently. OpenGL3 reserved, CPU5 pure separate. Native provider error authoritative.

- Isolated actual AppKit own nonactivating lifecycle and real CAMetalLayer drawable GPU BGRA64/32/16/255, resize160×96→176×100, nonkey/closed; present callback not observed, synthetic direct IME/preedit/overflow distinct, no physical input claim. Actual stock0 WGIE reader VM/native identical, sequence74; pure visible resize cap8,388,608 px (old offscreen unchanged). `input/WindowProvider.md` proposed typed native window/resize epoch/present state and GPU-less CPU tile presentation; not integrated native visible GUI, no raw Ptr or hidden focus.

- Actual GPU-less app own AppKit/CoreGraphics native CPU feasibility: `surface/examples/CpuWindowTiles.wang` stock0 only libSystem makes five new-only bounded tiles; isolated native actual initial160×96 all15360 RGBA max0, one dirty commit old unchanged, resize176×100 old clear/no stretch all17600 max0, nonkey closed, no app Metal/D3D import. Own-view bitmap readback not physical screen. `input/CpuWindowPresentation.md` bounded native active/pending tile protocol, Windows top-down DIB/BitBlt1:1 actual own view design (not executed), no hidden GPU/toolkit, integrated provider still pending.

- Actual physical Windows own CPU HWND/DIB/BitBlt feasibility at DPI144: visible nonforeground, memory DC WM_PRINTCLIENT 1:1 only, initial15360 RGB max0/alpha255, dirty prior unchanged and max0, resize17600 RGB max0/alpha255, GDI clear alpha0 old no stretch, exact cleanup/thread DPI restored. Synthetic local tile maintainer PInvoke (no persisted source, no D3D app API), not typed Wang PE/physical present or global screenshot. Both OS native CPU paths isolated actual; typed shared presentation integration pending.

- Shared CPU native `presentation/` WGCP/1 fixed96B exact backing/tile grid/dirty mask/owner/resize epoch/expected+not-reused candidate revision. `Encode/Decode/Tile/ValidateTile`, pure `CreateCursor.Begin/MarkTile/Commit/Cancel/Resize/Close` contract only; no actual OS copy or presentation. First/resize full, same epoch zero dirty, exact bytes and opaque alpha255, max256 tiles and ≤262KiB each, no per-pixel hash default. Actual pure VM/native4/4 canonical1440p96B08a1d695…, nativea18df842 only libSystem. Native must independently validate/copy actual owned backing; OS typed provider next.

- Optional `font-engine` stock0 custom font package: `OpenCachedFont(path,pin,faceIndex,maskEntryCap,byteCap)`, `Shape` exact glyph/cluster/Q6, `Raster` physical size/phase/hint grayscale, `ShapeWithFallback` explicitly declared whole-run alternative, `CloseCache` owned. Actual Sans/Serif custom face and U+25AD7 fallback on Apple core39880b12; consolidated core3f3aa825 actual typed offscreen Metal+Font exact pixels, accepted old/new frame lifetime, whole-run UTF8 clusters and combining receipt. Mixed font+secure, full VM GUI, onscreen and other targets remain unsupported/unverified. See font-engine/README.md.

- `surface/examples/CpuWindowTiles.wang` now emits three new-only WGCP/1 manifests plus five opaque RGBA tiles; actual shared portable C validator and isolated own AppKit CPU view accept those exact bytes, all initial/dirty/resize pixels max0, failed allocation/copy/publish and stale/duplicate/incomplete refused, old no-stretch on resize. No full physical presentation, typed provider or global capture. [Exact receipt](../../../input/CpuWindowPresentation.md#actual-shared-wgcp-validation-and-wang-generated-view-frames).

- Custom hinted font CPU verification: `drawlist/examples/CustomFontCpuAtlasSwitch.wang` demonstrates exact native `font-engine` Shape/Raster → stable physical quarter-phase glyph keys → immutable atlas → `CpuTextureSurface`/`CpuTiledSurface`; two licensed faces, 125/150% four generations, direct grayscale RGBA exact and old refs preserved until accepted commit. Reject corrupt pin/face-key, no hidden fallback or mask stretch; actual CPU-only native0375ace8, not visible or combined Metal/font. [Receipt](../../../drawlist/README.md#actual-hinted-custom-font-cpu-atlas-generation-switching).

- `input.DecodeWindowInfo` WGW1/1 fixed80B native CPU owner/metrics/epoch/active+issued revisions/pending-ready+last own draw callback (not physical present). Actual isolated internal Mac CPU host two nonkey windows, separate handle/cursor and bounded poll; stale/foreign/wrong thread/capacity/partial failclosed. Actual immutable page backing 1440p60 pages, one dirty262144B, peak15,007,744B, 59 reused, 70µs scoped copy/commit; tiny AppKit pixel exact, deferred OS refs cleaned. Actual pure VM/native receipt and5/5 each. No integrated compiler-bundled host yet, no GPU API/physical input/present. [Host ABI receipt](../../../input/WindowProvider.md#actual-internal-cpu-window-host-abi-draft-isolated-no-core-builtin-ids-yet).

- `drawlist/examples/CustomFontDeclaredSegments.wang`: actual stock0 explicit caller-declared mixed label UTF8 run offsets0+6/6+4/10+6/17+6, only declared missing supplementary Han segment Sans glyph30105, Serif adjacent/combining runs preserved; global clusters exact, per-face immutable atlas and original ordered draw batches, no unsafe arbitrary segmentation. Actual 2→1 page Sans switch, CPU all102400 RGBA exact, separate face prepare/shape+pack/upload/render/tiled/old retirement timings. [Receipt](../../../drawlist/README.md#explicit-declared-mixed-label-fallback-actual-native-cpu).

- Shared native WGIE queue candidate canonical20,016B, ASan/UBSan and actual Mac owned CPU host lifecycle/pixels same, exact WGW1, no duplicate OS event wire policy. Isolated Windows C adapter reuses WGCP/tile/WGIE, thread DPI, bounded reusable top-down BGRA tile DIB/BitBlt1:1 + GdiFlush, no app GPU/StretchBlt; Win x64 test PE9b2fd8a7 cross-link only, no transfer/actual Windows execution or bundled Sys API. [Receipt](../../../input/WindowProvider.md#shared-portable-native-wgie-queue-and-windows-adapter-cross-link).

- `input.PrepareTextInput`: explicit focused editable session + exact current resize epoch, fully contained physical Q8 caret, disabled all-zero rect, no native authority from pure app preflight. Native candidate requires actual own focus, preserves key edges, only routes text/preedit while enabled, resize/focus loss cancels; placement0 local only or1 own native geometry registered, not candidate visible. Actual Mac nonkey deny + direct synthetic physical caret/resize cancel, stock0 VM/native1/1; Win test cross-link only. No physical Pinyin or global IME setting. [Receipt](../../../input/WindowProvider.md#explicit-editable-focus-and-native-ime-caret-boundary).


- Official Wang 1.0.11 input: [scoped receipt](../../../input/Official1011.md)
  actual 61/61 each source VM, WBC and native CWANG=0 on Mac ARM64, strict
  ownership zero, all 766 Unicode17 grapheme vectors. Use one
  `CreateKeyboard` ordered cursor, explicit surface/target revisions and
  verified provider retarget barrier. Route `CreateTextDocument` selection
  with the document owner; low-level `CreateTextSelection` accepts the
  exact immutable app-owned map at geometry/edit operations. Map identity
  is precomputed once, not a per-read hash. Do not retain borrowed map
  references, replace this with unsupported Rc collection ownership, or
  infer native IME/capture/touch from synthetic WGIE. Scroll motion uses
  `BindSurface`, exact observed cancellation and nested residual once,
  no synthetic extra wheel momentum. For reproducibility use exact 1.0.11,
  no fallback; write `List<T> = ...` (space separates generic close/assignment).

- Explicit measured terminal blank visual line (opt-in): call
  `PrepareVisualLayoutWithTerminalLine(revision, layoutRevision, rows, stops, maxRows, maxStops)`
  on the exact current `CreateTextDocument` owner. Use this entry only for a
  nonempty document ending in a real LF, CR, or CRLF EGC: supply all original
  nonempty measured rows plus exactly one final empty row at the exact UTF-8
  EOF, with one caller-measured Q8 stop. It is a second visual affinity at
  the same logical EGC, not an added editing position. Earlier/later
  `VisualCaretRect` affinity selects the preceding/terminal row; the terminal
  row supports hit, row movement and row edges, but contributes no selection
  rectangle. Keep the existing exact document/layout revision, bounds and
  edit/composition barriers. Ordinary `PrepareVisualLayout` keeps its original
  strict behavior, including the single empty-document row. No implicit
  layout creation or EOL normalization. Scoped actual official Wang 1.1.0
  Linux x64 CWANG=0: the single new mixed Han/Emoji/CRLF (plus lone LF/CR)
  case `ExplicitMeasuredTrailingHardLinePreservesEofAffinity` passed Source,
  WBC and Native 1/1 each, two strict ownership checks zero;
  [run 53239066646](https://github.com/neko233-com/wang-gui/actions/runs/53239066646).
  No original suite rerun, physical input, rendering, font, provider,
  package/lock migration or new sidecar qualification; the input package
  retains its existing 1.0.11 declaration.

- Detached measured caret viewport reveal (opt-in, read-only): call
  `PlanVisualCaretReveal(revision, layoutRevision, preferPrevious, caretWidthQ8, viewport)`
  on the exact current `CreateTextDocument` owner with installed measured
  layout. `VisualViewportInput` uses the same measured content Q8 coordinate
  frame as the caret rectangle: caller-owned current origin, positive
  width/height and inclusive permitted origin bounds. Supply the explicit
  preceding/later row affinity and satisfy the existing revision, selection,
  edit/pending/composition barriers; invalid geometry and an oversized caret
  refuse. Each axis chooses its nearest fully revealing origin, then clamps
  to the supplied bounds. `Ok` means a geometric plan, not successful scroll:
  `Changed` compares planned/current origin, `Clamped` means the nearest
  desired origin was constrained by the allowed bounds, and `FullyVisible`
  checks complete caret containment after clamping (it may be false). The plan neither applies scrolling nor changes
  selection, layout, history or animation. Treat it as a sample of current
  selection, affinity and viewport: recompute if any of those change, even at
  unchanged document/layout revisions. Do not infer a ScrollMotion position,
  coordinate conversion, widget/OS input, renderer, glyph or font behavior.
  Scoped actual official Wang 1.1.0 Linux x64 CWANG=0: strict Input and new
  fixture ownership checks passed without diagnostics; exact selected
  `MeasuredCaretRevealPlansMinimalClampedViewport` passed Source, WBC and
  Native 1/1 each, [run 53241649735](https://github.com/neko233-com/wang-gui/actions/runs/53241649735).
  This does not qualify applied scroll or rendering, the old suite, other
  platforms or a package/lock migration; existing input sidecar remains 1.0.11.

- Explicit TextFlow-to-editing bridge (opt-in): import
  `src/TextFlowInput.wang` directly and call
  `PrepareLeftToRightGraphemeLayout(document, owner, revision, segmentationRevision, layoutRevision, flow, rowGeometry, maxRows, maxStops)`.
  The caller exclusively owns the current document, actual complete
  unelided TextFlow and row geometry for this synchronous call. Restrict it
  to logical LTR shaping with exactly one Flow cluster per editing EGC;
  supply `LeftQ8, TopQ8, HeightQ8` per actual row and advances in that same
  measured content Q8 frame. Validate exact owner/revisions and individual
  EGC text against bounded document pages (64 KiB and 256 clusters/page);
  a cluster exceeding the page cap or a mismatched partition refuses, even
  with identical concatenated text/count. No inferred shaping or per-page
  segmentation. Validate full actual Flow rows, monotone geometry, mutable
  offsets, extents and row/stop caps before one existing layout Prepare.
  Hard LF/CR/CRLF is invisible in Flow display text but is one editing EGC:
  extend its preceding editing row with duplicate equal-X stops. Repeated
  breaks produce a middle editing row covering a delimiter; only the actual
  terminal blank is empty (or the ordinary empty-document row). At equal X
  the existing hit tie selects the earliest stop; selection of the delimiter
  has zero-width geometry and copy retains its exact original bytes. Logical
  hard-line End excludes the delimiter, while measured row End includes it;
  choose the intended API explicitly. A failed bridge leaves prior layout
  and selection unchanged. Reprepare with a fresh layout revision when
  current Flow geometry changes; no retained Flow reference or implicit
  scroll/input/render operation.
  Scoped actual official Wang 1.1.0 Linux x64 CWANG=0: strict bridge and
  fixture ownership checks passed; two exact selected cases
  `TextFlowEditingBridgeUsesActualHardAndSoftRows` and
  `TextFlowEditingBridgeRefusesMismatchAndPaginates` passed Source 2/2 and
  Native 2/2, [run 53243822718](https://github.com/neko233-com/wang-gui/actions/runs/53243822718).
  WBC was not run. Actual caller-supplied Flow geometry is not authentic
  renderer/layout, maximal wrapping, widget, bidi/complex shaping, glyph/
  font, physical input or other-platform evidence. No default export,
  standalone input dependency graph or package/lock migration.

- Explicit app editing route (opt-in): import `src/TextFlowEditingRoute.wang`
  directly and create `CreateEditingLayoutRoute()`. The caller supplies the
  same exact already-bound `TextDocument` and `KeyboardInput` pair to each
  operation exclusively; no Flow/document/reducer reference is retained and
  stamps do not authenticate object identity. Reserve a higher layout
  revision with `BeginLayout` before changing caller-measured geometry;
  this retires the route immediately, even while the document retains
  previous detached geometry. It cancels only the matching route-owned
  reducer drag; actual host capture is the application's responsibility.
  `PublishFlow` consumes the pending reservation once and installs the
  exact LTR EGC bridge only with the current drained reducer. A failed new
  reservation/publication stays retired; use a higher revision, not replay.
  The publication sequence cutoff rejects pre-publication observations.
  `DispatchPointer` and `DispatchNavigation` use existing reducer-owned
  fresh observations and bound-document checks, not caller coordinates or
  detached hits. Successful receipts establish exact row affinity and
  selection; vertical preferred-X is carried only for vertical results.
  Explicitly `BindCaretAffinity` after initial publication or unrelated
  app selection changes, even at unchanged revisions. `PlanCaretReveal`
  uses the matching current measured affinity and returns detached geometry;
  it does not apply scroll. Recompute on selection/affinity/viewport change.
  Scoped actual official Wang 1.1.0 Linux x64 CWANG=0: both strict ownership
  checks passed and exact synthetic integration
  `BoundTextFlowEditingRouteRetiresReflowAndObservation` passed Source and
  Native 1/1 each, [run 53245762424](https://github.com/neko233-com/wang-gui/actions/runs/53245762424).
  WBC was not run. No actual widget/renderer/font/physical input, IME,
  complex shaping, package migration or default export claim.

- Explicit measured label Flow (opt-in): import `src/LabelMeasuredFlow.wang`
  directly and call `PrepareScaledLabelFlow` with the exact text, destination
  scale, physical Q6 pen/baseline and caller-exclusive already-open
  `CachedFont` pair and Grapheme segmenter. The entry obtains one fresh
  `LabelLayout.PrepareScaledLabel` result itself; it does not admit a
  detached or forged layout. Accept only the bounded horizontal LTR subset:
  ≤4096 UTF-8 bytes/1024 exact editing EGCs, one positive glyph per ordered
  EGC byte start, nonnegative X advances, zero Y advance, checked Q6 pen
  and exact end-pen/baseline parity before ×4 to physical Q8. Empty masks
  or zero X advance do not supply inferred widths. The result pairs the
  original owned layout with one unwrapped, unelided measured Flow; do
  not alter/reflow the geometry independently. Supply actual measured
  line-box top and height separately for the editing bridge; recompute
  from a fresh layout on text/scale/font/geometry change. Refusal returns
  no accepted Flow or layout, though the existing font caches may warm.
  No default export, provider/ABI/manifest or standalone dependency change.
  Scoped actual official Wang 1.1.0 Mac ARM64 CWANG=0: strict module and
  example ownership checks passed, and one direct native build/probe of
  `examples/LabelMeasuredFlowProbe.wang` passed. Exact pinned OFL fonts
  reopened uncached for comparison; the five-byte label `A 骨` at quarter
  ppem 60/90 matched six actual primary-face glyph advances and Q8 stops,
  including whitespace; UTF-16 endpoint 3. Q6 sums with pen 785 yielded
  end Q8 10052/13892. Actual one-EGC q+acute shaped into two glyphs and
  refused with `LabelEditingClusterCount`; emoji/range refusals and
  cache/face closure were asserted. Both retained fonts were opened, but
  fallback glyph routing was not exercised (all six face 0).
  [Exact source/probe commit](https://github.com/neko233-com/wang-gui/commit/722e81c533d7f74d1b3fae28b8be9f4ed1362776).
  Source execution/VM/WBC not run; no renderer, pixel/font-quality, complex
  shaping, physical input, widget, performance or other-platform claim.

- Explicit CPU reference editing paint (opt-in): import
  `src/LabelEditingPaint.wang` directly and call
  `BuildMeasuredLabelEditingPacket` with the same exclusive unchanged
  `MeasuredLabelFlow` and current `TextDocument` already published via
  the existing measured editing bridge. Supply current owner/document/
  segmentation/layout revisions, actual row top/height in content Q8 and
  explicit frame/pixel clip/colors/ShowCaret/command budget. Current
  document EGC bytes, measured stops and the actual visual selection and
  caret endpoints are checked; stamps do not authenticate foreign objects.
  Refuse stale/mismatched geometry, preedit/pending edit and invalid bounds/
  budget without returning a partial packet. Paint bounded single-row
  selection outward to the device-pixel grid, omit zero-width selection,
  then original unscaled physical glyph masks, then one-pixel caret
  snapped left if caller requests it. Existing DrawList packet only; no
  implicit selection/edit/scroll, blink clock, window or default renderer
  change. The caller can reuse the unchanged measured generation.
  Scoped actual official Wang 1.1.0 Mac ARM64 CWANG=0: both strict ownership
  checks and direct native build/probe
  `examples/LabelEditingPaintProbe.wang` passed. For mixed label
  `A 𥫗B` at quarter ppem 60, reopened exact pinned Noto Serif/Sans
  verified rare Han missing in primary and actual fallback glyph 30105;
  face order 0/0/1/0 with exact UTF-8/UTF-16 EGC boundaries, advances and
  native alpha-mask parity. Three 128×48 RGBA CPU readbacks (selection
  and visible caret, collapsed visible caret, collapsed hidden caret)
  matched an independent per-pixel compositing oracle with clipping;
  stale/row/text mismatch, budget, preedit and pending edit refused.
  [Exact source/probe commit](https://github.com/neko233-com/wang-gui/commit/ea82450175bdfe8ef8b48556bcdd3638550b7cc4).
  Source execution/VM/WBC not run; no window/widget/physical input, GPU,
  font-quality/performance, arbitrary shaping or other-platform claim.

### Explicit checkbox toggle test sequences (scoped actual)
Use the separate `toggle-test-sequence` command only in an owned synthetic Dev app, with both `--toggle-test-sequences` and exact app readiness acknowledgement `toggleTestSequences:true` on that generation. Explicit opposite checked/unchecked same-identity steps only (1–4). Existing stamped registered toggle capability remains authoritative; no sensitive/read-only/disabled/busy pre-state, raw values, arbitrary actions or OS input. Stop on any mismatch/unknown; never replay. Read the separately typed compact receipt, not activate-only suite aggregation. Scoped actual official Wang 1.1.0 Linux x64 cloud native synthetic two-instance app/CLI/shared handler, strict263/7/0 and exit0; exact receipts and limits in Dev README. Build-help excludes opt-in, Dev-help includes it. Ordinary Release imports unchanged; no packaged or installed Release qualification, Mac/Kiri or physical authority.
