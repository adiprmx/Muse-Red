# Bagaimana Profesi-Profesi Itu Terpisah: Dari Phreak dan Penghobi hingga Tim Merah, Biru, dan Ungu

*Anda di sini: Library ▸ Sejarah — naik ke [indeks sayap
Sejarah](README.id.md) · kembali ke [pintu depan Library](../README.id.md)*

**Tingkat:** <kbd>Mulai dari sini</kbd> — ditulis untuk pembaca tanpa latar belakang keamanan sama sekali.

```mermaid
flowchart LR
    A["Library"]
    B["Sayap Sejarah"]
    C["Bagaimana Profesi-Profesi Itu Terpisah"]
    A --> B
    B --> C
```

Hari ini, pekerjaan keamanan tiba sudah terpilah ke dalam profesi-profesi
berwarna. Tim merah menyerang, dengan izin, agar kelemahan ditemukan oleh
kawan terlebih dahulu. Tim biru bertahan: mereka mengawasi, mendeteksi, dan
merespons. Tim ungu ada untuk membuat dua yang pertama bekerja sebagai satu
kesatuan. Iklan lowongan, jalur konferensi, dan seluruh
perusahaan diorganisasikan di sekitar warna-warna itu, dan mudah untuk mengira
profesi-profesi itu selalu ada, dirancang sejak awal oleh seseorang yang masuk
akal.

Padahal tidak. Setiap profesi itu adalah sebuah reaksi — terhadap sebuah
insiden, sebuah perdebatan, sebuah undang-undang, atau sebuah alat — dan
orang-orang yang mengisinya semua minum dari sumur yang sama: para phreak yang
menjelajahi jaringan telepon, para penghobi yang menjelajahi komputer awal,
dan para administrator yang menjelajahi mesin mereka sendiri sedikit terlalu
jauh. Bab ini menyampaikan kisah itu secara berurutan, dengan tanggal, dan
dengan sumber yang disebutkan di akhir agar Anda dapat memeriksa setiap
tanggal sendiri. Ia mengajarkan dari mana orang-orang yang mempraktikkan
teknik-teknik itu berasal — karena Anda tidak dapat memahami apa itu tim merah
sebelum tahu mengapa tidak ada yang membutuhkannya pada 1985, dan semua orang
membutuhkannya pada 2005.

**Sebelum Anda mulai:** Bacalah batang terlebih dahulu jika bisa.
Bab 00, [Tentang Library Ini](../00-about-this-library.id.md),
menjelaskan apa keseluruhan koleksi ini, dan bab 03,
[Bagaimana Pekerjaan Keamanan Dibingkai](../03-foundations-how-security-work-is-framed.id.md),
mengajarkan bingkai tempat bab ini berakhir: izin,
<mark>otorisasi</mark>, ruang lingkup, dan pelaporan yang jujur. Tidak
ada hal lain yang diasumsikan. Setiap kata teknis di bab ini
dijelaskan dengan kata-kata biasa saat pertama kali muncul, dan
setiap tanggal adalah tanggal yang dapat Anda verifikasi terhadap
sumber-sumber yang tercantum di akhir.

**Ke mana arah selanjutnya:** Maju, menuju keturunan hidup dari kisah ini.
Profesi biru yang disaksikan bab ini kelahirannya kini tinggal di [cabang
Operasi Keamanan](../security-operations/README.id.md), dan profesi ungu —
yang masih termuda — ada di peta rencana pembangunan [pintu depan
Library](../README.id.md), di bawah cabang purple-team.

> [!NOTE]
> **Sekilas:** Satu kumpulan orang yang ingin tahu — phreak, penghobi, administrator — terpisah menjadi profesi-profesi selama sekitar empat puluh tahun.
> Perpisahan itu digerakkan oleh peristiwa, bukan oleh rancangan: worm Morris 1988 menciptakan pertahanan yang terorganisasi (CERT/CC), rilis SATAN 1995 memaksa perdebatan tentang alat penyerang ke ruang terbuka, Snort (1998) memberi para pembela keahlian mereka sendiri, tahun 2000-an membangun SOC dan era kepatuhan di sekitar mereka, MITRE ATT&CK (dimulai 2013) memberi kedua pihak satu kosakata, dan purple teaming (dinamai pada tahun 2010-an) dengan sengaja menggabungkan kembali apa yang telah terpisah.
> Di bawah setiap langkah itu duduk garis yang sama yang diajarkan Library ini di bab batang 03: keahliannya tidak pernah berpindah pihak — otorisasi yang melakukannya.

> [!NOTE]
> **Bagaimana tanggal dan atribusi ditangani di sayap ini:**
> Sejarah adalah tempat sebuah library pengajaran paling mudah
> berbohong secara tidak sengaja, jadi sayap ini mengikuti satu
> aturan: setiap klaim bertanggal di bab ini berpijak pada sumber
> yang tercantum di bawah Sumber & referensi, dan Anda diundang
> untuk memeriksanya. Di tempat catatannya sungguh kabur — istilah
> yang penciptanya diperselisihkan, angka yang sejak awal hanya
> perkiraan — bab ini menyatakannya secara terbuka, di dalam
> teks, alih-alih mencetak tanggal yang meyakinkan tetapi tidak
> dapat dipertahankan. Tanggal yang akan Anda temui di banyak
> penceritaan ulang tetapi tidak dapat ditelusuri ke sumber yang
> kokoh ditandai persis sebagai itu. Jika pembaca di masa depan
> menemukan sumber yang lebih baik, bab ini harus berubah; untuk
> itulah sumber ada.

## Seluruh perjalanan, dalam satu gambar

> **Ide besar:** Bacalah linimasanya terlebih dahulu dan profesi-profesi itu berhenti tampak dirancang — masing-masing terlihat jelas sebagai reaksi terhadap momen tepat sebelumnya.

Sebelum detailnya, seluruh perjalanan di satu halaman. Perhatikan bentuknya:
mula-mula hanya ada para penjelajah. Lalu sesuatu rusak cukup parah sehingga
pertahanan harus mengorganisasikan dirinya. Lalu perdebatan tentang alat tiba,
lalu pertahanan memperoleh instrumennya sendiri, lalu pengawasan menjadi
sebuah ruangan dan jadwal giliran, lalu kedua pihak akhirnya memperoleh kamus
yang sama, dan hanya di paling akhir ada yang terpikir menggabungkan kembali
kedua profesi itu dengan sengaja.

