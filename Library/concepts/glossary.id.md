# Glosarium

*Anda di sini: Library ▸ Konsep — naik ke [indeks Konsep](README.id.md) · [pintu depan Library](../README.id.md)*

**Tingkat:** <kbd>Mulai dari sini</kbd> — kamus pohon ini; ditulis untuk semua pembaca, dari hari pertama sampai ahli.

Setiap bidang punya kata-kata yang maknanya lebih dalam daripada kesan pertamanya. Glosarium ini adalah kamus bersama Library: setiap istilah didefinisikan dengan kata-kata sederhana terlebih dahulu, lalu ditegaskan dengan presisi, dan sebagian besar entri menyebutkan kesalahpahaman yang paling sering menjebak pemula. Anda tidak membacanya dari depan ke belakang — Anda tiba di sini dari bab yang memakai kata yang ingin Anda pastikan maknanya, membaca entrinya, lalu kembali dengan kata itu bekerja untuk Anda.

> [!NOTE]
> **Sekilas:** glosarium ini adalah kamus bersama Library — setiap istilah didefinisikan dengan kata-kata sederhana terlebih dahulu, lalu ditegaskan dengan presisi, dan sebagian besar entri menyebutkan kesalahpahaman yang paling sering menjebak pemula. Anda tiba di sini dari sebuah bab, membaca satu entri, lalu kembali dengan kata itu bekerja untuk Anda.

**Sebelum Anda mulai:** tidak ada. Bab ini tidak mengasumsikan pengetahuan apa pun; jika sebuah entri memakai istilah glosarium lain, istilah itu punya entrinya sendiri dan disebutkan dengan huruf *miring* saat pertama kali muncul.

```mermaid
flowchart LR
    A["Library"] --> B["Konsep"]
    B --> C["Glosarium"]
```

## Cara menggunakan glosarium ini

Istilah dikelompokkan menurut jenis pekerjaan tempatnya berada, dalam urutan yang biasanya ditemui pendatang baru: cara kerja komputer dan web, cara kerja identitas dan akses, lalu menyerang, bertahan, membongkar program, dan terakhir bahasa risiko dan aturan. Di dalam satu kelompok, entri berjalan dari yang sehari-hari menuju yang khusus. Entri yang ditandai *bidang ini memakai kata ini dalam dua arti* bukanlah penghindaran — sebagian istilah memang membawa dua makna dalam pemakaian profesional, dan mengetahui keduanya adalah pengetahuan yang benar.

> [!TIP]
> Rujukan silang dalam huruf miring menunjuk ke entri lain dalam glosarium ini. Baris *Di mana ini penting* di akhir banyak entri menunjuk ke bagian Library atau Skills tempat istilah itu bekerja nyata.

Peta di bawah menunjukkan keenam kelompok dalam urutan yang biasanya ditemui pendatang baru:

```mermaid
flowchart TD
    S["Mulai dari istilah di sebuah bab"] --> G1["Dasar-dasar komputasi dan web"]
    G1 --> G2["Identitas dan akses"]
    G2 --> G3["Pekerjaan ofensif"]
    G3 --> G4["Pekerjaan defensif"]
    G4 --> G5["Perekayasaan balik dan malware"]
    G5 --> G6["Tata kelola, risiko, dan aturan"]
    G6 --> B["Kembali ke bab itu"]
```

## Dasar-dasar komputasi dan web

