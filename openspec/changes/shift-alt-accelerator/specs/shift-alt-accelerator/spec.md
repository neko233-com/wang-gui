## ADDED Requirements
### Requirement: Shift Alt accelerator
An opted-in poll SHALL return only the first press of the configured Shift+Alt letter for its own window, with no Ctrl or translated text.
#### Scenario: Repeated letter
- **WHEN** a held accelerator delivers repeated system key-down
- **THEN** no second command is returned
#### Scenario: Default polling
- **WHEN** the existing poll API is called
- **THEN** the new accelerator is disabled
