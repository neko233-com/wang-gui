## Why
Different applications need reusable clipping, scrolling and focus behavior that do not depend on any particular engine, window layout or file format.

## What Changes
- Introduce nested viewports, anchored overlays, virtual rows, measured text flow, tracks and routed input.
- Reuse layout results and drawing commands across frames. Add a standalone signal browser.

## Impact
Additive package API and one new Ui field. No third-party dependency, build hook or alternative backend.
