# Jaringan, Sistem, dan Identitas

*Anda di sini: Library (batang) — kembali ke [pintu depan Library](README.id.md)*
**Tingkat:** <kbd>Mulai dari sini</kbd> — ditulis untuk pembaca tanpa latar belakang keamanan sama sekali.

```mermaid
flowchart LR
    A["Library"]
    B["Fondasi (batang)"]
    C["Bab 01: Cara Kerja Web"]
    D["Bab 02: Jaringan, Sistem, dan Identitas"]
    E["Cabang jaringan"]
    F["Cabang identitas"]
    A --> B
    B --> C
    B --> D
    D --> E
    D --> F
```

Bab sebelumnya mengikuti sebuah permintaan melintasi web. Bab ini mundur selangkah dan bertanya apa yang dilintasi permintaan itu, ke apa ia tiba, dan bagaimana mesin di kedua ujung tahu *siapa yang meminta*. Itu adalah tiga fondasi terpisah — jaringan (keterhubungannya), sistem (mesinnya sendiri), dan identitas (representasi orang di dalam mesin) — dan hampir setiap topik keamanan di Library ini berdiri di atas setidaknya satu di antaranya. Kita akan membangun masing-masing dari tanah, dalam bahasa sederhana, lalu menyatukannya menjadi gambaran sebuah organisasi nyata: sebuah kantor, komputer-komputernya, orang-orangnya, dan garis kepercayaan di antara mereka.

**Sebelum mulai:** Bab 01, [Cara Kerja Web](01-foundations-how-the-web-works.id.md). Bab ini memakai kosakatanya — paket, alamat IP, port, permintaan — tanpa mengajarkannya ulang. Tidak ada hal lain yang diasumsikan; khususnya, tanpa matematika dan tanpa pengetahuan komputasi sebelumnya di luar pemakaian biasa.

**Ke mana arah bab ini:** Cabang jaringan Library ini dan skill-skill di [`Arsenal/network/`](../Arsenal/network/) dibangun di atas separuh pertama; cabang identitas dan [`Arsenal/auth/`](../Arsenal/auth/) dibangun di atas sepertiga terakhir; dan gambaran organisasi yang dirakit di akhir adalah panggung tempat bab-bab Active Directory dan [`Arsenal/active-directory/`](../Arsenal/active-directory/) berlatar.

> [!NOTE]
> **Sekilas:** Tiga fondasi memikul hampir setiap topik keamanan di Library ini:
> — <mark>jaringan</mark>: bagaimana mesin saling mencapai — LAN, WAN, router, NAT, firewall, segmentasi;
> — <mark>sistem</mark>: apa isi sebuah mesin — sistem operasi, proses, memori, berkas, izin, akun;
> — <mark>identitas</mark>: bagaimana mesin mengenal orang — autentikasi, otorisasi, kata sandi, MFA, token, federasi.
> Satu kata di bawah ketiganya, dipakai dengan presisi: kepercayaan berarti ketergantungan.

## Satu kata yang akan dipakai bab ini dengan hati-hati: kepercayaan

> **Ide besar:** Memercayai sesuatu berarti bergantung pada perilakunya demi keselamatanmu — dan pekerjaan keamanan adalah membuat setiap ketergantungan eksplisit, terverifikasi, dan kecil.

Satu kata melakukan lebih banyak pekerjaan dalam keamanan daripada kata lain mana pun, dan lebih banyak kerusakan ketika dipakai secara longgar: <mark>kepercayaan</mark> (trust). Di Library ini ia punya makna presisi. Memercayai sesuatu berarti *bergantung pada perilakunya demi keselamatanmu* — tidak lebih hangat dan tidak lebih kabur dari itu. Browsermu memercayai jawaban DNS dalam arti ia akan bertindak berdasarkan jawaban itu. Basis data memercayai aplikasi dalam arti ia akan menjawab pertanyaan-pertanyaannya. Kamu memercayai layar kunci ponselmu dalam arti keselamatan akun-akunmu bergantung pada ia bertahan.

Dinyatakan begitu, beberapa kalimat rakyat pun larut. "Zero trust" tidak bisa berarti *tidak memercayai apa pun* — sistem yang tidak memercayai apa pun tidak bisa bertindak sama sekali. Ia berarti: *jadikan setiap ketergantungan eksplisit, verifikasi apa yang bisa diverifikasi pada momen pemakaian, dan berikan setiap ketergantungan ruang lingkup terkecil yang bekerja.* "Jaringan tepercaya" tidak bisa berarti *jaringan yang penghuninya baik* — ia hanya bisa berarti *jaringan yang lalu lintasnya telah kita putuskan, mungkin dengan malas, untuk tidak diverifikasi lebih jauh.* Dan "percayalah padaku" dari vendor mana pun terurai menjadi pertanyaan konkret yang kini bisa diajukan pemula: *untuk apa, tepatnya, aku akan bergantung padamu — dan apa yang terjadi padaku ketika itu gagal?*

Pertahankan makna presisi itu. Setiap bab setelah ini, dengan satu cara atau cara lain, adalah audit atas ketergantungan.

## Tiga pertanyaan di bawah segalanya

> **Ide besar:** Kupas sistem apa pun dan tiga pertanyaan tersisa — bagaimana mesin saling mencapai, apa isi sebuah mesin, dan bagaimana mesin tahu siapa seseorang.

Runtuhkan sistem komputer mana pun dan tiga pertanyaan tersisa, ditanyakan berulang-ulang di setiap tingkat:

1. **Bagaimana mesin saling mencapai?** (jaringan)
2. **Apa isi sebuah mesin — apa yang berjalan, apa yang disimpan, siapa boleh melakukan apa?** (sistem)
3. **Bagaimana mesin tahu siapa seseorang, dan apa yang boleh dilakukan orang itu?** (identitas)

Bab 01 diam-diam memakai ketiganya: paket membutuhkan rute (jaringan), server toko adalah mesin yang menjalankan program (sistem), dan cookie sesi mewakili seseorang (identitas). Bab ini membuat masing-masing eksplisit. Kebiasaan berguna terbentuk di sini: ketika kamu menemui klaim keamanan apa pun nanti — alat apa pun, laporan insiden apa pun, judul berita apa pun — tanyakan pertanyaan mana dari ketiganya yang sebenarnya dibicarakan. Kebanyakan kebingungan dalam tulisan keamanan adalah klaim tentang satu lapisan yang dibaca sebagai klaim tentang lapisan lain.

## Bagian satu: jaringan — bagaimana mesin saling mencapai

> **Ide besar:** Jaringan adalah mesin-mesin yang bertukar paket; LAN adalah lingkungan, WAN menggabungkannya, dan perbatasan — firewall, segmen — memutuskan apa yang boleh melintas.

### Jaringan terkecil: dua mesin dan seutas kawat

**<mark>Jaringan</mark>** (network) tidaklah lebih mistis daripada mesin-mesin yang bisa saling bertukar paket. Jaringan berguna terkecil adalah yang ada di rumahmu: ponsel, laptop, dan router, semua bisa saling berbicara. Kumpulan mesin di satu tempat, di bawah satu administrasi, disebut **<mark>LAN</mark>** — local area network (jaringan area lokal). Rumahmu punya satu. Begitu pula setiap kantor perusahaan, setiap sekolah, setiap kedai kopi yang menawarkan Wi-Fi.

Mesin di LAN saling menemukan berdasarkan alamat, persis seperti digambarkan bab 01: setiap perangkat memegang **alamat IP** di dalam jaringan itu. Di jaringan rumah, ini biasanya berada dalam sekumpulan kecil rentang cadangan yang disisihkan di seluruh dunia untuk pemakaian privat — alamat yang diawali `192.168.` adalah yang paling mungkin pernah dilihat pembaca. "Privat" di sini adalah istilah teknis dengan makna sederhana: alamat-alamat ini *bukan* alamat di internet publik. Sepuluh juta rumah bisa semuanya memakai `192.168.1.5` untuk sebuah printer secara bersamaan, seperti sepuluh juta jalan bisa semuanya punya rumah nomor 5 — karena setiap kumpulan hanya bermakna di dalam lingkungannya sendiri.

Bagaimana perangkat *mendapatkan* alamatnya? Biasanya ia bertanya. Ketika ponselmu bergabung ke Wi-Fi, ia berseru, secara efektif, "Aku baru di sini — berapa alamatku, dan siapa jalan keluarnya?" Layanan bernama **<mark>DHCP</mark>** (Dynamic Host Configuration Protocol) menjawab dengan sebuah alamat, dipinjamkan untuk jangka waktu tertentu, ditambah petunjuk arah: alamat router (jalan keluar) dan alamat resolver DNS (direktori dari bab 01). Perhatikan — kamu seharusnya mulai memperhatikan pola ini sekarang — bahwa pendatang baru *memercayai jawaban yang diberikan kepadanya*. Di jaringan yang kamu kendalikan, jawaban datang dari routermu. Di jaringan yang dikendalikan orang lain, jawaban datang dari router mereka.

### Di dalam lingkungan: kawat, switch, dan Wi-Fi

Di dalam LAN, satu lagi mesin layak mendapat nama, karena kamu memilikinya. **<mark>Switch</mark>** adalah penyortir pos internal LAN: ia mempelajari perangkat mana yang duduk di soket mana dan mengantarkan setiap paket hanya ke soket yang menjadi miliknya, alih-alih meneriakkannya ke semua orang. Router rumahmu adalah beberapa perangkat yang memakai satu mantel — switch untuk soket berkabel, titik akses nirkabel untuk Wi-Fi, router untuk jalan keluar, layanan DHCP, dan biasanya firewall, semua dalam satu kotak plastik. Membuka mantel itu penting untuk berpikir keamanan: ketika bab berikutnya berkata "titik akses" atau "switch," ia menunjuk satu dari pekerjaan-pekerjaan itu, di mana pun ia hidup secara fisik.

**Wi-Fi** menggantikan kawat dengan radio, dan radio punya satu sifat yang tidak dimiliki kawat: siapa pun dalam jangkauan bisa *mendengar* medium percakapannya. Karena itu Wi-Fi mengenkripsi secara desain — kata sandi yang kamu ketik ketika bergabung ke jaringan bukan sekadar kunci pintu melainkan bagian dari mesin yang mengacak lalu lintas antara perangkatmu dan titik akses. Dua kualifikasi jujur mengikuti. Pertama, enkripsi itu melindungi lompatan radio saja: dari titik akses dan seterusnya, lalu lintasmu persis sama terbukanya (atau sama terlindunginya oleh TLS) seperti di atas kawat. Kedua, setiap orang yang tahu kata sandi Wi-Fi kedai kopi memegang kunci pintu yang sama denganmu, itulah sebabnya etiket Wi-Fi publik di Library ini menyusut menjadi satu baris: perlakukan setiap jaringan bersama seolah orang asing sedang mendengarkan, dan biarkan TLS serta terowongan yang melakukan perlindungan. Cabang nirkabel Library ini memeriksa, pada kedalaman kerja, apa yang bisa dan tidak bisa dicapai pendengaran itu.

Gagasan LAN terakhir, kecil tetapi memikul beban: perangkat di LAN yang sama biasanya bisa saling berbicara *secara langsung*, tanpa melintasi batas atau pos pemeriksaan apa pun. LAN adalah sebuah ruangan, bukan koridor pintu terkunci — persis sebabnya segmentasi (di bawah) ada, dan mengapa "penyerang masuk ke jaringan" dan "penyerang mencapai basis data" adalah, pada jaringan datar, kalimat yang nyaris sama.

### Meninggalkan lingkungan: WAN dan routing

**<mark>WAN</mark>** — wide area network (jaringan area luas) — adalah jaringan dari jaringan-jaringan: hal yang menghubungkan LAN rumahmu dengan LAN sebuah toko melintasi dunia. Internet adalah WAN-nya para WAN, federasi puluhan ribu jaringan yang dijalankan secara independen yang sepakat membawa paket satu sama lain.

Pembawaan itu dilakukan oleh **<mark>router</mark>**, dan pekerjaan mereka layak dinyatakan secara presisi karena bab 01 memakainya secara longgar. Router tidak tahu seluruh internet. Ia tahu: alamat-alamat lingkungannya sendiri, dan tabel *petunjuk arah* — "untuk paket yang menuju rentang alamat itu, serahkan ke tetangga ini." Setiap router di sepanjang jalan membuat keputusan lokal yang sama, dan paket melintasi dunia sebagai estafet pilihan lokal yang masuk akal, seperti surat melintasi sistem pos. Tabel petunjuk arah dipelihara oleh protokol-protokol di mana jaringan mengumumkan satu sama lain rentang alamat mana yang bisa mereka capai — pengumuman yang, sekali lagi, *dipercayai*, dan yang kepalsuannya sesekali (karena kesalahan atau niat jahat) telah menjatuhkan layanan-layanan besar dari internet lebih dari sekali dalam sejarah nyata.

Kamu bisa menyaksikan estafet itu dari mesinmu sendiri. <kbd>traceroute</kbd> (Linux/macOS) atau <kbd>tracert</kbd> (Windows) mengirim paket yang dirancang untuk mengungkapkan setiap router di jalur menuju tujuan:

```bash
traceroute example.com
```

```bat
tracert example.com
```

Setiap baris keluaran adalah satu **lompatan** (hop) — satu router yang menangani paketmu — dengan waktu perjalanan pulang-pergi yang dibutuhkannya. Pembaca sering terkejut oleh berapa banyak tangan yang dilalui lalu lintas mereka, dan betapa internasional daftarnya. Perintah ini tidak mengubah apa pun; ia meminta jaringan menunjukkan cara kerjanya, yang dilakukannya, sedikit dengan enggan (sebagian router menolak menjawab, dan muncul sebagai baris berisi tanda bintang — diam pun adalah informasi).

### Panduan lapangan alamat yang benar-benar akan kamu temui

Alamat berhenti menjadi abstrak begitu kamu bisa mengenali yang biasa muncul. Inilah yang berulang di seluruh Library ini:

