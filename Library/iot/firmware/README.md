# Firmware — twig index

*You are here: Library ▸ IoT, Firmware & Hardware ▸ Firmware — up to the [IoT branch](../README.md) · [Library front door](../../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Firmware is the whole software world of a device packed into
> one file: the starter, the operating system, the filesystem,
> the settings, and the maker's own programs, all shipped
> together. Every leaf on this twig starts from that one file —
> where it comes from, how it opens, and what a careful reader
> finds inside it.

```mermaid
graph TD
    F["Firmware"]
    F --> P["● firmware-pentesting-explained"]
```

## Grown leaves

- **[Firmware Testing, Explained: The Software Inside the Device](firmware-pentesting-explained.md)**
  — *Level: Going deeper.* One firmware file followed end to
  end: where update files come from, identifying and unpacking
  the image, walking the extracted filesystem, running the
  software without the device, the classic finds inside real
  firmware, and the defender's side of signing updates and
  shipping no secrets. Full reference:
  [firmware-pentest](../../../Arsenal/iot/firmware-pentest/SKILL.md).

## Planned leaves (on the map, not yet grown)

- None yet — honestly stated: this twig currently has exactly
  one leaf on the map, the grown leaf above. The map grows by
  adding leaves here when the subject genuinely splits further;
  nothing else is promised on this twig for now.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
