# Bangkitnya SOC: Bagaimana Pertahanan Mendapatkan Lantai Operasinya

*Anda di sini: Library ▸ Sejarah — naik ke [indeks Sejarah](README.id.md) · [pintu depan Library](../README.id.md)*
**Tingkat:** <kbd>Mulai dari sini</kbd> — ditulis untuk pembaca tanpa latar belakang keamanan sama sekali.

```mermaid
flowchart LR
    A["Library"]
    B["History"]
    C["The Rise of the SOC"]
    A --> B
    B --> C
```

Setiap tim keamanan modern memiliki sebuah ruangan — fisik atau
virtual — tempat peringatan tiba dan orang memutuskan apa yang
harus dilakukan terhadapnya. Ruangan itu memiliki nama: <mark>pusat
operasi keamanan</mark> (security operations centre), disingkat <mark>SOC</mark>
dan diucapkan "sok." Bab ini menceritakan bagaimana ruangan itu
terwujud. Ini adalah kisah yang diceritakan melalui penemuan-
penemuan, dan setiap penemuan memecahkan masalah nyata sambil
diam-diam menciptakan masalah berikutnya. Pertahanan tidak dimulai
dengan sebuah rencana. Ia dimulai dengan seseorang yang mengawasi
sebuah mesin, dan ia tumbuh — sensor demi sensor, layar demi
layar, krisis demi krisis — menjadi lantai operasi yang dianggap
sudah sewajarnya oleh bab-bab masa kini di Library ini.

**Sebelum Anda mulai:** Fondasi batang menopang bab ini. Baca
[jaringan, sistem dan identitas](../02-foundations-networks-systems-and-identity.id.md)
untuk memahami apa itu jaringan, host, dan akun, dan
[bagaimana pekerjaan keamanan dibingkai](../03-foundations-how-security-work-is-framed.id.md)
untuk aturan izin dan bukti yang menjadi bingkai kerja para
pembela, sama seperti para penguji. Tidak diperlukan persiapan
lain: setiap istilah dalam bab ini dijelaskan di tempat ia pertama
kali muncul.

> [!NOTE]
> **Sekilas:** SOC tidak dirancang dalam satu langkah; ia terakumulasi.
> Seseorang selalu mengawasi mesin (warisan mainframe dan NOC).
> Pada 1988, CERT/CC memberi pertahanan institusi pertamanya.
> Sistem deteksi intrusi memberinya sensor, SIEM memberinya ingatan, dan model tingkat memberinya bentuk.
> Kelelahan alert hampir mematahkannya; EDR, SOAR, dan MITRE ATT&CK membangunnya kembali — dan keahlian modern berupa perburuan ancaman dan rekayasa deteksi adalah tempat kisah ini tiba hari ini.

## Sebelum ada SOC: para pengawas mesin

> **Ide besar:** Pertahanan mewarisi kebiasaan tertuanya dari operasi: seseorang selalu mengawasi mesin, sepanjang waktu, karena masalah tidak mengenal jam kantor.

Jauh sebelum ada yang mengucapkan kata "keamanan" di ruang
operasi, seseorang sudah duduk di sana. Komputer pertama yang
diandalkan organisasi adalah <mark>mainframe</mark> — mesin pusat yang besar,
dipakai bersama oleh seluruh institusi, disimpan di ruangan khusus
dengan stafnya sendiri. Staf itu adalah operator. Mereka memuat
pekerjaan, mengawasi pesan konsol yang bergulir, memperhatikan
ketika sebuah mesin berperilaku aneh, dan melakukan eskalasi —
menyerahkan masalah ke tingkat di atasnya — ketika itu terjadi.
Pekerjaan itu tidak disebut keamanan. Ia disebut operasi. Tetapi
bentuknya dapat dikenali sebagai bentuk SOC modern: pengawasan
yang dijaga bergiliran, lantai yang tidak pernah sepenuhnya tidur,
dan kewajiban untuk menyadari perilaku abnormal sejak dini.

Ketika jaringan tumbuh, kebiasaan mengawasi itu menumbuhkan rumah
kedua: <mark>pusat operasi jaringan</mark> (network operations centre), atau
<mark>NOC</mark>. NOC mengawasi kesehatan jaringan — tautan menyala atau mati,
lalu lintas mengalir atau macet, perangkat menjawab atau diam.
Layar-layarnya menunjukkan keadaan infrastruktur, dan stafnya
menjawab satu pertanyaan tetap: apakah semuanya bekerja? SOC,
ketika akhirnya muncul, meminjam perabot NOC hampir seluruhnya:
dinding layar, rotasi sif, kebiasaan tiket yang mencatat setiap
masalah sebagai unit kerja yang terlacak, dan gagasan tentang
tingkat-tingkat keahlian, dengan hal rutin ditangani di depan dan
hal aneh diserahkan ke atas.

> [!TIP]
> Ketika Anda membayangkan SOC, bayangkan NOC yang mengganti
> pertanyaannya. NOC bertanya "apakah ini bekerja?" SOC bertanya
> "apakah ini bekerja — dan apakah ada yang menyalahgunakannya
> selagi ia bekerja?" Ruangan yang sama, sif yang sama, layar yang
> sama. Kecurigaan yang berbeda.

Apa yang *tidak* diberikan oleh warisan operasi adalah kecurigaan
itu sendiri. Operator yang mengawasi konsol mainframe mengawasi
kegagalan: pekerjaan yang macet, pita yang tersangkut, antrean yang
berhenti. Kegagalan itu jujur — ia mengumumkan dirinya sendiri.
Penyerang adalah kebalikan dari jujur. Penyerang ingin konsol
tampak tenang, antrean mengalir, layar tetap hijau, selagi mereka
diam-diam membaca, menyalin, atau mengubah apa yang disimpan
mesin. Pertahanan membutuhkan pengawas yang mencari bukan
kerusakan melainkan *perilaku* — dan pada 1980-an, ia hampir tidak
memilikinya. Mesin-mesin diawasi. Orang-orang yang
menyalahgunakannya, sebagian besar, tidak.

```diff
- Operations watched machines for failure, and failure announces itself
+ Defence had to learn to watch behaviour, because an attacker succeeds by looking normal
```

## 1988: CERT/CC — pertahanan mendapatkan institusi pertamanya

> **Ide besar:** Pada November 1988 satu worm membuktikan bahwa tidak ada organisasi yang dapat bertahan sendirian, dan pertahanan menjawab dengan membangun institusi bersama pertamanya.