| Alamat | Apa itu |
|---------|------------|
| `127.0.0.1` | **Loopback** — "mesin ini sendiri." Layanan yang terikat hanya pada loopback bisa dicapai dari mesin itu sendiri dan dari tidak ada tempat lain; nama `localhost` menunjuk ke sini. |
| `192.168.x.x`, `10.x.x.x`, `172.16–31.x.x` | **Rentang privat** (RFC 1918) — hanya bermakna di dalam jaringannya sendiri, dibagi oleh jutaan jaringan sekaligus. |
| Alamat routermu, sering `192.168.1.1` | **Gateway bawaan** (default gateway) — jalan keluar dari LAN, diserahkan ke perangkatmu oleh DHCP. |
| `0.0.0.0` | Dalam pengaturan sebuah layanan, "dengarkan di setiap alamat yang dimiliki mesin ini." Perbedaan antara layanan yang terikat pada `127.0.0.1` dan yang terikat pada `0.0.0.0` adalah perbedaan antara buku harian di laci dan papan pengumuman di jalan — perbedaan yang sangat diandalkan bab-bab berikutnya. |
| `255.255.255.255` | **Broadcast** — "semua orang di LAN ini." Seruan pertama DHCP memakainya, karena pendatang baru belum punya alamat dan tidak mengenal siapa pun. |
| `169.254.x.x` | Alamat yang diberikan perangkat kepada dirinya sendiri ketika DHCP tidak pernah menjawab — gejala, yang terlihat di lapangan, bahwa sistem pinjaman telah gagal. |

Dua kata kosakata menumpang bersama alamat. **<mark>Subnet</mark>** adalah lingkungan di dalam jaringan — rentang alamat yang diperlakukan "lokal" satu sama lain. Dan setiap alamat dipasangkan, dalam pengaturan mesin, dengan aturan untuk membedakan lokal dari asing (secara historis ditulis sebagai *netmask*): jika tujuannya lokal, antarkan langsung; jika asing, serahkan ke gateway. Keputusan mungil itu — *lokal atau asing, langsung atau lewat gerbang* — dibuat untuk setiap paket yang pernah dikirim perangkatmu.

### NAT: satu wajah publik untuk seluruh rumah tangga

LAN rumahmu memakai alamat privat, tetapi internet publik tidak bisa mengantarkan paket ke alamat privat — mereka tidak bermakna di luar lingkunganmu. Jadi bagaimana permintaan ponselmu mencapai toko itu, dan bagaimana jawabannya menemukan jalan kembali ke ponsel *milikmu* dan bukan laptopmu?

Jawabannya adalah mesin sunyi di routermu bernama **<mark>NAT</mark>** — Network Address Translation (Terjemahan Alamat Jaringan). Saat paketmu keluar, router menulis ulang alamat pengirimnya menjadi satu-satunya alamat *publik* milik rumah tangga (yang diberikan penyedia ke router itu sendiri), mencatat dalam tabel "percakapan ini milik ponsel," dan ketika balasan tiba, memeriksa tabel itu dan mengantarkannya ke perangkat yang tepat. Bagi dunia luar, seluruh rumah tanggamu tampak sebagai satu mesin. Toko dari bab 01 tidak pernah melihat alamat ponselmu; ia melihat alamat routermu, ditambah nomor port yang dipakai NAT untuk memisahkan percakapan-percakapan rumah tanggamu — port yang melakukan tugas ganda, seperti disinggung bab 01.

Satu konsekuensi lagi dari berbagi alamat layak mendapat satu baris, karena ia merevisi penyederhanaan bab 01 secara jujur. Alamat publik rumah tanggamu bahkan mungkin bukan milik rumah tanggamu saja: banyak penyedia, karena kekurangan alamat publik, menempatkan pelanggan mereka di balik NAT *tingkat penyedia* juga, sehingga alamat yang dilihat toko bisa dibagi oleh satu jalan, satu kota, atau seluruh kota pelanggan sebuah jaringan seluler. Ini adalah alasan kedua (bab 01 memberikan yang pertama) mengapa alamat IP adalah saksi identitas yang lemah: ia menamai sebuah pintu, pada satu momen, yang di belakangnya bisa berdiri orang dalam jumlah berapa pun. Sistem yang melarang, menyalahkan, atau menagih "sebuah alamat IP" seolah ia adalah seseorang sedang membuat kesalahan aritmetika dengan konsekuensi manusiawi, dan bab-bab berikutnya memperlakukan bukti berbasis IP dengan kehati-hatian yang setara.

> [!WARNING]
> NAT punya efek samping keamanan yang banyak disalahpahami. Perangkat di balik NAT sulit dicapai *dari luar* tanpa undangan, karena paket tak diundang tiba di router tanpa entri di tabel — tidak ada cara mengetahui untuk perangkat dalam mana mereka ditujukan, jadi mereka dibuang. Ini membuat NAT bertindak sedikit seperti tembok, dan banyak orang menggambarkannya sebagai tembok. Kejujuran menuntut koreksi: **NAT bukanlah mekanisme keamanan; ia adalah mekanisme berbagi alamat dengan efek samping yang menyenangkan.** Ia tidak melakukan apa pun terhadap koneksi yang dimulai perangkatmu sendiri (yang toh merupakan arah yang disukai kebanyakan serangan), tidak ada apa pun terhadap lalu lintas antar perangkat di dalam rumah, dan tidak ada apa pun yang tidak dilakukan firewall sungguhan secara sengaja dan lebih baik. Bab-bab berikutnya akan bersikeras pada perbedaan ini, karena mencampuradukkan "tidak terjangkau secara kebetulan" dengan "terlindungi secara desain" adalah cara jaringan nyata berakhir celaka.

### Firewall: kebijakan di perbatasan

**<mark>Firewall</mark>** adalah pos pemeriksaan dengan kebijakan tertulis. Ia duduk di perbatasan — antara LAN-mu dan internet, antara dua bagian perusahaan, mengelilingi satu mesin — dan memeriksa setiap paket atau koneksi terhadap aturannya: *lalu lintas jenis ini boleh lewat, ke arah ini, di antara pihak-pihak ini; semua lainnya, tidak.* Aturan biasanya ditulis dalam istilah alamat, port, dan arah: "siapa pun boleh mengetuk pintu web (80, 443) server publik; hanya mesin administrator yang boleh mengetuk pintu administrasi (22), dan hanya dari dalam; tidak ada pihak luar yang boleh memulai percakapan dengan mesin basis data sama sekali."

Tiga sifat firewall layak diperhatikan:

- **Firewall menegakkan kebijakan; ia tidak menciptakannya.** Aturan-aturannya adalah keputusan keamanan, ditulis oleh orang. Firewall yang dengan setia menegakkan kebijakan yang ceroboh adalah firewall yang setia dan ceroboh. Sebagian besar pekerjaan keamanan profesional bukanlah menyentuh pos pemeriksaan melainkan mengaudit buku aturannya.
- **Keadaan bawaannya lebih penting daripada aturan-aturannya.** Kebijakan "tolak semua yang tidak diizinkan secara eksplisit" gagal secara tertutup: aturan yang terlupakan berarti sesuatu yang sah berhenti bekerja dan ketahuan. Kebijakan "izinkan semua yang tidak ditolak secara eksplisit" gagal secara terbuka: aturan yang terlupakan berarti lubang yang tidak disadari siapa pun. Jawaban matang industri adalah tolak-secara-bawaan (deny-by-default), dan kamu akan menemui prinsip itu — *tolak secara bawaan* — di setiap cabang Library ini dengan pakaian berbeda.
- **Firewall melihat lalu lintas, bukan makna.** Pos pemeriksaan bisa melihat bahwa percakapan sedang terjadi dengan pintu web sebuah server; ia tidak bisa, dengan sendirinya, menilai apakah permintaan web di dalam percakapan itu jujur. Penilaian itu milik aplikasi (permukaan serangan terkaya bab 01). Lapisan memeriksa apa yang bisa dilihat lapisan — kalimat yang layak dihafal.

### Membaca buku aturan: kebijakan firewall, diterjemahkan

Buku aturan ditulis dalam dialek yang dipadatkan; berikut buku aturan kecil, diterjemahkan baris demi baris, untuk perusahaan yang akan segera dirakit bab ini. Arah adalah dari sudut pandang lalu lintas:

| # | Aturan, sebagaimana tertulis | Dalam kata-kata sederhana |
|---|------------------|----------------|
| 1 | Izinkan TCP 443 masuk ke server web, dari mana pun | Publik boleh memakai situs web. Ini satu-satunya lubang yang disengaja di perbatasan, dan ia ada karena bisnisnya ada. |
| 2 | Izinkan TCP 22 masuk ke server, hanya dari segmen kantor | Administrasi mungkin dilakukan, tetapi hanya dari mesin yang sudah berada di dalam — orang luar yang mencuri kata sandi server tetap tidak memiliki *lokasi* yang dituntut aturan ini. |
| 3 | Tolak masuk, semuanya, ke segmen basis data | Tidak ada apa pun di luar segmen aplikasi yang boleh bahkan *memulai* percakapan dengan basis data. Bukan "masuk." Bahkan mengetuk pun tidak. |
| 4 | Izinkan segmen aplikasi mencapai segmen basis data hanya pada port basis data | Satu-satunya percakapan yang sah, diizinkan dalam bentuknya yang persis dan tidak dalam bentuk lain. |
| 5 | Tolak semua lalu lintas lain secara bawaan | Aturan yang membuat aturan lain bermakna: apa pun yang tidak dituliskan siapa pun ditolak. |

Baca tabel itu sebagai cerita tentang niat. Aturan 1 dan 4 menggambarkan bisnisnya. Aturan 2 dan 3 menggambarkan ketakutannya. Aturan 5 menggambarkan filosofinya. Ketika para profesional "meninjau firewall," mereka membaca persis cerita ini dan bertanya apakah ia masih cocok dengan organisasi yang telah menjadi bisnis itu — karena buku aturan, seperti otorisasi, menumpuk: setiap pengecualian darurat yang pernah diberikan masih ada di sana, ditegakkan dengan setia, lama setelah daruratnya terlupakan.

### Protokol: kesepakatan sampai ke bawah

Satu kata telah muncul di setiap bagian Library ini dan layak mendapat paragrafnya sendiri. **<mark>Protokol</mark>** adalah kesepakatan tentang sebuah percakapan: apa yang boleh dikatakan, dalam bentuk apa, dalam urutan apa, dan apa yang boleh diasumsikan setiap pihak. HTTP adalah protokol. Begitu pula TCP, DNS, dan DHCP — dan begitu pula, dengan caranya masing-masing, upacara login di IdP dan handshake TLS.

Protokol penting bagi keamanan karena alasan yang mudah terlewat: *kesepakatan juga merupakan prediksi*. Setiap pihak dalam percakapan protokol memprediksi apa yang akan dikirim pihak lain, dan membangun perilakunya di atas prediksi itu. Di mana prediksi itu longgar — di mana kesepakatan membiarkan satu kasus tidak ditentukan, atau dua implementasi menafsirkan kalimat yang sama secara berbeda — perilaku menyimpang, dan penyimpangan antara mesin yang harus sepakat adalah, seperti disimpulkan bab 01, tempat penyerang bisa berdiri. Sebagian mengejutkan besar dari bab-bab teknik Library ini, pada dasarnya, adalah studi tentang satu kalimat longgar milik satu protokol.

> [!IMPORTANT]
> Konsekuensi kedua: protokol bersifat *publik*. Kesepakatan-kesepakatan itu diterbitkan (RFC dalam sumber bab ini) persis agar mesin-mesin orang asing bisa saling bekerja sama. Karena itu tidak ada keamanan sistem yang boleh bersandar pada kerahasiaan protokolnya — hanya pada kerahasiaan kunci dan kredensialnya. Prinsip itu, dinyatakan oleh Auguste Kerckhoffs pada 1883 tentang sandi militer, tetap menjadi asumsi yang memikul beban di seluruh bidang ini: **sistem harus tetap aman bahkan ketika segala sesuatu tentangnya, kecuali kuncinya, adalah pengetahuan publik.**

### Segmentasi: tembok di dalam gedung

Jika satu-satunya tembok ada di perbatasan, maka apa pun yang masuk ke dalam — laptop yang dikompromikan, tamu jahat, klik yang ceroboh — bisa berkeliaran di seluruh interior dengan bebas. Karena itu organisasi membagi jaringan mereka menjadi segmen-segmen dengan pos pemeriksaan di antaranya: Wi-Fi tamu tidak bisa mencapai mesin staf; mesin staf tidak bisa mencapai segmen basis data secara langsung; mesin yang menjalankan gedung (printer, kamera, termostat — secara kronis komputer yang paling tidak terawat di organisasi mana pun) duduk di segmennya sendiri, diizinkan berbicara dengan hampir tidak ada apa pun.

Analoginya adalah gedung dengan pintu interior terkunci alih-alih satu pintu depan kuat dan koridor terbuka. Istilah keamanan untuk prinsip yang mendasarinya adalah **<mark>hak istimewa terkecil</mark>** (least privilege) yang diterapkan pada jaringan: setiap mesin seharusnya bisa mencapai persis apa yang dituntut pekerjaannya, dan tidak lebih. Kamu akan menemui hak istimewa terkecil lagi di sistem, dan lagi di identitas. Ia bisa dibilang *satu-satunya* gagasan yang berulang di seluruh Library ini; perhatikan ia setiap kali ia muncul kembali.

### Alasan yang dikerjakan: perjalanan satu paket, diceritakan ulang di tingkat ini

