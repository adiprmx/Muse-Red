# Akses Awal, Dijelaskan: Bagaimana Operasi Dimulai

*Anda di sini: Library ▸ Infrastruktur & Operasi Tim Merah ▸ Akses Awal & Operasi — naik ke [indeks Akses Awal & Operasi](README.id.md) · [cabang Infrastruktur](../README.id.md) · [pintu depan Library](../../README.id.md)*
**Tingkat:** <kbd>Mendalami</kbd> — mengasumsikan fondasi batang (bab Library 01–03); setiap istilah baru tetap dijelaskan saat pertama kali dipakai.

```mermaid
flowchart LR
    A["Library"] --> B["Infrastruktur dan Operasi Tim Merah"]
    B --> C["Akses Awal dan Operasi"]
    C --> D["Akses Awal, Dijelaskan"]
```


Setiap laporan insiden mengandung satu kalimat yang lebih penting daripada
lainnya: kalimat yang mengatakan bagaimana mereka bisa masuk. Sebelum data
yang dicuri, sebelum catatan tebusan, sebelum berminggu-minggu pergerakan
senyap melintasi jaringan, ada satu langkah pertama — satu momen ketika
seseorang yang berada di luar menjadi, dalam cara yang kecil, berada di
dalam. Langkah itu punya nama. Ia disebut <mark>akses awal</mark> (initial
access): penyeberangan pertama garis antara "bukan kami" dan "salah satu
sistem kami baru saja melakukan sesuatu untuk mereka." Bab ini mengajarkan
peta langkah itu — keluarga-keluarga bentuknya, kisah yang diceritakan
setiap keluarga, dan permukaan tempat para pembela mengawasinya.

> [!NOTE]
> **Sekilas:** Akses awal adalah taktik TA0001 dalam peta publik
> MITRE ATT&CK, dan keluarga-keluarganya lebih sedikit dan lebih
> biasa daripada yang disarankan fiksi.
> - Keluarga-keluarganya: phishing, layanan jarak jauh eksternal,
>   akun sah, kompromi rantai pasok, eksploitasi aplikasi yang
>   menghadap publik, hubungan tepercaya — ditambah pintu-pintu
>   yang lebih kecil: perangkat keras, media lepas, dan drive-by.
> - Polanya: kebanyakan langkah pertama adalah kata sandi, phish,
>   atau kotak tepi yang belum ditambal — bukan eksploitasi elite.
> - Pertahanannya: inilah tahap termurah untuk dihentikan, karena
>   semua yang ingin dilakukan penyusup sesudahnya bergantung
>   pada tahap ini.

**Sebelum mulai:** Anda perlu fondasi batang terlebih dahulu —
di atas segalanya [03 · Bagaimana pekerjaan keamanan
dibingkai](../../03-foundations-how-security-work-is-framed.id.md), yang
membahas otorisasi, ruang lingkup, bukti, dan pelaporan: bingkai yang
memisahkan pengujian dari pelanggaran, dan bab yang paling diandalkan bab
ini. Bab 01 dan 02, di folder akar Library yang sama, membahas cara kerja
web dan jaringan serta arti identitas. Untuk sejarah mengapa orang yang
melatih intrusi dan orang yang membela diri darinya adalah profesi
berbeda, bacalah [Bagaimana Profesi-Profesi Itu
Terpisah](../../history/how-the-professions-split.id.md) di sayap sejarah.
Semua yang lebih baru — ATT&CK, taktik, teknik — dijelaskan dengan
kata-kata biasa saat pertama kali dipakai.

> [!CAUTION]
> **Gerbangnya:** Tidak ada apa pun dalam bab ini yang merupakan
> izin. Akses awal terhadap sistem apa pun yang tidak Anda
> miliki ruang lingkup tertulisnya — target bernama, orang
> bernama, tanggal bernama, ditandatangani oleh seseorang yang
> berwenang memberikannya — adalah kejahatan di kebanyakan
> yurisdiksi, entah ada kerusakan atau tidak dan entah Anda
> "bermaksud baik" atau tidak. Bab ini mengajarkan peta dan
> pertahanannya. Begitu Anda ingin melatih bagian mana pun
> darinya, catatan ruang lingkup datang lebih dulu, atau
> pekerjaan itu tidak terjadi.

**Referensi lengkap:** bab ini adalah panduan berjalan; referensi
lengkap dan padat yang menjadi sumbernya — catatan otorisasi secara penuh,
rancangan pengiriman pada tingkat bukti konsep, rantai bukti, dan tabel
pemetaan ATT&CK lengkap — adalah berkas skill:
[Arsenal/infrastructure/offensive-initial-access/SKILL.md](../../../Arsenal/infrastructure/offensive-initial-access/SKILL.md).
Ketika bab ini berjalan di peta, skill itulah tempat rincian operator
berada — di balik gerbang yang sama.

## Pertama, gerbang izin — dengan kata-kata sederhana

> **Ide besar:** Untuk tahap ini lebih dari tahap mana pun,
> ruang lingkup tertulis bukanlah dokumen di sekitar pekerjaan —
> ia adalah perbedaan antara pekerjaan itu dan kejahatan.

Akses awal adalah tahap ketika pengujian keamanan berhenti menjadi sesuatu
yang dilakukan *terhadap mesin* dan mulai menjadi sesuatu yang dilakukan
*di sekitar orang*. Latihan phishing punya penerima. Pengujian meja
bantuan punya seseorang di ujung telepon yang lain. Demonstrasi rantai
pasok menyentuh pemasok yang tidak pernah menandatangani apa pun. Itulah
sebabnya skill di balik bab ini memperlakukan catatan otorisasi —
<mark>catatan ruang lingkup</mark> — sebagai perlindungan utama penugasan,
dan bab ini menempatkannya sebelum segala sesuatu yang lain.

Catatan itu, dengan kata-kata sederhana, menyebutkan:

| Item | What it settles |
|---|---|
| Sponsor | The named person inside the organisation who owns the test |
| Test users | The exact people, or the exact bounded rule, who may be recipients |
| Test targets | The hosts, accounts, and services in scope |
| Permitted vectors | Each family of first step that may be tried, listed explicitly |
| Forbidden vectors | Everything not listed — forbidden by default |
| Pretext rules | Which story themes are allowed, and which are banned outright |
| Time windows | When delivery may happen, and the blackout periods when it may not |
| Stop conditions | The events that halt everything immediately |
| Cleanup duties | Every artefact, account, and rule to remove afterwards |
| Disclosure plan | How and when the people tested are told it was an exercise |