Pada 2 November 1988, sebuah program yang ditulis oleh mahasiswa
pascasarjana, Robert Tappan Morris, lepas ke internet awal dan
mulai menyalin dirinya dari mesin ke mesin. <mark>Worm Morris</mark> — <mark>worm</mark>
adalah malware yang menyebar dengan sendirinya, tanpa manusia
mengemudikan setiap langkah — menginfeksi kira-kira sepersepuluh
mesin yang saat itu terhubung ke jaringan, menurut perkiraan yang
umum dikutip pada masa itu. Kerusakan teknisnya kurang penting
dibandingkan pelajaran organisasinya: tidak ada yang memiliki
masalah ini. Setiap situs melawan salinan worm-nya sendirian,
menelepon tetangga, menebak perbaikan, tanpa pusat yang tugasnya
mengkoordinasikan pertahanan.

Jawabannya datang dalam hitungan minggu. Defense Advanced
Research Projects Agency (DARPA) dari Amerika Serikat mendanai
sebuah pusat koordinasi di Software Engineering Institute,
Carnegie Mellon University: <mark>Computer Emergency Response Team
Coordination Center</mark>, yang sejak itu dikenal sebagai <mark>CERT/CC</mark>. Ia
dibuka pada Desember 1988. Tugasnya adalah tugas yang telah
ditunjukkan worm sebagai hilang: menerima laporan insiden,
memahami apa yang terjadi di banyak situs sekaligus, menerbitkan
advisori yang menjelaskan ancaman dan perbaikannya, dan membantu
organisasi-organisasi yang terdampak untuk saling berbicara.

CERT/CC penting bagi sejarah ini karena alasan yang lebih besar
daripada pekerjaannya sendiri. Ia adalah momen ketika pertahanan
menjadi sebuah *institusi*, bukan lagi kebiasaan. Mengawasi tadinya
adalah sesuatu yang dilakukan operator secara individual;
koordinasi kini adalah sesuatu yang menjadi alasan keberadaan
sebuah organisasi, dengan nama, nomor telepon, dan mandat. Model
itu menyebar: tim tanggap darurat komputer — belakangan sering
diganti namanya menjadi tim tanggap insiden keamanan komputer,
atau <mark>CSIRT</mark> — didirikan di pemerintahan, universitas, perusahaan,
dan negara-negara di seluruh dunia, dan mereka masih membentuk
jaringan sedunia hingga hari ini.

> [!NOTE]
> CERT/CC adalah pusat koordinasi, bukan lantai pengawasan. Ia tidak
> menatap layar satu organisasi; ia menghubungkan para pembela dari
> banyak organisasi satu sama lain. Kisah SOC membutuhkan kedua
> gagasan itu — pengawasan lokal dan institusi bersama — dan
> keduanya ditemukan dalam urutan tersebut: pengawasan lokal
> terlebih dahulu, koordinasi pada 1988, dan lantai pengawasan yang
> sesungguhnya untuk *keamanan* masih akan datang.

## Era IDS: pertahanan mendapatkan sensor

> **Ide besar:** Pada 1990-an pertahanan belajar mengawasi lalu lintas untuk mencari pola yang dikenal buruk — sistem deteksi intrusi memberi pengawas sebuah sensor, dan sensor memberi pengawas alert.

Pengawas hanya dapat bertindak atas apa yang dapat mereka lihat,
dan sepanjang 1980-an pandangan pembela atas sebuah jaringan tipis:
file log pada mesin-mesin individual, dibaca setelah kejadian, jika
dibaca sama sekali. Gagasan yang mengubah hal ini disebut <mark>deteksi
intrusi</mark> (intrusion detection): perangkat lunak yang mengawasi
aktivitas — lalu lintas jaringan, atau peristiwa pada sebuah host —
dan menaikkan peringatan ketika ia melihat sesuatu yang cocok
dengan pola penyalahgunaan. Penelitian tentang deteksi intrusi
berjalan sepanjang 1980-an; makalah pendiri gagasan ini yang
banyak dikutip adalah model sistem pakar deteksi intrusi dari
Dorothy Denning pada 1987. Sepanjang 1990-an, gagasan itu menjadi
produk, dan <mark>sistem deteksi intrusi</mark>, atau <mark>IDS</mark>, menjadi sensor
nyata pertama milik pembela.

IDS yang membawa gagasan ini paling jauh adalah <mark>Snort</mark>. Dirilis
pada 1998 oleh <mark>Martin Roesch</mark>, Snort bermula sebagai sistem
deteksi intrusi jaringan yang ringan dan dapat diunduh, dijalankan,
dan — yang terpenting — ditulis aturannya oleh siapa pun. Sebuah
<mark>aturan</mark> (rule), di dunia ini, adalah pola tertulis: "jika lalu
lintas tampak seperti *ini*, naikkan alert yang mengatakan *itu*."
Aturan Snort adalah teks biasa, dibagikan secara terbuka, dan
disempurnakan oleh komunitas pembela yang menerbitkan aturan baru
ketika serangan baru muncul. Snort menjadi salah satu alat deteksi
intrusi yang paling luas dipakai di dunia, dan bahasa aturannya
membentuk cara berpikir satu generasi pembela: serangan adalah
sesuatu yang dapat Anda gambarkan, sebelumnya, sebagai pola yang
harus diawasi.

Perhatikan apa yang dilakukan IDS terhadap pekerjaan pengawas.
Sebelum sensor, masalah pembela adalah *kebutaan*: tidak ada yang
mengumumkan serangan. Sesudah sensor, masalahnya berbalik. IDS
mengumumkan semua yang cocok dengannya — serangan sungguhan,
setengah serangan, perangkat lunak rusak yang sekadar menyerupai
serangan, dan banyak lalu lintas biasa yang memicu aturan yang
ditulis dengan buruk. Pengawas kini memiliki artefak baru yang
harus ditangani, artefak yang menjadi poros pembangunan SOC
modern: <mark>alert</mark> — satu pemberitahuan yang mengatakan bahwa sebuah
pola terpicu, pada host ini, pada waktu ini. Alert adalah atom
pekerjaan SOC. Segala hal berikutnya dalam bab ini — SIEM,
tingkat-tingkat, krisis kelelahan, otomasi — pada dasarnya adalah
upaya mengatasi alert: terlalu banyak, terlalu tersebar, terlalu
sulit dinilai satu per satu.

> [!WARNING]
> Alert IDS mengatakan "ini cocok dengan sebuah pola," tidak pernah
> "ini adalah serangan." Pola itu ditulis sebelumnya, oleh seseorang
> yang tidak dapat melihat jaringan Anda. Menilai apakah kecocokan
> itu *penting* adalah pekerjaan manusia — dan penilaian itu, yang
> diulang ribuan kali sehari, persis adalah pekerjaan yang kelak
> diorganisasikan oleh SOC.

