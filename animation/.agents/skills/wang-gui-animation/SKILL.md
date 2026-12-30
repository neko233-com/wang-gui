---
name: wang-gui-animation
description: Develop bounded deterministic scalar GUI animation timelines, explicit host sampling and component bindings with Wang 1.0.11.
---

- Use optional `animation/src/Animation.wang` and exact `wang.lock`; import public Tween easing APIs, never clone its polynomial implementation. No implicit dependency from GUI root.
- `Create(capacity,keysPerLane)`, `Add(target,channel,initial,offset,cycles,loop,reduced)`, `Append(id,delay,duration,to,easing)`, `Start(nowUs)` define a timeline. Invalid requests return failure without changing admitted state; zero-capacity invalid factory is sealed.
- Host uses `Advance`, `Pause`, `Resume`, `Seek` with explicit monotonic timestamps. IDs never recur for one timeline. Completion/cancel events are one-shot, explicit. `Interrupt` replaces one active lane using a separate free slot and fresh ID; cancellation old ID remains until consumed/released. Frame traverses stable slot indices directly; apply active/completed values, skip canceled, consume events and release terminal rows. Seek never revives terminal rows.
- Bind transform/color via scalar channels; host owns application atomicity, external callbacks and widget lifetime. Color overshoot clamps at explicit byte conversion. No hidden time source, native callback or blanket no-allocation/real-time claim.
- Latest official Wang 1.0.11 only, CWANG=0, exact toolchain and dependency lock. Qualify actual strict check and tiny deterministic tests using free approved hosted runner, no local routine or obsolete compiler. Document actual test/measurement environment; source-only review is not qualification.
