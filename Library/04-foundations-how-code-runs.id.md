# Cara Kode Berjalan: Proses, Memori, dan Apa Sebenarnya Sebuah Program

*Anda di sini: Library (batang) — kembali ke [pintu depan Library](README.id.md)*
**Tingkat:** <kbd>Mulai dari sini</kbd> — ditulis untuk pembaca tanpa latar belakang
keamanan sama sekali.

```mermaid
flowchart LR
    A["Library"]
    B["Trunk: the opening chapters"]
    C["Chapter 04: How Code Runs"]
    A --> B
    B --> C
```

Setiap hari kamu mengetuk sebuah ikon dan sesuatu terjadi: aplikasi chat terbuka,
editor foto dimuat, game dimulai. Rasanya ikon itu *adalah* programnya, sama seperti
saklar lampu terasa seperti listriknya. Bab ini membuka dindingnya. Di akhir bab
kamu akan tahu apa sebenarnya sebuah program — bukan gambar di layar, melainkan
instruksi dan data — apa yang terjadi pada momen antara ketukan dan tampilan, di
mana program yang sedang berjalan menyimpan catatan kerjanya, dan mengapa program
kadang berhenti mendadak dengan crash. Pertanyaan terakhir itu lebih penting
daripada kelihatannya: gambaran memori yang dibangun di sini adalah gambaran yang
sama yang dipakai seluruh Library ini ketika berbicara tentang crash, bug, dan
orang-orang yang mempelajari keduanya.

**Sebelum mulai:** Tiga bab batang sebelum bab ini. [Cara Kerja
Web](01-foundations-how-the-web-works.id.md) memberimu gambaran
permintaan-dan-respons dari perangkat lunak berjaringan; [Jaringan, Sistem, dan
Identitas](02-foundations-networks-systems-and-identity.id.md) memperkenalkan sistem
operasi dan mesin tempat ia berjalan; dan [Cara Pekerjaan Keamanan Ditempatkan dalam
Bingkai](03-foundations-how-security-work-is-framed.id.md) menetapkan bingkai izin
tempat segala hal di Library ini bekerja. Tidak ada di sini yang membutuhkan
matematika di luar berhitung, dan satu program kecil di bab ini dijelaskan baris
demi baris.

**Referensi lengkapnya:** Bab ini adalah jalan masuknya. Ke mana ia mengarah adalah
[Apa Sebenarnya Sebuah
Crash](exploit-dev/memory-corruption/what-a-crash-really-is.id.md), yang mengambil
gambaran memori di bawah dan memperlambat sebuah crash sampai ke tingkat mesin itu
sendiri, dan [Membaca Sebuah
Binary](reverse-engineering/first-steps/reading-a-binary.id.md), yang menunjukkan
cara memeriksa berkas program sebelum ia pernah berjalan. Baca bab ini dulu; kedua
bab itu mengasumsikannya.

> [!NOTE]
> **Sekilas:**
> - Sebuah <mark>program</mark> adalah instruksi plus data; sebuah <mark>proses</mark> adalah program itu dalam keadaan hidup dan berjalan.
> - <mark>Kode sumber</mark> adalah untuk manusia; <mark>kode mesin</mark> adalah yang benar-benar dieksekusi prosesor.
> - <mark>Sistem operasi</mark> memuat program, memberinya ruang memori privat, dan melayani permintaan-permintaannya.
> - Memori diorganisasikan ke dalam wilayah-wilayah — kode, data, <mark>heap</mark>, dan <mark>stack</mark> — ditambah meja kecil milik prosesor sendiri berisi <mark>register</mark>.
> - Crash adalah apa yang terjadi ketika sebuah program melanggar aturan memori dan mesin menghentikannya.

> [!NOTE]
> Semua hal di bab ini aman dicoba di mesinmu sendiri. Satu program di
> bawah ini adalah milikmu: kamu akan mengetiknya, membangunnya, dan
> menjalankannya sendiri, dan tidak ada di dalamnya yang menyentuh
> sistem milik orang lain.

## Apa itu program: instruksi plus data

> **Ide besar:** Sebuah program adalah daftar instruksi dan data yang mereka kerjakan — tidak lebih mistis dari itu, dan tidak kurang.

Lepaskan ikonnya, jendelanya, dan nama mereknya, dan sebuah <mark>program</mark>
adalah dua hal yang dibundel menjadi satu:

- **Instruksi** — daftar operasi yang berurutan: tambahkan dua angka
  ini, bandingkan dua nilai itu, jika jawabannya ya lakukan ini,
  jika tidak lakukan itu, ulangi sampai selesai.
- **Data** — bahan yang dikerjakan instruksi: angka, teks, gambar,
  isi sebuah berkas, skor dalam sebuah game.

Resep adalah bentuk sehari-harinya. Langkah-langkah resep adalah instruksi;
bahan-bahannya adalah data. Tetapi analogi itu menyembunyikan satu perbedaan yang
penting: pembaca resep adalah manusia yang bisa berimprovisasi, sedangkan pembaca
program adalah mesin yang tidak bisa. Setiap langkah harus dieja dengan rincian yang
lengkap dan tidak ambigu, karena mesin akan melakukan *persis* apa yang dikatakan
instruksi — termasuk kesalahannya. Sebagian mengejutkan besar dari semua yang
diajarkan Library ini nantinya tumbuh dari satu fakta itu: program melakukan apa
yang diperintahkan kepadanya, bukan apa yang dimaksudkan penulisnya.

Program juga berbeda dari resep dalam skala dan nafsu makan. Program nyata bisa
menyimpan jutaan instruksi, dan datanya bisa berupa sebuah foto, sebuah basis data,
atau aliran pesan langsung dari program lain. Tetapi bentuknya tidak pernah berubah:
instruksi yang bertindak atas data, satu langkah pada satu waktu, dengan sangat
cepat.

> [!IMPORTANT]
> Pisahkan kedua separuh itu dalam pikiranmu sejak awal. Banyak
> kegagalan — dan banyak serangan — terjadi pada sambungan di antara
> keduanya, ketika sesuatu yang seharusnya diperlakukan sebagai
> <mark>data</mark> malah diperlakukan sebagai <mark>instruksi</mark>.
> Bab 01 menyampaikan hal yang sama tentang browser yang menjalankan
> skrip sebuah halaman; di sini hal itu berada pada tingkat setiap
> program di setiap mesin.

## Kode sumber dan kode mesin: program yang sama, dua kali

> **Ide besar:** Manusia menulis kode sumber; prosesor mengeksekusi kode mesin; sesuatu harus menerjemahkan, dan kapan ia menerjemahkan menentukan banyak hal.

Instruksi dalam sebuah program hadir dalam dua bentuk yang sangat berbeda.

