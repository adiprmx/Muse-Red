# Cara Kerja Active Directory: Direktori di Jantung Kantor

*Anda di sini: Library ▸ Active Directory & Windows ▸ Fondasi Direktori — naik ke [indeks Fondasi Direktori](README.id.md) · [cabang Active Directory](../README.id.md) · [pintu depan Library](../../README.id.md)*
**Tingkat:** <kbd>Mendalami</kbd> — mengasumsikan fondasi batang (bab Library 01–03); setiap istilah baru tetap dijelaskan saat pertama kali dipakai.

```mermaid
flowchart LR
    A["Library"] --> B["Active Directory & Windows"]
    B --> C["Directory Foundations"]
    C --> D["How Active Directory Works"]
```


Dari fondasi Anda mengetahui bentuk dasar identitas di tempat kerja: seseorang duduk di depan mesin, membuktikan siapa dirinya, dan mesin memutuskan apa yang boleh ia lakukan. Di dunia satu komputer keputusan itu mudah, karena komputer menyimpan daftar akun pendeknya sendiri. Kantor bukanlah dunia satu komputer. Ia memiliki ratusan mesin, folder bersama, printer, surat, dan orang-orang yang berpindah meja, berpindah tim, dan akhirnya pergi — dan setiap mesin itu tetap harus menjawab dua pertanyaan yang sama, tentang orang yang sama, dengan jawaban yang sama. Sistem yang menyimpan jawaban-jawaban itu di satu tempat adalah <mark>Active Directory</mark> — secara resmi <mark>Active Directory Domain Services</mark>, disingkat AD DS — layanan direktori Microsoft, perangkat lunak yang telah menjalankan identitas sebagian besar jaringan kantor sejak Windows 2000. Bab ini membongkar AD perlahan dan dengan kata-kata sederhana: apa yang disimpannya, bagaimana wadahnya bersarang, siapa yang menjaganya, bagaimana sesuatu menemukan sesuatu di dalamnya, dan — hanya pada tingkat peta — di mana jalur-jalur penyalahgunaan yang dipelajari sisa cabang ini menempel pada mesinnya.

> [!NOTE]
> **Sekilas:** Active Directory adalah satu basis data objek — orang, mesin, grup — yang dijaga oleh server khusus bernama domain controller, dan setiap mesin Windows di kantor menanyakan dua pertanyaan yang sama kepadanya: siapa ini, dan apa yang boleh ia lakukan?
> - Alurnya: masalah yang diselesaikan satu direktori, objek yang disimpannya, wadah yang menyarangkannya, dan para pustakawan, bahasa, serta buku telepon yang melayaninya.
> - Mesinnya: LDAP mengajukan pertanyaan, DNS menemukan penjawabnya, Group Policy mendorong aturan, dan Kerberos membagikan tiket.
> - Label peringatannya: koneksi yang sama yang membuat satu akun bekerja di mana-mana adalah koneksi yang diikuti jalur penyalahgunaan kemudian — itulah sebabnya peta penting sebelum teknik apa pun.

**Sebelum mulai:** Anda perlu fondasi batang terlebih dahulu — [02 · Jaringan, sistem, dan identitas](../../02-foundations-networks-systems-and-identity.id.md) serta bab 03 di folder akar Library yang sama, yang membahas apa itu identitas, bagaimana mesin dalam jaringan saling menemukan, dan bagaimana pekerjaan keamanan dibingkai dan diizinkan. Semua yang lebih baru dari itu — direktori, tiket, trust — dijelaskan dengan kata-kata biasa saat pertama kali dipakai dalam bab ini. Anda juga memerlukan izin: semua isi di sini ditulis untuk sistem yang Anda miliki sendiri atau yang secara eksplisit Anda diizinkan untuk mengujinya, dengan akun uji yang dibuat untuk pekerjaan ini.

> [!CAUTION]
> **Gerbangnya:** Mengkueri direktori milik orang lain adalah tindakan pada sistem mereka, bukan pandangan dari luar. Membaca buku itu, mengubah satu halamannya, dan mengikuti jalur menembusnya adalah pekerjaan yang dilakukan *di dalam* kantor seseorang — dan hanya ruang lingkup tertulis, yang disepakati sebelum kueri pertama, yang membuat pekerjaan itu menjadi pengujian alih-alih pelanggaran.

**Referensi lengkap:** bab ini adalah panduan berjalan; referensi lengkap dan padat yang menjadi sumbernya — metodologi penilaian graph-first, setiap keluarga penyalahgunaan secara mendalam, disiplin pembuktian — adalah berkas skill: [Arsenal/active-directory/offensive-active-directory/SKILL.md](../../../Arsenal/active-directory/offensive-active-directory/SKILL.md). Ketika bab ini berjalan di peta, skill itulah tempat seluruh wilayahnya berada.

## Pertama, gerbang izin — dengan kata-kata sederhana

> **Ide besar:** Direktori menjawab pertanyaan bagi siapa pun yang dapat menjangkaunya, jadi izin untuk bertanya harus diselesaikan sebelum pertanyaan pertama dikirim.

Sebelum direktori mana pun dikueri, sang operator — penguji berwenang dalam kisah ini — mencatat pekerjaan itu secara tertulis, mengikuti pembingkaian bab batang 03:

| Kolom | Yang dicatat |
|---|---|
| Target | Nama forest dan domain, domain controller, dan trust mana pun yang masuk atau keluar ruang lingkup |
| Izin | Otorisasi tertulis, pemiliknya, kedaluwarsanya, dan jendela pengujian |
| Identitas uji | Setiap akun yang dipasok atau dibuat untuk pengujian, beserta tingkat hak istimewanya |
| Objek uji | Pengguna, grup, komputer, dan objek lain yang dibuat untuk pembuktian berbasis tulis, didaftarkan sebelum dipakai |
| Teknik yang diizinkan | Keluarga mana yang diperbolehkan — khususnya apakah penebakan kata sandi, pemaksaan, atau pekerjaan relay masuk atau keluar |
| Tindakan terlarang | Misalnya: tidak ada perubahan pada kata sandi pengguna nyata, tidak ada replikasi data kredensial nyata, tidak ada gangguan pada domain controller |
| Batas data | Bahan kredensial dikumpulkan hanya untuk membuktikan jalur; hash pengguna nyata adalah rahasia, disamarkan dalam laporan dan dimusnahkan saat penutupan |
| Kondisi berhenti | Penguncian akun melampaui ambang yang disepakati, kegagalan autentikasi yang memengaruhi pengguna nyata, atau tanda dampak produksi apa pun |
| Kontak eskalasi | Orang yang disebutkan namanya untuk dihubungi demi dekonfliksi langsung selama pekerjaan berjalan |

Aturan yang mengikuti catatan itu, dalam bahasa sehari-hari:

- Tidak ada enumerasi melampaui pembacaan direktori, dan tidak ada teknik aktif sama sekali, sebelum gerbang di atas dicatat dan lengkap. Gerbang adalah langkah pertama pekerjaan, bukan urusan kertas sesudahnya.
- Kerjakan satu teknik, satu target, satu pembuktian dalam satu waktu. Langkah yang berhasil didokumentasikan sebelum langkah berikutnya dicoba.
- Ketahui <mark>kebijakan penguncian</mark> (lockout policy) domain — aturan yang membekukan akun setelah terlalu banyak tebakan kata sandi yang gagal — sebelum penebakan jenis apa pun, dan tetaplah jauh di bawah ambangnya. Mengunci orang nyata dari akun mereka adalah kerugian, bukan bukti.
- Setiap penulisan ke direktori mendarat pada objek uji yang Anda buat, atau dibalikkan segera, dengan pembalikannya dicatat.
- Perlakukan apa pun yang direktori beritahukan tentang orang nyata — nama, keanggotaan grup, waktu logon — sebagai data mereka, ditangani menurut aturan data di atas, bahkan ketika direktori menyerahkannya dengan bebas.
- Jika satu langkah akan memengaruhi pengguna nyata — relay yang mengubah akun komputer, badai permintaan autentikasi paksa, gangguan pada sinkronisasi — ia memerlukan gerbang eksplisitnya sendiri dalam ruang lingkup yang dicatat, bukan izin umum.

```diff
- Reading a directory you can reach is just looking, and looking is harmless
+ Every query is an act on someone else's system — the written scope is what makes it testing
```

> [!TIP]
> Postur awal yang jujur adalah yang terkecil: satu identitas uji dengan hak istimewa rendah, dibuat untuk pekerjaan ini, membaca direktori sebagaimana akun biasa mana pun bisa. Tidak ada isi bab ini yang mengasumsikan hak administrator di mana pun, karena di kantor nyata pertanyaan menariknya justru adalah apa yang sudah dapat dilihat dan dijangkau akun biasa.

Dua kata kosakata dalam tabel itu melakukan pekerjaan berat di seluruh cabang ini, jadi tanamkan sekarang. <mark>Identitas uji</mark> adalah akun yang ada untuk penilaian: dipasok oleh klien atau dibuat untuknya, dengan tingkat hak istimewa yang diketahui, dipakai untuk mengajukan pertanyaan-pertanyaan yang diuraikan bab ini. <mark>Objek uji</mark> adalah apa pun yang dibuat di direktori agar teknik *penulisan* dapat dibuktikan tanpa menyentuh data nyata — pengguna, grup, atau komputer sekali pakai yang keadaan sebelum-dan-sesudahnya dicatat dan yang dihapus ketika pekerjaan ditutup. Pembacaan kebanyakan dilakukan sebagai identitas uji; penulisan dilakukan pada objek uji. Mencampuradukkan keduanya — membuktikan hak tulis pada akun orang nyata karena itu mudah — adalah persis jenis langkah yang dicegah oleh gerbang ini.

Gerbang juga memiliki arah dalam waktu. Ia dicatat *sebelum* pekerjaan, dimiliki oleh orang yang disebutkan namanya, dan ia kedaluwarsa. Pekerjaan direktori yang dilakukan setelah jendela ditutup, atau terhadap forest yang ditambahkan ke estate di tengah penugasan tetapi tidak pernah ditambahkan ke ruang lingkup, berada di luar gerbang tidak peduli seberapa rutin rasanya — ruang lingkup adalah daftar sistem yang disebutkan namanya, bukan berkah umum atas satu jenis kegiatan.

Satu instrumen dari prasyarat skill layak disebutkan namanya di sini, karena setiap bab sesudahnya bersandar padanya: <mark>register catatan</mark>. Di samping catatan ruang lingkup, sang operator menyimpan register berjalan berisi principal yang dimiliki, objek uji, dan bukti per lompatan — siapa identitas ujinya, apa yang dibuat, apa yang dibuktikan setiap langkah dan apa yang hanya disarankannya. Pekerjaan direktori menghasilkan ratusan fakta kecil, dan register itulah yang menjaga lompatan yang *terbukti* agar tidak diingat, seminggu kemudian, sebagai identik dengan yang *dihipotesiskan*. Pembedaan itu terdengar administratif. Di bagian pelaporan skill, ia adalah seluruh perbedaan antara temuan dan anekdot.

## Masalahnya: satu akun, setiap mesin

> **Ide besar:** Kantor memerlukan satu jawaban atas "siapa orang ini?" yang diberikan setiap mesin secara identik — dan menyimpan jawaban itu dalam satu buku adalah seluruh pekerjaannya.

Bayangkan kantor berisi tiga ratus orang dan empat ratus mesin, tanpa direktori sama sekali. Setiap mesin menyimpan daftar akun privatnya sendiri, diketik dengan tangan ketika seseorang bergabung. Sekarang saksikan minggu biasa menggerus rancangan itu:

- Karyawan baru memerlukan akun di server berkas, akun lain di sistem surat, akun lain di mesin di mejanya, akun lain di laptop yang dipinjamnya — masing-masing dibuat terpisah, masing-masing dengan kata sandinya sendiri, masing-masing dilupakan pada laju berbeda.
- Perubahan kata sandi berarti mengubahnya di mana-mana, satu mesin dalam satu waktu; dalam praktiknya itu berarti kata sandi tidak diubah di mana pun dan malah dituliskan.
- Seseorang berpindah tim, dan akses lamanya tertinggal di setiap mesin yang tidak diingat siapa pun untuk dikunjungi kembali, karena tidak ada satu tempat pun yang mencantumkan apa yang bisa ia jangkau.
- Seseorang pergi, dan menonaktifkannya berarti memburu setiap akun lokal di setiap mesin — perburuan yang tidak pernah selesai, jadi tidak pernah benar-benar tuntas.
- Aturan seperti "layar terkunci setelah sepuluh menit" harus diatur empat ratus kali, dengan tangan, dan tetap berlaku hanya sampai mesin pertama dibangun ulang.

