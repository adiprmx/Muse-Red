# Bagaimana Pekerjaan Keamanan Dibingkai
*Anda di sini: Library (batang) — kembali ke [pintu depan Library](README.id.md)*
**Tingkat:** <kbd>Mulai dari sini</kbd> — ditulis untuk pembaca tanpa latar belakang keamanan sama sekali.

```mermaid
flowchart LR
    A["Library"]
    B["Fondasi (batang)"]
    C["Bab 03: Bagaimana Pekerjaan Keamanan Dibingkai"]
    D["SECURITY.md: kebijakan penggunaan terotorisasi yang mengikat"]
    E["Skill pelaporan keamanan: referensi operator"]
    A --> B
    B --> C
    C --> D
    C --> E
```

Setiap bab lain di Library ini mengajarkan sebagian dari pekerjaan
keamanan: bagaimana suatu jenis sistem diuji, bagaimana sebuah
serangan bekerja, bagaimana sebuah pertahanan dibangun. Bab ini
tidak mengajarkan satu pun dari hal itu. Ia mengajarkan bingkai
tempat pekerjaan itu bergantung — izin, batas, bukti, dan pelaporan
yang jujur — karena di bidang ini bingkai bukanlah hiasan di sekitar
pekerjaan. Ia adalah hal yang membuat pekerjaan itu sah, berguna,
dan aman untuk dilakukan sama sekali. Pengujian brilian yang
dilakukan tanpa izin bukanlah pekerjaan keamanan; ia adalah insiden
yang harus dibersihkan orang lain. Bab ini menjelaskan bingkai itu
perlahan-lahan, dari dasar.

**Sebelum Anda mulai:** Bab 01 dan 02 membantu tetapi tidak
diwajibkan. Keduanya memperkenalkan apa itu pekerjaan keamanan dan
gambaran sehari-hari di baliknya; bab ini berdiri sendiri,
menjelaskan setiap istilah yang digunakannya, dan dapat dibaca
pertama tanpa ada yang hilang. Jika Anda sudah membaca Bab 00, Anda
sudah mengetahui sikap library ini dalam bentuk singkat. Bab ini
adalah sikap itu, diajarkan secara utuh.

**Ke mana arah selanjutnya:** Kembali ke [Tentang Library Ini](00-about-this-library.id.md)
untuk peta seluruh repositori. Referensi operator lengkap untuk
subjek bab ini adalah
[skill pelaporan keamanan](../Arsenal/utility/security-reporting/SKILL.md);
pernyataan penggunaan terotorisasi yang mengikat adalah
[SECURITY.md](../SECURITY.md). Bab-bab berikutnya mengasumsikan
bingkai ini di mana-mana: ketika bab teknik berkata "dengan izin,"
artinya adalah apa yang didefinisikan bab ini.

> [!NOTE]
> **Sekilas:** Bab ini tidak mengajarkan teknik; ia mengajarkan bingkai tempat pekerjaan keamanan bergantung:
> — <mark>otorisasi</mark>: izin nyata, dari seseorang yang berhak memberikannya, dicatat sebelum pekerjaan dimulai;
> — <mark>ruang lingkup</mark> dan aturan keterlibatan: batas tertulis pekerjaan dan kesepakatan tentang bagaimana ia dilakukan;
> — <mark>disiplin bukti</mark> dan pelaporan: pekerjaan yang dicatat agar dapat diperiksa, dan temuan yang diserahkan dengan jujur.
> Tanpa bingkai itu, pengujian yang brilian pun bukanlah pekerjaan keamanan; ia adalah insiden yang harus dibersihkan orang lain.

## Mulailah dari tempat semua orang mulai: seseorang memiliki sistem itu

> **Ide besar:** Yang memisahkan tukang kunci dari pencuri bukanlah keterampilan, alat, atau teknik — ia adalah satu fakta: pemilik rumah meminta tukang kunci itu datang.

Lupakan komputer sejenak. Bayangkan seorang tukang kunci, yang tahu
cara kerja kunci dan memiliki alat yang dapat membuka banyak kunci.
Tidak ada pengetahuan itu yang mencurigakan. Hal yang memisahkan
tukang kunci dari pencuri bukanlah keterampilan, alat, atau teknik
— dari luar, tangan mereka melakukan banyak hal yang sama. Ia adalah
satu fakta: pemilik rumah meminta tukang kunci itu datang.

Pekerjaan keamanan bekerja persis dengan cara yang sama, dan bab ini
ada karena satu fakta itu memiliki lebih banyak struktur daripada
yang tampak pertama kali. "Pemilik rumah meminta" berubah menjadi
pertanyaan: meminta siapa, tepatnya? Untuk melakukan apa, tepatnya —
pintu depan, atau juga jendela dan brankasnya? Untuk berapa lama,
dan apa yang terjadi dengan kunci cadangan yang dibuat di sepanjang
jalan? Pekerjaan keamanan profesional adalah apa yang terjadi ketika
pertanyaan-pertanyaan itu dijawab secara tertulis, sebelum siapa pun
menyentuh kunci, dan dihormati sesudahnya — termasuk ketika
menghormatinya terasa tidak nyaman.

Lima gagasan biasa memikul seluruh bingkai:

1. **<mark>Otorisasi</mark>** — izin yang nyata, dari seseorang yang berhak
   memberikannya, dicatat sebelum pekerjaan dimulai.
2. **<mark>Ruang lingkup</mark>** — batas tertulis tentang apa yang dicakup izin
   itu, dan apa yang tidak.
3. **<mark>Aturan keterlibatan</mark>** — kesepakatan kerja tentang bagaimana
   pengujian akan dilakukan, agar izin bertahan saat bersentuhan
   dengan kenyataan.
4. **<mark>Disiplin bukti</mark>** — kebiasaan mencatat pekerjaan agar orang lain
   dapat memeriksanya, memercayainya, dan menindaknya.
5. **<mark>Pelaporan dan pengungkapan</mark>** — bagaimana temuan diserahkan,
   kepada klien yang memintanya atau kepada pemilik yang tidak
   pernah meminta tetapi perlu mengetahuinya.

> Di bawah kelimanya terdapat perbedaan yang terus dikembalikan oleh
> bab ini: perbedaan antara pengujian, emulasi, penelitian, dan
> kejahatan bukanlah tekniknya. Perbedaan itu adalah izinnya,
> niatnya, dan penanganannya.

## Otorisasi: izin yang dapat ditunjuk

> **Ide besar:** Otorisasi berarti izin untuk melakukan tindakan tertentu pada sistem tertentu, diberikan oleh seseorang yang berhak memberikannya, dalam bentuk yang dapat ditunjukkan di kemudian hari.

<mark>Otorisasi</mark> berarti izin untuk melakukan tindakan tertentu pada sistem
tertentu, yang diberikan oleh seseorang yang berhak memberikannya,
dalam bentuk yang dapat ditunjukkan kepada pihak ketiga di kemudian
hari. Setiap bagian kalimat itu melakukan pekerjaan nyata, jadi
ambillah satu per satu.

**Diberikan oleh seseorang yang berhak memberikannya.** Hanya
pemilik sebuah sistem, atau seseorang yang secara formal diberi
kuasa oleh pemilik — pejabat perusahaan yang memilikinya, tim
program yang menjalankan undangan pengujian resmi — yang dapat
mengotorisasi pengujian atas sistem itu. Karyawan yang suka membantu
tidak dapat mengotorisasi pengujian atas seluruh jaringan
perusahaannya hanya karena ia bekerja di sana. Pengguna sebuah situs
web tidak dapat mengotorisasi Anda untuk menguji situs web itu;
mereka memiliki akun mereka, bukan platformnya. Klien tidak dapat
mengotorisasi pengujian atas sistem pemasok yang hanya terhubung
dengannya. Ketika orang yang menawarkan izin tidak secara jelas
memiliki targetnya, izin itu belum nyata, apa pun niat mereka.
Memeriksa hak pemberian izin adalah bagian dari pekerjaan penguji,
bukan penghinaan terhadap orang yang menawarkannya.

