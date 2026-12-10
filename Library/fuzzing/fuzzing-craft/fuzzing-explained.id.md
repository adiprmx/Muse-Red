# Fuzzing, Dijelaskan: Merusak Program dengan Memberinya Masukan Ngawur

*Anda di sini: Library ▸ Fuzzing & Riset Kerentanan ▸ Kerajinan Fuzzing — naik ke [indeks Kerajinan
Fuzzing](README.id.md) · [cabang Fuzzing](../README.id.md) · [pintu depan Library](../../README.id.md)*
**Tingkat:** <kbd>Mendalami</kbd> — mengasumsikan fondasi batang (bab Library 01–04); setiap istilah
baru tetap dijelaskan saat pertama kali dipakai.

```mermaid
flowchart LR
    A["Library"] --> B["Fuzzing and Vulnerability Research"]
    B --> C["Fuzzing Craft"]
    C --> D["Fuzzing, Explained"]
```

Setiap program yang pernah Anda pakai ditulis oleh orang-orang yang membayangkan sebagian masukan dan
tidak membayangkan sebagian lain. Mereka membayangkan berkas yang memang ingin Anda buka, nama dengan
panjang biasa, angka di dalam rentang yang diharapkan. Mereka tidak membayangkan berkas yang panjangnya
tiga byte dan mengaku memuat gambar, nama yang panjangnya empat puluh ribu karakter, angka yang negatif
di tempat yang hanya pernah dibicarakan angka positif. Maka, dengan andal, program rusak tepat di sana —
pada masukan yang tidak dibayangkan siapa pun. <mark>Fuzzing</mark> adalah kerajinan membayangkan
masukan-masukan itu toh: bukan satu per satu, dengan tangan, seperti yang dilakukan penguji yang cermat,
melainkan jutaan jumlahnya, secara otomatis, dengan mesin yang menghasilkan atau memutasi masukan,
memberikannya kepada program, dan mengawasi apa yang terjadi. Bab ini membangun seluruh kerajinan itu
dengan kata-kata sederhana — apa yang dilakukan mesin, mengapa mengawasi *ke mana program berjalan*
mengubah tebakan buta menjadi pencarian yang terarah, pintu kecil bernama harness yang Anda bangun agar
mesin dapat menjangkau satu fungsi, dan cara membaca apa yang jatuh keluar: sebuah crash, yang adalah
petunjuk dan bukan piala.

> [!NOTE]
> **Sekilas:** Fuzzing adalah pengujian negatif otomatis berskala besar — sebuah program yang memberi program lain jutaan masukan yang dimutasi dan mencatat kegagalannya.
> - Idenya: program rusak oleh masukan yang tidak dibayangkan siapa pun,
> jadi bayangkan jutaan masukan itu, secara otomatis.
> - Panduannya: fuzzer yang dipandu cakupan menyimpan masukan yang
> menjangkau kode baru, sehingga pencarian berjalan lebih dalam
> alih-alih mengembara.
> - Kerajinannya: harness yang kecil dan cepat, korpus benih yang baik,
> sanitizer yang membuat korupsi diam-diam menjadi terlihat, dan triase
> yang jujur atas setiap crash.

**Sebelum mulai:** Anda perlu fondasi batang terlebih dahulu — [01 · Cara kerja web](../../01-foundations-how-the-web-works.id.md) untuk bentuk umum program yang melayani masukan, dan di atas segalanya [04 · Cara kode berjalan](../../04-foundations-how-code-runs.id.md), yang membahas proses dan memori dari nol: apa artinya program berjalan, apa itu memorinya, dan apa sebenarnya crash secara fisik. Bab ini bersandar pada gambaran itu terus-menerus. Semua yang lebih baru dari itu — cakupan, mutasi, sanitizer — dijelaskan dengan kata-kata biasa saat pertama kali dipakai di sini. Anda juga memerlukan mesin yang Anda kendalikan dengan kompiler C; contoh nyatanya memakai Clang, yang merupakan perangkat standar untuk kerajinan ini.

> [!CAUTION]
> **Gerbangnya:** lakukan fuzzing pada kode dan sistem Anda sendiri; mengarahkan fuzzer ke layanan langsung milik orang lain adalah serangan, bukan riset.

**Referensi lengkap:** bab ini adalah panduan berjalan; referensi lengkap dan padat yang menjadi sumbernya — pemilihan mesin, teori cakupan secara mendalam, ilmu korpus, kamus, matriks sanitizer, fuzzing protokol dan stateful — adalah berkas skill: [Arsenal/fuzzing/offensive-fuzzing/SKILL.md](../../../Arsenal/fuzzing/offensive-fuzzing/SKILL.md). Ketika bab ini berjalan di satu jalur, skill itulah tempat seluruh petanya berada.

## Pertama, gerbang izin — dengan kata-kata sederhana

> **Ide besar:** Etikanya di sini luar biasa mudah — kode Anda, mesin Anda — dan ia tetap mudah hanya selama kedua separuhnya tetap benar.

Kebanyakan bab di library ini memerlukan gerbang izin yang panjang dan cermat, karena teknik-tekniknya
menjangkau keluar ke sistem orang lain. Bab ini berbeda, dan patut dipahami *mengapa* ia berbeda: fuzzer
tidak mengirim jutaan masukannya melintasi dunia. Ia menjalankan sebuah program — salinan sebuah
program, yang Anda bangun, di mesin yang Anda kendalikan — dan memberikan masukan kepada salinan lokal
itu, secepat yang bisa dilakukan mesin. Yang ditekan adalah milik Anda. Listriknya milik Anda. Crash-nya
terjadi di meja Anda. Itulah sebabnya etikanya mudah di sini: fuzzing, dilakukan dengan cara yang
diajarkan bab ini, adalah sesuatu yang Anda lakukan terhadap barang milik Anda sendiri.

Gerbangnya karena itu pendek, tetapi ia tetap sebuah gerbang. Sebelum kampanye sungguhan — kata skill
untuk pengujian fuzzing yang berkelanjutan — sang operator mencatat pekerjaan itu secara tertulis:

| Field | What to record |
|---|---|
| Target | Repository, binary, library, version, and commit |
| Owner | Person or team who owns the code or system |
| Permission | Who authorized fuzzing, when, and in what form |
| Scope in | Components, harnesses, hosts, and time window |
| Scope out | Components, data, and systems explicitly excluded |
| Environment | Local machine, lab, CI, or isolated cluster only |
| Data rules | No real user data in seeds; synthetic inputs only |
| Resource limits | CPU, memory, runtime cap, and stop conditions |
| Disclosure path | Where findings go and who triages them |
| Stop rule | Who can halt the run and how to reach them |

Aturan yang mengikuti catatan itu, dalam bahasa sehari-hari:

- Lakukan fuzzing hanya pada kode dan sistem di dalam ruang lingkup yang tercatat. Kode Anda sendiri
  tidak memerlukan izin siapa pun — itu separuh yang mudah — tetapi kode yang diberikan kepada Anda
  untuk ditinjau, atau yang Anda diundang untuk mengujinya, tetap berada di dalam syarat apa pun yang
  menyertai undangan itu.
- Jangan pernah mengarahkan fuzzer ke layanan produksi yang tidak Anda miliki. Begitu masukan
  meninggalkan mesin Anda dan mulai tiba di layanan langsung milik orang lain, aktivitas itu berhenti
  menjadi fuzzing dan menjadi serangan terhadap layanan itu — masukan yang sama, alat yang sama,
  tindakan yang sama sekali berbeda.
- Jangan pernah melakukan fuzzing pada layanan bersama atau pihak ketiga "untuk melihat apa yang
  terjadi". Tidak ada versi yang tidak berbahaya dari ini; layanan bersama mengalami kampanye Anda
  sebagai beban dan lalu lintas cacat bentuk, apa pun maksud Anda.
- Jangan memakai berkas pelanggan asli, tangkapan asli, atau kredensial asli sebagai masukan benih.
  Bangun benih secara sintetis, dan sanitasi apa pun yang diturunkan dari berkas asli sebelum ia masuk
  korpus.
