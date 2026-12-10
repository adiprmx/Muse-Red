# Membaca Biner

*Anda di sini: Library ▸ Rekayasa Balik ▸ Langkah Pertama — naik ke [indeks Langkah Pertama](README.id.md) · [cabang Rekayasa Balik](../README.id.md) · [pintu depan Library](../../README.id.md)*

**Tingkat:** <kbd>Mendalami</kbd> — mengasumsikan fondasi batang (bab Library 01–03); setiap istilah baru tetap dijelaskan saat pertama kali dipakai.

```mermaid
flowchart LR
    A["Library"]
    B["Rekayasa Balik"]
    C["Langkah Pertama"]
    D["Membaca Biner"]
    A --> B --> C --> D
```

Seseorang menyerahkan sebuah berkas kepada Anda. Ia adalah program — sebanyak itu Anda tahu — tetapi tidak ada kode sumber, tidak ada manual, dan tidak ada yang bisa ditanya. Apa yang dilakukannya? Bab ini mengajarkan cara perekayasa balik memikirkan pertanyaan itu: bukan sekantong trik alat, melainkan disiplin mengajukan pertanyaan hati-hati dalam urutan hati-hati, di mana setiap jawaban adalah bukti dan setiap kesimpulan dapat diperiksa. Di akhir, Anda akan tahu apa sebenarnya biner itu, bagaimana strukturnya sendiri menceritakan apa yang ingin dilakukannya, dan bagaimana menjalankan putaran — hipotesis, bukti, hipotesis yang direvisi — yang mengubah berkas buram menjadi berkas yang dipahami.

**Sebelum Anda mulai:** Anda membutuhkan berkas Anda sendiri untuk berlatih (program kecil apa pun yang Anda berhak periksa — yang Anda kompilasi sendiri adalah yang ideal), terminal Linux, dan fondasi batang: apa itu proses, apa itu stack dan heap, dan cara membaca heksadesimal. Tidak ada berkas target yang disertakan dengan bab ini; pembaca selalu bekerja pada berkasnya sendiri.

**Rujukan lengkapnya:** bab ini adalah penjelas pendamping untuk [General Reverse Engineering](../../../Arsenal/reverse-engineering/reverse-engineering-general/SKILL.md), skill yang memuat alur kerja lengkap, tabel keputusan, dan standar pelaporan. Semua di sini konsisten dengannya; di mana bab ini menyederhanakan untuk pengajaran, skill adalah otoritasnya.

> [!NOTE]
> **Sekilas:**
> Seseorang menyerahkan berkas tanpa sumber dan tanpa manual, dan bab ini mengajarkan disiplin yang menutup celah itu.
> Percayai hanya yang bisa Anda verifikasi, bekerja dari yang murah dan aman menuju yang mahal dan invasif, dan tuliskan semuanya.
> Anda akan membaca wadahnya sebelum kodenya — format, header, section, string, import, simbol.
> Lalu Anda bekerja dalam dua pandangan dan dua mode sampai model perilaku bisa meramalkan program pada masukan baru.

## 1. Situasinya: berkas yang tidak Anda tulis
> **Ide besar:** Celah antara program yang berjalan dan semua yang tidak Anda ketahui tentangnya ditutup dengan bukti, bukan tebakan.


Perekayasaan balik dimulai dengan celah. Di satu sisi ada program yang ada dan berjalan — Anda dapat memegang berkasnya. Di sisi lain ada semua yang tidak Anda ketahui: apa yang dilakukannya dengan masukannya, apa yang diputuskannya, apa yang disembunyikannya, apakah ia dapat dipercaya. Pekerjaannya adalah menutup celah itu dengan bukti sampai Anda dapat berkata, secara akurat dan dengan pembuktian, "program ini berperilaku seperti ini."

Tiga kebiasaan memisahkan pekerjaan itu dari tebakan, dan mereka mengalir melalui semua yang ada di bab ini.

Pertama, **berkas adalah kebenaran, dan ia tidak berpihak pada Anda.** Program tidak peduli apakah Anda memahaminya. Sebagian program hanya acuh; beberapa secara aktif menipu, dibangun untuk menyesatkan pemeriksa. Apa pun itu, Anda memercayai apa yang dapat Anda verifikasi — byte yang Anda baca, perilaku yang Anda amati — dan Anda melabeli segala lainnya sebagaimana adanya: hipotesis.

Kedua, **bekerja dari yang murah dan aman menuju yang mahal dan invasif.** Melihat struktur berkas tidak berbiaya dan tidak berisiko. Menjalankannya berbiaya sandbox dan berisiko apa pun yang diputuskannya untuk dilakukan. Menambalnya — mengubah byte-nya untuk melihat apa yang terjadi — adalah langkah paling invasif dari semua. Sesi yang baik membelanjakan pengamatan murahnya lebih dulu, karena mereka memutuskan di mana yang mahal layak dibelanjakan.

Ketiga, **tulis semuanya selagi berjalan.** Wawasan yang tidak Anda catat adalah wawasan yang akan Anda turunkan ulang minggu depan, atau lebih buruk, salah ingat sebagai fakta. Analis profesional menyimpan folder kasus: berkas asli tak tersentuh, hash-nya tercatat, catatan yang memisahkan apa yang *diamati* dari apa yang *disimpulkan*. Ini bukan birokrasi. Inilah yang membuat kesimpulan Anda dapat diperiksa — oleh kolega, oleh peninjau, oleh Anda sendiri dalam tiga bulan.

> [!CAUTION]
> **Gerbangnya:** Satu aturan berdiri di atas kebiasaan-kebiasaan itu: **periksa hanya apa yang Anda berhak periksa.** Program Anda sendiri, program yang Anda ditugaskan untuk menilai, dan tantangan yang dibangun untuk tujuan itu (komunitas menyebut target latihan kecil *crackme*) adalah sasaran yang sah. Sistem, akun, atau data orang lain adalah pertanyaan izin yang baru, setiap kali. Gerbang otorisasi skill ada karena teknik-teknik dalam bab ini kuat tepat di tempat mereka sah.

## 2. Apa sebenarnya biner itu
> **Ide besar:** Biner adalah angka yang sangat panjang dengan sebuah struktur — wadahnya bercerita sebelum kodenya berbicara.


### 2.1 Byte lebih dulu: semuanya adalah angka

Buka berkas apa pun — foto, lagu, program — dengan alat yang menunjukkan byte mentah, dan Anda akan melihat hal yang sama: baris-baris angka, biasanya ditulis dalam heksadesimal (basis 16), di mana setiap byte adalah nilai dari 0 sampai 255. Tidak ada perbedaan mendasar antara berkas teks dan berkas program pada tingkat ini. Perbedaannya ada pada *siapa yang menafsirkan byte, dan bagaimana*. Editor teks menafsirkannya sebagai karakter. Prosesor menafsirkannya sebagai instruksi. Berkas program hanyalah berkas yang byte-nya disusun sedemikian rupa sehingga prosesor dapat menafsirkannya sebagai program.

Anda dapat melihat ini sendiri. Pada berkas latihan Anda sendiri:

```bash
xxd sample | head -n 20
```

`xxd` mencetak setiap byte sebagai dua digit heksadesimal, dengan byte yang sama ditampilkan sebagai karakter di sebelah kanan di mana mereka kebetulan dapat dicetak. Byte pertama berkas program tidak akan tampak seperti teks, dan itu memang diharapkan — mereka adalah header, yang segera kita bahas.

> Pegang gambaran ini selama seluruh bab: **biner adalah angka yang sangat panjang dengan sebuah struktur**, dan setiap alat yang akan Anda temui adalah cara melihat struktur itu pada tingkat yang dapat dipikirkan manusia.

### 2.2 Program bukanlah seluruh berkas

Asumsi wajar pemula adalah bahwa berkas yang dapat dieksekusi adalah kode mesin dari byte pertama sampai terakhir. Ia hampir tidak pernah begitu. Berkas program nyata adalah *wadah*: ia memuat kode mesin, ya, tetapi juga data bawaan program (pesannya, tabelnya, gambarnya), instruksi untuk sistem operasi tentang cara memuatnya ke memori, daftar fungsi luar yang bermaksud dipinjamnya, dan sering kali informasi sisa dari pembangunannya sendiri — kadang termasuk nama bagian-bagian internalnya.

Ini kabar yang sangat baik. Struktur wadah terstandardisasi, terdokumentasi, dan dapat dibaca tanpa menjalankan apa pun. Sebelum Anda membaca satu instruksi pun, wadah akan memberi tahu Anda jenis program apa ini, apa yang mampu dilakukannya, dan di mana bagian-bagiannya tinggal. Triase — pandangan pertama yang terstruktur — sebagian besar adalah membaca wadah.

### 2.3 Format: tiga wadah besar, dan yang ganjil-ganjil

Tata letak wadah adalah *format berkas*-nya. Format diumumkan oleh byte pertama berkas, yang disebut <mark>magic</mark>-nya: tanda tangan yang ditetapkan spesifikasi format, yang mengidentifikasi format terlepas dari nama berkas. Percayai magic, tidak pernah ekstensi — mengganti nama berkas tidak mengubah apa pun tentang apa isinya.

Tiga format yang mencakup sebagian besar yang akan ditemui pemula:

**ELF** (Executable and Linkable Format) adalah format program standar di Linux, di sebagian besar sistem mirip Unix, di sisi native Android, dan di dalam perangkat tertanam yang tak terhitung. Magic-nya adalah empat byte `7F 45 4C 46`, yang mengeja `\x7fELF`. Berkas ELF menyatakan, dalam header-nya, prosesor untuk apa ia dibangun, apakah ia program 32-bit atau 64-bit, *endianness*-nya (urutan ia menulis angka multi-byte — fakta kecil yang merusak setiap pembacaan berikutnya jika Anda keliru), dan alamat tempat eksekusi dimulai.

**PE** (Portable Executable) adalah format Windows, untuk aplikasi (`.exe`) maupun library (`.dll`). Ia dimulai dengan huruf `MZ` — tanda tangan yang lebih tua dari Windows itu sendiri, dipertahankan demi kompatibilitas — dan menunjuk ke depan ke header aslinya, ditandai `PE\0\0`. Berkas PE membawa tambahan yang luar biasa kaya: tabel import, tabel export, dan bagian *resources* yang dapat memuat ikon, menu, manifes, dan kadang seluruh berkas tertanam.

**Mach-O** adalah format macOS dan iOS. Header-nya dimulai dengan nilai magic seperti `FE ED FA CF` untuk berkas 64-bit, dan alih-alih satu tabel bagian ia membawa daftar *load command* — instruksi ke dynamic linker sistem tentang apa yang dipetakan dan ditautkan. Mach-O "universal" atau *fat* membundel beberapa program lengkap, satu per keluarga prosesor, dalam satu berkas; pekerjaan pertama analis adalah memilih irisan yang tepat.

Di luar tiga besar, Anda akan menemui:

- **Citra firmware mentah**: perangkat lunak router, kamera, dan mikrokontroler, sering tanpa header yang berarti sama sekali — hanya kode dan data yang disusun untuk chip tertentu, kadang berisi seluruh sistem berkas berisi berkas ELF biasa di dalamnya. Pekerjaan firmware dimulai dengan menemukan dan mengekstrak potongan-potongannya, lalu memperlakukan setiap potongan secara normal.
- **Bytecode terkelola**: program untuk runtime .NET, Java, atau Python. Ini bukan kode mesin untuk prosesor fisik melainkan untuk prosesor khayalan terstandardisasi, dan mereka mempertahankan jauh lebih banyak nama dan struktur program asli. Mereka biasanya jauh lebih mudah dibaca — langkah yang tepat adalah decompiler untuk runtime itu, bukan alat kode native.
- **Modul WebAssembly** (magic `\0asm`): bytecode ringkas untuk browser dan seterusnya, dengan import dan export eksplisit dan struktur yang luar biasa bersih.
- **Skrip dan bundel**: program teks (shell, JavaScript, Lua) yang kadang dikemas ke bundel yang mengekstrak dirinya. Loader yang terlihat jarang merupakan logikanya; bongkar lebih dulu.

