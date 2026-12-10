# Autentikasi & Identitas — indeks cabang

*Anda di sini: Library ▸ Autentikasi & Identitas — kembali ke [pintu depan Library](../README.id.md)*

*English: [README.md](README.md)*

> [!NOTE]
> Hampir setiap sistem di dunia pada akhirnya mengajukan dua
> pertanyaan: siapa Anda, dan apa yang boleh Anda lakukan? Cabang
> ini mengajarkan bagaimana pertanyaan-pertanyaan itu diajukan —
> dan bagaimana pengajuannya bisa salah. Ia adalah pendamping
> manusiawi bagi 5 skill di bawah `Arsenal/auth/`; panjatlah batang
> terlebih dahulu (bab fondasi 02 membahas identitas dari nol).

```mermaid
graph TD
    A["Autentikasi dan Identitas"]
    A --> T["● Token dan Sesi - sudah tumbuh"]
    T --> J["● jwt-walkthrough"]
    A --> F["○ Federasi - terencana"]
    F --> F1["○ saml-and-sso-explained"]
    F --> F2["○ identity-providers-explained"]
    A --> P["○ Kata sandi dan pemulihan - terencana"]
    P --> P1["○ passwords-and-mfa-explained"]
    P --> P2["○ account-recovery-explained"]
```

Referensi operator lengkap untuk cabang ini berada di
[Arsenal/auth](../../Arsenal/auth).

## Ranting

- **[Token & Sesi](tokens-and-sessions/README.id.md)** — *sudah
  tumbuh.* Tiket dan gelang yang dibagikan sistem setelah masuk.
- **Federasi** — *terencana.* Membiarkan orang lain menjamin Anda:
  `saml-and-sso-explained`, `identity-providers-explained`.
- **Kata sandi & pemulihan** — *terencana.* Pintu tertua dan pintu
  terlemah di sebelahnya: `passwords-and-mfa-explained`,
  `account-recovery-explained`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