**Spesifik, bukan umum.** Otorisasi yang nyata menyebutkan targetnya:
sistem, aplikasi, rentang jaringan, dan lingkungan yang mana.
Lingkungan, di sini, berarti salinan terpisah dari sebuah sistem
yang disimpan untuk tujuan terpisah — <mark>production</mark> adalah yang hidup
dan diandalkan pengguna nyata; <mark>staging</mark> adalah salinan latihan yang
dibangun untuk pengujian. Izin untuk salinan latihan tidak
mengatakan apa pun tentang yang hidup, dan perbedaan itu penting:
kesalahan pada sistem hidup adalah pemadaman nyata bagi orang-orang
nyata. Otorisasi juga menyebutkan pemberinya, peran mereka, instrumen
yang membawa izin itu — kontrak yang ditandatangani, dokumen aturan
keterlibatan yang ditandatangani, kebijakan program yang diterbitkan
— dan tanggalnya, termasuk kapan ia berakhir. Izin tanpa tanggal
berakhir, tanpa pemberi yang disebutkan, dan tanpa target yang
disebutkan bukanlah perisai; ia adalah rumor.

```diff
- Izin tanpa tanggal berakhir, tanpa pemberi yang disebutkan, dan tanpa target yang disebutkan adalah perisai
+ Izin tanpa tanggal berakhir, tanpa pemberi yang disebutkan, dan tanpa target yang disebutkan bukanlah perisai; ia adalah rumor
```

**Dicatat sebelum pekerjaan dimulai.** Di library ini, setiap skill
dibuka dengan gerbang yang sama: catat target, ruang lingkup, dan
otorisasi dalam catatan kerja sebelum langkah aktif apa pun. Aktif
berarti apa pun yang menyentuh sistem target — menyelidikinya, masuk
ke dalamnya, mengiriminya permintaan yang dibuat khusus. Membaca
dokumentasi publik tentang sebuah sistem tidak aktif; mengujinya
adalah aktif. Jika catatan tidak dapat dibuat, pekerjaan tidak
dimulai. Ini bukan birokrasi. Berbulan-bulan kemudian, ketika
seseorang bertanya "siapa yang bilang Anda boleh melakukan itu, dan
kapan?" — dan dalam pekerjaan serius, seseorang pada akhirnya akan
bertanya — catatan itulah jawabannya.

Kebijakan proyek sendiri, SECURITY.md, menyebutkan situasi-situasi
yang diperlakukan library ini sebagai terotorisasi, dan situasi itu
layak didaftar dengan kata-kata biasa karena ia mencakup hampir
seluruh pekerjaan yang sah:

- Sistem yang Anda miliki sendiri.
- Sistem yang Anda miliki izin tertulis eksplisit untuk mengujinya.
- Program <mark>bug bounty</mark>, di dalam ruang lingkup yang diterbitkannya.
  Bug bounty adalah undangan publik yang berdiri: organisasi
  menyebutkan sistem yang boleh diuji publik, jenis celah yang ingin
  dilaporkannya, dan imbalan yang dibayarkannya untuk laporan yang
  sah. Kebijakan yang diterbitkan *adalah* izinnya, dan ia berlaku
  tepat sejauh teksnya menyatakan — tidak lebih jauh.
- Penelitian keamanan di lingkungan terkendali: sistem yang disiapkan
  untuk tujuan itu, terisolasi dari data dan layanan orang lain, di
  mana <mark>radius ledakan</mark> sebuah eksperimen — kerusakan yang dapat
  ditimbulkannya jika terjadi kesalahan — berhenti di dinding Anda
  sendiri.
- Kompetisi latihan, biasanya disebut <mark>CTF</mark> (Capture the Flag):
  acara di mana sistem dibangun untuk diserang, di dalam aturan
  acara itu sendiri.

> [!WARNING]
> Perhatikan apa yang tidak ada dalam daftar itu: rasa ingin tahu
> tentang sistem orang asing, semenarik apa pun itu; celah yang sudah
> dapat Anda lihat dari luar, sejelas apa pun itu; niat baik untuk
> memperingatkan pemiliknya sesudahnya. Tidak satu pun dari hal itu
> adalah izin. Bagian-bagian berikutnya menjelaskan apa yang harus
> dilakukan sebagai gantinya — karena bidang ini memiliki jawaban yang
> jujur untuk peneliti yang menemukan celah yang tidak ada yang
> mempekerjakan mereka untuk menemukannya, dan jawabannya disebut
> pengungkapan bertanggung jawab. Tetapi jawabannya tidak pernah
> "uji dulu, bingkai kemudian."

```diff
- Rasa ingin tahu, celah yang jelas, dan niat baik sesudahnya adalah izin
+ Tidak satu pun dari hal itu adalah izin — jawaban jujurnya adalah pengungkapan bertanggung jawab
```

> [!WARNING]
> **Pengujian ulang juga membutuhkan izin.** Memeriksa perbaikan
> pemilik adalah pengujian lagi, dan membutuhkan otorisasi yang
> mencakup jendela dan targetnya sendiri — biasanya syarat awal, yang
> dikonfirmasi, atau izin baru yang lebih kecil. Penguji yang masuk
> kembali enam bulan kemudian "hanya untuk melihat apakah mereka sudah
> memperbaikinya," dengan otorisasi yang sudah kedaluwarsa, tidak
> dapat dibedakan dari penyusup oleh semua orang yang mengawasi log —
> karena, bagi log, memang itulah mereka.

## Ruang lingkup: batas tertulis pekerjaan

> **Ide besar:** Jika otorisasi adalah kata ya, ruang lingkup adalah bentuk dari kata ya itu — dan kesalahan berbahaya terjadi di tepinya, bukan di pusatnya.

Jika otorisasi adalah kata *ya*, ruang lingkup adalah bentuk dari
kata ya itu. <mark>Ruang lingkup</mark> adalah definisi tertulis tentang apa yang
termasuk dalam izin dan — sama pentingnya — apa yang secara eksplisit
dikecualikan. Dokumen ruang lingkup yang hanya mendaftar apa yang
termasuk adalah dokumen yang setengah tertulis, karena kesalahan
berbahaya di bidang ini hampir tidak pernah terjadi di pusat wilayah
yang diizinkan. Kesalahan itu terjadi di tepinya.

Ruang lingkup yang lengkap menetapkan, secara tertulis:

- **Aset di dalam ruang lingkup.** Domain (alamat situs web), rentang
  jaringan, aplikasi, repositori kode (koleksi tersimpan dari kode
  sumber sebuah program), akun, dan lingkungan persis yang dicakup.
  "Situs web pemasaran" bukanlah aset; alamat yang disebutkan, dan
  apakah sub-alamatnya termasuk, itulah asetnya.
- **Aset di luar ruang lingkup.** Sistem yang tidak boleh disentuh
  meskipun dekat, terkait, atau dapat dijangkau: prosesor pembayaran
  yang menjadi tempat toko menyerahkan pelanggannya, merek lain dari
  perusahaan induk, akun pribadi staf.
- **Teknik yang dilarang.** Metode yang dilarang bahkan pada sistem
  di dalam ruang lingkup. Contoh umum: pengujian <mark>denial-of-service</mark> —
  membanjiri sebuah sistem dengan sengaja untuk melihat apakah ia
  roboh — yang dilarang sebagian besar pemilik karena pengujian yang
  berhasil tidak dapat dibedakan dari serangan yang berhasil
  terhadap pelanggan mereka; dan <mark>rekayasa sosial</mark> terhadap staf,
  yang berarti menipu manusia alih-alih mesin, yang dikecualikan
  banyak keterlibatan atau dipagari dengan aturan tambahan.
- **Jendela pengujian.** Kapan pengujian boleh dilakukan: tanggal,
  jam, dan zona waktu, agar pengawas pemilik dapat membedakan
  penguji dari penyerang, dan pemeriksaan berisiko menghindari jam
  tersibuk bisnis.
- **Alamat sumber dan akun yang disediakan.** Dari mana lalu lintas
  penguji akan berasal, dan akun uji mana — pada tingkat hak akses
  apa, dari pengguna biasa hingga administrator — yang telah
  diterbitkan pemilik untuk pekerjaan itu.
- **Batas penanganan data.** Apa yang boleh dilakukan penguji jika
  pekerjaan mencapai data orang nyata: berapa banyak yang boleh
  dilihat untuk membuktikan satu hal (jawaban profesionalnya adalah:
  minimum, idealnya catatan milik akun yang dikendalikan penguji
  sendiri), apa yang tidak boleh disalin keluar, dan bagaimana apa
  pun yang tertangkap harus disimpan dan kemudian dimusnahkan.

Tiga aturan penafsiran mengatur ruang lingkup ketika teksnya bertemu
dunia nyata, dan library ini mengajarkannya persis sebagaimana skill
pelaporannya mempraktikkannya.

