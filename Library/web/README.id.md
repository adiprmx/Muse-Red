# Aplikasi Web — indeks cabang

*Anda di sini: Library ▸ Aplikasi Web — kembali ke [pintu depan Library](../README.id.md)*

*English: [README.md](README.md)*

> [!NOTE]
> Cabang web adalah pendamping manusiawi bagi rak terbesar di
> library skill: 24 skill di bawah `Arsenal/web/`. Ia mengajarkan
> materi yang sama sebagai pengajaran, bukan sebagai referensi
> operator — mulailah dari batang (bab fondasi 01–03 di akar
> Library), lalu panjatlah ke sini.

```mermaid
graph TD
    W["Aplikasi Web"]
    W --> I["● Injeksi - sudah tumbuh"]
    I --> S["● sql-injection-walkthrough"]
    W --> B["○ Sisi peramban - terencana, csrf-and-cors-explained, open-redirects-and-parameter-pollution"]
    W --> V["○ Sisi server - terencana, ssrf-explained, file-uploads-explained, deserialization-explained, request-smuggling-and-race-conditions"]
    W --> A["○ Logika aplikasi - terencana, idor-and-access-control-explained, business-logic-explained, cache-attacks-explained, graphql-and-websockets-explained, http3-and-quic-explained, waf-bypass-and-rce-chains"]
```

Referensi operator lengkap untuk cabang ini berada di
[Arsenal/web](../../Arsenal/web).

## Ranting

- **[Injeksi](injection/README.id.md)** — *sudah tumbuh.* Tempat
  masukan pengguna diperlakukan sebagai kode atau teks kueri oleh
  sistem yang seharusnya tahu lebih baik.
- **Sisi peramban** — *terencana.* Serangan yang berjalan di dalam,
  atau menyalahgunakan, peramban pembaca sendiri:
  `csrf-and-cors-explained`,
  `open-redirects-and-parameter-pollution`.
- **Sisi server** — *terencana.* Serangan terhadap mesin di balik
  halaman: `ssrf-explained`, `file-uploads-explained`,
  `deserialization-explained`, `request-smuggling-and-race-conditions`.
- **Logika aplikasi** — *terencana.* Serangan terhadap apa yang
  dimaksudkan aplikasi, bukan cara ia dibangun:
  `idor-and-access-control-explained`,
  `business-logic-explained`, `cache-attacks-explained`,
  `graphql-and-websockets-explained`, `http3-and-quic-explained`,
  `waf-bypass-and-rce-chains`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