## SIM ke SIEM: pertahanan mendapatkan ingatan

> **Ide besar:** Sensor-sensor yang tersebar di jaringan masing-masing menyimpan catatannya sendiri; SIEM mengumpulkan setiap catatan ke satu tempat, sehingga pembela akhirnya dapat mengajukan pertanyaan ke seluruh estate sekaligus.

Pada awal 2000-an, jaringan yang dipertahankan mungkin memiliki
firewall, sistem deteksi intrusi di beberapa segmen, server, dan
sistem masuk — masing-masing mencatat <mark>log</mark>-nya sendiri. <mark>Log</mark>
adalah catatan tertulis sebuah sistem tentang apa yang terjadi
padanya: siapa yang masuk, apa terhubung ke apa, apa yang berubah.
Catatan-catatan itu ada, tetapi mereka tinggal di puluhan tempat,
dalam puluhan format, dan tidak ada manusia yang dapat membacanya
bersama-sama. Penyerang yang menyentuh lima mesin meninggalkan
lima fragmen cerita, di lima lemari arsip, di lima ruangan.

Jawaban pertama adalah sistem <mark>manajemen informasi keamanan</mark> —
<mark>SIM</mark> (security information management) — yang mengumpulkan log
secara terpusat dan menyimpannya agar dapat dicari dan dilaporkan.
Jawaban kedua menambahkan analisis langsung: sistem <mark>manajemen
peristiwa keamanan</mark>, atau <mark>SEM</mark> (security event management), yang
mengawasi peristiwa saat tiba dan mengorelasikannya — sebuah
<mark>korelasi</mark> adalah aturan yang terpicu bukan pada satu peristiwa
melainkan pada sebuah *kombinasi*: sekian kali gagal masuk, *lalu*
satu keberhasilan, *lalu* tindakan yang tidak biasa, bernilai lebih
daripada masing-masing dari ketiganya sendiri-sendiri. Disiplin
gabungannya — kumpulkan semuanya, simpan, cari, korelasikan —
memperoleh nama yang masih digunakan industri: <mark>SIEM</mark>, singkatan
dari <mark>security information and event management</mark> (manajemen
informasi dan peristiwa keamanan). Istilah "SIEM" umumnya
diatribusikan kepada analis Gartner, Mark Nicolett dan Amrit
Williams, sekitar 2005.

SIEM mengubah hubungan pembela dengan waktu. Alert IDS adalah
tentang *sekarang*. SIEM adalah ingatan: peristiwa selama
berbulan-bulan, dapat dicari, sehingga pembela yang mengetahui
sebuah serangan hari ini dapat bertanya "di mana lagi ini terjadi,
dan kapan ini dimulai?" Pertanyaan itu — penentuan ruang lingkup,
yang diajukan mundur melalui telemetri yang tersimpan — adalah
salah satu gerakan khas pertahanan modern, dan ia hanya mungkin
karena ingatan itu ada. Keahlian masa kini dalam menanyai ingatan
itu memiliki skill-nya sendiri di library ini: skill analisis SIEM
dan log mengajarkan bagaimana alert yang samar menjadi kueri yang
tepat dan dapat dijalankan ulang di seluruh log terpusat.

> [!IMPORTANT]
> SIEM hanya mengetahui apa yang diberikan kepadanya. Log yang tidak
> pernah dikumpulkan, tidak pernah diteruskan, atau tidak pernah
> diurai dengan benar tidak terlihat olehnya — dan ketiadaan hasil
> bukanlah bukti ketiadaan. Setiap generasi pembela mempelajari ini
> kembali; yang jujur menuliskannya di dinding.

Tetapi ingatan memiliki biaya, dan biayanya tiba dalam bentuk
volume. Hubungkan setiap sensor dan setiap sumber log ke satu
sistem, korelasikan dengan murah hati, dan sistem itu akan
menghasilkan alert dalam skala industri. Pertanyaannya bukan lagi
apakah pertahanan dapat *melihat* cukup banyak. Melainkan apakah
ada yang dapat *menilai* apa yang terlihat. Pertanyaan itulah yang
mengubah sekumpulan alat menjadi sebuah tempat, dengan orang-orang
di dalamnya, yang bekerja bergiliran.

## SOC sebagai tempat: model tingkat

> **Ide besar:** SOC adalah apa yang Anda dapatkan ketika volume alert bertemu batas manusia: lantai yang diorganisasikan dalam tingkat-tingkat, sehingga yang umum ditangani dengan cepat, yang aneh diserahkan ke atas, dan tidak ada yang bergantung pada satu pahlawan.

Pada suatu titik di 2000-an — secara bertahap, organisasi demi
organisasi, bukan pada satu tanggal — pengawasan, sensor, dan
ingatan dikumpulkan ke dalam satu unit organisasi dengan satu
nama: <mark>pusat operasi keamanan</mark> (security operations centre). SOC
adalah tim, ruangan, dan proses sekaligus: tempat alert tiba,
dinilai, dan entah ditutup dengan alasan atau dieskalasikan menuju
penanganan insiden. Organisasi besar membangun lantai dalam arti
harfiah: barisan analis, layar dinding yang menampilkan antrean
dan peta dunia, pola sif dua puluh empat jam yang diwarisi dari
NOC. Organisasi yang lebih kecil membangun hal yang sama dalam
bentuk mini — kadang satu orang, satu laptop, dan satu telepon
siaga. Bentuknya lebih penting daripada ukurannya.

Bentuk yang menyebar paling jauh adalah <mark>model tingkat</mark> (tier
model). Sebuah <mark>tingkat</mark> (tier) adalah level dari lantai itu,
diurutkan berdasarkan kesulitan pekerjaannya, bukan berdasarkan
pangkat demi pangkat itu sendiri:

- **Tingkat 1 — garis depan.** Mata manusia pertama pada setiap
  alert. Analis Tingkat 1 mengerjakan antrean: mereka memeriksa
  apakah alert terpicu pada apa yang diklaimnya, mengumpulkan
  konteks langsung — host mana, akun mana, apakah ini pernah
  terlihat sebelumnya — dan entah menutup alert dengan alasan yang
  terdokumentasi atau mengeskalasikannya. Kecepatan dan konsistensi
  tinggal di sini, dan begitu pula sebagian besar volume.
