## Decisions

Translate destination coordinates in the Wang facade, before 2D submission. This leaves existing batching, text cache keys, texture coordinates and 3D state unchanged. Composite widgets call the primitives without additional offset. Both resize and hit rectangles are converted at registration; poll still reports raw client coordinates. Clip is an absolute scissor after submission, not a stack.

## Risks

Code using raw pointer coordinates for panel-local math must explicitly subtract the panel origin. Overlays and 3D must not inherit a panel's scissor accidentally: clear it and reset the origin before drawing global UI. Keep coordinates within native signed pixel range.
