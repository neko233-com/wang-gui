# Official typed visible window provider boundary

Window/layout/theme remain Wang-owned; only actual OS window surface,
input/IME/clipboard/accessibility and explicitly requested system picker
services use bundled typed provider. No installed GUI toolkit, raw Ptr,
third-party browser, global input hooks/injection or silent renderer switch.
Current stock0 native GPU provider is offscreen-only, this is next isolated
host evidence/design, **not** an integrated Wang visible window implementation.

## Actual isolated Apple host feasibility

Maintainer-only standalone Objective-C AppKit + CAMetalLayer probe, own
accessory process and tiny ephemeral nonactivating window (`orderBack`, no
activation or makeKey, mouse ignored). Custom content view and actual
CAMetalLayer, no native widgets or physical input injection. The window
was actually visible to its own OS lifecycle, nonkey and closed. Actual
backing resize160×96→176×100 on current 1× display, logical Q8
40960/24576→45056/25600, resize delegate notification observed. Real drawable
was issued; command buffer completed; GPU copied one true drawable pixel
BGRA64/32/16/255 from clear, and presentation was scheduled. **Presentation
callback not observed** behind/nonactive, no physical displayed image claim.
No other desktop content was captured or user interaction observed.
Maintainer source SHA `de84258074ad16d4d878ab1ed642cba5458c16a9a2df91216ce6bfd6d9181358`,
probe `d647bac288a22efa70ba90ca2fe5895646b11b048f456e99271d51fc5dd9a93e`.
System SDK used only to compile this isolated maintainer experiment, not a
Wang application or release provider. Source to be reviewed with compiler
provider integration, not foreign bridge in this GUI repository.

Actual independently typed WGIE packet reader `examples/WindowReceiptProbe.wang`
reads only four bounded known files in caller-owned scratch; source/physical
raw inputs not public. Exact compiler stock0
`454d33da279383ff1a10bf77bdf90ec0e17f8f60696655c9139491e3f5e98a4e`,
strict5 modules/190 functions/22 structs ownership0, actual VM/native
identical result; native `5543765cee0151cf417ecfd61567a804f163f0dcfc3288b58a740273b49f2e55`.
- Actual lifecycle visibility and two resize observations, 240B raw SHA
  `96949d800b37ac84a58b28816a3c1fb31d2727a8c8bcf7145d737998c0d3074c`.
- Direct `NSTextInputClient` **synthetic callback** fixture only: `A中`
  preedit UTF16 selection {1,1} translated exact UTF8 bytes1+3, commit `中`
  and cancel, 247B raw SHA `18e6bb4c1b9e82968e1589bc658be0c36eb074f8d8bb2717d5368a29802c67c0`.
  Not physical keyboard or OS IME candidate interaction proof.
- Synthetic 65-event bounded overflow preserves no fake press; reset batch
  48B raw SHA `e6d0679acda599cb9cdf9872b89e5825c8822cebde91a70d60601faf2b543935`;
  consumer rejects resumed observations until explicit ack. Actual resumed
  window metrics/visibility/nonkey snapshot (not invented input) 240B raw SHA
  `10b1a04ec6208abb2ea98f827fcd73f4f54c180e247a830e0979177e912e3a4f`,
  final sequence74. All probe resources closed and process ended.

Pure WGIE resize admission now separate visible backing cap ≤8,388,608 px,
4096 per dimension, 2560×1440 and 4096×2048 accepted, 4096×2049 rejected.
Old offscreen GPU/CPU whole-image 2,097,152 cap unchanged; tiled CPU supports
larger bounded backing already. Actual isolated visible prototype still tiny,
no expanded native provider/window cap claim. Pure VM/native tests4/4.

## Proposed checked native operations (names/IDs not yet assigned)

- `GuiWindowOpen(logicalWidth,logicalHeight,title,backend,showPolicy)` explicit
  owned generation, UI main-thread only, bounded UTF8 title, no raw window
  pointer. Initial no automatic activation; actual user-interaction focus
  explicit. Return actual backend/size or typed Unsupported/Unavailable,
  never substitute GPU/CPU without explicit app Auto decision and status.
