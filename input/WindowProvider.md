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

## Actual internal CPU window host ABI draft (isolated, no core builtin IDs yet)

The isolated Mac provider now has checked owner-main-thread internal C
entry points for open, info, poll, explicit own logical size, WGCP begin/
tile/commit/cancel and close. Host registry max2 owned windows, positive
nonreused handle, explicit backend5 CPU only; mode0 nonactivating behind
(no input), mode1 interactive orderFront without programmatic activation.
The only actual tested mode is0. No global event hooks, synthetic input
entry point, native widget, raw Wang pointer or hidden backend fallback.
Event queue shares existing WGIE/1, max64 records/16KiB text; small
caller capacity refuses without consuming, stale cursor refused. Own
window metrics/visibility/focus observations only. Input/IME callback
wiring in the draft remains unverified physically; previous direct
synthetic IME receipt is distinct. Resize pending excludes old canvas;
WGCP validates exact owned generation/epoch and immutable native tiles.
[Native backing and actual dirty cost](CpuWindowPresentation.md#actual-immutable-native-page-backing-no-whole-dirty-frame-copy).

`DecodeWindowInfo(raw,expectedHandle)` admits the canonical 80-byte
WGW1/1 CPU host info (stock0 pure package):

| Offset | LE field |
|---:|---|
| 0,4,6 | magic WGW1, u16 version1, u16 size80 |
| 8,12 | u32 backend5, u32 flags: visible1/focused2/valid4/frame-ready8 |
| 16,24,32,40 | i64 handle, resize epoch, active revision, last-issued revision |
| 48,52,56,60 | u32 backing width/height, logical width/height Q8 |
| 64,68 | u32 tile extent128/256, u32 zero reserved |
| 72 | i64 last own draw-callback revision (not physical present) |

Invalid metrics clear extents and ready; valid bounded native-density
size ≤4096 each/8,388,608 pixels and ≤256 tiles. Pending resize keeps old
revision for history but clears ready and painted revision. The final
field is only an observed own draw callback, not full-window paint or
physical scanout. Exact owner, ordered positive generations, flag/
reserved/bounds and invalid cursor checks reject malformed.

Actual isolated native two nonkey behind windows: independent positive
handles, third-open capacity, foreign manifest, stale handle/cursor,
wrong thread, small event buffer, duplicate tile and partial commit
all refused. Test bound existing Wang-emitted synthetic WGCP payloads
to the actual native allocated owner by changing only the explicit owner
field (original files unchanged); exact initial15360 and resized17600
RGBA own-view pixels max0, dirty old unchanged, resize clear and new
commit, exact closed/reopened generation rejection. All native page
backings released. C ABI draft header SHA256
`96bf0f030f6d4aaf4478c4c486362269a1b0035139181d64c31950f65b4b13dd`,
provider `382429ddc6f9fc3ae4f8504f249f1754bcb5b738976255ad28f94f24e4594605`,
test executable `01b730bfa918d2f97b9aebcf87ef14376f2083e3099f94cf1e9dfa3065ce697b`.
Imports only AppKit/CoreGraphics/Foundation/CoreFoundation/libobjc/
libSystem; no app GPU API. Not yet compiler-bundled typed Sys/Wang host,
Windows/Linux implementation, interactive or physical-present proof.

Actual `examples/CpuHostReceiptProbe.wang` reads only five exact
own scratch receipt filenames. Stock0 VM/native identical observed initial
160×96 epoch1, pending176×100 epoch2/previous revision2 no ready,
new revision3 and draw-callback3, ordered WGIE final sequence4.
Strict5 modules/192 functions/23 structs ownership0,
native `1d91e44042f90550b14bab8d2b06ecb94b4a3f951095170498491ab541a0a72c`
using compiler `454d33da279383ff1a10bf77bdf90ec0e17f8f60696655c9139491e3f5e98a4e`.
Actual input tests5/5 VM and5/5 native.

| Receipt | Bytes | Raw SHA256 |
|---|---:|---|
| HostInitial.wgw | 80 | `c1f587f5bd31ff35bb32ad00add9e36595930327156d6e858080e0559e541782` |
| HostLifecycle.wgie | 240 | `9e22ab85016b1feaef8ae69f56edd3bb9f49b013433bcf186f15865261b0b7e7` |
| HostResizePending.wgw | 80 | `d543797a82a0101f339fdb3d3cbad1d5d4ec011339c95c71cc84f914889fb0ff` |
| HostCommitted.wgw | 80 | `406ca16339ef96d117f6d7b3e55bc5431ba52f9ca40d820641d0202dad4855e8` |
| HostResize.wgie | 112 | `38a8d9ad8436ddfef94d768d59849c8c191c176f5cd3aa08dc4b1e4c7198c66b` |

WGIE timestamps are actual monotonic session observations, so repeat
lifecycle can have different timestamps/hash without semantic change.

## Shared portable native WGIE queue and Windows adapter cross-link

The native event queue candidate is now one portable C implementation
used by both isolated host adapters: 20,016B queue, exactly 64 records/
16KiB payload, each text ≤1024 bytes, fixed WGIE/1 canonical LE wire,
strict UTF8/selection boundary/control character semantics and ordered
monotonic observation. Invalid/overflow explicitly resets queued input;
stale expected cursor or insufficient output capacity cannot consume it.
The owner supplies actual platform monotonic time; no synthetic input
API exposed to Wang. After reset delivery, adapter queues an actual
metrics/visibility/focus snapshot; app cursor must acknowledge reset
before accepting that next batch. Exact queue ASan/UBSan test passes
malformed UTF8/overlong/surrogate/range, composition boundaries, record
and text cap, timestamp and exhausted sequence, stale/small nonconsuming.
Native candidate source SHA256
`4769c3a167cbc2333c13c87cbfdcd1ac4d8ff65de95b9b70b925cd878749c4a1`,
header `458260aed5352278a27a81d9f50bd52f8dbdc3bd138bccb8826fd8feb7328b6f`,
test `98024d837a4ecb218fde7968984369e69b177bb60fcffe200eb9058aa4072940`.

Actual isolated Mac host reuses that C queue, not its prior ObjC encoder.
Two nonkey owned windows, same WGCP exact own-view initial/dirty/resize
pixels, all native pages freed, stale/foreign/thread/partial/small poll
refused. All three WGW1 packets byte-identical to above; actual WGIE
lifecycle240B SHA256
`4f95e4b4a9eb04090a17b820d5f1f77d3d5c2974262ecc1bde1ba9c5a3bf2275`,
resize112B
`b560b8a00a68cfb58b9643c0178d550a08357b6a8a90b4b3d075e40763d3d7c4`;
relative actual timestamps naturally differ. Pure stock0 Wang receipt
reader still native semantics sequence4 (actual VM readback this stage).
Mac adapter SHA256
`5e163e9bd2591615472e83e7d99c33deb26d3abf8c02b831937f4a65bbe23042`,
actual native test
`750922bac2b70b8668021b286f7d11496dfb9696acf12b701922b877c5126026`.
No physical input or present.

The isolated Windows native C adapter draft now cross-compiles against
the exact same portable WGCP parser, immutable page backing and WGIE
queue. Native CPU backend5, UI thread bound by compiler runtime startup,
explicit nonactivating mode0 bottom HWND or interactive mode1 without
programmatic foreground activation. Temporary per-monitor-v2 thread
DPI context, actual client backing/dpi/resize epoch, logical Q8 returned;
invalid size excludes old accepted image, not stretch. Each intersecting
tile converts RGBA→one reusable 256×256 top-down BGRA DIB scratch per
window (≤262144B, separate from page budget) and `BitBlt` 1:1 exact
intersection. `GdiFlush` guards before rewriting the reusable scratch and
after painting; no `StretchBlt`, app D3D or system widget appearance.
User-requested input only on actual focused own interactive window:
coordinate/physical scan-code subset with explicit unknown diagnostic,
capture loss/focus cancellation, UTF16 surrogate handling and bounded
IMM32 composition/commit. No global hooks/injection or external OS
toolkit. OS IME physical behavior and interactive mode remain untested.

Cross-compiled native provider COFF with strict `-Wall -Wextra -Werror`,
source SHA256
`175650399c0aa2ea3500dd72e2f9973cd08a2fa453d29643f9e01959df5bf30b`,
COFF
`eff48b58131161b99668b5310e97816cc2dce5474bd5ac893dd1fb6d569c4470`.
Isolated linked native Windows x64 PE32+ test200169B SHA256
`9b2fd8a7745e56099916b14ca363e9ca123de861b846782f802a85ccc286d191`,
test source
`c1be2a0b1b178cafa62d5edafc12f28440385de1ee4e5f1eabe7ccc158c22334`.
Imports only USER32/GDI32/IMM32/KERNEL32 and Windows UCRT api-ms-win-crt;
test WM_PRINTCLIENT own DIB branch is compile-time test-only. No Windows
execution/transfer or actual typed Wang PE claim in this stage. Earlier
actual Windows own DIB proof [separate](CpuWindowPresentation.md);
compiler-owned bundled profile and physical execution of this exact
adapter remain future gates. Maintainer SDK is not a user dependency.

## Explicit editable focus and native IME caret boundary

Pure `PrepareTextInput(info,expectedEpoch,enabled,xQ8,yQ8,widthQ8,heightQ8)`
preflights an explicit local editable focus session. The native host
independently checks actual owner window, focus, interactive policy and
current resize epoch; caller-created info is not permission. Enabled
requires fully contained positive physical backing Q8 caret (no clamp/
stretch), current valid metrics and actual focus. Disabled request is
canonical all-zero rect and same live epoch even when metrics invalid.
Physical keyboard edges remain distinct, while text commit/preedit only
route for the explicitly enabled local editable session. Focus loss,
resize and close cancel/invalidate composition, requiring app to
re-establish appropriate semantic local focus and caret.

Isolated internal `wg_window_text_input` draft reports placement0 for
local route only/no native registration, placement1 when current own-text
context geometry registration is accepted (not candidate physically
displayed). Mac uses actual backing scale to obtain logical NSTextInput
caret rect and its own window screen conversion; Windows own HWND IMM
context receives physical integer client floor of caret-left and
caret-bottom, `ImmSetCompositionWindow/ImmSetCandidateWindow`. Missing
OS registration returns explicit placement0 but local text route remains
available; no system-wide IME status changes or external events.

Actual portable C sanitizer validation: focus/epoch/bounds/overflow/
disabled zero, fractional physical origin33.25/10.5 and height16 gives
Win native client anchor33/26. Source SHA256
`1695b4f9b483fc48ac6ef3f984961a75818c52c0e870d245cef09d61b430e522`,
header `264d9c315af55f8539fe774c25e52d29bcfbc70a88fa49707ad6fb1fe0f78410`,
test `5cf88c76e4cb431554ef64da8ab84f78e3dc88033ba56a8f6e1efea9c0242e4c`.
Actual Wang focused stock0 VM/native1/1.

Actual isolated Mac own nonkey window refused text enable and invalid/
stale disable. Direct **private synthetic geometry fixture**, not the
actual public enable or OS keyboard: validated physical Q8 caret33.25/
10.5 maps to exact own screen rect through actual view scale/window
conversion, set synthetic marked state, actual resize cancels it and
invalidates local route. Own window remained nonkey/closed. No pointer/
keyboard/IME event injection, Pinyin candidate interaction or physical
text input proof. Native provider source SHA256
`6ad31bab8613fdcd2579870f0b6d07321c098441b2dc8a33d4a91c3ab5a7fc96`,
test executable
`a5214b4cdd2864b296448eb6824e99ab7c1d629b3dee99988206256fee6f2426`.
Matching Windows adapter source
`1351a2c94e9f1ea779c8abaf56dd8c609251e47b82f3e564e6f5a242bb322d0c`,
x64 linked test PE
`9af9210f02dd56f67f688f9259c8b742d7794243512838d5a8a687e8ef251ba7`
cross-link only, no transfer/execution. Bundled typed provider and actual
interactive user-authorized physical IME remain open.
