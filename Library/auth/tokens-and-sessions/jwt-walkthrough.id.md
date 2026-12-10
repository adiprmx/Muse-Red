# JWT, Langkah demi Langkah: Memahami dan Menguji JSON Web Token

*Anda di sini: Library ▸ Autentikasi & Identitas ▸ Token & Sesi — naik ke [indeks Token & Sesi](README.id.md) · [cabang Auth](../README.id.md) · [pintu depan Library](../../README.id.md)*
**Tingkat:** <kbd>Mendalami</kbd> — mengasumsikan fondasi batang (bab Library 01–03); setiap istilah baru tetap dijelaskan saat pertama kali dipakai.

```mermaid
flowchart LR
    A["Library"] --> B["Autentikasi & Identitas"]
    B --> C["Token & Sesi"]
    C --> D["JWT, Langkah demi Langkah"]
```


Dari fondasi Anda mengetahui bentuk dasar web modern: peramban atau aplikasi mengirim permintaan, dan server menjawabnya. Satu ide dari batang membawa seluruh bab ini: HTTP, protokol yang dilalui permintaan-permintaan itu, tidak memiliki ingatan. Setiap permintaan tiba sendirian, dan server, dengan sendirinya, tidak tahu bahwa permintaan ini berasal dari orang yang sama yang masuk satu menit lalu. Jadi aplikasi memberikan kepada pengunjung sebuah <mark>token</mark> — sepotong kecil teks yang dihadirkan aplikasi pengunjung bersama setiap permintaan, seperti Anda menunjukkan gelang setiap kali masuk kembali ke sebuah tempat alih-alih membeli tiket lagi. Format token yang paling umum di web modern adalah JSON Web Token, JWT. Bab ini membongkar satu token asli, perlahan dan dengan tangan, hingga Anda dapat melihat persis apa yang diklaimnya dan apa yang membuktikan klaim-klaim itu; lalu ia berjalan, kisah demi kisah, melalui cara-cara klasik sistem nyata gagal memeriksa bukti itu — dan berakhir di sisi pembela, menunjukkan bagaimana setiap kegagalan dicegah dan dideteksi.

> [!NOTE]
> **Sekilas:** JWT adalah tiga potong teks — header, sekumpulan klaim, dan tanda tangan — dan setiap kegagalan dalam bab ini adalah server yang menerima klaim yang tidak dibuktikan oleh tanda tangannya.
> - Alurnya: dekode token asli dengan tangan, lalu petakan cara server memverifikasi dengan mengubah satu hal dalam satu waktu.
> - Kegagalannya: alg=none, kebingungan RS256 ke HS256, rahasia lemah, injeksi kid, token yang membawa kuncinya sendiri, dan tanda tangan yang tidak diperiksa siapa pun.
> - Pertahanannya: server menetapkan algoritma dan kunci, memvalidasi setiap klaim pada setiap permintaan, dan menguji ulang dengan token palsu.


**Sebelum mulai:** Anda perlu fondasi batang terlebih dahulu — [01 · Cara kerja web](../../01-foundations-how-the-web-works.id.md) serta bab 02 dan 03 di folder akar Library yang sama, yang membahas bagaimana permintaan mencapai server, apa itu header, dan bagaimana respons kembali. Semua yang lebih baru dari itu — tanda tangan, kunci, pengodean — dijelaskan dengan kata-kata biasa saat pertama kali dipakai dalam bab ini. Anda juga memerlukan izin: semua isi di sini ditulis untuk sistem yang Anda miliki sendiri atau yang secara eksplisit Anda diizinkan untuk mengujinya, dengan akun uji yang dibuat untuk pekerjaan ini.

> [!CAUTION]
> **Gerbangnya:** Mendekode token yang diberikan kepada Anda adalah satu hal; memalsukannya adalah hal lain, dan hanya ruang lingkup tertulis yang membuat yang kedua menjadi pengujian alih-alih pelanggaran.

**Referensi lengkap:** bab ini adalah panduan berjalan; referensi lengkap dan padat yang menjadi sumbernya — setiap keluarga serangan secara mendalam, skrip lab, penilaian manajemen kunci lengkap — adalah berkas skill: [Arsenal/auth/offensive-jwt/SKILL.md](../../../Arsenal/auth/offensive-jwt/SKILL.md). Ketika bab ini berjalan di satu jalur, skill itulah tempat seluruh petanya berada.

## Pertama, gerbang izin — dengan kata-kata sederhana

> **Ide besar:** Membaca dan memalsukan adalah tindakan yang berbeda, dan hanya ruang lingkup tertulis yang mengizinkan yang kedua.

Sebelum token apa pun disentuh, sang operator — penguji berwenang dalam kisah ini — mencatat pekerjaan itu secara tertulis:

| Field | What to record |
|---|---|
| Target | Hosts, API base paths, and services that accept the tokens |
| Issuer | The identity provider or service that signs the tokens |
| Permission | Who authorized authentication testing, and in what document |
| Test accounts | Accounts created for this work, with their roles and IDs |
| Token types | Access, ID, refresh, and any custom token types in scope |
| Prohibited actions | Accounts, roles, or endpoints that must not be targeted |
| Impersonation rule | Forgery may target only your own test accounts unless the scope explicitly says otherwise |
| Data rules | How captured tokens are stored, redacted, and destroyed |
| Time window | Approved testing hours for active forgery attempts |
| Escalation contact | Who to notify if a forged token affects a real session |

Aturan yang mengikuti catatan itu, dalam bahasa sehari-hari:

- Token yang bisa Anda dekode bukanlah izin untuk memalsukan satu token. Membaca dan memalsukan adalah tindakan berbeda, dan hanya ruang lingkup yang mengizinkan yang kedua.
- Palsukan token yang hanya menyamar sebagai akun uji milik Anda sendiri secara bawaan. Membuktikan bahwa server menerima akun *Anda sendiri* dengan peran yang dinaikkan membuktikan cacat itu sepenuhnya; menyamar sebagai pengguna nyata menambah kerugian, bukan bukti.
- Jangan pernah memakai rahasia yang berhasil dipecahkan atau token palsu untuk menjangkau data pengguna nyata. Berhenti pada respons terlindungi pertama yang membuktikan penerimaan.
- Perlakukan setiap token yang ditangkap sebagai kredensial yang hidup — karena memang itulah dia. Simpan dengan aman, samarkan dalam laporan, dan jangan pernah menempelkan token nyata ke situs web dekoder daring milik pihak ketiga: siapa pun yang menjalankan situs itu kemudian akan memegang kredensial Anda.
- Pecahkan rahasia hanya terhadap token yang diterbitkan untuk penugasan ini, dan jalankan pemecahannya pada perangkat keras Anda sendiri, jangan pernah terhadap server langsung.
- Jika token palsu tanpa diduga memberikan akses melampaui ruang lingkup pengujian, berhenti, simpan buktinya, dan beri tahu kontak eskalasi sebelum melanjutkan.
- Simpan <mark>catatan mutasi</mark> (mutation log): setiap varian token yang Anda kirim, endpoint tujuannya, dan responsnya. Temuan JWT hanya dapat dipercaya bila dapat direproduksi, dan catatan itulah yang membuatnya demikian.

Satu pembedaan yang perlu ditanamkan dalam pikiran sebelum kita mulai, karena mengaburkannya menghasilkan laporan yang buruk. Tiga hasil berbeda sering dicampuradukkan: token bisa *didekode* (itu memang rancangannya, dan bukan temuan), token bisa *mengandung data sensitif* (itu temuan paparan), dan token yang dimodifikasi atau dipalsukan bisa *diterima* (itu adalah pembobolan autentikasi). Hanya yang ketiga yang membuktikan kegagalan verifikasi. Bab ini kebanyakan tentang yang ketiga — dan tentang memahami yang pertama dengan cukup baik untuk mencobanya secara jujur.

```diff
- Token bisa didekode — itu memang rancangannya, dan bukan temuan
+ Token yang dimodifikasi atau dipalsukan bisa diterima — itu adalah pembobolan autentikasi
```

## Apa sebenarnya JWT itu

> **Ide besar:** Pengkodean bukanlah enkripsi — siapa pun dapat membalikkannya tanpa kunci dan tanpa izin.

JSON Web Token adalah tiga potong teks yang digabungkan oleh dua titik:

```text
header.payload.signature
```

Itulah seluruh formatnya. Setiap potong terkodekan <mark>base64url</mark>, frasa yang patut dibongkar dengan kata-kata sederhana. Base64 adalah cara menulis byte arbitrer — data mentah nol-dan-satu yang dipakai komputer — hanya dengan karakter tercetak biasa, sehingga data itu bisa berjalan dengan aman di dalam format teks seperti alamat web atau header. Base64url adalah dialeknya yang aman bagi URL: dua karakter yang akan menimbulkan masalah di alamat ditukar dengan yang lebih aman, dan karakter bantalan yang ditambahkan base64 biasa di akhir dibuang. Pengodean bukanlah enkripsi dan bukan perlindungan dalam bentuk apa pun: siapa pun dapat membalikkannya tanpa kunci dan tanpa izin, seperti siapa pun dapat membaca pengumuman yang ditulis dalam alfabet publik. Ingat kalimat itu; separuh kesalahpahaman di bidang ini mati tepat di sana.

Ketiga potong itu, satu per satu:

- **Header** adalah objek JSON kecil — JSON adalah format teks terstruktur, dibangun dari kolom bernama dan nilai, yang dipakai API web di mana-mana. Header menyebutkan *algoritma* yang dipakai untuk menandatangani token dan dapat membawa petunjuk tentang kunci mana yang memverifikasinya. "Algoritma" di sini berarti resep matematika yang persis; nama-nama yang akan Anda temui, seperti `HS256` dan `RS256`, dijelaskan di bawah.
- **Payload** adalah objek JSON lain: <mark>klaim-klaimnya</mark>. Klaim hanyalah pernyataan yang dibuat token — tentang siapa ini, siapa yang menerbitkannya, kapan ia berakhir. Klaim adalah pernyataan, bukan fakta; apakah mereka layak dipercaya sepenuhnya bergantung pada potongan ketiga.
- **<mark>Tanda tangan</mark>** (signature) adalah buktinya. Ia dihitung atas dua potong pertama — atas teks terkodekan persis `header.payload` — menggunakan sebuah kunci. Jika ada yang mengubah satu karakter saja dari header atau payload, tanda tangan tidak lagi cocok, dan server yang memeriksa dengan benar akan menolak token itu.