> [!IMPORTANT]
> **Ruang lingkup tertulis yang mengendalikan.** Panggilan telepon
> yang ramah di mana kontak klien berkata "oh, silakan periksa juga
> situs yang lain itu" tidak memperluas ruang lingkup. Perluasan
> menjadi nyata ketika ia dituliskan — dokumen yang diubah, pesan
> dalam catatan keterlibatan — dan laporan mencatatnya. Ini melindungi
> semua orang: penguji dari bertindak berdasarkan kesalahpahaman,
> kontak dari secara tidak sengaja mengotorisasi sesuatu yang melampaui
> wewenangnya sendiri, dan pemilik dari perselisihan yang tidak dapat
> diselesaikan siapa pun.

> [!WARNING]
> **Ambiguitas diselesaikan secara sempit.** Jika sebuah aset mungkin
> milik pihak ketiga, atau mungkin berada di luar ruang lingkup, ia
> diperlakukan sebagai di luar ruang lingkup hingga diklarifikasi
> secara tertulis. Arah dari bawaan (default) itulah intinya: ketika
> tidak yakin, profesional melakukan lebih sedikit, bertanya, dan
> menunggu — tidak pernah lebih banyak, dengan teori bahwa pengampunan
> lebih mudah daripada izin. Di bidang ini, biasanya tidak demikian.

> [!CAUTION]
> **Beberapa hal yang tampak seperti izin sebenarnya bukan.** File
> `security.txt` — file kecil terstandar yang dapat diterbitkan situs
> web, didefinisikan oleh RFC 9116, yang memberikan alamat kontak untuk
> laporan keamanan — adalah kotak surat, bukan lisensi. Standarnya
> sendiri menyatakan demikian: ia memberi tahu Anda ke mana mengirim
> laporan, dan tidak memberikan hak untuk pergi mencari sesuatu untuk
> dilaporkan. Demikian pula, program pengungkapan kerentanan
> (undangan yang diterbitkan untuk melaporkan celah, sering disingkat
> <mark>VDP</mark>) tidak secara otomatis merupakan bug bounty: banyak yang hanya
> menawarkan pengakuan, tanpa pembayaran, dan tanpa janji melampaui
> apa yang dinyatakan teksnya. Dan safe harbor — yang dijelaskan
> secara utuh di bagian akhir bab ini — hanya melindungi penelitian
> yang tetap berada di dalam aturan program itu sendiri. Membaca teks
> kebijakan yang sebenarnya, alih-alih reputasinya, adalah keterampilan
> ruang lingkup itu sendiri.

```diff
- File security.txt adalah lisensi untuk pergi mencari celah
+ File security.txt adalah kotak surat, bukan lisensi — ia tidak memberikan hak untuk menguji
```

## Aturan keterlibatan: kesepakatan kerja

> **Ide besar:** Ruang lingkup menyatakan di mana pekerjaan boleh terjadi; aturan keterlibatan menyatakan bagaimana, agar izin bertahan saat bersentuhan dengan kenyataan.

Ruang lingkup menyatakan *di mana* pekerjaan boleh terjadi. Aturan
keterlibatan — sering disingkat RoE — menyatakan *bagaimana* ia akan
terjadi, hari demi hari, agar dua organisasi (atau organisasi dan
penguji independen) dapat bekerja sama di bawah tekanan tanpa
mengimprovisasi etika mereka di tengah insiden. Bayangkan ruang
lingkup sebagai pagar batas dan RoE sebagai aturan lokasi yang
dipasang di gerbang: siapa yang harus dihubungi, apa yang tidak
pernah terjadi, dan apa yang harus dilakukan ketika sesuatu berjalan
salah.

RoE yang serius menetapkan, sebelum pekerjaan dimulai:

- **Kontak dan <mark>eskalasi</mark>.** Siapa yang dihubungi penguji ketika ada
  pertanyaan, siapa yang mereka hubungi pukul 2 pagi jika mereka
  tampak telah merusak sesuatu, dan siapa di pihak pemilik yang tahu
  pengujian sedang berlangsung sama sekali. Dalam beberapa
  keterlibatan, pembela garis depan pemilik sengaja *tidak* diberi
  tahu — mengukur apakah pertahanan menyadarinya adalah bagian dari
  latihannya — tetapi sejumlah kecil orang yang disebutkan namanya
  selalu tahu, dan dapat menghentikan pengujian. Latihan yang tidak
  dapat dihentikan siapa pun adalah bahaya.
- **<mark>Kondisi berhenti</mark>.** Peristiwa yang mengakhiri pengujian dengan
  segera: data orang nyata muncul di tempat data uji diharapkan,
  layanan production menurun, tanda-tanda bahwa penyerang *nyata*
  sedang aktif di sistem yang sama pada saat yang sama. Pada kondisi
  berhenti, penguji berhenti, menjaga catatan mereka, dan
  mengeskalasi; pengujian yang diteruskan melalui insiden langsung
  mengontaminasi dua penyelidikan sekaligus.
- **Batas pembuktian.** Sejauh mana celah yang ditunjukkan boleh
  didorong untuk membuktikan ia nyata. Standarnya adalah pembuktian
  <mark>minimum yang mencukupi</mark>: tunjukkan pintu itu terbuka; jangan
  berjalan mengelilingi gedungnya. Baca satu catatan yang membuktikan
  celah akses, idealnya catatan uji Anda sendiri; jangan mengunduh
  daftar pelanggan untuk menunjukkan Anda bisa melakukannya. Setiap
  catatan tambahan yang disentuh adalah keterpaparan nyata bagi
  orang nyata, yang dibelanjakan untuk hal yang sudah terbukti.
- **Penanganan materi yang tertangkap.** Di mana bukti disimpan,
  siapa yang boleh melihatnya, bagaimana <mark>kredensial</mark> (kata sandi dan
  kunci) yang ditemui secara tidak sengaja diperlakukan — tidak
  pernah digunakan melampaui pembuktian yang disepakati, tidak
  pernah disimpan sebagai suvenir — dan kapan semuanya dimusnahkan.
- **Komunikasi selama pekerjaan.** Penemuan dibagikan saat ia muncul
  — segera untuk celah yang paling serius, agar pemilik tidak pernah
  disergap oleh laporan mereka sendiri — dan melalui saluran yang
  disepakati, agar detail sensitif tidak pernah bepergian melalui
  pesan santai.

Mengapa begitu banyak kesepakatan untuk hal yang dibayangkan orang
luar sebagai seorang ahli sendirian dan sebuah laptop? Karena
pengujian dengan sengaja melakukan hal-hal yang, dilakukan oleh
siapa pun lainnya, akan menjadi serangan. RoE adalah ingatan bersama
yang menjaga tindakan-tindakan itu tetap berada di dalam izin yang
menciptakannya — dan ketika ingatan diperselisihkan di kemudian
hari, RoE tertulis, seperti ruang lingkup tertulis, yang
menyelesaikan pertanyaannya. Profesional tidak lebih dipercaya
daripada orang lain. Mereka lebih *terdokumentasi*, dan itulah
perbedaannya.

