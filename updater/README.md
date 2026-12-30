# Installed PC app verified update review (dry-run only)

v0.2 migrates the declaring package through a newly generated exact v3
lock: installer root and trust child both at public
`4afd967f11e4e2925ed4823790a93b60479dfa34` (canonical `Installer`/`Trust`). No caller-set verified flag,
shape-only signature acceptance, forged installer plan, download, stage,
install, replacement, restart, rollback execution or protected commit.
The underlying actual publisher verifier is the installer trust package;
its existing user-scope AOT generation planner is the only supported
generation review. WBC/system generation explicitly refuses, not silently
downgrading or claiming a WBC activation path. VM/WBC can execute this
pure AOT **review model**, not activate a WBC generation.

The app supplies an independently provisioned installed receipt digest,
canonical protected publisher anchor and independently provisioned current
anchor digest. These are not inferred from untrusted manifest data or
accepted as verified just because caller strings self-consistently hash.
The model checks exact receipt and anchor canonical shape, identity and
hash, then retains canonical snapshots and private immutable authority.
No protected OS store or protected compare-exchange is provided here;
honest current-anchor provisioning remains the app's responsibility.
An anchor change invalidates this model, clears offer/plan, and requires
recreation. Stale sequence or receipt-revision responses refuse without
mutating the current check. Call `RefreshCustody` before a redraw when the
independent authority may have changed.

```wang
const model = Updater.Create(receipt, expectedReceiptSha256,
    anchorCanonical, expectedAnchorSha256, "stable");
const request = model.BeginCheck("manual", receipt.Revision, currentAnchorSha256);
// Obtain the release, claimed key/signature and exact owned-file observations
// outside this model. These are never trusted merely by caller assertion.
const accepted = model.ObserveOffer(request.Sequence, receipt.Revision,
    "stable", candidate, claimedKeyId, signatureHex, "update",
    observations, currentAnchorSha256);
if (accepted && model.ReviewPlan(receipt.Revision, currentAnchorSha256)) {
    const plan = model.GetPlanReview();
    const preview = model.Preview(plan.PlanSha, receipt.Revision,
        false, currentAnchorSha256);
    // Preview only; ExecutionSupported and ProtectedCommitSupported are false.
}
```

- ObserveOffer verifies actual Ed25519, trusted publisher/audience/revision/
  revocation/version floor, exact candidate canonical manifest and signature,
  then invokes the actual signed immutable GenerationPlan dry-run with exact
  known observations. No Current/UpdateAvailable metadata state until both
  pass. The ordinary installer plan is recomputed internally and its exact
  digest, next receipt/revision and metadata must agree with the trust
  generation plan. Floor advance needed, ownership conflict, wrong operation,
  signer, signature, audience or stale state refuses and clears.
- `GetAvailableOffer` and `GetPlanReview` return independently owned readonly
  snapshots; mutable state is private. `ReviewPlan` takes only the live
  receipt revision and current independently provisioned anchor digest,
  revealing the internally generated plan, never a caller-supplied plan.
  `PlanSha` is the actual signed generation-plan digest; `RootPlanSha` is the
  exact underlying root dry-run digest. Stage/CAS/restart/retention flags
  describe requirements, not performed actions.
- Layout/action IDs stay bounded; fingerprint binds anchor, receipt revision,
  verified manifest/transcript/policy, generation/observation/plan digests
  and state. `update:stage` / `update:apply` remain disabled and refused.
  `EffectiveAutomaticApply()` is always false. Current and UpdateAvailable
  describe verified dry-run metadata, not installation or activation.
  Equal-version repair/reinstall uses explicitly selected pure operation;
  preview supports conditional rollback requirements only, no filesystem IO.
- `examples/VerifiedDryRunConsumer.wang` is the new ordinary installed
  consumer: actual public signed synthetic Mac manifest/floor/receipt
  fixture, user AOT update dry-run, exact GUI semantic points, Apple stock0
  offscreen Metal readback (no visible UI or installation). Its explicit
  dependency manifest is `examples/VerifiedDryRunConsumer.toml`; provision
  exact named v3 graph and copy `fixtures/GenerationGolden.wang` alongside
  it as `src/GenerationGolden.wang`, entry as `src/Main.wang`. The independent
  public fixture is the installer golden at `2e9fbad`, SHA256
  `7de35138cb05b94b7665bec3cc454c146a2527bd2b290bc9cbaefaaccfce8fe8`,
  public signatures only. Current native example requires Apple arm64
  combined GUI+secure stock0; pure updater tests run without a GPU.

