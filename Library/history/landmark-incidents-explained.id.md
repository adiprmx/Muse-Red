# Insiden Landmark, Dijelaskan: Pelanggaran yang Mengajari Bidang Ini
*Anda di sini: Sayap Sejarah — kembali ke [indeks sayap Sejarah](README.id.md) · [pintu depan Library](../README.id.md)*
**Tingkat:** <kbd>Mulai dari sini</kbd> — ditulis untuk pembaca tanpa latar belakang keamanan sama sekali.

```mermaid
flowchart LR
    A["Library"]
    B["History wing"]
    C["Chapter: Landmark Incidents, Explained"]
    A --> B
    B --> C
```

Keamanan tidak tumbuh di ruang kelas. Ia tumbuh di depan umum, dengan menyakitkan,
satu insiden demi satu insiden — worm yang mematikan internet muda, surat cinta yang
mengosongkan kotak masuk di seluruh dunia, sistem rumah sakit yang berhenti di
tengah shift. Setiap pelajaran di bab-bab batang Library ini — lakukan patch dengan
cepat, jangan percaya kotak masuk, ketahui apa yang Anda miliki, verifikasi pemasok
Anda bagaimanapun juga — dibayar oleh salah satu kisah di bawah ini.

Bab ini menceritakan sepuluh kisah itu, secara berurutan, dengan kata-kata biasa.
Setiap insiden diberi tanggal. Setiap mekanisme dijelaskan hanya sejauh yang
didukung sumber publik yang solid. Dan setiap klaim tentang *siapa pelakunya*
dinyatakan sebagaimana pelaporan yang jujur menyatakannya: sebagai atribusi, yang
dibuat oleh pihak yang disebutkan namanya, berdasarkan bukti yang dinyatakan — tidak
pernah sebagai fakta yang dapat diserahkan bab ini langsung kepada Anda.

**Sebelum Anda mulai:** Dua bab batang membuat bab ini lebih mudah. [Bagaimana Web
Bekerja](../01-foundations-how-the-web-works.id.md) menjelaskan mesin sehari-hari —
jaringan, server, email — tempat insiden-insiden ini berjalan. [Bagaimana Pekerjaan
Keamanan Dibingkai](../03-foundations-how-security-work-is-framed.id.md) menjelaskan
disiplin bukti dan kejujuran atribusi yang dipraktikkan bab ini: klaim hanya sebaik
bukti di belakangnya. Keduanya tidak wajib; setiap istilah yang digunakan di sini
dijelaskan saat pertama kali muncul.

> [!NOTE] **Sekilas:** Sepuluh insiden, 1988–2021, masing-masing diceritakan dengan
> cara yang sama — apa yang terjadi, bagaimana cara kerjanya dengan kata-kata biasa,
> apa yang diubah bidang ini sesudahnya. Pelajaran yang berulang hanya sedikit dan
> bandel: kecepatan <mark>patching</mark>, <mark>risiko pihak ketiga</mark>,
> mengetahui <mark>inventaris</mark> Anda, <mark>cadangan</mark> yang berfungsi, dan
> kerendahan hati soal <mark>atribusi</mark>. Baca tabel linimasa terlebih dahulu
> jika Anda ingin seluruh lengkungannya dalam dua menit; baca bagian-bagiannya untuk
> kisah-kisahnya sendiri.

> [!NOTE] **Tentang kejujuran atribusi:** Ketika bab ini mengatakan sebuah insiden
> "diatribusikan kepada" sebuah pemerintah atau kelompok, artinya sebuah organisasi
> yang disebutkan namanya — pernyataan FBI, advisori pemerintah, riset terbitan
> vendor — membuat klaim itu, berdasarkan bukti yang dijelaskannya. Atribusi adalah
> penilaian, bukan foto. Penilaian dapat kuat, dibagikan secara luas, dan tetap
> dibantah secara formal oleh pihak yang dituduh, dan beberapa di bab ini tetap
> diperdebatkan puluhan tahun kemudian. Di tempat catatan publiknya tipis, bab ini
> menyatakannya demikian alih-alih mengisi celahnya dengan keyakinan.

## Cara membaca bab ini

> **Ide besar:** Setiap insiden adalah pelajaran yang memiliki tanggal — bacalah
> mekanismenya dan perubahan yang dipaksanya, bukan dramanya.

Bab sejarah mengundang dua kesalahan membaca, dan keduanya layak disebutkan sebelum
kisah-kisahnya dimulai.

Kesalahan pertama adalah membaca demi drama: semakin besar angka kerugiannya,
semakin baik kisahnya. Angka kerugian adalah angka yang paling tidak dapat
diandalkan di bidang ini — perkiraan awal adalah tebakan, perkiraan kemudian adalah
argumen, dan beberapa di sini ditandai sebagai diperdebatkan di tempat
kemunculannya. Kesalahan kedua adalah membaca demi penjahatnya. Intinya, bagi
pelajar keamanan, selalu mekanismenya — kelemahan yang biasa dan membosankan yang
digunakan insiden itu — dan perubahan yang dibuat bidang ini sesudahnya, karena
perubahan itulah bagian yang masih dapat Anda gunakan.

Setiap insiden di bawah ini karena itu mengikuti irama yang sama:

1. **Apa yang terjadi** — garis besar peristiwa yang bertanggal dan dapat
   diperiksa.
2. **Bagaimana cara kerjanya, dengan kata-kata biasa** — mekanismenya, dijelaskan
   tanpa pengetahuan yang diasumsikan, dan hanya sejauh yang didukung sumber publik.
3. **Apa yang diubah bidang ini sesudahnya** — praktik, institusi, atau kebiasaan
   yang ada karena insiden ini terjadi.

Beberapa istilah berulang di kesepuluh kisah ini, dan membantu untuk memegangnya
sejak awal:

- <mark>Worm</mark> adalah perangkat lunak berbahaya yang menyebar dengan
  sendirinya, dari mesin ke mesin, tanpa memerlukan manusia untuk membawanya.
  <mark>Malware</mark> adalah kata umumnya: perangkat lunak yang dibangun untuk
  merugikan, memata-matai, mencuri, atau merusak — worm adalah satu jenis di antara
  banyak.
- <mark>Patch</mark> adalah perbaikan yang diterbitkan pembuat perangkat lunak
  untuk celah yang diketahui; menerapkannya disebut <mark>patching</mark>, dan celah
  antara patch yang ada dan patch yang diterapkan adalah tempat beberapa kisah ini
  hidup. <mark>Eksploit</mark> (exploit) adalah teknik yang menggunakan sebuah celah
  untuk melakukan sesuatu yang tidak pernah dimaksudkan pemilik sistem.
- <mark>Atribusi</mark> adalah klaim tentang siapa yang berada di balik sebuah
  insiden, dan ia selalu memiliki penulis: seseorang mengatribusikannya.

```diff
- The point of an incident story is the villain and the damage figure
+ The point is the mechanism it used and the change it forced — figures are estimates, attribution has an author
```

## Linimasa sekilas

> **Ide besar:** Tiga puluh tiga tahun, sepuluh insiden, satu pola — setiap skala
> koneksi yang baru menciptakan skala kegagalan yang baru, dan pertahanan bidang ini
> tertinggal satu insiden di belakang.

Baca tabel ini dari atas ke bawah dan Anda dapat menyaksikan internet tumbuh dewasa
di dalamnya. Pada 1988 jaringannya cukup kecil sehingga satu program mahasiswa dapat
menyentuh sebagian yang terasa darinya. Pada 2021, satu celah di sebuah komponen
yang digunakan secara luas dapat membuat sebagian besar infrastruktur dunia siaga
dalam satu akhir pekan. Insidennya berubah; pelajaran di bawahnya nyaris tidak
berubah.

