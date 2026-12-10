# Menelusuri Alur Kerja Rekonaisans: Dari Satu Pertanyaan Menjadi Bukti

*Anda di sini: Library ▸ Rekonaisans ▸ OSINT — naik ke [indeks OSINT](README.id.md) · [cabang Recon](../README.id.md) · [pintu depan Library](../../README.id.md)*
**Tingkat:** <kbd>Mendalami</kbd> — mengasumsikan fondasi batang (bab Library 01–03); setiap istilah baru tetap dijelaskan saat pertama kali dipakai.

```mermaid
flowchart LR
    A["Library"]
    B["Rekonaisans"]
    C["OSINT"]
    D["Penelusuran alur kerja recon"]
    A --> B
    B --> C
    C --> D
```

Rekonaisans — disingkat recon — adalah pekerjaan cermat mempelajari apa yang ditunjukkan sebuah organisasi
kepada dunia luar, sebelum siapa pun mencoba menguji, membela, atau mengubah apa pun. Bab ini menuntun Anda
menelusuri satu alur kerja recon yang lengkap dan berizin, dengan tempo berpikir: bukan tombol mana yang
ditekan, melainkan pertanyaan apa yang sedang Anda ajukan di setiap langkah, mengapa pertanyaan itu muncul
dalam urutan itu, dan bagaimana setiap jawaban mengubah pertanyaan berikutnya. Di akhir bab, Anda akan paham
mengapa recon yang baik tampak lambat dari luar, padahal sebenarnya itulah rute jujur tercepat menuju temuan
yang bisa dipercaya klien, manajer, atau peninjau sejawat. **Sebelum mulai:** Baca dulu fondasi batangnya —
[cara kerja web](../../01-foundations-how-the-web-works.id.md), [jaringan, sistem, dan
identitas](../../02-foundations-networks-systems-and-identity.id.md), serta [cara kerja keamanan
dibingkai](../../03-foundations-how-security-work-is-framed.id.md). Dua gagasan dari bab-bab itu menopang
seluruh penelusuran ini: pertama, internet dibangun dari potongan-potongan yang bernama, bernomor, dan
terdaftar secara publik, sehingga banyak hal bisa dipelajari tanpa menyentuh target sama sekali; kedua,
pekerjaan keamanan hanya sah di dalam <mark>lingkup</mark> tertulis — dokumen yang menyatakan siapa yang memberi izin, apa
yang termasuk, dan apa yang terlarang. Jika kedua gagasan itu masih terasa goyah, berhentilah di sini dan baca
ulang fondasinya. Semua yang berikut dibangun di atasnya.

**Referensi lengkapnya:** Bab ini adalah penelusuran terpandunya. Referensi lengkap dengan semua daftar
periksanya adalah pasangan skill asal bab ini — mulailah dari [skill metodologi
OSINT](../../../Arsenal/recon/offensive-osint-methodology/SKILL.md) untuk metodenya sendiri, dan gunakan skill
perkakas pendampingnya untuk empat perkakas yang disebut di bawah.

> [!NOTE]
> **Sekilas:** Recon adalah pekerjaan cermat mempelajari apa yang ditunjukkan sebuah organisasi kepada dunia luar, di dalam <mark>lingkup tertulis</mark>, sebelum siapa pun menguji, membela, atau mengubah apa pun.
> Alur kerjanya menjalankan pengarahan sebelum pengumpulan: satu <mark>kebutuhan intelijen</mark> yang terikat pada satu keputusan, lalu rencana pengumpulan, benih terverifikasi, dan sumber pasif lebih dulu.
> Klaim di<mark>verifikasi</mark> dan dinilai sebelum boleh dilaporkan, dan setiap butir yang dilaporkan mengikuti Bukti → Temuan → Jalur.
> Data orang diminimalkan, <mark>asal-usul</mark> dilekatkan saat penangkapan, dan data kerja dimusnahkan sesuai jadwal.

## Di mana posisi Anda saat recon dimulai

> **Ide besar:** Recon berawal di atas kertas — catatan otorisasi mendahului pengumpulan apa pun.

Bayangkan awal sebuah penugasan yang berizin. Seorang klien — katakanlah orang yang bertanggung jawab atas
keamanan sebuah organisasi — telah menandatangani perjanjian untuk sebuah asesmen keamanan.

> [!CAUTION]
> **Gerbangnya:** Perjanjian itu bukan hiasan. Itulah alasan Anda boleh melihat-lihat sama sekali.

Sebelum perkakas apa pun berjalan, sebelum
pencarian apa pun diketik, ada selembar dokumen, atau padanan digitalnya, yang menjawab segelintir pertanyaan
sederhana:

- Siapa yang meminta pekerjaan ini?
- Keputusan apa yang akan ditopang oleh jawabannya?
- Siapa yang memberi izin, dengan nama dan jabatan?
- Domain, merek, dan perusahaan mana yang masuk lingkup?
- Mana yang secara eksplisit di luar lingkup?
- Kapan jendela pengumpulan dimulai dan berakhir?
- Apa yang boleh dikumpulkan tentang orang, dan apa yang tidak boleh?
- Di mana data kerja akan disimpan, dan kapan akan dihapus?
- Siapa yang memutuskan bila muncul pertanyaan lingkup?
- Peristiwa apa yang akan menghentikan pekerjaan seketika?

> [!IMPORTANT]
> Mengapa bersikeras menanyakan semua itu sebelum Anda mempelajari satu fakta menarik pun? Karena recon itu kuat
> justru karena jangkauannya luas. Pencarian yang berawal dari satu domain perusahaan bisa memunculkan anak
> perusahaan, pemasok, nama staf, sistem lama, dan domain tiruan dalam waktu satu jam. Tanpa batas tertulis,
> setiap petunjuk menarik menjadi godaan untuk mengembara ke wilayah yang tidak pernah diizinkan siapa pun untuk
> Anda periksa. Skill metodologi menyebut dokumen ini <mark>catatan otorisasi</mark>, dan memperlakukannya sebagai pekerjaan
> Fase 0 — pengarahan sebelum pengumpulan. Ingatlah urutan itu. Pengarahan dulu. Pengumpulan kemudian. Selalu.

### Satu kata yang akan terus Anda temui: OSINT

OSINT adalah singkatan dari open-source intelligence, intelijen sumber terbuka. Dalam bahasa sehari-hari:
informasi yang dikumpulkan dari sumber-sumber yang terbuka untuk publik — register resmi, halaman web yang
diterbitkan, catatan publik, hasil pencarian, dan bahan serupa yang boleh dilihat siapa pun secara sah. Tiga
kata terkait penting di sini, dan skill metodologi memisahkannya dengan tegas:

- **Data** adalah apa yang dikembalikan sebuah sumber. Sebuah daftar. Sebuah catatan. Sebuah tangkapan layar.
Bahan mentah.
- **Informasi** adalah data yang ditempatkan dalam konteks. Domain ini milik perusahaan itu. Catatan ini dari
tahun lalu, bukan hari ini.
- **Intelijen** adalah informasi yang telah dianalisis dan menopang sebuah keputusan. Dua belas subdomain yang
masih aktif mengekspos halaman login lama, jadi klien sebaiknya memensiunkan atau melindunginya.

Mengapa harus cerewet membedakan tiga kata untuk sesuatu yang tampak seperti satu tumpukan hasil? Karena
penugasan gagal justru karena mencampuradukkannya. Mengumpulkan sepuluh ribu catatan dan tidak menjawab satu
pertanyaan pun adalah, dalam bingkai skill metodologi sendiri, sebuah tugas yang gagal — betapapun sibuk
rasanya. Tugas Anda bukan mengumpulkan tumpukan terbesar. Tugas Anda adalah menjawab pertanyaan-pertanyaan
yang disepakati dengan cukup baik sehingga seseorang bisa bertindak berdasarkan jawaban itu.

### Kebutuhan: satu pertanyaan, satu keputusan

Setiap alur kerja recon dalam bab ini berawal dari sebuah <mark>kebutuhan intelijen</mark>. Itu nama yang terdengar formal
untuk sesuatu yang sederhana: satu pertanyaan tunggal yang bisa dijawab, terikat pada sebuah keputusan, dengan
tenggat waktu. Kebutuhan yang baik berbunyi seperti ini dalam bahasa sederhana:

- Domain apa saja yang kami ekspos ke internet?
- Siapa yang mengendalikan aset yang tampak seperti milik kami ini?
- Apa yang bisa dipelajari pihak luar tentang sistem kami tanpa masuk log ke apa pun?
- Apakah akun sosial ini benar milik kami, atau peniruan?
- Kapan catatan publik ini berubah?

