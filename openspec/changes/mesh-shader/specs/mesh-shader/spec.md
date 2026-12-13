## Purpose

Allow trusted application GPU programs to shade existing mesh streams without affecting unshaded mesh and UI rendering.

## ADDED Requirements

### Requirement: Explicit shader lifetime
Mesh shader creation SHALL require a current hardware context and return a nonempty error for unavailable entry points, compile or link errors. Temporary objects SHALL be deleted and program release SHALL be idempotent.

#### Scenario: Invalid source or incompatible stages
- **WHEN** compiling invalid GLSL or linking mismatched stage interfaces
- **THEN** the failure identifies the failed stage or link, no fallback program is bound, and a later valid program can still render

### Requirement: Scoped mesh program
A live shader SHALL accept named vec4 updates with per-program location caching and a borrowed straight RGBA texture on unit zero, using repeat and linear filtering. A blank texture SHALL bind zero. The pass SHALL retain depth and clip and restore caller state on exit.

#### Scenario: Program followed by picking and UI
- **WHEN** a pass samples outside the unit square, sets multiple uniforms, then ends before a plain mesh and UI overlay
- **THEN** repeated samples and updated uniforms are visible inside the clip, and program, texture bindings and parameters, client arrays, transform and color state are restored before the next draw