- Sepakati plafon CPU, memori, dan disk sebelum kampanye panjang, dan apakah pengujian semalam
  diizinkan. Fuzzer dengan senang hati akan mengonsumsi setiap sumber daya yang Anda biarkan ia jangkau.
- Jika crash mengekspos data asli, berhenti, simpan buktinya, dan eskalasi. Jika ruang lingkupnya
  ambigu, jeda dan minta diperjelas secara tertulis. Crash pada target di luar ruang lingkup tetap di
  luar ruang lingkup: laporkan, jangan kejar.

> [!IMPORTANT]
> Perhatikan bahan pembentuk gerbang itu sebenarnya. Ia bukanlah larangan atas tekniknya; ia adalah batas
> di sekeliling *targetnya*. Tekniknya — memberi program masukan yang dimutasi — bersifat netral dan, pada
> kode Anda sendiri, jelas baik: beginilah pembangun yang cermat menemukan bug mereka sendiri sebelum
> orang asing menemukannya. Semua isi bab ini terjadi di sisi dekat batas itu, pada kode yang Anda miliki
> atau yang secara eksplisit Anda diundang untuk mengujinya.

## Idenya dalam satu kalimat

> **Ide besar:** Program rusak oleh masukan yang tidak dibayangkan siapa pun — jadi bayangkan jutaan masukan itu, secara otomatis.

Pegang seluruh subjek ini dalam satu kalimat terlebih dahulu, karena semua hal lain di bab ini adalah
mesin yang melayani kalimat itu:

> *Fuzzer menghasilkan atau memutasi masukan, menjalankan target, dan mencatat kegagalannya.*

Hanya itu. Targetnya adalah program — atau, lebih biasanya, satu sudut laparnya: pengurai, dekoder,
fungsi yang mengambil byte dari dunia luar dan mencoba memahaminya. Masukannya adalah berkas, paket,
pesan — apa pun yang dimakan target. Kegagalannya adalah bagian yang menarik, dan ia lebih luas daripada
yang disiratkan kata "crash": program dapat mati langsung, menggantung selamanya, mengonsumsi semua
memori yang tersedia, memicu assertion internal — pemeriksaan yang dibangun para pemrogram yang berkata
"ini seharusnya tidak pernah terjadi" — atau tertangkap oleh <mark>sanitizer</mark>, build yang
diinstrumentasi yang mengawasi operasi memori saat terjadi dan melaporkan yang melanggar aturan, bahkan
ketika program itu sendiri akan tersandung terus dalam diam. Kita akan menemui sanitizer dengan benar di
bawah; untuk sekarang, pegang mereka sebagai mikroskop yang dibautkan pada program, mengubah korupsi tak
kasat mata menjadi kegagalan yang terlihat dan bernama.

Mengapa ini bekerja begitu baik? Karena di mana bug tinggal. Kode yang menangani masukan biasa dilatih
terus-menerus — oleh para pengembang program itu sendiri, oleh rangkaian ujinya, oleh setiap pengguna
setiap hari — jadi bug di sana ditemukan dan diperbaiki dengan cepat. Kode yang menangani masukan *aneh*
— header cacat bentuk, berkas terpotong, kolom panjang yang berbohong — dilalui oleh hampir tidak
seorang pun, sering ditulis dengan cepat, dan diuji dengan fiksi sopan bahwa masukan selalu berbentuk
baik. Fuzzer adalah mesin untuk melalui jalan yang tidak dilalui: tak kenal lelah, dan sama sekali tanpa
fiksi sopan itu. Ia akan mencoba masukan yang kosong, masukan yang satu byte, header sah yang diikuti
sampah, berkas sah dengan satu angka diubah menjadi nilai terbesar yang dapat ditampung kolomnya.
Penguji manusia mencoba puluhan hal seperti ini lalu bosan; fuzzer mencoba jutaan dan tidak bosan.

Apa yang pandai ditemukan oleh fuzzing mengikuti langsung:

- Pembacaan dan penulisan di luar batas — program menjangkau keluar dari memori yang diberikan
  kepadanya, bug keamanan memori klasik.
- Kesalahan use-after-free dan double-free — memakai memori setelah menyerahkannya kembali, atau
  menyerahkannya dua kali.
- Luapan integer yang menjadi alokasi atau indeks yang buruk.
- Dereferensi null dan pembacaan yang tidak terinisialisasi.
- Kehabisan stack akibat rekursi tak terbatas.
- Kegagalan assertion dan abort yang dapat dijangkau.
- Hang dan ledakan algoritmik — masukan yang membuat program memakan waktu luar biasa lama.
- Ketidaksepakatan pengurai, ketika dua implementasi format yang sama diberi masukan yang sama dan
  menjawab berbeda.

Dan apa yang tidak ia lakukan, dinyatakan sekarang agar sisa bab ini tetap jujur: fuzzing tidak
membuktikan ketiadaan bug — kampanye yang sepi berarti pencarian tidak menemukan apa-apa, bukan berarti
tidak ada apa-apa. Ia tidak menemukan cacat yang memerlukan kredensial sah dan alur kerja untuk
dijangkau, dan ia tidak menggantikan tinjauan kode maupun pemodelan ancaman; ia melengkapinya, menutupi
tanah yang tidak dapat ditutupi keduanya pada skala besar.

```diff
- A quiet fuzzing campaign means the code is safe
+ A quiet campaign means the search found nothing — absence of findings is not proof of absence
```

## Fuzzing bodoh dan fuzzing cerdas, dengan kata-kata sederhana

> **Ide besar:** Fuzzer bodoh menebak secara buta; fuzzer cerdas mengawasi ke mana setiap tebakan membawa program, dan menyimpan tebakan yang pergi ke tempat baru.

Fuzzer-fuzzer pertama bersifat bodoh, dan "bodoh" di sini adalah deskripsi teknis, bukan hinaan.
<mark>Fuzzer bodoh</mark> menghasilkan masukan kurang lebih secara buta — byte acak, atau masukan asli
dengan kerusakan acak yang dilakukan padanya — memberikannya, dan menunggu sesuatu mati. Ia tidak tahu
apa-apa tentang format yang ia serang dan tidak belajar apa-apa dari setiap pengujian. Fuzzing bodoh
benar-benar berguna: ia sepele untuk disiapkan, tidak memerlukan kerja sama dari target, dan terhadap
program yang longgar — yang menerima hampir apa pun dan mengembara jauh ke dalam kodenya sendiri sebelum
menolak — volume semata menemukan bug asli. Seluruh kelas bug pertama kali dipanen dengan cara ini.

Tetapi bayangkan apa yang dihadapi fuzzer bodoh ketika targetnya ketat. Misalkan formatnya diawali empat
byte ajaib yang persis — tanda tangan tetap yang diperiksa pengurai sebelum melakukan apa pun. Byte acak
akan cocok dengan tanda tangan empat byte tertentu kira-kira sekali dalam empat miliar percobaan, jadi
fuzzer bodoh menghabiskan hidupnya memantul di pintu depan, menguji jalur penolakan jutaan kali dan kode
penguraian yang sesungguhnya hampir tidak pernah. Semakin dalam pemeriksaan program, semakin pencarian
terkonsentrasi pada lapisan terdangkalnya. Itulah dinding yang ditabrak fuzzing bodoh, dan semua hal
"cerdas" tentang fuzzing modern adalah jalan menembus atau mengelilingi dinding itu.

<mark>Fuzzer cerdas</mark> — dalam praktik saat ini, hampir selalu yang <mark>dipandu cakupan</mark> —
berbeda dalam satu hal yang menentukan: ia *mengawasi*. Target dibangun dengan instrumentasi, pembukuan
ekstra yang ditenun ke dalam program yang dikompilasi, sehingga setiap pengujian melaporkan bagian kode
mana yang benar-benar dijangkau masukan. Ketika sebuah masukan menjangkau kode yang belum pernah
dijangkau masukan sebelumnya, fuzzer menyimpannya — menambahkannya ke himpunan kerjanya,
<mark>korpus</mark>-nya — dan memutasi *itu* berikutnya, karena masukan yang membuka ruangan baru adalah
titik awal terbaik untuk membuka ruangan berikutnya. Pencarian berhenti menjadi jalan acak dan menjadi
penjelajahan terarah: generasi demi generasi, korpus mengumpulkan masukan yang secara kolektif mencakup
semakin banyak program, dan garis depannya terus bergerak lebih dalam. Bagian berikutnya membongkar
mekanisme panduan itu; tugas bagian ini adalah kontrasnya sendiri.

