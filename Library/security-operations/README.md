# Security Operations (SOC) — branch index

*You are here: Library ▸ Security Operations — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> This is the blue branch's front room: the security operations
> centre, where telemetry becomes alerts, alerts become decisions,
> and decisions become the written record an organisation defends
> itself with. It is the human companion to the 5 skills under
> `Arsenal/security-operations/` — written for readers who have never
> seen an alert queue, without surrendering anything a working
> analyst needs.

```mermaid
graph TD
    S["Security Operations - SOC"]
    S --> A["● Alert Triage - grown"]
    A --> W["● soc-alert-triage-walkthrough"]
    S --> L["○ Logs and monitoring - planned"]
    L --> L1["○ siem-and-log-analysis-explained"]
    L --> L2["○ network-monitoring-explained"]
    S --> P["○ Platforms and automation - planned"]
    P --> P1["○ edr-xdr-explained"]
    P --> P2["○ soar-explained"]
```

The full operator reference for this branch lives in
[Arsenal/security-operations](../../Arsenal/security-operations).

## Twigs

- **[Alert Triage](alert-triage/README.md)** — *grown.* The first
  decision made about every alert, and how it is made defensibly.
- **Logs & monitoring** — *planned.* Where alerts come from:
  `siem-and-log-analysis-explained`, `network-monitoring-explained`.
- **Platforms & automation** — *planned.* The machinery analysts
  work through: `edr-xdr-explained`, `soar-explained`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
