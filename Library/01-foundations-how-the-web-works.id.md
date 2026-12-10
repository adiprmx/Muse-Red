# Cara Kerja Web

*Anda di sini: Library (batang) — kembali ke [pintu depan Library](README.id.md)*
**Tingkat:** <kbd>Mulai dari sini</kbd> — ditulis untuk pembaca tanpa latar belakang keamanan sama sekali.

```mermaid
flowchart LR
    A["Library"]
    B["Batang: bab-bab pembuka"]
    C["Bab 01: Cara Kerja Web"]
    A --> B
    B --> C
```

Bab ini menjelaskan apa yang sebenarnya terjadi, langkah demi langkah, dalam beberapa detik antara kamu mengetikkan sebuah alamat di browser dan sebuah halaman muncul di layarmu. Bab ini ditulis untuk orang yang memakai web setiap hari tetapi belum pernah diperlihatkan apa yang ada di balik lantainya. Di akhir bab, kamu akan mampu mengikuti satu permintaan biasa — membuka halaman sebuah toko, misalnya — melewati setiap mesin yang disentuhnya, dan kamu akan memahami mengapa setiap mesin itu juga merupakan tempat di mana sesuatu bisa berjalan salah. Bagian kedua itu penting: hampir semua hal dalam bab-bab keamanan di Library ini terjadi di suatu titik sepanjang perjalanan yang digambarkan bab ini, jadi bab inilah peta tempat seluruh isi buku ini bergantung.

**Sebelum mulai:** Tidak ada. Kalau kamu bisa memakai komputer dan browser web, kamu sudah punya semua yang dibutuhkan. Beberapa perintah opsional muncul di sepanjang bab; semuanya aman dijalankan di mesinmu sendiri dan dijelaskan sebelum muncul.

**Ke mana arah bab ini:** Bab batang berikutnya, [Jaringan, Sistem, dan Identitas](02-foundations-networks-systems-and-identity.id.md), menjelaskan tanah tempat perjalanan ini berjalan. Setelah itu, cabang web dari Library ini dibangun langsung di atas bab ini, dan skill-skill web langsung di [`Arsenal/web/`](../Arsenal/web/) mengasumsikan kamu sudah tahu semua yang diajarkan di sini.

> [!NOTE]
> **Sekilas:** Satu tekanan Enter memicu sebuah rantai: DNS menemukan komputernya, TCP membuka jalannya, dan HTTP membawa suratnya.
> Cookie memalsukan ingatan pada protokol yang melupakan segalanya, dan TLS menyegel percakapan dari pembaca di tengah jalan.
> Setiap lompatan memercayai sesuatu yang dikatakan lompatan sebelumnya — dan kepercayaan itu, lompatan demi lompatan, adalah tempat permukaan serangan hidup.

## Mulai dari tempatmu berdiri: web terasa instan

> **Ide besar:** Satu tekanan Enter memicu rantai pekerjaan terpisah oleh mesin-mesin terpisah — dan setiap langkah melibatkan setidaknya satu mesin yang memercayai sesuatu yang dikatakan mesin lain kepadanya.

Kamu mengetik `www.example-shop.com`, menekan <kbd>Enter</kbd>, dan sebuah halaman muncul. Rasanya seperti satu tindakan, sama seperti menyalakan saklar lampu terasa seperti satu tindakan. Tetapi sama seperti saklar itu menyembunyikan kabel, stasiun listrik, dan jaringan listrik, satu tekanan Enter itu memicu rangkaian pekerjaan terpisah yang dilakukan mesin-mesin terpisah, kebanyakan dimiliki organisasi yang berbeda, di gedung yang berbeda, kadang di negara yang berbeda.

Berikut seluruh rangkaiannya dalam satu napas, sebelum kita melambatkannya:

1. Browsermu mencari tahu **komputer mana** di dunia yang menyimpan situs itu.
2. Ia **membuka koneksi** ke komputer itu.
3. Ia **meminta** halamannya, dalam sebuah permintaan tertulis yang diformat dengan presisi.
4. Di suatu tempat, sebuah program di ujung sana **menyusun jawabannya**, sering kali dengan meminta fakta dari sebuah basis data.
5. Jawabannya berjalan kembali, dan browsermu **merakitnya** menjadi halaman yang kamu lihat — biasanya dengan mengambil puluhan potongan lain (gambar, gaya, skrip) dengan cara yang sama.

Setiap langkah memakai seperangkat aturan yang berbeda, dan setiap langkah melibatkan setidaknya satu mesin yang memercayai sesuatu yang dikatakan mesin lain. Pekerjaan keamanan, sebagian besar, adalah studi tentang apa yang terjadi ketika kepercayaan itu salah tempat. Ingatlah kalimat itu; kita akan kembali kepadanya di setiap lompatan.

> [!NOTE]
> Satu penyederhanaan yang jujur, ditandai sejak sekarang: bab ini menggambarkan bentuk web modern yang paling umum. Situs-situs nyata bervariasi — sebagian melewati langkah, sebagian menambah langkah — tetapi bentuk di bawah ini adalah bentuk yang harus dipelajari pertama kali, karena semua variasinya adalah variasi *dari bentuk ini*.

## Browser: jauh lebih dari sekadar jendela

> **Ide besar:** Browser bukanlah layar pasif: ia mengambil, menyimpan, menjaga, dan menjalankan program milik orang lain.

Kebanyakan orang membayangkan browser sebagai semacam layar televisi untuk internet: ia menayangkan apa yang "ada" di sebuah situs web. Gambaran itu keliru dengan cara yang penting.

Browser lebih tepat dibayangkan sebagai sebuah kantor kecil yang sangat sibuk yang kamu pekerjakan. Ketika kamu memberinya sebuah alamat, ia melakukan setidaknya lima pekerjaan berbeda:

- **Ia mencari alamat.** Ia bertanya kepada sistem direktori internet (DNS, dijelaskan di bawah) komputer mana yang menjadi pemilik nama seperti `www.example-shop.com`.
- **Ia melakukan panggilan telepon.** Ia membuka koneksi ke komputer-komputer itu dan melakukan percakapan tertulis dengan mereka, mengikuti aturan ketat (HTTP, dijelaskan di bawah).
- **Ia menyimpan rahasiamu.** Ia menyimpan kata sandi yang kamu minta untuk disimpan, catatan kecil dari situs web yang disebut cookie, dan penyimpanan privat berisi berkas dari situs yang pernah kamu kunjungi.
- **Ia menjalankan program orang lain.** Halaman modern tiba sebagian dalam bentuk instruksi — kode, kebanyakan dalam bahasa bernama JavaScript — dan browsermu *menjalankan* kode itu di mesinmu. Halaman yang kamu lihat sering kali dibangun di dalam browsermu, oleh kode situs itu, memakai bahan-bahan yang dikirim situs itu.
- **Ia berdiri menjaga.** Karena ia menjalankan kode orang asing di samping tab perbankanmu, browser menegakkan aturan pemisahan ketat antar situs, yang akan kita temui nanti di bab ini.

> [!IMPORTANT]
> Mengapa ini penting untuk keamanan? Karena browser bukanlah layar pasif. Ia adalah program yang mengambil, menyimpan, dan menjalankan sesuatu — dan apa pun yang mengambil, menyimpan, dan menjalankan sesuatu bisa diberi hal yang salah, diminta menyimpan hal yang salah, atau ditipu untuk menjalankan hal yang salah. Ketika bab-bab berikutnya berbicara tentang serangan "di browser", kantor inilah yang mereka maksud.

Konsekuensi kedua: ketika sesuatu di sebuah halaman berperilaku aneh, "situs web yang melakukannya" sering kali hanya separuh cerita. Situs itu mengirim bahan dan instruksi; browsermu yang memasak. Orang keamanan belajar bertanya, untuk setiap masalah: *sisi mana yang melakukan ini — pengirimnya, atau mesinku sendiri?*

```diff
- Browser adalah layar pasif yang menayangkan apa yang ada di sebuah situs web
+ Browser mengambil, menyimpan, menjaga, dan menjalankan program — ia membangun halaman secara langsung, dari potongan-potongan yang dikirim banyak pihak
```

## Apa isi sebuah halaman sebenarnya

> **Ide besar:** Browsermu tidak sedang menayangkan sebuah halaman kepadamu — ia membangunnya, secara langsung, dari potongan-potongan yang dikirim banyak pihak, sebagian di antaranya adalah program.

Satu lagi bagian dari pekerjaan browser layak mendapat momennya sendiri, karena ia menjelaskan mengapa "memuat sebuah halaman" tidak pernah berarti satu permintaan. Jawaban pertama yang diterima browser — HTML-nya — paling tepat dipahami sebagai *daftar komponen beserta instruksi perakitannya*, bukan sebagai halaman jadi. Di dalamnya, browser menemukan rujukan seperti:

- "Ambil **gambar** ini dan letakkan di sini."
- "Ambil **stylesheet** ini — sebuah berkas berisi aturan tampilan (warna, ukuran, tata letak) — dan terapkan ke semuanya."
- "Ambil **skrip** ini — sebuah program — dan jalankan sekarang."
- "Ambil **font** ini dan pakai untuk judul-judulnya."

Setiap rujukan adalah URL lain, dan masing-masing diambil dengan mesin yang persis sama seperti yang digambarkan bab ini: DNS bila perlu, sebuah koneksi, sebuah permintaan, sebuah respons. Satu halaman yang terlihat bisa dengan mudah menghabiskan tiga puluh sampai seratus permintaan. Tiga konsekuensi mengikuti.

Pertama, **sebuah halaman adalah kerumunan, bukan dokumen** — potongan-potongannya bisa berasal dari banyak host berbeda: mesin toko itu sendiri, CDN, layanan gambar terpisah, layanan font, jaringan iklan, perusahaan analitik. Browsermu merakit semuanya menjadi satu permukaan yang mulus, dan *kamu tidak bisa tahu dari melihatnya* potongan mana berasal dari siapa. Browser bisa tahu, dan aturan keamanannya dibangun di atas pengetahuan itu.

Kedua, **potongan skrip adalah kode yang berjalan di mesinmu.** Sebuah skrip bisa menulis ulang halaman sementara kamu menonton, mengawasi apa yang kamu ketik ke halaman itu, mengambil data lagi, dan mengirim data kembali — semua dalam kekuasaan yang diberikan browser kepadanya. Ini memang disengaja; web modern adalah aplikasi, bukan dokumen. Ini juga berarti pertanyaan "apakah aku memercayai halaman ini?" sebagian adalah pertanyaan "apakah aku memercayai setiap skrip yang dipilih halaman ini untuk disertakan?" — termasuk skrip yang disertakan penulis situs itu dari pihak ketiga dan mungkin tidak pernah ia baca.

Ketiga, **aturan perakitannya adalah batas keamanan.** Karena potongan dari banyak asal digabungkan menjadi satu halaman, browser harus memutuskan apa yang boleh dilihat dan disentuh setiap potongan. Hukum intinya — kode dari satu asal tidak boleh begitu saja membaca halaman dan data milik asal lain di dalam browsermu — disebut **<mark>kebijakan same-origin</mark>** (same-origin policy), dan sebagian mengejutkan besar dari keamanan web adalah menegakkannya, mengakalinya secara sengaja (dengan mekanisme izin yang akan kamu temui nanti), atau mengeksploitasi tempat-tempat di mana sebuah situs secara tidak sengaja membebaskan dirinya dari hukum itu.

> Simpan gambaran ini: browsermu tidak sedang menayangkan sebuah halaman kepadamu. Ia *membangun* satu halaman, secara langsung, dari potongan-potongan yang dikirim banyak pihak, sebagian di antaranya adalah program. Semua hal di cabang web mengikuti dari sini.

## Alamat itu sendiri: membaca sebuah URL

> **Ide besar:** URL bukanlah tempat, melainkan seperangkat instruksi: pakai aturan ini, pergi ke host ini, ketuk pintu ini, minta path ini.

