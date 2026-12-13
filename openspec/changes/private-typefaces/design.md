## Context

Readable authoring tools require bilingual faces without changing the OS font list.

## Decisions

Only load fixed TrueType files adjacent to the executable. On failed registration retain the previously selected face. Cache invalidation after a successful change precedes the next frame.
