## ADDED Requirements
### Requirement: Bounded native UI batches
The host SHALL group adjacent solid primitives of matching topology while preserving submission order. All implementation code MUST be Wang, without plugins or fallback renderers.

#### Scenario: Capacity and state changes
- **WHEN** a frame exceeds the host batch limit and interleaves solids with clipping, labels, lines, meshes or capture
- **THEN** the frame matches the unbatched output and no primitive is split, skipped or reordered

#### Scenario: Successive frames
- **WHEN** a frame is presented without capture and a new frame begins
- **THEN** the host submits the tail before swap, resets counters and retains no queued vertices
