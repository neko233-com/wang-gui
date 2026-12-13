## ADDED Requirements

### Requirement: Absolute 2D panel origin
The facade SHALL allow the caller to set a view-local signed physical pixel translation which replaces the previous translation until reset or the frame ends.

#### Scenario: Drawing a panel twice
- **WHEN** a panel is drawn at two origins
- **THEN** every primitive vertex, clip destination, cached and uncached label, image and texture destination receives its current origin exactly once, without changing dimensions or texture sources

#### Scenario: Targeting controls in a relocated panel
- **WHEN** a local hit region and resize hint are registered and the origin subsequently changes
- **THEN** their saved client bounds remain fixed, and the existing global hit order and unmodified window event coordinates determine the winner

#### Scenario: Returning to client coordinates
- **WHEN** a caller sets (0,0), begins a frame or presents a frame
- **THEN** the view origin is zero and other views are unaffected

#### Scenario: Integrating 3D with overlays
- **WHEN** a caller submits a mesh during a translated panel pass
- **THEN** the mesh matrix remains in client coordinates, and an already applied scissor remains active until explicitly changed
