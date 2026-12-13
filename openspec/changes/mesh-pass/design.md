## Context

Depth-tested meshes. No runtime execution of authored files.

## Decisions

Expose a native GPU triangle pass for prevalidated float32 streams with optional indices and normals. Separate parsing from platform drawing. Caller owns checked buffers for synchronous submission. Cache per document rather than decoding per frame.

## Risks / Trade-offs

Geometry and color only. Not a replacement for full player material and behavior preview. Windows only.
