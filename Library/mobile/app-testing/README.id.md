# Pengujian Aplikasi — indeks ranting

*Anda di sini: Library ▸ Keamanan Mobile ▸ Pengujian Aplikasi — naik ke [cabang Mobile](../README.id.md) · [pintu depan Library](../../README.id.md)*

*English: [README.md](README.md)*

> [!NOTE]
> Aplikasi bukanlah sihir: ia adalah berkas-berkas yang terpasang
> di ponsel, ditambah percakapan dengan server. Ranting ini
> mengajarkan keahlian penguji dalam urutan itu — buka paketnya,
> saksikan apa yang disimpan dan dikirim aplikasi yang sedang
> berjalan, dan akhiri di backend, tempat sistem yang sebenarnya
> berada. Setiap langkah terjadi pada perangkat dan build yang
> dimiliki penguji atau yang memang ditugaskan untuk diuji.

```mermaid
graph TD
    A["Pengujian Aplikasi"]
    A --> M["● mobile-app-pentesting-explained"]
    A --> R["○ runtime-instrumentation-explained"]
```

## Daun yang sudah tumbuh

- **[Pengujian Aplikasi Mobile, Dijelaskan: Di Dalam Aplikasi di Saku Anda](mobile-app-pentesting-explained.id.md)**
  — *Tingkat: Mendalami.* Paket yang dibuka, sandbox dan izin
  dengan kata-kata sederhana, kursi proxy di antara aplikasi dan
  server, keluarga kegagalan klasik — rahasia yang ikut terkirim,
  penyimpanan lokal yang lemah, pinning, deep link — dan buku
  aturan OWASP MASVS/MASTG yang menjadi acuan pengujian para
  pembela. Referensi lengkap:
  [offensive-mobile](../../../Arsenal/mobile/offensive-mobile/SKILL.md).

## Daun terencana (sudah di peta, belum tumbuh)

- `runtime-instrumentation-explained` — hook di dalam aplikasi
  yang sedang berjalan: mengamati dan mengubah perilaku pada
  perangkat uji milik Anda sendiri untuk membuktikan apakah
  kontrol di dalam aplikasi benar-benar bertahan.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