| Tanggal | Insiden | Mekanisme satu baris | Perubahan yang dipaksanya |
|---|---|---|---|
| 2 Nov 1988 | Worm Morris | Program yang menyebar sendiri mengeksploitasi celah yang diketahui dan kata sandi lemah | Pusat koordinasi <mark>CERT</mark> pertama dibuat |
| Mei 2000 | ILOVEYOU | Lampiran email berbahaya yang dibuka manusia yang penasaran | Ketidakpercayaan pada lampiran; penyaringan email menjadi standar |
| Jan 2003 | SQL Slammer | Worm <mark>UDP</mark> 376 byte mengeksploitasi celah yang di-patch enam bulan sebelumnya | Kecepatan patching diakui sebagai pertahanan itu sendiri |
| 2010 | Stuxnet | Malware mencapai mesin industri melalui media lepas-pasang | Keamanan <mark>sistem kendali industri</mark> menjadi sebuah bidang |
| 2013 | Pelanggaran Target | Kredensial vendor yang dicuri berujung malware di kasir | <mark>Akses pihak ketiga</mark> diperlakukan sebagai bagian dari perimeter Anda sendiri |
| 2014 | Sony Pictures | Malware perusak ditambah kebocoran besar materi internal | Serangan perusak direncanakan, bukan hanya pencurian |
| Mei 2017 | WannaCry | Worm menggunakan eksploit yang bocor untuk celah yang sudah di-patch | Patching darurat dan mematikan sistem yang tidak didukung |
| Jun 2017 | NotPetya | Pembaruan perangkat lunak yang diracuni menyebarkan <mark>wiper</mark> yang menyamar | Kepercayaan <mark>rantai pasok</mark> diperiksa ulang; cadangan dihargai kembali |
| Des 2020 | SolarWinds | Sistem build yang dikompromikan mengirim pembaruan berbahaya yang ditandatangani | Jalur build dipertahankan sebagai sistem produksi |
| Des 2021 | Log4Shell | Celah di <mark>library</mark> pencatatan yang ada di mana-mana | <mark>Inventaris perangkat lunak</mark> menjadi keterampilan darurat |

```mermaid
gantt
    title Landmark incidents, 1988–2021
    dateFormat YYYY-MM-DD
    section Worms learn speed
    Morris worm :milestone, 1988-11-02, 0d
    ILOVEYOU :milestone, 2000-05-04, 0d
    SQL Slammer :milestone, 2003-01-25, 0d
    section Machines and money
    Stuxnet discovered :milestone, 2010-06-01, 0d
    Target breach :milestone, 2013-11-01, 0d
    Sony Pictures :milestone, 2014-11-01, 0d
    section Planetary scale
    WannaCry :milestone, 2017-05-12, 0d
    NotPetya :milestone, 2017-06-27, 0d
    SolarWinds disclosed :milestone, 2020-12-01, 0d
    Log4Shell disclosed :milestone, 2021-12-09, 0d
```

> [!TIP] Pegang satu pertanyaan dalam benak di setiap kisah: *kelemahan biasa apa
> yang digunakan insiden ini?* Jawabannya jarang eksotis — server yang belum
> di-patch, pembaruan yang dipercaya, komponen yang tidak diketahui siapa pun
> terpasang. Insiden landmark adalah kegagalan biasa pada skala yang luar biasa.

## 1988: Worm Morris — internet bertemu worm pertamanya

> **Ide besar:** Program yang ditulis untuk mengukur internet malah melumpuhkan
> sebagian yang terasa darinya — dan responsnya menemukan penanganan insiden yang
> terorganisasi.

**Apa yang terjadi.** Pada 2 November 1988, sebuah program mulai menyebar melintasi
internet awal — yang saat itu adalah jaringan riset universitas dan laboratorium,
menampung mungkin enam puluh ribu mesin. Dalam hitungan jam, ribuan di antaranya
melambat hingga nyaris berhenti atau berhenti sama sekali. Program itu adalah
<mark>worm</mark>, yang dirilis oleh Robert Tappan Morris, mahasiswa pascasarjana di
Cornell University. Morris kemudian mengatakan ia bermaksud mengukur ukuran jaringan
itu; cacat desain membuatnya menyalin dirinya ke mesin yang sudah terinfeksi,
berulang kali, hingga mesin-mesin itu tenggelam di bawah bebannya. Perkiraan yang
umum dikutip menempatkan mesin yang terdampak di sekitar enam ribu — kira-kira
sepersepuluh jaringan pada masa itu — meskipun kata yang jujur, di sini dan di
seluruh bab ini, adalah *perkiraan*.

**Bagaimana cara kerjanya, dengan kata-kata biasa.** Worm itu menggunakan tiga pintu
biasa, semuanya sudah diketahui pada masa itu. Ia menebak <mark>kata sandi</mark>
yang lemah — ia membawa daftar kecil kata sandi umum bawaan, dan mencoba variasi
dari nama akun itu sendiri. Ia mengeksploitasi celah pada fitur debugging program
email yang dibiarkan dapat dijangkau. Dan ia menyalahgunakan layanan yang
dimaksudkan untuk memberi tahu siapa yang sedang masuk di mesin lain, yang
mengandung cacat pemrograman klasik — <mark>buffer overflow</mark>, yaitu ketika
sebuah program menerima masukan lebih banyak daripada ruang yang disisihkannya, dan
kelebihannya tumpah ke tempat yang tidak boleh dijangkaunya. Tidak satu pun dari itu
rahasia. Kebaruannya adalah kombinasi dan otonomi: tidak ada manusia yang harus
membawanya antar mesin.

**Apa yang diubah bidang ini sesudahnya.** Dalam hitungan hari, lembaga riset
pertahanan AS mendanai tim tetap untuk mengkoordinasikan keadaan darurat semacam
ini: <mark>CERT Coordination Center</mark> (CERT/CC) di Carnegie Mellon University —
organisasi pertama dari jenisnya, dan leluhur tim respons nasional yang kini
dipelihara sebagian besar negara. Morris menjadi orang pertama yang dihukum
berdasarkan Computer Fraud and Abuse Act AS. Perubahan yang lebih dalam bersifat
konseptual: jaringan yang terhubung adalah lingkungan bersama, tempat kelemahan satu
mesin adalah masalah setiap mesin.

Satu fakta Morris lagi layak disimpan: worm itu tidak membawa muatan perusak — ia
tidak menghapus apa pun dan tidak mencuri apa pun. Kerusakannya adalah bebannya itu
sendiri. Ia tetap menjadi bukti awal terbersih bahwa *ketersediaan* (availability) —
sebuah sistem yang sekadar dapat digunakan — adalah sifat keamanan, bukan kemudahan.

## 2000: ILOVEYOU — kotak masuk belajar berbohong

> **Ide besar:** Eksploit paling efektif tahun 2000 bukanlah celah kode melainkan
> satu kalimat — "I love you" — yang dilekatkan pada file yang tidak dapat ditahan
> orang untuk tidak membukanya.

**Apa yang terjadi.** Pada 4 Mei 2000, kotak masuk email di seluruh dunia mulai
menerima pesan dengan subjek "ILOVEYOU" dan lampiran bernama
`LOVE-LETTER-FOR-YOU.TXT.vbs`. Pesan itu tampak berasal dari seseorang yang dikenal
penerima. Membuka lampirannya menjalankan skrip yang mengirimkan dirinya ke setiap
kontak di buku alamat korban, menimpa file di mesin itu, dan mencoba mengunduh
perangkat lunak berbahaya lebih lanjut. Dalam hitungan hari ia telah mencapai
puluhan juta mesin menurut perkiraan umum, dan sistem email di perusahaan besar dan
badan pemerintah dimatikan dengan sengaja untuk menghentikan banjirnya.

