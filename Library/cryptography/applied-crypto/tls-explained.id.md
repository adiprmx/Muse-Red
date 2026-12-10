# TLS, Dijelaskan: Jabat Tangan di Balik Gembok

*Anda di sini: Library ▸ Kriptografi ▸ Kripto Terapan — naik ke [indeks Kripto Terapan](README.id.md) · [cabang Kriptografi](../README.id.md) · [pintu depan Library](../../README.id.md)*
**Tingkat:** <kbd>Mendalami</kbd> — mengasumsikan fondasi batang (bab Library 01–03); setiap istilah baru tetap dijelaskan saat pertama kali dipakai.

```mermaid
flowchart LR
    A["Library"] --> B["Cryptography"]
    B --> C["Applied Crypto"]
    C --> D["TLS, Explained"]
```


Di bab fondasi 01 Anda menyaksikan permintaan meninggalkan
peramban, melintasi jaringan, dan kembali sebagai halaman. Yang
tidak dibahas bab itu adalah *kabel milik siapa yang dilaluinya*.
Di antara peramban Anda dan server terdapat router, titik akses,
kabel, dan perusahaan yang belum pernah Anda dengar — dan di web
awal, setiap dari mereka dapat membaca segalanya: kata sandi, pesan,
rincian bank, semuanya, dalam teks polos. <mark>TLS</mark> —
Transport Layer Security — adalah protokol yang memperbaiki itu:
mesin di balik gembok di bilah alamat peramban Anda, di balik huruf
`s` pada `https`, dan di balik hampir setiap percakapan privat dua
mesin di internet modern. Bab ini membuka gembok itu: masalah apa
yang dipecahkan TLS, dua jenis kunci yang digabungkannya, sistem
sertifikat yang memberi tahu peramban *siapa* yang diajak bicara,
dan jabat tangan TLS 1.3 pesan demi pesan. Ia berakhir dengan apa
yang *tidak* dijanjikan gembok, dan cara terkenal TLS gagal.
> [!NOTE]
> **Sekilas:** TLS memberi dua mesin yang belum pernah bertemu
> sebuah percakapan privat yang bukti-utak-atik melintasi kabel
> milik orang asing — dan membuktikan identitas server sebelum kata
> sungguhan pertama diucapkan.
> - Alurnya: enkripsi versus penandatanganan sekali lagi, kecepatan
>   simetris versus pertukaran kunci asimetris, sertifikat dan
>   rantai kepercayaan, lalu jabat tangan TLS 1.3 pesan demi pesan.
> - Kejujurannya: gembok menjanjikan jalur privat ke server yang
>   disebutkan namanya — ia tidak pernah menjanjikan server itu
>   jujur.
> - Kegagalannya: sertifikat salah terbit dan kedaluwarsa, sejarah
>   penurunan versi (BEAST, POODLE), dan Heartbleed — bug
>   implementasi, bukan patahnya protokol.

**Sebelum mulai:** Anda perlu fondasi batang terlebih dahulu —
[01 · Cara kerja web](../../01-foundations-how-the-web-works.id.md)
dan [02 · Jaringan, sistem, dan identitas](../../02-foundations-networks-systems-and-identity.id.md)
di folder akar Library, yang membahas bagaimana permintaan mencapai
server dan seperti apa jalur jaringan itu. Semua yang lebih baru —
kunci, sertifikat, jabat tangan — dijelaskan dengan kata-kata biasa
saat pertama kali dipakai. Anda juga memerlukan kerangka bab 03:
memeriksa koneksi adalah pekerjaan biasa; menyadap lalu lintas
orang lain bukan, dan gerbang di bawah menggambar garis itu dulu.

> [!CAUTION]
> **Gerbangnya:** Menyambung ke server publik dan membaca sertifikat
> serta jabat tangan yang ditawarkannya kepada Anda adalah
> pemeriksaan biasa — server menyajikannya kepada setiap
> pengunjung. Menempatkan diri Anda di antara orang lain dan server
> mereka, memaksa koneksi mereka turun ke pengaturan yang lebih
> lemah, atau mendekripsi lalu lintas yang bukan milik Anda adalah
> penyadapan, dan hanya izin tertulis untuk sistem yang Anda miliki
> atau yang Anda ditugaskan mengujinya yang membuat semua itu
> menjadi pengujian alih-alih pelanggaran.
**Referensi lengkap:** bab ini adalah panduan berjalan; referensi
lengkap dan padat yang menjadi sumbernya — pengujian penurunan
protokol, katalog cacat sertifikat, pengujian validasi klien, dan
serangan historis bernama secara mendalam — adalah berkas skill:
[Arsenal/cryptography/tls-ssl-attacks/SKILL.md](../../../Arsenal/cryptography/tls-ssl-attacks/SKILL.md).

## Pertama, gerbang izin — dengan kata-kata sederhana

> **Ide besar:** Membaca jabat tangan yang ditawarkan server kepada
> Anda adalah pemeriksaan; menyentuh jabat tangan orang lain adalah
> penyadapan.

Pekerjaan TLS terbagi bersih menjadi dua. **Pemeriksaan** adalah
apa yang diajarkan bab ini: Anda menyambung ke server — sebagaimana
pengunjung mana pun — dan membaca apa yang disajikannya:
sertifikatnya, versi protokol yang dinegosiasikannya dengan *Anda*,
cipher yang dipilihnya untuk koneksi *Anda*. Tidak ada lalu lintas
orang lain yang terlibat, tidak ada yang dipaksa, dan server
mencatat koneksi Anda seperti koneksi lainnya. **Penyadapan dan
pengujian penurunan** adalah teknik aktif dalam skill: berdiri di
antara klien dan server, menyajikan sertifikat uji, memaksa versi
protokol lebih lama untuk melihat apakah mereka diterima. Itu sah
*hanya* di dalam ruang lingkup tertulis, dengan klien uji dan akun
uji milik Anda sendiri, pada posisi yang disebutkan izin tersebut.

Aturan yang mengikuti, dalam bahasa sehari-hari:

