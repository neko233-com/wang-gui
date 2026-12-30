# wang-gui-animation

- Latest official Wang 1.0.11 only, exact toolchain sidecar, CWANG=0. No compatibility aliases or external C compiler. Keep the optional package dependency separate from root GUI.
- Use explicit nondecreasing frame microseconds; no wall clock, invisible callbacks, hardware calls, or hidden implicit animation. Private state, stable IDs, explicit completion/cancel and release. Honor exact pinned easing dependency and verify locked source/authority without update.
- Test actual strict source and runtime on authorized standard free hosted runners after official release, no user's local routine compile. Do not publish test/throughput/allocator claims without receipt. Keep tiny arithmetic/clock/cap/ownership/failure controls and phase-push only reviewed source.
