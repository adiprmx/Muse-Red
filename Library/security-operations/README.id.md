# Operasi Keamanan (SOC) — indeks cabang

*Anda di sini: Library ▸ Operasi Keamanan — kembali ke [pintu depan Library](../README.id.md)*

*English: [README.md](README.md)*

> [!NOTE]
> Ini adalah ruang depan cabang biru: pusat operasi keamanan,
> tempat telemetri menjadi alert, alert menjadi keputusan, dan
> keputusan menjadi catatan tertulis yang dipakai sebuah organisasi
> untuk membela dirinya. Ia adalah pendamping manusiawi bagi 5
> skill di bawah `Arsenal/security-operations/` — ditulis untuk
> pembaca yang belum pernah melihat antrean alert, tanpa
> mengorbankan apa pun yang dibutuhkan seorang analis yang bekerja.

```mermaid
graph TD
    S["Operasi Keamanan - SOC"]
    S --> A["● Triase Alert - sudah tumbuh"]
    A --> W["● soc-alert-triage-walkthrough"]
    S --> L["○ Log dan pemantauan - terencana"]
    L --> L1["○ siem-and-log-analysis-explained"]
    L --> L2["○ network-monitoring-explained"]
    S --> P["○ Platform dan otomasi - terencana"]
    P --> P1["○ edr-xdr-explained"]
    P --> P2["○ soar-explained"]
```

Referensi operator lengkap untuk cabang ini berada di
[Arsenal/security-operations](../../Arsenal/security-operations).

## Ranting

- **[Triase Alert](alert-triage/README.id.md)** — *sudah tumbuh.*
  Keputusan pertama yang dibuat tentang setiap alert, dan
  bagaimana keputusan itu dibuat secara dapat dipertahankan.
- **Log & pemantauan** — *terencana.* Dari mana alert berasal:
  `siem-and-log-analysis-explained`, `network-monitoring-explained`.
- **Platform & otomasi** — *terencana.* Mesin yang dilalui para
  analis dalam bekerja: `edr-xdr-explained`, `soar-explained`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
