# Wang GUI agent inspector (opt-in Dev entry)

This independent Wang subpackage has no dependency on ordinary `gui` and is not imported by it. Add `gui_dev = { git_package = { origin = "https://github.com/neko233-com/wang-gui", branch = "main", subdir = "dev" } }` to an app's declared dependencies and explicitly install/pin its reviewed commit. Only a separate Dev entrypoint may `import gui_dev;` the normal Release entry must not import it or launch an inspector. It can share application drawing and action code, not inspector transport. Use the same compiler/source/lock in paired package tests.

## Session and action API

- `Open(instance,token,address)->Session`: name 1–64 ASCII letters/digits/`-_`, exactly 64 lower-case hex token, literal `127.0.0.1:0` (ephemeral) or explicit port. No public bind, no remote address, no arbitrary hostname. The trusted launcher must create fresh 256-bit cryptographic token in a private instance-owned directory with restricted access; read the token into the Dev app from an owner-only file, never pass it in argv or print it. `Address()` returns loopback endpoint, `IsOpen()` reports creation. A bind failure is a startup failure, not a reason to attach elsewhere.
- `Control {Id,X,Y,Width,Height}`: use the actual visible, clipped, enabled current native hit rectangles in paint/hit order (later is topmost). IDs are caller-owned stable semantic strings, 1–256 UTF-8 bytes, no ASCII controls. `Publish(width,height,controls)` or `PublishContext(width,height,controls,context)` takes an owned snapshot; at most 4096 elements and 16384² viewport, context ≤4096 bytes, JSON content ≤2 MiB. The context is an app-selected bounded summary string, never arbitrary project contents. `Frame()/Fingerprint()` identify exact published frame; hash includes instance, revision, controls and context. Publish only after a real coherent draw/present or semantic update, not a separate idle animation clock unless intentionally invalidating old requests. A failed publish invalidates previous frame.
- Optional `Semantic {Id,Ordinal,Role,Label,States,CanActivate}` and `PublishSemanticContext(width,height,controls,metadata,context)` enrich the exact same clipped snapshot. Each supplied metadata row matches one unique existing ID/ordinal; omitted rows retain `control` role, ID as label, `enabled` and `activate`. Labels use 1–256 UTF-8 bytes without ASCII control characters; states are at most eight unique entries from `enabled`, `disabled`, `readonly`, `selected`, `expanded`, `collapsed`, `checked`, `unchecked`, `focused`, `busy`, with contradictory pairs refused. Roles are `control`, `button`, `tab`, `treeitem`, `menuitem`, `slider`, `textfield`, `checkbox`, `link`, `canvas`, `splitter`, `listitem`, `label`. Disabled/readonly/busy or label controls cannot advertise activation; `CanActivate=false` rejects an action even with correct token/frame/hit. This is app-authored semantic metadata, not an OS accessibility tree or automatic UI text extraction. The snapshot owns copies of states and includes metadata in its fingerprint.
- `Poll()->Request` is nonblocking and serialized; call on owner UI loop. It accepts one client and polls small bounded progress per call; no background GUI threads. `inspect` and `query` return automatic responses. Action/capture/close return `Ready=true` with `Operation`, `Id`, zero-based per-ID `Ordinal`, and validated `X/Y`. Only call explicit application actions authorized by your Dev entry; no arbitrary commands/eval or filesystem access. On action, old frame invalidates immediately. Redraw/present and publish coherent context before `Reply(ok,code,data)` (application-defined bounded data string; safe 1–64 ASCII code). Capture uses a fixed app-owned path and actual framebuffer, never a caller-provided path. Close: reply then advance `Flush()` until done before `Close()`. `Flush()` drains or times out a peer, not proof the client got the reply; a client that loses response must inspect again, not replay a mutation. `Close()` closes only this session and accepted peer.

## Local one-line JSON protocol (UTF-8)

Connect to the exact instance endpoint, one request/response per TCP connection; request must end with LF, ≤4096 bytes before LF, response ≤2,100,000 bytes. Unknown, duplicate and non-exact numeric keys are rejected. One peer lifetime 2 seconds monotonic; stalled peer is closed. No token echo; unauthenticated errors expose only `ok` and `code`.