Ada sumbu kecerdasan kedua, tentang *bagaimana masukan dibuat* alih-alih bagaimana mereka disimpan:

- **Fuzzing mutasional** berangkat dari masukan benih asli dan menerapkan suntingan yang buta struktur —
  balik bit, ubah byte, hapus blok, sambung dua masukan menjadi satu. Ia tidak memerlukan pengetahuan
  format untuk memulai dan merupakan bawaan yang benar untuk kebanyakan pengurai native. Kelemahannya
  adalah keabsahan: kebanyakan mutan ditolak lebih awal.
- **Fuzzing generasional** menciptakan masukan dari nol, dari model format yang ditulis manusia. Masukan
  yang dihasilkan kebanyakan sah, jadi mereka masuk dalam — tetapi hanya ke tempat yang dibayangkan
  model; generator tidak pernah mengeluarkan apa yang tidak ia ketahui.
- **Fuzzing berbasis tata bahasa, atau sadar struktur,** duduk di antara keduanya: mutasi *representasi
  terurai* dari masukan — pohon kolom dan catatan — lalu serialisasikan kembali menjadi byte, sehingga
  aturan struktural masukan selamat dari mutasi sementara nilai-nilainya berubah.

Ketiganya bukanlah saingan melainkan lapisan. Kebanyakan kampanye nyata berangkat secara mutasional,
menambahkan kamus token penting milik format — byte ajaib, kata kunci, tag — dan meraih kesadaran
struktur hanya ketika pencarian tersendat di gerbang yang tidak dapat ditembus mutasi buta. Skill
menyajikan perbandingan lengkapnya; contoh nyata bab ini sengaja bertahan dengan bawaan yang umum, mesin
mutasional yang dipandu cakupan, agar Anda dapat menyaksikan putaran intinya bekerja tanpa mesin
tambahan.

```mermaid
flowchart TD
    A["Seed corpus - real, small, valid inputs"]
    B["Pick an input and mutate it"]
    C["Run the target under instrumentation"]
    D{"Did it crash or trip a sanitizer?"}
    E["Save the input - a finding to triage"]
    F{"Did it reach new code?"}
    G["Keep it - add to the corpus"]
    H["Discard it"]
    A --> B
    B --> C
    C --> D
    D -->|"yes"| E
    D -->|"no"| F
    F -->|"yes"| G
    F -->|"no"| H
    G --> B
    H --> B
```

> [!TIP]
> Kosakatanya, ditetapkan sekali: **mesin** adalah program fuzzing itu sendiri (libFuzzer, AFL++,
> honggfuzz — keluarga-keluarganya mendapat bagiannya sendiri di bawah). **Target** adalah kode yang
> diuji. **Korpus** adalah himpunan masukan menarik yang disimpan. **Mutasi** adalah satu suntingan pada
> satu masukan. **Eksekusi** adalah satu pengujian target pada satu masukan — dan eksekusi per detik
> adalah kecepatan yang melipatgandakan semua hal lain dalam kerajinan ini, itulah sebabnya begitu banyak
> rekayasa fuzzing sebenarnya adalah rekayasa kecepatan.

## Cakupan: indra penciuman fuzzer

> **Ide besar:** Cakupan adalah umpan balik, bukan tujuan — ia memberi tahu fuzzer masukan mana yang pergi ke tempat baru, seperti penciuman memberi tahu pelacak bahwa jejaknya hangat.

Panduan cakupan layak mendapat bagiannya sendiri karena ia adalah satu ide yang memisahkan fuzzing
modern dari jenis yang buta, dan karena ia banyak disalahpahami sebagai skor yang harus dimaksimalkan.
Ia bukan skor. Ia adalah *indra*.

Mulailah dengan apa yang sebenarnya diukur instrumentasi. Ketika program dikompilasi untuk fuzzing,
kompiler menyisipkan perekam kecil di sendi-sendi kode — secara teknis, pada <mark>tepi</mark> (edge) di
antara blok dasar, di mana blok dasar adalah rangkaian instruksi lurus dengan satu jalan masuk dan satu
jalan keluar. Setiap pengujian target menghasilkan peta: tepi-tepi ini menyala, yang itu tidak, dan
kira-kira berapa kali masing-masing menyala — hitungannya dikelompokkan secara kasar (sekali, dua kali,
beberapa kali, banyak kali), karena loop yang diambil tiga kali dan loop yang diambil empat kali dapat
mengarah ke kode berikutnya yang berbeda, sedangkan loop yang diambil seribu kali dan yang seribu satu
kali jarang berbeda. Fuzzer membandingkan peta setiap pengujian dengan peta global dari semua yang telah
terlihat sejauh ini. Masukan yang menyalakan bit baru — tepi yang belum pernah menyala, atau tepi lama
dalam kelompok hitungan baru — secara terbukti telah membawa program ke tempat yang belum pernah ia
kunjungi. Masukan itu disimpan. Semua yang lain dibuang. Putaran umpan balik tunggal itu, diulang jutaan
kali, adalah seluruh triknya: pencarian acak menjadi penjelajahan terarah, karena korpus selalu
merupakan himpunan kunci yang masing-masing membuka setidaknya satu pintu baru.

Bayangkan ia sebagai indra penciuman. Fuzzer tidak dapat melihat logika program; ia tidak memahami apa
*arti* kode apa pun. Tetapi ia dapat mengatakan, untuk setiap masukan, "lebih hangat" atau "lebih
dingin" — wilayah baru atau lama. Anjing pelacak juga tidak memahami buruannya. Ia mengikuti gradien,
dengan sabar, dan gradien itu cukup. Cakupan adalah gradiennya.

> [!IMPORTANT]
> Apa yang tidak dapat dikatakan cakupan kepada Anda sama pentingnya. Ia tidak dapat mengatakan apakah
> kode yang dijangkau masukan *diperiksa dengan benar* — menjangkau fungsi bukanlah mengujinya. Ia tidak
> dapat mengatakan apakah kode yang tidak terjangkau memang dapat dijangkau sama sekali, atau hanya
> *belum* terjangkau. Dua masukan dengan cakupan identik dapat membawa data yang sangat berbeda, dan salah
> satunya mungkin jauh lebih dekat ke bug. Dan cakupan diukur pada build yang diinstrumentasi: kode yang
> dikompilasi keluar, kode di library yang tidak diinstrumentasi, dan kode di proses anak tidak terlihat
> oleh peta. Memaksimalkan persentase cakupan karena itu bukanlah tujuannya; beberapa persen terakhir
> biasanya adalah penangan kesalahan dan cabang platform yang memakan usaha luar biasa untuk hasil bug
> yang kecil. Metrik operasionalnya adalah bug per jam-CPU, dan cakupan adalah cara Anda menyetir ke arah
> mereka, bukan tujuannya.

Satu trik umpan balik lagi menjelaskan bagaimana fuzzer menembus dinding byte ajaib dari bagian
sebelumnya. Pemeriksaan kesetaraan yang ketat — "apakah kolom empat byte ini sama dengan nilai persis
ini?" — hampir mustahil dipenuhi mutasi buta: kira-kira satu peluang dalam empat miliar per percobaan
untuk nilai 32-bit. Jadi mesin modern menambahkan <mark>penelusuran perbandingan</mark>: instrumentasi
yang mencatat operan perbandingan saat berjalan — apa yang dipasok masukan, dan apa yang dibandingkan
kode terhadapnya. Ketika fuzzer melihat program membandingkan byte masukan terhadap konstanta, ia dapat
mencoba *mensubstitusikan konstanta itu ke dalam masukan*. Gerbang yang dijaga program itu sendiri
menyerahkan kuncinya kepada fuzzer. Di libFuzzer ini berasal dari instrumentasi `trace-cmp` milik
kompiler dan mode value-profiling-nya; di AFL++ ide yang sama disebut CmpLog. Penelusuran perbandingan
memakan kecepatan, jadi ia dinyalakan ketika kampanye tersendat di gerbang yang diketahui. Dan ia punya
batas yang jujur: ia tidak dapat memperbaiki checksum — tidak ada operan yang teramati yang *adalah*
checksum sah untuk data yang dimutasi hingga checksum itu sendiri dihitung ulang, yang merupakan
pekerjaan harness, bukan pekerjaan umpan balik.

