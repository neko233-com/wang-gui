## ADDED Requirements

### Requirement: Per-frame passive hover
The UI SHALL let a control opt in to passive hover sampling independently of registered resize zones.

#### Scenario: Menu without dividers
- **WHEN** a frame registers hover sampling and the next poll observes a client mouse move with no drag sampling
- **THEN** expose the latest signed coordinates through host.hover_x and host.hover_y with host.hover true without assigning a key, clicking a target, or taking control of the cursor

#### Scenario: Menu closes
- **WHEN** a new frame begins without requesting passive hover
- **THEN** only existing resize tracking may request client hover; normal mouse and drag delivery remain unchanged