```mermaid
flowchart TD
    A["Otorisasi: izin yang dapat ditunjuk"]
    B["Ruang lingkup: batas tertulis pekerjaan"]
    C["Aturan keterlibatan: kesepakatan kerja"]
    D["Pekerjaannya: pengujian, emulasi, penelitian"]
    E["Disiplin bukti: pekerjaan yang dapat diperiksa"]
    F["Pelaporan: hasil yang diserahkan"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## Empat aktivitas yang tampak serupa dari luar

> **Ide besar:** Pengujian, emulasi, penelitian, dan kejahatan dapat tampak identik dari luar — perbedaannya terletak sepenuhnya pada izin, tujuan, dan penanganan.

Dari kejauhan — dari log jaringan, misalnya, atau laporan berita —
empat aktivitas berikut dapat tampak identik. Permintaan yang sama
menghantam server yang sama. Perbedaannya terletak sepenuhnya pada
izin, tujuan, dan penanganan, dan itulah mengapa bab ini mengajarkan
bingkai sebelum teknik apa pun: tanpa bingkai, pengamat secara
harfiah tidak dapat membedakan pahlawan dari penjahat, dan pada
beberapa hari, hukum pun tidak dapat. Pelajari cara membedakannya,
karena pekerjaan Anda sendiri akan dinilai berdasarkan ia sebenarnya
termasuk yang mana.

**<mark>Pengujian</mark>** adalah pemeriksaan sistematis atas sebuah sistem,
dengan izin pemiliknya, untuk menemukan kerentanan dan
membuktikannya cukup jauh agar dipercaya dan diperbaiki. Uji
penetrasi — sering disingkat pentest — adalah bentuknya yang paling
dikenal: penguji mengadopsi metode penyerang terhadap ruang lingkup
yang ditentukan, selama waktu yang ditentukan, dan menyerahkan
laporan. Penilaian kerentanan adalah sepupunya yang lebih luas dan
lebih dangkal: cakupan lebih lebar, pembuktian per celah lebih
sedikit. Keduanya hidup atau mati oleh laporan yang mereka hasilkan;
pengujian yang tidak dapat ditindak siapa pun adalah cerita yang
mahal.

**<mark>Emulasi</mark>** adalah latihan dengan musuh yang disebutkan namanya.
Dalam emulasi adversary, penguji meniru perilaku penyerang nyata
tertentu atau jenis penyerang tertentu — kelompok yang dikatalogkan
di MITRE ATT&CK adalah naskah yang biasa digunakan — agar pemilik
dapat mengukur bukan hanya apakah celah ada, tetapi apakah pertahanan
*menyadari, merespons, dan pulih* ketika serangan yang realistis
terjadi. Emulasi membutuhkan segala hal yang dibutuhkan pengujian,
ditambah kehati-hatian ekstra tersendiri: serangan yang diemulasi
adalah hal yang paling dekat dengan serangan nyata, jadi kondisi
berhenti, pengawas, dan <mark>dekonfliksi</mark> — membedakan tindakan emulasi
yang direncanakan dari serangan nyata yang sedang berlangsung —
harus disepakati secara tepat. Emulasi adalah jantung pekerjaan tim
merah dan tim ungu, yang dijelaskan di akhir bab ini.

**<mark>Penelitian</mark>** adalah pengejaran pemahaman yang terbuka: bagaimana
suatu kelas celah bekerja, apakah komponen yang digunakan secara
luas menyembunyikan satu celah, bagaimana pertahanan berperilaku di
bawah tekanan. Penelitian terjadi di laboratorium, pada sistem yang
dimiliki peneliti, pada sistem latihan yang sengaja dibuat rentan,
dan — dalam bentuknya yang paling halus — melalui undangan yang
diterbitkan dari program bounty dan pengungkapan. Penelitian yang
jujur dibedakan oleh disiplinnya: lingkungan terkendali bila
memungkinkan, kontak minimum yang diperlukan dengan sistem orang
lain, catatan yang cermat, dan pengungkapan melalui saluran yang
tepat ketika celah nyata pada produk nyata muncul. Sebagian besar
pengetahuan bidang ini pada akhirnya berasal dari penelitian, dan
itulah mengapa library ini memperlakukan aturannya dengan serius
alih-alih memperlakukan peneliti sebagai tersangka.

**<mark>Kejahatan</mark>** adalah tangan yang sama, tanpa bingkai: mengakses
sistem tanpa otorisasi, atau melampaui otorisasi yang diberikan;
mengambil, mengubah, atau menghancurkan data; menuntut uang untuk
diam, untuk data curian, atau untuk tidak menerbitkan celah.
Kejahatan didefinisikan oleh ketiadaan izin dan kehadiran kerugian
atau pemerasan — bukan oleh kecanggihan tekniknya. Teknik sederhana
yang digunakan tanpa izin adalah kejahatan; teknik yang menakutkan
yang digunakan di dalam ruang lingkup yang ditandatangani, dengan
pembuktian minimum dan laporan yang layak, adalah pekerjaan
profesional. Siapa pun yang mengatakan garisnya adalah tentang
*seberapa canggih* metodenya sedang menjual sesuatu.

## Garisnya, dinyatakan dengan jelas

> **Ide besar:** Pengetahuan teknik itu netral; otorisasi tidak — tindakan itulah yang dinilai hukum dan etika profesional.

Library ini menyatakan garis hukum dan etika dengan cara yang sama
di mana-mana, dan bab ini adalah tempat pernyataan itu tinggal:

> [!CAUTION]
> **Gerbangnya:** **Pengetahuan teknik itu netral. Otorisasi tidak.** Mengetahui cara
> kerja kunci adalah pengetahuan. Menggunakan pengetahuan itu pada
> pintu yang tidak berhak Anda buka adalah tindakan, dan tindakan
> itulah yang dinilai hukum dan etika profesional. Setiap teknik di
> repositori ini diajarkan untuk sisi garis yang terotorisasi, dan
> SECURITY.md — kebijakan proyek yang mengikat — membatasi penggunaan
> library pada sistem yang dimiliki operator atau yang secara eksplisit
> terotorisasi untuk diuji olehnya. Menerapkan metodologi di tempat
> lain berada di luar lisensi proyek sekaligus di luar etikanya:
> Muse-Red License sendiri menjadikan penggunaan terotorisasi sebagai
> syarat hibahnya.

Tiga kualifikasi jujur termasuk di samping pernyataan itu, karena
guru yang menyembunyikannya mengajarkan sesuatu yang fiktif:

1. **Hukum berbeda-beda.** Hukum penyalahgunaan komputer bersifat
   nasional, dan kadang regional. Tindakan yang sama dapat
   diperlakukan berbeda di yurisdiksi berbeda, dan detailnya — apa
   yang dihitung sebagai "akses," apakah melampaui akses yang
   terotorisasi adalah pelanggaran, pembelaan apa yang ada untuk
   penelitian — benar-benar berbeda. Bab ini mengajarkan bingkai
   yang digunakan profesi ini untuk bekerja, dalam istilah umum. Ia
   bukan nasihat hukum, dan tidak ada bab di Library ini yang dapat
   memberi tahu Anda apa kata hukum negara Anda tentang tindakan
   tertentu. Untuk itu, jawaban jujurnya adalah pengacara yang
   berkualifikasi di yurisdiksi tersebut — dan membutuhkannya adalah
   hal yang normal, bukan kegagalan.
2. **<mark>Izin</mark> diperlukan, tidak selalu mencukupi.** Tetap berada di dalam
   ruang lingkup menjaga penelitian dapat dipertahankan; ia tidak
   membuat setiap tindakan di dalam ruang lingkup menjadi bijak.
   Aturan pemilik tentang data, beban, dan waktu ada karena
   pengujian yang diizinkan pun masih dapat menyebabkan kerugian
   nyata jika dilakukan secara ceroboh. Bingkainya adalah izin
   *ditambah* kehati-hatian: <mark>pembuktian minimum</mark>, data minimum,
   gangguan minimum.
3. **<mark>Itikad baik</mark> harus terlihat, bukan hanya dirasakan.** Perlindungan
   peneliti di setiap wilayah abu-abu di bawah ini adalah sama:
   catatan sezaman yang menunjukkan apa yang dilakukan, kapan, dan
   mengapa; pelaporan yang segera; dan perilaku yang akan dikenali
   pembaca netral sebagai upaya untuk membantu. Niat baik yang tidak
   meninggalkan jejak, bagi semua orang yang datang kemudian, tidak
   dapat dibedakan dari ketiadaannya.

## Disiplin bukti: pekerjaan yang dapat diperiksa

> **Ide besar:** Klaim itu murah; bukti adalah hal yang membuat klaim layak mendapatkan anggaran rekayasa.

Pengujian menghasilkan klaim: "pintu ini terbuka," "catatan itu
bocor," "pengawas Anda tidak menyadari selama tiga hari." Klaim itu
murah. <mark>Bukti</mark> adalah hal yang membuat klaim layak mendapatkan anggaran
rekayasa — dan disiplin bukti adalah kumpulan kebiasaan yang menjaga
bukti dapat dipercaya sejak saat ia ditangkap hingga hari ia diperiksa
ulang, mungkin oleh seseorang yang bermusuhan dengan kesimpulannya.

> [!TIP]
> **Catatan, dibuat pada saatnya.** Profesional menyimpan catatan
> kerja seiring mereka berjalan: apa yang dicoba, terhadap apa, kapan,
> dengan akun apa, dan apa yang terjadi — termasuk kegagalannya. Hasil
> negatif itu penting: "kami menguji ini dan ia bertahan" adalah
> temuan yang dapat diandalkan pemilik hanya jika pengujiannya
> dicatat, dan batasan yang ditulis dari ingatan di akhir keterlibatan
> tidak dapat diandalkan dengan cara yang tidak dapat dilihat oleh
> penulisnya. Daftar temuan — daftar berjalan berisi calon temuan —
> dibuka pada hari pertama, bukan pada waktu pelaporan.

> [!TIP]
> **<mark>Stempel waktu</mark>, dengan zona waktu.** Setiap artefak yang ditangkap
> diberi tanggal, zona waktunya dinyatakan. Ini terdengar seperti
> kecerewetan hingga dua log dari dua sistem harus disejajarkan untuk
> menyusun ulang sebuah insiden, dan pada titik itu tangkapan layar
> tanpa tanggal menjadi rumor yang disertai gambar. Tanggal dan
> atribusi membuat bukti bertahan menghadapi pertanyaan "apakah Anda
> yakin ini berasal dari sistem *kami*, selama jendela *Anda*?"

**<mark>Dapat direproduksi</mark>.** Sebuah hasil dihitung ketika rekan yang
kompeten yang tidak berada di sana dapat mengikuti langkah yang
dicatat dan mencapai hasil yang sama. Langkah reproduksi karena itu
ditulis sebagai resep: prasyarat, akun yang digunakan, tindakan
persisnya, dan apa yang diamati versus apa yang seharusnya terjadi.
Jika hanya penemunya yang dapat membuat celah itu muncul, laporan
yang jujur menyatakan persis hal itu — pengamatan yang tidak
tereproduksi dilaporkan sebagai pengamatan, dengan keyakinan yang
lebih rendah, tidak pernah didandani sebagai temuan yang terbukti.

> [!IMPORTANT]
> **Minimum, disunting, dan dapat dipertanggungjawabkan.** Bukti
> membuktikan satu hal; ia bukan panen. Tangkap permintaan dan respons
> yang membuktikan celahnya, sunting — hapus atau samarkan — kata
> sandi, token, dan data pribadi orang nyata dalam salinan yang
> beredar, dan simpan materi mentahnya bersama catatan keterlibatan,
> dengan akses terkendali, selama yang disyaratkan syarat retensi
> keterlibatan. Pembuktian tidak memerlukan penerbitan data pelanggan
> nyata, dan laporan yang melakukannya telah melakukan versi kecil
> dari kerugian yang ia dipekerjakan untuk mencegahnya.

**<mark>Rantai kustodi</mark>, sebagai konsep.** Dalam pekerjaan forensik —
cabang yang memeriksa sistem setelah insiden, sering kali untuk
proses hukum — penanganan bukti mengeras menjadi rantai kustodi:
catatan terdokumentasi dan tidak terputus tentang siapa memegang
sebuah barang, kapan, dan apa yang mereka lakukan dengannya, agar
pengadilan dapat memercayai barang itu tidak diubah di sepanjang
jalan. Penguji jarang bekerja di bawah aturan ruang sidang penuh,
tetapi konsep itu mendisiplinkan semua orang: tangani bukti seolah
perjalanannya akan dipertanyakan, karena dalam kasus yang serius —
temuan yang diperselisihkan, klaim asuransi, penyusup nyata yang
ditemukan di dalam kebisingan pengujian — ia memang akan
dipertanyakan. Skill peninjauan kasus dan bukti di library ini
mengaudit persis hal ini: validitas ruang lingkup dan ketertelusuran
bukti.

```mermaid
flowchart LR
    A["Bukti: pembuktian yang tertangkap dan dapat diperiksa"]
    B["Temuan: kesimpulan profesional yang dibangun di atas bukti"]
    C["Jalur: arti temuan itu untuk tindakan"]
    A --> B
    B --> C
