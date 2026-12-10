# Directory Foundations — twig index

*You are here: Library ▸ Active Directory & Windows ▸ Directory Foundations — up to the [Active Directory branch](../README.md) · [Library front door](../../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Before any path through a directory can be judged, the
> directory itself has to make sense: what it stores, how its
> containers nest, who keeps it, and how anything finds anything
> in it. This twig builds that picture from the ground up — the
> objects, the containers, the librarians, and the query
> language of the shelf.

```mermaid
graph TD
    D["Directory Foundations"]
    D --> H["● how-active-directory-works"]
    D --> K["○ kerberos-explained"]
```

## Grown leaves

- **[How Active Directory Works: The Directory at the Heart of the Office](how-active-directory-works.md)**
  — *Level: Going deeper.* One account for every machine, and
  the machinery that makes it true: the directory as a database
  of objects, domains inside trees inside forests, domain
  controllers, LDAP, DNS, Group Policy, trusts, and a first
  story-level meeting with Kerberos. Full reference:
  [offensive-active-directory](../../../Arsenal/active-directory/offensive-active-directory/SKILL.md).

## Planned leaves (on the map, not yet grown)

- `kerberos-explained` — the ticket system in full: the KDC,
  ticket-granting tickets, service tickets, and where the
  ceremony can be bent.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
