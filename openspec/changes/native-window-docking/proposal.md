## Why
Independent tool windows must survive changes of GPU context, pointer ownership and layout. A fixed set of panes cannot represent a nested workspace.

## What Changes
- Isolate native windows, rendering state and message delivery on a UI thread.
- Add a forest of split and tab groups, cross-window drag sessions and a standalone terrain workspace.

## Impact
Version 0.2.0. Public facade additions, updated host records, independent test fixtures and Windows probes. No additional runtime dependency.