Bab 01 mengikuti sebuah permintaan web; mari kita jalan ulang langkah-langkah pertamanya dengan kosakata bab ini, untuk menancapkan gagasan-gagasannya. Ponselmu bergabung ke Wi-Fi rumah: titik akses memeriksa kata sandi jaringan, dan DHCP meminjamkan alamat kepada ponsel — misalnya `192.168.1.23` — dan memberitahunya jalan keluar adalah `192.168.1.1`, sang router. Kamu mengetuk tautan toko itu. Ponsel membangun paket-paket yang dialamatkan ke alamat publik toko itu. Tujuan paket pertama *tidak* berada di LAN rumah, jadi ponsel menyerahkannya ke router (switch di dalam mantel router membawanya ke sana). Router memeriksa tabel NAT-nya, membuka sebuah entri — "ponsel di .23, memakai port ini, sedang berbicara dengan toko itu" — menulis ulang alamat pengirim paket menjadi alamat publik rumah tangga, dan meneruskannya ke router terdekat milik penyedia. Dari sana estafet keputusan lokal dimulai. Balasan kembali ke alamat publik rumah tangga; router membaca tabelnya secara terbalik, memulihkan alamat privat ponsel, dan switch menyerahkan paket itu ke ponsel dan tidak ke siapa pun lagi.

Setiap mekanisme dari Bagian Satu muncul tepat satu kali, melakukan tepat satu pekerjaannya. Ketika jaringan rumah "berhenti bekerja", satu dari pekerjaan-pekerjaan itu telah gagal, dan gejalanya melokalisasinya sama seperti kode status bab 01 melokalisasi kegagalan web: perangkat bisa saling berbicara tetapi tidak ke internet (jalan keluar, NAT, atau penyedianya yang salah); tidak ada yang bisa bergabung (titik akses atau DHCP); satu perangkat terasing sementara yang lain baik-baik saja (pinjamannya, entrinya, konfigurasinya sendiri). Diagnosis adalah seni mencocokkan gejala dengan mekanisme terkecil yang menjelaskannya — kalimat yang berlaku, tanpa perubahan, untuk setiap cabang Library ini.

## Bagian dua: sistem — apa isi sebuah mesin

> **Ide besar:** Isi sebuah mesin adalah sistem operasi yang mengelola perangkat keras atas nama program — menciptakan proses, berkas, dan pengguna, dan memeriksa izin pada setiap sentuhan.

### Bangun: apa yang terjadi sebelum apa pun yang kamu kenali

Hari sebuah mesin dimulai sebelum layar login mana pun, dan urutannya menjelaskan beberapa gagasan berikutnya, jadi berikut ia dalam satu paragraf jujur. Listrik tiba; program tetap kecil dalam firmware mesin (**BIOS**, atau penerus modernnya **UEFI** — instruksi paling primitif mesin, tersimpan di mesin itu sendiri) memeriksa perangkat keras dan menemukan disk; dari disk ia memuat inti sistem operasi, **<mark>kernel</mark>**, yang mengambil alih komando atas prosesor dan memori; kernel memulai layanan-layanan pertama, memasang lemari arsip, dan hanya setelah itu menyajikan permukaan yang kamu kenal — prompt login, desktop, layanan web yang mendengarkan. "Booting" adalah seluruh estafet ini.

Mengapa bab keamanan peduli: setiap serah terima dalam estafet memercayai pelari berikutnya. Firmware memercayai pemuat di disk; pemuat memercayai kernel yang ditemukannya. Penyerang yang bisa mengubah pelari awal memiliki setiap pelari berikutnya sambil membiarkan mereka semua tampak tak tersentuh — bentuk terdalam dari masalah tuan tanah. Karena itu mesin modern *memverifikasi* estafetnya (fitur bernama Secure Boot, di mana setiap tahap memeriksa tanda tangan tahap berikutnya sebelum menjalankannya — sertifikat lagi, melakukan pekerjaan yang sama seperti di bab 01). Lapisan firmware juga sebabnya "instal ulang sistem operasi" bukanlah obat mutlak: instal ulang mengganti seorang pelari, belum tentu lintasannya.

### Sistem operasi: manajer mesin

Perangkat keras komputer — prosesor, memori, penyimpanan, kartu jaringan — mampu tetapi buta huruf: ia tidak tahu apa itu "berkas" atau "pengguna". **<mark>Sistem operasi</mark>** (Windows, macOS, Linux, Android, iOS) adalah lapisan perangkat lunak yang menciptakan gagasan-gagasan itu dan mengelola perangkat keras atas nama segala hal lainnya. Bayangkan ia sebagai manajer tenaga kerja yang sangat cepat dan sangat harfiah: ia memutuskan program mana yang berjalan pada setiap momen, irisan memori mana milik siapa, program mana yang boleh memakai disk atau jaringan, dan ia menyimpan akun-akunnya.

Segala hal di atas sistem operasi — browsermu, aplikasi toko — hidup di apartemen yang bukan miliknya, di bawah aturan yang tidak ditulisnya. Itulah sebabnya "sistem operasi yang memutuskan" adalah akhir dari begitu banyak argumen, dan mengapa mengompromikan sistem operasi itu sendiri (alih-alih sebuah aplikasi) adalah peristiwa yang begitu serius: penyerang berhenti menjadi penyewa dan menjadi tuan tanah.

### Proses: program, yang hidup

**Program** adalah berkas: instruksi tersimpan di disk, tidak melakukan apa-apa. **<mark>Proses</mark>** adalah program yang *berjalan*: instruksi yang sama dihidupkan, diberi memori, dan diberi giliran di prosesor. Satu program bisa hidup berkali-kali sekaligus (browsermu bisa berjalan sebagai puluhan proses, satu per tab dan tugas — desain yang disengaja, agar satu tab yang mati atau berperilaku buruk tidak membawa sisanya), dan setiap proses hidup di wilayah berpagarnya sendiri, setidaknya pada prinsipnya.

Mesinmu sendiri akan menunjukkan proses-proses hidupnya kepadamu. Di Linux atau macOS:

```bash
ps aux
```

Di Windows, dalam PowerShell:

```powershell
Get-Process
```

Setiap baris adalah satu proses: pemiliknya, nomor pengenal (PID, process ID), berapa banyak prosesor dan memori yang dipakainya, dan perintah yang memulainya. Sekilas daftarnya dan kamu akan menemukan jauh lebih banyak yang berjalan daripada yang pernah kamu buka — staf sistem operasi itu sendiri, layanan pembaruan, pembantu dari para pembantu. Pengamatan itu sendiri adalah fakta keamanan: perilaku nyata sebuah mesin adalah jumlah dari semua yang berjalan di atasnya, kebanyakan tak terlihat oleh pemiliknya, dan keterampilan profesional inti adalah membuat jumlah itu bisa dibaca — mengetahui apa yang *seharusnya* berjalan sehingga apa yang tidak seharusnya menonjol.

### Memori: meja kerja, dan mengapa kerapihannya penting

**<mark>Memori</mark>** (RAM) adalah meja kerja mesin: cepat, kecil dibanding penyimpanan, dan dibersihkan ketika listrik padam. Meja kerja sebuah proses menyimpan data kerjanya — dan, sering kali, rahasianya: kata sandi yang baru diketik, kunci yang mendekripsi percakapan, isi dokumen di layar. Sistem operasi memagari meja setiap proses dari yang lain; sebuah proses tidak boleh begitu saja membaca melintasi pagar. Serangan yang membaca memori yang tidak seharusnya mereka baca — dan kesalahan pemrograman yang menulis di luar pagar mereka sendiri dan merusak tetangga — adalah satu keluarga utuh di cabang-cabang berikutnya, tetapi fondasinya ada di sini: *memori adalah tempat data paling terbuka, karena ia adalah tempat data paling berguna*, hadir dalam bentuk polos, sedang dipakai. Enkripsi melindungi data di jalan dan di disk. Di meja kerja, data terbuka — itulah sebabnya "penyerang sudah berada di mesin, membaca memori" mengubah setiap perhitungan.

### Berkas dan izin: lemari arsip dan kuncinya

**<mark>Berkas</mark>** adalah ingatan jangka panjang mesin: bundel data bernama di penyimpanan, diorganisasi ke dalam folder. Setiap berkas — dan setiap folder — membawa sekumpulan kecil fakta tentang dirinya, di antaranya *siapa pemiliknya* dan *siapa boleh melakukan apa terhadapnya*. Skema klasik, paling jelas di Linux dan macOS, membagi dunia menjadi tiga audiens — **pemilik** berkas, sebuah **grup** yang ditunjuk, dan **semua orang lain** — dan memberikan setiap audiens tiga kekuasaan yang mungkin: **baca** (read), **tulis** (write), dan **jalankan** (execute; menjalankan sebagai program; untuk folder, "jalankan" berarti melihat ke dalamnya).

Kamu bisa membaca fakta-fakta ini di mesinmu sendiri. Di Linux atau macOS:

```bash
ls -l
```

Setiap baris diawali kode ringkas seperti `-rw-r--r--`: karakter pertama menyatakan apakah ini berkas (`-`) atau folder (`d`), dan sembilan karakter berikutnya adalah kekuasaan ketiga audiens secara berurutan — pemilik boleh membaca dan menulis, grup boleh membaca, semua orang lain boleh membaca. Di Windows gagasan yang sama memakai antarmuka berbeda (daftar pengguna dan grup bernama dengan tindakan yang diizinkan, terlihat di Properti berkas di bawah Keamanan), tetapi gagasannya identik: *setiap objek membawa pernyataan tertulis tentang siapa boleh melakukan apa, dan sistem operasi memeriksanya pada setiap sentuhan.*

Berikut apa yang dikatakan beberapa baris keluarannya, dibaca perlahan:

```text
drwxr-xr-x  2 sari  finance   4096 Jan 12 08:41 reports
-rw-r--r--  1 sari  finance  18230 Jan 12 08:39 q4-summary.pdf
-rw-------  1 sari  sari        1675 Dec 28 21:03 id-notes.txt
-rwxr-xr-x  1 root  root     54012 Nov 30 10:15 monthly-close
```

- **`reports`** diawali `d`: ia adalah folder. Pemilik Sari boleh membaca, menulis, dan memasukinya; grup `finance` dan semua orang lain boleh membaca dan memasuki tetapi tidak menulis. Folder tim bersama, dalam satu baris.
- **`q4-summary.pdf`** adalah berkas (`-`) yang boleh dibaca dan ditulis Sari, dan *boleh dibaca semua orang lain di mesin*. Di server bersama, klausa terakhir itulah yang harus diinterogasi: apakah "semua orang" adalah niat penulisnya, atau keadaan bawaan yang tidak dipertanyakan siapa pun?
- **`id-notes.txt`** adalah pola yang dilakukan dengan benar: `rw-------` — pemilik sendiri yang boleh membaca atau menulis; grup dan semua orang tidak mendapat apa-apa. Catatan privat, diarsipkan dengan benar.
- **`monthly-close`** adalah program (`x` untuk ketiga audiens — siapa pun boleh menjalankannya) yang dimiliki `root`: siapa pun boleh *menjalankan* program tuan tanah, tetapi hanya tuan tanah yang boleh *mengubahnya*. Perbedaan antara menjalankan alat dan bisa mengubahnya adalah salah satu yang tertua dan paling berguna di seluruh pokok bahasan ini.

Empat baris, dan kamu telah membaca kebiasaan sebuah organisasi: apa yang dibagikannya, apa yang dilindunginya, dan di mana keadaan bawaannya yang mengambil keputusan. Inilah arti "mengaudit izin" di tingkat dasar — bukan pemindai, melainkan pembacaan ini, dalam skala besar, dengan pertanyaan tetap *apakah itu disengaja?*

Dua pelajaran hidup di sini. Pertama, izin diperiksa begitu konstan sehingga mereka menjadi tak terlihat — sampai mereka salah, dan pada titik itu mereka biasanya salah ke arah yang berbahaya: sesuatu yang bisa dibaca semua orang yang seharusnya hanya bisa dibaca satu orang. Kedua, izin melekat pada *akun*, bukan pada manusia — yang merupakan jembatan ke gagasan berikutnya, dan ke Bagian Tiga.

### Pengguna mesin: akun, dan satu akun yang mengungguli semua

> [!WARNING]
> Sistem operasi mengenali **akun pengguna**: identitas bernama, masing-masing dengan berkasnya sendiri, izinnya sendiri, pandangannya sendiri tentang mesin. Ketika "kamu" masuk ke laptopmu, mesin sebenarnya berkata: *proses yang dimulai dalam sesi ini akan bertindak sebagai akun ini, dan sistem izin akan menilai mereka berdasarkan itu.* Program yang kamu jalankan mewarisi kekuasaanmu — tidak lebih, dan yang penting, tidak kurang. Program jahat yang kamu tertipu untuk menjalankannya tidak perlu melanggar aturan apa pun untuk membaca dokumenmu: ia *adalah* kamu, sejauh yang diketahui lemari arsip. Satu fakta itu menjelaskan mayoritas kompromi komputer sehari-hari.

Berdiri terpisah dari akun biasa adalah **<mark>administrator</mark>** — di Windows, Administrator dan prompt elevasi yang bertanya "izinkan program ini membuat perubahan?"; di Linux dan macOS, akun bernama **<mark>root</mark>**, dan mekanisme `sudo` yang meminjamkan kekuasaannya sebentar. Akun ini mengungguli sistem izin itu sendiri: ia bisa membaca setiap berkas, mengubah setiap aturan, memasang bagian baru dari sistem operasi. Karena itu pekerjaan biasa dilakukan dari akun biasa, dengan elevasi diminta hanya ketika dibutuhkan — hak istimewa terkecil lagi, kini dalam bentuknya yang paling berdampak, karena perbedaan antara "penyerang menjadi aku" dan "penyerang menjadi tuan tanah" adalah perbedaan antara hari yang buruk dan mesin yang hilang.

Kamu bisa bertanya kepada mesinmu sendiri siapa menurutnya kamu, sekarang juga:

```bash
whoami
```

```bash
id
```

Yang pertama mencetak nama akunmu; yang kedua (Linux/macOS) mencantumkan grup-grup tempat akunmu berada — audiens yang melaluinya izin mencapaimu. Di Windows, `whoami` bekerja secara identik di command prompt. Perintah-perintah sepele ini, dalam praktik profesional, termasuk hal pertama yang dijalankan di mesin asing mana pun, karena segala hal lainnya — apa yang bisa dibaca, diubah, atau dicapai — mengikuti jawabannya.

### Penyimpanan dan enkripsi saat diam

