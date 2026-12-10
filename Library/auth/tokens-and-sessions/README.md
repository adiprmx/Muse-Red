# Tokens & Sessions — twig index

*You are here: Library ▸ Auth & Identity ▸ Tokens & Sessions — up to the [Auth branch](../README.md) · [Library front door](../../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Logging in once and being recognised afterwards is a trick: the
> system hands you something to present instead of your password.
> This twig explains those somethings — tokens, session identifiers,
> cookies — how they are built, and how each construction fails.

```mermaid
graph TD
    T["Tokens and Sessions"]
    T --> J["● jwt-walkthrough"]
    T --> S["○ session-and-cookie-explained"]
    T --> O["○ oauth-and-oidc-explained"]
```

## Grown leaves

- **[JWTs, Step by Step: Understanding and Testing JSON Web Tokens](jwt-walkthrough.md)**
  — *Level: Going deeper.* A JSON Web Token taken apart by hand:
  what its three parts really are, how signatures are checked, the
  classic ways the checking goes wrong, and how each failure is
  prevented. Full reference:
  [offensive-jwt](../../../Arsenal/auth/offensive-jwt/SKILL.md).

## Planned leaves (on the map, not yet grown)

- `session-and-cookie-explained` — server-side sessions, cookie
  flags, and what "logged in" is stored as.
- `oauth-and-oidc-explained` — delegated login: the dances behind
  every "Sign in with…" button.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