**<mark>Kode sumber</mark>** (source code) adalah bentuk yang menghadap manusia:
teks yang ditulis dalam bahasa pemrograman seperti C, Python, Rust, atau JavaScript.
Ia punya nama untuk berbagai hal (`counter`, `add_one`), struktur yang bisa dibaca
seseorang, dan komentar yang diabaikan mesin. Kode sumber adalah yang ditulis,
ditinjau, diperdebatkan, dan disimpan oleh para programmer.

**<mark>Kode mesin</mark>** (machine code) adalah bentuk yang menghadap prosesor:
aliran angka, yang masing-masing angka (atau kelompok angka pendek) mengkodekan satu
operasi kecil yang tahu dilakukan oleh perangkat keras prosesor — pindahkan sebuah
nilai, tambahkan, bandingkan, lompat ke instruksi lain. Tidak ada nama yang membantu
dan tidak ada komentar. Kode mesin adalah yang benar-benar berjalan. Sebuah prosesor
tidak pernah sekali pun dalam hidupnya mengeksekusi sebaris kode sumber.

Jadi setiap program menghadapi masalah penerjemahan: bagaimana teks yang ditulis
manusia menjadi aliran angka yang dimakan prosesor? Ada dua jawaban klasik, dan
kebanyakan sistem nyata mencampur keduanya. Campuran itu adalah bagian berikutnya.

Satu konsekuensi jujur sebelum kita bergerak: berkas program yang kamu unduh dan
jalankan biasanya adalah bentuk kode mesinnya. Kode sumbernya — naskah asli yang
bisa dibaca — mungkin tidak pernah meninggalkan gedung penulisnya. Seluruh cabang
Library ini (reverse engineering di atas segalanya) ada karena celah itu: membaca
apa yang dilakukan sebuah program ketika yang kamu pegang hanyalah bentuk
terjemahannya.

```diff
- The processor reads the program's source code and follows it
+ The processor executes machine code only — source code must be translated first
```

## Dikompilasi, diinterpretasikan, dan segala yang di antaranya

> **Ide besar:** Program yang dikompilasi diterjemahkan satu kali, di muka; program yang diinterpretasikan diterjemahkan sambil berjalan; hibrida menerjemahkan dalam dua tahap — dan perbedaannya adalah soal waktu, bukan kualitas.

Bahasa yang **<mark>dikompilasi</mark>** (compiled) mengambil jalan pertama. Sebuah
program bernama <mark>compiler</mark> membaca seluruh kode sumber, memeriksanya, dan
menghasilkan berkas kode mesin yang sudah jadi — sebuah <mark>executable</mark> —
sebelum siapa pun menjalankannya. C, C++, Rust, dan Go bekerja seperti ini.
Penerjemahan terjadi satu kali, di sisi penulis (atau di sisimu, jika kamu membangun
dari sumber), dan sesudah itu kode mesin berjalan langsung di prosesor dengan
kecepatan penuh.

Bahasa yang **<mark>diinterpretasikan</mark>** (interpreted) mengambil jalan kedua.
Tidak ada berkas kode mesin jadi yang dihasilkan sebelumnya. Sebaliknya, program
lain — sebuah <mark>interpreter</mark> — membaca kode sumber pada waktu berjalan dan
melaksanakan instruksinya langkah demi langkah. Python klasik, Ruby, dan skrip shell
bekerja seperti ini: ketika kamu "menjalankan" sebuah program Python, program yang
benar-benar berjalan di prosesor adalah interpreter Python, dan kode sumbermu, dari
sudut pandang prosesor, adalah datanya.

**Hibrida** menerjemahkan dalam dua tahap. Java dan C# mengompilasi kode sumber
menjadi bentuk antara bernama <mark>bytecode</mark> — bukan teks manusia, belum
sepenuhnya kode mesin — yang kemudian diinterpretasikan atau dikompilasi ulang oleh
sebuah mesin virtual sambil berjalan. Mesin JavaScript modern dan CPython juga
melakukan versi dari hal ini: CPython pertama-tama mengompilasi kode sumbermu
menjadi bytecode (berkas `.pyc` yang disimpan Python dalam folder cache-nya), dan
interpreter-nya kemudian mengeksekusi bytecode itu.

