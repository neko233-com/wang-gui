## Context
The hosted window uses DefWindowProcW. Shift may already be up when F10 is released.

## Goals / Non-Goals
Keep default polling and OS shortcuts. No global keyboard hooks, input synthesis or custom window procedure.

## Decisions
Before TranslateMessage and DispatchMessageW check the HWND, key, modifiers and previous-state bit. Track accepted F10 and Apps presses separately per host. Consume their repeats and matching releases even when modifiers change. Dispatch child messages without turning them into host commands.

## Risks / Trade-offs
Focus loss can strand a release; a fresh press replaces prior state. Test only messages posted to a private window under a bounded watchdog.