```mermaid
flowchart TD
    A["Instrumented target runs one input"]
    B["Coverage map records edges fired and hit counts"]
    C["Fuzzer compares map with the global map"]
    D{"New edge or new hit-count bucket?"}
    E["Input joins the corpus - mutate it next"]
    F["Input is discarded - the trail is cold"]
    G["Comparison tracing logs near-miss operands"]
    H["Mutator substitutes logged constants into inputs"]
    C --> D
    A --> B
    B --> C
    D -->|"yes"| E
    D -->|"no"| F
    B --> G
    G --> H
    H --> E
```

## Harness: pintu kecil yang Anda bangun

> **Ide besar:** Harness adalah pintu kecil yang Anda bangun menuju satu fungsi, agar fuzzer dapat memberi makan fungsi itu secara langsung — harness yang kecil dan cepat mengalahkan yang besar dan lambat setiap kali.

Fuzzer memerlukan tempat untuk menuangkan masukannya. Memberikannya melalui pintu depan normal target —
memulai seluruh aplikasi, menunggu ia memuat, menyerahkan berkas kepadanya, menunggu ia selesai,
mematikannya — memakan mungkin satu detik per masukan, dan satu detik per masukan berarti beberapa ribu
masukan per jam: pencarian yang tidak pergi ke mana-mana. Jawaban kerajinan ini adalah
<mark>harness</mark>: program kecil yang Anda tulis, yang seluruh tugasnya adalah mengambil blok byte
dari fuzzer dan menyerahkan byte itu secara langsung kepada satu fungsi yang ingin Anda uji — titik
masuk pengurai, dekoder, fungsi yang mengonsumsi data tak tepercaya. Tanpa memulai aplikasi. Tanpa
antarmuka pengguna. Tanpa berkas di disk dalam putaran panas. Hanya byte masuk, fungsi dipanggil,
kembali. Harness dalam-proses yang baik menjalankan target ribuan kali per detik, dan pada kecepatan itu
statistik pencariannya berubah total: jutaan masukan sehari, cakupan dalam dalam hitungan jam.

Di sinilah bab batang 04 membuktikan gunanya. Harness adalah klaim tentang proses dan memori: *proses
ini akan dipertahankan hidup dan diberi masukan demi masukan* — yang berarti semua yang ditinggalkan
fungsi target di memori masih ada di sana ketika masukan berikutnya tiba. Keadaan yang bocor
antar-masukan adalah bug harness yang meracuni lebih banyak kampanye daripada bug lain mana pun: crash
yang tidak dapat direproduksi, karena ia memerlukan sisa masukan sebelumnya. Disiplinnya mengikuti
langsung: bangun harness terkecil yang menjangkau permukaan target, inisialisasi sekali di luar jalur
per-masukan di tempat mesin mengizinkannya, atur ulang atau isolasi keadaan yang bocor, tolak masukan
yang terlalu besar lebih awal dengan pemeriksaan panjang yang murah, dan kembali dengan bersih pada
masukan tidak sah alih-alih keluar dari proses. Jaga harness tetap deterministik — tanpa keacakan, tanpa
jam, tanpa jaringan — karena temuan yang tidak dapat Anda putar ulang adalah temuan yang tidak dapat
Anda buktikan.

Harness juga adalah tempat gerbang sulit ditangani dengan jujur. Ingat masalah checksum dari bagian
cakupan: mutasi merusak checksum, dan target yang memverifikasi checksum sebelum mengurai akan menolak
hampir setiap mutan di pintu. Perbaikannya bukanlah berharap; melainkan memutuskan, secara eksplisit, di
mana batas fuzzing berada. Pilihan jujur yang umum:

| Gate | Harness-level answer |
|---|---|
| Magic header | Seed with a valid header, and put the magic bytes in the dictionary |
| Checksum or CRC | Harness or custom mutator recomputes the checksum after each mutation |
| Compression layer | Mutate the decompressed form; the harness recompresses before calling the target |
| Length consistency | Mutator repairs length fields after edits |
| Encryption or signing | Fuzz *after* the verification step — the harness calls the code inside the gate |
| Deep nesting limit | Seeds at several depths, plus a size cap in the harness |

Masing-masing adalah pertukaran yang harus dapat Anda nyatakan dengan lantang: fuzzing setelah
pemeriksaan tanda tangan berarti kode tanda tangan itu sendiri tidak sedang di-fuzzing oleh kampanye
ini. Itu sering merupakan pertukaran yang benar — pengurai di balik gerbang adalah risiko yang lebih
besar — tetapi ia adalah pertukaran, yang dicatat dalam catatan kampanye, bukan kecelakaan. Daun
terencana dari ranting ini, `harness-engineering-explained`, menjadikan pintu itu sendiri sebagai
seluruh subjeknya; bab ini hanya memerlukan satu harness yang bekerja, dan bagian berikutnya
membangunnya.

```diff
- Point the fuzzer at the whole application and let it figure things out
+ Build a small harness into the one function that eats untrusted bytes — small and fast beats large and slow
```

## Contoh nyata: satu target kecil, satu bug asli

> **Ide besar:** Semua hal di atas menjadi nyata saat Anda menyaksikan fuzzer menemukan bug yang Anda tanam dan dapat Anda tunjuk — dalam kode yang dapat Anda baca dalam sekali duduk.

Cukup deskripsi. Inilah penyiapan yang lengkap dan bekerja: pengurai C kecil dengan bug asli dari kelas
klasik, harness libFuzzer yang membungkusnya, dan perintah persis untuk membangun dan menjalankannya.
Tidak ada apa pun di bagian ini yang merupakan kode semu ilustratif; berkas di bawah dikompilasi persis
sebagaimana tertulis dengan Clang, dan bug yang dikandungnya adalah bug yang akan ditemukan fuzzer.

Targetnya berpura-pura mengurai format paket kecil. Paket diawali empat byte ajaib, `FUZZ`. Byte kelima
adalah panjang: berapa byte muatan yang mengikuti. Pengurai menjumlahkan byte muatan dan mengembalikan
jumlahnya. Bug-nya adalah yang tertua di bidang ini, bersembunyi dalam satu baris yang memercayai: byte
panjang dipercaya tanpa pernah memeriksa bahwa masukan benar-benar *mengandung* byte muatan sebanyak
itu. Jika panjang berkata 200 dan masukan berisi 6 byte seluruhnya, loop penjumlahan dengan ceria
membaca jauh melewati akhir masukan — <mark>pembacaan di luar batas</mark>, membaca memori yang tidak
pernah diberikan kepada program. Pada build biasa ini mungkin mengembalikan sampah, atau crash, atau —
yang terburuk — tampak bekerja. Di bawah AddressSanitizer, sanitizer yang dipasangkan bab ini dengan
fuzzer, ia tertangkap pada kali pertama ia terjadi, disebutkan namanya, dan dilaporkan dengan baris yang
persis.

```c
// target.c — a tiny packet parser with a real bug, for this chapter.
// Format: 4 magic bytes "FUZZ", 1 length byte, then that many
// payload bytes. The parser returns the sum of the payload bytes.
#include <stddef.h>
#include <stdint.h>
#include <string.h>

static int ParsePacket(const uint8_t *data, size_t size) {
    if (size < 5) return 0;
    if (memcmp(data, "FUZZ", 4) != 0) return 0;
    uint8_t len = data[4];
    // BUG: len is trusted without checking that the input really
    // holds 5 + len bytes, so the loop reads past the end of the
    // input whenever len is larger than size - 5.
    unsigned int sum = 0;
    for (uint8_t i = 0; i < len; i++) {
        sum += data[5 + i];
    }
    return (int)sum;
}

int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
    (void)ParsePacket(data, size);
    return 0;
}
```