| | Dikompilasi (C, Rust, Go) | Diinterpretasikan (Python, Ruby) | Hibrida (Java, C#) |
|---|---|---|---|
| Kapan penerjemahan terjadi | Satu kali, sebelum berjalan | Selama berjalan, langkah demi langkah | Satu kali ke bytecode, lalu selama berjalan |
| Apa yang kamu distribusikan | Executable-nya | Kode sumbernya (ditambah interpreter harus ada) | Bytecode-nya (ditambah mesin virtual) |
| Kecepatan khas hasilnya | Tercepat | Lebih lambat per langkah | Di antaranya, sering dekat dengan yang dikompilasi |
| Bisakah kamu membaca yang dikirim? | Hanya dengan alat reverse engineering | Ya — itulah kode sumbernya | Dengan alat bytecode, sebagian |

Dua kesalahpahaman yang harus dipensiunkan sejak dini. Pertama, "dikompilasi" dan
"diinterpretasikan" menggambarkan *bagaimana implementasi sebuah bahasa menjalankan
program*, bukan seberapa bagus bahasanya; bahasa yang sama bisa hadir dalam kedua
bentuk. Kedua, sebuah interpreter itu sendiri adalah program yang dikompilasi — di
dasar setiap tumpukan penerjemahan duduk kode mesin yang berjalan di perangkat keras
nyata. Tidak ada dasar lain.

> [!TIP]
> Uji lapangan cepat: jika kamu bisa membuka program itu di editor
> teks dan membacanya, kamu sedang memegang kode sumber yang harus
> diinterpretasikan oleh sesuatu. Jika berkasnya adalah angka-angka
> yang buram, kamu sedang memegang kode mesin atau bytecode — dan
> [Membaca Sebuah Binary](reverse-engineering/first-steps/reading-a-binary.id.md)
> adalah bab yang mengajarkanmu memeriksanya dengan layak.

## Program dan proses: resep dan masakannya

> **Ide besar:** Program adalah benda yang diam dan tersimpan; proses adalah wujud hidupnya — dan satu program bisa menjadi banyak proses sekaligus.

Sekarang perbedaan yang dijanjikan judul bab ini. Sebuah <mark>program</mark> adalah
artefak yang tersimpan: berkas executable di disk, diam dan tidak berubah, seperti
kartu resep di dalam laci. Sebuah <mark>proses</mark> adalah apa yang ada ketika
program itu *dijalankan*: wujud hidup dengan memorinya sendiri, keadaannya sendiri,
masa hidupnya sendiri. Kartu resep tidak menjadi panas; masakannyalah yang panas.

Perbedaan itu menunjukkan dirinya dalam pemakaian sehari-hari:

- Buka aplikasi yang sama dua kali dan kamu mungkin mendapat **dua
  proses** dari satu program — masing-masing dengan memorinya
  sendiri, tidak satu pun bisa melihat catatan kerja yang lain.
  Tutup yang satu dan yang lain tetap berjalan.
- Sebuah proses punya awal (ia dimulai), kehidupan (ia berjalan,
  menunggu, bekerja), dan akhir (ia keluar, atau dihentikan). Sebuah
  program di disk tidak punya satu pun dari itu; ia hanya duduk di
  sana di antara pemakaian.
- Ketika orang berkata "aplikasinya crash," pernyataan yang tepat
  adalah: *sebuah proses mati secara tidak terduga*. Berkas
  programnya masih ada di disk, tidak terluka, siap dijalankan lagi
  — itulah sebabnya memulai ulang "memperbaiki" begitu banyak
  masalah: kamu mendapat proses yang segar dari program yang sama.

| | Program | Proses |
|---|---|---|
| Apa itu | Instruksi plus data, tersimpan sebagai berkas | Wujud berjalan dari sebuah program |
| Hidup di mana | Di disk (atau penyimpanan lain) | Di memori, di bawah perawatan sistem operasi |
| Berapa banyak sekaligus | Satu berkas | Sebanyak wujud yang dimulai |
| Punya keadaan yang berubah? | Tidak — berkasnya diam | Ya — memori, berkas terbuka, kemajuan |
| Bisakah crash? | Tidak | Ya — crash adalah sesuatu yang dilakukan proses |

> [!NOTE]
> Sistem operasi memberi setiap proses sebuah nomor, yaitu
> <mark>ID proses</mark>-nya (PID), agar sistem — dan kamu — bisa
> membedakan wujud-wujud itu satu sama lain. Dua jendela editor yang
> sama adalah dua PID dari satu program. Manajer tugas dan daftar
> proses, pada hakikatnya, adalah daftar PID beserta nama program
> asal masing-masing.

Mengapa Library ini bersikeras pada perbedaan ini sedini ini? Karena hampir setiap
bab berikutnya adalah tentang proses, bukan program: memori milik proses, crash
terjadi pada proses, izin dipegang oleh proses. Program adalah teksnya; proses
adalah peristiwanya.

## Peluncuran: apa yang dilakukan sistem operasi

> **Ide besar:** Memulai sebuah program adalah upacara kecil: OS membaca berkasnya, membangun ruang memori privat, memuat kodenya ke dalamnya, dan baru kemudian membiarkan instruksi pertama berjalan.

Kamu mengetuk ikonnya. Di antara ketukan itu dan instruksi nyata pertama program,
<mark>sistem operasi</mark> — <mark>OS</mark>: Windows, macOS, Linux, Android, iOS —
melakukan urutan peluncuran atas nama program itu. Di Linux urutan itu dipicu oleh
system call `execve` (system call mendapat bagiannya sendiri di bawah); bentuknya
sama dalam semangatnya di setiap sistem:

1. **Membaca header berkas.** OS memeriksa byte-byte pembuka
   executable, yang menggambarkan bagaimana berkas itu
   diorganisasikan: di mana kodenya, di mana data awalnya, dan
   instruksi mana yang pertama. Berkas yang header-nya tidak
   menggambarkan executable yang sah akan ditolak — inilah kesalahan
   "bukan aplikasi yang valid" yang mungkin pernah kamu temui.
2. **Membuat proses dan ruang alamatnya.** OS menyiapkan proses baru
   dengan rentang alamat memori yang segar dan privat — <mark>ruang
   alamat</mark>-nya (address space) — kosong kecuali yang dimuat
   berikutnya. Privat adalah kata yang memikul beban: proses baru
   tidak bisa melihat memori proses lain mana pun, dan mereka tidak
   bisa melihat miliknya.
3. **Memuat segmen-segmennya.** Sebuah program bernama
   <mark>loader</mark> (bagian dari OS, dengan bantuan linker runtime
   kecil di dalam proses) menyalin kode dan data awal berkas itu ke
   dalam ruang alamat tersebut, dan memuat <mark>library</mark> apa
   pun — bundel kode siap pakai yang menjadi sandaran program itu —
   di sampingnya.
4. **Menyiapkan meja awal.** OS menempatkan bahan kerja awal program:
   argumen baris perintah, pengaturan lingkungan, dan stack kosong
   yang siap untuk pemanggilan fungsi pertama.
5. **Menyerahkan kendali.** Prosesor mulai mengeksekusi pada titik
   masuk program. Sejak saat ini, program itu berjalan — dan semua
   yang dilakukannya, ia lakukan di dalam ruang dan aturan yang
   disiapkan OS.

```mermaid
flowchart TD
    A["You start the program"]
    B["OS reads the executable header"]
    C["OS creates a process with a private address space"]
    D["Loader places code, data, and libraries in memory"]
    E["OS prepares arguments and an empty stack"]
    F["Processor runs the first instruction"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

> [!IMPORTANT]
> Perhatikan apa yang diberikan gambaran peluncuran ini kepadamu
> secara cuma-cuma: isolasi. Karena setiap proses mendapat ruang
> alamatnya sendiri, bug biasa dalam satu proses — bahkan sebuah
> crash — tidak bisa langsung mencoret-coret memori proses lain.
> Dinding adalah keadaan bawaannya. Sebagian besar pekerjaan
> keamanan, nanti di Library ini, adalah tentang pintu-pintu yang
> disengaja pada dinding itu dan cara-cara langka untuk melewatinya.

## Memori dalam kata sederhana: ruangan-ruangan sebuah proses

> **Ide besar:** Memori sebuah proses terbagi menjadi wilayah-wilayah dengan pekerjaan dan aturan yang berbeda — kode yang boleh dieksekusi tetapi tidak ditulis ulang, data yang bertahan, heap untuk yang diminta, stack untuk saat ini.

Berdirilah di dalam sebuah proses yang sedang berjalan dan lihatlah sekeliling.
Ruang alamatnya bukanlah satu kolam tanpa perbedaan; ia terbagi menjadi
wilayah-wilayah, masing-masing dengan pekerjaan. Bab crash menyebut tata letak
lengkapnya sebagai <mark>peta memori</mark> (memory map) proses; berikut tur
berbahasa sederhananya, yang dibangun langsung oleh bab itu.

| Wilayah | Apa yang hidup di sana | Aturan ruangannya |
|--------|------------------|-------------------|
| Kode (teks) | Instruksi program itu sendiri, dimuat dari berkas | Boleh dibaca dan dieksekusi; tidak ditulis — resepnya dipaku ke dinding |
| Data hanya-baca | Teks tetap dan konstanta yang dibawa program sejak lahir | Boleh dibaca; tidak pernah berubah |
| Data | <mark>Variabel global</mark>: nilai yang dipakai bersama oleh seluruh program, bertahan sepanjang hidupnya | Dibaca dan ditulis dengan bebas oleh program |
| <mark>Heap</mark> | Memori yang diminta program sambil berjalan, dalam ukuran yang diputuskan pada waktu berjalan | Dibaca dan ditulis; harus diminta dan dikembalikan |
| <mark>Stack</mark> | Memori kerja untuk pemanggilan fungsi yang sedang terjadi sekarang, dan pemanggilan-pemanggilan tempat ia bersarang | Dibaca dan ditulis; tumbuh dan menyusut otomatis ketika fungsi memanggil dan kembali |
| (Di atas semuanya) | Wilayah milik sistem operasi sendiri | Hadir dalam peta, terlarang bagi proses — lantai pemilik gedung |

Memori diberikan dalam blok berukuran tetap bernama <mark>halaman</mark> (page) —
umumnya 4096 byte — dan setiap halaman membawa <mark>izin</mark> (permission):
bolehkah halaman ini dibaca, ditulis, dieksekusi? "Aturan ruangan" pada tabel adalah
izin-izin itu, ditegakkan oleh perangkat keras, bukan oleh kesopanan. Program yang
mencoba menulis ke halaman kodenya ditolak oleh mesin itu sendiri. Simpan kalimat
itu; bagian crash akan membelanjakannya.

Gambar tradisional tata letaknya menempatkan stack pada alamat tinggi dan heap lebih
rendah, tumbuh saling mendekat ketika masing-masing meluas — heap ke atas, stack ke
bawah:

```mermaid
flowchart TD
    A["High addresses: the stack, growing downward"]
    B["Free space: room for both to grow"]
    C["The heap, growing upward"]
    D["Data: global variables"]
    E["Read-only data and code"]
    F["Low addresses"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

### Stack: nampan untuk pekerjaan yang sedang berjalan

Program dibangun dari <mark>fungsi</mark> — potongan pekerjaan bernama yang saling
memanggil. Ketika fungsi A memanggil fungsi B, mesin harus mengingat di mana A
berhenti, dan B membutuhkan ruang coretan untuk catatannya sendiri.
<mark>Stack</mark> adalah sistem pengingat itu, dan bentuknya adalah tumpukan
nampan: setiap pemanggilan mendorong nampan baru — sebuah <mark>frame stack</mark>
yang menyimpan variabel lokal pemanggilan itu dan catatan tentang ke mana harus
kembali — dan selesai memanggil melepaskannya. Hanya nampan teratas yang aktif.
Fungsi yang terakhir dipanggil selalu yang pertama kembali, dan tumpukannya bisa
dalam: A memanggil B memanggil C memanggil D, empat nampan menunggu berurutan.

Dua konsekuensi jujur. Variabel lokal hidup di stack, jadi mereka lahir ketika
fungsi mereka dipanggil dan lenyap ketika ia kembali — itulah sebabnya sebuah fungsi
tidak bisa "mengingat" nilai lokal di antara pemanggilan kecuali sesuatu menyalinnya
ke tempat lain. Dan stack itu terbatas: fungsi yang memanggil dirinya sendiri tanpa
pernah berhenti — <mark>rekursi</mark> yang lepas kendali — mendorong nampan sampai
tidak ada ruang lagi, kegagalan yang namanya mungkin pernah kamu temui: stack
overflow.

### Heap: gudang dengan seorang pengelola

Variabel lokal ukurannya ditentukan sebelum program berjalan, tetapi program nyata
membutuhkan memori yang ukurannya hanya diketahui *selama* berjalan: isi sebuah
berkas, foto yang sedang diedit, daftar yang tumbuh bersama pemakaian. Memori itu
datang dari <mark>heap</mark>. Program meminta kepada seorang pengelola —
<mark>allocator</mark> — sebuah blok dengan ukuran yang dinyatakan (di C, dengan
`malloc`), memakainya, dan mengembalikannya ketika selesai (`free`). Berbeda dengan
nampan stack, blok heap hidup sampai mereka secara eksplisit dikembalikan, dan
ukurannya bisa apa pun yang dituntut saat itu.

Kesepakatan heap ada harganya: program harus menepati janjinya. Meminta sebuah blok
dan menulis melewati ujungnya, dan kamu mencoret-coret tetangga atau buku catatan
pengelola itu sendiri. Mengembalikan sebuah blok dan terus memakainya, dan kamu
sedang menulis di ruangan yang mungkin sudah punya penyewa baru. Bab crash kembali
ke masing-masing janji yang dilanggar ini dengan namanya; untuk sekarang, pegang
kontrasnya:

| Pertanyaan | Stack | Heap |
|----------|-------|------|
| Siapa yang menentukan ukuran? | Compiler, per fungsi | Program, per permintaan |
| Berapa lama ia hidup? | Sampai fungsi kembali | Sampai secara eksplisit dikembalikan |
| Siapa yang membersihkan? | Otomatis, saat kembali | Program — atau tidak ada siapa pun |
| Isi yang khas | Variabel lokal, catatan kembali | Berkas, gambar, catatan, daftar yang tumbuh |

```diff
- All of a program's memory works the same way
+ Stack memory is automatic and short-lived; heap memory is requested, manual, and lasts until handed back
```

## Register: meja kerja prosesor

> **Ide besar:** Register adalah beberapa slot penyimpanan milik prosesor sendiri yang cepat — meja tempat ia bekerja, sementara memori adalah gudang di belakangnya.

Semua yang ada sejauh ini hidup di memori, tetapi prosesor tidak melakukan
aritmetikanya di memori. Ia bekerja di sebuah meja: seperangkat kecil slot
penyimpanan di dalam prosesor itu sendiri bernama <mark>register</mark>. Sebuah
register menyimpan satu nilai — sebuah angka, atau sebuah alamat — dan prosesor bisa
membaca dan mengubah register pada dasarnya seketika, jauh lebih cepat daripada
menjangkau ke dalam memori. Instruksi, pada dasarnya, kebanyakan berkata seperti:
ambil nilai di register ini, tambahkan nilai di register itu, taruh hasilnya di
sini; muat register ini dari alamat itu di memori; simpan register ini kembali.

Hanya segelintir register yang pekerjaannya perlu kamu ketahui namanya pada tingkat
ini:

- <mark>Instruction pointer</mark> (`rip` pada mesin x86-64 yang
  umum) menyimpan alamat *instruksi berikutnya yang akan
  dieksekusi*. Ia adalah penanda buku prosesor, dan nilai paling
  berdampak di seluruh mesin: apa pun yang ditunjuknya adalah yang
  terjadi berikutnya.
- <mark>Stack pointer</mark> (`rsp`) menunjuk ke puncak stack saat
  ini — tempat nampan yang aktif duduk.
- Sisanya adalah serbaguna: argumen yang sedang diserahkan ke sebuah
  fungsi, nilai di tengah perhitungan, penghitung loop — para
  pemeran pendukung.

> [!TIP]
> Mengapa bab fondasi menyebut register sama sekali: karena sebuah
> crash membekukan meja itu persis seperti apa adanya. Ketika bab
> crash mengajarkanmu "membaca register," artinya membaca meja ini —
> di atas segalanya instruction pointer, yang memberitahumu di mana
> eksekusi berada, dan sering kali ke mana ia dikirim berikutnya.

## Satu program kecil, dibangun dan dijalankan dengan tangan

> **Ide besar:** Satu program jujur, dua puluh baris panjangnya, sudah mengandung seluruh peta: variabel global di data, variabel lokal di stack, sebuah blok di heap.

Saatnya berhenti berkeliling dan berdiri di dalam satu program. Berikut program C
yang lengkap. Ia kecil dengan sengaja; setiap baris dijelaskan, dan ia benar-benar
bisa dibangun dan berjalan persis seperti yang ditunjukkan.

```c
#include <stdio.h>
#include <stdlib.h>

static int counter = 41;          /* lives in the data segment */

int add_one(int n)                /* runs in its own stack frame */
{
    int local = n + 1;            /* lives on the stack */
    return local;
}

int main(void)
{
    int *box = malloc(sizeof(int));   /* the box lives on the heap */
    if (box == NULL) {
        return 1;
    }
    *box = add_one(counter);
    printf("counter (data segment) = %d at %p\n", counter, (void *)&counter);
    printf("*box    (heap)         = %d at %p\n", *box, (void *)box);
    printf("add_one did its work on the stack\n");
    free(box);
    return 0;
}
```

Bacalah dari atas ke bawah:

- Dua baris `#include` meminjam deklarasi siap pakai: `printf`
  (mencetak teks berformat) dari `stdio.h`, dan `malloc` / `free`
  dari `stdlib.h`. Library lagi — kode terkompilasi milik orang
  lain, melakukan pekerjaan standar.
- `counter` adalah <mark>variabel global</mark>, lahir dengan nilai
  41. Ia hidup di wilayah **data** selama seluruh hidup proses.
- `add_one` adalah sebuah fungsi. Ketika dipanggil, ia mendapat
  frame stack-nya sendiri; parameternya `n` dan variabel lokalnya
  `local` hidup di sana, dan keduanya lenyap ketika ia mengembalikan
  hasilnya.
- `main` adalah tempat eksekusi dimulai — titik masuk tempat loader
  menyerahkan kendali. Ia meminta ruang heap kepada allocator
  sebesar satu integer: `malloc(sizeof(int))`. Jawabannya, `box`,
  adalah sebuah <mark>pointer</mark> — variabel yang nilainya adalah
  sebuah alamat, alamat blok heap itu.
- `if` memeriksa kasus kegagalan kesepakatan: jika tidak ada memori
  yang tersedia, `malloc` menjawab `NULL` (alamat nol, yang
  disengaja tidak bisa dipakai) dan program keluar alih-alih
  melanjutkan.
- `*box = add_one(counter);` berbunyi: panggil `add_one` dengan 41;
  ia menghitung 42 di stack dan mengembalikannya; simpan 42 itu *di
  blok heap yang ditunjuk `box`*. Tanda `*` adalah cara C berkata
  "pada alamat yang dipegang pointer ini."
- Dua baris `printf` mencetak setiap nilai **dan alamatnya** (`%p`).
  Inilah peta bab ini yang dibuat terlihat: kamu akan melihat dengan
  matamu sendiri bahwa wilayah data dan heap adalah lingkungan yang
  berbeda.
- `free(box)` mengembalikan blok heap, dan `return 0` melaporkan
  keberhasilan kepada sistem operasi.

Bangun dan jalankan. Di mesin Linux (atau mesin apa pun dengan alat C standar):

```bash
gcc -Wall -Wextra -o hello hello.c
./hello
```

Baris pertama adalah compiler yang bekerja — kode sumber masuk, executable keluar;
`-Wall -Wextra` memintanya melaporkan apa pun yang mencurigakan yang ia perhatikan.
Baris kedua menjalankan executable itu: proses baru lahir, melakukan pekerjaannya,
dan keluar. Yang ia cetak (alamatnya akan berbeda di mesinmu, dan berbeda lagi pada
setiap pemakaian — OS sengaja memvariasikannya, sebuah perlindungan yang dinamai bab
crash sebagai <mark>ASLR</mark>):

```text
counter (data segment) = 41 at 0x59617dd0b010
*box    (heap)         = 42 at 0x59618438f2a0
add_one did its work on the stack
```

Tiga hal yang patut diperhatikan. **Nilai-nilainya** persis seperti yang diprediksi:
41 dan 42, setiap kali berjalan, karena instruksi dan data awalnya tetap.
**Alamat-alamatnya** besar, tidak mirip satu sama lain, dan tidak stabil antar
pemakaian — data dan heap benar-benar lingkungan yang berjauhan, dan petanya
dibagikan ulang setiap peluncuran. Dan baris ketiga adalah kejujuran kecil: frame
stack `add_one` sudah hilang pada saat apa pun dicetak. Stack melakukan pekerjaannya
dan membersihkan dirinya sendiri, persis seperti yang dijanjikan nampan-nampan itu.

> [!NOTE]
> Tidak ada compiler C di tangan? Anatomi yang sama ada di setiap
> bahasa. Interpreter sebuah program Python itu sendiri adalah
> proses terkompilasi dengan peta yang sama ini; variabel Python-mu
> adalah objek yang ia kelola di heap-nya, dan pemanggilan fungsinya
> mendorong frame pada stack miliknya sendiri. Ruangannya sama —
> hanya pemandu turnya yang berbeda.

## System call: meminta kepada sistem operasi

> **Ide besar:** Sebuah proses tidak bisa melakukan hal-hal penting sendiri — jadi ia meminta kepada OS, melalui sebuah system call, dan OS yang memutuskan.

Dengan segala memori dan kecepatannya, sebuah proses hidup di taman berdinding. Ia
tidak bisa membaca berkas, mencetak ke layar, berbicara ke jaringan, atau bahkan
bertanya jam berapa dengan menjangkau keluar dan melakukannya: perangkat keras dan
dunia luar adalah milik sistem operasi. Ketika sebuah proses membutuhkan salah satu
dari hal-hal itu, ia membuat sebuah <mark>system call</mark> — permintaan formal
melintasi dinding: *OS, lakukan ini untukku, dan beritahu aku bagaimana hasilnya.*

Kamu sudah menemui tiga system call tanpa nama mereka:

- `printf` dalam demo berakhir, di bawahnya, pada system call
  `write`: *tulis byte-byte ini ke layar (atau ke mana pun keluaran
  pergi).*
- Peluncuran itu sendiri adalah `execve`: *ganti program proses ini
  dengan berkas itu, dan mulai.*
- Ketika demo keluar, `exit_group` memberitahu OS: *aku selesai;
  ambil kembali memoriku dan mejaku.*

Beberapa lagi, dinamai karena bab-bab berikutnya memakainya terus:

| System call (Linux) | Dalam kata sederhana |
|---------------------|----------------|
| `read` | Bawakan aku byte dari berkas atau koneksi |
| `write` | Kirim byte ini ke berkas, layar, atau koneksi |
| `openat` | Buka berkas ini dan beri aku handle untuknya |
| `mmap` | Petakan memori (atau berkas) ke dalam ruang alamatku |
| `execve` | Ganti programku dengan yang lain dan jalankan |
| `fork` / `clone` | Buat proses baru |
| `exit_group` | Akhiri proses ini dan kembalikan semuanya |

Dua sifat membuat system call menjadi topik keamanan dan bukan sekadar rincian
perpipaan. Pertama, **OS memeriksa**: sebuah system call adalah permintaan, bukan
perintah, dan OS menolak permintaan di luar izin proses — di sinilah dinding
ditegakkan, ribuan kali per detik. Kedua, **batasnya bisa diamati**: ada alat yang
mencantumkan setiap system call yang dibuat sebuah proses, yang menjadikannya salah
satu instrumen pertama yang dijangkau ketika mempelajari apa yang sebenarnya
dilakukan program yang tidak dikenal, berlawanan dengan apa yang diklaimnya.

```mermaid
flowchart LR
    A["Process needs something outside its walls"]
    B["System call: a formal request to the OS"]
    C["OS checks the request against permissions"]
    D["OS does the work, or refuses"]
    E["Result returns to the process"]
    A --> B
    B --> C
    C --> D
    D --> E
```

> [!WARNING]
> Dinding itu punya arah. Sebuah proses meminta; OS memutuskan.
> Tetapi perhatikan apa yang disediakan proses bersama setiap
> permintaan: alamat, ukuran, nama, dan angka — semuanya dipilih
> oleh program, termasuk bug-nya. Ketika sebuah program ditipu untuk
> meminta hal yang salah, OS mungkin dengan setia melakukan hal yang
> salah itu, karena permintaannya dibentuk dengan layak dan diizinkan
> dengan layak. Pelajaran Bab 03 dalam bentuk mini: bingkai memeriksa
> *siapa yang boleh meminta*, bukan apakah permintaannya bijak.

## Berkas dan handle: hal-hal di luar memori

> **Ide besar:** Sebuah proses merujuk dunia luar melalui handle — tiket kecil bernomor yang diterbitkan OS — dan hampir semua hal menjadi benda mirip-berkas dengan sebuah handle.

Memori adalah tempat sebuah proses berpikir; ia bukan tempat apa pun disimpan.
Berkas di disk, layar, keyboard, koneksi jaringan: semuanya berada di luar proses,
hanya bisa dicapai melalui OS. Ketika sebuah proses membuka salah satu dari hal-hal
itu, OS memberinya sebuah <mark>handle</mark> — di Linux dan kerabatnya, bilangan
bulat kecil non-negatif yang disebut <mark>file descriptor</mark>. Proses kemudian
memakai nomor itu, bukan bendanya itu sendiri, dalam system call-nya: `read` dari
descriptor 3, `write` ke descriptor 1.

Tiga descriptor diterbitkan ke setiap proses pada saat peluncuran, sebelum ia
meminta apa pun:

| Descriptor | Nama | Biasanya terhubung ke |
|------------|------|----------------------|
| 0 | Masukan standar | Keyboard, atau apa pun yang memberi makan program |
| 1 | Keluaran standar | Layar, atau ke mana pun hasil pergi |
| 2 | Kesalahan standar | Layar, dicadangkan untuk keluhan |

Inilah sebabnya `printf` pada demo bisa mencetak tanpa "membuka" layar: descriptor 1
sudah ada di sana, diwariskan pada peluncuran. Dan ia menjelaskan trik yang akan
kamu pakai terus: karena keluaran hanyalah sebuah descriptor, OS bisa menunjuk
descriptor 1 ke sebuah *berkas* alih-alih layar — yang tidak lain adalah apa itu
"mengalihkan keluaran" (`./hello > out.txt`). Programnya tidak mengubah apa pun; OS
menunjuk ulang tiketnya.

> [!TIP]
> Gagasan handle menggeneralisasi jauh melampaui berkas, dan
> generalisasi itulah intinya: pada sistem-sistem ini, *hampir semua
> hal adalah berkas* — perangkat, koneksi, bahkan sebagian informasi
> sistem — karena satu sistem tiket yang seragam (`open`, `read`,
> `write`, `close`, sebuah nomor) lebih sederhana dan lebih aman
> daripada mekanisme khusus per jenis benda. Ketika bab-bab
> berikutnya berbicara tentang descriptor yang bocor, diwariskan,
> atau kehabisan, mereka berbicara tentang tiket-tiket ini.

## Thread: beberapa pekerja, satu rumah

> **Ide besar:** Thread adalah beberapa garis eksekusi di dalam satu proses — berbagi rumah dan memorinya, masing-masing dengan stack dan mejanya sendiri.

Satu proses, sejauh ini, berarti satu garis eksekusi: satu instruction pointer,
melangkah melalui kode. Program nyata sering membutuhkan beberapa hal yang maju
sekaligus — aplikasi chat mengunduh foto sementara kamu terus mengetik — dan
mekanismenya adalah <mark>thread</mark>. Sebuah thread adalah garis eksekusi
terpisah *di dalam* sebuah proses: ia punya instruction pointer-nya sendiri,
register-nya sendiri, dan stack-nya sendiri (tumpukan nampannya sendiri), tetapi ia
berbagi rumah proses itu — kode yang sama, variabel global yang sama, heap yang
sama, handle terbuka yang sama.

Berbagi itu adalah kekuatan sekaligus bahayanya. Kekuatan, karena thread bekerja
sama dengan murah: satu thread bisa menaruh hasil di heap dan thread lain bisa
mengambilnya, tanpa meminta OS membawa pesan. Bahaya, karena dua thread yang menulis
memori yang sama pada momen yang sama bisa menyela langkah-langkah mereka menjadi
omong kosong — kelas bug bernama <mark>race condition</mark> (kondisi balapan), di
mana jawabannya bergantung pada waktu yang tidak dikendalikan program. Program
mempertahankan data bersama dengan kunci — hanya satu thread di ruangan ini pada
satu waktu — dan kunci yang terlupakan atau disalahgunakan adalah sumber kaya dari
kegagalan sesekali yang diperingatkan bab crash: crash yang terjadi satu kali dalam
dua puluh pemakaian, karena penjadwal melempar koin yang berbeda.

Itu saja yang dibutuhkan bab ini dari thread: beberapa pekerja, satu rumah, memori
bersama, stack privat — dan peringatan tetap bahwa apa pun yang bergantung pada
waktu pada akhirnya akan memilih waktu yang terburuk.

## Mengapa program crash

> **Ide besar:** Crash adalah mesin yang menegakkan aturan bab ini — proses meminta sesuatu yang terlarang kepada memori, dan OS menghentikannya alih-alih membiarkannya berlanjut dalam kesalahan.

Rakit bab ini dan crash menjelaskan dirinya sendiri. Proses yang sedang berjalan
hanya boleh menyentuh memori yang dipetakan ke dalam ruang alamatnya, dengan cara
yang diizinkan oleh izin memori itu. Ketika prosesor mencoba akses yang melanggar
aturan itu — membaca alamat tempat tidak ada apa pun dipetakan, menulis ke halaman
hanya-baca, mengeksekusi byte dari halaman yang ditandai sebagai data — perangkat
keras menolak, dan OS menyampaikan berita itu ke proses sebagai sebuah
<mark>signal</mark>. Jika proses belum mengatur untuk menangani signal itu, keadaan
bawaannya tumpul: proses diakhiri, dan shell melaporkan kata-kata yang terkenal itu
— *Segmentation fault* — kartu panggilan signal <mark>SIGSEGV</mark>.

Cara klasik program nyata tiba pada momen itu adalah gagasan-gagasan bab ini, yang
dilanggar satu per satu:

- **Pointer ke ketiadaan.** Variabel yang dimaksudkan menyimpan
  alamat tidak pernah diatur (atau diatur ulang ke `NULL`), dan
  program tetap memakainya — pembacaan dari alamat nol, tempat tidak
  ada apa pun yang pernah dipetakan.
- **Penulisan yang berjalan terlalu jauh.** Sebuah penyalinan di
  stack atau heap terus berjalan melewati ruang yang diberikan
  kepadanya, menimpa apa pun yang tinggal di sebelahnya — catatan
  kembali di stack, buku catatan allocator di heap.
- **Penyewa yang sudah pindah.** Sebuah blok heap dikembalikan, lalu
  dipakai lagi — pada saat itu mungkin sudah disewakan ulang ke
  bagian lain program, jadi dua pemilik menulis di satu ruangan.
- **Tumpukan yang kehabisan.** Rekursi tanpa syarat berhenti
  mendorong nampan stack sampai ruangan stack habis.

> [!IMPORTANT]
> Perhatikan apa yang *bukan* crash. Ia bukan program yang
> "memutuskan" untuk berhenti, dan ia bukan bukti bahwa siapa pun
> menyerang apa pun. Ia adalah gejala: momen terlihat ketika cacat
> yang tak terlihat — pemeriksaan yang hilang, ukuran yang salah,
> masa hidup yang rusak — akhirnya menyentuh aturan perangkat keras.
> Kebanyakan crash adalah program yang tersandung tali sepatunya
> sendiri. Yang mana yang lebih dari itu adalah pengukuran, bukan
> tebakan, dan
> [Apa Sebenarnya Sebuah Crash](exploit-dev/memory-corruption/what-a-crash-really-is.id.md)
> mengajarkan persis pengukuran itu.

Bagaimana cacat semacam itu *ditemukan* sebelum pengguna yang menemukannya? Salah
satu instrumen besar bidang ini adalah <mark>fuzzer</mark>: program yang memberi
makan target dengan sejumlah besar masukan yang dihasilkan dan dimutasi dan
mengawasi crash, menyimpan setiap masukan yang menghasilkannya. Sebuah fuzzer bisa
menghasilkan ribuan crash dalam semalam — tetapi jumlah crash bukanlah jumlah bug,
karena satu cacat bisa disandung oleh seribu masukan berbeda. Menyortir tumpukan itu
menjadi cacat-cacat yang berbeda adalah disiplinnya sendiri, dan ia dimulai dari
momen beku yang telah diajarkan bab ini untuk kamu gambarkan: alamat yang gagal,
akses yang gagal, dan meja register, tertangkap di tengah kejatuhan.

```diff
- A crash means the program was attacked, or is badly broken beyond repair
+ A crash is a symptom — the machine stopping a process that broke the memory rules; the defect behind it is the finding
```

## Kesalahpahaman yang dipensiunkan bab ini

> **Ide besar:** Program bukanlah ikonnya, RAM bukanlah penyimpanan, dan menutup jendela tidak sama dengan proses yang berakhir — kebingungan kecil, masing-masing dengan harga praktis.

- **"Program adalah ikonnya / jendelanya."** Ikon adalah peluncur,
  jendela adalah sesuatu yang mungkin digambar (atau tidak) oleh
  satu proses. Program adalah berkas berisi instruksi dan data;
  proses adalah wujud hidupnya. Proses latar berjalan tanpa jendela
  sama sekali.
- **"RAM lebih banyak membuat program lebih cepat, titik."** Memori
  adalah ruangan, bukan kecepatan. Proses yang punya ruangan luang
  tidak mendapat apa pun dari ruangan tambahan; proses yang sempit
  ruangannya menghabiskan hidupnya meminta OS mengocok halaman ke
  disk dan kembali — dan *itulah* kelambatan yang dirasakan orang.
- **"Bahasa yang diinterpretasikan bukanlah program sungguhan."**
  Interpreter adalah program sungguhan yang mengeksekusi kode mesin
  sungguhan, dan instruksi serta data program yang diinterpretasikan
  sama nyatanya dengan milik siapa pun. Perbedaannya adalah siapa
  yang menerjemahkan, dan kapan — tidak ada hubungannya dengan
  kenyataan.
- **"Ketika aku menutupnya, ia hilang."** Menutup jendela meminta
  sebuah proses untuk berakhir; proses juga bisa bertahan, memulai
  ulang dirinya sendiri, atau berjalan sebagai layanan tanpa jendela
  untuk ditutup. Daftar proses, bukan layar, adalah kebenaran
  tentang apa yang sedang berjalan.

## Bab ini dalam satu halaman

> **Ide besar:** Sebuah program adalah instruksi plus data; sebuah proses adalah program itu dalam keadaan hidup di dalam dinding yang dibangun dan dijaga OS.

- Sebuah **program** adalah <mark>instruksi</mark> plus
  <mark>data</mark>, tersimpan sebagai berkas. Manusia menulisnya
  sebagai <mark>kode sumber</mark>; prosesor hanya mengeksekusi
  <mark>kode mesin</mark>.
- Penerjemahan terjadi satu kali di muka (**dikompilasi**), langkah
  demi langkah pada waktu berjalan (**diinterpretasikan**), atau
  dalam dua tahap melalui **bytecode** (**hibrida**).
- Sebuah **proses** adalah program yang sedang berjalan: <mark>ruang
  alamat</mark>-nya sendiri, keadaannya sendiri, masa hidupnya
  sendiri, diidentifikasi oleh <mark>ID proses</mark>.
- Pada peluncuran OS membaca berkas, membuat proses, dan
  **loader**-nya menempatkan kode, data, dan library ke dalam ruang
  yang segar sebelum instruksi pertama berjalan.
- Memori dizonakan: **kode** (eksekusi, tidak pernah tulis),
  **data hanya-baca**, **data** (variabel global), **heap** (diminta,
  manual, bertahan), dan **stack** (otomatis, per pemanggilan,
  membersihkan diri) — semuanya diberikan dalam **halaman** yang
  membawa **izin**.
- **Register** adalah meja prosesor; **instruction pointer** di atasnya
  memutuskan apa yang terjadi berikutnya.
- Sebuah proses menjangkau dunia luar hanya dengan meminta:
  **system call** kepada OS, dan **handle** (file descriptor) yang
  menamai hal-hal yang diberikan kepadanya.
- **Thread** menggandakan pekerja di dalam satu proses, berbagi
  memori dan menyimpan stack privat.
- Sebuah **crash** adalah perangkat keras dan OS yang menegakkan
  peta: akses yang dilarang aturan, disampaikan sebagai signal,
  mengakhiri proses.

## Glosarium: bab ini dalam satu halaman

> **Ide besar:** Setiap istilah di sini menamai bagian dari satu gambaran: sebuah program, hidup sebagai proses, di dalam memori berdindingnya.

| Istilah | Arti satu baris |
|------|------------------|
| Program | Instruksi plus data, tersimpan sebagai berkas |
| Kode sumber | Bentuk program yang bisa dibaca manusia |
| Kode mesin | Bentuk instruksi numerik yang dieksekusi prosesor |
| Compiler | Program yang menerjemahkan kode sumber ke kode mesin sebelumnya |
| Interpreter | Program yang melaksanakan kode sumber langkah demi langkah pada waktu berjalan |
| Bytecode | Bentuk terjemahan antara, yang dieksekusi oleh mesin virtual |
| Executable | Berkas dalam bentuk kode mesin, siap dimuat OS |
| Proses | Wujud berjalan dari sebuah program |
| ID proses (PID) | Nomor yang diberikan OS kepada proses untuk membedakannya |
| Sistem operasi (OS) | Perangkat lunak yang memiliki perangkat keras dan mengelola proses |
| Loader | Bagian yang menempatkan kode, data, dan library program ke dalam memori |
| Library | Bundel kode siap pakai yang dipakai bersama banyak program |
| Ruang alamat | Rentang alamat privat yang boleh dipakai sebuah proses |
| Peta memori | Tata letak wilayah-wilayah di dalam ruang alamat |
| Halaman | Blok berukuran tetap (umumnya 4096 byte) tempat memori diberikan |
| Izin | Aturan baca / tulis / eksekusi yang melekat pada setiap halaman |
| Variabel global | Nilai di wilayah data, bertahan sepanjang hidup proses |
| Heap | Memori yang diminta pada waktu berjalan dan dikembalikan secara eksplisit |
| Allocator | Pengelola yang membagikan dan mengambil kembali blok heap |
| Stack | Tumpukan frame yang mengorganisasikan pemanggilan fungsi |
| Frame stack | Nampan satu pemanggilan: variabel lokalnya dan catatan kembalinya |
| Fungsi | Potongan pekerjaan bernama yang bisa dipanggil kode lain |
| Pointer | Variabel yang nilainya adalah sebuah alamat |
| Register | Salah satu dari beberapa slot penyimpanan prosesor yang cepat |
| Instruction pointer | Register yang menyimpan alamat instruksi berikutnya |
| Stack pointer | Register yang menunjuk ke puncak stack saat ini |
| Rekursi | Fungsi yang memanggil dirinya sendiri; rekursi lepas kendali menghabiskan stack |
| System call | Permintaan formal dari sebuah proses kepada OS |
| File descriptor | Handle bilangan bulat kecil yang menamai berkas atau koneksi yang terbuka |
| Thread | Garis eksekusi di dalam proses, berbagi memorinya |
| Race condition | Bug yang hasilnya bergantung pada waktu tak terkendali antar thread |
| Signal | Interupsi bernama dari OS yang menyampaikan peristiwa (seperti fault) ke proses |
| Fuzzer | Program yang memberi makan masukan hasil generasi ke target dan mengawasi crash |

## Sumber & referensi

- Linux man-pages, *execve(2)* — apa yang dilakukan OS ketika sebuah
  program dimulai, dari sumber primernya: https://man7.org/linux/man-pages/man2/execve.2.html
- Linux man-pages, *proc(5)* — filesystem `/proc`, termasuk peta
  memori per proses (`/proc/<pid>/maps`) di balik tata letak bab ini:
  https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html
- Linux man-pages, *syscalls(2)* — daftar system call dan bagian
  manual yang mendokumentasikan masing-masing: https://man7.org/linux/man-pages/man2/syscalls.2.html
- Linux man-pages, *malloc(3)* dan *free(3)* — kontrak allocator heap
  dengan program: https://man7.org/linux/man-pages/man3/malloc.3.html
- POSIX.1 (IEEE Std 1003.1), *The Open Group Base Specifications* —
  standar yang mendefinisikan proses, file descriptor, dan aliran
  standar di seluruh sistem mirip-Unix: https://pubs.opengroup.org/onlinepubs/9699919799/
- Microsoft Learn, *Processes and Threads* — konsep yang sama
  (proses, thread, ruang alamat) yang didokumentasikan untuk Windows:
  https://learn.microsoft.com/en-us/windows/win32/procthread/processes-and-threads
- Microsoft Learn, *Virtual Address Space* — bagaimana rentang alamat
  privat proses Windows diorganisasikan:
  https://learn.microsoft.com/en-us/windows/win32/memory/virtual-address-space
- Python Software Foundation, *The Python Tutorial* dan dokumentasi
  modul `dis` — langkah kompilasi-ke-bytecode CPython, dari sumbernya:
  https://docs.python.org/3/library/dis.html

--- *Part of Muse-Red by adip (adiprmx) — the original library at
github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL)
v1.0.*
