## 1. Implementation
- [x] 1.1 Isolate HWND polling, WGL resource ownership, ordered batches and shutdown.
- [x] 1.2 Implement nested docking, group transfer, ratios, drag capture and layout restore.
- [x] 1.3 Exercise two independent windows and an interactive workspace.
- [x] 1.4 Verify interpreter/native and hardware regressions, review package and validate OpenSpec.

Windows x64, NVIDIA GeForce RTX 2080 SUPER. Both Wang runners passed 53 tests. Native probes covered interleaved readbacks, address-specific keyboard and mouse input, reopening, drag cancellation and the studio transfer loop. Projection and context key probes used a 1920×1080 client. See README for reproduction. Physical pointer input and other platforms were not tested.
