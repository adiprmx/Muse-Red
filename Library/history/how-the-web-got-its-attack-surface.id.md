# Bagaimana Web Memperoleh Permukaan Serangannya: Setiap Kemudahan Menambah Sebuah Pintu

*Anda di sini: Library ▸ Sejarah — kembali ke [indeks sayap Sejarah](README.id.md) · [pintu depan Library](../README.id.md)*
**Tingkat:** <kbd>Mendalami</kbd> — bab ini mengasumsikan bab pembuka batang dan menceritakan kisah di balik cabang web.

```mermaid
flowchart LR
    A["Library"]
    B["History"]
    C["How the Web Got Its Attack Surface"]
    A --> B
    B --> C
```

Bab 01, [Cara Kerja Web](../01-foundations-how-the-web-works.id.md),
memperlihatkan web modern kepadamu sebagai sebuah mesin jadi: DNS,
koneksi, HTTP, cookie, basis data, cache, armada server. Bab itu
ditutup dengan versi singkat sejarahnya — dokumen, lalu aplikasi,
lalu skala — dan bab inilah sejarah itu diceritakan sebagaimana
mestinya, dengan langkah perlahan, lengkap dengan tanggal-tanggalnya.

Kisah ini punya sebuah bentuk, dan bentuk itulah pelajarannya. Web
tidak bermula berbahaya lalu menjadi aman, dan ia tidak bermula
aman lalu dirusak. Ia bermula *kecil*: sebuah cara bagi para
fisikawan untuk berbagi dokumen. Lalu, satu era demi satu era, ia
memperoleh sebuah kemampuan yang sungguh diinginkan orang —
formulir, ingatan, program di dalam halaman, toko, pembaruan
langsung, data mesin-ke-mesin, aplikasi yang terasa seperti
perangkat lunak desktop. Setiap kemampuan adalah sebuah pintu yang
dibuat pada dinding yang sebelumnya utuh. Dan setiap pintu, cepat
atau lambat, dimasuki oleh seseorang yang bukan untuknya pintu itu
dibangun.

Kumpulan pintu yang terus bertambah itu punya nama yang sudah kamu
miliki dari batang: <mark>permukaan serangan</mark> — segala hal
tentang sebuah sistem yang bisa dijangkau, diutak-atik, atau diberi
masukan oleh seorang penyerang. Bab ini adalah kisah tentang
bagaimana permukaan serangan web bertumbuh, pintu demi pintu, dan
tentang keluarga-keluarga serangan yang lahir setiap kali sebuah
pintu terbuka. Setelah selesai, cabang web dari Library ini akan
berhenti terlihat seperti daftar trik yang tidak saling berhubungan.
Ia adalah sebuah pohon keluarga, dan ini adalah sejarah keluarganya.

**Sebelum mulai:** Baca dulu bab batang 01,
[Cara Kerja Web](../01-foundations-how-the-web-works.id.md). Bab ini
mengasumsikan seluruh perjalanannya — permintaan, respons, cookie,
basis data di balik halaman — dan mengajukan pertanyaan yang berbeda
kepada mesin yang sama: *kapan setiap bagian tiba, dan apa yang
dimungkinkan oleh kedatangannya bagi seorang penyerang?* Tidak ada
alat yang dibutuhkan; ini adalah bab bacaan.

**Ke mana arah bab ini:** Langsung ke [cabang web](../web/README.id.md).
Setiap era di bawah ini ditutup dengan menyebut ranting cabang itu
yang mengajarkan serangan-serangannya secara utuh — injeksi, sisi
browser, sisi server, dan logika aplikasi — sehingga kamu bisa
memanjat dari kisah menuju substansi kapan pun kamu siap.

> [!NOTE]
> **Sekilas:** Web bertumbuh dalam era-era, dan setiap era menambahkan tepat satu jenis kekuatan.
> Halaman statis hanya bisa dibaca; formulir membuat server *menjalankan* masukan; cookie memberi web ingatan; JavaScript menaruh kode di browser; basis data menaruh permata mahkota di balik halaman; AJAX memindahkan logika ke klien; API mengeluarkan manusia dari percakapan; dan ekosistem modern menyebarkan kepercayaan ke banyak pihak ketiga.
> Setiap keluarga serangan di cabang web lahir di salah satu era ini — dan tidak satu pun yang pernah benar-benar mati.

> [!NOTE]
> **Catatan tentang klaim "pertama":** Bab-bab sejarah penuh dengan klaim seperti "injeksi SQL pertama" atau "peretas pertama", dan kebanyakan lebih lunak daripada kedengarannya.
> Catatan dari web masa awal tidak lengkap, istilahnya diciptakan belakangan, dan beberapa orang sering menemukan hal yang sama secara terpisah.
> Ketika bab ini menyebut sebuah yang pertama, yang disebut adalah catatan publik yang *umumnya dikutip* — tulisan atau peringatan resmi yang ditunjuk oleh bidang ini sendiri — dan bab ini mengatakannya terus terang.
> Perlakukan setiap "pertama" di sini sebagai "pertama dalam tulisan publik yang bertahan", bukan sebagai vonis pengadilan.

## Peta dalam satu tabel

> **Ide besar:** Delapan era, delapan kekuatan baru, delapan keluarga masalah — dan tabel di bawah ini adalah seluruh bab dalam bentuk mini.

Sebelum tur berjalannya, inilah seluruh argumennya dalam satu layar.
Baca kolom tengah sebagai daftar hadiah dan kolom kanan sebagai
harga dari setiap hadiah. Tidak satu pun kolom adalah kebetulan;
harganya bukanlah cacat pada hadiahnya melainkan konsekuensi darinya,
yang biasanya terlihat jelas dalam jarak pandang beberapa tahun
setelah hadiah itu tiba.

