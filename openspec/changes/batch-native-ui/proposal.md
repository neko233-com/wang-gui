## Why
Each rectangle, triangle or line currently dispatches its own OpenGL begin/end and color calls. Large panels pay repeated driver overhead.

## What Changes
Batch consecutive native primitives in Wang, preserving draw order, viewport clipping and actual GPU captures. Add an independent no-plugins workload.

## Capabilities
### New Capabilities
- native-ui-batches: bounded 2D submissions

## Impact
Only the Wang toolkit host and examples; no changes to Wang core or editor call sites.