Exact migration source acceptance on immutable Apple combined stock0
compiler `7d2766141bcb6353d5dfadce1af2f548d116951f08c81c26c629f91aa5345831`:
cold normal explicit named Git get resolved two public packages at the same
root/trust commit, resolver-generated v3 lock SHA
`5532ac6b08c2080a4aa827a3358777466e99bf1e9585f9af15c6ba50eb72814c`.
Initial old exact four-package cold graph correctly refused conflicting
installer pins (updater v0.1 cb365 vs trust2e9); no lock/cache bypass.
Current strict source 5 modules/178 functions/43 structs ownership0.
After correcting two borrowed snapshot returns, final scoped VM/WBC/native
each 6/6 actual, WBC/native unsupported0. Exact external source forgery
negative3/3: private state E_PRIVATE_FIELD_SCOPE, immutable verified
snapshot readonly, caller-owned InstallerPlan signature mismatch. Actual
signed Mac update/generation, same version repair/no-op, floor/ownership/
operation/wrong signature/key/channel/stale anchor/sequence/revision
negative, immutable action fingerprints and explicit unsupported WBC
generation. This is verified metadata/dry-run only, not an installation.
Historical example and lock below remain unchanged, not a current
trusted-offer example. The new installed GPU consumer has the following exact source-public cold graph gate.




## Actual public installed combined Apple signature + GPU consumer

Exact source-public updater and paint commit
`d065f279ed745856c631a9b88c4cc3d861b9ffe4`, root installer and trust child
commit `2e9fbad59a489474a26ab77343110fdab73f80b9`, normal fresh named Git
installation resolved four packages with one exact root/trust and one exact
GUI source graph; no legacy pin conflict or cache rewrite. The generated
[consumer v3 lock](examples/VerifiedDryRunConsumer.lock) SHA256
`cf42537e5c28f5a770583cce5ed565a38536787323eca882736bf64419d1a8a6`,
entry SHA `7e942db2c943151e95981f1d87b21acb2db29ab646b4468cd2623ef9c9bda345`
and public-only fixture SHA `7de35138cb05b94b7665bec3cc454c146a2527bd2b290bc9cbaefaaccfce8fe8`
remain unchanged. Fresh named source package acquisition uses explicitly
selected Git commits; no external compiler or user provider acquired.

Actual independently checked stock0 installed source/build on exact
`7d2766141bcb6353d5dfadce1af2f548d116951f08c81c26c629f91aa5345831`:
9 modules/307 functions/59 structs ownership0; build sandbox denied
network, arbitrary tools and original cache access, allowed only exact
installed Git custody and own compiler/shell wrappers. Native build made
133 Git custody invocations (only approved exact Git/shell children,
including the macOS exited-name samples `(git)/(sh)/(bash)`), zero external
tool guard invocations; Git is a currently explicit installed-package source
custody dependency, not a native C/SDK tool or runtime dependency.
Strict source passed on the first gate; the supplementary process-name
check initially treated parenthesized exited approved children as unknown,
then only exact approved names were accepted for the actual native gate.
No tool/permission/network policy weakening.

Actual signed Mach-O arm64 combined profile SHA256
`3fe40cc7be9a80d0b52b59bf05d0722f88dd4e3ffd127ee2b492bbc39a7f37a9`
(6,388,208 bytes, 1,548 signed pages). Independently checked PIE, no W+X,
NX stack flag, five exact OS dylibs, exact embedded combined notices and
`codesign --verify --strict` after build. Empty PATH/fresh HOME actual
physical Mac process exit0 produced:

- Signed manifest `b1e435aa23cf3169d2fc481c4b05b7739de923d44428ff2e341d0def02aa9820`,
  publisher verification transcript `100073ce8609594320b72ab9c45fe5a4c721ed8b3bd6ded2594233fd02fb234c`,
  signed immutable generation dry-run `7c540f1d746ae90cc6f22eb159c91eac5048be28b59838e0b4fdd4431aefced9`.