Format menentukan alat, kisah pemuatan, dan asumsi pertama analis. Mengidentifikasinya dengan benar adalah temuan pertama setiap pengerjaan, dan membutuhkan hitungan detik — itulah sebabnya melewatkannya begitu memalukan ketika terjadi.

```diff
- Percayai ekstensi berkas untuk mengatakan apa isi berkas
+ Percayai byte magic — mengganti nama berkas tidak mengubah apa pun tentang apa isinya
```

### 2.4 Header: daftar isi

Setiap format terstruktur dimulai dengan <mark>header</mark>: deskripsi bertata letak tetap tentang berkas yang mengikutinya. Baca header seperti Anda membaca halaman judul buku beserta daftar isinya. Ia memberi tahu Anda formatnya, prosesor sasarannya, ukuran kata (32 atau 64 bit — ini menentukan seberapa besar sebuah alamat, dan karenanya bagaimana setiap struktur dalam berkas harus diukur), endianness, jenis berkas (program yang dapat dijalankan, library yang dimaksudkan untuk dipinjam, atau berkas objek perantara), dan <mark>entry point</mark>: alamat instruksi pertama yang akan dijalankan sistem.

Item terakhir itu layak mendapat jeda. Entry point jarang merupakan fungsi "main" program yang akan dikenali pemrogram. Ia adalah rutinitas awal kecil yang disediakan toolchain, yang menyiapkan lingkungan — mempersiapkan library pinjaman, menjalankan penginisialisasi — dan baru kemudian memanggil logika utama pemrogram. Mengikuti jalan dari entry point ke main adalah salah satu tugas pemetaan pertama dalam analisis apa pun, karena membaca mesin penyiapan seolah ia adalah logika program adalah cara klasik membuang satu hari.

```mermaid
flowchart LR
    A["Berkas di disk: byte wadah"]
    B["Header: format, ukuran kata, entry point"]
    C["Section: peta halus milik linker"]
    D["Segment: peta loader dengan izin"]
    E["Loader memetakan segment ke memori"]
    F["Proses berjalan pada entry point"]
    A --> B --> C --> D --> E --> F
```

### 2.5 Section dan segment: dua peta wilayah yang sama

Berkas ELF atau PE dibagi menjadi wilayah bernama. Dua peta berbeda mendeskripsikannya, dan mencampuradukkan kedua peta adalah tersandung yang umum bagi pemula.

*Section* adalah pandangan linker — pembagian halus yang dipakai ketika program dirakit. Dalam berkas ELF Anda biasanya akan menemui:

- `.text` — kode mesin itu sendiri. Dapat dieksekusi, hanya-baca.
- `.rodata` — data hanya-baca: teks dan tabel konstan program. Di sinilah pesannya tinggal.
- `.data` — data yang dimulai dengan sebuah nilai dan dapat berubah selagi berjalan.
- `.bss` — ruang yang dicadangkan untuk data yang dimulai sebagai nol. Ia tidak menempati ruang dalam berkas (nol gratis dideskripsikan) tetapi menjadi memori nyata ketika dimuat.
- *PLT* dan *GOT* — bagian mesin kecil yang melaluinya panggilan ke fungsi library pinjaman diarahkan. Anda tidak akan membacanya lebih dulu, tetapi keberadaannya menjelaskan cara kerja import saat runtime.

*Segment* (dalam ELF, *program header*) adalah pandangan loader — wilayah lebih kasar, masing-masing berkata "petakan byte ini ke memori dengan izin ini: dapat dibaca, dapat ditulis, dapat dieksekusi, dalam kombinasi tertentu."

<mark>Izin</mark> adalah tempat kedua peta menjadi instrumen keamanan. Kode biasa dapat dibaca dan dieksekusi tetapi tidak dapat ditulis; data biasa dapat dibaca dan ditulis tetapi tidak dapat dieksekusi. Segment yang **sekaligus dapat ditulis dan dapat dieksekusi** tidak biasa dalam perangkat lunak jujur dan rutin dalam perangkat lunak yang mengubah dirinya atau yang packed — program bermaksud menulis byte lalu menjalankannya. Demikian pula, entry point yang mendarat di section ganjil, atau section yang ukurannya sangat tidak sepakat antar kedua peta, adalah temuan tersendiri. Anda belum membaca kode. Anda sedang membaca postur program, dan postur adalah bukti.

Mach-O membagi berkasnya menjadi segment dan section juga, dengan namanya sendiri; gagasannya — peta loader dengan izin, dan peta lebih halus dari bagian bernama — adalah sama.

### 2.6 Dua fakta kecil yang meracuni segalanya jika keliru

Dua fakta header layak mendapat peringatannya sendiri, karena setiap pengukuran berikutnya mewarisinya.

**Ukuran kata** adalah ukuran unit kerja alami prosesor — dan, yang penting secara praktis, ukuran sebuah alamat. Dalam program 64-bit alamat adalah 8 byte; dalam program 32-bit, 4. Setiap struktur data yang Anda rekonstruksi, setiap slot stack yang Anda hitung, setiap pointer yang Anda ikuti diukur dengan penggaris ini. Membaca program 64-bit dengan asumsi 32-bit dan tidak ada yang salah secara halus — *semuanya* salah, seragam, dengan cara yang dapat tampak seperti kompleksitas alih-alih kesalahan.

**Endianness** adalah urutan program menulis angka multi-byte ke memori: *little-endian* menyimpan byte paling tidak signifikan lebih dulu (hampir semua sistem Intel/AMD dan sebagian besar ARM), *big-endian* menyimpan byte paling signifikan lebih dulu (sebagian prosesor jaringan, arsitektur lama dan tertanam). Angkanya sendiri sama; urutan byte-nya dalam berkas terbalik di antara keduanya. Keliru endianness dan setiap konstanta yang Anda baca kacau — panjang 256 terbaca sebagai 16.777.216, nilai magic yang dikenali terbaca sebagai omong kosong.

> [!IMPORTANT]
> Kedua fakta dinyatakan dalam header, dan kebiasaan profesional adalah *memverifikasinya* terhadap sesuatu yang diketahui alih-alih sekadar memercayai pernyataan: temukan string yang alamatnya dirujuk kode, atau konstanta yang nilainya dapat Anda prediksi, dan periksa bahwa byte-nya sepakat dengan klaim header. Satu konstanta terverifikasi sejak awal bernilai satu hari men-debug model yang dibangun di atas penggaris yang salah. Disiplin triase skill — konfirmasi dari bukti header, verifikasi terhadap nilai yang diketahui — ada karena sejumlah mengejutkan target "sulit" ternyata hanyalah target biasa yang dibaca dengan salah satu dari dua fakta ini keliru.

Fakta ketiga bergabung dengan mereka pada sebagian arsitektur: *varian ABI* yang tepat — kesepakatan presisi tentang cara fungsi menyerahkan argumen (the *calling convention*; lihat Glosarium). Keluarga prosesor yang sama dapat membawa lebih dari satu kesepakatan semacam itu, terutama dalam pekerjaan tertanam. Ketika panggilan fungsi program tampak tidak masuk akal, konvensinya — bukan kodenya — adalah tersangka pertama.

```mermaid
flowchart TD
    A["3 · Kontak pertama: simpan, lalu lihat"]
    B["5 · String: program yang berbicara dalam tidurnya"]
    C["6 · Import: daftar tamu di pintu"]
    D["7 · Simbol: nama yang tertinggal, nama yang diambil"]
    E["8 · Disassembly dan dekompilasi: dua kejujuran"]
    F["9 · Putaran analis"]
    G["10 · Konfirmasi pada program yang tidak diubah"]
    H["14 · Model perilaku, dituliskan"]
    A --> B --> C --> D --> E --> F --> G --> H
```

## 3. Kontak pertama: simpan, lalu lihat
> **Ide besar:** Simpan lebih dulu: jika Anda tidak bisa membuktikan berkas mana tepatnya yang digambarkan temuan Anda, temuan itu tidak menggambarkan apa pun.


Fase pertama alur kerja berbiaya lima menit dan melindungi semua yang sesudahnya. Skill menyebutnya *intake and preservation* (penerimaan dan pelestarian), dan logikanya adalah forensik murni: jika Anda tidak dapat membuktikan tepatnya berkas mana yang dideskripsikan temuan Anda, temuan Anda tidak mendeskripsikan apa pun.

Bekerja pada salinan, dalam folder kerja Anda sendiri, pada berkas yang Anda berhak periksa:

```bash
mkdir -p case1
cp sample case1/sample
cd case1
sha256sum sample
ls -l sample
```

`sha256sum` menghitung <mark>hash SHA-256</mark> berkas — sidik jari sedemikian rupa sehingga perubahan apa pun pada berkas, bahkan satu byte, menghasilkan sidik jari berbeda. Catat ia, beserta ukuran berkas dan dari mana berkas berasal, dalam catatan Anda. Ini adalah identitas berkas untuk seluruh pengerjaan. Setiap klaim berikutnya — "pada alamat ini, program membandingkan…" — diam-diam berarti "dalam berkas dengan hash *ini*, pada alamat ini". Analis yang melewatkan hash pada akhirnya menemukan mereka telah mengkaji dua build berbeda dan menggabungkan temuannya menjadi fiksi.

Sekarang pertanyaan termurah di bidang ini: jenis berkas apa ini sebenarnya?

```bash
file sample
```

Perintah <kbd>file</kbd> membaca byte magic dan header, dan menjawab dengan format, prosesor, ukuran kata, dan sering lebih: apakah program ditautkan dinamis (ia meminjam library saat runtime) atau statis (ia membawa kode library di dalam dirinya), dan apakah ia telah *stripped* dari simbolnya (istilah yang dibahas §7). Satu baris keluaran, dan ia telah mengarahkan seluruh pendekatan Anda: prosesor memilih bahasa disassembler, gaya penautan memprediksi seberapa banyak kode pinjaman yang akan Anda temui, dan format memberi tahu alat header mana yang berlaku.

Untuk berkas ELF, alat header membayar perhatian lambat:

```bash
readelf -h sample
readelf -S sample
readelf -l sample
```

`readelf -h` mencetak header ELF: kelas (32/64-bit), pengkodean data (endianness), mesin (prosesor), jenis, dan alamat entry point. `readelf -S` mencantumkan section beserta ukuran dan izinnya. `readelf -l` mencantumkan segment — peta loader — beserta miliknya. Untuk berkas PE padanannya hidup di `objdump -x` dan penampil PE khusus; untuk Mach-O, di `otool`. Nama alat berbeda per format; pertanyaannya identik: *apa ini, untuk apa, bagaimana tata letaknya, dan di mana ia mulai?*

> [!TIP]
> Dua instrumen triase lagi termasuk dalam setengah jam pertama, dan masing-masing mendapat bagiannya sendiri di bawah: profil *entropi* program dan teksnya. <mark>Entropi</mark> — keacakan terukur dari byte-nya — menandai packing: section yang byte-nya mencetak skor dekat maksimum 8 bit per byte, dalam berkas dengan sedikit string terbaca dan sedikit import, adalah siluet klasik program yang kode aslinya terkompresi atau terenkripsi di dalam pembungkus. Perlakukan siluet itu sebagai keputusan pengarahan, bukan vonis: *jangan habiskan berjam-jam membaca byte packed secara statis; rencanakan membiarkannya membuka dirinya di bawah pengamatan, dan analisis apa yang keluar.* Perangkat lunak sah (penginstal, program yang membawa media besar) dapat mengenakan siluet yang sama, itulah sebabnya catatan merekam buktinya, bukan hanya kesimpulannya.

