## Why
A white projective tint can turn a textured hand card red on Apple Silicon.
## What Changes
Pass each color argument in byte range, with GPU readback on a generated white texture.
## Capabilities
### New Capabilities
- `projective-tint` verifies RGB modulation for perspective drawing.
## Impact
Host dispatch and a standalone hardware test. Public signatures stay unchanged.