Aturan yang mengikuti catatan itu bukanlah cetakan kecil:

- Izin uji penetrasi umum **tidak** secara otomatis mencakup
pengujian yang melibatkan staf sebagai penerima. Pengujian yang menghadap
staf harus disebutkan namanya, oleh seseorang yang berwenang atas
orang-orang itu, atau ia tidak terjadi.
- Buktinya selalu yang terkecil yang bekerja: artefak
  <mark>bukti konsep</mark> jinak yang melaporkan kembali "kode
berjalan di sini, sebagai pengguna uji ini, pada waktu ini" — dan tidak
melakukan apa pun lagi. Ia tidak memanen kredensial nyata dan tidak
bertahan melampaui jendela pengujian.
- Klik bukanlah kompromi. Terkirim, terlibat, tereksekusi, dan
pijakan yang terbangun adalah tahap-tahap terpisah, dilaporkan terpisah,
karena setiap tahap adalah tempat kontrol bisa saja menghentikan kisah itu
— dan sering memang begitu.
- Jika pesan menjangkau seseorang di luar daftar yang tercatat,
latihan berhenti, sponsor diberi tahu, dan pembersihan datang sebelum
pelaporan. Non-target tidak pernah dapat diterima.

> [!IMPORTANT]
> Perhatikan apa yang dilakukan gerbang itu terhadap bentuk
> pekerjaannya. Sang operator tidak bertanya "apa cara masuk
> yang paling cerdik?" melainkan "keluarga mana dari yang
> diizinkan, terhadap target yang disebutkan namanya, yang
> menjawab pertanyaan sponsor dengan langkah terbukti terkecil?"
> Akses awal, dilakukan secara profesional, adalah masalah
> pengiriman terkendali — bukan kontes kreativitas.

## Langkah pertama melintasi garis

> **Ide besar:** Setiap insiden punya langkah pertama, dan
> langkah itu adalah kategori peristiwa — bukan misteri, dan
> jarang keajaiban keterampilan.

Kupas intrusi terkenal mana pun sampai menit pertamanya dan bentuk yang
sederhana muncul. Sesuatu menyeberang: sebuah pesan dipercaya, sebuah
pintu ditemukan tidak terkunci, sebuah kunci asli dipakai tangan yang
salah, sebuah pengiriman tepercaya membawa sesuatu yang ekstra, sebuah
jendela dipanjat. Hasil penyeberangan itu adalah <mark>pijakan</mark>
(foothold) — kehadiran kecil pertama yang terbukti di dalam: kode yang
berjalan sekali pada satu mesin, sesi yang masuk sebagai satu akun, kepala
jembatan yang darinya semua yang terjadi kemudian dalam insiden menjadi
*mungkin* tetapi belum ada satu pun yang
*selesai*.

Pembedaan itu — mungkin versus selesai — adalah kunci membaca tahap ini
dengan jujur. Akses awal tidak mencuri data, tidak mengenkripsi server,
tidak bergerak menyamping melintasi jaringan. Itu adalah taktik-taktik
berikutnya dengan namanya sendiri, babnya sendiri, dan otorisasinya
sendiri. Akses awal hanyalah pintunya. Tetapi ia adalah pintu yang harus
dilalui semua hal lain, dan itulah sebabnya penyerang maupun pembela
mengorganisasikan begitu banyak pemikiran mereka di sekitarnya.

Peta publik pintu itu adalah <mark>MITRE ATT&CK</mark> — katalog yang
diterbitkan bebas, dikelola oleh MITRE Corporation, yang menyebutkan
taktik dan teknik yang teramati dalam intrusi nyata sehingga perilaku
penyerang, deteksi pembela, dan latihan penguji semua dapat dijelaskan
dalam satu kosakata bersama. Dalam peta itu, akses awal adalah taktik
<mark>TA0001</mark>: taktik pertama dalam matriks Enterprise, duduk
sesudah pengintaian dan pengembangan sumber daya, dan sebelum eksekusi,
persistensi, dan semua yang lebih gelap. Ketika laporan di Library ini
mengatakan "TA0001", maksudnya adalah pokok bab ini: penyeberangan itu
sendiri.

```mermaid
flowchart LR
    A["Pengintaian - mengamati dari luar"]
    B["Pengembangan sumber daya - menyiapkan pengiriman"]
    C["Akses awal - langkah pertama melintasi garis"]
    D["Eksekusi - kode berjalan di dalam"]
    E["Semua sesudahnya - persistensi dan pergerakan"]
    A --> B
    B --> C
    C --> D
    D --> E
```

> [!TIP]
> Bacalah ATT&CK seperti Anda membaca panduan lapangan, bukan
> papan peringkat. ID teknik bukanlah skor dan bukan resep; ia
> adalah nama bersama — "ini adalah bentuk hal yang terjadi" —
> sehingga orang yang mengujinya, orang yang harus mendeteksinya,
> dan orang yang harus memperbaikinya semua menunjuk hewan yang
> sama.

## Membaca peta: keluarga-keluarga TA0001

> **Ide besar:** Seluruh taktik muat dalam satu halaman — daftar
> pendek keluarga, masing-masing dengan bentuk yang dapat dikenali
> dan tempat para pembela mengawasi.

ATT&CK membagi TA0001 menjadi teknik-teknik, dan teknik-teknik itu
berkumpul secara alami menjadi keluarga — kelompok yang berbagi bentuk
dan, yang lebih berguna, berbagi permukaan pertahanan. Sisa bab ini
berjalan melalui keluarga-keluarga itu satu per satu, tetapi inilah
seluruh petanya terlebih dahulu, dalam urutan yang akan diambil bab ini:

| Family | ATT&CK techniques | The shape in one line |
|---|---|---|
| Phishing | T1566 and its sub-techniques | A message persuades a person to open the door |
| External remote services | T1133 | A door built for remote entry is found reachable |
| Valid accounts | T1078 | A real key is used by the wrong hands |
| Supply chain compromise | T1195 and its sub-techniques | The intruder arrives inside something trusted |
| Exploit public-facing application | T1190 | A window on the internet-facing wall is climbed |
| Trusted relationship | T1199 | Someone else's legitimate access is borrowed |
| Drive-by compromise | T1189 | A visit to a web page does the delivery |
| Hardware additions | T1200 | A device is plugged in where it does not belong |
| Removable media | T1091 | A carried object crosses the line physically |

```mermaid
graph TD
    A["Akses awal - TA0001"]
    A --> P["Phishing - pintu diketuk dengan sopan"]
    A --> R["Layanan jarak jauh eksternal - pintu dibiarkan tak terkunci"]
    A --> V["Akun sah - kunci asli di tangan yang salah"]
    A --> S["Rantai pasok - tiba di dalam sesuatu yang tepercaya"]
    A --> X["Eksploitasi menghadap publik - memanjat melalui jendela"]
    A --> T["Hubungan tepercaya - meminjam akses yang sah"]
    A --> M["Pintu-pintu yang lebih kecil - perangkat keras, media, drive-by"]
```

Dua peringatan jujur tentang peta ini sebelum kita berjalan melaluinya.
Pertama, keluarga-keluarga itu tumpang tindih dalam insiden nyata: phish
mencuri kata sandi, kata sandi menjadi masuk akun sah, masuk itu
menjangkau layanan jarak jauh. ATT&CK menyebutkan teknik yang
*menghasilkan pijakan* sebagai akses awalnya; rantai sebelumnya adalah
pengiriman, dan rantai sesudahnya milik taktik berikutnya. Kedua, peta ini
deskriptif, bukan lengkap secara ajaib — ia dibangun dari intrusi yang
teramati, dan tumbuh ketika yang baru diterbitkan.

```diff
- Akses awal berarti peretasan elite
+ Kebanyakan akses awal adalah kata sandi, phish, atau kotak tepi yang belum ditambal
```

## Keluarga satu — phishing: pintu depan yang diketuk dengan sopan

> **Ide besar:** Phishing tidak mendobrak pintu; ia membujuk
> seseorang di dalam untuk membukanya — dan itulah sebabnya ia
> menguji orang, prosedur, dan kontrol surat dalam satu rantai.

<mark>Phishing</mark> adalah keluarga yang sudah separuh dikenal
setiap pembaca: sebuah pesan — surat, obrolan, teks, atau panggilan suara
— yang dibuat untuk membuat seseorang melakukan satu hal yang tidak bisa
dilakukan pengirim dari luar: membuka lampiran, mengikuti tautan,
menyetujui masuk, membacakan kode, mengatur ulang kata sandi. ATT&CK
mengarsipkannya sebagai T1566 dan membaginya menurut muatan dan kanal:
lampiran spearphishing (T1566.001), tautan spearphishing (T1566.002),
spearphishing melalui layanan seperti platform obrolan (T1566.003), dan
suara spearphishing (T1566.004) — panggilan telepon, yang sama seringnya
ditujukan ke meja bantuan seperti ke pengguna biasa.

Kata "spear" (tombak) itu penting. Surat massal dalam legenda — jutaan
umpan identik — adalah bentuk yang paling tidak menarik. Bentuk yang
membuka organisasi nyata bersifat tertuju: ia tahu nama penerima, manajer
mereka, pemasok mereka, dokumen yang sedang mereka tunggu. Pesannya
sendiri mungkin secara teknis biasa saja; yang dieksploitasinya adalah
praktik manusiawi yang biasa, yakni percaya bahwa pesan yang mengetahui
rincian adalah pesan yang diklaimnya.

Ikuti satu kisah pada tingkat yang dipakai bab ini. Seorang petugas
keuangan menerima pesan yang tampak seperti utas pemasok yang sudah mereka
ikuti — subjek yang sama, pengirim yang masuk akal, lampiran bernama
seperti faktur yang mereka tunggu. Tiga hal terpisah kini harus berjalan
salah bagi pengirim, berurutan, sebelum pijakan apa pun ada. Gerbang surat
harus melewatkan pesan itu. Lampiran harus selamat dari sandboxing —
peledakan otomatis berkas mencurigakan di ruang aman — dan mencapai kotak
masuk. Dan petugas itu harus membukanya, dan kontrol endpoint harus
membiarkan apa pun yang dibawanya benar-benar berjalan. Kisah itu dapat
dihentikan pada setiap langkah, dan di estate yang dikelola dengan baik
biasanya memang dihentikan. Phishing bukanlah mantra sihir, ia adalah
rantai — dan rantai dibela mata rantai demi mata rantai.

> [!WARNING]
> Bentuk suara layak mendapat paragrafnya sendiri karena
> targetnya adalah **prosedur**, bukan orang. Analisis insiden
> publik — termasuk intrusi 2023 terhadap organisasi perhotelan
> dan permainan yang secara luas diatribusikan kepada kelompok
> yang dilacak sebagai Scattered Spider — mengulangi satu pola:
> target sebenarnya sang penelepon adalah prosedur atur ulang
> meja bantuan. Jika atur ulang kata sandi atau MFA bisa didapat
> dengan harga terdengar meyakinkan, maka kebijakan kata sandi
> terkuat di dunia adalah hiasan. Kontrol yang mengalahkan
> panggilan itu bersifat prosedural: verifikasi independen —
> panggilan balik ke nomor terdaftar, persetujuan manajer, masa
> tunggu — yang tidak boleh dilewati oleh urgensi sebesar apa pun.

Tempat para pembela mengawasi, untuk keluarga ini: vonis gerbang surat dan
hasil autentikasi di baliknya (SPF, DKIM, dan DMARC — trio standar yang
memungkinkan penerima memeriksa apakah sebuah pesan boleh berbicara atas
nama domain yang diklaimnya); sandbox dan kebijakan tipe lampiran, karena
pohon keluarga format umpan — dokumen makro, citra diska, buku catatan,
berkas pintasan, HTML yang merakit muatannya di peramban — sesungguhnya
adalah sejarah pembela memblokir satu format dan pengirim mengadopsi
format berikutnya; penulisan ulang tautan dan analisis saat-klik di
proksi; dan di atas segalanya jalur pelaporan, karena phish yang
dilaporkan seseorang dalam lima menit adalah deteksi yang tidak perlu
dibuat filter mana pun.

