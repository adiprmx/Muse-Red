# Serangan Jaringan — indeks cabang

*Anda di sini: Library ▸ Serangan Jaringan — kembali ke [pintu depan Library](../README.id.md)*

*English: [README.md](README.md)*

> [!NOTE]
> Setiap percakapan yang dilakukan mesin Anda dimulai dengan
> tindakan kepercayaan lokal: sebuah switch mempercayai sebuah
> klaim, sebuah cache mempercayai sebuah balasan, seorang pendatang
> baru mempercayai orang asing yang menjawab lebih dulu. Cabang ini
> mengajarkan bagaimana jaringan lokal benar-benar bergerak — dan
> bagaimana pergerakan itu dialihkan. Ia adalah pendamping
> manusiawi bagi 3 skill di bawah `Arsenal/network/`; panjatlah
> batang terlebih dahulu (bab fondasi 02 membahas jaringan dari
> nol).

```mermaid
graph TD
    A["Serangan Jaringan"]
    A --> L["● Jaringan Lokal - sudah tumbuh"]
    L --> L1["● layer-2-and-3-explained"]
    L --> L2["○ mitm-explained"]
    A --> E["○ Perangkat Tepi - terencana"]
    E --> E1["○ edge-device-exploitation-explained"]
```

Referensi operator lengkap untuk cabang ini berada di
[Arsenal/network](../../Arsenal/network).

## Ranting

- **[Jaringan Lokal](local-network/README.id.md)** — *sudah
  tumbuh.* Ruangan tempat setiap serangan di cabang ini bermula:
  switch, ARP, router, subnet, DHCP, DNS, dan VLAN, dibongkar
  perlahan.
- **Perangkat Tepi** — *terencana.* Router, firewall, dan peralatan
  di perbatasan jaringan, dan apa yang terjadi ketika perbatasan
  itu sendiri adalah titik lemahnya:
  `edge-device-exploitation-explained`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