```

## Dari bukti ke temuan ke jalur

> **Ide besar:** Bukti tanpa temuan adalah tumpukan tangkapan layar; temuan tanpa jalur adalah keluhan.

Laporan library ini dibangun dalam bentuk tetap, yang disebutkan di
router akar dan digunakan oleh setiap skill: **Bukti → Temuan →
Jalur**. Ia layak dipelajari sebagai tiga gagasan terpisah, karena
meruntuhkannya adalah tempat laporan yang lemah — dan yang tidak
jujur — lahir.

**<mark>Bukti</mark>** adalah pembuktian yang tertangkap dan dapat diperiksa:
permintaan dan responsnya, tangkapan layar yang menunjukkan keadaan
hasilnya, baris-baris log, keluaran alat beserta alat, versi, dan
waktunya. Bukti bukanlah pendapat. Dua pembaca yang melihat bukti
yang sama seharusnya sepakat tentang apa yang ditunjukkannya,
meskipun mereka kemudian tidak sepakat tentang artinya.

**<mark>Temuan</mark>** adalah kesimpulan profesional yang dibangun di atas bukti:
satu kerentanan, dinyatakan secara tepat — apa kelemahannya, di mana
ia tinggal, mengapa ia ada (akar penyebabnya: kesalahan mendasar,
yang gejalanya yang terlihat adalah satu contoh), dan apa yang
benar-benar ditunjukkan. Temuan diorganisasikan berdasarkan akar
penyebab, bukan berdasarkan keluaran pemindai: kesalahan yang sama
yang muncul di dua belas halaman adalah satu temuan dengan dua belas
contoh dan satu perbaikan, bukan dua belas temuan yang
menggelembungkan hitungan. Temuan yang lengkap, sebagaimana
ditentukan skill pelaporan library ini, membawa pengenal stabil yang
tidak pernah digunakan ulang, aset yang terdampak, langkah
reproduksi, dampak yang ditunjukkan yang dijaga tetap terpisah
secara ketat dari dampak potensial (apa yang secara realistis dapat
dilakukan penyerang berikutnya, yang dilabeli sebagai *tidak
ditunjukkan*), peringkat keparahan beserta alasannya, perbaikan akar
penyebab yang dapat dilaksanakan insinyur, dan langkah yang akan
digunakan untuk memverifikasi perbaikan itu. Judul haruslah kalimat
faktual — kelemahannya, lokasinya, dampaknya — tidak pernah judul
berita.

**<mark>Jalur</mark>** adalah arti temuan itu untuk tindakan: bagaimana ia
terhubung dengan temuan lain (kelemahan yang kecil sendirian dapat
berantai menjadi rute serius melalui sebuah sistem), apa yang
dibutuhkan perbaikannya, dalam urutan apa ia harus diperbaiki
relatif terhadap tetangganya, dan bagaimana perbaikan itu akan diuji
ulang. Bukti tanpa temuan adalah tumpukan tangkapan layar. Temuan
tanpa jalur adalah keluhan. Jalur adalah hal yang mengubah keduanya
menjadi perintah kerja yang dapat didanai, ditugaskan, dan ditutup
organisasi.

### Keparahan tanpa teater

Melekat pada setiap temuan adalah penilaian <mark>keparahan</mark> — seberapa
buruk ini, sebenarnya — dan library ini memperlakukan keparahan
sebagai disiplin, bukan drama. Tiga aturan memikul sebagian besar
bobotnya:

- **Nilai apa yang terbukti.** Nilai dampak yang benar-benar
  ditunjukkan. Jika pengujian membuktikan akses baca ke satu tabel
  data, peringkatnya menjelaskan hal itu; perluasan yang masuk akal
  ke seluruh basis data ditulis, dilabeli, sebagai dampak potensial.
  Peringkat yang digelembungkan "untuk mendapatkan perhatian"
  menghancurkan mata uang setiap peringkat jujur di sekitarnya, dan
  pemilik yang berpengalaman belajar mendiskon penggelembungnya,
  bukan skalanya.
- **Keparahan bukanlah <mark>risiko</mark>.** Sistem penilaian yang digunakan
  secara luas, <mark>CVSS</mark> — Common Vulnerability Scoring System, yang
  dikelola oleh Forum of Incident Response and Security Teams
  (FIRST) — mengukur keparahan teknis sebuah kerentanan: bagaimana
  ia dicapai, apa yang dibutuhkannya, apa yang dihasilkannya. Ia
  dengan sengaja tidak mengukur risiko Anda, yang juga bergantung
  pada keterpaparan (apakah sistem itu dapat dijangkau penyerang
  sama sekali?), pada apakah eksploitasi sedang terjadi di alam
  liar, dan pada nilai data yang terdampak bagi bisnis. Laporan
  mencetak vektor CVSS — string pendek yang mencatat persis pilihan
  apa yang menghasilkan skor itu, agar profesional lain dapat
  menghitungnya ulang — *disertai* alasan tertulis, lalu membahas
  prioritas secara terpisah dan transparan. Angka kalkulator yang
  telanjang tanpa alasan telah menyerahkan penilaian yang menjadi
  alasan penguji itu dipekerjakan untuk memberikannya.
- **Konteks memiliki instrumen yang jujur.** Di tempat temuan cocok
  dengan kerentanan yang diterbitkan, instrumen publik menambahkan
  konteks tanpa teater: <mark>EPSS</mark>, juga dari FIRST, memperkirakan
  probabilitas celah yang diterbitkan akan dieksploitasi dalam waktu
  dekat; Cybersecurity and Infrastructure Security Agency (CISA) AS
  memelihara katalog kerentanan yang terkonfirmasi dieksploitasi di
  alam liar, jadi celah yang terdaftar bukanlah teoretis; dan <mark>SSVC</mark>,
  kerangka keputusan dari CERT/CC, mengubah penilaian menjadi kata
  tindakan — lacak (track), perhatikan (attend), bertindak (act).
  Dalam program bounty, Bugcrowd Vulnerability Rating Taxonomy
  menyediakan prioritas dasar bersama berdasarkan jenis celah, yang
  disesuaikan pengajuan dengan alasan yang dinyatakan, bukan
  teriakan "kritis."

> [!TIP]
> Perselisihan keparahan adalah hal normal, dan temuan yang baik
> mengantisipasi yang jujur: ia menyatakan hak akses yang dibutuhkan
> serangan, menunjukkan peran yang digunakan, mencatat kendali
> kompensasi yang diamati, disertai bukti ke dua arah, dan tidak
> pernah mencampuradukkan "sulit ditemukan" dengan "sulit
> dieksploitasi" — ketidakjelasan bukanlah masukan penilaian.
> Peringkat yang bertahan dalam peninjauan adalah peringkat yang
> setiap langkahnya menunjuk pada bukti di dokumen yang sama.

```diff
- Keparahan adalah risiko, jadi angka CVSS yang telanjang menetapkan prioritasnya
+ CVSS mengukur keparahan teknis, bukan risiko — prioritas dibahas secara terpisah, disertai alasan
```

## Pelaporan adalah hasil yang diserahkan

> **Ide besar:** Pengujian berakhir; laporan adalah hal yang dianggarkan, dibuatkan tiket, diaudit, dan dibaca ulang — laporan adalah hasil yang diserahkan.

Pendatang baru membayangkan pengujian adalah produknya dan laporan
adalah tanda terimanya. Profesional tahu sebaliknya. Pengujian
berakhir; laporan adalah hal yang dianggarkan, dibuatkan tiket,
diaudit, dikutip ke pelanggan, dan dibaca ulang selama insiden dua
tahun kemudian. Pengujian brilian dengan laporan lemah tidak
menghasilkan perbaikan; pengujian sederhana dengan laporan yang
tepat menghasilkan perbaikan, pendanaan, dan pengujian ulang yang
bersih. Itulah mengapa pelaporan adalah skill fondasi di library
ini, dan mengapa bab ini memberinya satu bagian penuh, bukan catatan
kaki.

Laporan yang lengkap berbicara kepada dua khalayak tanpa berbohong
kepada keduanya. Lapisan eksekutifnya — yang ditulis terakhir, dalam
bahasa biasa — memberi tahu kepemimpinan posturnya secara jujur: apa
yang diuji, apa yang ditemukan, apa artinya, apa yang berjalan baik,
apa yang harus didanai terlebih dahulu, dengan ruang lingkup,
pengecualian, dan batasan yang dinyatakan di tempat pembaca yang
tidak membaca apa pun lain akan tetap menemuinya. Lapisan teknisnya
memberi insinyur temuan dalam anatomi di atas, cukup lengkap untuk
diperbaiki darinya dan diuji ulang terhadapnya. Kedua lapisan tidak
boleh pernah saling bertentangan, dan ringkasannya harus meringkas
fakta yang ada di dalam temuan — tidak pernah memperkenalkan fakta
baru.

Tiga kebiasaan memisahkan laporan yang mengubah organisasi dari
laporan yang menghias rak:

- **Tidak ada kejutan saat penyerahan.** Temuan serius, batas ruang
  lingkup, dan hambatan dikomunikasikan selama keterlibatan, saat ia
  muncul. Klien yang pertama kali mengetahui celah kritis dari PDF
  telah dikelola dengan buruk, setepat apa pun PDF itu.
- **Rahasia secara bawaan.** Laporan adalah peta kelemahan sebuah
  organisasi: penerima yang disebutkan namanya, klasifikasi yang
  dinyatakan, penyuntingan kredensial dan data pribadi, dan
  pembagian kepada pihak ketiga hanya sebagaimana diizinkan syarat
  keterlibatan dan diputuskan klien.
- **<mark>Pengujian ulang</mark> menutup lingkaran.** Temuan ditutup berdasarkan
  bukti, bukan berdasarkan jaminan. Pengujian ulang mengulangi
  reproduksi awal terhadap sistem yang diperbaiki, memeriksa
  kelemahan yang sama di tempat-tempat saudara yang didaftar temuan
  awal, dan mengeluarkan putusan per temuan: diperbaiki, diperbaiki
  sebagian, tidak diperbaiki, tidak dapat direproduksi — dengan bukti
  segar dan bertanggal untuk masing-masing. "Klien bilang sudah
  diperbaiki, dan mengirim tangkapan layar" adalah masukan untuk
  pengujian ulang. Ia bukanlah pengujian ulang.

## Ketika tidak ada klien: pengungkapan bertanggung jawab

> **Ide besar:** Jawaban jujur bidang ini untuk celah yang tidak ada yang mempekerjakan Anda untuk menemukannya adalah pengungkapan bertanggung jawab — koordinasi, bukan konfrontasi.

Segala hal sejauh ini mengasumsikan pemilik yang memesan pekerjaan.
Tetapi celah juga ditemukan oleh orang yang tidak dipesan siapa pun:
peneliti yang mempelajari sebuah produk, pengguna yang menyadari
sesuatu yang aneh dan menggali satu langkah lebih dalam, profesional
yang menemukan celahnya tinggal di layanan vendor. Inilah wilayah
topi abu-abu yang disebutkan Bab 00, dan jawaban bidang ini untuknya
adalah **<mark>pengungkapan bertanggung jawab</mark>** — juga disebut pengungkapan
terkoordinasi, karena dalam bentuk terbaiknya ia adalah koordinasi,
bukan konfrontasi.

Bentuk praktiknya, sebagaimana diajarkan skill pelaporan library ini
dan sebagaimana dibingkai standar internasional ISO/IEC 29147,
konsisten di seluruh dunia meskipun detail setiap program berbeda:

1. **Verifikasi, secara minimum.** Konfirmasi celah itu tereproduksi,
   dengan menyentuh data paling sedikit dan menyebabkan beban paling
   sedikit yang memungkinkan. Siapkan laporannya sebelum kata publik
   apa pun diucapkan — belum ada kata publik sama sekali.
2. **Temukan pintu yang tepat.** Gunakan saluran yang diterbitkan
   pemilik: halaman program, kebijakan pengungkapan, atau kontak di
   `security.txt` situs itu. Kirim laporan secara privat, dengan
   anatomi temuan yang sama seperti laporan terkontrak, dipadatkan
   menjadi satu celah.
3. **Catat jamnya.** Catat tanggal, saluran, dan persis apa yang
   dikirim, dan simpan korespondensinya. Sebagian besar perselisihan
   pengungkapan, di baliknya, adalah perselisihan tentang kapan jam
   dimulai; peneliti yang memiliki catatan tidak perlu berargumen
   dari ingatan.
4. **Bicara, lalu tunggu.** Jawab pertanyaan vendor, berikan bukti
   tambahan jika diminta, dan patuhi linimasanya — yang diterbitkan
   program, atau yang disepakati secara tertulis. Uji perbaikan hanya
   jika diundang atau jika program mengizinkan pengujian ulang.
5. **Koordinasikan akhirnya.** Di tempat celah itu memenuhi syarat,
   pengenal publik (<mark>ID CVE</mark>, yang diberikan oleh otoritas penomoran
   yang berwenang — peneliti memintanya; mereka tidak memberikannya
   sendiri) dan sebuah <mark>advisori</mark> disepakati, termasuk kreditnya.
   Penerbitan terjadi pada tanggal yang disepakati, dari materi yang
   disepakati.
6. **Jangan menerbitkan apa pun sebagai tekanan.** Detail eksploitasi
   yang dirilis lebih awal untuk menekan vendor bukanlah praktik
   pengungkapan di platform besar mana pun; ia mengakhiri
   perlindungan dan membahayakan pengguna yang justru hendak
   dilindungi pengungkapan itu.

```mermaid
flowchart TD
    A["Verifikasi, secara minimum"]
    B["Temukan pintu yang tepat; laporkan secara privat"]
    C["Catat jamnya: tanggal, saluran, apa yang dikirim"]
    D["Bicara, lalu tunggu: patuhi linimasa yang disepakati"]
    E["Koordinasikan akhirnya: ID CVE dan advisori"]
    A --> B
    B --> C
    C --> D
    D --> E