> [!TIP]
> Dalam latihan berwenang, keluarga ini diuji bertahap dan
> dilaporkan bertahap — terkirim, terlibat, tereksekusi — tidak
> pernah diringkas menjadi satu persentase yang menakutkan.
> "Delapan persen mengklik" hampir tidak memberi tahu sponsor apa
> pun. "Gerbang menghentikan keluarga lampiran sepenuhnya;
> keluarga tautan mencapai kotak masuk; halaman masuk simulasi
> mengumpulkan peristiwa pengiriman dari akun uji, dan MFA yang
> tahan phishing menolak pemutaran ulangnya" memberi tahu mereka
> persis mata rantai mana yang bertahan.

## Keluarga dua — layanan jarak jauh eksternal: pintu yang dibiarkan tak terkunci

> **Ide besar:** Sebagian pintu memang dibangun untuk dibuka
> dari internet — kegagalannya bukanlah bahwa mereka ada,
> melainkan bahwa mereka dibiarkan dapat dijangkau, dijaga dengan
> lemah, atau sekadar dilupakan.

Organisasi dengan sengaja menerbitkan jalan masuk: gerbang VPN yang
dilalui staf terhubung, layanan desktop jarak jauh, portal Citrix atau
web, terowongan dukungan pemasok. ATT&CK menyebut penggunaan hal-hal ini
dari luar sebagai <mark>layanan jarak jauh eksternal</mark>, T1133. Tidak
ada apa pun tentang pintunya sendiri yang merupakan bug. Ia adalah pintu —
dirancang, didokumentasikan, dan diperlukan. Kisah akses awal dimulai
ketika pintu itu dapat dijangkau oleh semua orang di internet sementara
dijaga seolah hanya staf yang akan pernah mencobanya: tanpa autentikasi
multi-faktor, kebijakan kata sandi dari dasawarsa lain, atau paparan yang
tidak diingat siapa pun di gedung itu pernah menyetujuinya.

Keluarga inilah tempat <mark>manajemen paparan</mark> membuktikan
nilainya: disiplin yang tidak glamor untuk terus-menerus menginventarisasi
apa yang sebenarnya ditunjukkan organisasi Anda ke internet dan
membandingkannya dengan apa yang Anda maksudkan untuk ditunjukkan. Celah
di antara kedua daftar itulah tempat keluarga ini tinggal. Peralatan tepi
— kotak VPN dan gerbang di perbatasan — layak disebut khusus, karena
mereka menggabungkan jangkauan maksimum dengan visibilitas minimum:
deteksi endpoint tidak berjalan di atasnya, log mereka sering dikumpulkan
terlambat atau tidak pernah, dan cacat pada salah satunya adalah cacat
pada dinding itu sendiri.

Perhatikan kemitraan keluarga ini dengan keluarga berikutnya: layanan
terekspos yang dijaga hanya kata sandi bukanlah pijakan dengan sendirinya
— seseorang tetap harus menghadirkan kredensial yang diterima layanan itu.
Itu biasanya dipasok keluarga tiga.

## Keluarga tiga — akun sah: masuk dengan kunci asli

> **Ide besar:** Langkah pertama yang paling senyap adalah masuk
> yang, dalam setiap hal teknis, benar — akun yang benar, kata
> sandi yang benar, tangan yang salah.

T1078 dalam ATT&CK, <mark>akun sah</mark>, adalah keluarga yang mematahkan
model mental pemula tentang peretasan, karena tidak ada eksploitasi sama
sekali di dalamnya. Sistemnya tidak ditipu. Ia *ditaati*: dihadirkan
kredensial asli, ia melakukan persis apa yang dibangun untuk dilakukannya.
Kegagalannya terjadi lebih awal dan di tempat lain — kata sandi yang
dipakai ulang dari situs yang dibobol, kata sandi yang cukup lemah untuk
jatuh pada penebakan metodis, kredensial yang diserahkan ke halaman
phishing, kata sandi bawaan vendor yang tidak pernah diubah pada perangkat
yang tidak diinventarisasi siapa pun, atur ulang meja bantuan yang
diberikan kepada penelepon yang meyakinkan.

Pada tingkat konsep, bentuk-bentuk penebakan punya nama yang patut
diketahui sebagai kosakata. *Password spraying* adalah kebalikan yang
sabar dari brute force: alih-alih banyak kata sandi terhadap satu akun
(yang memicu penguncian dan alarm), penebak mencoba satu atau dua kata
sandi yang sangat umum terhadap *banyak* akun, tetap di bawah ambang
penguncian setiap akun — bentuk yang dirancang mengitari kontrol pembela
yang paling jelas. Pertahanannya bukanlah penguncian semata melainkan
deteksi yang mengkorelasikan upaya *melintasi* akun, ditambah
<mark>MFA</mark> — autentikasi multi-faktor, bukti kedua
melampaui kata sandi — yang mengubah kata sandi yang benar dari kunci
menjadi sekadar separuh kunci. *Credential stuffing* adalah pemutaran
ulang pasangan nama pengguna dan kata sandi yang dipanen dari kebobolan
lain, dengan taruhan bahwa orang memakai ulang kata sandi; pertahanannya
adalah MFA yang sama, ditambah penyaringan kata sandi baru terhadap daftar
yang diketahui bocor.

> [!IMPORTANT]
> Masalah deteksi keluarga ini adalah bahwa peristiwanya sendiri
> tampak sah — karena, secara mekanis, memang sah. Yang
> mengkhianatinya adalah konteks: masuk dari geografi yang belum
> pernah disentuh akun itu, pada jam ia tidak pernah bekerja,
> pada perangkat yang belum pernah dipakainya, diikuti perilaku
> yang tidak pernah ditunjukkan akun itu. Para pembela menyebut
> bentuk terkuat konteks itu *perjalanan mustahil*: dua kali
> masuk yang terlalu jauh tempatnya dan terlalu dekat waktunya
> untuk mungkin dilakukan keduanya oleh pelancong mana pun.
> Inilah sebabnya log identitas — catatan penyedia identitas atas
> setiap masuk — adalah permata mahkota permukaan deteksi
> keluarga ini, dan mengapa cakupan MFA diukur per akun dan per
> layanan, tidak pernah sebagai rata-rata: estate yang "95 persen
> MFA" telah menyebutkan, dengan tepat, lima persen yang akan
> dipakai penyusup.

