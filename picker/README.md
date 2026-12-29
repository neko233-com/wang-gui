# Wang file picker: explicit mode and owned selection

Pure independently installable same-repository typed subpackage:
    picker = { git_package = { origin = "https://github.com/neko233-com/wang-gui", branch = "main", subdir = "picker" } }
Provision and lock the exact reviewed named commit. Use NewRequest,
Create, RowAt, Filter, Select, NavigationTarget, ParentTarget,
Navigate, SetDraft, Confirm and Cancel. Root GUI PickerControl
references the same source; picker_record_rows emits bounded shared
WGDL row rectangles/hits, RowAt carries owned name/path/kind for label
layout. No host or widget call in the pure package.

## Request and result

- Explicit Mode WangSelfDrawn or SystemNative; Operation OpenFile, SaveFile
  or ChooseFolder. Multi-select up to 64 for OpenFile/ChooseFolder, SaveFile
  exactly one. Canonical portable project-relative Root and directory
  (dot is root), one-line UTF-8 path ≤1024 bytes, segment ≤255 bytes,
  up to 64 segments, no absolute/traversal, backslash, control characters
  or Windows-portable aliases (reserved devices, trailing period/space,
  invalid path characters). Case-insensitive snapshot option also rejects
  lexical lower-case collisions; not authoritative filesystem identity proof.
- Filters 0..16 lower-case ASCII extension suffixes without leading dot
  (e.g. png, tar.gz); not arbitrary glob or executable regex. Query ≤128
  UTF-8 bytes. Complete caller-provided immediate directory snapshot
  ≤4096 entries, ≤1 MiB joined path bytes, sorted strict UTF-8 byte order.
  File/Folder selectable according to operation; Redirect/Other visible
  but not selectable or navigable. No recursive traversal, unbounded
  directory listing, permission grants or file I/O inside this package.
- Manifest and projection revision exact. Visible child/parent or current
  refresh only; accepted next snapshot increments both revisions and
  clears prior selection. Filtering increments projection while retaining
  selected IDs, including hidden items; show selected count.
  Output paths canonical snapshot order, not click order. Stable
  picker:<SHA256 exact lexical path> independent of filter/row ordinal,
  not persistent file/asset GUID. Stale or hidden action refuses.
- Save draft canonical and matches filter; existing target requires
  explicit separate review flag and exact spelling; folder/redirect/case
  alias refuses. Selected result describes path, never creates, overwrites,
  opens, deletes or grants permission. App revalidates exact authorized
  root/target before actual I/O; existing-target review does not itself
  authorize overwrite.
- Recoverable Status Selected/Cancelled/Error; unavailable explicit
  SystemNative returns Unsupported (no quiet fallback), no paths.
  Future typed provider may return Denied for OS permission refusal.
  Closed selection cannot replay; stale result refuses. Select/Cancel
  result independently owns paths. No actual OS modal invoked here.

## System native service contract (future provider)

When explicitly requested, bundled stock0 provider uses native file service
only: macOS NSOpenPanel/NSSavePanel, Windows IFileDialog, Linux XDG portal
if available. It adopts bounded typed request/result, async owner UI thread
integration, cancellation and recoverable errors. On macOS sandbox and
analogous permission systems, actual selection returns an opaque bounded
security-scoped selection lease/URL (Windows shell item or checked
provider equivalent), not permission merely from path string. Lease binds
exact selection/access mode, explicit close/revoke, no broad sibling
access. Persistent security bookmark only separate explicit authorization;
no hidden retention. Unsupported service returns Unsupported; caller
explicitly chooses WangSelfDrawn alternative. No third-party GUI toolkit,
installed C toolchain, arbitrary raw Ptr calls, or implicit CWANG=1.
Selfdraw browses already-authorized roots, not a permission prompt.
A checked held bounded nonrecursive directory snapshot adapter is needed
before a complete actual local browser.

## Evidence

Pure state/guard VM and actual native stock0 tests; root facade shared WGDL
row geometry VM. No physical mouse, OS picker interaction, persistent grant
or system dialog/GPU screenshot claim.
