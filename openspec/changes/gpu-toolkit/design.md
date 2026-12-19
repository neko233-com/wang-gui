## Context

No extra compiled plugin should be necessary for a native Wang application.

## Goals / Non-Goals

Interactive, input-driven redraws, immediate component composition, retained text textures and a replaceable renderer. Windows x64 and macOS arm64 verified on hardware; Linux host implemented but awaiting Linux hardware evidence. No support claims for untested platforms or GPUI ABI compatibility.

## Decisions

Separate portable widgets and filtered row index from the platform module. WGL renders primitives and textures; GDI rasterizes only labels, GDI+ decodes images. Reject software drivers. Dispatch pointer hits front to back. Limit visible row work to requested viewport and GPU text cache to 320 textures.

## Risks / Trade-offs

Fixed pixels, basic keyboard handling and system font shaping do not constitute a complete accessibility or text-input stack. Platform backends need explicit native verification.