```mermaid
flowchart LR
    A["1970an dan 1980an - phreak dan penghobi"]
    B["1988 - worm Morris dan CERT CC"]
    C["1990an - tim harimau, SATAN, firewall"]
    D["1998 - Snort dan era IDS"]
    E["2000an - era SOC dan kepatuhan"]
    F["2013 - satu kosakata bersama"]
    G["2010an - purple teaming dinamai"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Dan inilah perjalanan yang sama sebagai tabel tengara bertanggal. Setiap baris
tabel ini diperluas di bagian-bagian berikutnya, dan setiap tanggal di
dalamnya diemban oleh sumber-sumber di akhir bab.

| Tahun | Apa yang terjadi | Mengapa itu penting |
|---|---|---|
| 1971 | Sebuah artikel *Esquire*, "Secrets of the Little Blue Box," membawa phone phreaking ke khalayak massal | Menjelajahi sebuah jaringan menjadi subkultur publik, bukan hobi privat |
| 1984 | *2600: The Hacker Quarterly* didirikan | Komunitas penjelajah memperoleh tempat pertemuan permanen dalam bentuk cetak |
| 1988 | Worm Morris menyebar melintasi internet awal (2 November); DARPA mendirikan CERT/CC di Carnegie Mellon pada bulan yang sama | Pertahanan menjadi institusi yang terorganisasi dan didanai |
| 1994 | Check Point merilis FireWall-1 | Firewall menjadi produk komersial standar |
| 1995 | SATAN dirilis (5 April); Netscape mengumumkan Bugs Bounty pada tahun yang sama | Perdebatan alat dwiguana menjadi publik; menemukan celah menjadi sesuatu yang dibayar perusahaan kepada orang asing |
| 1998 | Martin Roesch merilis Snort | Para pembela memperoleh instrumen terbuka mereka sendiri untuk membangun keahlian |
| 2001 | Roesch mendirikan Sourcefire di sekitar Snort | Deteksi kini juga menjadi sebuah bisnis |
| 2002 | Undang-Undang Sarbanes-Oxley menjadi hukum AS | Kegagalan keamanan menjadi masalah tingkat direksi yang diaudit |
| 2004 | PCI DSS 1.0 diterbitkan (Desember) | Organisasi yang menangani kartu harus memenuhi persyaratan keamanan tertulis |
| 2005 | Analis Gartner dikreditkan menciptakan istilah SIEM | Alat sentral SOC memperoleh nama abadinya |
| 2012 | HackerOne didirikan | Bug bounty menjadi profesi platform yang dapat dimasuki siapa pun |
| 2013 | MITRE memulai pekerjaan yang menjadi ATT&CK | Serangan dan pertahanan mulai berbagi satu kosakata |
| 2015 | ATT&CK dirilis ke publik | Kosakata bersama itu menjadi tersedia untuk semua orang |
| 2010-an | "Purple team" beredar sebagai nama untuk pekerjaan merah-biru yang digabungkan dengan sengaja | Perpisahan itu dijawab dengan penggabungan yang dirancang |

Satu kehati-hatian tentang tabel ini sebelum Anda bersandar padanya: linimasa
membuat sejarah tampak lebih rapi daripada kenyataannya. Profesi-profesi ini
tumpang tindih, berdebat, dan saling meminjam di sepanjang jalan, dan beberapa
baris — penciptaan istilah SIEM, nama ungu — adalah atribusi yang diulang
bidang ini dengan lebih yakin daripada yang didukung catatan yang bertahan.
Bagian-bagian di bawah menandai setiap kasus itu di tempat ia terjadi.

## Sebelum ada profesi: para phreak dan penghobi

> **Ide besar:** Komunitas keamanan pertama sama sekali bukan sebuah profesi — ia adalah orang-orang yang menjelajahi jaringan telepon dan komputer-komputer awal karena sistemnya ada di sana dan tidak ada yang melarang mereka melihat.

Mulailah dengan jaringan telepon, karena di situlah budayanya bermula. Pada
1960-an dan 1970-an sistem telepon adalah mesin terbesar di Bumi: jaringan
sakelar yang membentang lintas benua dan saling berbicara menggunakan nada —
bunyi bip yang dikirim melalui kabel yang sama dengan suara. Panggilan jarak
jauh itu mahal, dan sinyal kendali jaringan itu sendiri, bagi telinga yang
ingin tahu, hanyalah bunyi yang dapat ditiru.

<mark>Phreaking</mark> — phone phreaking, kata yang dibangun dari "phone"
dan "freak" — adalah penjelajahan sistem itu: mempelajari
nada-nadanya, peruteannya, sudut-sudutnya yang tidak
terdokumentasi, dan ya, sering kali menggunakan pengetahuan itu
untuk melakukan panggilan tanpa membayar. Para phreak membangun
atau meniru perangkat yang disebut blue box yang menghasilkan
nada kendali jaringan. Publik yang lebih
luas bertemu subkultur ini pada Oktober 1971, ketika majalah
*Esquire* menerbitkan artikel Ron Rosenbaum "Secrets of the Little
Blue Box," yang menggambarkan para phreak — di antaranya sosok
yang dikenal sebagai Captain Crunch, yang kemudian diidentifikasi
sebagai John Draper — kepada pembaca massal. Detail terkenal dari
dunia itu, peluit mainan dari kotak sereal yang kebetulan
menghasilkan nada kunci jaringan, adalah kisah yang disampaikan
Draper sendiri dan pelaporan sezamannya.

Sementara itu, di kampus-kampus universitas, budaya paralel
terbentuk di sekitar komputer, dan ia memiliki kata untuk dirinya
sendiri. Seorang <mark>hacker</mark>, dalam makna aslinya itu, bukanlah
penjahat dan bahkan belum tentu orang keamanan: ia adalah
seseorang yang menjelajahi sebuah sistem dengan riang dan
mendalam, yang menghargai pemahaman tentang cara kerja sesuatu
di atas penggunaannya sebagaimana dimaksudkan, dan yang membagikan
apa yang ia temukan. Kata itu membawa kebanggaan. Sepanjang
1980-an kedua budaya — phreak dan penghobi komputer — melebur
menjadi satu kancah yang longgar: bulletin board system (komputer
yang Anda hubungi lewat telepon, untuk meninggalkan pesan dan file
bagi penelpon lain), pertemuan, dan majalah.
*2600: The Hacker Quarterly*, didirikan pada 1984, memberi kancah
itu rumah cetak yang awet hingga kini.

Pegang dua fakta dari era ini, karena sisa bab ini adalah apa yang terjadi
pada keduanya. Pertama: keahlian itu lahir sebagai penjelajahan — memahami
sebuah sistem lebih baik daripada operatornya adalah keseluruhan maksudnya,
dan ia adalah permainan sebelum menjadi apa pun. Kedua: belum ada garis, sama
sekali. Tidak ada yang telah menemukan pekerjaan melakukan hal ini dengan
izin, karena hampir tidak ada yang membayangkan melakukannya sebagai
pekerjaan. Hukumnya, profesinya, dan garisnya sendiri semua harus ditemukan
belakangan — kebanyakan dalam reaksi terhadap hal-hal yang berjalan keliru.

```diff
- Hacker sejak dulu adalah penjahat
+ Keahlian yang sama, terpisah oleh otorisasi — penjelajahan datang lebih dulu, garisnya digambar belakangan
```

> [!TIP]
> Ketika Anda menemui kata "hacker" di bab ini, bacalah dalam
> makna zamannya. Pada 1970-an dan 1980-an ia kebanyakan menamai
> penjelajah di atas. Makna kriminalnya mengambil alih
> surat kabar belakangan, dan perdebatan tentang makna mana yang
> seharusnya diemban kata itu tidak pernah sepenuhnya berakhir —
> satu alasan Library ini lebih menyukai kata-kata yang tepat:
> penyerang, penguji, pembela, peneliti.

## 1988: worm Morris, dan pertahanan menjadi sebuah institusi

> **Ide besar:** Worm Morris tidak hanya merusak mesin — ia membuktikan bahwa internet yang tidak terorganisasi tidak memiliki siapa pun yang pekerjaannya adalah merespons, dan dalam hitungan minggu, merespons menjadi pekerjaan seseorang.

Pada 2 November 1988, sebuah program dilepas ke internet awal dari
sebuah komputer di Massachusetts Institute of Technology.
Penulisnya adalah Robert Tappan Morris, mahasiswa pascasarjana di
Cornell University. Program itu adalah sebuah <mark>worm</mark>: perangkat
lunak yang menyalin dirinya dari mesin ke mesin melintasi sebuah
jaringan, tanpa memerlukan manusia untuk membawanya. Morris
kemudian mengatakan ia bermaksud mengukur ukuran internet. Apa
pun niatnya, worm itu menyebar jauh lebih cepat daripada yang
dimaksudkan — cacat dalam logika pembatasan dirinya berarti
mesin-mesin terinfeksi ulang lagi dan lagi hingga berhenti
bergerak di bawah bebannya sendiri.

Seberapa besar internet yang dihentikannya? Perkiraan sezaman paling sering
menempatkan angkanya di sekitar 6.000 mesin — pada orde sepersepuluh internet
sebagaimana ia ada saat itu. Perlakukan angka itu sebagaimana sayap ini
memperlakukan semua angka semacam itu: sebagai perkiraan yang didukung catatan
sezaman, bukan sebagai fakta hasil hitungan. Morris menjadi orang pertama
yang dihukum di bawah Computer Fraud and Abuse Act AS tahun 1986, menerima
masa percobaan, layanan masyarakat, dan denda.

Konsekuensi abadinya bersifat institusional. Pada hari-hari
setelah worm itu, menjadi jelas bahwa ketika sesuatu berjalan
keliru di seluruh jaringan, tidak ada yang dapat dihubungi: tidak
ada titik koordinasi, tidak ada tim siaga, tidak ada gambaran
bersama tentang insidennya. DARPA — badan pendanaan riset AS yang
telah mendanai sebagian besar internet awal — bergerak dalam bulan
yang sama. Pada November 1988 ia mendirikan Computer Emergency
Response Team Coordination Center, <mark>CERT/CC</mark>, di Software
Engineering Institute, Carnegie Mellon University, di Pittsburgh.
Pekerjaan CERT/CC persis adalah potongan yang hilang itu: menerima
laporan insiden, mengoordinasikan respons lintas organisasi,
mempelajari cara serangan bekerja, dan memberi tahu dunia apa
yang dipelajarinya.

Pendirian itu lebih penting daripada worm itu sendiri. Sebelum November 1988,
"pertahanan" adalah sesuatu yang dilakukan setiap administrator sistem
sendirian, di mesinnya sendiri, sebagai tugas sampingan. Sesudahnya,
pertahanan memiliki institusi, baris anggaran, nomor telepon, dan awal dari
sebuah profesi. Perpisahan besar pertama di bidang ini bukanlah antara
penyerang dan pembela sebagai manusia — ia adalah antara era ketika merespons
bukan pekerjaan siapa pun dan era ketika ia menjadi pekerjaan seseorang.
Hampir segala hal di profesi biru menurun, secara organisasional, dari
November itu.

> [!IMPORTANT]
> Pola yang ditetapkan pada 1988 berulang di sisa bab ini:
> peristiwa yang merusak terjadi, responsnya menyingkap institusi
> yang hilang, dan institusi itu menjadi sebuah profesi.
> Perhatikan polanya — SOC, platform bounty, dan tim ungu semua
> tiba dengan cara yang sama.

## Tim harimau: frasa militer yang berpindah pekerjaan

> **Ide besar:** Jauh sebelum "tim merah" menjadi jabatan, militer sudah membayar orang dalam tepercaya untuk mengalahkan pertahanan mereka sendiri — komputasi mewarisi praktik itu, beserta namanya, secara utuh.

Gagasan mempekerjakan orang Anda sendiri untuk menyerang Anda
tidak bermula dengan komputer. Militer telah lama menjalankan
latihan di mana satu kekuatan memerankan musuh, agar kekuatan
yang bertahan dapat menemukan — dalam latihan, dengan murah — apa
yang akan ditemukan musuh sungguhan dengan sungguh-sungguh.
Sebuah <mark>tim harimau</mark> (tiger team) adalah satu nama untuk versi
khusus dari hal ini: kelompok kecil tepercaya yang ditugasi
menguji keamanan sebuah sistem dengan benar-benar mencoba
mengalahkannya — menguji pagar, penjaga, prosedur, dan kunci di
instalasi militer dan pemerintah, dan melaporkan dengan tepat
bagaimana mereka masuk, atau dengan tepat mengapa mereka tidak
bisa.

Peringatan jujurnya, dalam gaya sayap ini: penggunaan pertama frasa itu secara
tepat sulit ditentukan. Ia beredar dalam konteks militer dan intelijen AS pada
dasawarsa-dasawarsa pertengahan abad kedua puluh. Yang terdokumentasi dengan
kokoh adalah migrasinya: pada saat keamanan komputer membutuhkan kata untuk
"orang kita sendiri, menyerang sistem kita sendiri, dengan sengaja dan dengan
izin," kata milik militer itu sudah menunggu, dan sepanjang 1980-an dan
1990-an tim pemerintah dan kontraktor yang menilai sistem komputer digambarkan
dalam cetakan sebagai tim harimau yang melakukan persis hal itu.

Migrasi itu membawa lebih dari sekadar nama. Ia membawa doktrin yang kalau
tidak demikian harus ditemukan komputasi dari nol:

- **Para penyerangnya adalah orang dalam berdasarkan pengaturan.** Kesetiaan
  mereka tidak dipertanyakan; misi mereka adalah perbaikan sistemnya.
- **Keberhasilan diukur dalam kebenaran, bukan dalam kemenangan.** Tim harimau
  yang berhasil masuk dan melaporkan dengan tepat bagaimana caranya telah
  melakukan pekerjaannya. Yang menampilkan kehebatan belum melakukannya.
- **Hasilnya adalah laporan kepada pemilik,** yang memutuskan apa yang
  diperbaiki. Tim itu tidak menilai dirinya sendiri.

Ketika, jauh belakangan, dunia korporat menetapkan penyebutan
orang-orang ini sebagai <mark>tim merah</mark> (red team) — meminjam
konvensi latihan militer di mana kekuatan kawan berwarna biru dan
kekuatan lawan berwarna merah — ia menamai ulang praktik ini,
bukan menemukannya. Ingatlah itu ketika warna-warna tiba dengan
kekuatan penuh di bawah: merah adalah pekerjaan jauh sebelum ia
menjadi warna.

> [!NOTE]
> Tentang asal-usul tim harimau: bab ini dengan sengaja tidak
> mencetak kalimat berbentuk "istilah itu diciptakan pada tahun X
> oleh orang Y," karena sumber-sumber yang bertahan tidak
> mendukungnya. Penceritaan ulang yang menawarkan penciptaan yang
> tepat biasanya saling mengulang satu sama lain. Migrasinya
> sendiri — penggunaan militer terlebih dahulu, penggunaan
> komputasi sesudahnya — adalah klaim yang didukung catatan, dan
> ia adalah satu-satunya klaim yang dibuat bagian ini.

## 1995: SATAN, dan perdebatan tentang alat penyerang

> **Ide besar:** SATAN adalah program pemeriksa jaringan yang sederhana, tetapi rilisnya pada April 1995 memaksa perdebatan terdalam bidang ini ke ruang publik: apakah alat yang menunjukkan kelemahannya kepada pemilik adalah perangkat perbaikan, atau perangkat pembobolan?

Pada awal 1990-an, jaringan telah tumbuh melampaui titik di mana administrator
dapat memeriksa setiap mesin dengan tangan. Yang diinginkan pemilik adalah
program yang akan menyusuri jaringan sebagaimana penyerang melakukannya —
menguji setiap mesin untuk kelemahan terkenal pada zamannya — dan menyerahkan
kembali daftar tentang apa yang harus diperbaiki. Yang berubah pada 1995
adalah bahwa dua tokoh yang dihormati membangun alat semacam itu dengan benar,
memberinya nama yang provokatif, dan memberikannya kepada semua orang.

Alat itu adalah SATAN, Security Administrator Tool for Analyzing Networks,
yang ditulis oleh Dan Farmer dan Wietse Venema dan dirilis pada 5 April 1995.
SATAN memeriksa mesin-mesin sebuah jaringan untuk katalog masalah yang dikenal
dan melaporkannya kepada pemilik dalam bentuk yang dapat ditindaklanjuti
pemilik. Secara rancangan, ia melakukan persis apa yang akan dilakukan
penyerang yang bersiap menyerang terlebih dahulu — karena memang itulah
maksudnya. Anda tidak dapat memperbaiki pintu-pintu yang akan dicoba penyerang
sebelum Anda mencobanya sendiri.

Reaksinya adalah alasan SATAN ada di bab ini. Sebagian pers dan
sebagian industri memperlakukan rilis itu sebagai mempersenjatai
setiap perusak di internet muda. Pelaporan sezaman mencatat
tekanan yang diberikan rilis itu pada posisi Farmer di
perusahaannya, Silicon Graphics. Administrator lain membela rilis
itu dengan alasan bahwa penyerang sudah memiliki alat semacam itu,
atau dapat menulisnya — satu-satunya orang yang secara andal
*tidak* memilikinya adalah para pembela yang menjadi tujuan
pembuatan SATAN. Perdebatan itu, pada 1995, baru sebagai
kontroversi publik. Ia sesungguhnya tidak pernah berakhir: ia
adalah perdebatan <mark>dwiguana</mark> (dual-use), pengakuan bahwa
pengetahuan sebuah alat keamanan memotong ke dua arah dan hanya
tangan serta izinnya yang berbeda.

Bagi profesi-profesi, signifikansinya adalah ini. SATAN membuat
"alat penyerang untuk pembela" menjadi posisi yang dapat dipegang,
dipertahankan, dan dibangun menjadi karier oleh seseorang — secara
terbuka, dengan namanya sendiri. Layanan memeriksa jaringan dengan
mensimulasikan penyerangnya, yang telah dipraktikkan tim harimau
secara diam-diam di dalam pemerintah, kini memiliki filosofi publik
dan alat unggulan yang gratis. <mark>Uji penetrasi</mark> (penetration
test) — latihan terotorisasi dan terlaporkan di mana penguji
menyerang sebuah sistem sebagaimana adversary sungguhan — dapat
tumbuh dari kebiasaan militer menjadi profesi sipil, dan dalam
dasawarsa setelah SATAN, ia benar-benar tumbuh.

> [!TIP]
> Anda akan menemui perdebatan SATAN lagi dalam busana modern
> kira-kira sekali setahun: sebuah pemindai, sebuah framework
> eksploitasi, sebuah rilis riset, masing-masing disambut oleh dua
> posisi yang sama dari 1995. Ketika itu terjadi, perhatikan bahwa
> kedua posisi itu sesungguhnya adalah klaim tentang garis
> otorisasi — siapa yang boleh memegang alatnya, terhadap sistem
> siapa, dengan izin siapa — dan itulah mengapa bab batang 03,
> bukan perdebatan alat mana pun, adalah tempat Library ini
> menyelesaikan persoalannya.

## Tahun 1990-an: firewall, dan pengujian menjadi layanan

> **Ide besar:** Dasawarsa yang menghubungkan perusahaan ke internet juga membuat keamanan dapat dibeli — mula-mula sebagai kotak yang menjaga pintu, lalu sebagai layanan yang menguji seluruh bangunan.

Internet komersial tiba pada 1990-an, dan bersamanya ketakutan
baru di tempat baru: ruang direksi. Perusahaan yang menghubungkan
jaringan internalnya ke internet publik, pada dasarnya, sedang
membangun pintu di dinding yang tidak pernah membutuhkannya, dan
kategori produk pertama yang dijual untuk menjaga pintu itu
adalah <mark>firewall</mark>: sistem yang ditempatkan di perbatasan yang
memeriksa lalu lintas yang melintasinya dan menegakkan aturan
tentang apa yang boleh lewat. Gagasan firewall telah beredar dalam
riset dan dalam gerbang komersial awal sejak akhir 1980-an, tetapi
produk yang menentukan kategori itu bagi pasar adalah FireWall-1
dari Check Point, yang dirilis pada 1994.

Namun firewall hanya menjaga perbatasan yang diberitahukan kepadanya. Ia tidak
mengatakan apa pun tentang kelemahan di balik perbatasan, dan tidak mengatakan
apakah aturannya sendiri benar. Celah itulah tempat produk
kedua tahun 1990-an tumbuh: pembobolan terotorisasi, yang dijual sebagai
layanan. Sepanjang pertengahan dasawarsa itu, konsultan keamanan dan lengan
keamanan firma besar mulai menawarkan uji penetrasi
secara komersial — pekerjaan tim harimau, yang diprodukkan: sebuah kontrak,
ruang lingkup yang ditetapkan, tim yang menyerang, laporan yang menilai apa
yang mereka temukan.

Dua konsekuensi yang senyap penting bagi kisah kita. Pertama, pelanggannya
berubah: pembeli pekerjaan keamanan semakin bukan sesama penjelajah melainkan
manajer dengan anggaran dan kekhawatiran — yang berarti pekerjaannya harus
dapat dijelaskan, terlingkup, dan dapat dilaporkan agar bertahan. Disiplin
pelaporan yang diperlakukan Library ini sebagai jantung keahlian itu, sebagian
besar, adalah penemuan komersial dasawarsa ini: pengujian yang Anda jual harus
berakhir dalam dokumen yang dapat ditindaklanjuti oleh nonspesialis. Kedua,
sisi pembela di rumah itu masih kebanyakan satu orang, bukan departemen:
administrator sistem, dengan firewall untuk dirawat. Pertahanan sebagai *tim
dengan instrumennya sendiri* membutuhkan satu penemuan lagi, dan ia tiba pada
1998.

```diff
- Pertahanan mengorganisasikan dirinya lebih dulu, dan penyerang mengikuti
+ Penyerangan terorganisasi lebih dulu — pertahanan membangun institusinya sebagai balasan, satu insiden demi satu insiden
```

## 1998: Snort, dan para pembela memperoleh keahlian mereka sendiri

> **Ide besar:** Snort memberi para pembela apa yang telah diberikan SATAN kepada para penguji — instrumen mereka sendiri — dan di sekitarnya tumbuhlah keahlian mengawasi dan menulis aturan yang menjadi pekerjaan harian tim biru.

Jika firewall adalah penjaga di pintu, <mark>sistem deteksi intrusi</mark>
(intrusion detection system, IDS) adalah pengawas koridornya:
sistem yang mengamati lalu lintas jaringan (atau aktivitas pada
sebuah mesin) dan membunyikan peringatan ketika ia melihat sesuatu
yang cocok dengan bentuk serangan atau melanggar aturan perilaku
normal. Gagasannya tidak baru pada 1998. Riset tentang deteksi
intrusi berjalan sepanjang 1980-an — laporan James Anderson tahun
1980 untuk Angkatan Udara AS membuat sketsa konsepnya, dan makalah
Dorothy Denning tahun 1987 memberinya model klasiknya. Sistem
pemerintah dan riset ada. Yang tidak dimiliki bidang ini adalah
instrumen yang dapat diperoleh, dijalankan, disesuaikan, dan
dipelajari oleh pembela biasa.

Pada 1998, Martin Roesch merilis Snort: sistem deteksi intrusi
sumber terbuka yang ringan, yang memeriksa lalu lintas jaringan
terhadap seperangkat aturan tertulis — <mark>signature</mark>, dalam kata
perdagangannya: deskripsi pola yang ditinggalkan serangan tertentu
dalam lalu lintas, yang dicocokkan dengan lalu lintas langsung.
Snort dapat dijalankan oleh administrator mana pun, aturan-
aturannya dapat dibaca dan ditulis oleh siapa pun, dan komunitas
terbentuk yang menulis, membagikan, dan memperdebatkan aturan-
aturan itu. Pada 2001 Roesch mendirikan Sourcefire, perusahaan
yang dibangun di sekitar Snort, memberi proyek terbuka itu ruang
mesin komersial; penulisan aturan oleh komunitas berlanjut di
sekitarnya.

Signifikansi profesionalnya mudah terlewat jika Anda hanya mengamati
teknologinya. Sebelum Snort, sisi penguji memiliki keahlian yang terlihat:
alatnya, tekniknya, narasi dramatis pembobolannya. Sisi pembela memiliki
administrasi. Snort — dan era IDS yang disimbolkannya — memberi pertahanan
keahlian dengan keterampilannya sendiri: memilih tempat mengawasi, menulis
signature yang cukup ketat untuk menangkap serangan tanpa menenggelamkan
pengawas dalam alarm palsu, membaca lalu lintas sebagaimana pelacak membaca
tanah. Satu generasi pembela mempelajari perdagangan mereka sebagai penulis
aturan dan pembaca lalu lintas.

> [!NOTE]
> Tanggal rilis Snort 1998 dan kepengarangan Roesch
> terdokumentasi dalam sejarah proyek itu sendiri dan dalam
> catatan perusahaan Sourcefire, keduanya tercantum di bawah.
> Klaim yang dibuat bagian ini untuk Snort adalah klaim tentang
> apa yang *disimbolkannya* — era IDS memiliki banyak sistem,
> komersial maupun riset — dan bab ini menandainya sebagai
> penafsiran, bukan sebagai tanggal.

## Tahun 2000-an: SOC, dan era kepatuhan

> **Ide besar:** Pada tahun 2000-an para pengawas memperoleh ruangan, jadwal giliran, dan majikan kedua — auditor — dan pertahanan menjadi fungsi organisasional dengan giliran jaga, antrean, dan hukum di belakangnya.

Kumpulkan para pengawas IDS dari bagian sebelumnya, kalikan mesin
yang mereka awasi dengan seluruh perusahaan, tambahkan setiap
sumber sinyal keamanan lain — firewall, server, catatan masuk,
antivirus — dan masalah skala muncul. Tidak ada administrator
tunggal yang dapat membaca sungai itu. Jawaban tahun 2000-an
bersifat organisasional: <mark>pusat operasi keamanan</mark> (security
operations center), SOC — tim khusus, yang bekerja bergiliran
sepanjang waktu, yang seluruh pekerjaannya adalah menerima
sinyal, memutuskan mana yang penting, merespons insiden yang
nyata, dan menyimpan catatan tertulisnya. SOC korporat adalah
bentuk pusat operasi yang telah dijalankan militer selama
dasawarsa, yang diawaki oleh profesi biru yang dilatih era IDS.

Instrumen sentral SOC juga memperoleh namanya pada periode ini.
Sebuah <mark>SIEM</mark> — security information and event management —
adalah sistem yang mengumpulkan log dari mana-mana,
mengorelasikannya (mencocokkan kegagalan masuk di sini dengan
koneksi aneh di sana), dan menyajikan kepada para pengawas
antrean peringatan yang layak mendapat perhatian mereka. Istilah
itu sendiri dikreditkan kepada analis Gartner Mark Nicolett dan
Amrit Williams, pada 2005 — atribusi yang diulang industri secara
konsisten, walaupun seperti banyak penciptaan istilah ia adalah
kredit, bukan paten; sayap ini mencatatnya sebagai atribusi
standar bidang ini alih-alih ucapan pertama yang dapat dibuktikan.

Namun yang sungguh membuat era SOC bukanlah perkakasnya. Ia
adalah <mark>kepatuhan</mark> (compliance): persyaratan keamanan tertulis,
yang dipaksakan dari luar tim keamanan, dengan audit dan sanksi
di belakangnya. Undang-Undang Sarbanes-Oxley 2002, yang disahkan
di Amerika Serikat setelah skandal akuntansi besar, membuat
integritas sistem keuangan menjadi kewajiban hukum pimpinan
perusahaan — dan komputer yang menyimpan angka-angkanya ikut
serta. Payment Card Industry Data Security Standard, PCI DSS 1.0,
yang diterbitkan pada Desember 2004 oleh merek-merek kartu,
mewajibkan setiap organisasi yang menangani kartu pembayaran
untuk memenuhi daftar persyaratan keamanan yang terperinci dan
membuktikannya dalam penilaian. Rezim lain mengikuti di sektor
dan negara lain. Dampaknya pada profesi-profesi itu sangat besar
dan ganda:

- **Pertahanan memperoleh anggaran dan jumlah personel.**
  Persyaratan dengan audit di belakangnya adalah argumen pendanaan
  paling andal yang pernah dimiliki tim keamanan. SOC berlipat
  ganda karena kepatuhan, sama besarnya dengan ketakutan, yang
  membayarnya.
- **Pengujian memperoleh kalender.** Persyaratan yang menuntut
  pengujian berkala mengubah uji penetrasi dari pembelian sesekali
  menjadi keterlibatan yang berulang — pekerjaan paling stabil
  profesi merah, sebagian, diciptakan oleh buku aturan profesi
  biru.
- **Warna-warnanya menetap.** Pada era latihan, audit, dan pusat
  operasi inilah <mark>tim biru</mark> (blue team) untuk para pembela dan
  tim merah untuk penyerang terotorisasi menjadi kosakata
  sehari-hari bidang ini, yang dipinjam dari konvensi latihan
  militer yang digambarkan sebelumnya: biru, kekuatan kawan;
  merah, kekuatan yang memerankan musuh.

```mermaid
graph TD
    A["Satu kumpulan keahlian - menjelajah, menguji, mengawasi"]
    A --> B["Penyerang terotorisasi - profesi merah"]
    A --> C["Pembela dan pengawas - profesi biru"]
    B --> D["Tim harimau, lalu layanan uji penetrasi"]
    C --> E["CERT CC, lalu keahlian IDS, lalu SOC"]
    D --> F["Kedua pihak melapor kepada pemilik yang sama"]
    E --> F
