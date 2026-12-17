## Decisions
Use one CS_OWNDC HWND and one non-shared WGL context per view. Only the Windows host binds platform functions. Each solid batch has its own 4096-vertex buffer to avoid switching during glBegin. Texture and shader names are local to the creating context. Poll by HWND, preserving the existing child handling and signed capture samples.

Store window, panel and generational node IDs separately. Use iterative layout and probe in client space. The source owns capture, transforms each signed event to screen coordinates and checks the topmost window at that point. Preview never edits the tree. Apply the final release only once. Applications own panel content and create or retire independent windows.

## Ownership
src/windows.wang implements OS and GPU operations. src/gui.wang owns the public surface and drag state. src/dock.wang owns topology, geometry and serialization. examples/docking.wang composes the workspace. The tests directory separates pure cases and real HWND probes.

## Risks
The host has one event loop per UI thread. Clients must complete a texture or mesh pass before switching windows and release application-owned GPU objects while the owner is live. Tests use directed Win32 messages, not a physical mouse.
