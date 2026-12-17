## 1. Toolkit
- [x] 1.1 Add independently configurable viewports, residual scrolling, scrollbars and root overlays.
- [x] 1.2 Add measured text flow, reusable tracks and indexed variable-height lists.
- [x] 1.3 Add focus scopes, shortcuts, pointer routing, cached commands and frame requests.
- [x] 1.4 Integrate the named package API and standalone workbench.
- [x] 1.5 Run interpreter/native tests, source boundary checks and Windows GPU probes.

Windows x64, Wang 1.0.0, RTX 2080 SUPER. Interpreter and native each passed 44 tests in 12 files including source policy. Native overflow_hwnd verified pixels, two-frame replay, resize clipping geometry in the companion unit tests and directed popup input. Workbench captured a 1264×761 backbuffer. No other OS tested.