```

> [!IMPORTANT]
> Perhatikan apa yang dilakukan kepatuhan terhadap perpisahan
> itu: ia tidak menciptakan profesi-profesi itu, tetapi ia
> *mempekerjakan* mereka. Setelah awal 2000-an, merah dan biru
> bukan lagi sekadar deskripsi tentang apa yang dilakukan
> seseorang — mereka adalah baris anggaran, keluarga jabatan, dan
> temuan audit. Perpisahan yang bermula sebagai budaya mengakhiri
> dasawarsa itu sebagai bagan organisasi.

## 2013: ATT&CK memberi kedua pihak satu kosakata

> **Ide besar:** Adversary dan pembela telah menghabiskan dasawarsa menggambarkan pertarungan yang sama dengan kata-kata yang tidak cocok; MITRE ATT&CK, yang dimulai pada 2013, memberi seluruh bidang satu kosakata bersama yang publik tentang bagaimana serangan sungguhan berlangsung.

Pada 2010-an bidang ini memiliki masalah penerjemahan. Tim merah akan
melaporkan bahwa ia "memperoleh akses awal lewat phish, mengeksekusi muatan,
dan bertahan"; tim biru akan mencatat peringatan dalam kosakata perkakasnya
sendiri; manajer yang membaca keduanya tidak dapat dengan mudah mengatakan
apakah tim kedua bahkan akan *melihat* serangan tim pertama, karena kedua
catatan tentang peristiwa yang sama ditulis dalam bahasa yang berbeda.

Jawabannya datang dari MITRE, korporasi riset nirlaba yang juga
berdiri di balik beberapa referensi bersama lain bidang ini. Pada
2013, peneliti MITRE memulai pekerjaan pada basis pengetahuan
terstruktur tentang perilaku adversary: bukan daftar alat atau
malware, melainkan daftar *perilaku* — <mark>taktik</mark> yang coba
dicapai penyerang pada setiap tahap intrusi (masuk, bertahan,
menyebar, mengambil apa yang mereka cari) dan <mark>teknik</mark>,
cara-cara konkret yang telah diamati digunakan penyerang sungguhan
untuk mencapai setiap taktik dalam insiden nyata. Hasilnya,
<mark>ATT&CK</mark> — Adversarial Tactics, Techniques, and Common
Knowledge — dirilis ke publik pada 2015 dan telah dipelihara serta
diperluas secara terbuka sejak itu.

Bagi kisah bab ini, ATT&CK adalah momen ketika kedua profesi secara resmi
memperoleh peta bersama tentang wilayah yang mereka perebutkan:

- Tim merah dapat merencanakan emulasi dalam istilah ATT&CK: taktik ini,
  teknik ini, dalam urutan ini — latihan setia dari adversary bernama,
  alih-alih pembobolan improvisasi.
- Tim biru dapat memetakan cakupannya pada peta yang sama: untuk setiap
  teknik, akankah kami melihatnya? Celah kami berhenti menjadi kecurigaan dan
  menjadi sel kosong yang terlihat.
- Keduanya akhirnya dapat mengadakan percakapan tanpa penerjemahan: latihan
  dan pertahanan dinilai terhadap satu kisi, dan nilainya milik pemilik
  sistem, bukan milik tim mana pun.

> [!NOTE]
> Tentang tanggal ATT&CK: sejarah framework itu oleh MITRE
> sendiri menanggalkan awal pekerjaannya ke 2013 dan rilis publik
> pertamanya ke 2015. Penceritaan ulang yang memberi satu "tahun
> peluncuran" biasanya mengutip salah satunya. Bab ini mencetak
> keduanya, karena keduanya adalah jenis kebenaran yang penting di
> sini: 2013 adalah ketika kosakata bersama profesi-profesi itu
> bermula; 2015 adalah ketika semua orang lain dapat mulai
> menggunakannya.

## Bug bounty: sang penemu menjadi profesi yang dapat dimasuki siapa pun

> **Ide besar:** Bug bounty mengambil fakta tertua di bab ini — bahwa penjelajah terampil ada di mana-mana — dan membangun pintu masuk berdiri yang sah, yang melaluinya siapa pun dari mereka dapat dibayar untuk menemukan celah.

Setiap profesi sejauh ini dipekerjakan dengan cara biasa: gaji,
kontrak, konsultan. Tetapi budaya penjelajah tidak pernah muat
dengan rapi ke dalam pekerjaan. Penemu terampil ada jauh di luar
perusahaan yang sistemnya memerlukan penemuan, dan selama
sebagian besar kisah ini orang asing yang menemukan celah di
sistem Anda tidak memiliki cara yang bersih untuk memberi tahu
Anda, dan tentu saja tidak memiliki cara untuk dibayar.
<mark>Bug bounty</mark> mengubahnya: tawaran publik yang berdiri dari
pemilik sistem — temukan celah di sistem-sistem bernama ini,
laporkan kepada kami secara privat dan menurut aturan ini, dan
kami akan membayar Anda untuk laporan yang sah. Sang penemu tidak
memerlukan lamaran pekerjaan. Pintu masuknya adalah programnya
itu sendiri.

Gagasannya lebih tua daripada platformnya. Pada 1995 — tahun yang sama dengan
SATAN — Netscape, pembuat peramban web dominan, mengumumkan Bugs Bounty untuk
perangkat lunak Navigator-nya: imbalan uang tunai untuk pengguna yang
melaporkan bug keamanan yang signifikan. Ia adalah contoh yang paling sering
dikutip sebagai bug bounty modern pertama, dan kutipan itu adil: bentuknya —
undangan publik, produk bernama, laporan berbayar — sudah utuh.

Yang mengubah program yang terserak menjadi profesi adalah era
platform. HackerOne, didirikan pada 2012 oleh peneliti keamanan
yang berpengalaman dengan program di perusahaan teknologi besar,
membangun pasar yang berdiri: perusahaan menerbitkan program
dengan ruang lingkup dan aturan mereka; peneliti — siapa pun, di
mana pun, yang dapat menemukan celah nyata — melapor lewat
platform, yang menangani triase, komunikasi, dan pembayaran.
Bugcrowd, didirikan pada tahun yang sama, membangun pintu yang
serupa. Di sekitar platform tumbuhlah norma pendukung keahlian
itu, di atas segalanya <mark>pengungkapan terkoordinasi</mark> (coordinated
disclosure): sang penemu melapor secara privat terlebih dahulu,
pemilik memperoleh masa yang adil untuk memperbaiki celahnya, dan
publikasi mengikuti aturan yang disepakati.

Berdirilah mundur dan lihat apa yang dilakukan bounty terhadap peta bab ini.
Profesi-profesi itu telah terpisah menurut pemberi kerja dan menurut fungsi:
merah bergaji, biru bergaji, penguji dikontrak. Bounty menambahkan profesi
yang tidak ditentukan oleh keduanya — ditentukan murni oleh tindakan
menemukan, di bawah otorisasi yang diterbitkan, terbuka bagi perangai
penjelajah yang sama yang memulai seluruh kisah ini dengan blue box dan
bulletin board. Cucu-cicit para phreak kini dapat dibayar oleh pemilik sistem
yang mereka jelajahi. Kalimat itu tidak akan dapat dipahami pada 1975, dapat
diperdebatkan pada 1995, dan merupakan jalur karier hari ini.

> [!TIP]
> Bounty juga adalah bukti modern paling bersih dari argumen
> penutup bab ini. Orang yang sama, dengan keahlian yang sama,
> menemukan celah yang sama, adalah penjahat, pengganggu, atau
> profesional berbayar sepenuhnya tergantung pada apakah program
> yang diterbitkan mengotorisasi penemuan itu. Keahliannya tidak
> pernah bergerak. Garisnya yang bergerak.

## Tahun 2010-an: purple teaming, penggabungan yang disengaja

> **Ide besar:** Purple teaming adalah bidang ini yang menyadari sejarahnya sendiri — bahwa merah dan biru dulunya satu budaya, yang terpisah oleh peristiwa — dan dengan sengaja menggabungkan mereka kembali di dalam satu latihan yang direncanakan bersama.

Begitu merah dan biru ada sebagai profesi terpisah, modus kegagalan muncul
yang tidak dapat diperbaiki salah satunya sendirian. Tim merah akan
menjalankan latihannya, menyerahkan laporan yang menghancurkan, dan pergi; tim
biru, yang tidak tahu waktu atau metode latihan itu, akan membaca tentang
serangan yang mungkin tertangkap seandainya ada peringatan. Latihan yang sama
setahun kemudian akan menemukan banyak pintu yang sama terbuka. Setiap pihak
melakukan pekerjaannya sendiri dengan baik. *Sistem* dari kedua pekerjaan itu
yang gagal: pengetahuan dihasilkan di satu pihak dan kedaluwarsa sebelum
menjadi perbaikan di pihak lain.

<mark>Tim ungu</mark> (purple team) adalah jawaban yang dihasilkan tahun
2010-an. Dalam latihan ungu, merah dan biru merencanakan bersama
sejak awal: serangannya dipilih secara terbuka — sering kali
perilaku adversary tertentu yang diketahui, yang digambarkan
dalam kosakata bersama ATT&CK — dieksekusi dalam pandangan para
pembela, dijeda dan diputar ulang di tempat deteksi hampir
menyala, dan dinilai secara gabungan, teknik demi teknik, terhadap
pertanyaan yang sungguh dipedulikan pemilik: *jika serangan ini
datang sungguhan, apa yang akan kami lihat, apa yang akan kami
hentikan, dan seberapa cepat?* Ungu, dengan kata lain, bukanlah
profesi ketiga yang berdiri di samping dua lainnya. Ia adalah
cara bekerja yang memperlakukan kedua profesi sebagai satu tim
dengan dua spesialisasi — yang, menurut argumen bab ini, adalah
apa mereka sebelum sejarah menarik mereka terpisah.

```mermaid
flowchart LR
    A["Tim merah - menyerang, dengan izin"]
    B["Tim biru - mengawasi dan merespons"]
    C["Satu latihan, direncanakan bersama"]
    D["Deteksi diukur, celah diperbaiki, latihan diulang"]
    A --> C
    B --> C
    C --> D
    D --> C