| Era | Yang tiba | Yang dibukanya |
|---|---|---|
| 1991–93 | Halaman statis: dokumen diambil dan ditampilkan | Defacement — mengubah apa yang dikatakan sebuah halaman |
| 1993–95 | CGI dan formulir: server menjalankan masukan | Masalah-masalah pertama berbentuk injeksi |
| 1994 | Cookie dan sesi: web memperoleh ingatan | Pencurian sesi dan fiksasi sesi |
| 1995 | JavaScript dan halaman dinamis | Cross-site scripting (XSS) dan serangan sisi browser |
| Akhir 1990-an | Aplikasi berbasis basis data | Injeksi SQL dan pencurian data massal |
| 2000-an | E-commerce, Web 2.0, AJAX | Cacat kontrol akses dan logika bisnis |
| 2010-an | API dan JSON | Keluarga serangan API: otorisasi rusak pada kecepatan mesin |
| 2010-an–sekarang | SPA, backend seluler, cloud | Token tercuri, skrip pihak ketiga, kompromi rantai pasok |

Dan inilah pertumbuhan yang sama digambar sebagai sebuah aliran —
setiap era berdiri di atas bahu era sebelumnya, setiap era membawa
semua yang dibangun era-era sebelumnya, pintu-pintunya termasuk:

```mermaid
flowchart LR
    A["1991: static pages"]
    B["1993: CGI and forms"]
    C["1994: cookies"]
    D["1995: JavaScript"]
    E["Late 1990s: databases"]
    F["2005: AJAX and Web 2.0"]
    G["2010s: APIs and JSON"]
    H["Now: SPAs and cloud"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

> [!TIP]
> Pegang satu kebiasaan selama membaca: untuk setiap era, tanyakan *"apa yang sekarang bisa disebabkan oleh orang asing kepada sistem ini, yang sebelumnya tidak bisa mereka sebabkan?"*
> Satu pertanyaan itu, diajukan era demi era, menghasilkan hampir seluruh cabang web dengan sendirinya.

## Era 1 — Halaman statis (1991–93): dokumen, dan hampir tanpa permukaan

> **Ide besar:** Web yang hanya menyajikan dokumen jadi hampir tidak memberi penyerang apa pun untuk didorong — kecuali dokumen itu sendiri.

Web lahir di CERN, laboratorium fisika Eropa, tempat Tim
Berners-Lee mengusulkannya pada 1989 dan membangun versi pertamanya
pada 1990–91: situs web pertama, browser pertama, dan perangkat
lunak server pertama, semuanya berjalan di stasiun kerjanya sendiri.
Pada Agustus 1991 ia mengumumkan proyek itu ke publik, dan pada
April 1993 CERN menempatkan teknologi web ke domain publik, bebas
dipakai siapa pun — keputusan yang membuatnya menyebar ke mana-mana.
Halaman sejarah milik World Wide Web Consortium sendiri mencatat
urutan ini, dan inilah jangkar tempat setiap tanggal berikutnya di
bab ini bergantung.

Untuk apa web pertama ini *ada*? Dokumen. Sebuah halaman adalah
sebuah berkas, ditulis dengan tangan, duduk di sebuah server.
Browsermu memintanya; server mengirim berkasnya; browsermu
menampilkannya. Tidak ada tempat untuk masuk, tidak ada yang bisa
dibeli, tidak ada yang bisa dikirim. Halaman itu tidak tahu siapa
kamu dan tidak peduli. Bab 01 menyebut ini era dokumen, dan
mesinnya — alamat, HTTP, browser — dirancang, dalam kata-kata bab
itu, untuk dokumen publik di kalangan akademisi yang saling
memercayai.

Sekarang ajukan pertanyaan era itu: apa yang bisa *dilakukan*
seorang penyerang kepada sistem seperti itu? Jawaban jujurnya:
sangat sedikit, dan merasakan betapa sedikitnya itu penting. Tidak
ada masukan yang berarti, jadi tidak ada yang bisa diinjeksikan.
Tidak ada akun, jadi tidak ada yang bisa dicuri. Tidak ada ingatan,
jadi tidak ada sesi yang bisa dibajak. Seluruh pekerjaan server
adalah membagikan salinan berkas yang memang boleh dibaca siapa pun.

Kejahatan khas era itu mengikuti langsung dari bentuk tersebut:
<mark>defacement</mark> — membobol server itu sendiri, lewat suatu
cacat pada mesin atau perangkat lunak lainnya, dan *mengubah
berkasnya*, sehingga setiap pengunjung melihat pesan penyerang
alih-alih pesan pemiliknya. Defacement adalah vandalisme, bukan
perampokan: tidak ada yang diambil, tetapi dinding itu sekarang
mengatakan apa yang ditulis sang vandal. Ia tetap menjadi bentuk
serangan situs web yang paling terlihat selama bertahun-tahun
sesudahnya, tepat karena dalam waktu yang lama ia nyaris satu-satunya
bentuk yang ada.

> [!IMPORTANT]
> Jangan keliru menganggap permukaan yang kecil sebagai rancangan yang baik. Web masa awal tidak aman karena pembangunnya bijak soal keamanan; ia sulit diserang karena ia nyaris tidak bisa *melakukan* apa pun.
> Pelajaran yang berulang di seluruh bab ini adalah kebalikan dari pelajaran yang biasa: permukaan serangan tidak ditambahkan oleh kecerobohan. Ia ditambahkan oleh *kemampuan* — dan kemampuanlah yang diminta semua orang, pembangun maupun pengguna.

**Di mana era ini tinggal di cabang web:** kebanyakan sebagai garis
dasar. Setiap ranting [cabang web](../web/README.id.md) menggambarkan
sesuatu yang tidak dimiliki era ini. Ketika sebuah bab modern
mengatakan "server memercayai masukan", bayangkan server era ini,
yang tidak pernah menerima masukan sama sekali, dan kamu akan
merasakan sejauh apa tanahnya telah bergeser.

## Era 2 — CGI dan formulir (1993–95): server mulai menjalankan masukan

> **Ide besar:** Begitu sebuah server berhenti sekadar membagikan berkas dan mulai *bertindak atas* apa yang dikirim pengunjung, masukan menjadi instruksi — dan bentuk injeksi pun lahir.

Web yang hanya bisa dibaca bisa memperlihatkan katalog kepadamu
tetapi tidak bisa menerima pesananmu. Perbaikannya tiba pada 1993
dengan mekanisme program sisi server pertama yang dipakai luas:
<mark>Common Gateway Interface</mark>, yang disingkat semua orang
menjadi <mark>CGI</mark>. CGI adalah sebuah kesepakatan sederhana.
Server menerima sebuah permintaan; alih-alih mengambil berkas, ia
*menjalankan sebuah program* — ditulis oleh pemilik situs, dalam
bahasa apa pun yang mereka sukai — menyerahkan masukan pengunjung
kepada program itu, dan mengirim kembali apa pun yang dicetak
program itu. Buku tamu, kotak pencarian, penghitung, dan formulir
pemesanan pertama semuanya berjalan dengan cara ini.

Pada saat yang hampir bersamaan, HTML memperoleh formulir: kolom
yang bisa diketik pengunjung, dan sebuah tombol yang mengirim
ketikan itu ke server. Bab 01 menuntunmu melewati sebuah pengiriman
formulir dengan langkah perlahan — permintaan POST, badan yang
terenkode, server yang bertindak atasnya. CGI-lah yang menunggu di
ujung lain permintaan itu pada 1995.

Rasakan tanahnya bergeser. Di era 1, semua yang dikirim server
ditulis oleh pemilik server. Di era 2, sebagian dari apa yang
*dilakukan* server ditentukan oleh teks yang diketik orang asing.
Program itu mengambil teks tersebut dan melakukan hal-hal dengannya:
mencetaknya, menyimpannya, mencari dengannya — dan, yang menentukan
nasib, kadang membangun *perintah* darinya. Program-program CGI awal
secara rutin merekatkan masukan pengunjung ke dalam perintah untuk
shell mesin itu sendiri atau ke dalam kueri dan jalur berkas, dengan
asumsi bahwa masukan akan berupa hal yang diminta formulir itu:
sebuah nama, sebuah tanggal, sebuah kata pencarian.

Tetapi masukan hanyalah teks, dan teks bisa berisi apa saja —
termasuk tanda baca dan kata kunci dari bahasa perintah di sisi
lainnya. Seorang pengunjung yang mengetik, ke dalam kotak pencarian
yang polos, karakter-karakter yang diperlakukan program penerima
sebagai *awal dari sebuah perintah baru* telah menemukan bentuk
yang mendominasi keamanan web sampai hari ini: data yang melintasi
sebuah batas dan ditaati sebagai instruksi.

```diff
- A form field contains the kind of data the form asks for
+ A form field contains whatever the sender chose to type — and the receiving program cannot tell data from instructions unless it was built to
```

> [!WARNING]
> Program-program era itu tidak bodoh; mereka *pertama*. Belum ada yang membangun kategori mental "masukan bermusuhan" untuk sebuah formulir web, karena populasi web masih kecil dan kebanyakan kolegial.
> Kategori itu harus ditemukan, dengan menyakitkan, insiden demi insiden — dan penemuan itulah sebagian besar dari apa yang diajarkan Library ini.

**Di mana era ini tinggal di cabang web:**
[ranting injeksi](../web/injection/sql-injection-walkthrough.id.md)
adalah keturunan langsung era ini. Injeksi SQL, yang ditemui dengan
semestinya di era 5 di bawah, adalah kesalahan CGI yang memakai
pakaian basis data: masukan yang direkatkan ke dalam bahasa perintah
dan ditaati. Setiap bab injeksi di cabang itu adalah variasi dari
kalimat yang diajarkan era ini kepada bidang ini: *jangan pernah
membiarkan data menjadi instruksi secara tidak sengaja.*

## Era 3 — Cookie (1994): web memperoleh ingatan, dan ingatan bisa dicuri

> **Ide besar:** HTTP melupakan segalanya, jadi web menemukan sebuah tiket yang diserahkan browser secara otomatis — dan sejak saat itu, menyerahkan tiket milik orang lain menjadi cara untuk *menjadi* mereka.

Bab 01 menjelaskan masalahnya dalam bentuk modern: HTTP tidak
berkeadaan (stateless), setiap permintaan ditangani seolah kedua
mesin belum pernah bertemu, namun toko perlu tahu bahwa orang yang
membayar adalah orang yang mengisi keranjang. Solusinya tiba pada
1994, ketika Lou Montulli, seorang insinyur di Netscape — perusahaan
yang saat itu membangun browser dominan web — menemukan
<mark>cookie</mark>: catatan kecil nama-dan-nilai yang diminta server
untuk disimpan browser dan diserahkan pada setiap kunjungan
berikutnya. Penuturan Montulli sendiri tentang penemuan itu, dan
spesifikasi Netscape pada masanya, adalah sumber primer untuk
tanggal ini, dan mekanisme yang mereka gambarkan dapat dikenali
sebagai mekanisme di bab 01, lengkap dengan tiket penitipan mantelnya.

Cookie memungkinkan web modern. Di punggungnya berjalanlah
<mark>sesi</mark>: entri buku besar milik server — siapa kamu, apa
isi keranjangmu, apa yang boleh kamu lakukan — yang diajukan di
bawah nilai acak pada tiketmu. Login, keranjang, preferensi, "tetap
masuk": semuanya adalah satu mekanisme 1994 ini, yang masih berjalan.

Tetapi baca lagi daftar konsekuensi bab 01 dengan mata historis.
*Siapa pun yang menyerahkan tiket diperlakukan sebagai pemiliknya.*
Server tidak bisa melihat wajahmu; ia melihat tiketnya. Jadi pada
hari sesi lahir, dua gagasan serangan lahir bersamanya, sebagai
kembar:

- **Pencurian sesi.** Jika nilai tiket bisa disalin — diendus dari
  koneksi yang tidak terenkripsi, diangkat oleh sebuah skrip, dibaca
  dari mesin bersama — salinan itu bekerja persis seperti aslinya.
  Penyerang tidak membutuhkan kata sandimu. Mereka membutuhkan
  tiketmu, yang diserahkan browsermu secara otomatis dan yang, di
  web masa awal, berjalan sebagai teks biasa di atas kartu pos.
- **Fiksasi sesi.** Trik cerminnya: alih-alih mencuri tiket,
  penyerang *menerbitkannya* — menanam nilai sesi yang diketahui ke
  browser korban sebelum login, lalu cukup menunggu korban masuk dan
  memberi tiket yang diketahui itu sebuah identitas asli, dan
  menyerahkan nilai yang sama dari mesin mereka sendiri.

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as Server
    B->>S: "Log in: my name and password"
    S-->>B: "Set-Cookie: session = a long random value"
    B->>S: "Cookie: session = that value, with every request"
    S-->>B: "The page, as you, still logged in"
```