**Bagaimana cara kerjanya, dengan kata-kata biasa.** Mekanismenya adalah
<mark>rekayasa sosial</mark> (social engineering): memanipulasi manusia, bukan
membobol mesin. Tiga trik kecil melakukan pekerjaannya. Baris subjeknya
mengeksploitasi rasa penasaran dan kasih sayang. Pengirimnya adalah kontak yang
dikenal, karena worm itu mengirimkan dirinya *dari* korban sebelumnya — sehingga
pesan itu tiba dengan wajah yang dipercaya. Dan sifat asli lampirannya disembunyikan
oleh nama filenya: bagian berbahayanya adalah ekstensi terakhirnya, `.vbs`, yang
menandainya sebagai skrip yang dapat dijalankan, sementara `.TXT` di tengahnya
membuatnya tampak seperti file teks yang tidak berbahaya bagi pembaca yang melirik
dengan cepat — dan banyak sistem pada masa itu menyembunyikan ekstensi file secara
bawaan, sehingga `.vbs` itu sering tidak terlihat sama sekali.

**Apa yang diubah bidang ini sesudahnya.** ILOVEYOU membuat penanganan lampiran
menjadi kecurigaan bawaan alih-alih kepercayaan bawaan. Sistem email mulai
menanggalkan atau mengkarantina lampiran yang dapat dijalankan sebagai hal yang
rutin; organisasi mulai mengajari staf bahwa lampiran yang tidak terduga adalah
pertanyaan, bukan hadiah; dan sistem operasi perlahan berhenti menyembunyikan
ekstensi file. Penyelidikannya melacak worm itu ke Filipina; seorang tersangka
diidentifikasi dan dibebaskan, karena Filipina saat itu tidak memiliki hukum yang
jelas mencakup perbuatan itu — celah yang kemudian ditutup negara itu, dan pelajaran
awal bahwa hukum tertinggal bertahun-tahun di belakang insiden.

> [!WARNING] **Angka yang diperdebatkan:** Anda akan melihat perkiraan kerugian
> ILOVEYOU berkisar dari beberapa miliar hingga lebih dari sepuluh miliar dolar AS,
> dan jumlah infeksi dari sepuluh juta mesin ke atas. Angka-angka ini berasal dari
> pers dan perkiraan vendor pada masa itu, mereka berbeda secara luas, dan tidak ada
> angka yang diaudit. Bab ini melaporkannya sebagai *perkiraan dengan
> ketidaksepakatan yang luas* — kebiasaan yang layak dipertahankan untuk setiap
> statistik insiden yang pernah Anda temui.

```diff
- An email from someone you know, with a friendly subject, is safe to open
+ The sender can be a victim, not a friend — an unexpected attachment is a question, not a gift
```

## 2003: SQL Slammer — 376 byte dan sepuluh menit

> **Ide besar:** Worm tercepat dalam sejarah hingga saat itu mengeksploitasi celah
> yang sudah memiliki perbaikan terbit selama enam bulan — membuktikan bahwa patch
> yang tidak diterapkan nyaris tidak lebih baik daripada tidak ada patch sama
> sekali.

**Apa yang terjadi.** Pada dini hari 25 Januari 2003, sebuah worm mulai menyebar
melintasi internet dengan kecepatan yang belum pernah dilihat siapa pun. Dalam
kira-kira sepuluh menit, ia telah menginfeksi sebagian besar mesin yang akan pernah
dijangkaunya — umumnya diperkirakan sekitar tujuh puluh lima ribu server. Lalu
lintas yang dihasilkannya menyumbat jaringan di seluruh dunia: mesin ATM bank gagal,
sistem maskapai penerbangan terganggu, dan di Korea Selatan sebagian besar layanan
internet negara itu runtuh selama berjam-jam. Seluruh tubuh worm itu berukuran
<mark>376 byte</mark> — lebih kecil dari paragraf ini.

**Bagaimana cara kerjanya, dengan kata-kata biasa.** Worm itu menargetkan perangkat
lunak basis data SQL Server milik Microsoft. Ia mengirim satu paket <mark>UDP</mark>
yang cacat bentuk — UDP adalah cara mengirim data yang tembak-dan-lupakan, tanpa
jabat tangan dan tanpa perlu balasan — ke port jaringan tertentu. Paket itu
mengeksploitasi <mark>buffer overflow</mark> pada perangkat lunak server: data
berlebihnya menimpa instruksi program itu sendiri, dan mesin mulai menjalankan kode
worm sebagai gantinya. Mesin yang terinfeksi kemudian hanya melakukan satu hal:
menembakkan paket yang sama ke alamat acak, secepat yang ia bisa, selamanya. Worm
itu tidak membawa muatan untuk mencuri atau menghapus apa pun. Seperti worm Morris
lima belas tahun sebelumnya, kerusakannya *adalah* penyebarannya — lalu lintas yang
begitu banyak sehingga lalu lintas yang sah tidak dapat lewat.

Fakta yang tidak pernah dilupakan bidang ini: celah yang digunakan Slammer telah
di-patch oleh Microsoft pada Juli 2002, dalam buletin MS02-039, enam bulan sebelum
worm itu muncul. Perbaikannya ada. Puluhan ribu server begitu saja belum
menerapkannya — banyak di antaranya mesin yang pemiliknya tidak tahu sedang
menjalankan perangkat lunak yang rentan itu sama sekali, karena komponen basis data
itu dikirim di dalam produk lain.

**Apa yang diubah bidang ini sesudahnya.** Slammer mengubah <mark>manajemen
patch</mark> dari tugas administrasi menjadi pertahanan garis depan dengan tenggat
yang diukur dalam hari. Ia juga mengajarkan pelajaran <mark>inventaris</mark> dalam
bentuknya yang paling tajam: Anda tidak dapat menambal sistem yang tidak Anda
ketahui keberadaannya. Dan kecepatannya menulis ulang harapan — pertahanan yang
mengasumsikan waktu reaksi manusia tidak relevan melawan worm yang selesai sebelum
seseorang dapat dipanggil. Otomasi berhenti menjadi efisiensi dan menjadi kebutuhan.

> [!IMPORTANT] Banyak korban Slammer menjalankan komponen yang rentan itu *tanpa
> menyadarinya*, terpasang di dalam perangkat lunak lain. Pelajaran yang bertahan
> bukanlah "orang harus melakukan patch" — melainkan "organisasi harus tahu apa yang
> terpasang di mesin mereka sendiri." Ia kembali di bab ini pada 2013, pada 2017,
> dan lagi pada 2021.

## 2010: Stuxnet — malware mencapai dunia fisik

> **Ide besar:** Stuxnet membuktikan perangkat lunak dapat menjangkau melalui
> jaringan dan secara fisik merusak mesin — dengan diam-diam, selektif, dan sambil
> melaporkan bahwa semuanya normal.

**Apa yang terjadi.** Pada Juni 2010, perusahaan keamanan kecil di Belarus,
VirusBlokAda, melaporkan malware baru yang ternyata tidak seperti apa pun yang
pernah dilihat sebelumnya. Analisis oleh perusahaan termasuk Symantec dan Kaspersky
selama bulan-bulan berikutnya mengungkapkan senjata dengan kekhususan yang luar
biasa: malware itu, yang dinamai <mark>Stuxnet</mark>, menyebar secara luas tetapi
hanya mengaktifkan perilaku perusaknya pada mesin yang mengendalikan konfigurasi
peralatan industri tertentu — pengendali Siemens yang menjalankan sentrifugal di
fasilitas pengayaan uranium Natanz di Iran. Pejabat Iran kemudian mengakui bahwa
sentrifugal telah rusak. Perkiraan yang dikutip secara luas menyebutkan sekitar
seribu sentrifugal dihancurkan atau disingkirkan, meskipun angka pastinya tetap
perkiraan dari pengamat luar, bukan hitungan yang diaudit.