- **Tingkat 2 — para penyelidik.** Alert yang tidak dapat
  diselesaikan Tingkat 1 datang ke sini: aktivitas yang terkonfirmasi
  atau benar-benar ambigu dan membutuhkan pekerjaan lebih dalam —
  merekonstruksi linimasa lintas sistem, menentukan sejauh mana
  intrusi telah menjangkau, meminta penahanan seperti mengisolasi
  host atau menonaktifkan akun. Tingkat 2 memutuskan kasus ini
  *sebenarnya apa*, bukan hanya apakah ia nyata.
- **Tingkat 3 — para spesialis.** Keahlian terdalam: pemburu
  ancaman, perekayasa deteksi, spesialis forensik, dan orang-orang
  yang menangani insiden paling langka dan paling sulit. Tingkat 3
  juga membangun — menulis dan memperbaiki deteksi yang akan dinilai
  Tingkat 1 besok. Dalam tim kecil, satu orang dapat memakai ketiga
  topi itu dalam satu pagi; tingkat-tingkat itu menamai jenis
  pekerjaan, bukan jenis orang.

```mermaid
flowchart TD
    A["Alert arrives in the queue"]
    B["Tier 1: first judgement — close with reasons, or escalate"]
    C["Tier 2: investigation — timeline, scope, containment"]
    D["Tier 3: specialists — hunting, forensics, new detections"]
    E["Incident handling, if the threshold is crossed"]
    A --> B
    B --> C
    C --> D
    D --> E
    B --> E
```

```diff
- A SOC is a room full of screens
+ A SOC is a decision pipeline with a room attached
```

Kesalahpahaman dalam diff itu layak direnungkan, karena ia adalah
yang paling umum di bidang ini. Layar adalah perabot. SOC adalah
*pipa keputusannya* (decision pipeline): alert masuk, bukti
dikumpulkan, putusan dicatat, kasus dirutekan — ribuan kali, secara
konsisten, pada pukul 3 pagi sama andalnya dengan pukul 3 sore.
Organisasi dapat membeli setiap layar di pasaran dan tetap tidak
memiliki SOC, jika tidak ada yang memiliki antreannya,
mengerjakannya secara berurutan, dan menuliskan mengapa setiap
alert berakhir sebagaimana ia berakhir. Sebaliknya, tiga orang
yang disiplin dengan alat sederhana *adalah* SOC, dalam segala hal
yang penting.

> [!TIP]
> Tingkat-tingkat itu juga melindungi perhatian, yang merupakan
> sumber daya paling langka di lantai mana pun. Tingkat 1 menyerap
> volume agar Tingkat 2 dapat berpikir. Tingkat 2 menyerap
> kompleksitas agar Tingkat 3 dapat membangun. Ketika sebuah lantai
> melewatkan model ini — setiap analis pada setiap alert — orang
> terbaiknya tenggelam dalam pekerjaan termudahnya, dan kasus-kasus
> sulit menunggu di belakang kasus yang mudah.

## MSSP: pengawasan sebagai layanan

> **Ide besar:** Sebagian besar organisasi tidak dapat mempekerjakan staf lantai sepanjang waktu, sehingga pengawasan itu sendiri menjadi sesuatu yang dapat dibeli — dan membelinya mengubah apa yang diketahui pengawas tentang Anda.

Lantai dua puluh empat jam itu mahal. Tiga sif, akhir pekan, hari
libur, dan cukup analis sehingga satu pengunduran diri tidak
membuka celah di malam hari: hitung-hitungannya mengalahkan
sebagian besar organisasi di bawah ukuran tertentu, dan banyak pula
yang di atasnya. Jawaban pasar adalah <mark>penyedia layanan keamanan
terkelola</mark>, atau <mark>MSSP</mark> (managed security service provider) —
perusahaan yang bisnisnya adalah mengawasi sistem *perusahaan lain*:
menerima alert dan log mereka, mengerjakan antrean dengan
tingkat-tingkatnya sendiri, dan mengeskalasikan kembali ke
pelanggan ketika sesuatu membutuhkan tangan atau kewenangan
pelanggan sendiri.

Model MSSP menyebarkan manfaat SOC jauh melampaui perusahaan
terbesar — perusahaan kecil dapat, untuk pertama kalinya,
mendapatkan malam-malamnya diawasi. Ia juga memperkenalkan
ketegangan permanen yang dipelajari setiap pembeli untuk
mengelolanya. Analis penyedia itu terampil, tetapi mereka mengawasi
banyak pelanggan sekaligus, dan mereka tidak mengenal organisasi
Anda seperti staf Anda sendiri: server mana yang merupakan permata
mahkota dan mana kotak uji, administrator mana yang sah bekerja
pada jam-jam aneh, keanehan mana yang merupakan proyek kuartal ini
dan mana penyusup. Konteks — fakta-fakta di sekeliling yang membuat
alert dapat diputuskan — paling tipis tepat di tempat pengawasan
dialihdayakan. Hubungan MSSP yang baik karena itu dibangun sebagai
kemitraan penilaian: penyedia menyuplai skala, cakupan, dan antrean
yang dikerjakan; pelanggan menyuplai konteks, keputusan, dan
kewenangan untuk bertindak.

> [!NOTE]
> Turunan modern dari pengaturan ini ada di mana-mana dalam bab-bab
> masa kini: skill triase di library ini menggambarkan analis yang
> mungkin bekerja untuk MSSP di beberapa tenant pelanggan — dan yang
> tidak boleh membawa informasi dari kasus satu tenant ke tenant
> lain. Pengawasan yang dialihdayakan melipatgandakan pengawas; ia
> tidak melonggarkan satu pun aturan tentang bukti atau
> kerahasiaan.

## Krisis kelelahan alert: ketika volume mengalahkan manusia

> **Ide besar:** Sensor bekerja, ingatan bekerja — dan bersama-sama keduanya menghasilkan lebih banyak alert daripada yang dapat dinilai secara jujur oleh lantai manusia mana pun, hingga antrean itu sendiri menjadi kerentanannya.

Ini adalah bagian yang jujur dari kisah ini, dan ia layak
diceritakan tanpa polesan. Sepanjang 2010-an, survei demi survei
tentang operasi keamanan — studi vendor dan laporan industri sama
saja — melaporkan temuan yang sama: lantai-lantai menerima ribuan
alert sehari, sebagian besar di antaranya tidak pernah diselidiki
sama sekali, dan analis menggambarkan kelelahan serta kejenuhan
(burnout) sebagai fitur biasa dari pekerjaan itu. Persentase
persisnya berbeda menurut studi dan harus dibaca sebagai *temuan
yang dilaporkan*, bukan konstanta alam. Arahnya tidak pernah
berbeda. Volume mengalahkan manusia.

