## Why

Readable authoring tools require bilingual faces without changing the OS font list.

## What Changes

Process-private CJK font selection

## Capabilities

### New Capabilities
- `private-typefaces`: Process-private CJK font selection

## Impact

Only load fixed TrueType files adjacent to the executable. On failed registration retain the previously selected face. Cache invalidation after a successful change precedes the next frame.