> [!NOTE]
> Perhatikan jenis cacat apa ini. Tidak ada yang rusak; tidak ada kode yang ditipu untuk berperilaku buruk.
> Sistemnya bekerja persis seperti yang dirancang — dan rancangannya mengatakan sebuah instrumen pembawa *adalah* sebuah identitas. Pertahanan yang tumbuh di sekitar sesi (cetakan kecil `HttpOnly`, `Secure`, dan `SameSite` dari bab 01, rotasi tiket saat login, masa hidup yang pendek) semuanya adalah tambalan pada satu kalimat rancangan itu.

**Di mana era ini tinggal di cabang web:** ranting sisi browser dari
[cabang web](../web/README.id.md) memikul keluarga modern sesi —
serangan yang menunggangi penyerahan tiket otomatis oleh browser,
dan pertahanan cookie yang menjawabnya. Kapan pun sebuah bab di sana
berbicara tentang apa yang dilampirkan browser tanpa diminta, ia
sedang berbicara tentang 1994.

## Era 4 — JavaScript (1995): kode berpindah ke browser

> **Ide besar:** Sebuah halaman berhenti menjadi dokumen yang ditampilkan browser dan menjadi program yang dijalankan browser — dan program apa pun yang menangani teks orang lain bisa dibuat menjalankan teks penyerang sebagai gantinya.

Pada 1995, Netscape mengirimkan sebuah bahasa skrip untuk
browsernya — diciptakan oleh Brendan Eich dan diluncurkan dengan
nama <mark>JavaScript</mark> — yang membiarkan sebuah halaman berisi
program-program kecil yang akan dijalankan browser saat halaman
dimuat dan saat pengunjung mengklik, mengetik, dan menggulir.
Halaman berhenti menjadi tetap pada saat server mengirimnya. Ia bisa
bereaksi, memvalidasi, menata ulang dirinya sendiri, dan mengambil
materi tambahan tanpa memuat ulang.

Bab 01 menyatakan konsekuensinya dengan gamblang: browser
"menjalankan program orang lain", dan halaman yang kamu lihat sering
dibangun di dalam browsermu oleh kode situs itu. Era 4 adalah saat
kalimat itu menjadi benar, dan ia mengubah mesin *milik siapa* yang
bisa diserang. Era 2 dan 3 menyerang server, atau tiketnya. Serangan
era 4 terjadi di browser *milikmu*, memakai login *milikmu*, di bawah
otoritas situs yang *kamu* percayai.

Anggota pendiri keluarga ini bekerja seperti ini. Situs-situs mulai
membiarkan pengunjung menyumbangkan teks yang akan dilihat pengunjung
lain: komentar, entri buku tamu, nama profil, ulasan, kiriman forum.
Teks itu adalah data — sampai sebuah halaman *membangun dirinya*
darinya. Jika situs mengambil kata-kata seorang pengunjung dan
menyisipkannya ke halaman seolah kata-kata itu adalah bagian dari
kode halaman itu sendiri, maka sebuah sumbangan yang kebetulan
*adalah* kode — sebuah skrip kecil yang memakai pakaian komentar —
akan dijalankan oleh browser setiap pengunjung berikutnya, atas nama
situs itu, dengan tiket pengunjung itu terlampir pada semua yang
dilakukannya.

Serangan itu adalah <mark>cross-site scripting</mark>, yang disingkat
semua orang menjadi <mark>XSS</mark>. Istilahnya sendiri diciptakan
sekitar 1999, ketika tekniknya menyebar; momen ketika ia menjadi
berita utama yang harus dijawab seluruh industri adalah Februari
2000, ketika CERT Coordination Center menerbitkan peringatan resmi
CA-2000-02, *Malicious HTML Tags Embedded in Client Web Requests* —
dokumen yang memberi tahu setiap pembangun situs, dalam bahasa resmi,
bahwa masukan pengunjung yang tidak diperiksa di dalam sebuah halaman
adalah senjata yang diarahkan ke pengunjung mereka sendiri. Kedua
fakta itu layak disimpan dalam bentuk yang diberikan di sini:
*praktiknya* mendahului *namanya*, yang persis merupakan alasan
catatan tentang klaim "pertama" di bagian atas bab ini ada.

```diff
- Text a visitor contributes is content, and content is inert
+ Text a visitor contributes is inert only if the page keeps it as text — build the page out of it carelessly, and it runs as code in other visitors' browsers
```