- Jangan pernah menyadap lalu lintas pengguna nyata, dan jangan
  pernah memaksa koneksi orang asing turun ke protokol lebih lemah
  untuk melihat apakah itu bekerja. Penyadapan dan pengujian
  penurunan hanya memakai klien uji dan akun uji milik Anda, pada
  posisi yang disebutkan ruang lingkup: penurunan yang bisa dipaksa
  pada penyiapan uji Anda adalah temuan; yang dipaksakan pada sesi
  orang lain adalah serangan.
- Jika pemeriksaan menemukan kunci privat atau bahan sesi orang lain
  yang terekspos, catat sidik jari dan buktinya, tangani persis
  sebagaimana diarahkan ruang lingkup, dan eskalasikan segera;
  jangan simpan atau pakai ulang. Hormati juga batas koneksi.

## Masalahnya: permintaan berjalan melalui kabel orang asing

> **Ide besar:** Jalur jaringan adalah rantai orang asing, dan HTTP
> polos menyerahkan salinan segalanya kepada setiap dari mereka.

Ingat jalur dari bab 01. Permintaan Anda meninggalkan perangkat,
melintasi jaringan lokal, melewati penyedia internet, melompat
melintasi router tulang punggung milik perusahaan yang tidak punya
hubungan dengan Anda atau situs yang dikunjungi, dan baru mencapai
server; responsnya menyusuri rantai yang sama secara terbalik.
Setiap lompatan dapat *membaca* lalu lintas itu — begitulah cara
perutean bekerja — dan dengan HTTP polos, membaca berarti membaca
*segalanya*: halamannya, kata sandi yang Anda ketik, cookie yang
membuat Anda tetap masuk.

Tiga kerugian berbeda mengikuti, dan TLS harus menjawab ketiganya:

- **Pengupingan.** Siapa pun di jalur — router yang dikompromikan,
  titik akses Wi-Fi yang bermusuhan, penyedia yang penasaran — dapat
  membaca percakapan itu. Inilah kerugian yang paling dibayangkan orang.
- **Pengutak-atikan.** Pembaca di jalur juga dapat *menulis*:
  mengubah unduhan dalam perjalanan, menyuntikkan skrip ke halaman,
  mengubah nomor rekening dalam respons.
- **Peniruan.** Jika tidak ada yang membuktikan identitas server,
  maka siapa pun yang menjawab *adalah* "server", sejauh yang bisa
  diketahui peramban Anda. Titik akses palsu tidak perlu merusak apa
  pun — ia cukup menjawab lebih dulu.

> [!IMPORTANT]
> Inilah sebabnya skill yang menjadi sumber bab ini bersikeras pada
> satu kalimat: **enkripsi tanpa autentikasi bukanlah perlindungan
> terhadap penyerang aktif.** Sebuah saluran bisa terenkripsi
> sempurna — kepada pihak yang salah. Pengacakan hanya separuh
> pekerjaan; mengetahui *siapa* yang berada di ujung lain jalur
> teracak itu adalah separuh lainnya, dan TLS menghadirkan keduanya
> bersama atau gagal dengan nyaring.

Jadi ringkasan rancangan TLS ada empat: dua mesin yang belum
pernah bertemu harus menyepakati kunci rahasia sementara orang
asing mendengarkan seluruh negosiasinya; klien harus memperoleh
bukti identitas server yang terikat pada kunci yang baru disepakati,
bukan klaim yang bisa disalin siapa pun; setiap pesan sesudah itu
harus rahasia dan bukti-utak-atik; dan semua itu harus cukup cepat
untuk seluruh web, pada setiap koneksi. Syarat 1 terdengar mustahil
— menyepakati rahasia sementara penguping mendengar setiap kata
kesepakatannya. Memecahkannya adalah trik dua kunci, dua bagian
dari sekarang. Pertama, pembedaan yang pernah digambar pustaka ini,
karena TLS memakai kedua separuhnya.

## Enkripsi dan penandatanganan, sekali lagi, secara singkat

> **Ide besar:** Enkripsi menyembunyikan isi; penandatanganan
> membuktikan asal — TLS memerlukan keduanya, untuk pekerjaan
> berbeda, pada momen berbeda.

Bab JWT cabang Auth menggambar garis ini dengan cermat; ia patut
dinyatakan ulang dalam satu napas, karena segala sesuatu di TLS
bergantung padanya: [panduan JWT](../../auth/tokens-and-sessions/jwt-walkthrough.id.md).

- **<mark>Enkripsi</mark>** adalah tentang menyembunyikan: ia membuat
  isi tidak dapat dibaca semua orang kecuali pemegang kunci yang
  tepat. Ia membuktikan *kerahasiaan* — "hanya pembaca yang dituju
  yang bisa membaca ini."
- **<mark>Penandatanganan</mark>** adalah tentang membuktikan: tanda
  tangan dihitung dengan satu kunci dan diperiksa dengan kunci lain,
  dan tanda tangan yang sah membuktikan *asal dan keutuhan* —
  "pemegang kunci ini yang menghasilkan ini, dan ia belum diubah."
  Ia tidak menyembunyikan apa pun.

```diff
- A signed message is a hidden message
+ Signing proves origin and integrity; encryption proves confidentiality — different promises, different keys
```

TLS memakai masing-masing di tempatnya. Sebagian besar koneksi —
halaman, kata sandi, panggilan API — **terenkripsi**, karena ia
harus disembunyikan dari jalur. Identitas server dibuktikan dengan
**tanda tangan**, karena menyembunyikan tidak pernah menjadi
maksudnya: maksudnya adalah hanya server asli yang bisa
menghasilkannya. Mencampuradukkan keduanya dan Anda mendapat
kesalahpahaman klasik: sertifikat bertanda tangan bukanlah dokumen
rahasia (siapa pun boleh membacanya — memang itulah tugasnya), dan
saluran terenkripsi ke orang asing tak terverifikasi adalah
percakapan privat dengan seseorang yang namanya tak pernah diperiksa.

## Dua jenis kunci: kecepatan simetris, pertukaran asimetris

> **Ide besar:** Kunci asimetris memecahkan perkenalan; kunci
> simetris mengangkut percakapan.

