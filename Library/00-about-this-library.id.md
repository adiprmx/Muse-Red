# Tentang Library Ini
*Anda di sini: Library (batang) — kembali ke [pintu depan Library](README.id.md)*
**Tingkat:** <kbd>Mulai dari sini</kbd> — ditulis untuk pembaca tanpa latar belakang keamanan sama sekali.

```mermaid
flowchart LR
    A["Library"]
    B["Batang: bab-bab pembuka"]
    C["Bab 00: Tentang Library Ini"]
    A --> B
    B --> C
```

Bab ini adalah pintu depan di balik pintu depan. Bab ini
menjelaskan, dengan bahasa sehari-hari, apa itu Muse-Red, mengapa
ia dibangun, bagaimana kedua bagiannya saling terhubung, dan
bagaimana Anda — pembaca manusia, dengan atau tanpa latar belakang
keamanan — dapat memanfaatkannya dengan baik. Setiap kata teknis
dijelaskan saat pertama kali muncul, dan tidak ada hal penting yang
dihilangkan demi memudahkan penjelasan. Kata-kata sederhana,
gagasan yang utuh: itulah janji seluruh sisi repositori ini.

**Sebelum Anda mulai:** Tidak ada. Ini adalah bab pertama Library.
Anda tidak perlu sudah membaca apa pun, memasang apa pun, atau
pernah bekerja di bidang keamanan. Jika Anda sudah pernah, Anda
tetap akan menemukan gambaran lengkapnya di sini — hanya ada satu
kebenaran di library ini, disampaikan dengan kecepatan yang dapat
diikuti pemula, bukan versi yang lebih tipis untuk para ahli.

**Ke mana arah selanjutnya:** Langkah berikutnya yang wajar adalah
[Bagaimana Pekerjaan Keamanan Dibingkai](03-foundations-how-security-work-is-framed.id.md),
tentang aturan izin, bukti, dan kejujuran yang mengatur segala hal
lain di sini. Untuk peta lengkap koleksinya, lihat
[router utama](../SKILL.md); untuk rute belajar yang teratur, lihat
[Jalur Pembelajaran](../LEARNING-PATH.md); untuk ringkasan proyek
oleh proyek itu sendiri, lihat [README repositori](../README.md).

> [!NOTE]
> **Sekilas:** Muse-Red adalah library berisi 155 skill keamanan dalam 36 kategori, yang ditulis pertama-tama untuk agen AI.
> Bagian keduanya, Library ini, mengajarkan bidang yang sama kepada manusia dari nol, dalam bahasa Inggris dan bahasa Indonesia.
> Semuanya berdiri di dalam satu bingkai: izin sebelum tindakan, bukti selalu, dan angka yang diukur, bukan diklaim.

## Mulailah dari gambaran sehari-hari

> **Ide besar:** Pekerjaan keamanan adalah menemukan celah sebelum orang yang salah menemukannya, membuktikan celah itu nyata, menjelaskannya dengan jelas, dan membantu memperbaikinya.

Hampir semua hal dalam kehidupan modern berjalan di atas sistem
komputer: rekening bank, catatan rumah sakit, aplikasi pengiriman,
komputer di dalam mobil. Sistem, dalam buku ini, berarti setiap
perangkat lunak atau perangkat keras yang terhubung dan menyimpan
informasi atau melakukan pekerjaan bagi manusia — situs web,
aplikasi, jaringan perusahaan, telepon, pengendali pabrik.

Sistem-sistem itu dapat memiliki kelemahan: kesalahan dalam cara
sebuah sistem dibangun atau diatur yang memungkinkan seseorang
melakukan sesuatu yang seharusnya tidak pernah bisa mereka lakukan
— membaca pesan orang lain, mengubah harga, membuka pintu yang
terkunci. Kata formal untuk kelemahan semacam itu adalah
<mark>kerentanan</mark> (vulnerability), dan artinya selalu tepat seperti
itu: celah yang dapat digunakan oleh orang yang salah, dengan cara
yang salah.

> Pekerjaan keamanan adalah pekerjaan menemukan celah-celah itu
> sebelum orang yang salah menemukannya, membuktikan bahwa celah itu
> nyata, menjelaskannya dengan jelas, dan membantu memperbaikinya.
> Itulah keseluruhan subjek library ini; segala hal lainnya adalah
> detail di bawah satu kalimat tersebut.

Dua fakta membuat pekerjaan ini tidak biasa, dan keduanya membentuk
segala hal yang dilakukan Muse-Red:

1. **Tekniknya bermata dua.** Metode yang digunakan penguji jujur
   untuk memeriksa apakah sebuah pintu dapat dibobol adalah metode
   yang sama yang akan digunakan penjahat untuk membobolnya.
   Pengetahuan itu sendiri tidak menyatakan di tangan siapa ia
   berada. Izin yang menyatakannya. Bab 03 dikhususkan untuk
   perbedaan itu, karena ia adalah fondasi bidang ini.
2. **Pekerjaan hanya berarti jika ditulis dengan baik.** Celah yang
   ditemukan tetapi dijelaskan dengan buruk tidak akan diperbaiki.
   Celah yang dijelaskan dengan jelas, disertai bukti, akan
   mendapatkan anggaran, seorang insinyur, dan perbaikan. Di bidang
   ini laporan bukanlah urusan administrasi setelah pekerjaan —
   laporan adalah pekerjaannya, dalam bentuk yang dapat ditindak
   oleh orang lain.

> [!TIP]
> Pegang kedua fakta itu dan Anda sudah memahami bentuk Muse-Red:
> teknik yang nyata, diajarkan secara utuh, di dalam bingkai izin dan
> pelaporan jujur yang tidak pernah opsional.

## Apa itu Muse-Red, di satu tempat

> **Ide besar:** Muse-Red adalah library pengetahuan keamanan: detail kerja lengkap tentang bagaimana pekerjaan itu dilakukan, dituliskan — bukan slogan.