```

**Tentang linimasa, secara jujur.** Tidak ada tenggat universal, dan
guru berutang ketidaksepakatan itu kepada Anda alih-alih slogan.
Standar ISO/IEC 29147 menetapkan *prosesnya* — penerimaan,
komunikasi, advisori — dan tidak mewajibkan jumlah hari apa pun.
Angka yang paling sering dikutip orang, 90 hari, adalah konvensi
yang diadopsi secara luas yang dipopulerkan oleh Project Zero
Google, yang kebijakan terbitnya telah memberi vendor 90 hari untuk
memperbaiki, dengan detail teknis kemudian ditahan selama periode
tambahan setelah perbaikan terbit agar pengguna dapat menerapkannya,
dan jalur yang jauh lebih pendek — berhari-hari, bukan berbulan-bulan
— untuk celah yang sudah dieksploitasi di alam liar. CERT/CC,
koordinator lama untuk celah yang memengaruhi banyak vendor
sekaligus, telah menggunakan pedoman 45 hari dalam peran itu. Ini
adalah konvensi dan kebijakan, bukan hukum alam, dan Project Zero
merevisi kebijakannya sendiri dari waktu ke waktu. Aturan yang
mengatur laporan Anda lebih ketat dan lebih sederhana: linimasa di
dalam kebijakan program penerima, atau yang disepakati dengan vendor
secara tertulis; di tempat keduanya tidak ada, usulkan satu linimasa
dalam laporan pertama Anda, secara tertulis, dan lacak tanggapan
terhadapnya. Perpanjangan yang didukung kemajuan dan tanggal baru
yang konkret adalah wajar, diberikan secara tertulis. Keheningan
dieskalasi — ke dukungan program, lalu koordinator — bukan diterbitkan
ke dalamnya.

> [!IMPORTANT]
> **Safe harbor, secara tepat.** <mark>Safe harbor</mark> adalah komitmen tertulis,
> di dalam kebijakan sebuah program, bahwa organisasi tidak akan
> menempuh tindakan hukum — dan akan mendukung peneliti jika pihak
> ketiga mengeluh — untuk penelitian beritikad baik yang mematuhi
> kebijakan itu. Setiap kata menanggung beban. Perlindungannya adalah
> milik *kebijakan itu*, bukan perasaan itikad baik peneliti; ia
> mencakup penelitian yang berada di dalam ruang lingkup dan mengikuti
> aturan, dan tidak menjangkau aset di luar ruang lingkup, teknik yang
> dilarang, atau pembuktian yang mengambil data pengguna lain untuk
> dirinya sendiri. Beberapa program mengadopsi teks standar bersama —
> kerangka komunitas disclose.io memberi program dan peneliti bahasa
> bersama — dan yang lain menulis teksnya sendiri. Baca teks sebenarnya
> di halaman program sebenarnya, dan simpan salinan bertanggal:
> kebijakan berubah, dan salinan dari hari Anda menguji menjelaskan
> izin Anda.

**Kasus tepi ruang lingkup, tanpa romantisasi.** Program nyata
memiliki tepi yang kasar, dan aturan library ini untuknya konservatif
dengan sengaja. Subdomain yang tidak disebutkan kebijakan ke arah
mana pun: periksa kata-kata umum kebijakan tentang subdomain, dan
jika tetap tidak jelas, tanyakan program sebelum menguji — atau
jangan lakukan apa pun melampaui memastikan aset itu milik organisasi
tersebut. Aset yang dihosting oleh layanan pihak ketiga: di luar
ruang lingkup kecuali kebijakan secara eksplisit memasukkannya,
karena organisasi tidak dapat memberikan hak atas sistem orang lain
dengan menyebutkan alamat yang menunjuk ke sana. Jenis celah yang
tidak didaftar sebagai memenuhi syarat maupun tidak: dapat dilaporkan
jika Anda dapat menunjukkan dampak nyata, dengan menerima bahwa
triase mungkin tetap memutuskan sebaliknya. Pemindaian otomatis dalam
volume besar, di tempat kebijakan diam: asumsikan pengekangan, karena
banyak program melarangnya secara langsung. Di bawah setiap kasus
terdapat aturan ruang lingkup dari awal bab ini: ambiguitas
diselesaikan secara sempit, secara tertulis, sebelum tindakan.

### Ketika Anda mendarat di luar ruang lingkup secara tidak sengaja

Hal itu terjadi dalam penelitian yang jujur: pengalihan mengarah ke
properti saudara yang tidak didaftar siapa pun, antarmuka
mengembalikan catatan pelanggan lain tanpa diminta, aset yang
diyakini berada di dalam ruang lingkup ternyata milik orang lain.
Ditangani dengan segera dan didokumentasikan dengan jelas, kecelakaan
jujur diperlakukan program sangat berbeda dari pengujian di luar
ruang lingkup yang disengaja — tetapi perbedaan itu diperoleh pada
menit-menit pertama, melalui perilaku. Prosedur library ini, dari
skill pelaporannya, adalah:

1. **Berhenti.** Saat Anda menyadari Anda berada di luar ruang
   lingkup, aktivitasnya berhenti. Bukan satu permintaan konfirmasi
   lagi "untuk memastikan" — konfirmasi itu *adalah* intrusi
   lanjutannya.
2. **Jangan memperluas.** Tidak menjelajah, tidak menghitung apa lagi
   yang mungkin dapat dijangkau, tidak mengunduh melampaui apa yang
   sudah dikembalikan kepada Anda secara tidak terhindarkan.
3. **Minimalkan dan catat.** Catat persis apa yang diakses: waktu,
   aset, jenis datanya, kira-kira berapa banyak. Hapus data pihak
   ketiga yang Anda pegang secara lokal dan tidak Anda perlukan
   untuk menjelaskan kecelakaannya.
4. **Simpan catatan privat minimum** tentang apa yang terjadi dan
   kapan, untuk perlindungan Anda sendiri dan untuk laporannya.
   Catatan ini tidak diterbitkan; ia adalah bukti itikad baik Anda.
5. **Beritahu segera**, melalui saluran program atau vendor: nyatakan
   dengan jelas bahwa akses itu tidak disengaja, apa yang disentuh,
   bahwa Anda berhenti, dan apa yang Anda hapus.
6. **Ikuti instruksi.** Jika program meminta konfirmasi penghapusan
   atau format laporan tertentu, patuhi, dan simpan korespondensinya.
7. **Jangan menerbitkan.** Kecelakaan di luar ruang lingkup bukanlah
   materi untuk tulisan atau klaim pengungkapan tanpa persetujuan
   tertulis pemiliknya — dan menuntut bounty untuknya mengubah
   laporan kecelakaan menjadi sesuatu yang dapat diperlakukan program
   sebagai pemerasan. Laporkan terlebih dahulu; biarkan program
   memutuskan pengakuan apa pun.
8. **Perbaiki metode Anda.** Catat bagaimana hal itu terjadi —
   target pengalihan yang tidak diperiksa, misalnya — dan ubah
   penyiapan Anda agar hal itu tidak dapat terulang secara diam-diam.

> [!WARNING]
> Kesalahan langkah yang menghancurkan peneliti di sini adalah cermin
> sebaliknya: melanjutkan "karena saya sudah terlanjur masuk,"
> mendiamkan penemuan selama berminggu-minggu, atau menggodanya secara
> publik untuk memaksa tanggapan. Masing-masing mengubah kecelakaan
> yang dapat dipertahankan menjadi perilaku yang tidak dilindungi
> kebijakan mana pun.

## Tim-tim bernama warna

> **Ide besar:** Merah membuktikan, biru mendeteksi dan merespons, kuning mencegah, putih mengatur, dan ungu membuat seluruh sistem belajar.

Bidang ini mengorganisasikan orang-orangnya, secara longgar,
berdasarkan warna — konvensi, bukan hukum, yang dilenturkan
organisasi — dan bab ini adalah tempat Library ini mendefinisikannya.

- **<mark>Tim merah</mark>** — penyerang yang dipekerjakan, di dalam bingkai. Tim
  merah mengejar tujuan sebagaimana adversary nyata akan lakukan —
  mencapai sistem permata mahkota, membuktikan jalurnya — menggunakan
  emulasi sama banyaknya dengan pengujian, dan mengukur pertahanan
  sama banyaknya dengan celahnya. Produk mereka adalah narasi
  disertai bukti: sejauh mana penyerang realistis dapat melangkah,
  dan apa yang dilihat organisasi saat hal itu terjadi.
- **<mark>Tim biru</mark>** — para pembela. Mereka membangun dan menjalankan
  pengawasannya: pemantauan, deteksi, dan respons; mereka mentriase
  peringatan (peringatan adalah tangan sistem yang terangkat:
  *lihat ke sini*), memburu penyusup yang terlewat oleh peringatan,
  dan membendung insiden. Pekerjaan biru mengisi cabang operasi
  keamanan, forensik, dan perburuan ancaman di Library ini, dan
  diukur dari apa yang ditangkapnya, dan seberapa cepat.
- **<mark>Tim ungu</mark>** — bukan pasukan ketiga, melainkan disiplin kolaborasi:
  merah dan biru mengerjakan latihan yang sama secara terbuka,
  sehingga setiap teknik yang diemulasi segera dipasangkan dengan
  "apakah kita melihatnya, dan bagaimana kita akan melihatnya dengan
  lebih baik?" Pekerjaan ungu mengubah latihan menjadi lingkaran
  umpan balik yang secara mantap menutup celah deteksi, dipetakan
  terhadap katalog adversary yang dibagikan kedua pihak.
- **<mark>Tim putih</mark>** — wasit dan pengatur sebuah latihan: orang-orang yang
  memiliki ruang lingkup, aturan keterlibatan, kondisi berhenti, dan
  dekonfliksi antara latihan dan kenyataan. Di tempat istilah itu
  digunakan, tim putih adalah bingkainya, yang diberi warnanya
  sendiri — yang memberi tahu Anda seberapa serius bidang ini
  memperlakukan subjek bab ini.
- **<mark>Tim kuning</mark>** — para pembangun: pengembang dan arsitek yang
  menulis sistem yang diserang dan dipertahankan semua orang lain,
  mempraktikkan desain aman dan pengkodean aman. Namanya adalah yang
  paling tidak terstandar dari kelimanya — beberapa organisasi
  melipat pembangunan ke dalam warna lain — tetapi gagasannya
  esensial: kerentanan termurah adalah yang tidak pernah ditulis, dan
  orang-orang yang menulis kode adalah tim keamanan entah lencana
  mereka menyatakannya atau tidak. Materi audit kode dan keamanan
  aplikasi di Library ini adalah wilayah tim kuning.

Dibaca bersama: merah membuktikan, biru mendeteksi dan merespons,
kuning mencegah, putih mengatur, dan ungu membuat seluruh sistem
belajar lebih cepat daripada yang dapat dilakukan bagian mana pun
sendirian. Warna-warna itu adalah pembagian kerja di dalam satu
izin, bukan suku-suku yang bersaing.

## Lebih dalam: daftar periksa pembingkaian, dan bagaimana pembingkaian gagal

> **Ide besar:** Bagaimana sesuatu dilakukan — diizinkan, dibatasi, dibuktikan, dilaporkan — bukanlah pembungkus di sekitar hasilnya; ia adalah separuh hasilnya.

Untuk pembaca yang suatu hari akan duduk di salah satu sisi pekerjaan
ini — memesannya, melakukannya, atau menerima laporannya — bagian
ini memadatkan bab ini menjadi pertanyaan-pertanyaan yang
benar-benar diajukan profesional, dan modus kegagalan yang mereka
awasi. Ia mengasumsikan pengajaran di atas; ia tidak menggantikannya.

**Sebelum langkah aktif apa pun, lima pertanyaan harus memiliki
jawaban tertulis.** Siapa pemilik targetnya, dan siapa yang
mengotorisasi ini — nama, peran, instrumen, tanggal, kedaluwarsa?
Apa yang berada di dalam <mark>ruang lingkup</mark>, apa yang secara eksplisit
berada di luar, teknik apa yang dilarang bahkan di dalam ruang
lingkup? Apa jendelanya, alamat sumbernya, akun yang disediakan, dan
batas datanya? Apa kondisi berhentinya, dan siapa yang dapat
memanggil penghentian — termasuk pada malam hari? Di mana catatan
dan <mark>bukti</mark> tinggal, siapa yang boleh melihatnya, dan kapan ia
dimusnahkan? Jika jawaban mana pun hilang, pekerjaan itu *belum
dimulai*, apa pun kata kalender.

**Pembingkaian gagal dengan cara-cara yang dapat dikenali.** Izin
berdasarkan rumor — ya lisan, dokumen yang kedaluwarsa, ruang
lingkup yang disalin dari keterlibatan sebelumnya. Ruang lingkup
berdasarkan asumsi — izin staging yang diam-diam digunakan pada
production, anak perusahaan yang tidak didaftar siapa pun, layanan
pihak ketiga di balik alamat klien sendiri. Pembuktian berdasarkan
panen — dampak ditunjukkan dengan mengambil jauh lebih banyak data
daripada yang dibutuhkan hal itu, mengubah temuan menjadi insiden.
Keparahan berdasarkan volume — peringkat yang ditetapkan oleh
tekanan negosiasi alih-alih bukti, ke arah mana pun. Pengungkapan
berdasarkan sergapan — penerbitan digunakan sebagai tekanan,
linimasa yang dikarang sesudah fakta. Dan kegagalan yang paling
senyap: catatan yang ditulis di akhir, dari ingatan, yang
menjelaskan keterlibatan yang dimaksudkan penulisnya untuk dilakukan.
Masing-masing adalah kegagalan pembingkaian, bukan kegagalan teknik
— tangannya terampil dan pekerjaannya tetap salah. Itulah alasan
terdalam bab ini duduk di batang Library ini, sebelum satu teknik
pun diajarkan: dalam pekerjaan keamanan, *bagaimana* sesuatu
dilakukan — diizinkan, dibatasi, dibuktikan, dilaporkan — bukanlah
pembungkus di sekitar hasilnya. Ia adalah separuh hasilnya, dan
separuh yang memutuskan apakah separuh lainnya boleh digunakan sama
sekali.

## Sumber & bacaan lanjutan

- adip (adiprmx), *Muse-Red* — SECURITY.md (kebijakan penggunaan
  terotorisasi yang mengikat) dan skill pelaporan keamanan, yang
  metodologi pembingkaian, keparahan, dan pengungkapannya diajarkan
  bab ini: https://github.com/adiprmx/Muse-Red
- NIST, *SP 800-115: Technical Guide to Information Security Testing
  and Assessment*: https://csrc.nist.gov/pubs/sp/800/115/final
- Penetration Testing Execution Standard (PTES) — fase keterlibatan
  dan pembagian laporan eksekutif/teknis:
  http://www.pentest-standard.org/
- ISO/IEC 29147 (pengungkapan kerentanan) dan ISO/IEC 30111 (proses
  penanganan kerentanan) — standar yang membingkai pengungkapan
  terkoordinasi dan proses sisi vendor yang dimasuki laporan:
  https://www.iso.org/
- IETF, *RFC 9116* — standar security.txt, termasuk pernyataannya
  bahwa file itu tidak memberikan otorisasi untuk menguji:
  https://www.rfc-editor.org/rfc/rfc9116
- FIRST, *Common Vulnerability Scoring System (CVSS)* — penilaian
  keparahan, string vektor, dan panduan FIRST bahwa skor dasar
  mengukur keparahan, bukan risiko: https://www.first.org/cvss/
- CERT/CC, *Guide to Coordinated Vulnerability Disclosure* dan
  kerangka keputusan *SSVC*: https://certcc.github.io/CERT-Guide-to-CVD/
  dan https://certcc.github.io/SSVC/
- Google Project Zero, *Vulnerability Disclosure Policy* — konvensi
  90 hari yang diadopsi secara luas dan jalur di-alam-liar-nya,
  sebagaimana direvisi secara berkala: https://googleprojectzero.blogspot.com/
- HackerOne, *dokumentasi platform dan pedoman pengungkapan* —
  ruang lingkup program, safe-harbor, dan praktik pengungkapan:
  https://docs.hackerone.com/
- disclose.io — bahasa pengungkapan dan safe-harbor bersama:
  https://disclose.io/
- MITRE, *MITRE ATT&CK®* — katalog perilaku adversary yang menjadi
  dasar penulisan naskah pekerjaan emulasi: https://attack.mitre.org/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