### 3.1 Folder kasus: kecil, membosankan, menentukan

Semua yang Anda hasilkan hidup dalam satu folder, tersusun dengan cara yang sama setiap kali, agar analis kedua — atau Anda, nanti, lelah — dapat menemukan apa pun tanpa bertanya. Tata letak yang dapat dipakai:

```text
case1/
  original/     the artefact, untouched, exactly as received
  work/         working copies, dumps, and patched experiments
  notes/        the daily log and the curated behaviour model
  scripts/      every script, hook, and solver used, as run
  traces/       tracer output, debugger logs, hook logs
  report.md     the final Evidence -> Finding -> Path report
```

Tiga aturan membuat folder itu layak disimpan. Yang asli tidak pernah dianalisis di tempat dan tidak pernah diubah; semua mutasi terjadi pada salinan di `work/`, masing-masing dengan hash-nya sendiri dan nama yang menyatakan apa yang dilakukan padanya. Dump dinamai menurut *momen* pengambilannya — `after-unpack`, `at-compare` — karena dump memori tanpa momennya adalah foto tanpa cap waktu. Dan versi alat dicatat saat pertama dipakai, satu baris per alat, karena keluaran decompiler berbeda antar versi dan temuan yang tidak dapat direproduksi sering kali hanyalah versi yang tidak tercatat. Folder bukanlah administrasi di sekitar pekerjaan. Pada pengerjaan apa pun yang lebih lama dari satu sore, folder *adalah* pekerjaannya — model dan laporan hanyalah dua halamannya yang paling terpoles.

## 4. Dua cara mengajukan pertanyaan
> **Ide besar:** Analisis statis dan dinamis adalah dua saksi dengan titik buta berlawanan — periksa silang keduanya sebelum memercayai salah satu.


Semua yang dilakukan analis adalah salah satu dari dua jenis pertanyaan.

**<mark>Analisis statis</mark>** mengajukan pertanyaan kepada berkas dalam keadaan diam. Apa strukturnya? Teks apa yang dimuatnya? Apa kata kode fungsi ini? Analisis statis melihat *seluruh* program — setiap jalur, termasuk yang berjalan setahun sekali atau hanya di mesin pesaing — tetapi ia tidak melihat nilai yang hidup. Ia tahu apa yang *dikatakan* kode, bukan apa *data* pada hari Selasa.

**<mark>Analisis dinamis</mark>** mengajukan pertanyaan kepada program selagi ia berjalan. Berkas apa yang benar-benar dibukanya? Apa yang dikirimnya di jaringan? Apa dua nilai pada momen ia memutuskan? Analisis dinamis melihat perilaku nyata dan nilai sebenarnya, tetapi hanya pada jalur yang kebetulan dipicu masukan Anda. Program mungkin punya ruangan yang tidak pernah Anda masuki.

Tidak satu pun adalah analisis yang "sebenarnya". Mereka adalah dua saksi dengan titik buta yang berlawanan, dan disiplin pusat keahlian ini adalah pemeriksaan silang: klaim dari satu saksi diperiksa terhadap yang lain sebelum dipercaya. Fungsi yang dikatakan decompiler adalah pemeriksa kata sandi dikonfirmasi dengan mengawasinya memutuskan, secara langsung, atas masukan benar dan salah. Perilaku yang diamati saat runtime dijelaskan dengan menemukan kode yang menghasilkannya. Ketika kedua saksi tidak sepakat — dan mereka akan — ketidaksepakatan itu bukanlah masalah; ia adalah momen paling informatif dalam sesi, karena salah satu asumsi Anda salah dan mencari tahu yang mana adalah kemajuan.

Urutannya juga penting. Statis lebih dulu, karena ia aman dan karena ia memberi tahu Anda apa yang harus diawasi. Dinamis kedua, dalam <mark>sandbox</mark> — lingkungan terisolasi yang dapat dibuang tanpa data nyata dan tanpa kredensial nyata — karena menjalankan program tak dikenal berarti membiarkannya bertindak, dan tindakan pertamanya adalah pilihannya sendiri, bukan pilihan Anda. Satu pengecualian membuktikan aturan: program packed membalik urutan, karena konten statisnya adalah pembungkus; di sana, jalannya program secara dinamis dengan hati-hati datang lebih awal, murni untuk mendapatkan program aslinya, dan analisis statis berlanjut pada apa yang dihasilkan jalannya program itu.

> [!WARNING]
> Pegang metafora saksi dan Anda akan menghindari dua kesalahan endemik bidang ini: memercayai pembacaan statis yang akan dikoreksi runtime dalam semenit, dan menggeneralisasi pengamatan dinamis ("ia menyambung ke alamat ini") menjadi klaim tentang semua jalannya program, padahal Anda melihat tepat satu jalannya program, pada satu masukan, dalam satu lingkungan. Setiap klaim dinamis dalam laporan yang baik menamai masukan dan lingkungannya. Perilaku tanpa masukan yang dinyatakan tidak dapat direproduksi, dan apa yang tidak dapat direproduksi belum merupakan pengetahuan.

### 4.1 Sandbox, dipilih dengan sengaja

Pekerjaan dinamis layak mendapat satu paragrafnya sendiri, karena lingkungan adalah bagian dari bukti. Sandbox bawaan untuk alur kerja ini adalah mesin virtual dengan empat sifat: **tidak ada data nyata dan tidak ada kredensial nyata di dalamnya** (apa pun yang dapat dibaca target harus diasumsikan dapat dibaca dalam laporan Anda); **jaringan terisolasi atau ditenggelamkan** (tindakan jaringan pertama target seharusnya adalah pengamatan, bukan insiden — akses jaringan nyata hanya ketika lingkup secara eksplisit menamainya); **snapshot diambil selagi bersih** (bekukan keadaan tak tersentuh sebelum jalannya program pertama, agar setiap eksperimen dapat dimulai ulang dari meja yang diketahui); dan **folder bersama dan clipboard dinonaktifkan atau hanya-baca** (tidak ada jalur data tak sengaja ke dua arah).

Dua pengaturan lebih kecil lebih penting daripada yang diharapkan pemula. *Jam* sandbox adalah masukan: program yang berperilaku menurut tanggal — dan logika bergating tanggal adalah pola terdokumentasi — akan memberikan bukti berbeda pada hari berbeda, jadi catat jam dan zona waktu setiap jalannya program. Dan *residu instrumentasi* juga adalah lingkungan: jalannya program yang dibuat dengan hook disuntikkan dan byte ditambal adalah lingkungan berbeda dari jalannya program yang bersih, dan catatan harus menyatakan lingkungan mana menghasilkan klaim mana. Tidak satu pun dari ini adalah upacara. Inilah yang membuat kalimat "program melakukan X" berarti hal yang sama bagi analis yang menjalankan ulang pekerjaan Anda bulan depan.

## 5. String: program yang berbicara dalam tidurnya
> **Ide besar:** String adalah klaim, bukan kesimpulan — rujukan silang adalah jembatan dari string menuju pengetahuan.


Pertanyaan konten pertama hampir selalu: teks yang dapat dibaca manusia apa yang dimuat berkas ini? Program membawa pesannya serta — prompt yang dicetaknya, kesalahan yang dapat dilaporkannya, path berkas yang diketahuinya, alamat yang mungkin dihubunginya. Mengekstrak teks itu adalah pandangan dalam termurah yang ada:

```bash
strings sample | less
strings -n 6 sample | sort -u | head -n 100
strings -e l sample | head -n 50
```

Perintah <kbd>strings</kbd> memindai berkas untuk rangkaian karakter yang dapat dicetak. `-n` menetapkan panjang rangkaian minimum (rangkaian lebih pendek sebagian besar adalah derau). Perintah ketiga lebih penting daripada kelihatannya: `-e l` meminta teks little-endian 16-bit — pengkodean yang umum dipakai program Windows dan perangkat lunak terinternasionalisasi. Lewatkan ia dan seluruh kelas teks program tidak terlihat bagi Anda; daftar triase skill berkata "kedua pengkodean" tepat karena alasan ini.

Keluaran mentah adalah tumpukan jerami. Langkah analis adalah *mengelompokkan*: kelompokkan apa yang Anda temukan menurut tema dan tanyakan apa yang disiratkan setiap kelompok.

- **Pesan untuk pengguna** membuat sketsa fitur program dan mode kegagalannya. Pesan kesalahan adalah rambu ke sebuah cabang: di suatu tempat dalam kode ada kondisi yang menghasilkannya.
- **Format string** — teks dengan placeholder seperti `%s` atau `%d` — diam-diam berharga: mereka memberi tahu Anda tipe nilai yang hendak dicetak program, yang memberi tahu Anda apa nilai-nilai itu *adalah*.
- **Path berkas dan nama konfigurasi** memetakan permukaan program: apa yang dibacanya, apa yang ditulisnya, di mana ia tinggal.
- **Alamat, nama host, dan fragmen protokol** memetakan maksud jaringannya — sebagai permukaan untuk dicatat, bukan sebagai tempat untuk dikunjungi; menghubunginya adalah keputusan lingkup, bukan langkah analisis.
- **Sisa versi dan pembangunan** — banner compiler, string versi library, kadang path mesin pembangunan dalam informasi debug — menanggali dan menyidikjari pembangunan program.

Lalu disiplinnya: **string adalah klaim, bukan kesimpulan.** Program memuat string yang tidak pernah mereka pakai, string yang ditanam sebagai umpan, dan string milik kode library pinjaman yang tidak ada hubungannya dengan tujuan program itu sendiri. Jembatan dari string ke pengetahuan adalah <mark>cross-reference</mark> (rujukan silang, xref): daftar tempat dalam kode yang merujuk string itu. Disassembler membangun indeks ini untuk Anda. Pesan sukses dan gagal sebuah program, diikuti ke satu fungsi yang merujuk keduanya, telah menemukan lebih banyak validator daripada teknik tunggal lain mana pun dalam bab ini. Sebaliknya, string tanpa rujukan silang adalah rumor; catat dan lanjutkan.

> [!NOTE]
> Dan ketika hampir tidak ada string sama sekali? Itu juga temuan. Program substansial dengan segelintir string terbaca sedang menyembunyikan teksnya — packed, atau mendekode string-nya saat runtime dari gumpalan terenkode. Catatan Anda harus menyatakan demikian, karena ia mengarahkan ulang seluruh sesi menuju rencana dinamis bongkar-dan-amati.

### 5.1 Mengikuti string pulang

Karena langkah string-ke-kode begitu sentral, inilah ia dengan kecepatan berjalan, dengan penalaran dibuat eksplisit.

Anda telah mengelompokkan string dan satu di antaranya penting bagi pertanyaan Anda — katakanlah, pesan kesalahan yang dicetak program ketika pemeriksaan gagal. Dalam disassembler Anda meminta rujukan silang string itu: daftar alamat yang instruksinya merujuk alamat string. Biasanya daftarnya pendek — sering satu fungsi tunggal. Fungsi itu kini tersangka utama Anda, dan penalarannya layak dinyatakan dengan presisi: kode yang mencetak "pemeriksaan gagal" adalah kode yang *tahu* pemeriksaan gagal, jadi keputusan yang menghasilkan kegagalan berada di atau dekat kode itu. Anda belum membuktikan fungsi itu adalah validator. Anda telah mendapatkan hak untuk membacanya lebih dulu.