Tidak satu pun kegagalan ini adalah bug. Mereka adalah apa yang pasti dihasilkan *identitas yang disimpan di mana-mana*: salinan menyimpang, dan penyimpangan menjadi risiko. Jawaban direktori adalah menyimpan identitas *satu kali*, dalam satu buku bersama, dan membiarkan setiap mesin berkonsultasi pada buku itu alih-alih menyimpan daftar privat. Itulah seluruh ide pendirian <mark>Active Directory</mark>, dan semua isi lain bab ini adalah mesin yang melayaninya.

```diff
- AD is just a login server
+ AD is the map, the keys, and the rulebook in one
```

Ketika ia bekerja, pengalamannya memiliki nama: <mark>single sign-on</mark>. Anda masuk satu kali, di mesin meja Anda, di pagi hari. Sesudah itu, drive bersama terbuka tanpa bertanya lagi, surat tiba, printer mencetak, dan wiki internal mengetahui nama Anda — bukan karena setiap sistem menanyakan kata sandi Anda lagi, melainkan karena setiap sistem bertanya kepada direktori, pada dasarnya: "orang ini sudah membuktikan siapa dirinya — apa yang boleh ia lakukan di sini?" Logon terjadi satu kali; *konsultasinya* terjadi sepanjang hari.

> [!NOTE]
> Satu tetangga untuk disebutkan namanya sebelum kita melangkah lebih jauh, karena kantor modern memiliki dua direktori, bukan satu. <mark>Microsoft Entra ID</mark> adalah direktori cloud Microsoft — sistem identitas di balik Microsoft 365 — dan sebagian besar estate menghubungkan keduanya, menyinkronkan akun dari direktori kantor naik ke cloud. Skill menyebut tautan itu *jembatan*, dan memperingatkan bahwa ia diam-diam menggabungkan dua dunia kepercayaan: jalur yang berakhir di batas kantor dapat berlanjut di cloud, dan sebaliknya sama benarnya. Bab ini tetap berada di sisi kantor dari jembatan; jembatan itu sendiri adalah milik skill dan daun-daun sesudahnya.

Apa yang sebenarnya diubah oleh bergabungnya mesin ke buku itu? Stasiun kerja yang telah <mark>bergabung ke domain</mark> (joined the domain) memiliki objek komputernya sendiri di direktori, akun dan kata sandinya sendiri — mesin juga memiliki kata sandi, yang panjang dan acak, diubah secara otomatis — dan kesepakatan tetap: *untuk pertanyaan identitas, tanyakan domain.* Daftar akun lokalnya tetap ada, untuk keadaan darurat dan untuk administrator bawaan mesin itu sendiri, tetapi kehidupan sehari-hari berjalan di atas jawaban domain. Satu hari dalam kehidupan itu, begitu direktori ada:

- Pagi: Anda masuk di meja mana pun, bukan hanya meja Anda, karena meja itu bertanya kepada domain siapa Anda alih-alih memeriksa daftar privat.
- Drive bersama untuk tim Anda muncul dengan sendirinya, karena aturan pusat mengetahui keanggotaan grup Anda — fakta yang sama, dibaca oleh buku yang sama.
- Anda mengubah kata sandi satu kali, pada satu prompt, dan ia berubah di mana pun buku itu dikonsultasikan.
- Rekan kerja pergi; satu akun dinonaktifkan di satu tempat, dan setiap pintu yang berkonsultasi pada buku itu tertutup sekaligus.
- Laptop baru dibuka dari kotaknya, digabungkan, dan dalam satu penyegaran kebijakan ia membawa aturan, drive, dan printer kantor — dikonfigurasi oleh pusat, bukan oleh sore seorang teknisi.

Perhatikan apa yang *tidak* terjadi pada hari itu: tidak ada yang menyalin basis data kata sandi ke mana-mana, dan tidak ada mesin yang mempercayai kata mesin lain. Setiap jawaban terlacak kembali ke satu buku. Keterlacakan itu — satu sumber, dikonsultasikan secara identik — adalah sifat yang dibongkar sisa bab ini, dan sifat yang penyalahgunaannya dipelajari sisa cabang ini.

Susunan kebalikannya juga memiliki nama, dan menemuinya sekali mempertajam definisinya. <mark>Workgroup</mark> adalah sekumpulan mesin Windows tanpa domain sama sekali: masing-masing menyimpan akunnya sendiri, berbagi berkas dengan izin lokal, dan tidak menjawab kepada buku mana pun. Workgroup adalah alat yang jujur untuk tiga mesin di kantor rumahan. Daftar kegagalan di atas hanyalah apa jadinya workgroup pada tiga ratus mesin — rancangan yang sama, yang sudah dilampaui pertumbuhannya. Ketika penilai menemui server yang tidak pernah digabungkan ke domain, duduk di sudut menjalankan sesuatu yang penting dengan akun lokal, mereka telah menemukan fosil workgroup kecil di dalam estate domain, dan ia termasuk dalam peta justru karena buku itu tidak tahu apa-apa tentangnya.

## Basis data objek: apa yang sebenarnya disimpan direktori

> **Ide besar:** Semua yang diketahui direktori disimpan dengan cara yang sama — sebagai objek dengan atribut — dan kesamaan itulah yang membuat seluruh kantor dapat dicari.

<mark>Direktori</mark>, di bidang ini, bukanlah folder di disk. Ia adalah basis data yang dibangun untuk satu jenis pekerjaan: menyimpan uraian tentang hal-hal dan menjawab pertanyaan tentangnya dengan cepat, untuk banyak penanya sekaligus. Basis data Active Directory menyimpan satu catatan per hal yang dikelolanya, dan setiap catatan disebut <mark>objek</mark>. Objek hanyalah halaman direktori untuk satu hal: satu halaman untuk satu orang, satu halaman untuk satu komputer, satu halaman untuk satu grup. Setiap halaman diisi dengan <mark>atribut</mark> — fakta bernama tentang hal itu, seperti nama tampilannya, kapan kata sandinya terakhir diatur, atau grup mana yang diikutinya.

Jenis-jenis halaman utama dalam buku:

| Tipe objek | Yang diuraikannya | Contoh sehari-hari |
|---|---|---|
| Pengguna (User) | Akun satu orang: nama, nama logon, keanggotaan grup, fakta kebijakan kata sandi | Akun yang dipakai karyawan baru untuk masuk |
| Komputer (Computer) | Satu mesin yang bergabung ke kantor: namanya, akunnya sendiri, sistem operasinya | Desktop di meja, server di rak |
| Grup (Group) | Bundel bernama berisi pengguna atau komputer, agar hak dapat diberikan kepada bundel itu sekaligus | "Tim keuangan", "Administrator workstation" |
| Unit organisasi (OU) | Wadah yang menampung objek lain, seperti folder menampung berkas | Satu OU per departemen atau per lantai kantor |
| Objek Group Policy (GPO) | Bundel pengaturan — entri buku aturan — yang dapat diterapkan pada wadah | "Kunci layar setelah sepuluh menit" |
| Akun layanan (Service account) | Akun yang dipakai program untuk berjalan, alih-alih orang | Akun yang dipakai perangkat lunak cadangan untuk masuk |
| Printer | Printer bersama yang dapat ditemukan dan dipakai kantor | Printer besar di dekat lift |
| Trust | Kesepakatan tercatat bahwa jawaban domain lain boleh dipercaya | Tautan ke domain perusahaan mitra |

Tiga ide mengubah daftar ini menjadi sistem. Pertama, <mark>skema</mark> (schema): buku aturan dari buku itu sendiri, yang menentukan jenis objek apa yang boleh ada dan atribut apa yang boleh dibawa setiap jenis — objek pengguna boleh membawa nomor telepon, objek printer boleh membawa ukuran kertas, dan skema yang mengatakannya. Kedua, <mark>katalog global</mark> (global catalog): indeks ringkas dari setiap objek di seluruh forest, disimpan agar pencarian "siapa pun bernama Sari, di mana pun di perusahaan" tidak harus mengunjungi buku lengkap setiap domain satu per satu. Ketiga, penyusunan bersarang: grup dapat berisi grup lain, dan wadah menampung wadah, sehingga hak yang diberikan kepada satu bundel diam-diam menjangkau semua orang di dalam bundel-bundel di dalamnya. Pegang ide ketiga itu — bagian terakhir bab ini dibangun di atasnya.

Setiap objek juga membawa beberapa nama, dan mereka tidak dapat dipertukarkan — kebingungan yang secara eksplisit ditandai skill, karena laporan dan alat yang mencampurnya menghasilkan klaim yang salah:

| Kunci pencarian | Apa itu | Bentuk yang akan Anda temui |
|---|---|---|
| Nama terbedakan (DN) | Alamat lengkap objek dalam tree, wadah demi wadah | `CN=Lab User 01,OU=Lab Users,DC=lab,DC=local` |
| sAMAccountName | Nama logon pendek bergaya lama, unik di dalam satu domain | `lab.user01` |
| User Principal Name (UPN) | Nama logon berbentuk email | `lab.user01@lab.local` |
| Security Identifier (SID) | Identitas numerik permanen yang sebenarnya diperiksa sistem | Deretan angka panjang yang diakhiri pengidentifikasi relatif (RID) |

<mark>Security Identifier</mark> layak mendapat satu kalimat lagi, karena ia menjelaskan begitu banyak perilaku sesudahnya. Ketika objek pengguna dibuat, direktori mencapnya dengan SID — angka panjang yang tetap bersama akun bahkan jika orangnya menikah dan nama tampilannya berubah. Bagian terakhir SID, <mark>Relative Identifier</mark> atau RID, adalah nomor akun di dalam domainnya: RID 500 selalu Administrator bawaan, 512 menandai grup Domain Admins, 519 Enterprise Admins, dan 525 grup Protected Users. Nama adalah untuk manusia; SID adalah yang dibandingkan mesin.

Terakhir, setiap objek membawa <mark>deskriptor keamanan</mark> (security descriptor) — lembar izin yang melekat padanya — yang terbuat dari <mark>entri kontrol akses</mark> (access control entries), setiap entri menyebutkan siapa boleh melakukan apa terhadap objek ini: membacanya, mengubah nomor teleponnya, mengatur ulang kata sandinya, menambahkan anggota kepadanya. Di sinilah dua pertanyaan direktori berpisah, dan pemisahan itu adalah salah satu konsep inti skill:

```diff
- Authentication and authorization are the same question asked twice
+ Authentication asks who you are; authorization asks what you may do
```

<mark>Autentikasi</mark> menjawab "siapa Anda?" — Kerberos dan saudara tuanya NTLM melakukan pekerjaan itu, nanti dalam bab ini. <mark>Otorisasi</mark> menjawab "apa yang boleh Anda lakukan?" — dan ia dihitung, per objek, dari keanggotaan grup, hak istimewa, dan lembar-lembar izin itu: entri eksplisit, entri warisan dari wadah di atas, entri penolakan, dan kepemilikan, semuanya digabungkan. Sebagian besar masalah dunia nyata di direktori hidup dalam jawaban kedua yang diam-diam menulis ulang jawaban pertama — hak tulis pada objek, dipakai dengan sabar, menjadi kata sandi baru, tiket baru, identitas baru. Tur tingkat peta di akhir bab ini menunjukkan persis di mana.

> [!NOTE]
> Fakta yang mengejutkan sebagian besar pembaca, dinyatakan dengan sederhana karena seluruh cabang bergantung padanya: secara bawaan, *setiap* pengguna terautentikasi dapat membaca sebagian besar direktori. Setiap akun biasa dapat mencari pengguna, grup, komputer, dan lembar izin yang diuraikan di atas. Keterbukaan itu memang rancangannya — buku itu ada untuk dikonsultasikan — dan itulah sebabnya peta seluruh kantor biasanya dapat digambar hanya dengan logon biasa.

Untuk melihat atribut secara konkret, berikut isi halaman satu objek pengguna biasa umumnya — kolom yang sama yang akan diminta bagian LDAP sebentar lagi dengan namanya:

