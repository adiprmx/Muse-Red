# Mobile Security — branch index

*You are here: Library ▸ Mobile Security — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Every phone in every pocket runs software its owner did not
> write, on a device its maker no longer controls, talking to
> servers that cannot see who is really holding it. This branch
> teaches how that software is taken apart and tested — honestly,
> on devices and apps the tester owns. It is the human companion
> to the 2 skills under `Arsenal/mobile/`; climb the trunk first
> (foundations chapter 01 covers the APIs every app talks to).

```mermaid
graph TD
    A["Mobile Security"]
    A --> T["● App Testing - grown"]
    T --> M["● mobile-app-pentesting-explained"]
    T --> R["○ runtime-instrumentation-explained"]
```

The full operator reference for this branch lives in
[Arsenal/mobile](../../Arsenal/mobile).

## Twigs

- **[App Testing](app-testing/README.md)** — *grown.* Opening the
  package, watching the app run, and following it to the server
  behind it: `mobile-app-pentesting-explained`.
- **Runtime instrumentation** — *planned, a leaf on the App
  Testing twig.* Hooks inside a running app, and what they prove:
  `runtime-instrumentation-explained`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