> [!IMPORTANT]
> XSS juga menutup sebuah lingkaran dengan era 3. Tiket sesi dari 1994 berjalan otomatis bersama permintaan dari browsermu — dan cookie masa awal bisa *dibaca* oleh skrip yang berjalan di halaman.
> Jadi penemuan satu era (kode di dalam halaman) menjadi alat untuk mencuri penemuan era sebelumnya (tiket itu). Keluarga-keluarga serangan di bidang ini tidak saling menggantikan; mereka *saling menyusun*. Bendera cookie `HttpOnly` ada tepat untuk memutus susunan yang satu ini.

**Di mana era ini tinggal di cabang web:** ranting sisi browser dari
[cabang web](../web/README.id.md), di samping sepupu-sepupunya —
serangan yang menyalahgunakan kepercayaan browser kepada sebuah situs
dan kepercayaan situs kepada browser. Kebijakan asal-sama
(same-origin policy), hukum inti browser dari bab 01, adalah dinding
yang dihabiskan seluruh keluarga ini untuk dipanjat, digali dari
bawah, atau diberi kuncinya.

## Era 5 — Aplikasi berbasis basis data (akhir 1990-an): permata mahkota berpindah ke balik halaman

> **Ide besar:** Begitu halaman menjadi jendela menuju sebuah basis data, sebuah cacat di halaman berhenti memakan biaya sebesar halaman — ia memakan biaya sebesar basis datanya.

Sepanjang akhir 1990-an bentuk sebuah situs web yang serius berubah
di bawah pengunjungnya. Halaman-halamannya tidak lagi ditulis dengan
tangan atau sekadar dihiasi program; ia *dihasilkan*, pada setiap
permintaan, oleh sebuah aplikasi yang meminta fakta dari sebuah basis
data: produk, harga, catatan pelanggan, pesan. Basis data menjadi
pusat nilai — era aplikasi dari bab 01 — dan halaman web menjadi
jendela publik yang tipis menuju ke dalamnya, dengan sebuah formulir
untuk mengajukan pertanyaan.

Kesalahan era 2 sedang menunggu di jendela itu. Aplikasi membangun
pertanyaan basis data mereka dengan cara program CGI membangun
perintah mereka: dengan merekatkan masukan pengunjung ke dalam sebuah
kalimat dari bahasa formal — di sini, SQL, bahasa yang dipakai untuk
bertanya kepada basis data — dan menyerahkan kalimat itu untuk
ditaati. Seorang pengunjung yang memahami perekatan itu bisa berhenti
menjawab pertanyaan dan mulai *menulis ulang* pertanyaan itu: meminta
tabel yang tidak pernah ditawarkan halaman, melewati pemeriksaan kata
sandi yang diandalkan halaman, atau membaca berkas pelanggan satu
pertanyaan hati-hati dalam satu waktu. Itulah
<mark>injeksi SQL</mark>, dan ia mengubah sebuah cacat di satu halaman
menjadi kehilangan segala yang ada di balik halaman itu.

Catatan publik yang ditunjuk bidang ini tepat: pada Desember 1998,
peneliti yang menulis dengan nama rain.forest.puppy menerbitkan
*NT Web Technology Vulnerabilities* di Phrack 54, yang menggambarkan —
di antara temuan-temuan lain — bagaimana masukan kepada sebuah
aplikasi web bisa diubah menjadi kendali atas kueri basis datanya. Ia
umumnya dikutip sebagai tulisan publik pertama tentang injeksi SQL,
dan bab ini sengaja mempertahankan rumusan itu: para praktisi pasti
sudah tersandung bentuknya sebelumnya, tetapi Phrack 54 adalah tempat
tulisan publik yang bertahan dimulai, dan keberadaan artikel itu di
arsip bertanggal yang bisa diperiksa adalah yang membuat klaimnya
jujur.

> [!WARNING]
> Injeksi SQL adalah bukti paling jelas di bab ini bahwa pintu lama tidak menutup ketika pintu baru terbuka.
> Ia telah digambarkan secara publik pada 1998, ia telah memiliki pertahanan yang lengkap dan dipahami dengan baik selama itu pula — pisahkan data dan struktur kueri, teknik yang kini disebut kueri berparameter — dan ia *masih* muncul dalam laporan pelanggaran setiap tahun, karena di suatu tempat sebuah aplikasi baru merekatkan sebuah kalimat dengan cara 1998.
> Masalah bidang ini jarang berupa tidak tahu. Ia adalah ekor panjang dari semua yang pernah dibangun.

**Di mana era ini tinggal di cabang web:**
[ranting injeksi](../web/injection/sql-injection-walkthrough.id.md)
dibuka dengan persis serangan ini, diajarkan dari ujung ke ujung, dan
bab-bab lain ranting itu menggeneralisasi bentuknya — setiap tempat
sebuah aplikasi merekatkan masukan ke dalam bahasa yang ditaati orang
lain. Jika kamu membaca satu ranting sesudah bab ini, bacalah yang itu;
ia adalah batang dari pohon serangan yang digambarkan sejarah ini.

## Era 6 — E-commerce dan Web 2.0 / AJAX (2000-an): logika berpindah ke klien

> **Ide besar:** Ketika halaman mulai berperilaku seperti aplikasi — dan uang mulai bergerak melaluinya — cacat yang menarik berpindah dari *bagaimana kode ditulis* menjadi *apa yang dipercayai aplikasi*.

Dua perubahan tiba bersamaan pada 2000-an. Pertama, web menjadi
komersial dengan sungguh-sungguh: toko, bank, lelang, dan alur
pembayaran berpindah daring, yang berarti aplikasi web kini memegang
uang dan catatan yang mengendalikan uang. Kedua, halamannya sendiri
tumbuh dewasa. Pada 2005 istilah <mark>AJAX</mark> dipopulerkan —
dalam sebuah esai oleh Jesse James Garrett dari Adaptive Path —
untuk sebuah teknik, yang sudah dipakai, yang membiarkan sebuah
halaman mengambil data segar di latar belakang dan memperbarui
dirinya tanpa memuat ulang. "Web 2.0" adalah nama era itu untuk
seluruh pergeserannya: web sebagai platform aplikasi yang hidup dan
partisipatif alih-alih perpustakaan dokumen.