Baca bagian harness-nya, fungsi terbawah, sekali lagi. Itulah seluruh pintunya: libFuzzer memanggil
`LLVMFuzzerTestOneInput` dengan byte dan panjang setiap masukan yang dimutasi, fungsi itu menyerahkannya
kepada pengurai, dan kembali. Tanpa `main`, tanpa berkas, tanpa penyiapan per masukan. Perintah build
mengompilasi target dengan tiga hal yang dilebur bersama — mesin fuzzing itu sendiri (`fuzzer`),
instrumentasi cakupan yang menyertainya, dan AddressSanitizer (`address`) — ditambah informasi debug
(`-g`) agar laporan menyebutkan nama fungsi dan baris, pada tingkat optimasi sedang (`-O1`):

```bash
clang -g -O1 -fsanitize=fuzzer,address target.c -o target
```

Beri fuzzer satu benih jujur — paket kecil yang sah — dan direktori korpus untuk bekerja. Perintah ini
menulis delapan byte `FUZZ`, panjang 3, dan tiga byte muatan, memakai escape printf agar byte-bytanya
persis:

```bash
mkdir -p corpus
printf 'FUZZ\x03\x01\x02\x03' > corpus/seed1
```

Lalu jalankan fuzzer terhadap korpus, dibatasi enam puluh detik untuk perjalanan pertama ini:

```bash
./target corpus -max_total_time=60
```

Apa yang terjadi, dalam urutan yang akan Anda lihat: mesin memuat benih, menjalankannya, dan mulai
memutasi. Kebanyakan mutan mati di pemeriksaan ajaib; yang disimpan adalah mutan mana pun yang
menjangkau kode baru. Cepat atau lambat — dengan penelusuran perbandingan membantu di `memcmp`, dan
mutasi biasa cukup mampu memperbesar byte panjang dengan sendirinya — tiba masukan yang byte panjangnya
melampaui muatan aslinya. Loop berjalan keluar dari akhir buffer, AddressSanitizer menyala, dan
pengujian berhenti dengan laporan yang bentuknya selalu sama: kelas kesalahan (`heap-buffer-overflow`,
sebuah pembacaan), fungsi dan baris yang ia salahkan (`ParsePacket`, di baris penjumlahan), dan jejak
stack. Mesin menyimpan masukan pelanggar ke berkas bernama `crash-` diikuti hash, di direktori tempat
Anda menjalankan.

Berkas yang disimpan itu adalah kristal benih temuan. Memutarnya ulang adalah satu perintah — biner yang
sama, berkas itu sebagai satu-satunya argumennya — dan ia harus mereproduksi laporan sanitizer yang sama
setiap kali:

```bash
./target crash-<hash>
```

> [!WARNING]
> Satu peringatan jujur tentang pengujian pertama: jika fuzzer malah melaporkan crash *di dalam harness* —
> atau tanpa crash dan cakupan datar — curigai pintunya sebelum rumahnya. Harness yang memberikan byte
> yang salah, membocorkan keadaan antar-masukan, atau nyaris tidak menjangkau fungsi target menghasilkan
> persis gejala-gejala itu. Skill berkata blak-blakan tentang ini: perbaiki crash harness yang merupakan
> bug harness, bukan bug target, dan perlakukan garis cakupan yang langsung datar sebagai pengakuan
> harness bahwa ia terlalu dangkal. Dalam contoh nyata ini harness-nya lima baris dan bug-nya asli, jadi
> pengujian yang bersih seharusnya menemukannya dengan cepat; pada kode asli, urutan kecurigaan itu —
> harness dulu, target kedua — akan menghemat hari-hari Anda.

> [!TIP]
> Perhatikan apa yang *tidak* Anda perlukan: tanpa kerajinan muatan, tanpa eksploitasi, tanpa kepintaran
> tentang bug sebelumnya. Anda tidak menemukan bug itu dengan memikirkannya. Anda membangun kondisinya —
> pintu yang dapat dijangkau, benih yang jujur, sanitizer yang mengawasi — dan pencarian menemukannya.
> Pembalikan itu adalah seluruh karakter kerajinan ini, dan itulah sebabnya fuzzing berskala di tempat
> pengujian manual tidak bisa: keterampilan manusianya berpindah dari membayangkan masukan menjadi
> *mengarahkan mesin yang membayangkannya*.

## Korpus dan mutasi: ingatan dan imajinasi fuzzer

> **Ide besar:** Korpus adalah ingatan fuzzer — kualitas kampanye dibatasi oleh kualitas korpus lebih sering daripada oleh kepintaran mutator.

Dua bagian yang bekerja layak mendapat nama sebelum bagian kampanye memahaminya. Yang pertama adalah
<mark>mutasi</mark>, suntingan yang dilakukan mesin terhadap masukan. Repertoar standarnya, dengan
kata-kata sederhana:

| Mutation | What it does to the input | When it helps |
|---|---|---|
| Bit flip | Flips single bits or small groups | Header fields, flags, booleans |
| Byte set | Replaces bytes with interesting values | Lengths, types, opcodes |
| Arithmetic | Adds or subtracts small amounts | Sizes, offsets, counts |
| Block insert | Inserts a chunk, often from the dictionary | Keywords, tags, records |
| Block delete | Removes a span of bytes | Truncation and missing-field paths |
| Block duplicate | Repeats an existing span | Repeated records, chunk lists |
| Splice | Combines two corpus inputs into one | Merging two valid structures |
| Havoc | Stacks many random mutations at once | Broad exploration after warm-up |

Lihat tabel itu melalui mata contoh nyata. Bug-nya memerlukan tepat satu suntingan: byte panjang
ditumbuhkan melampaui ukuran asli masukan. *Aritmetika* pada byte itu melakukannya; begitu juga *byte
set* dengan nilai pengganti yang besar; *bit flip* pada bit teratasnya mengubah panjang 3 menjadi
panjang 131. Tiga jalan menuju crash yang sama — itulah sebabnya fuzzer yang memutasi secara buta tetapi
*menyimpan yang bekerja* begitu sulit dijauhkan dari bug seperti ini. Ia tidak memerlukan ide yang
benar. Ia memerlukan cukup percobaan, dan ingatan untuk percobaan yang pergi ke tempat baru.

Ingatan itu adalah bagian kerja kedua: <mark>korpus</mark>. Semua kegunaan korpus mengikuti satu prinsip
— ia adalah himpunan masukan yang secara kolektif mencakup program, dijaga sekecil dan secepat mungkin.
Pemilihan benih, dilakukan dengan baik, mematuhi daftar pendek: utamakan masukan *terkecil* yang melatih
setiap fitur; berangkat dari masukan yang diterima target sampai selesai; beragam — satu benih per
fitur, opsi, dan sub-format; jaga benih tetap independen alih-alih nyaris duplikat satu sama lain; jaga
mereka tetap sintetis, dibangun dengan tangan di tempat berkas asli akan membawa data asli; dan catat
asal setiap benih. Sumber benih terbaik biasanya adalah berkas uji proyek itu sendiri, contoh minimal
buatan tangan, contoh spesifikasi, dan berkas yang dihasilkan oleh enkoder target sendiri.

Anti-polanya sama konkretnya. Menabur dengan beberapa berkas dunia-nyata berukuran multi-megabyte
membuat fuzzer menghabiskan anggarannya mengurai data massal alih-alih menjelajahi logika. Menabur hanya
dengan masukan tidak sah memulai pencarian di jalur penolakan, di mana ia harus menemukan kembali
keabsahan secara kebetulan. Dan membiarkan korpus tumbuh tak terbatas dengan tenang memperlambat setiap
eksekusi, hingga kampanye menghabiskan jam-jamnya membaca ulang ingatannya sendiri. Kebiasaan penawarnya
adalah <mark>minimisasi</mark> — juga disebut distilasi korpus: simpan, untuk setiap tepi yang tercakup,
masukan terkecil dan tercepat yang diketahui mencakupnya, dan buang sisanya. Jalankan sebelum kampanye
panjang pertama, setelah menggabungkan korpus dari pengujian paralel, dan sebelum memasukkan korpus ke
kontrol versi. Mode merge libFuzzer melakukan pekerjaan ini untuk korpusnya sendiri; AFL++ mengirimkan
minimizer khusus. Satu peringatan, dan ini peringatan skill sendiri: minimisasi bersifat relatif
terhadap satu build dan satu orakel, jadi simpan arsip tak-terminimisasi dari masukan menarik secara
terpisah. Korpus yang terminimisasi adalah untuk kecepatan, bukan untuk catatan sejarah.