Di dalam fungsi, Anda bekerja mundur dari pesan. Panggilan cetak adalah akhir sebuah cabang; ikuti cabang ke lompatan bersyarat yang memilihnya; perbandingan yang memberi makan lompatan itu adalah keputusan; nilai yang memberi makan perbandingan adalah kisahnya. Setiap langkah kecil, dapat diperiksa, dan dapat dibalikkan dalam catatan Anda. Bandingkan ini dengan alternatifnya — membuka program di entry point-nya dan membaca maju melalui kode penyiapan, kode library, dan fitur tak terkait, berharap tiba di bagian menarik dengan stamina. Pada program apa pun yang lebih besar dari mainan, stamina kalah. Pencarian berjangkar — string, import, konstanta, masing-masing diikuti pulang melalui rujukan silang — adalah cara profesional membuat biner besar dapat ditangani, dan ia adalah kebiasaan, bukan bakat: *jangan pernah membaca secara linear apa yang dapat Anda temukan dengan rujukan.*

Langkah yang sama bekerja terbalik. Fungsi yang Anda curigai (ia memanggil rutinitas perbandingan; ia berputar atas byte masukan) dapat diinterogasi dengan string yang *dirujuknya*: pesan kesalahan menghitung mode kegagalannya satu per satu, dan format string dapat menyerahkan tipe variabelnya kepada Anda. Narasi berjalan ke dua arah, dan indeks rujukan silang adalah kamus antara teks dan kode.

## 6. Import: daftar tamu di pintu
> **Ide besar:** Tabel import adalah pernyataan kemampuan: ia menyebut siapa yang diundang, bukan siapa yang berdansa.


Program tidak memuat semua yang dibutuhkannya. Ia meminjam: sistem operasi membuka berkasnya, library-nya mengenkripsi datanya, memformat keluarannya, menyelesaikan nama jaringannya. Peminjaman dinyatakan, di muka, dalam *tabel import* berkas: daftar fungsi luar yang bermaksud dipanggil program, menurut nama.

Baca <mark>daftar import</mark> sebagai pernyataan kemampuan. Sebelum satu instruksi pun dibaca, daftar tamu memberi tahu Anda jenis pesta apa ini:

- Fungsi berkas dan direktori: program bekerja dengan berkas. (Tidak mengherankan — sebagian besar begitu.)
- Fungsi jaringan — pembuatan socket, koneksi, penyelesaian nama: program berbicara. Kepada siapa adalah pertanyaan berikutnya; *bahwa* ia berbicara sudah merupakan fakta.
- Fungsi kriptografi: sesuatu dienkripsi, di-hash, atau ditandatangani.
- Fungsi proses dan memori jenis tertentu — membuat proses, menulis ke memori proses lain, mengubah izin memori: kemampuan yang diasosiasikan dengan loader dan injeksi, yang layak mendapat pandangan lebih lambat dalam program apa pun yang tidak punya alasan jelas untuk memilikinya.
- Fungsi waktu dan kueri lingkungan yang berkerumun dekat awal program: mungkin tak bersalah, mungkin program memeriksa apakah ia sedang diawasi. Konteks yang memutuskan, dan §10.1 kembali ke hal ini.

Untuk berkas ELF, tabel simbol dinamis adalah tempat import tinggal:

```bash
readelf --dyn-syms sample
objdump -T sample
```

> [!NOTE]
> Keduanya mencetak simbol dinamis — nama yang diimpor program (ditandai sebagai tidak terdefinisi, `UND`, karena kodenya tinggal di tempat lain) dan yang diekspornya untuk orang lain. Perintah terkait, `ldd sample`, bertanya kepada loader sistem library mana yang akan dimuat — berguna, tetapi catat dengan jujur bahwa `ldd` bekerja dengan melibatkan loader, jadi pada berkas yang tidak Anda percayai, lebih baik pemeriksa hanya-baca di atas; mereka tidak pernah mengeksekusi apa pun.

Dua peringatan menjaga analisis import tetap jujur. Pertama, **import menunjukkan kemampuan, bukan perilaku**: fungsi pinjaman mungkin dipanggil sekali, pada jalur yang tidak pernah Anda picu, atau menjadi bagian library yang ditautkan program karena kebiasaan. Daftar tamu menyatakan siapa yang diundang, bukan siapa yang berdansa. Kedua, **daftar dapat ditipiskan dengan sengaja**: program mungkin mengimpor hampir tidak ada dan menyelesaikan sisanya saat runtime, menurut nama atau bahkan menurut hash nama, tepat agar bagian triase Anda ini kembali kosong. Sedikit import ditambah entropi tinggi ditambah sedikit string adalah siluet packing lagi — tiga sinyal lemah yang, ketika sepakat, menjadi keputusan pengarahan yang kuat.

Export adalah cerminnya, dan mereka penting ketika target Anda adalah library alih-alih program: tabel export adalah menu publik library, daftar hal yang ditawarkannya kepada pemanggil. Ketika library mengekspor fungsi dengan nama deskriptif, ia telah melakukan sebagian pemetaan permukaan Anda untuk Anda.

## 7. Simbol: nama yang tertinggal, nama yang diambil
> **Ide besar:** Biner yang di-strip adalah kota yang sama dengan papan nama jalan yang dicabut — metode navigasi Anda yang harus berubah, bukan kotanya.


Ketika program dibangun, bagian internalnya punya nama — nama fungsi pemrogram, nama variabel, nama berkas sumber. Pembangunan dapat menyimpan sebagian informasi itu dalam berkas, dalam *tabel simbol*-nya, sebagai kebaikan bagi debugger dan pemelihara masa depan. Atau pembangunan dapat *menelanjanginya* (strip): membuang tabel simbol sepenuhnya, meninggalkan kode utuh dan label hilang.

`file` sudah memberi tahu Anda kasus mana yang Anda pegang. Untuk melihat nama ketika mereka ada:

```bash
nm sample
nm -D sample
```

<kbd>nm</kbd> mencantumkan tabel simbol — nama beserta alamat dan jenisnya. `nm -D` mencantumkan hanya simbol dinamis (batas import/export), yang bertahan dari stripping karena loader membutuhkannya. Pada berkas stripped, `nm` biasa menjawab dengan "no symbols", dan jawaban itu sendiri adalah triase: jangkar Anda haruslah string, import, konstanta, dan rujukan silang, dan sesinya akan lebih lambat. Anggarkan untuk itu alih-alih membencinya.

> [!WARNING]
> Simbol layak mendapat satu peringatan yang jarang didengar pemula: **nama adalah klaim oleh pembangun, dan pembangun dapat ceroboh atau tidak jujur.** Simbol dapat basi (sisa dari desain lebih awal), menyesatkan (fungsi yang dinamai ulang dengan tergesa), atau, dalam perangkat lunak adversarial, ditanam untuk mengirim Anda dengan percaya diri ke arah yang salah. Pakai nama sebagai jangkar dan hipotesis. Verifikasi yang penting terhadap kode yang dilabelinya. Simbol yang berkata `check_password` di atas fungsi yang tidak pernah membandingkan apa pun telah memberi tahu Anda sesuatu — tentang simbolnya, bukan fungsinya.

Konsekuensi praktis dari semua ini: program yang tidak stripped adalah peta dengan nama jalan; yang stripped adalah kota yang sama dengan rambu dibuang. Kotanya tidak berubah. Metode navigasi Anda yang harus berubah.

### 7.1 Membangun ulang peta ketika nama hilang

Dalam biner stripped, analis memproduksi tengara pengganti, dalam urutan kekuatan yang andal:

1. **Fungsi yang diimpor mempertahankan namanya.** Tabel simbol dinamis tidak dapat di-strip — loader membutuhkannya — jadi setiap panggilan pinjaman tetap berlabel. Fungsi yang memanggil fungsi socket dan rutinitas perbandingan string sudah sebagian terdeskripsikan, siapa pun yang menulisnya.
2. **String mempertahankan alamatnya.** Setiap rujukan silang dari kode ke string bermakna menamai fungsi perujuk menurut asosiasi: yang ini mencetak teks penggunaan, yang itu melaporkan kesalahan lisensi.
3. **Konstanta mempertahankan nilainya.** Fungsi yang dibangun di sekitar tabel algoritma yang diterbitkan adalah lingkungan algoritma itu, apa pun namanya.
4. **Kode library dapat dikenali secara grosir.** Sebagian besar biner khas adalah kode library pinjaman atau tertaut statis dengan bentuk yang dikenal; sistem signature (Function ID di Ghidra, FLIRT di IDA) mencocokkan bentuk-bentuk itu terhadap library fungsi yang dikenal dan melabelinya secara massal. Apa yang tersisa tak berlabel sesudah lintasan itu secara tidak proporsional adalah logika program itu sendiri — yang Anda cari. Pengecualiannya harus jujur, walau begitu: dalam peta permukaan Anda, kode yang *teridentifikasi* sebagai library dan kode yang *belum dibaca* adalah dua daftar berbeda, dan batasan laporan mewarisi yang kedua.

> [!IMPORTANT]
> Peta yang Anda bangun ulang tidak akan pernah menjadi peta pembangun. Ia tidak perlu begitu. Ia perlu menjadi *milik Anda*: setiap label diperoleh dari bukti, bukti setiap label dicatat, agar peta dapat dipercaya tepat sejauh ia layak — yang, label demi label, Anda ketahui.

## 8. Disassembly dan dekompilasi: dua kejujuran
> **Ide besar:** Disassembly tidak menafsirkan; dekompilasi menafsirkan dan bisa salah — verifikasi klaim penopang di kedua pandangan.


Sekarang kodenya sendiri. Ada dua penerjemahan standar kode mesin kembali menuju bacaan manusia, dan memahami apa *adanya* masing-masing — apa yang dijaminnya dan apa yang hanya disarankannya — adalah pusat intelektual bab ini.

**<mark>Disassembly</mark>** menerjemahkan kode mesin ke bahasa rakitan: satu baris per instruksi, menamai operasi dan operandnya. Perintah ini menghasilkannya untuk berkas latihan Anda, dalam sintaks Intel yang ditemukan sebagian besar pembaca lebih ramah:

```bash
objdump -d -M intel sample | less
```

`-d` meminta disassembly bagian kode; `-M intel` memilih dialeknya. Disassembler khusus — Ghidra, IDA, Binary Ninja, radare2/Rizin — melakukan jauh lebih banyak daripada mencetak daftar ini: mereka mengikuti lompatan kode untuk memisahkan instruksi dari data tertanam, menggambar grafik aliran kendali, mengindeks setiap rujukan silang, dan membiarkan Anda menamai ulang dan menganotasi selagi pemahaman tumbuh. Tetapi semua yang mereka tunjukkan bertumpu pada penerjemahan yang sama yang baru saja dilakukan `objdump`, dan penerjemahan itu punya kejujuran spesifik: **disassembly tidak menafsirkan.** Setiap baris berkoresponden dengan byte pada alamat itu, didekode menurut aturan prosesor sendiri. Ia mungkin membosankan, mungkin berjilid-jilid, mungkin tidak memakai satu pun nama asli — tetapi ia tidak menebak apa yang *dimaksudkan* pemrogram. Ketika dua pandangan program tidak sepakat, disassembly adalah pengadilan bandingnya, karena ia paling dekat dengan apa yang benar-benar akan dilakukan prosesor.

Masalah sulit disassembler sendiri layak diketahui: byte dalam berkas tidak berlabel "instruksi" atau "data". Tabel alamat, kumpulan konstanta, dan bantalan penjajaran tinggal di dalam wilayah kode, dan dekode sekuensial naif akan dengan senang hati menerjemahkan data menjadi instruksi omong kosong dan kehilangan tempatnya. Alat matang menyusuri kode sebagaimana eksekusi melakukannya — mengikuti lompatan dari entry point yang diketahui (disebut *recursive descent*) — dan analis membantu mereka dengan menyemai alamat yang dipelajari dari rujukan silang dan jalannya program dinamis. Wilayah fungsi yang belum didekode alat mana pun bukanlah misteri; ia adalah celah yang belum dijelajahi, dan analis yang baik menyimpan daftar celah mereka.

