## 1. Windows drag event stream

- [x] 1.1 Add opt-in UI and host routing with signed coordinates and ordered move coalescing.
- [x] 1.2 Verify window isolation, press/release boundaries, keyboard cancellation and default behavior with a local message probe.
- [x] 1.3 Document capture ownership and run existing interpreted and native suites.

Windows x64 native smoke: `tests/drag_samples.wang`, 300 posted moves, child boundary, Escape and both signed extremes, `Drag samples HWND PASS`. Existing suites: 5/5 interpreted, 5/5 native.
