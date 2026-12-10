# Cloud & Kubernetes — branch index

*You are here: Library ▸ Cloud & Kubernetes — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Almost nothing in the cloud belongs to you — not the machines,
> not the disks, not the network — yet everything that happens
> there happens under an identity you control. This branch teaches
> how that rented world is organised, who is allowed to act in it,
> and how those permissions go wrong. It is the human companion to
> the 5 skills under `Arsenal/cloud/`; climb the trunk first
> (foundations chapter 02 covers identity from zero).

```mermaid
graph TD
    A["Cloud and Kubernetes"]
    A --> F["● Cloud Foundations - grown"]
    F --> F1["● how-cloud-identity-works"]
    F --> F2["○ containers-and-kubernetes-explained"]
    A --> S["○ SaaS Suites - planned"]
    S --> S1["○ m365-explained"]
    S --> S2["○ google-workspace-explained"]
```

The full operator reference for this branch lives in
[Arsenal/cloud](../../Arsenal/cloud).

## Twigs

- **[Cloud Foundations](cloud-foundations/README.md)** — *grown.*
  Renting computers, sharing responsibility with the provider, and
  why identity — not the firewall — is the real perimeter.
- **SaaS Suites** — *planned.* The office suites that run on top of
  the cloud and carry their own identity systems:
  `m365-explained`, `google-workspace-explained`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