**<mark>Dekompilasi</mark>** melangkah lebih jauh. Decompiler mengambil bahan mentah disassembly, mengangkatnya melalui representasi perantara, mencari tahu strukturnya — gugus cabang ini adalah loop; pola itu adalah panggilan fungsi dengan argumen ini; offset-offset ini adalah bidang satu struktur data — dan menulis hasilnya sebagai kode mirip C. Keuntungannya sangat besar: bentuk, dengan kecepatan membaca. Satu halaman kode terdekompilasi dapat dipahami dalam waktu yang dibutuhkan seratus baris rakitan.

Biayanya adalah bahwa **dekompilasi adalah tafsiran, dan tafsiran dapat salah.** Nama asli hilang, jadi decompiler menciptakan nama netral. Tipe disimpulkan, dan simpulan yang salah di awal dapat mewarnai semua yang sesudahnya. Operasi disusun ulang, digabung, atau — kasus yang berbahaya — disajikan dengan bersih dan percaya diri dalam bentuk yang tidak pernah dilakukan prosesor. Skill menyatakan aturan tetapnya tanpa melunakkan: *perlakukan keluaran decompiler sebagai hipotesis, bukan sebagai kebenaran dasar.* Baca ia lebih dulu, demi kecepatan dan bentuk. Verifikasi apa pun yang memikul beban — perbandingan yang menjadi tumpuan kesimpulan Anda, transformasi yang bermaksud Anda balik — dalam disassembly, atau terhadap jalannya program secara langsung. Kisah yang dikerjakan dalam §10 bergantung tepat pada hal ini: decompiler menyusun ulang dua operasi, disassembly berkata sebaliknya, dan analis yang memeriksa kedua pandangan menangkapnya di atas kertas alih-alih sesudah berjam-jam pemecahan yang gagal.

```diff
- Keluaran decompiler sebagai kebenaran dasar
+ Keluaran decompiler sebagai hipotesis, bukan sebagai kebenaran dasar
```

### 8.1 Lintasan terpandu atas satu fungsi

Kejujuran abstrak tentang dua pandangan tidak cukup; inilah seperti apa pembacaan pertama satu fungsi sebenarnya, dalam urutan gerak mata analis berpengalaman.

**Mulai dengan grafiknya, bukan instruksinya.** Buka <mark>grafik aliran kendali</mark> fungsi — peta blok dan cabangnya — dan lihat *bentuknya* sebelum membaca satu baris pun. Satu kolom lurus adalah urutan: fungsi melakukan satu hal sesudah yang lain. Berlian adalah pilihan. Blok dengan panah kembali ke puncaknya sendiri adalah loop. Kipas lebar dari satu blok biasanya adalah switch. Bentuk lebih dulu, karena bentuk memberi tahu Anda jenis logika apa yang sedang Anda baca, dan membaca loop seolah ia adalah urutan menghasilkan omong kosong yang percaya diri.

**Temukan tepinya: apa yang masuk, apa yang keluar.** Register dan slot stack mana yang dibaca fungsi sebelum menulis — itulah argumennya, menurut konvensi pemanggilan lokal. Apa yang ditinggalkannya di register hasil ketika keluar? Di antara dua pengamatan itu Anda punya kontrak fungsi, sebelum Anda tahu apa pun tentang tengahnya.

**Tandai panggilan-panggilannya.** Setiap panggilan ke fungsi lain adalah kalimat dalam kisah: panggilan ke fungsi perbandingan, salinan memori, rutinitas library pinjaman untuk membuka berkas. Panggilan ke fungsi library yang *dikenal* adalah jangkar makna — kode di sekitarnya sedang melakukan sesuatu dengan berkas, string, koneksi jaringan, karena itulah yang dilakukan fungsi yang dipanggil. Panggilan ke fungsi internal tak dikenal adalah janji untuk dibaca nanti; catat mereka, beri peringkat, jangan kejar mereka dulu.

**Tandai perbandingan dan cabang yang mengonsumsinya.** Perbandingan yang diikuti lompatan bersyarat adalah keputusan, dan keputusan adalah kerangka perilaku. Untuk masing-masing, tanyakan: dua hal apa yang dibandingkan, dan apa yang tampak berbeda antara cabang yang diambil dan cabang yang tidak diambil? Satu dari cabang dalam validator menuntun menuju pesan sukses. Rantai keputusan yang menjaganya *adalah* logika validasi, apa pun lagi yang juga dilakukan fungsi.

**Baru kemudian baca secara linear**, blok demi blok, menamai hal-hal selagi berjalan: variabel ini adalah penghitung loop (ia bertambah, ia dibandingkan terhadap panjang), buffer ini mengakumulasi sesuatu, konstanta ini adalah batas. Menamai ulang dalam basis data analisis selagi pemahaman tumbuh bukanlah kosmetik — ia adalah cara bacaan jam berikutnya menjadi lebih cepat daripada jam ini. Simpan log penamaan dengan bukti untuk setiap penamaan ulang yang signifikan, karena tebakan awal yang percaya diri ("ini pasti kuncinya") diam-diam menjadi fakta palsu bagi setiap pembaca berikutnya, termasuk Anda.

> [!TIP]
> **Berhenti sesuai jadwal.** Ketika kotak waktu berakhir, tulis tiga baris: apa yang tampaknya dilakukan fungsi, bukti apa yang menopangnya, dan uji termurah yang akan mengonfirmasi atau menyangkalnya. Lalu berpindah. Fungsi yang setengah terbaca dengan catatan jujur adalah aset; fungsi yang setengah terbaca dengan label percaya diri yang salah adalah perangkap yang Anda bangun untuk diri sendiri.

### 8.2 Konstanta dan tabel: sidik jari program

Program penuh dengan angka, dan angka sering kali adalah narasi paling jujur dalam berkas, karena konstanta tidak dapat menjadi umpan semudah string — ia harus *bekerja*.

Sebagian konstanta bersifat struktural: panjang, batas, ukuran buffer, dimensi data yang diharapkan program. Fungsi yang menolak masukan lebih panjang dari 64 byte telah memberi tahu Anda sesuatu tentang format masukannya sebelum Anda membaca logikanya. Sebagian adalah *nilai magic*: angka khas yang dituntut format atau protokol pada posisi tetap, yang keberadaannya mengidentifikasi format yang sedang diuraikan kode. Dan sebagian adalah sidik jari algoritmik. Rutinitas kriptografis dan checksum dibangun dari konstanta yang diterbitkan — nilai awal SHA-256, tabel pencarian CRC-32, tabel substitusi AES — dan mengenali tabel sering menamai algoritma dalam satu pandangan.

Disiplinnya, dinyatakan dalam skill dan layak diulang: **konstanta mengajukan hipotesis; ia tidak menyampaikan vonis.** Konstanta rasio emas `0x9E3779B9` muncul dalam beberapa desain yang tidak terkait. Namai algoritma pada kepercayaan yang didukung bukti — "tabel dan loop CRC-32, terkonfirmasi pada masukan yang diketahui" adalah temuan; "mirip AES" dari satu tabel adalah entri log. Konfirmasi biasanya murah: jalankan algoritma kandidat pada masukan yang diketahui dan bandingkan dengan apa yang dihasilkan program. Konstanta juga membayar perhatian dalam data alih-alih kode: gumpalan tersimpan dengan panjang tepat yang pas, duduk dalam data hanya-baca, dirujuk oleh perbandingan, sering kali adalah nilai yang diharapkan yang diperiksa validator — operand lain dari kisah dalam §10.

Catatan tentang apa yang tidak diberikan kedua pandangan kepada Anda. Keduanya menunjukkan program sebagaimana dibangun — artefak terkompilasi. Optimasi compiler berarti bentuk artefak dapat berbeda secara mengejutkan dari bentuk sumber: fungsi yang di-inline ke pemanggilnya, loop yang direstrukturisasi, seluruh perhitungan yang diganti jalan pintas aritmetika (pembagian dengan konstanta menjadi perkalian dengan angka magic dan pergeseran — mengenali idiom itu, alih-alih memodelkannya sebagai transformasi misterius, adalah ritus peralihan). Anda tidak memulihkan sumbernya. Anda sedang membangun *model* perilaku, dan model — bukan rekonstruksi pura-pura teks asli — adalah yang diserahkan.

## 9. Putaran analis
> **Ide besar:** Metode di sini adalah putaran: hipotesis, bukti yang akan memutuskannya, uji cukup termurah, model yang direvisi, dituliskan.


Metode, dalam bidang ini, adalah putaran alih-alih tangga:

1. **Bentuk hipotesis** — kecil, spesifik, dan dapat disangkal. Bukan "program ini mencurigakan" melainkan "fungsi yang merujuk pesan sukses dan gagal adalah validator, dan ia memutuskan dengan membandingkan transformasi masukan saya terhadap gumpalan pada alamat ini."
2. **Namai bukti yang akan menyelesaikannya** — sebelum Anda pergi mencarinya. "Jika saya break pada perbandingan dengan masukan uji yang panjangnya tepat, saya seharusnya melihat masukan saya yang tertransformasi di satu sisi dan gumpalan di sisi lain."
3. **Kumpulkan bukti itu dengan rute termurah yang mencukupi** — rujukan silang, bacaan statis dalam dua pandangan, breakpoint, trace. Termurah yang *mencukupi*: daftar string tidak dapat menyelesaikan pertanyaan tentang perbandingan, dan seminggu eksekusi simbolik adalah cara buruk menjawab pertanyaan yang diselesaikan breakpoint dalam semenit.
4. **Revisi model** — konfirmasi, perhalus, atau buang. Membuang adalah hasil. Jalan buntu yang dicatat dalam log ("membaca fungsi jaringan selama satu jam; ia adalah rutinitas library stok, dikecualikan dengan alasan") adalah waktu masa depan yang dihemat, untuk Anda dan untuk siapa pun yang mewarisi kasus.
5. **Tulis pada tingkat kepercayaan yang diperolehnya** — diamati, didukung kuat, disimpulkan, spekulatif. Label bukanlah kesopanan; mereka adalah mekanisme tempat laporan tetap benar selagi dipakai ulang.

Di sekitar putaran duduk dua disiplin. **Kotak waktu**: beri jalur bacaan sebuah jendela — empat puluh lima menit adalah pilihan umum — dan ketika ia berakhir, catat di mana Anda berada dan apa uji termurah berikutnya, lalu berpindah. Bacaan tak terbatas atas satu fungsi adalah cara sesi mati. Dan **antrean pertanyaan**: setiap pertanyaan baru yang dimunculkan sesi ditulis dan diberi peringkat, tidak dikejar saat terlihat. Antrean adalah tempat sesi berikutnya dimulai, dan tempat bagian "hal yang tidak diketahui" laporan akhir dibangun. Laporan dengan daftar hal tak diketahui yang jujur dapat dipercaya. Laporan yang mengklaim tidak ada hal tak diketahui mengklaim sesuatu yang tidak boleh diklaim analis biner tak dikenal mana pun.

Tujuan putaran adalah <mark>model perilaku</mark>: pernyataan program dalam hal masukannya, transformasi yang diterapkannya, keputusan yang dibuatnya, keluarannya, dan efek sampingnya — cukup presisi untuk *memprediksi* apa yang akan dilakukan program dengan masukan yang belum dicoba siapa pun. Prediksi adalah uji yang memisahkan model dari ringkasan. Ringkasan menyatakan ulang apa yang Anda lihat; model mempertaruhkan lehernya tentang apa yang belum Anda lihat, dan langkah verifikasi — menjalankan program yang tidak diubah pada masukan yang diprediksi — adalah tempat model mendapatkan kata "terbukti".

### 9.1 Prediksi sebelum menjalankan