Kebutuhan yang buruk berbunyi seperti ini:

- Cari tahu segalanya tentang perusahaan itu.
- Periksa domainnya dan orangnya dan riwayatnya dan apakah ada yang tampak berisiko.

Mengapa perbedaan itu begitu penting? Pertanyaan majemuk menyembunyikan dua jawaban atau lebih. Jika
laporannya berkata "ya", separuh yang mana yang ya? Pertanyaan yang kabur tidak punya garis akhir, sehingga
pengumpulan tidak pernah tahu kapan berhenti, dan analisis tidak pernah tahu jawaban seperti apa yang
terhitung baik. Maka Fase 0 metodologi melakukan pekerjaan yang tidak glamor tetapi menentukan:

1. Wawancarai orang yang meminta pekerjaan ini.
2. Ubah permintaannya menjadi pertanyaan-pertanyaan tunggal yang bisa dijawab.
3. Peringkatkan pertanyaan itu menurut seberapa penting keputusannya.
4. Sepakati seperti apa jawaban yang baik untuk masing-masing pertanyaan.
5. Tuliskan otorisasi dan lingkupnya secara lengkap.
6. Tetapkan titik tinjau dan kondisi berhenti.

Barulah perencanaan dimulai. Jika Anda mengingat satu kalimat dari bab ini, jadikanlah kalimat ini:

> mulailah
> dari keputusan yang harus ditopang oleh pengumpulan, bukan dari perkakas yang kebetulan terpasang.

## Merencanakan pengumpulan sebelum mengumpulkan apa pun

> **Ide besar:** Rencanakan sumbernya, urutannya, dan biayanya sebelum mengumpulkan apa pun.

Misalkan kebutuhan yang disepakati adalah pertanyaan jejak: domain dan host apa saja yang diekspos organisasi
ini? Naluri pemula adalah membuka perkakas favorit dan menjalankannya dengan kekuatan penuh. Metodologi
meminta Anda melakukan sesuatu yang lebih tenang terlebih dahulu: menulis rencana pengumpulan. Untuk
pertanyaan jejak, rencana itu mendaftar sumber-sumber kandidat — tempat-tempat di mana jawabannya mungkin
berada. Skill metodologi mengelompokkan sumber ke dalam keluarga-keluarga. Berikut keluarga-keluarga itu dalam
bahasa sederhana, beserta untung-rugi jujurnya masing-masing:

| Keluarga sumber | Apa itu, dalam bahasa sederhana | Kekuatan | Kelemahan |
|---|---|---|---|
| Register resmi | Catatan formal tentang siapa yang mendaftarkan sebuah domain atau blok jaringan | Berwenang dan bertanggal | Cakupannya sempit |
| Transparansi sertifikat | Log publik atas setiap sertifikat TLS yang diterbitkan — TLS adalah teknologi di balik gembok pada bilah alamat peramban | Lengkap untuk sertifikat yang diterbitkan | Tidak menunjukkan layanan yang tidak pernah memakai sertifikat |
| DNS pasif | Catatan yang dikumpulkan pihak lain tentang nama mana menunjuk ke alamat mana dari waktu ke waktu — DNS adalah buku direktori nama-ke-nomor milik internet | Kedalaman historis | Riwayat yang dalam sering merupakan layanan berbayar |
| Mesin pencari | Indeks yang dibangun penyedia pencarian web | Luas; menemukan dokumen yang tidak ditautkan rapi oleh siapa pun | Peringkat menyembunyikan hasil; ketiadaan membuktikan sedikit |
| Platform sosial publik | Unggahan dan profil publik, dilihat tanpa masuk log | Terkini, berkonteks manusia | Ketentuan platform, bias, dan manipulasi |
| Repositori kode | Tempat publik para pemrogram menerbitkan kode | Kebenaran teknis tentang apa yang pernah dikomit | Hanya menunjukkan apa yang dipilih seseorang untuk dikomit |
| Arsip dan cache | Salinan tersimpan halaman sebagaimana tampilannya di masa lalu | Halaman historis | Potretnya tidak lengkap |
| Agregator komersial | Layanan berbayar yang menghimpun banyak sumber menjadi satu | Korelasi dalam skala besar | Anda sering tidak bisa melihat asal sebuah klaim |
| Kontak langsung ke target | Benar-benar terhubung ke sistem milik target sendiri | Kebenaran lapangan | Ini pekerjaan aktif dan butuh persetujuan eksplisit |

Bacalah tabel itu perlahan, karena rencana hidup di dalamnya. Untuk setiap sumber, Anda mengajukan empat
pertanyaan perencanaan: apakah ia pasif atau aktif? (Bagian berikutnya menjelaskan garis ini sepenuhnya —
garis terpenting dalam recon.) Apakah ia <mark>sumber primer</mark> — catatan aslinya — atau agregator yang mengulang
catatan pihak lain? Apakah ia gratis, atau butuh kunci akun dengan kuota? Apakah bahannya bertanggal, sehingga
Anda bisa membedakan yang terkini dari yang historis? Lalu Anda mengurutkan sumbernya: yang termurah,
terpasif, dan terberwenang terlebih dahulu. Mengapa urutan itu? Termurah dan terpasif dulu berarti Anda
mempelajari pelajaran yang mudah dan aman sebelum menghabiskan kuota atau menyentuh apa pun. Terberwenang dulu
berarti hasil-hasil belakangan yang lebih bising dinilai terhadap catatan terkuat, bukan sebaliknya. Anda juga
memperkirakan volume sebelum mulai. Satu putaran jejak bisa mengembalikan ratusan nama host. Jika tidak ada
yang merencanakan di mana catatan itu akan tinggal, siapa yang akan meninjaunya, dan bagaimana catatan itu
akan digabungkan, penugasan akan tenggelam di sore pertamanya sendiri. Rencana itu ditulis dan ditinjau oleh
orang lain. Tinjauan itu bukan birokrasi. Itulah momen murah terakhir untuk menangkap sumber yang melanggar
ketentuan platform, benih yang di luar <mark>lingkup</mark>, atau pertanyaan yang sebenarnya tidak pernah diajukan siapa
pun.

## Garis yang mengatur segalanya: pasif dan aktif

> **Ide besar:** Pasif lebih dulu, selalu — kontak adalah aktivitas yang berbeda dan butuh izin eksplisit.

> [!WARNING]
> Inilah pembedaan yang menjadi poros seluruh alur kerja. **Recon pasif** belajar dari sumber yang dikelola
> pihak lain, tanpa menghubungi sistem target dan tanpa berinteraksi dengan siapa pun. Membaca catatan register
> adalah pasif. Membaca log transparansi sertifikat adalah pasif. Membaca riwayat DNS pasif adalah pasif.
> Mencari di indeks publik adalah pasif. **Recon aktif** menyentuh target atau seseorang. Terhubung ke server
> target untuk melihat apa yang menjawab. Menanyakan nama secara langsung dengan cara yang oleh <mark>lingkup</mark>
> diperlakukan sebagai kontak. Membuat akun untuk melihat lebih banyak. Mengikuti, menambah teman, atau mengirim
> pesan kepada seseorang untuk memperoleh akses. Menebak-nebak subdomain — mencoba nama demi nama tebakan
> terhadap target — adalah aktif, betapapun rasanya "hanya DNS". Mengapa garisnya diletakkan tepat di situ? Dua
> alasan, satu hukum dan satu praktis. Alasan hukumnya: otorisasi Anda mencakup aktivitas yang disebutkan
> namanya. Membaca catatan publik secara pasif adalah aktivitas yang hampir selalu diotorisasi secara bawaan
> oleh penugasan OSINT. Kontak adalah aktivitas yang berbeda, dan aturan metodologinya lugas — setiap langkah
> yang menghubungi sistem target, membuat akun, atau berinteraksi dengan seseorang adalah aktif dan butuh izin
> eksplisit. Alasan praktisnya: langkah aktif itu terlihat. Ia muncul di log target. Ia bisa memicu alert, batas
> laju, dan respons insiden. Dilakukan tanpa persetujuan, satu penyelidikan penasaran bisa tampak persis seperti
> langkah pembuka sebuah serangan — karena, dari kursi pembela, ia memang tidak bisa dibedakan darinya. Maka
> aturan kerjanya, yang diulang di kedua skill sumber, adalah: pengumpulan pasif lebih dulu. Selalu. Dan satu
> aturan lagi menyertainya: tidak ada penipuan untuk memperoleh akses. Tidak ada peniruan, tidak ada dalih
> palsu, tidak ada menambah teman dengan samaran. Jika sebuah sumber melarang metode akses yang direncanakan
> dalam ketentuannya, sumber itu bukan sumber.

