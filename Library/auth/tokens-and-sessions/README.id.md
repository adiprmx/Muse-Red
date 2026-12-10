# Token & Sesi — indeks ranting

*Anda di sini: Library ▸ Autentikasi & Identitas ▸ Token & Sesi — naik ke [cabang Auth](../README.id.md) · [pintu depan Library](../../README.id.md)*

*English: [README.md](README.md)*

> [!NOTE]
> Masuk satu kali lalu dikenali sesudahnya adalah sebuah trik:
> sistem memberi Anda sesuatu untuk ditunjukkan sebagai pengganti
> kata sandi Anda. Ranting ini menjelaskan benda-benda itu — token,
> pengidentifikasi sesi, cookie — bagaimana mereka dibangun, dan
> bagaimana setiap konstruksinya gagal.

```mermaid
graph TD
    T["Token dan Sesi"]
    T --> J["● jwt-walkthrough"]
    T --> S["○ session-and-cookie-explained"]
    T --> O["○ oauth-and-oidc-explained"]
```

## Daun yang sudah tumbuh

- **[JWT, Langkah demi Langkah: Memahami dan Menguji JSON Web Token](jwt-walkthrough.id.md)**
  — *Tingkat: Mendalami.* Sebuah JSON Web Token dibongkar dengan
  tangan: apa sebenarnya ketiga bagiannya, bagaimana tanda tangan
  diperiksa, cara-cara klasik pemeriksaan itu bisa salah, dan
  bagaimana setiap kegagalan dicegah. Referensi lengkap:
  [offensive-jwt](../../../Arsenal/auth/offensive-jwt/SKILL.md).

## Daun terencana (sudah di peta, belum tumbuh)

- `session-and-cookie-explained` — sesi di sisi server, flag
  cookie, dan "sudah masuk" itu disimpan sebagai apa.
- `oauth-and-oidc-explained` — login yang didelegasikan:
  tarian-tarian di balik setiap tombol "Masuk dengan…".

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
