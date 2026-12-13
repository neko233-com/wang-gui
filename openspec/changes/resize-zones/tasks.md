## 1. Frame-scoped native hints

- [x] 1.1 Add registration and topmost-hit tests.
- [x] 1.2 Resolve client hover independently of application input.
- [x] 1.3 Verify interpreted and native suites, real HWND behavior, and OpenSpec.

Windows x64 / RTX 5070 Ti: `tests/resize_hwnd.wang` observed both shared resize cursors, restored the class arrow after overlay or zone removal, preserved an unrelated I-beam on opt-out, and verified signed coordinates, child HWND, hit and drag behavior. `tests/drag_samples.wang` also passed. Interpreted and native: 7/7 each.