> [!IMPORTANT]
> Dua kata yang terdengar mirip dan tidak boleh digabungkan: **penandatanganan** dan **enkripsi**. Penandatanganan membuktikan *asal dan keutuhan*: "pemegang kunci ini yang menghasilkan ini, dan ia belum diubah." Ia tidak menyembunyikan apa pun — payload tetap dapat dibaca semua orang. Enkripsi membuktikan *kerahasiaan*: "hanya pemegang kunci lain ini yang bisa membaca ini." Ia tentang menyembunyikan isi. Token bertanda tangan adalah amplop tersegel dengan jendela kaca; token terenkripsi adalah amplop buram. Kebanyakan JWT di dunia nyata ditandatangani, bukan dienkripsi, dan itulah sebabnya pembacaan yang akan Anda lakukan mungkin terjadi sama sekali.

```diff
- Menandatangani token menyembunyikan payload-nya dari pembaca
+ Penandatanganan membuktikan asal dan keutuhan — payload tetap dapat dibaca semua orang
```


Spesifikasi — buku aturan publik, yang disebut RFC — memberi kedua bentuk itu nama. Token bertanda tangan adalah **<mark>JWS</mark>** (JSON Web Signature, RFC 7515), dan ia memiliki tiga segmen yang baru saja Anda temui. Token terenkripsi adalah **JWE** (JSON Web Encryption, RFC 7516), dan ia memiliki *lima* segmen, karena enkripsi memerlukan potongan tambahan: informasi pembungkus kunci dan bahan inisialisasi, istilah yang disinggung kembali secara singkat di bagian pembela. Spesifikasi JWT dasar itu sendiri adalah RFC 7519. Ketika bagian selanjutnya menyebut "daftar periksa RFC 8725", itu adalah dokumen Praktik Terbaik Terkini — buku aturan yang mengumpulkan, di satu tempat, bagaimana verifikator harus berperilaku untuk menghindari setiap kisah kegagalan dalam bab ini.

Nama-nama algoritma menjadi jelas setelah Anda melihat polanya. `HS256` berarti HMAC — sidik jari berkunci, dihitung dengan satu rahasia bersama — menggunakan fungsi hash SHA-256. Ia <mark>simetris</mark>: rahasia yang sama menandatangani dan memverifikasi, jadi setiap verifikator harus memegang rahasia itu sendiri. `RS256` berarti tanda tangan yang dibuat dengan RSA, sistem <mark>asimetris</mark> dengan dua kunci berbeda: kunci privat yang menandatangani dan dirahasiakan, serta kunci publik yang memverifikasi dan bisa diberikan kepada siapa pun. `ES256` adalah ide asimetris yang sama yang dibangun di atas matematika kurva eliptik alih-alih RSA. Simetris versus asimetris adalah persimpangan terpenting di bab ini: beberapa bencana klasik terjadi tepat di tempat sistem mencampuradukkan keduanya.

## Mendekode token asli dengan tangan

> **Ide besar:** Klaim adalah pernyataan, bukan fakta; apakah klaim itu layak dipercaya bergantung sepenuhnya pada tanda tangannya.

