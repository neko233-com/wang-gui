## Context
The Windows backend uses a hardware OpenGL compatibility context. Texture and mesh drawing must be interleavable with 2D geometry.

## Goals / Non-Goals
Fewer calls without foreign glue, software fallback, per-frame allocations or changes to the public drawing API. Not a new platform port.

## Decisions
Group by topology in bounded runs; never sort. Flush before state changes, capture, swap and mesh drawing. Prefer interleaved vertex/color client memory if measured faster. Record submission counts per frame.

## Risks / Trade-offs
Extra CPU writes may offset call reductions. Compare a deterministic dense panel before/after on the same machine with warmup, a draw count and bytewise RGB readback; also run label and mesh samples.

## Decision after profiling
Reject the CPU-packed client array experiment: same pixels but about 4 ms CPU submission on the test machine. Use bounded driver-managed compatibility runs instead. Flush before every GL state transition and before texture upload/disposal through the toolkit. No native buffer allocation or external bridge. See README and build/batch-final.json for the paired experiment.
