# Design

## Context

See proposal.md. The Windows host already emits ordinary and projected quads into a GL_TRIANGLES batch with a saved texture, blend state and active clip.

## Goals / Non-Goals

Use the same API conventions, vertex precision and state for all three primitives. No mesh asset parsing, scene projection, depth sorting, near-plane clipping, extra renderer or platform expansion.

## Decisions

- Accept three scalar (x,y,w,u,v) groups. Avoid borrowed buffers or a heap allocation per vertex. Translate only x and y at the facade.
- Check the entire draw before tint or vertex calls. Reuse rectangle and corner bounds, check NaNs before ordered comparisons, and use signed area only for the projected triangle. A constant UV is a valid swatch.
- Map each UV to (offset + span * uv) / imageExtent. Emit through the same homogeneous vertex helper as projected quads, rather than subdividing on CPU, faking a collapsed quad or changing shader state.

## Risks / Trade-offs

- Divergent shared vertices can crack → callers must reuse identical projected coordinates and depths; probe translucent coverage on and beside a shared edge.
- Atlas filtering across cell boundaries → keep existing edge convention and advise padding for linear filtering.
- Device-specific precision → compare interior samples away from nearest-texel ties; allow one channel value of rounding for blending and filtering.
