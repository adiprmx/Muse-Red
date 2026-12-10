# Cryptography — branch index

*You are here: Library ▸ Cryptography — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Almost every other branch in this tree eventually leans on one
> promise: that two machines can talk across a hostile network and
> still keep secrets, prove identities, and notice tampering. This
> branch teaches how that promise is actually kept — and how it
> breaks. It is the human companion to the 2 skills under
> `Arsenal/cryptography`; climb the trunk first (foundations chapter
> 02 covers networks and identity from zero).

```mermaid
graph TD
    A["Cryptography"]
    A --> T["● Applied Crypto - grown"]
    T --> L["● tls-explained"]
    T --> C["○ crypto-implementation-attacks-explained"]
```

The full operator reference for this branch lives in
[Arsenal/cryptography](../../Arsenal/cryptography).

## Twigs

- **[Applied Crypto](applied-crypto/README.md)** — *grown.* The
  cryptography real systems actually run: the padlock protocol
  first, then the implementation attacks that break it in practice.
- **Applied Crypto, planned leaves** — *on the map.* The second
  leaf of the grown twig: `crypto-implementation-attacks-explained`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