Memori adalah meja kerja; penyimpanan adalah arsip — dan arsip dicuri secara utuh. Laptop hilang, disk dibuang, mesin sewaan diberikan kepada orang lain. **<mark>Enkripsi saat diam</mark>** (encryption at rest) menjawab ini: isi disk diacak dengan sebuah kunci, sehingga disk tanpa kunci adalah derau. Ponselmu hampir pasti sudah melakukan ini, dengan kunci yang dijaga kode kuncimu; laptop menawarkan hal yang sama (BitLocker di Windows, FileVault di macOS, LUKS di Linux). TLS bab 01 melindungi data *dalam perjalanan*; ini melindungi data *saat diam*; dan meja kerja Bagian Dua — memori — adalah tempat data duduk *sedang dipakai*, terbuka secara keharusan. Ketiga keadaan itu, dan perlindungan mana yang mencakup yang mana, membentuk kisi yang layak dihafal:

| Keadaan data | Di mana ia berada | Apa yang melindunginya |
|---------------|-------------|------------------|
| Dalam perjalanan | Melintasi jaringan | TLS dan terowongan (bab 01) |
| Saat diam | Di disk dan dalam cadangan | Enkripsi disk; izin akses |
| Sedang dipakai | Di memori, sedang dikerjakan | Pagar sistem operasi antar proses — dan hampir tidak ada yang lain |

Baris ketiga adalah yang jujur, dan ia menjelaskan pola berulang dalam insiden serius: perlindungan yang sangat baik di jalan dan di arsip sama sekali bukan pertanyaannya begitu penyerang berada *di dalam*, membaca meja kerja. Pertahanan berlapis dimulai dengan mengetahui baris mana yang dicakup pertahanan tertentu.

### Log: buku harian mesin

Mesin yang berjalan menulis buku harian. Sistem operasi dan layanan mencatat peristiwa — login dan login yang gagal, program yang dimulai, kesalahan, koneksi yang diterima — sebagai baris bertanda waktu dalam **<mark>log</mark>**. Log tidak glamor dan sangat diperlukan, karena alasan yang mengikuti dari semua hal di atas: izin dan firewall *mencegah* apa yang bisa mereka cegah, tetapi pencegahan tidak pernah lengkap, dan ketika sesuatu lolos, buku harian adalah cara siapa pun mengetahui apa yang terjadi, dalam urutan apa, dan sejauh apa ia pergi.

> [!IMPORTANT]
> Tiga sifat membuat log menjadi topik keamanan dan bukan rincian rumah tangga. Pertama, log hanya berguna jika mereka *bertahan*: buku harian yang disimpan di mesin yang sama, bisa ditulis oleh akun-akun yang digambarkannya, bisa disunting oleh siapa pun yang mengompromikan akun-akun itu — itulah sebabnya lingkungan serius mengirim log segera ke simpanan terpisah yang tidak bisa disentuh akun biasa (pertahanan berlapis, diterapkan pada bukti). Kedua, log hanya berguna jika seseorang *membacanya*: pertanyaan tetap di akhir bab ini mencakup "di mana kami akan *melihatnya*?" persis karena log yang tidak dipantau adalah buku harian yang ditulis untuk tidak ada siapa-siapa. Ketiga, log sendiri bersifat sensitif: buku harian setia tentang siapa melakukan apa, di mana, dan kapan berharga bagi pembela maupun penyerang, dan dilindungi sebagaimana mestinya.

### Perangkat lunak dan pembaruan: dari mana program berasal

Setiap proses di mesin tiba dengan suatu cara. Program dipasang — oleh pabrikan, oleh pengguna, oleh administrator — dan kemudian, yang krusial, mereka *berubah*: pembaruan tiba membawa perbaikan, termasuk perbaikan untuk cacat keamanan yang ditemukan setelah rilis. Selang antara cacat menjadi diketahui dan pembaruan diterapkan adalah salah satu prediktor kompromi paling andal di lingkungan nyata, karena cacat yang diketahui datang dengan instruksi yang diketahui. "Perbarui segera" adalah kalimat paling tidak menarik dalam keamanan dan termasuk yang paling berharga.

> [!CAUTION]
> Pemasangan juga merupakan keputusan kepercayaan, biasanya dibuat tanpa terlihat. Memasang program berarti memberikan penulisnya kekuasaan akun yang memasangnya — untuk administrator, kekuasaan tuan tanah. Karena itu sistem memeriksa asal-usul: program tiba ditandatangani oleh penerbitnya (tanda tangan yang diverifikasi sistem operasi, persis gagasan sertifikat dari bab 01 dengan pakaian kerja), dari toko terkurasi, atau dari internet terbuka tanpa pemeriksaan sama sekali. Perbedaan di antara rute-rute itu adalah perbedaan di antara kebanyakan infeksi dunia nyata. Cabang rantai pasok Library ini dikhususkan untuk pertanyaan yang dibuka paragraf ini: *bagaimana kamu tahu program yang kamu pasang adalah program yang ditulis penulisnya?*

### Layanan: staf yang tidak pernah keluar

Tidak setiap proses milik seseorang di depan keyboard. **<mark>Layanan</mark>** (disebut *daemon* di Linux dan macOS) adalah proses yang berjalan di latar belakang, tanpa pengguna mana pun yang masuk, melakukan pekerjaan tetap mesin: menyajikan halaman web, menjawab pertanyaan DNS, mendengarkan administrasi jarak jauh, memeriksa pembaruan. Mereka berjalan di bawah akun khusus mereka sendiri — idealnya yang sempit, hanya bisa menyentuh berkas mereka sendiri. Toko dari bab 01, di servernya, persis adalah ini: layanan aplikasi, layanan basis data, masing-masing sebuah akun, masing-masing dengan izin, masing-masing penyewa sistem operasi. Ketika bab-bab berikutnya berbicara tentang "mengompromikan layanan web," makna presisinya adalah: *penyerang mendapatkan kekuasaan akun layanan itu* — dan apa yang terjadi berikutnya adalah pertanyaan izin, dijawab oleh semua hal di bagian ini.

### Mesin di dalam mesin: virtualisasi dan kontainer, dalam kata-kata sederhana

Satu kerutan modern harus diperkenalkan di sini, karena bab-bab berikutnya mengasumsikannya dan ia membingungkan setiap pemula yang menemuinya tanpa perkenalan. "Server-server" dalam bab ini sering kali bukanlah mesin fisik sama sekali.

**<mark>Mesin virtual</mark>** (virtual machine) adalah mesin yang disimulasikan oleh perangkat lunak: satu komputer fisik berpura-pura menjadi beberapa komputer lengkap, masing-masing dengan sistem operasinya sendiri, akunnya sendiri, dan izinnya sendiri, masing-masing yakin ia sendirian. Kepura-puraan itu dipelihara oleh lapisan bernama *<mark>hypervisor</mark>*, dan para penyewa dipagari satu sama lain olehnya. Menyewa "server" dari penyedia cloud biasanya berarti menyewa satu dari simulasi ini di mesin fisik yang dibagi dengan orang asing — itulah sebabnya integritas hypervisor adalah topik keamanan: ia adalah pagar antar penyewa yang belum pernah bertemu.

**<mark>Kontainer</mark>** (container) adalah kepura-puraan yang lebih ringan: bukan seluruh mesin simulasi, melainkan lingkungan berpagar *di dalam* satu sistem operasi — pandangannya sendiri tentang berkas dan proses, berbagi kernel tuan tanah (inti sistem operasi). Kontainer mulai dalam sekejap dan berdesakan padat, jadi layanan modern dibangun dari kawanan mereka; pagarnya lebih tipis daripada pagar mesin virtual, yang merupakan pertukaran yang disengaja, dibuat dengan sadar, dan diperiksa di cabang cloud.

Untuk tujuan bab ini pelajarannya sederhana dan menjernihkan: **setiap gagasan sejauh ini — proses, izin, akun, layanan — berlaku tanpa perubahan di dalam simulasi.** Mesin virtual punya pengguna dan akun root. Kontainer menjalankan proses sebagai suatu akun. Lapisannya berrekursi; pertanyaannya tidak berubah. Ketika bab-bab berikutnya berkata "host" versus "tamu" (guest), mereka maksudkan mesin fisik dan tuan tanah versus penyewa simulasi — dan meloloskan diri dari tamu ke host dihargai penyerang persis karena alasan tuan tanah yang kini kamu pahami.

## Bagian tiga: identitas — bagaimana mesin mengenal orang

> **Ide besar:** Autentikasi membuktikan siapa dirimu; otorisasi memutuskan apa yang boleh kamu lakukan — dan mencampuradukkan keduanya salah mendiagnosis setiap kegagalan identitas.

### Akun: bentuk lokal identitas

Perbesar dari satu mesin. **<mark>Akun</mark>** adalah klaim tersimpan: sebuah nama, cara membuktikan nama itu milikmu hari ini, dan catatan tentang apa yang boleh dilakukan nama itu. Toko bab 01 menyimpan akun; laptopmu menyimpan akun; sistem perusahaan menyimpan akun. Bagian Dua menunjukkan akun *di dalam* satu mesin; gagasannya digeneralisasi ke sistem mana pun yang harus membedakan orang.

Dua pekerjaan terus-menerus dicampuradukkan dalam percakapan sehari-hari, dan tindakan terpenting bab ini adalah memisahkannya:

- **<mark>Autentikasi</mark>** (authentication) — membuktikan kamu adalah orang yang menjadi pemilik akun. "Kamu siapa, dan buktikan." (Para profesional menyingkatnya *AuthN*.)
- **<mark>Otorisasi</mark>** (authorization) — memutuskan apa yang boleh dilakukan identitas yang terbukti itu. "Sekarang kami tahu kamu siapa, apa yang boleh kamu sentuh?" (*AuthZ*.)

> [!TIP]
> Bab 01 sudah menyelundupkan perbedaan ini melewatimu: status `401` berarti autentikasi hilang; `403` berarti autentikasi berhasil dan otorisasi gagal. Pemisahan itu penting karena keduanya gagal secara berbeda, diperbaiki secara berbeda, dan diserang secara berbeda. Sistem bisa mengautentikasimu tanpa cacat dan mengotorisasimu secara bencana — membiarkan setiap pengguna yang terbukti membaca catatan semua orang — dan judul berita tetap akan menyebutnya "masalah login." Bukan. Belajarlah bertanya, tentang kegagalan identitas apa pun: *pekerjaan mana dari keduanya yang salah?*

### Kata sandi: rahasia bersama, dan batas jujurnya

Bukti klasik adalah **<mark>kata sandi</mark>** (password): rahasia yang diketahui pemegang akun dan sistem. Logikanya sederhana dan kelemahannya struktural, bukan soal kecerobohan pengguna:

- Rahasia yang dibagi adalah rahasia yang disimpan. Sistem harus menyimpan sesuatu untuk memeriksa percobaanmu. Sistem yang dibangun baik tidak menyimpan kata sandinya sendiri melainkan *<mark>hash</mark>* — sidik jari matematis satu arah: mudah dihitung dari kata sandi, tidak layak dibalik menjadi kata sandi itu. Ketika kamu masuk, percobaanmu disidikjari dan sidik jarinya dibandingkan. Daftar sidik jari yang dicuri tetap berharga bagi penyerang — mereka bisa menyidikjari tebakan secara luring, dengan kecepatan mesin, dan menemukan yang cocok — itulah sebabnya *kekuatan* kata sandi sebenarnya adalah soal berapa banyak tebakan yang harus dibakar penyerang, dan mengapa "panjang, unik, dan dibuatkan" mengalahkan "pintar."
- Manusia memakai ulang rahasia. Daftar curian satu situs menjadi kunci untuk dicoba di setiap situs lain, teknik yang diperlakukan bab-bab berikutnya secara formal. Pertahanannya bukan nasihat; melainkan keunikan per akun, yang pada skala manusia berarti pengelola kata sandi (password manager) — perangkat lunak yang mengingat apa yang secara terbukti tidak bisa diingat manusia.
- Bukti itu membuktikan pengetahuan, bukan kehadiran. Siapa pun yang tahu rahasianya lolos. Kata sandi bisa ditebak, dicuri, dipancing (phishing), atau dibeli — dan sistem tidak bisa membedakan antara pemilik yang mengetik dan orang asing yang mengetik, karena *tidak ada perbedaan yang bisa dilihat sistem*.

### MFA: bukti lebih dari satu jenis

**<mark>Autentikasi multifaktor</mark>** (MFA) menjawab batas kata sandi dengan menuntut bukti dari *jenis* yang berbeda:

- **Sesuatu yang kamu tahu** — kata sandinya sendiri.
- **Sesuatu yang kamu miliki** — ponsel yang menerima atau menghasilkan kode, atau kunci perangkat keras kecil.
- **Sesuatu yang kamu adalah** — sidik jari atau wajah, diperiksa oleh perangkatmu.

Logika keamanannya adalah kemandirian: mencuri kata sandi (kegagalan pengetahuan) seharusnya tidak sekaligus menyerahkan ponselmu (kepemilikan). Dua kata sandi bukanlah dua faktor — mereka adalah jenis bukti yang sama, rentan terhadap pencurian yang sama. Kode satu kali dari aplikasi autentikator adalah bukti kepemilikan berumur pendek: aplikasi dan server berbagi benih rahasia, dan keduanya menghitung enam digit yang sama untuk jendela setengah menit saat ini, jadi kode itu membuktikan "aku memegang perangkat dengan benih itu" dan kedaluwarsa sebelum bisa dipakai ulang.

> [!WARNING]
> Kejujuran tentang batasnya, karena Library ini tidak menjual kenyamanan: MFA sangat menaikkan biaya pengambilalihan akun tetapi tidak mengakhirinya. Kode bisa dipancing secara waktu nyata oleh halaman palsu yang meneruskannya seketika; sesi bisa dicuri *setelah* MFA dipenuhi, karena tiket sesi dari bab 01 adalah instrumen pembawa yang tidak lagi bertanya bagaimana kamu membuktikan dirimu; dan prosedur pemulihan — "aku kehilangan ponselku" — sendiri adalah sistem autentikasi, sering lebih lemah daripada yang mereka selamatkan. MFA adalah tembok kuat dengan pintu-pintu yang kamu harapkan; bab-bab berikutnya berjalan mengelilinginya secara metodis, dan kamu akan memahami setiap rute karena kamu memahami apa sebenarnya tembok itu.

