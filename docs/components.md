# 组合界面组件

把列表、文本、布局、事件和绘制缓存分别交给独立模块。应用持有状态，窗口之间不共享焦点、命令或时钟。在本库 `tests/` 目录下新建测试文件，先放入下方导入块，再按需加入带 `@Test` 的片段。其余 `gui.*` 片段用于应用，需先 `import gui;` 并由调用方提供窗口 `view`。

```wang
import "../src/tracks.wang" as tr;
import "../src/virtual_list.wang" as rows;
import "../src/text_flow.wang" as tf;
import "../src/events.wang" as e;
import "../src/retained.wang" as rt;
@Version("1")
```

## Ownership cleanup / 所有权检查

`v0.7.0` 的库入口已通过 Wang 1.0.10 的 `wang check src/gui.wang --ownership`。下文的诊断数量记录了迁移各阶段的中间结果。应用需对自己的入口单独执行所有权检查。

`TimelineAxis.wang` and `Splitter.wang` now mutate only their own class state through owner methods; the public package functions and geometry behavior are unchanged. Focused standalone `wang check` passed both pure modules with ownership enabled (timeline 18 functions/3 structs; splitter 20 functions/1 struct). The previous dedicated module diagnostics were 8 and 14 borrow writes respectively, now zero. On the same local Wang 1.0.9 development toolchain, the standalone full `wang check src/gui.wang` reported **570** inherited `E_BORROW_WRITE` diagnostics (from 592 before this increment). Timeline/splitter semantic VM/native tests passed 9/9 in each lane. This does not turn off ownership checks or sign off the entire GUI library.

Next increment: `viewport.wang`, `tracks.wang` and `virtual_list.wang` route existing geometry/solver/segment mutations through owning classes, preserving the public signatures, integer calculations and recycled slots. Standalone ownership diagnostics **19 → 0**, **33 → 0**, **34 → 0** respectively; full GUI check **570 → 484** at that stage. Existing viewport 4, tracks 6, virtual list 6 and package 3 tests passed **19/19 per VM/native lane**. Actual 480×180 Metal/CGL tree viewport readback still rendered 4 of 1001 logical rows and 5 clipped hits. A separate named `import gui` package consumer compiled with ownership enabled (17 modules/948 functions/56 structs) and ran `layout-consumer-ok`. The existing million-row uniform test is symbolic sizing, not a generated large file or dataset.

Text flow and retained drawing cache now use their owning `Flow`/`Cache` methods for cluster/line storage, scheduling, recording, and cached text reclamation. Line updates resolve an owned index rather than mutating a borrowed line argument. Public signatures and clipping/ellipsis/caret/replay behavior remain unchanged. Standalone diagnostics **40 → 0** (text flow) and **16 → 0** (retained); full GUI **484 → 428**. Affected text flow 7, retained 5 and package 3 tests passed **15/15 per VM/native lane**. A separate named package consumer checked with ownership enabled (17 modules/959 functions/56 structs) and ran `text-cache-consumer-ok`. Native host drawing code was not changed.

The event router now owns registrations, modal focus, shortcut bindings, propagation cursor and captured drag state through `Router` methods. Public `events_*` operations, event order and IDs stay unchanged. `events.wang` standalone **83 → 0** borrow-write diagnostics; full GUI **428 → 345**. Existing event 4 plus package 3 tests passed **7/7 per VM/native lane**, and a separate named package consumer checked with ownership enabled (17 modules/975 functions/56 structs) and ran `events-consumer-ok`. Synthetic router dispatch is not a physical OS input proof.

## 工具栏与网格

用 [tracks](../src/tracks.wang) 分配单轴空间。行列各建一个轴，取列的 `pos/size` 作 x 和宽，行的作 y 和高。下面的工具栏先留出 8 像素间距，再给操作区分配固定宽度。容器缩小时可以读取剩余的溢出量。

```wang
@Test
fn toolbar(){
    const a=tr.axis(8);
    const search=a.items.Get(tr.append(a,"fr",1));
    const action=a.items.Get(tr.append(a,"px",72));
    search.min=96;
    Assert(tr.layout(a,10,300));
    AssertEq(search.size,220);
    AssertEq(action.pos,238);
    Assert(tr.layout(a,10,150));
    AssertEq(a.overflow,26);
}
```