**Bagaimana cara kerjanya, dengan kata-kata biasa.** Stuxnet melintasi celah yang
dipercaya para pembela: sistem Natanz tidak terhubung ke internet, pengaturan yang
disebut <mark>air gap</mark>. Malware itu melintasinya sebagaimana manusia
melintasinya — pada media lepas-pasang, stik USB yang dibawa masuk dengan tangan.
Untuk menyebar, ia menggunakan beberapa celah Windows yang tidak diketahui para
pembela pada masa itu — kerentanan <mark>zero-day</mark>, celah tanpa patch karena
pembuatnya belum tahu celah itu ada; Stuxnet menggunakan jumlah yang belum pernah
terjadi sebelumnya. Ia membawa driver yang ditandatangani dengan <mark>sertifikat
digital</mark> curian — kredensial yang digunakan perangkat lunak untuk membuktikan
keasliannya — sehingga sistem akan memercayainya. Setelah menemukan konfigurasi
target persisnya, ia melakukan dua hal sekaligus: mengubah secara halus kecepatan
putaran sentrifugal, menekannya menuju kegagalan dari waktu ke waktu, dan memberi
layar pemantauan operator rekaman bacaan *normal*, sehingga sabotasenya tetap tidak
terlihat.

**Apa yang diubah bidang ini sesudahnya.** Stuxnet menciptakan keamanan <mark>sistem
kendali industri</mark> sebagai disiplin yang serius: komputer yang menjalankan
jaringan listrik, instalasi air, dan pabrik tidak lagi dapat diperlakukan sebagai
terlalu tidak jelas untuk diserang. Ia juga memensiunkan air gap sebagai kepastian
yang menenangkan — celah yang dilintasi setiap hari oleh manusia dan media adalah
kendali, bukan tembok. Tentang atribusi, bab ini mengikuti aturannya sendiri:
Stuxnet *dilaporkan secara luas*, terutama oleh New York Times pada 2012 dengan
mengutip pejabat, sebagai operasi gabungan AS dan Israel. Tidak satu pun dari kedua
pemerintah itu telah mengonfirmasi laporan itu secara formal dan utuh; ia dinyatakan
di sini sebagai pelaporan, bukan fakta yang selesai.

> [!CAUTION] Fitur Stuxnet yang paling banyak ditiru bukanlah sabotasenya —
> melainkan penipuan terhadap instrumen operator itu sendiri. Pertahanan yang
> memercayai layar pemantauannya tanpa bertanya bagaimana layar itu dapat ditipu
> belajar, dari insiden ini, untuk bertanya.

## 2013: Target — pelanggaran yang masuk melalui pemasok

> **Ide besar:** Penyerang tidak membobol pintu depan Target; mereka diserahkan
> pintu samping milik kontraktor pendingin, dan berjalan dari sana ke kasir.

**Apa yang terjadi.** Selama pekan belanja tersibuk tahun 2013, antara akhir
November dan pertengahan Desember, malware duduk di sistem point-of-sale — kasir —
peritel AS Target, mengumpulkan detail kartu pembayaran saat pelanggan
menggunakannya. Target mengungkapkan pelanggaran itu pada 19 Desember 2013. Sekitar
<mark>40 juta</mark> kartu pembayaran terdampak, dan pelaporan terpisah menempatkan
pelanggan yang informasi pribadinya diambil hingga 70 juta. Kepala eksekutif dan
kepala informasi keduanya kemudian mengundurkan diri, dan biaya pelanggaran itu
mencapai, menurut pelaporan perusahaan itu sendiri, ratusan juta dolar.

**Bagaimana cara kerjanya, dengan kata-kata biasa.** Titik masuknya bukan staf atau
sistem Target sendiri. Pelaporan investigatif — paling menonjol oleh jurnalis Brian
Krebs, yang garis besarnya tidak dibantah Target — melacak akses awal ke kredensial
yang dicuri dari karyawan Fazio Mechanical Services, kontraktor pendingin dan
pemanas dengan akses jarak jauh yang sah ke jaringan Target untuk pekerjaan
penagihan dan proyek. <mark>Kredensial vendor</mark> itu membuka pintu samping:
akses yang diberikan kepada pihak luar, yang dijaga oleh keamanan pihak luar itu
sendiri yang lebih lemah. Dari sana, para penyerang bergerak melalui jaringan
internal yang tidak dipisahkan secara memadai, atau di-<mark>segmentasi</mark>,
antara area bisnisnya dan sistem pembayarannya, dan memasang malware di kasir yang
menyalin data kartu dari memori pada saat setiap transaksi — teknik yang disebut
<mark>RAM scraping</mark>. Alat pemantauan Target sendiri telah menghasilkan
peringatan tentang malware itu; peringatan itu ditinjau dan tidak ditindaklanjuti
tepat waktu, detail yang diakui pimpinan Target dalam kesaksian.

