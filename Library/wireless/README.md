# Wireless & RF — branch index

*You are here: Library ▸ Wireless & RF — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Wired networks have walls; wireless networks have weather. This
> branch teaches security for a medium anyone in range can listen
> to — the human companion to the 11 skills under
> `Arsenal/wireless/`. Its first leaf sits at the branch root because
> it is the ground every twig stands on: the physics.

```mermaid
graph TD
    W["Wireless and RF"]
    W --> R["● radio-basics-explained - branch-root leaf"]
    W --> F["○ Wi-Fi - planned"]
    F --> F1["○ wifi-security-explained"]
    F --> F2["○ wpa2-and-wpa3-explained"]
    F --> F3["○ enterprise-wifi-and-evil-twins"]
    F --> F4["○ wps-explained"]
    W --> S["○ Short range - planned"]
    S --> S1["○ bluetooth-and-ble-explained"]
    S --> S2["○ zigbee-zwave-and-mesh-explained"]
    W --> A["○ Wide area and SDR - planned"]
    A --> A1["○ lorawan-explained"]
    A --> A2["○ sdr-first-steps"]
    A --> A3["○ gps-and-gnss-spoofing-explained"]
```

The full operator reference for this branch lives in
[Arsenal/wireless](../../Arsenal/wireless).

## Grown leaves (branch root)

- **[Radio Basics, Explained: The Physics Under Every Wireless Attack](radio-basics-explained.md)**
  — *Level: Going deeper.* Frequency, power, antennas, bands and
  channels in plain language with exact numbers; how Wi-Fi's
  association conversation works; why a shared, observable medium
  changes every security assumption. Full reference:
  [offensive-wifi](../../Arsenal/wireless/offensive-wifi/SKILL.md).

## Twigs (planned)

- **Wi-Fi** — `wifi-security-explained`, `wpa2-and-wpa3-explained`,
  `enterprise-wifi-and-evil-twins`, `wps-explained`.
- **Short range** — `bluetooth-and-ble-explained`,
  `zigbee-zwave-and-mesh-explained`.
- **Wide area & SDR** — `lorawan-explained`, `sdr-first-steps`,
  `gps-and-gnss-spoofing-explained`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