- Inspect: `{"instance":"demo","token":"<64-hex>","op":"inspect"}` → `{ok,code,instance,frame,fingerprint,width,height,controls,context}`. Controls report ID, ordinal, x/y/width/height, role, label, states and available actions (currently only `activate`, or empty). Context is a quoted string and may hold app-defined JSON; it is not executable.
- Token-efficient read-only query: `{"instance":"demo","token":"<64-hex>","op":"query","role":"tab","limit":16}` accepts optional exact `id` and/or `role`, `limit` 1–128 (default 32), `offset` 0–4096 (default 0). Response includes `total`, `offset`, `nextOffset` (-1 at end), viewport and bounded `controls`, current `frame/fingerprint` but omits unneeded context. To fetch later pages, send the exact returned frame/fingerprint and `offset=nextOffset`; changed snapshot rejects `stale-frame`. No action/coordinates or arbitrary code; legacy inspect remains compatible.
- Action: `{"instance":"demo","token":"<64-hex>","op":"action","frame":1,"fingerprint":"<exact returned SHA256>","id":"edit","ordinal":0,"x":120,"y":42}`. Ordinal optional for unique ID; ambiguous IDs reject with `candidates`, never silently pick last. x/y optional pair; otherwise center. Outside, occluded (later hit), or metadata-disallowed activation rejects. Exact revision/fingerprint required; stale/unpublished frames reject.
- Capture/close: same instance/token/frame/fingerprint, `op` named `capture` or `close`, no action ID or coordinates. Response app decides `ok`, safe `code`, and string `data`. Session does not accept arbitrary paths from client.

This is a local Dev capability, not a multi-user authentication service, OS accessibility bridge, or unrestricted physical input injector. The caller scopes its filesystem and process lifecycle; token shape validation is not token generation. Release must be tested as an independent packaged entry to establish inspector omission. No network outside 127.0.0.1, no discovery of other apps, no retries of unknown-outcome mutations.

## Verification

At repository root: `wang check dev/tests/DevProtocolProbe.wang`; `wang build-bin dev/tests/DevProtocolProbe.wang --backend native --no-plugins -o <owned temporary dir>/probe`; then `python3 dev/tests/VerifyProtocol.py <owned temporary dir>/probe/wang-gui-dev` (Windows executable suffix as applicable). Actual M4 packaged native fixture used two isolated instances, independently generated private tokens, split TCP requests, auth denial, exact duplicates, stale/fingerprint checks, clipped/occluded hit validation, UTF-8 ID, bounded slow client timeout, scoped context and clean close. Extended native proof includes exact role/ID query, bounded pagination and stale page refusal, immutable state snapshot, disabled action refusal and unauthorized cross-instance query. `dev/tests/SemanticMetadata.test.wang` strict VM/native validates malformed/unmatched/duplicate/conflicting metadata, unchanged revision on invalid publish. Strict ownership passes. Actual GUI integration/capture and separate installed Release entry are consumer gates; the headless transport proof does not claim physical mouse/focus or complete app lifecycle.

## Version-pinned Dev / Release tool

