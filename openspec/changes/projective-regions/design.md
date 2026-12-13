# Design

## Context

The Windows host owns a compatibility WGL context. The 2D transform maps physical pixels into clip space. Ordinary regions already share a texture, scissor and blend mode between regions_begin and regions_end.

## Goals / Non-Goals

Share the same stream for tinted, mirrored and projected attachments without new dependencies. Projection, clipping against a camera near plane, ordering, atlas padding, animation and mesh depth testing remain caller concerns.

## Decisions

- Translate once in the UI facade. The host submits (x*w, y*w, 0, w) through glVertex4dv; the existing matrix and perspective divide recover screen positions and the GPU implements rational UV interpolation. A fixed 0–2 diagonal avoids the ambiguous split of GL_QUADS. Use two explicit triangles for ordinary regions as well so submissions can interleave without changing primitive mode.
- Cache dispatch addresses on the host and reuse its scratch space. Validate all four points and turns before any GL mutation. Both windings are allowed. Track the bound image id; stale, missing and mismatched submissions must not inherit an unrelated binding.
- Scope compatibility attributes around each batch, including sampler changes on the selected texture. Keep depth testing off and use straight source alpha. Tint is per submission; unmodified regions explicitly select opaque white.

## Risks / Trade-offs

- Six vertices instead of four per rectangle → retain a single begin/end per batch and avoid per-vertex allocations.
- Floating-point overflow or NaNs → require bounded screen coordinates and positive depths before multiplication, including origin translation.
- Linear filtering near adjacent atlas cells → sample the same normalized edges as ordinary regions; callers provide gutters or request point filtering.
- Platform-specific rendering → compare expected samples with a real Windows GPU backbuffer at 1920×1080 or larger, including filter, clip, source alpha, overlap order, invalid submissions and state restoration.
