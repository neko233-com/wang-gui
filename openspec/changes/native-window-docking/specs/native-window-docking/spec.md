## ADDED Requirements

### Requirement: Independent native windows
Every window SHALL have independent input, hit regions, a GPU context, textures and pending draw commands.

#### Scenario: Interleaved backbuffers
- **WHEN** two views paint and present in alternating order
- **THEN** each view reads its own pixels and a foreign texture cannot be released through that view

#### Scenario: Close one window
- **WHEN** a click or close is queued for a second view
- **THEN** polling the first leaves it pending and the surviving view continues rendering after the second closes

### Requirement: Nested workspace
A workspace SHALL support multiple roots, nested horizontal and vertical splits, tab groups, minimum extents and reversible layout storage.

#### Scenario: Transfer
- **WHEN** the user drops a tab or group on another leaf
- **THEN** center merges tabs, edges split the leaf and empty ancestors collapse without losing siblings

#### Scenario: Invalid restore
- **WHEN** a saved layout contains conflicting ownership
- **THEN** restoration fails without replacing the current layout

### Requirement: Captured native drag
The host SHALL use the source window's captured release position, including negative client coordinates, for the final drop.

#### Scenario: Detach
- **WHEN** the release falls outside participating windows
- **THEN** the application can place the transferred content in an independent native window

#### Scenario: Cancellation
- **WHEN** Escape or loss of capture interrupts a pending move
- **THEN** no transfer takes place and sampling ends