### Token: identitas, yang dibawa

Cookie sesi bab 01 adalah **<mark>token</mark>** pertamamu: artefak portabel yang mewakili identitas yang terautentikasi, disajikan alih-alih bukti asli. Token digeneralisasi jauh melampaui cookie. Sistem modern menyerahkan token kepada *program* juga, bukan hanya browser — aplikasi yang bertindak atas namamu membawa token yang berkata "pengguna mengizinkan aplikasi ini membaca kalender mereka," dicakupkan pada pekerjaan dan masa hidup itu, bisa dicabut tanpa mengubah kata sandimu.

Kata itu — **<mark>dicakupkan</mark>** (scoped) — adalah kemajuan nyata gagasan token atas kata sandi. Kata sandi bersifat semua-atau-tidak sama sekali dan berumur panjang: kekuasaan penuh, selamanya, sampai diubah. Token yang dirancang baik adalah *delegasi*: kekuasaan terbatas, waktu terbatas, audiens terbatas. Ketika kamu memberikan aplikasi ponsel akses ke fotomu, versi sehat dari pemberian itu adalah token yang bisa membaca foto, tidak bisa membaca email, kedaluwarsa, dan bisa ditarik dari halaman pengaturan. Pertanyaan keamanan yang dimunculkan token adalah pertanyaan tentang delegasi mana pun: *siapa yang menerbitkannya, untuk siapa, untuk apa, sampai kapan — dan apakah pihak yang menerimanya memeriksa keempatnya?* Kamu akan menemui keempat pertanyaan itu lagi, sama dalam semangatnya, di bab-bab token cabang identitas.

### Otorisasi dalam praktik: grup, peran, dan penumpukan

Otorisasi terdengar abstrak sampai kamu menyaksikannya dikelola. Dalam praktiknya, izin jarang diberikan orang per orang, objek per objek — tidak ada yang bisa memelihara itu. Sebaliknya, sistem memakai **<mark>grup</mark>** (di mesin) dan **<mark>peran</mark>** (di organisasi): bundel izin bernama — "keuangan," "tim dukungan," "administrator basis data" — dan kekuasaan seseorang adalah jumlah bundel tempat ia berada. Memberikan akses menjadi "tambahkan Ana ke keuangan," dan mencabutnya menjadi mengeluarkannya lagi.

Pembundelan ini adalah satu-satunya skema yang bisa diskalakan, dan ia punya penyakit khas: **<mark>penumpukan</mark>** (accumulation). Orang berganti pekerjaan dan mendapat bundel baru; bundel lama diam-diam dibiarkan di tempatnya, karena menghapus akses merusak sesuatu secara terlihat sementara membiarkannya tidak merusak apa pun yang disadari siapa pun. Selama bertahun-tahun, akun menyimpang ke arah memegang jauh lebih banyak daripada yang dibutuhkan pekerjaan mereka saat ini — pelanggaran hak istimewa terkecil yang lambat dan sunyi, dilakukan oleh kebaikan dan ketergesaan alih-alih niat jahat. Penawarnya tidak glamor: *tinjauan akses* (access review) berkala, di mana seseorang yang berwenang membaca bundel-bundel itu dan bertanya tentang masing-masing, "masih dibutuhkan?" Cabang identitas memperlakukan disiplin tinjauan sebagai topik kelas satu, karena dalam investigasi nyata perbedaan antara insiden yang terkandung dan bencana sangat sering adalah bundel lama yang terlupakan pada akun yang dikompromikan.

### Kehidupan sebuah akun: bergabung, berpindah, pergi

Akun tidak statis; mereka mengikuti pekerjaan. Para profesional mengelolanya sebagai siklus hidup dengan tiga peristiwa, masing-masing dengan disiplinnya sendiri:

- **Bergabung (joiner).** Seseorang tiba. Akun dibuat — idealnya satu kali, di IdP, dan disebarkan oleh federasi — dengan persis bundel yang dibutuhkan pekerjaan awal, MFA didaftarkan pada hari pertama, dan kata sandi yang ditetapkan oleh orang itu sendiri, bukan dikirimkan lewat email kepadanya oleh TI (kata sandi yang pernah diketahui orang lain adalah kata sandi yang sudah dibagikan).
- **Berpindah (mover).** Orang itu berganti peran. Bundel baru ditambahkan *dan bundel lama ditinjau untuk dihapus* — langkah yang kelalaiannya menyebabkan penumpukan. Para pemindah adalah titik lemah siklus hidup persis karena tidak ada yang tampak rusak ketika langkah itu dilewati.
- **Pergi (leaver).** Orang itu berangkat. Akun dinonaktifkan — di IdP terlebih dahulu, agar federasi menutup setiap pintu sekaligus — dan tokennya dicabut, karena bab 01 mengajarkan bahwa tiket sesi bisa hidup lebih lama daripada kata sandi yang memperolehnya. Kecepatan lebih penting di sini daripada di mana pun dalam siklus hidup: selang antara "tidak lagi diizinkan" dan "tidak lagi mampu" adalah risiko murni, dan organisasi matang mengukurnya dalam menit.

Baca siklus hidup itu sekali lagi dan perhatikan bentuknya: keamanan identitas kebanyakan adalah *administrasi yang dilakukan dengan segera dan tuntas*. Serangan dramatis mendapat bab-babnya; disiplin yang membosankan adalah yang memutuskan apakah mereka bekerja.

```mermaid
flowchart LR
    A["Bergabung: satu akun, MFA didaftarkan pada hari pertama"]
    B["Berpindah: bundel baru ditambahkan, bundel lama ditinjau"]
    C["Pergi: akun dinonaktifkan, token dicabut"]
    A --> B
    B --> C
```

### Passkey: bukti yang lebih baru

Satu perkembangan terkini termasuk dalam bab fondasi karena ia mengubah bentuk autentikasi itu sendiri. **<mark>Passkey</mark>** menggantikan rahasia bersama dengan sepasang kunci matematis: kunci privat yang tidak pernah meninggalkan perangkatmu, dan kunci publik yang disimpan situs. Untuk masuk, situs mengeluarkan tantangan; perangkatmu menandatanganinya dengan kunci privat — dibuka oleh sidik jari, wajah, atau PIN perangkatmu — dan situs memeriksa tanda tangan itu terhadap kunci publik. Tidak ada rahasia untuk diketik, karenanya tidak ada yang bisa dipancing ke halaman tiruan (tanda tangannya terikat pada nama situs yang sebenarnya, dan situs palsu mendapat tanda tangan untuk nama yang salah, yang tidak berguna), tidak ada yang disimpan situs yang bisa diputar ulang pencuri, dan tidak ada yang dipakai ulang antar situs karena setiap situs mendapat pasangannya sendiri.

Passkey adalah MFA yang dilipat menjadi satu gestur — kepemilikan perangkat, dibuktikan oleh sesuatu yang kamu adalah atau kamu tahu secara lokal. Mereka tidak menghapus gagasan-gagasan lama: pemulihan ("aku kehilangan perangkatku") tetap merupakan masalah autentikasi persis sejenis yang digambarkan bab ini, dan tiket sesi tetap membawa identitas setelah buktinya. Cabang identitas membahas passkey pada kedalaman kerja; fondasi yang disimpan adalah arah perjalanannya — *dari rahasia yang dihafal orang menuju bukti yang dilakukan perangkat*.

### Pemulihan: pintu di balik pintu

Setiap sistem autentikasi di bab ini punya sistem bayangan: yang menjawab "aku tidak lagi bisa melewati pintu utama." Kata sandi terlupakan, ponsel hilang, autentikator kedaluwarsa — kehidupan menjamin peristiwa-peristiwa ini, jadi setiap layanan mengoperasikan jalur **<mark>pemulihan</mark>** (recovery): tautan lewat email, sekumpulan kode cadangan, panggilan ke dukungan, pertanyaan tentang masa lalumu.

> [!WARNING]
> Pemulihan layak mendapat paragrafnya sendiri dalam bab fondasi karena ia mematuhi aritmetika yang brutal: **keamanan sebuah akun adalah keamanan jalur masuknya yang *terlemah*, bukan yang terkuat.** Passkey di pintu depan dan alur pemulihan yang menerima "nama hewan peliharaan pertamamu" (fakta, bukan rahasia, di zaman media sosial) adalah gedung dengan pintu baja dan jendela terbuka di sampingnya. Penyerang tahu ini dan berbelanja jendela itu dengan sengaja; karena itu pembela merancang pemulihan agar *setidaknya* sekuat apa yang digantikannya — kode cadangan diperlakukan sebagai kata sandi, agen dukungan dilarang melewati bukti karena simpati, peristiwa pemulihan dicatat dan diperingatkan seperti peristiwa keamanan yang memang mereka adalah.

Ketika kamu menilai keamanan identitas sistem mana pun mulai sekarang — termasuk akunmu sendiri, malam ini — ajukan pertanyaan bab ini kepada sistem bayangannya juga: *bagaimana aku akan masuk jika aku kehilangan segalanya, dan bisakah orang asing menempuh jalur yang sama itu dengan lebih sedikit?* Jawaban jujur atas pertanyaan itu adalah kekuatan sebenarnya dari pintu depan, apa pun bahan pintu depan itu.

### SSO dan federasi: satu pintu untuk seluruh gedung

Seseorang dalam organisasi memakai puluhan sistem. Memberi masing-masing kata sandinya sendiri melipatgandakan setiap kelemahan di atas. **Single sign-on** (SSO) memusatkan buktinya: kamu mengautentikasi satu kali, dengan kuat, ke **<mark>penyedia identitas</mark>** pusat (identity provider, IdP) — layanan yang seluruh pekerjaannya adalah identitas — dan sistem lain menerima kata IdP bahwa kamu terbukti, menerima pernyataan bertanda tangan ("orang ini, terautentikasi pada waktu ini, dengan metode ini") alih-alih kata sandimu.

> [!IMPORTANT]
> Pengaturan itu disebut **<mark>federasi</mark>**: sistem-sistem terpisah yang sepakat memercayai pernyataan otoritas bersama. Manfaatnya nyata — satu pintu kuat, satu tempat menegakkan MFA, satu akun untuk dinonaktifkan ketika seseorang pergi. Risikonya adalah bayangan cerminnya: IdP menjadi target paling berharga di gedung, karena memalsukan pernyataannya berarti menjadi *siapa pun*. Otoritas sertifikat bab 01 adalah federasi untuk situs web; IdP adalah federasi untuk orang, dan cabang identitas Library ini memperlakukan perlindungannya — dan modus kegagalan yang diketahuinya — dengan keseriusan yang setara. Untuk sekarang, pegang bentuknya: **SSO tidak menghapus autentikasi; ia memusatkannya, secara sengaja, di satu tempat yang dijaga baik.**

### Sesi, ditinjau kembali: tempat kedua bab bertemu

Bab 01 berakhir dengan sebuah tiket; bab ini kini bisa menyatakan secara presisi apa tiket itu dalam istilah identitas. Sesi adalah apa yang terjadi *setelah* autentikasi berhasil: buktinya (kata sandi, MFA, passkey) ditukar satu kali dengan token portabel, dan keputusan otorisasi selama sisa kunjungan dibuat berdasarkan identitas yang dinamai token itu. Pemisahan itu punya konsekuensi mendalam yang jarang dilihat pemula dinyatakan secara sederhana:

> **Autentikasi adalah peristiwa; otorisasi adalah proses; sesi adalah jembatan yang paling suka dicuri penyerang, karena ia membiarkan mereka melewati peristiwanya sama sekali.**

Pemancing harus mengalahkan peristiwanya — kata sandi, prompt, MFA. Pencuri sesi hanya membutuhkan artefak yang dihasilkan peristiwa itu, disalin dari penyimpanan browser atau baris log yang ceroboh, dan sistem akan memperlakukan salinan itu sebagai orangnya selama sesi itu hidup. Inilah sebabnya masa hidup sesi, bendera tiket (bab 01 `HttpOnly`, `Secure`, `SameSite`), dan pencabutan saat pergi (disiplin kepergian bab ini) adalah kontrol identitas dan bukan trivia browser — dan mengapa cabang identitas memberikan keamanan sesi dan cookie babnya sendiri di antara skill-skill.

### Identitas mesin: program juga butuh bukti

Orang bukanlah satu-satunya yang mengautentikasi. Ketika aplikasi toko berbicara dengan basis datanya, basis data mengajukan pertanyaan yang sama — *kamu siapa, dan buktikan* — dan aplikasi menjawab dengan kredensialnya sendiri: akun layanan dan rahasia, atau sertifikatnya sendiri. Ketika laptopmu mengambil pembaruan, ia memeriksa sertifikat server pembaruan sebelum memercayai balasannya. **<mark>Identitas mesin</mark>** adalah disiplin yang sama yang diarahkan pada perangkat lunak: nama untuk layanan, bukti yang mereka sajikan, izin yang dicakupkan pada pekerjaan mereka.

Paralelnya persis, dan begitu pula modus kegagalannya. Rahasia layanan yang ditulis dengan ceroboh ke berkas yang bisa dibaca semua orang adalah kata sandi di catatan tempel. Akun layanan yang diberi kekuasaan tuan tanah "untuk menghemat waktu" adalah penumpukan, dalam bentuk mesin. Sertifikat yang tidak diperbarui siapa pun kedaluwarsa pada jam terburuk, sama seperti akses seseorang yang lepas. Cabang-cabang berikutnya memperlakukan kredensial mesin — kunci API, akun layanan, sertifikat — dengan keseriusan yang sama seperti milik manusia, karena penyerang melakukannya: rahasia layanan yang dicuri adalah identitas, dengan segala yang boleh dilakukan identitas itu, dan tidak ada manusia yang menyadari kata sandi mereka dipakai pukul 3 pagi karena tidak ada manusia yang terlibat.

