# Alert Triage — twig index

*You are here: Library ▸ Security Operations ▸ Alert Triage — up to the [Security Operations branch](../README.md) · [Library front door](../../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Every alert asks the same four questions in disguise: is it real,
> is it malicious, how far did it get, and what else did it touch?
> This twig teaches triage — the disciplined answering of those
> questions under time pressure, with notes good enough to stand
> behind later.

```mermaid
graph TD
    A["Alert Triage"]
    A --> W["● soc-alert-triage-walkthrough"]
    A --> E["○ escalation-explained"]
```

## Grown leaves

- **[Walking Through SOC Alert Triage: From a Noisy Queue to a Defensible Decision](soc-alert-triage-walkthrough.md)**
  — *Level: Going deeper.* Telemetry, detection and alert
  untangled from first principles, then two alerts walked in full:
  one true positive to escalation, one false positive to a
  documented, defensible closure. Full reference:
  [soc-alert-triage](../../../Arsenal/security-operations/soc-alert-triage/SKILL.md).

## Planned leaves (on the map, not yet grown)

- `escalation-explained` — when an alert becomes an incident, who
  gets woken up, and what a good escalation note carries.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
