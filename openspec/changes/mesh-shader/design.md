## Context
The Windows host already owns a WGL compatibility context, fixed function mesh submission and straight RGBA textures. Its Ptr call ABI accepts integer/pointer arguments, not mixed float registers.

## Goals / Non-Goals
Keep the existing mesh transform, vertex/normal streams, depth and clip. Offer a small reusable scoped program, not a material parser, shader generator, arbitrary user-code loader or replacement renderer.

## Decisions
- Resolve WGL functions only with a current context; reject missing/sentinel results. Compile trusted GLSL 1.20 strings, collect bounded driver diagnostics, delete intermediate objects. No fallback.
- Cache uniform locations per program, including inactive -1. Convert finite double components to float32 in Wang and use a reusable pointer with glUniform4fv rather than a mixed-signature ABI call.
- Save the previous program explicitly. Use compatibility stacks for mesh and texture state, including the selected texture's own parameters. Bind unit zero with repeat and linear filtering, without any color-space conversion. Blank means no texture, not a generated white pixel.

## Risks / Trade-offs
A shader belongs to its creating context and thread. Document single-window scope ordering and release before shutdown. The stack and state queries cost more than assuming default bindings, but keep subsequent ID draws, other textures and UI independent. Verify with actual GPU readback on both Wang execution paths.
