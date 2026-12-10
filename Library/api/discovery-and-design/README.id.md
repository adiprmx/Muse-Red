# Penemuan & Desain — indeks ranting

*Anda di sini: Library ▸ Keamanan API ▸ Penemuan & Desain — naik ke [cabang API](../README.id.md) · [pintu depan Library](../../README.id.md)*

*English: [README.md](README.md)*

> [!NOTE]
> Sebelum sebuah API bisa diuji, ia harus dipahami terlebih dahulu:
> bentuk percakapannya seperti apa, apa yang dinamai oleh
> alamat-alamatnya, dan di mana permukaan aslinya bersembunyi. Setiap
> daun di ranting ini adalah tentang membaca bentuk itu dengan jujur
> — aturan desainnya dulu, lalu keahlian menemukan bagian-bagian yang
> tidak didokumentasikan siapa pun.

```mermaid
graph TD
    D["Penemuan dan Desain"]
    D --> R["● rest-explained"]
    D --> H["○ how-apis-are-found"]
```

## Daun yang sudah tumbuh

- **[REST, Dijelaskan: Bagaimana API Berbicara, dan Di Mana Pembicaraan Itu Salah](rest-explained.id.md)**
  — *Tingkat: Mendalami.* Gaya percakapan yang dipakai hampir semua
  API, diajarkan dari pasangan permintaan/respons fondasi ke atas:
  sumber daya dan kata benda, lima metode dan apa yang dijanjikan
  masing-masing secara jujur, kode status sebagai kalimat server,
  JSON, ketiadaan keadaan (statelessness), pembuatan versi, dan
  OpenAPI — lalu belokannya, tempat kegagalan klasik dari desain yang
  sama berada: otorisasi tingkat objek, paparan data berlebih, batas
  laju yang hilang, dan autentikasi per permintaan. Referensi
  lengkap: [api-discovery-recon](../../../Arsenal/api/api-discovery-recon/SKILL.md).

## Daun terencana (sudah di peta, belum tumbuh)

- `how-apis-are-found` — penemuan sebagai disiplin: bukti pasif
  terlebih dahulu, lalu pemetaan aktif yang hati-hati atas host,
  versi, dan rute.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
