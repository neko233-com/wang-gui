## ADDED Requirements
### Requirement: Addressed context commands
The Windows opt-in accelerator poll with a valid letter SHALL deliver Shift+F10 and the Menu key once before native menu handling for the addressed host.
#### Scenario: Keyboard menu
- **WHEN** the host gets either command without Ctrl or Alt, then repeats and release after Shift is up
- **THEN** one key event is delivered with no translated text, and polling reaches the next event without invoking the native menu
#### Scenario: Native dispatch
- **WHEN** the user presses ordinary F10 or uses unrelated system keys, default polling, or another window
- **THEN** the native dispatch path remains in use and no foreign keyboard menu command is routed to the opted-in host
