# Kerajinan Fuzzing — indeks ranting

*Anda di sini: Library ▸ Fuzzing & Riset Kerentanan ▸ Kerajinan Fuzzing — naik ke [cabang Fuzzing](../README.id.md) · [pintu depan Library](../../README.id.md)*

*English: [README.md](README.md)*

> [!NOTE]
> Ranting ini adalah kerajinan merusak program secara sengaja, di
> laboratorium, sebelum dunia melakukannya secara tidak sengaja:
> bangun pintu kecil menuju satu fungsi, biarkan fuzzer
> menuangkan masukan yang dimutasi melaluinya jutaan jumlahnya,
> dan belajar membaca crash sebagai petunjuk, bukan piala. Satu
> ide mengalir melalui setiap daun di sini — mesin membayangkan
> masukan jauh lebih cepat daripada manusia mana pun, dan tugas
> manusianya adalah mengarahkannya dan menilai apa yang ia
> temukan.

```mermaid
graph TD
    F["Kerajinan Fuzzing"]
    F --> E["● fuzzing-explained"]
    F --> H["○ harness-engineering-explained"]
```

## Daun yang sudah tumbuh

- **[Fuzzing, Dijelaskan: Merusak Program dengan Memberinya Masukan Ngawur](fuzzing-explained.id.md)**
  — *Tingkat: Mendalami.* Seluruh kerajinan dalam satu perjalanan:
  fuzzing bodoh dan fuzzing cerdas, cakupan sebagai indra penciuman
  fuzzer, harness, satu target C asli dengan satu bug asli yang
  Anda bangun dan jalankan sendiri, korpus dan mutasi, serta
  triase yang jujur. Referensi lengkap:
  [offensive-fuzzing](../../../Arsenal/fuzzing/offensive-fuzzing/SKILL.md).

## Daun terencana (sudah di peta, belum tumbuh)

- `harness-engineering-explained` — pintu itu secara mendalam:
  menulis harness yang kecil, cepat, deterministik, dan jujur
  tentang kode yang ia jangkau.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