- `px` 和 `content` 分别接收指定尺寸和宿主实测尺寸。`percent` 取 0 到 10000，2500 表示减去间距后空间的 25%。`fr` 的值就是增长权重，取 1 到 65535。
- 其他轨道用 `grow`、`shrink` 指定增减权重，默认均为零。达到 `min/max` 后重新分配。`used` 包括间距，不含对齐留白。
- `align` 支持 start、center、end、space-between、space-around、space-evenly。`reverse` 镜像位置。`hidden` 保留注册位置，布局时跳过该项及对应间距。
- 每轴最多 4096 项。`append` 在轴内创建轨道并返回槽位，失败返回 -1。`clear` 后槽位失效。`append_detached` 可复制已解绑轨道的约束，布局结果只写回新轴对应槽位。布局失败读 `error`，上一次几何仍有效。

<a id="gpu-glass-material"></a>

## Sampled GPU glass material / GPU 采样玻璃

`glass_material(v,x,y,w,h,tint,opacity,blur,corner,lens) -> bool` is an original bounded material primitive, inspired by the layered navigation/material principles in [Apple HIG: Materials](https://developer.apple.com/design/human-interface-guidelines/materials) and [Liquid Glass overview](https://developer.apple.com/documentation/TechnologyOverviews/liquid-glass). It is **not** Apple's native material or an iOS SDK call. The native Metal and OpenGL compatibility paths sample the actual drawn scene on the GPU (9-tap weighted blur, rounded distance mask, edge-weighted radial displacement and directional rim). No CPU compositing/readback is used for material drawing.

- Draw all background/content before the first material in a frame. The scene is copied once, lazily, as an immutable GPU texture; later panes sample the same background, never earlier glass or later foreground. Draw control labels/actions after material. Avoid glass-on-glass; reserve this for floating functional navigation/toolbar/HUD, not every content panel.
- Bounds: actual window 1–8192 per axis and at most 16,777,216 pixels; pane w/h 4–8192, x/y ±8192, RGB24 tint, finite opacity 0–1, blur radius 1–24 physical pixels, corner radius 1–64 (clamped to half size), lens displacement 0–12 pixels. Invalid/unsupported requests return false. DX12 path currently returns false; callers must provide a deliberate solid material fallback, including user-requested reduced transparency. No silent GPU/CPU fallback.
- `glass_snapshot_count(v)` reports actual successful backdrop scene copies in the current frame (legacy Metal backdrop shares the snapshot). Metal queues commands and reports the count after presentation; GL snapshots at first draw request. GL retains one program/texture per window context; reset per frame, replace on size change, release with window. Failed GL copy attempts are not retried for every pane in that frame. Existing rectangular `backdrop`/`backdrop_radius` APIs remain unchanged.
- `label_mask_sized(v,x,y,w,h,text,fg)` uses cached white-on-black font raster coverage as actual GPU alpha, tinting it without a rectangle background; widths/heights use the existing bounded `label_source_width` rules. One glyph raster can paint different foreground colors; owner/cache release remains local to the window. Metal and OpenGL use cached shader programs, no CPU alpha conversion or extra scene copy. DX12 mask is unsupported (false); choose ordinary readable opaque label fallback. `alpha_box(v,x,y,w,h,rgb,opacity)` draws a local GPU translucent fill (integer opacity 0–255), useful as a localized readability scrim—not a second glass layer. Bounds/color/opacity rejected before drawing.
- Actual native transparent-glyph proof `tests/TransparentLabelGpu.wang`: M4 Metal and CGL 640×240, 562/563/562 glyph pixels over dark/light/sampled glass respectively, unaffected background between glyphs, one cached raster for three paints and one scene snapshot total, half-opacity fill verified. Existing compact labels/source VM/native 2/2 each. At this checkpoint the standalone library had 342 borrow-write diagnostics and zero borrow escapes. The label cache now owns its mutations.
- Real Apple M4/macOS GPU proof: `tests/GlassMaterialGpu.wang`, native Metal and CGL both 640×320. Four panes used exactly one scene copy, a later magenta foreground was not recaptured, red/blue edge blurred, tint/rim and rounded corners verified, lens-on vs lens-off changed 647 pixels in both hosts. The following frame copied once again, a frame without glass copied zero; invalid bounds rejected. Legacy Metal backdrop 2/2 and pure source boundary 2/2 in each VM/native lane. Windows WGL/Linux GLX shared GL path and native DX12 glass remain unverified/unsupported respectively; no claim of native iOS27 APIs, material physics fidelity or physical input.

应用应在内容绘制完成后仅为浮动导航、工具栏或 HUD 使用玻璃；内容区保持清晰。实际 GPU 采样和圆角、边缘折射近似、描边均有像素验证；不支持的宿主或减少透明度设置应由调用方选择实色回退。不能把该近似称为系统原生 iOS 液态玻璃。

<a id="compact-controls"></a>

## Compact controls / 紧凑工具栏控件

The standard `label` (24 px) and `button` (30 px) are unchanged. For a dense editor tree, timeline or toolbar, use the public package entry:

```wang
gui.label_sized(view, 8, 0, 160, 22, "Root", 0xffffff, 0x202020);
gui.button_sized(view, "play", 8, 26, 64, 22, "", 0xffffff, 0x303030);
gui.draw_icon(view, 32, 29, 16, "play", 0xffffff);
```

- `label_sized(view,x,y,w,h,text,fg,bg) -> bool`: 12–24 px row height. It samples the existing 24 px opaque font raster with a proportional source width `ceil(w*24/h)` (at most 4096), preserving the text aspect ratio without an independent font cache or native ABI rewrite. This is scaled raster text, not a new vector font size/metrics engine. Invalid dimensions return false; empty text is a successful no-op. Failed raster allocation is not cached. `label_source_width(w,h)` returns this checked width or zero.
- `button_sized(view,id,x,y,w,h,text,fg,bg) -> bool`: width 8–4096 px, height 16–40 px; nonempty ID. The caption centers vertically, uses up to 24 px raster height, and leaves horizontal padding. Use an empty caption for a caller-drawn icon. A successful button registers its exact row rectangle as a clipped, origin-translated hit; invalid dimensions or a failed label never register a hit. A failed raster allocation may leave the already-painted background.
- `draw_icon(view,x,y,size,kind,fg) -> bool`: size 8–64 px. Independent vector geometry, no glyph font, SVG or imported asset. Supported names: `plus`, `minus`, `caret`/`caret-right`, `caret-left`, `caret-up`, `caret-down`, `play`, `pause`, `stop`, `diamond`, `check`, `eye`/`visible`, `eye-off`/`hidden`, `lock`, `unlock`, `bone`, `slot`, `skin`, `image`, `constraint`. Unknown names or invalid sizes return false with no draw. Icons do not register hits on their own; use `hit` or `button_sized`. All primitives follow the existing origin and scissor.

紧凑编辑器组件使用同一套 320 条文字纹理缓存、裁剪与命中规则。默认控件尺寸不变。标签高度 12–24 px、按钮 16–40 px，图标 8–64 px；空按钮文字可在上层自行绘制图标。文字为等比例缩放现有光栅，不是独立可变字体度量引擎。输入超界返回 false。

Verified on Apple M4/macOS arm64 with Wang 1.0.9: compact controls 2/2, source boundary 2/2, restored headless hover 4/4, each VM and native (8/8 per lane). `tests/CompactControlsGpu.wang` rendered independent native Metal and CGL windows, each 640×240, with BMP pixel assertions for 12/22/24px labels, cache reuse, compact button color, clipped translated button and all 20 representative icons. Probe capture path must be relative to an owned working directory (the native FS reader is scoped). Windows/DX12 and Linux were not exercised for this increment. No new release tag or strict/full-regression claim.

<a id="timeline-axis"></a>

## Timeline geometry and ruler / 时间轴

The pure `TimelineAxis.wang` module is exposed through the public GUI package. The caller chooses integer units (frames, milliseconds, microseconds, audio samples, etc.). Do not mix units inside an axis. Durations from 1 to 10^12 units and pixel widths from 2 to 10^6 are admitted; signed int64 intermediate products remain bounded.

```wang
const axis=gui.timeline_axis(120,501);
gui.timeline_view(axis,30,60); // visible [30,90]
gui.timeline_zoom(axis,30,250); // nearest cursor unit stays fixed unless clipped
gui.timeline_ruler(view,axis,20,30,24,50,32,"f",0xffffff,0x303030,0x90c040);
const frame=gui.timeline_unit(axis,view.host.x-20);
```

- `timeline_configure(axis,duration,width)`: resize or replace the duration; fitted axes remain fitted, zoomed axes retain the span and offset when possible. Invalid arguments never change existing valid state.
- `timeline_view(axis,start,span)`: choose a positive visible span within the duration, clamping the start. `timeline_pan(axis,deltaUnits)` clamps movement without overflow; `timeline_zoom(axis,newSpan,anchorPixel)` clamps the span to the full duration and preserves the nearest pointer unit if the origin is not constrained by clip boundaries.
- `timeline_pixel(axis,unit)` maps visible inclusive endpoints to `[0,width-1]`, returning -1 outside; `timeline_unit(axis,pixel)` clamps the pointer to that interval. Nearest integer rounding ties toward the larger unit or pixel; sub-unit precision is intentionally not represented.
- `timeline_ticks(axis,minPixels,maxTicks)`: returns `ok`, `step` and sorted `ticks` of `{unit,pixel}`. Picks a deterministic zero-aligned 1/2/5 decade step satisfying the spacing and count budgets (2–4096 rows). No per-unit scan or large sample allocation. Tick lists may be empty when the visible interval misses a coarse grid.
- `timeline_snap(axis,unit,spacing)`: nearest grid unit or exact clip endpoint, ties toward larger units. Returns -1 for invalid state/spacing.
- `timeline_ruler(view,axis,x,y,height,minPixels,maxTicks,suffix,fg,bg,grid)` draws a reusable label/tick strip with exact one-pixel tick rectangles. Height 18–64 px, min spacing ≥12 px, up to 512 ticks, suffix `Len()` ≤16. It uses caller origin/scissor/skin and registers no hits; the application chooses pointer capture, keyframes, lanes, playback, time formatting and drag editing.

时间轴使用整数单位并限制计算规模，支持光标锚定缩放、平移、时间和像素相互映射、1/2/5 刻度与端点吸附。宿主负责播放、帧数据、交互和显示单位，不会自动修改关键帧。超界设置不修改原有效状态。

Verified on Wang 1.0.9/macOS Apple M4: timeline geometry 4/4 and source boundary 2/2 in each VM/native lane, including 10^12 units without a giant fixture. `tests/TimelineAxisGpu.wang` passed independent 640×220 native Metal and CGL BMP checks: seven planned ticks, six visible exact tick pixels on a clipped ruler, glyphs, pointer-to-unit map, cursor and clipped hit rectangle. The first actual probe exposed line rasterization shifting a left-edge tick out of the clip; one-pixel quads fixed that. Temporary build/capture removed. Windows/Linux and full editor acceptance are not claimed.

<a id="splitter-control"></a>

## Captured splitter / 可拖动分隔条

`Splitter.wang` owns bounded geometry and event reduction without native handles. A GUI control holds one capture session and uses the actual window focus/capture observation. The caller retains the control across frames:

```wang
const split=gui.splitter_create(true, 600, 420, 240, 120, 6);
// true means motion along Y: top/bottom panes, horizontal separator.
gui.splitter_draw(view,split,"timeline-divider",0,0,view.width,0x404040);
// After each gui.poll(view), on the primary-down event:
gui.splitter_begin(view,split,"timeline-divider");
const status=gui.splitter_update(view,split);
const topHeight=gui.splitter_first(split);
const bottomHeight=gui.splitter_second(split);
```

- `splitter_create(verticalMotion,total,first,minFirst,minSecond,gap)`, `splitter_configure(control,total,minFirst,minSecond,gap)` and `splitter_set(control,first)` admit 1–10^9 total pixels, nonnegative min extents and gap 1–64 pixels. First and second extents plus gap equal the total; impossible constraints are rejected without changing the previous valid layout. Configuration/set while dragging is rejected; finish or cancel before resizing. Invalid geometry reads as -1.
- `splitter_draw(view,control,id,x,y,crossExtent,color)` paints only the separator and registers its exact clipped hit plus resize cursor. Draw after pane content; later overlapping controls can obscure the hit. `verticalMotion=false` means left/right panes and a vertical separator.
- `splitter_begin(view,control,id)` requires the actual native focused window, primary-down (`513`), matching topmost registered hit, and no existing pointer capture. It never steals another active capture. `splitter_update` returns `idle`, `moving`, `released`, or `cancelled`. Movement is based on the original press position, clamped to min extents, and marks the window dirty. Primary-up (`514`) uses its delivered coordinate even if the host already released the grab; Escape, closing, loss of focus or loss of grab without a release restores the press extent. Use `splitter_cancel(view,control)` for explicit rollback before `shutdown`, and `splitter_dragging` to inspect state.
- `pointer_focused(view)` is read-only: macOS observes application-active + key-window, Windows the foreground HWND, Linux X11 input focus. It neither requests focus nor changes existing capture behavior. If foreground state is unavailable, begin refuses; do not emulate focus in application code.

分隔条保留拖动前尺寸，在鼠标松开时提交准确事件位置；Esc、失焦或捕获丢失回滚。物理像素、最小面板尺寸及裁剪命中均有边界验证。窗口关闭前请取消仍活动的分隔条。

Verified on Wang 1.0.9/macOS Apple M4: splitter geometry/lifecycle 5/5 and source boundary 2/2 per VM/native lane. Native Metal and CGL probes at 640×240 checked actual separator pixels, translated hit rectangles and resize direction, including fail-closed refusal of capture when the executor's AppKit windows were not active/key. The pure event test covers released-grab ordering, focus/grab loss, Escape and rollback using synthetic signals. Physical pointer/focus transfer and the focused native capture branch remain unverified on this non-interactive runner; the GPU probe retains that branch for an interactive run. Windows/Linux focus bindings are implemented but not exercised in this increment. No new release tag/full-regression claim.

<a id="tree-rows"></a>

## Stable hierarchical tree rows / 层级列表

`TreeRows.wang` separates the application-owned hierarchy, the visible projection, and the viewport. Use stable string IDs (e.g. GUIDs or business IDs), not changing row indexes: For persistent application fields use `gui.TreeControl`, created by `gui.tree_control()`; pass its `.model` to the existing `tree_*` functions. This entry-visible wrapper is additive, and a named package consumer need not import internal submodules.

```wang
const t=gui.tree_create();
gui.tree_add(t,"root","","Root","bone",true);
gui.tree_add(t,"child","root","Child","slot",false);
gui.tree_select(t,"child");
gui.tree_prepare(t,"");
const rows=gui.tree_window(t,0,66,22,128);
const draw=gui.tree_draw(view,t,rows.offset,8,8,240,66,22,14,"hierarchy/",0xffffff,0x202020,0x305080,0xbbbbbb);
```

- `tree_add(t,id,parentId,label,icon,expandedDefault)` is parent-first: empty parent denotes a root, sibling order follows insertion, and interleaving different subtrees is allowed. Duplicate IDs, missing parents and excessive input are rejected before mutation. Limit 100000 nodes per projection, maximum depth 512, ID `Len()`≤256, label≤1024, icon≤32 and total accounted ID/label/lowercase/icon lengths≤33554432. These are bounded logical string units, not measured heap bytes. Split/page application data beyond the cap rather than loading enormous trees into one panel.
- `tree_expand`, `tree_select`, `tree_reveal`, `tree_reset(t,keepState)` use IDs. Collapse and filter preserve selection; reveal opens ancestors but does not clear a filter. Reset with `keepState=true`, append the complete new hierarchy, then prepare once: retained IDs recover expansion and selection; removed selections clear after successful prepare. `keepState=false` discards old state. See `tree_row` for owned snapshots (`id`, `parent`, `label`, `icon`, `depth`, `hasChildren`, `expanded`, `storedExpanded`, `forcedOpen`, `selected`, `matched`), never keep a borrowed node reference.
- `tree_prepare(t,query)` uses case-insensitive label substring matching (query `Len()`≤256), temporarily exposing the ancestor paths of matches without changing stored expansion. No filter skips collapsed subtrees. Repeating unchanged clean preparation does no rebuild. Projection revision, `projectionVisits` and `filterScanned` expose work; the latter counts label scans, with a separate bounded reverse propagation pass. A structural/expansion change makes prior row indexes dirty/unavailable until prepared again.
- `tree_count` and `tree_position` read the prepared projection; hidden/dirty/missing positions return -1; invalid `tree_row` returns `ok=false`. `tree_move_selection(t,deltaRows)` navigates the visible projection and clamps endpoints. A hidden selection starts at its nearest visible ancestor if present. `tree_reveal_offset` computes the minimum scroll position needed to reveal a selected visible row.
- `tree_window(t,offsetPx,viewportPx,rowHeight,maxRows)` returns the half-open `[first,end)` row indices, clamped offset, total extent and a `truncated` flag. It does not scan the hierarchy: viewport 0–10^6px, row 1–256px, maximum 1–4096 rows. Partial first/last rows are included. The app can draw its own row controls and use stable IDs for hits.
- Optional `tree_draw` composes compact native rows and an isolated scroll clip. Width 48–2048px, height 1–8192px, row 16–40px, indent 0–64px, prefix nonempty ≤128 `Len()`; up to 512 viewport rows. Selected rows get their supplied background; filtering dims nonmatching ancestors. Icons use existing independent vector glyphs; unknown glyphs are skipped. Exact clipped hit IDs are `hitPrefix + "row/" + id` and `hitPrefix + "toggle/" + id`; the disclosure hit overlays its row. It never rebuilds, modifies selection, scans hidden rows, or handles key events on behalf of the application. The application can call `tree_expand`/`tree_select`/navigation, then prepare/draw again. Return `TreeDrawResult` reports `rendered`, `first/end`, `offset/total`, and `truncated`; on label failure `ok=false`, previously painted content is not rolled back, the nested view is restored.

层级数据使用稳定字符串 ID；折叠或筛选不会丢失选中项，筛选临时展开匹配节点的祖先路径。模型变化时重新投影，绘制只处理视口行，不为隐藏节点创建标签或命中区。支持本地键盘选择与滚动定位组合，不依赖平台焦点模拟。

Verified on Wang 1.0.9/macOS arm64 Apple M4: pure `TreeRows.wang` ownership check passed (21 functions/4 structs). Tree semantic tests 5/5 and source boundary 2/2 each VM/native, including small 1001-node model, collapsed projection visits 1, filtered label scans 1001, stable-ID reset, visible count reporting and depth 256 and exact 512/513 admission boundary plus viewport bounds. The 100000-node and logical-text caps are code limits, not large generated acceptance fixtures. Actual independent 480×180 Metal and CGL BMP probes projected 1001 rows but rendered **4** (four cached labels, **5** clipped hits including disclosure), with exact selected-row/clipping pixels and glyph readback. Row rendering did not increment the projection revision/visit counter. No giant fixture, physical input, Windows/Linux or whole-engine/full-regression claim.

## 虚拟列表

[virtual_list](../src/virtual_list.wang) 只维护行高和范围。宿主按需加载数据，按稳定业务 ID 保存选择。位置以内容顶部为零，范围均左闭右开。

```wang
@Test
fn log_view(){
    const r=rows.uniform(1000000,20);
    Assert(r.ok);
    rows.view(r,12000001,100,40);
    AssertEq(r.first,600000);
    AssertEq(r.end,600006);
    AssertEq(rows.top(r,r.first)-r.offset,-1);
    AssertEq(rows.at(r,r.offset+19),600001);
}
```

`view` 接收偏移、视口高度和两端预取像素。只画 `[first,end)`，按 `[start,stop)` 预取。行顶为视口顶部加 `top(r,i)-r.offset`。命中前先检查视口裁剪，再把局部 y 加回偏移。越过内容边界时 `at` 返回 -1。

变高列表用 `variable(count,estimate)` 创建，调用 `measure(r,index,height)` 修正行高，保留首个可见行的锚点。行数和单行像素上限均为 2³⁰，行高必须为正。`resize(r,count)` 仅增删尾部，重排后需重建或重新测量。`follow(r,true)` 跟随末尾，向上滚动会解除跟随。`reveal(r,index,"nearest")` 以最小位移显示目标，也支持 start、center、end。

## 文本溢出与插入点

向 [text_flow](../src/text_flow.wang) 传入宿主已分好的字形簇及前进宽度。示例用固定测量值，保留文件名两端。

```wang
@Test
fn short_name(){
    const f=tf.create();
    Assert(tf.append(f,"A",4));
    Assert(tf.append(f,"文",8));
    Assert(tf.append(f,"é",4));
    Assert(tf.append(f,"👩‍💻",8));
    Assert(tf.append(f,"Z",4));
    Assert(tf.layout(f,20,1,"none","middle",4));
    AssertEq(tf.line_text(f,0),"A文…Z");
    Assert(!tf.caret(f,3));
    AssertEq(tf.hit(f,0,14),4);
}
```

`layout` 依次指定宽度、最大行数（0 表示不限）、换行策略、裁切策略和省略号宽度。换行用 none、word 或 cluster。用 `append_cluster(f,text,advance,breakAfter)` 指定断词点，CRLF 整体传入。裁切用 clip、start、middle 或 end。省略号放不下时直接裁切，隐藏后续段落时在末尾省略。

`hit` 返回字形簇边界索引。`caret` 成功后读 `f.row` 与 `f.x`。文本或字体改变时 `clear` 后重新测量。当前按从左到右排列，分簇、字体塑形与双向排版由宿主负责。

## 焦点、快捷键与指针

[events](../src/events.wang) 用正整数作为稳定 ID。先注册父级，再注册子级。每次重建在 `begin` 和 `finish` 之间重新登记绑定。禁用状态向下继承。

```wang
@Test
fn dialog(){
    const r=e.create();
    e.begin(r);
    Assert(e.register(r,1,0,true,false));
    Assert(e.register(r,2,0,false,false));
    Assert(e.register(r,3,2,true,false));
    Assert(e.bind(r,2,13,0,"accept"));
    e.finish(r);
    Assert(e.focus(r,1));
    Assert(e.push_modal(r,2));
    AssertEq(e.tab(r,false),3);
    AssertEq(e.shortcut(r,13,0),"accept");
    Assert(e.pop_modal(r));
    AssertEq(r.focused,1);
}
```

- 快捷键从焦点沿父链查找，普通状态可回退到 ID 0 的全局绑定。模态期间在最上层模态根停止。键码和修饰位由宿主定义。
- `route(r,id)` 成功后循环调用 `next(r)`，读 `current` 与 `phase`（capture、target、bubble）。`stop` 终止传播。`prevent_default` 设置 `prevented`，宿主据此跳过默认操作。
- 单主指针使用 `press(r,id,x,y)`、`move(r,hit,x,y,threshold)`、`release(r,hit)`。传入裁剪后的真实命中 ID，背景传 0。拖动中 `move` 返回捕获者，`hovered` 保留经过的目标。释放后读 `clicked` 或 `dropped`，失焦时 `cancel`。系统鼠标捕获由宿主管理。

## 增量布局与绘制

[retained](../src/retained.wang) 为每个视图缓存局部绘制命令。下例录制首帧，下一次无变化时直接跳过。

```wang
@Test
fn idle_frame(){
    const c=rt.create();
    const id=rt.add(c,0);
    Assert(rt.configure(c,id,1,1,120,24));
    Assert(rt.begin(c,1));
    Assert(rt.arrange(c,id,5,4,120,24));
    Assert(rt.record(c,id));
    Assert(rt.box(c,id,0,0,120,24,8));
    Assert(rt.label(c,id,2,3,116,"A",9,8));
    Assert(rt.commit(c,id));
    AssertEq(c.nodes.Get(rt.index(c,id)).count,2);
    Assert(!rt.finish(c));
    Assert(!rt.begin(c,2));
}
```

1. 用 `configure` 提交布局版本、绘制版本和可用宽高。影响测量的字体与样式变化须更新布局版本。只改变颜色时更新绘制版本即可。失效沿祖先传播。
2. `begin` 使用宿主提供的非负单调时间。按 `needs_layout` 决定是否排列，再按 `needs_paint` 决定是否重录。一次只录一个视图，`commit` 后替换旧命令。
3. 宿主按绘制顺序调用 `gui.replay(v,c,id)`，传入窗口、缓存和句柄。自行回放时先校验 `rt.valid(c,id)`，节点使用 `c.nodes.Get(rt.index(c,id))`，命令读取 `c.buffers.Get(rt.buffer_index(c,id)).commands` 的 `[0,count)`，加上视图位置并应用裁剪。提交后勿继续持有旧命令引用。清树后旧句柄失效，取节点前可用 `valid` 检查。
4. `request` 合并立即重绘请求，`schedule` 保留最早的绝对期限。每次成功开始帧后调用 `finish`，返回 true 表示仍需立即绘制。定时唤醒由宿主负责。

以上示例覆盖组件逻辑。窗口输入、真实字体度量、GPU 回读和其他平台宿主需单独验证。各模块的边界回归见 [测试目录](../tests/)。