```diff
- Masuk yang berhasil berarti orangnya adalah yang dikatakan akun itu
+ Masuk yang berhasil berarti sebuah kredensial dihadirkan — konteks yang memutuskan apakah ia dipercaya
```

## Keluarga empat — rantai pasok dan hubungan tepercaya: tiba di dalam sesuatu yang tepercaya

> **Ide besar:** Pintu yang paling efisien adalah pintu yang
> dibuka organisasi itu sendiri, sesuai jadwal, untuk sesuatu
> yang dipercayainya.

Setiap organisasi menelan sungai pekerjaan orang lain: pembaruan perangkat
lunak, pustaka dan dependensi, alat vendor, layanan terkelola, templat,
pemasang. <mark>Kompromi rantai pasok</mark> — T1195, dengan sub-teknik
untuk dependensi dan untuk rantai pasok perangkat lunak itu sendiri —
adalah keluarga tempat pekerjaan penyusup dilakukan *di hulu*, dan proses
tepercaya korban sendiri yang membawa hasilnya ke dalam: mekanisme
pembaruan memasangnya, sistem build mengompilasinya masuk, administrator
menerapkannya dengan hak istimewa penuh dan hati nurani yang bersih.
Landmark publiknya adalah insiden SolarWinds 2020, ketika pembaruan
perangkat lunak yang dirusak didistribusikan melalui kanal vendor itu
sendiri ke ribuan organisasi — dipelajari di sayap sejarah Library ini
sebagai momen ketika risiko rantai pasok berhenti bersifat teoretis.

Sepupu dekat keluarga ini adalah <mark>hubungan tepercaya</mark>, T1199:
bukan *benda* yang dipercaya organisasi melainkan *pihak* — penyedia
layanan terkelola, vendor dukungan, firma mitra — yang akun dan rute
aksesnya secara sah menjangkau ke dalam. Mengkompromikan penyedia bisa
berarti mewarisi kepercayaan setiap klien padanya sekaligus. Itulah
sebabnya akses penyedia adalah permukaan deteksinya sendiri: akun vendor
yang bersifat tetap alih-alih dibatasi waktu, masuk vendor yang tidak
ditinjau siapa pun, kepercayaan federasi yang dikonfigurasi sekali lalu
dilupakan.

Tempat para pembela mengawasi: penyematan dependensi dan pemeriksaan
asal-usul dalam build — memverifikasi bahwa komponen yang Anda kompilasi
adalah komponen yang diterbitkan penerbitnya; alur kerja penandatanganan
dan persetujuan pada jalur pembaruan; inventaris tentang siapa yang dapat
menjangkau masuk dari luar dan kalender yang mengatakan kapan mereka
boleh; dan pencatatan identitas yang sama seperti keluarga tiga, karena
hubungan tepercaya, pada momen pemakaiannya, *adalah* akun sah dengan
kisah yang luar biasa bagus.

> [!NOTE]
> Dalam pekerjaan berwenang keluarga ini didemonstrasikan hanya
> dengan paket uji, konsumen uji, dan jalur vendor simulasi —
> bukti terkendali bahwa kanal tepercaya *akan* membawa artefak
> itu. Tidak ada yang meracuni umpan nyata untuk membuktikan
> sesuatu; simulasi itulah temuannya, dan laporan mengatakan
> dengan jelas bahwa ia adalah simulasi.

## Keluarga lima — mengeksploitasi aplikasi yang menghadap publik: memanjat melalui jendela

> **Ide besar:** Tidak ada orang yang perlu dibujuk dan tidak
> ada kata sandi yang perlu diketahui — aplikasi itu sendiri,
> yang ditawarkan kepada seluruh internet, mengandung jalan
> masuknya.

Setiap organisasi menerbitkan aplikasi: portal pelanggan, toko, API,
webmail, antarmuka web peralatan tepi itu sendiri.
<mark>Eksploitasi aplikasi yang menghadap publik</mark>, T1190,
adalah keluarga tempat cacat pada salah satu aplikasi itu dipakai langsung
dari luar. Ia adalah keluarga yang diajarkan cabang web Library ini dari
dalam — panduan injeksi di cabang itu mengikuti satu bug dari kecurigaan
pertama sampai perbaikan yang benar, dan panjat-jendela di sini sering
merupakan bug yang sama yang dilihat dari jalan: cacat yang dipelajari
cabang web sebagai kesalahan pengodean, cabang ini temui sebagai jalan
masuk. Jika keluarga-keluarga sebelum ini kebanyakan membujuk orang atau
menghadirkan kunci, yang ini membujuk *program* — dengan masukan yang
dibentuk sedemikian rupa sehingga program itu melakukan sesuatu yang tidak
pernah dimaksudkan penulisnya.

Dua sifat membuat keluarga ini sangat serius. Yang pertama: tidak ada
tindakan pengguna yang diperlukan — tidak ada petugas yang mungkin
melaporkan pesan, tidak ada masuk yang mungkin tampak mustahil. Yang kedua
adalah tempat pijakannya mendarat. Aplikasi yang menghadap publik berjalan
dengan hak istimewa akun layanannya, pada mesin yang duduk — menurut
rancangan — di perbatasan antara internet dan jaringan internal, dipercaya
oleh hal-hal di belakangnya. Permukaan deteksinya cocok: vonis firewall
aplikasi web, log aplikasi itu sendiri, pengawasan keutuhan berkas untuk
artefak web-shell yang secara klasik ditinggalkan keluarga ini, dan di
atas segalanya *latensi penambalan* — pengukuran jujur tentang berapa lama
cacat yang diketahui tetap dapat dijangkau di tepi Anda sesudah
perbaikannya ada. Eksploitasi publik atas cacat tepi sering dimulai dalam
hitungan hari sejak pengungkapan, yang mengubah penambalan dari pekerjaan
rumah tangga menjadi perlombaan yang terukur.

## Pintu-pintu yang lebih kecil: perangkat keras, media, dan drive-by

> **Ide besar:** Tidak setiap penyeberangan berasal dari dunia
> digital — sebagian tiba di dalam saku, dan sebagian tiba di tab
> peramban.