## Selingan: tiga lapisan di sakumu

> **Ide besar:** Ponselmu adalah anggota LAN, sebuah sistem, dan dompet identitas sekaligus — uji setiap klaim abstrak terhadapnya.

Sebelum menyusun lapisan-lapisan menjadi organisasi, perhatikan bahwa kamu sudah membawa contoh lengkapnya. Ponselmu:

- **adalah warga jaringan dua kali** — di LAN rumahmu lewat Wi-Fi, dan di WAN raksasa operatormu lewat data seluler, berpindah lingkungan tanpa bertanya kepadamu;
- **adalah sistem** — sistem operasi yang menjalankan proses (aplikasi dan layanan latar), memagari memori mereka, menyimpan berkas di bawah izin sehingga satu aplikasi tidak bisa begitu saja membuka laci aplikasi lain (di ponsel, pemagaran ini adalah acara utamanya, dan prompt izin yang kamu setujui adalah pernyataan lemari arsip dari Bagian Dua, diterjemahkan untuk ibu jari);
- **adalah perangkat identitas** — ia menyimpan akun-akunmu, melakukan MFA-mu, menyimpan passkey-mu, dan menyajikan tiket sesimu, itulah sebabnya kehilangannya adalah insiden identitas dan bukan sekadar kehilangan properti, dan mengapa layar kuncinya — upacara autentikasi terkecil dalam hidupmu — membawa begitu banyak beban.

Ketika klaim abstrak di bab-bab berikutnya terasa licin, ujilah terhadap ponsel di tanganmu. Ia adalah anggota LAN, sistem, dan dompet identitas secara bersamaan, dan begitu pula setiap mesin lain di buku ini.

## Tiga lapisan, disusun: satu organisasi

> **Ide besar:** Tidak ada satu lapisan yang menyelamatkan perusahaan; kegagalan parsial dan pertahanan parsial berjumlah menjadi keselamatan, dan serangan berjalan di antara lapisan-lapisan itu.

Sekarang rakitlah. Bayangkan perusahaan sederhana — empat puluh orang, satu kantor, sebuah situs web, pelanggan. Telusuri lingkungannya dengan mata bab ini:

- **Jaringan.** LAN kantor tersegmentasi: mesin staf di satu segmen, tamu di segmen lain yang hanya mencapai internet, printer dan kamera dikarantina di segmen ketiga. Firewall di perbatasan menegakkan tolak-secara-bawaan untuk lalu lintas masuk. Staf yang bekerja dari rumah masuk melalui terowongan terenkripsi (VPN — koridor privat melintasi internet publik, sehingga paket pekerja rumahan berjalan tersegel sampai tiba di dalam perbatasan). Situs web publik hidup di tempat lain, di mesin sewaan, di balik pintu depan bab 01.
- **Sistem.** Setiap anggota staf punya laptop: sistem operasi, akun mereka sendiri, kekuasaan standar (bukan administrator). Server — fisik atau sewaan — menjalankan layanan di bawah akun layanan: layanan email, layanan berkas, layanan basis data, masing-masing dipagari izin. Cadangan dibuat oleh layanan yang akunnya bisa membaca segalanya dan hanya menulis ke simpanan cadangan — hak istimewa terkecil yang direkayasa agar bahkan layanan biasa yang sepenuhnya dikompromikan tidak bisa menulis ulang sejarah.
- **Identitas.** Satu IdP menyimpan orang-orangnya. Bergabung dengan perusahaan menciptakan satu akun; akun itu, lewat SSO, membuka email, berkas, dan alat internal, masing-masing menerapkan otorisasinya sendiri ("berada di grup keuangan" adalah yang membuka folder keuangan — IdP membuktikan *siapa*, izin folder memutuskan *apa*). Meninggalkan perusahaan menonaktifkan satu akun, dan pintu-pintu menutup di mana-mana sekaligus — federasi bekerja sebagaimana dimaksudkan. Para administrator memegang akun terpisah yang lebih kuat untuk pekerjaan administratif, dipakai hanya saat dibutuhkan, karena Bagian Dua mengajarkan apa artinya ketika kunci tuan tanah adalah kunci yang dipakai sehari-hari.

```mermaid
flowchart TD
    A["Satu organisasi: empat puluh orang, satu kantor, sebuah situs web"]
    B["Lapisan jaringan: segmen, perbatasan, buku aturan firewall"]
    C["Lapisan sistem: proses, izin, akun layanan"]
    D["Lapisan identitas: satu IdP, MFA, otorisasi yang ditinjau"]
    A --> B
    A --> C
    A --> D
```

Tidak ada dalam gambaran ini yang eksotis. Ia adalah pengaturan biasa yang layak — dan ia cukup untuk melihat di mana pekerjaan keamanan hidup:

- **Di lapisan jaringan:** menggambar perbatasan, menulis buku aturan firewall, memutuskan segmentasi, mengawasi lalu lintas antar segmen. Pekerjaan peta dan kebijakan.
- **Di lapisan sistem:** menjaga jumlah proses yang berjalan bisa dibaca, izin ketat, akun layanan sempit, elevasi langka, pembaruan diterapkan. Pekerjaan rumah tangga dan inventaris.
- **Di lapisan identitas:** menjaga IdP, menegakkan MFA, mencakupkan token, meninjau siapa punya otorisasi apa, menutup akun dengan segera. Pekerjaan delegasi dan audit.

### Nyaris celaka, diceritakan di jahitannya

Saksikan gambaran tersusun itu membuktikan nilainya. Suatu malam, email meyakinkan mendarat di kotak masuk tim dukungan: "ekspor tiket" yang, sebenarnya, adalah program. Seorang agen dukungan menjalankannya. Menurut aturan Bagian Dua, program itu bertindak dengan kekuasaan akunnya di laptopnya: ia bisa membaca berkasnya, memakai sesinya, berbicara dengan suaranya ke alat internal. Itu adalah kegagalan lapisan pertama, dan tidak ada desain jujur yang menjanjikan ia tidak akan pernah terjadi.

Kini susunan itu menjawab. Laptop duduk di segmen staf: ia tidak bisa mencapai segmen basis data sama sekali (lapisan jaringan — aturan 3 di atas tidak ditulis untuk malam ini, tetapi ia bertahan pada malam ini). Program memanen tiket sesinya untuk alat pelaporan internal — dan tiket itu, dicakupkan dan berumur pendek oleh disiplin lapisan identitas, kedaluwarsa sebelum eksfiltrasi otomatis malam itu diatur, dan tidak bisa membuka alat keuangan yang tidak pernah dimilikinya. Akunnya, ditinjau kuartal lalu, hanya memegang bundel dukungan; penumpukan yang akan menjadikannya kunci kerangka telah dipangkas oleh tinjauan akses yang tidak glamor. Log laptop, dikirim keluar mesin seperti ditentukan Bagian Dua, menunjukkan kepada tim keamanan pohon proses yang tidak seharusnya ada, dan insiden ditutup sebagai rasa malu yang terkandung alih-alih pemberitahuan pelanggaran.

Tidak ada satu lapisan pun yang menyelamatkan perusahaan. Setiap lapisan gagal atau bertahan *sebagian*, dan bagian-bagiannya berjumlah menjadi keselamatan. Aritmetika itu — kegagalan parsial, pertahanan parsial, total yang bisa diterima — adalah wujud pertahanan nyata dari dalam, dan itulah sebabnya Library ini akan terus menolak menilai kontrol apa pun secara terpisah.

Dan di jahitannya — tempat yang paling sering dikunjungi kembali Library ini: perbatasan jaringan yang terlalu memercayai sistem ("di dalam LAN" diperlakukan sebagai identitas), akun layanan dengan keluasan kekuasaan seseorang, token yang hidup lebih lama daripada pekerjaan tempat ia diterbitkan. Serangan, dalam lingkungan tersusun, sangat sering berjalan *di antara* lapisan: kata sandi yang dipancing (identitas) mendarat di laptop (sistem), yang jaringan datarnya (jaringan) membiarkannya berkeliaran ke basis data. Karena itu pertahanan juga tersusun: setiap lapisan diminta membatasi kerusakan yang bisa disebabkan kegagalan lapisan lain. Nama profesional untuk merancang dengan cara itu — asumsikan lapisan akan gagal, dan batasi ledakannya — adalah **<mark>pertahanan berlapis</mark>** (defence in depth), dan ia adalah filosofi desain setiap lingkungan serius yang akan kamu pelajari mulai dari sini.

## Di mana pekerjaan keamanan terjadi, lapisan demi lapisan

> **Ide besar:** Tidak satu pun pertanyaan tetap itu membutuhkan penyerang hadir — pekerjaan keamanan adalah audit terus-menerus atas jawabanmu sendiri.

Untuk membuat susunan itu konkret, berikut lingkungan yang sama dibaca sebagai peta kerja — pertanyaan yang diajukan praktisi keamanan di setiap lapisan, dalam urutan mereka biasanya diajukan:

| Lapisan | Pertanyaan tetapnya |
|-------|------------------------|
| Jaringan | Segmen apa saja yang ada? Apa yang boleh melintas di antaranya, dan siapa yang menulis kebijakan itu? Apa yang menghadap internet publik sama sekali? Di mana kami akan *melihat* lalu lintas aneh? |
| Sistem | Apa yang berjalan, di setiap mesin, dan haruskah ia berjalan? Akun apa saja yang ada, dan seluas apa kekuasaan mereka? Apa yang bisa disentuh akun setiap layanan? Adakah sesuatu yang bisa dibaca semua orang padahal seharusnya tidak? |
| Identitas | Siapa semua orang (dan program) yang punya akun? Bagaimana mereka membuktikan diri, dan seberapa kuat buktinya? Masing-masing diotorisasi untuk apa — dan apakah daftar itu ditinjau, atau hanya ditumpuk? Ketika seseorang pergi, apa tepatnya yang terjadi, dan seberapa cepat? |

> [!IMPORTANT]
> Perhatikan bahwa tidak satu pun dari pertanyaan ini mensyaratkan penyerang hadir. Pekerjaan keamanan kebanyakan adalah ini: pengauditan terus-menerus dan tidak glamor atas jawaban sendiri. Bagian dramatis dari profesi ini — respons insiden, pengujian, emulasi lawan, pokok bahasan sebagian besar skill Library ini — adalah apa yang terjadi ketika pertanyaan tetap diajukan *oleh peristiwa* alih-alih oleh tim.

Perlu dikatakan juga, apa pekerjaan ini *bukan*, karena bab-bab fondasi adalah tempat yang tepat untuk memensiunkan versi filmnya:

- Ia kebanyakan bukan membobol masuk. Pengujian berizin — kerajinan Library ini — adalah fraksi kecil dan disengaja dari pekerjaan keamanan, dilakukan untuk *menemukan* jawaban yang salah atas pertanyaan tetap sebelum peristiwa melakukannya.
- Ia bukan produk. Setiap kontrol di bab ini adalah keputusan yang dipelihara orang; alat menegakkan dan mengamati, tetapi kebijakan, tinjauan, dan proses kepergian yang segera adalah kebiasaan organisasional, tidak bisa dibeli dari siapa pun.
- Ia tidak selesai. Jawaban setiap lapisan membusuk — buku aturan menumpuk, izin menyimpang, layanan baru muncul — dengan laju yang ditentukan oleh seberapa cepat organisasi berubah. Pekerjaan ini adalah praktik, seperti akuntansi atau kebersihan, dan bab-bab di depan mengasumsikan pembaca yang sudah berdamai dengan itu.