Satu kebiasaan di dalam putaran layak disorot, karena ia mengubah pekerjaan dinamis dari turisme menjadi eksperimen: **sebelum setiap jalannya program, tulis apa yang Anda harapkan untuk diamati, dan di mana.** "Jika model benar, break pada perbandingan dengan masukan `test` akan menunjukkan byte ini di kiri dan gumpalan tersimpan di kanan." Lalu jalankan.

Jika pengamatan cocok, model telah selamat dari uji yang dapat menggagalkannya — konfirmasi nyata, bukan perasaan hangat pengenalan. Jika tidak cocok, Anda telah mempelajari sesuatu yang presisi pada momen termurah, dan *ukuran* ketidakcocokan itu diagnostik: satu byte berbeda adalah kesalahan urutan atau lebar; semuanya berbeda adalah fungsi yang salah atau model yang salah. Analis yang menjalankan lebih dulu dan merasionalisasi sesudahnya dapat menjelaskan hasil apa pun, yang tepat merupakan masalahnya — hasil yang tidak dapat mengejutkan Anda tidak dapat mengajari Anda. Prediksi, yang ditulis sebelum jalannya program, adalah yang menjaga putaran tetap jujur. Ia juga, bukan kebetulan, adalah apa yang diformalkan fase verifikasi skill: model perilaku yang selesai harus memprediksi hasil masukan *segar*, dinyatakan sebelum masukan itu dijalankan, dan jalannya program adalah vonisnya.

## 10. Satu kisah kecil, diceritakan dengan jujur
> **Ide besar:** Jawabannya datang dari membalik transformasi dan memverifikasi pada program yang tidak diubah — bukan dari menambal perbandingan.


Contoh yang dikerjakan skill adalah program latihan kecil jenis klasik: ia meminta string serial, memeriksanya, dan mencetak pesan sukses atau gagal. Susuri ia sekali, perlahan, dan perhatikan bahwa tidak ada di dalamnya yang cerdik. Kekuatannya ada pada urutan operasi dan pada apa yang *tidak* diasumsikan.

**Simpan.** Berkas disalin ke folder kasus; SHA-256 dan ukurannya dicatat; pertanyaan tugas ditulis: *pulihkan aturan yang dipakai program ini untuk menerima serial.* Belum ada analisis yang terjadi. Dengan sengaja.

**Triase.** Magic dan header berkata: ELF native, 64-bit, untuk prosesor analis sendiri. Entropi biasa kecuali satu gumpalan data sederhana. String mencakup pesan sukses, pesan gagal, dan format string untuk membaca masukan. Vonis dalam catatan: *tidak packed; logika yang memutuskan dapat dibaca secara statis.* Tiga pengamatan murah baru saja menyelamatkan sesi dari seluruh jalan memutar pembongkaran.

**Petakan.** Dalam disassembler, analis tidak membaca program dari atas. Ia mengikuti rujukan silang: kode mana merujuk pesan sukses? Yang mana pesan gagal? Kedua rujukan mendarat dalam *fungsi yang sama*, dan fungsi itu membaca satu string masukan dan berputar atas byte-nya. Validator telah ditemukan tanpa membaca satu fungsi tak terkait pun. Pemeringkatan fungsi — menurut relevansi dengan pertanyaan, bukan menurut ukuran — adalah keterampilan yang membuat program besar dapat ditangani.

**Modelkan secara statis.** Validator, dibaca dalam bentuk terdekompilasi demi bentuk dan disassembly demi kebenaran: loop mengambil setiap byte masukan, menerapkan transformasi (XOR dengan nilai yang bergantung pada posisi byte, lalu penambahan), dan byte tertransformasi dibandingkan terhadap gumpalan tersimpan dalam data hanya-baca. Arah penting dan ditulis secara eksplisit: yang dibandingkan adalah *transformasi(masukan)* terhadap *tersimpan* — jadi serial yang sah dipulihkan dengan menerapkan transformasi *balik* pada gumpalan tersimpan. Keliru arahnya dan Anda akan membalik hal yang salah dengan presisi besar.

**Periksa dengan tangan.** Sebelum pemecahan apa pun, satu byte dikerjakan secara manual terhadap kedua pandangan. Di sinilah kisah membayar harganya: pandangan terdekompilasi diam-diam telah menyusun ulang dua operasi — penambahan sebelum XOR, padahal prosesor melakukan XOR sebelum penambahan. Disassembly, diperiksa karena aturan berkata periksa, adalah otoritatif. Model dikoreksi *di atas kertas*, dengan biaya aritmetika satu byte. Inilah aturan dua pandangan yang membayar sewa.

**Konfirmasi secara dinamis.** Dalam sandbox, di bawah debugger, breakpoint pada perbandingan akhir, dengan masukan uji yang panjangnya tepat: kedua operand terlihat, dan masukan uji tertransformasi cocok dengan transformasi yang dihitung tangan byte demi byte. Model statis bukan lagi bacaan; ia adalah pengamatan.

**Pecahkan dan verifikasi.** Skrip pendek menerapkan transformasi balik pada gumpalan tersimpan dan menghasilkan serial kandidat. Lalu tindakan yang menentukan: kandidat diberikan kepada **program nyata yang tidak diubah** — dan ia mencetak pesan sukses. Dua jalannya program lagi mengeraskan klaim: serial dengan panjang salah gagal, dan kandidat dengan satu karakter diubah gagal, tepat sebagaimana diprediksi model. Model memprediksi tiga hasil pada masukan yang tidak pernah dicoba selama analisis, dan benar tiga kali. Itulah arti "dipahami" dalam bidang ini.

**Laporkan.** Temuan ditulis sebagai Bukti → Temuan → Jalan: alamat dan trace perbandingan (bukti), aturan serial (temuan), langkah-langkah di atas (jalan), dengan hal tak diketahui dinyatakan — fungsi program lainnya berada di luar lingkup dan dinamai sebagai belum diperiksa.

> [!IMPORTANT]
> Dua pelajaran adalah alasan contoh ini diajarkan. Pertama, **jawaban datang dari membalik transformasi, bukan dari menambal perbandingan.** Mengubah program agar mencetak "sukses" untuk masukan apa pun akan memakan semenit dan menghasilkan jalannya program yang lulus dan nol pemahaman — dan laporannya akan menjadi fiksi. Penambalan punya kegunaan eksperimental yang sah, pada salinan, didokumentasikan byte demi byte; sebagai pengganti model ia adalah penipuan terhadap diri Anda di masa depan. Kedua, **setiap verifikasi berjalan terhadap program yang tidak diubah.** Hasil yang hanya bekerja pada salinan Anda yang diubah membuktikan sesuatu tentang salinan Anda. Target adalah yang asli; yang asli adalah satu-satunya hakim yang vonisnya berarti.

Bandingkan, secara singkat, sepupu packed kisah ini, yang juga disusuri skill: triase mengembalikan wilayah yang dapat dieksekusi yang kecil, satu section dengan entropi nyaris maksimal, tiga import, dan hampir tanpa string. Hipotesis pertama putaran berbeda — *program asli ada di dalam, dan ia akan membuka dirinya* — jadi rencananya berubah: jalankan ia dalam sandbox, break pada momen stub pembongkar selesai dan kendali beralih ke kode yang baru ditulis, dump program dari memori pada momen itu, dan mulai ulang triase biasa pada dump. Putaran yang sama, disiplin yang sama, langkah pertama berbeda — dipilih oleh bukti, bukan oleh kebiasaan.

### 10.1 Ketika program melawan balik

Sebagian program tidak hanya duduk di sana untuk dibaca. Nama kolektif untuk perlawanan mereka adalah <mark>anti-analysis</mark> (anti-analisis), dan menemuinya sejak awal — dengan tenang, sebagai katalog untuk dikerjakan alih-alih penghinaan pribadi — adalah bagian dari keahlian.

Mekanisme umum, dalam urutan yang mungkin ditemui pemula:

- **Deteksi debugger.** Program memeriksa apakah debugger terpasang — dengan membaca bendera sistem, memeriksa status prosesnya sendiri, atau mengukur waktu blok kode pendek (melangkah satu-satu dengan debugger itu lambat, dan kelambatan dapat diukur). Saat terdeteksi ia keluar, atau lebih buruk, berperilaku tak bersalah. Petunjuknya adalah divergensi perilaku: program melakukan satu hal ketika dijalankan polos dan hal lain di bawah debugger.
- **Pemeriksaan lingkungan.** Program mencari sidik jari sandbox dan mesin virtual — sedikit prosesor, sedikit memori, tidak ada berkas pengguna, perangkat keras virtual yang dikenal — dan menolak tampil untuk penonton yang dicurigainya.
- **Penyembunyian string dan import.** String disimpan terenkode dan hanya didekode pada momen pemakaian; import diselesaikan saat runtime dari nama yang di-hash. Triase Anda kembali anehnya kosong, dan kekosongan itu adalah petunjuknya: dekat startup Anda akan menemukan loop dekoder atau rutinitas penyelesai yang melakukan penyembunyian.
- **Pemeriksaan integritas diri.** Program meng-hash kodenya sendiri dan membandingkan hasilnya terhadap nilai tersimpan. Tambal satu byte dengan ceroboh dan program gagal — bukan karena tambalan Anda salah tentang logika, tetapi karena ia memicu penjaga yang belum Anda katalogkan. Inilah sebabnya skill mengurutkan pekerjaan: temukan pemeriksaan integritas *sebelum* menambal apa pun.
- **Perataan aliran kendali dan virtualisasi.** Pada ujung yang keras, logika program diacak menjadi loop dispatcher yang menghancurkan bentuk jujur grafik aliran kendali, atau diterjemahkan utuh menjadi bytecode privat yang ditafsirkan mesin virtual tertanam. Terhadap pelindung yang memvirtualisasi, keputusan tingkat Fondasi — dinyatakan dengan jelas dalam skill — adalah menganalisis pada batasnya: masukan, keluaran, dan semantik yang dapat diamati dari penangan mesin virtual. Devirtualisasi penuh adalah proyek spesialis yang diukur dalam minggu, dan melaporkan pelingkupan itu dengan jujur adalah keluaran profesional yang benar, bukan kekalahan.

Disiplin penanganannya seragam: **katalogkan setiap pemeriksaan sebelum memercayai hasil apa pun yang diperoleh melewatinya.** Apa yang diujinya, di mana ia tinggal, apa yang terjadi ketika ia menyala? Lalu pilih per pemeriksaan — penuhi ia (buat lingkungan tampak biasa), hindari ia (tetap statis, atau emulasi), atau tambal ia pada salinan kerja dengan perubahan didokumentasikan byte demi byte. Dan verifikasi ulang perilaku sesudah bypass apa pun: bypass yang mengubah semantik program membatalkan semua yang diamati sesudahnya, dan temuan hanya bernilai perilaku stok yang dideskripsikannya.

Literatur lawan menamai pola-pola ini secara terbuka — MITRE ATT&CK mengatalogkan obfuscation (T1027, termasuk software packing), deobfuscation saat runtime (T1140), dan penghindaran sandbox (T1497) — karena pembela membutuhkan peta yang sama. Harapkan artefak berbohong tentang formatnya, menyembunyikan import-nya, mendekode string-nya terlambat, dan berperilaku berbeda di bawah pengamatan; lalu rancang alur kerja Anda, sebagaimana bab ini, agar setiap kebohongan tertangkap oleh jenis bukti yang *berbeda*. Kebohongan yang menipu bacaan header tertangkap oleh trace. Kebohongan yang menipu trace tertangkap oleh bacaan statis. Redundansi itu bukanlah paranoia. Ia adalah metodenya.

## 11. Lanskap peralatan, kemampuan lebih dulu
> **Ide besar:** Pelajari kategori alat, bukan alatnya: sebutkan pertanyaannya lebih dulu, dan alatnya menjadi bisa saling menggantikan.