Alamat yang kamu ketik disebut **<mark>URL</mark>** (Uniform Resource Locator — dalam kata-kata sederhana, alamat lengkap dari satu hal spesifik di web). Ia layak dilihat perlahan, karena setiap bagiannya dipakai oleh mesin yang berbeda di sepanjang jalan. Bedah yang satu ini:

```
https://www.example-shop.com:443/products/shoes?colour=red#reviews
```

- **`https`** — *skema*-nya: seperangkat aturan percakapan mana yang dipakai, dan apakah percakapannya dilindungi enkripsi. `http` adalah versi polosnya; `https` adalah versi yang dilindungi. Perbedaan ini mendapat bagiannya sendiri di bawah.
- **`www.example-shop.com`** — *host*-nya: nama komputer (atau keluarga komputer) yang kamu tuju. Nama adalah untuk manusia; komputer akan menerjemahkannya menjadi angka sebentar lagi.
- **`:443`** — *port*-nya: "pintu" mana di komputer itu yang diketuk. Bagian ini biasanya tak terlihat karena setiap skema punya pintu kebiasaan — 443 untuk `https`, 80 untuk `http` — dan browser mengisinya diam-diam.
- **`/products/shoes`** — *path*-nya: hal apa di komputer itu yang kamu minta, seperti jalur berkas atau lokasi rak.
- **`?colour=red`** — *query string*-nya: informasi tambahan yang kamu serahkan ke situs bersama permintaan ("tunjukkan yang merah"). Semua yang ada setelah `?` adalah data yang *bisa dilihat dan ditindaklanjuti oleh situs*.
- **`#reviews`** — *fragment*-nya: catatan hanya untuk browsermu ("gulir ke bagian ulasan"). Fragment tidak pernah dikirim ke situs — browsermu menyimpannya untuk dirinya sendiri. Ingat ini; ini fakta kecil dengan konsekuensi keamanan nyata nanti di Library ini, karena data yang diletakkan setelah `#` berperilaku sangat berbeda dari data yang diletakkan sebelumnya.

Perhatikan apa URL itu sebenarnya: bukan sebuah tempat, melainkan seperangkat instruksi. *Pakai aturan ini, pergi ke host ini, ketuk pintu ini, minta path ini, dan beritahu mereka informasi tambahan ini.* Sebagian besar keamanan web bermuara pada siapa yang berkesempatan menulis setiap bagian dari instruksi itu — kamu, situsnya, atau pihak ketiga yang menyelipkan sesuatu.

## Menemukan komputernya: DNS, direktori internet

> **Ide besar:** DNS adalah rantai direktori yang jawabannya dipercayai komputermu — dan disimpan dalam cache.

Komputer di internet dicapai dengan angka yang disebut **<mark>alamat IP</mark>** (alamat Internet Protocol — anggap saja sebagai nomor telepon untuk mesin). Sebuah alamat tampak seperti `93.184.216.34` (gaya lama, IPv4) atau rangkaian angka dan huruf yang lebih panjang dipisahkan titik dua (gaya baru, IPv6). Manusia buruk dalam mengingat angka dan bagus dalam mengingat nama, jadi internet menyimpan direktori yang menerjemahkan nama menjadi angka. Sistem direktori itu disebut **<mark>DNS</mark>** — Domain Name System (Sistem Nama Domain).

Analogi sehari-hari: DNS adalah aplikasi kontak di ponselmu. Kamu mengetuk "Ibu"; ponsel mencari nomornya; panggilan pergi ke nomor itu, bukan ke namanya. Jika seseorang diam-diam mengubah nomor yang tersimpan di bawah "Ibu", kamu akan menelepon orang asing sementara layarmu tetap bertuliskan "Ibu". Pegang analogi itu — ia hampir persis menggambarkan cara kerja satu kelas serangan yang nyata.

### Dari pertanyaan ke jawaban, langkah demi langkah

Ketika browsermu membutuhkan nomor untuk `www.example-shop.com`, inilah yang terjadi:

1. **Browsermu memeriksa buku catatannya sendiri dulu.** Jika ia mencari nama ini semenit yang lalu, ia mengingat jawabannya untuk sementara dan melewati seluruh proses. Berkas-berkas situs yang sudah ada di mesinmu juga bisa membawa petunjuk.
2. **Sistem operasi komputermu memeriksa buku catatannya berikutnya.** Komputermu (Windows, macOS, Linux, sistem ponselmu) menyimpan cache bersama berisi jawaban-jawaban terbaru, ditambah satu berkas kecil berisi entri permanen yang ditulis tangan.
3. **Komputermu bertanya kepada sebuah resolver.** <mark>Resolver</mark> adalah layanan bantuan direktori, biasanya dijalankan oleh penyedia internetmu atau oleh perusahaan yang resolvernya kamu (atau routermu) pilih. Komputermu mengirimkan pertanyaan kepadanya: "Nomor apa yang dimiliki `www.example-shop.com`?"
4. **Resolver melakukan pekerjaan kakinya.** Jika ia belum tahu, ia bertanya kepada rantai direktori yang makin spesifik. Pertama, salah satu server **root** dunia — puncak direktori — yang tidak tahu jawabannya tetapi tahu siapa yang menyimpan daftar untuk `.com`. Lalu direktori `.com` itu, yang tahu siapa yang menyimpan daftar untuk `example-shop.com`. Lalu server direktori milik toko itu sendiri, yang akhirnya memberikan nomor sebenarnya.
5. **Jawabannya berjalan kembali, dengan waktu kedaluwarsa.** Setiap jawaban membawa **TTL** (time to live — berapa detik jawaban itu boleh disimpan sebelum bertanya lagi). Resolvermu dan komputermu menyimpan jawaban itu selama itu, itulah sebabnya pekerjaan kaki lengkap hanya terjadi sesekali.

Dua hal yang patut diperhatikan. Pertama, DNS adalah *rantai orang yang memberitahumu sesuatu*. Komputermu memercayai jawaban yang diterimanya. Kedua, bentuk klasik DNS mengajukan pertanyaannya dalam teks polos yang bisa dibaca — siapa pun yang berada di posisi bisa mengawasi lalu lintasnya bisa melihat nama apa saja yang kamu cari, dan siapa pun yang berada di posisi bisa mengganggu bisa mencoba menjawab lebih cepat daripada direktori sebenarnya dengan nomor pilihannya sendiri. Bentuk DNS yang lebih baru dan terlindungi memang ada (mereka membungkus pertanyaan dalam enkripsi, dengan nama seperti DNS over HTTPS), dan browser makin banyak memakainya, tetapi bentuk polosnya masih tersebar luas. Bab-bab berikutnya tentang serangan jaringan akan kembali ke pengintaian maupun penggangguannya.

```mermaid
flowchart TD
    A["Cache browser: periksa buku catatan sendiri dulu"]
    B["Cache sistem operasi"]
    C["Resolver: layanan bantuan direktori"]
    D["Server root: siapa yang menyimpan daftar dot-com"]
    E["Direktori dot-com: siapa yang menyimpan nama toko"]
    F["Server direktori toko: nomor yang sebenarnya"]
    G["Jawaban kembali dengan TTL"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

### Nama-namanya sendiri: berlapis, dan disewa

Sebuah nama domain juga layak dibaca dari kanan ke kiri, seperti cara direktori itu sendiri membacanya. Pada `www.example-shop.com`:

- **`.com`** adalah **domain tingkat atas** (TLD) — satu dari sekumpulan akhiran yang tetap (`.com`, `.org`, akhiran negara seperti `.de` atau `.id`, dan ratusan akhiran yang lebih baru), masing-masing disimpan oleh sebuah organisasi registry.
- **`example-shop`** adalah nama yang benar-benar dipilih dan **disewa** oleh toko itu — domain tidak dibeli untuk selamanya, melainkan didaftarkan untuk jangka waktu bertahun-tahun melalui perusahaan bernama *registrar*, dan akan lepas bila tidak diperpanjang. Domain yang lepas bisa didaftarkan orang lain, lengkap dengan nama, reputasi, dan tautan masuknya — itulah sebabnya domain kedaluwarsa adalah topik keamanan dan bukan sekadar topik administratif.
- **`www`** adalah **subdomain** — subdivisi yang bisa dibuat oleh direktori toko itu sendiri dengan bebas dan dalam jumlah berapa pun (`mail.example-shop.com`, `api.example-shop.com`, `blog.example-shop.com`), masing-masing berpotensi menunjuk ke mesin yang sama sekali berbeda yang dijalankan penyedia yang sama sekali berbeda.

Struktur berlapis ini menjelaskan perjalanan resolver tadi: root tahu para TLD, TLD tahu nama-nama terdaftar, dan direktori milik nama itu tahu subdomainnya. Ia juga menjelaskan pengamatan sehari-hari: dua alamat yang tampak seperti saudara — `example-shop.com` dan `example-shop.com.evil-example.net` — bisa jadi orang asing total. Pada alamat kedua, nama terdaftarnya adalah `evil-example.net`, dan semua yang ada sebelumnya adalah subdomain milik orang asing itu sendiri, didandani agar salah dibaca sekilas. Membaca alamat dari kanan ke kiri, dari akhiran ke nama terdaftar, adalah keterampilan kecil dengan nilai perlindungan yang jauh lebih besar, dan bab-bab berikutnya tentang penipuan mengasumsikan kamu memilikinya.

### Coba sendiri

Di komputermu sendiri, kamu bisa bertanya langsung kepada direktori. `dig` adalah alat pertanyaan DNS standar di macOS dan Linux (pembaca Windows bisa memakai `nslookup`, ditunjukkan kedua):

```bash
dig www.example.com
```

Sebagian dari keluarannya adalah `ANSWER SECTION` yang mencantumkan nomor-nomor yang saat ini diterbitkan untuk nama itu — bukti, di layarmu sendiri, bahwa sebuah nama hanyalah label yang ditempelkan direktori pada angka, dan bahwa angka-angkanya bisa berbeda dari satu hari atau satu jaringan ke hari atau jaringan berikutnya. Padanan Windows-nya:

```bat
nslookup www.example.com
```

Kedua perintah itu tidak mengubah apa pun; keduanya hanya mengajukan pertanyaan yang sama yang diajukan browsermu diam-diam berkali-kali dalam sehari.

## Sampai ke sana: jalan, truk, dan pintu

> **Ide besar:** Semua berjalan berkeping-keping: TCP adalah kurir hati-hati yang menyusunnya kembali secara berurutan, UDP adalah kartu pos yang menukar keandalan dengan kecepatan, dan port memutuskan program mana yang menerima setiap paket.

Mengetahui nomornya tidak sama dengan melakukan percakapan. Tiga gagasan lagi membawa permintaanmu melintasi dunia, dan masing-masing punya inti berbahasa sederhana.

### Paket: semua berjalan berkeping-keping

Tidak ada yang melintasi internet dalam satu potong utuh. Permintaanmu — dan halaman yang kembali — dipotong menjadi bungkusan kecil bernama **<mark>paket</mark>**, masing-masing dilabeli asal dan tujuannya, seperti halaman-halaman surat panjang yang diposkan dalam amplop bernomor terpisah. Bungkusan-bungkusan itu bisa mengambil rute berbeda dan tiba tidak berurutan. Maka sesuatu di setiap ujung harus menangani penyusunan kembali dan halaman yang hilang, yang persis merupakan pembagian antara dua gagasan berikutnya.

### TCP dan UDP: kurir yang hati-hati dan kartu pos

**<mark>TCP</mark>** (Transmission Control Protocol) adalah kurir yang hati-hati. Sebelum data sungguhan bergerak, kedua mesin saling menyapa secara formal dan sepakat untuk berbicara — pertukaran pembuka singkat yang disebut insinyur sebagai *handshake* (jabat tangan). Setelah itu, TCP menomori setiap bungkusan, penerima mengonfirmasi setiap kedatangan, bungkusan yang hilang dikirim ulang, dan semuanya diserahkan ke program yang menunggu dalam urutan yang benar. Jika TCP melakukan pekerjaannya, program di setiap ujung bisa berpura-pura memiliki pipa privat yang andal, padahal di bawahnya, bungkusan-bungkusan dilempar melintasi jaringan yang kacau. Harga dari kehati-hatian ini adalah pesan tambahan dan waktu tunggu tambahan. Hampir semua hal di bab ini — halaman web, email, transfer berkas — menumpang di TCP karena kebenaran lebih penting daripada menghemat milidetik.

**<mark>UDP</mark>** (User Datagram Protocol) adalah kartu pos. Kamu menulis alamatnya, memasukkannya ke kotak pos, dan keterlibatanmu berakhir di situ: tanpa sapaan, tanpa konfirmasi, tanpa pengiriman ulang, tanpa janji soal urutan. Kebanyakan kartu pos tiba; sebagian tidak; tidak ada yang memberitahumu mana yang mana. Itu terdengar lebih buruk, dan untuk halaman web memang akan lebih buruk. Tetapi untuk suara dan video langsung, bungkusan yang terlambat adalah bungkusan yang tidak berguna — tidak ada gunanya mengirim ulang suku kata dari tiga detik lalu — jadi aplikasi-aplikasi itu dengan senang hati menukar keandalan dengan kecepatan. Pertanyaan DNS secara tradisional menumpang di UDP untuk alasan yang sama: pertanyaannya kecil, dan jika tidak ada jawaban yang kembali, bertanya lagi itu murah.

Perbedaan yang relevan dengan keamanan: percakapan TCP punya pembukaan formal yang diikuti kedua pihak, yang membuat pihak ketiga lebih sulit berpura-pura secara meyakinkan sebagai salah satu ujungnya. Pertukaran UDP tidak punya upacara semacam itu, jadi berpura-pura lebih mudah dan aplikasi yang dibangun di atas UDP harus menambahkan pemeriksaan mereka sendiri bila itu penting.

| | TCP — kurir yang hati-hati | UDP — kartu pos |
|---|---|---|
| Pembukaan | Handshake formal sebelum data nyata apa pun bergerak | Tanpa sapaan sama sekali |
| Pengiriman | Setiap bungkusan dikonfirmasi; bungkusan yang hilang dikirim ulang | Tanpa konfirmasi dan tanpa pengiriman ulang |
| Urutan | Diserahkan ke program dalam urutan yang benar | Tanpa janji tentang urutan |
| Cocok untuk | Halaman web, email, transfer berkas — kebenaran lebih dulu | Suara dan video langsung, serta pertanyaan DNS kecil — kecepatan lebih dulu |

### Port: pintu-pintu pada mesin

Satu komputer menawarkan banyak layanan sekaligus: ia bisa menyajikan halaman web, menerima email, dan mengizinkan administrasi jarak jauh, semua di alamat IP yang sama. **Port** memisahkan ini semua. Port adalah pintu bernomor — sebuah nilai dari 0 sampai 65535 yang ditulis ke setiap paket — yang menyatakan untuk program mana di dalam mesin bungkusan ini ditujukan. Bungkusan untuk port 443 pergi ke program web; bungkusan untuk port 25 pergi ke program email; bungkusan untuk pintu yang tidak didengarkan siapa pun akan ditolak.

Sebagian pintu punya penyewa kebiasaan, layak dikenal dari penampilannya:

| Port | Layanan kebiasaan |
|------|-------------------|
| 80   | Web, tanpa enkripsi (HTTP) |
| 443  | Web, terenkripsi (HTTPS) |
| 53   | DNS |
| 25   | Transfer email antar server email |
| 22   | Administrasi jarak jauh yang aman (SSH) |

"Kebiasaan" adalah kata yang tepat: port hanyalah angka, dan program apa pun bisa mendengarkan di pintu mana pun yang diizinkan pemiliknya. Server web bisa berjalan di port 8080 (alternatif yang umum), dan — sisi sebaliknya yang relevan dengan keamanan — sesuatu yang *bukan* layanan web bisa bersembunyi di balik port 443. Nomor port adalah klaim, bukan bukti. Ketika orang keamanan "memindai port", mereka mengetuk pintu-pintu untuk menyusun daftar apa yang *dikatakan* sebuah mesin sebagai tawarannya — inventaris awal untuk segala hal lainnya.

## Percakapannya sendiri: HTTP

> **Ide besar:** HTTP adalah format surat yang ketat — dan ia stateless: setiap permintaan ditangani seolah-olah kedua mesin belum pernah bertemu.

Sekarang kedua mesin bisa berbicara. Aturan percakapan web disebut **<mark>HTTP</mark>** (HyperText Transfer Protocol). Lepaskan jargonnya dan HTTP adalah format surat yang ketat: satu pihak menulis permintaan dalam tata letak yang disepakati, pihak lain menulis respons dalam tata letak yang disepakati, dan kemudian — inilah bagian yang mengejutkan pemula — percakapannya, menurut aturannya, *selesai*. HTTP itu **<mark>stateless</mark>** (tanpa keadaan): setiap permintaan ditangani seolah-olah kedua mesin belum pernah bertemu sebelumnya. Web terasa berkesinambungan hanya karena kedua pihak bekerja keras memalsukan ingatan, yang akan kita bahas sebentar lagi.

### Anatomi sebuah permintaan

Berikut permintaan nyata, sejenis yang dikirim browsermu terus-menerus, diberi catatan baris demi baris:

```http
GET /products/shoes?colour=red HTTP/1.1
Host: www.example-shop.com
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)
Accept: text/html
Cookie: session=9f2ka71hd