Jantung teknis AJAX penting bagi keamanan: logika berpindah.
Pekerjaan yang dulu dilakukan server — memutuskan apa yang
ditampilkan, dalam urutan apa, dengan pemeriksaan apa — semakin
banyak terjadi di JavaScript di browser pengunjung, dengan server
yang direduksi menjadi penjawab permintaan data. Dan sebuah aturan
dari bab 01 mengatur semua yang berpindah: *browser adalah milik
pengunjung.* Kode yang berjalan di sana bisa dibaca, dijeda, dan
ditulis ulang oleh siapa pun yang memiliki mesinnya — termasuk
pengunjung berniat jahat. Sebuah pemeriksaan yang dilakukan hanya di
halaman ("tombol ini disembunyikan, jadi tindakan ini tidak tersedia";
"harga dihitung di sini, lalu dikirim") bukanlah sebuah pemeriksaan.
Ia adalah saran, yang dikirim ke mesin yang tidak dikendalikan oleh
pemberi saran.

Jadi cacat khas era ini bukan tentang tanda baca yang menyeberang
menjadi kode. Ia tentang *kepercayaan*:

- **Cacat kontrol akses.** Aplikasi memperlihatkan kepada setiap
  pengguna hanya catatan mereka sendiri — di antarmukanya. Tetapi
  permintaan di bawahnya menyebut catatan itu secara langsung ("tunjukkan
  faktur 1042 kepadaku"), dan jika server menjawab siapa pun yang
  bertanya, mengganti angkanya adalah seluruh serangannya. Antarmuka
  menegakkan aturannya; server hanya memercayai bahwa antarmuka sudah
  melakukannya.
- **Cacat logika bisnis.** Aplikasi menegakkan dengan benar setiap
  aturan yang *ditulisnya* — dan penyerang mengambil untung dari aturan
  yang tidak ditulis siapa pun: menerapkan diskon dua kali, membayar
  dalam mata uang yang tidak pernah menjadi dasar kutipan harga,
  membalap dua penarikan melawan satu saldo. Tidak ada kode yang rusak.
  *Makna* aplikasilah yang menyerah.

> [!TIP]
> Inilah era itu dalam satu kalimat untuk dibawa ke cabang: **klien bukanlah wakil yang tepercaya.**
> Setiap keputusan yang penting harus dibuat lagi, di server, oleh kode yang tidak dipegang penyerang — tidak peduli seteliti apa halaman tampak sudah membuatnya.

**Di mana era ini tinggal di cabang web:** ranting logika aplikasi dari
[cabang web](../web/README.id.md) — bab-bab tentang rujukan objek
langsung yang tidak aman dan kontrol akses, dan tentang logika bisnis
itu sendiri. Mereka adalah bab-bab cabang yang paling sulit
diotomatisasi dan paling dekat dengan bagaimana insiden nyata yang
mahal terbaca, karena cacatnya hidup di dalam apa yang *dimaksudkan*
para pembangun, dan makna persis adalah hal yang tidak bisa dilihat
pemindai.

## Era 7 — API dan JSON (2010-an): web menjadi mesin-ke-mesin

> **Ide besar:** Ketika "pengunjung" adalah program lain, setiap cacat dari era-era sebelumnya kembali — pada kecepatan mesin, tanpa pernah ada alis manusia yang terangkat.

Pergeseran berikutnya mengeluarkan orang dari percakapan. Aplikasi
seluler, dan kemudian segala hal lain, berhenti meminta *halaman*
kepada server dan mulai meminta *data*: jawaban terstruktur yang kecil,
biasanya dalam <mark>JSON</mark> — format teks untuk data terstruktur
yang disepakati dunia bab 01 — yang dikirim oleh sebuah
<mark>API</mark>, seperangkat pintu yang diterbitkan dan dimaksudkan
untuk program alih-alih browser. Server tidak lagi peduli seperti apa
jawaban itu terlihat; perenderan adalah masalah klien. Satu backend
sekarang bisa melayani sebuah situs web, sebuah aplikasi telepon,
sebuah jam tangan, dan perangkat lunak perusahaan mitra, semuanya
melalui pintu yang sama.

Ini adalah perbaikan arsitektur yang sungguh-sungguh, dan ia membuka
kembali buku sejarah pada setiap halamannya:

- API tidak bisa melihat antarmuka penggunanya, jadi ia tidak bisa
  *mengandalkannya*. Setiap pelajaran era 6 — klien bukanlah wakil yang
  tepercaya — berlaku dengan volume dinaikkan, karena sekarang tidak
  ada antarmuka sama sekali antara sebuah program yang penasaran dan
  pintunya; yang ada hanyalah pintu itu, dan pemeriksaan apa pun yang
  berdiri di belakangnya.
- Kesalahan otorisasi menjadi industrial. Sebuah API yang memeriksa
  "apakah ini pengguna yang sah?" tetapi tidak "bolehkah pengguna *ini*
  melihat catatan *ini*?" akan menjawab sebuah skrip yang meminta
  catatan satu demi satu, ribuan dalam sekali jalan, pada kecepatan
  mesin. Angka yang diganti di bilah alamat pada era 6 menjadi perulangan
  (loop) pada era 7.
- Tiketnya berubah bentuk. Alih-alih cookie otomatis milik browser,
  program menyerahkan <mark>token</mark> — string pembawa, yang
  diserahkan secara eksplisit bersama setiap permintaan. Siapa pun yang
  menyerahkan satu akan dipercaya, persis seperti pada 1994 — hanya saja
  sekarang tiket-tiket itu hidup di penyimpanan telepon, di kode aplikasi,
  di log, dan di selusin tempat lain yang tidak pernah diatur oleh aturan
  cookie browser yang hati-hati.

```diff
- An API is just the website without the pictures, so it inherits the website's safety
+ An API is the website with the interface removed — every check the interface quietly performed must now be rebuilt, explicitly, behind the door
```

> [!NOTE]
> Era API juga mengubah siapa yang menemukan cacat. Manusia yang mengutak-atik halaman web menyadari ketika sesuatu tampak salah; sebuah skrip yang menghitung API tidak menyadari apa pun dan tidak melewatkan apa pun.
> Pengujian berubah mengikuti: bab-bab API di Library ini mengasumsikan enumerasi dan otomatisasi sejak halaman pertama, karena perkakas para penyerang membuat asumsi itu bertahun-tahun lalu.

**Di mana era ini tinggal di cabang web:** ke depan, menuju materi API
di [cabang web](../web/README.id.md) — bab-bab ranting logika aplikasi
tentang API dan tentang kanal waktu-nyata yang tumbuh di sampingnya,
yang didukung oleh skill-skill cabang itu. Baca era 6 dulu jika argumen
otorisasinya belum menjadi kebiasaan kedua; keluarga API adalah argumen
itu, yang diotomatisasi.

## Era 8 — SPA, backend seluler, dan cloud (2010-an–sekarang): permukaan menjadi ekosistem

> **Ide besar:** Halaman modern dirakit dari kode orang lain, berjalan di komputer orang lain, memegang tiket ke layanan orang lain — jadi satuan serangannya bukan lagi situsnya, melainkan jaringan kepercayaan di sekitarnya.

Era saat ini menyelesaikan setiap tren yang dimulai era-era
sebelumnya. Halaman menjadi <mark>aplikasi halaman tunggal</mark>
(SPA): satu dokumen kecil yang tiba lebih dulu, lalu sebuah program
JavaScript besar yang membangun seluruh pengalaman di browser,
berbicara dengan API untuk segala hal. Backendnya larut menjadi
layanan cloud — mesin sewaan, basis data terkelola, fungsi yang hanya
ada selagi berjalan. Dan program di browser itu tidak lagi ditulis
oleh satu tim: sebuah aplikasi yang khas dirakit dari ratusan paket
pihak ketiga dan memuat skrip dari penyedia analitik, iklan, obrolan,
dan pembayaran, yang masing-masing berjalan dengan otoritas penuh
halaman itu.

Bab 01 melihat ini datang dari sisi pembaca: "sebuah halaman adalah
kerumunan, bukan dokumen," dan "apakah aku memercayai halaman ini?"
sebagian adalah "apakah aku memercayai setiap skrip yang dipilih
halaman ini untuk dimasukkan?" Era 8 adalah kerumunan itu menjadi
keadaan normal seluruh web. Serangan khasnya membidik kerumunan itu
sendiri:

- **Penyebaran token.** Sesi menjadi token, token berlipat ganda —
  satu untuk API, satu untuk penyegaran, satu untuk setiap layanan
  pihak ketiga — dan masing-masing adalah instrumen pembawa dari 1994,
  yang hidup di penyimpanan browser, penyimpanan telepon, dan sistem
  build. Mencuri salah satu di antaranya adalah sebuah kunci yang
  bekerja.
- **Kompromi skrip pihak ketiga.** Sebuah situs yang memuat skrip dari
  penyedia telah menyerahkan browser para pengunjungnya kepada penyedia
  itu. Jika penyedia dibobol — atau dijual, atau sekadar mengubah
  skripnya — setiap situs yang memuatnya menyajikan kode baru itu kepada
  setiap pengunjung, dan tidak satu baris pun dari kode *situs itu
  sendiri* pernah disentuh.
- **Kompromi rantai pasok.** Paket-paket tempat sebuah aplikasi dibangun
  ditulis oleh orang asing dan diperbarui terus-menerus. Sebuah
  pembaruan beracun mengalir menuruni lereng melalui setiap aplikasi
  yang memercayai paket itu, yang artinya: melalui ekosistem, pada
  kecepatan pemeliharaan rutin.

```mermaid
flowchart TD
    A["The page in your browser"]
    B["First-party code: the site's own program"]
    C["Third-party scripts: analytics, ads, chat, payments"]
    D["Packages: hundreds of strangers' libraries"]
    E["APIs and cloud services behind them all"]
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
```

> [!WARNING]
> Ringkasan era 8 yang tidak nyaman: sebuah tim bisa menulis setiap baris kode *miliknya sendiri* dengan benar dan tetap menyajikan sebuah serangan, karena serangan itu tiba di dalam komponen yang memang sudah sepatutnya — menurut setiap standar rekayasa normal — dipercaya tim itu.
> Pertahanan di era ini karenanya sebagian adalah disiplin inventaris: mengetahui apa yang kamu muat, dari siapa, dengan otoritas apa, dan mampu mempertanggungjawabkan kerumunannya, bukan hanya baris-baris milikmu sendiri.

**Di mana era ini tinggal di cabang web:** di mana-mana sekaligus —
dan itulah intinya. Ranting sisi browser memiliki masalah skrip pihak
ketiga, ranting sisi server memiliki mesin cloud di balik halaman, dan
ranting logika aplikasi memiliki token serta kepercayaan antar layanan,
semuanya dipetakan di [cabang web](../web/README.id.md). Bab-bab
belakangan cabang itu mengasumsikan ekosistem ini sebagai gambaran
awalnya, sebagaimana era-era belakangan bab ini mengasumsikan era-era
sebelumnya.

## Polanya: kunci, bukan nostalgia

> **Ide besar:** Setiap pintu dalam sejarah ini dibangun untuk alasan yang baik, oleh orang-orang yang memecahkan masalah nyata — pekerjaan bidang ini adalah membangun kunci yang layak untuk pintu-pintu itu, bukan mengharapkan pintu-pintu itu hilang.

Mundur selangkah dari delapan era dan polanya cukup gamblang untuk
dinyatakan dalam satu napas. Permukaan serangan web tidak pernah
*ditambahkan* oleh penjahat atau oleh orang bodoh. Ia terakumulasi,
satu kemampuan yang diinginkan dalam satu waktu, sebagai harga dari
segala hal yang sekarang menjadi tujuan web: perdagangan, percakapan,
ingatan, aplikasi, koneksi. Defacement hanya membutuhkan sebuah
dokumen. Injeksi membutuhkan server yang mendengarkan. Pencurian sesi
membutuhkan ingatan. XSS membutuhkan kode di halaman. Pencurian basis
data membutuhkan basis data. Cacat logika membutuhkan uang dan makna.
Penyalahgunaan API membutuhkan mesin yang berbicara dengan mesin.
Serangan ekosistem membutuhkan sebuah ekosistem. Singkirkan kemampuan
apa pun dan keluarganya mati bersamanya — dan tidak ada seorang pun,
yang ditawari pertukaran itu dengan jujur, mengembalikan kemampuannya.

Itulah mengapa bab ini bukan sebuah ratapan. Respons yang benar
terhadap sejarah adalah respons yang sungguh dihasilkan bidang ini,
era demi era: bukan pintu yang lebih sedikit, melainkan kunci —
kueri berparameter untuk pintu injeksi, bendera cookie dan rotasi
untuk pintu sesi, enkode keluaran dan kebijakan asal-sama untuk pintu
browser, otorisasi sisi server untuk pintu logika dan API, pemeriksaan
inventaris dan integritas untuk pintu ekosistem. Setiap bab pertahanan
di Library ini adalah sebuah kunci yang dibangun untuk sebuah pintu
tertentu di bab ini, dan kamu sekarang bisa memberi tanggal pada setiap
kunci menurut pintu yang dijawabnya.

| Pintu era itu | Kunci yang dibangun bidang ini untuknya | Diajarkan di cabang web sebagai |
|---|---|---|
| Formulir dan CGI | Perlakukan semua masukan sebagai bermusuhan; pisahkan data dari perintah | Injeksi |
| Cookie dan sesi | Bendera cookie, rotasi, masa hidup pendek | Sisi browser |
| JavaScript di halaman | Enkode keluaran; kebijakan asal-sama | Sisi browser |
| Jendela basis data | Kueri berparameter | Injeksi |
| Logika sisi klien | Putuskan lagi di server | Logika aplikasi |
| API | Otorisasi pada setiap objek, setiap permintaan | Logika aplikasi |
| Ekosistem | Inventaris, integritas, otoritas terkecil | Sisi server dan sisi browser |

> [!IMPORTANT]
> Kebiasaan yang ada untuk ditanamkan bab ini: ketika kamu menemui teknologi web baru — dan kamu akan menemuinya, setiap tahun — jangan bertanya dulu "apakah ini aman?"
> Ajukan pertanyaan era: **"apa yang sekarang bisa disebabkan oleh orang asing kepada sistem ini, yang sebelumnya tidak bisa mereka sebabkan?"** Lalu pergilah mencari kuncinya, dan periksa apakah ia sungguh sudah dipasang.
> Pertanyaan itu, diajukan pada 1993, 1999, atau tahun depan, adalah sebagian besar keamanan web dalam satu kalimat.

**Ke mana memanjat berikutnya:** [cabang web](../web/README.id.md) itu
sendiri, dalam urutannya sendiri —
[ranting injeksi](../web/injection/sql-injection-walkthrough.id.md)
terlebih dahulu, karena era 2 dan 5 adalah pintu tertua yang masih
dipakai setiap hari, lalu sisi browser, sisi server, dan logika
aplikasi sebagaimana indeks cabang itu menyusunnya. Kamu sekarang
memegang peta yang membuat cabang itu terbaca sebagai satu kisah,
bukan empat daftar.

## Sumber & referensi

> **Ide besar:** Setiap tanggal di bab ini bisa diperiksa terhadap sebuah catatan publik — yang di bawah ini adalah catatan-catatan tempat bab ini sungguh berdiri.

- CERT Coordination Center, *Advisory CA-2000-02: Malicious HTML
  Tags Embedded in Client Web Requests*, Februari 2000 — peringatan
  resmi yang membuat cross-site scripting menjadi berita utama:
  https://www.kb.cert.org/vuls/id/252680 (catatan kanonis peringatan
  itu di CERT/CC).