Mekanikanya tidak misterius. Setiap sensor yang ditambahkan ke
sebuah estate menambah alert. Setiap aturan korelasi yang ditulis
dengan murah hati menambah alert. Setiap deteksi berkualitas
rendah — yang terpicu pada perilaku biasa, pada data yang rusak,
pada pola yang begitu umum sehingga tidak membawa nilai keputusan —
menambah alert yang tetap harus dibuka, dinilai, dan ditutup oleh
manusia, karena terkubur di suatu tempat dalam tumpukan itu,
sesekali, ada yang sungguhan. Para pembela memiliki nama untuk
kondisi yang dihasilkan: <mark>kelelahan alert</mark> (alert fatigue) —
perhatian yang tumpul dari seseorang yang telah menilai sembilan
ratus peringatan tanpa arti dan kini menatap yang kesembilan ratus
satu, yang tidak tanpa arti. Kelelahan bukanlah cacat karakter pada
analis. Ia adalah keluaran yang dapat diprediksi dari sistem yang
menyalurkan volume skala mesin melalui penilaian skala manusia
tanpa penyaringan.

```diff
- More alerts means better defence, because nothing is missed
+ Unjudged alerts are missed attacks with extra steps — volume without fidelity hides the real alert inside the pile
```

Krisis itu memaksa bidang ini untuk beranjak dewasa dalam dua cara.
Pertama, ia menjadikan <mark>fidelitas</mark> (fidelity) — kualitas sinyal
sebuah deteksi, seberapa andal alert-nya berarti apa yang
diklaimnya — perhatian kelas satu: deteksi yang terpicu seribu kali
dan tidak pernah benar bukanlah jaring pengaman, melainkan pajak
atas setiap alert nyata yang mengantre di belakangnya, dan ia harus
disetel atau dipensiunkan. Kedua, ia menyiapkan tiga penemuan
berikutnya dalam kisah ini. Jika manusia tidak dapat menilai
semuanya, maka pertahanan membutuhkan *titik pandang yang lebih
baik* (endpoint), *mesin untuk melakukan bagian mekanis dari
penilaian* (otomasi), dan *peta bersama tentang apa yang sebenarnya
dilakukan penyerang*, agar penilaian dapat diarahkan pada perilaku
yang penting. Itulah EDR, SOAR, dan ATT&CK — dan mereka tiba
berikutnya, dalam urutan dirasakannya oleh lantai.

> [!CAUTION]
> Antrean menghargai penutupan cepat, dan kelelahan membisikkan
> bahwa penutupan tercepat adalah penutupan yang ceroboh. Jawaban
> mapan bidang ini adalah kebalikannya: penutupan *salah* yang cepat
> atas serangan nyata jauh lebih mahal daripada penutupan benar yang
> lambat. Setiap disiplin triase modern — termasuk bab penelusuran
> yang menjadi tujuan sejarah ini — dibangun di atas kalimat itu.

## EDR: pertahanan berpindah ke endpoint

> **Ide besar:** Sensor jaringan melihat lalu lintas lewat; pembela perlu melihat apa yang sebenarnya terjadi pada mesin itu sendiri — maka sensor berpindah ke endpoint dan mulai merekam segalanya.

IDS mengawasi jalan. Ia melihat program mencurigakan *tiba*. Ia
tidak dapat melihat apa yang *dilakukan* program itu setelah tiba:
file mana yang dibukanya, program lain mana yang diluncurkannya,
kredensial mana yang dijangkaunya, perubahan apa yang dibuatnya
untuk menyembunyikan diri. Sepanjang 2000-an kebutaan itu adalah
frustrasi tetap para pembela: sensor jaringan mengangkat tangannya,
lalu lantai harus mengirim seseorang — sering secara harfiah,
kadang dari jauh — untuk menginterogasi mesin, biasanya setelah
catatan lokalnya sudah terhapus oleh perputaran.

Jawabannya adalah menaruh sensor pada mesin itu. <mark>Deteksi dan
respons endpoint</mark>, atau <mark>EDR</mark> (endpoint detection and response),
adalah perangkat lunak yang dipasang pada setiap stasiun kerja dan
server — setiap <mark>endpoint</mark> — yang terus-menerus merekam aktivitas
mesin itu sendiri: program yang mulai berjalan, dalam rantai induk-
dan-anak; file yang ditulis; koneksi jaringan yang dibuka; dan
peristiwa lain yang dapat diamati dalam kehidupan sebuah mesin.
*Deteksi* karena ia mengawasi peristiwa-peristiwa itu untuk mencari
perilaku berbahaya; *respons* karena lantai dapat bertindak
melaluinya — mengisolasi host dari jaringan, mematikan proses
berbahaya, memutar balik perubahan — tanpa meninggalkan konsol.
Leluhur istilahnya adalah "endpoint threat detection and response"
(ETDR), yang umumnya diatribusikan kepada Anton Chuvakin di
Gartner, sekitar 2013; EDR yang lebih pendek adalah bentuk yang
dipertahankan industri.

EDR mengubah apa yang *dikandung* sebuah alert. Alert jaringan
mengatakan: sebuah pola lewat di kabel. Alert endpoint tiba dengan
membawa buktinya sendiri — pohon proses, baris perintah, konteks
pengguna — sehingga pertanyaan pertama analis sering sudah terjawab
oleh alert itu sendiri. Ia juga mengubah apa yang dapat dilakukan
pembela terhadap masa lalu: karena endpoint merekam terus-menerus,
lantai dapat memutar ulang satu minggu sebuah mesin dan menonton
intrusi terungkap langkah demi langkah, alih-alih merekonstruksinya
dari fragmen. Belakangan, kategori ini meluas lagi menjadi <mark>XDR</mark>
— extended detection and response — yang bertujuan mengorelasikan
catatan endpoint dengan telemetri identitas, email, dan cloud dalam
satu tampilan. Arah perjalanannya sama pada keduanya: bukti yang
lebih kaya, melekat pada alert, dinilai oleh manusia yang waktunya
dihabiskan untuk memutuskan alih-alih mengambil.

> [!TIP]
> Perhatikan pola di seluruh bab ini: setiap generasi memindahkan
> *pengambilan* ke mesin dan mencadangkan *penilaian* untuk manusia.
> IDS mengambil pola. SIEM mengambil ingatan. EDR mengambil cerita
> endpoint itu sendiri. Penemuan berikutnya mengambil segala hal
> lainnya.

## SOAR: pertahanan mengotomatiskan yang membosankan

> **Ide besar:** Sebagian besar triase bersifat mekanis — cari ini, periksa daftar itu, buka tiket ini — maka lantai mengajarkan mesin menjalankan langkah-langkah itu sebagai playbook, dan menyimpan putusan untuk manusia.

