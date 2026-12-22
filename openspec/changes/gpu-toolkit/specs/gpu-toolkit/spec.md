## ADDED Requirements

### Requirement: Native UI composition
The library MUST use pure Wang code for all drawing, controls and OS bindings and reject software fallback.

#### Scenario: Standalone native window
- **WHEN** the sample runs on a supported GPU
- **THEN** draw real shapes and labels, support pointer targeting and expose the native renderer and backbuffer capture

### Requirement: Search and virtualization
A searchable control SHALL render only a viewport of filtered indices.

#### Scenario: Long filtered list
- **WHEN** selection moves beyond the viewport
- **THEN** clamp to the filtered range, keep the selection visible and reset the viewport when filtering changes

### Requirement: Source-only package regression check
The repository SHALL check its library sources and package declaration in Wang, keeping all platform calls in explicitly reviewed Wang host modules.
#### Scenario: A bridge is accidentally added
- **WHEN** a developer adds a foreign file to src, an external package dependency, a project build hook, or routes a control directly to an unapproved native library
- **THEN** the package check fails before accepting that change

### Requirement: Owner-scoped GUI state
The library SHALL keep retained command buffers, layout tracks, dock nodes, text lines and viewport frames in their respective owners.

#### Scenario: Reuse after invalidation
- **WHEN** a caller looks up an invalidated cache or dock handle
- **THEN** lookup returns a negative index without exposing a recycled object
- **AND** replay rejects an invalid cache handle
