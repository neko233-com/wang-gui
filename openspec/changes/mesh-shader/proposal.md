## Why
The fixed-function mesh pass cannot express custom material previews. Applications need a scoped GPU program without losing the unshaded pick pass or 2D overlay state.

## What Changes
- Add reusable GLSL program creation and diagnostics, a scoped mesh binding with one borrowed texture and cached vec4 uniform updates.
- Exercise this opt-in path with a real WGL window, without changing existing callers.

## Capabilities
### New Capabilities
- `mesh-shader`: Trusted, programmable mesh shading and resource lifetime on the compatibility context.

### Modified Capabilities
None.

## Impact
Only src/gui.wang, src/windows.wang, the standalone Wang probe and documentation. Windows x64 only; no new runtime or package dependency.
