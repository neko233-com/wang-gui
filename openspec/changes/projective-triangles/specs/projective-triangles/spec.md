# Projective triangles

## Purpose

Render projected mesh faces with arbitrary texture coordinates in the same ordered region batch as rectangular sprites.

## ADDED Requirements

### Requirement: Atlas-local triangle mapping
The batch SHALL accept three projected vertices of either winding, each with panel-local pixel x and y, camera depth w, and UV relative to the selected pixel rectangle from top left (0,0) to bottom right (1,1). It SHALL translate positions by the current origin once, interpolate by reciprocal depth and apply the current filter and clip.

#### Scenario: Cropped mesh
- **WHEN** a translated view submits a triangle with fractional UVs and unequal depths
- **THEN** the selected rectangle supplies perspective-correct samples inside the clipped triangle and pixels outside it are unchanged

### Requirement: Ordered shared edges
The batch SHALL composite straight RGBA multiplied by RGB and opacity in submission order with ordinary and projective quads. Identical shared vertices of adjacent triangles MUST give single coverage along the interior of the common edge.

#### Scenario: A translucent attachment
- **WHEN** two triangles partition a rectangle with equal tint and alpha over an opaque background
- **THEN** pixels centered on the shared diagonal have neither a gap nor stronger opacity than neighboring samples

#### Scenario: Subsequent region
- **WHEN** an ordinary region overlaps a preceding tinted triangle
- **THEN** it renders without inheriting the tint and batch exit restores previous drawing state

### Requirement: Atomic validation
A triangle SHALL return false without submission for an absent or mismatched batch, invalid texture, empty or out-of-range source, zero projected area, nonfinite data, translated coordinate magnitude above 1e12, w outside [1e-12,1e12], UV outside [0,1], RGB outside [0,16777215] or opacity outside [0,255]. Valid input SHALL return true even at zero opacity.

#### Scenario: Invalid last vertex
- **WHEN** the last UV is invalid between two valid submissions
- **THEN** no vertex is emitted for the rejected triangle and subsequent geometry is unaffected

#### Scenario: Invisible input
- **WHEN** a valid triangle with opacity zero is submitted
- **THEN** the call succeeds without changing the image