- `GuiWindowInfo` exact actual logical and backing extents, resize epoch,
  visibility/focus, chosen backend/present state. Visible backing ≤4096×4096
  and ≤8,388,608 pixels first scope plus process aggregate/transient cap; keep
  old offscreen profile unchanged. Resize updates actual view/drawable
  backing on owner thread; new packet exact extent/epoch, reject stale size.
  Previous old-size frame cannot stretch/be passed as fresh; report pending
  until valid new frame, keep resources with explicit generation semantics.
- `GuiWindowPoll(handle,expectedSequence,maxBytes)` actual owned WGIE bytes,
  no caller synthetic event. Bounded 64 records/16KiB UTF8, monotonic
  session clock, own application dispatch only. Overflow reset drops queued
  edges explicitly, requires expected sequence next poll after app ack;
  actual latest extent/visibility/focus snapshot separate, never synthesize
  lost key/button. Focus/capture loss cancels gestures/composition. Unknown
  physical key HID0 + diagnostic OS code; normalized pixel-wheel unit policy
  explicit, no claim exact cross-OS wheel/keyboard parity.
- `GuiWindowSubmit/Present` typed exact WGDL version and resize epoch;
  validate complete resources before mutation, then present completed owned
  frame using actual drawable/swapchain with explicit queued/completed/
  presented or unavailable state. Never claim physical present from command
  completion alone. No arbitrary shader bytecode/raw GPU pointer.
- `GuiWindowSetTextAnchor` bounded owned text field rectangle for actual
  IME candidate placement; `NSTextInputClient` UTF16→exact UTF8 byte
  ranges, physical key distinct commit/preedit. Initial replacement of
  surrounding text outside explicit marked range requires an additional
  versioned text-edit contract or explicit unsupported/reset, not silent
  flatten. Actual input focus/IME/candidate/physical pointer separate gates.
- `GuiWindowClose` explicit owner retires generation/resources; native close
  request is advisory until app accepts, no hidden teardown.

## Cross-platform actual window paths

Apple AppKit `NSWindow` custom `NSView`/CAMetalLayer (present RGBA offscreen
frame to native drawable through reviewed fixed shader, no texture format
stretch). Windows own thread HWND and bounded message queue: actual
`WM_SIZE`/`WM_DPICHANGED` backing metrics, focus/cancel/close, UTF16 IME
conversion and native DPI context; D3D12 actual hardware or explicit WARP
swapchain. Current Win v1 offscreen crosslink/OS shader proof separate from
native visible/texture implementation. Linux X11/Wayland exact available OS
service only; no desktop toolkit hidden fallback.

GPU-less explicit CPU native window: preserve pure Wang tiled WGDL renderer
and own grayscale text, native OS low-level owned presentation buffer only
(Win DIB/GDI exact-pixel copy; Mac custom NSView/CGImage, not system style;
X11 XPutImage/Wayland wl_shm when available). No Metal/D3D dependency for
CPU app. Proposed `BeginCpuFrame` exact resize epoch/revision, bounded tile
manifest/dirty set, `WriteCpuTile` owned exact RGBA and bounds/revision,
`CommitCpuFrame` only after all expected tiles verified. Native backing
store may be bounded full window (OS presentation cost explicitly separate
from Wang tile memory); no arbitrary path or full CPU array copy from Wang.
Actual OS atomic swap/dirty presentation, if unavailable explicit failure,
not guessed. Isolated own CPU-native feasibility is actual separately;
no integrated typed provider or sustained/physical presentation claim. Agent semantic action routes own controls only; never OS key/mouse
injection. User OS file picker optional typed permission lease separate.

See [actual own CPU-native AppKit/CoreGraphics tile presentation and Windows
DIB/BitBlt design](CpuWindowPresentation.md): actual Wang tile bytes and own
view readback max0 before/after dirty and resize, no app GPU API; not a
physical screen presentation or integrated typed provider.