Muse-Red adalah sebuah library pengetahuan keamanan — koleksi besar
dan teratur berisi <mark>metodologi</mark> tertulis. Metodologi berarti
pengetahuan kerja tentang bagaimana sebuah pekerjaan benar-benar
dilakukan: apa yang harus diperiksa, dalam urutan apa, dengan alat
apa, apa arti hasilnya, dan bagaimana menuliskannya. Bukan slogan,
melainkan detail kerja yang lengkap, dituliskan.

Library ini tinggal di sebuah <mark>repositori</mark>: folder rumah proyek,
yang disimpan di bawah <mark>kendali versi</mark> — sistem yang mencatat setiap
perubahan pada setiap file, sehingga riwayat pekerjaan dapat
diperiksa. Repositori kanonis, yang asli dan menjadi asal semua
salinan, adalah github.com/adiprmx/Muse-Red. Ia dibuat oleh adip
(nama GitHub: adiprmx) pada 2026-12-08, dan dirilis ke publik pada
hari yang sama sebagai versi 1.0.0. Kepengarangan dan prioritas
dicatat dalam NOTICE.md.

Pada saat penulisan, ukuran terukur dari koleksi skill — dan di
proyek ini, ukuran adalah hasil pengukuran, bukan klaim — adalah:

- **155 skill.** Sebuah <mark>skill</mark> adalah satu file tertulis yang mandiri
  dan mengajarkan satu topik secara utuh, dari pemeriksaan izin
  hingga peninjauan mandiri (self-review).
- **36 kategori**, dari aplikasi web dan jaringan nirkabel hingga
  bidang spesialis seperti keamanan kendaraan, sistem pabrik, dan
  keamanan kecerdasan buatan itu sendiri.
- **197,091 baris metodologi** di seluruh koleksi skill.
- **Versi 1.0.8** adalah rilis yang digambarkan oleh angka-angka
  tersebut. Gelombang yang menambahkan Library untuk manusia ini
  adalah versi 1.0.9.

Dua pengukuran lain menjelaskan watak library ini. Skill median —
yang berada di tengah, jika seluruh 155 skill diurutkan berdasarkan
panjangnya — mencapai 900 baris, dan tidak satu file pun berada di
bawah lantai kedalaman 350 baris yang substantif. Angka-angka itu
ada karena sebuah aturan yang ditetapkan sejak awal dan tidak
pernah dilonggarkan: tidak ada skill yang terbit tipis, tidak ada
topik yang terbit hilang, dan tidak ada angka yang diterbitkan
kecuali sudah benar-benar diukur. Panjang mengikuti subjeknya, dan
penggelembungan (padding) diperlakukan sebagai cacat.

```diff
- Ukuran di proyek ini adalah klaim yang harus dipercaya
+ Ukuran adalah hasil pengukuran, bukan klaim — setiap angka benar-benar diukur
```

## Mengapa library ini ada

> **Ide besar:** Beri agen materi yang dangkal dan ia akan bekerja sedangkanya; library ini dibangun pada kedalaman catatan kerja seorang ahli manusia.

**Masalah pertama: sebagian besar pengetahuan keamanan tertulis
untuk asisten AI dangkal.** Agen AI, dalam buku ini, berarti asisten
perangkat lunak — seperti Muse, agen AI personal dari Meta, yang
menjadi tujuan utama penulisan library ini — yang dapat membaca
instruksi dan melaksanakan pekerjaan dengan alat. Beri agen semacam
itu daftar periksa lima baris tentang topik yang dalam dan ia akan
berperilaku persis sedalam daftar periksa tersebut: menjalankan
pemeriksaan yang jelas, melewatkan varian yang benar-benar
digunakan penyerang nyata, dan melapor dengan keyakinan yang tidak
pernah diperoleh dari materinya. Muse-Red dibangun dengan doktrin
sebaliknya: tulis setiap skill pada kedalaman catatan kerja seorang
ahli manusia, sehingga agen yang menggunakannya bekerja seperti
seseorang yang pernah melakukan pekerjaan itu — karena, di atas
kertas, kini ia memang sudah.

**Masalah kedua: cakupan memiliki lubang tepat di tempat bahaya
nyata berada.** Koleksi yang ada cenderung mencakup topik-topik
terkenal — situs web, kata sandi, jaringan perusahaan — lalu
berhenti. Sistem nyata tidak berhenti di sana: mobil berbicara
dengan server, mesin pabrik menjalankan jaringannya sendiri, dan
jam tangan, kunci pintu, serta permainan semuanya menjalankan
perangkat lunak yang dapat memiliki kerentanan. Ke-36 kategori
Muse-Red ada agar petanya terus berlanjut di tempat peta yang lebih
sempit berakhir: jika manusia bergantung pada suatu jenis sistem,
library ini bertujuan mencakup bagaimana sistem itu diuji dan
dipertahankan.

**Masalah ketiga: manusia terkunci di luar materinya.** File skill
yang ditulis untuk agen AI adalah dokumen meja kerja yang luar
biasa dan buku teks yang menakutkan: ia mengasumsikan pembacanya
sudah mengetahui kosakata, alat, dan alasannya. Manusia yang
penasaran — pelajar, pengembang, manajer yang menandatangani
anggaran keamanan — membukanya dan menabrak dinding istilah yang
tidak dijelaskan dalam satu halaman. Penguncian itulah yang hendak
dihilangkan oleh Library yang sedang Anda baca ini. Pengetahuannya
sudah ada di sini. Ia membutuhkan seorang guru yang berdiri di
sampingnya — dan itulah alasan bab ini, dan seluruh pohon bab ini,
ada.

## Dua bagian dari satu library

> **Ide besar:** Skill adalah meja kerjanya dan Library adalah gurunya — tidak satu pun dari kedua bagian itu merupakan ringkasan dari yang lain.

