# Keamanan API — indeks cabang

*Anda di sini: Library ▸ Keamanan API — kembali ke [pintu depan Library](../README.id.md)*

*English: [README.md](README.md)*

> [!NOTE]
> Setiap aplikasi modern adalah dua program yang saling berbicara:
> sebuah layar yang disentuh manusia, dan sebuah API — pintu yang
> menghadap mesin — yang diajak bicara oleh layar itu di balik
> layar. Penyerang melewatkan layar dan berbicara langsung ke pintu
> itu. Cabang ini mengajarkan bagaimana pintu itu dirancang,
> bagaimana ia ditemukan, dan bagaimana ia gagal. Ia adalah
> pendamping manusiawi bagi 4 skill di bawah `Arsenal/api/`; panjatlah
> batang terlebih dahulu (bab fondasi 01 membahas permintaan dan
> respons yang menjadi pijakan cabang ini).

```mermaid
graph TD
    A["Keamanan API"]
    A --> D["● Penemuan dan Desain - sudah tumbuh"]
    D --> R["● rest-explained"]
    D --> H["○ how-apis-are-found"]
    A --> U["○ Autentikasi pada API - terencana"]
    U --> U1["○ api-keys-tokens-and-authorization"]
    U --> U2["○ grpc-explained"]
    U --> U3["○ rate-limits-and-abuse"]
```

Referensi operator lengkap untuk cabang ini berada di
[Arsenal/api](../../Arsenal/api).

## Ranting

- **[Penemuan & Desain](discovery-and-design/README.id.md)** — *sudah
  tumbuh.* Bagaimana API dibentuk, didokumentasikan, dan ditemukan —
  peta sebelum pengujian.
- **Autentikasi pada API** — *terencana.* Siapa yang diizinkan masuk
  oleh pintu itu, dan bagaimana ia memutuskan:
  `api-keys-tokens-and-authorization`, `grpc-explained`,
  `rate-limits-and-abuse`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
