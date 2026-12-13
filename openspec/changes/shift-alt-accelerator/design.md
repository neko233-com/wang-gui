## Context
Win32 sends system keys rather than normal key-down for Alt chords.
## Goals / Non-Goals
Do not install hooks, change global inputs or translate global hotkeys.
## Decisions
Check target HWND, A-Z key, modifiers and prior-down bit before text dispatch. Retain the old pump for all unrelated input.
## Risks / Trade-offs
Only one opted-in letter at a time, not a full key mapper. OS-reserved shortcuts can still be intercepted before delivery.
