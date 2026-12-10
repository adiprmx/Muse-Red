# Discovery & Design — twig index

*You are here: Library ▸ API Security ▸ Discovery & Design — up to the [API branch](../README.md) · [Library front door](../../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Before an API can be tested, it has to be understood: what shape
> its conversations take, what its addresses name, and where its real
> surface hides. Every leaf on this twig is about reading that shape
> honestly — the design rules first, then the craft of finding the
> parts nobody documented.

```mermaid
graph TD
    D["Discovery and Design"]
    D --> R["● rest-explained"]
    D --> H["○ how-apis-are-found"]
```

## Grown leaves

- **[REST, Explained: How APIs Talk, and Where the Talk Goes Wrong](rest-explained.md)**
  — *Level: Going deeper.* The conversation style almost every API
  speaks, taught from the foundations request/response pair upward:
  resources and nouns, the five methods and what each one honestly
  promises, status codes as the server's sentences, JSON, statelessness,
  versioning, and OpenAPI — then the turn, where the same design's
  classic failures live: object-level authorization, excessive data
  exposure, missing rate limits, and per-request authentication.
  Full reference: [api-discovery-recon](../../../Arsenal/api/api-discovery-recon/SKILL.md).

## Planned leaves (on the map, not yet grown)

- `how-apis-are-found` — discovery as a discipline: passive evidence
  first, then careful active mapping of hosts, versions, and routes.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
