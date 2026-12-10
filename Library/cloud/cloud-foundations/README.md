# Cloud Foundations — twig index

*You are here: Library ▸ Cloud & Kubernetes ▸ Cloud Foundations — up to the [Cloud branch](../README.md) · [Library front door](../../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Before containers, clusters, or any provider's console, there is
> one set of ideas every cloud account runs on: you rent computers
> from a provider, responsibility for security is split between you
> and them, and identity — who or what is acting — decides
> everything else. This twig grows those foundations first, in
> plain words, before any leaf climbs higher.

```mermaid
graph TD
    F["Cloud Foundations"]
    F --> I["● how-cloud-identity-works"]
    F --> C["○ containers-and-kubernetes-explained"]
```

## Grown leaves

- **[How Cloud Identity Works: Who You Are When Nothing Is Yours](how-cloud-identity-works.md)**
  — *Level: Going deeper.* Renting computers in plain words, the
  shared-responsibility split, principals and policies, temporary
  credentials versus long-lived keys, federation and SSO, the
  instance metadata service as the machine's own identity, and
  privilege escalation read as a walk across a permission graph.
  Full reference: [offensive-cloud](../../../Arsenal/cloud/offensive-cloud/SKILL.md).

## Planned leaves (on the map, not yet grown)

- `containers-and-kubernetes-explained` — boxes inside boxes:
  what a container is, what a cluster is, and where a pod's
  identity comes from.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
