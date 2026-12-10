# API Security — branch index

*You are here: Library ▸ API Security — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Every modern app is two programs talking: a screen a human touches,
> and an API — a machine-facing doorway — that the screen talks to
> behind the scenes. Attackers skip the screen and talk to the doorway
> directly. This branch teaches how that doorway is designed, how it
> is found, and how it fails. It is the human companion to the 4
> skills under `Arsenal/api/`; climb the trunk first (foundations
> chapter 01 covers the request and the response this branch builds
> on).

```mermaid
graph TD
    A["API Security"]
    A --> D["● Discovery and Design - grown"]
    D --> R["● rest-explained"]
    D --> H["○ how-apis-are-found"]
    A --> U["○ Auth on APIs - planned"]
    U --> U1["○ api-keys-tokens-and-authorization"]
    U --> U2["○ grpc-explained"]
    U --> U3["○ rate-limits-and-abuse"]
```

The full operator reference for this branch lives in
[Arsenal/api](../../Arsenal/api).

## Twigs

- **[Discovery & Design](discovery-and-design/README.md)** — *grown.*
  How APIs are shaped, documented, and found — the map before the test.
- **Auth on APIs** — *planned.* Who the doorway lets in, and how it
  decides: `api-keys-tokens-and-authorization`, `grpc-explained`,
  `rate-limits-and-abuse`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