Cukup anatomi — mari membaca satu token. Ini adalah token asli dengan bentuk persis yang dipakai skill, diterbitkan untuk akun uji:

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciIsImV4cCI6MTc2NTU4NDAwMH0.fqfkMS8tjJq2k4IWI1Qiw94P95pfJYr0D9sVRKEP6aA
```

Pisahkan di titik-titiknya. Tiga segmen. Sekarang dekode segmen pertama dari base64url — secara lokal, di mesin Anda sendiri, jangan pernah di situs web, sesuai gerbang di atas. Bunyinya:

```json
{"alg":"HS256","typ":"JWT"}
```

Header mengatakan: token ini ditandatangani dengan HS256 — resep simetris dengan rahasia bersama — dan tipenya adalah `JWT`. Dekode segmen kedua:

```json
{"sub":"test-acct-02","role":"user","exp":1765584000}
```

Payload membuat tiga klaim. `sub`, *subjek*, mengatakan token ini adalah tentang akun `test-acct-02`. `role` adalah klaim khusus — bukan salah satu nama terdaftar standar, melainkan yang dipilih aplikasi ini untuk dirinya — yang mengatakan peran akun adalah `user`. Dan `exp`, *kedaluwarsa*, mengatakan token berhenti berlaku pada momen yang diberikan sebagai hitungan detik sejak epoch standar (titik hitung yang dipakai bersama oleh semua stempel waktu komputer, tengah malam di awal 1970 dalam UTC); nilai ini jatuh pada 13 Desember 2025, 00:00:00 UTC. Segmen ketiga adalah tanda tangan: 32 byte keluaran HMAC, terkodekan base64url. Anda tidak bisa mendekode makna darinya; ia bukan teks. Tugasnya hanyalah cocok atau tidak cocok ketika server menghitungnya ulang.

Nama klaim terdaftar — kosakata standar yang didefinisikan RFC — patut ditemui sekali, dalam satu kelompok, karena kisah pengujian klaim nanti mengedit mereka satu per satu:

| Claim | Name in full | What it asserts |
|---|---|---|
| `iss` | Issuer | Who signed and issued this token |
| `sub` | Subject | Who or what the token is about |
| `aud` | Audience | Which service this token is intended for |
| `exp` | Expiration time | The moment after which it must be refused |
| `nbf` | Not before | The moment before which it must be refused |
| `iat` | Issued at | When it was created |
| `jti` | JWT ID | A unique identifier for this token |

Kolom header punya kosakata kecilnya sendiri. `alg` sudah Anda kenal. `typ` adalah tipe token. `kid`, <mark>ID kunci</mark>, memberi tahu server kunci mana yang dipakai untuk memverifikasi — label yang tampak tak berdosa yang menjadi seluruh kisah serangan nanti. Dan tiga kolom memberi tahu server tempat *mengambil* kunci atau kunci mana yang dibawa token itu sendiri: `jku` (URL kumpulan kunci), `x5u` (URL sertifikat), dan <mark>`jwk`</mark> (kuncinya sendiri, tertanam). Ingat ketiganya. Token yang tiba membawa kunci verifikasinya sendiri, atau petunjuk untuk mengambilnya, adalah orang asing yang menyerahkan surat rekomendasi yang mereka tulis tentang diri mereka sendiri — dan sebagian server, secara historis, menerima persis hal itu.

> [!TIP]
> Fase kerja pertama sang operator mencerminkan apa yang baru saja Anda lakukan, pada skala sedikit lebih besar: buat akun uji pada setiap tingkat hak istimewa yang tersedia, tangkap token asli untuk setiap akun dan setiap tipe token, dekode header dan payload secara lokal, dan catat algoritma, ID kunci, tipe, dan setiap klaim — ditambah masa berlaku, penerbit, dan audiens. Lalu petakan endpoint mana menerima tipe token mana. Belum ada serangan. Anda tidak bisa mengenali penerimaan yang abnormal hingga Anda tahu, dengan tepat, seperti apa keadaan normal.

```mermaid
flowchart TD
    A["Mendekode token asli dengan tangan"]
    B["Langkah 1 · Petakan cara server memverifikasi"]
    C["Kisah 1-3 · none, kebingungan, rahasia lemah"]
    D["Kisah 4-6 · kid, kunci sendiri, tanda tangan tak diperiksa"]
    E["Peta yang lebih luas: layanan, struktur, siklus hidup"]
    F["Sisi pembela"]
    G["Pelaporan dan uji ulang"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

## Langkah 1 — Petakan cara server memverifikasi, dengan mengubah satu hal dalam satu waktu

> **Ide besar:** Perilaku terima/tolak server adalah peta logika verifikasinya, dan setiap mutasi adalah pasak penelitinya.

Menguji keamanan JWT bersifat metodis alih-alih eksotis, dan fase ini adalah metodenya dalam bentuk paling murni. Sang operator mengirim serangkaian token ke endpoint terlindungi — endpoint yang menolak permintaan tanpa token sah — dan mencatat persis apa yang dilakukan server terhadap masing-masing:

1. Kirim token asli. Catat respons keberhasilan garis dasar. Inilah wujud penerimaan.
2. Kirim token yang sama dengan satu karakter tanda tangan terakhir dirusak. Server yang sehat menolaknya: tanda tangan tidak lagi cocok.
3. Kirim token dengan satu karakter payload diubah, tanda tangan tak tersentuh. Server yang sehat menolaknya karena alasan yang sama — tanda tangan dihitung atas payload asli, bukan yang ini.
4. Kirim token dengan segmen tanda tangan dibuang seluruhnya. Server yang sehat menolaknya, karena tidak ada yang bisa diverifikasi.
5. Catat kesalahan, kode status, dan waktu yang persis untuk setiap penolakan.

> [!TIP]
> Mengapa mencatat kesalahan dengan begitu cermat? Karena perbedaan kesalahan mengungkapkan seberapa banyak jalur verifikasi yang berjalan. Penolakan yang mengatakan "algoritma tidak diizinkan" memberi tahu Anda bahwa server memeriksa algoritma dan berhenti lebih awal. Penolakan yang mengatakan "verifikasi tanda tangan gagal" pada token yang tanda tangannya *tidak ada* memberi tahu Anda sesuatu yang lebih aneh — bahwa verifikator berjalan jauh ke pemeriksaan tanda tangan tanpa kunci sama sekali — dan ia sering mengidentifikasi pustaka perangkat lunak beserta keluarga versinya. Perilaku terima/tolak server adalah peta logika verifikasinya, dan setiap mutasi dalam fase ini adalah pin penanda seorang juru ukur.

Arah kerja untuk semua yang mengikuti adalah dari yang paling tidak invasif ke yang paling invasif: edit klaim dengan tanda tangan tidak sah terlebih dahulu, lalu token tanpa tanda tangan, lalu token yang ditandatangani ulang, lalu token berkunci penyerang. Setiap mutasi yang diterima mempersempit pemalsuan yang akan bekerja. Dan standar pembuktiannya tidak pernah berubah: dampak dibuktikan hanya dengan akun uji milik Anda, dan satu permintaan palsu yang diterima adalah pembuktian lengkap. Anda berhenti di sana.

```mermaid
flowchart TD
    A["Token tiba di endpoint yang dilindungi"]
    B["Baca header: algoritma dan ID kunci"]
    C{"Apakah algoritmanya ada di daftar izinkan server?"}
    D["Tolak: algoritma tidak diizinkan"]
    E["Muat kunci yang ditetapkan untuk algoritma itu"]
    F["Hitung ulang tanda tangan atas header.payload"]
    G{"Apakah tanda tangannya cocok?"}
    H["Tolak: verifikasi tanda tangan gagal"]
    I["Validasi setiap klaim: kedaluwarsa, penerbit, audiens, tipe"]
    J{"Apakah semua klaim lolos?"}
    K["Tolak: validasi klaim gagal"]
    L["Terima permintaan"]
    A --> B
    B --> C
    C -->|"tidak"| D
    C -->|"ya"| E
    E --> F
    F --> G
    G -->|"tidak"| H
    G -->|"ya"| I
    I --> J
    J -->|"tidak"| K
    J -->|"ya"| L
```


## Kisah satu — algoritma yang berarti "tanpa tanda tangan": alg=none

> **Ide besar:** Token yang memilih none telah memilih "jangan periksa saya" — dan server yang menghormati pilihan itu menerima apa pun.

Kolom header `alg` ada agar verifikator tahu resep mana yang dipakai untuk memeriksa tanda tangan. Satu nilai dalam registri tidak pernah dimaksudkan untuk penerapan nyata: `none`, yang berarti *tanpa tanda tangan sama sekali* — token meminta untuk dipercaya atas kata-katanya.

Kisah kegagalannya menulis dirinya sendiri. Jika server membaca algoritma dari token — membiarkan token memilih metode verifikasinya sendiri — maka token yang memilih `none` telah memilih "jangan periksa saya." Siapa pun kemudian dapat menulis klaim apa pun yang mereka suka: subjek apa pun, peran apa pun, kedaluwarsa kapan pun, dengan segmen tanda tangan kosong, dan server yang mematuhi pilihan itu menerima semuanya.

```diff
- Header adalah tempat yang aman untuk mempelajari cara token harus diverifikasi
+ Server menetapkan algoritma dalam konfigurasinya sendiri; token tidak pernah memilih cara ia dinilai
```


Varian yang diuji sang operator, dan apa yang diselidiki masing-masing:

| Variant | Header change | Signature segment | Signal of success | Edge case |
|---|---|---|---|---|
| Classic none | alg set to none | Empty, trailing dot kept | Protected endpoint returns 200 | Some servers reject empty but accept missing segment |
| Case variants | None, NONE, nOnE | Empty | Acceptance on any variant | Strict libraries compare case-sensitively and are safe |
| Missing signature | alg unchanged | Segment removed | Acceptance means signature never checked | Some gateways strip empty segments before the app |
| Blank signature | alg unchanged | Whitespace or null byte | Acceptance | Rare parser quirk; note the exact bytes used |
| none with kid | alg none plus a valid kid | Empty | Acceptance shows kid lookup precedes alg checks | May indicate a custom verifier |

Dua rincian konstruksi penting. Pertama, pertahankan titik di akhir: token tetap punya tiga segmen, yang ketiga hanya kosong — `header.payload.` — kecuali jika varian yang diuji memang bentuk segmen-hilang. Kedua, susun token ini dengan tangan, mengodekan persis JSON header yang Anda inginkan, alih-alih dengan pustaka JWT: pustaka menolak mengeluarkan header cacat bentuk, dan kecacatan bentuk itu adalah pengujiannya.

Baterai yang lebih dalam dalam skill menyelidiki setiap lapisan yang bisa menangkap serangan ini secara terpisah — pengurai JSON, pembanding algoritma, dan pengurai segmen tanda tangan — dengan konstruksi seperti nilai algoritma berbantalan spasi (`"alg":" none"`), escape Unicode di dalam JSON (`"alg":"non\u0065"`, di mana escape itu mengeja huruf terakhir), kunci `alg` ganda dalam satu objek header (dua nilai, dan pengurai berbeda tidak sepakat tentang mana yang menang), serta titik berlebih atau hilang yang salah dihitung oleh pengurai berbasis pemisahan. Setiap varian adalah mutasinya sendiri yang tercatat, karena penolakan hanya memberi tahu Anda *lapisan mana* yang menangkapnya jika Anda mengubah satu hal.

Disiplin penafsiran untuk hasilnya: respons 401 — status standar "tidak berwenang" — yang membawa "algorithm not allowed" berarti daftar izinkan berjalan, yang sehat. Respons 401 yang membawa "signature verification failed" pada token alg=none berarti verifikator melanjutkan ke pemeriksaan tanda tangan tanpa kunci; catat string kesalahan persisnya. Dan negatif yang sehat dan jelas patut dilaporkan sebagai negatif: server yang mengunci algoritmanya dan menolak `none` dengan bersih layak dicatat demikian.

Alat baris perintah JWT khusus yang distandarkan skill, jwt_tool, menghasilkan varian none untuk Anda:

```bash
# Exploit: alg=none attack — emits none variants of the token
python3 jwt_tool.py "$TOKEN" -X a

# Exploit: null signature — strips the signature, keeps the original alg
python3 jwt_tool.py "$TOKEN" -X n
```

> [!NOTE]
> Disiplin mode, dalam istilah skill sendiri: <kbd>-X a</kbd> dan <kbd>-X n</kbd> mengeluarkan token *kandidat* — mereka tidak mengirimnya. Setiap varian yang dikeluarkan tetap melewati catatan mutasi Anda dan pengiriman satu per satu, karena jwt_tool mengeluarkan beberapa pengodean dan hanya respons per varian yang memberi tahu Anda lapisan pengurai mana yang bereaksi.

## Kisah dua — kunci publik yang menjadi rahasia: kebingungan RS256 ke HS256

> **Ide besar:** Server telah dibuat memperlakukan nilai yang diterbitkan sebagai rahasia, sehingga siapa pun dapat menandatangani apa pun.

Inilah kegagalan paling mendidik di bab ini, jadi pelan-pelanlah.

Ingat persimpangannya: RS256 bersifat asimetris. Penerbit menandatangani dengan kunci privat yang disimpannya, dan setiap layanan verifikator memakai *kunci publik* — publik justru karena aman dibagikan. Ia diterbitkan, dengan sengaja, di alamat standar: <mark>endpoint JWKS</mark>, `/.well-known/jwks.json`, di mana JWKS (JSON Web Key Set) hanyalah daftar kunci verifikasi yang diterbitkan dalam bentuk JSON. Siapa pun boleh mengambilnya. Itulah rancangannya, dan rancangan itu sehat.

HS256 bersifat simetris: satu rahasia bersama menandatangani sekaligus memverifikasi.

Sekarang bug-nya. Misalkan verifikator, alih-alih bersikeras "token di sini adalah RS256 dan diperiksa dengan kunci publik RSA ini", bertanya kepada token algoritma apa yang dipakainya — dan misalkan rutinitas verifikasinya menerima satu objek kunci untuk semua algoritma. Penyerang mengambil kunci publik (secara sah — ia memang publik), mengubah header token menjadi `HS256`, dan menandatangani token dengan HMAC *memakai byte kunci publik sebagai rahasia bersama*. Server, mengikuti instruksi token, memverifikasi HMAC memakai kunci publik RSA-nya sebagai rahasia — dan tanda tangan cocok, karena penyerang memakai byte yang persis sama. Server telah dibuat memperlakukan nilai yang diterbitkan sebagai rahasia. Siapa pun bisa menandatangani apa pun.

Pengujiannya, langkah demi langkah:

| Step | Action | What it proves |
|---|---|---|
| 1 | Obtain the public key from the JWKS endpoint, a certificate, or docs | The key material is public, as designed |
| 2 | Re-encode the key exactly as the server-side library would load it | Byte format is the usual failure point |
| 3 | Set alg to HS256 and sign the token with the public key bytes | Tests whether the verifier follows token alg |
| 4 | Submit to a protected endpoint | Acceptance proves key-type confusion |
| 5 | Vary key formatting (PEM with/without headers, trailing newline) | Identifies the exact library behaviour |

> [!WARNING]
> Langkah 2 layak mendapat paragrafnya sendiri, karena di situlah penguji jujur keliru menyimpulkan "tidak rentan." Kunci publik RSA dapat ditulis dalam beberapa format byte: blok PEM — bentuk teks dengan baris header dan footer `-----BEGIN PUBLIC KEY-----` — persis sebagaimana diterbitkan, dengan atau tanpa baris baru terakhirnya; dengan karakter akhir baris berbeda; sebagai isi base64 mentah tanpa header atau footer; atau sebagai DER, bentuk biner dari struktur yang sama. HMAC tidak peduli pada struktur apa pun ini — ia memperlakukan rahasianya sebagai tumpukan byte buram — sehingga serangan hanya bekerja jika tumpukan yang Anda pakai untuk menandatangani *byte demi byte sama* dengan tumpukan yang dihasilkan pemuat kunci server. Skill meresepkan mencoba enam format, berurutan, masing-masing sebagai mutasi tercatat terpisah: PEM persis sebagaimana diterbitkan; yang sama dengan baris baru terakhir dicabut; yang sama dengan akhir baris CRLF; isi base64 mentah; byte DER dari SubjectPublicKeyInfo (dapat diperoleh dengan `openssl pkey -pubin -in pub.pem -outform DER`); dan, jika server mengekspos kunci sebagai JWK, serialisasi persis yang akan dibangun ulang oleh pemuatnya. jwt_tool mengotomatiskan upaya itu dengan berkas kunci publik target:

```bash
# Exploit: key confusion (RS->HS) — needs the target's public key file
python3 jwt_tool.py "$TOKEN" -X k -pk lab-public.pem
```

`-X k` mencoba kunci publik dalam pengodean yang diketahuinya; jika gagal, iterasi format byte manual di atas adalah jalan cadangannya, bukan jalan buntu.

Dan analisis kegagalannya, dinyatakan dengan kejujuran yang dituntut skill: jika keenam format ditolak dengan kesalahan *tanda tangan* (alih-alih kesalahan algoritma), verifikator kemungkinan memang mengunci algoritma per kunci — tetapi Anda belum membuktikannya, karena verifikator bertipe kunci dan upaya format byte yang salah menghasilkan respons identik. Laporkan "kebingungan tidak tercapai di enam pengodean kunci", jangan pernah "tidak rentan", kecuali Anda juga memegang kesalahan penolakan algoritma untuk header HS256 itu sendiri. Kondisi yang membuat keberhasilan mungkin atau tidak mungkin, untuk laporan:

| Condition | Likelihood of success | Notes |
|---|---|---|
| Server selects algorithm from the token header | High | Root cause of the classic confusion attack |
| Library API takes one key object for all algorithms | High | Common in older or loosely typed stacks |
| Server pins the algorithm in configuration | Low | Correct defence; record as a negative |
| Separate keys per algorithm enforced by key ID | Low | kid binding to key type defeats confusion |

Akar penyebabnya, disebutkan oleh RFC 8725 bagian 3.1 dan 3.2: verifikator harus memakai <mark>daftar izinkan</mark> algoritma yang eksplisit dan tidak boleh membiarkan token memilih di antara tipe kunci. Setiap kisah di bagian berikutnya adalah cara berbeda menyelundupkan pengaruh yang sama itu — token memilih bagaimana ia akan dinilai — melewati verifikator yang hanya tampak patuh.

## Kisah tiga — rahasia yang bisa ditebak: pemecahan rahasia lemah

> **Ide besar:** Pemecahan berhasil melawan asal-usul, bukan melawan entropi.

Kembali ke token yang kita dekode. Ia adalah HS256: satu rahasia bersama menandatangani dan memverifikasi. Rancangan itu sah — banyak sistem memakainya dengan baik — tetapi ia memusatkan seluruh keamanan pada satu pertanyaan: *seberapa kuat rahasianya?*

Jika rahasianya adalah nilai panjang yang dihasilkan secara acak, jawabannya adalah "cukup kuat sehingga menebak tidak ada harapan." Jika rahasianya adalah kata yang dipilih manusia — nama produk, nilai contoh dari tutorial, kata `secret` itu sendiri — maka siapa pun yang memegang satu token asli dapat memainkan permainan menebak luring, dan permainan itu berat sebelah menguntungkan penebak. Inilah sebabnya. Tanda tangan adalah sidik jari dari `header.payload` di bawah rahasia itu. Diberi token asli, penebak dapat mengambil rahasia kandidat, menghitung ulang sidik jari di mesin mereka sendiri, dan membandingkan. Cocok: rahasia ditemukan, dan ia kini dapat menandatangani *apa pun*. Tidak cocok: tebak lagi. Server tidak pernah terlibat, jadi tidak ada yang tercatat, tidak ada yang dibatasi lajunya, dan jutaan kandidat dapat dicoba. Itulah yang dibeli penyerang dengan kata "<mark>luring</mark>", dan itulah sebabnya pertahanannya adalah <mark>entropi</mark> — keacakan yang sesungguhnya — alih-alih kewaspadaan.

> [!WARNING]
> Metode sang operator, berurutan. Pertama, daftar pendek rahasia bawaan dan yang terdokumentasi vendor — sedikit dan murah untuk diuji. Lalu rahasia yang diturunkan dari target: nama produk, nama perusahaan, hostname, nilai yang terlihat di konfigurasi publik atau pesan kesalahan. Lalu serangan kamus sungguhan, dibatasi waktu, dengan daftar kata sandi standar. Dan sepanjang itu, satu kebiasaan verifikasi: sebelum mempercayai penyiapannya, pastikan ia memulihkan rahasia yang Anda kendalikan, pada token yang Anda buat sendiri. Berkas masukan yang salah kode gagal diam-diam sebagai "tidak ada hasil", dan kegagalan diam tampak persis seperti rahasia yang kuat.

Dari mana rahasia lemah sebenarnya berasal — tabel asal-usul yang menjadi dasar skill menyusun daftar kandidat:

| Provenance | Concrete examples of the pattern | Where you lawfully find them |
|---|---|---|
| Framework/tutorial defaults | `your-256-bit-secret` (the jwt.io debugger default), `secret`, `mysecret`, `changeme`, `supersecret` | jwt.io defaults, library README examples, getting-started guides for the identified stack |
| Copied example code | Secrets appearing verbatim in high-traffic tutorials and Q&A answers for the target's framework | Public code search for the framework's signing call with a string literal |
| Environment leakage | `.env` files, `docker-compose.yml`, CI variables committed to public repos of the target organisation | In-scope public repositories and exposed-config findings from the wider assessment |
| Mobile/desktop client bundles | The secret shipped inside an APK/IPA/JS bundle because the client also "verifies" tokens | Static analysis of the in-scope client application |
| Target-derived | Product name, company name, hostname, project codename, with year/case/suffix mutations | Engagement knowledge; feed through hashcat rules rather than by hand |
| Cross-environment reuse | The staging secret, obtained legitimately from a staging token in scope, tried against production | Your own staging test accounts |

Pemecahan berhasil melawan asal-usul, bukan melawan entropi — kalimat itu adalah bagian ini dalam bentuk mini. Peralatan yang diresepkan skill adalah hashcat, alat pemulihan kata sandi standar, yang mode <kbd>16500</kbd>-nya didedikasikan untuk JWT: ia mengambil token lengkap sebagai masukannya dan menguji rahasia kandidat dengan menghitung ulang HMAC dan membandingkan tanda tangan, menangani HS256, HS384, dan HS512 secara otomatis berdasarkan panjang tanda tangan.

```bash
# One genuine captured token per line in the hash file
printf '%s\n' 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciIsImV4cCI6MTc2NTU4NDAwMH0.fqfkMS8tjJq2k4IWI1Qiw94P95pfJYr0D9sVRKEP6aA' > lab-token.txt

# Straight dictionary attack
hashcat -m 16500 -a 0 lab-token.txt /usr/share/wordlists/rockyou.txt

# Dictionary + rules (catches capitalisation, year suffixes, leetspeak)
hashcat -m 16500 -a 0 lab-token.txt /usr/share/wordlists/rockyou.txt -r /usr/share/hashcat/rules/best64.rule

# Show any recovered secret for this hash file
hashcat -m 16500 lab-token.txt --show
```

Catatan operasional yang membedakan pengujian sungguhan dari sandiwara:

- Verifikasi peralatannya terlebih dahulu: buat token dengan rahasia yang Anda pilih, pastikan hashcat memulihkannya dari daftar kata yang mengandung rahasia itu, dan baru kemudian jalankan terhadap token yang ditangkap.
- Token dalam berkas hash harus byte-persis: tanpa spasi tambahan melampaui baris baru, tanpa pembungkusan baris dari tempelan terminal. Periksa panjangnya terhadap panjang token yang Anda harapkan.
- Batasi waktu dan catat pengujiannya: nama dan ukuran daftar kata, kumpulan aturan, durasi, dan laju kandidat masuk ke laporan, sehingga "tidak terpecahkan" terkuantifikasi — bukan termasuk dalam N kandidat selama T jam pada laju terukur — tidak pernah dinyatakan sebagai klaim kekuatan.
- HS512 tidak berarti lebih sulit dipecahkan daripada HS256 untuk rahasia lemah: hambatannya adalah jumlah kandidat, bukan lebar hash. Jangan biarkan laporan menyiratkan sebaliknya.

jwt_tool melakukan serangan yang sama tanpa akselerasi GPU; ia adalah alat yang tepat untuk daftar kurasi kecil, di mana biaya awal hashcat tidak ada gunanya, dan ia memverifikasi rahasia yang ditemukan terhadap token dalam pengujian yang sama:

```bash
# Dictionary crack against a captured token
python3 jwt_tool.py eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciJ9.gtqRWTFzLXgWQVwekJIDi1Zh_yA2P6rmA1KEz8k2cRU -C -d /usr/share/wordlists/rockyou.txt

# Verify a single candidate secret against the token
python3 jwt_tool.py eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciJ9.gtqRWTFzLXgWQVwekJIDi1Zh_yA2P6rmA1KEz8k2cRU -C -p 'your-256-bit-secret'
```

Dan ketika rahasia jatuh, urutan konfirmasinya penting: tandatangani ulang token asli yang *tidak dimodifikasi* dengan rahasia yang dipulihkan dan pastikan server menerimanya, *sebelum* mengubah klaim apa pun. Dengan begitu, jika token palsu berikutnya ditolak, Anda tahu penolakan itu tentang klaimnya, bukan tentang penandatanganan Anda. Penafsiran hasilnya, untuk laporan:

| Observation | Interpretation |
|---|---|
| Secret found in a small wordlist within minutes | Secret is human-chosen and weak |
| Secret equals a documented default | Deployment never changed the example config |
| Same secret works across environments | Secret reuse; rotation and scoping failure |
| No hit after a time-boxed large list | Report as "not cracked within effort", never as "strong" |

Catat kategori sumber rahasia dalam laporan — "rahasianya adalah bawaan contoh jwt.io" adalah temuan yang bisa ditindaklanjuti dengan perbaikan yang jelas — dan jangan pernah nilai rahasia mentahnya di kanal bersama.

## Kisah empat — label yang memilih kunci: injeksi kid

> **Ide besar:** Penyerang tidak lagi memilih kunci — mereka memprogram pencariannya.

Header `kid` — ID kunci — ada agar server yang memegang beberapa kunci dapat memilih yang benar. Dengan sendirinya ia adalah label. Bahayanya ada pada cara label itu *dipakai*: pencarian kunci diimplementasikan dengan apa pun yang dimudahkan tumpukan — kueri basis data, jalur berkas, pencarian peta, kadang perintah shell pada peralatan lawas — dan jika label penyerang mengalir ke mesin itu tanpa disanitasi, penyerang tidak lagi memilih kunci. Mereka memprogram pencariannya.

**Injeksi SQL melalui kid.** Jika pencarian dibangun dengan menempelkan label ke kueri basis data — pada dasarnya, "pilih kunci yang ID-nya adalah '<kid>'" — maka kid yang membawa tata bahasa SQL dapat menulis ulang kueri sehingga basis data mengembalikan string yang dipilih penyerang sebagai kunci verifikasi:

```text
' UNION SELECT 'attacker-controlled-secret' -- 
```

Penyerang kemudian menandatangani token dengan string persis itu sebagai rahasia HMAC, dan server memverifikasinya terhadap nilai yang berhasil ditipu untuk dikembalikan oleh basis datanya sendiri. Standar pembuktiannya adalah penerimaan token yang ditandatangani dengan string yang diinjeksikan, atau kesalahan basis data yang berubah ketika tanda kutip seimbang versus tidak seimbang. Jangan ekstrak data tabel; titik injeksi itulah temuannya. (Jika kerajinan injeksi SQL itu sendiri baru bagi Anda, panduan injeksi SQL Library ini mengajarkannya dari sudut pandang basis data.)

**Penjelajahan jalur melalui kid.** Jika kunci dimuat dari berkas yang dinamai oleh label — secara konsep `keys/<kid>.pem` — maka kid yang mengandung urutan `../`, ejaan "naik satu folder" yang dipahami setiap sistem berkas, berjalan keluar dari folder kunci. Kid berupa `../../../../dev/null` menunjuk ke berkas kosong yang dimiliki setiap sistem mirip Unix, menjadikan kunci verifikasi string byte kosong; penjelajahan ke berkas mana pun yang isinya diketahui dan stabil melakukan hal yang sama dengan isi itu. Tandatangani dengan byte berkas yang persis — termasuk apakah baris baru di akhir ada, yang Anda tentukan dengan mencoba keduanya. Rute ini sekaligus menjadi orakel keberadaan berkas: perbedaan antara kesalahan "berkas ada, kunci salah" dan "berkas hilang" membocorkan jalur mana yang ada, bahkan ketika tidak ada tanda tangan yang pernah sah.

**Injeksi perintah melalui kid.** Jarang pada tumpukan modern, hadir pada pembungkus shell dan skrip pengambilan kunci lawas: nilai kid yang mengandung `;`, `$(...)`, atau penanda backtick — ejaan yang membuat shell menjalankan perintah kedua. Standar pembuktiannya hanyalah perbedaan waktu atau kesalahan, atau pencarian out-of-band ke domain yang Anda kendalikan. Berhenti pada sinyal pertama.

> [!NOTE]
> **Kejanggalan jalan cadangan.** Pada tumpukan bertipe longgar, nilai kid seperti `__proto__`, string kosong, atau non-string JSON — angka, larik, objek di header tempat string seharusnya berada — dapat mengenai cabang cadangan: kunci bawaan, kunci pertama dalam kumpulan, atau tanpa kunci sama sekali dengan verifikasi dilewati. Kirim masing-masing sebagai mutasinya sendiri dan catat cabang mana yang disiratkan pesan kesalahan.

Tabel ringkasnya, pada tingkat pembuktian:

| Variant | Technique at proof level | Signal | Edge case |
|---|---|---|---|
| Path traversal kid | kid containing ../ sequences toward a known empty or predictable file | Token signed with empty or known content accepted | Only test with benign known-content files |
| SQL injection kid | kid containing a quote and a UNION-style marker | Server error or acceptance with attacker-known key value | Error-based evidence is enough; do not extract data |
| Command injection kid | kid containing shell metacharacters | Timing or error change | Stop at the first behavioural signal |
| Empty / missing kid | Remove kid entirely | Server falls back to a default key | Fallback key may be a documented default |
| Unknown kid | Random kid value | Server ignores kid and uses its only key | Harmless alone; matters with multi-key stores |
| kid to attacker key file | kid as a URL or absolute path to hosted content | Server loads attacker key material | Rare, but critical when present |

Akar penyebabnya, sekali lagi, adalah kepercayaan pada kolom header yang dikendalikan penyerang. `kid` menjangkau lebih banyak tempat pembuangan — lebih banyak jenis mesin — daripada kolom header mana pun, itulah sebabnya skill mengujinya bahkan ketika pengujian algoritma kembali bersih. Melewatkan kid karena `none` gagal adalah salah satu kesalahan klasik dalam pekerjaan ini.

## Kisah lima — token yang membawa kuncinya sendiri: jwk, jku, x5u, x5c

> **Ide besar:** Verifikator memeriksa token terhadap kunci yang dipasok token itu sendiri — pernyataan keaslian yang ditandatangani sendiri.

Keluarga kebingungan mencapai bentuknya yang paling murni di sini. Empat parameter header membiarkan token memengaruhi *dari mana kunci verifikasinya berasal*:

- **`jwk`** menanamkan kunci publik di dalam token itu sendiri (RFC 7515 bagian 4.3).
- **`jku`** memberikan URL tempat kumpulan kunci dapat diambil (RFC 7515 bagian 4.2).
- **`x5u`** memberikan URL tempat sertifikat dapat diambil.
- **`x5c`** membawa rantai sertifikat secara sebaris, di header.

Masing-masing ada untuk rancangan peralihan (rollover) yang sempit dan sah. Masing-masing bersifat bencana ketika verifikator serbaguna menghormatinya untuk token arbitrer, karena alasan yang sama dalam setiap kasus: penyerang menghasilkan pasangan kunci baru, menandatangani dengan separuh privat, memasok atau menunjuk separuh publik, dan verifikator memeriksa token terhadap kunci yang dipasok token itu sendiri — pernyataan yang ditandatangani sendiri tentang keasliannya sendiri. Tidak ada bahan kunci sisi server yang terlibat sama sekali.

Pengujian `jwk` tertanam adalah kisah terpendek di bab ini: hasilkan pasangan kunci RSA (dan, secara terpisah, pasangan kurva eliptik P-256) untuk penugasan; susun token untuk akun uji Anda; tandatangani dengan kunci privat; tanamkan kunci publik sebagai header `jwk`; kirim. Penerimaan adalah pembobolan verifikasi lengkap. Varian terdegradasi layak satu mutasi lagi: tanamkan `jwk` yang `kid`-nya cocok dengan ID kunci server yang sah — sebagian verifikator mencari ID itu, tidak menemukan yang bertentangan, dan tetap jatuh kembali ke kunci tertanam. Verifikator mana pun yang menerima `jwk` tertanam dari token yang tidak tepercaya gagal terhadap RFC 8725 bagian 3.2 secara langsung; tidak ada konfigurasi sah di mana API publik harus menghormatinya.

Varian URL menambahkan dimensi kedua. Baterai pengujiannya, dalam urutan meningkat:

| Test | Construction | What it distinguishes |
|---|---|---|
| Plain redirect | `jku` set to your hosted JWKS URL, token signed with your key, matching `kid` in both | No allow-list at all |
| Subdomain lookalike | `jku` on `issuer.example.evil.example` or `evil-issuer.example` | Allow-list implemented as substring/suffix match on the string rather than parsed-host comparison |
| Allowed-host path abuse | `jku` on the real issuer host but a path you control (open redirect, user-content path, misconfigured bucket) | Host-only allow-list with no path constraint |
| Redirect chain | Your URL on an allowed host 302-redirects to your JWKS elsewhere | Fetcher follows redirects without re-validating the final URL |
| URL parser quirks | `https://issuer.example@evil.example/jwks.json`, embedded credentials, `@` confusion, trailing-dot hostnames, mixed case scheme | String-prefix checks vs. real URL parsing |
| Scheme downgrade | `http://` instead of `https://` on an allowed host | Fetcher accepts plaintext key transport |

Disiplin pembuktian untuk keluarga ini: gunakan pasangan kunci baru yang dibuat untuk penugasan, samarlah hanya sebagai akun uji Anda, dan catat target mengambil JWKS Anda — pengambilan itu, yang dicatat server Anda sendiri dengan alamat sumber, user-agent, dan waktunya, adalah bukti kuat bahwa server mempercayai header itu, dan ia mengidentifikasi komponen mana yang melakukan pengambilan. Mode injeksi jwt_tool adalah cara token buatan tangan seperti itu dirakit secara non-interaktif, ditandatangani dengan kunci yang Anda pasok:

```bash
# Inject claims non-interactively and sign the result with a known
# secret (lab work): -I selects inject mode, -pc/-pv set payload claims
python3 jwt_tool.py "$TOKEN" -I -pc sub -pv test-acct-02 -pc role -pv admin -S hs256 -p 'lab-secret'
```

> [!WARNING]
> Dan bahkan ketika substitusi kunci itu sendiri gagal — kunci yang diambil ditolak karena `kid` tidak cocok, atau validasi rantai sertifikat berjalan — *pengambilan* itu sendiri masih bisa menjadi temuan. Verifikator yang mengambil URL arbitrer dari header token dapat diarahkan ke alamat internal dalam lingkungan yang secara eksplisit dalam ruang lingkup — endpoint metadata cloud, port administrasi internal — mengubah pemeriksaan JWT menjadi primitif pemalsuan permintaan sisi server, cara membuat server mengirim permintaan yang tidak bisa dikirim penyerang secara langsung. Catat setiap pengambilan yang diterima server Anda; laporan menggambarkan orakel itu dengan jujur, entah pemalsuannya selesai atau tidak.

Varian `x5c` mencerminkan `jwk` tertanam dengan satu perangkap format: sertifikat dalam `x5c` adalah base64 — base64 standar, *bukan* base64url — dari sertifikat DER, menurut RFC 7515. Hasilkan sertifikat bertanda tangan sendiri untuk kunci Anda, tempatkan di `x5c`, tandatangani dengan kunci privat. Ia berhasil hanya jika verifikator mengekstrak kunci publik dari sertifikat daun tanpa memvalidasi rantai ke akar tepercaya — tetapi persis itulah yang secara historis dilakukan beberapa pembantu pustaka "ambil kunci dari header", karena `x5c` tampak berwibawa. Uji baik daun bertanda tangan sendiri maupun daun di bawah otoritas sertifikat terbitan sendiri yang Anda buat; penerimaan salah satunya adalah pembobolan penuh, dan penerimaan varian rantai tetapi bukan daun memberi tahu Anda logika rantai parsial ada.

Demi kelengkapan, mode pengutak-atikan jwt_tool adalah meja kerja untuk kisah pengeditan klaim yang mengikuti — ia mengedit klaim dan header secara interaktif dan menandatangani ulang dengan kunci yang Anda pasok:

```bash
# Tamper mode: interactive claim/header editing, re-signs with a key you
# supply with -p (password/secret) or -pr (private key file)
python3 jwt_tool.py "$TOKEN" -T
python3 jwt_tool.py "$TOKEN" -T -p 'your-256-bit-secret'

# Decode and fingerprint a token (also fingerprints likely hashcat mode)
TOKEN='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciJ9.gtqRWTFzLXgWQVwekJIDi1Zh_yA2P6rmA1KEz8k2cRU'
python3 jwt_tool.py "$TOKEN"
```

## Kisah enam — tanda tangan yang tidak diperiksa siapa pun: bug verifikasi dan pengutak-atikan klaim

> **Ide besar:** Uji satu klaim per token, dan matriksnya memberi tahu Anda persis klaim mana yang tidak pernah diperiksa server.

Sebagian verifikator gagal tanpa tipu daya header sama sekali: kode verifikasinya sendiri yang salah. Ini diuji sebagai mutasi polos atas token asli, sebelum mengasumsikan rute eksotis diperlukan:

| Flaw class | Mutation | Mechanism |
|---|---|---|
| Empty signature accepted | Genuine header/payload, signature segment present but empty, alg unchanged | Verifier treats empty signature as "nothing to check" and skips comparison |
| Missing signature accepted | Third segment and its dot removed entirely | Split-based parsing yields two parts; verifier indexes defensively and defaults to accept |
| Null-byte truncation | Signature followed by `%00` and garbage in the raw request, or a signature segment that decodes with trailing zero bytes | C-string comparison stops at the null; or decoded-length mismatch ignored |
| Prefix comparison | Signature truncated to its first 8–16 characters | Verifier compares with a substring/`startsWith` check, sometimes introduced as a "tolerance" hack |
| Case-mangled signature | Signature segment with letter case flipped | base64url is case-sensitive; acceptance implies the verifier normalises or compares decoded-then-reencoded loosely |
| Timing side channel | No mutation — measure verification latency across many candidate signatures | Non-constant-time string comparison of the expected vs. supplied signature leaks prefix correctness byte by byte; only practical against local/lab verifiers, but its presence proves `==` was used on MACs instead of a constant-time compare |
| Verification skipped on error | Token with an unknown `kid` or malformed header field that makes key lookup throw | Exception handler returns "valid" or the middleware falls through to the handler on any exception (fail-open) |
| Decode-vs-verify API misuse | Any forged token at all | Application calls the library's *decode* function (which does not verify) and treats the returned claims as authenticated — the single most common real-world JWT bug |

> [!IMPORTANT]
> Baris terakhir itu layak ditekankan, karena ia adalah kegagalan dunia nyata yang paling umum dari semuanya: kebanyakan pustaka JWT menawarkan dua fungsi, satu yang hanya mendekode dan satu yang mendekode *dan memverifikasi*. Kode aplikasi yang memanggil yang pertama dan memperlakukan klaim yang dikembalikan sebagai terautentikasi tidak punya verifikasi untuk diserang — tidak ada yang perlu dibingungkan, dipecahkan, atau diinjeksikan. Token palsu mana pun berhasil. Ketika setiap pengujian eksotis terasa tidak perlu karena pemalsuan naif pertama berhasil, inilah biasanya alasannya.

Dua catatan pola pustaka dari skill, dijelaskan berdasarkan mekanisme alih-alih panji versi. Di ekosistem Node, pola kegagalan yang bertahan lama adalah aplikasi memanggil fungsi verifikasi tanpa opsi yang mengunci algoritma yang diizinkan, membiarkan header token mengendalikan verifikasi — memungkinkan baik `none` (pada versi sangat lama) maupun kebingungan RS→HS. Dan untuk token kurva eliptik (`ES256`), selalu uji tanda tangan serba nol — pengodean base64url dari 64 byte nol — karena kelas cacat yang dipopulerkan CVE-2022-21449, masalah "Psychic Signatures" pada verifikasi ECDSA Java, di mana tanda tangan yang kedua komponennya nol terverifikasi sebagai sah untuk kunci mana pun karena implementasi gagal memeriksa rentangnya. Verifikator ECDSA mana pun yang melewatkan pemeriksaan rentang jatuh pada tanda tangan yang bisa Anda susun tanpa kunci sama sekali.

Penyelidikan kesesuaian yang terkait: RFC 7515 mengharuskan verifikator menolak token yang header <mark>`crit`</mark>-nya — daftar ekstensi *kritis* yang harus dipahami untuk memproses token — menyebutkan ekstensi yang tidak mereka pahami. Verifikator yang tidak pernah bereaksi terhadap `crit` sama sekali tidak patuh dan patut ditandai bahkan tanpa pembobolan penuh.

**Pengutak-atikan klaim** adalah tempat semua ini menjadi dampak. Kegagalan tanda tangan memblokir edit klaim yang naif, jadi pengujian klaim entah mengikuti pemalsuan yang bekerja — rahasia yang terpecahkan, kebingungan, kunci tertanam yang diterima — atau mereka mengungkapkan bahwa verifikasi tanda tangan tidak ada. Disiplinnya adalah satu klaim per token: token multi-edit yang ditolak tidak memberi tahu Anda apa-apa, sedangkan matriks per klaim memberi tahu Anda persis klaim mana yang tidak pernah diperiksa server.

| Claim | Tamper to test | What acceptance proves | Risk if unvalidated |
|---|---|---|---|
| sub | Replace with your second test account's ID | Subject never bound to the signature check | Full impersonation |
| role / roles | Add an administrator role | Authorization reads claims blindly | Privilege escalation |
| scope / permissions | Add write or admin scopes | Scope enforcement trusts the token | API-wide access expansion |
| exp | Extend far into the future | Expiry not checked | Sessions that never die |
| nbf | Move into the past | Not-before not checked | Early use of stolen tokens |
| iat | Backdate | Issued-at sanity not checked | Replay of old tokens |
| iss | Replace with an attacker or sibling issuer | Issuer not pinned | Cross-provider token forgery |
| aud | Replace with another service's audience | Audience not checked per service | Cross-service token reuse |
| tenant / org | Switch to another tenant ID | Tenant isolation trusts claims | Cross-tenant data access |
| typ | Swap access and ID or refresh token types | Token type not enforced | Refresh tokens used as access tokens |
| email_verified etc. | Flip verification flags | Step-up state trusts claims | Account recovery bypass |
| Custom business claims | Edit plan, quota, region, feature flags | Business logic trusts claims | Paid features unlocked free |

Urutan pembuktian untuk dampak, begitu jalur penandatanganan mana pun bekerja: palsukan token untuk akun uji berhak istimewa rendah milik Anda; naikkan peran, atau ubah subjek menjadi akun uji kedua milik Anda; panggil satu endpoint terlindungi dan catat respons yang diterima; berhenti. Lalu jalankan ulang permintaan yang sama dengan token asli untuk menunjukkan kontrasnya. Satu permintaan palsu yang diterima adalah pembuktian lengkap — dan menyamar sebagai pengguna nyata, ketika akun uji membuktikan cacat yang sama, adalah kesalahan klasik yang dicegah gerbang ini.

## Peta yang lebih luas: kebingungan lintas layanan, serangan struktur, dan siklus hidup token

> **Ide besar:** Validator terlemah dalam armada menentukan keamanan nyata semuanya.

Token palsu bukanlah satu-satunya bentuk kegagalan. Tiga keluarga lanjutan melengkapi peta sang operator, dan masing-masing diuji dengan token asli dan kesabaran sama besarnya dengan pemalsuan.

**Kebingungan lintas layanan dan penerbit.** Sistem jarang punya satu verifikator; mereka punya banyak, dan mereka menyimpang. Token dari aplikasi saudara bernilai rendah yang berbagi penerbit yang sama mungkin diterima API bernilai tinggi karena audiens tidak pernah diperiksa. Token dari lingkungan staging mungkin diterima di produksi karena kunci dan konfigurasi penerbit yang sama disalin melintasi keduanya. Token ID OIDC — token yang dimaksudkan membuktikan identitas kepada *klien* — mungkin diterima API sebagai token akses karena tipe dan audiens sama-sama tidak diperiksa. Token penyegaran yang diputar ulang sesudah rotasi mungkin mencetak token baru lagi, karena rotasi terjadi tanpa deteksi penggunaan ulang. Dan token asli yang dipakai sesudah perubahan kata sandi, atau sesudah keluar, mungkin begitu saja terus bekerja hingga kedaluwarsa, karena validasi tanpa keadaan tidak punya <mark>pencabutan</mark> dan tidak punya pemeriksaan versi: "keluar" bersifat kosmetik bagi token semacam itu. Setiap varian adalah pengujiannya sendiri, dengan sinyalnya sendiri, dan verifikator terlemah dalam armada menentukan keamanan nyata mereka semua.

**Serangan struktur.** Ini menargetkan lapisan *di sekitar* tanda tangan — penguraian dan penanganan klaim — dan paling penting dalam sistem multikomponen di mana gerbang dan aplikasi membaca token yang sama dengan pengurai berbeda. Objek JSON dengan kunci ganda adalah kasus lambangnya: format mengizinkan penulisan mereka, pengurai tidak sepakat apakah nilai pertama atau terakhir yang menang, dan payload yang membawa klaim yang sama dua kali bisa menjadi dua identitas berbeda bagi dua komponen berbeda — sementara tanda tangan, jika Anda memegang jalur penandatanganan yang bekerja, mencakup byte mentah yang diverifikasi kedua pengurai. Kebingungan tipe adalah saudaranya: klaim `role` sebagai string versus larik versus objek; klaim `aud` yang diperiksa dengan uji "mengandung" yang menerima nilai yang sekadar *mengandung* audiens yang diharapkan sebagai substring; klaim `exp` yang dikirim sebagai string, yang tidak pernah dievaluasi sebagian perbandingan sebagai angka sama sekali. Masing-masing diuji dengan menandatangani bentuk cacat itu dan memperhatikan komponen mana bertindak atas bacaan mana; hasil yang terbelah — satu komponen mencatat satu identitas sementara yang lain melayani data milik yang lain — adalah temuan <mark>diferensial pengurai</mark> bahkan jika tidak ada komponen yang "salah" sendirian.

**Token terenkripsi, secara singkat dan jujur.** Token JWE — lima segmen, terenkripsi alih-alih bertanda tangan — menggeser tujuan dari memalsukan tanda tangan menjadi mendekripsi isi, atau membuat server mendekripsi isi pilihan penyerang dan berperilaku berbeda secara teramati. Kelas surveinya: <mark>orakel bantalan</mark> RSA1_5 lawas, di mana kesalahan yang dapat dibedakan antara "bantalan tidak sah" dan "bantalan sah, kegagalan berikutnya" membiarkan kueri adaptif memulihkan kunci enkripsi (laporkan orakelnya; dekripsi penuh adalah demonstrasi lab, bukan kebutuhan lapangan); penyalahgunaan parameter PBES2, di mana jumlah iterasi yang dipasok token dapat memaksa server membakar CPU per upaya verifikasi (satu token dengan jumlah yang dinaikkan sedang dan pengukuran latensi membuktikan parameter itu dihormati dan tidak dibatasi — jangan pernah nilai skala produksi di luar lab); penurunan algoritma yang memperkenalkan kembali pembungkus kunci yang lebih lemah; dan kompresi yang diterapkan sebelum enkripsi tanpa batas ukuran. Disiplin batas: menetapkan bahwa orakel *ada*, dengan beberapa lusin permintaan terklasifikasi, adalah hasil penilaian yang diserahkan.

> [!IMPORTANT]
> **Siklus hidup di sekitar token.** Token yang terverifikasi sempurna tetap dapat disalahgunakan jika siklus hidupnya rusak — tanpa pemalsuan sama sekali. Pengujiannya: hadirkan token asli sesudah kedaluwarsanya, dan di setiap layanan saudara, karena validasi berbeda per layanan; pakai token penyegaran yang sama dua kali, lalu putar ulang yang *lama* sesudah rotasi, karena sistem yang sehat mendeteksi penggunaan ulang dan mencabut seluruh keluarga token; hadirkan token penyegaran dan akses di tempat masing-masing secara bertukar; dan pakai token sesudah keluar dan sesudah perubahan kata sandi. Dua penyalahgunaan harus tetap dibedakan dalam laporan karena perbaikannya berbeda: <mark>sidejacking</mark> adalah mencuri token yang secara sah dipegang korban (pertahanan: kebersihan transportasi dan penyimpanan, masa berlaku pendek, pengikatan pengirim), sedangkan <mark>fiksasi</mark> adalah menanamkan token yang sudah diketahui penyerang ke aliran korban (pertahanan: selalu cetak token baru di sisi server saat autentikasi, jangan pernah terima pengidentifikasi token yang dipasok klien). Mencampurkan keduanya menghasilkan saran perbaikan yang tidak memperbaiki keduanya.

**Manajemen kunci, dinilai sebagai alur kerjanya sendiri.** Pemalsuan adalah satu jalan masuk; infrastruktur kunci adalah jalan lainnya. Sang operator mengambil JWKS dan dokumen penemuan OpenID dan membandingkannya: apakah lokasi kunci yang diiklankan cocok dengan tempat kunci sebenarnya tinggal, dan bisakah dokumen penemuan basi menunjuk ke host yang dinonaktifkan dan dapat didaftarkan ulang — pengambilalihan akar kepercayaan penandatanganan itu sendiri? Mereka memeriksa kunci tanpa `kid`, nilai `kid` ganda di bahan kunci berbeda, dan kunci yang penggunaan dinyatakannya salah; mereka mengukur berapa lama verifikator menyimpan kumpulan kunci di tembolok, karena peralihan dan pencabutan sama-sama tertinggal sebesar masa hidup tembolok itu; dan selama peralihan mereka menguji apakah kunci yang dipensiunkan tetap diterima lama sesudah penggantinya diterbitkan — kunci pensiun yang tidak pernah meninggalkan kumpulan adalah pintu kedua permanen, dan jika ia dipensiunkan *karena* dugaan kompromi, ia adalah temuannya. Pertanyaan asal-usul untuk laporan: di mana kunci privat tinggal, siapa yang bisa membacanya, apakah kunci yang sama dipakai bersama lintas lingkungan atau produk saudara, dan adakah rotasi terdokumentasi yang pernah benar-benar dijalankan? Kunci yang tidak pernah dirotasi sejak commit pertama proyek adalah temuan bahkan ketika tidak ada pemalsuan yang berhasil.

**Data sensitif dalam token.** Terakhir, temuan tenang yang tidak memerlukan pemalsuan sama sekali. Karena payload dapat dibaca berdasarkan rancangan, apa pun yang ditempatkan di dalamnya terpapar kepada siapa pun yang bisa membaca token — termasuk log, peramban, dan jalur analitik. Data pribadi (email, telepon, nama lengkap, alamat), pengidentifikasi internal, daftar izin lengkap, dan yang terburuk rahasia itu sendiri — kunci API, rahasia sesi, bendera reset — semuanya mengubah pencurian token menjadi pencurian kredensial dan mengajarkan model hak istimewa kepada penyerang. Pengiriman dan penyimpanan memperburuknya: token di URL bocor ke log dan perujuk, token di penyimpanan lokal peramban dapat dibaca skrip mana pun di origin itu, dan token tanpa kedaluwarsa mengubah kebocoran apa pun menjadi kredensial permanen. Laporkan ini sebagaimana adanya — temuan paparan — secara terpisah dari temuan pemalsuan mana pun, dan jangan pernah menggelembungkan kemampuan mendekode semata menjadi kerentanan.

## Peralatan sang operator, dan skrip pemeriksaan

> **Ide besar:** Catatan mutasi adalah yang mengubah "rasanya saya mengirim sesuatu seperti itu" menjadi reproduksi yang dapat dijalankan ulang peninjau.

Peralatan dalam pekerjaan ini biasa saja; disiplin di sekitarnyalah kerajinannya. Di terminal — jendela perintah teks saja — sang operator menyimpan: one-liner dekode base64url lokal (base64 dengan terjemahan aman-URL dan bantalan dipulihkan) untuk pemeriksaan header dan payload tanpa situs pihak ketiga; `jq`, alat kecil yang mencetak JSON terdekode dengan rapi dan membedakan klaim asli dari klaim termutasi; `openssl`, untuk menghasilkan pasangan kunci uji, memeriksa sertifikat dan kunci publik, dan menghasilkan tanda tangan HMAC dan RSA dengan tangan; pustaka JWT lokal dalam bahasa skrip untuk menyusun varian token yang tepat — header khusus, byte kunci mentah, kecacatan bentuk yang disengaja; hashcat atau John the Ripper dalam mode HMAC-SHA256 untuk pemecahan luring yang dibatasi waktu pada Kisah tiga, dijalankan secara lokal; dan server HTTP kecil lokal, atau host statis mana pun yang Anda kendalikan, untuk meng-hosting JWKS uji selama pengujian `jku` dan `x5u`, dengan pencatatan akses diaktifkan — catatan itu menjadi bukti pengambilan yang diandalkan Kisah lima.

Di peramban, panel aplikasi dan jaringan peralatan pengembang menunjukkan tempat token disimpan, cara mereka dikirim, dan endpoint mana yang menerimanya; profil peramban bersih per akun uji menjaga token tidak melintasi antar-akun; dan dekode cepat terjadi di konsol peramban lokal, jangan pernah di situs web dekoder daring. Di Burp Suite — proksi pencegat yang dilalui lalu lintas oleh penguji, yang di sini digerakkan melalui jembatan MCP-nya — riwayat proksi mengumpulkan token asli lintas aliran (masuk, penyegaran, perubahan kata sandi, perubahan hak istimewa), Repeater mengirim token termutasi satu perubahan dalam satu waktu dan membandingkan respons, Comparer membedakan respons terima dan tolak dengan tepat, dan Decoder menangani pemeriksaan segmen base64url cepat di dalam lingkungan pengujian. Ekstensi berfokus JWT dapat menandai masalah algoritma, `kid`, dan klaim untuk mempercepat triase, tetapi setiap tanda harus diverifikasi manual dengan mutasi terkendali sebelum dilaporkan — aturan yang sama yang diterapkan buku ini pada peringatan pemindai di mana-mana.

Skill membawa skrip pemeriksaan lengkap yang melakukan persis pekerjaan pemetaan pada bagian dekode — ia tidak memverifikasi apa pun, dengan sengaja, karena tugasnya adalah menunjukkan kepada Anda dengan tepat apa yang akan dihadapi verifikator. Satu-satunya masukan eksternalnya adalah token asli yang ditangkap untuk akun uji Anda, diteruskan sebagai argumen:

```python
#!/usr/bin/env python3
"""Inspect a JWT and its issuer's JWKS. No verification is performed;
this maps exactly what the verifier will be working with."""
import base64
import json
import sys

import requests

ISSUER = "http://127.0.0.1:8080"
JWKS_URL = ISSUER + "/.well-known/jwks.json"


def b64url_decode(segment: str) -> bytes:
    return base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4))


def main() -> None:
    token = sys.argv[1]
    header_b64, payload_b64, signature_b64 = token.split(".")
    header = json.loads(b64url_decode(header_b64))
    payload = json.loads(b64url_decode(payload_b64))
    print("HEADER :", json.dumps(header, indent=2))
    print("PAYLOAD:", json.dumps(payload, indent=2))
    print("SIGLEN :", len(b64url_decode(signature_b64)), "bytes")

    jwks = requests.get(JWKS_URL, timeout=5).json()
    for key in jwks.get("keys", []):
        match = "  <-- matches token kid" if key.get("kid") == header.get("kid") else ""
        print(f"JWKS key: kid={key.get('kid')} kty={key.get('kty')} "
              f"use={key.get('use')} alg={key.get('alg')}{match}")


if __name__ == "__main__":
    main()
```

Baca ia sebagai bab sejauh ini, yang dimekanisasi: pisahkan di titik, pulihkan bantalan base64url yang dibuang format, dekode header dan payload sebagai JSON, ukur panjang byte tanda tangan yang sebenarnya, lalu ambil kumpulan kunci yang diterbitkan penerbit dan tandai kunci mana yang ditunjuk `kid` token. Tidak ada di dalamnya yang mempercayai token; ia hanya meletakkan token dan kumpulan kunci berdampingan, yang merupakan sikap yang benar untuk semua yang mengikuti.

Setiap varian yang dikirim selama kisah-kisah dicatat dalam catatan mutasi yang dituntut gerbang izin. Bentuknya adalah tabel sederhana, satu baris per token yang dikirim:

| Variant | Header | Changed claims | Endpoint | Status | Response summary |
|---|---|---|---|---|---|
| Baseline genuine | As issued | None | The protected endpoint under test | Recorded | The acceptance every later row is compared against |
| Corrupted signature | As issued | None | Same endpoint | Recorded | Expected: rejection — the control that proves checking happens |
| alg=none | `alg` set to `none` | None | Same endpoint | Recorded | Acceptance is the Story one finding |
| Confusion | `alg` set to `HS256` | None | Same endpoint | Recorded | One row per public-key byte format tried |
| Claim edit | As issued, validly re-signed | Exactly one claim | Same endpoint | Recorded | One row per claim in the Story six matrix |

Catatan itu terasa seperti birokrasi selagi Anda menyimpannya dan seperti emas sesudahnya: ia adalah yang mengubah "rasanya saya mengirim sesuatu seperti itu" menjadi reproduksi yang dapat dijalankan ulang peninjau sesudah perbaikan, yang merupakan perbedaan antara temuan dan anekdot.

## Sisi pembela: pencegahan dan deteksi, kegagalan demi kegagalan

> **Ide besar:** Server, bukan token, yang memutuskan bagaimana token dinilai.

Setiap kisah di atas punya kendali spesifik yang menutupnya. "Pakai pustaka yang terpelihara" adalah prasyarat, tidak pernah keseluruhan perbaikan. Pemetaan yang diresepkan skill untuk bagian perbaikan laporan:

| Attack class | Detection signal in logs/telemetry | Defence (specific) |
|---|---|---|
| alg=none | Tokens arriving with `"alg":"none"` in decoded header telemetry; spikes in 401s with algorithm errors | Server-side algorithm allow-list of exactly one expected value; reject `none` unconditionally (RFC 8725 §3.1) |
| RS→HS confusion | HS* tokens presented to an asymmetric issuer's endpoints | Type keys per algorithm; the verifier's key object must be bound to one `alg`, and the allow-list set in configuration, never read from the header (RFC 8725 §3.1–3.2) |
| Embedded `jwk` | Any token carrying a `jwk` header at a public API | Reject tokens with `jwk` headers unless the deployment is one of the narrow rollover designs that require it |
| `jku`/`x5u` abuse | Outbound fetches from the auth service to non-issuer hosts; tokens carrying URL headers | Disable header-driven key fetching; if required, exact host allow-list, HTTPS only, no redirect following, fetched `kid` must match expected set (RFC 8725 §3.2) |
| kid injection | kid values containing quotes, `../`, or shell metacharacters in auth logs | Treat kid as an opaque lookup into a fixed in-memory key map; parameterise any database lookup; never build file paths or commands from it |
| Weak secret | Offline: none — this is why rotation and entropy are preventive | ≥256-bit randomly generated secret per environment, in a secrets manager, rotated on schedule and on suspicion (RFC 8725 §3.2/§5) |
| Verification-skip bugs (decode used as verify, fail-open handlers) | Forged-token canary suite in CI suddenly passing | One verification entry point; decode-only APIs banned in auth paths by lint/review; exceptions in verification must deny |
| Duplicate-key / parser differentials | Gateway and service disagreeing on token identity in audit logs | One canonical verifier at the trust boundary; reject payloads with duplicate keys at parse time |
| Lifecycle abuse (replay, no revocation) | Same refresh token presented twice; tokens used after logout events | Refresh rotation with reuse detection and family revocation; short access lifetimes; denylist or token-version claim for logout/password change (RFC 8725 §4) |
| JWE oracles | High volumes of decryption failures with distinguishable error classes from one source | Remove RSA1_5; uniform error responses and constant behaviour for all decryption failures; rate-limit verification failures |

Dijelajahi sebagai daftar periksa, verifikator yang diuji seharusnya menjawab ya untuk setiap baris tinjauan RFC 8725:

- [ ] Algorithms are allow-listed in server configuration; the header cannot select a different one (§3.1).
- [ ] Keys are typed: a key established for one algorithm cannot be used for another, and symmetric/asymmetric confusion is structurally impossible (§3.1–3.2).
- [ ] `jku`/`x5u` are either ignored or restricted to allow-listed HTTPS issuer hosts; embedded `jwk` is rejected (§3.2).
- [ ] The application uses the specific signing method it expects, not "any method this issuer ever uses" (§3.1).
- [ ] `iss` is validated against an exact expected value; `aud` is validated per-service; `exp`/`nbf` are always checked (§3.3/§5).
- [ ] Tokens are not accepted across types: access, ID, and refresh tokens are distinguished by `typ` or equivalent and enforced (§3.3).
- [ ] Symmetric secrets, where used, are strong, per-environment, and never the value from any example or default (§3.2).
- [ ] Sensitive data is absent from payloads, and tokens are transported and stored so theft windows are minimal (§5).

Catatan pertahanan, yang dikumpulkan menjadi kebiasaan sederhana, mengatakan hal yang sama dari sisi pembangun: kunci algoritma dalam konfigurasi server, karena header token tidak boleh memilih metode verifikasi; utamakan penandatanganan asimetris ketika banyak layanan memverifikasi, dan simpan kunci privat di penyimpanan kunci terkelola dengan rotasi; ikat setiap `kid` ke satu kunci dari satu tipe dan tolak pengidentifikasi yang tidak dikenal atau tidak cocok; jangan pernah ambil bahan kunci dari URL yang dipasok token; validasi *setiap* klaim pada *setiap* permintaan — tanda tangan, kedaluwarsa, not-before, penerbit, audiens, tipe, dan kedudukan subjek saat ini; jaga masa berlaku tetap pendek, rotasikan token penyegaran dengan deteksi penggunaan ulang, dan sediakan pencabutan untuk keluar, perubahan kata sandi, dan respons insiden; validasi token secara identik di setiap layanan, idealnya melalui satu pustaka verifikasi yang diperkeras atau di satu gerbang tepercaya; jangan tempatkan data sensitif di payload dan perlakukan payload sebagai publik; kirim token dalam header Authorization melalui TLS dan simpan di ingatan atau di cookie terlindungi, jangan pernah di URL; catat kegagalan verifikasi *beserta alasan kegagalannya* dan beri peringatan atas lonjakan kesalahan tanda tangan, penolakan algoritma, dan ID kunci tak dikenal; dan uji verifikator dalam integrasi berkelanjutan dengan kumpulan token palsu tetap — none, kebingungan, kunci salah, kedaluwarsa, audiens salah, tipe salah — yang semuanya harus ditolak pada setiap rilis.

## Pelaporan, uji ulang, dan kesalahan yang membatalkan pekerjaan baik

> **Ide besar:** Satu permintaan palsu yang diterima adalah pembuktian lengkap — meniru pengguna nyata, padahal akun uji membuktikan cacat yang sama, adalah kesalahan klasiknya.

Temuan JWT distrukturkan sebagai Bukti → Temuan → Jalur. Buktinya adalah header dan payload terdekode dari token asli, disamarkan untuk menunjukkan struktur tanpa mengekspos kredensial yang hidup; catatan mutasi, setiap varian dengan endpoint dan responsnya; dan respons berpasangan yang bersama-sama membuktikan celah — token asli diterima, token rusak ditolak, token palsu diterima. Untuk rahasia yang terpecahkan, bukti mencatat tipe token, kategori daftar kata, dan waktu pemecahan, dengan rahasianya sendiri ditangani menurut aturan data. Untuk temuan `jku` atau `x5u`, buktinya adalah catatan server Anda yang menunjukkan target mengambil kumpulan kunci Anda. Temuan menyebutkan kegagalan verifikasi yang persis — algoritma tidak dikunci, kebingungan tipe kunci, sumber kunci yang dikendalikan penyerang, rahasia lemah, klaim yang tidak divalidasi — menyatakan dampak dalam istilah akun (akun uji mana yang disamarkan atau dinaikkan, dan apa yang bisa dijangkau token palsu), dan mengidentifikasi setiap layanan yang menerima token, karena cacat verifikasi bersama melipatgandakan dampak. Jalur memberikan reproduksi minimum, perbaikan spesifik yang dipetakan ke kegagalan itu, dan resep uji ulang: token palsu yang sama harus ditolak dengan kesalahan tanda tangan atau klaim sesudah perbaikan, sementara token asli tetap bekerja. Kebersihan laporan menutup lingkaran: samarkan tanda tangan dan rahasia dalam laporan bersama, simpan token lengkap hanya di penyimpanan bukti aman penugasan, nyatakan hasil negatif untuk keluarga besar yang Anda uji, dan musnahkan atau arsipkan token tersimpan dan bahan terpecahkan Anda menurut aturan data ketika pekerjaan berakhir.

Dan kesalahan umum — masing-masing adalah cara nyata pekerjaan ini berjalan keliru — patut dibaca sebagai pemeriksaan diri terakhir. Menempelkan token langsung ke dekoder daring publik dan membocorkan kredensial. Melaporkan kemampuan mendekode atau klaim yang terlihat sebagai temuan kritis dengan sendirinya. Menyimpulkan serangan kebingungan gagal sesudah mencoba hanya satu format byte kunci publik. Mengubah beberapa klaim sekaligus dan tidak mempelajari apa-apa dari penolakan. Menguji pemalsuan hanya terhadap API utama sementara layanan saudara menerima token. Menyamar sebagai pengguna nyata ketika akun uji akan membuktikan cacat yang sama. Mengirimkan rahasia kandidat ke endpoint masuk langsung alih-alih memecahkan secara luring. Melupakan tipe token penyegaran, ID, dan lawas sementara hanya menguji token akses. Mengabaikan `kid` dan `jku` karena pengujian algoritma kembali bersih. Mengklaim rahasia kuat karena satu daftar kata melewatkannya. Kehilangan catatan mutasi, membuat temuan mustahil direproduksi atau diuji ulang. Dan merekomendasikan "pakai pustaka" tanpa menyebutkan perubahan konfigurasi persis yang dibutuhkan verifikator yang gagal.

## Kisah ini, diceritakan ulang dalam satu napas

> **Ide besar:** Baca setiap token dengan cara yang sama: header, klaim, tanda tangan — dan tanyakan apa yang sebenarnya membuktikan ini.

> Token adalah tiga potong teks: klaim yang bisa dibaca siapa pun, dan tanda tangan yang seharusnya membuktikan klaim-klaim itu diterbitkan oleh pihak tepercaya dan tidak pernah dimodifikasi.

Setiap kegagalan di bab ini adalah cara server menerima token yang tanda tangannya tidak benar-benar membuktikan hal itu — karena token memilih algoritmanya sendiri, atau memilih "none"; karena kunci publik yang diterbitkan diperlakukan sebagai rahasia; karena rahasianya adalah kata yang bisa ditebak dan satu token asli cukup untuk menebaknya secara luring; karena label kunci dibiarkan memprogram pencarian kunci, atau token begitu saja membawa kuncinya sendiri dan dipercaya; atau karena tidak ada yang memeriksa tanda tangan sama sekali, dan klaim-klaim — peran, subjek, kedaluwarsa, audiens — dipercaya sebagai hiasan. Pertahanannya adalah cerminannya: server, bukan token, yang memutuskan bagaimana token dinilai; kunci bertipe, dikunci, kuat, dan dirotasi; setiap klaim divalidasi pada setiap permintaan; dan seluruh verifikator diuji ulang dengan token palsu pada setiap rilis. Belajarlah membaca token sebagaimana Anda lakukan di awal bab ini — header, klaim, tanda tangan, dan pertanyaan "apa yang sebenarnya membuktikan ini?" — dan Anda memegang seluruh subjek dalam satu kebiasaan berpikir.

## Sumber & bacaan lanjutan

- RFC 7519 — JSON Web Token (JWT). The base specification: claims, compact serialisation, and the registered claim names (`iss`, `sub`, `aud`, `exp`, `nbf`, `iat`, `jti`). https://www.rfc-editor.org/rfc/rfc7519
- RFC 8725 — JSON Web Token Best Current Practices. The normative defence reference for this chapter: algorithm allow-listing, key typing, `jku`/`x5u` restrictions, and lifecycle guidance. https://www.rfc-editor.org/rfc/rfc8725
- RFC 7515 — JSON Web Signature (JWS). Header parameters (`alg`, `jku`, `jwk`, `kid`, `x5u`, `x5c`, `crit`) and the signing/verification model every confusion attack abuses. https://www.rfc-editor.org/rfc/rfc7515
- RFC 7516 — JSON Web Encryption (JWE). Five-part compact form, `alg`/`enc` key management modes (RSA1_5, RSA-OAEP, PBES2, key wrapping), and the `zip` parameter. https://www.rfc-editor.org/rfc/rfc7516
- RFC 7517 — JSON Web Key (JWK). Key representation and JWKS set format used by issuer discovery endpoints. https://www.rfc-editor.org/rfc/rfc7517
- RFC 7518 — JSON Web Algorithms (JWA). The algorithm registry (HS256/384/512, RS256, ES256, RSA1_5, PBES2) and its implementation requirements. https://www.rfc-editor.org/rfc/rfc7518
- OWASP Cheat Sheet Series — JSON Web Token Cheat Sheet for Java. Practical implementation guidance on storage, validation, and the none-algorithm and weak-secret failure modes. https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html
- jwt_tool (ticarpi) — documentation and source for the `-T`, `-X a`, `-X n`, `-X k`, `-C`, and `-S` modes used in this chapter. https://github.com/ticarpi/jwt_tool
- hashcat — mode 16500 (JWT) documentation and example hashes, for the offline cracking workflow and benchmark figures. https://hashcat.net/wiki/doku.php?id=example_hashes
- CVE-2022-21449 — Java ECDSA signature verification flaw (the "Psychic Signatures" issue), the mechanism reference for the all-zero ES256 signature test. https://nvd.nist.gov/vuln/detail/CVE-2022-21449

Referensi lengkap untuk semua isi bab ini — keluarga kebingungan algoritma secara mendalam penuh, katalog cacat verifikasi tanda tangan, serangan struktur token, survei JWE, penilaian manajemen kunci, dan skrip lab yang dapat dijalankan — adalah berkas skill yang ditautkan di bagian atas: [Arsenal/auth/offensive-jwt/SKILL.md](../../../Arsenal/auth/offensive-jwt/SKILL.md).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
