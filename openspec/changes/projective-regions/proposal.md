# Proposal

## Why

A rectangular sprite cannot represent a skewed or mirrored animation attachment, or preserve atlas coordinates after projecting a plane into a perspective view. Consumers need a GPU path that still follows their explicit draw order and existing panel clip.

## What Changes

- Add a conditional four-corner submission to the existing texture-region batch, with independent positive camera depths, RGB modulation and opacity.
- Preserve the behavior of ordinary regions mixed with the new submissions. Ignore invalid submissions without partially updating the stream.
- Document the contract and add a pure Wang backbuffer probe.

## Capabilities

### New Capabilities
- `projective-regions`: crop and tint texture regions on convex screen quads with perspective-correct sampling.

### Modified Capabilities

None.

## Impact

Only wang-gui owns this change: src/gui.wang, src/windows.wang, tests, README and this change directory. Existing application-level region calls remain source-compatible. No external package, shader compiler or software fallback. Windows x64 only; consumer integration is separate.