Kriptografi memiliki dua keluarga besar sistem kunci, dan TLS adalah pernikahan keduanya.

Enkripsi **<mark>simetris</mark>** memakai satu kunci untuk kedua
arah: rahasia yang sama mengacak dan membuka acakan. Ia sangat
cepat — prosesor modern memiliki instruksi khusus untuknya — dan
ialah yang benar-benar mengangkut lalu lintas web. Kelemahannya
adalah masalah perkenalan: kedua pihak memerlukan rahasia yang
*sama*, dan jika mereka belum pernah bertemu, bagaimana mereka
menyepakatinya sementara orang asing mendengarkan negosiasinya?

Kriptografi **<mark>asimetris</mark>** memakai pasangan dua kunci
berbeda: <mark>kunci privat</mark>, yang dirahasiakan pemiliknya,
dan <mark>kunci publik</mark>, yang diterbitkan untuk dipakai siapa
pun. Apa yang dilakukan satu kunci, hanya kunci lain yang bisa
membalikkannya — dan untuk tanda tangan arah yang penting adalah:
kunci privat menandatangani, kunci publik memverifikasi. Operasi
asimetris jauh terlalu lambat untuk mengenkripsi seluruh sesi web —
tetapi mereka memecahkan perkenalan dengan indah.

| Property | Symmetric | Asymmetric |
|---|---|---|
| Keys | One shared secret | A pair: private (kept) + public (published) |
| Who can encrypt / sign | Anyone holding the secret | Encrypt: anyone with the public key · Sign: only the private key's holder |
| Who can decrypt / verify | Anyone holding the secret | Decrypt: only the private key's holder · Verify: anyone with the public key |
| Speed | Very fast — carries bulk data | Slow — used briefly, at setup |
| The hard problem | Agreeing the secret safely | Proving the public key really belongs to its claimed owner |
| Role in TLS | Encrypts the actual conversation | Agrees the symmetric keys and proves identity at setup |

Trik dua kunci yang menjawab syarat 1 disebut <mark>pertukaran
kunci Diffie–Hellman</mark>, dalam bentuk kurva eliptik modernnya,
(EC)DHE. Dengan kata-kata sederhana ia bekerja seperti analogi cat
yang terkenal: setiap pihak mencampurkan warna rahasianya sendiri
ke dalam warna publik bersama dan mengirim campuran itu melintasi
kabel; setiap pihak lalu mengaduk rahasianya sendiri ke dalam
campuran yang *diterimanya*. Keduanya tiba pada warna akhir yang
sama — rahasia bersama — sementara penguping yang merekam kedua
campuran tidak dapat memisahkannya kembali. Matematikanya
(logaritma diskret secara klasik; kurva eliptik dalam bentuk
modern) membuat pencampuran mudah dan pemisahan, untuk keperluan
praktis, mustahil.

Tiga sifat trik ini mengangkut seluruh protokol. **Rahasia bersama
tidak pernah dikirim** — ia *diturunkan*, secara mandiri, oleh kedua
pihak, jadi tidak ada kunci sesi yang melintasi kabel untuk disalin
pendengar. **Kuncinya bersifat <mark>efemeral</mark>** — huruf `E`
pada (EC)DHE: setiap pihak menghasilkan pasangan baru untuk satu
koneksi ini dan membuangnya sesudahnya. Dan keefemeralan itu membeli
**<mark>kerahasiaan maju</mark>** (forward secrecy): jika kunci
privat jangka panjang server dicuri *tahun depan*, rekaman sesi
*tahun ini* tetap tidak dapat didekripsi, karena kunci sesinya
disepakati secara efemeral dan dibuang.

> [!NOTE]
> TLS yang lebih lama bisa bekerja secara berbeda: klien
> mengenkripsi rahasia sesi di bawah kunci publik server dan
> mengirimnya — *transport kunci RSA* — sehingga kunci jangka
> panjang benar-benar melindungi setiap sesi, dan mencurinya
> kemudian membuka setiap rekaman. TLS 1.3 menghapus mode itu
> seluruhnya; kerahasiaan maju tidak lagi opsional di sana. Skill
> memperlakukan "hanya transport kunci RSA statis" sebagai temuan
> lemah persis karena alasan ini.

Jadi pernikahannya adalah: kriptografi asimetris, dipakai sebentar
di awal, menyepakati kunci simetris segar dan membuktikan identitas;
kriptografi simetris, cepat dan kuat, mengangkut segala sesuatu
sesudahnya. Yang tersisa adalah masalah sulit keluarga asimetris
dari tabel: ketika server menyajikan kunci publik dan berkata "ini
kunci example.com," mengapa peramban Anda harus memercayainya?
Untuk itulah sertifikat ada.

## Sertifikat dan rantai kepercayaan

> **Ide besar:** Sertifikat adalah pernyataan bertanda tangan yang
> mengikat nama ke kunci publik — dan kepercayaan mengalir menuruni
> rantai mereka menuju akar yang sudah dibawa peramban Anda.

<mark>Sertifikat</mark> adalah dokumen kecil terstruktur yang
berkata, pada dasarnya: *kunci publik dalam dokumen ini milik
operator nama `example.com`*. Dengan sendirinya dokumen semacam itu
tidak akan berharga — siapa pun bisa mengetiknya. Yang memberinya
kekuatan adalah bahwa ia **ditandatangani** oleh organisasi yang
seluruh bisnisnya adalah memeriksa sebelum menandatangani:
<mark>otoritas sertifikat</mark> (certificate authority), atau CA.

Analogi kantor paspor itu tepat: kantor memeriksa dokumen Anda
terhadap aturannya dan menerbitkan paspor yang dipercaya pihak lain
bukan karena mereka memercayai *Anda*, melainkan karena mereka
memercayai *kantornya* dan pemeriksaannya. CA melakukan hal yang
sama untuk nama di internet: sebelum menerbitkan untuk
`example.com`, ia mengharuskan pemohon membuktikan kendali atas
nama itu — dengan menempatkan token di tempat yang hanya bisa
ditempati operator situs itu, misalnya. Baseline Requirements dari
CA/Browser Forum adalah buku aturan bersama yang harus diikuti CA
tepercaya publik untuk pemeriksaan dan penerbitan itu.