| Atribut | Yang dicatatnya |
|---|---|
| `sAMAccountName` | Nama logon pendek, unik di dalam domain |
| `userPrincipalName` | Nama logon berbentuk email |
| `displayName` | Nama yang dilihat manusia di buku alamat dan layar logon |
| `memberOf` | Grup yang diikuti akun ini secara langsung — penyusunan bersarang menambahkan lebih banyak, tanpa terlihat |
| `pwdLastSet` | Kapan kata sandi terakhir diatur — bahan mentah setiap penilaian usia kata sandi |
| `lastLogonTimestamp` | Kira-kira kapan akun terakhir logon — bahan mentah setiap penilaian akun basi |
| `userAccountControl` | Bundel flag hidup/mati: akun dinonaktifkan, kata sandi tidak pernah kedaluwarsa, pra-autentikasi tidak diperlukan, dan banyak lagi |

Flag-flag itu layak mendapat pandangan kedua, karena di sanalah konfigurasi diam-diam tinggal. Satu flag pada satu akun — *kata sandi tidak pernah kedaluwarsa* pada akun layanan, *pra-autentikasi tidak diperlukan* pada pengguna uji yang terlupakan — adalah satu baris dalam satu halaman buku, tak terlihat dalam operasi sehari-hari, dan persis jenis baris yang diburu fase enumerasi skill. Direktori tidak menyembunyikan fakta-fakta ini; ia menerbitkannya kepada setiap pembaca terautentikasi, seperti yang dikatakan catatan di atas. Membaca buku itu *dengan cermat* adalah keterampilan tersendiri.

Penyusunan grup bersarang, ide ketiga dari sebelumnya, membalas contoh yang dikerjakan. Misalkan buku berisi tiga grup: "Helpdesk", "Regional IT", dan "Workstation Administrators". Grup helpdesk adalah anggota Regional IT; Regional IT adalah anggota Workstation Administrators; dan Workstation Administrators memegang lembar izin yang memberinya kendali atas objek workstation kantor. Tidak ada halaman di mana pun yang mengatakan "staf helpdesk mengendalikan workstation" — tetapi mereka memang mengendalikannya, secara transitif, melalui dua lapis *anggota dari*. Setiap hak di direktori karenanya harus dibaca dalam bentuk <mark>efektifnya</mark> — setelah penyusunan bersarang, pewarisan, dan entri penolakan menyampaikan pendapatnya — jangan pernah dari entri eksplisit saja. Skill mengulang hal ini dalam beberapa bentuk, karena hampir setiap klaim palsu dalam pekerjaan direktori berasal dari membaca lembar pada nilai tampaknya.

## Domain, tree, dan forest: wadah di dalam wadah

> **Ide besar:** Wadah direktori bersarang demi administrasi, tetapi hanya yang terluar — forest — yang merupakan tembok keamanan sungguhan.

Objek memerlukan penataan, dan AD menatanya dalam tiga ukuran wadah bersarang. Yang terkecil adalah <mark>domain</mark>: kumpulan objek bernama yang berbagi satu basis data direktori, satu tim administrator, dan satu nama — di lab, `lab.local`; di perusahaan, sesuatu seperti `corp.example`. Ketika mesin "bergabung ke domain", ia mendapat objek komputer dalam basis data itu dan setuju mempercayai jawaban domain tentang siapa yang boleh logon dan apa yang boleh mereka lakukan. Domain adalah tempat administrasi sehari-hari terjadi: akun dibuat di domain, kebijakan kata sandi diatur di domain, dan basis data domain adalah bagian yang disalin di antara controller-nya.

Domain sendiri berkelompok ke atas. <mark>Tree</mark> adalah keluarga domain yang berbagi satu nama berkesinambungan: domain induk `corp.example` dengan anak `sales.corp.example` dan `factory.corp.example`, nama anak-anak itu secara harfiah memperpanjang nama induknya, seperti jalan-jalan yang dinamai dari satu jalan utama. <mark>Forest</mark> adalah seluruh estate: satu tree atau lebih yang berbagi satu skema, satu katalog global, dan satu konfigurasi — buku lengkap, berapa pun jilid ikatannya. Setiap forest memiliki tepat satu domain pertama, dibuat ketika forest itu lahir, yang disebut akar forest (forest root).

```mermaid
graph TD
    F["Forest - the whole estate"]
    F --> T1["Tree - one shared name"]
    F --> T2["Tree - a second name"]
    T1 --> D1["Domain - the parent"]
    T1 --> D2["Domain - a child"]
    D1 --> O1["OU - a department"]
    D1 --> O2["OU - another department"]
    O1 --> U1["Objects - users, computers, groups"]
    O2 --> U2["Objects - users, computers, groups"]
```

Perbandingannya, berdampingan:

| Wadah | Yang dikelompokkannya | Peran batasnya |
|---|---|---|
| Domain | Objek yang berbagi satu basis data, satu nama, satu tim admin | Batas manajemen dan replikasi: administrasi dan penyalinan diatur di sini |
| Tree | Domain yang berbagi satu namespace berkesinambungan | Batas penamaan saja: nama keluarga yang sama, tidak lebih |
| Forest | Tree yang berbagi satu skema, satu katalog, satu konfigurasi | Batas keamanan: di dalamnya, domain pada akhirnya mempercayai akar yang sama |

> [!TIP]
> Ulangi baris terakhir itu sampai menjadi refleks, karena membalikkannya adalah kesalahan pelaporan paling umum di bidang ini: **forest adalah batas keamanan; domain bukan.** Dokumentasi Microsoft sendiri memperlakukan forest sebagai batas, dan skill mengulangnya sebagai aturan — jalur yang menjangkau hak istimewa tingkat forest dari domain anak mana pun adalah temuan forest, dan laporan harus mengatakannya dengan sederhana. Domain anak adalah laci terpisah di lemari, bukan brankas terpisah.

Di dalam domain, penataan yang lebih halus dilakukan oleh <mark>unit organisasi</mark> (organizational units) — OU dari tabel objek — yang ada murni untuk administrasi: mereka mengelompokkan objek agar pengaturan dan hak terdelegasi dapat diterapkan pada satu departemen tanpa menyentuh yang lain. OU adalah laci di dalam lemari domain. Mereka tidak membawa batas keamanan sendiri, tetapi sangat penting dalam praktik, karena lembar izin dan kebijakan begitu sering dilekatkan pada tingkat OU dan kemudian *diwarisi* oleh semua yang ada di dalamnya — hak yang diberikan sembarangan pada satu laci diam-diam mencakup setiap halaman di dalamnya.

Estate konkret membuat penyusunan bersarang lebih mudah dipegang. Bayangkan perusahaan yang akar forest-nya adalah `corp.example`. Di bawahnya, satu tree tumbuh: `corp.example` itu sendiri, dengan domain anak `sales.corp.example` dan `factory.corp.example` — satu nama keluarga, tiga domain, tiga tim admin, tiga basis data yang bereplikasi terpisah. Tree kedua, `partner.example`, bergabung ke forest yang sama setelah akuisisi: nama keluarga yang sama sekali berbeda, tetapi skema yang sama, katalog global yang sama, dan akar forest yang sama di atasnya. Empat domain, dua tree, satu forest — dan, menurut aturan batas, satu batas keamanan, berapa pun tim admin membagi pekerjaan hariannya.

Satu tombol lagi pada setiap domain layak disebutkan namanya, karena penilaian mencatatnya dan pengaturan lama bertahan: <mark>tingkat fungsional</mark> (functional level). Tingkat fungsional domain atau forest adalah lantai yang dinyatakan — "setiap DC di sini menjalankan setidaknya versi Windows Server ini" — dan menaikkannya mengaktifkan perilaku yang lebih baru dan menghentikan kompatibilitas yang lebih lama. Ia bergerak hanya dalam satu arah, itulah sebabnya estate yang hati-hati membiarkannya rendah selama bertahun-tahun, dan mengapa dua estate yang menjalankan versi server yang sama tetap dapat berperilaku berbeda. Ketika skill menanyakan tingkat fungsional pada fase pertamanya, inilah fakta yang dikumpulkan: generasi tata krama mesin yang mana yang sebenarnya berlaku.

Domain anak layak mendapat satu paragraf lagi, karena ia adalah wadah yang paling sering salah dinilai ke dua arah. Administratornya benar-benar terpisah: Domain Admin dari `sales.corp.example` tidak memegang hak otomatis di `factory.corp.example`, dan administrasi harian memang terpartisi seperti itu. Tetapi di atas keduanya duduk grup milik forest sendiri, Enterprise Admins, dan administrator akar forest memegang kuasa struktural atas seluruh estate — skema, konfigurasi, dan mesin trust itu sendiri. Ringkasan jujurnya adalah yang ditekankan skill: batas domain menghentikan *administrasi* agar tidak bocor menyamping; ia tidak menghentikan jalur bertekad yang menjangkau tingkat forest, dan klaim apa pun tentang jalur harus menyatakan batas mana yang sebenarnya dilintasinya.

## Domain controller: para pustakawan yang menjaga buku

> **Ide besar:** Buku itu tidak berguna terkunci di brankas — domain controller adalah server yang menyimpan salinannya dan menjawab untuknya, sepanjang hari, untuk semua orang.

<mark>Domain controller</mark> — disingkat DC — adalah server yang menjalankan AD DS, menyimpan salinan basis data direktori (tersimpan dalam berkas bernama `NTDS.dit`, rincian yang layak diketahui karena berkas itu *adalah* bukunya, termasuk bentuk kata sandi yang terlindungi), dan menjawab pertanyaan kantor tentangnya. Ketika Anda logon di pagi hari, DC-lah yang memeriksa kata sandi Anda. Ketika server berkas bertanya-tanya apakah Anda termasuk grup Keuangan, salinan buku milik DC-lah yang dikonsultasikan. Citra pustakawan itu tepat dalam satu hal lagi: tidak pernah ada hanya satu pustakawan.

Apa yang sebenarnya dilakukan domain controller, sepanjang hari:

- Menjawab pertanyaan direktori melalui LDAP dari penanya terautentikasi mana pun — pembacaan yang diuraikan di bagian berikutnya.
- Menjalankan <mark>Key Distribution Center</mark>, layanan Kerberos yang membagikan tiket, dijelaskan pada tingkat kisah nanti dalam bab ini.
- Memeriksa kata sandi dan fakta akun saat logon: apakah akun ini aktif, apakah terkunci, apakah kata sandinya kedaluwarsa?
- Menyimpan berkas Group Policy yang diunduh dan diterapkan bagiannya dari kantor.
- Menyalin perubahan ke dan dari DC lain, agar buku tetap satu buku.
- Berperan sebagai sumber waktu estate, menjaga jam yang diandalkan Kerberos tetap selaras.

Tugas terakhir itu memiliki nama: <mark>replikasi</mark>. Jika administrator di satu kantor mengatur ulang kata sandi pada DC nomor satu, perubahan itu harus menjangkau DC nomor dua sampai sembilan, atau orang yang sama mendapat jawaban berbeda di meja berbeda. Jawaban AD adalah bahwa setiap DC boleh menerima perubahan — tidak ada satu buku master — dan DC-DC itu kemudian saling bertukar perubahan sampai semua salinan sepakat. Segelintir pekerjaan rumit adalah pengecualian, diberikan kepada satu DC dalam satu waktu dengan nama peran operations master; rinciannya adalah milik skill, tetapi bentuknya layak disimpan: *hampir semua disalin ke mana-mana, dan beberapa hal memiliki tepat satu pemilik.*

> [!TIP]
> Replikasi menjelaskan misteri kecil yang pernah ditemui setiap pekerja kantor: kata sandi yang diubah di satu meja kadang memerlukan menit untuk bekerja di meja lain. Perubahan itu nyata pada saat ia mendarat di salinan satu pustakawan; ia menjadi benar *di mana-mana* hanya ketika replikasi membawanya. Penundaan yang sama, dibaca dari sisi lain, adalah mengapa akun orang yang pergi yang dinonaktifkan dapat sebentar tetap bekerja di mesin yang jauh — kabarnya memang belum tiba.

