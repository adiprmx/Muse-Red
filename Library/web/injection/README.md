# Injection — twig index

*You are here: Library ▸ Web Application ▸ Injection — up to the [Web branch](../README.md) · [Library front door](../../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Injection is the oldest family on the web branch: a system takes
> text a user typed and obeys part of it as an instruction. Every leaf
> on this twig is that one mistake wearing a different costume — a
> database query, a template, an LDAP filter, a JavaScript prototype.

```mermaid
graph TD
    I["Injection"]
    I --> S["● sql-injection-walkthrough"]
    I --> X["○ xss-explained"]
    I --> N["○ nosql-and-ldap-injection-explained"]
    I --> T["○ ssti-and-xxe-explained"]
    I --> P["○ prototype-pollution-explained"]
```

## Grown leaves

- **[SQL Injection, Step by Step: One Bug, From First Suspicion to Proper Fix](sql-injection-walkthrough.md)**
  — *Level: Going deeper.* One product-lookup bug followed end to
  end: discovery, blind and error-based reasoning, UNION extraction
  explained as an idea, the code-review view, and the proper fix.
  Full reference: [offensive-sqli](../../../Arsenal/web/offensive-sqli/SKILL.md).

## Planned leaves (on the map, not yet grown)

- `xss-explained` — cross-site scripting as a trust mistake, not a
  payload list.
- `nosql-and-ldap-injection-explained` — the same bug in query
  languages that are not SQL.
- `ssti-and-xxe-explained` — template injection and XML external
  entities.
- `prototype-pollution-explained` — injection into JavaScript's
  object machinery.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