Tiga keluarga melengkapi peta ini. Mereka lebih kecil dalam statistik dan
patut diketahui justru karena pertahanan yang hanya dibangun untuk lima
yang besar tidak akan melihat mereka.

**Penambahan perangkat keras** (T1200) adalah bentuk fisiknya:
perangkat — titik akses liar, implan yang ditanam, kabel yang tampak tak
berdosa dengan muatan di dalamnya — yang dihubungkan ke jaringan internal
dengan tangan. Penyeberangannya fisik, jadi deteksinya pun fisik dan
administratif: kendali akses jaringan yang menanyakan perangkat baru apa
dirinya sebelum memberinya jaringan, log switch dan nirkabel, dan disiplin
memperhatikan perangkat keras yang tidak dibeli siapa pun.

**Replikasi melalui media lepas** (T1091) adalah penyeberangan
yang dibawa: perangkat USB berlabel atau tak berlabel, diska yang
ditemukan di tempat parkir dalam legenda. Estate modern menjawabnya dengan
kendali perangkat — kebijakan yang memutuskan media lepas mana yang boleh
terpasang, dan apa yang boleh berjalan darinya. Dalam latihan berwenang
medianya adalah media uji berlabel, ditempatkan berdasarkan aturan yang
disepakati, dan pengambilan dilaporkan persis sebagai tahap itu dan tidak
lebih.

**Kompromi drive-by** (T1189) adalah penyeberangan yang terjadi
di tab peramban: kunjungan itu sendiri yang mengirim. Bentuk historisnya —
kit eksploitasi yang menyajikan cacat yang cocok dengan sidik jari
peramban — telah memudar ketika peramban mengeras menjadi target bergerak;
bentuk modernnya adalah rekayasa sosial *di dalam* halaman: perintah
pembaruan palsu, langkah verifikasi palsu yang menginstruksikan pengunjung
menempelkan perintah ke dialog untuk "membuktikan mereka manusia." Tidak
ada eksploitasi yang terlibat dalam bentuk kedua itu; halaman membujuk
orangnya menjalankan pengiriman itu sendiri, menjadikannya sepupu phishing
berpakaian halaman web. Kontrol yang mematahkannya: manajemen peramban,
pemindaian unduhan, kendali skrip, dan budaya pelaporan yang sama seperti
keluarga satu.

```mermaid
flowchart TD
    A["Pengiriman menjangkau seseorang atau sebuah sistem"]
    B["Tahap satu - terkirim"]
    C["Tahap dua - terlibat"]
    D["Tahap tiga - tereksekusi atau masuk"]
    E["Tahap empat - pijakan terbangun"]
    F["Kisah berhenti di sini jika kontrol mana pun menyala"]
    A --> B
    B --> C
    C --> D
    D --> E
    B --> F
    C --> F
    D --> F
```

## Seluruh peta dalam satu halaman

> **Ide besar:** Setiap keluarga punya wujud yang dapat dikenali
> dan tempat bernama tempat para pembela mengawasi — pelajari
> pasangan-pasangan itu dan Anda dapat membaca kebanyakan
> laporan insiden yang pernah diterbitkan.

| Family | What it looks like | Where defenders watch |
|---|---|---|
| Phishing | A message carrying an attachment, a link, or a request | Mail gateway, sandbox, proxy, the report button |
| External remote services | Sign-in attempts against the VPN, portal, or remote desktop from outside | Gateway logs, MFA policy, the exposure inventory |
| Valid accounts | A correct sign-in with impossible context | Identity provider logs, impossible-journey alerts |
| Supply chain | A trusted update, package, or template behaving strangely | Build provenance, signing checks, update approval |
| Trusted relationship | A vendor or provider account used at odd hours or in odd ways | Vendor access review, federation logs |
| Public-facing exploit | Strange requests, then stranger files, on an internet-facing app | WAF, application logs, file integrity, patch latency |
| Drive-by | A browser visit that prompts, downloads, or instructs | Proxy, browser policy, download scanning |
| Hardware additions | A new device on the internal network that nobody bought | Network access control, switch and wireless logs |
| Removable media | An unknown device mounted, a file run from it | Endpoint device control, mount and execution logs |

Bacalah tabel itu kolom demi kolom dan pelajaran kedua muncul. Kolom
tengah adalah daftar *kisah*; kolom kanan adalah daftar
*instrumen* — dan tidak ada instrumen tunggal yang mencakup lebih
dari beberapa baris. Tidak ada kotak yang dapat dibeli pembela yang
mengawasi seluruh peta; yang ada hanyalah cakupan, keluarga demi keluarga,
dengan celah yang diketahui dan diakui. Kebanyakan tinjauan pasca-insiden
nyata adalah kisah satu baris yang instrumennya hilang, tidak dipantau,
atau diyakini sebagai pekerjaan orang lain.

## Mengapa para pembela terobsesi pada tahap ini

> **Ide besar:** Akses awal adalah tempat termurah untuk
> menghentikan intrusi, karena setiap tahap berikutnya bergantung
> pada keberhasilannya.

Pertimbangkan ekonominya dari kursi pembela. Sesudah pijakan, pilihan
penyusup berlipat ganda: persistensi, eskalasi, pergerakan menyamping,
pengumpulan, eksfiltrasi — masing-masing dengan tekniknya sendiri,
masing-masing memerlukan deteksinya sendiri, tersebar di setiap mesin di
estate. Sebelum pijakan, ada tepat satu peristiwa untuk dicegah, dan ia
harus melintasi perbatasan yang dapat diinstrumentasi pembela: gerbang
surat, penyedia identitas, tepi, jalur build. Menghentikan kisah pada
tahap satu bukan sekadar lebih rapi; ia jauh lebih murah daripada
menghentikannya pada tahap sembilan, dan ia adalah satu-satunya tahap
tempat satu kontrol tunggal — MFA yang diberlakukan, tepi yang ditambal,
gerbang yang disetel — dapat memensiunkan seluruh kelas insiden sebelum ia
dimulai.