Dua konsekuensi mengikuti rancangan pustakawan ini, dan keduanya bergema melalui sisa cabang ini. Pertama, ketersediaan: dengan beberapa DC, satu dapat gagal dan logon berlanjut, itulah sebabnya kantor selalu menjalankan setidaknya dua. Kedua, kesensitifan: setiap DC menyimpan seluruh buku untuk domainnya, termasuk bahan kata sandi terlindungi dari setiap akun di dalamnya. Domain controller karenanya tidak pernah "hanya server" — ia adalah salah satu mesin paling sensitif di gedung, dan skill memperlakukan menjangkaunya sebagai menjangkau kunci kantor itu sendiri.

Lima pekerjaan berpemilik tunggal — peran operations master, biasanya disingkat <mark>peran FSMO</mark> — layak mendapat satu tabel, karena "PDC-nya mati" adalah kalimat yang benar-benar diucapkan kantor:

| Peran | Ruang lingkup | Satu pekerjaan yang dimilikinya |
|---|---|---|
| Schema Master | Forest | Satu-satunya DC yang diizinkan mengubah skema — buku aturan tipe objek dari buku itu |
| Domain Naming Master | Forest | Satu-satunya DC yang diizinkan menambah atau menghapus domain di forest |
| RID Master | Domain | Membagikan blok pengidentifikasi relatif, agar dua DC tidak pernah mencap SID yang sama |
| PDC Emulator | Domain | Otoritas untuk perubahan kata sandi dan penguncian, serta sumber waktu domain |
| Infrastructure Master | Domain | Menjaga referensi grup lintas domain tetap mutakhir |

Baris PDC Emulator menjelaskan dua fakta dari bab ini sebelumnya sekaligus: mengapa kata sandi yang baru diubah diperiksa terhadap satu DC tertentu ketika DC lain belum mendengar kabarnya, dan mengapa jam estate pada akhirnya terlacak kembali ke domain controller — sumber waktu yang diandalkan Kerberos adalah peran ini.

Dua variasi pustakawan melengkapi gambarannya. DC juga dapat menjadi <mark>server katalog global</mark>, menyimpan indeks ringkas seluruh forest di samping buku lengkap domainnya sendiri; sebagian besar DC di estate modern memang demikian. Dan kantor cabang dengan lemari server yang rawan pencurian dapat menjalankan <mark>read-only domain controller</mark>, RODC: pustakawan yang salinan bukunya tidak dapat ditulis, dan yang hanya diizinkan menyimpan bahan kata sandi segelintir akun pilihan di lokasi. Jika mesin itu dicuri, kerugiannya terbatas menurut rancangan — satu-satunya tempat dalam bab ini di mana DC dengan sengaja *bukan* salinan lengkap kuncinya.

Apa yang terjadi ketika DC gagal mengikuti rancangannya. Logon berlanjut terhadap DC yang tersisa — DNS berhenti menyebutkan yang gagal, atau klien beralih ke jawaban berikutnya. Perubahan yang dibuat selama gangguan mengantre dan berdamai ketika DC kembali, karena replikasi dibangun untuk menyelaraskan salinan yang telah menyimpang, bukan menuntut mereka tidak pernah menyimpang. Kegagalan yang benar-benar menyakitkan lebih senyap: DC yang *hidup* tetapi tidak lagi bereplikasi, menjawab pertanyaan dari buku yang basi. Kantor takut pada kegagalan yang keras dan menderita dari yang senyap — pratinjau kecil lain dari tema berulang cabang ini, bahwa keadaan menarik dari sistem adalah keadaan efektifnya, bukan keadaan tampaknya.

Pustakawan, seperti meja layanan yang baik mana pun, memiliki beberapa pintu, dan mengetahui pintu mana yang dipakai percakapan adalah bagian dari membaca jejaknya:

| Layanan pada DC | Port | Yang berjalan melaluinya |
|---|---|---|
| DNS | 53 | Pertanyaan buku telepon dari bagian dua lagi sesudah ini |
| Kerberos | 88 | Permintaan tiket ke KDC |
| LDAP | 389 | Pertanyaan direktori, polos atau bertanda tangan |
| LDAPS | 636 | Pertanyaan yang sama, terenkripsi |
| Katalog global | 3268 (3269 terenkripsi) | Pertanyaan seluruh forest ke indeks ringkas |
| SMB | 445 | Share SYSVOL dan NETLOGON — berkas kebijakan dan skrip logon |
| AD Web Services | 9389 | Saluran yang dipakai modul PowerShell untuk menjangkau buku |

Tidak ada pintu yang mengubah lembar izin di belakangnya; mereka adalah angkutan, bukan hak. Tetapi postur setiap pintu — mana yang terbuka, mana yang menuntut penandatanganan atau enkripsi — adalah konfigurasi yang dicatat penilai pintu demi pintu, karena keluarga-keluarga di bagian terakhir sangat peduli pintu mana yang dibiarkan tidak terkunci.

Di dalam buku, halaman-halaman ditata dalam <mark>partisi</mark> — rincian yang menjelaskan apa yang sebenarnya disalin replikasi. Setiap domain memiliki partisi domainnya sendiri, menyimpan objek domain itu. Satu partisi konfigurasi, dibagi ke seluruh forest, menyimpan peta estate itu sendiri: site, subnet, dan kesepakatan replikasi. Dan satu partisi skema menyimpan buku aturan tipe objek, juga ke seluruh forest. Ketika DC bereplikasi, mereka menyalin partisi demi partisi: DC menyimpan partisi domainnya sendiri secara penuh, konfigurasi dan skema forest selalu, dan — jika ia server katalog global — salinan baca ringkas halaman setiap domain lain juga. "Buku" itu selalu beberapa jilid yang bepergian bersama.

## LDAP: bahasa untuk bertanya kepada rak

> **Ide besar:** Mesin tidak menelusuri buku dengan tangan — mereka menanyakannya dalam LDAP, bahasa kueri yang cukup presisi untuk menjadi temuan tersendiri.

Manusia memakai konsol dan jendela; mesin memakai protokol. <mark>LDAP</mark> — Lightweight Directory Access Protocol, dibakukan sebagai RFC 4511 — adalah bahasa tempat pertanyaan diajukan kepada direktori dan jawaban dikembalikan. Klien terhubung ke domain controller (pada port 389 untuk LDAP polos, 636 untuk bentuk terenkripsi, LDAPS), membuktikan siapa dirinya — langkah itu disebut binding — lalu mencari: "beri saya setiap objek yang cocok dengan uraian ini, dan tunjukkan atribut-atribut ini dari masing-masing."

Setiap pertanyaan berawal dari alamat. Alamat lengkap objek adalah <mark>nama terbedakannya</mark> (distinguished name), DN dari tabel sebelumnya, yang terbaca seperti petunjuk arah melalui wadah — mulai dari orangnya, naik melalui OU-nya, tiba di domain:

```text
CN=Lab User 01,OU=Lab Users,DC=lab,DC=local
```

Bacalah dari kanan ke kiri untuk perjalanannya: di dalam domain `lab.local` (`DC=lab,DC=local`), di dalam wadah `OU=Lab Users`, duduk objek `CN=Lab User 01`. Pertanyaannya sendiri ditulis sebagai <mark>filter pencarian</mark>, dan yang asli tampak seperti ini:

```text
(&(objectCategory=person)(objectClass=user)(sAMAccountName=lab.user01))
```

Dibongkar dengan kata-kata sederhana, dari kiri ke kanan:

- `&` berarti *dan*: setiap kondisi di dalam kurung harus berlaku sekaligus. (Saudaranya adalah `|` untuk *atau* dan `!` untuk *bukan*.)
- `(objectCategory=person)` menanyakan objek yang difilekan direktori di bawah kategori "person".
- `(objectClass=user)` mempersempit itu ke objek pengguna sungguhan, sebagai lawan dari kontak atau entri berbentuk orang lainnya.
- `(sAMAccountName=lab.user01)` mempersempitnya ke tepat satu akun — identitas uji di domain lab, dipakai di seluruh bab ini.

Jadi seluruh filter menanyakan satu pertanyaan kecil yang presisi: *objek pengguna untuk akun bernama lab.user01, tolong.* Filter juga dapat menanyakan pertanyaan yang sangat besar — setiap komputer yang belum logon dalam setahun, setiap akun yang kata sandinya tidak pernah kedaluwarsa — dan rentang itulah, dari satu halaman ke seluruh rak, yang membuat LDAP menjadi instrumen enumerasi seluruh cabang ini. Pertanyaan yang sama, diajukan dari terminal Linux atau macOS dengan alat standar `ldapsearch`, adalah:

```bash
ldapsearch -x -H ldap://dc01.lab.local -D "lab.user01@lab.local" -W -b "DC=lab,DC=local" "(&(objectCategory=person)(objectClass=user))" sAMAccountName memberOf
```

Flag-flagnya, diberi label dengan jujur:

- `-x` — gunakan bind kata sandi sederhana alih-alih mekanisme yang dinegosiasikan.
- `-H` — alamat pustakawan yang ditanya: domain controller dari domain lab.
- `-D` — siapa yang bertanya: akun uji lab, disebutkan dengan UPN-nya.
- `-W` — tanyakan kata sandi akun itu alih-alih menuliskannya ke dalam perintah.
- `-b` — basis pencarian: mulai dari puncak domain lab dan lihat ke bawah dari sana.
- Teks yang dikutip adalah filternya sendiri, dan kata-kata sesudahnya — `sAMAccountName memberOf` — menyebutkan atribut yang dibawa kembali.

Dan pertanyaan yang sama dari Windows, di mana alat kantor itu sendiri adalah modul Active Directory untuk PowerShell:

```powershell
Get-ADUser -Identity lab.user01 -Properties DisplayName, MemberOf, PasswordLastSet
```

Satu cmdlet, hanya parameter asli: `-Identity` menyebutkan akunnya, dan `-Properties` menyebutkan atribut tambahan yang dikembalikan melampaui kumpulan bawaan kecil. Rute PowerShell menjangkau DC melalui saluran layanan direktori Windows alih-alih LDAP mentah, tetapi buku yang ditanya, dan lembar izin yang mengatur jawabannya, adalah sama. Dua pintu, satu pustakawan.

> [!NOTE]
> Salurannya lebih penting daripada dulu. Jawaban LDAP polos dapat berjalan tanpa perlindungan, dan DC yang menerima permintaan tanpa tanda tangan dan tanpa segel membiarkan tetangga jaringan mengutak-atik atau merelay-nya — itulah sebabnya penerapan modern mendorong LDAPS, penandatanganan LDAP, dan channel binding, dan mengapa Windows Server 2025 mewajibkan penandatanganan LDAP secara bawaan pada penerapan baru. Aturan skill adalah mencatat postur setiap DC sebagaimana ditemukan, host demi host, alih-alih mengasumsikan estate cocok dengan bawaan tahun mana pun.

Tiga penyempurnaan melengkapi gambaran LDAP. Pertama, *ruang lingkup*: pencarian menyebutkan bukan hanya titik awal dan filter, tetapi seberapa dalam melihat — hanya objek basisnya sendiri, anak-anak langsungnya, atau seluruh subtree di bawahnya. Kebanyakan pertanyaan nyata adalah pertanyaan subtree, itulah sebabnya basis pada contoh di atas adalah puncak domain. Kedua, katalog global menjawab pada portnya sendiri (3268, atau 3269 terenkripsi): bahasa yang sama, dialamatkan ke indeks ringkas alih-alih buku satu domain, ketika pertanyaannya bersifat seluruh forest. Ketiga, LDAP bukan hanya-baca: protokol yang sama menambah, mengubah, mengganti nama, dan menghapus objek, yang persisnya mengapa bagian gerbang menegaskan bahwa *penulisan* direktori adalah kelas tindakan yang berbeda dari pembacaan direktori, digerbangi terpisah dan diarahkan ke objek uji.

Filter kedua menunjukkan rentang bahasanya — yang ini menanyakan mesin-mesin rak yang terlupakan:

```text
(&(objectClass=computer)(lastLogonTimestamp<=133460064000000000))
```

Bahan barunya adalah perbandingannya: `<=` terhadap stempel waktu yang disimpan sebagai hitungan tick 100-nanodetik sejak tahun 1601, cara asli direktori menulis waktu. Dengan kata-kata: *setiap objek komputer yang logon terakhirnya lebih tua dari tanggal ini.* Dijalankan dengan jujur terhadap estate nyata, satu baris itu mengembalikan workstation basi dan server yang sudah dinonaktifkan-tetapi-tidak-pernah-dihapus yang menggemukkan hitungan jalur dan membingungkan inventaris — instruksi skill untuk melaporkan populasi aktif dan basi secara terpisah berawal dari filter yang sangat mirip dengan ini.

