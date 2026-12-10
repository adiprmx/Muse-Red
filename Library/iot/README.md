# IoT, Firmware & Hardware — branch index

*You are here: Library ▸ IoT, Firmware & Hardware — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Every smart device — the router, the camera, the doorbell, the
> hub — is a small computer wearing a costume, and its whole
> software world ships inside one file. This branch teaches how
> that world is opened, read, and run safely on a bench, and how
> the opening goes wrong when a maker ships secrets or unsigned
> updates. It is the human companion to the 6 skills under
> `Arsenal/iot/` (the front-door plan: iot — 6 skills); climb the
> trunk first (foundations chapter 02 covers systems and identity
> from zero, and chapter 04 covers how code runs).

```mermaid
graph TD
    A["IoT, Firmware and Hardware"]
    A --> F["● Firmware - grown"]
    F --> F1["● firmware-pentesting-explained"]
    A --> H["○ Hardware - planned"]
    H --> H1["○ hardware-interfaces-explained"]
    H --> H2["○ embedded-protocols-explained"]
    A --> T["○ Advanced techniques - planned"]
    T --> T1["○ fault-injection-explained"]
    T --> T2["○ rtos-explained"]
```

The full operator reference for this branch lives in
[Arsenal/iot](../../Arsenal/iot).

## Twigs

- **[Firmware](firmware/README.md)** — *grown.* The software
  inside the device: where update files come from, how one file
  unpacks into a whole filesystem, and what testers find inside.
- **Hardware** — *planned.* The physical doors into a device:
  `hardware-interfaces-explained`, `embedded-protocols-explained`.
- **Advanced techniques** — *planned.* The deep end of the
  bench: `fault-injection-explained`, `rtos-explained`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