```

- **Baris pertama** adalah permintaan dalam bentuk mini: *metode*-nya (`GET` — "berikan kepadaku"), *path dan query*-nya (apa, tepatnya, yang diminta), dan *versi* aturan yang dipakai.
- **Baris-baris setelahnya adalah header**: potongan informasi tambahan berlabel, satu per baris, dalam bentuk `Nama: nilai`. Header `Host` mengulangi situs mana yang menjadi tujuan permintaan — penting, karena satu mesin sering menampung banyak situs di balik satu alamat IP, dan header inilah cara ia tahu mana yang kamu maksud. `User-Agent` mengumumkan jenis browser apa yang meminta. `Accept` menyatakan format apa saja yang bisa ditangani browser.
- **Satu baris kosong** menandai akhir header.
- **Setelah baris kosong datang body-nya**, jika ada. `GET` biasanya tidak punya body — semua yang dibutuhkannya ada di alamat. Permintaan yang *mengirim* data substansial membawanya di sini.

### Metode: kata kerja web

Metode adalah kata kerja permintaan, dan ia menyatakan *niatnya*:

- **GET** — mengambil sesuatu. Menurut aturannya, GET seharusnya tidak mengubah apa pun di server; ia adalah pertanyaan, bukan instruksi. (Situs kadang melanggar aturan ini, dengan konsekuensi yang dinikmati bab-bab berikutnya.)
- **POST** — mengirimkan sesuatu untuk ditindaklanjuti server: formulir, login, pesanan, unggahan. POST memang diharapkan mengubah sesuatu.
- **PUT** dan **PATCH** — menempatkan atau mengubah item tertentu ("simpan ini sebagai profilku," "ubah nama tampilanku saja").
- **DELETE** — menghapus item tertentu.
- **HEAD** — "kirimi aku header jawabanmu saja, bukan body-nya" — cara memeriksa sesuatu dengan murah.
- **OPTIONS** — "apa yang boleh kulakukan di sini?" — kebanyakan dipakai browser secara otomatis, sebelum permintaan lintas situs tertentu.

Mengapa pembaca keamanan harus peduli: kata kerja adalah bagian dari makna permintaan, dan sistem sering melindungi kata kerja yang "serius" sambil lupa bahwa GET yang ceroboh bisa dibuat melakukan hal-hal serius, atau bahwa server mungkin menerima kata kerja yang tidak diingat siapa pun di tim sebagai kata kerja yang diterimanya.

### Anatomi sebuah respons

Server menjawab dalam format surat yang sama:

```http
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 4821
Set-Cookie: session=9f2ka71hd; HttpOnly; Secure
Cache-Control: private, max-age=0

<!doctype html>
<html>…the page itself…</html>
```

- **Baris pertama** membawa **kode status** — vonis tiga digit tentang bagaimana permintaan itu berjalan — diikuti frasa pendek yang bisa dibaca manusia.
- **Header** mengikuti: `Content-Type` menyatakan jenis hal apa body-nya (halaman web, gambar, data terstruktur), `Content-Length` ukurannya, dan lain-lain yang akan kita temui di bawah.
- **Satu baris kosong, lalu body-nya**: konten sebenarnya — dalam hal ini HTML halaman, dokumen kerangka yang akan dirakit browsermu menjadi apa yang kamu lihat.

### Kode status: lima keluarga

Kode status datang dalam keluarga-keluarga, berdasarkan digit pertamanya. Pelajari keluarganya dan kamu bisa membaca inti kode apa pun dalam sekali lihat:

- **1xx — "Tunggu, masih ada lagi."** Balasan sementara; browser menanganinya tanpa terlihat.
- **2xx — Sukses.** `200 OK` adalah yang sehari-hari. `201 Created` berarti permintaan itu membuat sesuatu yang baru. `204 No Content` berarti "selesai, dan tidak ada yang perlu ditunjukkan kepadamu."
- **3xx — "Ada di sebelah sana."** Pengalihan. `301` berkata "pindah permanen — perbarui catatanmu," `302` dan `307` berkata "pergi ke sana untuk sekarang," dan browser mengikutinya secara otomatis, mengeluarkan permintaan baru ke alamat baru. Perhatikan benih keamanan di dalam kemudahan ini: pengalihan berarti *seseorang menyuruh browsermu pergi ke tempat lain, dan ia patuh*. Siapa yang boleh memberikan instruksi itu, dan ke mana mereka boleh mengirimmu, menjadi satu topik utuh nanti.
- **4xx — "Kamu yang salah meminta"** (menurut server). `400` permintaan cacat format; `401` "kamu siapa? — kenali dirimu"; `403` "aku tahu kamu siapa, dan kamu tidak diizinkan"; `404` "tidak ada hal semacam itu di sini." Perbedaan antara 401 dan 403 layak disimpan: yang satu soal *identitas*, yang lain soal *izin* — perbedaan yang dibangun bab berikutnya menjadi sebuah fondasi.
- **5xx — "Kami yang rusak."** Permintaannya tampak baik tetapi servernya gagal: `500` kesalahan internal umum, `502` "aku bertanya ke mesin di belakangku dan mendapat omong kosong," `503` "kelebihan beban atau sedang dalam pemeliharaan."

Kebiasaan profesional yang layak dibentuk sekarang: ketika sebuah halaman berperilaku buruk, kode status adalah fakta pertama yang dikumpulkan, karena ia memberitahumu di sisi percakapan mana masalahnya diklaim berada.

### Contoh yang dikerjakan: mengirim formulir

Membaca GET adalah satu hal; sebagian besar web yang menarik berjalan di POST, jadi mari kita saksikan satu. Bayangkan formulir login toko itu: kamu mengetik alamat email dan kata sandi lalu menekan tombolnya. Browser membangun permintaan seperti ini:

```http
POST /login HTTP/1.1
Host: www.example-shop.com
Content-Type: application/x-www-form-urlencoded
Content-Length: 47
Cookie: visited=1