Binding layak mendapat kalimat jujurnya sendiri, karena di sanalah LDAP bertemu gerbang. *Bind* adalah membuka percakapan dengan membuktikan siapa yang bertanya — biasanya dengan akun domain, seperti pada contoh di sini. Cerita rakyat direktori lama mengingat <mark>bind anonim</mark>, pertanyaan yang diajukan tanpa identitas sama sekali; AD modern menolak atau sangat membatasinya, dan enumerasi era SAM lama yang pernah dimungkinkannya kini dilaporkan, ketika berhasil, sebagai temuan postur warisan alih-alih teknik. Bawaan yang penting hari ini adalah yang sudah dinyatakan: identitas biasa yang *terautentikasi* dapat membaca sebagian besar buku. Itulah pusat gravitasi rancangannya, dan baik keluarga enumerasi maupun pertahanan di cabang ini dibangun di sekitarnya.

## DNS: buku telepon yang menemukan para pustakawan

> **Ide besar:** Sebelum mesin mana pun dapat mengajukan pertanyaan kepada direktori, ia harus terlebih dahulu menemukan pustakawan — dan menemukan adalah pekerjaan DNS.

Active Directory tidak dapat dipisahkan dari <mark>DNS</mark>, Domain Name System — buku telepon internet, yang mengubah nama menjadi alamat. Nama domain AD *adalah* nama DNS: `lab.local` adalah nama domain sekaligus zona DNS, dan perkawinannya jauh lebih dalam daripada penamaan. Stasiun kerja yang baru bangun mengetahui nama domainnya tetapi tidak alamat DC mana pun. Ia menemukan pustakawannya dengan menanyakan DNS jenis pertanyaan yang sangat spesifik.

Record DNS biasa menjawab "berapa alamat mesin bernama ini?" AD memerlukan pertanyaan yang lebih kaya: "mesin mana yang menawarkan *layanan ini* untuk *domain ini*?" Tipe record yang dibangun persis untuk itu adalah <mark>record SRV</mark> — record layanan, yang menjawab dengan nama server yang menyediakan layanan, agar penanya kemudian dapat mencari alamat dan terhubung. Domain controller mendaftarkan record SRV untuk setiap layanannya pada saat mereka mulai:

| Nama SRV yang ditanyakan klien | Yang dicari klien |
|---|---|
| `_ldap._tcp.dc._msdcs.lab.local` | Domain controller yang menawarkan LDAP untuk domain lab |
| `_kerberos._tcp.dc._msdcs.lab.local` | Key Distribution Center untuk meminta tiket |
| `_gc._tcp.lab.local` | Server katalog global, untuk pencarian seluruh forest |
| `_ldap._tcp.Default-First-Site-Name._sites.dc._msdcs.lab.local` | Domain controller di site klien sendiri — pustakawan terdekat |

Jadi logon pagi, dalam urutan sebenarnya, adalah: stasiun kerja menanyakan DNS record SRV LDAP domainnya; DNS menyebutkan DC-DC itu; stasiun kerja memilih satu — mengutamakan milik sitenya sendiri, karena <mark>site</mark> di AD hanyalah peta direktori tentang jaringan mana yang secara fisik berdekatan satu sama lain — dan hanya sesudah itu pertanyaan LDAP dan tiket Kerberos dimulai. DNS bukanlah layanan sampingan yang kebetulan dipakai AD. Ia adalah langkah depan setiap interaksi, itulah sebabnya DNS yang rusak membuat logon gagal dengan cara yang tampak persis seperti kata sandi yang rusak, dan mengapa skill mencantumkan record DNS di antara sumber peta jaringan yang pertama dan paling senyap: data zona menyebutkan host dan server terlupakan yang tidak diingat inventaris lain.

> [!WARNING]
> Pegang ketergantungan itu ke dua arah. Pembela yang "hanya mengubah DNS" telah menjatuhkan logon seluruh kantor, karena setiap pencarian DC di gedung mengalir melalui record SRV itu. Dan penilai yang melewatkan DNS sedang melewatkan direktori terbitan estate sendiri tentang di mana server terpentingnya tinggal — buku telepon adalah bagian dari peta, bukan lampirannya.

Record-record itu tidak muncul dengan sihir. DNS terintegrasi AD menerima <mark>pembaruan dinamis</mark>: ketika domain controller mulai, ia mendaftarkan record SRV-nya sendiri; ketika stasiun kerja bergabung, ia mendaftarkan record alamatnya sendiri. Buku telepon ditulis oleh entrinya sendiri, terus-menerus, itulah sebabnya ia tetap mutakhir di estate yang sehat — dan mengapa record basi, yang menunjuk ke DC yang dinonaktifkan atau alamat yang dipakai ulang, adalah kesalahan keandalan sekaligus fakta yang layak dicatat pada peta estate mana pun. Record yang dibaca penilai di DNS, hampir semuanya, ditempatkan di sana oleh mesin-mesin itu sendiri.

Site membentuk jawabannya. <mark>Site</mark> AD adalah kumpulan rentang jaringan bernama — subnet — yang secara fisik berdekatan dan terhubung dengan baik: satu kantor, satu kampus, satu pusat data. Ketika stasiun kerja menanyakan DNS domain controller, jawabannya dibobotkan ke arah DC sitenya sendiri, sehingga kantor cabang berbicara dengan pustakawan lokalnya alih-alih melintasi tautan lambat ke kantor pusat. Peta site yang sama mengarahkan replikasi antar DC: sering dan langsung di dalam site, terjadwal dan terkompresi antar site. Geografi, di AD, bukanlah komentar — ia adalah konfigurasi, dan ia disimpan di buku seperti semua yang lain.

Jawaban dari buku telepon juga *disimpan sementara* (cached): stasiun kerja mengingat DC mana yang melayaninya dengan baik dan bertanya ke sana dulu lain kali, dan jawaban DNS membawa masa berlaku yang sesudahnya harus diambil segar. Penyimpanan sementara itulah sebabnya DC yang benar-benar baru dapat memerlukan sedikit waktu untuk mulai menerima logon — buku catatan estate masih memegang halaman kemarin — dan mengapa nama DC yang dinonaktifkan dapat bertahan dalam perilaku setelah ia lenyap dari zona. Tidak satu pun dari ini adalah kerusakan; ia adalah fisika biasa buku telepon terdistribusi, dan ia menjelaskan separuh dari semua misteri "kami mengubahnya satu jam lalu" dalam pekerjaan direktori.

## Group Policy: aturan yang didorong dari pusat

> **Ide besar:** Direktori yang mengenal semua orang juga dapat *menginstruksikan* semua orang — Group Policy adalah cara aturan pusat menjangkau setiap meja tanpa mengunjungi satu pun dari mereka.

Mengetahui siapa semua orang menyelesaikan separuh masalah kantor. Separuh lainnya adalah perilaku: empat ratus mesin harus mengunci layarnya, menuntut kata sandi yang layak, menolak protokol kuno, dan memetakan drive bersama yang sama — dan tetap seperti itu setelah pembangunan ulang, pembaruan, dan pengutak-atikan lokal yang antusias. Jawaban AD adalah <mark>Group Policy</mark>: pengaturan yang ditulis satu kali, secara terpusat, dan diterapkan secara otomatis oleh mesin-mesin itu sendiri.

Unitnya adalah <mark>Group Policy Object</mark> — GPO dari tabel objek — bundel pengaturan yang disimpan sebagai objek di direktori, dengan berkasnya disimpan pada DC dalam folder bersama yang dapat dibaca setiap mesin domain. GPO tidak melakukan apa pun duduk sendirian; ia berlaku ketika ia *ditautkan* ke wadah, dan kemudian ia berlaku pada pengguna atau komputer di dalam wadah itu:

| Ditautkan pada | Yang menerima pengaturan |
|---|---|
| Site | Setiap mesin dan pengguna di lokasi fisik itu |
| Domain | Semua orang di domain, kecuali tautan yang lebih dekat mengatakan sebaliknya |
| Unit organisasi | Hanya objek departemen atau tim itu — pilihan yang biasa dan presisi |

Pengaturan yang didorong kantor biasa dengan cara ini, untuk membuat abstraksinya konkret:

- Aturan kata sandi: panjang minimum, riwayat, dan kebijakan penguncian dari bagian gerbang.
- Penguncian layar dan perilaku sesi: kunci setelah sepuluh menit diam, di mana-mana, tanpa pengecualian per meja.
- Drive bersama dan printer mana yang muncul ketika pengguna logon.
- Program mana yang boleh berjalan, aturan firewall mana yang berlaku, protokol mana yang dimatikan karena terlalu tua untuk dipercaya.
- Skrip logon dan tugas terjadwal yang ingin dijalankan pusat pada mesin dalam ruang lingkup.

Mesin mengumpulkan instruksinya saat logon dan menyegarkannya secara berkala di latar belakang, menanyakan DC GPO mana yang berlaku padanya dan menerapkan bundel itu berurutan, wadah yang lebih dekat umumnya mendapat kata terakhir atas yang lebih jauh. Pengalaman dari meja tidak terlihat — mesin Anda begitu saja *terkonfigurasi* dengan cara perusahaan — dan ketidakterlihatan itu adalah tujuannya.

> [!IMPORTANT]
> Sekarang baca Group Policy dengan kacamata lembar izin dari sebelumnya. GPO adalah objek; objek memiliki lembar izin; dan siapa pun yang memegang hak *tulis* pada GPO yang tertaut luas — atau hak menautkan GPO mereka sendiri ke OU istimewa — memegang, pada dasarnya, kuasa mendorong pengaturan atau kode ke setiap mesin dalam ruang lingkup itu. Skill menyebut Group Policy *pengganda* pada temuan hak apa pun persis karena alasan ini: satu entri ceroboh pada satu lembar menjadi instruksi pada seribu meja. Tidak ada dari ini yang mengharuskan sistem kebijakannya rusak. Ia adalah rancangan dorong-dari-pusat, bekerja sebagaimana dibangun, diarahkan oleh siapa pun yang diizinkan lembar-lembar itu.

Ketika beberapa GPO berlaku pada mesin yang sama, mereka diterapkan dalam urutan tetap — pengaturan lokal dulu, lalu site, lalu domain, lalu OU, dengan penulis sesudahnya umumnya menang atas yang sebelumnya — dan dua penyempurnaan membiarkan administrator membengkokkan aliran itu dengan sengaja. <mark>Penyaringan keamanan</mark> (security filtering) mempersempit GPO yang tertaut hanya ke grup yang disebutkannya, sehingga kebijakan yang tertaut ke seluruh OU tetap dapat mendarat hanya pada tim yang ditujunya. Dan pewarisan dapat diblokir pada OU, atau ditimpa oleh tautan yang ditandai *enforced* dari atas — sistem konstitusional kecil berisi blokir dan timpaan yang memutuskan, untuk setiap mesin, suara pusat yang mana dari beberapa suara yang mendapat kata terakhir. Membaca kebijakan *efektif* mesin berarti menyelesaikan semua itu, bukan membaca satu GPO mana pun — pelajaran hak efektif yang sama seperti lembar izin, memakai kostum kedua.

Satu fakta penyimpanan lagi, karena tabel enumerasi skill menyebutkannya secara langsung: berkas kebijakan itu sendiri tinggal di <mark>SYSVOL</mark>, folder yang dibagikan setiap DC dan dapat dibaca setiap pengguna domain, menurut rancangan — mesin harus dapat mengambil instruksinya. Apa pun yang sensitif yang tertinggal dalam skrip logon atau berkas kebijakan lama di SYSVOL karenanya diterbitkan ke seluruh kantor, dan sisa-sisa semacam itu adalah temuan, bukan keingintahuan. Nampan keluar pusat adalah rak publik.

