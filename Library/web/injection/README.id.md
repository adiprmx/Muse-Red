# Injeksi — indeks ranting

*Anda di sini: Library ▸ Aplikasi Web ▸ Injeksi — naik ke [cabang Web](../README.id.md) · [pintu depan Library](../../README.id.md)*

*English: [README.md](README.md)*

> [!NOTE]
> Injeksi adalah keluarga tertua di cabang web: sebuah sistem
> mengambil teks yang diketik pengguna dan mematuhi sebagian teks
> itu sebagai instruksi. Setiap daun di ranting ini adalah satu
> kesalahan yang sama dengan kostum berbeda — kueri basis data,
> template, filter LDAP, prototipe JavaScript.

```mermaid
graph TD
    I["Injeksi"]
    I --> S["● sql-injection-walkthrough"]
    I --> X["○ xss-explained"]
    I --> N["○ nosql-and-ldap-injection-explained"]
    I --> T["○ ssti-and-xxe-explained"]
    I --> P["○ prototype-pollution-explained"]
```

## Daun yang sudah tumbuh

- **[Injeksi SQL, Langkah demi Langkah: Satu Bug, dari Kecurigaan Pertama sampai Perbaikan yang Benar](sql-injection-walkthrough.id.md)**
  — *Tingkat: Mendalami.* Satu bug pencarian produk diikuti dari
  ujung ke ujung: penemuan, penalaran buta dan berbasis kesalahan,
  ekstraksi UNION yang dijelaskan sebagai ide, sudut pandang
  tinjauan kode, dan perbaikan yang benar. Referensi lengkap:
  [offensive-sqli](../../../Arsenal/web/offensive-sqli/SKILL.md).

## Daun terencana (sudah di peta, belum tumbuh)

- `xss-explained` — cross-site scripting sebagai kesalahan
  kepercayaan, bukan daftar muatan.
- `nosql-and-ldap-injection-explained` — bug yang sama dalam
  bahasa kueri yang bukan SQL.
- `ssti-and-xxe-explained` — injeksi template dan entitas
  eksternal XML.
- `prototype-pollution-explained` — injeksi ke dalam mesin objek
  JavaScript.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
