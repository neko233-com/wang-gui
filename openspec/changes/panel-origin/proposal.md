## Why

In a multi-pane desktop editor a view needs to move between dock positions without duplicating every child coordinate calculation. Moving only the drawing leaves clickable regions at the old position.

## What Changes

Expose absolute per-frame 2D origins on Ui. Translate vertices, clip and blit destinations, hit bounds and cursor hints once, without changing input coordinates or 3D matrix submission.

## Capabilities

### New Capabilities

- `panel-origin`: client-space translation for independently placed panels.

## Impact

Pure Wang facade only. Consumers using Ui literals must initialize the two new fields to zero. Public constructors do this automatically.