> [!IMPORTANT]
> Perhatikan apa yang dilakukan hal ini terhadap cara berpikir Anda. Pertanyaannya tidak pernah "bisakah saya
> menjangkau ini?" Keterjangkauan publik bukanlah izin. Pertanyaannya selalu "apakah langkah ini berada di dalam
> lingkup tertulis, pada tingkat aktivitas yang diizinkan lingkup itu?" Bila jawabannya tidak jelas, Anda
> menghentikan cabang itu — bukan seluruh penugasan, hanya cabang itu — dan jalur eskalasi dalam catatan
> otorisasi memberi tahu siapa yang memutuskan, dan seberapa cepat. Anda tidak pernah menyelesaikan pertanyaan
> lingkup dengan asumsi.


```diff
- Keterjangkauan publik adalah izin untuk mengumpulkan.
+ Keterjangkauan publik bukanlah izin — pertanyaannya selalu apakah langkah itu berada di dalam lingkup tertulis.
```

## Benih: himpunan awal kecil yang terverifikasi

> **Ide besar:** Benih yang tidak diketahui tidak pernah ditanyakan — satu pencarian saja sudah merupakan pengumpulan.

Setiap pengumpulan berawal dari benih. <mark>Benih</mark> adalah entitas awal yang Anda yakini: domain akar, nama resmi
perusahaan, nama merek, domain email yang dikenal. Fase 0 alur kerja perkakas melakukan tiga hal terhadap
benih, berurutan: mendaftarnya; menandai masing-masing sebagai di dalam lingkup, di luar lingkup, atau tidak
diketahui; dan menolak menanyakan benih yang tidak diketahui. Mengapa menolak? Bukankah satu pencarian cepat
akan menyelesaikannya? Karena pencarian itu sendiri sudah merupakan pengumpulan. Jika benih itu ternyata milik
perusahaan lain — senama, bekas anak perusahaan yang kini terjual, mitra — Anda baru saja mengumpulkan data
pihak ketiga yang tidak diotorisasi siapa pun, dan catatan Anda kini berisi data mereka. Benih yang tidak
diketahui diselesaikan dengan bertanya kepada pemberi otorisasi, atau dengan bukti setingkat register yang
ditinjau pada masa perencanaan. Bukan dengan mengusiknya. Dengan benih ter<mark>verifikasi</mark> di tangan, pengumpulan
bisa dimulai — kebutuhan demi kebutuhan, bukan sumber demi sumber atas segalanya sekaligus. Rumusan itu
penting. Bekerja kebutuhan demi kebutuhan membuat setiap catatan terikat pada pertanyaan yang menjadi alasan
pengumpulannya. Bekerja sumber demi sumber — jalankan perkakas ini atas segalanya, lalu perkakas itu atas
segalanya — menghasilkan tumpukan yang terorganisasi menurut perkakas, dan tak seorang pun bisa kemudian
mengatakan tumpukan mana menjawab apa.