```

```diff
- Tim ungu adalah tim ketiga yang Anda pekerjakan secara terpisah
+ Ungu adalah merah dan biru menjalankan satu latihan bersama — penggabungan pekerjaan, bukan silo baru
```

Satu kata kejujuran khas sayap ini tentang namanya. "Purple team" beredar
melintasi bidang ini pada awal hingga pertengahan 2010-an, dan esai-esai
penulis keamanan Daniel Miessler dari periode itu adalah di antara sumber yang
paling sering dikreditkan memopulerkan konsepnya. Tetapi metafora warnanya
mengikuti dengan begitu jelasnya dari merah-ditambah-biru sehingga beberapa
sudut bidang ini tiba padanya secara mandiri, dan satu pencipta tunggal yang
dapat dibuktikan kemungkinan tidak ada. Bab ini oleh karena itu menanggalkan
*peredaran konsepnya* ke tahun 2010-an dan menolak mencetak tanggal penciptaan
— bentuk jujur dari klaim yang buktinya adalah paduan suara alih-alih dokumen.

> [!NOTE]
> Penahanan itu disengaja, dan ia adalah metode sayap ini dalam
> bentuk mini. Di tempat bab ini dapat menamai pendiri, ia
> menamainya: Roesch dan Snort, Farmer dan Venema dan SATAN,
> Morris dan worm-nya. Di tempat catatannya adalah paduan suara —
> tim harimau, SIEM, ungu — bab ini mengatakan "paduan suara."
> Sejarah yang menilai kepastiannya sendiri lebih lambat ditulis
> dan lebih aman untuk dijadikan pijakan.

## Sebenarnya tentang apa perpisahan itu

> **Ide besar:** Profesi-profesi itu tidak pernah terpisah karena keahlian, bakat, atau watak — mereka terpisah karena sisi garis otorisasi mana tempat keahlian yang sama itu berdiri, dan setiap institusi di bab ini adalah mesin untuk menggambar garis itu.

Berakhirlah di tempat bab batang 03 bermula. Lihat kembali ke bawah
linimasanya dan perhatikan apa yang *tidak* ada di dalamnya: tidak ada
dasawarsa di mana penyerang adalah satu jenis manusia dan pembela jenis lain.
Para phreak menjadi, dalam berbagai cara, insinyur, konsultan, pendiri, dan
terdakwa. Tim harimau adalah pembela yang menyerang. SATAN adalah alat
administrator yang dibangun dari metode penyerang. Platform bounty
mempekerjakan perangai penjelajah atas nama pemilik. Di setiap langkah, tangan
dan keahliannya adalah tangan dan keahlian yang sama. Yang berubah, langkah
demi langkah, adalah struktur di sekitar mereka:

- **1988** memberi pertahanan sebuah institusi — seseorang yang pekerjaannya
  adalah respons itu.
- **1995** memberi perdebatan dwiguana bentuk publiknya — pengakuan bahwa alat
  itu netral dan tangan tidak.
- **1998** memberi pertahanan sebuah keahlian — mengawasi sebagai perdagangan
  terampil, bukan pikiran sesudahnya.
- **Tahun 2000-an** memberi kedua pihak pemberi kerja, anggaran, dan buku
  aturan — perpisahan itu menjadi bagan organisasi.
- **2013** memberi kedua pihak satu bahasa — perpisahan itu menjadi dapat
  dijembatani.
- **Tahun 2010-an** membangun jembatannya — ungu, penggabungan dengan sengaja.

Dan di bawah seluruh rangkaian itu, yang melakukan pekerjaan
sesungguhnya, adalah perbedaan tunggal yang diajarkan bab 03
sebagai bingkai seluruh pekerjaan keamanan: <mark>otorisasi</mark>.
Penjelajah tanpa izin, penguji dengan ruang lingkup yang
ditandatangani, pemburu bounty di dalam program yang diterbitkan,
tim harimau di dalam perintahnya — teknik di tangan mereka boleh
jadi identik, ketukan demi ketukan. Profesi tempat masing-masing
berada diputuskan sepenuhnya oleh sisi garis mana tempat izin
menempatkan mereka. Warna-warnanya baru. Garisnya adalah hal
tertua di bidang ini.

**Referensi lengkapnya:** Sejarah tidak memiliki padanan `Arsenal/`, jadi
"referensi lengkap" bab ini adalah keturunan hidupnya. Rumah modern profesi
biru adalah [indeks cabang Operasi
Keamanan](../security-operations/README.id.md); cabang terencana profesi
ungu dihitung dalam rencana pembangunan [pintu depan
Library](../README.id.md); dan bingkai tempat setiap profesi di bab ini
berdiri diajarkan secara utuh di [Bagaimana Pekerjaan Keamanan
Dibingkai](../03-foundations-how-security-work-is-framed.id.md).

> [!IMPORTANT]
> Jika Anda mengingat satu kalimat dari bab ini, jadikanlah
> kalimat yang menjadi dasar pembangunan seluruh Library ini:
> pengetahuan teknik itu netral; otorisasi tidak. Profesi-profesi
> itu terpisah di sepanjang garis itu, dan setiap praktisi jujur
> dalam sejarah ini — phreak, harimau, penguji, pengawas, penemu —
> ditentukan oleh berdirinya di sisi garis itu yang diizinkan.

## Sumber & referensi

> **Ide besar:** Setiap tanggal di bab ini berdiri di atas salah satu dari ini — periksalah; untuk itulah mereka dicantumkan.

- Carnegie Mellon University, Software Engineering Institute, *Sejarah
  CERT/CC* — pendirian CERT/CC oleh DARPA pada November 1988 di SEI, dan misi
  koordinasinya: https://www.sei.cmu.edu/about/divisions/cert-division/
- Eugene H. Spafford, *The Internet Worm Program: An Analysis* (Purdue, 1988)
  dan *The Internet Worm Incident* (1989) — catatan sezaman standar tentang
  worm Morris.
- Ron Rosenbaum, "Secrets of the Little Blue Box," *Esquire*, Oktober 1971 —
  phreaking dan John Draper, untuk khalayak massal.
- Dan Farmer dan Wietse Venema, *SATAN* — dokumentasi dan catatan rilis alat
  itu sendiri (5 April 1995), dan karya terbitan terdahulu para penulisnya
  tentang alat pemeriksa jaringan.
- Sourcefire dan proyek Snort, *Sejarah Snort dan dokumentasi proyek* — rilis
  Snort oleh Roesch pada 1998 dan pendirian Sourcefire pada 2001:
  https://www.snort.org/
- James P. Anderson, *Computer Security Threat Monitoring and Surveillance*
  (1980), dan Dorothy E. Denning, "An Intrusion-Detection Model," *IEEE
  Transactions on Software Engineering* (1987) — literatur riset pendiri IDS.
- MITRE, *MITRE ATT&CK®* dan sejarah terbitannya — dimulai di MITRE pada 2013,
  dirilis ke publik pada 2015: https://attack.mitre.org/
- Netscape Communications, pengumuman *Netscape Bugs Bounty* (1995),
  sebagaimana dilaporkan sezamannya.
- HackerOne, *sejarah perusahaan* — pendiriannya pada 2012:
  https://www.hackerone.com/
- PCI Security Standards Council, *PCI DSS v1.0* (Desember 2004).
- Kongres Amerika Serikat, *Sarbanes-Oxley Act of 2002*.
- Check Point Software Technologies, *sejarah perusahaan* — rilis FireWall-1
  pada 1994.
- Daniel Miessler, esai-esai tentang purple teaming (2010-an) — dikutip untuk
  peredaran konsepnya, bukan untuk tanggal penciptaan, yang tidak ditegaskan
  bab ini.

--- *Part of Muse-Red by adip (adiprmx) — the original library at
github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License
(MRL) v1.0.*
