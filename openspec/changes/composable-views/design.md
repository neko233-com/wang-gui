## Decisions
Use positive pixel offsets and half-open rectangles. Keep active scissors separate from saved scope bounds. An empty intersection must never disable GL scissoring. Popup placement uses the window as its containing block. Selection stays in the application.

A sparse segment index tracks deviations from row estimates. Text widths come from the caller's measured clusters. A per-view cache propagates invalidation up the ownership tree, coalesces requests and retains box and label commands. The current swapchain still needs full replay for each presented frame.

## Ownership
src/gui.wang exposes the package facade. viewport, virtual_list, tracks, events, text_flow and retained are independent modules with corresponding tests. windows.wang remains the only OS boundary.

## Risks
Unicode segmentation and shaping, OS-level pointer capture and native scheduling belong to the host. No new platform, screen reader integration or partial swapchain presentation is implied.
