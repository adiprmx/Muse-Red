# App Testing — twig index

*You are here: Library ▸ Mobile Security ▸ App Testing — up to the [Mobile branch](../README.md) · [Library front door](../../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> An app is not magic: it is files installed on a phone, plus
> conversations with servers. This twig teaches the tester's
> craft in that order — open the package, watch what the running
> app stores and sends, and finish at the backend, which is where
> the real system lives. Every step happens on devices and builds
> the tester owns or is engaged to test.

```mermaid
graph TD
    A["App Testing"]
    A --> M["● mobile-app-pentesting-explained"]
    A --> R["○ runtime-instrumentation-explained"]
```

## Grown leaves

- **[Mobile App Testing, Explained: Inside the Apps in Your Pocket](mobile-app-pentesting-explained.md)**
  — *Level: Going deeper.* The package opened, the sandbox and
  permissions in plain words, the proxy seat between app and
  server, the classic failure families — shipped secrets, weak
  local storage, pinning, deep links — and the OWASP MASVS/MASTG
  rulebook defenders test against. Full reference:
  [offensive-mobile](../../../Arsenal/mobile/offensive-mobile/SKILL.md).

## Planned leaves (on the map, not yet grown)

- `runtime-instrumentation-explained` — hooks inside a running
  app: observing and changing behaviour on your own test device
  to prove whether in-app controls actually hold.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