Itulah logika di balik model tahap yang ditekankan skill. Terkirim,
terlibat, tereksekusi, terbangun: empat tahap, dan pembela menang jika
*salah satu* tahap terputus. Penyusup harus menyapu bersih mejanya;
pertahanan memerlukan satu mata rantai. Panduan publik mengatakan hal yang
sama dalam bahasa yang lebih sederhana: advisori CISA tentang vektor akses
awal yang dieksploitasi secara rutin terbaca, tahun demi tahun, seperti
daftar isi bab ini — MFA yang lemah atau hilang, perangkat tepi yang belum
ditambal, layanan jarak jauh yang terekspos, phishing — karena beberapa
langkah pertama yang sama terus membuka banyak organisasi yang sama.

> [!IMPORTANT]
> Obsesi itu punya sisi bayangan yang patut disebutkan: karena
> tahap ini adalah yang termurah untuk dihentikan, tergoda untuk
> melaporkannya sebagai keseluruhan masalah. Bukan. Pertahanan
> yang *hanya* menjaga pintu tidak punya jawaban untuk hari
> ketika pintu dibuka secara sah — oleh sesi yang dicuri, orang
> dalam, kanal tepercaya. Peta dalam bab ini adalah halaman
> pertama pertahanan, bukan satu-satunya; cabang-cabang sesudah
> yang ini ada karena intrusi yang berhasil masuk tetap harus
> ditangkap.

## Permukaan deteksi, keluarga demi keluarga

> **Ide besar:** Deteksi pada tahap ini kebanyakan adalah
> disiplin menyimpan empat jenis catatan — dan benar-benar
> membacanya.

Kumpulkan kolom kanan tabel keluarga dan empat instrumen melakukan
kebanyakan pekerjaan di seluruh peta.

**Gerbang surat dan pesan** melihat keluarga satu tiba. Vonis
mereka — hasil autentikasi, peledakan sandbox, penulisan ulang tautan —
hanya menjadi deteksi jika seseorang meninjau polanya: satu umpan yang
diblokir adalah kebisingan; empat puluh variannya dalam satu pagi adalah
kampanye, dan log gerbang adalah tempat hal itu menjadi terlihat.

**Log identitas dan MFA** melihat keluarga dua dan tiga, dan
momen pemakaian akun tepercaya keluarga empat. Pertanyaan pembela bersifat
konkret: akun dan layanan mana yang masih kekurangan MFA, masuk mana yang
tiba dengan konteks mustahil, atur ulang mana yang diberikan dan atas
bukti apa. Kueri pertahanan nyata terhadap log masuk penyedia identitas,
dalam bentuk KQL yang dipakai peralatan Sentinel dan Defender Microsoft,
tampak seperti ini — memburu persis bentuk akun sah, masuk yang berhasil
yang konteksnya berganti negara:

```kusto
SigninLogs
| where ResultType == 0
| where LocationDetails.countryOrRegion != ""
| summarize SignIns = count(), Accounts = dcount(UserPrincipalName) by LocationDetails.countryOrRegion, AppDisplayName
| order by SignIns desc
```

Kueri itu sengaja biasa. Itulah intinya: kebanyakan deteksi akses awal
bukanlah analitik eksotis, melainkan pertanyaan rutin yang diajukan kepada
log yang lengkap, sesuai jadwal, oleh seseorang yang tahu jawabannya.

**Manajemen paparan** melihat keluarga dua dan separuh keluarga
lima yang dapat dijangkau sebelum siapa pun mengetuk: inventaris
berkelanjutan tentang apa yang sebenarnya ada di internet, dibedakan dari
apa yang seharusnya ada. Setiap entri dalam selisih itu adalah langkah
pertama yang menunggu penyusupnya.

**Pencatatan aplikasi dan tepi** melihat keluarga lima dan
baris-baris perangkat keras: vonis WAF, kesalahan aplikasi yang berubah
bentuk saat diselidiki, peringatan keutuhan berkas pada akar web,
peristiwa pemasangan dan perangkat pada endpoint. Kegagalan yang umum
bukanlah ketiadaan log melainkan ketiadaan pengumpulan — peralatan tepi
yang lognya tidak diteruskan siapa pun adalah tempat persembunyian favorit
keluarga dua dan lima.

> [!WARNING]
> Sebuah pola melintasi keempat instrumen itu: kontrolnya ada,
> dan *pengawasannya* yang tidak. Gerbang yang tidak ditinjau
> siapa pun, MFA yang diterapkan tetapi tidak diberlakukan pada
> protokol lawas, pemindaian paparan yang dijalankan setahun
> sekali, log yang ditulis ke diska pada perangkat itu sendiri.
> Ketika Anda membaca laporan insiden, tanyakan tentang setiap
> kontrol bukan "apakah ia ada?" melainkan "apakah ia diawasi?"
> — perbedaan antara kedua pertanyaan itu adalah kebanyakan isi
> bab ini.

## Bingkai emulasi: melatih langkah pertama

> **Ide besar:** Tim merah melatih tahap ini lebih dulu, dan
> hanya di dalam ruang lingkup tertulis — karena latihan itu
> hanya berguna jika ia sama terbatasnya dengan hal nyata yang
> tidak terbatas.

Mengapa melatih langkah pertama sama sekali? Karena setiap pertahanan
dalam bab ini adalah klaim — "gerbang akan menghentikan itu," "MFA
mencakup layanan itu," "meja tidak akan pernah mengatur ulang atas kata
penelepon" — dan klaim tentang kontrol adalah hipotesis sampai sesuatu
mengujinya. Latihan langkah pertama tim merah adalah eksperimennya:
pengiriman bukti konsep yang terbatas dan disponsori, terhadap pengguna
uji dan target bernama, mengukur tahap mana yang dihentikan kontrol dan
tahap mana yang dilewatkannya. Profesi-profesi itu terpisah, seperti
diceritakan sayap sejarah, justru pada titik ini: orang yang melatih
intrusi untuk mencari nafkah melakukannya berdasarkan kontrak, dengan
sponsor, syarat berhenti, dan kewajiban untuk mengungkapkan dan
membersihkan — dokumen itu bukanlah hiasan pada profesi, ia *adalah*
profesinya.