<mark>Kamus</mark> melengkapi perangkat ini: berkas kecil berisi token — byte ajaib, kata kunci, tag,
integer batas — yang disisipkan atau disubstitusikan mutator sebagai satuan utuh, sehingga fuzzer tidak
harus merangkai kata-kata penting format itu satu byte acak dalam satu waktu. Puluhan entri cocok untuk
kebanyakan format biner; format teks yang kaya kata kunci mungkin menginginkan beberapa ratus; ribuan
biasanya mengencerkan alih-alih membantu, karena mutator menghabiskan anggarannya menyisipkan token yang
tidak pernah berguna. Bangun kamus pertama dari spesifikasi dan konstanta string milik sumber itu
sendiri, lalu tumbuhkan hanya di tempat pengujian asap menunjukkan pencarian tersendat.

> [!NOTE]
> Ritme kampanye, dirangkai dari bagian-bagiannya: harness, benih dikumpulkan dan diminimisasi, kamus
> kecil, lalu *pengujian asap* — beberapa menit, mengawasi eksekusi per detik dan apakah cakupan masih
> tumbuh. Baru kemudian kampanye yang sesungguhnya: berjam-jam hingga berhari-hari, batas ditetapkan
> secara eksplisit, pemeriksaan pada interval yang direncanakan. Kurva cakupan yang datar sejak menit
> pertama juga merupakan informasi — harness dangkal, benih salah, gerbang yang belum dilewati — dan lebih
> murah mempelajarinya di pengujian asap daripada di hari ketiga.

## Crash adalah petunjuk, bukan piala: triase dengan kata-kata sederhana

> **Ide besar:** Crash tanpa akar penyebab hanyalah titik awal — triase adalah pekerjaan jujur yang mengubah tumpukan berkas crash menjadi daftar pendek bug yang asli dan berbeda.

Biarkan fuzzer berjalan semalam dan ia akan menyerahkan direktori berisi berkas crash kepada Anda.
Naluri pemula adalah menghitungnya. Tahan itu. Seratus berkas crash mungkin adalah satu bug yang
mengenakan seratus masukan yang sedikit berbeda, atau beberapa bug berbeda yang bercampur, dan hitungan
itu sendiri tidak memberi tahu Anda apa-apa tentang keduanya. <mark>Triase</mark> adalah pekerjaan
disiplin yang mengubah tumpukan itu menjadi pengetahuan, dan langkah-langkahnya sederhana, dan tidak
satu pun yang opsional:

1. **Deduplikasi.** Kelompokkan crash berdasarkan laporan sanitizer dan jejak stack-nya — rantai
   panggilan fungsi yang mengarah ke kegagalan. Crash dengan tanda tangan yang sama hampir selalu adalah
   bug yang sama. Tanda tangan unik, bukan jumlah berkas, adalah hasil nyata kampanye.
2. **Putar ulang.** Jalankan setiap crash unik terhadap build yang bersih, beberapa kali. Ia harus gagal
   dengan cara yang sama setiap kali. Pemutaran ulang yang deterministik adalah yang membuat temuan
   dapat ditindaklanjuti; crash yang tidak mau bereproduksi adalah rumor, dan rumor dilaporkan sebagai
   rumor atau tidak sama sekali.
3. **Buang yang bukan milik target.** Crash yang tidak bereproduksi pada build bersih, dan crash yang
   jejaknya menyalahkan harness alih-alih kode target, meninggalkan tumpukan di sini. Keduanya fenomena
   asli; tidak satu pun adalah temuan.
4. **Minimisasi.** Kecilkan setiap reproduktor yang selamat — secara otomatis, dengan pereduksi mesin —
   sambil mempertahankan kegagalannya. Masukan yang terminimisasi adalah yang terkecil yang masih memicu
   bug: yang dapat dibaca, di-debug, dan ditambahkan ke rangkaian uji oleh pemelihara. Crash delapan
   byte mengajarkan; crash dua megabyte hanya menuduh.
5. **Klasifikasi.** Sebutkan jenis kegagalan masing-masing: kesalahan memori, assertion, timeout,
   kehabisan memori, kesalahan logika. Kelasnya menentukan siapa yang memperbaikinya dan seberapa
   mendesak.
6. **Akar penyebab.** Untuk setidaknya temuan teratas, ikuti jejaknya ke fungsi dan baris, dan dapat
   mengatakan, dalam bahasa sederhana, properti masukan apa yang memicu jalur yang cacat. "Ia crash"
   adalah pengamatan. "Byte panjang dipercaya tanpa pemeriksaan terhadap ukuran masukan yang sebenarnya,
   sehingga loop penjumlahan membaca melewati buffer" adalah akar penyebab — dan ia, bukan kebetulan,
   adalah persis kalimat yang dibangun oleh contoh nyata agar Anda dapat mengatakannya.
7. **Peringkat dengan jujur.** Urutkan temuan berdasarkan keterjangkauan — siapa yang dapat memasok
   masukan seperti itu dalam penerapan nyata — dan berdasarkan sifat kegagalannya, tanpa pembesaran.
   Penolakan layanan dilaporkan sebagai penolakan layanan. Eksekusi kode diklaim hanya dengan bukti,
   tidak pernah sebagai peningkatan dekoratif dari sebuah crash.

```diff
- One hundred crash files means one hundred vulnerabilities
+ One hundred crash files may be one bug — deduplicate by stack trace before counting anything
```

> [!IMPORTANT]
> Aturan kejujurannya adalah bagian ini, jadi mereka mendapat penekanannya sendiri: jangan pernah
> melaporkan crash yang belum direproduksi sebagai kerentanan. Jangan pernah membesarkan crash menjadi
> klaim eksploitasi tanpa analisis terpisah yang membuktikannya. Laporkan duplikat sebagai duplikat — para
> pemelihara menghargai kejujuran itu lebih daripada volume, dan laporan Anda berikutnya dipercaya karena
> laporan ini akurat. Dan simpan korpus crash mentah secara privat hingga perbaikan ada: reproduktor
> terminimisasi untuk bug yang belum ditambal adalah bahan kerja, bukan suvenir.

Apa sebenarnya crash itu, secara fisik — apa yang dilakukan prosesor dan memori program pada momen
kegagalan, mengapa sebagian crash langsung fatal dan yang lain adalah korupsi diam-diam, dan cara
membaca satu crash seperti mekanik membaca bangkai — adalah subjek bab crash di cabang pengembangan
eksploitasi, dan ia adalah bacaan lanjutan yang alami setelah bab ini: [Apa Sebenarnya Crash
Itu](../../exploit-dev/memory-corruption/what-a-crash-really-is.id.md). Triase bab ini memberi tahu Anda
cara memilah tumpukan; bab itu mengajarkan Anda memahami setiap item di dalamnya. Kedua kerajinan
bertemu persis di sini, pada berkas tersimpan bernama `crash-…`: fuzzing menghasilkannya pada skala
industri, dan pengembangan eksploitasi dimulai dengan membaca satu di antaranya dengan benar.

> [!TIP]
> Laporan temuannya, ketika triase selesai, pendek karena pekerjaannya panjang: ringkasan satu kalimat
> yang menyebutkan kelas bug dan komponen; versi yang terpengaruh, dengan persis; reproduktor
> terminimisasi, dilampirkan; jejak sanitizer lengkap; akar penyebab dalam bahasa sederhana; dan siapa
> yang dapat menjangkau bug itu dalam penerapan nyata. Lalu putarannya tertutup — masukan setiap bug yang
> diperbaiki bergabung dengan korpus regresi secara permanen.

## Panen terkenal: apa yang sebenarnya ditemukan fuzzing