Repositori ini memiliki dua bagian, dibangun untuk dua pembaca yang
berbeda, dan keduanya hanya masuk akal bersama-sama. Tidak satu pun
merupakan ringkasan dari yang lain.

**Bagian pertama adalah `Arsenal/` — meja kerja.** Inilah library
asalinya: 155 file skill, masing-masing satu referensi operator
yang lengkap untuk satu topik, disimpan di `Arsenal/` di bawah
kategorinya. File skill bernama `SKILL.md` — <mark>Markdown</mark>, sistem
pemformatan teks biasa yang digunakan untuk menulis seluruh
repositori ini. Setiap skill mengikuti bangunan ketat yang sama:

1. **<mark>Gerbang otorisasi</mark> terlebih dahulu.** Sebelum langkah aktif apa
   pun, file mewajibkan operator mencatat target (sistem persis yang
   akan diuji), <mark>ruang lingkup</mark> (apa yang termasuk dan tidak
   termasuk), dan otorisasi (izin siapa, diberikan bagaimana).
   Tanpa izin yang tercatat, tidak ada tindakan aktif. Gerbang ini
   bukan hiasan.
2. **Alur kerja bernomor.** Pekerjaannya, langkah demi langkah,
   dalam urutan yang benar-benar akan dilakukan operator yang
   kompeten.
3. **Tabel teknik.** Varian-varian dari setiap teknik — berbagai
   cara kelemahan yang sama muncul — dalam tabel, bukan dinding
   prosa, agar tidak ada yang terlewat.
4. **Landasan adversary (lawan).** Siapa yang menggunakan teknik ini
   di dunia nyata, dan bagaimana, diambil dari pelaporan ancaman
   publik — khususnya basis pengetahuan MITRE ATT&CK, katalog publik
   yang dikelola oleh perusahaan nirlaba MITRE, tentang bagaimana
   penyerang nyata benar-benar berperilaku dalam insiden yang
   tercatat.
5. **Panduan bukti dan pelaporan.** Bagaimana membuktikan apa yang
   ditemukan dan menuliskannya agar dapat diperbaiki dan diperiksa
   ulang.
6. **Peninjauan mandiri (self-check) penutup**, termasuk baris yang
   paling dipedulikan library ini: setiap teknik yang disebutkan di
   file ini nyata dan dapat dirujuk sumbernya, dan tidak ada yang
   dikarang demi panjang.

Skill ditulis untuk agen AI terlebih dahulu — terutama untuk Muse —
dalam format standar yang portabel: tajuk singkat, disebut
<mark>frontmatter</mark>, memberikan nama skill dan deskripsi yang tepat tentang
kapan skill itu digunakan, dan itulah cara agen memutuskan untuk
membukanya. Tidak ada bagian formatnya yang privat milik satu
perusahaan, sehingga agen lain dapat menggunakan file yang sama,
dan ahli manusia pun dapat membacanya. Tetapi "dapat membaca" tidak
sama dengan "dapat belajar dengan nyaman," dan itu membawa kita ke
bagian kedua.

**Bagian kedua adalah `Library/` — sang guru.** Pohon bab ini
menjelaskan bidang yang sama, kepada manusia, dari dasar: ia
mengajarkan kosakata sebelum menggunakannya, menjelaskan mengapa
setiap praktik ada sebelum menguraikan bagaimana praktik itu
dilakukan, dan mengasumsikan rasa ingin tahu, bukan pelatihan
sebelumnya. Di tempat file skill berkata "lakukan langkah-langkah
ini, dalam urutan ini," bab Library berkata "inilah masalahnya,
inilah mengapa orang menyelesaikannya dengan cara ini, dan inilah
bentuk penyelesaiannya saat Anda menemuinya di dunia nyata."

**Bagaimana kedua bagian saling terhubung.** Tidak satu pun
menggantikan yang lain:

- Library memberi Anda pemahaman: apa sebuah topik itu, mengapa ia
  penting, seperti apa pekerjaan yang baik, apa arti kata-kata
  spesialisnya.
- Skill memberi Anda — atau agen yang bekerja untuk Anda — detail
  operasional yang lengkap: setiap varian, setiap kasus tepi, pada
  kedalaman penuh.
- Library terus-menerus menunjuk ke bawah, ke skill: ketika sebuah
  bab telah mengajarkan sebuah konsep, ia menyebutkan file
  `SKILL.md` yang memuat referensi operator lengkapnya, sehingga
  kedalaman selalu berjarak satu langkah.
- Skill mengasumsikan bingkai yang diajarkan Library: izin terlebih
  dahulu, bukti selalu, pelaporan jujur di akhir. Nilai-nilainya
  sama, ditulis untuk pembaca yang berbeda.

> [!NOTE]
> Bayangkan sebuah rumah sakit: skill adalah manual bedahnya, ditulis
> untuk tangan terlatih; Library adalah sekolah kedokteran di
> sebelahnya. Sistem kesehatan membutuhkan kedua bangunan itu. Begitu
> pula repositori ini.

```mermaid
flowchart TD
    A["Pertanyaan seorang pembaca"]
    B["Bab Library: pemahaman terlebih dahulu"]
    C["File skill: detail operator yang lengkap"]
    D["Pekerjaan terotorisasi, di dalam gerbang"]
    E["Bukti, temuan, dan laporan"]
    A --> B
    B --> C
    C --> D
    D --> E
```

| | `Arsenal/` — meja kerja | `Library/` — sang guru |
|---|---|---|
| Ditulis untuk | Agen AI terlebih dahulu, terutama Muse | Pembaca manusia, dari nol |
| Suaranya | "Lakukan langkah-langkah ini, dalam urutan ini" | "Inilah masalahnya, dan inilah mengapa orang menyelesaikannya dengan cara ini" |
| Yang diberikannya kepadamu | Detail operasional yang lengkap: setiap varian, setiap kasus tepi | Pemahaman: apa sebuah topik itu, mengapa ia penting, seperti apa pekerjaan yang baik |

