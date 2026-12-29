---
name: wang-font
description: Use the Wang font subpackage and its explicit font identity, DPI, mask cache and text quality acceptance boundaries.
---

Read `font/AGENTS.md`, `font/PLAN.md`, and `font/README.md`. Use exact reviewed stock0 packages and authorized font paths. Current font engine admits only pinned NotoSansSC and bounded simple contours/kerning. `DevicePpemQuarter`, `DevicePositionFromUnits`, `RasterScalarDevice`, `OpenCachedNotoSansSC` produce exact physical masks; no bitmap upscaling, implicit font/style substitution or hidden fallback. Close cache/face and use immutable copies. General custom fonts, hinted text, complex shaping, fallback, atomic font/atlas generation switching and batched renderer proof remain required and unverified. A future mature engine must be compiler-owned stock0 with exact reproducible asset/version/license/ABI, not consumer C tools or archive flags. Use optional maintainer reference crops only for independent quality evidence, never a runtime dependency.