```mermaid
flowchart TD
    A["08:55 — Sari membuka laptopnya di rumah"]
    B["08:56 — Laptop bergabung ke Wi-Fi rumahnya"]
    C["08:57 — Ia memulai terowongan perusahaan"]
    D["08:59 — Ia membuka folder keuangan"]
    E["09:02 — Ia membuka folder teknik karena penasaran"]
    F["09:04 — Kolega yang dipancing mencoba folder keuangan yang sama"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## Satu pagi biasa, dibaca tiga arah

> **Ide besar:** Tiga lapisan itu bukan diagram teoretikus; mereka adalah struktur penopang beban di hari Selasa biasa.

Abstraksi mengendap ketika mereka ditelusuri melalui satu hari. Ikuti karyawan rekaan — sebut ia Sari, juru keuangan di perusahaan di atas — melalui sepuluh menit pertamanya, dan saksikan setiap lapisan bergiliran.

1. **08:55 — Sari membuka laptopnya di rumah.** Sistem operasi meminta loginnya: akun di mesin itu, dengan kekuasaan standar (lapisan sistem, identitas pada skala terkecilnya). Disknya terbuka dengan kredensialnya — enkripsi saat diam menyerahkan ke sesi kerja.
2. **08:56 — Laptop bergabung ke Wi-Fi rumahnya.** DHCP meminjamkan alamat kepadanya; ia kini warga LAN rumahnya (lapisan jaringan), jaringan yang tidak dimiliki maupun dipercayai pemberi kerjanya.
3. **08:57 — Ia memulai terowongan perusahaan.** Klien VPN mengautentikasi *dirinya* ke perbatasan perusahaan (lapisan identitas) dan membangun koridor tersegel (lapisan jaringan). Laptopnya kini, untuk tujuan praktis, adalah mesin di segmen staf kantor — segmen yang dicapainya tanpa ia meninggalkan rumah, itulah sebabnya perbatasan bertanya siapa dirinya sebelum memperluasnya.
4. **08:59 — Ia membuka folder keuangan.** Layanan berkas menerima pernyataan IdP-nya — *Sari, terautentikasi pagi ini, dengan MFA* (identitas). Izin folder memeriksa keanggotaan grupnya: keuangan termasuk di antaranya (lapisan sistem menegakkan otorisasi). Folder terbuka.
5. **09:02 — Ia membuka folder teknik karena penasaran.** Identitas sama, terowongan sama, laptop sama — dan penolakan. Tidak ada yang gagal dari jaringan atau loginnya; *otorisasi* saja yang tidak mencakup teknik. Prinsip 403 dari bab 01, memakai pakaian kantor.
6. **09:04 — Kolega di dukungan, yang akunnya dipancing semalam, mencoba folder keuangan yang sama dari negara lain.** Autentikasi sendiri tersandung di sini: IdP menuntut bukti MFA yang tidak dimiliki pemancing (identitas bertahan). Misalkan, dalam versi cerita yang lebih buruk, pemancing memilikinya. Folder akan terbuka — dan kemudian segmentasi menjadi penting: kekuasaan biasa akun yang dipancing mencapai folder tetapi tidak basis data di balik alat pelaporan, tidak simpanan cadangan, tidak pintu administrasi server. Setiap lapisan yang dilintasi penyerang harus dilintasi *secara terpisah*, dengan bukti terpisah, terhadap kebijakan terpisah. Itulah pertahanan berlapis, dialami dari sisi yang salah.

Tidak ada pagi ini yang eksotis, dan itulah intinya: tiga lapisan bukanlah diagram teoretikus. Mereka adalah struktur yang memikul beban dari hari Selasa biasa, dan pekerjaan keamanan adalah kerajinan menjaga setiap lapisan jujur tentang satu pekerjaannya.

## Kesalahpahaman yang dipensiunkan bab ini

> **Ide besar:** NAT bukanlah firewall, alamat bukanlah identitas, dan hak admin adalah sistem izin itu sendiri.

- **"NAT adalah firewall-ku."** NAT berbagi alamat; kesunyian ke dalamnya adalah efek samping. Ia tidak memeriksa, tidak berkebijakan, dan tidak melakukan apa pun terhadap koneksi yang dimulai perangkatmu sendiri.
- **"Kami aman — kami punya firewall."** Firewall menegakkan buku aturan. Kalimat itu tidak mengatakan apa pun tentang buku aturannya, segmen di belakangnya, izin sistemnya, atau lapisan identitas sama sekali.
- **"Hak admin hanya soal kenyamanan."** Kekuasaan administrator adalah sistem izin itu sendiri. Bekerja setiap hari sebagai tuan tanah berarti setiap program yang kamu jalankan — termasuk yang kamu tertipu untuk menjalankannya — juga tuan tanah.

```diff
- "Hak admin hanya soal kenyamanan."
+ Kekuasaan administrator adalah sistem izin itu sendiri — setiap program yang kamu jalankan juga adalah tuan tanah
```

- **"Halaman login adalah masalah keamanan kami."** Autentikasi adalah satu dari dua pekerjaan identitas. Login tanpa cacat yang dipasangkan dengan otorisasi yang menumpuk dan tidak ditinjau adalah bencana yang lebih umum.
- **"MFA berarti kami aman."** MFA memperkuat satu bukti pada satu momen. Sesi, alur pemulihan, dan token hidup setelah momen itu dan punya aturannya sendiri.
- **"Di dalam jaringan berarti tepercaya."** Alamat adalah lokasi, bukan identitas. Lingkungan matang meminta bukti di lapisan aplikasi dan identitas terlepas dari segmen mana permintaan tiba — pendekatan yang disebut industri *zero trust*, yang kurang merupakan produk dan lebih merupakan kalimat ini yang dianggap serius.

```diff
- "Di dalam jaringan berarti tepercaya."
+ Alamat adalah lokasi, bukan identitas — lingkungan matang meminta bukti terlepas dari segmennya
```

- **"Enkripsi melindungi data kami."** Data mana, dalam keadaan apa? Perjalanan, diam, dan dipakai adalah tiga masalah berbeda dengan tiga jawaban berbeda, dan hanya dua di antaranya berbentuk enkripsi.
- **"Menghapus akun adalah tugas TI."** Langkah kepergian adalah kontrol keamanan dengan jam padanya. Setiap jam bukti orang yang sudah pergi masih bekerja adalah satu jam risiko murni yang tidak perlu.
- **"Penyedia cloud menangani keamanan sekarang."** Penyedia menangani lapisan *miliknya* — gedung, hypervisor, kain penghubung. Akunmu, izinmu, buku aturanmu, dan disiplin identitasmu pindah rumah; mereka tidak pensiun.
- **"Kami lulus audit, jadi kami aman."** Audit mengambil sampel jawaban atas pertanyaan tetap pada satu momen. Penumpukan, penyimpangan, dan cacat baru berlanjut keesokan paginya. Keamanan adalah penanyaan terus-menerus, bukan sertifikat di dinding.
- **"Orang kami tidak akan pernah tertipu itu."** Nyaris celaka di bab ini dimulai dengan seseorang yang tertipu persis itu. Desain yang mensyaratkan kesempurnaan manusia bukanlah desain; mereka adalah harapan dengan anggaran.

```diff
- "NAT adalah firewall-ku."
+ NAT berbagi alamat; kesunyian ke dalamnya adalah efek samping
```

## Bab ini dalam satu halaman

> **Ide besar:** Kepercayaan, dipakai dengan presisi, berarti ketergantungan — setiap sistem bergantung pada sesuatu, dan pekerjaannya adalah menjaga ketergantungan itu eksplisit, terverifikasi, dan kecil.

- **Jaringan** adalah mesin-mesin yang bertukar paket. **LAN** adalah lingkungan lokal yang memakai alamat privat; **WAN** menghubungkan lingkungan-lingkungan; **router** meneruskan paket berdasarkan keputusan lokal dari tabel yang dibangun di atas pengumuman yang dipercayai.
- **DHCP** menyerahkan alamat dan petunjuk arah kepada pendatang baru — dan dipercayai. **NAT** membiarkan seluruh rumah tangga berbagi satu alamat publik; efek perlindungannya adalah efek samping, bukan desain. **Firewall** menegakkan kebijakan tertulis di perbatasan; kebijakannya, dan keadaan bawaannya, adalah keputusan keamanan yang sebenarnya. **Segmentasi** menerapkan hak istimewa terkecil di dalam gedung.
- **Sistem operasi** mengelola perangkat keras dan menciptakan berkas, proses, dan pengguna. **Proses** adalah program yang hidup dengan **memori** berpagar; **berkas** membawa pernyataan izin — pemilik, grup, semua orang; baca, tulis, jalankan — diperiksa pada setiap sentuhan.
- **Akun** adalah cara sistem mewakili orang; program yang kamu jalankan bertindak dengan kekuasaan akunmu. Akun **administrator/root** mengungguli sistem izin dan karenanya dipinjamkan jarang dan sebentar. **Layanan** adalah proses latar yang berjalan di bawah akunnya sendiri, idealnya yang sempit.
- **Autentikasi** membuktikan kamu siapa; **otorisasi** memutuskan apa yang boleh kamu lakukan. Mencampuradukkan keduanya salah mendiagnosis setiap kegagalan identitas.
- **Kata sandi** adalah rahasia bersama dengan batas struktural; sistem menyimpan sidik jari (hash) mereka, dan pemakaian ulang antar situs adalah bencana sehari-hari. **MFA** menambahkan jenis bukti yang mandiri. **Token** adalah delegasi identitas yang portabel, idealnya dicakupkan dan berumur pendek. **SSO/federasi** memusatkan bukti di **penyedia identitas** yang pernyataannya dipercayai sistem lain — satu pintu kuat, dan karenanya target paling berharga di gedung.
- Lingkungan nyata menyusun ketiga lapisan, dan serangan maupun pertahanan berjalan di antara mereka. **Pertahanan berlapis** adalah disiplin membatasi kegagalan setiap lapisan dengan lapisan lainnya.
- **Kepercayaan**, dipakai secara presisi, berarti *ketergantungan*: setiap sistem bergantung pada sesuatu, dan pekerjaan keamanan adalah menjadikan ketergantungan itu eksplisit, terverifikasi, dan kecil.
- Dan **pemulihan** adalah pintu terlemah sebuah akun menurut desain aritmetika: akun hanya sekuat cara sah termudah untuk kembali ke dalamnya.
- Terakhir: protokol adalah kesepakatan publik, dan keamanan sistem mana pun tidak boleh bersandar pada kerahasiaan mereka — hanya pada kuncinya. Prinsip itu, dari 1883, masih menopang seluruh bidang ini.

## Insiden yang sama, dibaca tiga arah

> **Ide besar:** Baca insiden apa pun dalam tiga arah — jaringan, sistem, identitas — dan pertanyaan yang tidak bisa dijawabnya biasanya adalah temuannya.

Untuk membuktikan lapisan-lapisan itu adalah alat kerja dan bukan poster, ambil satu judul berita realistis — *"Penyerang mengakses catatan pelanggan di peritel menengah"* — dan interogasi ia dengan bab ini:

- **Pembacaan jaringan.** Bagaimana lalu lintas penyerang mencapai apa pun yang penting? Segmen apa saja yang ada, dan apa yang diizinkan melintas di antaranya? Apakah basis data bisa dicapai dari segmen yang tidak punya urusan mendengarnya? Apakah pos pemeriksaan mana pun *melihat* aliran sebesar eksfiltrasi yang keluar?
- **Pembacaan sistem.** Akun siapa yang sedang *diperankan* penyerang, di mesin mana? Apa yang diizinkan akun itu baca? Apakah akun layanan yang dikompromikan sempit atau luas? Apakah lognya utuh, di luar mesin, dan dibaca tepat waktu untuk berarti?
- **Pembacaan identitas.** Bukti siapa yang disajikan — milik seseorang, dipancing atau ditebak; milik layanan, bocor dari berkas; milik token, dicuri setelah login sah? Apakah MFA berlaku di pintu itu? Apakah akun itu telah menumpuk izin melampaui pekerjaannya?

Setiap laporan insiden nyata, dibaca dengan saksama, menjawab pertanyaan-pertanyaan ini dalam suatu urutan — dan yang tidak bisa dijawabnya biasanya adalah temuannya. Ketika bab-bab berikutnya Library ini merekonstruksi insiden langkah demi langkah, pembacaan tiga arah ini adalah perancah tempat mereka dibangun.

## Pertanyaan untuk direnungkan

> **Ide besar:** Fondasi adalah untuk dibawa: mesin mana memercayai apa, dan lapisan mana ini — jaringan, sistem, atau identitas?

- Router rumahmu memakai lima mantel (switch, titik akses, router, DHCP, firewall). Untuk setiap mantel: apa satu pekerjaannya, dan apa yang akan kamu sadari jika ia diam-diam berhenti melakukannya?
- Kolega berkata laptop mereka "tidak menyimpan apa pun — semuanya di cloud." Memakai kisi tiga keadaan, di mana data mereka dalam setiap keadaan, dan perlindungan apa yang berlaku di masing-masing?
- Mengapa "program yang kamu jalankan bertindak sebagai kamu" adalah masalah yang lebih dalam daripada "programnya punya bug"? Desain lapisan mana yang membuat kalimat pertama benar?
- Organisasi menonaktifkan akun orang yang pergi seminggu setelah kepergian, "karena TI sibuk." Beri harga minggu itu dengan jujur: apa, tepatnya, yang tetap mungkin selama itu?
- Akun layanan dan akun manusia sama-sama dicuri rahasianya. Daftarkan cara kedua insiden itu berbeda — dalam deteksi, dalam kerusakan, dalam pemulihan.
- Jika protokol harus diasumsikan publik, apa yang tersisa yang secara sah rahasia dalam sistem yang dirancang baik? Buat daftarnya sesingkat yang bisa kamu lakukan dengan jujur.
- Ambil perusahaan di bab ini dan hapus tepat satu kontrol — segmentasi, MFA, log di luar mesin, atau tinjauan akses. Ceritakan, lapisan demi lapisan, bagaimana kisah nyaris celaka berakhir berbeda. Ulangi untuk setiap kontrol. Penghapusan mana yang paling menakutkanmu, dan apakah itu yang telah dilakukan tempat kerjamu sendiri?
- Ponselmu hilang di kereta, tidak terkunci selama tiga puluh detik sebelum layarnya tidur. Telusuri tiga lapisan: apa yang bisa dicapai penemu, apa yang menghentikan mereka di setiap lapisan, dan pengaturanmu yang mana yang memutuskan jawabannya *sebelum* kereta itu?
- Layanan yang kamu pakai mengumumkan "enkripsi kelas militer" dalam iklannya. Memakai kosakata bab ini, tuliskan tiga pertanyaan lanjutan yang akan mengubah slogan itu menjadi informasi.
- Gambarlah — di kertas, dengan kata-kata, dalam bentuk apa pun — jaringan rumahmu sendiri sebagai perusahaan bab ini akan menggambarnya: segmen-segmennya, perbatasannya, akun-akunnya. Di mana gambar itu kabur? Kekaburan itu adalah inventaris jujur pertamamu.

## Apa yang dibuka bab ini

> **Ide besar:** Setiap cabang membuka kembali satu lompatan, satu lapisan, atau satu upacara dari dua bab batang — kamu sekarang punya peta, kosakata, dan dua pertanyaan induknya.

Bab ini adalah separuh kedua fondasi Library, dan ia membuka cabang-cabang yang tidak bisa dibuka bab 01:

- **Cabang jaringan** dan [`Arsenal/network/`](../Arsenal/network/) mengasumsikan kamu bisa membayangkan LAN, perbatasan, dan segmen, dan bahwa kamu tahu NAT bukanlah firewall.
- **Bab-bab yang berhadapan dengan sistem** — dan nanti, materi Windows dan Active Directory di [`Arsenal/active-directory/`](../Arsenal/active-directory/) — mengasumsikan proses, izin, dan makna akun administrator.
- **Cabang identitas** dan [`Arsenal/auth/`](../Arsenal/auth/) dimulai persis di tempat Bagian Tiga berakhir: dengan token, federasi, dan garis AuthN/AuthZ, diperiksa pada kedalaman kerja.
- Di atas segalanya, gambaran tersusun — satu organisasi, tiga lapisan, kepercayaan di jahitannya — adalah panggung mental tempat skenario-skenario Library yang lebih besar berlatar. Ketika bab berikutnya berkata "penyerang berpindah dari workstation ke server," kamu akan melihat segmen yang dilintasi, akun yang disalahgunakan, dan izin yang mengizinkannya.

Kamu juga, sejak bab ini, dibekali dua pertanyaan master Library, satu dari setiap bab batang:

1. *Mesin mana yang memercayai apa, atas perkataan siapa?* (bab 01)
2. *Lapisan mana ini — jaringan, sistem, atau identitas — dan apa satu pekerjaan lapisan itu?* (bab ini)

Bawa kedua pertanyaan itu ke setiap cabang. Mereka tidak akan menjawab pertanyaan cabang-cabang itu untukmu — tetapi mereka akan dengan andal memberitahumu di mana jawabannya harus hidup, yang merupakan sebagian besar tujuan fondasi.

## Mendalami lebih jauh

> **Ide besar:** Intinya lengkap untuk segala yang dibangun Library di atasnya; bagian ini menambahkan lapisan presisi berikutnya, dan mengakui penyederhanaannya.

Inti di atas lengkap untuk semua yang dibangun Library di atasnya. Berikut adalah lapisan presisi standar berikutnya, ditandai dengan jujur di mana inti menyederhanakan.

**Catatan tentang model: lapisan OSI.** Pembaca yang melanjutkan ke literatur jaringan akan menemui diagram tujuh lapisan terkenal (model OSI) yang membagi komunikasi menjadi lapisan dari kawat fisik sampai aplikasi. Bab ini sengaja *tidak* memakainya, dan pilihan itu layak mendapat satu kalimat: model OSI adalah taksonomi *protokol*, sangat baik untuk menempatkan teknologi, sementara tiga pertanyaan bab ini — keterjangkauan, mesin, identitas — adalah taksonomi *kepedulian keamanan*, yang merupakan urusan Library ini. Praktisi memakai keduanya, untuk percakapan berbeda. Ketika bab berikutnya berkata "lapisan 7" ia maksudkan lapisan aplikasi taksonomi protokol; ketika ia berkata "lapisan identitas" ia maksudkan pertanyaan ketiga bab ini. Kosakata-kosakata itu hidup berdampingan; jangan biarkan siapa pun menjualkanmu yang satu sebagai pengganti yang lain.

**Pengalamatan, lebih presisi.** Inti berbicara tentang rentang privat sebagai "diawali `192.168.`" — kumpulan cadangan lengkapnya lebih besar (`10.` di awal, `172.16.`–`172.31.`, dan `192.168.`), didefinisikan dalam RFC 1918. Alamat IPv4 adalah angka 32-bit, secara konvensional ditulis sebagai empat oktet desimal; alamat IPv6 adalah 128-bit, ditulis dalam grup heksadesimal — ruang yang lebih panjang ada karena dunia kehabisan ruang yang lebih kecil, dan kedua protokol hidup berdampingan di kebanyakan jaringan saat ini, yang sendiri punya konsekuensi keamanan: kebijakan perbatasan yang ditulis hanya untuk IPv4 bisa meninggalkan pintu IPv6 tanpa penjaga, di jaringan tempat keduanya berjalan.

**Routing, lebih presisi.** "Pengumuman yang dipercayai" antar jaringan dibuat oleh BGP (Border Gateway Protocol), sistem routing pencatat internet antar organisasi. Model kepercayaan BGP terkenal kooperatif, dan kegagalannya — kesalahan konfigurasi dan pembajakan yang disengaja — adalah insiden publik yang terdokumentasi. Di dalam organisasi, routing biasanya lebih sederhana dan statis, tetapi prinsipnya bertahan: keterjangkauan adalah klaim sebelum ia adalah fakta.

**Penyederhanaan, diakui.** Inti menggambarkan firewall sebagai memeriksa "setiap paket atau koneksi." Firewall modern nyata bervariasi: yang sederhana menilai paket secara individual; yang *stateful* melacak koneksi dan menilai paket dalam konteks ("paket ini milik percakapan yang dimulai orang dalam" adalah vonis berbeda dari paket yang sama yang tiba tanpa undangan); dan perangkat yang sadar aplikasi mencoba penilaian tentang makna, merayap ke wilayah aplikasi. Klaim inti bertahan di tempat yang penting: buku aturan dan keadaan bawaannya adalah keputusannya; mesinnya adalah penegakannya.

**Izin, lebih presisi.** Skema pemilik/grup/semua orang adalah model Unix klasik. Windows memakai daftar kontrol akses (access control list) — daftar per objek berisi akun dan grup bernama dengan hak yang halus — yang lebih ekspresif dan setara lebih mudah salah dibaca. Organisasi nyata juga melapisi otorisasi *berbasis peran* di atasnya: izin diberikan kepada peran ("juru keuangan") dan orang ditugaskan ke peran, sehingga kekuasaan seseorang bisa ditinjau sebagai daftar peran pendek alih-alih daftar objek panjang. Pemisahan AuthN/AuthZ adalah yang membuat pelapisan itu mungkin.

**Hashing, lebih presisi.** Hash kata sandi bukanlah enkripsi: enkripsi bisa dibalik dengan kunci, hashing dirancang satu arah. Sistem yang "mengenkripsi kata sandi" secara bisa-dibalik telah membuat kesalahan serius, karena siapa pun yang memperoleh kuncinya memperoleh setiap kata sandi. Praktik modern menambahkan nilai acak per kata sandi (*salt*) sebelum hashing, sehingga kata sandi identik menghasilkan sidik jari berbeda dan tabel tebakan prabangun menjadi tidak berguna, dan memakai fungsi hash yang sengaja lambat sehingga setiap tebakan luring menghabiskan waktu nyata penyerang. Cabang identitas mengembangkan semua ini pada kedalaman kerja.

**Waktu: ketergantungan tak terlihat.** Penyederhanaan yang dibuat inti secara diam-diam: ia mengasumsikan semua mesin sepakat tentang pukul berapa sekarang. Mereka tidak, kecuali mereka berusaha — mesin menyinkronkan jam mereka terhadap layanan waktu (protokolnya adalah NTP), dan jumlah keamanan yang mengejutkan bersandar pada kesepakatan itu. Sertifikat berlaku *di antara tanggal-tanggal*. Kode MFA satu kali dihitung *untuk jendela waktu*. Baris log dari lima mesin hanya bisa ditenun menjadi satu cerita jika tanda waktu mereka berbagi jam. Token kedaluwarsa *pada jam yang dinyatakan*. Mesin yang jamnya salah, atau yang layanan waktunya diganggu, akan membuat keputusan yang dengan percaya diri salah di keempat tempat itu — contoh bagus dari kebiasaan terdalam bab ini: kapan pun sistem bekerja, tanyakan apa yang diam-diam diasumsikannya.

**Mesin sewaan, tanggung jawab bersama.** Ketika "server" organisasi adalah mesin virtual di gedung penyedia cloud, tiga lapisan terbagi antara dua pemilik. Penyedia mengamankan mesin fisik, hypervisor, dan kain yang menghubungkan mereka; pelanggan tetap memiliki segala hal dari sistem operasi tamu ke atas — akunnya, izinnya, buku aturan firewallnya, disiplin identitasnya. Industri menyebut ini *model tanggung jawab bersama* (shared responsibility model), dan makna praktisnya tajam: kebanyakan insiden cloud bukanlah pagar penyedia yang gagal melainkan buku aturan pelanggan, yang ditulis dengan ceroboh di gedung sewaan. Lapisannya tidak berpindah. Hanya tuan tanahnya yang berubah.

**Glosarium bab ini.**

- **Administrator / root** — akun yang mengungguli aturan izin sebuah sistem.
- **Autentikasi (AuthN)** — membuktikan identitas. **Otorisasi (AuthZ)** — memutuskan apa yang boleh dilakukan identitas itu.
- **Pertahanan berlapis** — merancang agar kegagalan satu lapisan dibatasi oleh lapisan lainnya.
- **DHCP** — layanan yang meminjamkan alamat dan petunjuk arah kepada perangkat yang bergabung ke jaringan.
- **Federasi** — sistem-sistem terpisah yang sepakat memercayai pernyataan otoritas identitas bersama.
- **Firewall** — pos pemeriksaan yang menegakkan kebijakan tertulis atas lalu lintas di perbatasan.
- **Hash** — sidik jari satu arah dari data; dipakai untuk menyimpan bukti kata sandi tanpa menyimpan kata sandi.
- **Penyedia identitas (IdP)** — layanan yang pekerjaannya membuktikan orang, untuk banyak sistem sekaligus.
- **LAN / WAN** — jaringan lokal; jaringan dari jaringan-jaringan.
- **Hak istimewa terkecil** — memberikan persis jangkauan yang dituntut pekerjaan, dan tidak lebih; prinsip berulang Library ini.
- **MFA** — autentikasi yang memakai jenis bukti yang mandiri (tahu / miliki / adalah).
- **NAT** — terjemahan alamat yang membiarkan banyak perangkat privat berbagi satu alamat publik.
- **Sistem operasi** — lapisan perangkat lunak yang mengelola perangkat keras dan menciptakan berkas, proses, dan pengguna.
- **Izin** — pernyataan per objek tentang siapa boleh membaca, menulis, atau menjalankan.
- **Proses** — program yang hidup: berjalan, dengan memori dan pemilik.
- **Router** — mesin yang meneruskan paket antar jaringan berdasarkan tabel petunjuk arah lokal.
- **Segmentasi** — membagi jaringan menjadi zona dengan pos pemeriksaan di antaranya.
- **Layanan / daemon** — proses latar yang melakukan pekerjaan tetap, di bawah akunnya sendiri.
- **SSO (single sign-on)** — mengautentikasi satu kali ke IdP dan diterima di tempat lain berdasarkan katanya.
- **Token** — artefak portabel yang mewakili identitas terautentikasi atau delegasi tercakup darinya.
- **Subnet** — rentang alamat yang diperlakukan lokal satu sama lain; unit tempat segmentasi dibangun.
- **Gateway** — alamat jalan keluar dari jaringan lokal; router tempat paket asing diserahkan.
- **Kernel** — inti sistem operasi, yang mengambil komando atas prosesor dan memori saat boot.
- **Hypervisor** — lapisan yang mensimulasikan seluruh mesin, memagari penyewa virtual satu sama lain.
- **Kontainer** — lingkungan berpagar di dalam satu sistem operasi, berbagi kernelnya.
- **VPN (virtual private network)** — koridor tersegel melintasi jaringan publik, menjadikan mesin jauh warga LAN yang jauh.
- **Salt** — nilai acak per kata sandi yang ditambahkan sebelum hashing, sehingga kata sandi identik disidikjari secara berbeda.
- **Secure Boot** — rantai verifikasi estafet boot: setiap tahap memeriksa tanda tangan tahap berikutnya sebelum menjalankannya.
- **Zero trust** — disiplin memverifikasi pada momen pemakaian terlepas dari lokasi jaringan; alamat bukanlah identitas.
- **Tinjauan akses** — pembacaan berkala dan disengaja tentang siapa memegang otorisasi apa, dan apakah mereka masih harus memegangnya.

## Sumber & bacaan lanjutan

- RFC 1918, *Address Allocation for Private Internets* — rentang alamat privat yang dicadangkan: https://www.rfc-editor.org/rfc/rfc1918
- RFC 2131, *Dynamic Host Configuration Protocol* — bagaimana perangkat menerima alamat dan petunjuk arah: https://www.rfc-editor.org/rfc/rfc2131
- RFC 3022, *Traditional IP Network Address Translator* — spesifikasi NAT: https://www.rfc-editor.org/rfc/rfc3022
- RFC 4271, *A Border Gateway Protocol 4 (BGP-4)* — protokol routing antar organisasi: https://www.rfc-editor.org/rfc/rfc4271
- NIST SP 800-63B, *Digital Identity Guidelines: Authentication and Lifecycle Management* — panduan publik otoritatif tentang kata sandi, MFA, dan autentikator: https://pages.nist.gov/800-63-3/sp800-63b.html
- Microsoft Learn, *Access Control overview* dan *How permissions work* — izin dan akun Windows dari vendornya: https://learn.microsoft.com/en-us/windows/security/identity-protection/access-control/access-control
- Halaman man Linux untuk `ps`, `ls`, `id`, dan `sudo` (bisa dibaca di sistem Linux mana pun, mis. `man ps`) — dokumentasi utama untuk perintah-perintah yang dipakai dalam bab ini.
- Cloudflare Learning Center, *What is a firewall?* dan *What is network segmentation?* — penjelas vendor yang cocok dengan perlakuan Bagian Satu: https://www.cloudflare.com/learning/
- OpenID Foundation, dokumentasi *OpenID Connect* — protokol federasi/SSO yang banyak dipakai yang dibangun di atas OAuth 2.0, untuk pembaca yang melanjutkan ke cabang identitas: https://openid.net/connect/
- NIST SP 800-207, *Zero Trust Architecture* — perlakuan formal posisi "alamat bukanlah identitas" yang dipakai dalam bab ini: https://csrc.nist.gov/pubs/sp/800/207/final
- FIDO Alliance, *Passkeys* — penjelasan konsorsium industri itu sendiri tentang mekanika dan penerapan passkey: https://fidoalliance.org/passkeys/
- RFC 8499, *DNS Terminology* — bukan DNS itu sendiri, melainkan model bagi keyakinan bab ini bahwa kata-kata sebuah bidang, didefinisikan secara presisi, adalah separuh substansinya: https://www.rfc-editor.org/rfc/rfc8499

Catatan tentang sumber, seperti di bab 01: RFC dan publikasi NIST adalah rujukan yang memikul beban di sini; dokumentasi vendor (Microsoft, untuk internal Windows) otoritatif untuk platformnya sendiri; dan situs penjelas paling baik dipakai untuk orientasi, bukan arbitrase.

Dengan batang selesai — perjalanan bab 01 dan medan bab ini — cabang-cabang Library dimulai. Setiap cabang membuka kembali satu lompatan, satu lapisan, atau satu upacara dari kedua bab ini dan tinggal di sana untuk satu pendidikan utuh. Kini kamu punya apa yang diasumsikan mereka semua: peta, kosakata, dan dua pertanyaan master.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