- WGDL `6535e14acbcb162635068afd7d48941f465cf2e3f872d0abd9288789e723316d`,
  hits `37360ff1283a35874f6617ac4a20d869db11262b9d1b0b947d8ccf7a4531e037`,
  dialog `d328f90b484a988d6eb69bbfca3a8b8a4f236705d2041412689a92af26410a7e`.
  Four enabled semantic hits, no Stage/Apply hits, explicit
  ReplacementOnRestart **preview only**.
- Actual 480×360 RGBA8 offscreen Metal readback (691,200 bytes), verified
  pixel at trust status swatch and background + exact digest
  `0912b04e2c9786ce96b3f90e09f2324bc41817a522cc3d21fd603d12d56d6c65`,
  owned surface close and stale readback refusal. No visible window/text
  rendering claim.
- `executionSupported=false protectedCommitSupported=false`. No download,
  stage, filesystem receipt mutation, install, update, protected activation,
  restart, or rollback execution. Exact input files and dependency lock
  unchanged across build/runtime; public synthetic key/signatures only.

Reproduce in an owned ordinary app with the current
`examples/VerifiedDryRunConsumer.toml` as `wang.toml`,
`examples/VerifiedDryRunConsumer.lock` as `wang.lock`,
`examples/VerifiedDryRunConsumer.wang` as `src/Main.wang` and
`fixtures/GenerationGolden.wang` as `src/GenerationGolden.wang`. Explicit
cold exact source admission (if not already installed):

```sh
G=76485c6d5b0c9fb47ea6d399579cf9ae1219ac9d
I=4afd967f11e4e2925ed4823790a93b60479dfa34
CWANG=0 wang get --install Installer --commit "$I" --install Trust --commit "$I" \
  --install Paint --commit "$G" --install Updater --commit "$G" --reachable
CWANG=0 wang check .
CWANG=0 wang build-bin . --backend native --no-plugins --target aarch64-apple-darwin -o out
env -i HOME=/absolute/owned/fresh-home PATH='' CWANG=0 ./out/verified-update-preview
```

The old v0.1 model-only example is no longer an active current example;
the exact original source/manifest/lock are retained in
[the historical GUI commit](https://github.com/neko233-com/wang-gui/tree/fa77fcb8a0524e02698d8486526ca7b7db1cec3d/updater/examples)
and its earlier public evidence below. Do not use legacy unverified
offer-flow APIs with the current verified updater package.

---

# Historical v0.1 model-only receipt (not current verification)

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

The original historical examples/DryRunConsumer.wang (at the pinned GUI commit linked above) ran in an ordinary installed typed project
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
with the historical examples/DryRunConsumer.wang as src/Main.wang and the two exact
historical manifest/lock files in a new owned ordinary package.

### Apple scalable stock0 follow-up

The unchanged historical `examples/DryRunConsumer.wang` exact v3 locks (GUI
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

Canonical package source/lock migration: exact Installer/Trust `4afd967f11e4e2925ed4823790a93b60479dfa34`, no generation authority change. Current strict ownership 5 modules/188 functions/46 structs; focused VM/native each 6/6 on exact primary stock0 compiler b7c9c8a6. Earlier signed evidence remains historical.

Current active canonical installed consumer: GUI `76485c6d5b0c9fb47ea6d399579cf9ae1219ac9d`, installer root+trust `4afd967f11e4e2925ed4823790a93b60479dfa34`, normal exact v3 lock. Actual clean runtime b7c9 stock0 Apple arm64 artifact `02a3f84cbddb2cc06293a08c59c000fc8a71790199874e3c3857ad6eb960cf4d`, strict9m/393f/81types; exact 691200-byte GPU hash `0912b04e2c9786ce96b3f90e09f2324bc41817a522cc3d21fd603d12d56d6c65`, verified generation `7c540f1d746ae90cc6f22eb159c91eac5048be28b59838e0b4fdd4431aefced9`, four hits, ReplacementOnRestart preview only. No install/update/protected commit. Prior source/lock receipts are historical.
