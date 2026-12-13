## ADDED Requirements

### Requirement: Opt-in drag samples
Windows GUI polling SHALL expose client drag events only while enabled for the addressed window.

#### Scenario: Default or disabled
- **WHEN** a caller has not opted in or has disabled sampling
- **THEN** polling keeps its previous input and target behavior

#### Scenario: Captured release
- **WHEN** the caller enables sampling and this window receives mouse moves or a left-button release
- **THEN** poll returns key 512 or 514 with signed client coordinates from that message, without hit targeting or consulting a later cursor position

#### Scenario: Ordered delivery
- **WHEN** a burst of moves precedes a release, Escape or a different window's message
- **THEN** coalescing is bounded and never searches past the intervening event, and an earlier release remains observable before any later move