Setiap domain lahir dengan dua kebijakan yang sudah tertulis, dan nama mereka layak diketahui karena laporan terus-menerus mengutipnya. <mark>Default Domain Policy</mark> adalah tempat aturan kata sandi dan penguncian seluruh domain tinggal — angka-angka yang bagian gerbang suruh Anda pelajari sebelum penebakan apa pun. <mark>Default Domain Controllers Policy</mark> mengatur para pustakawan itu sendiri: siapa yang boleh logon kepada mereka, apa yang mereka audit, bagaimana mereka berperilaku. Keduanya adalah GPO biasa di bawah aturan biasa — tertaut tinggi, diwarisi luas, dapat diedit oleh siapa pun yang diizinkan lembar mereka — itulah sebabnya "siapa yang dapat mengedit kebijakan bawaan" adalah salah satu pertanyaan pertama yang dipelajari pembaca buku yang cermat untuk diajukan.

## Kerberos, pada tingkat kisah: tiket dan KDC

> **Ide besar:** Kerberos membiarkan Anda membuktikan siapa diri Anda sepanjang hari tanpa kata sandi Anda bepergian sepanjang hari — Anda membawa tiket sebagai gantinya, dan tiketlah yang diperiksa server.

Satu masalah tersisa. Jika kata sandi Anda harus dikirim ke setiap server yang Anda sentuh — server berkas, server surat, wiki — maka setiap server itu, dan setiap jalur jaringan di antaranya, akan menjadi tempat kata sandi Anda dapat ditangkap. <mark>Kerberos</mark>, protokol autentikasi di jantung AD (dibakukan sebagai RFC 4120), ada untuk membuat itu tidak perlu. Bentuknya adalah ruang penitipan mantel. Anda tidak membawa mantel Anda mengelilingi teater sepanjang malam, dan Anda tidak terus-menerus membuktikan ulang kepemilikannya; Anda menyerahkannya satu kali, menerima tiket penitipan, dan tiket penitipan itulah yang Anda tunjukkan.

Staf teater di sini adalah <mark>Key Distribution Center</mark>, KDC — layanan yang berjalan pada setiap domain controller, dalam dua paruh yang sebenarnya satu meja: paruh yang memeriksa kata sandi, dan paruh yang menerbitkan tiket untuk layanan. Upacara paginya, langkah demi langkah:

1. Anda mengetik kata sandi saat logon. Mesin Anda membuktikannya kepada KDC — tanpa mengirim kata sandi itu sendiri melintasi kabel — dan KDC menjawab dengan tiket penitipan utama: <mark>ticket-granting ticket</mark>, TGT. Anggap ia sebagai tangan bercap di pintu tempat acara: *orang ini check-in dengan benar; percayai mereka selama beberapa jam berikutnya.*
2. Kemudian, Anda membuka drive bersama. Mesin Anda dengan senyap menunjukkan TGT kepada paruh tiket KDC dan meminta tiket ke satu server berkas itu.
3. KDC mengembalikan <mark>tiket layanan</mark> (service ticket): catatan tersegel, hanya dapat dibaca oleh server berkas itu, yang mengatakan siapa Anda dan grup mana yang Anda ikuti.
4. Mesin Anda menghadirkan tiket layanan kepada server berkas. Server membuka segelnya — yang hanya dapat dibuat olehnya dan KDC — mempercayai isinya, dan membiarkan Anda masuk dengan tepat hak Anda. Kata sandi Anda tidak pernah bepergian, dan server berkas tidak pernah harus menanyakan apa pun kepada DC.

```mermaid
flowchart TD
    U["You, at your desk machine"]
    K["KDC - on the domain controller"]
    F["File server"]
    U -->|"1 - prove the password once"| K
    K -->|"2 - ticket-granting ticket"| U
    U -->|"3 - show the TGT, ask for the file server"| K
    K -->|"4 - service ticket"| U
    U -->|"5 - present the service ticket"| F
    F -->|"6 - access under your rights"| U
```

```diff
- Kerberos sends your password to every server you use
+ Kerberos sends tickets — the password itself stays with the KDC
```

Dua rincian melengkapi kisah ini dengan jujur. Pertama, segelnya: tiket layanan dilindungi dengan kunci *akun layanan itu sendiri* — kunci akun tempat layanan berjalan — itulah sebabnya KDC tidak pernah perlu memanggil layanan, dan mengapa, seperti dikatakan skill, kata sandi, hash, dan kunci tiket adalah aset yang setara pada masa hidup yang berbeda: masing-masing dapat menggantikan identitas sampai ia diubah atau kedaluwarsa. Kedua, daftar grup di dalam tiket adalah cara server berkas mengetahui hak Anda tanpa pencarian kedua — tiket bukan hanya bukti nama, ia adalah salinan portabel fakta otorisasi Anda, dicap oleh KDC.

> [!NOTE]
> Kerberos berjalan di atas jam. Tiket membawa masa hidup, dan kedua ujung percakapan harus sepakat tentang waktu dalam toleransi kecil — lima menit secara bawaan dalam kebijakan Kerberos Microsoft. Inilah sebabnya tugas senyap domain controller lainnya, berperan sebagai sumber waktu estate, penting: mesin yang jamnya menyimpang terlalu jauh tidak mendapat kesalahan misterius, ia mendapat *penolakan*, dengan benar, oleh protokol yang tidak dapat membedakan penyimpangan dari pemalsuan.

Ini dengan sengaja hanya tingkat kisah. Upacara lengkapnya — tipe pesan, pilihan enkripsi di dalam tiket, pra-autentikasi, delegasi dalam tiga rasanya, dan keluarga cara setiap potong telah dibengkokkan, dari meminta tiket layanan yang dapat dipecahkan sampai memalsukan tiket secara langsung — adalah daun terencana `kerberos-explained` pada ranting yang sama ini, dan kedalaman operatornya tinggal di skill. Yang perlu dibawa bab ini ke depan hanyalah bentuknya: *kata sandi tetap di rumah, tiket bepergian, dan siapa pun yang memegang kunci yang tepat dapat mencetak kepercayaan.* Saudara tuanya, NTLM — protokol tanya-jawab yang lebih sederhana yang sebagian besar digantikan Kerberos — bertahan di sudut-sudut sebagian besar estate, dan kelemahan berbentuk relay-nya adalah bagian dari tur di bagian terakhir.

Dua jenis tiket, berdampingan:

| Tiket | Diterbitkan oleh | Dihadirkan kepada | Yang didapatkannya untuk Anda |
|---|---|---|---|
| Ticket-granting ticket (TGT) | KDC, setelah pembuktian kata sandi | KDC itu sendiri | Hak meminta tiket layanan tanpa membuktikan kata sandi lagi |
| Tiket layanan | KDC, dengan menunjukkan TGT | Satu layanan yang disebutkan namanya | Masuk ke layanan itu, dengan hak Anda, selama masa hidup tiket itu |

Masa hidup adalah kebijakan, bukan fisika: TGT di domain bawaan bertahan sepuluh jam, dapat diperbarui selama berhari-hari, dan tiket layanan hidup tidak lebih lama dari TGT di belakangnya. Ketika TGT kedaluwarsa, upacara pagi berjalan lagi. Angka-angka itu diatur dalam buku aturan pusat yang sama seperti semua yang lain — dan skill mencatat satu pengecualian yang dikeraskan dengan namanya: anggota grup Protected Users (RID 525) mendapat TGT yang dibatasi empat jam, tanpa NTLM, tanpa enkripsi yang lebih lemah, dan tanpa delegasi, karena estate telah memutuskan identitas-identitas itu layak direpotkan.

Satu langkah upacara layak mendapat pandangan yang lebih sederhana, karena seluruh keluarga serangan tumbuh dari ketidakhadirannya. Pada langkah satu, mesin biasanya membuktikan pengetahuan kata sandi *sebelum* KDC menyerahkan apa pun yang dapat diserang — itulah <mark>pra-autentikasi</mark>. Akun dapat diberi flag untuk melewatkannya, sisa dari perangkat lunak yang sangat lama. Untuk akun semacam itu, siapa pun yang hanya mengetahui namanya dapat meminta jawaban Kerberos pertama dan menyerang bahan di dalamnya secara luring, dengan santai, tanpa kontak lebih lanjut dengan DC. Temuannya, sebagaimana dibingkai skill, berdiri di atas konfigurasinya saja: flag itu dapat dienumerasi dengan pembacaan direktori, setiap akun yang membawanya memerlukan pemilik dan alasan, dan pembuktian kemampupecahan dilakukan pada satu akun, bukan seluruh kumpulan.

Satu catatan jujur terakhir tentang jahitan lemah upacara ini, karena tingkat kisah tidak boleh menjualnya berlebihan. Pembuktian kata sandi pada langkah satu adalah momen terkuat pagi itu; semua sesudahnya berjalan di atas *kepemilikan* — atas TGT, atas tiket layanan, atas sesi mesin itu sendiri. Siapa pun yang mencuri tiket dari memori mesin memegang identitas selama sisa masa hidup tiket, tanpa pernah mempelajari kata sandinya. Itu bukan cacat dalam kisah; ia adalah pertukaran kisah ini, dinyatakan dalam istilah skill sebagai tiket, hash, dan kunci adalah aset yang setara pada masa hidup yang berbeda. Itulah juga sebabnya kebiasaan penjenjangan di separuh pembela — identitas mahkota tidak pernah turun ke mesin biasa — sama pentingnya dengan aturan kata sandi mana pun di buku.

## Satu logon pagi, dari ujung ke ujung

> **Ide besar:** Setiap potong mesin dalam bab ini menyala dalam sembilan puluh detik pertama hari kerja — logon adalah tempat seluruh direktori tampil sekaligus.

Rakitlah sekarang, berurutan, dengan pemeran bab ini pada tempatnya. Seorang pengguna — sebut ia Sari, akun biasa dalam pengertian lab, rekan `lab.user01` — duduk di stasiun kerja yang belum pernah ia pakai sebelumnya dan mengetik kata sandinya. Apa yang terjadi berikutnya, ketukan demi ketukan:

1. Stasiun kerja bangun sudah mengetahui nama domainnya, dan menanyakan DNS record SRV domain itu — *siapa pustakawan domain ini, di dekat site ini?* DNS menyebutkan domain controller site itu.
2. Stasiun kerja memilih satu DC dan membuka percakapan LDAP, melakukan bind sebagai dirinya sendiri — mesin juga berautentikasi — untuk memastikan keadaan tanahnya.
3. Kata sandi Sari dibuktikan kepada KDC DC itu, melalui pra-autentikasi Kerberos. KDC memeriksa objek akun: aktif, tidak terkunci, kata sandi mutakhir. Ia menerbitkan TGT untuk mesinnya.
4. Stasiun kerja menanyakan direktori, melalui LDAP, fakta yang dibutuhkan logon: keanggotaan grup Sari, jalur profilnya, kebijakan yang berlaku padanya dan pada mesin ini.
5. Group Policy tiba dari SYSVOL pada DC: pengaturan mesin dulu, lalu pengaturan pengguna — drive dipetakan, kunci layar dipersenjatai, aturan kantor dibuat lokal.
6. Sari membuka share tim. Mesinnya menunjukkan TGT kepada KDC, menerima tiket layanan untuk server berkas, dan menghadirkannya; server berkas membuka segelnya, membaca grupnya dari tiket, dan memeriksa lembar izinnya sendiri.
7. Ia membuka suratnya. Tarian yang sama, tiket layanan yang berbeda, tanpa kata sandi diketik, tanpa kata sandi dikirim.
8. Di tengah pagi, administrator di gedung lain menonaktifkan akun basi pada DC berbeda. Replikasi membawa perubahan; dalam hitungan menit setiap pustakawan di estate memberikan jawaban baru.

Tidak satu pun dari delapan ketukan itu adalah produk terpisah. Ia adalah satu sistem: DNS menemukan, LDAP bertanya, Kerberos menjamin, kebijakan menginstruksikan, replikasi menyepakati. Ketika satu ketukan saja salah konfigurasi — record SRV basi, lembar yang permisif, akun berflag, jam yang menyimpang — kegagalannya muncul di suatu tempat dalam sembilan puluh detik ini, memakai penyamaran. Belajar berjalan logon perlahan adalah yang mengubah "jaringannya mati" menjadi diagnosis, dan ia adalah jalan yang sama, dibaca dari sisi lain, yang diubah tur tingkat peta di bagian-bagian berikutnya menjadi jalur.

