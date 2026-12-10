# Fuzzing & Riset Kerentanan — indeks cabang

*Anda di sini: Library ▸ Fuzzing & Riset Kerentanan — kembali ke [pintu depan Library](../README.id.md)*

*English: [README.md](README.md)*

> [!NOTE]
> Program rusak oleh masukan yang tidak pernah dibayangkan siapa
> pun. Cabang ini mengajarkan cara membayangkan masukan-masukan
> itu jutaan jumlahnya, secara otomatis — bagaimana fuzzer memberi
> makan program dengan omong kosong yang dimutasi, mengawasi ke
> mana program berjalan, dan menyimpan apa pun yang membuatnya
> tersandung — dan bagaimana tersandung itu kemudian dibaca,
> dengan jujur, sebagai bug. Ia adalah pendamping manusiawi bagi
> 4 skill di bawah `Arsenal/fuzzing/`; panjatlah batang terlebih
> dahulu (bab fondasi 04 membahas cara kode berjalan, proses, dan
> memori).

```mermaid
graph TD
    A["Fuzzing dan Riset Kerentanan"]
    A --> C["● Kerajinan Fuzzing - sudah tumbuh"]
    C --> C1["● fuzzing-explained"]
    C --> C2["○ harness-engineering-explained"]
    A --> V["○ Riset Kerentanan - terencana"]
    V --> V1["○ bug-identification-explained"]
    V --> V2["○ vulnerability-classes-tour"]
```

Referensi operator lengkap untuk cabang ini berada di
[Arsenal/fuzzing](../../Arsenal/fuzzing).

## Ranting

- **[Kerajinan Fuzzing](fuzzing-craft/README.id.md)** — *sudah
  tumbuh.* Kerajinannya sendiri: memberi makan program dengan
  omong kosong secara sengaja, memandu pencarian dengan cakupan,
  membangun harness, dan memilah apa yang jatuh keluar.
- **Riset Kerentanan** — *terencana.* Membaca hasil panennya:
  membedakan satu bug dari bug lain, dan menelusuri kelas-kelas
  tempat mereka jatuh: `bug-identification-explained`,
  `vulnerability-classes-tour`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