```mermaid
flowchart LR
    A["Phishing email to a contractor employee"]
    B["Stolen vendor credentials"]
    C["Access through the vendor side door"]
    D["Movement across an unsegmented network"]
    E["Malware on the tills: card data copied"]
    F["Data staged and sent out"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

**Apa yang diubah bidang ini sesudahnya.** Target menjadi kasus buku teks untuk
<mark>risiko pihak ketiga</mark>: keamanan pemasok adalah bagian dari keamanan Anda,
karena akses mereka adalah bagian dari jaringan Anda. Akun vendor mulai menerima
pemeriksaan yang dulu dicadangkan untuk staf — otentikasi yang lebih kuat, akses
yang lebih sempit, tanggal kedaluwarsa. Pelanggaran itu juga mempercepat peralihan
AS ke kartu chip, yang membuat data kartu salinan jauh kurang berguna, dan mengajari
satu generasi eksekutif bahwa peringatan yang tidak ditindaklanjuti siapa pun
bukanlah pertahanan: sistem pemantauan hanya sebaik proses manusia yang berdiri di
belakangnya.

> [!TIP] Perhatikan bentuk rantainya, karena ia berulang di mana-mana dalam insiden
> modern: titik lemah *orang lain*, lalu jaringan internal *Anda* yang datar, lalu
> sistem yang berharga, lalu jalan keluar yang diam-diam. Pertahanan bekerja dengan
> memutus satu mata rantai saja — dan segmentasi, sekadar memagari sistem pembayaran
> dari jaringan penagihan, akan memutus yang satu ini.

## 2014: Sony Pictures — perusakan ditambah penghinaan

> **Ide besar:** Serangan Sony memasangkan pencurian data dengan perusakan
> terang-terangan dan strategi kebocoran publik — menunjukkan bahwa penyerang
> mungkin ingin menghukum dan mempermalukan, bukan sekadar mencuri.

**Apa yang terjadi.** Pada 24 November 2014, karyawan Sony Pictures Entertainment
tiba dan menemukan komputer mereka menampilkan gambar tengkorak dan ancaman dari
kelompok yang menyebut dirinya "Guardians of Peace." Para penyerang telah
menyebarkan malware <mark>wiper</mark> yang menghancurkan data di komputer dan
server, melumpuhkan operasi studio selama berminggu-minggu. Secara paralel, materi
internal dalam jumlah yang sangat besar dibocorkan ke publik secara bertahap — film
yang belum dirilis, email para eksekutif, data gaji, informasi pribadi karyawan.
Para penyerang menuntut Sony membatalkan *The Interview*, komedi yang menggambarkan
pembunuhan pemimpin Korea Utara; ancaman terhadap bioskop membuat jaringan besar
menarik film itu, dan Sony awalnya membatalkan rilis luasnya sebelum
mendistribusikannya secara daring dan dalam penayangan terbatas.

**Bagaimana cara kerjanya, dengan kata-kata biasa.** Jalur masuk teknis yang utuh
tidak pernah diterbitkan dalam detail lengkap yang disepakati — dan bab ini
menyatakannya dengan jelas, karena berpura-pura sebaliknya akan melanggar aturannya
sendiri. Yang didukung catatan publik: para penyerang menghabiskan waktu yang
signifikan di dalam jaringan sebelum menyerang, mengumpulkan dan mengeluarkan data
dalam volume besar, lalu memicu malware perusak di seluruh jaringan pada saat yang
dipilih. Pada 2018 pemerintah AS membuka pengaduan pidana yang menamai programmer
Korea Utara, Park Jin Hyok, yang menjelaskan tumpang tindih perkakas dengan operasi
lain yang diatribusikan kepada aktor yang sama. Perusakan itu adalah intinya sama
seperti pencuriannya: sistem pada jaringan yang sama terkena secara luas, dan itulah
mengapa pemulihannya memakan waktu berminggu-minggu, bukan berjam-jam.

**Apa yang diubah bidang ini sesudahnya.** Sony mengajari organisasi untuk
merencanakan penyerang yang tujuannya adalah kerusakan dan pemaksaan, bukan
pencurian diam-diam — kategori yang kini disebut <mark>serangan perusak</mark>. Ia
membuat eksekutif di mana-mana menghadapi jenis keterbukaan baru: bukan hanya data
pelanggan, tetapi korespondensi mereka sendiri, yang ditulis dengan asumsi tidak
akan pernah menjadi publik. Dan ia mendorong <mark>cadangan luring</mark> (offline
backups) — salinan data yang tidak dapat dijangkau dan dihancurkan penyerang di
dalam jaringan — dari praktik baik menuju praktik yang tidak dapat ditawar.

Tentang atribusi: FBI menyatakan secara publik pada 19 Desember 2014 bahwa
pemerintah Korea Utara bertanggung jawab atas serangan itu, dan pemerintah AS
kemudian mempertahankan dan memperluas atribusi itu, termasuk sanksi dan dakwaan
2018 yang dijelaskan di atas. Korea Utara menyangkal keterlibatan. Bab ini
melaporkan atribusi itu sebagaimana adanya — atribusi formal dan publik oleh
pemerintah AS, yang dibantah oleh negara yang dituduh.

> [!NOTE] Sony adalah contoh paling jelas di bab ini tentang mengapa catatan
> atribusi di bagian atas penting. Bukti yang dijelaskan FBI secara publik mencakup
> tumpang tindih perkakas dan infrastruktur; detail rahasianya, menurut sifatnya,
> tidak diterbitkan. Pembaca yang jujur memegang kedua kebenaran itu: atribusinya
> formal dan telah dipertahankan, dan bukti lengkap di belakangnya tidak dapat
> diperiksa publik.

## 2017: WannaCry — worm, patch, dan domain yang beruntung

> **Ide besar:** WannaCry menyebar melalui celah yang telah di-patch dua bulan
> sebelumnya, melumpuhkan rumah sakit di antara ratusan ribu mesin — dan dihentikan
> oleh tebakan sepuluh dolar seorang peneliti.

**Apa yang terjadi.** Pada 12 Mei 2017, sebuah ransomware — malware yang
mengenkripsi file korban dan menuntut pembayaran untuk kuncinya — mulai menyebar ke
seluruh dunia dengan kecepatan worm. Dalam satu hari ia telah mencapai, menurut
perkiraan kontemporer Europol, lebih dari 200.000 komputer di sekitar 150 negara. Di
Britania Raya, National Health Service terkena dengan parah: rumah sakit mengalihkan
ambulans dan membatalkan janji temu. Penyebarannya melambat secara dramatis dalam
hitungan jam karena alasan yang nyaris kebetulan, yang diceritakan di bawah.
Perkiraan total kerugian berbeda secara luas — dari ratusan juta hingga beberapa
miliar dolar — dan ditandai di sini sebagai perkiraan.

**Bagaimana cara kerjanya, dengan kata-kata biasa.** Mesin WannaCry adalah
<mark>EternalBlue</mark>, eksploit untuk celah pada protokol berbagi file Windows,
SMB. Microsoft telah menambal celah itu pada Maret 2017, dalam buletin MS17-010 —
dua bulan sebelum wabah. Eksploit itu sendiri telah dicuri dari persediaan dan
diterbitkan oleh kelompok yang menyebut dirinya Shadow Brokers pada April 2017;
kepengarangan aslinya diatribusikan secara luas kepada National Security Agency AS,
atribusi yang dilaporkan oleh banyak media dan tidak pernah dikonfirmasi secara
formal oleh lembaga itu. Mesin yang telah menerapkan patch Maret kebal. Mesin yang
belum — termasuk banyak yang menjalankan versi Windows lama yang tidak didukung,
yang untuknya Microsoft mengambil langkah luar biasa menerbitkan patch darurat
selama wabah — terinfeksi secara otomatis, tanpa perlu klik, dan masing-masing
menjadi penyebar baru.

Penghentiannya adalah bagian yang terkenal. Peneliti keamanan Marcus Hutchins, yang
memeriksa malware itu, memperhatikan ia mencoba menghubungi domain internet panjang
yang tampak tidak masuk akal dan tidak ada — rupanya <mark>kill switch</mark> atau
pemeriksaan anti-analisis yang dibangun penulisnya. Hutchins mendaftarkan domain itu
dengan biaya sekitar sepuluh dolar. Begitu domain itu ada dan menjawab, malware itu
berhenti menyebar pada mesin yang baru terinfeksi. Satu pendaftaran yang didorong
rasa ingin tahu menumpulkan wabah berskala planet — meskipun mesin yang sudah
terenkripsi tetap terenkripsi, dan varian kemudian tanpa saklar itu muncul, dengan
dampak yang jauh lebih kecil.

```mermaid
flowchart TD
    A["March 2017: Microsoft patches the SMB flaw, MS17-010"]
    B["April 2017: the EternalBlue exploit is leaked publicly"]
    C["12 May 2017: WannaCry begins spreading as a worm"]
    D["Unpatched machines infected automatically"]
    E["Patched machines immune"]
    F["Hutchins registers the kill-switch domain"]
    G["New infections stop spreading"]
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    F --> G
```

**Apa yang diubah bidang ini sesudahnya.** WannaCry adalah pelajaran Slammer yang
diulang pada skala yang lebih besar dan dengan rumah sakit: patch-nya ada, patch-nya
berumur dua bulan, dan korbannya adalah yang belum di-patch dan yang tidak didukung.
Ia mendorong program patching darurat, mempercepat pemensiunan sistem usang, dan
memaksa argumen publik — yang belum selesai hingga hari ini — tentang pemerintah
yang menimbun eksploit: celah yang ditimbun, begitu bocor, menjadi keadaan darurat
semua orang. Pemerintah AS dan Inggris kemudian mengatribusikan WannaCry kepada
Korea Utara, secara publik, pada Desember 2017; dilaporkan di sini sebagai atribusi.

```diff
- If a flaw is patched by the vendor, the danger has passed
+ A patch protects only the machines that apply it — the unpatched remainder is the outbreak waiting to happen
```

## 2017: NotPetya — wiper yang memakai pakaian ransomware

> **Ide besar:** Enam minggu sesudah WannaCry, pembaruan yang diracuni dari program
> akuntansi Ukraina yang kecil melepaskan sesuatu yang tampak seperti ransomware
> tetapi dibangun hanya untuk menghancurkan — dan ia lolos dari negara targetnya
> dalam hitungan jam.

**Apa yang terjadi.** Pada 27 Juni 2017, organisasi di Ukraina mulai melaporkan
mesin yang melakukan booting ulang ke tuntutan tebusan. Sumbernya dilacak ke
mekanisme pembaruan <mark>M.E.Doc</mark>, perangkat lunak akuntansi yang digunakan
secara luas di Ukraina — server pembaruannya telah dikompromikan, dan pembaruan
rutin membawa malware itu ke ribuan organisasi sekaligus, melalui saluran yang
mereka percayai menurut desain. Dari Ukraina ia menyebar ke seluruh dunia dalam
hitungan jam, menggunakan beberapa metode sekaligus: eksploit EternalBlue yang sama
seperti WannaCry, ditambah perkakas yang mencuri kata sandi dari mesin yang
terinfeksi dan menggunakannya untuk menyebar secara sah melalui jaringan internal —
jauh lebih sulit dihentikan daripada WannaCry. Raksasa pelayaran Maersk, perusahaan
obat Merck, dan divisi TNT milik FedEx termasuk korban kolateral jauh di luar
Ukraina. Pemulihan Maersk — membangun ulang seluruh jaringannya dalam waktu sekitar
sepuluh hari — menjadi studi kasus tersendiri, yang terkenal dibantu oleh satu
domain controller di Ghana yang sedang luring selama serangan dan karenanya selamat
dengan salinan bersih direktori perusahaan.

**Bagaimana cara kerjanya, dengan kata-kata biasa.** Penemuan krusialnya, yang
dibuat peneliti dalam hitungan hari, adalah bahwa tuntutan tebusannya adalah kostum.
Ransomware biasa mengenkripsi file secara dapat dibalik: bayar, dan kuncinya dapat
memulihkannya. NotPetya merusak struktur startup mesin, dan enkripsinya diatur
sehingga "ID instalasi" yang ditampilkan — yang akan dikirim korban untuk
mendapatkan kuncinya — tidak memiliki hubungan yang dapat dipulihkan dengan kunci
sebenarnya. Dengan kata-kata biasa: *tidak ada jalan kembali, bahkan bagi para
penyerangnya.* Ia adalah <mark>wiper</mark> — perangkat lunak perusak — yang memakai
pakaian ransomware, entah untuk menyamarkan tujuannya, asal-usulnya, atau keduanya.
Gedung Putih kemudian memperkirakan total kerugian global lebih dari sepuluh miliar
dolar, menyebutnya serangan siber paling merusak hingga saat itu; perlakukan ia
sebagai perkiraan pemerintah, dikutip secara luas tetapi tidak diaudit.

**Apa yang diubah bidang ini sesudahnya.** NotPetya adalah insiden yang membuat
<mark>keamanan rantai pasok</mark> menjadi frasa tingkat dewan: pembaruan yang
dipercaya, dari vendor yang dipercaya, itu sendiri adalah permukaan serangan. Ia
juga mengubah cara penanggap memperlakukan ransomware yang tampak — pertanyaan
pertama kini adalah apakah pemulihan bahkan merupakan tujuan yang dibangun penyerang
— dan ia menetapkan ulang harga <mark>cadangan</mark> dan segmentasi jaringan di
seluruh dunia, karena jaringan Maersk yang datar membiarkan malware itu mencapai
segalanya, dan kelangsungannya bergantung pada satu salinan yang terawetkan secara
tidak sengaja. Pada Februari 2018, pemerintah Inggris dan AS secara publik
mengatribusikan NotPetya kepada militer Rusia; Rusia menyangkalnya. Dilaporkan di
sini, menurut aturan bab ini, sebagai atribusi.

> [!WARNING] Kostum itu penting bagi para pembela. Organisasi yang menghabiskan
> hari pertama NotPetya memperdebatkan apakah akan membayar tebusan sedang
> menyelesaikan masalah yang tidak ada — tidak ada pembayaran yang dapat memulihkan
> apa pun. Mengidentifikasi dengan benar jenis serangan yang sedang Anda alami
> bukanlah hal akademis; ia memutuskan ke mana upaya hari pertama pergi.

## 2020: SolarWinds — pembaruan yang dipercaya semua orang

> **Ide besar:** Para penyerang tidak membobol ribuan organisasi satu per satu;
> mereka membobol sistem build satu perusahaan, dan membiarkan pembaruan bertanda
> tangan perusahaan itu sendiri yang membawa mereka masuk.

**Apa yang terjadi.** Pada 13 Desember 2020, perusahaan keamanan FireEye (kini
bagian dari Mandiant dan Google Cloud) dan perusahaan perangkat lunak SolarWinds
mengungkapkan bahwa Orion — platform pemantauan jaringan SolarWinds yang digunakan
secara luas — telah mendistribusikan pembaruan berbahaya sejak setidaknya Maret
2020. Organisasi yang memasang pembaruan itu, sebagaimana praktik baik mengajarkan,
telah memasang pintu belakang tersembunyi bersamanya. SolarWinds melaporkan bahwa
hingga kira-kira 18.000 pelanggan telah mengunduh pembaruan yang dikompromikan itu.
Dari pijakan itu, para penyerang memilih jumlah target bernilai tinggi yang jauh
lebih kecil — lembaga pemerintah AS termasuk Treasury, Commerce, State, dan Homeland
Security, ditambah perusahaan teknologi dan keamanan, FireEye sendiri di antaranya —
dan mencuri informasi dengan diam-diam selama berbulan-bulan. FireEye menemukan
operasi itu saat menyelidiki pencurian perkakasnya sendiri; selain itu penyusupan
itu tidak terdeteksi.

**Bagaimana cara kerjanya, dengan kata-kata biasa.** Komprominya hidup di
<mark>sistem build</mark> — mesin yang merakit program dari kode sumbernya dan
mengemasnya untuk dirilis. Para penyerang menyisipkan kode berbahaya pada tahap itu,
sehingga pembaruan yang selesai adalah perangkat lunak SolarWinds yang asli, membawa
<mark>tanda tangan digital</mark> SolarWinds yang asli, cap kriptografis yang
diperiksa pelanggan untuk mengonfirmasi keaslian pembaruan. Capnya asli; paketnya
telah diracuni sebelum penandaan. Setelah terpasang, pintu belakang itu menunggu —
kira-kira dua minggu kesunyian yang disengaja — sebelum menghubungi pengendalinya
dengan cara yang dirancang menyerupai lalu lintas normal Orion itu sendiri, dan ia
memeriksa apakah ia berjalan di lingkungan pelanggan nyata atau laboratorium
peneliti, tetap diam dalam kasus yang terakhir. Setiap perilaku dipilih agar tampak
normal.

**Apa yang diubah bidang ini sesudahnya.** SolarWinds memindahkan perimeter
pertahanan ke dalam, ke jalur build itu sendiri: bagaimana kode dirakit, siapa dan
apa yang dapat menyentuh proses itu, dan bagaimana keluarannya diverifikasi menjadi
pertanyaan keamanan tingkat pertama, melahirkan kerangka kerja untuk integritas
<mark>rantai pasok perangkat lunak</mark> yang kini digunakan sebagai titik acuan
standar. Ia juga merendahkan pemeriksaan tanda tangan: tanda tangan yang sah
membuktikan *siapa yang mengirim* paket, bukan bahwa paket itu dibangun dengan aman.
Pada April 2021 pemerintah AS secara formal mengatribusikan operasi itu kepada dinas
intelijen luar negeri Rusia, SVR, dan Inggris menyatakan penilaian yang sama; Rusia
menyangkal keterlibatan. Atribusi, dilaporkan sebagaimana adanya.

> [!IMPORTANT] Para korban SolarWinds, pada umumnya, telah melakukan apa yang
> diperintahkan kepada mereka: mereka membeli perangkat lunak bereputasi, menjaganya
> tetap diperbarui, dan memeriksa tanda tangannya. Pelajarannya bukanlah bahwa
> memperbarui itu berbahaya — sembilan insiden lain di bab ini berargumen
> sebaliknya. Melainkan bahwa kepercayaan kepada pemasok harus *diverifikasi dan
> dibatasi*: pantau bahkan perangkat lunak yang dipercaya, batasi apa yang dapat
> dijangkaunya, dan perhatikan ketika ia berperilaku tidak biasa.

## 2021: Log4Shell — celah di dalam segalanya

> **Ide besar:** Satu celah di library pencatatan kecil, gratis, dan digunakan di
> mana-mana memaksa seluruh dunia menjawab pertanyaan yang tidak dapat dijawab
> sebagian besar: di mana, tepatnya, komponen ini berjalan di sistem kami?

**Apa yang terjadi.** Pada 9 Desember 2021, kerentanan pada <mark>Log4j</mark> —
library yang digunakan program Java untuk mencatat pesan log, yang disertakan dalam
porsi yang sangat besar dari perangkat lunak dunia — diungkapkan ke publik, dengan
kode eksploit yang berfungsi mengikuti dalam hitungan jam. Celah itu, yang
dikatalogkan sebagai <mark>CVE-2021-44228</mark> dan dengan cepat dinamai Log4Shell,
memungkinkan penyerang membuat aplikasi yang rentan menjalankan kode pilihan
penyerang, sering kali dengan metode paling sederhana yang dapat dibayangkan yang
dijelaskan di bawah. Lembaga AS CISA menyebutnya di antara kerentanan paling serius
dalam beberapa tahun terakhir; direkturnya menggambarkannya secara publik sebagai
salah satu yang paling parah yang pernah dilihatnya dalam kariernya. Pemindaian
internet untuk sistem yang rentan dimulai dalam hitungan jam, dan upaya eksploitasi
diamati hampir seketika, oleh penjahat dan aktor yang terhubung negara sekalipun,
menurut pelaporan vendor dan pemerintah. Patch menyusul dalam urutan yang cepat dan
membingungkan selama minggu-minggu berikutnya — perbaikan pertama terbukti tidak
lengkap, dan celah lanjutan ditemukan pada komponen yang sama.

**Bagaimana cara kerjanya, dengan kata-kata biasa.** Program mencatat apa yang
terjadi padanya: siapa yang masuk, apa yang diminta, apa yang salah. Log4j memiliki
fitur — yang dimaksudkan sebagai kemudahan — yang membiarkan pesan log mengandung
*instruksi pencarian*: alih-alih mencatat teks sebagai teks, library itu akan
mengambil sesuatu dari alamat yang disebutkan dalam pesan, menggunakan protokol
direktori bernama JNDI. Jadi penyerang hanya perlu membuat rangkaian tertentu
*tertulis ke dalam log* — dan hampir semua yang diketik pengguna tercatat di suatu
tempat: nama pengguna, istilah pencarian, pesan obrolan. Rangkaian itu menamai
server yang dikendalikan penyerang; library itu dengan patuh menghubunginya dan
memuat kode darinya, yang kemudian berjalan di dalam aplikasi dengan izin aplikasi
itu. Kengerian celah itu adalah kombinasi masukan yang sepele dan jangkauan total:
tanpa kata sandi, tanpa klik, hanya teks dalam bentuk yang tepat, yang dikirim ke
komponen yang tidak diingat siapa pun pernah memasangnya.

**Apa yang diubah bidang ini sesudahnya.** Pelajaran terdalam Log4Shell bukan
tentang Log4j. Melainkan tentang <mark>inventaris</mark>: sebagian besar organisasi
tidak dapat menjawab, selama berhari-hari, pertanyaan dasar di mana Log4j berjalan
di estate mereka sendiri, karena ia tiba bersarang di dalam produk lain, dibundel
oleh vendor, terkubur berlapis-lapis dalam <mark>dependensi</mark> — komponen yang
menjadi bahan bangunan sebuah program, yang sendirinya dibangun dari komponen lebih
lanjut. Insiden itu mengubah <mark>daftar bahan perangkat lunak</mark> —
<mark>SBOM</mark>, daftar bahan untuk perangkat lunak — dari ide kepatuhan yang
khusus menjadi kemampuan darurat yang tiba-tiba diinginkan semua orang, dan ia tetap
menjadi argumen yang berdiri bahwa Anda tidak dapat mempertahankan apa yang tidak
dapat Anda daftarkan.

> [!TIP] Celah itu dilaporkan kepada Apache Software Foundation oleh peneliti
> keamanan Alibaba, Chen Zhaojun, pada akhir November 2021, sebelum pengungkapan
> publik — jalur pengungkapan bertanggung jawab dari Bab 03, yang bekerja
> sebagaimana dirancang, bahkan jika remediasi dunia sesudahnya jauh dari teratur.

```diff
- A vulnerability matters in proportion to how famous the software containing it is
+ A vulnerability matters in proportion to how widely its component is embedded — including inside other people's products, invisibly
```

## Apa yang terus dipelajari ulang bidang ini

> **Ide besar:** Sepuluh insiden melintasi tiga puluh tiga tahun mengajarkan lima
> pelajaran, dan ringkasan jujur sejarah bidang ini adalah bahwa ia harus
> mempelajari ulang masing-masing pada skala yang lebih besar.

Letakkan kesepuluh kisah itu berdampingan dan lima pelajaran yang sama terus muncul,
memakai pakaian dekade yang berbeda.

**1. Patching adalah perlombaan, dan patch yang ada hanyalah awal.** Slammer
menggunakan celah yang di-patch enam bulan sebelumnya; WannaCry, yang di-patch dua
bulan sebelumnya. Dalam kedua kasus perbaikannya publik, gratis, dan tidak
diterapkan pada mesin yang jatuh. Respons bidang ini — tenggat patch, patching
darurat, memensiunkan yang tidak dapat di-patch — kini adalah doktrin, dan insiden
terus terjadi di mana pun doktrin itu tidak benar-benar dipraktikkan.

**2. Pihak ketiga berada di dalam tembok Anda.** Penyerang Target tiba dengan
kredensial kontraktor. NotPetya tiba di dalam pembaruan yang dipercaya. SolarWinds
tiba di dalam pembaruan yang dipercaya dengan tanda tangan asli. Tiga teknik, satu
bentuk: batas keamanan Anda bukanlah bagan organisasi Anda. Setiap akun, koneksi,
dan saluran pembaruan yang Anda berikan kepada pemasok adalah bagian dari permukaan
serangan Anda sendiri, dan harus dibatasi, dipantau, dan dapat kedaluwarsa.

**3. Anda tidak dapat mempertahankan inventaris yang tidak Anda miliki.** Korban
Slammer tidak tahu komponen yang rentan itu terpasang; korban Log4Shell tidak dapat
mengatakan di mana library yang rentan itu berjalan. Di antara insiden-insiden itu
terbentang delapan belas tahun bidang ini mengatakan kalimat yang sama: *ketahui apa
yang Anda jalankan.* Inventaris aset dan daftar bahan perangkat lunak tidak glamor,
dan mereka adalah perbedaan antara akhir pekan yang buruk dan akhir pekan yang
eksistensial.

**4. Cadangan adalah garis terakhir, dan hanya jika mereka selamat dari serangan.**
Pemulihan Sony memakan waktu berminggu-minggu karena perusakannya mencapai sistem
biasanya. Korban NotPetya belajar bahwa beberapa serangan dibangun untuk membuat
pemulihan mustahil, dan Maersk selamat berkat satu salinan yang terawetkan secara
tidak sengaja. Bentuk modern pelajarannya: cadangan harus <mark>luring</mark>
(offline) atau tidak dapat dijangkau dari jaringan yang dikendalikan penyerang, dan
diuji dengan benar-benar memulihkannya — bukan folder yang disiapkan seseorang
sekali lalu dilupakan.

**5. Atribusi adalah penilaian, dan kejujuran tentangnya adalah keterampilan
profesional.** Stuxnet dilaporkan, bukan dikonfirmasi. Sony diatribusikan secara
formal dan disangkal secara formal. SolarWinds diatribusikan oleh dua pemerintah
kepada dinas yang disebutkan namanya, dan disangkal oleh pemerintah dinas itu. Dalam
setiap kasus kebiasaan yang berguna adalah yang telah dimodelkan bab ini: sebutkan
siapa yang membuat klaim, catat bukti apa yang dijelaskan, dan jaga kata
*diatribusikan* melekat pada klaim itu. Kepastian yang ditampilkan tanpa bukti
bukanlah kekuatan; ia adalah petunjuk (tell).

> [!NOTE] Perhatikan apa yang *tidak* ada di daftar: "beli produk ini." Setiap dari
> lima pelajaran itu adalah praktik — hal yang dilakukan organisasi berulang kali —
> bukan hal yang dibelinya sekali. Itulah hal terdekat yang dimiliki bab ini dengan
> satu kalimat nasihat.

## Lebih dalam: membaca sejarah tanpa mengubahnya menjadi mitos

> **Ide besar:** Sejarah insiden membusuk menjadi legenda dengan cepat — angka
> bulat, jenius tunggal, kepastian total — dan pembaca yang cermat menjaga tanggal,
> perkiraan, dan atribusi tetap berlabel sebagaimana adanya.

Sepatah kata penutup tentang metode, karena suara Bab 03 Library ini berlaku untuk
sejarah persis seperti ia berlaku untuk laporan pengujian. Kisah-kisah di atas
adalah legenda pendiri bidang ini, dan legenda bergeser: peneliti tunggal yang
menyelamatkan internet (Hutchins memang mendaftarkan domain itu, sementara yang lain
menahan wabahnya secara paralel); angka kerugian bulat yang diulang hingga terdengar
terukur (tidak satu pun angka besar di sini yang diaudit); penyerang yang
diidentifikasi dengan kepastian ruang sidang (atribusi adalah penilaian, termasuk
yang kuat). Tidak satu pun pergeseran itu membuat kisah-kisahnya palsu. Ia
membuatnya *sejarah* — catatan yang dirangkai dari pelaporan, kesaksian, riset
vendor, dan pernyataan pemerintah, dengan kelengkapan yang bervariasi, yang dipegang
pembaca yang cermat pada tingkat keyakinan yang diperoleh setiap bagiannya.

Itulah mengapa bab ini memberi tanggal pada segala yang dapat diberi tanggal,
menandai perkiraannya, menyebutkan nama pengatribusinya, dan mengakui satu kasus —
jalur masuk Sony — di mana catatan publik tidak mendukung mekanisme yang lengkap.
Jika Anda menceritakan kembali kisah-kisah ini, ceritakan dengan cara itu. Menjaga
ingatan bidang ini tetap jujur, pada akhirnya, adalah disiplin bukti yang sama yang
diajarkan bab-bab batang: katakan apa yang Anda ketahui, katakan bagaimana Anda
mengetahuinya, dan katakan apa yang tidak Anda ketahui, dalam satu napas.

> [!TIP] Uji yang baik untuk setiap catatan insiden yang Anda temui di tempat lain:
> apakah ia memberikan tanggal? Apakah ia menyebutkan nama siapa yang
> mengatribusikan serangan itu, atau sekadar mengumumkan pelakunya? Apakah ia
> menyebut angka besarnya perkiraan? Tiga jawaban ya dan Anda mungkin sedang membaca
> pelaporan; kurang dari itu, legenda.

## Sumber & referensi

> **Ide besar:** Setiap insiden di bab ini bersandar pada sumber publik primer atau
> nyaris primer — pernyataan pemerintah, catatan pengadilan dan pengawasan, dan
> riset vendor yang mendokumentasikan setiap peristiwa — dan angka yang
> diperdebatkan ditandai di tempat bab ini menggunakannya.

- CERT/CC dan Carnegie Mellon University — sejarah institusional pendirian CERT
  Coordination Center sebagai respons terhadap worm Morris (1988):
  https://www.sei.cmu.edu/about/history-of-innovation/
- Microsoft Security Response Center — buletin MS02-039 (patch SQL Server, Juli
  2002) dan MS17-010 (patch SMB, Maret 2017):
  https://learn.microsoft.com/en-us/security-updates/
- Symantec Security Response — *W32.Stuxnet Dossier* (2011), analisis teknis publik
  yang terperinci tentang Stuxnet:
  https://docs.broadcom.com/doc/security-response-w32-stuxnet-dossier-11-en
- Krebs, B., *KrebsOnSecurity* — pelaporan tentang titik masuk kredensial vendor
  pada pelanggaran Target (2014): https://krebsonsecurity.com/tag/target-breach/
- US Senate Committee on Commerce, Science, and Transportation — *A "Kill Chain"
  Analysis of the 2013 Target Data Breach* (2014), catatan pengawasan insiden
  Target: https://www.commerce.senate.gov/
- FBI — pernyataan tentang penyelidikan Sony Pictures yang mengatribusikan serangan
  itu kepada Korea Utara (19 Desember 2014):
  https://www.fbi.gov/news/press-releases/update-on-sony-investigation
- US Department of Justice — pengaduan pidana terhadap Park Jin Hyok (dibuka 2018),
  yang mencakup perkakas Sony dan WannaCry:
  https://www.justice.gov/opa/pr/criminal-complaint-unsealed-charging-north-korean-programmer-park-jin-hyok-conspiracy-commit
- UK National Cyber Security Centre — penilaian dampak WannaCry pada NHS dan
  atribusi Korea Utara (2017): https://www.ncsc.gov.uk/
- UK Government — pernyataan yang mengatribusikan NotPetya kepada militer Rusia (15
  Februari 2018), dengan pernyataan Gedung Putih pada tanggal yang sama:
  https://www.gov.uk/government/news/foreign-office-minister-condemns-russia-for-notpetya-attacks
- FireEye (Mandiant) — *Highly Evasive Attacker Leverages SolarWinds Supply Chain
  to Compromise Multiple Global Victims* (Desember 2020), pengungkapan yang membuka
  kasus SolarWinds:
  https://cloud.google.com/blog/topics/threat-intelligence/unauthorized-access-orion-software-platform-exploited/
- CISA — Emergency Directive 21-01 dan Alert AA21-008A tentang kompromi
  SolarWinds/rantai pasok:
  https://www.cisa.gov/news-events/cybersecurity-advisories/aa21-008a
- US Government — pernyataan dan lembar fakta yang mengatribusikan operasi
  SolarWinds kepada SVR Rusia (15 April 2021):
  https://www.gov.uk/government/news/uk-and-us-expose-global-spying-campaign
- CISA — Alert AA21-356A dan advisori gabungan tentang Log4Shell (CVE-2021-44228),
  Desember 2021: https://www.cisa.gov/news-events/cybersecurity-advisories/aa21-356a
- Apache Software Foundation — advisori keamanan Log4j, termasuk CVE-2021-44228 dan
  perbaikan lanjutannya: https://logging.apache.org/log4j/2.x/security.html

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
