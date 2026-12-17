## ADDED Requirements

### Requirement: Composable overflow
The toolkit SHALL resolve per-axis scrolling and inherited clipping consistently for painting, picking and resize zones.

#### Scenario: Nested scroll
- **WHEN** a child reaches its limit
- **THEN** the remaining pixel delta is available to the parent and only visible bounds receive input

#### Scenario: Popup
- **WHEN** a menu extends below its window
- **THEN** placement can flip or clamp independently of the parent clip and popping restores the parent

### Requirement: Scalable content
The package SHALL expose virtual rows, measured text layout, flexible tracks and explicit input routing through its entry.

#### Scenario: Scrolling
- **WHEN** a measured row above the viewport grows
- **THEN** the same logical row remains anchored unless tail following takes precedence

#### Scenario: Narrow label
- **WHEN** the available track is shorter than the text width
- **THEN** the caller can ellipsize without splitting a supplied cluster

#### Scenario: Modal
- **WHEN** a dialog is active
- **THEN** traversal stays in scope and closing can restore prior focus

### Requirement: Incremental views
The library SHALL support reusable commands, explicit invalidation and coalesced frame requests.

#### Scenario: Stable layout
- **WHEN** an unchanged layout receives a paint-only revision
- **THEN** unrelated views retain their geometry and commands and the host can replay the updated frame
