## Why

Wang applications need a native graphical window with no second implementation language.

## What Changes

Introduce a small GPU view framework, host input and a virtual search control.

## Capabilities

### New Capabilities

- gpu-toolkit: Native window, geometry, GPU textures, input and virtual selection.

### Modified Capabilities

None.

## Impact

A separate pure Wang project; native backends bind OS functions via Ptr.