email=reader%40example.com&password=hunter2
```

Beberapa hal baru muncul, dan masing-masing mengajarkan sesuatu:

- **Metodenya POST** karena permintaan ini *melakukan* sesuatu: ia meminta server memeriksa kredensial dan memulai sesi. Ia bukan sekadar mengambil.
- **`Content-Type` menggambarkan body-nya**, sama seperti pada respons tadi. Nilai `application/x-www-form-urlencoded` adalah format formulir klasik: pasangan `nama=nilai` digabung dengan `&`, dengan karakter-karakter janggal ditulis ulang — `@` pada alamat email telah menjadi `%40`, skema yang disebut *percent-encoding* (pengkodean persen), karena sebagian karakter punya pekerjaan khusus dalam alamat dan format dan harus disamarkan ketika mereka hanyalah data belaka. (Penyamaran dan pembukaan samaran karakter ini, yang disebut *encoding*, muncul lagi dan lagi dalam keamanan web: sistem yang membuka kode satu kali kurang banyak, atau satu kali terlalu banyak, akan salah membaca apa yang diberikan kepadanya.)
- **`Content-Length` menghitung body dalam byte**, sehingga server tahu di mana permintaan ini berakhir dan permintaan berikutnya dimulai. Dua mesin sepakat tentang di mana sebuah pesan berakhir terdengar sepele sampai ia tidak sepele lagi — simpan pikiran itu untuk bagian permukaan serangan.
- **Body-nya membawa data sebenarnya.** Perhatikan kata sandi berjalan di body, bukan di alamat. Penempatan itu penting: alamat dituliskan di log server, riwayat browser, dan catatan para perantara, sementara body ditangani lebih hati-hati. Menaruh rahasia di URL adalah kesalahan pemula klasik oleh *pembangun situs*, dan sekarang kamu tahu cukup untuk mengenalinya.
- **Respons terhadap login yang berhasil** biasanya melakukan tiga hal sekaligus: status `3xx` yang mengirim browser ke halaman akun, `Set-Cookie` yang menerbitkan tiket sesi, dan — di balik layar — entri baru di buku besar sesi milik server. Login, dengan kata lain, bukanlah sihir jenis khusus. Ia adalah pertukaran biasa yang efek sampingnya adalah sebuah tiket.

### Panduan lapangan header

Header adalah tempat sebagian besar negosiasi nyata web terjadi, dan bab-bab berikutnya akan menyebut header satu per satu seolah mereka teman lama. Berikut perkenalannya secara layak. Header permintaan — hal-hal yang diberitahukan browser kepada server:

- **`Host`** — situs mana di mesin ini yang menjadi tujuan permintaan. Wajib, dan memikul beban, seperti yang sudah kamu lihat.
- **`User-Agent`** — browser mengaku sebagai apa. Server memakainya untuk menyesuaikan respons; ia adalah klaim, diketik oleh pengirim, dan bisa berkata apa saja.
- **`Accept`** — format konten apa saja yang bisa ditangani browser, agar server bisa memilih yang cocok.
- **`Accept-Language`** — bahasa yang disukai pembaca, dipakai untuk memilih bahasa halaman.
- **`Referer`** — alamat halaman yang *mengarah* ke permintaan ini. (Salah eja ini bersejarah dan permanen: spesifikasinya salah mengeja "referrer" dan dunia mempertahankannya.) Berguna bagi situs, sensitif bagi pengguna, karena ia mengungkapkan dari mana kamu datang.
- **`Cookie`** — catatan tersimpan untuk situs ini, dilampirkan secara otomatis.
- **`Authorization`** — kredensial yang disajikan langsung bersama permintaan, dalam skema-skema yang diperiksa bab-bab berikutnya dengan saksama.
- **`Content-Type`** dan **`Content-Length`** — pada permintaan berbadan, apa isi body-nya dan berapa panjangnya.

Header respons — hal-hal yang diberitahukan server kepada browser:

- **`Content-Type`** — apa isi body-nya. Browser memutuskan bagaimana memperlakukan jawaban sebagian besar dari label ini, itulah sebabnya label yang salah berbahaya: konten yang dianggap server sebagai berkas teks tak berbahaya bisa diperlakukan browser sebagai program atau halaman.
- **`Content-Length`** — ukuran body dalam byte.
- **`Set-Cookie`** — "simpan catatan ini dan sajikan pada kunjungan berikutnya," dengan bendera cetakan kecil dari bagian cookie.
- **`Location`** — bersama status `3xx`, alamat yang harus dituju browser berikutnya.
- **`Cache-Control`** — berapa lama, dan dalam syarat apa, jawaban ini boleh disimpan dan dipakai ulang — pokok bahasan bagian caching di bawah.
- **`Strict-Transport-Security`** — "selama *N* detik berikutnya, jangan pernah berbicara kepadaku dalam HTTP polos sama sekali; naikkan setiap permintaan ke HTTPS secara otomatis." Header kecil yang diam-diam memensiunkan satu kelas kesalahan penurunan tingkat secara utuh.
- **`Content-Security-Policy`** — seperangkat instruksi dari situs yang membatasi apa yang boleh dimuat dan dijalankan oleh halamannya sendiri. Kamu akan menemuinya lagi sebagai salah satu instrumen pertahanan utama browser.
- **`X-Content-Type-Options: nosniff`** — "percayai label `Content-Type`-ku; jangan menebak-nebak sifat asli body-nya." Keberadaannya memberitahumu bahwa browser, bila dibiarkan sendiri, kadang *memang* menebak-nebak — dengan hasil yang bisa dieksploitasi.

Kamu tidak diharapkan menghafal daftar ini. Kamu diharapkan mengenali, mulai sekarang, bahwa header adalah *instruksi dan klaim yang dipertukarkan antar mesin*, ditulis oleh perangkat lunak, dipercayai oleh perangkat lunak — dan bahwa memercayai selalu merupakan langkah yang menarik.

### Melihatnya dengan matamu sendiri

Kamu tidak harus memercayai semua ini begitu saja. `curl` adalah alat baris perintah, hadir di macOS, Linux, dan Windows modern, yang membuat permintaan HTTP dan — dengan saklar yang tepat — *menunjukkan surat-suratnya kepadamu*. Perintah ini mengambil halaman dari situs yang boleh kamu kunjungi dan mencetak kedua sisi percakapan:

```bash
curl -v https://example.com/
```

Baris yang diawali `>` adalah apa yang dikirim curl (permintaanmu, lengkap dengan headernya); baris yang diawali `<` adalah apa yang kembali (baris status dan header respons); halamannya sendiri mengikuti. Jalankan dan cocokkan apa yang kamu lihat dengan anatomi di atas — baris permintaan, header `Host`, baris kosong, `200`. Versi lebih pendek yang hanya meminta header:

```bash
curl -I https://example.com/
```

> [!TIP]
> Itu memakai metode `HEAD` dari daftar di atas, itulah sebabnya jawabannya punya header dan tanpa body halaman. Kedua perintah ini adalah mikroskop tempat sebagian besar cabang web Library ini dibangun: sebelum memercayai klaim apa pun tentang apa yang dilakukan sebuah server, kamu bisa menyaksikannya melakukannya.

Bagi pembaca yang belum bisa menjalankannya sekarang, berikut bentuk dari apa yang dicetak `curl -v`, dipangkas dan diberi catatan. Angka dan tanggalmu akan berbeda; strukturnya tidak:

```text
* Trying 93.184.216.34:443...            ← the DNS answer, and the door chosen
* Connected to example.com port 443      ← the TCP conversation is open
* SSL connection using TLSv1.3            ← the sealed envelope is in place
> GET / HTTP/1.1                          ← your request line: verb, path, version
> Host: example.com                       ← the site you mean, on this shared machine
> User-Agent: curl/8.x                    ← curl honestly names itself
> Accept: */*                             ← "any format will do"
>                                         ← the blank line: headers over
< HTTP/1.1 200 OK                         ← the verdict: success
< Content-Type: text/html; charset=utf-8  ← the body is a page
< Content-Length: 1256                    ← …of this many bytes
<                                         ← the blank line again
<!doctype html> …                         ← and then the body itself
```

Baca sekali lagi dengan mata segar dan perhatikan apa yang kini kamu miliki: kamu bisa *melihat* momen persis ketika jawaban direktori dipakai, pintu persis yang diketuk, amplop persis yang disepakati, surat persis yang dikirim dan vonis persis yang kembali. Kebanyakan orang memakai web selama puluhan tahun tanpa pernah melihat ini. Pekerjaan keamanan dimulai dengan menolak bekerja buta ketika tirainya bisa dibuka semudah ini.

## Ingatan pada protokol yang pelupa: cookie dan sesi

> **Ide besar:** Siapa pun yang menunjukkan tiket diperlakukan sebagai pemiliknya — nilai cookie, pada hakikatnya, adalah identitas masukmu selama ia berlaku.

HTTP melupakan segalanya antar permintaan. Namun kamu masuk ke sebuah toko satu kali dan tetap masuk melintasi lima puluh halaman. Sesuatu pasti membawa identitasmu dari permintaan ke permintaan, dan sesuatu itu adalah **<mark>cookie</mark>**.

Cookie adalah catatan nama-dan-nilai kecil. Server menyerahkannya ke browsermu dalam header respons `Set-Cookie` — kamu melihatnya pada respons di atas: `Set-Cookie: session=9f2ka71hd; …`. Browsermu menyimpannya, dan sejak itu, setiap permintaan ke situs itu secara otomatis menyertakan catatan itu dalam header `Cookie`. Server membaca catatan itu, mengenalinya, dan memperlakukan permintaan itu sebagai berasal dari *kamu, yang masih masuk*.

Bayangkan tiket penitipan mantel. Kamu menyerahkan mantelmu (masuk) satu kali; petugas memberimu tiket (cookie-nya); setiap interaksi berikutnya, kamu cukup menunjukkan tiketnya. Buku besar petugas — daftar yang mencocokkan nomor tiket dengan mantel — hidup di sisi server. Entri buku besar itu adalah **<mark>sesi</mark>** (session): ingatan server tentang siapa kamu, apa isi keranjangmu, dan apa yang boleh kamu lakukan, semua diarsipkan di bawah nilai yang tampak acak pada tiketmu.

Tiga konsekuensi mengikuti, dan masing-masing menjadi bab nanti di Library ini:

1. **Siapa pun yang menunjukkan tiket diperlakukan sebagai pemiliknya.** Server tidak bisa melihat wajahmu; ia melihat tiketnya. Jadi nilai cookie itu, pada praktiknya, *adalah* identitas masukmu selama ia berlaku — itulah sebabnya mencuri cookie adalah serangan nyata dan mengapa nilainya adalah rangkaian acak yang panjang dan bukan sesuatu yang bisa ditebak seperti nama penggunamu.
2. **Cetakan kecil pada tiket itu penting.** Kata-kata tambahan setelah nilai pada `Set-Cookie` adalah instruksi kepada browser tentang penanganannya: `HttpOnly` berarti "skrip di halaman tidak boleh membaca catatan ini" (sehingga skrip jahat tidak bisa mencurinya), `Secure` berarti "kirim ini hanya lewat koneksi terenkripsi," dan `SameSite` membatasi kapan catatan itu dilampirkan pada permintaan yang datang dari situs lain. Bendera-bendera kecil ini adalah keputusan keamanan yang memikul beban, ditetapkan (atau dilupakan) oleh siapa pun yang menulis situs itu.
3. **Sesi berakhir karena keputusan, bukan karena fisika.** Keluar (logout) memberitahu server untuk merobek entri buku besarnya. Jika ia tidak melakukannya — jika tiketnya tetap bekerja setelah "keluar", atau bekerja selamanya — jendela penyalahgunaan tetap terbuka. Masa hidup sesi adalah kebijakan, ditulis dalam kode, dan kebijakan yang ditulis dengan ceroboh gagal secara diam-diam.

> [!TIP]
> Tidak semua cookie adalah tiket sesi. Situs juga memakainya untuk mengingat preferensi dan, yang terkenal buruk, untuk melacak kunjunganmu demi iklan. Mekanismenya identik; tujuannya berbeda. Yang penting di sini adalah mekanismenya: *browser secara otomatis melampirkan catatan tersimpan pada permintaan, tanpa bertanya kepadamu setiap kali.* Keterbukaan membantu itu adalah mesin web yang sudah-login — dan, ketika permintaan bisa dipicu oleh situs lain, sebuah bahaya yang diperiksa bab-bab berikutnya dengan saksama.

```diff
- HTTP mengingatmu antar permintaan
+ HTTP itu stateless dan melupakan segalanya — cookie dan sesi di sisi server memalsukan ingatannya
```

## Mengapa dibangun seperti ini: tiga era dalam lima menit

> **Ide besar:** Setiap lapisan dalam perjalanan adalah bekas luka dari web yang melampaui bentuk sebelumnya — dokumen, lalu aplikasi, lalu skala.

Perjalanan di atas bisa tampak direkayasa berlebihan. Mengapa tidak satu komputer yang menyimpan halaman jadi? Karena web melampaui gambaran itu tiga kali, dan setiap lapisan dalam perjalanan adalah bekas luka dari satu pelampauan:

**Era dokumen.** Web paling awal benar-benar adalah halaman jadi: berkas di sebuah komputer, diambil dan ditampilkan. Mesin era itu — alamat, HTTP, browser — dirancang untuk dokumen publik di antara akademisi yang saling memercayai. Hampir setiap asumsi dari era ini yang bertahan (permintaan dipercayai begitu saja, identitas sebagai pikiran belakangan, direktori yang menjawab dalam teks polos) adalah asumsi yang harus dipasangi pertahanan belakangan oleh web modern.

**Era aplikasi.** Toko, bank, dan jejaring sosial mengubah halaman menjadi program: konten yang dihasilkan per pengunjung, dari basis data, di balik login. Era ini menambahkan server aplikasi, basis data sebagai pusat nilai, tiket sesi — dan penemuan bahwa sebuah permintaan bukanlah pesanan dokumen melainkan *instruksi yang boleh dirumuskan oleh orang asing*, yang merupakan benih sebagian besar kerentanan aplikasi.

**Era skala.** Layanan populer mulai menerima lebih banyak permintaan daripada yang bisa dilayani satu mesin mana pun, atau satu benua mana pun. Era ini menambahkan CDN, penyeimbang beban, dan armada server aplikasi yang identik — dan bersama mereka, modus kegagalan halus berupa *mesin-mesin yang tidak sepakat* tentang sebuah permintaan, karena kini beberapa program menangani setiap permintaan di tempat yang dulu ditangani satu program.

Pegang sejarah ini dan tumpukan modern berhenti tampak sewenang-wenang: setiap lompatan ada karena bentuk sebelumnya runtuh di bawah beban nyata, dan masalah keamanan setiap lompatan adalah harga dari perbaikannya. Cabang web Library ini, sebagian besar, adalah tur tabrakan asumsi ketiga era ini.

## Caching: ingatan web untuk hal-hal yang tidak berubah

> **Ide besar:** Cache adalah ingatan, dan setiap ingatan memunculkan pertanyaan: untuk siapa ini diingat?

Satu mekanisme lagi layak mendapat tempat dalam gambaran inti, karena ia menjelaskan kecepatan web sekaligus satu keluarga kesalahannya yang mengejutkan. Mengambil itu mahal — dalam waktu, dalam jarak, dalam beban pada mesin toko — jadi web mengingat jawaban di mana pun ia bisa. Ini adalah **<mark>caching</mark>**, dan kamu sudah menemui tiga rumahnya tanpa kata itu ditekankan:

- **Browsermu** menyimpan salinan bahan yang sudah diambilnya — gambar, skrip, gaya — dan memakainya lagi pada kunjunganmu berikutnya alih-alih meminta lagi.
- **Tepi CDN** menyimpan salinan di dekat seluruh kota pengunjung, menjawab dari lingkungan sekitar alih-alih dari asal.
- **Perantara dan server itu sendiri** bisa menyimpan salinan seluruh respons untuk permintaan identik yang berulang.

Apa yang memutuskan apakah salinan boleh disimpan, dan berapa lama, dan ditunjukkan kepada siapa? Kebanyakan header `Cache-Control` pada respons, yang ditulis oleh situs. "Foto produk ini boleh disimpan sehari, oleh siapa pun" adalah instruksi yang masuk akal. "Halaman akun pelanggan ini boleh disimpan dan dipakai ulang" akan menjadi bencana — pengunjung berikutnya bisa diserahkan halaman *milikmu* dari cache — jadi respons personal ditandai `private` atau `no-store`, dan penandaan itu, sekali lagi, adalah kebijakan yang ditulis manusia yang dipercayai perangkat lunak.

> [!IMPORTANT]
> Prinsip yang dibawa ke depan: **cache adalah ingatan, dan setiap ingatan memunculkan pertanyaan "untuk siapa ini diingat?"** Ketika jawaban pertanyaan itu diterapkan dengan ceroboh — respons privat disimpan dalam ingatan bersama, ingatan bersama dikunci terlalu longgar pada alamatnya — data satu orang bisa disajikan kepada orang lain tanpa ada mesin yang "rusak" dalam pengertian konvensional. Mesin-mesin itu melakukan persis apa yang diperintahkan kepada mereka. Perintahnyalah yang salah.

## Amplop terkunci: HTTPS dan TLS

> **Ide besar:** Enkripsi menjawab apakah siapa pun di tengah dapat membaca atau mengubah percakapan — tidak pernah apakah kamu harus memercayai pihak di ujung sana.

HTTP polos ditulis di kartu pos. Setiap mesin yang membantu membawa permintaanmu — dan jumlahnya banyak, seperti ditunjukkan bagian berikutnya — bisa membacanya, dan pembawa yang cukup tepat posisinya bisa mengubahnya. Itu bisa ditoleransi untuk web berisi dokumen publik. Itu tidak bisa ditoleransi untuk web berisi kata sandi dan pembayaran, jadi web menumbuhkan amplop terkunci: **<mark>HTTPS</mark>**, yang hanyalah HTTP yang dibawa di dalam lapisan pelindung bernama **TLS** (Transport Layer Security).

### Apa yang sebenarnya dicapai handshake

Ketika browsermu terhubung ke alamat `https`, sebelum data halaman apa pun bergerak, kedua ujung melakukan upacara pembukaan TLS. Dalam kata-kata sederhana, ia mencapai tiga hal:

1. **Perkenalan dengan bukti.** Server menyajikan **<mark>sertifikat</mark>** — dokumen identitas digital yang menyatakan "kunci ini milik `www.example-shop.com`," ditandatangani oleh **otoritas sertifikat** (certificate authority), satu dari sekumpulan organisasi yang dikonfigurasi untuk dipercayai browsermu sebagai pemeriksa identitas. Browsermu memverifikasi tanda tangannya dan memeriksa bahwa nama pada dokumen cocok dengan situs yang kamu minta. Jika dokumennya gagal, kamu mendapat halaman peringatan browser yang terkenal itu — yang merupakan sistem yang *bekerja*, dan tidak boleh diklik lewati dengan santai.
2. **Menyepakati rahasia bersama di depan umum.** Melalui pertukaran matematis (rinciannya secara jujur berada di luar bab ini, dan tidak ada hal berikutnya yang bergantung padanya), browser dan server berakhir memegang kunci rahasia yang sama, padahal semua yang mereka katakan satu sama lain selama pertukaran bisa didengar. Rasanya seperti trik sulap; ini adalah matematika yang teruji baik, dan inilah alasan sisa percakapan bisa bersifat privat.
3. **Menyegel percakapan.** Sejak itu, semuanya — permintaan, cookie yang menumpang di dalamnya, halaman yang kembali — dienkripsi dengan rahasia itu: diacak sehingga pembawa di tengah hanya melihat derau, dan disegel sehingga pengubahan isi dalam perjalanan bisa dideteksi dan menyebabkan koneksi gagal alih-alih diam-diam mengantarkan data yang diubah.

Kamu bisa memeriksa sertifikat nyata dari mesinmu sendiri, terhadap situs yang sedang kamu kunjungi, dengan:

```bash
openssl s_client -connect example.com:443 -servername example.com
```

Keluaran menunjukkan sertifikat yang disajikan server — untuk siapa ia diterbitkan, siapa yang menerbitkannya, dan tanggal-tanggal masa berlakunya — diikuti rincian koneksi terenkripsi yang dibangun. (Tekan <kbd>Ctrl</kbd>+<kbd>C</kbd> untuk keluar.) Tidak ada yang diubah; ini adalah upacara pembukaan yang sama yang dilakukan browsermu, dengan tirai terbuka.

### Handshake, diperlambat

Karena upacara ini tak terlihat dalam pemakaian sehari-hari, ia layak diceritakan sekali dengan kecepatan berjalan. Browsermu baru saja membuka koneksi TCP ke port 443 dan kini berkata, secara efektif:

1. **"Halo — ini yang bisa kubicarakan."** Browser mencantumkan versi TLS dan metode enkripsi yang didukungnya, dan menyertakan angka acak serta nama situs yang diinginkannya (nama disertakan agar mesin yang menampung banyak situs tahu sertifikat mana yang disajikan — ini juga bagian yang bisa dilihat pengamat, itulah sebabnya *situs mana* yang kamu kunjungi tidak disembunyikan oleh TLS).
2. **"Halo — kita akan berbicara dengan ini."** Server memilih dari daftar browser, mengirim angka acaknya sendiri, dan menyajikan sertifikatnya: dokumen identitas dari bagian sebelumnya.
3. **Browser memeriksa dokumennya.** Apakah tanda tangannya asli, dari otoritas yang dipercayainya? Apakah namanya cocok? Apakah dokumennya dalam tanggal berlakunya? Kegagalan apa pun di sini menghentikan segalanya dan menghasilkan halaman peringatan — ini adalah satu-satunya momen di mana sistem meminta manusia untuk menilai, itulah sebabnya penyerang bekerja sangat keras melatih manusia untuk mengklik melewatinya.
4. **Kedua pihak menurunkan rahasia yang sama.** Memakai bahan yang dipertukarkan dan matematika yang disebutkan tadi, setiap pihak secara mandiri menghitung kunci sesi yang identik. Kuncinya sendiri tidak pernah melintasi kawat.
5. **Percakapan tersegel dimulai.** Permintaan HTTP — surat dari bagian-bagian sebelumnya — kini ditulis *di dalam* amplop. Dari luar, koneksinya adalah aliran buram; dari dalam, ia persis HTTP polos yang sudah kamu pelajari. Pelapisan itu layak direnungkan: HTTPS tidak menggantikan HTTP. Ia *membungkusnya*, itulah sebabnya semua hal lain di bab ini tetap benar di bawah gembok itu.

### Apa yang dilindungi TLS — dan apa yang tidak

Presisi di sini mencegah kebingungan bertahun-tahun, jadi mari kita tepat.

**<mark>TLS</mark> melindungi percakapan dalam perjalanan.** Pengamat jaringan di antara kamu dan situs tidak bisa membaca kata sandimu saat ia berjalan, tidak bisa membaca halaman yang kamu terima, dan tidak bisa menulis ulangnya tanpa terdeteksi. Ia juga memberimu kepastian yang wajar bahwa mesin yang kamu capai memegang sertifikat untuk nama yang kamu ketik — bahwa kamu berbicara dengan *seorang* pemegang dokumen nama itu, bukan dengan penyusup acak di jalur.

**TLS tidak membuat situs itu sendiri bisa dipercaya.** Situs penipuan bisa memperoleh sertifikat yang sepenuhnya sah untuk namanya sendiri — sertifikat membuktikan kendali atas sebuah nama, bukan kejujuran — itulah sebabnya ikon gembok berarti "percakapan ini privat," tidak pernah "situs ini aman." TLS juga tidak melindungi data *sebelum* dikirim atau *setelah* tiba: halaman jahat diantarkan ke browsermu dengan enkripsi setia yang sama seperti halaman baik, dan informasi yang kamu ketik ke sebuah halaman bisa dikirim oleh kode halaman itu ke mana pun penulisnya kehendaki — lewat koneksi terenkripsi yang sepenuhnya sah. Ia tidak menyembunyikan *situs mana* yang kamu kunjungi dari pengamat jaringan (namanya diungkapkan selama penyiapan, dan alamat yang kamu hubungi terlihat secara desain), walau ia menyembunyikan halaman mana di situs itu yang kamu baca dan apa yang kamu lakukan di sana. Dan ia tidak melakukan apa pun terhadap perilaku server itu sendiri: toko di ujung sana tetap menerima rincianmu dalam bentuk polos, karena memang harus, agar bisa melayanimu. Apa yang dilakukannya dengan rincian itu adalah urusan kodenya dan karakternya, bukan urusan TLS.

> [!WARNING]
> Pegang bentuk ini: **enkripsi menjawab "bisakah siapa pun di tengah membaca atau mengubah ini?" Ia tidak pernah menjawab "haruskah aku memercayai pihak di ujung sana?"** Mencampuradukkan dua pertanyaan itu adalah salah satu kesalahan pemula yang paling umum, dan yang menguntungkan bagi para penipu.

```mermaid
flowchart TD
    A["Perangkat dan browsermu"]
    B["DNS"]
    C["Tepi CDN"]
    D["Pintu depan: reverse proxy dan penyeimbang beban"]
    E["Server aplikasi"]
    F["Basis data"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## Satu permintaan, dari ujung ke ujung: perjalanan lengkap

> **Ide besar:** Seluruh bangunan bekerja karena setiap kepercayaan biasanya beralasan — keamanan adalah apa yang terjadi di jahitan tempat ia tidak beralasan.

Waktunya merakit semuanya. Kamu berada di ponselmu, di Wi-Fi rumahmu, dan kamu mengetuk tautan ke `https://www.example-shop.com/products/shoes?colour=red`. Berikut perjalanannya, lompatan demi lompatan. (Tokonya rekaan; perjalanannya adalah perjalanan standar.)

**Lompatan 0 — perangkat dan browsermu.** Browser membaca URL: skema `https`, host `www.example-shop.com`, port 443 menurut kebiasaan, path `/products/shoes`, query `colour=red`. Ia memeriksa ingatannya untuk jawaban DNS terbaru dan cookie tersimpan untuk toko ini. Misalkan ia menemukan cookie-nya — kamu masih masuk sejak kemarin.

**Lompatan 1 — DNS.** Tidak ada jawaban segar yang tersimpan, jadi ponselmu bertanya kepada resolvernya. Resolver berjalan menyusuri rantai direktori yang digambarkan tadi dan mengembalikan alamat IP — misalnya `203.0.113.40` — dengan TTL lima menit. Catatan: alamat ini mungkin bukan komputer toko itu. Baca terus.

**Lompatan 2 — jaringan rumahmu dan penyedia.** Ponselmu menyerahkan paket ke routermu, yang menyerahkannya ke jaringan penyedia internetmu, yang menyerahkannya terus melintasi jaringan lain, masing-masing memilih lompatan berikutnya berdasarkan alamat tujuan, seperti kantor sortir pos meneruskan surat berdasarkan kode posnya tanpa peduli isinya. Di bawah HTTP polos para pembawa ini bisa membaca segalanya; karena ini HTTPS, begitu percakapan tersegel dimulai mereka melihat aliran terenkripsi ke sebuah alamat, dan tidak lebih dari itu.

**Lompatan 3 — tepi CDN.** Alamat yang diberikan DNS adalah milik **<mark>CDN</mark>** — content delivery network (jaringan pengantaran konten), perusahaan yang bisnisnya menyimpan salinan konten situs populer di banyak kota, sehingga permintaanmu mendarat di mesin yang secara fisik dekat denganmu alih-alih melintasi samudra. **Server tepi** (edge server) CDN menerima koneksimu dan melakukan upacara TLS dengan browsermu — ia memegang sertifikat untuk nama toko itu, karena toko mengizinkannya. Jika hal yang kamu minta adalah bahan statis (foto produk, berkas gaya), server tepi bisa menjawab dari salinannya sendiri di tempat, dan perjalanan berakhir lebih awal. Tetapi kamu meminta halaman yang bergantung pada *kamu* — loginmu, mata uangmu, stok hari ini — jadi tepi meneruskan permintaan itu.

**Lompatan 4 — pintu depan: reverse proxy dan penyeimbang beban.** Permintaan tiba di infrastruktur toko itu sendiri dan disambut oleh **<mark>reverse proxy</mark>**. Proxy hanyalah perantara yang meneruskan pesan; reverse proxy berdiri di depan server-server, menerima semua permintaan masuk atas nama mereka. Berpasangan erat dengannya — sering kali program yang sama memakai kedua topi — adalah **<mark>penyeimbang beban</mark>** (load balancer), yang memilih server aplikasi toko yang mana dari sekian banyak yang identik akan menangani permintaan ini, menyebarkan pekerjaan agar tidak ada satu mesin yang tenggelam. Pintu depan juga bisa memeriksa ulang permintaan terhadap aturan keamanan, menambahkan header yang mencatat dari mana permintaan berasal, dan membuang header yang tidak dipercayainya. Mesin-mesin dalam toko tidak pernah kamu alamatkan secara langsung; penjaga gerbang ini adalah satu-satunya wajah publik.

**Lompatan 5 — server aplikasi.** Kini permintaan mencapai program yang *adalah* toko itu: **server aplikasi** (application server). Ia membaca cookie-mu, memeriksa buku besar sesi, dan kini tahu permintaan ini milik pelanggan yang sudah masuk. Ia menerapkan aturan toko — logika bisnisnya: "sepatu, disaring ke warna merah, dihargai dalam mata uang pelanggan ini, menyembunyikan apa pun yang kehabisan stok di wilayah mereka." Untuk menerapkan aturan itu ia membutuhkan fakta, jadi ia beralih ke lompatan terakhir.

**Lompatan 6 — basis data.** **Basis data** (database) adalah simpanan fakta toko yang terorganisasi: produk, harga, jumlah stok, catatan pelanggan, pesanan. Aplikasi bertanya kepadanya dengan pertanyaan presisi dalam bahasa basis data (umumnya SQL), seperti, secara efektif, "berikan nama, harga, dan stok untuk setiap sepatu yang warnanya merah." Basis data menjawab dengan baris-baris fakta — bukan halaman, hanya bahan mentah.

**Perjalanan pulang.** Aplikasi menenun fakta-fakta itu menjadi halaman (atau menjadi data terstruktur yang akan dirender oleh kode halaman), dan respons menelusuri kembali rantainya: aplikasi → pintu depan → tepi CDN (yang bisa menyimpan salinan apa pun yang bisa di-cache) → para penyedia → routermu → ponselmu. Browsermu membaca HTML, menemukan ia membutuhkan dua puluh bahan lagi — gambar, gaya, skrip — dan mengeluarkan dua puluh permintaan lagi, kebanyakan dijawab cepat oleh CDN terdekat. Ia menjalankan skripnya, menata halaman, dan melukis sepatu di layarmu. Waktu berlalu, pada koneksi yang baik: sekitar satu detik, yang pengalaman sadarmu darinya hanyalah satu ketukan dan satu halaman.

> [!IMPORTANT]
> Baca perjalanan itu sekali lagi dan hitung hubungan kepercayaannya. Browsermu memercayai jawaban DNS. Ia memercayai tanda tangan otoritas sertifikat. CDN dipercayai dengan isi percakapan tersegelmu — karena ia mengakhiri enkripsinya, ia *bisa* membaca permintaan itu, secara desain dan atas pilihan toko. Pintu depan dipercayai meneruskan header dengan jujur. Aplikasi memercayai cookie berarti "ini pelanggannya." Basis data memercayai aplikasi hanya mengajukan pertanyaan yang boleh diajukan. Seluruh bangunan bekerja karena setiap kepercayaan *biasanya* beralasan. Keamanan adalah apa yang terjadi di jahitan tempat ia tidak beralasan.

## Di mana permukaan serangan hidup, lompatan demi lompatan

> **Ide besar:** Hampir setiap kerentanan web adalah kasus satu mesin memercayai sesuatu yang seharusnya ia periksa.

**<mark>Permukaan serangan</mark>** (attack surface) adalah istilah yang layak didefinisikan secara sederhana: keseluruhan tempat di mana orang luar bisa berinteraksi dengan sebuah sistem — dan karenanya keseluruhan tempat di mana interaksi bisa disalahgunakan. Setiap lompatan di atas menyumbang sebagian. Bagian ini adalah peta, bukan manual: ia menamai *di mana* masalah hidup dan *mengapa*, sehingga ketika bab-bab berikutnya mengajarkan teknik tertentu, kamu bisa menempatkan masing-masing pada perjalanan ini.

- **Di browser.** Ia menjalankan kode situs dan menyimpan cookie serta kata sandi tersimpanmu. Serangan di sini bertujuan membuat kode *mereka* berjalan di browser *milikmu* di bawah identitas situs tepercaya, atau mencuri catatan yang disimpan browsermu. Aturan pemisahan browser antar situs adalah tembok yang coba dilintasi serangan-serangan ini.
- **Di DNS.** Direktori bisa dibohongi, dan jawabannya dipercayai. Racuni jawabannya dan korban tiba di mesin penyerang sementara layar mereka menunjukkan nama yang benar — serangan aplikasi kontak dari tadi. DNS juga merupakan sumber pengintaian: catatan publiknya mengungkapkan banyak hal tentang bagaimana sistem sebuah organisasi diatur.
- **Di kawat.** Apa pun yang tidak terenkripsi bisa dibaca dan diubah oleh pembawa. Enkripsi kini umum, tetapi jahitannya tetap menarik: momen sebelum enkripsi dimulai, situs atau layanan yang masih menawarkan versi polos, dan tekanan pada pengguna untuk mengklik melewati peringatan sertifikat.
- **Di CDN dan pintu depan.** Mesin-mesin ini adalah perantara tepercaya, jadi konfigurasinya *adalah* kebijakan keamanan: permintaan mana yang mereka teruskan, header mana yang mereka percayai, apa yang mereka cache dan untuk siapa. Kesalahan caching bisa menyajikan halaman privat satu pelanggan kepada pelanggan lain; header yang dipercayai terlalu mudah bisa membiarkan peminta berbohong tentang siapa dirinya. Pintu depan juga tempat perbedaan antara "alamat yang kamu hubungi" dan "situs yang kamu minta" (ingat header `Host`) bisa dieksploitasi ketika penjaga gerbang kurang hati-hati daripada mesin-mesin di belakangnya.
- **Di aplikasi.** Ini permukaan terkaya, karena di sinilah *makna* hidup. Aplikasi menafsirkan semua yang ada di permintaan — path, query, header, cookie, body — dan setiap penafsiran adalah keputusan yang bisa salah. Jika data yang diberikan pengguna ditenun ke dalam pertanyaan basis data dengan ceroboh, pertanyaan itu sendiri bisa ditulis ulang oleh penanyanya. Jika aplikasi memeriksa *identitas* tetapi lupa memeriksa *izin* untuk item tertentu, pelanggan bisa membaca pesanan satu sama lain dengan mengubah angka di alamat. Jika ia memercayai browser untuk menegakkan aturan ("tombolnya disembunyikan, jadi tindakannya mustahil"), siapa pun bisa mengirim permintaan itu dengan tangan dan melewati tombolnya sama sekali. Bab-bab berikutnya membahas ini satu per satu.
- **Di lapisan sesi.** Tiket penitipan adalah instrumen pembawa: kepemilikan adalah bukti. Tiket yang bisa ditebak, yang tidak pernah kedaluwarsa, yang bisa dibaca skrip halaman, atau yang tetap bekerja setelah logout masing-masing adalah kegagalan berbeda dengan konsekuensi yang sama — orang lain menjadi kamu, sejauh yang bisa diketahui toko.
- **Di basis data.** Simpanan fakta adalah hadiah di balik sebagian besar serangan web: catatan pelanggan, data kata sandi, riwayat pembayaran. Ia biasanya dicapai *melalui* aplikasi — dengan membuat aplikasi mengajukan pertanyaan yang tidak pernah dimaksudkan penulisnya — itulah sebabnya pembangunan pertanyaan oleh aplikasi sangat dijaga, dan sangat dipelajari.
- **Di antara lompatan-lompatan.** Sebagian masalah paling halus hidup dalam *ketidaksepakatan antar mesin*: pintu depan dan aplikasi mengurai permintaan yang sama dengan sedikit berbeda, sehingga permintaan yang dinilai pintu depan tidak berbahaya dipahami aplikasi sebagai sesuatu yang sama sekali lain. Kapan pun dua program harus sepakat tentang persis di mana sebuah permintaan dimulai dan berakhir, atau apa arti sebuah header, celah di antara penafsiran mereka adalah tempat penyerang bisa berdiri.

Perjalanan yang sama, dilihat sebagai tabel kepercayaan. Baca setiap baris sebagai: *pihak ini bisa melihat sebanyak ini, dan sistem hanya bekerja jika mereka berperilaku sebagaimana dipercayai dengan hal itu.*

| Lompatan | Biasanya dijalankan oleh | Apa yang bisa dilihatnya | Apa yang harus dipercayai darinya |
|-----|------------------|-----------------|-----------------------------|
| Browsermu | Kamu (perangkat lunak dari pembuat browser) | Semuanya: permintaanmu, cookie, halaman yang terakit | Menjalankan kode situs tanpa membiarkannya lepas dari batasnya; memisahkan catatan antar situs |
| Resolver DNS | Penyediamu, atau layanan resolver publik | Nama apa saja yang kamu cari, dan kapan | Menjawab dengan jujur; tidak diam-diam menyimpan atau menjual daftarnya |
| Pembawa di antaranya | Penyedia dan operator tulang punggung | Di bawah HTTPS: alamat, waktu, ukuran — bukan isi | Meneruskan paket tanpa pengubahan |
| Tepi CDN | Perusahaan CDN, diizinkan oleh situs | Permintaan dan respons lengkap — ia mengakhiri enkripsinya | Menangani isi setiap pelanggan dengan setia; memisahkan data antar penyewa |
| Reverse proxy / penyeimbang beban | Situs itu, atau penyedia hostingnya | Permintaan lengkap, ditambah header internal yang ditambahkannya | Meneruskan permintaan dengan setia; tidak memercayai header internal palsu dari luar |
| Server aplikasi | Tim situs itu sendiri | Segala hal tentang interaksimu, dalam bentuk polos | Memeriksa identitas *dan* izin; membangun pertanyaan basis data dengan aman |
| Basis data | Situs itu, atau penyedia basis data | Fakta tersimpan dari seluruh layanan | Hanya menjawab pertanyaan aplikasi; menjaga simpanannya sendiri tertutup dari jaringan |

Perhatikan pola di semua ini: **hampir setiap kerentanan web adalah kasus satu mesin memercayai sesuatu yang seharusnya ia periksa** — sebuah header, sebuah cookie, sepotong alamat, isi formulir — karena memeriksa segalanya, setiap kali, itu melelahkan, dan kode ditulis oleh orang yang terburu-buru. Kerajinan pembela adalah memutuskan apa yang tidak boleh dipercayai tanpa verifikasi. Kerajinan penguji adalah menemukan tempat di mana keputusan itu dilewati.

## Kesalahpahaman yang dipensiunkan bab ini

> **Ide besar:** Gembok berarti percakapannya privat — tidak pernah berarti situs di ujung sana aman.

Mengajar sebagian adalah membuang gambaran yang salah. Berikut yang paling ingin disingkirkan bab ini, masing-masing digantikan oleh gambaran yang seharusnya kini kamu pegang:

- **"Gembok berarti situs aman."** Tidak — gembok berarti *percakapannya* privat dan ujung sana memegang sertifikat untuk nama yang kamu ketik. Situs penipuan juga memegang sertifikat.
- **"Menghapus cookie membuatku keluar di mana-mana dan menghapusku."** Menghapus cookie membuang tiket penitipanmu, jadi situs berhenti mengenali browsermu. Entri buku besar dan catatan server tetap persis di tempatnya.
- **"Situs web mengirimi aku halaman ini."** Browsermu *membangun* halaman itu, dari potongan yang dikirim banyak pihak, sambil menjalankan kode dalam prosesnya. "Situs web" adalah pemeran, bukan seseorang.
- **"404 berarti situsnya rusak / aku diretas."** 404 adalah server yang dengan sopan melaporkan bahwa hal spesifik yang diminta tidak ada di alamat itu — paling sering tautan yang salah ketik atau kedaluwarsa.
- **"Permintaanku langsung pergi ke perusahaan."** Ia melewati resolver, para pembawa, biasanya CDN, dan pintu depan sebelum mencapai apa pun yang ditulis perusahaan, dan jawabannya sering disajikan oleh cache dan tidak pernah mencapai perusahaan sama sekali.
- **"Mode penyamaran membuatku anonim."** Mode penjelajahan privat terutama menghentikan browser menyimpan catatan lokal setelah kamu menutupnya. Jaringan, situs, dan buku besar mereka melihatmu persis seperti sebelumnya.
- **"Port dan alamat adalah identitas."** Alamat IP mengidentifikasi titik koneksi pada satu momen — sering dibagi oleh rumah tangga, kantor, atau ribuan pelanggan sebuah operator — bukan seseorang. Nomor port adalah klaim tentang sebuah layanan, bukan buktinya.

```diff
- "Gembok berarti situs aman."
+ Gembok berarti percakapannya privat dan ujung sana memegang sertifikat untuk nama yang kamu ketik
```

## Bab ini dalam satu halaman

> **Ide besar:** URL adalah seperangkat instruksi, DNS menerjemahkan namanya, HTTP membawa suratnya, cookie memalsukan ingatannya, dan TLS menyegel amplopnya.

Jika kamu tidak mengingat apa pun lagi, ingatlah urutan ini dan kalimat-kalimat ini:

- **URL** adalah seperangkat instruksi: aturan, host, pintu, path, dan data tambahan.
- **DNS** menerjemahkan nama host menjadi alamat IP, melalui rantai direktori yang jawabannya dipercayai dan di-cache.
- **TCP** menyediakan percakapan yang andal dan berurutan di atas paket yang tidak andal; **UDP** menukar keandalan dengan kecepatan; **port** memutuskan program mana pada sebuah mesin yang menerima setiap paket.
- **HTTP** adalah format surat yang ketat: permintaan (metode, path, header, mungkin body) dijawab oleh respons (kode status, header, body). Ia **stateless** — ia lupa.
- **Cookie** adalah catatan yang memalsukan ingatan; entri buku besar yang cocok di server adalah **sesi**; memiliki catatan itu diperlakukan sebagai menjadi pemiliknya.
- **HTTPS** adalah HTTP di dalam **TLS**: sertifikat membuktikan kendali atas sebuah nama, enkripsi menjaga pembawa agar tidak membaca atau mengubah percakapan — dan semua itu tidak membuat ujung sana jujur.
- Permintaan nyata melewati **CDN**, **reverse proxy / penyeimbang beban**, **server aplikasi**, dan **basis data**, masing-masing memercayai sesuatu yang dikatakan yang sebelumnya.
- **Permukaan serangan** adalah jumlah dari titik-titik kepercayaan itu. Hampir setiap kerentanan web adalah mesin yang memercayai sesuatu yang seharusnya ia periksa.
- Dan browser bukanlah jendela melainkan kantor: ia mengambil, menyimpan, menjaga, dan *menjalankan program* — itulah sebabnya ia berada di pusat begitu banyak pekerjaan keamanan.

## Apa yang dibuka bab ini

> **Ide besar:** Untuk setiap perilaku web yang kamu temui mulai sekarang, tanyakan: lompatan mana, mesin mana, memercayai apa?

Kini kamu memegang peta tempat seluruh cabang web Library ini digambar. Ketika bab berikutnya berkata "server memercayai header `Host`," kamu tahu mesin mana itu, di mana ia duduk, dan apa itu header. Ketika sebuah teknik melibatkan cookie, kamu tahu siapa yang menulisnya, siapa yang membawanya, dan mengapa memilikinya begitu berkuasa. Ketika sebuah bab membahas ruang antara pintu depan dan aplikasi, kamu pernah berdiri di ruang itu.

Secara konkret, bab ini membuka:

- **Cabang web Library ini**, yang menelusuri lapisan aplikasi secara mendalam — bagaimana browser menegakkan pemisahan antar situs, bagaimana server membangun halaman dan pertanyaan, dan bagaimana setiap kelas kesalahan aplikasi muncul dari mekanika yang baru saja kamu pelajari.
- **Skill-skill web** di [`Arsenal/web/`](../Arsenal/web/), yang mengasumsikan bab ini di seluruh isinya: mereka berbicara tentang permintaan, header, cookie, sesi, dan kode status tanpa berhenti mendefinisikannya, karena kini kamu tahu.
- Kebiasaan yang tahan lama: untuk perilaku web, klaim, atau bug apa pun yang kamu temui mulai sekarang, tanyakan *lompatan mana, mesin mana, memercayai apa?* Satu pertanyaan itu, diterapkan dengan sabar, adalah sebagian besar tujuan bab ini.

Bab batang berikutnya, [Jaringan, Sistem, dan Identitas](02-foundations-networks-systems-and-identity.id.md), turun satu tingkat dan naik satu tingkat pada saat yang sama: turun ke bagaimana jaringan dan sistem operasi disusun, dan naik ke bagaimana identitas manusia direpresentasikan dalam mesin — dua fondasi yang sengaja dipakai bab ini tanpa dijelaskan.

## Mendalami lebih jauh

> **Ide besar:** Model intinya bertahan di setiap versi yang lebih baru: permintaan dan respons, header dan body, kepercayaan di setiap lompatan.

Bagian-bagian di atas adalah inti yang lengkap; tidak ada hal berikutnya di Library yang mensyaratkan lebih dari itu. Bagian ini untuk pembaca yang menginginkan lapisan presisi berikutnya pada beberapa titik yang sengaja dilicinkan inti di atas.

**Versi-versi HTTP.** Surat-surat di atas dilabeli HTTP/1.1, versi teks protokol yang berumur panjang, karena ialah yang bisa kamu baca dengan matamu sendiri dalam keluaran `curl`. Dua penerusnya dipakai luas. HTTP/2 mempertahankan makna yang sama — metode, header, kode status — tetapi mengemas surat-surat itu dalam format biner yang ringkas dan bisa membawa banyak pertukaran sekaligus dalam satu koneksi, yang mengubah kinerja tetapi bukan model mentalnya. HTTP/3 melangkah lebih jauh dan mengganti transportasi di bawahnya: ia berjalan di atas UDP, memakai protokol bernama QUIC yang membangun kembali keandalan ala TCP di atasnya, dengan TLS terpasang. Untuk berpikir keamanan, model di bab ini bertahan pada keduanya: permintaan dan respons, header dan body, kepercayaan di setiap lompatan. Yang diubah versi-versi lebih baru adalah *penguraian dan pembingkaian* — persis bagaimana byte dibagi menjadi pesan — dan kamu akan menemuinya lagi di mana pun dua mesin harus sepakat tentang pembagian itu.

**Bagaimana browser merakit halaman.** HTML yang dikembalikan server adalah kerangka: teks dan rujukan ke sumber daya lain. Browser mengurainya menjadi model halaman yang hidup (DOM, Document Object Model), mengambil stylesheet dan menerapkan aturannya untuk memutuskan tampilan, mengambil skrip dan menjalankannya — dan skrip bisa menulis ulang model itu saat berjalan, itulah sebabnya halaman modern lebih tepat dipikirkan sebagai *program yang menghasilkan halaman* daripada sebagai dokumen. Ini juga sebabnya browser membutuhkan aturan penjagaannya: **kebijakan same-origin** adalah hukum pemisahan inti browser, yang secara kasar menyatakan bahwa kode dari satu situs tidak boleh membaca isi halaman situs lain di dalam browsermu. Sebuah *asal* (origin) adalah kombinasi skema, host, dan port dari anatomi URL di atas — kini kamu bisa melihat mengapa anatomi itu penting.

**Sertifikat, lebih presisi.** Sertifikat mengikat kunci publik pada sebuah nama, ditandatangani oleh otoritas sertifikat (CA). Browser dan sistem operasi dikirim dengan daftar CA tepercaya. Sertifikat juga dicatat secara publik, secara desain, dalam log *Certificate Transparency*, sehingga sertifikat yang diterbitkan untuk sebuah nama tanpa sepengetahuan pemiliknya bisa ditemukan. Ketika sertifikat sebuah situs salah terbit atau kuncinya dicuri, sistem bergantung pada *pencabutan* (revocation) — CA menyatakan sertifikat itu batal — yang diperiksa browser dengan ketegasan yang bervariasi. Rantai dari kepercayaanmu pada sebuah daftar, ke pemeriksaan CA, ke penjagaan kunci oleh server adalah rantai kepercayaan lain persis sejenis yang dilatih bab ini untuk kamu perhatikan.

**Siapa pemilik apa, lompatan demi lompatan.** Pemula sering membayangkan "situs web" sebagai satu komputer milik satu perusahaan. Dalam perjalanan di atas, layanan DNS, CDN, mesin hosting, dan perangkat lunak toko itu sendiri bisa dimiliki empat organisasi berbeda di empat yurisdiksi, masing-masing dengan stafnya sendiri, kualitas keamanannya sendiri, dan kewajiban hukumnya sendiri. Ketika laporan berita berkata sebuah situs "dibobol," pertanyaan jujur berikutnya adalah *pemilik lompatan mana yang gagal* — jawabannya sering kali pemasok yang tidak pernah didengar pengunjung situs itu. Ini juga sebabnya pekerjaan keamanan nyata menghabiskan begitu banyak upaya untuk inventaris: kamu tidak bisa bernalar tentang kepercayaan dalam rantai yang belum kamu daftarkan.

**Catatan tentang "servernya mati."** Dengan perjalanan dalam pikiran kamu bisa menguraikan kegagalan sehari-hari secara presisi. Jika DNS gagal, browsermu melaporkan ia tidak bisa menemukan situsnya sama sekali — namanya sendiri tidak bisa dipecahkan. Jika pintu depan menyala tetapi aplikasi di belakangnya rusak, kamu biasanya akan menemui `502` atau `503`: penjaga gerbang dengan jujur melaporkan bahwa dapurnya tutup. Jika aplikasi menjawab tetapi basis data tidak bisa dicapai, kamu mungkin mendapat `500` dari aplikasi, atau halaman yang dimuat dengan faktanya hilang. Setiap gejala melokalisasi kegagalan ke satu lompatan — keterampilan diagnostik pertama yang diam-diam diajarkan bab ini kepadamu.

**DNS, lebih presisi.** Direktori menyimpan banyak jenis catatan di luar catatan alamat (disebut `A` untuk IPv4 dan `AAAA` untuk IPv6) yang dipakai dalam teks inti: catatan `CNAME` mengalias satu nama ke nama lain (mekanisme di balik banyak pengaturan CDN — nama toko adalah alias untuk nama CDN), catatan `MX` mengarahkan email, dan catatan `TXT` membawa teks bebas yang kini banyak dipakai untuk membuktikan kepemilikan sebuah nama kepada berbagai layanan. Setiap jenis adalah informasi publik tentang bagaimana sebuah organisasi diatur, itulah sebabnya bab DNS dari cabang pengintaian membaca DNS seperti agen properti membaca registri tanah.

**Glosarium bab ini.** Setiap istilah di bawah dijelaskan di tempat ia pertama muncul; daftar ini ada agar kamu bisa menyegarkan diri tanpa membaca ulang.

- **Permukaan serangan** — keseluruhan tempat orang luar bisa berinteraksi dengan sebuah sistem.
- **Cache** — salinan tersimpan dari sebuah jawaban, disimpan untuk menghindari mengambilnya lagi; diatur oleh aturan tentang kepada siapa ia boleh ditunjukkan.
- **CDN (content delivery network)** — layanan yang menyimpan salinan konten di banyak lokasi agar permintaan dijawab dari dekat.
- **Sertifikat** — dokumen digital bertanda tangan yang mengikat nama pada kunci kriptografis; dokumen identitas server di bawah TLS.
- **Otoritas sertifikat (CA)** — organisasi yang dipercayai untuk memeriksa identitas sebelum menandatangani sertifikat.
- **Cookie** — catatan kecil yang diminta situs untuk disimpan browsermu dan disajikan pada kunjungan berikutnya.
- **DNS (Domain Name System)** — direktori terdistribusi yang menerjemahkan nama menjadi alamat IP.
- **Header** — baris informasi tambahan berlabel yang dilampirkan pada permintaan atau respons HTTP.
- **HTTP / HTTPS** — aturan percakapan permintaan–respons web; HTTPS adalah HTTP yang dibawa di dalam enkripsi TLS.
- **Alamat IP** — alamat numerik sebuah mesin (atau titik koneksi) pada jaringan.
- **Penyeimbang beban** — komponen pintu depan yang menyebarkan permintaan masuk ke banyak server identik.
- **Metode** — kata kerja permintaan HTTP (GET, POST, PUT, PATCH, DELETE, …) yang menyatakan niatnya.
- **Paket** — satu bungkusan data kecil berlabel; semua hal di internet berjalan sebagai paket.
- **Port** — pintu bernomor pada mesin, mengarahkan paket ke program yang tepat.
- **Query string** — bagian URL setelah `?`, membawa data tambahan ke situs.
- **Resolver** — layanan bantuan direktori yang menjawab pertanyaan DNS mesinmu.
- **Reverse proxy** — perantara yang berdiri di depan server-server, menerima semua permintaan atas nama mereka.
- **Kebijakan same-origin** — hukum inti browser yang memisahkan kode dan data satu situs dari situs lain.
- **Sesi** — entri buku besar server yang mencatat siapa kamu dan apa yang kamu lakukan, dikunci oleh cookie-mu.
- **Kode status** — vonis tiga digit di kepala setiap respons HTTP.
- **Stateless** — melupakan segalanya antar pertukaran; sifat penentu HTTP, yang diakali oleh cookie.
- **TCP / UDP** — dua gaya transportasi: kurir yang hati-hati (andal, berurutan) dan kartu pos (cepat, tanpa jaminan).
- **TLS (Transport Layer Security)** — lapisan pelindung yang menyediakan enkripsi dan pemeriksaan identitas untuk koneksi.
- **TTL (time to live)** — berapa lama jawaban DNS (atau data serupa) boleh di-cache sebelum harus ditanyakan lagi.
- **URL** — alamat lengkap dari hal spesifik di web: skema, host, port, path, query, fragment.

## Pertanyaan untuk direnungkan

> **Ide besar:** Jika kamu dapat menjawab pertanyaan-pertanyaan ini dengan kata-kata sederhana, petanya adalah milikmu.

Tanpa latihan, tanpa target — hanya pertanyaan-pertanyaan yang seharusnya bisa ditanyakan berkat bab ini, layak diputar-putar sebelum melanjutkan:

- Ketika kamu masuk ke sebuah situs dan ia "mengingatmu" selama sebulan, apa tepatnya yang diingat, di mana setiap separuh ingatan itu hidup, dan apa yang perlu disalin pencuri untuk menjadi kamu?
- Situs berita dan situs penipuan sama-sama menunjukkan gembok. Memakai hanya bab ini, daftarkan semua yang diberitahukan dan tidak diberitahukan gembok itu tentang masing-masing.
- Browsermu melaporkan "situs ini tidak bisa dicapai" untuk satu toko, sementara teman di jaringan lain membukanya dengan baik. Telusuri perjalanan lompatan demi lompatan: di lompatan mana kegagalan bisa memengaruhimu tetapi tidak temanmu?
- Sebuah toko bersikeras ia "memakai basis data, jadi situs webnya tidak bisa diretas melalui halaman." Hubungan kepercayaan lompatan mana yang disalahpahami kalimat itu?
- Mengapa fragment — bagian setelah `#` — tidak pernah mencapai server, dan jenis informasi apa yang karenanya termasuk di sana, dan apa yang tidak boleh diletakkan di sana karena kesalahan?
- Kolega berkata "situsnya pasti aman — biayanya mahal sekali dan ia sangat besar." Kalimat tunggal mana dari bab ini yang paling langsung menjawab mereka?
- Pilih situs yang kamu pakai setiap hari dan, tanpa membuka alat apa pun, tuliskan lompatan-lompatan yang mungkin diambil permintaannya dan siapa yang menjalankan masing-masing. Di mana kamu harus menebak? Tebakan itu sendiri adalah temuan: ia menandai kepercayaan yang kamu berikan setiap hari tanpa daftar.
- Toko favoritmu mengirim email: "kami telah meningkatkan keamanan kami dengan enkripsi kelas militer." Memakai bab ini saja, tuliskan tiga pertanyaan lanjutan yang akan mengubah slogan itu menjadi informasi: percakapan mana yang dienkripsi, antara siapa, dan apa yang berada di luar jangkauannya?
- Mengapa server bisa melayani banyak situs dari satu alamat IP — dan fakta sehari-hari apa tentang header yang membuat hal itu mungkin sekaligus sesekali berbahaya?

## Sumber & bacaan lanjutan

> **Ide besar:** RFC adalah otoritas terakhir tentang apa protokol itu sebenarnya, dan MDN adalah pemberhentian pertama terbaik untuk apa pun yang berhadapan dengan browser.

- MDN Web Docs, *An overview of HTTP* dan *How the Web works* — dokumentasi rujukan Mozilla, pendamping berbahasa sederhana standar untuk bab ini: https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview dan https://developer.mozilla.org/en-US/docs/Learn/Getting_started_with_the_web/How_the_Web_works
- MDN Web Docs, *HTTP cookies* dan rujukan `Set-Cookie`: https://developer.mozilla.org/en-US/docs/Web/HTTP/Cookies
- RFC 9110, *HTTP Semantics* — spesifikasi inti HTTP saat ini (metode, kode status, header): https://www.rfc-editor.org/rfc/rfc9110
- RFC 9112, *HTTP/1.1* — spesifikasi bentuk teks protokol yang ditunjukkan dalam bab ini: https://www.rfc-editor.org/rfc/rfc9112
- RFC 6265, *HTTP State Management Mechanism* — spesifikasi cookie: https://www.rfc-editor.org/rfc/rfc6265
- RFC 1034 dan RFC 1035, *Domain Names — Concepts and Facilities* / *Implementation and Specification* — spesifikasi DNS asli: https://www.rfc-editor.org/rfc/rfc1034 dan https://www.rfc-editor.org/rfc/rfc1035
- RFC 8446, *The Transport Layer Security (TLS) Protocol Version 1.3*: https://www.rfc-editor.org/rfc/rfc8446
- RFC 793, *Transmission Control Protocol*, dan RFC 768, *User Datagram Protocol*: https://www.rfc-editor.org/rfc/rfc793 dan https://www.rfc-editor.org/rfc/rfc768
- Cloudflare Learning Center, *What is a CDN?*, *What is a reverse proxy?*, dan *What is a load balancer?* — penjelasan vendor tentang lompatan-lompatan perantara: https://www.cloudflare.com/learning/
- *High Performance Browser Networking* oleh Ilya Grigorik (tersedia bebas daring) — pembahasan lebih dalam tentang transportasi dan mekanika browser yang ditunjuk bagian "Mendalami lebih jauh": https://hpbn.co/
- MDN Web Docs, *URL: What is a URL?* dan halaman rujukan untuk header HTTP individual yang dipakai dalam panduan lapangan di atas: https://developer.mozilla.org/en-US/docs/Learn/Common_questions/Web_mechanics/What_is_a_URL
- Cloudflare Learning Center, *What is DNS?* dan *How DNS works* — versi bergambar langkah demi langkah dari perjalanan resolver: https://www.cloudflare.com/learning/dns/what-is-dns/
- Let's Encrypt, *How It Works* — bagaimana otoritas sertifikat memeriksa kendali atas sebuah nama sebelum menerbitkan sertifikat, dalam kata-kata sederhana: https://letsencrypt.org/how-it-works/

Catatan tentang memakai sumber-sumber ini dengan baik: RFC adalah otoritas terakhir tentang apa protokol itu *sebenarnya*, dan mereka lebih mudah dibaca daripada reputasinya — RFC 9110 khususnya ditulis untuk dipahami. MDN adalah perhentian pertama terbaik untuk apa pun yang berhadapan dengan browser. Pusat pembelajaran vendor (Cloudflare dipakai di atas) menjelaskan mesin mereka sendiri dengan jelas tetapi harus dibaca sebagai pihak yang berkepentingan pada pertanyaan di mana mereka menjual jawabannya.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
