# CPU visible-window receipt controller (private source draft)

Exact reviewed GUI base 9dbfe1bf185bd911619658fda154a1adede9f4e5; core source
audit f113e1b9. This package composes existing independent Input (WGW1/1,
WGIE/1) and Presentation (WGCP/1) using explicit local path dependencies.
It does not open a window, poll the OS, acquire rights, invoke a native
provider, infer physical presentation, or claim actual compiler/test success.
The required official toolchain is 1.0.11, with external exact sidecar gate
until native enforcement is available.

## Current typed stock0 provider boundary

- Wang core checker.rs:8493–8530, hybrid bytecode / VM and AOT lib.rs
  8713–8750,10909–10934 expose six typed **offscreen** surface operations:
  GuiSurfaceOpen, GuiSubmitFrame, GuiReadback, GuiSurfaceClose,
  GuiTextureUpload, GuiTextureClose. Exact Apple ARM64 Metal and Windows
  x64 D3D12 v1/v2 native profiles; explicit WARP is a different requested
  backend. Native Win ARM64/Linux GPU unsupported, no raw or implicit
  software fallback. VM/WBC return Unsupported. The older surface README
  is a historical narrower receipt, not overriding current compiler code.
- Eight FontFace operations (Begin/Append/Finish/Abort/Info/Shape/Raster/
  Close) are Apple ARM64 stock0 native only; VM/WBC and non-Apple native
  do not provide this typed engine. Pure licensed font/CPU paths are
  separate, not evidence of Windows or Linux native font provider.
- There are no typed visible-window, CPU window backing, OS event, IME,
  clipboard, accessible tree or native file-picker operations in this
  frozen compiler. Gui/Dx12Host/MetalHost contain direct raw Ptr system
  calls, not stock0 visible providers. Existing isolated CPU AppKit/GDI
  probes in input/WindowProvider.md are useful implementation inputs,
  not integrated language provider evidence.

## Controller transaction model

An actual future adapter must run on the owning UI thread and keep the
native capability/handle private. Open explicit backend5 CPU and mode,
then fetch exact fresh valid WGW1 (active/issued/draw revision all zero).
The pure controller's ownership is only a model; synthetic receipts can
be forged by its caller, never used as native authority.

1. Preflight WGCP manifest with CanBegin, call actual native begin, then
   AcceptBegin using exact acknowledged WGW1. Same-size active revision
   remains unchanged, LastIssued is exactly new candidate. No generation reuse.
2. CanTile validates slot, dirty bit, exact byte length; no full-frame copy
   or extra per-pixel preflight. Future provider independently validates
   whole tile and owns copy, including opacity. AcceptTile is called only
   on actual accepted write and checks existing pure tile contract once.
   This controller retains metadata only, never RGBA buffers. It is not
   a proof of native zero allocation/copy.
3. CanCommit requires exact complete dirty mask. AcceptCommit requires
   actual native success and refreshed WGW1 exact lifecycle/epoch/new
   active/issued revision with ready backing. Draw callback is separately
   monotone within an epoch; new native revision is not proof of physical
   display. Zero-dirty allowed only same ready extent.
4. Cancel must be acknowledged, never reuse issued revision. A newer
   authoritative resize info retires pending, leaves previous revision
   historical/nonready, invalid extent blocks rendering, strictly newer
   valid epoch requires complete new frame. Stale/foreign/unknown
   revision/receipt, malformed acknowledgement and lost/uncertain outcome
   poison controller; no guessing replay. Only actual exact owner close
   acknowledgement permits terminal close; no local pretend close.
5. Poll WGIE once per window via the existing Input cursor / Proxy keyboard
   reducer, not a second competing cursor in this controller. Resize,
   focus, close and visibility WGIE observations are advisory for application
   routing; actual WGW1 is independently reconciled before submission.
   Overflow acknowledgement belongs to that same WGIE owner, after app
   cancellation of capture/drag/keys/IME. No fake key edges or inferred
   metrics. Actual Native IME retargeting barrier remains required.

## Post-release 1.0.12 provider proposal (no IDs assigned)

Use an optional compiler-owned GUI provider profile, no raw FFI, dynamic
third-party toolkit, C toolchain on consumer or automatic renderer fallback.
Use exact Result scalar / owned byte carriers consistent with existing
typed provider builtins. Start with CPU window backend5, existing validated
WGW1/WGIE/WGCP parser and portable bounded tile backing plus AppKit and
Win32 owner thread adapters; Linux display service explicitly unavailable
until native Wayland/X11 profile qualified. Separate Apple Metal visible
CAMetalLayer and Win D3D12 hardware/WARP swapchain after CPU core; the
offscreen GPU texture lifetime/format contract is not a window present.

Required typed operations: Open(logical dimensions, exact backend, show
policy, title), Info, Poll(expected sequence, cap), explicit resize where
supported, Begin/WriteTile/Commit/Cancel (owner+epoch+revision),
owner-only readback, Close. Native return/error semantics must distinguish
definite no effect from uncertainty; preflight complete bounds before
allocation/effects, no reusing generation, explicit process aggregate and
transient budget. Actual GPU present status and physical scanout separate.
Owner-scoped IME enable/disable/current epoch/text target serial and
native cancel/retarget acknowledgement, bounded UTF16/UTF8 conversion;
physical key distinct from commit/preedit. Clipboard only explicit
app-requested bounded exact text read/write at live focused route, no
polling/background capture; accessibility only own semantic tree,
revision-scoped actionable nodes, no global input; optional picker only
explicit request with bounded cancellation/typed path lease. Windows/
Linux font provider stock0 profile must bundle verified FreeType/HarfBuzz
or explicit checked equivalent and exact font bytes/face/DPI/shaping/raster
lifetime; no silent system font or raw Ptr substitute.

## Qualification

Three tiny synthetic tests cover exact begin/tile/commit, own draw receipt
separate, zero-dirty, pending resize retirement including invalid extent,
full fresh frame, cancelled revision refusal, foreign/incorrect receipt,
transport uncertainty and alpha failure. Actual verified official v1.0.11
Mac arm64 stock0 (compiler SHA256
`da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`):
strict ownership0, source VM3/3 and native3/3 after canonical test generic
token spacing and independently qualified input ownership corrections.
Native stdout SHA256 `1d0ee895b343c83894e93ce68917dfe21560bacee88c4ee7b4c0efb5771fa34b`.
This qualifies only the pure controller compiled to native code; no actual
OS/device/clipboard/IME/picker calls or native visible window claim. Separate
provider native lifecycle/negative, actual owner pixel/readback/resizes,
explicit user-authorized interactive input/IME and physical display remain.
