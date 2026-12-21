## ADDED Requirements
### Requirement: Preserve channels across GL dispatch
The native host SHALL deliver each component to glColor4ub in the range 0..255 for projective quads and triangles.
#### Scenario: Textured primitives
- **WHEN** a white texture is drawn with white or multichannel tint
- **THEN** captured pixels match the tint with the requested opacity and subsequent plain regions remain white
