## ADDED Requirements

### Requirement: Depth-tested meshes

The implementation SHALL expose a native GPU triangle pass for prevalidated float32 streams with optional indices and normals.

#### Scenario: Real project

- **WHEN** an application mixes 3D geometry and 2D controls
- **THEN** render with depth, then restore the 2D drawing state without a software fallback
