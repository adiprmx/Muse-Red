# Infrastructure & Red Team Ops — branch index

*You are here: Library ▸ Infrastructure & Red Team Ops — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Every intrusion, exercise, and incident report has the same first
> chapter: how did they get in? This branch teaches that first step
> and the machinery around it — the delivery routes, the command
> channels, the quiet tradecraft — at the level of maps and
> defenders, not operator recipes. It is the human companion to the
> 7 skills under `Arsenal/infrastructure/`; climb the trunk first
> (foundations chapter 03 covers how security work is framed,
> authorised, and scoped).

```mermaid
graph TD
    A["Infrastructure and Red Team Ops"]
    A --> I["● Initial Access and Ops - grown"]
    I --> I1["● initial-access-explained"]
    I --> I2["○ advanced-operations-tour"]
    A --> C["○ Command and Control - planned"]
    C --> C1["○ c2-infrastructure-explained"]
    A --> E["○ Evasion and Opsec - planned"]
    E --> E1["○ edr-evasion-explained"]
    E --> E2["○ opsec-explained"]
    E --> E3["○ shellcode-and-keyloggers-explained"]
```

The full operator reference for this branch lives in
[Arsenal/infrastructure](../../Arsenal/infrastructure).

## Twigs

- **[Initial Access & Ops](initial-access-and-ops/README.md)** — *grown.*
  How operations begin: the families of first steps, and where
  defenders watch for each one.
- **Command and Control** — *planned.* The channels an operation
  talks through once it is inside: `c2-infrastructure-explained`.
- **Evasion and Opsec** — *planned.* Staying unseen, and the
  discipline of not being caught out by your own operation:
  `edr-evasion-explained`, `opsec-explained`,
  `shellcode-and-keyloggers-explained`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