```mermaid
flowchart TD
    A["Fase 0 · Kebutuhan dan otorisasi"]
    B["Rencanakan pengumpulan"]
    C["Verifikasi benih"]
    D["Lintasan pertama · theHarvester dan SpiderFoot, pasif saja"]
    E["Gabung, deduplikasi, beri tag"]
    F["Lintasan kedua · pengayaan recon-ng"]
    G["Lintasan ketiga · hubungan Maltego"]
    H["Verifikasi, analisis, laporan"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

## Lintasan pertama: perluasan benih pasif dengan dua perkakas

> **Ide besar:** Keluasan lebih dulu — satu perkakas menyemai perkakas berikutnya, dan tidak ada perkakas yang berjalan buta.

Skill perkakas menyebut empat perkakas, dan ia tegas tentang cara menggabungkannya: satu perkakas memberi
benih bagi perkakas berikutnya, dan Anda tidak pernah menjalankan keempatnya secara membabi buta. Keempatnya,
dalam urutan perjumpaannya dengan alur kerja ini:

- **theHarvester** — perkakas yang menanyakan mesin pencari dan sumber data publik untuk alamat email,
subdomain, host, dan nama yang terkait dengan sebuah domain. Cepat, luas, dan sengaja dangkal: sebuah sapuan
pertama.
- **SpiderFoot** — perkakas pemetaan jejak otomatis yang menjalankan banyak modul yang bisa dipilih terhadap
sebuah target dan mengorelasikan hasilnya menjadi satu himpunan data yang bisa ditelusuri. Luas dengan cara
berbeda: banyak jenis sumber sekaligus.
- **recon-ng** — kerangka kerja rekonaisans modular. Bayangkan ia sebagai meja kerja dengan basis data bawaan:
modul-modul kecil berkeperluan tunggal membaca dari dan menulis ke satu ruang kerja bersama, sehingga
pengayaan terjadi dalam tahap-tahap yang bisa Anda tinjau.
- **Maltego** — perkakas analisis tautan visual. Ia menggambar entitas — domain, perusahaan, alamat, orang —
sebagai graf simpul-simpul yang terhubung, sehingga hubungan yang akan luput dalam sebuah daftar menjadi
terlihat sebagai gugus.

Bagian ini memakai dua perkakas pertama. Bagian berikutnya memakai dua sisanya. Pentahapan itulah
pelajarannya: keluasan dulu, lalu struktur, lalu penalaran visual.

### Langkah 1: jalankan theHarvester, sumber pasif saja

Anda menjalankan <kbd>theHarvester</kbd> terhadap domain yang di dalam lingkup, dengan sumber pasif saja. Mengapa sumber
pasif saja, padahal perkakasnya menawarkan lebih? Karena ini lintasan pertama sebuah alur kerja OSINT, dan
bawaan lingkupnya adalah pasif. Skill perkakas menegaskan bahwa mode brute-force DNS theHarvester — menebak
subdomain secara langsung — adalah pekerjaan aktif yang butuh persetujuan eksplisit, betapapun label menunya
berbunyi. Beberapa kebiasaan kerja dari skill itu, masing-masing dengan alasannya:

- Kalibrasikan per sumber terlebih dahulu pada target baru. Jalankan satu sumber, lihat apa yang kembali, lalu
perluas. Satu himpunan hasil yang bersih mengajarkan bentuk target kepada Anda; ledakan semua-sumber hanya
mengajarkan bahwa duplikasi itu ada.
- Simpan keluaran dalam format terstruktur untuk diimpor, agar tahap berikutnya bisa menggabungkannya secara
mekanis, bukan dengan mata.
- Perlakukan setiap alamat email yang kembali sebagai belum terverifikasi. Ia adalah petunjuk. Format dan
domainnya masih butuh konfirmasi dari sumber lain.
- Perlakukan nama karyawan yang kembali sebagai petunjuk untuk analisis berbasis peran — memahami bentuk
organisasi — bukan lisensi untuk memprofilkan orang-orang itu melampaui keperluan penugasan.

> [!WARNING]
> Satu peringatan lagi yang ditekankan skill itu: sumber mesin pencari berubah tanpa pemberitahuan. Sumber yang
> bulan lalu mengembalikan hasil kaya bisa jadi hari ini tidak mengembalikan apa pun. Ketiadaan itu tidak
> membuktikan apa pun. Tuliskan ia sebagai hasil kosong, bukan sebagai kesimpulan.

### Langkah 2: jalankan SpiderFoot dalam mode pasif pada benih yang sama

Berikutnya, <kbd>SpiderFoot</kbd> berjalan dalam mode pasif pada himpunan benih terverifikasi yang sama. Mengapa perkakas
luas kedua sama sekali? Bukankah theHarvester sudah menyapu? Karena kedua perkakas itu menyapu lahan yang
berbeda. theHarvester kuat pada alamat, host, dan nama yang terikat pada sebuah domain. Himpunan modul
SpiderFoot menjangkau lebih banyak keluarga sumber — hubungan DNS, data sertifikat, penyebutan publik, dan
lainnya, bergantung pada modul mana yang disetujui rencana. Di tempat hasil mereka tumpang tindih, Anda
memperoleh penguat. Di tempat mereka berbeda, Anda memperoleh cakupan. Kedua keuntungan itu nyata, dan
keduanya hilang jika Anda hanya menjalankan satu perkakas dan menyebut keluarannya "jejaknya". SpiderFoot
membawa disiplinnya sendiri:

- Pilih jenis pindaian dengan sengaja. Perkakas itu menawarkan profil di luar pasif — antara lain footprint
dan investigate — dan sebagian profil mencakup langkah yang oleh lingkup tertentu digolongkan sebagai aktif.
Bawaan pada antarmukanya bukanlah bawaan untuk lingkup Anda. Anda memilih profil yang disetujui rencana, dan
Anda menonaktifkan modul apa pun yang me-resolve, menyelidiki, atau terhubung ke target kecuali aktivitas itu
disetujui.
- Awasi konsumsi kuota selama pindaian panjang. Modul menanyakan layanan pihak ketiga, dan pindaian luas dalam
volume besar bisa menghanguskan jatah kunci API — kunci API adalah kredensial yang diterbitkan sebuah layanan
agar perkakas boleh menanyakannya, biasanya dengan batas pemakaian.
- Ekspor dalam format terstruktur, dan simpan pengenal pindaiannya bersama ekspor, agar siapa pun kelak bisa
mengikat himpunan data ini kembali ke putaran ini persis.
- Perlakukan putaran ulang sebagai peristiwa pengumpulan baru, dengan tanggal dan konfigurasinya sendiri yang
dicatat. Jejak berubah-ubah; pindaian bulan lalu adalah riwayat, bukan tombol penyegar.

### Langkah 3: gabung, deduplikasi, beri tag — sebelum menganalisis apa pun

Kini Anda memegang dua himpunan hasil. Keduanya sangat tumpang tindih. Keduanya tidak sepakat di beberapa
tempat. Keduanya memakai ejaan dan kapitalisasi berbeda untuk hal yang sama. Tahan keinginan untuk mulai
menarik kesimpulan. Metodologi menyisipkan satu fase utuh di sini — pemrosesan — dan ia datang sebelum
analisis karena satu alasan: kesimpulan yang dibangun di atas duplikat yang belum digabung akan salah dengan
cara yang spesifik dan memalukan. Host yang sama dihitung tiga kali tampak seperti tiga host. Catatan basi di
samping catatan terkini tampak seperti kontradiksi tentang hari ini. Pemrosesan, dalam langkah-langkah
sederhana:

1. **Normalisasi.** Masukkan nilai ke dalam satu bentuk kanonis: domain huruf kecil, format tanggal yang
konsisten, ejaan nama yang konsisten, transliterasi dicatat bila sebuah nama muncul dalam lebih dari satu
aksara. Normalisasi berarti membuat hal yang sejenis tampak sejenis agar mesin — atau analis yang lelah — bisa
mencocokkannya dengan andal.
2. **Deduplikasi.** Gabungkan catatan yang merupakan hal yang sama, tetapi pertahankan setiap tag sumber pada
catatan hasil gabungan. "Terlihat oleh kedua perkakas" adalah bukti. Menghapus satu salinan menghapus bukti
itu.
3. **Resolusi entitas.** Putuskan catatan mana yang merujuk pada hal nyata yang sama, dan catat dasar setiap
keputusan. Lebih banyak tentang ini di bawah; ia layak mendapat bagiannya sendiri.
4. **Tandai kontradiksi.** Bila sumber tidak sepakat, tandai ketidaksepakatan itu. Jangan pernah diam-diam
memilih pemenang.
5. **Karantina.** Sisihkan catatan apa pun yang gagal pemeriksaan asal-usul atau legalitas, agar ia tidak
bocor ke dalam analisis selagi statusnya belum selesai.

Dan melalui semua itu, asal-usul — provenance. <mark>Asal-usul</mark> berarti catatan tentang dari mana sebuah butir
berasal: sumber, kueri, cap waktu, pengumpul, dan peringkat untuk sumbernya. Lampirkan pada saat penangkapan,
pada momennya, untuk setiap butir. Mengapa begitu ngotot? Karena asal-usul yang dilampirkan belakangan, dari
ingatan, tidak bisa diandalkan — skill metodologi mengatakannya hampir dengan kata-kata itu. Seminggu dari
sekarang Anda tidak akan ingat perkakas mana, kueri mana, pada hari apa yang menghasilkan sebuah nama host.
Jika catatan tidak membawanya, temuan yang dibangun di atasnya tidak bisa dipertahankan. Dua kebiasaan
penangkapan lagi termasuk di sini: tangkap aslinya sebelum meringkas apa pun — simpan ekspor, halaman,
tangkapan layar sebagaimana datangnya, karena ringkasan Anda adalah pendapat tentang aslinya, sedangkan
aslinya adalah yang diperiksa peninjau; dan catat jalan buntu serta hasil kosong, karena bila sumber yang
diperkirakan tahu sesuatu ternyata tidak mengembalikan apa pun, ketiadaan itu adalah data — ia membatasi apa
yang bisa dipelajari pihak luar, yang sering kali persis merupakan pertanyaan klien.

## Resolusi entitas: memutuskan apa yang merupakan hal yang sama

> **Ide besar:** Kecocokan pegangan saja bukanlah identitas, dan alamat bersama bukanlah kepemilikan bersama.

<mark>Resolusi entitas</mark> terdengar abstrak. Ia menyakitkan konkretnya. Daftar gabungan Anda berisi, katakanlah, nama
perusahaan yang dieja dengan dua cara, domain yang didaftarkan melalui perisai privasi, tiga nama host pada
satu alamat bersama, dan dua profil publik yang memakai pegangan (handle) yang sama. Mana di antaranya yang
merupakan hal yang sama? Mana yang merupakan hal berbeda yang mengenakan nama serupa? Metodologi menilai bukti
kecocokan seperti ini:

| Dasar kecocokan | Kekuatan | Kegagalan yang lazim |
|---|---|---|
| Pengenal unik yang persis | Kuat | Pengenalnya dipakai ulang atau dijual kembali |
| Catatan register | Kuat | Catatannya basi, atau terlindung perlindungan privasi |
| Beberapa penanda lemah secara bersama | Sedang | Kebetulan pada nama-nama yang umum |
| Satu pegangan atau nama | Lemah | Orang berbeda memakai pegangan yang sama |
| Kemiripan gaya | Sangat lemah | Peniruan itu murah |
| Infrastruktur bersama | Lemah sampai sedang | Hosting bersama menempatkan orang asing pada satu alamat |

Aturan yang menjaga kejujuran Anda: catat dasar setiap keputusan penggabungan; jaga agar pembatalan
penggabungan tetap murah — jangan pernah menghancurkan catatan sumber saat menggabungkannya menjadi sebuah
entitas, karena jika penggabungan itu ternyata salah, Anda harus bisa membongkarnya kembali; penggabungan
orang butuh lebih dari sekadar nama; dan bila ragu, biarkan entitas tetap terpisah dan catat dugaan tautannya
sebagai belum terkonfirmasi. Mengapa ini layak mendapat satu bagian utuh dalam sebuah penelusuran? Karena dua
rasa malu klasik recon sama-sama tinggal di sini. Yang pertama adalah penggabungan palsu: dua orang berbeda,
atau dua penyewa yang tidak berhubungan pada hosting bersama, dilebur menjadi satu "entitas" yang kemudian
mengumpulkan temuan-temuan mengkhawatirkan yang bukan milik siapa pun di antara keduanya. Alamat IP bersama —
nomor yang dijawab sebuah host — adalah bukti lemah kepemilikan bersama justru karena hosting bersama
menempatkan orang-orang asing bersama-sama. Yang kedua adalah kepastian palsu tentang seseorang: memperlakukan
kecocokan pegangan sebagai bukti identitas. Pegangan dipakai ulang, disalin, dan ditiru. Tabel penguatan skill
perkakas lugas — kecocokan pegangan saja bukanlah identitas; klaim profil publik butuh peninjauan langsung
halaman publiknya dan penanda yang cocok di luar sekadar nama. Setiap penemuan mengubah pertanyaan berikutnya
— tetapi hanya jika penemuan itu tentang entitas yang nyata. <mark>Resolusi entitas</mark> adalah cara Anda menjaganya
tetap nyata.


```diff
- Alamat IP bersama membuktikan kepemilikan bersama.
+ Alamat IP bersama adalah bukti lemah atas kepemilikan bersama, karena hosting bersama menempatkan orang asing pada satu alamat.
```

## Lintasan kedua: pengayaan terstruktur dengan recon-ng

> **Ide besar:** Kedalaman secara bertahap — jalankan satu modul, tinjau tabelnya, lalu jalankan berikutnya.

Keluasan memberi Anda daftar yang tergabung, bertag, dan ter<mark>deduplikasi</mark>. Kini Anda butuh kedalaman, dalam
tahap-tahap yang bisa Anda tinjau. Itulah peran <kbd>recon-ng</kbd>. Anda membuat satu ruang kerja untuk penugasan ini —
satu, tidak pernah dibagi antar klien — dan menambahkan perusahaan serta domain dari benih terverifikasi. Lalu
Anda menjalankan modul dalam keluarga-keluarga, meninjau setelah setiap keluarga sebelum menjalankan
berikutnya:

- Modul domain-ke-perusahaan menjawab "milik siapa ini?" dari sebuah domain telanjang. Harapkan penjual ulang
dan perisai privasi menutupi sebagian pemilik; jawaban yang tertutup adalah jawaban tentang visibilitas,
dicatat apa adanya.
- Modul perusahaan-ke-domain menjawab "apa lagi yang terdaftar atas nama badan hukum ini?" Setiap domain
kandidat baru adalah pertanyaan lingkup sebelum ia menjadi benih: anak perusahaan bisa jadi berada di luar
lingkup.
- Modul pemanenan host menghimpun subdomain dengan tag sumber terlampir.
- Modul pemanenan kontak menghimpun alamat dan peran, di mana penemuan email disetujui. Harapkan kotak surat
generik bercampur dengan yang personal, dan pilahlah menurut relevansinya terhadap kebutuhan — bukan menurut
semenarik apa seseorang tampak.
- Modul pemanenan profil memunculkan nama pengguna yang dipakai ulang lintas situs publik, di mana profil
publik masuk lingkup. Bawalah peringatan resolusi entitas bersama Anda: pegangan sama, orang berbeda, itu
lazim.
- Modul pelaporan mengekspor tabel yang konsisten di akhir sebuah tahap.

> [!TIP]
> Mengapa eksekusi bertahap dan tertinjau, bukan satu putaran besar? Karena rantai membabi buta menyebarkan satu
> benih buruk ke mana-mana. Jalankan satu modul, tinjau tabelnya, lalu jalankan berikutnya. Kecocokan perusahaan
> yang salah dan tertangkap setelah satu modul berbiaya menit. Kecocokan yang sama yang ditemukan setelah enam
> modul dibangun di atasnya berbiaya seluruh cabang. Disiplin praktis dari skill itu: pasang dan aktifkan hanya
> modul yang akan Anda jalankan — meja kerja yang lebih kecil adalah meja kerja yang bisa diaudit; tambahkan
> kunci API melalui penyimpanan kunci kerangka kerjanya, dan catat kunci milik siapa dan berapa kuotanya — kunci
> tidak pernah duduk sebagai teks polos di dalam folder proyek, dan tidak pernah muncul dalam tangkapan layar;
> gunakan antarmuka kueri untuk mengaudit apa yang sebenarnya dipegang basis data sebelum mengekspor apa pun;
> cadangkan ruang kerja sebelum kelompok modul besar; ekspor setelah setiap tahap, bukan hanya di akhir, dan
> catat modul yang gagal, terkena batas laju, atau kembali kosong — beserta alasannya bila diketahui. Perhatikan
> pola lintas kedua lintasan sejauh ini. Setiap tahap berakhir dengan artefak yang bisa ditinjau dan catatan
> tentang apa yang tidak berhasil. Itu bukan beban tambahan. Itulah yang kelak memungkinkan orang lain memutar
> ulang penalaran Anda — dan penalaran yang bisa diputar ulang adalah perbedaan antara bukti dan trivia.

## Lintasan ketiga: melihat hubungan dengan Maltego

> **Ide besar:** Graf melayani kebutuhan — bila satu lapisan berhenti menjawabnya, perluasan berhenti.

Daftar menyembunyikan hubungan. Graf menunjukkannya. Anda mengimpor entitas yang terverifikasi —
terverifikasi, bukan mentah — ke dalam <kbd>Maltego</kbd>, dan memperluas graf dalam lapisan-lapisan kecil menggunakan
transform. Transform adalah nama Maltego untuk satu langkah dari satu entitas ke entitas-entitas terkait: dari
domain ke catatan DNS-nya, dari domain ke pendaftarnya, dari perusahaan ke domain-domainnya, dari alamat email
ke afiliasi publik yang melekat padanya. Disiplinnya ada pada temponya:

1. Mulai hanya dari benih terverifikasi.
2. Jalankan transform secara selektif pada himpunan entitas kecil — tidak pernah pada seluruh graf sekaligus.
3. Periksa setiap lapisan baru sebelum memperluas lebih jauh.
4. Pangkas jalan buntu, duplikat, dan cabang di luar lingkup secara terlihat, dengan catatan tentang apa yang
dipotong dan mengapa.
5. Soroti gugus: infrastruktur bersama, pendaftar bersama, pengenal analitik bersama — kode kecil yang
disematkan situs web untuk mengukur lalu lintasnya, yang bila dibagi lintas domain bisa menunjukkan operasi
yang sama.
6. Ekspor grafnya beserta daftar entitas yang mendasarinya.
7. Simpan satu versi graf di setiap batas fase.

Mengapa memangkas secara terlihat, bukan menghapus diam-diam? Karena cabang yang dipotong adalah bagian dari
penalaran. Peninjau yang bisa melihat "cabang ini adalah perusahaan senama, dipotong pada titik ini karena
alasan ini" bisa mempercayai cabang yang tersisa. Graf tanpa riwayat pemotongan mengklaim kepastian yang tidak
diperoleh siapa pun. Dua peringatan mengatur semua pekerjaan graf. Pertama, bedakan tautan teramati dari
tautan tersimpulkan — secara visual pada graf, dan dalam daftar yang diekspor. Tautan teramati adalah sesuatu
yang dinyatakan sebuah sumber. Tautan tersimpulkan adalah sesuatu yang Anda simpulkan. Mencampurkan keduanya
mengubah hipotesis Anda menjadi fakta semu bagi setiap pembaca belakangan. Kedua, graf yang padat bukanlah
graf yang kuat. Memperluas hingga gambarnya tidak terbaca, lalu menyajikan kepadatannya sebagai ketelitian,
disebut dalam skill perkakas sebagai kesalahan umum — karena memang begitulah adanya. Graf melayani kebutuhan.
Bila satu lapisan berhenti menjawab kebutuhan, perluasan berhenti. Apa yang diberikan graf kepada Anda,
dipakai dengan cara ini, adalah momen ketika recon menjadi berbentuk intelijen: domain warisan yang terlupakan
berbagi infrastruktur dengan kawasan utama, gugus pendaftaran mirip-nama di sekitar sebuah merek, pemasok yang
catatan publiknya menyebut sistem klien Anda. Setiap gugus adalah pertanyaan baru yang lebih tajam — dan
setiapnya masih harus lulus verifikasi sebelum boleh disebut temuan.

## Verifikasi: tempat petunjuk meraih nama "temuan"

> **Ide besar:** Verifikasilah yang memisahkan klaim yang boleh dilaporkan dari sekadar petunjuk.

Sekarang Anda memegang himpunan klaim kandidat yang telah diproses, diperkaya, dan digrafkan. Kandidat adalah
kata kuncinya. Verifikasi adalah fase yang memisahkan klaim yang boleh Anda laporkan dari petunjuk yang hanya
boleh Anda sebut sebagai petunjuk. Teknik verifikasi metodologi, dalam bahasa sederhana:

| Teknik | Pakai bila | Seperti apa keberhasilannya | Waspadai |
|---|---|---|---|
| Penguatan independen | Klaim apa pun yang akan disandari laporan | Dua sumber yang tidak berhubungan sepakat | Sumber yang saling menyalin bukanlah penguatan |
| Pemeriksaan sumber primer | Klaim agregator itu penting | Catatan aslinya mengonfirmasinya | Aslinya sendiri bisa jadi butuh penafsiran |
| Triangulasi cap waktu | Kekinian dipersengketakan | Catatan dari waktu berbeda mengapit peristiwa | Zona waktu dan salinan cache mengacaukan urutan |
| Pencarian terbalik | Asal gambar atau dokumen itu penting | Kemunculan yang lebih awal ditemukan | Metadata bisa dilucuti atau dipalsukan |
| Konsistensi internal | Hanya ada satu sumber | Rinciannya saling cocok | Fabrikasi yang terampil juga saling cocok |
| Pemeriksaan adversarial | Sebuah klaim kabar baik yang nyaman | Anda bisa menyatakan apa yang akan membantahnya, dan Anda mencarinya | Analis enggan membantah pekerjaannya sendiri |
| Pemeriksaan pelaporan melingkar | Banyak sumber sepakat dengan curiga rapinya | Anda menelusuri siapa mengutip siapa | Asalnya bisa jadi satu sumber lemah, diulang-ulang |

Tabel penguatan lintas-perkakas dalam skill perkakas menegaskan hal yang sama secara konkret:

| Klaim | Sumber pertama | Sumber kedua | Aturan keyakinan |
|---|---|---|---|
| Sebuah subdomain ada | theHarvester | SpiderFoot atau DNS pasif | Dua sumber: keyakinan sedang atau lebih tinggi |
| Pola format email | Kontak recon-ng | Dokumen yang diterbitkan | Sebuah pola butuh tiga contoh |
| Kepemilikan domain | Transform Maltego | Catatan register | Register mengungguli agregator |
| Infrastruktur bersama | Graf Maltego | Riwayat DNS pasif | Alamat bersama saja adalah bukti lemah |
| Kecocokan profil publik | Profil recon-ng | Peninjauan langsung halaman publiknya | Kecocokan pegangan saja bukanlah identitas |
| Host historis | SpiderFoot | Arsip atau DNS pasif | Beri label historis, tidak pernah terkini |

Tiga kebiasaan verifikasi layak ditekankan. **Periksa kekinian pada segala yang menopang beban.** Apakah
catatan ini terkini, historis, atau entri cache yang basi? Melaporkan host yang sudah dipensiunkan sebagai
eksposur yang hidup adalah salah satu kesalahan recon terumum, dan ia sepenuhnya merupakan kegagalan
verifikasi: catatannya nyata, tanggalnya diabaikan. **Nilai dua hal secara terpisah.** Keandalan sumber —
seberapa jauh jenis sumber ini bisa dipercaya — dan keyakinan klaim — seberapa jauh klaim spesifik ini
didukung — adalah penilaian yang berbeda. Skill perkakas menilai sumber dari A, sumber primer terkini yang
bisa diatribusikan dan bisa menopang temuan sendirian, turun melalui B dan C sampai D, asal tidak jelas,
dikarantina dan tidak pernah dilaporkan sebagai fakta, dan F, dibantah sumber yang lebih baik, dibuang dengan
kontradiksinya dicatat. Metodologi menilai keyakinan dengan kata-kata:

| Tingkat | Arti | Redaksi laporan |
|---|---|---|
| Tinggi | Beberapa sumber kuat, tanpa kontradiksi | "Kami menilai dengan keyakinan tinggi…" |
| Sedang | Masuk akal, sebagian terkuat | "Kami menilai dengan keyakinan sedang…" |
| Rendah | Sumber tunggal atau simpulan tidak langsung | "Keyakinan rendah; perlakukan sebagai petunjuk…" |
| Tidak diketahui | Tidak bisa dinilai secara jujur | "Kami tidak bisa menilai…" |

> [!IMPORTANT]
> Jangan pernah menaikkan keyakinan agar laporan terdengar lebih kuat. Kalimat itu ada di skill metodologi, dan
> ia adalah pusat etis seluruh alur kerja. Pernyataan berkeyakinan rendah yang jujur lebih berharga daripada
> klaim tegas yang runtuh pada pertanyaan pertama klien. **Turunkan atau buang apa yang tidak bisa diverifikasi
> — dan catat penurunannya.** Petunjuk yang dibuang masuk ke keterbatasan laporan, beserta pencarian yang
> dijalankan. Klaim ketiadaan harus menyebut pencariannya: "tidak ditemukan" menyatakan sumber mana yang
> diperiksa, dan kapan.


```mermaid
flowchart TD
    A["Petunjuk dari pengumpulan"]
    B["Periksa kekinian"]
    C["Kuatkan dengan sumber independen"]
    D{"Klaim lolos verifikasi"}
    E["Nilai keyakinan dan laporkan sebagai temuan"]
    F["Turunkan menjadi petunjuk, atau buang dan catat"]
    A --> B
    B --> C
    C --> D
    D -->|"Ya"| E
    D -->|"Tidak"| F
