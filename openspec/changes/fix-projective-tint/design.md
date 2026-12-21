## Context
Projective draws pass packed channel values to glColor4ub through Wang's integer call interface.
## Goals / Non-Goals
Retain texture modulation and opacity on native GL hosts. Do not change blend state.
## Decisions
Mask all components before the call as for glColor3ub. Exercise two distinct projective APIs against a non-projective reference.
## Risks / Trade-offs
Hardware readback is host-specific. Record the OS and renderer and distinguish untested hosts.