## Seorang guru untuk semua orang: desain dua khalayak

> **Ide besar:** Kata-kata yang lebih sederhana, selalu; gagasan yang lebih sederhana, tidak pernah — lapisan pengajaran ditambahkan di atas substansi yang utuh.

Library dirancang untuk dua khalayak sekaligus — dan tidak satu pun
boleh dilayani dengan mengorbankan yang lain.

**Khalayak satu: masyarakat umum, mulai dari nol.** Orang awam harus
dapat membuka bab-bab paling awal dan diajar dengan sabar, dalam
bahasa sehari-hari. Setiap istilah teknis dijelaskan dengan kata-kata
biasa saat pertama kali digunakan. Analogi dari kehidupan sehari-hari
digunakan di tempat ia benar-benar memperjelas — dokumen ruang
lingkup dibandingkan dengan batas-batas yang disepakati dalam
renovasi rumah — dan ditinggalkan di tempat ia akan menyesatkan.
Tidak ada yang diasumsikan: tidak apa itu jaringan, tidak apa fungsi
kata sandi, tidak mengapa ada orang menyerang sebuah sistem.

**Khalayak dua: mereka yang sudah berpengetahuan.** Profesional yang
bekerja dan membuka bab yang sama harus menemukan substansi yang
utuh: perbedaan yang sebenarnya, kasus tepi yang sebenarnya, dan
ketidaksepakatan yang sebenarnya di dalam bidang ini, dinyatakan
secara akurat. Melayani pemula dengan diam-diam membuang bagian yang
sulit akan mengkhianati kedua khalayak — pemula akan mempelajari
sesuatu yang fiktif, dan ahli tidak akan mempelajari apa pun.

> [!IMPORTANT]
> Penyelesaiannya adalah **<mark>ketinggian</mark> (altitude)**. Bab-bab awal —
> batang pohon, yang dijelaskan berikutnya — terbang rendah dan
> perlahan: pengajaran penuh, istilah demi istilah. Saat bab-bab naik
> ke wilayah spesialis, pengetahuan yang diasumsikan ikut naik,
> ditandai secara jujur oleh penanda tingkat di dekat bagian atas
> setiap bab, sehingga Anda tahu apa yang diharapkan sebuah bab
> sebelum Anda menginvestasikan waktu di dalamnya. Di tempat
> pengajaran yang lembut dan substansi yang utuh tidak muat dalam satu
> alur yang mulus, bab itu melapiskan dirinya: lapisan pengajaran
> terlebih dahulu, lalu bagian yang lebih dalam yang ditandai dengan
> jelas. Lapisan pengajaran selalu merupakan tambahan di atas substansi
> yang utuh — tidak pernah pertukaran melawan kedalaman, ketepatan,
> atau kelengkapan. Tidak ada yang boleh dikorbankan demi memudahkan
> pekerjaan. Kata-kata yang lebih sederhana, selalu. Gagasan yang
> lebih sederhana, tidak pernah.

**Aturan dwibahasa.** Setiap bab Library terbit sebagai pasangan:
bab berbahasa Inggris ini, dan kembarannya berbahasa Indonesia di
sampingnya — bab yang sama, diterjemahkan secara utuh ke dalam
Bahasa Indonesia, dengan struktur, kedalaman, dan kelengkapan yang
sama. Nama file kembarannya menambahkan `.id` sebelum `.md`: bab
berbahasa Inggrisnya bernama `00-about-this-library.md`, dan file
yang sedang Anda baca ini adalah kembaran Indonesianya,
`00-about-this-library.id.md`. Tidak satu bahasa pun yang "asli" dan
yang lain salinan basa-basi. Kode dan perintah, di tempat sebuah bab
memilikinya, identik di keduanya, karakter demi karakter; hanya
prosanya yang diterjemahkan. Tautan silang di dalam bab berbahasa
Indonesia menunjuk ke kembaran berbahasa Indonesianya, sehingga
pembaca dapat menelusuri seluruh pohon dalam satu bahasa.
Pengetahuan yang hanya dapat dibaca sebagian orang adalah pintu
yang terkunci; naluri proyek ini adalah membuka kunci pintu bagi
orang-orang yang berhak melewatinya.

## Pohon: bagaimana Library ini diorganisasikan

> **Ide besar:** Pohon tumbuh ke luar dari batang, secara berurutan, dan setiap bagiannya harus lengkap pada tingkatnya sendiri.

Library diorganisasikan sebagai pohon, dan metaforanya menanggung
beban — ia adalah cara pemilik mengarahkan pertumbuhan Library,
bukan hiasan.

- **<mark>Batang</mark>** adalah tempat Anda sekarang: bab-bab pembuka, yang
  memikul gagasan-gagasan tempat segala hal lain berdiri — apa
  library ini, apa pekerjaan keamanan itu, bagaimana ia dibingkai
  oleh izin dan bukti. Bab batang tidak mengasumsikan apa pun dan
  mengajar dari nol.
- **Cabang** adalah bidang-bidang subjek besar: bidang luas yang
  dapat dihabiskan pembaca seumur karier di dalamnya, seperti
  bagaimana serangan terhadap situs web bekerja, atau bagaimana
  pembela mengawasi sebuah jaringan. Bab cabang memetakan bidangnya:
  bentuknya, kosakatanya, dan mengapa ia diorganisasikan demikian.
- **Ranting** adalah topik-topik yang lebih sempit di dalam sebuah
  cabang: satu kelas kelemahan, satu keluarga teknik, satu jenis
  pertahanan, diajarkan secara utuh pada skalanya sendiri.
- **Daun** adalah tingkat yang paling halus: subjek tunggal yang
  spesifik pada kedalaman profesional penuh — padanan Library untuk
  cakupan satu skill, ditulis untuk pembaca manusia.

Tiga aturan mengatur pertumbuhan pohon ini:

1. **Aturan pertumbuhan.** Pohon tumbuh ke luar dari batang, secara
   berurutan. Fondasi ditulis sebelum spesialisasi yang berdiri di
   atasnya, sehingga pembaca yang berjalan secara berurutan tidak
   pernah diminta memahami ranting sebelum diberi cabangnya.
2. **Hukum kelengkapan.** Setiap bagian pohon harus lengkap pada
   tingkatnya sendiri: cabang tidak boleh memberi isyarat tentang
   bidangnya lalu berlalu; daun tidak boleh meringkas di tempat
   subjeknya membutuhkan detail. Inilah doktrin skill — tidak ada
   topik yang terbit tipis, tidak ada topik yang terbit hilang —
   yang diterapkan pada pengajaran.
3. **Ekspansi bebas.** Pohon bukanlah daftar isi tetap yang terisi
   lalu berhenti. Cabang, ranting, dan daun baru dapat ditambahkan
   di mana pun bidangnya sendiri bertumbuh, tanpa penomoran ulang
   atau mencabut apa yang sudah tumbuh — seperti pohon sungguhan,
   batangnya tidak bergerak ketika daun baru membuka.

> [!NOTE]
> Posisi Anda disebutkan di bagian atas setiap bab — bab ini dimulai
> dengan "Library (batang)" — sehingga Anda selalu tahu seberapa dalam
> Anda berada di dalam pohon ini.