Use the separate host-side Python 3.11+ tool [scripts/gui_dev.py](../scripts/gui_dev.py). It invokes the actual Wang compiler and manages only its directly launched application; it is not a GUI runtime bridge. The workflow is informed by the pinned [MyGo CLI reference](https://github.com/neko233-com/skill233-mygo/blob/32395cfdae08cc98821c779d041861368e41add5/mygo-app/references/cli.md) and [agent tooling notes](https://github.com/neko233-com/skill233-mygo/blob/32395cfdae08cc98821c779d041861368e41add5/mygo-app/references/agent-tooling.md): explicit project tool pin, Dev inspector, safe candidate-before-restart and independent Release output. Wang does not require Go or MyGo.

Create independent app manifests and exact lock files, with the appropriate `[package].entry` already set: Dev declares locked `gui_dev`, Release omits it. An ordinary candidate directory is required for typed Git subpackages; never compile a bare standalone file to bypass dependency scope. Install the exact declared dependency pins beforehand. The wrapper never requests a lock update or writes original project files.

Example, from an application's root (set paths to your reviewed compiler, profile files and existing output parent):

```sh
WANG=/absolute/path/to/wang
SHA=$(shasum -a 256 "$WANG" | cut -d' ' -f1)
TOOL=/absolute/path/to/wang-gui/scripts/gui_dev.py

# Foreground: one private instance, only repeat rebuild after a complete batch.
python3 "$TOOL" dev --project . --compiler "$WANG" --compiler-sha256 "$SHA" \
  --profile dev --manifest profiles/Dev/wang.toml --lock profiles/Dev/wang.lock \
  --entry src/EditorDevMain.wang --source src --output-root /private/owned/DevEditor \
  --instance editor-dev

# Separate terminal: all responses are JSON, never the capability token.
python3 "$TOOL" status --output-root /private/owned/DevEditor
python3 "$TOOL" inspect --output-root /private/owned/DevEditor
python3 "$TOOL" logs --output-root /private/owned/DevEditor
python3 "$TOOL" rebuild --output-root /private/owned/DevEditor
python3 "$TOOL" stop --output-root /private/owned/DevEditor

# Independent native Release package: no Dev dependency, token, or supervisor.
python3 "$TOOL" build --project . --compiler "$WANG" --compiler-sha256 "$SHA" \
  --profile release --manifest profiles/Release/wang.toml --lock profiles/Release/wang.lock \
  --entry src/EditorMain.wang --source src --output-root /private/owned/ReleaseEditor
```

The `dev` command prints one readiness JSON and stays in the foreground until `stop` (or SIGINT/SIGTERM). `status` contains `running`, `instance`, `run`, `generation`, `artifact`, `sha256` and `exit`. For `action` and `capture` use the current `inspect` values: `--generation GEN --frame FRAME --fingerprint EXACT`; `action` also needs `--id ID` and optional `--ordinal N`, `--x X --y Y`. Every command also needs the exact `--output-root`. Never automatically replay a lost action response. Old generation commands fail before forwarding even if frame/context happens to match a restarted instance. Captures remain inside the current private run directory; explicitly retain a wanted screenshot before restart or stop.

### Candidate, safety, and resource limits

- Compiler SHA-256 is checked before and after build. Snapshot explicit `--source` roots (only .wang files, max 4,096 files, 64 MiB total / 8 MiB per file; symlinks, reparse points, hidden/generated entries and overlapping paths refused). Repeat `--source` for separated source roots. This is an explicit batch, not an implicit file watcher or whole-project transactional snapshot. Complete edits before calling rebuild; packaging other runtime assets/installers or OS signing is separate.
- Snapshot manifest and lock, build ordinary isolated candidate `wang build ... --target native --mode app --no-plugins --error-format json`. No VM fallback. Verify actual package retention and image length/hash; Release cannot declare or retain the inspector. Published generation contains executable, package report and exact receipt only (no source, object/cache, logs or token). Atomic pointer is `current.json`. Failed compilation returns bounded diagnostics and retains previous current artifact and process. A new Dev app must publish readiness and answer exact authenticated inspection before atomically switching the current generation and closing the old owned process. No state migration or HMR claim. App-owned process startup timeout 15s; build timeout 1–180s, 90s default.
- An output root is a new private directory (existing parent required) or a previously owned same-profile root; never use another project's or mixed Release/Dev directory. Each active Dev instance owns its own root and build lock. No global process scan, process-name kill, stale-PID guess, arbitrary command/eval or public listener. The supervisor uses direct child handles, exact authenticated close, bounded wait/terminate/kill of that child's own process group, and reaps. On unclean external supervisor death, refuse the stale lock; investigate the exact owned root/process manually rather than killing by name.
- Each Dev generation creates a new 0700 run directory, private 0600 random 256-bit token, private data/cache/temp subdirectories and explicit `WANG_SANDBOX`. App arguments contain only session root, instance, literal loopback address, not token. A separate authenticated supervisor also binds only literal loopback and uses a separate private capability. Its request line is 4 KiB with an absolute bounded read deadline. App stdout/stderr are drained into a 64 KiB memory-only tail; capability-bearing output is refused/redacted. App-owned temporary run/capture/token files are deleted on successful restart/stop. Do not put user documents there. The final package generation is retained; only the exact previous owned generation is cleaned.
- Current supervisor/private-directory/pipe/process-group proof is POSIX, actual **macOS arm64**. Windows DACL and process supervision require a separate verified implementation; this tool refuses unsupported hosts rather than treating chmod as a Windows ACL. No Linux GUI/physical-input, install/sign/notarize or cross-platform supervisor claim.

Actual consumer acceptance from the Wang GUI root using the selected compiler

```powershell
$w = & ./scripts/resolve-wang.ps1
python3 dev/tests/VerifyDevTool.py --project ../OpenSpine --compiler "$w"
```

The verifier snapshots only explicit source/profile files into an owned temporary project and copies the selected compiler; it builds native Dev and Release, checks real GPU BMP capture, intentionally breaks only the copied Dev entry, verifies old generation remains running, restores complete source batch and verifies fresh generation/token/run, rejects stale generation, closes/reaps its own app and verifies temporary cleanup. Release is independently packaged and rejects a Dev argument. The original project is never changed. No GitHub Actions or large test assets.

Final actual copied OpenSpine consumer receipt, Mac arm64, compiler SHA-256 `b442c93c1886ce54aed93415fa5cf2597447f93d72daecc2fcd92813f515e0af`: all acceptance gates passed, including bounded redacted logs and independent profile-root refusal. Release executable SHA-256 `a685d71f860b5fef6834e543bb5f9364dd03d493c514e12ae40383cb56b1bfa8` in this fixture. This records the verified app build, not a published binary or generic platform signoff.