Amati analis Tingkat 1 mengerjakan alert rutin dan hitung langkah
yang tidak melibatkan penilaian sama sekali: mencari siapa pemilik
host; memeriksa reputasi alamat yang terlibat; mencari apakah ini
pernah terpicu sebelumnya; membuka tiket dalam sistem pelacakan;
memberi tahu pemilik melalui saluran standar. Setiap langkah kecil.
Dikalikan seribu alert, langkah-langkah itulah pekerjaannya — dan
mereka persis adalah langkah yang dapat dilakukan mesin secara
identik pada pukul 3 pagi maupun 3 sore.

Disiplin yang dibangun untuk ini adalah <mark>orkestrasi, otomasi, dan
respons keamanan</mark>, atau <mark>SOAR</mark> (security orchestration, automation
and response). Istilah ini adalah ciptaan Gartner dari pertengahan
2010-an, yang menghimpun tiga gagasan: *orkestrasi* — membuat
banyak alat di lantai bekerja bersama melalui antarmukanya;
*otomasi* — menjalankan langkah yang ditentukan tanpa manusia
menyentuh masing-masing; dan *respons* — bertindak atas kasus,
bukan hanya melaporkannya. Unit SOAR adalah <mark>playbook</mark>: prosedur
tertulis yang bercabang — jika alert berjenis ini, kumpulkan
konteks ini, periksa kondisi-kondisi ini, lalu entah tutup di bawah
aturan sempit ini, perkaya dan serahkan ke analis, atau eskalasikan
segera. Playbook yang dibangun dengan baik melakukan <mark>pengayaan</mark>
(enrichment) — konteks yang ditambahkan ke alert — sebelum manusia
melihat kasusnya, sehingga layar pertama analis adalah cerita yang
sudah separuh tersusun, bukan teka-teki.

```mermaid
flowchart LR
    A["Alert"]
    B["Playbook: gather context automatically"]
    C{"Known-benign pattern, proven?"}
    D["Close under narrow rules, fully logged"]
    E["Analyst: judgement on an enriched case"]
    F["Escalate immediately"]
    A --> B
    B --> C
    C -->|Yes| D
    C -->|No| E
    B --> F
```

Batasannya sama pentingnya dengan mesinnya. SOAR mengotomatiskan
yang *membosankan*, dan bidang ini berhati-hati — pada kondisi
terbaiknya — tentang apa arti membosankan: langkah-langkah yang
pelaksanaan benarnya bersifat mekanis dan yang hasilnya adalah
bukti. Disposisi — putusan yang tercatat atas sebuah kasus — tetap
menjadi tanggung jawab manusia, karena putusan adalah klaim yang
harus dapat dipertahankan seseorang, dan "playbook yang
menutupnya" bukanlah pertahanan. Lantai yang melupakan hal ini
membangun cara yang sangat cepat untuk bersalah dalam skala besar.
Lantai yang mengingatnya membebaskan analis mereka untuk
menghabiskan sif pada alert yang benar-benar membutuhkan pikiran.

```diff
- Automation should close alerts so analysts never see them
+ Automation should assemble the evidence so analysts judge faster — the verdict stays human
```

## MITRE ATT&CK: peta penyerang, diserahkan kepada pembela

> **Ide besar:** Selama puluhan tahun penyerang berbagi satu keahlian dan pembela hanya memiliki manual produk; ATT&CK memberi kedua pihak satu peta publik tentang bagaimana serangan sebenarnya berlangsung, dalam urutan berlangsungnya.

Setiap penemuan sejauh ini memperbaiki *mesin* pembela. Tidak satu
pun memperbaiki *gambaran pembela tentang lawannya*. Analis pada
2010 mungkin mengenal alat mereka secara mendalam dan tetap tidak
memiliki kosakata bersama untuk hal yang mereka lawan: satu vendor
menyebut sebuah perilaku dengan satu nama, vendor lain dengan nama
yang berbeda, dan laporan tentang intrusi nyata terbaca seperti
cerita tanpa peta yang terlampir — menarik, dan sulit ditindak.
Tahap serangan yang mana alert ini? Apa yang secara masuk akal akan
dilakukan penyerang *berikutnya*? Deteksi kami yang mana yang
mencakup tahap yang belum kami lihat? Tanpa peta, pertanyaan-
pertanyaan itu tidak memiliki jawaban bersama.

Peta itu datang dari MITRE, organisasi penelitian nirlaba yang
juga berdiri di belakang referensi keamanan bersama lainnya. <mark>MITRE
ATT&CK</mark> — Adversarial Tactics, Techniques, and Common Knowledge —
dimulai pada 2013, tumbuh dari pekerjaan MITRE mendokumentasikan
bagaimana adversary nyata berperilaku terhadap jaringan enterprise
Windows, dan dirilis ke publik pada 2015. Strukturnya sederhana
untuk dinyatakan. Serangan diorganisasikan ke dalam <mark>taktik</mark> —
tujuan penyerang pada setiap tahap, seperti memperoleh akses awal,
bergerak menyamping ke mesin lain, atau mencuri data keluar — dan,
di bawah setiap taktik, <mark>teknik</mark>: metode konkret yang dengannya
tujuan itu dicapai, masing-masing dengan pengenal yang stabil,
deskripsi, dan catatan tentang bagaimana kelompok nyata telah
menggunakannya dan bagaimana pembela telah mendeteksinya.

Bagi SOC, ATT&CK melakukan tiga hal sekaligus. Ia memberi alert
sebuah *lokasi*: alert bukan lagi sekadar alarm, melainkan bukti
sebuah teknik pada sebuah tahap, yang memberi tahu analis apa yang
mungkin datang sebelumnya dan apa yang mungkin datang sesudahnya.
Ia memberi cakupan sebuah *bentuk*: lantai dapat meletakkan
deteksinya di atas peta dan melihat, dengan jujur, teknik mana yang
akan tertangkap dan mana yang tidak akan pernah terlihat — celahnya
menjadi daftar pekerjaan, bukan kejutan. Dan ia memberi seluruh
bidang satu kosakata: pengenal teknik berarti hal yang sama dalam
laporan vendor, hipotesis perburuan, dan catatan eskalasi, di benua
mana pun. Bab triase masa kini menggunakan ATT&CK persis dengan
cara ini — keparahan bertumpu pada perilaku yang teramati dan
dipetakan ke kerangka kerja, bukan pada judul alert yang
mengkhawatirkan.

