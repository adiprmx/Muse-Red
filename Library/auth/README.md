# Auth & Identity — branch index

*You are here: Library ▸ Auth & Identity — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Almost every system in the world eventually asks two questions: who
> are you, and what are you allowed to do? This branch teaches how
> those questions are asked — and how the asking goes wrong. It is the
> human companion to the 5 skills under `Arsenal/auth/`; climb the
> trunk first (foundations chapter 02 covers identity from zero).

```mermaid
graph TD
    A["Auth and Identity"]
    A --> T["● Tokens and Sessions - grown"]
    T --> J["● jwt-walkthrough"]
    A --> F["○ Federation - planned"]
    F --> F1["○ saml-and-sso-explained"]
    F --> F2["○ identity-providers-explained"]
    A --> P["○ Passwords and recovery - planned"]
    P --> P1["○ passwords-and-mfa-explained"]
    P --> P2["○ account-recovery-explained"]
```

The full operator reference for this branch lives in
[Arsenal/auth](../../Arsenal/auth).

## Twigs

- **[Tokens & Sessions](tokens-and-sessions/README.md)** — *grown.*
  The tickets and wristbands systems hand out after login.
- **Federation** — *planned.* Letting someone else vouch for you:
  `saml-and-sso-explained`, `identity-providers-explained`.
- **Passwords & recovery** — *planned.* The oldest door and the
  weakest one beside it: `passwords-and-mfa-explained`,
  `account-recovery-explained`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
