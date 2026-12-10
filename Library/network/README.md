# Network Attacks — branch index

*You are here: Library ▸ Network Attacks — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Every conversation your machines have begins with a local act of
> trust: a switch believed a claim, a cache believed a reply, a
> newcomer believed the stranger who answered first. This branch
> teaches how a local network really moves — and how that movement
> is redirected. It is the human companion to the 3 skills under
> `Arsenal/network/`; climb the trunk first (foundations chapter 02
> covers networks from zero).

```mermaid
graph TD
    A["Network Attacks"]
    A --> L["● Local Network - grown"]
    L --> L1["● layer-2-and-3-explained"]
    L --> L2["○ mitm-explained"]
    A --> E["○ Edge Devices - planned"]
    E --> E1["○ edge-device-exploitation-explained"]
```

The full operator reference for this branch lives in
[Arsenal/network](../../Arsenal/network).

## Twigs

- **[Local Network](local-network/README.md)** — *grown.*
  The room every attack in this branch starts in: switches, ARP,
  routers, subnets, DHCP, DNS, and VLANs, taken apart slowly.
- **Edge Devices** — *planned.* The routers, firewalls, and
  appliances at the network's border, and what happens when the
  border itself is the weak point:
  `edge-device-exploitation-explained`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