> **Ide besar:** Fuzzing bukanlah ide menjanjikan yang menunggu bukti — ia adalah sumber terbukti dari sebagian besar kerentanan asli yang ditemukan di kode yang paling banyak diperiksa di dunia.

Adil untuk bertanya, pada titik ini, apakah semua mesin ini benar-benar membuahkan hasil di luar contoh
yang ditanam. Jawaban jujurnya adalah bahwa rekam jejak fuzzing adalah alasan ia diajarkan sama sekali:
fuzzing yang dipandu cakupan telah menjadi salah satu mesin utama tempat kerentanan asli dalam perangkat
lunak asli yang banyak ditinjau ditemukan, dan sebagian besar CVE keamanan-memori dalam satu dekade
terakhir menelusur kembali ke fuzzer alih-alih ke pembaca manusia. Klaim itu sengaja dirumuskan tanpa
persentase, karena contoh publik yang dapat diperiksa lebih baik daripada statistik mana pun: program
**OSS-Fuzz** milik Google, yang menjalankan fuzzing berkelanjutan sebagai layanan publik untuk proyek
sumber-terbuka penting, menerbitkan pelaporannya sendiri tentang kerentanan dan bug yang telah ia
temukan — puluhan ribu bug di ratusan proyek selama masa hidupnya, termasuk ribuan kerentanan keamanan,
masing-masing adalah masukan crash konkret yang diajukan kepada pemelihara proyek, kebanyakan diperbaiki
sebelum pengumuman apa pun. Anda tidak harus memercayai kata bab ini tentang panen fuzzing; laporan
publik OSS-Fuzz adalah panennya, dirinci, dan bagian sumber menautkannya.

Mengapa panennya jatuh di tempat ia jatuh? Lihat proyek mana yang paling baik dilayani fuzzing gaya
OSS-Fuzz dan bentuk contoh nyata muncul kembali pada skala industri: pengurai dan dekoder byte tak
tepercaya — format gambar dan media, arsip dan kompresi, fon dan dokumen, implementasi protokol,
pengurai bahasa dan konfigurasi. Kode besar, bersejarah, digerakkan byte, ditulis dalam bahasa yang
tidak aman memorinya, dilalui setiap hari oleh jutaan masukan sopan dan hampir tidak pernah oleh yang
tidak sopan. Itulah persis medan tempat tinjauan manusia paling lemah dan pencarian yang dipandu cakupan
paling kuat.

> [!NOTE]
> Akibat lanjutan yang sadar layak ada di bagian ini: panen mudah di proyek terkenal yang terus-menerus
> di-fuzzing sebagian besar *sudah diambil* — bug dangkal mereka sudah hilang, dan yang tersisa lebih
> dalam dan lebih langka. Melakukan fuzzing pada pengurai Anda sendiri yang belum pernah di-fuzzing karena
> itu bukanlah versi yang lebih rendah dari pekerjaan terkenal itu; ia adalah pekerjaan yang sama pada
> tahap tempat hasilnya tertinggi.

## Fuzzing masukan web vs kode native, secara singkat

> **Ide besar:** Kerajinan ini lahir di kode native, tempat masukan adalah byte dan kegagalan adalah crash; di web masukannya adalah permintaan dan kegagalannya lebih senyap — putarannya selamat, orakelnya berubah.

Semua hal sejauh ini adalah kode native: program yang dikompilasi untuk berjalan langsung di prosesor,
ditulis dalam bahasa seperti C dan C++ tempat pemrogram mengelola memori dengan tangan dan karena itu
dapat salah mengelolanya. Itulah tanah asal fuzzing, karena alasan struktural. Masukannya adalah blok
byte. Orakel kegagalannya — sinyal yang berkata "masukan ini menemukan sesuatu" — bersuara keras: crash,
laporan sanitizer. Dan eksekusinya cepat dan lokal, sehingga aritmetika jutaan percobaan bekerja.

Fuzzing web ada dan berguna, tetapi setiap dari ketiga properti itu melunak, dan kontrasnya patut
dilihat dengan jelas:

| Dimension | Native-code fuzzing | Web-input fuzzing |
|---|---|---|
| Input unit | A block of bytes: file, packet, message | A request: parameters, headers, bodies, uploaded files |
| Typical target | One parser or decoder function, via a harness | An endpoint or workflow, via its real interface |
| Main oracle | Crash or sanitizer report | Behaviour differences: errors, timing, content, state changes |
| Bug classes | Memory safety first: OOB, UAF, overflow | Injection, logic, and parser bugs in the application's own terms |
| Speed | Thousands of executions per second, in-process | Bounded by the application's real response time |
| Coverage signal | Compiler instrumentation, direct | Rarely available; mostly black-box feedback |

Perbedaan terdalamnya adalah orakelnya. Crash native mengumumkan dirinya sendiri. Bug web biasanya
tidak: parameter yang dimutasi yang menjangkau kueri, template, atau deserializer mungkin menghasilkan
respons yang berbeda hanya secara halus — kelas kesalahan, pergeseran waktu, fragmen konten tak terduga
— dan membedakan sinyal dari derau adalah seluruh keterampilan fuzzer web. Itulah sebabnya bab-bab
cabang web sendiri, tentang injeksi dan kerabatnya, mengajarkan kerajinan mereka secara terpisah, dan
mengapa keluarga mesin di bagian berikutnya adalah alat kode native. Warisan bersamanya adalah putaran
itu sendiri — hasilkan, mutasi, amati, simpan yang berperilaku berbeda — dan gerbang bersamanya, yang di
web jauh lebih penting: fuzzing native menekan salinan di meja Anda, sedangkan masukan fuzzing web pasti
tiba di layanan yang berjalan, jadi pertanyaan *layanan milik siapa, dan dengan izin apa* bukanlah
formalitas di sana. Ia adalah seluruh gerbangnya, dan itulah sebabnya contoh nyata bab ini adalah
program di mesin Anda sendiri.

## Keluarga fuzzer

> **Ide besar:** Tiga mesin mendominasi kerajinan ini — libFuzzer, AFL++, dan honggfuzz — dan mereka berbeda dalam bentuk, bukan dalam semangat: ketiganya mengawasi cakupan dan menyimpan yang menjangkau kode baru.

Ketika Anda menjalankan kampanye nyata, pilihan mesin adalah keputusan praktis pertama, dan bidang ini
sebagian besar telah menetap. Tabel di bawah disajikan pada persis tingkat yang didukung referensi
lengkap; skill membawa perbandingan yang lebih dalam, termasuk alat yang lebih tua dan lebih khusus.

| Engine | Model | Strengths | Watch out for |
|---|---|---|---|
| libFuzzer | In-process, coverage-guided | Fast, easy CI fit, great sanitizer pairing | One target per binary; process state needs care |
| AFL++ | Forkserver and persistent mode | Strong mutators, scaling across instances, custom mutators | Setup complexity, system tuning |
| honggfuzz | In-process and external modes | Good sanitizer and Linux performance-counter support | Smaller community, fewer examples |

Bentuk-bentuknya, masing-masing dalam satu napas. **libFuzzer** tinggal *di dalam* proses target: fungsi
harness dari contoh nyata adalah pintunya, mesin dan target adalah satu biner, dan tidak ada permulaan
proses di antara masukan — itulah sebabnya ia cepat, dan bawaan untuk integrasi berkelanjutan dan
layanan gaya OSS-Fuzz. **AFL++**, penerus terpelihara dari AFL asli, menggerakkan target dari luar —
melalui forkserver yang mengkloning proses yang telah dihangatkan per masukan, atau mode persisten yang
berputar di dalamnya — dan membawa mesin mutasi terkuat dalam kerajinan ini serta penskalaan
multi-instans, dengan harga penyiapan yang lebih terlibat. **honggfuzz** menutupi tanah serupa dengan
instrumentasinya sendiri dan dukungan Linux yang kuat. Melampaui ketiganya, peta skill mencakup AFL asli
(digantikan untuk pekerjaan baru), alat berbasis generasi seperti Boofuzz untuk protokol, generator
berbasis tata bahasa dalam gaya Peach dan Domato, dan mutator serbaguna gaya Radamsa untuk kampanye
kotak-hitam cepat tanpa umpan balik cakupan sama sekali.

