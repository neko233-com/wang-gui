## ADDED Requirements

### Requirement: Scoped resize cursors

The GUI SHALL support per-frame horizontal and vertical resize hints without changing the application's input stream.

#### Scenario: Hover a registered region

- **WHEN** the client receives a mouse move over a registered region
- **THEN** use the signed client coordinates in the message to select the topmost resize hint, using vertical motion for a horizontal separator and horizontal motion for a vertical separator

#### Scenario: Another control covers the separator

- **WHEN** a later hit overlaps the pointer position, or the next frame omits that hint
- **THEN** the next client mouse move no longer selects that resize cursor

#### Scenario: Other windows and gestures

- **WHEN** a move addresses another window, the caller is consuming drag samples, or the window never opted in
- **THEN** leave the cursor and existing event delivery alone; never poll the desktop pointer, take capture, or modify global cursor settings
