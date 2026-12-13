## Why

A captured drag must end where the button was released, even when a newer cursor position is available by the next render frame.

## What Changes

Provide opt-in, signed client coordinates for Windows move and left-button-up messages. Do not own capture or change event routing for idle windows.

## Capabilities

### New Capabilities

- `drag-samples`: Window-scoped samples for captured drag gestures.

## Impact

Only the public Wang GUI facade and its Windows x64 host. No plugin, process-wide input hook, or new dependency.