Memilih, dengan jujur: berangkatlah dari tempat build Anda sudah menunjuk. Library yang dibangun dengan
Clang dengan fungsi alami untuk diberi makan adalah target libFuzzer sejak lahir — contoh nyata adalah
templatenya. Target yang hanya dapat Anda jalankan sebagai program utuh, atau kampanye yang diskalakan
melintasi banyak inti dan hari, berargumen untuk AFL++. Dan mana pun yang Anda pilih, keputusan itu
kurang penting daripada disiplin bersama di sekelilingnya: instrumentasi menyala, sanitizer dipasangkan,
benih kecil dan sah, kamus dibangun, kampanye diukur dalam eksekusi dan cakupan alih-alih dalam harapan.

> [!TIP]
> Pemasangan sanitizer, karena ia menentukan apa yang bahkan dapat dilihat orakel Anda: AddressSanitizer
> adalah build bawaan — akses di luar batas, use-after-free, double-free — dengan pelambatan kira-kira dua
> kali. UndefinedBehaviorSanitizer menumpang di sampingnya dengan murah dan menangkap pergeseran buruk,
> luapan, dan ketidakselarasan. MemorySanitizer memburu pembacaan tak terinisialisasi tetapi memerlukan
> seluruh tumpukan, library termasuk, dibangun untuknya. ThreadSanitizer memburu balapan data dalam
> kampanyenya sendiri yang terpisah; ia tidak dapat berbagi biner dengan AddressSanitizer. Fuzzing tanpa
> sanitizer sama sekali hanya menemukan crash yang disadari program itu sendiri — dan korupsi diam-diam,
> yang dilaporkan sebagai "tidak ditemukan bug", adalah kalimat termahal di bidang ini.

## Sisi pembela: fuzzing kode Anda sebelum orang lain melakukannya

> **Ide besar:** Fuzzing adalah teknik ofensif yang ada untuk membuat pertahanan menjadi nyata — setiap temuan harus berakhir sebagai perbaikan, pengujian, atau bawaan yang diperkeras.

Cabang ini duduk di sisi ofensif library, tetapi fuzzing selalu menjadi agen ganda: kampanye yang sama
yang mengajarkan penyerang di mana pengurai rusak mengajarkannya kepada para pembangunnya terlebih
dahulu, jika mereka menjalankannya terlebih dahulu. Program pembela, dalam istilah skill, tidak glamor
dan lengkap. Lakukan fuzzing pada pengurai Anda sendiri sebelum orang lain mendapat kesempatan. Jalankan
pekerjaan fuzzing singkat dalam integrasi berkelanjutan pada setiap perubahan yang relevan, dan kampanye
panjang setiap malam atau setiap minggu pada kapasitas khusus. Perlakukan setiap laporan sanitizer di CI
sebagai kegagalan build, bukan peringatan. Simpan korpus regresi di repositori, secara permanen,
sehingga setiap bug yang pernah ditemukan berjaga terhadap kembalinya sendiri. Tambahkan batas ukuran,
kedalaman, dan jumlah yang eksplisit di perbatasan format, validasi panjang sebelum alokasi, dan periksa
aritmetika integer — bug contoh nyata, dan kebanyakan sepupunya, mati oleh persis ketiga kebiasaan itu.
Utamakan bahasa yang aman memori untuk kode baru yang mengurai masukan tak tepercaya; di tempat kode
native diperlukan, isolasi pengurai dengan hak istimewa terkecil, karena pengurai jarang memerlukan
akses jaringan atau sistem berkas. Dan lacak cakupan fuzzing sebagai metrik kualitas — bukan metrik
kesombongan: pertanyaannya tidak pernah "seberapa tinggi angkanya" melainkan "pengurai mana yang punya
kampanye yang hidup, dan kapan masing-masing terakhir menemukan sesuatu".

Untuk deteksi dan respons, satu kebiasaan paling penting: crash berbentuk fuzzing dalam telemetri
produksi — masukan cacat bentuk yang tiba berkelompok, crash yang berkelompok berdasarkan tanda tangan —
layak mendapat triase, bukan pengabaian, karena ia mungkin adalah kampanye orang lain yang berjalan
melawan Anda. Asumsikan bug pengurai apa pun yang ditemukan secara internal dapat ditemukan secara
eksternal, dan biarkan jadwal penambalan mencerminkan keterjangkauan alih-alih skor keparahan semata.

```diff
- Fuzzing is what attackers do to our code
+ Fuzzing is what builders do to their own code first — the attacker runs the same search either way, so run it earlier
```

## Kisahnya, diceritakan ulang dalam satu napas

> **Ide besar:** Arahkan mesinnya, beri ia makan dengan jujur, dan baca crash-nya sebagai petunjuk — itulah seluruh kerajinannya.

> Sebuah program rusak oleh masukan yang tidak dibayangkan siapa pun, jadi fuzzer membayangkannya jutaan
> jumlahnya: memutasi benih, menjalankan target, dan — dalam bentuk cerdasnya yang dipandu cakupan —
> menyimpan setiap masukan yang membawa program ke tempat baru, seperti pelacak mengikuti aroma yang
> menghangat.

Anda membangunkan untuknya pintu kecil, harness, menuju satu fungsi yang memakan byte tak tepercaya,
karena kecil dan cepat mengalahkan besar dan lambat. Anda memberinya ingatan, korpus benih kecil yang
sah, dan kosakata, kamus, dan Anda membautkan sanitizer agar korupsi diam-diam menjadi kegagalan yang
bernama dan terletak. Lalu Anda membiarkannya berjalan — dan ketika ia menyerahkan crash kepada Anda,
Anda melakukan pekerjaan manusia jujur yang tidak dapat dilakukan mesin: deduplikasi, putar ulang,
minimisasi, akar penyebab, dan peringkat tanpa pembesaran, karena crash adalah petunjuk dan bukan piala.
Panennya terbukti — catatan publik program seperti OSS-Fuzz adalah sebagian besar kerentanan asli di
kode yang paling banyak diperiksa di dunia — dan etikanya adalah yang termudah di library ini, selama
persis targetnya tetap milik Anda: kode Anda, mesin Anda, meja Anda. Arahkan mesinnya. Pengarahan itu —
harness, benih, orakel, triase — adalah kerajinannya, dan ia kini milik Anda.

## Sumber & referensi

- OSS-Fuzz — layanan fuzzing berkelanjutan Google untuk proyek sumber-terbuka: dokumentasi publiknya,
  dan pelaporan yang diterbitkannya tentang bug dan kerentanan yang ditemukan, adalah catatan publik
  yang dapat diperiksa yang menjadi sandaran bagian panen bab ini. https://google.github.io/oss-fuzz/
- libFuzzer — dokumentasi resmi untuk mesin dalam-proses yang dipandu cakupan yang dipakai dalam contoh
  nyata bab ini, termasuk kontrak harness, mode merge dan minimisasi korpus, kamus, dan value profiling.
  https://llvm.org/docs/LibFuzzer.html
- AFL++ — dokumentasi resmi untuk keluarga mesin AFL++: instrumentasi, mode forkserver dan persisten,
  CmpLog, mutator khusus, dan alat korpus `afl-cmin` dan `afl-tmin`. https://aflplus.plus/
- honggfuzz — dokumentasi proyek resmi untuk mesin honggfuzz, mode-modanya, dan integrasi sanitizernya.
  https://honggfuzz.dev/
- AddressSanitizer — dokumentasi resmi untuk detektor kesalahan memori yang dipasangkan dengan fuzzer di
  seluruh bab ini. https://clang.llvm.org/docs/AddressSanitizer.html

Referensi lengkap untuk semua isi bab ini — pemilihan mesin secara mendalam, teori yang dipandu cakupan,
ilmu korpus, konstruksi kamus, matriks integrasi sanitizer, fuzzing protokol dan stateful, serta alur
kerja kampanye lengkap — adalah berkas skill yang ditautkan di bagian atas:
[Arsenal/fuzzing/offensive-fuzzing/SKILL.md](../../../Arsenal/fuzzing/offensive-fuzzing/SKILL.md).

--- *Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026
adip, licensed under the Muse-Red License (MRL) v1.0.*
