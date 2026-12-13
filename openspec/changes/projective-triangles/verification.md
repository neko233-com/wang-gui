# Windows x64 · verification

Adjacent release Wang CLI check src/gui.wang passed; 13/13 tests interpreted and 13/13 native, no unsupported. Both modes passed the projective_triangle_hwnd probe (perspective=78, non-affine=30; 438 edge triplets + 10 additional pixels), and the existing projective_hwnd probe (perspective=100, non-affine=42; 18 additional pixels + state). Logs: build/mesh-0aa802b04066472cae60aa1d5fd49734. Verified in the native Editor mesh preview as well. No other OS tested.
