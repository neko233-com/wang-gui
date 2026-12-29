# Font acceptance (independent package)

- [x] Exact pinned licensed NotoSansSC TTF held verification, simple outlines, deterministic 4×4 grayscale and exact horizontal scalar metrics/pair kerning; no general font/shaping assertion.
- [x] Exact winding sweep, 34.55× scoped native outline workload, identical admitted coverage and bounds, preserved cap.
- [x] Physical quarter ppem + quarter placement; 100/125/150/200% native-density specimen, 10/12/14px, exact bounded mask cache and independent reference crops. Existing pinned font only. No actual atlas batching/hint parity claim.
- [ ] Explicit caller-authorized arbitrary TTF and OTF/CFF/TTC face loading with exact byte digest and bounded malformed format rejection. Preserve honest format limits; no default OS substitution. Test two already licensed Noto Sans/Serif with distinct output and metrics.
- [x] Independent source-built static mature engine feasibility (FreeType2.15.0/HarfBuzz15.2.0, actual Apple only OS libs, two licensed fonts + temporary TTC face index/explicit fallback/combining/normal hint); exact [ProviderDesign](ProviderDesign.md), not a Wang provider.
- [ ] Mature pinned official text provider release custody and tighter HB/FT budget gates: actual hint/kerning/Unicode shaping, exact source+lock/license/static dependency provenance, target-specific in-tree typed provider and direct consumer stock0 with no user tools. Isolated maintainer prototype is not final bundled proof.
- [ ] Explicit fallback chain, complex-script shaping/direction/ligatures/combining marks/variation coordinates, bounded glyph/cluster output and metrics; report unsupported glyph/format instead of hidden OS fallback.
- [ ] Immutable content/face/physical size/phase/style/variation/render/fallback cache generations, atomic font switch after validation, old atlas/resources retained until old renderer frame retires, deterministic eviction, invalid/stale/failed switch leaves previous valid generation. Separate shape/layout cache keys.
- [ ] Exact compatible atlas packing and batched glyph quads for CPU/no-GPU and Metal/D3D12/WARP, actual pixel-quality/hint comparison and full cold/warm text/atlas/batch profiling; no inferred hardware parity.

- [x] Follow-up actual core39880b12 Apple arm64 font-only stock0 + independent pure `font-engine/` wrapper as scoped: existing licensed Sans/Serif custom face, held digest, explicit observed fallback and immutable caches. No GPU/mixed/all-platform or complex-context signoff. [Actual](../font-engine/README.md).