Latihan itu, pada tingkat bentuk, berjalan dalam urutan yang diresepkan
skill: rancang dan izinkan; bangun infrastruktur penugasan yang dapat
dicatat dan dipensiunkan; bangun artefak bukti konsep terkecil; kirim
dalam gelombang terkendali ke daftar yang tercatat; konfirmasi dan batasi
pijakan apa pun yang dibangun bukti itu — dan berhenti di sana, karena apa
yang datang sesudah pijakan adalah fase berbeda dengan otorisasinya
sendiri; lalu tutup, bersihkan, verifikasi pembersihan, dan ungkapkan
kepada orang yang diuji, berdasarkan aturan tanpa cela yang disepakati
sebelum pengiriman pertama.

```diff
- Latihan membuktikan penguji lebih cerdik daripada staf
+ Latihan membuktikan kontrol mana yang bertahan, mana yang gagal, dan pada tahap apa
```

> [!NOTE]
> Hasil negatif juga adalah temuan. Gelombang yang dihentikan
> dingin oleh gerbang, atur ulang yang ditolak meja, masuk yang
> ditolak MFA — masing-masing adalah bukti bahwa sebuah kontrol
> bekerja, dicatat dengan kepedulian yang sama seperti
> keberhasilan, karena sponsor membayar untuk peta rantai itu dan
> mata rantai yang bertahan adalah bagian dari peta.

## Kesalahan yang membatalkan pembacaan yang baik

> **Ide besar:** Kebanyakan kesalahan tentang tahap ini adalah
> kesalahan tahap — menyebut klik sebagai kebobolan, atau
> pengiriman sebagai kompromi, dan menakut-nakuti atau
> menenangkan orang yang salah.

Pembacaan keliru yang patut ditinggalkan, beberapa di antaranya telah
ditandai bab ini sambil lalu:

- **Menaikkan tahap dalam penceritaan.** Bukaan dilaporkan
sebagai kompromi, klik sebagai kebobolan, pesan terkirim sebagai intrusi.
Setiap tahap dilaporkan sebagaimana adanya, dengan penyebutnya:
tereksekusi dari terkirim, tidak pernah persentase telanjang dari basis
yang tidak dinyatakan.
- **Menyalahkan orang di ujung rantai.** Jalur yang seharusnya
dipatahkan tiga kontrol lebih awal adalah temuan kontrol yang kebetulan
berakhir pada seseorang. Laporan menyebutkan tahap dan celah; individu
disebutkan hanya berdasarkan aturan yang disepakati dengan sponsor
sebelumnya.
- **Mengira simulasi sebagai halnya.** Latihan rantai pasok yang
memakai paket uji membuktikan kanal itu akan membawa paket uji. Laporan
mengatakannya dengan jelas, tanpa meminjam bobot insiden nyata.
- **Menganggap peta sebagai tepi wilayah.** TA0001 adalah peta
yang teramati. Langkah pertama yang tidak cocok dengan baris mana pun
bukanlah mustahil; ia belum diterbitkan. Pembela yang hanya dapat melihat
sembilan baris akan menemui yang kesepuluh sebagai kejutan.
- **Memperlakukan tahap ini sebagai keseluruhan pertahanan.**
Pintu paling penting dan paling pertama — dan estate tetap memerlukan
bab-bab berikutnya, untuk hari ketika pintu dibuka oleh kunci yang
diterbitkan kepada kepercayaan yang salah.

```diff
- Jika kita menghentikan setiap langkah pertama yang diketahui, kita aman
+ Menghentikan langkah pertama adalah pertahanan termurah — dan hanya lapisan pertamanya
```

## Kisah itu, diceritakan ulang dalam satu napas

> **Ide besar:** Setiap insiden punya langkah pertama; pelajari
> sembilan bentuknya dan tempat masing-masing diawasi, dan Anda
> dapat membaca halaman pertama intrusi mana pun yang pernah
> dilaporkan.

> Orang luar menjadi orang dalam melalui salah satu dari daftar
> pendek pintu: pesan yang membujuk, pintu jarak jauh yang
> dibiarkan tak terkunci, kunci asli di tangan yang salah,
> pengiriman tepercaya atau pihak tepercaya, jendela di dinding
> publik, kunjungan, perangkat, diska yang dibawa.

Itulah seluruh petanya. Semua isi bab ini adalah komentar atasnya: gerbang
yang membuat latihannya sah, model tahap yang menjaga penceritaannya
jujur, empat instrumen yang mengawasi penyeberangannya, dan alasan para
pembela mengorganisasikan diri di sekitarnya — karena ia adalah satu momen
tempat satu kontrol yang bekerja mengakhiri seluruh kisah yang
mengikutinya. Cabang-cabang sesudah yang ini dimulai di tempat yang ini
berhenti: dengan pijakan yang terbangun dan pertanyaan yang berubah dari
"bagaimana mereka bisa masuk?" menjadi "apa yang terjadi selanjutnya?"
Belajarlah mengajukan pertanyaan pertama itu dengan tepat — keluarga mana,
tahap mana, kontrol mana, diawasi oleh siapa.

## Sumber & referensi

- MITRE ATT&CK — Tactic TA0001, Initial Access. The public map
this chapter is built on: the technique and sub-technique list (T1566,
T1133, T1078, T1195, T1190, T1199, T1189, T1200, T1091) with
observed-procedure examples and mitigations per technique.
https://attack.mitre.org/tactics/TA0001/
- CISA — Advisory AA22-137A, "Weak Security Controls and
Practices Routinely Exploited for Initial Access" (2022, with partner
agencies). The public advisory whose list of routinely exploited first
steps — missing MFA, unpatched edge systems, exposed services, phishing —
mirrors this chapter's families.
https://www.cisa.gov/news-events/cybersecurity-advisories/aa22-137a
- CISA — Known Exploited Vulnerabilities Catalog. The maintained
list of flaws known to be exploited in the wild, heavily weighted toward
the public-facing and edge systems of family five, with required
remediation dates for US federal agencies.
https://www.cisa.gov/known-exploited-vulnerabilities-catalog

Referensi lengkap untuk semua isi bab ini — catatan otorisasi lengkap,
rancangan pengiriman pada tingkat bukti konsep, rantai bukti dan
pelaporan, catatan pertahanan per tahap, dan tabel pemetaan ATT&CK lengkap
— adalah berkas skill yang ditautkan di atas:
[Arsenal/infrastructure/offensive-initial-access/SKILL.md](../../../Arsenal/infrastructure/offensive-initial-access/SKILL.md).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
