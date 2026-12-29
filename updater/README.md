# Installed PC app update review (pure GUI, dry-run only)

Independent same-repo typed subpackage. It pins the exact public
wang-pc-installer manifest, version comparator, Ed25519 transcript and
ownership-aware planner API in its own v3 lock. No duplicate manifest parser
or signature verifier. No download, installation, staging, replacement,
restart, rollback, repair execution or loaded binary patch in this package.

    updater = { git_package = { origin = "https://github.com/neko233-com/wang-gui", branch = "main", subdir = "updater" } }
Provision exact reviewed named commits, including root installer dependency
from this package's lock. A caller may separately use the pure drawlist
subpackage from the same exact wang-gui commit. Root GUI legacy hosts are
not a dependency of this pure model.

Create from an installer InstalledReceipt and its app-authorized trusted
public Ed25519 key, channel. AOT native is installer default and full signed
replacement only on restart; WBC optional, exact ABI/schema metadata match
still needs signed compatible runtime proof. No native live patch. A changed
WBC schema/ABI needs explicit reinstall/restart review; current installer
planner refuses this mismatch. No silent profile switch or downgrade.
Mac managed DMG copy installed .app receipt, MSI managed app receipt are
separate OS provider/install/package work; App Store and notarization
separate.

- BeginCheck emits bounded manual/explicit on-launch/periodic check request.
  Manual default; auto-update preference explicit, effective automatic apply
  ALWAYS false until actual stock Ed25519 and action provider. No network
  requests or timer inside the model.
- ObserveOffer calls actual installer shape validator/version comparator/
  transcript validator, reports unsupported_verifier. No caller verified
  flag; shape-valid hash/signature is **not** trusted. Exact product/target/
  scope/kind/channel/current revision and sequence, no same-version changed
  manifest or downgrade.
- ReviewPlan reads real installer dry-run plan counts and exact manifest,
  observation, plan hashes, receipt revisions, conditional rollback counts.
  Conflict preview permitted but cannot apply. Explicit same-manifest repair/
  reinstall can be planned; user data outside owned manifest is untouched
  by the model. Preview returns only DryRunOnly and ExecutionSupported=false;
  actual stage/apply/download absent, conditional rollback merely preview.
- Layout returns bounded semantic rows with exact visible labels, geometry,
  stable update:* action IDs and fingerprint. Action requires current exact
  fingerprint/revision and only check request/plan review/dry-run preview/
  conditional rollback preview/cancel. Stage/Apply disabled/refused, no
  arbitrary execution, no path command construction. App can record rows
  into shared pure WGDL draw list. Actual rendered text/GPU/installed app
  update service await typed stock0 host, installer platform provider and
  real cryptographic signature verifier.

Use examples/DryRunConsumer.wang in an ordinary installed typed project
with installer/updater/paint dependencies, pinned exact releases. The
sample uses tiny synthetic manifests, no actual filesystem/network action.

Actual public independent installed ordinary package receipt: updater/
and drawlist/ same exact GUI a2cf06607acd40e45d482858a822c458a0b07142,
installer cb3653704d43c15dfbd3b08244ef902e03239963, v3 lock.
Strict check 7 modules/217 functions/43 structs ownership zero. Explicit
CWANG=0 compiler f53016a392856729590194a02263f88c58ca3fbe30e0b8d2163335134beb3e18
VM actual sample emitted WGDL paint
9a97e7b4742fec58187795ca7d2adcf151c9541bfd89aa1a263f788306b05538,
hit
37360ff1283a35874f6617ac4a20d869db11262b9d1b0b947d8ccf7a4531e037,
dialog
4a1a0be928a665a6c6600751a335643e9afdf2be2560982ecab7362b538fee21,
ReplacementOnRestart and 4 enabled hits (no Stage/Apply hits).
Actual Apple native compile refused stock Mach-O fixed slot capacity
exceeded (both this small ordinary app and the whole updater test file);
no hosted/VM bundle fallback. Wait scalable stock linker. No actual GPU,
verification, download, file mutation or installation claim. Reproduce
with examples/DryRunConsumer.wang as src/Main.wang and the two exact
manifest/lock files in a new owned ordinary package.

### Apple scalable stock0 follow-up

The unchanged `examples/DryRunConsumer.wang` exact v3 locks (GUI
`a2cf06607acd40e45d482858a822c458a0b07142`, installer
`cb3653704d43c15dfbd3b08244ef902e03239963`) passed previously unsupported
Apple native compilation with immutable scalable compiler SHA256
`4cbf3d6fc4c6be2be0097baa5301ec66750ab8fe5ea922af9f2a20d4e21d5295`.
Source SHA256 905a12d8ffe21aab1510241549682b9b740ff2e271d7a95301c759b983bfacfb,
lock SHA256 9733bb682f87c640c71d9ab7287f7dba02a2a60a8b720774a1e35cb935fe5073.
Native Mach-O 419 KiB SHA256
7a2712c80ff7657f3308a3aadcfb3c72add9328fed8866f1e2239edaf0beffdd,
actual `env -i HOME=<fresh> PATH='' CWANG=0` execution produced identical
WGDL `9a97e7b4742fec58187795ca7d2adcf151c9541bfd89aa1a263f788306b05538`,
hits `37360ff1283a35874f6617ac4a20d869db11262b9d1b0b947d8ccf7a4531e037`,
dialog `4a1a0be928a665a6c6600751a335643e9afdf2be2560982ecab7362b538fee21`,
`ReplacementOnRestart 4`. Focused updater native5/5, no unsupported tests.
This is actual pure dry-run model/command packet, not a trusted offer or
installed GUI/update. No real install, restart, mutation or download.