> [!NOTE]
> ATT&CK menggambarkan perilaku, bukan kesalahan. Ia mengkatalogkan
> apa yang *dilakukan* penyerang, diambil dari insiden yang tercatat;
> ia tidak, dengan sendirinya, membuktikan siapa yang melakukan apa
> pun dalam kasus Anda. Peta memberi tahu di mana Anda berdiri.
> Bukti dalam kasus Anda tetap harus memikul putusannya.

## Perburuan ancaman dan rekayasa deteksi: keahlian modern

> **Ide besar:** Lantai yang matang berhenti menunggu alert: pemburu pergi mencari penyerang yang dilewatkan deteksi, dan perekayasa deteksi memperlakukan setiap deteksi sebagai produk yang ditulis, diuji, dan diperbaiki seperti kode.

Penemuan-penemuan sejauh ini berbagi satu asumsi: pertahanan itu
*reaktif*. Deteksi terpicu, alert tiba, manusia menilai. Tetapi
setiap lantai pada akhirnya berhadapan dengan celah dalam asumsi
itu — penyerang yang tidak memicu apa pun. Perilaku mereka tidak
cocok dengan aturan mana pun. Alat mereka adalah alat milik
organisasi sendiri, digunakan dengan kredensial curian, dengan cara
yang tampak seperti hari Selasa. Tidak ada alert yang tiba, dan
antrean — seluruh mesin tingkat dan triase — tidak memiliki apa pun
untuk dinilai. Serangan berdiam di estate selama berminggu-minggu
atau berbulan-bulan; selang antara akses pertama penyerang dan
penemuannya disebut <mark>waktu tinggal</mark> (dwell time), dan
memperkecilnya adalah salah satu ukuran tetap bidang ini atas
dirinya sendiri.

Jawaban proaktifnya adalah <mark>perburuan ancaman</mark> (threat hunting):
pencarian yang dipimpin manusia melalui telemetri yang tersimpan,
digerakkan oleh <mark>hipotesis</mark> — tebakan yang dinyatakan dan dapat
diuji, biasanya diambil dari ATT&CK: "jika penyerang melakukan
teknik *ini* di sini, telemetri akan menunjukkan *itu*; mari kita
lihat." Perburuan bukanlah alert yang berambisi. Ia bermula dari
kecurigaan, bukan pemberitahuan, ia mengharapkan sebagian besar
hipotesis kembali kosong, dan hasil kosong yang baik tetaplah hasil:
ia membatasi apa yang dapat dilihat telemetri, dan ia sering
berakhir dengan menyingkap celah pencatatan — tempat estate buta —
yang merupakan temuan dengan sendirinya. Ketika perburuan berhasil,
produknya bukan hanya penyusup yang ditemukan; melainkan deteksi
baru atau yang diperbaiki, sehingga kejadian berikutnya tiba
sebagai alert alih-alih menunggu firasat pemburu.

Lingkaran umpan balik itu adalah keahlian modern kedua: <mark>rekayasa
deteksi</mark> (detection engineering). Di era IDS, aturan adalah sebaris
teks yang ditulis seseorang dan dimuat konsol. Di lantai modern,
deteksi diperlakukan sebagai perangkat lunak kecil dengan siklus
hidup: diusulkan dari perburuan, laporan, atau insiden; ditulis
berdasarkan telemetri nyata; diuji terhadap sampel yang diketahui
berbahaya dan diketahui jinak sehingga fidelitasnya diukur, bukan
diharapkan; diterapkan dengan pemilik dan tanggal tinjauan; dan
disetel atau dipensiunkan ketika estate berubah. Perekayasa deteksi
biasanya adalah spesialis Tingkat 3, dan pekerjaan mereka menutup
lingkaran yang telah ditelusuri bab ini sejak Snort: kualitas dari
apa yang dinilai Tingkat 1 besok ditentukan oleh keahlian yang
diterapkan pada deteksi hari ini.

> [!IMPORTANT]
> Perburuan dan rekayasa deteksi adalah lingkaran yang sama yang
> dilihat dari dua ujung. Pemburu menemukan apa yang dilewatkan
> deteksi; perekayasa memastikan hal itu tidak pernah dilewatkan
> dengan cara yang sama dua kali. Lantai dengan alert tetapi tanpa
> lingkaran memiliki mesin. Lantai dengan lingkaran memiliki
> keahlian.

## Ke mana arahnya: alert yang lebih sedikit dan lebih baik; deteksi sebagai kode

> **Ide besar:** Arah seluruh kisah ini panjangnya satu kalimat: mesin mengambil dan menyusun, deteksi direkayasa dan diuji seperti perangkat lunak, dan penilaian manusia dihabiskan hanya di tempat penilaian adalah hal yang dibutuhkan kasus.

Busur bab ini membengkok ke satu arah. Para pengawas era mainframe
memiliki perhatian dan hampir tidak memiliki mesin. Era kelelahan
memiliki mesin dan menenggelamkan perhatian. Setiap perkembangan
serius sejak itu — perekaman endpoint, otomasi, peta penyerang,
perburuan, rekayasa deteksi — adalah upaya mendamaikan keduanya:
menghabiskan penilaian manusia yang langka hanya pada kasus-kasus
di mana penilaian adalah hal yang dibutuhkan, dan membuat setiap
alert yang mencapai manusia layak untuk dicapai.

Dua tren menamai masa depan dekat sebagaimana digambarkan bidang
ini sendiri. Yang pertama adalah **alert yang lebih sedikit dan
lebih baik**: deteksi yang direkayasa untuk fidelitas, diperkaya
secara otomatis sebelum terlihat, dikorelasikan sehingga satu
insiden tiba sebagai satu kasus, bukan empat puluh fragmen, dan
diukur berdasarkan catatan disposisinya — seberapa sering ia benar,
di sini, di estate ini — bukan berdasarkan volumenya. Yang kedua
adalah <mark>deteksi sebagai kode</mark> (detection as code): deteksi yang
ditulis, ditinjau, dikendalikan versinya, dan diuji dengan cara
yang sama disiplinnya seperti perangkat lunak, sehingga seluruh
kumpulan deteksi sebuah lantai dapat diperiksa, dibandingkan,
diputar balik, dan diperbaiki sebagai satu tubuh pekerjaan. Di
sekeliling kedua tren itu, bantuan mesin terus menyerap lapisan
mekanis — mengumpulkan, mengorelasikan, menyusun draf — sementara
putusan, eskalasi, dan kalimat jujur "kami tidak dapat memastikan
dari bukti ini" tetap merupakan tanda tangan manusia atas keputusan
manusia.

