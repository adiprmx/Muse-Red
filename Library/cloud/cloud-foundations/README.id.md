# Fondasi Cloud — indeks ranting

*Anda di sini: Library ▸ Cloud & Kubernetes ▸ Fondasi Cloud — naik ke [cabang Cloud](../README.id.md) · [pintu depan Library](../../README.id.md)*

*English: [README.md](README.md)*

> [!NOTE]
> Sebelum kontainer, klaster, atau konsol penyedia mana pun, ada
> satu kumpulan ide yang menjadi dasar setiap akun cloud: Anda
> menyewa komputer dari penyedia, tanggung jawab keamanan dibagi
> antara Anda dan mereka, dan identitas — siapa atau apa yang
> bertindak — menentukan segala hal lainnya. Ranting ini
> menumbuhkan fondasi-fondasi itu terlebih dahulu, dengan
> kata-kata sederhana, sebelum daun mana pun memanjat lebih
> tinggi.

```mermaid
graph TD
    F["Fondasi Cloud"]
    F --> I["● how-cloud-identity-works"]
    F --> C["○ containers-and-kubernetes-explained"]
```

## Daun yang sudah tumbuh

- **[Cara Kerja Identitas Cloud: Siapa Anda Ketika Tidak Ada yang Milik Anda](how-cloud-identity-works.id.md)**
  — *Tingkat: Mendalami.* Menyewa komputer dengan kata-kata
  sederhana, pembagian tanggung jawab bersama, prinsipal dan
  kebijakan, kredensial sementara versus kunci berumur panjang,
  federasi dan SSO, layanan metadata instans sebagai identitas
  mesin itu sendiri, dan eskalasi privilese yang dibaca sebagai
  perjalanan melintasi graf izin. Referensi lengkap:
  [offensive-cloud](../../../Arsenal/cloud/offensive-cloud/SKILL.md).

## Daun terencana (sudah di peta, belum tumbuh)

- `containers-and-kubernetes-explained` — kotak di dalam kotak:
  apa itu kontainer, apa itu klaster, dan dari mana identitas
  sebuah pod berasal.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