Satu kata Kerberos sengaja dibiarkan sebagai penanda arah, karena tur di akhir bab ini menyebutkan satu keluarga dengan namanya: <mark>delegasi</mark>. Kadang layanan harus bertindak *untuk* Anda — server wiki mengambil dari server berkas atas nama Anda, sehingga server berkas dapat menerapkan hak Anda alih-alih hak wiki. Kerberos dapat meminjamkan identitas Anda ke depan dengan cara ini, dalam beberapa kekuatan, dari "ke layanan mana pun sama sekali" turun ke "hanya ke satu layanan bernama ini." Bentuk terkuat hampir tidak termasuk di mana pun; bentuk sempitnya sah dan umum. Perlakuan lengkapnya — rasa, penanda, dan pembuktian — tinggal di skill dan daun terencana `kerberos-explained`; fakta fondasinya hanyalah bahwa peminjaman itu ada, dikonfigurasi per akun dan per mesin, dan dicatat di buku seperti semua yang lain.

## Trust: direktori yang setuju saling percaya

> **Ide besar:** Trust adalah satu direktori yang menerima kata direktori lain tentang siapa orang-orangnya — berkuasa, berarah, dan tidak pernah menjadi tembok dengan sendirinya.

Perusahaan bergabung, berpisah, dan bermitra, dan direktori harus mengatasinya. <mark>Trust</mark> adalah kesepakatan tercatat antara dua domain: domain yang *mempercayai* (trusting) setuju menerima autentikasi yang dilakukan oleh domain yang *dipercaya* (trusted), sehingga pengguna yang akunnya tinggal di sana dapat diberi akses ke sumber daya di sini, dengan hak yang ditetapkan di sini. Direktori asal orang itu tetap menjamin siapa mereka; sisi yang mempercayai memutuskan apa yang boleh dilakukan identitas itu. Di dalam satu forest, trust bersifat otomatis: setiap domain mempercayai induknya, dua arah, dan kepercayaan itu berantai — induk mempercayai anak, anak mempercayai cucu — yang merupakan satu alasan lagi mengapa forest, bukan domain, adalah batasnya. Antar forest, dan dengan perusahaan luar, trust dibuat dengan sengaja, satu kesepakatan dalam satu waktu.

Sifat-sifat yang memutuskan apa yang sebenarnya dilakukan trust:

| Sifat trust | Yang diputuskannya | Sinyal yang layak dicatat |
|---|---|---|
| Arah | Masuk, keluar, atau keduanya — sisi mana yang dapat berautentikasi di mana | Trust dua arah yang dibicarakan seolah satu arah |
| Transitivitas | Apakah kepercayaan berantai ke depan ke mitra terpercaya sisi lain sendiri | Domain anak yang diasumsikan terisolasi dari akar forest-nya |
| Autentikasi selektif | Apakah hanya komputer bernama yang menerima logon sisi lain, atau semuanya | Autentikasi seluruh trust yang dibiarkan menyala di tempat kontrol komputer bernama ditujukan |
| Penyaringan SID | Apakah nomor identitas asing dilucuti dari tiket lintas trust | Penyaringan dinonaktifkan pada batas yang diasumsikan keras |

Satu mekanisme dalam tabel itu layak mendapat kalimat kata-kata sederhananya sendiri. Akun membawa SID-nya, dan akun yang dimigrasi dari domain lama kadang membawa *SID lamanya* serta sebagai riwayat — pembukuan yang biasanya tidak berbahaya. Melintasi trust dengan penyaringan mati, entri riwayat yang menyebutkan grup istimewa di sisi yang mempercayai dapat dipercaya seolah keanggotaan mutakhir: identitas kemarin, dihormati hari ini, di gedung tempat ia tidak lagi termasuk. Disiplin skill adalah membuktikan hal semacam itu dari sifat trust dan akun uji, jangan pernah dengan memigrasi pengguna nyata — tetapi pertanyaan konfigurasinya adalah yang kini dapat diajukan setiap pembaca pada trust mana pun yang ditemuinya: *arah mana, seberapa jauh kepercayaan berantai, dan apa yang disaring dalam perjalanan?*

Trust datang dalam dua cuaca. <mark>Forest trust</mark> menggabungkan dua forest utuh dan dapat transitif melintasi domain masing-masing sisi. <mark>External trust</mark> menggabungkan dua domain spesifik, tidak pernah transitif, dan adalah instrumen yang lebih tua dan lebih sempit — sering sisa migrasi yang selesai bertahun-tahun lalu. Keduanya didokumentasikan secara bergantian di banyak estate dan berperilaku cukup berbeda, itulah sebabnya tabel trust skill bersikeras mencatat tipenya sebagaimana ditemukan alih-alih sebagaimana diingat.

Trust juga memiliki kata sandi, seperti akun mana pun: kedua sisi berbagi akun trust yang kata sandinya dirotasi otomatis sesuai jadwal. Trust yang kata sandinya kuno — diatur dengan tangan selama migrasi yang sudah lama terlupakan dan tidak pernah dirotasi sejak itu — adalah fakta kecil dengan bayangan panjang, dan ia termasuk dalam register yang sama seperti setiap kredensial basi lain dalam bab ini. Trust, dengan kata lain, bukanlah pipa ledeng yang dipasang satu kali dan dilupakan. Mereka adalah identitas, dengan kebersihan, dan mereka muncul di peta sebagai tepi *dengan arah yang digambar padanya* — catatan tanpa arah bahwa "trust ada" tidak dapat mendukung klaim tentang jalur ke arah mana pun.

Penggabungan membuat trust konkret. Perusahaan A membeli Perusahaan B; pada hari Senin, insinyur B memerlukan share berkas A, sementara administrator A cukup wajar tidak menginginkan seluruh estate B layak-dipercaya secara bawaan. Trust yang dibuat untuk ini adalah objek yang sengaja dan tercatat: mungkin satu arah, sehingga orang B dapat diberi sumber daya A sementara akun A tidak mendapat apa pun di B; mungkin dengan autentikasi selektif, sehingga logon B hanya diterima pada server proyek yang disebutkan namanya dan tidak di tempat lain. Setiap sifat dalam tabel di atas adalah tombol pada satu kesepakatan itu. Mode kegagalan yang diawasi skill bukanlah keberadaan trust melainkan penyimpangannya: proyek berakhir, perusahaan sepenuhnya bergabung atau sepenuhnya berpisah, dan kesepakatan itu — arahnya murah hati, penyaringannya mati, kata sandinya kuno — tetap ada di buku, dipercaya oleh mesin yang telah melupakan rapat tempat ia disepakati.

## Di mana jalur penyalahgunaan menempel: tur tingkat peta

> **Ide besar:** Tidak ada isi bagian ini yang merupakan fitur rusak — penyalahgunaan di direktori adalah hak biasa, dirantai dengan sabar, dan rantainya hanya terlihat di peta.

Semua yang sejauh ini adalah mesin sah yang melakukan pekerjaan rancangannya. Jadi di mana penyerang masuk? Pengamatan pendirian skill menjawabnya: sebagian besar kompromi direktori bukanlah eksploitasi perangkat lunak. Mereka adalah fitur sah, dikonfigurasi secara permisif selama bertahun-tahun — akun layanan dengan kata sandi lemah, lembar izin yang tidak diingat siapa pun pernah diberikan, delegasi yang diatur untuk proyek yang sudah berakhir — dan keuntungan penyerang adalah *transitivitas*. Tidak ada satu kesalahan konfigurasi pun yang perlu menyerahkan domain. Rantai hak biasa tersusun menjadi jalur: baca properti, atur ulang kata sandi, tulis nama layanan, kendalikan grup yang mengendalikan komputer. Pembela melihat pengaturan individual. Graf melihat rantainya.

```mermaid
graph TD
    A["An ordinary low-privilege account"]
    B["A group nobody audited, nested inside another"]
    C["A write right on a service account"]
    D["That service accounts password, recovered offline"]
    E["Local administrator on one server"]
    G["A privileged operators session on that server"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> G
```

Baca diagram itu sebagai seluruh cabang dalam bentuk mini. Setiap panah adalah fitur biasa yang terdokumentasi dari bab ini sebelumnya — penyusunan grup bersarang, lembar izin, tiket layanan yang diminta melalui Kerberos, sesi logon. Jalur hanya ada ketika panah-panah itu digambar *bersama*, itulah sebabnya metode skill adalah graph-first: enumerasi direktori menjadi peta, lalu buktikan satu jalur dalam satu waktu, lompatan demi lompatan, dengan objek uji, berhenti pada pembuktian alih-alih menjalankan penghancuran. Keluarga-keluarga tempat jalur dibangun, pada tingkat konsep:

| Keluarga | Esensi satu baris |
|---|---|
| Enumerasi dan analisis graf | Kumpulkan pengguna, grup, komputer, sesi, dan hak menjadi jalur — petanya sendiri |
| Serangan Kerberos | Minta bahan tiket yang dengan senang hati diterbitkan protokol, lalu serang secara luring |
| Serangan kata sandi | Penebakan pelan-dan-rendah, dijaga jauh di bawah kebijakan penguncian, atau pemecahan luring bahan yang ditangkap |
| Penyalahgunaan ACL | Hak berlebih pada pengguna, grup, komputer, OU, dan objek domain itu sendiri, diubah langkah demi langkah menjadi identitas |
| Penyalahgunaan delegasi | Layanan yang dipercaya bertindak untuk pengguna, dipercaya lebih jauh dari yang seharusnya |
| Penyalahgunaan AD CS | Pabrik sertifikat kantor sendiri yang menerbitkan sertifikat yang menyebutkan identitas yang salah |
| Relay dan pemaksaan | Tipu mesin agar berautentikasi, lalu teruskan autentikasi itu ke tempat penandatanganan tidak menghalanginya |
| Pembuktian pergerakan lateral dan persistensi | Kredensial dan tiket yang dimiliki dipakai untuk menunjukkan jangkauan, satu host bernama dalam satu waktu |
| Entra ID hibrida | Jalur yang melintasi jembatan antara direktori kantor dan cloud, ke salah satu arah |

Dua dari keluarga itu mendapat daunnya sendiri pada ranting terencana cabang ini, *abuse-paths*: `ad-cs-explained`, tentang layanan sertifikat yang dapat mengubah permintaan menjadi identitas istimewa, dan `windows-internals-tour`, tentang mesin Windows di bawah direktori yang dilalui begitu banyak jalur. Penyelaman dalam keluarga Kerberos adalah daun `kerberos-explained` yang direncanakan pada ranting *ini*. Bab ini dengan sengaja tidak melangkah lebih jauh dari peta: menyebutkan nama keluarga dan menunjukkan di mana mereka menempel pada mesin adalah pekerjaan fondasi. Teknik, standar pembuktian, dan gerbang untuk setiap keluarga tinggal di skill, dan mereka digerbangi di sana karena alasan yang dicatat bagian pertama bab ini.

> [!IMPORTANT]
> Cermin pembela dari semua di atas panjangnya satu kalimat: **gambar peta yang sama.** Graf yang menunjukkan kepada penilai jalur termurah masuk juga menunjukkan kepada pembela titik putus termurah — sangat sering satu lembar izin warisan pada lompatan awal, yang penghapusannya memutus bukan satu jalur melainkan seluruh kelasnya. Perbaikan juga hanya terbukti dengan cara graf: kumpulkan ulang direktori, jalankan ulang jalurnya, dan pastikan rantainya hilang alih-alih hanya terputus pada lompatan yang dilaporkan.

Peta itu sendiri digambar dengan alat yang mengotomatiskan persis pembacaan yang diajarkan bab ini. Yang paling dikenal adalah <mark>BloodHound</mark>, yang mengumpulkan direktori — pengguna, grup, komputer, lembar izin, sesi — dan menggambarnya sebagai graf, simpul yang digabungkan oleh tepi: *anggota dari*, *dapat mengelola*, *memiliki sesi pada*, *memegang hak tulis ini atas*. Pertanyaan bawaannya adalah yang telah dilingkari bagian ini: apa jalur terpendek dari yang kami pegang ke permata mahkota domain, grup tunggal atau OU mana yang muncul dalam jalur terbanyak, dan apa yang sebenarnya dibeli identitas yang baru dimiliki ini melampaui satu host? Disiplin skill di sekitar alat sama pentingnya dengan alatnya: catat identitas mana yang mengumpulkan data, karena hak bersifat per-principal dan pengumpul berbeda menggambar graf berbeda; periksa silang satu tepi dari setiap jenis dengan LDAP mentah sebelum menghabiskan lompatan padanya; dan simpan jalan buntu dalam catatan, karena jalur yang diusulkan graf tetapi disaring realitas tetaplah pengetahuan tentang estate.