- rain.forest.puppy, *NT Web Technology Vulnerabilities*, Phrack
  54, Desember 1998 — umumnya dikutip sebagai tulisan publik pertama
  tentang injeksi SQL: http://phrack.org/issues/54/8.html
- World Wide Web Consortium, *A Little History of the World Wide
  Web* — catatan bertanggal milik konsorsium itu sendiri tentang
  tahun-tahun pertama web, termasuk pengumuman 1991 dan pelepasan
  teknologi itu oleh CERN pada 1993: https://www.w3.org/History.html
- Lou Montulli, *The reasoning behind, and history of, the cookie*
  — penuturan sang penemu sendiri tentang penciptaan cookie di
  Netscape pada 1994: https://www.montulli-blog.com/ (lihat juga
  spesifikasi sezamannya dari Netscape, *Persistent Client State
  HTTP Cookies*, yang dilestarikan di arsip web).
- Jesse James Garrett, *Ajax: A New Approach to Web Applications*,
  Adaptive Path, Februari 2005 — esai yang memopulerkan istilah
  AJAX: https://www.adaptivepath.com/ideas/ajax-new-approach-web-applications/
- MDN Web Docs, *Evolution of HTTP* dan halaman sejarah serta
  referensi MDN untuk cookie, JavaScript, dan JSON — referensi
  publik terpelihara yang menjadi tempat batas-batas era bab ini
  diperiksa: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Evolution_of_HTTP
- Berners-Lee, T., *Information Management: A Proposal*, CERN,
  1989 — usulan asli yang dicatat sejarah W3C di atas.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
