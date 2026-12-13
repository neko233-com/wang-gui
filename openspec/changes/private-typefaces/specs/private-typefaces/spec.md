## ADDED Requirements

### Requirement: App-local typefaces
Windows views SHALL support switching between packaged bilingual fonts.

#### Scenario: Switch
- **WHEN** a different packaged typeface is selected
- **THEN** privately register the new font, invalidate label textures, redraw and release old registrations

#### Scenario: Missing font
- **WHEN** the file is missing or cannot be registered
- **THEN** keep the previous font