```mermaid
flowchart LR
    A["Watchers: attention, no machinery"]
    B["Sensors and SIEM: machinery, drowning attention"]
    C["EDR, SOAR, ATT&CK: evidence and aim"]
    D["Engineering era: fewer, better alerts"]
    A --> B
    B --> C
    C --> D
```

Yang membawa kita kembali ke ruangan itu. SOC modern pada pagi yang
biasa lebih tenang daripada legendanya: antrean yang dikerjakan
secara berurutan, alert yang tiba sudah diperkaya, playbook yang
menutup yang terbukti jinak dan menampakkan yang aneh, analis yang
menguji dua cerita terhadap bukti dan menuliskan mana yang
bertahan. Layar-layarnya masih ada. Mereka tidak pernah menjadi
intinya. Intinya adalah pipa keputusan yang keberadaannya dilindungi
ruangan itu — dan Anda dapat menontonnya berjalan, dari ujung ke
ujung, dalam bab yang telah dituju sejarah ini: [penelusuran triase
alert SOC](../security-operations/alert-triage/soc-alert-triage-walkthrough.id.md)
menunjukkan satu pagi di lantai masa kini, dua alert yang dikerjakan
dari klaim hingga disposisi, persis sebagaimana keahlian modern
melakukannya.

> [!TIP]
> Baca penelusuran itu dengan sejarah ini di saku Anda. Setiap langkah
> di dalamnya adalah salah satu penemuan bab ini, yang masih bertugas:
> antrean adalah garis depan model tingkat, pengayaan adalah pekerjaan
> rumah SOAR, keparahan bertumpu pada ATT&CK, dan ketegasan bahwa alert
> adalah klaim, bukan putusan, adalah krisis kelelahan, yang diingat.

## Seluruh kisah dalam satu halaman: tabel era

> **Ide besar:** Setiap era SOC membeli sebuah kemampuan dan membayarnya — baca kedua kolom itu bersama-sama dan Anda memiliki seluruh argumen bab ini.

| Era | Apa yang diperoleh pembela | Apa biayanya |
|---|---|---|
| Operasi mainframe dan NOC (sebelum keamanan) | Pengawasan itu sendiri: sif, lantai, kebiasaan eskalasi | Pengawas mencari kegagalan, bukan adversary |
| CERT/CC, 1988 | Institusi pertama pertahanan: koordinasi lintas organisasi | Koordinasi bukanlah deteksi — pengawasan lokal masih tipis |
| Era IDS, 1990-an (Snort, 1998) | Sensor: pola yang dikenal buruk diawasi pada kecepatan mesin | Alert lahir — dan bersamanya, volume alert |
| SIM → SIEM, ~2005 | Ingatan: semua log di satu tempat, dapat dicari dan dikorelasikan | Volume dalam skala industri; ingatan hanya sebaik umpannya |
| SOC dan tingkat, 2000-an | Pipa keputusan: tingkat, antrean, disposisi, serah terima | Lantai itu mahal; perhatian tetap sumber daya yang langka |
| MSSP, 2000-an dan seterusnya | Pengawasan sebagai layanan: cakupan 24 jam untuk organisasi yang lebih kecil | Konteks menipis di tempat pengawasan dialihdayakan |
| Kelelahan alert, 2010-an | Pelajaran keras: fidelitas lebih penting daripada volume | Kejenuhan analis; alert nyata terkubur dalam kebisingan |
| EDR, ~2013 | Catatan endpoint sendiri: bukti yang melekat pada alert | Satu agen lagi di seluruh estate untuk diterapkan, diberi makan, dan dipercaya |
| SOAR, pertengahan 2010-an | Otomasi langkah mekanis: playbook dan pengayaan | Cara cepat untuk bersalah dalam skala besar, jika putusan ikut diotomatiskan |
| MITRE ATT&CK, dimulai 2013 | Peta penyerang: taktik, teknik, dan kosakata bersama | Peta bukanlah bukti — ia menempatkan kasus, bukan memutuskannya |
| Perburuan dan rekayasa deteksi, 2010-an dan seterusnya | Lingkaran: pencarian proaktif yang memberi makan deteksi yang direkayasa dan diuji | Keahlian ini membutuhkan orang senior yang langka dan pengukuran yang jujur |

## Sumber & referensi

> **Ide besar:** Setiap klaim bertanggal dalam bab ini dapat diperiksa — penciptaan istilah ditandai sebagai atribusi, dan sejarah vendor ditandai sebagai sumber vendor.

- Carnegie Mellon University, Software Engineering Institute —
  *sejarah dan misi CERT/CC*: pendirian CERT/CC pada 1988, setelah
  worm Morris, sebagai pusat koordinasi pertama pertahanan:
  https://www.sei.cmu.edu/about/divisions/cert-division/
- MITRE — *sejarah dan desain MITRE ATT&CK®*: awal mula ATT&CK pada
  2013 dan rilis publiknya, dari pemelihara kerangka kerja itu
  sendiri: https://attack.mitre.org/
- Dorothy E. Denning, "An Intrusion-Detection Model," *IEEE
  Transactions on Software Engineering*, 1987 — model pendiri
  penelitian deteksi intrusi.
- Snort — *sejarah dan dokumentasi proyek* (sumber vendor dan
  proyek, ditandai sebagai demikian): rilis Snort pada 1998 oleh
  Martin Roesch dan desain berbasis aturannya: https://www.snort.org/
- Gartner — istilah "SIEM," "ETDR/EDR," dan "SOAR" *umumnya
  diatribusikan* kepada analis dan publikasi Gartner (SIEM kepada
  Mark Nicolett dan Amrit Williams, ~2005; ETDR kepada Anton
  Chuvakin, ~2013; SOAR sebagai istilah kategori dari pertengahan
  2010-an). Penelitian Gartner sendiri berada di balik dinding
  berbayar; atribusi-atribusi ini dilaporkan di sini sebagai
  atribusi, bukan sebagai penciptaan istilah yang terverifikasi
  secara independen.
- NIST SP 800-61, *Computer Security Incident Handling Guide* —
  bingkai penanganan insiden yang menjadi tujuan eskalasi SOC:
  https://csrc.nist.gov/pubs/sp/800/61/r2/upd1
- Muse-Red, skill *SOC Alert Triage & Escalation* — kosakata modern
  bab ini (alert, fidelitas, disposisi, eskalasi) dalam bentuk
  operasionalnya: `Arsenal/security-operations/soc-alert-triage/SKILL.md`
- Muse-Red, skill *SIEM & Log Analysis* — keahlian masa kini dalam
  menanyai ingatan SIEM:
  `Arsenal/security-operations/siem-log-analysis/SKILL.md`

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
