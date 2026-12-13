## ADDED Requirements

### Requirement: Verifiable bilingual font files
The font bundle MUST include unmodified static TrueType files and corresponding license notices. Windows testing MUST verify private registration and actual selected face and glyph indices rather than rely on a family fallback.

#### Scenario: Chinese and English
- **WHEN** an app registers and selects each supplied family privately
- **THEN** representative Simplified Chinese text and Latin printable characters have valid glyph indices

#### Scenario: Distribution
- **WHEN** repackaging these assets with a desktop product
- **THEN** include both fonts and the corresponding copyright and OFL notices