Pemula bertanya "alat apa yang harus saya pelajari?" Profesional bertanya "pertanyaan apa yang sedang saya ajukan?" — karena lanskap tersusun menurut pertanyaan, dan setiap kategori di bawah ada karena satu jenis pertanyaan berulang. Pelajari kategori dan alat menjadi dapat dipertukarkan; pelajari hanya alat dan setiap pertanyaan baru adalah krisis. (Versi penting: keluaran decompiler benar-benar berbeda antar rilis, jadi laporan profesional menamai alat *dan* versinya.)

**Utilitas identifikasi dan triase** menjawab *apa ini, dan terbuat dari apa?* `file`, `readelf`, `objdump`, `nm`, dan `strings` — perintah yang dipakai sepanjang bab ini — ditambah pemindai signature seperti Detect It Easy, pencocok kemampuan seperti capa (yang membaca berkas dan melaporkan kemampuan seperti "dapat membuat proses", dicocokkan dari aturan), dan pengekstrak string khusus seperti FLOSS yang juga berupaya memulihkan string yang dibangun program saat runtime. Alat-alat ini cepat, hanya-baca, dan aman. Mereka adalah setengah jam pertama setiap pengerjaan.

**Disassembler dan decompiler** menjawab *apa kata kodenya?* Ghidra — gratis, berkemampuan penuh, dengan disassembler, decompiler, scripting, dan pelacakan versi — adalah platform bawaan tempat seluruh alur kerja bab ini dapat dilatih. IDA Pro dengan decompiler Hex-Rays-nya dan Binary Ninja adalah alternatif komersial dengan pengguna profesional yang setia; radare2/Rizin dengan antarmuka Cutter adalah pilihan open-source yang dapat diskrip, kuat dalam triase batch. Metodenya berpindah di antara mereka; tombolnya tidak, dan metode adalah yang sedang Anda pelajari.

**Debugger** menjawab *apa yang terjadi sekarang, pada instruksi yang tepat ini?* GDB di Linux, LLDB di platform Apple, WinDbg dan x64dbg di Windows. Debugger adalah ruang interogasi: breakpoint, watchpoint, langkah satu-satu, register dan memori terbuka. Batas yang diketahuinya adalah visibilitas — program dapat mendeteksi keberadaan debugger (melalui waktu, bendera sistem, atau register debug) dan mengubah perilakunya, itulah sebabnya anti-analisis adalah katalognya sendiri dalam skill.

**Tracer** menjawab *apa yang dilakukan program terhadap dunia?* — dengan murah dan dalam jumlah besar. Di Linux, `strace` mencatat permintaan program kepada kernel (berkas dibuka, koneksi dicoba, proses dibuat):

```bash
strace -f -o trace.txt ./sample testinput
```

`-f` mengikuti proses anak apa pun yang dimulai program; `-o` menulis catatan ke berkas yang dapat Anda telusuri dengan santai. `ltrace` melakukan hal yang sama pada batas panggilan library. Linimasa tracer sering kali adalah gambaran perilaku tercepat yang tersedia — lima menit tracing dapat menjawab pertanyaan yang hanya akan didekati bacaan statis berjam-jam — dengan harga hanya melihat jalannya program yang Anda buat, dengan masukan yang Anda pilih. Catat keduanya.

**Kerangka instrumentasi** menjawab *apa nilai pada batas yang menarik?* Frida adalah standarnya: ia menyuntikkan agen kecil ke program yang berjalan dan membiarkan Anda meng-hook fungsi dengan skrip — catat argumen fungsi ini, cetak nilai kembali fungsi itu — tanpa mengompilasi ulang apa pun. Pakai ia ketika pertanyaan adalah tentang nilai pada batas bermakna (string yang baru didekripsi, dua buffer yang baru dibandingkan) dan sesi debugger akan terlalu lambat atau terlalu kasar. Ingat aturan kejujuran: program yang diinstrumentasi adalah lingkungan yang diubah, dan laporan harus menyatakan jalannya program mana yang diinstrumentasi.

**Emulator** menjawab *apa yang akan dilakukan ini di tempat ia tidak dapat atau tidak seharusnya berjalan?* Unicorn mengemulasi prosesor untuk satu fungsi atau gumpalan, dengan Anda memasok memori dan masukannya — ideal untuk memanggil rutinitas dekoder secara offline. QEMU mengemulasi seluruh mesin atau program arsitektur asing tunggal. Qiling menambahkan lapisan sistem operasi di atas emulasi untuk firmware dan target asing. Harga emulasi adalah pemodelan: setiap layanan sistem yang hilang harus ditambal Anda, dan tambalan adalah asumsi yang termasuk dalam catatan.

**Mesin eksekusi simbolik dan solver** menjawab *masukan apa yang akan membawa program ini menyusuri jalur itu?* angr adalah kerangka rujukannya; di bawahnya duduk solver SMT, Z3, yang melakukan matematika sebenarnya dari pemecahan kendala. Dalam validator terbatas pasangan ini dekat dengan sihir. Batasnya sama nyatanya dan dinyatakan dengan jelas dalam skill: jalur meledak secara kombinatorial, lingkungan dimodelkan alih-alih nyata, dan tidak ada solver yang membalik fungsi hash nyata dalam waktu yang berguna — desain yang membutuhkannya mati sebelum tiba. Hasil simbolik adalah kandidat. Jalannya program konkret adalah vonisnya.

**Alat ekstraksi dan diffing** menjawab pertanyaan wadah: binwalk menemukan dan mengekstrak sistem berkas dan berkas yang tertanam dalam citra firmware; alat binary-diffing (BinDiff, Version Tracking di Ghidra) menyejajarkan dua build fungsi demi fungsi agar perubahan patch menonjol dari derau compiler. Ketika vendor mengirim perbaikan, diff antara build lama dan baru adalah peta menuju kerentanan — itulah sebabnya patch-diffing adalah teknik profesional standar dan mengapa pembela mengirim perbaikan dengan segera dan luas alih-alih berharap tidak ada yang melihat.

Perhatikan apa yang diberikan pandangan lanskap ini kepada Anda: untuk pertanyaan baru apa pun, Anda dapat menamai *kategori* lebih dulu dan alat kedua, dan ketika alat hilang Anda dapat menggantinya dengan pasangan kategorinya. Itulah kebiasaan kemampuan-lebih-dulu, dan ia bertahan melewati setiap perubahan mode dalam peralatan.

Lanskapnya, dipadatkan ke pertanyaan yang dijawabnya:

| Pertanyaan Anda | Kategori alat pertama | Mengapa yang ini lebih dulu |
|---|---|---|
| Berkas apa ini? | Utilitas header dan berkas | Tercepat dan teraman; disassembler terbuang sampai format dan prosesor diketahui |
| Apakah ia packed? | Entropi + izin + import, bersama | Sinyal tunggal mana pun menyesatkan; ketiganya sepakat adalah keputusan |
| Apa yang dapat dilakukannya? | Analisis import, pencocokan kemampuan, pengelompokan string | Kemampuan dibaca pada batas lebih cepat daripada dari logika internal |
| Di mana logika yang memutuskan? | Rujukan silang string dan import, diperingkat menurut pertanyaan Anda | Pencarian berjangkar mengalahkan bacaan linear pada target tak-trivial mana pun |
| Apa yang sebenarnya dihitung fungsi ini? | Disassembly dan dekompilasi berdampingan, satu konfirmasi debugger | Setiap pandangan punya kesalahan khas yang ditangkap yang lain |
| Masukan apa yang lulus pemeriksaan ini? | Model tangan ditambah solver; eksekusi simbolik jika pemeriksaan bercabang dan terbatas | Solver yang diarahkan pada model kecil lebih dapat diprediksi daripada penjelajahan seluruh program |
| Apa yang dilakukannya saat runtime? | Tracing lebih dulu, debugger kedua, hook ketiga | Pengamatan termurah yang menjawab pertanyaan menang |
| Bagaimana dua build berbeda? | Binary diffing, sesudah triase independen atas keduanya | Pencocokan grafik mengisolasi perubahan nyata; byte diffing tenggelam dalam derau compiler |
| Apa isi firmware ini? | Ekstraksi, lalu triase per-biner | Jangan pernah menganalisis wadah ketika isinya dapat diekstrak |

## 12. Tiga puluh menit pertama Anda pada berkas baru
> **Ide besar:** Pada menit ketiga puluh Anda memahami jenis benda apa berkas ini dan apa yang belum Anda ketahui — itulah gunanya triase.


Skill memadatkan triase menjadi jadwal. Ia adalah alat bantu disiplin, bukan janji — target packed atau bare-metal secara sah akan menghabiskan seluruh setengah jam untuk pembongkaran atau pemulihan alamat muatnya, dan log harus menyatakan demikian — tetapi untuk program biasa ia menjaga sesi tetap jujur:

- **Menit 0–5 — Simpan.** Salin berkas ke folder kasus, hash ia, catat ukuran, sumber, dan pertanyaan tugas. Tulis catatan otorisasi: berkas apa ini, apa yang boleh Anda lakukan dengannya, atas perkataan siapa. Pilih sandbox untuk nanti.
- **Menit 5–10 — Identifikasi.** Format dan prosesor dari magic dan header; endianness dan ukuran kata; section dan segment beserta izin; kesan entropi pertama.
- **Menit 10–15 — Baca sekilas narasinya.** String dalam kedua pengkodean, dikelompokkan menurut tema. Import, export, dependensi. Berkas dan sumber daya tertanam dicatat.
- **Menit 15–20 — Putuskan tiga hal, secara tertulis.** Packed atau biasa (atas entropi + izin + import bersama, tidak pernah satu sinyal sendirian). Terkelola atau native. Dan rencana dinamis: jalankan secara native di sandbox, emulasi, atau tetap statis — dengan alasannya.
- **Menit 20–25 — Muat dan temukan.** Buka berkas dalam disassembler dengan prosesor terkonfirmasi; biarkan analisis otomatis selesai; temukan entry point dan telusuri jalan menuju logika utama.
- **Menit 25–30 — Peringkat dan draf.** Pilih lima fungsi pertama menurut rujukan silang dan relevansi dengan pertanyaan Anda. Draf kerangka model perilaku — masukan yang diketahui, keluaran yang diketahui, dan daftar pertama hal yang tidak diketahui, yang menjadi antrean pertanyaan Anda.

Pada menit tiga puluh Anda tidak memahami program. Anda memahami *jenis hal apa ia, apa yang dapat dilakukannya, di mana logikanya mungkin tinggal, dan apa yang belum Anda ketahui* — yang tepat merupakan guna triase, dan tepat merupakan yang dibelanjakan jam-jam berikutnya untuk melawannya.

## 13. Kesalahan yang mengajarkan pelajaran yang salah
> **Ide besar:** Setiap kesalahan klasik menghasilkan artefak yang sama: kesimpulan percaya diri yang tidak bisa direproduksi analis kedua.


Daftar kesalahan umum skill panjang karena kesalahan bidang ini berulang. Ini adalah yang secara khusus meracuni pengerjaan pertama:

- **Menganalisis satu-satunya salinan, di tempat.** Satu penyimpanan ceroboh dan buktinya berubah dan tidak dapat dibuktikan. Salinan murah; asal-usul tidak dapat dipulihkan.
- **Menjalankan biner tak dikenal di mesin nyata Anda "hanya untuk melihat".** Penglihatannya berjalan dua arah. Sandbox lebih dulu, selalu.
- **Memercayai ekstensi.** Byte magic adalah identitas; nama adalah rumor.
- **Membaca hanya decompiler.** Kesalahan khasnya — operasi yang disusun ulang, tipe yang salah, struktur yang diciptakan — tepat adalah yang ditangkap disassembly. Dua pandangan, atau penurunan label kepercayaan yang dinyatakan.
- **Mengejar perbandingan pertama.** Program memuat pemeriksaan umpan dan pendahuluan; perbandingan *akhir* sebelum percabangan sukses/gagal adalah yang memutuskan. Verifikasi bahwa milik Anda adalah yang akhir.
- **Membalik transformasi ke arah yang salah.** Transformasi-dari-masukan versus masukan-versus-transformasi-dari-tersimpan adalah kesalahan validator klasik. Tulis arahnya, periksa satu byte dengan tangan.
- **Membaca byte packed berjam-jam.** Entropi ditambah import ditambah string berkata "packed" pada menit sepuluh. Percayai triase Anda dan pergi dinamis.
- **Lupa mencatat masukan.** Temuan dinamis tanpa masukannya adalah anekdot. Laporan membutuhkan masukan, lingkungan, dan versi alat.
- **Menyatakan model lengkap dengan hal tak diketahui tak terdaftar.** Hal tak diketahui tidak memalukan; menyembunyikannya yang memalukan. Daftar mereka dengan uji termurah yang akan menyelesaikan masing-masing.
- **Memperlakukan entropi tinggi sebagai bukti kebahayaan.** Ia adalah sinyal pengarahan dengan penjelasan tak bersalah. Kelas bukti penting: hanya-signature, stub diamati, pembongkaran diamati adalah kekuatan klaim berbeda, dan catatan Anda harus menyatakan yang mana yang Anda pegang.
- **Menamai ulang secara agresif pada pandangan pertama.** Fungsi yang Anda labeli `decrypt_config` pada menit sepuluh akan dipercaya — oleh Anda — pada jam ketiga, lama sesudah Anda lupa ia adalah tebakan. Namai ulang selagi bukti mendapatkannya, dan simpan log penamaan.
- **Mengambil dump memori saat proses mulai.** Saat mulai, belum ada yang didekode; dump menunjukkan keadaan packed dan belum terselesaikan yang sudah Anda miliki di disk. Dump pada momen yang menentukan — sesudah pembongkaran, sesudah kunci diturunkan — dan namai dump menurut momen itu.
- **Mengabaikan kode keluar dan keluaran kesalahan.** Program mengumumkan banyak keputusannya di sana. Vonis asli validator kadang adalah status keluar, bukan pesan tercetak, dan keduanya dapat tidak sepakat pada jalur umpan.

Setiap kesalahan ini menghasilkan artefak yang sama: kesimpulan percaya diri yang tidak dapat direproduksi analis kedua. Putaran dalam §9 ada untuk membuat artefak itu mustahil — atau setidaknya, membuatnya berlabel terlihat ketika tekanan waktu memaksa jalan pintas.

```diff
- Analisis satu-satunya salinan, di tempat, dan simpan selagi berjalan
+ Bekerja pada salinan dalam folder kasus — yang asli tetap tak tersentuh, persis seperti diterima
```

## 14. Model perilaku, dituliskan
> **Ide besar:** Model perilaku adalah hasil akhirnya — setiap baris adalah pengamatan berbukti atau celah yang dilabeli dengan jujur.


Semua dalam bab ini bertemu pada satu artefak: model perilaku. Karena ia adalah yang diserahkan, inilah seperti apa model yang selesai untuk validator kecil §10 — kecil karena targetnya kecil, dan lengkap strukturnya karena struktur tidak mengecil.

| Elemen | Yang dinyatakan model |
|---|---|
| Identitas | Nama berkas, SHA-256, ukuran, sumber, dan otorisasi tempat pekerjaan bertumpu |
| Masukan | Satu string serial, dibaca dari prompt; panjang diperiksa sebelum isi |
| Transformasi | Setiap byte masukan di-XOR dengan nilai yang bergantung posisi, lalu penambahan diterapkan — dalam urutan itu, pada lebar byte |
| Keputusan | Byte tertransformasi dibandingkan, secara utuh, terhadap gumpalan tersimpan dalam data hanya-baca; kesetaraan adalah satu-satunya kondisi yang memutuskan |
| Keluaran | Pesan sukses dan keluar saat setara; pesan gagal dan keluar selain itu |
| Efek samping | Tidak ada yang diamati: tidak ada berkas ditulis, tidak ada jaringan dicoba, dalam jalannya program yang ditrace dengan masukan sah, tidak sah, dan panjang salah |
| Anti-analisis | Tidak ada yang ditemukan; program berjalan identik dengan dan tanpa debugger terpasang |
| Hal tak diketahui | Fungsi program yang tersisa berada di luar lingkup dan didaftar menurut alamat sebagai belum diperiksa; uji penyelesaian termurah untuk masing-masing adalah penelusuran rujukan silang sekilas |

Baca disiplin tabelnya alih-alih isinya. Setiap baris adalah pengamatan dengan bukti di belakangnya atau celah yang berlabel jujur. Baris transformasi menyatakan arah dan urutan secara eksplisit, karena §10 menunjukkan apa yang terjadi ketika ia tidak. Baris hal tak diketahui hadir dan tidak kosong, karena untuk target ini ia memang begitu — fungsi lain ada dan tidak dibaca — dan model yang berpura-pura sebaliknya akan mengklaim kelengkapan yang tidak diverifikasi siapa pun.

Laporan yang membawa model memakai struktur skill untuk setiap temuan: **Bukti** (pengamatan mentah — alamat, kutipan trace, hash), **Temuan** (klaim sempit yang dibuktikan bukti, dengan label kepercayaannya), **Jalan** (langkah-langkah tempat analis lain mencapai bukti yang sama). Tulis untuk pembaca yang punya berkas tetapi tidak ingatan Anda. Jika klaim dalam laporan tidak dapat diikatkan ke bukti dalam folder kasus, pilihan profesionalnya tepat dua: kumpulkan buktinya, atau hapus klaimnya.

## 15. Ke mana berikutnya
> **Ide besar:** Putarannya adalah skill-nya: satu lintasan kecil yang tuntas mengajarkan lebih banyak daripada sepuluh bab yang setengah dibaca.


Dari sini, cabang memperdalam sepanjang garis yang dibuka bab ini. Skill umum memuat alur kerja penuh — pemetaan permukaan, katalog anti-analisis, eksekusi simbolik yang dilingkup dengan jujur, metodologi penambalan, pekerjaan firmware dan lintas-arsitektur, dan standar pelaporan Evidence → Finding → Path — dan skill tetangga mengangkat platformnya bergantian: Ghidra dan IDA dan Binary Ninja dan radare2 sebagai lingkungan kerja, runtime terkelola, firmware, dan cabang analisis malware tempat kebiasaan yang sama ini diarahkan pada perangkat lunak bermusuhan.

Tetapi langkah berikutnya yang jujur lebih kecil dari semua itu: ambil satu program yang Anda tulis atau satu crackme yang dibangun untuk latihan, dan jalankan seluruh putaran padanya — simpan, triase, petakan, modelkan dalam dua pandangan, konfirmasi dengan satu breakpoint, verifikasi prediksi pada program yang tidak diubah, dan tulis laporan satu halaman dengan hal tak diketahuinya terdaftar. Satu lintasan lengkap pada skala kecil mengajarkan lebih banyak daripada sepuluh bab yang setengah dibaca, karena putaran adalah keterampilannya. Semua lainnya adalah kosakata — dan untuk kosakata, [Glosarium](../../concepts/glossary.id.md) adalah tempat Library ini menyimpannya.

Satu dorongan terakhir, diperoleh setiap orang yang telah melakukan pekerjaan ini: biner pertama yang Anda baca akan terasa mustahil buram, dan yang kesepuluh tidak, dan perbedaannya bukanlah bakat. Ia adalah kosakata pola — bentuk loop, bau kode library, siluet validator — yang terkumpul satu kasus tercatat pada satu waktu. Simpan folder kasusnya. Baca ulang daftar hal tak diketahui Anda sendiri. Analis yang sedang Anda latih, kasus demi kasus, adalah Anda.

## 16. Bab ini dalam satu halaman
> **Ide besar:** Format lebih dulu, dua saksi, dua pandangan, prediksi sebelum menjalankan — dan hal yang belum diketahui selalu dicantumkan.


Jika semua lainnya memudar, pegang ini:

| Gagasan | Versi satu kalimatnya |
|---|---|
| Biner | Angka yang sangat panjang dengan struktur terdokumentasi — wadah bercerita sebelum kode berbicara |
| Format lebih dulu | Byte magic, bukan ekstensi, yang berkata berkas apa ini; format, prosesor, ukuran kata, dan endianness mengarahkan segalanya |
| Simpan | Salin berkas, hash ia, catat ia — temuan menempel pada hash atau tidak menempel pada apa pun |
| Triase | String, import, entropi, dan izin bersama membuat sketsa kemampuan dan membocorkan packing |
| Dua saksi | Statis melihat setiap jalur dan tidak ada nilai; dinamis melihat nilai nyata pada jalur yang Anda picu — periksa silang mereka |
| String dan import | Narasi program tentang dirinya — diikuti melalui rujukan silang, tidak pernah dipercaya sendirian |
| Dua pandangan | Disassembly tidak menafsirkan; dekompilasi menafsirkan dan dapat salah — verifikasi klaim yang memikul beban |
| Putaran | Hipotesis, bukti yang akan menyelesaikannya, uji mencukupi termurah, model yang direvisi, dituliskan |
| Prediksi | Model yang tidak dapat memprediksi hasil masukan segar adalah ringkasan yang memakai pakaian model |
| Arah | Urutan transformasi dan arah perbandingan, ditulis secara eksplisit — kesalahan termurah untuk dibuat, termudah untuk dicegah |
| Verifikasi | Selalu pada program nyata yang tidak diubah — vonis salinan yang ditambal adalah tentang salinannya |
| Kejujuran | Hal tak diketahui didaftar, kepercayaan dilabeli, jalan buntu dicatat — laporan adalah produknya |

## Sumber & bacaan lanjutan
> **Ide besar:** Dokumen primer dan skill pendamping adalah otoritas di mana pun bab ini menyederhanakan demi pengajaran.


- *General Reverse Engineering* — skill pendamping dalam library ini: [Arsenal/reverse-engineering/reverse-engineering-general/SKILL.md](../../../Arsenal/reverse-engineering/reverse-engineering-general/SKILL.md). Alur kerja lengkap, tabel keputusan, dan standar pelaporan tempat bab ini mengajar darinya.
- Spesifikasi ELF (Tool Interface Standard / System V ABI) dan spesifikasi PE/COFF Microsoft — dokumen utama untuk struktur format yang dideskripsikan dalam §2.
- Apple, *Mach-O File Format Reference* — load command, segment, dan biner universal.
- Dokumentasi proyek Ghidra (ghidra-sre.org) — disassembly, dekompilasi, dan alur kerja analisis platform gratis bawaan.
- Halaman manual Linux: `file(1)`, `readelf(1)`, `objdump(1)`, `nm(1)`, `strings(1)`, `strace(1)`, `ltrace(1)`, `gdb(1)` — rujukan otoritatif untuk setiap perintah yang ditampilkan dalam bab ini.
- Dokumentasi Frida (frida.re), angr (angr.io), Unicorn Engine (unicorn-engine.org), dan QEMU (qemu.org) — untuk kategori instrumentasi, eksekusi simbolik, dan emulasi dalam §11.
- Teknik MITRE ATT&CK® T1027 (Obfuscated Files or Information), T1140 (Deobfuscate/Decode Files or Information), dan T1497 (Virtualization/Sandbox Evasion) — perilaku lawan yang menjelaskan mengapa target melawan metode dalam bab ini.
- Dennis Yurichev, *Reverse Engineering for Beginners* (beginners.re) — teks gratis, sabar, sepanjang buku untuk pembaca yang ingin melanjutkan pada panjang buku.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