| Istilah | Dalam satu baris |
| --- | --- |
| Program and process | Program adalah instruksi-instruksi, tersimpan dalam sebuah berkas, tidak melakukan apa-apa. |
| Thread | Satu jalur eksekusi di dalam sebuah proses. |
| Operating system and kernel | Operating system (sistem operasi — Windows, Linux, macOS, Android) adalah perangkat lunak yang menjalankan… |
| CPU and register | CPU adalah prosesor: bagian komputer yang menjalankan instruksi, satu langkah kecil pada satu waktu, miliaran… |
| Memory (RAM) | Ruang kerja komputer: penyimpanan cepat dan sementara yang menampung program yang berjalan dan data yang mereka… |
| Stack | Wilayah memori yang dipakai program sebagai tumpukan catatan sementara yang rapi, tersusun… |
| Heap | Wilayah memori yang diminta program dalam potongan-potongan fleksibel selagi berjalan. |
| Source code | Bentuk program yang ditulis manusia. |
| Machine code | Bentuk program yang benar-benar dijalankan CPU. |
| Compiler | Program yang menerjemahkan kode sumber menjadi kode mesin, di muka, sekaligus. |
| Interpreter and bytecode | Interpreter menerjemahkan kode sumber selagi berjalan, sepotong demi sepotong, bukan semuanya di muka. |
| File format | Tata letak yang disepakati untuk suatu jenis berkas: byte mana berarti apa, dalam urutan apa. |
| API (application programming interface) | Cara yang terdefinisi bagi satu program untuk meminta sesuatu kepada program lain. |
| Client and server | Dua peran dalam percakapan melalui jaringan. |
| Protocol | Aturan percakapan yang disepakati antar komputer. |
| IP address and port | IP address (alamat IP) adalah alamat komputer di jaringan — alamat jalan sebuah gedung. |
| DNS (Domain Name System) | Direktori internet: ia menerjemahkan nama yang diingat manusia (example.org) menjadi alamat IP yang dibutuhkan… |
| HTTP | Protokol web: klien mengirim request, dan server mengirim response. |
| TLS and HTTPS | TLS adalah protokol yang membungkus koneksi dalam perlindungan. |
| Cookie | Sepotong kecil teks yang diminta situs web untuk disimpan browser Anda dan diserahkan kembali pada kunjungan… |
| Session | Satu kunjungan yang berkesinambungan dan dikenali. |
| Encoding | Pembentukan ulang data yang dapat dibalikkan agar ia dapat berjalan atau disimpan dengan aman. |
| Encryption | Membentuk ulang data dengan kunci rahasia sehingga hanya pemegang kunci yang dapat memulihkannya. |
| Hash function | Penggiling matematis: masukkan data berukuran apa pun dan ia menghasilkan sidik jari berukuran tetap (the hash… |
| URL | Alamat lengkap suatu hal di web, dalam bagian-bagian. |

### <mark>Program</mark> and <mark>process</mark>

<mark>Program</mark> adalah instruksi-instruksi, tersimpan dalam sebuah berkas, tidak melakukan apa-apa. *Process* (proses) adalah program itu selagi berjalan: sistem operasi telah memuatnya ke memori, memberinya sumber daya, dan sedang menjalankan instruksinya. Program yang sama dapat berjalan sebagai beberapa proses sekaligus, seperti resep yang sama dimasak di beberapa dapur. Pemula sering memakai kedua kata ini bergantian; perbedaannya penting begitu Anda bertanya apa yang sedang dilakukan sesuatu yang berjalan, karena hanya proses yang bertindak.

*Di mana ini penting:* di mana-mana — analisis dinamis, respons insiden, dan administrasi sistem semuanya berbicara tentang proses, bukan program, ketika sesuatu sedang terjadi.

### <mark>Thread</mark>

Satu jalur eksekusi di dalam sebuah proses. Proses dengan beberapa thread melakukan beberapa hal pada saat yang sama, berbagi memori yang sama — seperti beberapa koki di satu dapur berbagi meja yang sama. Thread menjelaskan mengapa sebuah program dapat mengunduh berkas sambil tetap responsif, dan juga mengapa sebagian bug hanya muncul kadang-kadang: dua thread meraih data yang sama dalam urutan yang sial. Ketika sebuah laporan menyebut program "multi-threaded", artinya waktu dan urutan adalah bagian dari perilakunya.

### <mark>Operating system and kernel</mark>

*Operating system* (sistem operasi — Windows, Linux, macOS, Android) adalah perangkat lunak yang menjalankan komputer itu sendiri: memulai program, membagikan memori, dan mengendalikan akses ke berkas, jaringan, dan perangkat keras. *Kernel* adalah intinya — bagian yang benar-benar berbicara dengan perangkat keras dan memutuskan proses mana boleh melakukan apa. Program hampir tidak pernah menyentuh perangkat keras secara langsung; mereka meminta kepada kernel, dan kernel dapat menolak. Kekuasaan menolak itulah fondasi tempat sebagian besar keamanan dibangun.

### <mark>CPU and register</mark>

*CPU* adalah prosesor: bagian komputer yang menjalankan instruksi, satu langkah kecil pada satu waktu, miliaran kali per detik. *Register* adalah slot penyimpanan yang sangat kecil dan sangat cepat di dalam CPU itu sendiri, menampung angka-angka yang sedang dikerjakan CPU saat ini — perhitungan yang berjalan, alamat instruksi berikutnya, lokasi data di memori. Register diukur dalam nilai tunggal, bukan berkas; ketika perekayasa balik berbicara tentang register, mereka berbicara tentang pikiran program pada satu momen yang tepat.

*Di mana ini penting:* [Membaca Biner](../reverse-engineering/first-steps/reading-a-binary.id.md) — register adalah tempat disassembly menjadi terbaca.

### <mark>Memory (RAM)</mark>

Ruang kerja komputer: penyimpanan cepat dan sementara yang menampung program yang berjalan dan data yang mereka pakai, dan yang kosong saat daya mati. Bayangkan ia sebagai meja kerja, sedangkan disk adalah lemari arsip — kecil, cepat, dan dibersihkan setiap malam. Hampir semua hal menarik dalam keamanan melewati memori pada suatu titik: program berada di sana selagi berjalan, rahasia melintas di sana, dan analis yang dapat melihat memori melihat program sebagaimana adanya, bukan sebagaimana berpura-pura dalam berkas.

### <mark>Stack</mark>

Wilayah memori yang dipakai program sebagai tumpukan catatan sementara yang rapi, tersusun terakhir-masuk-pertama-keluar: item yang paling baru ditambahkan adalah yang pertama diambil. Setiap kali program memanggil sebuah *function* (fungsi, sub-tugas bernama), ia menaruh catatan berisi ke mana harus kembali dan apa nilai-nilai lokal fungsi itu; ketika fungsi selesai, catatan itu diambil dari tumpukan. Kesalahpahaman yang umum adalah bahwa stack hanyalah "memori" secara umum — ia adalah struktur yang spesifik dan teratur, dan keteraturan itulah yang membuat pengrusakannya secara historis menjadi cara yang sangat andal untuk membajak program.

*Di mana ini penting:* fondasi eksploitasi dan perekayasaan balik; panggilan fungsi yang tidak dapat Anda bayangkan di stack adalah panggilan fungsi yang belum Anda pahami.

### <mark>Heap</mark>

Wilayah memori yang diminta program dalam potongan-potongan fleksibel selagi berjalan — untuk data yang ukurannya tidak diketahui di awal, seperti foto yang sedang diedit atau pesan yang sedang diterima. Berbeda dengan tumpukan stack yang rapi, heap adalah gudang: potongan dibagikan, dipakai, dan dibebaskan dalam urutan apa pun, dan program itu sendiri yang harus mencatatnya. Potongan yang terlupa atau dibebaskan dua kali adalah sumber klasik crash dan bug yang dapat dieksploitasi. Stack untuk yang rapi dan sementara, heap untuk yang besar dan berumur panjang — itulah gambaran kerjanya.

### <mark>Source code</mark>

Bentuk program yang ditulis manusia: teks dalam bahasa seperti C, Python, atau Rust yang dapat dibaca, diubah, dan dipikirkan oleh seseorang. Source code (kode sumber) adalah resep yang ditulis dalam bahasa yang dipahami juru masak. Sebagian besar program yang Anda terima *bukanlah* kode sumber — mereka adalah masakan jadinya, diterjemahkan ke machine code, dan memulihkan sesuatu yang menyerupai resep dari masakan itulah seluruh subjek perekayasaan balik. Ketika kode sumber tersedia dan tepercaya, membacanya mengalahkan setiap teknik lain; sebagian besar pekerjaan keamanan ada karena biasanya ia tidak tersedia.

### <mark>Machine code</mark>

Bentuk program yang benar-benar dijalankan CPU: rangkaian panjang angka, yang setiap angka (atau kelompok kecilnya) berarti satu instruksi dasar — tambahkan ini, bandingkan itu, lompat ke sana jika sama. Machine code (kode mesin) adalah isi sebuah berkas yang dapat dieksekusi. Ia presisi dan lengkap — program *adalah* ini, tidak ada yang disembunyikan oleh penerjemahan — tetapi ia ditulis untuk prosesor, bukan untuk manusia, sehingga membacanya mentah-mentah itu lambat. Setiap alat perekayasaan balik ada untuk menerjemahkan kode mesin kembali ke bentuk yang dapat dipikirkan manusia.

### <mark>Compiler</mark>

Program yang menerjemahkan kode sumber menjadi kode mesin, di muka, sekaligus. Kompilasi adalah penerjemahan seluruh buku sebelum diterbitkan: hasilnya (sebuah *binary*) berjalan cepat dan tidak lagi membutuhkan sumbernya, tetapi penerjemahannya praktis satu arah — nama variabel, komentar, dan struktur yang membuat sumber terbaca sebagian besar dibuang. Compiler juga diam-diam menulis ulang selagi menerjemahkan, menyusun ulang instruksi demi kecepatan, itulah sebabnya kode mesin jarang mencerminkan sumber baris demi baris meskipun keduanya menggambarkan program yang sama.

### <mark>Interpreter and bytecode</mark>

*Interpreter* menerjemahkan kode sumber selagi berjalan, sepotong demi sepotong, bukan semuanya di muka — penerjemahan di podium, kalimat demi kalimat. *Bytecode* adalah bentuk tengah yang dipakai banyak bahasa: sumber dikompilasi menjadi instruksi ringkas untuk mesin khayalan yang terstandardisasi ("mesin virtual"), lalu sebuah program nyata menafsirkan bytecode itu di komputer mana pun ia berada. Java, Python, dan .NET bekerja dengan cara ini. Bagi analis, bytecode adalah kabar baik: ia mempertahankan jauh lebih banyak struktur dan nama asli daripada kode mesin native, sehingga jauh lebih mudah diubah kembali menjadi bentuk yang terbaca.

### <mark>File format</mark>

Tata letak yang disepakati untuk suatu jenis berkas: byte mana berarti apa, dalam urutan apa. Byte pertama JPEG berkata "saya JPEG"; byte pertama berkas program berkata untuk sistem apa ia dibuat dan di mana bagian-bagiannya tinggal. Format adalah konvensi, bukan hukum — sebuah berkas dapat mengklaim satu format dan berisi format lain, itulah sebabnya analis memercayai byte di dalam berkas, tidak pernah nama atau ekstensinya. Kesalahpahaman yang umum adalah bahwa ekstensi (`.exe`, `.jpg`) *adalah* formatnya; ekstensi hanyalah label yang dapat diubah siapa pun.

*Di mana ini penting:* [Membaca Biner](../reverse-engineering/first-steps/reading-a-binary.id.md) dibuka dengan format, karena format sebuah biner menentukan setiap alat dan asumsi yang mengikutinya.

### <mark>API (application programming interface)</mark>

Cara yang terdefinisi bagi satu program untuk meminta sesuatu kepada program lain: daftar permintaan dengan bentuk yang disepakati, bukan percakapan bebas. Aplikasi cuaca tidak meraih masuk ke basis data layanan cuaca; ia mengirim permintaan ke API seperti "prakiraan untuk kota ini" dan menerima jawaban terstruktur. API penting bagi keamanan dalam dua hal: ia adalah permukaan tempat permintaan orang asing tiba (dan harus diperiksa), dan ia adalah cara alat-alat — termasuk alat analis — menggerakkan perangkat lunak lain secara terkendali dan tercatat.

### <mark>Client and server</mark>

Dua peran dalam percakapan melalui jaringan. *Client* (klien) memulai percakapan dan meminta; *server* menunggu, mendengarkan, dan menjawab. Browser Anda adalah klien; situs web tinggal di server. Kata-kata ini menggambarkan peran, bukan ukuran — ponsel dapat menjadi server dan mesin pusat data menjadi klien. Titik yang relevan bagi keamanan: server tidak pernah dapat sepenuhnya memercayai klien, karena klien berada di tangan orang lain dan dapat diubah untuk berbohong. Setiap desain "aplikasinya yang memeriksa, jadi aman" runtuh tepat pada titik ini.

### <mark>Protocol</mark>

Aturan percakapan yang disepakati antar komputer: apa yang boleh dikatakan, dalam urutan apa, dalam bentuk apa, dan apa arti setiap pesan. HTTP (web), DNS (pencarian alamat), dan TLS (koneksi terlindungi) adalah protokol. Protokol seperti etiket jamuan resmi — siapa berbicara dulu, bagaimana permintaan diungkapkan, bagaimana kesalahan diumumkan. Pekerjaan keamanan terus-menerus mengajukan dua pertanyaan protokol: apa yang diizinkan buku aturan yang tidak dimaksudkan penulisnya, dan apa yang terjadi ketika satu pihak tidak mengikuti aturan?

### <mark>IP address and port</mark>

*IP address* (alamat IP) adalah alamat komputer di jaringan — alamat jalan sebuah gedung. *Port* adalah pintu bernomor di gedung itu: satu komputer menjalankan banyak layanan, dan nomor port menyatakan layanan mana yang dituju koneksi (web biasanya mengetuk 443, pengiriman email 587, dan seterusnya). Alamat mengantarkan pesan Anda ke mesin yang tepat; port mengantarkannya ke program yang tepat di mesin itu. Keduanya bukan rahasia: alamat dan port yang terbuka terlihat oleh siapa pun yang melihat, itulah sebabnya "tidak ada yang tahu alamat kami" bukanlah langkah keamanan.

### <mark>DNS (Domain Name System)</mark>

Direktori internet: ia menerjemahkan nama yang diingat manusia (example.org) menjadi alamat IP yang dibutuhkan komputer. Ketika Anda mengetik sebuah nama, pencarian diam-diam terjadi lebih dulu — mesin Anda bertanya kepada DNS, DNS menjawab dengan sebuah alamat, dan barulah percakapan sesungguhnya dimulai. DNS penting bagi keamanan karena ia adalah titik kendali: siapa pun yang menjawab pencarian Anda dapat menyesatkan Anda, dan pembela mengawasi lalu lintas DNS karena mesin yang terkompromi biasanya harus mencari alamat tuannya sebelum dapat menelepon pulang.

### <mark>HTTP</mark>

Protokol web: klien mengirim *request* (permintaan — "beri saya halaman ini", "kirim formulir ini") dan server mengirim *response* (tanggapan — halamannya, atau kesalahan dengan kode status seperti 404 untuk "tidak ditemukan"). Setiap permintaan berdiri sendiri — HTTP sendiri tidak mengingat apa pun antar permintaan, itulah sebabnya *cookie* dan *session* diciptakan untuk menempelkan ingatan padanya. Membaca HTTP dengan jelas — method, alamat, header, body — adalah literasi paling berguna dalam keamanan web; hampir setiap serangan web adalah permintaan HTTP yang dibentuk dengan cara yang tidak diharapkan penulis situs.

### <mark>TLS and HTTPS</mark>

*TLS* adalah protokol yang membungkus koneksi dalam perlindungan: kedua pihak menyepakati kunci rahasia, semua yang berjalan di antara mereka dienkripsi (tidak terbaca oleh penguping) dan diperiksa integritasnya (perubahan terdeteksi), dan server membuktikan identitasnya dengan *certificate* (sertifikat) yang diterbitkan otoritas tepercaya. *HTTPS* hanyalah HTTP yang berjalan di dalam TLS. Gembok di browser berarti *koneksinya* terlindungi — kesalahpahaman yang sangat umum adalah bahwa itu berarti *situsnya* jujur. Situs penipuan dapat memiliki gembok yang sepenuhnya sah; TLS melindungi jalannya, bukan watak tujuannya.

### <mark>Cookie</mark>

Sepotong kecil teks yang diminta situs web untuk disimpan browser Anda dan diserahkan kembali pada kunjungan berikutnya — tiket penitipan mantel yang diterbitkan situs agar dapat mengenali browser Anda lain kali. Cookie adalah cara HTTP yang tak beringatan mengingat Anda: setelah Anda masuk, situs biasanya memasang cookie berisi pengenal sesi acak, dan browser Anda menyertakannya pada setiap permintaan, sehingga situs tahu permintaan ini milik sesi masuk Anda. Siapa pun yang mencuri cookie itu dapat menyerahkannya dan diperlakukan sebagai Anda, itulah sebabnya cookie dijaga, diberi waktu kedaluwarsa, dan ditandai dengan bendera pelindung.

### <mark>Session</mark>

Satu kunjungan yang berkesinambungan dan dikenali: periode ketika server memperlakukan serangkaian permintaan terpisah sebagai berasal dari pengguna yang sama yang melakukan satu hal yang berkelanjutan. Sesi biasanya dimulai saat masuk dan berakhir saat keluar atau waktu habis. Sesi adalah gagasan; cookie (atau token) adalah tiket yang membuktikan keanggotaannya. Sesi adalah target favorit karena membajak tiket lebih mudah daripada mencuri kata sandi — penyerang melewatkan kunci pintu depan dengan tiba membawa tiket yang sah ke sesi yang sudah terbuka.

### <mark>Encoding</mark>

Pembentukan ulang data yang dapat dibalikkan agar ia dapat berjalan atau disimpan dengan aman: informasi yang sama, ditulis dalam alfabet yang berbeda. Base64, yang menulis byte sembarang hanya dengan huruf, angka, `+`, `/`, dan `=`, adalah encoding yang paling sering Anda temui. Encoding *bukanlah* enkripsi: tidak ada kunci dan tidak ada kerahasiaan — siapa pun dapat mendekode Base64 seketika, sebagaimana dimaksudkan. Mencampuradukkan keduanya adalah rasa malu profesional yang nyata: data yang hanya di-encode sama terbukanya dengan aslinya, hanya kurang terbaca sekilas.

### <mark>Encryption</mark>

Membentuk ulang data dengan kunci rahasia sehingga hanya pemegang kunci yang dapat memulihkannya. Berbeda dengan encoding, enkripsi adalah tentang kerahasiaan: tanpa kunci, keluarannya seharusnya tampak seperti derau acak dan menolak upaya praktis untuk membalikkannya. Enkripsi *simetris* memakai satu kunci untuk mengunci dan membuka; enkripsi *asimetris* memakai pasangan yang cocok — kunci publik yang boleh diketahui siapa pun dan kunci privat yang dirahasiakan — yang memungkinkan TLS dan tanda tangan digital bekerja. Enkripsi melindungi data; ia sendiri tidak membuktikan siapa pengirimnya, itulah sebabnya sistem nyata menggabungkannya dengan tanda tangan dan sertifikat.

### <mark>Hash function</mark>

Penggiling matematis: masukkan data berukuran apa pun dan ia menghasilkan sidik jari berukuran tetap (the *hash* atau *digest*), dengan tiga sifat penting — masukan yang sama selalu memberi sidik jari yang sama; perubahan kecil pada masukan mengubah sidik jari sepenuhnya; dan sidik jari tidak dapat dikerjakan mundur untuk memulihkan masukan. Hash dipakai untuk membuktikan berkas tidak berubah (bandingkan sidik jarinya), dan — dalam bentuk yang diperkuat — untuk menyimpan kata sandi tanpa menyimpannya. Hash bukanlah enkripsi: tidak ada kunci dan tidak ada yang didekripsi, hanya sidik jari yang dibandingkan.

*Di mana ini penting:* [Membaca Biner](../reverse-engineering/first-steps/reading-a-binary.id.md) dimulai dengan meng-hash berkas yang dikaji, agar setiap klaim berikutnya terikat pada berkas itu tepatnya.

### <mark>URL</mark>

Alamat lengkap suatu hal di web, dalam bagian-bagian: scheme (`https`), nama host, port secara opsional, path, dan sering kali *query string* — ekor `?key=value&key2=value2` yang membawa parameter. Membaca URL bagian demi bagian adalah keterampilan keamanan dasar, karena serangan sering bersembunyi di bagian yang tidak pernah dilihat pengguna: nama host yang bukan situs yang mirip dengannya, atau parameter yang diam-diam diganti dari pengenal satu pengguna ke pengguna lain. Bilah alamat menampilkan ringkasan; URL itu sendiri adalah kalimat lengkapnya.

## Identitas dan akses

| Istilah | Dalam satu baris |
| --- | --- |
| Authentication | Membuktikan siapa Anda. |
| Authorisation | Memutuskan apa yang boleh dilakukan pengguna yang sudah teridentifikasi. |
| Credential | Apa pun yang diserahkan untuk membuktikan identitas: kata sandi, kunci privat, token, kartu pintar. |
| Password hash and salt | Kata sandi Anda disimpan sebagai sidik jari dari fungsi hash yang sengaja lambat, tidak pernah apa adanya. |
| Multi-factor authentication (MFA) | Mengharuskan dua bukti identitas atau lebih yang independen, diambil dari kategori berbeda. |
| One-time code | Kode numerik pendek, berlaku singkat dan dapat dipakai sekali, dikirim lewat pesan teks, email, atau dihasilkan… |
| Token | Bukti yang dapat dibawa — biasanya string acak panjang atau struktur data bertanda tangan — yang mewakili… |
| API key | Token dengan pekerjaan yang lebih sempit. |
| JSON Web Token (JWT) | Format token: bundel kecil pernyataan ("ini pengguna 4821, seorang editor, sampai 18:00") yang di-encode agar… |
| OAuth 2.0 | Kerangka standar yang memungkinkan Anda memberi satu layanan akses terbatas ke layanan lain tanpa menyerahkan… |
| OpenID Connect (OIDC) | Lapisan identitas tipis yang dibangun di atas OAuth 2.0 yang menjawab pertanyaan yang dibiarkan terbuka oleh OAuth. |
| Single sign-on (SSO) | Masuk sekali, dengan satu identitas pusat, dan dikenali oleh banyak layanan tanpa masuk lagi di masing-masing. |
| Identity provider (IdP) | Layanan yang memegang identitas dan melakukan autentikasi atas nama layanan lain. |
| Directory service | Register pusat organisasi tentang siapa yang ada dan termasuk apa. |
| Role and RBAC | Role (peran) adalah bundel izin bernama yang cocok dengan suatu pekerjaan: "kasir", "editor", "auditor". |
| Least privilege | Prinsip bahwa setiap pengguna, program, dan proses harus memegang tepat izin yang dibutuhkan tugasnya, dan… |
| Privilege escalation | Berpindah dari akses yang Anda miliki ke akses yang tidak diberikan kepada Anda. |
| Passkey and WebAuthn | Passkey adalah kredensial masuk modern yang dibangun di atas kriptografi kunci publik. |

### <mark>Authentication</mark>

Membuktikan siapa Anda. Sistem mengautentikasi Anda dengan memeriksa sesuatu yang Anda serahkan — kata sandi, prompt di ponsel, sidik jari — terhadap apa yang diharapkannya untuk identitas yang diklaim. Autentikasi menjawab "apakah Anda benar pemilik akun ini?" dan tidak lebih: ia tidak mengatakan apa pun tentang apa yang boleh Anda lakukan, yang merupakan *authorisation*, pertanyaan terpisah yang paling sering digabungkan pemula dengan yang ini. Disingkat "auth" dalam percakapan, dan justru begitulah kedua gagasan ini kabur; penulis yang cermat menyebutkan yang mana yang mereka maksud.

### <mark>Authorisation</mark>

Memutuskan apa yang boleh dilakukan pengguna yang sudah teridentifikasi: berkas mana yang boleh dibuka, tindakan apa yang boleh dilakukan, catatan mana yang boleh dilihat. Otorisasi terjadi setelah autentikasi dan bergantung padanya — tetapi sistem dapat mengautentikasi Anda dengan sempurna dan mengotorisasi Anda dengan keliru, membiarkan pengguna asli mencapai hal-hal yang tidak pernah dimaksudkan untuk mereka. Sebagian besar kerentanan web nyata adalah kegagalan otorisasi tanpa penyamaran apa pun: situs memeriksa siapa Anda, lalu tidak pernah memeriksa apakah catatan *ini* milik Anda.

### <mark>Credential</mark>

Apa pun yang diserahkan untuk membuktikan identitas: kata sandi, kunci privat, token, kartu pintar. Kata ini sengaja umum — "pencurian kredensial" mencakup pencurian semuanya, dan penyerang dengan senang hati tidak peduli jenis mana yang mereka dapatkan. Perlakukan kata ini sebagai label peringatan: di mana pun kredensial ada, di sana ada nilai terkonsentrasi, dan cara sistem menyimpan, mengirimkan, dan mencatatnya menentukan seberapa buruk sebuah pelanggaran menjadi. Kredensial yang ditemukan tertulis di dalam program, skrip, atau catatan adalah temuan tersendiri, apa pun yang dibukanya.

### <mark>Password hash and salt</mark>

Sistem tidak boleh menyimpan kata sandi Anda yang sebenarnya; mereka menyimpan sidik jarinya, dibuat dengan fungsi hash yang sengaja lambat, dan membandingkan sidik jari saat masuk. *Salt* adalah nilai acak unik yang dibuat per pengguna dan dicampurkan ke kata sandi sebelum di-hash, lalu disimpan terbuka di samping hasilnya. Salt bukanlah rahasia — tugasnya adalah membuat sidik jari setiap pengguna unik bahkan ketika dua pengguna berbagi kata sandi, sehingga penyerang yang mencuri basis data harus menyerang setiap kata sandi satu per satu alih-alih memecahkan semua yang identik sekaligus. "Di-salt dan di-hash" menggambarkan penyimpanan yang dilakukan dengan benar; basis data berisi kata sandi polos, atau hash cepat tanpa salt, adalah pelanggaran yang sudah menunggu babak keduanya.

### <mark>Multi-factor authentication (MFA)</mark>

Mengharuskan dua bukti identitas atau lebih yang independen, diambil dari kategori berbeda: sesuatu yang Anda *ketahui* (kata sandi), sesuatu yang Anda *miliki* (ponsel, kunci keamanan), sesuatu yang *adalah Anda* (sidik jari). Dua kata sandi bukanlah MFA — itu satu faktor dua kali. Intinya adalah independensi: mencuri kata sandi Anda seharusnya tidak cukup, karena penyerang tidak sekaligus memiliki ponsel Anda. MFA adalah pertahanan biasa yang paling efektif untuk akun, dan ketiadaannya adalah hal pertama yang diperiksa setelah hampir setiap pengambilalihan akun.

### <mark>One-time code</mark>

Kode numerik pendek, berlaku singkat dan dapat dipakai sekali, dikirim lewat pesan teks, email, atau dihasilkan aplikasi autentikator dari rahasia bersama dan waktu saat ini. Kode sekali pakai adalah faktor kedua yang paling umum. Ia lebih kuat daripada kata sandi saja tetapi lebih lemah daripada kunci keamanan: kode dapat diphishing secara waktu-nyata (situs palsu meminta, Anda mengetik, penyerang memutar ulang dalam jendela keberlakuan) dan kode pesan teks dapat disadap lewat penipuan tukar SIM. Mengetahui batas sebuah kendali adalah bagian dari mengetahui kendali itu.

### <mark>Token</mark>

Bukti yang dapat dibawa — biasanya string acak panjang atau struktur data bertanda tangan — yang mewakili identitas atau izin setelah pembuktian awal selesai. Anda masuk sekali dengan kata sandi; sistem menyerahkan token kepada Anda; sejak itu tokenlah yang Anda serahkan, seperti gelang yang diterbitkan di pintu setelah tiket Anda diperiksa. Token kedaluwarsa, kadang dapat dicabut, dan persis sekuat identitas yang diwakilinya selama ia hidup: token yang dicuri adalah gelang yang dicuri, dan pintu akan melambaikannya masuk.

### <mark>API key</mark>

Token dengan pekerjaan yang lebih sempit: ia mengidentifikasi (dan biasanya mengotorisasi) satu program yang memanggil API program lain. API key adalah kredensial dalam segala hal yang penting — berumur panjang, sering berkuasa besar, dan rutin bocor karena ditempelkan ke kode publik, tangkapan layar, dan pesan chat. Pemilik key bertanggung jawab atas apa yang dilakukan dengannya, jadi key termasuk penyimpanan terlindungi, dibatasi pada kuasa terkecil yang dibutuhkan, dan dirotasi ketika ada keraguan apa pun. "Ini hanya API key" adalah kalimat yang telah mendahului banyak insiden mahal.

### <mark>JSON Web Token (JWT)</mark>

Format token: bundel kecil pernyataan ("ini pengguna 4821, seorang editor, sampai 18:00") yang di-encode agar terbaca, dengan tanda tangan kriptografis terlampir sehingga pengubahan terdeteksi. Bundel itu sendiri hanya *di-encode*, tidak dienkripsi — siapa pun yang memegang JWT dapat membaca isinya; tanda tangan membuktikan ia diterbitkan oleh pemegang kunci rahasia dan belum diubah sejak itu. Bencana JWT klasik datang dari server yang memeriksa pernyataan tetapi bukan tanda tangannya, atau menerima token yang ditandatangani tanpa kunci sama sekali. Klaim bertanda tangan hanya sebaik verifikasi yang benar-benar dilakukan.

### <mark>OAuth 2.0</mark>

Kerangka standar yang memungkinkan Anda memberi satu layanan akses terbatas ke layanan lain tanpa menyerahkan kata sandi: "aplikasi foto ini boleh membaca drive cloud saya, tidak lebih, dan saya dapat menariknya." Layar tempat sebuah layanan meminta izin Anda, mencantumkan persis apa yang diinginkannya, adalah OAuth yang sedang bekerja. OAuth adalah tentang *otorisasi terdelegasi* — siapa boleh melakukan apa atas nama Anda — dan sengaja bukan tentang identitas itu sendiri, yang merupakan lapisan yang ditambahkan *OpenID Connect*. Bidang ini memperdebatkan detail OAuth tanpa henti; gagasan intinya, izin yang terlingkup dan dapat dicabut tanpa berbagi kata sandi, sudah mapan.

### <mark>OpenID Connect (OIDC)</mark>

Lapisan identitas tipis yang dibangun di atas OAuth 2.0 yang menjawab pertanyaan yang dibiarkan terbuka oleh OAuth: siapa pengguna ini, dibuktikan bagaimana? Ketika Anda memilih "Masuk dengan Google", OIDC biasanya adalah bagian yang memberi tahu situs identitas terverifikasi Anda (nama, email, pengenal pengguna yang stabil) dalam token bertanda tangan, sementara OAuth menangani izin di sekitarnya. Perbedaan praktisnya: OAuth memberikan akses; OIDC menegakkan identitas. Situs yang menyalahgunakan token OAuth mentah sebagai bukti identitas membangun sistem masuk di atas kesalahpahaman, dan cacat yang dihasilkan punya sejarah panjangnya sendiri.

### <mark>Single sign-on (SSO)</mark>

Masuk sekali, dengan satu identitas pusat, dan dikenali oleh banyak layanan tanpa masuk lagi di masing-masing. SSO adalah yang dipakai organisasi besar agar staf memiliki satu login yang kuat — dilindungi MFA — alih-alih empat puluh login yang lemah. Kemudahannya nyata dan begitu pula konsentrasinya: login pusat menjadi target paling berharga di gedung itu, dan kegagalan atau komprominya menjangkau semua yang ada di belakangnya. SSO yang dilakukan dengan baik adalah peningkatan keamanan; ia tidak pernah merupakan sistem yang kecil.

### <mark>Identity provider (IdP)</mark>

Layanan yang memegang identitas dan melakukan autentikasi atas nama layanan lain: Google untuk "Masuk dengan Google", atau direktori pusat perusahaan untuk stafnya. Layanan yang benar-benar Anda pakai disebut *relying party* atau *service provider* — mereka memercayai vonis IdP ("ya, ini adip, terautentikasi pukul 09:12 dengan MFA") alih-alih memeriksa kata sandi sendiri. Saat menilai login apa pun, tanyakan siapa IdP-nya: kekuatan seluruh susunan adalah kekuatan pemeriksaan satu pihak itu.

### <mark>Directory service</mark>

Register pusat organisasi tentang siapa yang ada dan termasuk apa: pengguna, grup, komputer, dan atributnya, disimpan di satu tempat otoritatif (Active Directory dari Microsoft dan keluarga protokol LDAP adalah contoh yang telah lama berdiri). Bergabung, keluar, dan perubahan peran dicatat sekali dan mengalir ke mana-mana. Bagi pembela, direktori adalah peta kerajaan; bagi penyerang, ia adalah peta yang sama — itulah sebabnya data direktori dijaga dengan hati-hati dan, begitu penyerang berada di dalam, dibaca dengan hati-hati pula.

### <mark>Role and RBAC</mark>

*Role* (peran) adalah bundel izin bernama yang cocok dengan suatu pekerjaan: "kasir", "editor", "auditor". *Role-based access control* (kendali akses berbasis peran) memberikan izin kepada peran dan orang kepada peran, sehingga memberikan akses berarti menempatkan seseorang di bundel yang tepat alih-alih merakit izin dengan tangan setiap kali. Keutamaan RBAC adalah dapat ditinjaunya — "siapa yang auditor, dan apa yang boleh dilakukan auditor?" punya jawaban singkat. Mode kegagalannya adalah peran yang membengkak: bundel berlipat ganda sampai tidak ada yang dapat mengatakan apa yang sebenarnya diizinkan gabungan peran seseorang.

### <mark>Least privilege</mark>

Prinsip bahwa setiap pengguna, program, dan proses harus memegang tepat izin yang dibutuhkan tugasnya, dan tidak lebih — untuk tidak lebih lama dari yang dibutuhkan. Least privilege (hak istimewa terkecil) tidak mencegah kesalahan atau serangan; ia mengecilkan radius ledakannya. Akun terkompromi yang hanya dapat membaca satu folder tidak dapat mengosongkan arsip; program yang tidak dapat menulis di luar sudutnya tidak dapat diubah menjadi alat untuk menulis ulang sistem. Sebagian besar kerusakan berlebih di dunia nyata berakar pada seseorang atau sesuatu yang memegang izin tetap "untuk berjaga-jaga".

### <mark>Privilege escalation</mark>

Berpindah dari akses yang Anda miliki ke akses yang tidak diberikan kepada Anda: pengguna biasa menjadi administrator, program yang terkurung di satu sudut sistem mendapatkan kebebasan di seluruhnya. Penyerang merangkainya (pijakan kecil, lalu eskalasi, lalu tujuan sesungguhnya), dan pembela memperlakukan setiap jalur eskalasi sebagai lubang di dinding. Istilah ini netral soal metode — bug perangkat lunak, kesalahan konfigurasi, atau izin yang ceroboh masing-masing dapat menyediakan tangganya. Lihat juga kelompok ofensif: eskalasi biasanya adalah babak kedua sebuah intrusi, bukan yang pertama.

### <mark>Passkey and WebAuthn</mark>

*Passkey* adalah kredensial masuk modern yang dibangun di atas kriptografi kunci publik: perangkat Anda memegang kunci privat yang tidak pernah meninggalkannya, layanan memegang kunci publik pasangannya, dan masuk berarti perangkat Anda menandatangani sebuah tantangan — biasanya dibuka dengan sidik jari, wajah, atau PIN Anda. *WebAuthn* adalah standar web yang memungkinkan browser melakukan ini. Passkey tahan phishing dengan cara yang tidak dimiliki kata sandi dan kode: perangkat hanya akan menandatangani untuk situs yang asli, sehingga situs tiruan tidak mendapatkan apa pun yang dapat diputar ulang. Ia adalah jawaban terbaik saat ini untuk "apa yang seharusnya menggantikan kata sandi", dan Library memperlakukannya sebagai rekomendasi bawaan untuk sistem baru.

## Pekerjaan ofensif

| Istilah | Dalam satu baris |
| --- | --- |
| Reconnaissance | Mempelajari target sebelum menyentuhnya dengan cara apa pun yang dapat disadarinya. |
| OSINT (open-source intelligence) | Intelijen yang disusun sepenuhnya dari sumber yang tersedia publik. |
| Enumeration | Mencatat secara sistematis apa yang ada. |
| Attack surface | Segala sesuatu tentang sebuah sistem yang dapat diajak berinteraksi oleh penyerang. |
| Vulnerability | Cacat dalam sistem yang dapat dipakai untuk membuatnya melakukan sesuatu yang tidak dimaksudkan pemiliknya. |
| Exploit | Metode — kode, berkas yang dibuat khusus, rangkaian permintaan — yang benar-benar memakai kerentanan untuk… |
| Payload | Bagian serangan yang melakukan pekerjaan begitu akses diperoleh. |
| Shell (access) and reverse shell | Shell adalah program yang menerima perintah dan menjalankannya — panel kendali komputer yang digerakkan teks. |
| Command and control (C2) | Saluran tempat penyerang mengarahkan mesin terkompromi setelah pembobolan. |
| Persistence | Pengaturan apa pun yang membuat akses bertahan melewati akhir yang jelas. |
| Lateral movement | Berpindah dari mesin atau akun pertama yang terkompromi ke yang lain di dalam jaringan yang sama. |
| Phishing | Pesan penipuan — biasanya email, juga pesan teks dan chat — yang meniru pengirim tepercaya untuk menipu pembaca… |
| Social engineering | Memanipulasi orang agar memberikan akses atau informasi. |
| Brute force | Mencoba setiap kemungkinan sampai satu berhasil. |
| Fuzzing | Memberi program sejumlah besar masukan yang dihasilkan otomatis, dimutasi, atau dibentuk menyimpang dan… |
| Port scan | Bertanya kepada sebuah mesin, secara sistematis, pintu bernomor mana yang menjawab. |
| Penetration test | Upaya yang sah, terlingkup, dan profesional untuk membobol sistem sebagaimana penyerang melakukannya, guna… |
| Red team | Kelompok yang memerankan lawan dalam latihan terencana. |
| Zero-day | Kerentanan yang belum diketahui pembuat perangkat lunak (atau belum diperbaiki). |
| Threat actor | Orang atau kelompok di balik serangan, dideskripsikan menurut kemampuan dan motif alih-alih nama. |

### <mark>Reconnaissance</mark>

Mempelajari target sebelum menyentuhnya dengan cara apa pun yang dapat disadarinya: sistem apa yang dijalankannya, alamat dan nama apa yang dieksposnya, siapa yang bekerja di sana, teknologi apa yang disebutkan iklan lowongannya. Reconnaissance ("recon") sebagian besar adalah membaca apa yang sudah publik, dengan hati-hati dan dalam kombinasi — keterampilannya ada pada penggabungannya. Pembela meremehkannya karena setiap fakta tunggal tampak tidak berbahaya; penyerang menghargainya karena target yang terpetakan dengan baik tidak membuang usaha dan tidak memunculkan kejutan. Setiap pengerjaan serius, yang sah maupun yang kriminal, dimulai di sini.

### <mark>OSINT (open-source intelligence)</mark>

Intelijen yang disusun sepenuhnya dari sumber yang tersedia publik: catatan publik, media sosial, dokumen terbitan, foto dengan petunjuk lokasi, repositori kode, halaman web terarsip. "Tersedia publik" memikul beban berat — OSINT bukanlah "mudah" atau "dangkal"; korelasi sabar atas fakta publik secara rutin menghasilkan alamat, rutinitas, hubungan, dan detail internal yang tidak pernah dianggap pemiliknya sebagai terbitan. Garis hukum dan etika dalam OSINT adalah tentang apa yang Anda *lakukan* dengan temuan, bukan tentang kepintaran menemukannya; sumbernya terbuka, konsekuensinya nyata.

*Di mana ini penting:* cabang recon Library, dan Skills di bawah `Arsenal/recon/`.

### <mark>Enumeration</mark>

Mencatat secara sistematis apa yang ada: port mana yang menjawab, akun pengguna mana yang sah, berkas apa yang dimuat sebuah share, endpoint apa yang diekspos sebuah API — satu per satu, tuntas. Enumerasi adalah saudara recon yang metodis, biasanya dilakukan terhadap target itu sendiri alih-alih sumber publik. Temuannya jarang dramatis secara individual ("nama pengguna ini ada"), tetapi setiap item yang terkonfirmasi adalah fakta yang dapat dibangun langkah berikutnya, dan pertahanan yang menjawab pertanyaan enumerasi dengan murah hati sedang membagikan balok bangunan. Batas laju dan kesalahan yang tidak informatif ada sebagian besar untuk membuat enumerasi lambat dan tidak pasti.

### <mark>Attack surface</mark>

Segala sesuatu tentang sebuah sistem yang dapat diajak berinteraksi oleh penyerang: setiap layanan yang mendengarkan, setiap halaman web dan endpoint API, setiap format berkas yang diuraikannya, setiap akun yang dapat masuk, setiap mekanisme pembaruan. Attack surface (permukaan serangan) bukanlah daftar cacat — ia adalah luas total tempat cacat dapat menjadi penting. Mengecilkannya (membuang layanan tak terpakai, menutup port tak dibutuhkan, menghapus halaman uji yang terlupa) adalah salah satu perbaikan keamanan paling andal yang ada, karena fitur yang tidak ada tidak dapat dieksploitasi, secakap apa pun penyerangnya.

### <mark>Vulnerability</mark>

Cacat dalam sistem yang dapat dipakai untuk membuatnya melakukan sesuatu yang tidak dimaksudkan pemiliknya: membocorkan data, menerima orang asing sebagai administrator, menjalankan instruksi yang seharusnya tidak pernah dijalankan. Vulnerability (kerentanan) adalah sebuah *kemungkinan*, bukan peristiwa — jendela yang tidak terkunci, bukan perampokannya. Bidang ini membedakan kerentanan (cacatnya) dari *exploit* (metode kerja untuk memakainya) dan dari insiden (seseorang benar-benar melakukannya). Memisahkan ketiganya adalah kebersihan profesional dasar; tajuk berita yang menggabungkannya menyesatkan ke dua arah.

### <mark>Exploit</mark>

Metode — kode, berkas yang dibuat khusus, rangkaian permintaan — yang benar-benar memakai kerentanan untuk mencapai suatu efek. Mengembangkan exploit berarti membuktikan cacat itu nyata dan dapat dicapai, dan membentuk masukan dengan cukup presisi untuk mengarahkan program yang rentan. Kata yang sama berfungsi sebagai kata kerja ("mengeksploitasi cacat"). Keberadaan exploit mengubah arti kerentanan sepenuhnya: cacat yang tidak dapat dipicu siapa pun adalah keingintahuan, sedangkan exploit andal yang beredar publik adalah keadaan darurat dengan tenggat yang ditetapkan orang asing.

### <mark>Payload</mark>

Bagian serangan yang melakukan pekerjaan begitu akses diperoleh: kode yang berjalan, perintah yang dieksekusi, berkas yang terpasang. Pengiriman dan payload adalah gagasan terpisah — email phishing adalah kendaraan pengiriman; program yang dipasangnya adalah payload. Analis memakai kata ini terus-menerus dan secara netral ("payload menulis berkas di sini"), karena menamai bahan aktif dengan presisi adalah cara perilaku dideskripsikan tanpa melodrama. Dalam pengembangan exploit, payload biasanya berarti byte-byte tepat yang eksekusinya direkayasa oleh exploit.

### <mark>Shell (access) and reverse shell</mark>

*Shell* adalah program yang menerima perintah dan menjalankannya — panel kendali komputer yang digerakkan teks. "Mendapatkan shell" di sebuah mesin berarti dapat mengetik perintah yang dipatuhinya, itulah sebabnya shell adalah hadiah pertama klasik sebuah intrusi. *Reverse shell* adalah shell yang disusun terbalik: mesin yang terkompromi menyambung *keluar* ke penyerang dan menerima perintah melalui koneksi itu, karena koneksi masuk biasanya diblokir firewall sedangkan koneksi keluar dibiarkan dengan ceroboh. Arah koneksi adalah seluruh inti istilahnya.

### <mark>Command and control (C2)</mark>

Saluran tempat penyerang mengarahkan mesin terkompromi setelah pembobolan: mengirim instruksi, menerima data curian, memperbarui alat. C2 adalah tali boneka, dan seperti tali ia harus samar untuk bertahan — lalu lintas yang menyamar sebagai permintaan web biasa, pencarian nama, atau aktivitas layanan cloud. Pembela memburu C2 karena memotongnya mengandangkan alat intruder tanpa perintah; penyerang merancangnya agar menyatu dengan derau jaringan normal. Mesin terkompromi tanpa C2 adalah perampok yang terkunci di dalam gedung tanpa telepon.

### <mark>Persistence</mark>

Pengaturan apa pun yang membuat akses bertahan melewati akhir yang jelas: reboot, perubahan kata sandi, sesi yang ditutup, penghapusan titik masuk awal. Penyerang menanam persistensi sejak awal (akun baru, tugas terjadwal, item startup yang diubah) karena akses yang menguap semalam bernilai kecil. Bagi pembela, mekanisme persistensi adalah daftar periksa: insiden belum bersih sampai setiap mekanisme ditemukan, dan yang Anda lewatkan adalah yang memulai ulang insiden sebulan kemudian. Istilah ini juga menamai *fase* intrusi yang dikhususkan untuknya.

### <mark>Lateral movement</mark>

Berpindah dari mesin atau akun pertama yang terkompromi ke yang lain di dalam jaringan yang sama — memakai kredensial curian, kepercayaan bersama, dan layanan internal yang tidak pernah dikeraskan karena "mereka hanya internal". Pergerakan lateral adalah cara satu laptop terinfeksi menjadi insiden seorganisasi: penyerang menyusuri peta internal, mengumpulkan akses, menuju sistem yang menyimpan nilai sesungguhnya. Ia juga alasan desain jaringan internal (segmentasi, least privilege) sama pentingnya dengan perimeter: pertanyaannya tidak pernah hanya "bisakah mereka masuk?" tetapi "apa yang dapat mereka jangkau begitu di dalam?"

### <mark>Phishing</mark>

Pesan penipuan — biasanya email, juga pesan teks dan chat — yang meniru pengirim tepercaya untuk menipu pembaca agar melakukan tindakan: memasukkan kredensial di halaman tiruan, menyetujui pembayaran, membuka lampiran bersenjata. Phishing bekerja pada manusia, bukan perangkat lunak, itulah sebabnya ia bertahan melewati setiap perbaikan teknis; kualitasnya berkisar dari menggelikan sampai tidak dapat dibedakan dari yang asli, dan *spear phishing* (diteliti dan dipersonalisasi untuk satu target) berada di ujung yang berbahaya. Posisi defensif yang jujur berlapis: filter menangkap sebagian besar, pelatihan menumpulkan sebagian, dan autentikasi tahan phishing (passkey) menghilangkan hadiahnya untuk sisanya.

### <mark>Social engineering</mark>

Memanipulasi orang agar memberikan akses atau informasi: menyamar sebagai dukungan TI, menciptakan urgensi, mengeksploitasi kesediaan membantu dan kesopanan. Rekayasa sosial adalah istilah payung; phishing adalah spesiesnya yang paling terkenal. Ia dicantumkan sebagai teknik, bukan tipuan, karena ia sistematis — perekayasa sosial yang baik meneliti targetnya, menyusun naskah pendekatannya, dan melatih cadangan. Pertahanannya kultural sekaligus teknis: organisasi tempat memverifikasi permintaan aneh dipuji, bukan dihukum, adalah target yang keras baginya.

### <mark>Brute force</mark>

Mencoba setiap kemungkinan sampai satu berhasil: setiap kata sandi dalam daftar, setiap kombinasi dalam suatu ruang. Brute force adalah serangan yang paling tidak cerdas dan tetap efektif di mana pun ruangnya kecil atau pembela mengizinkan tebakan cepat tanpa batas — itulah sebabnya pembatasan laju, penguncian, dan rahasia acak panjang ada. Kerabatnya yang lebih pintar (mencoba kata sandi yang benar-benar dipilih orang, mencoba satu kata sandi umum terhadap banyak akun) menukar kelengkapan dengan probabilitas. Ketika profesional berkata rahasia "tahan brute force", mereka berarti ruangnya begitu besar sehingga mencoba semuanya bukanlah rencana dalam sisa waktu alam semesta ini.

### <mark>Fuzzing</mark>

Memberi program sejumlah besar masukan yang dihasilkan otomatis, dimutasi, atau dibentuk menyimpang dan mengawasi crash atau perilaku salah. Fuzzing menemukan masukan yang tidak pernah dibayangkan pemrogram — berkas yang satu byte terlalu panjang, angka yang entah bagaimana juga negatif — dengan mencoba jutaan variasi yang tidak akan diganggu manusia. Ia dipakai penyerang untuk menemukan kerentanan dan, sama beratnya, oleh pembela dan pengembang untuk menemukan dan memperbaikinya lebih dulu. Crash saat fuzzing belum merupakan exploit; ia adalah rambu yang mengatakan asumsi program patah di sini, layak dilihat lebih dekat.

### <mark>Port scan</mark>

Bertanya kepada sebuah mesin, secara sistematis, pintu bernomor mana yang menjawab: sebuah program mengirim probe ke banyak port dan mencatat mana yang merespons, membangun peta layanan yang berjalan. Pemindaian port adalah padanan jaringan dari berjalan menyusuri jalan mencatat toko mana yang buka. Ia sendiri bukanlah serangan — administrator memindai jaringannya sendiri terus-menerus — tetapi pemindaian tak terduga dari luar adalah reconnaissance, dan pembela mencatatnya demikian. Alat yang terkenal adalah Nmap; konsepnya lebih penting daripada alatnya: Anda tidak dapat melindungi layanan yang tidak Anda ketahui sedang Anda jalankan.

### <mark>Penetration test</mark>

Upaya yang sah, terlingkup, dan profesional untuk membobol sistem sebagaimana penyerang melakukannya, guna melaporkan apa yang benar-benar dapat dieksploitasi — dengan aturan yang disepakati di muka: sistem mana, metode mana, apa yang terlarang, dan catatan tertulis izinnya. Penetration test (uji penetrasi, "pentest") berbeda dari intrusi kriminal tepat pada hal-hal yang membuatnya berguna: persetujuan, lingkup, dokumentasi, dan laporan yang tujuannya adalah perbaikan. Ia juga berbeda dari pemindaian kerentanan: pemindaian mencantumkan cacat yang diduga; pentest membuktikan mana yang berantai menjadi kompromi nyata.

### <mark>Red team</mark>

Kelompok yang memerankan lawan dalam latihan terencana: diberi tujuan (mencapai basis data keuangan, misalnya), mereka menyerang organisasi sebagaimana lawan nyata — teknologi, manusia, dan proses — sementara *blue team* bertahan, biasanya tanpa mengetahui waktu atau metode latihan. Red teaming menguji seluruh sistem pertahanan, deteksi dan respons termasuk, sedangkan pentest menguji pertahanan spesifik. Warna-warnanya berasal dari permainan perang militer. Bidang ini memperdebatkan batas tepat antara "pentest", "red team", dan penawaran terkait; pembedaan di atas — pencarian cacat terlingkup versus simulasi lawan yang digerakkan tujuan — adalah yang dipakai sebagian besar praktisi.

### <mark>Zero-day</mark>

Kerentanan yang belum diketahui pembuat perangkat lunak (atau belum diperbaiki) — "nol hari" peringatan atau ketersediaan patch. Zero-day berharga dan berbahaya tepat karena pembela tidak punya perbaikan spesifik; perlindungan bertumpu pada langkah umum dan deteksi perilaku eksploitasi. Begitu patch ada dan cacatnya publik, ia berhenti menjadi zero-day dan menjadi perlombaan: organisasi yang menambal versus penyerang yang mempersenjatai cacat yang kini terdokumentasi. Istilah ini menggambarkan pengetahuan pembela, bukan kepintaran cacatnya.

### <mark>Threat actor</mark>

Orang atau kelompok di balik serangan, dideskripsikan menurut kemampuan dan motif alih-alih nama: kelompok kriminal bermotif finansial, dinas yang disponsori negara, orang dalam yang kecewa, amatir oportunistik. "Actor" (aktor/pelaku ancaman) menjaga analisis tetap jujur — Anda merencanakan menghadapi apa yang dapat dan ingin dilakukan suatu kelas lawan, ketahui atau tidak siapa persisnya mereka minggu ini. Penamaan kelompok spesifik adalah pekerjaan threat intelligence, dan atribusi (mengatakan kelompok *ini* melakukan serangan *ini*) terkenal sulit dan sering dilebih-lebihkan; istilah yang hati-hati ini ada sebagian untuk memperlambat ketergesa-gesaan itu.

## Pekerjaan defensif

| Istilah | Dalam satu baris |
| --- | --- |
| Blue team | Para pembela: orang-orang (dan peralatan mereka) yang bertanggung jawab mencegah, mendeteksi, dan merespons… |
| Security operations centre (SOC) | Tim dan ruangan (sering kali virtual) tempat pemantauan keamanan organisasi bertemu. |
| SIEM | Perangkat lunak yang mengumpulkan log dari seluruh organisasi ke satu tempat yang dapat ditelusuri. |
| Endpoint detection and response (EDR) | Perangkat lunak yang dipasang di setiap komputer ("endpoint") yang mengawasi apa yang dilakukan program. |
| Intrusion detection and prevention (IDS/IPS) | Pengawas jaringan. |
| Firewall | Penjaga gerbang lalu lintas jaringan yang memberlakukan aturan tentang apa yang boleh lewat. |
| Web application firewall (WAF) | Firewall yang khusus untuk situs web. |
| Alert and triage | Alert adalah klaim mesin bahwa sesuatu layak mendapat penilaian manusia. |
| Incident | Peristiwa terkonfirmasi yang merugikan, atau secara kredibel mengancam, kerahasiaan, integritas, atau… |
| Incident response (IR) | Penanganan insiden yang terorganisasi. |
| Digital forensics | Pemulihan dan pemeriksaan bukti dari komputer, ponsel, disk, dan log secara hati-hati, dilakukan agar temuan… |
| Indicator of compromise (IOC) | Petunjuk bahwa sebuah sistem mungkin sudah terkompromi. |
| Tactics, techniques, and procedures (TTPs) | Deskripsi tentang bagaimana lawan beroperasi, pada tiga ketinggian. |
| MITRE ATT&CK | Katalog publik yang dipelihara dengan hati-hati tentang taktik dan teknik lawan di dunia nyata, tersusun… |
| Threat intelligence | Pengetahuan tentang lawan dan aktivitas terkini mereka, dikumpulkan dan dianalisis untuk mendukung keputusan. |
| Hardening | Mengurangi permukaan serangan sistem dan melemahkan apa yang dapat dilakukan penyerang dengannya. |
| Patching | Menerapkan perbaikan pembuat untuk kerentanan yang dikenal. |
| Defence in depth | Melapiskan pertahanan independen sehingga tidak ada kegagalan tunggal yang fatal. |
| Network segmentation | Membagi jaringan menjadi zona-zona dengan lintasan terkendali di antaranya, sehingga kompromi satu zona tidak… |
| Telemetry and logging | Telemetry (telemetri) adalah aliran pengamatan yang dipancarkan sistem tentang dirinya. |

### <mark>Blue team</mark>

Para pembela: orang-orang (dan peralatan mereka) yang bertanggung jawab mencegah, mendeteksi, dan merespons serangan pada organisasi nyata. Ketika red team berkunjung untuk latihan, blue team tinggal di sana — mereka menjalankan pemantauan, menyetel alert, berburu di log, dan menangani insiden pukul 3 pagi. Istilah ini mencakup spektrum dari satu administrator sistem dengan kebiasaan baik sampai security operations centre yang berstaf. Sebagian besar pekerjaan keamanan adalah pekerjaan biru, dan sebagian besarnya tidak glamor: membaca, menyetel, menambal, dan memverifikasi.

### <mark>Security operations centre (SOC)</mark>

Tim dan ruangan (sering kali virtual) tempat pemantauan keamanan organisasi bertemu: alert tiba, analis memilahnya, insiden dinyatakan dan dikoordinasikan dari sana. SOC adalah fungsi sebelum ia adalah tempat — organisasi kecil menjalankannya sebagai giliran jaga atau menyerahkannya ke penyedia ("managed SOC"). Masalah pusatnya adalah volume dan sinyal: ribuan alert, yang segelintirnya penting, tiba dengan kecepatan mesin. Hampir setiap alat defensif dalam glosarium ini ada untuk membuat penilaian SOC lebih cepat atau lebih terinformasi.

### <mark>SIEM</mark>

Security Information and Event Management: perangkat lunak yang mengumpulkan log dari seluruh organisasi — login, keputusan firewall, program yang mulai, pencarian DNS — ke satu tempat yang dapat ditelusuri, mengorelasikannya, dan menaikkan alert ketika pola cocok dengan aturan ("lima login gagal lalu satu berhasil dari negara baru"). SIEM adalah ingatan dan indeks SOC. Ia hanya melihat apa yang dikirimkan kepadanya, dan aturannya hanya menangkap apa yang dibayangkan seseorang; kedua fakta itu menjelaskan mengapa memiliki SIEM dan terpertahankan dengan baik adalah klaim yang berbeda.

### <mark>Endpoint detection and response (EDR)</mark>

Perangkat lunak yang dipasang di setiap komputer ("endpoint") yang mengawasi apa yang dilakukan program — berkas apa yang mereka buka, proses apa yang mereka mulai, koneksi apa yang mereka buat — dan dapat campur tangan: membunuh proses berbahaya, mengisolasi mesin dari jaringan, mengembalikan perubahan. EDR adalah penerus modern antivirus tradisional, yang sebagian besar membandingkan berkas dengan daftar yang diketahui buruk; perilaku lebih sulit disamarkan daripada penampilan. Ketika laporan insiden berkata "EDR mengurung host", artinya perangkat lunak ini memutus mesin sebelum analis tiba.

### <mark>Intrusion detection and prevention (IDS/IPS)</mark>

Pengawas jaringan. *IDS* memeriksa lalu lintas untuk pola serangan yang dikenal dan perilaku mencurigakan dan menaikkan alert; *IPS* duduk di jalur lalu lintas dan juga dapat memblokir apa yang divonisnya. Pembedanya ada pada nama — deteksi melaporkan, pencegahan campur tangan — dan pada risikonya: alert yang salah menghabiskan perhatian, blokir yang salah menghabiskan bisnis yang berjalan. Keduanya kesulitan dengan lalu lintas terenkripsi, yang tidak dapat mereka periksa tanpa menjadi pihak di dalamnya, salah satu alasan pertahanan menggeser bobot ke endpoint dan identitas.

### <mark>Firewall</mark>

Penjaga gerbang lalu lintas jaringan yang memberlakukan aturan tentang apa yang boleh lewat: alamat mana boleh berbicara ke port mana, ke arah mana. Firewall adalah pertahanan jaringan tertua yang masih dipakai universal, dan yang paling sederhana dinyatakan: tolak secara bawaan, izinkan yang dibutuhkan, catat sisanya. Kegagalan klasiknya adalah aturan yang membusuk — bertahun-tahun pengecualian ditambahkan di bawah tekanan sampai aturan mengizinkan hampir semuanya dan melindungi hampir tidak ada. Firewall mengendalikan *koneksi*; ia tidak menilai apakah isi koneksi yang diizinkan berbahaya, yang merupakan pekerjaan yang dilapiskan di atasnya.

### <mark>Web application firewall (WAF)</mark>

Firewall yang khusus untuk situs web: ia memeriksa permintaan HTTP untuk bentuk-bentuk serangan — upaya injeksi, payload berbahaya, bot yang menyalahgunakan — dan memblokir atau menandainya sebelum mencapai aplikasi. WAF adalah perisai di depan kode, bukan perbaikan untuknya: ia membeli waktu dan menyaring mayoritas yang kasar, sementara penyerang yang bertekad menyelidiki celah antara apa yang dikenali WAF dan apa yang diterima aplikasi. Profesional blak-blakan tentang ini karena kesalahpahamannya mahal: "kami punya WAF" tidak pernah membuat aplikasi yang rentan menjadi aman, hanya lebih sulit dijangkau dengan ceroboh.

### <mark>Alert and triage</mark>

*Alert* adalah klaim mesin bahwa sesuatu layak mendapat penilaian manusia. *Triage* (triase) adalah penilaian itu, dilakukan cepat dan berurutan: nyata atau derau, mendesak atau rutin, eskalasi atau tutup. Kata-kata ini berasal dari kedokteran dan mempertahankan maknanya — memilah di bawah tekanan dengan informasi tidak lengkap, di mana kedua kesalahan (melewatkan yang nyata, tenggelam dalam yang palsu) punya biaya. *Alert fatigue*, keadaan ketika analis begitu dibanjiri positif palsu sampai alert nyata mendapat penolakan refleks, adalah mode kegagalan program pertahanan yang nyata dan terukur, bukan keluhan tentang beban kerja.

### <mark>Incident</mark>

Peristiwa terkonfirmasi yang merugikan, atau secara kredibel mengancam, kerahasiaan, integritas, atau ketersediaan sistem atau data: intrusi yang sedang berlangsung, peledakan ransomware, basis data yang disalin keluar. Tidak setiap alert adalah insiden, dan tidak setiap kerusakan adalah insiden juga — kegagalan disk adalah pemadaman, bukan insiden keamanan, kecuali lawan yang menyebabkannya. Menyatakan insiden adalah tindakan organisasional: ia membuka proses respons, kewenangan mengambil sistem offline, dan kewajiban mencatat semuanya. Presisi di sini penting karena kata itu menggerakkan pengacara, penanggung asuransi, dan regulator.

### <mark>Incident response (IR)</mark>

Penanganan insiden yang terorganisasi: persiapan, deteksi, kurung (hentikan penyebarannya), berantas (singkirkan intruder dan alat mereka), pulihkan (kembalikan operasi yang tepercaya), dan belajar (tulis apa yang terjadi dan ubah apa yang gagal). Urutannya adalah disiplin — tim yang melompat ke membangun ulang sebelum mengurung akan melakukan keduanya dua kali. IR yang baik sebagian besar sudah diputuskan sebelumnya: siapa yang boleh mengisolasi server pukul 3 pagi, di mana cadangan bersih tinggal, bantuan luar mana yang sudah dikontrak. Improvisasi adalah apa yang terjadi ketika rencana tidak pernah ditulis.

### <mark>Digital forensics</mark>

Pemulihan dan pemeriksaan bukti dari komputer, ponsel, disk, dan log secara hati-hati, dilakukan agar temuan dapat memikul bobot — di pengadilan, dalam investigasi, atau dalam laporan insiden yang harus bertahan dari pembacaan yang bermusuhan. Forensik didefinisikan oleh disiplinnya: bekerja pada salinan, hash semuanya, dokumentasikan setiap langkah, jangan ubah apa pun yang tidak dapat Anda pertanggungjawabkan. Pertanyaannya retrospektif — apa yang terjadi di sini, dalam urutan apa, dilakukan oleh siapa atau apa — dan produknya adalah linimasa dan artefak, setiap klaim terikat pada bukti yang dapat direproduksi pemeriksa lain.

*Di mana ini penting:* Skills di bawah `Arsenal/forensics/`, dan disiplin bukti dalam [Membaca Biner](../reverse-engineering/first-steps/reading-a-binary.id.md), yang meminjam kebiasaan forensik secara utuh.

### <mark>Indicator of compromise (IOC)</mark>

Petunjuk bahwa sebuah sistem mungkin sudah terkompromi: hash berkas yang cocok dengan berkas berbahaya yang dikenal, koneksi ke alamat command-and-control yang dikenal, nama berkas atau perubahan registry khas yang ditinggalkan alat yang dikenal. IOC adalah sidik jari serangan *masa lalu* — sangat baik untuk menemukan lebih banyak korban kampanye yang sama, lemah terhadap apa pun yang baru atau sedikit diubah. Pertahanan yang dibangun hanya di atas IOC selalu selangkah di belakang; pertahanan yang mengabaikannya membuang pengetahuan gratis. Posisi yang matang memakai IOC untuk pencocokan cepat dan deteksi berbasis perilaku untuk segala lainnya.

### <mark>Tactics, techniques, and procedures (TTPs)</mark>

Deskripsi tentang *bagaimana* lawan beroperasi, pada tiga ketinggian: *tactic* (taktik) adalah tujuan mereka pada satu langkah (mendapatkan persistensi, bergerak lateral); *technique* (teknik) adalah metodenya (tugas terjadwal, kredensial curian); *procedure* (prosedur) adalah implementasi persis oleh aktor spesifik. TTP menua dengan lambat — aktor dapat mengubah berkas dan alamatnya dalam satu sore tetapi enggan mengganti kebiasaannya — itulah sebabnya pembela menghargainya di atas IOC. Ketika laporan berkata "kami mendeteksi pada tingkat teknik", artinya pertahanan mengawasi perilakunya, bukan artefaknya.

### <mark>MITRE ATT&CK</mark>

Katalog publik yang dipelihara dengan hati-hati tentang taktik dan teknik lawan di dunia nyata, tersusun sebagai kisi: kolom adalah tahap-tahap intrusi, sel adalah cara terdokumentasi penyerang mencapai setiap tahap, masing-masing dengan contoh dan saran deteksi. ATT&CK adalah peta bersama — pembela memakainya untuk memeriksa cakupan ("teknik mana dari ini yang tidak dapat kami lihat?"), dan laporan memakai pengenalnya (seperti T1055) agar "process injection" berarti hal yang sama di setiap dokumen. Ia mendeskripsikan apa yang telah diamati di alam liar, yang sekaligus merupakan otoritas dan batasnya: metode baru, menurut definisi, belum ada di dalamnya.

### <mark>Threat intelligence</mark>

Pengetahuan tentang lawan dan aktivitas terkini mereka, dikumpulkan dan dianalisis untuk mendukung keputusan: kelompok mana yang menargetkan sektor Anda, infrastruktur apa yang mereka pakai bulan ini, kerentanan mana yang mereka eksploitasi paling cepat. Intelijen berbeda dari data oleh analisisnya — umpan alamat berbahaya adalah data; "kampanye ini menargetkan hotel, tambal ini lebih dulu" adalah intelijen. Kualitasnya dinilai seperti intelijen mana pun: bersumber, bertanggal, dan jujur tentang kepercayaan. "Intel" yang kedaluwarsa atau tak bersumber lebih buruk daripada tidak ada, karena ia mengarahkan usaha dengan kepercayaan palsu.

### <mark>Hardening</mark>

Mengurangi permukaan serangan sistem dan melemahkan apa yang dapat dilakukan penyerang dengannya: membuang layanan tak terpakai, menonaktifkan akun bawaan, memperketat konfigurasi, menerapkan pengaturan keamanan vendor alih-alih yang nyaman. Hardening (pengerasan) tidak glamor, terukur, dan efektif — sebagian besar intrusi yang berhasil berjalan melewati pintu yang daftar periksa pengerasan ada untuk menutupnya. Ia juga mudah rusak: setiap fitur baru, pengecualian, dan perubahan tergesa membuka kembali sesuatu, jadi pengerasan adalah praktik berulang, bukan proyek dengan tanggal selesai.

### <mark>Patching</mark>

Menerapkan perbaikan pembuat untuk kerentanan yang dikenal. Patching (penambalan) terdengar administratif dan nyatanya adalah salah satu perlombaan berisiko tertinggi dalam keamanan: ketika perbaikan diterbitkan, detailnya memberi tahu penyerang tepat di mana cacatnya berada, dan eksploitasi bug yang baru terdokumentasi sering dimulai dalam hitungan hari — kadang jam. Jendela tak tertambal setelah pengungkapan adalah tempat sebagian besar pelanggaran nyata hidup. "Tambal segera, dalam urutan risiko, dan verifikasi tambalan diterapkan" adalah strategi lengkap yang masih gagal dijalankan banyak organisasi, biasanya karena alasan operasional, bukan teknis.

### <mark>Defence in depth</mark>

Melapiskan pertahanan independen sehingga tidak ada kegagalan tunggal yang fatal: penyerang yang lolos dari firewall bertemu host yang dikeraskan, yang EDR-nya mengawasi perilaku, yang log-nya memberi makan SIEM, yang analisnya merespons. Gambarnya adalah lingkaran dinding kastel, diperbarui: setiap lapisan mengasumsikan lapisan sebelumnya dapat gagal. Defence in depth (pertahanan berlapis) adalah kebalikan dari satu produk ajaib; ia juga alasan "kami membeli X, apakah kami aman?" tidak punya jawaban ya. Lapisan harus benar-benar independen — tiga produk yang semuanya buta terhadap hal yang sama adalah satu lapisan yang memakai kostum.

### <mark>Network segmentation</mark>

Membagi jaringan menjadi zona-zona dengan lintasan terkendali di antaranya, sehingga kompromi satu zona tidak memberikan kebebasan atas semuanya: Wi-Fi tamu tidak dapat mencapai server keuangan; lantai pabrik tidak dapat mencapai surat kantor. Segmentasi adalah yang mengubah pergerakan lateral dari jalan-jalan menjadi pengepungan. Ia adalah ungkapan arsitektural dari least privilege yang diterapkan pada jaringan, dan ketiadaannya — satu jaringan datar tempat semuanya dapat berbicara dengan semuanya — adalah salah satu temuan paling umum dalam laporan insiden serius.

### <mark>Telemetry and logging</mark>

*Telemetry* (telemetri) adalah aliran pengamatan yang dipancarkan sistem tentang dirinya: peristiwa, pengukuran, catatan koneksi. *Logging* (pencatatan) adalah merekam bagian yang relevan bagi keamanan — siapa masuk, apa yang berubah, proses mana memulai yang mana — secara tahan lama dan, idealnya, di tempat yang tidak dapat ditulis ulang penyerang. Log adalah bahan mentah deteksi, forensik, dan akuntabilitas; ketiadaannya mengubah insiden menjadi misteri. Keahliannya adalah memilih apa yang dicatat sebelum Anda tahu apa yang akan Anda butuhkan: penyimpanan murah, penyesalan spesifik, dan Anda tidak dapat mencatat kemarin secara retroaktif.

## Perekayasaan balik dan malware

| Istilah | Dalam satu baris |
| --- | --- |
| Binary | Sebagai kata benda: program dalam bentuk kode mesin terkompilasinya — berkas yang dijalankan komputer. |
| Reverse engineering | Mencari tahu cara kerja sesuatu dengan memeriksa barang jadinya, ketika desain, kode sumber, atau… |
| Static analysis | Memeriksa program tanpa menjalankannya: membaca struktur, teks, instruksinya, dalam keadaan diam. |
| Dynamic analysis | Memeriksa program selagi ia berjalan: mengamati perilakunya, permintaan sistemnya, keputusannya atas masukan nyata. |
| Disassembly | Menerjemahkan kode mesin kembali ke assembly language (bahasa rakitan). |
| Decompilation | Melangkah satu tahap lebih jauh dari disassembly. |
| Debugger | Alat yang menjalankan program di bawah kendali Anda. |
| Breakpoint | Penanda yang Anda tempatkan pada instruksi atau lokasi memori. |
| Hooking and instrumentation | Menempelkan kode Anda sendiri ke fungsi program yang berjalan sehingga setiap kali fungsi itu dipanggil, kode… |
| Sandbox | Lingkungan yang terisolasi dan dapat dibuang. |
| Emulation | Meniru komputer (atau salah satu bagiannya) dalam perangkat lunak, sehingga program berjalan pada versi… |
| Symbolic execution | Teknik yang menjalankan program dengan variabel alih-alih nilai konkret. |
| Entropy (of data) | Pengukuran seberapa acak-tampak sehamparan byte, dari 0 sampai 8 bit per byte. |
| Packing | Mengompresi atau mengenkripsi kode asli program di dalam pembungkus, sehingga berkas di disk sebagian besar… |
| Obfuscation | Sengaja membuat program sulit dipahami sambil tetap membuatnya bekerja. |
| Strings (of a binary) | Teks terbaca yang tertanam dalam berkas program. |
| Imports and exports | Import adalah kemampuan yang dinyatakan program akan dipinjamnya dari sistem atau dari library. |
| Symbol and stripped binary | Symbol (simbol) adalah nama yang ditempelkan pada sesuatu di dalam program. |
| Calling convention | Aturan yang disepakati tentang cara satu fungsi menyerahkan argumen ke fungsi lain dan menerima hasilnya. |
| Control-flow graph (CFG) | Peta jalur yang mungkin dari sebuah fungsi. |
| Malware | Perangkat lunak yang ditulis untuk melakukan sesuatu yang tidak akan disetujui pemilik host-nya. |
| Loader, dropper, and stager | Peran dalam rantai pengiriman. |
| Remote access trojan (RAT) | Malware yang tujuannya adalah kendali jarak jauh berkelanjutan. |
| Signature (detection sense) | Pola yang dapat dikenali yang dipakai untuk mengidentifikasi hal yang dikenal. |
| YARA | Alat dan bahasa aturan yang dipakai luas untuk mendeskripsikan pola dalam berkas. |

### <mark>Binary</mark>

Sebagai kata benda: program dalam bentuk kode mesin terkompilasinya — berkas yang dijalankan komputer. "Sebuah binary" (biner) dapat berupa aplikasi, library, driver, atau sepotong firmware. Kata ini juga menggambarkan sistem penomoran dua digit (0 dan 1) tempat semua data pada akhirnya ditulis, dan konteks memisahkan kedua makna itu dengan mudah. Ketika Library ini berkata "the binary", maksudnya adalah berkas program yang sedang dikaji: buram pada pandangan pertama, lengkap dalam dirinya, dan — asumsi pendiri bidang ini — dapat dipahami dengan cukup melihat secara disiplin.

### <mark>Reverse engineering</mark>

Mencari tahu cara kerja sesuatu dengan memeriksa barang jadinya, ketika desain, kode sumber, atau dokumentasinya tidak tersedia bagi Anda. Namanya harfiah: rekayasa biasa berjalan dari desain ke produk; reverse engineering (perekayasaan balik) menyusuri jalan itu mundur, dari produk ke desain. Ia adalah aktivitas manusia umum (mekanik, koki, dan pabrikan saingan semuanya melakukannya) dengan bentuk perangkat lunak yang tajam: hanya dengan kode mesin yang dapat diunduh siapa pun, pulihkan apa yang dilakukan program, bagaimana, dan mengapa. Produknya adalah model dan penjelasan yang didukung bukti — tidak pernah tebakan, sepercaya apa pun kedengarannya.

*Di mana ini penting:* cabang reverse-engineering Library, dimulai dengan [Membaca Biner](../reverse-engineering/first-steps/reading-a-binary.id.md).

### <mark>Static analysis</mark>

Memeriksa program tanpa menjalankannya: membaca struktur, teks, instruksinya, dalam keadaan diam. Analisis statis melihat *setiap* jalur yang dapat diambil program, termasuk yang langka dan tersembunyi, tetapi tidak melihat nilai yang hidup — ia tahu apa yang dikatakan kode, bukan apa datanya pada hari Selasa. Ia aman (tidak ada yang dieksekusi, jadi bahkan malware dapat diperiksa secara statis dengan hati-hati) dan ia adalah pendekatan pertama yang wajar untuk apa pun yang tidak dikenal. Batasnya adalah bahwa sebagian program hanya menjadi dirinya selagi berjalan, dengan membuka atau mendekode logika aslinya pada saat terakhir.

### <mark>Dynamic analysis</mark>

Memeriksa program selagi ia berjalan: mengamati perilakunya, permintaan sistemnya, keputusannya atas masukan nyata. Analisis dinamis melihat nilai sebenarnya dan perilaku nyata, tetapi hanya di sepanjang jalur yang benar-benar dipicu masukan Anda — program mungkin punya seluruh ruangan yang tidak pernah Anda masuki. Ia kuat dan membawa risiko: menjalankan program tak dikenal berarti membiarkannya bertindak, jadi pekerjaan dinamis termasuk dalam *sandbox*. Aturan tetap keahlian ini adalah bahwa baik analisis statis maupun dinamis tidak cukup sendirian; model program yang tepercaya dibangun dari keduanya, saling memeriksa.

### <mark>Disassembly</mark>

Menerjemahkan kode mesin kembali ke *assembly language* (bahasa rakitan): nama-nama instruksi CPU yang dapat dibaca manusia (`mov`, `cmp`, `je`) beserta operandnya. Disassembly adalah penerjemahan yang setia — ia menunjukkan persis apa yang akan dilakukan prosesor, instruksi demi instruksi, tanpa tambahan dan tanpa yang disembunyikan. Yang tidak diberikannya kembali adalah maksud: nama, struktur, dan penalaran asli hilang, sehingga analis membaca perilaku seperti membaca novel dalam bahasa yang Anda ketahui kata demi kata tetapi harus Anda rangkai sendiri menjadi makna. *Disassembler* adalah alat yang melakukan penerjemahan ini.

### <mark>Decompilation</mark>

Melangkah satu tahap lebih jauh dari disassembly: merekonstruksi sesuatu yang menyerupai kode sumber tingkat tinggi asli (biasanya mirip C) dari kode mesin. *Decompiler* membaca instruksi, mencari tahu struktur yang disiratkannya — loop, kondisi, fungsi, tata letak data — dan menulis aproksimasi yang terbaca. Keluarannya adalah hipotesis, bukan aslinya: nama diciptakan, sebagian konstruksi adalah tebakan, dan decompiler kadang menghasilkan kode yang percaya diri, bersih, dan salah. Kebiasaan profesional adalah membaca dekompilasi untuk bentuk dan kecepatan, dan memverifikasi apa pun yang memikul beban terhadap disassembly atau jalannya program secara langsung.

### <mark>Debugger</mark>

Alat yang menjalankan program di bawah kendali Anda: Anda dapat menghentikannya di titik pilihan, melangkah melaluinya instruksi demi instruksi, dan memeriksa atau mengubah register dan memori selagi ia membeku di tengah pikiran. Debugger mengubah program dari cerita yang Anda baca menjadi hewan yang dapat Anda hentikan dan periksa. Ia adalah instrumen pusat analisis dinamis, dan yang keberadaannya paling sering coba dideteksi program — program yang berperilaku berbeda di bawah debugger sedang memberi tahu Anda sesuatu tentang dirinya, jika Anda mendengarkan.

### <mark>Breakpoint</mark>

Penanda yang Anda tempatkan pada instruksi atau lokasi memori: "berhenti di sini, tepat sebelum ini dieksekusi, dan biarkan saya melihat." Breakpoint adalah cara analis memilih momen tepat untuk menginterogasi program yang berjalan — pada perbandingan yang memutuskan sukses atau gagal, pada fungsi yang menulis berkas. Varian berhenti hanya ketika kondisi terpenuhi, atau ketika lokasi memori yang diawasi disentuh (*watchpoint*). Menempatkan breakpoint yang baik adalah separuh keahlian: terlalu dini dan belum ada yang terjadi, terlalu lambat dan momennya telah lewat.

### <mark>Hooking and instrumentation</mark>

Menempelkan kode Anda sendiri ke fungsi program yang berjalan sehingga setiap kali fungsi itu dipanggil, kode Anda berjalan lebih dulu — mencatat argumen, hasilnya, atau keduanya. *Instrumentation* (instrumentasi) adalah keahlian umum menambahkan titik pengamatan semacam itu ke program (dengan menyuntikkan kode, atau dengan menulis ulang program selagi berjalan). Hooking menjawab pertanyaan pada tingkat makna — "string apa yang baru saja didekripsinya?", "apa yang dibandingkan perbandingan itu?" — tanpa membaca setiap instruksi di antaranya. Peringatannya adalah kejujuran: program yang di-hook adalah program yang diubah, dan target yang peka waktu atau memeriksa dirinya sendiri mungkin menyadari dan berperilaku sesuai itu.

### <mark>Sandbox</mark>

Lingkungan yang terisolasi dan dapat dibuang — biasanya mesin virtual tanpa data nyata, tanpa kredensial nyata, dan akses jaringan terkendali — tempat program tak dikenal dapat dijalankan dan diamati dengan aman. Sandbox adalah meja laboratorium: apa pun yang terjadi di dalam tetap di dalam, dan seluruh meja dapat disapu dan dibangun ulang antar eksperimen. Menjalankan biner tak dikenal di luar sandbox "hanya untuk melihat" adalah kesalahan pemula kanonis bidang ini; program mungkin melakukan penglihatannya lebih dulu. Fitur snapshot (membekukan keadaan bersih, kembali kepadanya seketika) membuat sandbox praktis untuk eksperimen berulang.

### <mark>Emulation</mark>

Meniru komputer (atau salah satu bagiannya) dalam perangkat lunak, sehingga program berjalan pada versi pura-pura mesinnya. Emulasi memungkinkan analis menjalankan program yang dibangun untuk prosesor lain, atau menjalankan satu fungsi saja secara terisolasi dengan masukan yang diberi dengan tangan, atau menjalankan sesuatu yang bermusuhan tanpa mesin nyata yang berisiko. Tawarannya adalah fidelitas: tiruannya tidak pernah sempurna, bagian yang hilang harus ditambal analis, dan program kadang dapat tahu ia sedang ditiru. Emulasi adalah jawaban aman untuk "ini tidak boleh berjalan di sistem nyata, tetapi saya perlu tahu apa yang dilakukannya."

### <mark>Symbolic execution</mark>

Teknik yang menjalankan program dengan variabel alih-alih nilai konkret: alih-alih mencoba masukan `1234`, analis memperlakukan masukan sebagai *x* yang tidak diketahui dan mencari tahu kondisi matematis tempat setiap jalur melalui program diambil, lalu meminta solver menemukan nilai yang memenuhi kondisi untuk jalur yang Anda inginkan. Ia luar biasa di dalam rutinitas pemeriksa yang kecil dan bercabang ("temukan saya masukan yang diterima validator ini") dan runtuh pada program utuh, tempat jalur berlipat ganda melampaui hitungan. Profesional memperlakukan jawabannya sebagai kandidat yang tetap harus dibuktikan terhadap program nyata yang tidak diubah.

### <mark>Entropy (of data)</mark>

Pengukuran seberapa acak-tampak sehamparan byte, dari 0 (sangat teratur: semua nol) sampai 8 bit per byte (tidak dapat dibedakan dari acak). Kode program biasa duduk di tengah; data terkompresi dan terenkripsi duduk dekat puncak, karena kedua proses menghilangkan pola yang terlihat. Analis memindai entropi saat triase: program yang badan utamanya nyaris semaksimal mungkin acaknya mungkin *packed* atau membawa muatan terenkripsi. Entropi menyarankan; ia tidak pernah membuktikan — foto dan media tertanam juga berentropi tinggi, dan entri jujur dalam catatan menyebutkan yang mana tampaknya dan mengapa.

### <mark>Packing</mark>

Mengompresi atau mengenkripsi kode asli program di dalam pembungkus, sehingga berkas di disk sebagian besar adalah gumpalan tak terbaca plus rutinitas pembuka kecil yang merekonstruksi program sebenarnya di memori ketika berjalan. Packing punya kegunaan tak bersalah (berkas lebih kecil, sebagian perlindungan terhadap penyalinan kasual) dan juga merupakan praktik standar malware, karena analisis statis berkas packed membaca pembungkusnya, bukan programnya. Lawan dari analis adalah kesabaran: biarkan program membuka dirinya di sandbox, lalu ambil kode aslinya dari memori. Program packed bukanlah ruangan terkunci; ia adalah surat yang membuka dirinya pada momen yang diketahui.

### <mark>Obfuscation</mark>

Sengaja membuat program sulit dipahami sambil tetap membuatnya bekerja: menamai ulang semuanya menjadi label tak berarti, mengacak aliran kendali menjadi spaghetti, meng-encode string sehingga hanya terdekode saat runtime, menyisipkan instruksi sampah yang tidak melakukan apa-apa. Obfuscation (pengaburan) menaikkan *biaya* analisis; ia tidak menciptakan batas keamanan, karena program tetap harus berjalan, dan apa pun yang berjalan dapat diamati selagi berjalan. Pembela harus memperlakukannya sebagai polisi tidur bagi analis, tidak pernah sebagai perlindungan bagi rahasia; analis memperlakukannya sebagai pertanyaan anggaran — seberapa banyak pemahaman yang layak dibayar target ini?

### <mark>Strings (of a binary)</mark>

Teks terbaca yang tertanam dalam berkas program: pesan yang dapat ditampilkannya, path berkas yang diketahuinya, teks kesalahan, alamat web, templat format untuk keluarannya. Mengekstrak string adalah salah satu langkah triase pertama karena teks adalah program yang berbicara dalam tidurnya — satu pesan kesalahan dapat membocorkan fitur, library, atau kata persis yang harus diikuti pencarian berikutnya ke kode yang memakainya. Ketiadaan juga informasi: program dengan nyaris tanpa string mungkin menyembunyikannya (packing, dekode saat runtime), yang sendiri merupakan temuan.

### <mark>Imports and exports</mark>

*Import* adalah kemampuan yang dinyatakan program akan dipinjamnya dari sistem atau dari library: "saya akan perlu membuka berkas, menyambung ke jaringan, mengenkripsi data" — tercantum dalam tabel berkas itu sendiri, terbaca sebelum ia berjalan. *Export* adalah kebalikannya: fungsi yang ditawarkan library kepada program yang memakainya. Import adalah emas triase, karena kemampuan pinjaman program membuat sketsa maksudnya — notepad yang mengimpor fungsi jaringan dan enkripsi layak mendapat pertanyaan. Program canggih menyembunyikan import aslinya dan menyelesaikannya saat runtime, itulah sebabnya daftar import adalah sketsa pertama, bukan vonis.

### <mark>Symbol and stripped binary</mark>

*Symbol* (simbol) adalah nama yang ditempelkan pada sesuatu di dalam program: nama fungsi, nama variabel, tercatat dalam berkas agar debugger dan analis dapat berbicara tentang `check_password` alih-alih alamat. Biner yang *stripped* telah dibuang nama-nama itu dengan sengaja (langkah normal untuk perangkat lunak yang dikirim, untuk menghemat ruang dan membocorkan lebih sedikit). Stripping tidak membuang atau mengubah kode — ia membuang labelnya, seperti peta yang nama jalannya dihapus. Analis biner stripped membangun kembali label mereka sendiri dari bukti: string, import, dan perilaku adalah tengara yang tersisa.

### <mark>Calling convention</mark>

Aturan yang disepakati tentang cara satu fungsi menyerahkan argumen ke fungsi lain dan menerima hasilnya: register mana membawa argumen pertama, apa yang masuk ke stack, siapa yang membereskan sesudahnya. Konvensi berbeda antar prosesor dan sistem operasi, dan tidak terlihat dalam sumber — compiler yang menanganinya — tetapi analis yang membaca disassembly harus menguasai konvensi lokal dengan dingin, atau masukan dan keluaran setiap fungsi salah baca. Ia adalah tata bahasa percakapan antar fungsi; keliru di sini dan setiap kalimat terurai keliru dengan cara yang sama dan diam-diam.

### <mark>Control-flow graph (CFG)</mark>

Peta jalur yang mungkin dari sebuah fungsi: blok-blok instruksi lurus sebagai simpul, lompatan dan cabang di antaranya sebagai panah. Compiler menghasilkan bentuk yang dikenali — loop tampak seperti loop, switch seperti kipas — dan analis membaca grafik sebelum membaca instruksi, karena bentuk memberi tahu jenis logika yang Anda hadapi. Aliran kendali yang sengaja diratakan (semua blok melapor ke satu dispatcher, dalam urutan acak) adalah teknik obfuscation tepat karena ia menghancurkan peta ini; memulihkan urutan sebenarnya menjadi tugas pertama.

### <mark>Malware</mark>

Perangkat lunak yang ditulis untuk melakukan sesuatu yang tidak akan disetujui pemilik host-nya: mencuri, memata-matai, mengenkripsi untuk tebusan, merekrut mesin ke tentara orang lain, menghancurkan. Kata ini adalah singkatan dari "malicious software" (perangkat lunak berbahaya) dan mencakup virus, worm, trojan, ransomware, spyware, dan lainnya — kategori yang menggambarkan cara menyebar atau apa yang dilakukannya, dan yang tumpang tindih tidak rapi dalam praktik. Berkas bukanlah malware karena alat tidak menyukai rupanya; klasifikasi bertumpu pada perilaku dan maksud, dan analis jujur berkata "berbahaya, karena ia melakukan X" alih-alih menunjuk skor vonis.

### <mark>Loader, dropper, and stager</mark>

Peran dalam rantai pengiriman. *Dropper* adalah program pertama yang tugasnya memasang atau melepaskan payload sebenarnya — ia membawa malware atau mengambilnya. *Loader* melangkah lebih jauh: ia memuat tahap berikutnya ke memori dan menjalankannya, sering tanpa payload pernah ada sebagai berkas bersih di disk. *Stager* adalah tahap pertama minimal yang mengambil tahap kedua yang lebih besar. Rantai ada untuk menjaga setiap potong kecil, dapat diganti, dan sulit dikenali utuh. Analis mendeskripsikan rantai tahap demi tahap, karena setiap tahap adalah artefak terpisah dengan bukti terpisah.

### <mark>Remote access trojan (RAT)</mark>

Malware yang tujuannya adalah kendali jarak jauh berkelanjutan: penyerang dapat menyusuri berkas, mengawasi layar, mencatat ketikan, dan menjalankan perintah di mesin korban seolah duduk di depannya, biasanya melalui saluran C2. "Trojan" menandai kedatangan biasanya — menyamar sebagai sesuatu yang diinginkan korban. RAT adalah kuda pekerja intrusi kriminal maupun spionase, dan fitur penentunya adalah interaktivitas: berbeda dengan pencuri yang mengambil lalu pergi, RAT berarti lawan manusia mungkin hadir di dalam mesin, mengawasi balik.

### <mark>Signature (detection sense)</mark>

Pola yang dapat dikenali yang dipakai untuk mengidentifikasi hal yang dikenal: rangkaian byte, hash berkas, struktur khas. Antivirus dimulai sebagai pencocokan signature, dan signature tetap cara tercepat menangkap apa yang pernah terlihat — dan yang paling mudah dihindari, karena mengubah satu byte mengubah hash dan menyusun ulang kode mematahkan pola byte. Dalam Library ini, "signature" dalam konteks deteksi selalu berarti arti pencocokan pola ini; arti kriptografisnya (*digital signature*, tanda tangan digital yang membuktikan siapa menandatangani data dan bahwa ia tidak diubah) adalah konsep berbeda yang berbagi kata yang sama, dan konteks adalah satu-satunya pemandu.

### <mark>YARA</mark>

Alat dan bahasa aturan yang dipakai luas untuk mendeskripsikan pola dalam berkas — kombinasi string, rangkaian byte, dan kondisi — agar analis dapat memburu berkas yang cocok dengan deskripsi di seluruh disk, memori, dan sampel masuk. Aturan YARA adalah hipotesis yang dapat dibawa dan dibagikan: "berkas keluarga ini mengandung string-string ini dan struktur ini." YARA mengidentifikasi *kandidat* untuk keluarga atau perilaku; ia tidak membuktikan kebahayaan, dan kecocokan adalah awal pekerjaan analis, bukan akhirnya. Nilainya adalah bahwa pola satu analis menjadi pencarian setiap analis.

## Tata kelola, risiko, dan aturan

| Istilah | Dalam satu baris |
| --- | --- |
| Asset | Apa pun yang cukup dihargai organisasi untuk dilindungi. |
| Threat (governance sense) | Penyebab potensial kerugian: aktor yang mungkin menyerang, banjir yang mungkin naik, kegagalan yang mungkin terjadi. |
| Risk | Kombinasi seberapa mungkin peristiwa merugikan terjadi dan seberapa besar artinya. |
| Control | Langkah yang mengurangi risiko: pengaturan teknis, prosedur, kebijakan, seseorang yang memeriksa pekerjaan… |
| Security policy | Keputusan tertulis organisasi tentang keamanan. |
| Compliance | Memenuhi kumpulan persyaratan yang dikenakan dari luar. |
| Audit | Pemeriksaan independen berbasis bukti tentang apakah praktik cocok dengan komitmen. |
| Framework | Kumpulan praktik dan kategori keamanan terstruktur yang diterbitkan yang diadopsi organisasi sebagai kerangka… |
| CIA triad | Tiga sifat yang ada untuk dilindungi keamanan, diterapkan pada aset apa pun. |
| Personally identifiable information (PII) | Informasi yang mengidentifikasi seseorang, atau dapat digabungkan untuk mengidentifikasi. |
| Data classification | Melabeli informasi menurut sensitivitas. |
| CVE | Katalog publik yang memberi setiap kerentanan yang diketahui publik pengenal unik. |
| CVSS | Common Vulnerability Scoring System. |
| Vulnerability management | Siklus berkelanjutan menemukan kerentanan yang dikenal di seluruh estate (pemindaian, inventaris, pemberitahuan… |
| Scope and authorisation (of an engagement) | Batas tertulis pekerjaan keamanan yang sah: tepatnya sistem mana, metode mana, tanggal mana, dan izin siapa. |
| Coordinated disclosure | Proses yang disepakati untuk melaporkan kerentanan kepada pembuat produk yang terdampak, memberi mereka jendela… |

### <mark>Asset</mark>

Apa pun yang cukup dihargai organisasi untuk dilindungi: basis data, layanan, gedung, reputasi, kepercayaan pelanggannya. Identifikasi aset terdengar seperti pembukuan dan nyatanya adalah fondasi — Anda tidak dapat menilai risiko terhadap hal yang belum Anda daftar, dan insiden berulang kali membocorkan server yang terlupa atau salinan data tak terdokumentasi sebagai jalan masuknya. Dalam bahasa risiko, aset adalah yang diancam ancaman dan yang dilindungi kendali; setiap istilah lain dalam kelompok ini bergantung padanya.

### <mark>Threat (governance sense)</mark>

Penyebab potensial kerugian: aktor yang mungkin menyerang, banjir yang mungkin naik, kegagalan yang mungkin terjadi — dipertimbangkan bersama kemampuan dan maksud ketika aktor terlibat. Dalam percakapan sehari-hari "threat" (ancaman) dan "risk" kabur; dalam bahasa tata kelola mereka sengaja dipisahkan. Ancaman ada terlepas dari apakah Anda terpapar padanya; ia menjadi masalah Anda ketika bertemu *vulnerability* dalam sesuatu yang Anda miliki. Disiplin memisahkan ancaman, kerentanan, dan dampak adalah yang membuat percakapan risiko lebih dari kecemasan dengan spreadsheet.

### <mark>Risk</mark>

Kombinasi seberapa mungkin peristiwa merugikan terjadi dan seberapa besar artinya: risiko = kemungkinan × dampak, dalam rumus yang dikutip semua orang dan penilaian yang sebenarnya dipakai semua orang. Peristiwa katastrofik yang tidak dapat terjadi pada Anda bukanlah risiko Anda; peristiwa sepele yang terjadi setiap hari mungkin adalah. Manajemen risiko adalah siklus mengidentifikasi risiko, memutuskan mana yang dikurangi, mana yang dialihkan (asuransi), mana yang diterima dengan sadar, dan meninjau kembali keputusan. "Risiko nol" bukanlah pilihan yang tersedia dalam sistem nyata mana pun; keterampilan profesional adalah memilih risiko mana yang ditanggung, secara terbuka, dengan angka ditunjukkan.

### <mark>Control</mark>

Langkah yang mengurangi risiko: pengaturan teknis, prosedur, kebijakan, seseorang yang memeriksa pekerjaan orang lain. Kendali dideskripsikan menurut apa yang dilakukannya — *preventif* (menghentikan terjadinya), *detektif* (menyadari terjadinya), *korektif* (membatasi dan memperbaiki kerusakan) — dan program yang sehat memiliki ketiga jenis, karena setiap jenis gagal dengan caranya sendiri. "Kami punya kendali untuk itu" harus selalu mengundang lanjutan: jenis apa, diuji kapan, dan apa yang terjadi terakhir kali ia dijalankan? Kendali yang tidak teruji adalah harapan yang punya nama.

### <mark>Security policy</mark>

Keputusan tertulis organisasi tentang keamanan: apa yang harus dilindungi, dengan standar apa, oleh siapa, dengan proses pengecualian apa. Kebijakan adalah lapisan yang mengubah panggilan penilaian individual menjadi praktik yang konsisten — dan lapisan yang diperiksa auditor lebih dulu, karena praktik yang bertentangan dengan kebijakan tertulis, atau kebijakan yang tidak diikuti siapa pun, keduanya adalah temuan. Kebijakan bukanlah poster niat baik; ia adalah kumpulan komitmen yang cukup spesifik untuk diperiksa. Ketika insinyur dan kebijakan tidak sepakat dalam Library ini, penyelesaian yang jujur adalah mengubah salah satunya, tidak pernah diam-diam mengabaikan keduanya.

### <mark>Compliance</mark>

Memenuhi kumpulan persyaratan yang dikenakan dari luar — hukum, regulator, standar industri, kontrak — dan dapat menunjukkannya. Kepatuhan adalah lantai, bukan langit-langit: persyaratannya adalah minimum yang ditulis untuk semua orang, dan organisasi dapat sepenuhnya patuh dan tetap dibobol melalui risiko yang tidak pernah dipikirkan standar itu. Kegagalan sebaliknya lebih buruk dan lebih umum: memperlakukan audit sebagai tujuan, sehingga usaha mengalir ke dokumen berbentuk bukti sementara sistem sebenarnya melenceng. Profesional menghormati kepatuhan sebagai garis dasar yang memaksa disiplin dan menolak mencampuradukkannya dengan menjadi aman.

### <mark>Audit</mark>

Pemeriksaan independen berbasis bukti tentang apakah praktik cocok dengan komitmen: apakah kendali yang diklaim kebijakan benar-benar ada, beroperasi, dan efektif? Audit mengambil sampel, menelusuri, dan meminta bukti — "tunjukkan kepada saya" adalah kalimat khasnya. Audit bukanlah simulasi serangan dan bukan konsultansi; nilainya adalah independensinya, itulah sebabnya auditor tidak merancang sistem yang mereka periksa. Temuan dinilai menurut keparahan, dijawab dengan rencana perbaikan, dan diperiksa ulang — audit yang temuannya lenyap ke laci adalah upacara, bukan audit.

### <mark>Framework</mark>

Kumpulan praktik dan kategori keamanan terstruktur yang diterbitkan yang diadopsi organisasi sebagai kerangka bersama — NIST Cybersecurity Framework dan ISO/IEC 27001 adalah contoh paling dikenal. Framework (kerangka kerja) tidak memberi tahu Anda persis apa yang harus dilakukan; ia memberi Anda daftar lengkap *jenis-jenis* hal yang harus sudah diputuskan, agar tidak ada yang terlupa secara tidak sengaja, dan kosakata bersama agar "kami lemah pada deteksi" berarti hal yang sama bagi dewan dan SOC. Framework adalah peta wilayah praktik, bukan wilayah itu sendiri.

### <mark>CIA triad</mark>

Tiga sifat yang ada untuk dilindungi keamanan, diterapkan pada aset apa pun: *confidentiality* (kerahasiaan — hanya yang berwenang dapat membacanya), *integrity* (integritas — ia akurat dan tidak diubah kecuali sebagaimana diizinkan), dan *availability* (ketersediaan — ia ada ketika dibutuhkan). Triad ini adalah alat diagnostik: setiap insiden adalah kegagalan satu atau lebih dari ketiganya (kebocoran adalah kerahasiaan; ransomware adalah ketersediaan dan integritas; catatan yang diam-diam diubah adalah integritas, yang paling halus dan sering yang terburuk). Aset berbeda menimbang ketiganya berbeda — sistem catatan rumah sakit mungkin menempatkan ketersediaan pertama; buku harian, kerahasiaan — dan menyatakan peringkat itu adalah keputusan keamanan yang nyata.

### <mark>Personally identifiable information (PII)</mark>

Informasi yang mengidentifikasi seseorang, atau dapat digabungkan untuk mengidentifikasi: nama, nomor identitas, alamat, nomor telepon, lokasi presisi, dan — bagian yang dilupakan organisasi — kombinasi bidang yang tampaknya tidak berbahaya yang bersama-sama menunjuk seseorang. PII memikul kewajiban hukum di sebagian besar yurisdiksi (UU PDP Indonesia, GDPR Uni Eropa, dan banyak lainnya) dan kewajiban moral di mana-mana: ia adalah kehidupan orang lain di dalam basis data Anda. Pekerjaan keamanan memperlakukan PII sebagai risiko terkonsentrasi — kumpulkan minimumnya, lindungi sebanding dengan kerugian yang akan disebabkan paparannya, dan hapus ketika tujuannya berakhir.

### <mark>Data classification</mark>

Melabeli informasi menurut sensitivitas — publik, internal, rahasia, terbatas, dalam skema yang khas — agar aturan penanganan dapat menempel pada label alih-alih pada improvisasi setiap orang. Klasifikasi menjawab pertanyaan sehari-hari secara mekanis: bolehkah ini meninggalkan gedung, diemailkan, disimpan di laptop, ditunjukkan ke kontraktor? Skema gagal ke dua arah: semuanya dilabeli sangat rahasia (sehingga label diabaikan) dan tidak ada yang dilabeli sama sekali (sehingga permata mahkota berjalan seperti buletin). Empat tingkat, diterapkan dengan jujur, mengalahkan dua belas tingkat yang dipertunjukkan untuk auditor.

### <mark>CVE</mark>

Common Vulnerabilities and Exposures: katalog publik yang memberi setiap kerentanan yang diketahui publik pengenal unik — CVE- diikuti tahun dan nomor. ID CVE adalah cara seluruh bidang menunjuk cacat yang sama tanpa ambiguitas: vendor, pemindai, patch, dan laporan berita semuanya merujuknya. Entri CVE mendeskripsikan cacat; ia sendiri tidak menilai urgensi (itu *CVSS*) dan keberadaannya tidak berarti exploit publik ada. Ketika laporan menamai CVE, pembaca dapat mencari tepat satu cacat, di satu tempat, dengan rujukan — presisi bersama itulah seluruh intinya.

### <mark>CVSS</mark>

Common Vulnerability Scoring System: metode standar untuk menilai keparahan kerentanan sebagai skor 0 sampai 10, dibangun dari faktor seperti cara ia dicapai (jaringan atau lokal), seberapa kompleks eksploitasinya, dan apa yang dirusaknya di seluruh triad CIA. CVSS memberi triase skala bersama — 9.8 yang dapat dicapai jaringan melompati antrean patch — tetapi skor mendeskripsikan cacat secara abstrak, bukan paparan Anda: 9.8 pada sistem yang tidak Anda jalankan adalah informasi, bukan keadaan darurat. Program matang menggabungkan CVSS dengan nilai aset dan bukti eksploitasi aktif; memperlakukan skor mentah sebagai keputusan adalah versi pemulanya.

### <mark>Vulnerability management</mark>

Siklus berkelanjutan menemukan kerentanan yang dikenal di seluruh estate (pemindaian, inventaris, pemberitahuan vendor), memprioritaskannya menurut risiko nyata, menambal atau memitigasi, dan memverifikasi perbaikan. Ia adalah tata kelola yang bergerak: pemindainya teknis, tetapi bagian sulitnya organisasional — mengetahui apa yang Anda miliki, memutuskan apa yang diperbaiki lebih dulu dengan jendela pemeliharaan yang terbatas, dan mengejar pengecualian yang diam-diam menjadi permanen. Penyakit kronisnya adalah laporan yang tidak ditindaklanjuti siapa pun; ukuran kesehatannya adalah waktu-ke-perbaikan pada cacat yang penting, bukan hitungan cacat yang ditemukan.

### <mark>Scope and authorisation (of an engagement)</mark>

Batas tertulis pekerjaan keamanan yang sah: tepatnya sistem mana, metode mana, tanggal mana, dan izin siapa. Scope (lingkup) adalah yang memisahkan uji penetrasi dari kejahatan — tindakan yang sama, dengan dan tanpanya — dan yang memisahkan analis hati-hati dari liabilitas. Setiap bab dan skill dalam Library ini mengasumsikan lingkup ada sebelum pekerjaan aktif dimulai; memperluasnya diam-diam ("selagi saya di dalam, saya juga memeriksa…") adalah pelanggaran profesional bahkan ketika pekerjaan tambahannya cakap. Jika Anda mengingat satu istilah tata kelola selagi melakukan pekerjaan langsung, ingatlah yang ini.

### <mark>Coordinated disclosure</mark>

Proses yang disepakati untuk melaporkan kerentanan kepada pembuat produk yang terdampak, memberi mereka jendela yang wajar untuk memperbaikinya sebelum diskusi publik, lalu menerbitkan — idealnya dengan perbaikan tersedia. Koordinasi menyeimbangkan dua kerugian nyata: menerbitkan seketika mempersenjatai penyerang melawan pengguna yang belum menambal, sedangkan diam selamanya membiarkan pengguna tak berdaya dan vendor tak termotivasi. Linimasa (90 hari adalah norma umum) dan pengecualian (eksploitasi aktif mengubah segalanya) diperdebatkan dengan sengit; prinsipnya — beri tahu pembuat lebih dulu, beri tahu publik pada akhirnya, lindungi pengguna sepanjang waktu — adalah pusat yang mapan.

## Catatan penutup tentang kata-kata

Kosakata bukanlah hiasan pada bidang ini; ia memikul beban. Perbedaan antara *authentication* dan *authorisation*, antara *vulnerability* dan *incident*, antara *encoding* dan *encryption*, adalah perbedaan antara sistem yang gagal dengan cara yang dipahami pembangunnya dan sistem yang gagal sebagai kejutan. Ketika bab dalam Library ini memakai istilah secara longgar, glosarium ini adalah pengadilan bandingnya. Ketika bidang itu sendiri memakai istilah dalam dua arti, entrinya mengatakan demikian — dan dalam tulisan Anda sendiri, langkah profesional adalah memilih maknanya, menyatakannya sekali, dan memegangnya untuk seluruh dokumen.

Jika istilah yang Anda butuhkan tidak ada di sini, itu adalah cacat glosarium ini, bukan bacaan Anda. Catat itu, dan biarkan bab yang sedang Anda baca berlanjut — konteks ditambah kamus ini akan mencakup sebagian besar wilayah di antara keduanya.

## Sumber & bacaan lanjutan

- NIST Computer Security Resource Center (CSRC) Glossary — glosarium rujukan untuk terminologi keamanan federal Amerika Serikat, di csrc.nist.gov/glossary.
- NIST SP 800-63 (Digital Identity Guidelines) — sumber utama untuk terminologi autentikasi, pembuktian identitas, dan federasi.
- RFC 4949, *Internet Security Glossary, Version 2* — definisi IETF yang hati-hati dan menyelesaikan perdebatan untuk istilah keamanan internet.
- MITRE ATT&CK® — basis pengetahuan taktik dan teknik di attack.mitre.org, sumber kosakata TTP yang dipakai di seluruh kelompok defensif.
- Program CVE (cve.org) dan spesifikasi CVSS FIRST (first.org/cvss) — sumber utama untuk identifikasi dan penilaian kerentanan.
- OWASP (owasp.org) — glosarium dan lembar contekan untuk terminologi keamanan web dan API, dipelihara komunitas praktisi.
- IETF RFC 9110 (HTTP Semantics) dan 8446 (TLS 1.3) — definisi protokol di balik kelompok dasar-dasar web.
- ISO/IEC 27000 — standar kosakata untuk sistem manajemen keamanan informasi, sumber pembedaan inti kelompok tata kelola.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
