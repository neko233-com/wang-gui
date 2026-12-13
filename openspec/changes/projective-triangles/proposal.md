# Proposal

## Why

A mesh or clipped attachment can contain arbitrary triangles whose texture coordinates are not quad corners. Drawing them as quads loses mapping information and can blend overlapping fragments twice.

## What Changes

- Add an origin-aware projective triangle with per-vertex atlas-local UVs in the existing region batch.
- Reject invalid submissions atomically. Preserve ordering, tint, opacity, filters, scissor and existing quad behavior.
- Provide no-window contract tests, an independent Windows GPU pixel probe and documented verification commands.

## Capabilities

### New Capabilities
- `projective-triangles`: ordered perspective-correct texture triangles with arbitrary bounded UVs.

### Modified Capabilities

None.

## Impact

Only wang-gui: src/gui.wang, src/windows.wang, tests/, README.md and this change. No new dependency, runtime, foreign glue or software renderer. Consumer-side projection, triangulation and asset validation remain external.
