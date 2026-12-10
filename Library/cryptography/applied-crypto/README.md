# Applied Crypto — twig index

*You are here: Library ▸ Cryptography ▸ Applied Crypto — up to the [Cryptography branch](../README.md) · [Library front door](../../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Applied crypto is where the mathematics meets the wire: the
> protocols and code that real systems run, with real configuration
> choices and real bugs. This twig starts with TLS — the protocol
> behind every padlock in every browser — and continues to the
> implementation attacks that break cryptography without ever
> breaking the maths.

```mermaid
graph TD
    I["Applied Crypto"]
    I --> T["● tls-explained"]
    I --> C["○ crypto-implementation-attacks-explained"]
```

## Grown leaves

- **[TLS, Explained: The Handshake Behind the Padlock](tls-explained.md)**
  — *Level: Going deeper.* The TLS 1.3 handshake walked message by
  message, the certificate chain of trust, what the padlock does
  and does not promise, and how to inspect a real connection.
  Full reference: [tls-ssl-attacks](../../../Arsenal/cryptography/tls-ssl-attacks/SKILL.md).

## Planned leaves (on the map, not yet grown)

- `crypto-implementation-attacks-explained` — padding oracles,
  nonce misuse, and the other ways correct mathematics fails in
  real code.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