Peramban dan sistem operasi Anda dikirim dengan <mark>penyimpanan
kepercayaan</mark> (trust store) bawaan: daftar seratus lebih CA
*akar* yang tanda tangannya diterima peramban sebagai jangkar
kepercayaan. Ketika server menyajikan sertifikatnya, ia tidak
menyajikannya sendirian — ia menyajikan sebuah <mark>rantai</mark>:

```mermaid
graph TD
    A["Root CA - in the browser trust store"]
    B["Intermediate CA - signed by the root"]
    C["Server certificate - signed by the intermediate"]
    D["Name on the certificate matches the site"]
    E["Signature checks pass at every link"]
    A --> B
    B --> C
    C --> D
    D --> E
```

- **Sertifikat server** (si *daun*) menyebutkan nama situs, membawa
  kunci publik situs, menyatakan tanggal berlakunya, dan
  ditandatangani oleh CA perantara.
- Sertifikat **CA perantara** membuktikan perantara itu berwenang
  menerbitkan, dan ditandatangani oleh CA akar. Perantara ada agar
  kunci akar dapat tetap luring, di penyimpanan dalam, jarang
  menandatangani — perantara yang dikompromikan dapat dicabut tanpa
  membangun ulang penyimpanan kepercayaan dunia.
- Sertifikat **CA akar** ditandatangani sendiri dan *sudah berada
  di penyimpanan kepercayaan Anda*; keberadaannya sejak awal itulah
  jangkarnya. Rantai diverifikasi mata rantai demi mata rantai
  hingga ke sana.

Pemeriksaan peramban — kegagalan pada salah satunya menghentikan
koneksi:

| Check | Question it answers |
|---|---|
| Chain | Does each signature verify, up to a root in the trust store? |
| Name | Do the certificate's SANs (subject alternative names) include the exact hostname visited? |
| Dates | Is today inside the validity window — not expired, not yet-too-early? |
| Key usage | Is this certificate permitted for server authentication? |
| Revocation | Has the CA withdrawn it early, per the mechanisms it names? |

> [!WARNING]
> Baca pemeriksaan nama itu dengan saksama, karena kegagalan nyata
> tinggal di sana: sertifikat mengautentikasi **hostname**, bukan
> protokol dan bukan perusahaan. Entri ALPACA dalam skill bertumpu
> persis pada hal ini — sertifikat sah untuk hostname web yang
> dipegang *jenis server lain* (surat, FTP) membiarkan penyerang
> mencampuradukkan satu protokol dengan yang lain. Dan sertifikat
> untuk nama tiruan sangatlah sah — untuk nama tiruan itu. Rantai
> membuktikan *namanya*; bukan apakah nama itu layak dipercayai.

Satu lagi bagian mesin kepercayaan yang patut disebutkan:
<mark>Transparansi Sertifikat</mark> (Certificate Transparency, CT,
RFC 6962) mengharuskan sertifikat tepercaya publik dicatat dalam
log publik hanya-menambah yang bisa dicari siapa pun, sehingga
sertifikat yang diterbitkan diam-diam tidak lagi mungkin dalam
sistem publik — operator dapat mengawasi log untuk sertifikat yang
menyebutkan domain mereka yang tidak pernah mereka minta.

## Jabat tangan TLS 1.3, pesan demi pesan

> **Ide besar:** Satu perjalanan pulang-pergi negosiasi, kesepakatan
> kunci, dan pembuktian — dan segala sesuatu sesudah pesan kedua
> sudah terenkripsi.

Sekarang bagian utamanya. <mark>Jabat tangan</mark> (handshake)
adalah percakapan singkat yang dilakukan dua mesin sebelum
percakapan sungguhan: mereka menegosiasikan versi dan algoritma,
menyepakati kunci efemeral, dan server membuktikan identitasnya.
TLS 1.3 (RFC 8446) melakukan seluruh pekerjaan itu dalam satu
perjalanan pulang-pergi, pesan demi pesan:

```mermaid
flowchart TD
    A["Client - ClientHello, versions and suites"]
    C["key share - client ephemeral public"]
    D["Server - ServerHello, chosen suite"]
    E["server key share"]
    F["Both sides derive handshake secrets"]
    G["Server - EncryptedExtensions"]
    H["Server - Certificate"]
    I["Server - CertificateVerify signature"]
    J["Server - Finished"]
    K["Client verifies chain and signatures"]
    L["Client - Finished"]
    M["Application data - encrypted both ways"]
    A --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

**1. ClientHello — klien membuka, dan bertaruh.** Klien menawarkan
versi TLS dan rangkaian cipher-nya, nilai acak segar — dan, lompatan
1.3, sebuah <mark>bagian kunci</mark> (key share): nilai publik
(EC)DHE efemeranya untuk grup yang ia pertaruhkan didukung server.
TLS 1.2 menunggu diberi tahu grupnya, mengorbankan satu perjalanan
pulang-pergi penuh; 1.3 menebak X25519 yang hampir universal dan
hampir selalu benar. Ketika tebakannya salah, server membalas
HelloRetryRequest menyebutkan grup yang diinginkannya, dan klien
mengirim ClientHello kedua — satu-satunya kasus 1.3 dua putaran.

**2. ServerHello — server memilih.** Server menjawab: versi ini,
rangkaian cipher ini, nilai acaknya sendiri, dan bagian kunci
*miliknya*. Begitu kedua bagian kunci ada, kedua pihak menjalankan
trik (EC)DHE dan menurunkan rahasia bersama yang sama — dan darinya,
*kunci lalu lintas jabat tangan*. Segala sesuatu sesudah ServerHello
berjalan terenkripsi di bawah kunci itu.

**3. Server membuktikan dirinya — sudah di bawah enkripsi.** Server
kini mengirim, dalam satu penerbangan:

- **EncryptedExtensions** — tambahan hasil negosiasi (seperti
  protokol aplikasi, melalui ALPN) yang tidak pantas di teks polos.
- **Certificate** — rantai dari bagian sebelumnya: daun, perantara.
- **<mark>CertificateVerify</mark>** — tanda tangan, dibuat dengan
  kunci privat sertifikat, atas hash dari *seluruh jabat tangan
  sejauh ini*. Di sinilah identitas dan kesepakatan kunci menyatu:
  tanda tangan membuktikan "pemegang kunci privat sertifikat ini
  adalah pihak yang sama yang baru saja menyepakati kunci sesi ini
  dengan Anda." Sertifikat yang disalin tanpa kunci privatnya gagal di sini.
- **Finished** — nilai periksa berkunci atas seluruh transkrip,
  membuktikan kedua pihak melihat pesan identik, tidak diubah.

**4. Klien memverifikasi, lalu menjawab.** Klien memeriksa rantai
sertifikat terhadap penyimpanan kepercayaannya, nama, dan tanggal,
dan memverifikasi tanda tangan CertificateVerify serta nilai
Finished. Jika ada yang gagal, koneksi mati di sini, sebelum satu
byte pun permintaan sungguhan dikirim. Jika semua lulus, klien
mengirim **Finished** miliknya, dan kedua pihak menurunkan *kunci
lalu lintas aplikasi* dari rahasia bersama dan transkrip penuh.

**5. Data aplikasi.** Dari sini seterusnya pernikahan simetris yang
bekerja: permintaan dan respons HTTP, terenkripsi dan terlindungi
keutuhannya dengan kunci segar, pada kecepatan penuh prosesor.

> [!NOTE]
> Dua rincian 1.3 yang dibutuhkan gambaran jujur. **Kelanjutan
> (resumption):** klien yang kembali dapat diberi tiket yang
> melanjutkannya lebih cepat, memakai kunci pra-bersama dari koneksi
> pertama — dalam mode yang sehat, dicampur pertukaran (EC)DHE segar
> sehingga kerahasiaan maju tetap hidup. **0-RTT:** koneksi yang
> dilanjutkan boleh mengirim data awal sebelum jabat tangan selesai,
> yang tidak dapat dilindungi protokol terhadap *pemutaran ulang*
> (replay) — jadi aplikasi hanya boleh menaruh operasi yang dapat
> diulang dan tidak berbahaya di sana. Skill menguji keduanya: server
> yang menerima 0-RTT untuk permintaan yang mengubah keadaan adalah
> temuan terlepas dari sebaik apa pun pustakanya.

## Apa yang dijanjikan gembok — dan apa yang tidak

> **Ide besar:** Gembok menjamin jalur dan nama — tidak pernah
> niat siapa pun yang berada di ujung lain.

Segala sesuatu di atas bertemu pada satu ikon kecil yang banyak
disalahpahami — jadi mari tepat tentang kontraknya.

Gembok **memang** menjanjikan:

- **Privasi di jalur.** Apa yang Anda kirim dan terima terenkripsi;
  kabel orang asing mengangkut teks terenkripsi, bukan kata sandi Anda.
- **Keutuhan di jalur.** Apa yang tiba adalah apa yang dikirim;
  lompatan yang mengubah byte dalam perjalanan terdeteksi dan koneksi gagal.
- **Anda berbicara dengan server yang disebutkan namanya.** Rantai
  terverifikasi, nama cocok, dan tanda tangan CertificateVerify
  membuktikan ujung lain memegang kunci privat untuk nama itu: jika
  Anda mengetik `example.com`, pihak yang menjawab *mengendalikan*
  `example.com` — sejauh yang diperiksa CA, saat penerbitan.

Gembok **tidak** menjanjikan:

- **Bahwa situs itu jujur.** Situs phishing dapat memegang
  sertifikat yang sangat sah — untuk nama *miliknya sendiri*,
  diperoleh secara sah, karena pemeriksaan kendali domain
  membuktikan kendali, bukan kebajikan. Gembok di samping domain
  tiruan penjahat adalah gembok asli pada pintu penjahat.
- **Bahwa nama itu adalah yang Anda maksud.** Nama tiruan yang dieja
  dengan satu karakter diganti adalah nama berbeda, dan masing-masing
  dapat memegang sertifikat sah; rantai menjamin ejaan, bukan niat.
- **Bahwa server itu dikelola dengan baik.** Sertifikat tidak
  berkata apa-apa tentang bagaimana server menyimpan data Anda,
  apakah konfigurasi lainnya sehat, atau apakah halamannya sengaja
  menyajikan isi berbahaya.
- **Bahwa Anda anonim.** Jalur tidak dapat membaca isinya, tetapi ia
  dapat melihat *bahwa* Anda berbicara, ke server mana (nama terlihat
  dalam SNI yang dikirim klien), seberapa banyak, dan kapan.

> [!CAUTION]
> **Kesalahpahaman itu, dinyatakan dengan polos:** gembok berarti
> "koneksi ini privat dan namanya cocok" — ia tidak pernah berarti
> "situs ini dapat dipercaya." Memperlakukannya sebagai lencana
> kepercayaan adalah kesalahpahaman TLS yang paling umum, dan
> phishing dibangun di atasnya: situs bank palsu sangat mungkin juga
> menampilkan gembok, karena mendapatkannya gratis dan otomatis.

```diff
- Padlock shown — the site is trustworthy and safe to use
+ Padlock shown — the connection is private, and the named server proved its name; its honesty was never part of the check
```

Peramban telah mengajarkan ulang hal ini selama bertahun-tahun:
tampilan nama perusahaan era validasi-diperluas dipensiunkan dari
bilah alamat karena pengguna membacanya sebagai lencana kejujuran
yang tidak pernah ia janjikan.

## TLS 1.2 vs TLS 1.3

> **Ide besar:** 1.3 bukan 1.2 dengan nomor baru — ia adalah 1.2
> dengan pilihan-pilihan berbahaya dihapus dan jabat tangan dibangun
> ulang di seputar kerahasiaan maju.

TLS 1.2 (RFC 5246) melayani sejak 2008 dan masih muncul di server
nyata; TLS 1.3 (RFC 8446, 2018) adalah standar saat ini. Sikap
skill: 1.2 minimum, 1.3 diutamakan, segala yang lebih lama dihapus:

| Aspect | TLS 1.2 | TLS 1.3 |
|---|---|---|
| Specification | RFC 5246 (2008) | RFC 8446 (2018) |
| Handshake round trips | 2 before application data | 1 (2 only on a wrong key-share guess) |
| Key exchange | Menu of options: RSA transport, static DH, (EC)DHE | (EC)DHE only — forward secrecy mandatory |
| Forward secrecy | Optional — depends on the suite chosen | Guaranteed by design |
| Cipher suites | Long menu, including CBC, RC4-era and export remnants on old stacks | Five AEAD suites only (AES-GCM, ChaCha20-Poly1305) |
| Renegotiation | Supported — and a historical attack surface | Removed |
| Compression | Optional — enabled CRIME | Removed |
| Handshake encryption | Most of the handshake in cleartext | Everything after ServerHello encrypted |
| Downgrade protection | Relies on the Finished check alone | Finished check plus a downgrade signal embedded by 1.3 servers in the ServerHello random |
| Resumption | Session IDs and tickets | Tickets with pre-shared keys; optional 0-RTT with replay caveats |

> [!WARNING]
> Makna operasional kolom 1.2: server 1.2 tidak otomatis adalah
> server yang *sehat*. Menunya masih mengandung pilihan lemah —
> tanpa kerahasiaan maju, rangkaian CBC, grup lemah — dan aturan
> skill berlaku: yang penting bukanlah hasil terbaik yang kebetulan
> diperoleh peramban modern, melainkan *hasil terlemah yang dapat
> dipaksakan penyerang*. Server yang menawarkan 1.3 ke peramban Anda
> dan 1.0 dengan 3DES kepada siapa pun yang meminta memiliki temuan
> penurunan, bukan kisah sukses.

## Di mana TLS gagal di dunia nyata

> **Ide besar:** TLS jarang jatuh karena matematika yang patah —
> ia jatuh karena kesalahan penerbitan, konfigurasi basi, versi lama
> yang dibiarkan menyala, dan bug dalam kode yang
> mengimplementasikannya.

Matematika protokol ini bertahan dengan sangat baik; catatan
kegagalan nyata adalah katalog segala sesuatu *di sekelilingnya*,
dan ia sepakat — nama demi nama, tanggal demi tanggal — dengan
referensi historis skill.

**Sertifikat salah terbit.** Rantai kepercayaan hanya sekuat CA
terlemah dalam penyimpanan kepercayaan: CA tepercaya mana pun dapat
menerbitkan untuk nama apa pun, jadi CA yang ditipu, dikompromikan,
atau ceroboh dapat mencetak sertifikat sah untuk situs orang lain.
Kompromi CA DigiNotar tahun 2011 — yang sertifikat curangannya
dipakai melawan pengguna nyata — berakhir dengan perusahaan itu
dihapus dari setiap penyimpanan kepercayaan dan gulung tikar.
Transparansi Sertifikat ada agar kesalahan penerbitan setidaknya
*terlihat*: sertifikat itu duduk di log publik, tempat pemilik nama
sebenarnya dapat menemukannya.

**Sertifikat kedaluwarsa.** Kegagalan paling sederhana dan paling
umum: jendela keberlakuan tertutup, perpanjangan bersifat manual,
dan situs itu rusak bagi setiap pengunjung atau — lebih buruk —
pengunjung dilatih situs-situs lebih rendah untuk mengeklik lewat
peringatan tanggal, kebiasaan yang kemudian melayani penyerang
sungguhan. Pertahanannya membosankan dan total: otomatiskan
penerbitan dan perpanjangan, dan pantau sisa hari dari luar.

**Sejarah penurunan.** Selama bertahun-tahun, klien yang menemui
jabat tangan yang gagal mencobanya lagi pada versi lebih rendah —
dan penyerang yang bisa mematahkan jabat tangan dengan demikian
dapat *memilih* versinya, menuntun kedua pihak turun ke protokol
terlemah yang mereka bagi bersama:

| Attack | Year | What it was, in one line |
|---|---|---|
| BEAST | 2011 | Predictable IVs in TLS 1.0's CBC mode let a network attacker who could place chosen text beside a secret recover that secret byte by byte — the attack that began TLS 1.0's retirement. |
| CRIME | 2012 | TLS-level compression leaked secrets through ciphertext lengths; closed by disabling TLS compression everywhere. |
| POODLE | 2014 | Forcing a connection down to SSLv3 turned its CBC padding into a decryption oracle that recovered cookies a byte at a time; closed by disabling SSLv3 entirely and by TLS_FALLBACK_SCSV, which lets peers refuse attacker-induced fallback. |
| Heartbleed | 2014 | Not a protocol attack at all — see below. |

**Heartbleed (CVE-2014-0160) — pelajaran implementasi.** Ekstensi
*heartbeat* TLS membiarkan satu pihak mengirim muatan dan panjang
yang dinyatakan, dan menerima muatan itu kembali. Implementasi
OpenSSL menyalin panjang yang *dinyatakan* keluar dari ingatannya
sendiri tanpa memeriksanya terhadap muatan yang benar-benar diterima
— sehingga permintaan yang dirancang mengembalikan hingga 64 KiB
ingatan proses server per panggilan, berulang kali, tanpa catatan:
kunci sesi, kredensial, dan dalam sebagian kasus kunci privat server
itu sendiri. Tidak ada apa pun dalam protokol TLS yang patah; satu
pemeriksaan panjang yang hilang dalam satu pustaka. Itulah sebabnya
responsnya bukan sekadar menambal melainkan *mengganti kunci dan
menerbitkan ulang sertifikat*.

```diff
- Heartbleed broke the TLS protocol
+ Heartbleed was one missing length check in one library's code — the protocol was sound, the implementation was not
```

> [!IMPORTANT]
> Generalisasikan Heartbleed dan Anda memiliki daun kedua cabang
> ini dalam satu kalimat: kriptografi yang diterapkan gagal pada
> implementasi jauh lebih sering daripada pada matematika —
> pemeriksaan tanda tangan yang dilewati, nonce yang dipakai ulang,
> kolom panjang yang dipercaya. Itulah juga sebabnya skill melarang
> mengklaim cacat historis dari panji versi semata: tambalan yang
> diporting-balik membuat panji berbohong ke dua arah, dan hanya
> pengujian tingkat protokol yang menetapkan vonisnya.

**Kegagalan yang lebih senyap.** Katalog skill menambahkan yang
tidak pernah mendapat nama: rangkaian kuat di tepi sementara asal
di balik penyeimbang beban menerima koneksi langsung yang lemah;
kunci tiket sesi yang tidak pernah dirotasi, sehingga satu
pencurian membuka setiap sesi terekam yang mereka lindungi;
sertifikat yang dibagi lintas lingkungan, sehingga kebersihan
sistem uji menjaga produksi; dan klien — aplikasi seluler di atas
segalanya — yang menerima sertifikat *apa pun*, membuang seluruh
rantai kepercayaan di sisi klien. Server sempurna tidak dapat
menyelamatkan klien yang menerima apa pun, dan klien ketat tidak
dapat memperbaiki server yang hanya menawarkan rangkaian lemah;
kedua sisi adalah subjek uji terpisah, selalu.

## Memeriksa koneksi nyata dengan openssl

> **Ide besar:** Satu perintah hanya-baca menunjukkan versi yang
> dinegosiasikan, cipher, dan rantai sertifikat penuh yang disajikan
> server — bukti yang sama yang menjadi tumpuan setiap klaim bab ini.

Cukup teori — lihatlah jabat tangan nyata. Alat pemeriksaan standar
adalah `openssl s_client`, bagian dari perangkat OpenSSL pada
hampir setiap sistem yang akan disentuh operator. Ia membuat koneksi
TLS biasa ke server publik, persis seperti peramban, dan mencetak
apa yang dinegosiasikan dan disajikan. Bendera `-servername`
menetapkan SNI — nama yang diminta klien — yang menentukan sertifikat
*mana* yang disajikan server multi-situs; menghilangkannya berarti
memeriksa inang virtual bawaan, cara klasik menguji hal yang salah.

```bash
openssl s_client -connect example.com:443 -servername example.com
```

Yang kembali itu panjang; kutipan di bawah dipangkas ke baris-baris
yang telah diajarkan bab ini untuk Anda baca.

```text
CONNECTED(00000003)
depth=2 C = US, O = Internet Security Research Group, CN = ISRG Root X1
verify return:1
depth=1 C = US, O = Let's Encrypt, CN = R13
verify return:1
depth=0 CN = example.com
verify return:1
---
Certificate chain
 0 s:CN = example.com
   i:C = US, O = Let's Encrypt, CN = R13
   a:PKEY: EC, (prime256v1); sigalg: ecdsa-with-SHA384
   v:NotBefore: Nov 14 03:16:40 2026 GMT; NotAfter: Feb 12 03:16:39 2027 GMT
 1 s:C = US, O = Let's Encrypt, CN = R13
   i:C = US, O = Internet Security Research Group, CN = ISRG Root X1
   a:PKEY: EC, (secp384r1); sigalg: ecdsa-with-SHA384
   v:NotBefore: Mar 13 00:00:00 2026 GMT; NotAfter: Mar 12 23:59:59 2029 GMT