Simpul tertentu pada graf ditandai sebelum jalur mana pun bahkan dijalankan, karena keanggotaan di dalamnya tidak pernah biasa. Daftar pantau skill, dengan kata-kata sederhana:

| Grup atau peran | Mengapa ia ditandai pada pandangan pertama |
|---|---|
| Domain Admins dan Enterprise Admins | Kendali langsung atas domain, atau atas seluruh forest |
| Schema Admins | Hak menulis ulang buku aturan buku itu — seharusnya normalnya kosong |
| Backup Operators dan Server Operators | Cadangan, pemulihan, dan kendali layanan pada para pustakawan itu sendiri |
| Account Operators | Membuat dan mengubah akun di luar grup yang dilindungi |
| DNS Admins | Jalur historis dari konfigurasi DNS ke layanan DC sendiri |
| Group Policy Creator Owners | Pembuatan kebijakan yang menjadi jangkauan ketika digabungkan dengan hak tautan |
| Administrator sinkronisasi dan otoritas sertifikat | Peran jembatan dan pabrik sertifikat — tier nol dalam semua kecuali nama |

Untuk setiap grup yang ditandai, register mencatat jumlah keanggotaan, anggota basi, dan — pertanyaan yang mengubah daftar menjadi jalur — apakah anggota itu juga logon ke workstation biasa, tempat tiket dan kredensial mereka duduk dalam jangkauan siapa pun yang mengendalikan mesin itu. Jenjang estate hanya melindungi siapa pun jika identitas permata mahkota tidak pernah turun ke lantai tempat kompromi biasa terjadi.

Seperti apa "buktikan satu jalur dalam satu waktu" sebagai ritme — metodologi, bukan teknik — layak mendapat satu tabel, karena ia adalah bentuk yang diikuti setiap penugasan dalam skill:

| Ketukan | Gerakannya | Yang dihitung sebagai bukti |
|---|---|---|
| 1 | Berautentikasi sebagai identitas uji yang dipasok; catat grup, kebijakan, DC, tingkat fungsional | Jawaban identitas itu sendiri, dari direktori itu sendiri |
| 2 | Kumpulkan direktori hanya-baca dan gambar grafnya; jalankan pertanyaan jalur terpendek bawaan | Stempel waktu pengumpulan, pengumpulnya, hasil kueri |
| 3 | Ambil jalur kandidat terpendek dan verifikasi tepi pertamanya dengan kueri LDAP langsung | Tepi yang dikonfirmasi secara independen dari alat graf |
| 4 | Buktikan mekanismenya pada objek uji terlebih dahulu — hak yang sama, dijalankan di tempat ia tidak dapat merugikan apa pun | Nilai atribut sebelum-dan-sesudah pada objek uji |
| 5 | Terapkan mekanisme yang terbukti satu kali, pada target dalam ruang lingkup; berhenti pada pembuktian yang ditetapkan ruang lingkup | Hasil berhasil tunggal, dicatat per lompatan |
| 6 | Setelah perbaikan, kumpulkan ulang dan jalankan ulang kueri yang sama | Kelas jalur hilang dari graf baru, bukan hanya contoh yang dilaporkan |

Dua aturan kejujuran menunggangi ritme itu. Tepi yang bergantung waktu — sesi pengguna istimewa pada server, ada sekarang dan hilang saat makan siang — tidak pernah dinaikkan menjadi lompatan terbukti; ia dilaporkan sebagai hipotesis dengan prasyaratnya disebutkan namanya. Dan jalur hanya diklaim sampai lompatan *terbukti* terakhir: "terbukti sampai administrator lokal pada server yang disebutkan namanya; lompatan terakhir adalah hipotesis" adalah kalimat yang lengkap dan terhormat, sementara "domain terkompromi" atas bukti yang sama bukanlah.

## Separuh pembela: menjaga buku tetap jujur

> **Ide besar:** Setiap kebiasaan defensif di direktori adalah cermin fakta peta — Anda membela buku dengan mengetahui keadaan efektifnya, bukan yang ditujunya.

Tidak ada mesin bab ini yang opsional atau eksotis, jadi pertahanan bukanlah tentang mematikan AD; ia adalah tentang menjaga keadaan efektifnya dekat dengan yang ditujunya. Kebiasaan-kebiasaannya, masing-masing terikat pada bagian yang memotivasinya:

| Kebiasaan | Fakta peta yang dijawabnya |
|---|---|
| Audit hak efektif, bukan yang eksplisit — termasuk penyusunan bersarang dan pewarisan | Lembar yang dibaca pada nilai tampaknya adalah cara rantai tetap tidak terlihat |
| Jaga grup istimewa kecil, mutakhir, dan kosong dari anggota basi | Setiap anggota adalah jalur tetap yang akan ditemukan graf |
| Beri akun layanan kata sandi panjang yang dikelola — atau pakai group Managed Service Accounts, yang kata sandinya dirotasi direktori itu sendiri | Kata sandi layanan yang dipilih orang adalah tiket yang menunggu dipecahkan secara luring |
| Hapus pengecualian pra-autentikasi di mana pun ia bertahan | Flag itu saja adalah temuannya, sebelum pemecahan apa pun |
| Tahan identitas tier nol dari workstation biasa | Sesi istimewa pada mesin yang terkompromi adalah lompatan terakhir klasik |
| Awasi siapa yang dapat menulis GPO, menautkannya, dan mengedit lembar pada OU | Sistem dorong-dari-pusat mengarah ke mana pun lembarnya menunjuk |
| Wajibkan penandatanganan LDAP dan channel binding; utamakan LDAPS | Saluran tanpa tanda tangan adalah tempat relay dan pengutak-atikan tinggal |
| Tinjau trust seperti identitas: arah, transitivitas, penyaringan, usia kata sandi | Trust yang terlupakan adalah pintu yang digambar di peta siapa pun tidak |
| Jaga peran cloud istimewa pada akun khusus cloud, tidak tersinkronisasi | Jembatan membawa kompromi ke dua arah |

Dijalankan sebagai ritme alih-alih daftar periksa, pekerjaan pembela adalah pekerjaan penilai yang dijalankan sesuai jadwal: kumpulkan ulang direktori, gambar ulang graf, jalankan ulang pertanyaan jalur terpendek, dan perlakukan setiap tepi baru sebagaimana skill memperlakukan temuan — sebagai klaim untuk diverifikasi dan titik putus untuk dihargai. Estate yang tetap jujur bukanlah yang dikonfigurasi sempurna satu kali; mereka adalah yang bukunya dibaca ulang cukup sering sehingga penyimpangan tertangkap selagi ia masih satu lembar, satu flag, satu anggota basi — selagi ia masih murah.

Dijalankan sebagai daftar periksa, estate yang jujur menjawab ya pada setiap baris:

- [ ] Keanggotaan setiap grup istimewa kecil, disebutkan namanya, dan ditinjau — dan Schema Admins berdiri kosong.
- [ ] Tidak ada akun yang kata sandinya dipilih manusia yang memegang hak istimewa tetap, dan akun layanan dikelola atau panjang dan acak.
- [ ] Pengecualian pra-autentikasi tidak bertahan di mana pun tanpa pemilik dan alasan yang tercatat.
- [ ] Identitas tier nol tidak pernah logon ke workstation biasa.
- [ ] Hak edit dan tautan GPO dipegang seketat jangkauan yang diberikannya.
- [ ] Penandatanganan LDAP dan channel binding diwajibkan, bukan hanya didukung.
- [ ] Arah, transitivitas, penyaringan, dan usia kata sandi setiap trust dicatat dan mutakhir.
- [ ] Peran cloud istimewa termasuk akun khusus cloud, dan jembatan sinkronisasi dijaga sebagai tier nol.
- [ ] Graf digambar ulang sesuai jadwal, dan jalur terpendek baru diperlakukan sebagai temuan sampai dijelaskan.

## Kisah ini, diceritakan ulang dalam satu napas

> **Ide besar:** Satu buku, dijaga pustakawan, ditanya dalam LDAP, ditemukan melalui DNS, diatur oleh kebijakan, dan dimasuki dengan tiket — itulah seluruh direktori.

> Kantor menyimpan satu buku — objek untuk setiap orang, mesin, dan grup — pada server khusus yang salinannya tetap selaras; setiap mesin berkonsultasi pada buku itu alih-alih mengingat secara privat, dan itulah bahan pembuat satu akun, di mana-mana.

Wadah bersarang demi administrasi — OU di dalam domain, domain di dalam tree, tree di dalam forest — sementara hanya forest yang merupakan tembok. Pertanyaan menjangkau buku dalam LDAP, setelah DNS menyebutkan para pustakawan melalui record SRV mereka. Aturan mengalir ke arah lain, didorong dari pusat sebagai Group Policy dan diterapkan oleh setiap meja. Masuk adalah dengan tiket: buktikan kata sandi satu kali kepada KDC, bawa TGT, tukarkan dengan tiket layanan, dan biarkan setiap server membuka catatan tersegelnya sendiri. Trust memperluas kepercayaan antar direktori, dalam arah yang tercatat, dengan batas yang tercatat. Dan karena setiap koneksi itu biasa dan sah, penyalahgunaan direktori adalah kisah rantai, bukan pembobolan — itulah sebabnya cabang yang mengikuti bab ini mengajari Anda membaca peta sebelum mengajari Anda apa pun yang lain.

Membaca kembali bab ini, satu kebiasaan layak disimpan di atas semua fakta: kapan pun direktori mengejutkan Anda — hak yang seharusnya tidak ada, logon yang seharusnya tidak bekerja, trust yang tidak diingat siapa pun — tanyakan mekanisme bab ini mana yang menghasilkan kejutan itu, dan baca keadaan *efektifnya* alih-alih yang ditujunya. Buku itu tidak pernah berbohong. Ia hanya selalu dibaca terlalu sempit.

## Sumber & referensi

> **Ide besar:** Semua isi bab ini terlacak ke dokumentasi vendor sendiri, standar protokol, atau skill — periksa klaim apa pun pada sumbernya.

- Microsoft Learn — Active Directory Domain Services. Dokumentasi vendor untuk peran AD DS: basis data objek terdistribusi, struktur penampungan hierarkis forest, domain, dan unit organisasi, serta tempat domain controller di dalamnya. https://learn.microsoft.com/en-us/windows/win32/ad/active-directory-domain-services
- Microsoft Learn — Introduction to AD DS (modul pelatihan). Jalur pengantar Microsoft sendiri melalui kosakata yang sama yang dipakai bab ini: layanan direktori, pengguna, grup, komputer, forest, domain, site, domain controller, dan unit organisasi. https://learn.microsoft.com/en-us/training/modules/introduction-to-ad-ds/
- Microsoft Learn — Active Directory Domain Services authentication and Kerberos hardening (modul pelatihan). Perlakuan Microsoft sendiri terhadap mesin autentikasi di pusat bab ini, dan terhadap postur pengerasan yang diringkas separuh pembela. https://learn.microsoft.com/en-us/training/modules/active-directory-authentication-kerberos/
- RFC 4511 — Lightweight Directory Access Protocol (LDAP): The Protocol. Standar di balik filter pencarian dan operasi bind dalam bab ini. https://www.rfc-editor.org/rfc/rfc4511
- RFC 4120 — The Kerberos Network Authentication Service (V5). Standar di balik KDC, ticket-granting ticket, dan tiket layanan. https://www.rfc-editor.org/rfc/rfc4120
- RFC 2782 — A DNS RR for specifying the location of services (DNS SRV). Standar di balik record SRV yang melaluinya klien menemukan domain controller dan KDC. https://www.rfc-editor.org/rfc/rfc2782

Referensi lengkap untuk semua isi bab ini — metodologi graph-first, keluarga enumerasi dan jalur secara mendalam, delegasi, layanan sertifikat, relay, jalur hibrida, dan gerbang otorisasi lengkap — adalah berkas skill yang ditautkan di bagian atas: [Arsenal/active-directory/offensive-active-directory/SKILL.md](../../../Arsenal/active-directory/offensive-active-directory/SKILL.md).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
