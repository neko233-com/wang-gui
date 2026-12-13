# Projective regions

## Purpose

Allow native GPU views to composite cropped texture attachments on projected planes and translated panels without CPU rasterization.

## ADDED Requirements

### Requirement: Projected atlas sampling
A region batch SHALL accept a source rectangle in texture pixels (left, top, width, height) and four (x, y, w) destinations corresponding to top-left, top-right, bottom-right and bottom-left. The view origin SHALL translate each screen point once. Sampling SHALL use positive camera depths for perspective correction and honor the batch filter and current clip.

#### Scenario: Unequal depths
- **WHEN** the caller supplies different corner depths
- **THEN** each triangle on the 0–2 split interpolates normalized source coordinates weighted by reciprocal depth, without sorting the submissions

#### Scenario: Orthographic and mirrored
- **WHEN** a translated panel submits a convex quad of either winding at unit depths
- **THEN** the selected texture region maps affinely per triangle, and pixels outside the clip stay unchanged

### Requirement: Ordered modulation
The batch SHALL multiply straight texture RGBA by 24-bit RGB and 8-bit opacity, blend over earlier draws in submission order and restore the previous drawing state on exit.

#### Scenario: Interleaved calls
- **WHEN** overlapping tinted attachments are followed by a plain region in the same batch and controls after the batch
- **THEN** later attachments composite over earlier ones regardless of camera depth, the plain region remains untinted, and controls retain their own colors and clip

### Requirement: Atomic rejection
A projective submission SHALL return false without drawing when the live texture does not match the batch, the source is empty or out of bounds, RGB or alpha is out of range, the quad is nonconvex or degenerate, or a coordinate or depth is outside the documented finite range.

#### Scenario: A bad corner between valid attachments
- **WHEN** one depth is zero or a corner crosses the opposite edge
- **THEN** no fragment from the rejected attachment is visible and the next valid attachment draws normally
