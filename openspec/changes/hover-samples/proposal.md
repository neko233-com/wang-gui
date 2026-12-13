## Why
Searchable popups need pointer feedback even in a layout with no resize zones. Registering a fake separator would give menus incorrect cursor behavior.

## What Changes
Expose frame-scoped passive hover sampling via gui.hover_samples. Keep the existing Windows host sampler, signed coordinates and ordered input delivery.
