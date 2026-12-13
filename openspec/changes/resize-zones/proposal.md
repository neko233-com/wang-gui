## Why

A draggable splitter looks identical to a panel edge unless the pointer signals its direction of travel.

## What Changes

Provide a frame-scoped resize hint. A later hit region covering the hint, such as a popup, takes precedence. No new click targets or pointer events.

## Capabilities

### New Capabilities

- `resize-zones`: Native horizontal and vertical resize cursors over opt-in client regions.

## Impact

Wang GUI facade and Windows x64 host. No project settings or OS-wide cursor changes.