```

### Latihan berpikir singkat: saksikan sebuah pertanyaan berevolusi

Perancah bab ini menjanjikan Anda akan melihat bagaimana setiap penemuan mengubah pertanyaan berikutnya.
Telusuri sekali, dari ujung ke ujung, secara abstrak:

1. Kebutuhannya bertanya: domain apa saja yang kami ekspos?
2. Perluasan pasif mengembalikan subdomain yang berbunyi warisan di antara yang rutin. Pertanyaannya menajam:
apakah ia terkini, atau catatan historis?
3. Pemeriksaan cap waktu menunjukkan sertifikat diterbitkan baru-baru ini. Pertanyaannya menajam lagi:
terkini, kalau begitu — tetapi apakah ia milik kami, atau senama pada infrastruktur bersama?
4. Resolusi entitas, berjangkar pada catatan register, mengonfirmasi kepemilikan bersama; hosting bersama
menjelaskan tetangga-tetangganya yang tidak berhubungan. Pertanyaan berikutnya: apa yang diekspos host ini
kepada pengamat yang tidak terautentikasi?
5. Sumber pasif menggambarkan layanannya; langkah apa pun melampaui penggambaran — terhubung kepadanya —
adalah aktif, jadi alur kerja menghentikan cabang itu untuk persetujuan eksplisit, atau menjawab dari bukti
pasif saja.
6. Verifikasi menguatkan klaim dari sumber kedua yang independen, dan menilainya.
7. Barulah kini klaim itu masuk analisis sebagai kandidat temuan, membawa asal-usulnya serta.

Tak satu pun langkah dalam rantai itu adalah fitur perkakas. Setiap langkah adalah pertanyaan, diajukan dalam
urutan yang menjaga jawabannya sah, terkini, dan bisa dipertahankan. Urutan itu — bukan perkakas mana pun —
adalah alur kerjanya.

## Analisis: menjawab kebutuhan, bukan mengagumi data

> **Ide besar:** Temuan menjawab pertanyaan pada tingkat keyakinan yang dinilai — hitungan perkakas tidak.

Analisis adalah tempat catatan terverifikasi menjadi jawaban. Aturan metodologi untuk fase ini ketat, dan
masing-masing ada karena kegagalan nyata mengajarkannya: jawab setiap kebutuhan hanya dari catatan
terverifikasi, dengan menyebut himpunan catatan yang dipakai; terapkan sekurang-kurangnya satu teknik analisis
terstruktur pada penilaian berdampak tinggi apa pun; nyatakan penjelasan-penjelasan alternatif, dan mengapa
mereka disisihkan; jaga fakta, penilaian, dan spekulasi tetap terpisah secara terlihat dalam catatan kerja
Anda; dan mintalah penilaian ditinjau sejawat sebelum pelaporan. Teknik terstruktur terdengar akademis sampai
Anda merasakan kegagalan yang dicegahnya. Dua di antaranya, secara singkat, dalam bahasa sederhana:
**hipotesis bersaing** berarti menuliskan lebih dari satu cerita yang bisa menjelaskan bukti, lalu menilai
setiap cerita terhadap setiap catatan — termasuk catatan yang mempermalukan cerita favorit Anda; ia ada karena
cerita pertama yang ditemukan analis cenderung menjadi satu-satunya cerita yang mereka uji. **Pemeriksaan
asumsi kunci** berarti mendaftar apa yang diam-diam menjadi sandaran penilaian Anda — "kami mengasumsikan anak
perusahaan ini masuk lingkup", "kami mengasumsikan catatan ini terkini" — dan menguji setiap asumsi, karena
penilaian hanya sekuat asumsi terlemahnya yang tidak diperiksa. Metodologi juga menyebut jebakan yang harus
diawasi dalam pekerjaan Anda sendiri, sebagai sinyal beserta koreksinya:

| Jebakan | Sinyal dalam pekerjaan Anda | Koreksi |
|---|---|---|
| Bias konfirmasi | Hanya catatan pendukung yang disimpan | Catat juga catatan yang membantah |
| Pencerminan (mirror imaging) | Target diasumsikan berpikir seperti Anda | Gunakan konteks yang dinyatakan target sendiri |
| Bias ketersediaan | Butir terkini mendominasi | Timbang menurut relevansi, bukan kebaruan |
| Penjangkaran (anchoring) | Angka pertama tidak pernah direvisi | Nilai ulang setelah fase verifikasi |
| Kekeliruan volume | Hitungan besar diperlakukan sebagai kepentingan | Peringkatkan menurut dampak keputusan |
| Kepastian persona | Pegangan diperlakukan sebagai orang | Kembali ke aturan resolusi entitas |

Bacalah kekeliruan volume dua kali. "SpiderFoot menemukan 400 peristiwa" bukanlah temuan. "Dua belas subdomain
terkini mengekspos halaman login lama, diperkuat oleh dua sumber" adalah temuan. Kalimat pertama melaporkan
bahwa sebuah perkakas berjalan. Kalimat kedua menjawab sebuah pertanyaan, pada keyakinan yang dinilai, dalam
bentuk yang bisa disandari sebuah keputusan.

```diff
- "SpiderFoot menemukan 400 peristiwa" bukanlah temuan.
+ "Dua belas subdomain terkini mengekspos halaman login lama, diperkuat oleh dua sumber" adalah temuan.
```

## Mencatat temuan: Bukti → Temuan → Jalur

> **Ide besar:** Bukti tanpa temuan adalah trivia, dan temuan tanpa bukti adalah asersi.

Setiap butir yang dilaporkan dalam kedua skill sumber mengikuti satu rantai tetap. Pelajari ia sebagai satu
kesatuan: **Bukti → Temuan → Jalur**. **Bukti** adalah catatan asli beserta asal-usulnya: sumber, kueri, cap
waktu, pengumpul, peringkat, dan berkas, ekspor, atau tangkapan layar yang diawetkan. **Temuan** adalah
pernyataan terverifikasi yang didukung bukti itu, beserta keyakinannya dan penguatannya. **Jalur** adalah
konsekuensinya: bagaimana temuan ini memengaruhi keputusan, eksposur, atau risiko yang bersangkutan —
dinyatakan sebanding dengan buktinya, tanpa melebih-lebihkan, dan tanpa melakukan bahayanya. Mengapa merangkai
ketiganya seketat itu? Karena setiap mata rantai mendisiplinkan mata rantai berikutnya. Bukti tanpa temuan
adalah trivia — tumpukan fakta benar yang tidak bisa ditindaki siapa pun. Temuan tanpa bukti adalah asersi —
ia meminta pembaca mempercayai Anda alih-alih memeriksa Anda. Jalur tanpa proporsi menjadi teater — setiap
subdomain terlupakan dinarasikan sebagai pelanggaran yang sudah di ambang pintu, sampai klien berhenti
mempercayai semuanya. Penanganan bukti mengikuti disiplin yang sama:

| Unsur | Standar |
|---|---|
| Asli | Diawetkan tanpa suntingan; analisis bekerja pada salinan |
| Asal-usul | Sumber, kueri, waktu, dan pengumpul pada setiap butir |
| Penilaian | Keandalan sumber dan keyakinan klaim dijaga terpisah |
| Penyimpanan | Hanya lokasi yang disepakati, akses terkendali |
| Pembagian | Hanya khalayak yang disepakati, melalui saluran yang disepakati |
| Retensi | Tanggal musnah ditetapkan saat perencanaan, dihormati saat penutupan |
| Catatan rantai | Setiap pemindahan atau ekspor dicatat |

Ekspor yang diserahkan di-hash — hash adalah sidik jari pendek yang dihitung dari isi sebuah berkas, agar
salinan mana pun kelak bisa diperiksa apakah identik atau berubah — dan hash itu didaftar dalam lampiran
laporan. Laporan itu sendiri mengikuti bentuk tetap dalam skill metodologi: kebutuhan dinyatakan ulang persis
sebagaimana disetujui; jawaban lebih dulu — penilaiannya, beserta keyakinannya; temuan-temuan, masing-masing
dengan rantai Bukti → Temuan → Jalurnya; ringkasan metode — sumber, fase, perkakas, tanggal; celah dan
keterbatasan, dinyatakan terus terang; penjelasan alternatif yang dipertimbangkan; rekomendasi, atau pilihan
keputusan; dan lampiran — inventaris bukti, penilaian, hash. Standar penulisan menumpang di atasnya: fakta,
penilaian, dan spekulasi diberi label dan tidak pernah dicampur dalam satu kalimat; setiap angka membawa
sumber dan tanggalnya; data pribadi hanya muncul di tempat temuan memerlukannya, diminimalkan pada peran dan
relevansi. Lalu akhir yang tidak glamor yang membuktikan disiplin itu nyata: penyebaran hanya kepada khalayak
yang disepakati melalui saluran yang disepakati, retensi dan pemusnahan data kerja sesuai jadwal — dengan
kedua tindakan itu dicatat. Data yang disimpan "untuk jaga-jaga" melampaui tanggal musnahnya bukanlah
ketelitian. Ia adalah liabilitas yang tidak pernah disetujui klien untuk ditanggung.

## Menangani data orang: aturan minimisasi

> **Ide besar:** Keterjangkauan publik bukanlah dasar hukum atau etis untuk mengumpulkan data orang.

Recon tentang organisasi tak terelakkan bersinggungan dengan recon tentang orang, jadi kedua skill menarik
garis keras. Bawaan dari skill perkakas:

| Butir data | Penanganan bawaan |
|---|---|
| Email kerja yang diterbitkan | Kumpulkan bila masuk lingkup |
| Peran dan jabatan yang diterbitkan | Kumpulkan bila relevan |
| Email pribadi | Jangan kumpulkan, kecuali otorisasi tertulis menyebutnya |
| Profil sosial pribadi | Jangan perluas, kecuali pekerjaan persona publik dalam lingkup mencakupnya |
| Alamat rumah atau nomor telepon | Jangan pernah kumpulkan untuk pelaporan; bila ditemukan, minimalkan dan tandai |
| Data keluarga atau kerabat | Jangan pernah kumpulkan |

> [!IMPORTANT]
> Jika sebuah perkakas mengembalikan data pribadi sensitif di luar keperluan yang disepakati, instruksinya
> operasional, bukan aspirasional: hentikan modul itu, minimalkan catatannya, dan beri tahu pemimpin penugasan
> pada hari yang sama. Mengapa seketat itu, padahal datanya "toh publik"? Karena keterjangkauan publik menjawab
> pertanyaan teknis, bukan pertanyaan hukum atau etis. Hukum privasi di kebanyakan yurisdiksi menanyakan dasar
> yang sah, pembatasan keperluan, <mark>minimisasi</mark>, akurasi, dan retensi — apakah Anda punya alasan, mengumpulkan
> hanya apa yang dibutuhkan alasan itu, menjaganya akurat, dan menghapusnya sesuai jadwal. "Itu ada di internet"
> bukanlah satu pun dari itu. Metodologi menambahkan pengekangan yang sepadan: fakta bahwa sesuatu bisa
> dikumpulkan tidak membuat pengumpulannya proporsional, sah, atau bijak. Metodologi mencakup keputusan untuk
> tidak mengumpulkan — dan mencatat alasannya. Penolakan dan batas yang dipasang sendiri adalah bagian dari
> jejak audit, bukan celah di dalamnya.

## Bagaimana keluaran recon memberi makan sisa operasi

> **Ide besar:** Hanya inventaris terverifikasi yang mengalir ke hilir — tidak pernah keluaran mentah perkakas.

Alur kerja recon tidak berakhir pada laporannya sendiri. Jejak terverifikasinya menjadi peta kerja untuk
segala yang berizin untuk mengikutinya: **lingkup fase pengujian berikutnya** digambar dari inventaris entitas
terverifikasi — domain, host, dan kontak yang lolos deduplikasi, resolusi entitas, dan verifikasi — bukan dari
keluaran perkakas mentah; **prioritas** datang dari jalur temuan — eksposur dengan rute realistis menuju
bahaya, pada catatan terkini, dengan keyakinan yang dinyatakan, mendapat perhatian sebelum kebisingan
historis; **pertanyaan yang tidak bisa dijawab siapa pun** menjadi daftar celah — ketidaktahuan yang
disebutkan namanya, masing-masing dengan pemilik dan catatan tentang bukti apa yang akan menutupnya, karena
analisis celah adalah teknik metodologi justru lantaran "apa yang masih belum kami ketahui" adalah masukan
operasional, bukan pengakuan kegagalan; dan **lampiran perkakas** — perkakas, versi, modul, sumber, tanggal,
kuota yang terpakai — memungkinkan fase berikutnya memperbanyak atau memperluas sebuah putaran alih-alih
memulai dari nol, serta memungkinkan peninjau mengaudit bagaimana klaim mana pun dihasilkan. Perhatikan apa
yang tidak mengalir ke hilir: petunjuk yang tidak terkuat yang didandani sebagai temuan, data pribadi
melampaui kebutuhan, dan cabang mana pun yang berhenti pada pertanyaan lingkup. Serah terimanya bersih karena
alur kerjanya disiplin di setiap gerbang sebelumnya.

## Jejak yang sama, dilihat oleh seorang pembela

> **Ide besar:** Jejak adalah permukaan yang berubah — peninjauan defensif adalah alur kerja, bukan pencarian sekali jalan.

Balikkan gambarnya. Segala yang dikumpulkan alur kerja ini tentang klien, juga bisa dikumpulkan oleh orang
asing yang tidak terautentikasi — itulah definisi bahannya. Maka metodologi ini berlipat ganda sebagai cermin
defensif, dan catatan pertahanan dalam kedua skill terbaca sebagai program remediasi: jalankan metode
kebutuhan yang sama secara defensif, dan keluarannya adalah daftar tunggakan — eksposur untuk dihapus,
dibatasi, dipantau, atau diterima secara sadar, masing-masing dengan pemilik; terbitkan dengan niat — setiap
dokumen, catatan, dan profil publik harus punya pemilik dan alasan untuk ada; terbitkan lebih sedikit di mana
orang bersangkutan — alamat kontak berbasis peran alih-alih kotak surat pribadi bernama, tanpa direktori staf
atau petunjuk penamaan internal pada halaman publik; jaga register tetap akurat — data kepemilikan yang basi
menciptakan risiko sekaligus intelijen palsu; jaga DNS tetap rapi — catatan untuk layanan yang sudah mati
mengiklankan permukaan serangan yang terbengkalai; awasi transparansi sertifikat untuk domain Anda sendiri —
apa pun yang diterbitkan terlihat publik, termasuk subdomain yang dibuat seseorang untuk uji coba lalu
dilupakan; daftarkan dan pantau domain mirip-nama dan domain warisan — domain terlupakan adalah kejutan
terumum yang dihasilkan graf Maltego; pantau sumber primer tentang diri Anda sendiri — log sertifikat, DNS
pasif, indeks kode — alih-alih bereaksi terhadap kebisingan agregator; siapkan panduan staf tentang berbagi
publik, materi konferensi, dan profil sosial, dan latih orang bahwa unggahan, salindia, dan komit kode adalah
sumber intelijen; pelihara proses respons peniruan, dan simpan bukti setingkat metodologi untuknya, karena
asal-usul yang baik mempercepat penurunan konten (takedown); tinjau pihak ketiga — mitra dan pemasok juga
menerbitkan informasi tentang Anda; terapkan disiplin retensi secara internal — data yang tidak lagi Anda
terbitkan adalah data yang tidak bisa dikumpulkan siapa pun; dan perlakukan setiap tinjauan defensif sebagai
peristiwa pengumpulan baru dengan tanggalnya sendiri. Jejak berubah-ubah. Baris terakhir itu adalah versi
pembela dari keseluruhan bab ini. Jejak bukanlah fakta yang Anda pelajari sekali. Ia adalah permukaan yang
berubah setiap kali seseorang mendaftarkan, menerbitkan, menggelar, atau melupakan sesuatu — itulah sebabnya
recon sisi penyerang maupun tinjauan sisi pembela sama-sama merupakan alur kerja, bukan pencarian satu kali.

## Kesalahan umum, sebagai daftar peringatan terakhir

> **Ide besar:** Setiap kesalahan dalam daftar ini adalah satu langkah di atas yang dilewati.

Skill sumber ditutup dengan daftar kesalahan. Bacalah ia sebagai bayangan negatif penelusuran ini — masing-
masing adalah satu langkah di atas, yang dilewati: memulai pengumpulan sebelum kebutuhan ditulis, lalu
mengarang pertanyaan agar cocok dengan data; mencampuradukkan pengaturan maksimum sebuah perkakas dengan
sebuah rencana; menjalankan setiap perkakas pada lingkup penuh di hari pertama dan menenggelamkan penugasan
dalam data yang tidak tertinjau; mengumpulkan karena sebuah sumber ada, bukan karena kebutuhan memerlukannya;
melampirkan asal-usul belakangan, dari ingatan; menggabungkan entitas hanya berdasar nama atau pegangan;
memperlakukan alamat bersama sebagai bukti kepemilikan bersama; membiarkan dua sumber yang saling menyalin
terhitung sebagai penguatan; melupakan bahwa mode brute-force dan sebagian profil pindaian adalah aktif, bukan
pasif; mencampur dua penugasan dalam satu ruang kerja atau graf; menyimpan kunci API sebagai teks polos, atau
dalam tangkapan layar; melaporkan hitungan mentah alih-alih temuan terverifikasi; melaporkan catatan historis
sebagai eksposur terkini; memperluas graf hingga tidak terbaca, lalu menyajikan kepadatan sebagai ketelitian;
mengumpulkan data pribadi karena sebuah modul mengembalikannya; melanggar ketentuan platform karena sebuah
perkakas membuatnya tinggal satu klik; melewatkan tinjauan sejawat pada penilaian berdampak tertinggi;
kehilangan hasil negatif, sehingga analis berikutnya mengulang jalan buntu yang sama; dan melewatkan
pemusnahan, lalu menyimpan data kerja tanpa batas di laptop. Jika Anda mendapati diri di tengah alur kerja
melakukan satu pun dari ini, kini Anda tahu harus berjalan kembali ke fase yang mana. Untuk itulah metodologi
ada: bukan untuk membuat pekerjaan lebih lambat, melainkan untuk membuat kegagalannya bisa ditemukan selagi
masih murah.

## Sources & further reading

> **Ide besar:** Sumber-sumber adalah jejak bukti bab ini — periksalah sebelum memercayai klaim mana pun di dalamnya.

- NIST SP 800-61 Rev. 3, *Incident Response Recommendations and Considerations for Cybersecurity Risk
Management: A CSF 2.0 Community Profile* (April 2025) — untuk cara temuan recon beralih ke penanganan insiden
formal. DOI 10.6028/NIST.SP.800-61r3.
- Richards J. Heuer Jr., *Psychology of Intelligence Analysis* (CIA, 1999) — asal teknik terstruktur yang
dipakai di sini, termasuk Analysis of Competing Hypotheses, serta pembahasan klasik bias konfirmasi dan
penjangkaran.
- Michael Bazzell, *Open Source Intelligence Techniques* — referensi praktisi yang banyak dipakai untuk
keluarga sumber OSINT dan disiplin pengumpulan; periksa edisi terkininya, karena sumber dan aturan platform
sering berubah.
- Dokumentasi proyek recon-ng (github.com/lanmaster53/recon-ng) — sistem modul, ruang kerja, dan perilaku
penyimpanan kunci untuk kerangka kerja yang dipakai pada lintasan kedua.
- Dokumentasi proyek theHarvester (github.com/laramies/theHarvester) — sumber, mode, dan format keluaran untuk
perkakas penemuan lintasan pertama.
- Dokumentasi proyek SpiderFoot (github.com/smicallef/spiderfoot) — profil pindaian, pemilihan modul, dan
perilaku korelasi untuk perkakas pemetaan jejak otomatis.
- Dokumentasi Maltego (Maltego Technologies) — entitas, transform, dan penanganan graf untuk lintasan analisis
tautan.
- Certificate Transparency — RFC 6962 dan ekosistem log publik di crt.sh — keluarga log sumber primer yang
dipakai untuk penemuan berbasis sertifikat.
- Regulation (EU) 2016/679 (GDPR), Articles 5 and 6 — pembatasan keperluan, minimisasi data, dan dasar yang
sah, prinsip privasi di balik aturan data orang dalam bab ini.

**Referensi lengkapnya:** Segala sesuatu dalam penelusuran ini diambil dari, dan diperiksa terhadap, [skill
metodologi OSINT](../../../Arsenal/recon/offensive-osint-methodology/SKILL.md) beserta skill perkakas
pendampingnya — skill metodologi adalah referensi lengkap untuk kebutuhan, verifikasi, bahasa keyakinan, dan
pelaporan, termasuk daftar periksa diri lengkap yang harus dijalankan sebelum pekerjaan OSINT metodologis mana
pun ditutup.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
