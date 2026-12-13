## 1. Implementation
- [x] 1.1 Add isolated Ui origin state and frame resets.
- [x] 1.2 Translate all 2D destinations and control bounds without changing input or meshes.
- [x] 1.3 Add pure and HWND/GPU cases and document the API.

## 2. Integrated verification
- [x] 2.1 Run Wang checks, interpreter and native suite and OpenSpec validation.
- [x] 2.2 Run the independent native window probe and inspect the GPU capture.

### Windows x64 · 2026-12-13

Using the sibling Wang release CLI, `check src/gui.wang` passed. `test tests` and `test tests --native` passed 11/11 each, with no skips or unsupported cases. `openspec validate --all --strict --no-interactive` passed 11/11.

The README's `origin_hwnd.wang` native probe passed on NVIDIA GeForce RTX 5070 Ti (WGL, plugins off). Pixel assertions and inspection of `build/origin/panels.bmp` showed matching clipped shapes, lines, labels, PNGs and regions at independent origins (16,16) and (222,64). A directed click at client (250,138) hit the right panel and retained its original coordinates. This is a Windows HWND result, not a cross-platform rendering claim.