---
Server certificate
subject=CN = example.com
issuer=C = US, O = Let's Encrypt, CN = R13
---
Server Temp Key: X25519, 253 bits
---
SSL handshake has read 4117 bytes and written 403 bytes
Verification: OK
---
New, TLSv1.3, Cipher is TLS_AES_256_GCM_SHA384
Server public key is 256 bit
Secure Renegotiation IS NOT supported
Compression: NONE
No ALPN negotiated
Verify return code: 0 (ok)
---
```

Bacalah dengan mata bab ini. **Baris `depth` adalah rantai yang
sedang dibangun:** kedalaman 0 adalah daun untuk `example.com`,
kedalaman 1 perantara yang menerbitkannya, kedalaman 2 akarnya —
dan `verify return:1` pada setiap kedalaman, berakhir pada
`Verification: OK`, berarti setiap tanda tangan lolos hingga ke
akar tepercaya. **Blok rantai memberikan fakta daun:** penerbit,
jenis kunci, dan jendela keberlakuan. **`Server Temp Key: X25519`
adalah kerahasiaan maju, terlihat:** kunci *sementara* itu adalah
bagian (EC)DHE efemeral server, dan kunci sesi diturunkan darinya
dan kembaran kliennya, bukan dari kunci jangka panjang sertifikat.
**Ringkasannya menyebutkan hasilnya:** `TLSv1.3` dengan
`TLS_AES_256_GCM_SHA384` — satu dari lima rangkaian AEAD — dan
`Compression: NONE`, karena 1.3 menghapus kompresi dan renegosiasi.

> [!TIP]
> Alat yang sama menggerakkan varian terkendali yang dibangun skill:
> paksa satu versi protokol, tawarkan daftar cipher pilihan, atau
> sajikan `-servername` berbeda terhadap alamat yang sama, dan
> bandingkan hasil negosiasinya. Setiap varian adalah satu hal yang
> diubah, dan baris transkrip adalah buktinya — warna pemindai adalah
> triase, tetapi transkrip jabat tangan adalah bukti.

> [!NOTE]
> Perhatikan apa yang *tidak* dibutuhkan pemeriksaan ini: tanpa
> akun, tanpa kredensial, tanpa posisi jaringan khusus, dan tanpa
> izin siapa pun — menyambung ke server publik dan membaca apa yang
> disajikannya kepada setiap pengunjung adalah memang untuk apa
> server itu ada. Gerbang dilintasi hanya ketika sasaran menjadi
> lalu lintas orang lain.

## Sisi pembela: menjaga janji

> **Ide besar:** TLS yang sehat adalah daftar pendek pengaturan
> konkret, yang dipantau — bukan harapan yang ditaruh pada protokol.

Catatan pertahanan skill, sebagai kebiasaan:

- **Tetapkan lantainya, dan hapus — jangan sekadar tidak
  diutamakan.** TLS 1.2 minimum, 1.3 diutamakan; SSLv3, TLS 1.0, dan
  TLS 1.1 *dihapus*, karena pilihan yang ada dapat dinegosiasikan
  turun ke sana. Hanya rangkaian AEAD dengan kerahasiaan maju; tanpa
  NULL, ekspor, anonim, RC4, DES, atau 3DES; tanpa transport kunci
  RSA statis di tempat klien mengizinkan.
- **Otomatiskan sertifikat.** Penerbitan dan perpanjangan oleh mesin
  (ACME, dalam kebanyakan kasus publik), sisa hari dipantau dari
  luar, rantai penuh disajikan, setiap hostname publik tercakup SAN,
  kunci unik per lingkungan — tanpa wildcard luas.
- **Perhatikan pengaturan senyap.** Kompresi TLS mati; renegosiasi
  yang dimulai klien mati; kunci tiket sesi dirotasi pada jadwal
  pendek dan lintas penghidupan-ulang; 0-RTT dinonaktifkan untuk
  operasi yang mengubah keadaan, atau dijaga di tingkat aplikasi.
- **Validasi di klien seolah itu penting — ia adalah separuh
  protokol.** Rantai, kedaluwarsa, dan hostname diperiksa dengan
  verifikator platform, gagal-tertutup dengan kesalahan jelas; tanpa
  panggilan balik "terima semua sertifikat" di mana pun, termasuk
  pembantu debug yang dapat bocor ke produksi; pemakuan (pinning),
  di tempat dipakai, dikirim dengan rencana rotasi dan cadangan.
- **Selesaikan lapisan web.** HSTS dengan max-age panjang dan
  `includeSubDomains` begitu setiap subdomain siap-HTTPS; HTTP
  dialihkan ke HTTPS sebelum isi atau kredensial ditangani; tanpa
  isi aktif campuran; `Secure` pada cookie sesi; TLS diperluas ke
  lompatan backend, tidak diakhiri di penyeimbang.
- **Awasi catatan.** Log CT dipantau untuk nama Anda sendiri;
  kegagalan jabat tangan dan upaya penurunan diperlakukan sebagai
  sinyal, bukan derau. Perbaikan selesai hanya ketika kasus paksa
  yang semula berhasil diuji ulang dan kini gagal.

## Kisah ini, diceritakan ulang dalam satu napas

> **Ide besar:** Bernegosiasi secara terbuka, sepakati kunci yang
> tidak dapat diturunkan pendengar, buktikan nama dengan tanda
> tangan, lalu bicara dengan cepat dan privat — dan jangan pernah
> membaca lebih dari itu ke dalam gembok.

> Dua orang asing menyepakati rahasia sementara dunia mendengarkan,
> dengan mencampurkan kunci efemeral yang tidak dapat dipisahkan
> kembali oleh rekaman mana pun; server membuktikan namanya dengan
> sertifikat yang dirantai ke akar yang sudah dipercaya klien dan
> tanda tangan yang hanya bisa dibuat kunci privatnya; lalu kunci
> simetris cepat yang mereka turunkan mengangkut percakapan yang
> tidak dapat dibaca jalur maupun diubah diam-diam olehnya.

Setiap kegagalan dalam bab ini adalah tempat satu klausa kalimat
itu diam-diam dibuang: enkripsi tanpa bukti nama, rantai yang
diperiksa dengan ceroboh oleh klien, versi lama yang dibiarkan dapat
dinegosiasikan, sertifikat yang diterbitkan ke pihak yang salah atau
dibiarkan kedaluwarsa, pustaka yang membocorkan ingatannya sendiri.
Pertahanannya adalah kalimat itu, ditegakkan: hanya versi modern,
kerahasiaan maju selalu, sertifikat terotomatisasi dan terpantau,
klien yang gagal-tertutup. Belajarlah membaca jabat tangan
sebagaimana Anda membaca kutipan di atas — versi, cipher, rantai,
kunci sementara — dan gembok menjadi ringkasan yang dapat diperiksa.
## Sumber & referensi

- RFC 8446 — Protokol TLS Versi 1.3: jabat tangan yang diuraikan
  bab ini, dan penghapusan pertukaran kunci warisan, renegosiasi,
  dan kompresi. https://www.rfc-editor.org/rfc/rfc8446
- RFC 5246 — TLS Versi 1.2, pendahulu di balik tabel perbandingan. https://www.rfc-editor.org/rfc/rfc5246
- CA/Browser Forum — Baseline Requirements for the Issuance and
  Management of Publicly-Trusted TLS Server Certificates. Buku
  aturan bersama untuk pemeriksaan kendali domain dan praktik
  penerbitan yang dijelaskan bagian sertifikat.
  https://cabforum.org/working-groups/server/baseline-requirements/
- RFC 6962 — Transparansi Sertifikat, sistem pencatatan publik di
  balik bagian kepercayaan. https://www.rfc-editor.org/rfc/rfc6962
- RFC 7507 — TLS Fallback Signaling Cipher Suite Value (SCSV),
  mekanisme anti-jatuh-balik yang disebutkan dalam kisah POODLE.
  https://www.rfc-editor.org/rfc/rfc7507
- CVE-2014-0160 — Heartbleed: pembacaan-berlebih heartbeat OpenSSL
  di balik bagian dunia nyata. https://nvd.nist.gov/vuln/detail/CVE-2014-0160
- CVE-2011-3389 — BEAST, kelemahan CBC TLS 1.0 di balik tabel
  penurunan. https://nvd.nist.gov/vuln/detail/CVE-2011-3389
- CVE-2014-3566 — POODLE, orakel padding CBC SSLv3.
  https://nvd.nist.gov/vuln/detail/CVE-2014-3566

Referensi lengkap untuk segala sesuatu dalam bab ini — tabel teknik
penurunan, katalog cacat sertifikat dan validasi klien, dan setiap
serangan bernama beserta prasyaratnya — adalah berkas skill yang
ditautkan di bagian atas: [Arsenal/cryptography/tls-ssl-attacks/SKILL.md](../../../Arsenal/cryptography/tls-ssl-attacks/SKILL.md).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