```mermaid
flowchart LR
    A["Indeks pohon: tree.json"]
    B["Router: SKILL.md akar"]
    C["Validator: pemeriksa"]
    D["CI: pemeriksa yang bertugas"]
    E["Arsenal + Library, satu peta"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## Mesin di baliknya: indeks pohon, router, validator, CI

> **Ide besar:** Angka-angka yang diterbitkan tetap jujur karena pergeseran gagal dalam pemeriksaan mesin, bukan karena semua orang berjanji akan berhati-hati.

Library berisi 155 file hanya tetap dapat dipercaya jika mesin
memeriksa janji-janji yang membosankan secara otomatis. Empat
potong mesin melakukan hal itu di sini.

**<mark>Indeks pohon</mark> (`tree.json`) adalah daftar utamanya.** Ia adalah
satu file, ditulis dalam JSON — format teks biasa untuk daftar
terstruktur yang mudah dibaca komputer — yang mencatat kedua
sayap: setiap kategori dan skill Arsenal (nama singkatnya, disebut
<mark>slug</mark>, judulnya, fokusnya dalam satu baris, dan statusnya) dan
setiap pasangan Library (dua jalurnya, judulnya, dan tingkatnya).
Jika sebuah skill tidak ada di indeks pohon, ia bukan bagian dari
library. Indeks pohon adalah satu sumber kebenaran yang dibaca
oleh mesin lainnya.

**`SKILL.md` di akar adalah <mark>router</mark>-nya.** Ia memetakan seluruh
library dalam satu file: setiap kategori, setiap skill, deskripsi
satu baris untuk masing-masing. Routing berarti mengarahkan
pertanyaan ke spesialis yang tepat: agen — atau manusia — membaca
router, mencocokkan tugas dengan satu kategori, membuka tepat satu
skill spesialis yang dibutuhkan, dan bekerja darinya. Tidak ada yang
memuat 155 file untuk menjawab satu pertanyaan. Router juga memuat
gerbang otorisasi untuk seluruh library dan bingkai spektrum topi,
sehingga aturannya dipenuhi sebelum spesialisasi mana pun dicapai.

**<mark>Validator</mark> (`tools/validate-skills.py`) adalah pemeriksanya.** Ia
memeriksa setiap skill tertulis terhadap standar library, secara
otomatis: frontmatter ada, namanya cocok dengan foldernya; deskripsi
cukup panjang dan tepat untuk dirutekan; gerbang otorisasi ada;
bagian-bagian wajib — kapan digunakan, alur kerja, perkakas, bukti,
peninjauan mandiri — semuanya ada; lantai kedalaman 350 baris
terpenuhi; file mandiri, tanpa instruksi untuk membaca file lokal
lain terlebih dahulu; dan teksnya berbahasa Inggris, sebagaimana
disyaratkan standar. Anda dapat menjalankannya sendiri:

```bash
python3 tools/validate-skills.py
```

Ketika setiap skill lulus, ia menyatakannya; ketika ada yang gagal,
ia menyebutkan file dan alasannya.

> [!IMPORTANT]
> **<mark>CI</mark> adalah pemeriksa yang bertugas, secara permanen.** CI adalah
> singkatan dari continuous integration (integrasi berkelanjutan):
> layanan yang menjalankan ulang pemeriksaan secara otomatis setiap
> kali repositori berubah. Di sini ia tinggal di
> `.github/workflows/validate.yml` dan berjalan pada setiap push
> (setiap pengunggahan perubahan) dan setiap perubahan yang diusulkan.
> Ia menjalankan validator, ditambah satu pemeriksaan yang benar-benar
> bergigi: ia menghasilkan ulang indeks pohon (`tree.json`,
> yang disegarkan dari file di disk oleh `tools/regen-index.py`) dan gagal
> jika hasilnya berbeda dari file yang tersimpan. Dengan kata-kata
> biasa, jika seseorang menambahkan skill tetapi lupa memperbarui
> indeks, atau menyunting indeks untuk mengklaim sesuatu yang tidak
> didukung file, build akan menjadi merah hingga pergeserannya
> diperbaiki. Angka-angka yang diterbitkan tetap jujur karena
> pergeseran gagal dalam pemeriksaan mesin, bukan karena semua orang
> berjanji akan berhati-hati. TESTING.md mencatat apa yang ditemukan
> pemeriksaan — termasuk, secara terhormat, apa yang *tidak* diklaim:
> tidak ada sesi agen langsung yang direkam dan diterbitkan, dan file
> itu menyatakannya alih-alih menghias sampel sebagai bukti. Nyatakan
> apa yang diukur, nyatakan apa yang tidak: kebiasaan itu adalah gaya
> rumah di sini, dan bab-bab ini mengikutinya.

## Bagaimana manusia menggunakan repositori ini

> **Ide besar:** Baca Library untuk memahami, lalu ikuti petunjuk arah turun menuju skill yang memuat referensi operator lengkapnya.

Anda tidak memerlukan mesin apa pun di atas untuk menggunakan
Muse-Red sebagai pembaca. Pola kerjanya sengaja dibuat sederhana:

1. **Baca Library untuk memahami.** Mulailah dari batang dan ikuti
   cabang menuju apa pun yang Anda butuhkan. Baca dalam bahasa Anda:
   setiap bab ada dalam bahasa Inggris dan bahasa Indonesia, secara
   utuh.
2. **Ikuti petunjuk arah turun menuju sebuah skill.** Ketika sebuah
   bab telah mengajarkan sebuah topik dan Anda menginginkan
   referensi operator yang lengkap — setiap varian, setiap kasus
   tepi — bab itu menyebutkan file skill yang memuatnya. Buka
   `SKILL.md` tersebut dan Anda berada di meja kerja, dengan
   pengajarannya masih di kepala Anda.
3. **Gunakan router dan Jalur Pembelajaran sebagai peta.** `SKILL.md`
   di akar adalah indeks lengkap ketika Anda tahu apa yang Anda
   cari; LEARNING-PATH.md adalah rute terpandu ketika Anda tidak
   tahu, mengurutkan kategori ke dalam rute mulai-dari-sini,
   berikutnya, dan lanjutan dengan tingkat kesulitan yang jujur
   untuk setiap skill.

> [!TIP]
> Jika Anda bekerja dengan agen AI, polanya berbalik. Anda menyatakan
> target dan ruang lingkup yang terotorisasi dengan kata-kata biasa —
> "uji halaman masuk dari salinan staging toko kami sendiri, tidak ada
> apa pun di luar itu" — dan agen membaca router, membuka skill yang
> cocok, mengikuti gerbang otorisasinya sebelum menyentuh apa pun,
> mengerjakan alur kerjanya, dan melapor kembali dalam bentuk
> bukti-ke-temuan-ke-jalur yang dijelaskan Bab 03. Pekerjaan Anda
> dalam lingkaran itu adalah pekerjaan manusianya: memiliki izinnya,
> membaca laporannya, memutuskan apa yang diperbaiki.

Untuk menyimpan salinan Anda sendiri, quickstart proyek ini adalah
satu perintah:

```bash
git clone https://github.com/adiprmx/Muse-Red ~/workspace/custom-skills/muse-red
```

Segala isinya adalah teks biasa; tidak diperlukan perangkat lunak
khusus.

## Spektrum topi: permukaan hitam, tangan putih, kejujuran abu-abu

> **Ide besar:** Pengetahuan teknik itu netral; otorisasi tidak — satu baris itu tidak pernah bergerak, dalam warna apa pun.

Budaya keamanan menggolongkan orang berdasarkan warna topi —
pinjaman dari film lama, di mana penjahat memakai topi hitam dan
pahlawan memakai topi putih. Setiap warna menamai hubungan yang
berbeda antara pengetahuan dan izin.

**<mark>Topi hitam</mark>** (black hat) menamai penyerang yang bertindak tanpa
izin, demi keuntungan sendiri atau kerugian orang lain. Muse-Red
mengajarkan *permukaan teknik* topi hitam: bagaimana adversary
nyata benar-benar beroperasi, dilandaskan pada perilaku yang
tercatat — basis pengetahuan MITRE ATT&CK dan pelaporan vendor
publik tentang insiden nyata. Ia mengajarkan permukaan itu karena
satu alasan: Anda tidak dapat meniru adversary dengan setia jika
Anda tidak memahaminya, dan tidak dapat bertahan secara jujur
melawan serangan yang hanya Anda lihat dalam bentuk yang sudah
dibersihkan.

**<mark>Topi putih</mark>** (white hat) menamai orang-orang yang menggunakan
pengetahuan yang sama dengan izin, untuk bertahan: penguji yang
dipekerjakan untuk menyerang sebuah sistem agar pemiliknya dapat
memperbaikinya terlebih dahulu, pembela yang mempelajari serangan
untuk mendeteksinya, dan peneliti yang melaporkan celah agar celah
itu diperbaiki. Segala hal di sini ditulis untuk tujuan topi putih —
pengujian terotorisasi, emulasi adversary (melatih serangan yang
realistis, dengan izin, agar pertahanannya dapat diukur), dan
pertahanan itu sendiri.

> [!CAUTION]
> **Gerbangnya:** Pernyataan yang mengikat adalah SECURITY.md:
> library ini untuk sistem yang Anda miliki, sistem yang Anda miliki
> izin tertulis eksplisit untuk mengujinya, program bug bounty di
> dalam ruang lingkup yang diterbitkannya (program di mana perusahaan
> mengundang publik untuk menemukan celah pada sistem yang disebutkan
> dan membayar imbalan untuk laporan yang sah), penelitian di
> lingkungan terkendali, dan kompetisi latihan. Penggunaan terhadap
> target lain adalah penyalahgunaan, tanpa pengecualian.

**<mark>Topi abu-abu</mark>** (gray hat) menamai wilayah tengah yang jujur, dan
library ini menolak berpura-pura wilayah itu tidak ada. Peneliti
independen memang menemukan celah nyata pada sistem yang tidak ada
yang mempekerjakan mereka untuk mengujinya; ruang lingkup yang
diterbitkan — daftar tertulis tentang apa yang diizinkan sebuah
program — kadang memiliki kasus tepi yang sebenarnya; dan peneliti
dapat mendarat di luar ruang lingkup secara tidak sengaja, melalui
pengalihan atau aset yang salah label. Wilayah topi abu-abu adalah
tempat <mark>pengungkapan bertanggung jawab</mark> (responsible disclosure)
hidup: melaporkan celah secara privat kepada pemiliknya, memberi
mereka kesempatan yang adil untuk memperbaikinya, dan menerbitkan
hanya di bawah linimasa atau kebijakan yang disepakati. Muse-Red
memperlakukan wilayah ini sebagai metodologi, dengan prosedur
konkret dan batas hukum serta etika yang jelas — linimasa
pengungkapan, <mark>safe harbor</mark> (janji tertulis sebuah program untuk
tidak menuntut secara hukum penelitian yang beritikad baik, berada
di dalam ruang lingkup, dan mengikuti aturan), pembacaan konservatif
atas ruang lingkup yang ambigu, dan tepatnya apa yang harus
dilakukan setelah menyadari Anda telah menyimpang ke luar ruang
lingkup. Bab 03 mengajarkan semua itu secara utuh. Satu baris yang
tidak pernah bergerak, dalam warna apa pun: pengetahuan teknik itu
netral, otorisasi tidak.

## Aturan yang tidak pernah bengkok

> **Ide besar:** Izin sebelum tindakan, tidak ada yang dikarang, kedalaman diukur bukan dinyatakan, dan kejujuran tentang batas.

Empat komitmen mengalir melalui setiap file di repositori ini.
Pembaca yang tidak memercayai apa pun di sini dapat memeriksa
keempatnya terhadap file mana pun.

- **<mark>Izin</mark> sebelum tindakan.** Setiap skill dibuka dengan gerbang
  otorisasinya; setiap bab Library mengajar di dalam bingkai yang
  sama. Tidak ada di sini yang memperlakukan izin sebagai urusan
  administrasi untuk nanti.
- **Tidak ada yang dikarang.** Setiap teknik yang disebutkan harus
  nyata dan dapat dirujuk ke referensi publik yang dapat diperiksa.
  Teknik, statistik, dan riwayat kasus yang dikarang adalah cacat
  yang membuat materi ditolak — di skill oleh standar
  CONTRIBUTING.md, di bab-bab ini oleh doktrin yang sama.
- **Kedalaman diukur, bukan dinyatakan.** Lantai kedalaman,
  validator, pemeriksaan pergeseran indeks, dan sensus yang
  diterbitkan ada agar kata "komprehensif" menjadi fakta yang dapat
  dijalankan ulang oleh orang yang skeptis, bukan kata yang diminta
  brosur untuk Anda percayai.
- **Kejujuran tentang batas.** Apa yang tidak dicakup sebuah
  pengujian, apa yang tidak diklaim sebuah bab, apa yang belum
  diverifikasi proyek — dinyatakan secara terbuka, di tempat
  pembaca akan menemuinya. Harapkan kebiasaan itu di mana-mana.

```diff
- Izin adalah urusan administrasi yang diurus setelah pengujian
+ Izin sebelum tindakan: tanpa izin yang tercatat, tidak ada tindakan aktif
```

## Lisensi, dengan kata-kata biasa

> **Ide besar:** Siapa pun boleh menggunakan library ini dan menghasilkan penghidupan dengannya — tetapi Anda harus mencantumkan kreditnya, tidak boleh mengambil namanya, dan turunannya tetap berada di bawah lisensi yang sama.

Muse-Red diterbitkan di bawah lisensinya sendiri, **Muse-Red
License (MRL) v1.0**, yang disimpan di file LICENSE repositori.
Bagian ini adalah panduan berbahasa biasa untuk lisensi itu, bukan
pengganti membacanya — tetapi lisensi itu sendiri singkat dan dapat
dibaca, dan syarat-syaratnya adalah sebagai berikut:

- **Anda boleh menggunakannya, secara luas.** Siapa pun boleh
  menggunakan, menyalin, mengubah, mempelajari, dan
  mendistribusikan ulang library ini — termasuk sebagai bagian dari
  layanan berbayar dan keterlibatan keamanan profesional. Menghasilkan
  penghidupan dengannya diperbolehkan.
- **Anda harus mencantumkan kreditnya.** Distribusi ulang dan karya
  turunan harus menjaga pemberitahuan hak cipta dan lisensi tetap
  utuh, dan mencantumkan kredit "Muse-Red" dengan tautan ke
  repositori aslinya, secara terlihat, di dalam materinya sendiri —
  bukan terkubur di catatan privat.
- **Anda tidak boleh mengambil namanya.** "Muse-Red," dan nama apa
  pun yang mirip hingga membingungkan, tidak dilisensikan kepada
  siapa pun. Versi yang diubah harus diterbitkan dengan nama yang
  berbeda; tidak ada yang boleh menyajikan versi yang diubah sebagai
  Muse-Red itu sendiri.
- **Turunan tetap berada di bawah lisensi yang sama.** Koleksi yang
  didistribusikan ulang, atau paket skill turunan yang didasarkan
  secara substansial pada library ini, harus dirilis di bawah
  MRL v1.0 juga, sehingga hibah, kredit, perlindungan nama, dan
  syarat penggunaan terotorisasi ikut bepergian bersamanya.
- **Penggunaan terotorisasi adalah syarat lisensi, bukan sekadar
  permintaan.** Metodologi hanya boleh diterapkan pada sistem yang
  dimiliki operator atau yang secara eksplisit terotorisasi untuk
  diuji olehnya. Di tempat lain berada di luar hibah lisensi.
- **Tidak ada garansi.** Library disediakan apa adanya, tanpa
  garansi apa pun, dan pemegang hak cipta tidak bertanggung jawab
  atas klaim atau kerugian yang timbul dari penggunaannya.
- **Melanggar aturan kredit atau nama mengakhiri hibah.** Pelanggaran
  terhadap klausul atribusi atau perlindungan nama mengakhiri
  lisensi bagi pihak yang melanggar secara otomatis, dan distribusi
  ulang harus berhenti.

## Siapa yang membuat ini, dan di mana yang asli tinggal

> **Ide besar:** Muse-Red adalah library orisinal karya adip, dibuat pada 2026-12-08, dan yang asli dan kanonis tinggal di github.com/adiprmx/Muse-Red.

Muse-Red adalah library orisinal karya **adip** (GitHub:
**adiprmx**), dibuat pada **2026-12-08**. Repositori kanonis — yang
asli, yang menjadi tolok ukur bahwa setiap salinan adalah salinan —
adalah **github.com/adiprmx/Muse-Red**. NOTICE.md mencatat
kepengarangan dan klaim prioritasnya: catatan pembuatan repositori
dan riwayat perubahannya yang lengkap dan berkesinambungan adalah
bukti kapan karya itu dibuat dan oleh siapa. Apa pun yang ditemukan
di tempat lain adalah turunan, yang diatur oleh syarat lisensi di
atas.

Dua klarifikasi yang dibuat oleh proyek itu sendiri. Pertama,
Muse-Red adalah proyek independen: tidak berafiliasi dengan, tidak
didukung oleh, dan tidak disponsori oleh Meta atau Anthropic;
nama-nama itu muncul hanya untuk menjelaskan platform yang menjadi
tujuan penulisan skill ini. Kedua, khalayak utama library, dalam
urutan yang dinyatakan proyek sendiri, adalah Muse itu sendiri;
lalu agen AI lain; lalu pembaca manusia, yang untuk mereka Jalur
Pembelajaran — dan kini Library ini — dibangun. Gelombang Library
ini tidak menurunkan dua khalayak pertama. Ia melengkapi yang
ketiga.

## Apa yang bukan library ini

> **Ide besar:** Memiliki library ini tidak mengotorisasi apa pun — izin hanya datang dari pemilik sistem, kontrak, atau ruang lingkup program yang diterbitkan.

- **Ia bukan izin.** Memiliki library ini tidak mengotorisasi apa
  pun. Izin hanya datang dari pemilik sistem, kontrak, atau ruang
  lingkup program yang diterbitkan — tidak pernah dari sebuah buku,
  termasuk buku ini.
- **Ia bukan pengganti penilaian atau nasihat hukum.** Keputusan
  tentang keterlibatan tertentu, dan pertanyaan hukum tentang
  yurisdiksi tertentu, adalah milik orang-orang yang berkualifikasi
  yang melihat fakta spesifiknya. Hukum berbeda antarnegara dan
  kadang di dalam negara itu sendiri.
- **Ia bukan janji tentang sistem nyata mana pun.** Tidak ada bab
  yang menyatakan produk, perusahaan, atau jaringan mana pun aman
  atau tidak aman. Library mengajarkan cara mengetahuinya, dengan
  izin, dan cara menyatakan apa yang Anda temukan, dengan jujur.
- **Ia belum selesai, dengan sengaja.** Di bawah ekspansi bebas,
  pohon terus bertumbuh seiring bidangnya bertumbuh; bab yang belum
  ada adalah tempat yang ditandai untuk pertumbuhan, bukan celah
  yang disembunyikan dari Anda.

```diff
- Ia bukan izin. Memiliki library ini tidak mengotorisasi apa pun.
+ Izin hanya datang dari pemilik sistem, kontrak, atau ruang lingkup program yang diterbitkan — tidak pernah dari sebuah buku, termasuk buku ini.
```

## Lebih dalam: mengapa mesin kejujuran lebih penting daripada ukuran

> **Ide besar:** Ukuran adalah sifat library yang paling mudah dipalsukan, jadi proyek ini membangun mesin yang satu-satunya pekerjaannya adalah membuat klaimnya sendiri dapat diperiksa.

Mudah untuk membaca sensus — 155 skill, 36 kategori, 197,091 baris
— sebagai inti proyek ini. Bukan itu intinya. Ukuran adalah sifat
library yang paling mudah dipalsukan dan paling tidak berguna untuk
dipercayai, dan itulah mengapa proyek ini membangun mesin yang
satu-satunya pekerjaannya adalah membuat klaimnya sendiri dapat
diperiksa. Standar yang sama berlaku untuk lapisan pengajaran yang
sedang Anda baca ini: bab-bab ini bukan pemasaran untuk skill,
setiap angka di sini adalah sensus terukur atau fakta dari file
pengatur repositori itu sendiri, dan hal-hal yang belum terverifikasi
ditandai, bukan dihaluskan. Jika Library dan repositori suatu saat
tidak sepakat, percayai file pengaturnya — SECURITY.md untuk
penggunaan, LICENSE untuk hak, indeks pohon untuk keanggotaan — dan
perlakukan ketidaksepakatan itu sebagai cacat yang layak dilaporkan.
Library yang mengajarkan disiplin bukti harus mengharapkan dirinya
dipegang pada disiplin itu, dan library ini memintanya.

## Sumber & bacaan lanjutan

> **Ide besar:** MITRE ATT&CK adalah basis pengetahuan publik tentang perilaku adversary yang menjadi landasan permukaan teknik library ini.

- adip (adiprmx), *Repositori Muse-Red* — yang asli dan kanonis,
  termasuk README.md, SECURITY.md, SKILL.md (router utama),
  tree.json, LICENSE, NOTICE.md, CONTRIBUTING.md, TESTING.md,
  dan LEARNING-PATH.md: https://github.com/adiprmx/Muse-Red
- MITRE, *MITRE ATT&CK®* — basis pengetahuan publik tentang perilaku
  adversary yang menjadi landasan permukaan teknik library ini:
  https://attack.mitre.org/
- OWASP Foundation, *OWASP Web Security Testing Guide* — referensi
  publik tentang bagaimana pengujian keamanan web dibingkai dan
  dilaporkan: https://owasp.org/www-project-web-security-testing-guide/
- Format Agent Skills — format file skill yang terbuka dan portabel
  yang digunakan untuk menulis bagian `Arsenal/`: https://agentskills.io/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
