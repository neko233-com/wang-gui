# Verified app updater Agent contract

Read [the updater skill](.agents/skills/wang-gui-app-updater/SKILL.md) and
[README](README.md). Work only on exact current pinned installer/trust
contracts; ordinary verification explicit CWANG=0, no hosted fallback.
No actual installer/app mutation, download, stage, activation, rollback or
restart through this package. Do not bypass or edit conflicting locks
to manufacture an installed graph; explicitly migrate declaring named
dependencies and generate exact v3 lock using Wang resolver.
