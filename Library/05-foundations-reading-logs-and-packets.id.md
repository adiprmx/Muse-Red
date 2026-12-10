# Membaca Log dan Paket: Dua Bahan Mentah Bidang Ini

*Anda di sini: Library (batang) — kembali ke [pintu depan Library](README.id.md)*
**Tingkat:** <kbd>Mulai dari sini</kbd> — ditulis untuk pembaca tanpa latar belakang keamanan sama sekali.

```mermaid
flowchart LR
    A["Library"]
    B["Batang: bab-bab pembuka"]
    C["Bab 05: Membaca Log dan Paket"]
    A --> B
    B --> C
```

Hampir semua hal yang benar-benar *diketahui* seorang praktisi keamanan — berbeda dengan yang diduga, ditebak, atau diulang dari sebuah judul berita — tiba melalui dua bahan mentah. Yang pertama adalah **log**: buku harian yang ditulis mesin tentang dirinya sendiri, baris demi baris, saat peristiwa terjadi. Yang kedua adalah **paket**: lalu lintas sebenarnya di kawat, ditangkap dan dibaca kembali, bungkusan demi bungkusan. Peringatan, dasbor, linimasa, laporan insiden, bukti di ruang sidang — semuanya adalah masakan jadi. Log dan paket adalah bahan-bahannya, dan bab ini mengajarkanmu membaca bahan-bahannya dalam keadaan mentah.

Keterampilan itu lebih mendasar daripada kedengarannya. Setiap cabang Library ini berikutnya mengasumsikan kamu bisa membuka sebuah berkas log dan mengikutinya, dan bisa melihat sebuah tangkapan paket dan menyatakan apa yang sebenarnya melintasi kawat. Alat akan berubah sepanjang kariermu; vendor akan mengganti nama semuanya dua kali. Kedua bahan mentah itu tidak berubah. Baris log yang ditulis pada 2005 dan baris log yang ditulis pagi ini mematuhi anatomi yang sama, dan paket yang ditangkap hari ini dibangun dari bagian-bagian yang sama seperti paket-paket yang digambarkan bab 02. Pelajari cara membaca kedua hal ini perlahan dan jujur, dan sisa bidang ini menjadi soal kosakata.

**Sebelum mulai:** Bab 01, [Cara Kerja Web](01-foundations-how-the-web-works.id.md), untuk permintaan dan respons yang dicatat log web; bab 02, [Jaringan, Sistem, dan Identitas](02-foundations-networks-systems-and-identity.id.md), untuk paket, port, dan buku harian mesin yang diperkenalkannya; dan bab 03, [Bagaimana Pekerjaan Keamanan Dibingkai](03-foundations-how-security-work-is-framed.id.md), untuk bingkai izin yang diterapkan gerbang di bawah. Tidak ada hal lain yang diasumsikan. Setiap perintah di bab ini ditunjukkan agar kamu bisa membacanya; menjalankannya hanya pantas dilakukan di mesin dan jaringan milikmu sendiri atau yang kamu diberi wewenang untuk mengerjakannya.

> [!CAUTION]
> **Gerbangnya:** Menangkap lalu lintas atau membaca log milik orang lain hanya sah dan etis di tempat kamu berwenang — mesinmu sendiri, jaringanmu sendiri, atau mandat tertulis yang menyebutkan sistem, data, dan jendela waktunya, persis seperti dibingkai bab 03. Sebuah tangkapan paket bisa memuat kata sandi, pesan, dan kehidupan pribadi orang lain; sebuah berkas log adalah buku harian tentang apa yang dilakukan orang sungguhan dan kapan. Keterampilan tidak menciptakan izin. Jika kamu tidak punya wewenang atas sebuah sistem, log dan lalu lintasnya bukan milikmu untuk dibaca, semudah apa pun keduanya dicapai — dan semua yang diajarkan bab ini ditulis untuk sisi garis yang berwenang.

**Referensi lengkap:** Bab ini adalah fondasi berbahasa sederhananya. Pembahasan setingkat operator untuk tanah yang sama tinggal di dua skill: [`Arsenal/security-operations/siem-log-analysis/SKILL.md`](../Arsenal/security-operations/siem-log-analysis/SKILL.md), yang mengerjakan log dalam skala besar di dalam sebuah SIEM — bahasa kueri, kelancaran sumber log, dan disiplin perburuan — dan [`Arsenal/security-operations/network-security-monitoring/SKILL.md`](../Arsenal/security-operations/network-security-monitoring/SKILL.md), yang mengerjakan sisi jaringannya — penempatan sensor, catatan Zeek dan Suricata, dan pekerjaan paket sebagai jalan terakhir. Di mana bab ini dan skill-skill itu memakai kata yang sama, artinya sama; di mana sebuah skill menambah presisi, skill-lah yang menang.

> [!NOTE]
> **Sekilas:**
> Sebuah <mark>log</mark> adalah buku harian mesin: satu baris berstempel waktu per peristiwa, ditulis oleh program yang mengalaminya.
> Setiap baris log punya anatomi — kapan, dari apa, seberapa serius, dan apa yang terjadi — baik ia ditulis sebagai teks syslog gaya lama maupun sebagai field JSON terstruktur.
> Sebuah <mark>paket</mark> adalah satu bungkusan lalu lintas berlabel; sebuah tangkapan adalah bungkusan-bungkusan itu yang disimpan, agar kawatnya bisa dibaca ulang sesudah kejadian.
> Alatnya sedikit dan tahan lama: `grep` dan `jq` untuk log, `tcpdump` untuk menangkap, Wireshark dan `tshark` untuk membaca tangkapan.
> Waktu adalah jebakan abadi: stempel waktu dari mesin berbeda hanya sepakat setelah zona waktu dan jamnya diperiksa — dan baris log yang hilang adalah fakta yang terlingkup, bukan vonis.

## Dua bahan mentah: buku harian dan kawatnya

> **Ide besar:** Log memberitahumu apa yang *dicatat* mesin; paket memberitahumu apa yang *dibawa* kawat — dan keahliannya adalah tahu saksi mana yang menjawab pertanyaan mana.

Bab 02 memperkenalkan log dalam satu paragraf, sebagai buku harian mesin. Bab ini menaikkan paragraf itu menjadi sebuah disiplin, dan memasangkannya dengan pasangan buku harian itu.

Sebuah **log** ditulis *oleh seorang peserta*. Layanan SSH di sebuah server memutuskan apa yang layak dicatat dari sebuah upaya masuk, menulis satu baris tentangnya, dan melanjutkan hidup. Server web menulis satu baris per permintaan yang ditanganinya. Firewall menulis satu baris per koneksi yang dinilainya. Maka log adalah kesaksian: dipertimbangkan, diformat, dan dibatasi oleh apa yang dibangun untuk diperhatikan oleh saksinya. Sebuah program tidak bisa mencatat apa yang tidak pernah diajarkan kepadanya untuk dilihat, dan ia mencatat dalam dialeknya sendiri, mengikuti jamnya sendiri.

Sebuah **tangkapan paket** ditulis oleh seorang *pengamat*. Sebuah sensor — atau mesinmu sendiri, yang menjalankan alat tangkap — menyalin bungkusan-bungkusan yang melintasi satu titik di jaringan, persis seperti saat mereka melintas, tanpa meminta peserta mana pun merangkumnya. Maka paket lebih dekat ke foto daripada ke kesaksian: lebih bodoh, lebih berat, dan lebih sulit dibantah. Tangkapan tidak tahu apa itu "login". Ia tahu byte, alamat, port, dan waktu — dan dari semua itu, *kamulah* yang merekonstruksi loginnya.

Kedua saksi itu saling mengoreksi, dan skill-skill yang diberi makan bab ini dibangun di atas koreksi itu:

- Ketika sebuah log berkata sebuah login berhasil dan tangkapan tidak menunjukkan lalu lintas ke layanan autentikasi, salah satu dari mereka berbohong, rusak, atau sedang melihat mesin yang berbeda — dan mencari tahu yang mana adalah pekerjaannya.
- Ketika sebuah peringatan mengklaim sebuah serangan dan tangkapan menunjukkan polanya cocok satu kali, di dalam lalu lintas yang selain itu biasa saja, cerita peringatan itu menyusut ke ukuran sebenarnya.
- Ketika kedua saksi diam, pertanyaan jujurnya bukanlah "apakah itu terjadi?" melainkan "apakah ada yang berada di posisi untuk melihatnya?" — pokok bahasan bagian isi terakhir bab ini.

```mermaid
flowchart LR
    A["An event happens on a machine"]
    B["The program writes a log line"]
    C["Log file on the machine"]
    D["Logs shipped to a central store"]
    E["Analyst queries and reads"]
    A --> B
    B --> C
    C --> D
    D --> E
```

Pegang gambaran buku harian itu dan satu konsekuensi lagi mengikuti. Sebuah buku harian ditulis *pada saat kejadiannya* — pada waktunya, berurutan, sebelum siapa pun tahu entri mana yang akan penting. Itulah yang membuat log menjadi bukti dan bukan narasi: entri tentang kegagalan login hari Selasa ditulis pada hari Selasa, oleh sebuah program yang tidak punya kepentingan dalam penyelidikan hari Kamis. Itu juga yang membuatnya rapuh dengan cara spesifik yang sudah ditandai bab 02: siapa pun yang mengendalikan mesin bisa menyunting buku hariannya sesudahnya, itulah sebabnya lingkungan yang serius mengirim setiap baris dengan segera ke penyimpanan terpisah yang tidak bisa disentuh akun-akun mesin itu sendiri.

> [!IMPORTANT]
> Perlakukan setiap log yang kamu baca sebagai kesaksian dari seorang saksi dengan posisi yang diketahui, jam yang diketahui, dan titik buta yang diketahui. Pertanyaan pertama tentang log apa pun tidak pernah tentang isinya. Pertanyaannya adalah: *program apa yang menulis ini, di mesin mana, mengawasi apa, dan bagaimana baris-barisnya sampai kepadaku tanpa diubah?*

## Apa itu log: anatomi sebuah baris log

> **Ide besar:** Setiap baris log, dalam dialek apa pun yang pernah diciptakan, menjawab empat pertanyaan yang sama — kapan, dari apa, seberapa serius, dan apa yang terjadi.

Kupas baris log mana pun dari sistem mana pun di bumi sampai ke kerangkanya dan empat tulang yang sama muncul:

1. **Kapan** — sebuah <mark>stempel waktu</mark> (timestamp): tanggal dan waktu peristiwa itu terjadi, sebagaimana dipahami mesin yang menulisnya. Semua hal dalam sebuah penyelidikan diurutkan berdasarkan nilai-nilai ini, itulah sebabnya jebakan-jebakannya mendapat bagiannya sendiri di bawah.
2. **Dari apa** — <mark>sumber</mark>-nya (source): mesin mana, dan biasanya program mana di mesin itu, yang sedang berbicara. Sebuah baris tanpa sumber yang bisa dipercaya adalah rumor.
3. **Seberapa serius** — <mark>tingkat keparahan</mark>-nya (severity): penilaian penulisnya sendiri atas peristiwa itu, dari obrolan rutin sampai darurat. Tingkat keparahan adalah opini yang dicatat pada waktu penulisan, oleh penulis programnya — berguna, dan tidak pernah menjadi pengganti penilaianmu sendiri.
4. **Apa yang terjadi** — <mark>pesan</mark>-nya (message): peristiwanya sendiri, dalam kata-kata atau dalam field — siapa yang masuk, dari mana, apa yang diminta, apa yang ditolak.

Berikut satu peristiwa yang memakai kostum umum tertua, sebuah baris log Linux tradisional:

```text
Mar  4 09:14:05 web-01 sshd[2210]: Failed password for root from 203.0.113.77 port 40244 ssh2
```

Baca baris itu terhadap anatominya:

- **Kapan:** `Mar  4 09:14:05` — 4 Maret, pukul 09:14 lewat 5 detik. Perhatikan apa yang *hilang*: tidak ada tahun, dan tidak ada zona waktu. Simpan pikiran itu; ia akan kembali.
- **Dari apa:** `web-01` adalah mesinnya; `sshd` adalah programnya (layanan SSH dari bab 02 — pintu administrasi, port 22); `2210` adalah ID proses program itu, PID dari bab 02, yang menamai instans layanan yang sedang hidup mana yang menulis baris itu.
- **Seberapa serius:** tidak dinyatakan. Format tradisional membiarkan tingkat keparahan dibawa ke tempat lain (dalam mesin syslog di bawah) atau disimpulkan dari kata-katanya.
- **Apa yang terjadi:** `Failed password for root from 203.0.113.77 port 40244 ssh2` — sebuah upaya login kata sandi untuk akun `root` — akun tuan tanah dari bab 02 — tiba dari alamat `203.0.113.77`, dan ia *gagal*. Port sumber upaya itu sendiri (40244) dan rincian protokolnya (`ssh2`) ikut serta sebagai kekhususan.

Satu baris, dan kamu sudah memegang bentuk kerja sebuah penyelidikan: seorang aktor (sebuah alamat), sebuah tindakan (sebuah upaya kata sandi), sebuah target (akun tuan tanah), sebuah hasil (kegagalan), dan satu momen dalam waktu. Pembacaan log profesional adalah tindakan yang sama ini, diulang dengan kecepatan tinggi, dalam dialek yang bervariasi — dan tidak pernah dalam substansi.

> [!NOTE]
> Bukti-bukti di bab ini adalah bahan ajar yang diciptakan, dibangun agar konsisten secara internal — alamat, pengguna, dan pagi yang sama berulang di seluruh bukti agar kamu bisa berlatih menggabungkannya. Rentang alamat yang dipakai (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`) adalah rentang dokumentasi yang dicadangkan tepat untuk tujuan ini: mereka bukan milik siapa pun, dan tidak ada insiden nyata yang sedang digambarkan.

Dua pelajaran anatomi lagi bersembunyi di baris tunggal itu. Pertama, **sebuah baris log mencatat apa yang diputuskan program sebagai *wujud* peristiwa itu**. `sshd` menulis "Failed password" karena pemeriksaan kata sandinya gagal; jika penyerang yang sama justru mengeksploitasi celah di `sshd` itu sendiri, baris semacam itu mungkin tidak ada sama sekali — saksinya hanya bisa bersaksi dalam kosakatanya sendiri. Kedua, **kekhususan baris itu adalah poros-porosnya**: alamatnya, akunnya, portnya, menitnya. Penyelidikan sebagian besar adalah seni mengambil satu kekhususan dari satu baris dan bertanya kepada setiap log lain yang kamu pegang apakah ia melihat kekhususan yang sama itu. Skill SIEM menyebut ini *pivoting*, dan itu adalah gerakan yang sama baik penyimpanannya adalah berkas di bawah tanganmu maupun indeks berisi semiliar baris.

## Syslog: standar lama, masih ada di mana-mana

> **Ide besar:** Syslog adalah format buku harian bersama yang disepakati dunia Unix — satu baris per peristiwa, dinilai berdasarkan tingkat keparahan, dan distempel dalam format yang bentuk modernnya adalah RFC 5424.

Jauh sebelum siapa pun berkata "observability", mesin-mesin Unix membutuhkan cara bersama agar setiap program di kotak itu bisa menulis entri buku harian ke berkas-berkas bersama. Sistem yang muncul disebut <mark>syslog</mark>, dan ia masih merupakan mesin buku harian bawaan di Linux dan di kebanyakan perangkat jaringan: mesin menjalankan sebuah layanan syslog, program-program menyerahkan baris-baris mereka kepadanya, dan ia mengarsipkan setiap baris — secara tradisional ke berkas seperti `/var/log/auth.log` (login dan penggunaan hak istimewa, pada sistem keluarga Debian), `/var/log/secure` (buku harian yang sama pada sistem keluarga Red Hat), dan `/var/log/syslog` atau `/var/log/messages` (buku harian umumnya).

Buku-buku harian yang akan benar-benar kamu temui pertama kali, berdasarkan keluarga:

| Diary | Where it lives | What it minutes |
|-------|---------------|-----------------|
| Authentication log | `/var/log/auth.log` (Debian family) or `/var/log/secure` (Red Hat family) | Logins, failed logins, `sudo` use — Exhibit A |
| General system log | `/var/log/syslog` or `/var/log/messages` | Services starting, stopping, and complaining |
| Web access log | Commonly `/var/log/nginx/access.log` or `/var/log/apache2/access.log` | One line per request — Exhibit B |
| Web error log | Beside the access log, as `error.log` | What the web server itself found broken |
| Windows event logs | The Security, System, and Application channels, read in Event Viewer | The same three diaries, in Windows dress |

Anatomi yang sama, lemari arsip yang berbeda. Ketika sebuah perburuan pindah ke lingkungan baru, pertanyaan pertamanya selalu *lemari mana, berkas mana, diteruskan ke mana* — tabel kelancaran sumber milik skill SIEM adalah pertanyaan itu yang diajukan pada kedalaman profesional.

Kontribusi syslog yang bertahan lama adalah skala penilaiannya. Setiap pesan membawa sebuah **tingkat keparahan** dari 0 sampai 7, dan skalanya berjalan *terbalik* dibandingkan intuisi: semakin rendah angkanya, semakin buruk beritanya.

| Severity | Name | In plain words |
|----------|------|----------------|
| 0 | Emergency | The system is unusable |
| 1 | Alert | Act now, or it gets worse |
| 2 | Critical | A critical condition |
| 3 | Error | Something failed |
| 4 | Warning | Something is wrong, or about to be |
| 5 | Notice | Normal, but significant — worth a diary entry |
| 6 | Informational | Ordinary operational chatter |
| 7 | Debug | Detail written for the program's own developers |

Di samping tingkat keparahan, setiap pesan membawa sebuah *fasilitas* — keluarga program mana yang sedang berbicara (surat, kernel, autentikasi, dan seterusnya). Kedua angka itu dikemas menjadi satu nilai di kepala sebuah pesan syslog yang dikirimkan, dihitung sebagai fasilitas × 8 + tingkat keparahan. Kamu jarang akan menghitungnya dengan tangan; kamu akan menemuinya sebagai angka dalam kurung sudut yang membuka sebuah baris syslog modern, dan tahu bahwa ia adalah aritmetika — bukan kode yang harus dihafal — sudah cukup.

Bentuk standar modern dari sebuah pesan syslog didefinisikan oleh **RFC 5424**, dan berikut kegagalan login yang sama dari bagian sebelumnya, yang memakainya:

```text
<85>1 2026-03-04T09:14:05.123+07:00 web-01 sshd 2210 ID47 - Failed password for root from 203.0.113.77 port 40244 ssh2
```

Bedah sekali, field demi field, karena satu baris ini mengajarkan seluruh formatnya:

- **`<85>`** — nilai yang dikemas: fasilitas 10 (autentikasi) × 8, ditambah tingkat keparahan 5 (Notice) = 85.
- **`1`** — versi formatnya.
- **`2026-03-04T09:14:05.123+07:00`** — stempel waktunya, kini lengkap: tahun, bulan, hari, waktu sampai milidetik, dan ofset zona waktunya (`+07:00`). Bandingkan baris tradisional di atas, yang tidak punya tahun maupun zona — format modern ada sebagian besar untuk memperbaiki persis hal itu.
- **`web-01`** — mesinnya. **`sshd`** — programnya. **`2210`** — ID prosesnya.
- **`ID47`** — sebuah ID pesan, label untuk *jenis* peristiwanya, bila penulisnya menyediakannya.
- **`-`** — penanda tempat yang berarti "tidak ada data terstruktur yang dilampirkan," sebuah slot yang diisi bagian berikutnya.
- **Pesannya sendiri**, tidak berubah: entri buku harian dalam kata-kata.

> [!NOTE]
> Tahun dan zona waktu yang hilang pada syslog tradisional bukanlah hal sepele. Setiap Januari, para analis menemui baris-baris Desember yang terurut seolah-olah mereka baru; setiap penyelidikan lintas perbatasan menemui dua mesin yang `09:14`-nya berjarak tujuh jam. Ketika kamu membaca berkas berformat tradisional, tahun dan zonanya adalah fakta yang harus kamu sediakan dari konteks — dan tuliskan, karena pembaca berikutnya juga akan membutuhkannya.

## Log terstruktur: ketika buku harian menjadi field

> **Ide besar:** Sebuah log terstruktur menulis empat tulang yang sama sebagai field bernama, sehingga sebuah mesin — bukan hanya seseorang — bisa mencari, mengurutkan, dan menghitungnya dengan andal.

Kelemahan baris tradisional adalah kekuatannya yang dibaca terbalik: pesannya adalah *prosa*, dan prosa adalah untuk manusia. Untuk menemukan setiap kegagalan login dalam sejuta baris, manusia bisa membaca; sebuah program harus menebak di mana nama pengguna duduk di dalam kalimat — dan setiap program menulis kalimatnya secara berbeda, dan sesekali merumuskan ulangnya antar versi. Jawaban modernnya adalah <mark>log terstruktur</mark>: peristiwa yang sama ditulis sebagai <mark>field</mark> bernama, paling umum sebagai satu objek JSON per baris. Berikut kegagalan login kita untuk ketiga kalinya:

```json
{"ts":"2026-03-04T09:14:05.123+07:00","host":"web-01","app":"sshd","level":"notice","user":"root","src_ip":"203.0.113.77","src_port":40244,"msg":"Failed password for root"}
```

Tidak ada hal tentang peristiwanya yang berubah. Semua hal tentang *kegunaannya* berubah:

- Keempat tulangnya kini berlabel: `ts` (kapan), `host` dan `app` (dari apa), `level` (seberapa serius), dan kekhususan-kekhususannya — `user`, `src_ip`, `src_port` — dinaikkan dari dalam sebuah kalimat menjadi field mereka sendiri, dengan `msg` mempertahankan kalimat manusianya sebagai kesopanan.
- Sebuah program kini bisa *menyaring dengan tepat*: setiap baris di mana `user` adalah `root` dan `level` setidaknya sebuah peringatan, dari aplikasi mana pun yang memakai nama field itu — tanpa memparsing kalimat, tanpa menebak.
- Dan sebuah program bisa *menghitung dengan tepat*, yang merupakan titik di mana analisis log berubah dari membaca menjadi mengukur: berapa banyak, per sumber, per jam, per hasil.

Harganya, dan disiplin yang dituntutnya, adalah penamaan. Sebuah nama field adalah kontrak lokal: `src_ip` di satu lingkungan adalah `source.ip` atau `IpAddress` di lingkungan lain, dan peringatan pertama skill SIEM adalah bahwa kueri yang disalin dari tempat lain gagal diam-diam menghadapi nama yang berbeda. Pencatatan terstruktur tidak menghapus dialek; ia membuat dialek menjadi *eksplisit*, ditulis dalam nama field yang bisa kamu periksa alih-alih kalimat yang harus kamu parsing.

> [!WARNING]
> "Terstruktur" menggambarkan wadahnya, bukan kebenarannya. Sebuah baris JSON bisa membawa stempel waktu yang salah, field yang salah label, atau pesan yang disalahpahami penulisnya — dalam JSON yang sangat valid. Format membuat peristiwa *bisa dikueri*; ia tidak pernah membuatnya *benar*. Validasi terhadap saksi kedua — disiplin kedua skill rujukan — berlaku untuk log tercantik persis seperti untuk yang paling berantakan.

Alat kerja untuk log JSON di baris perintah adalah `jq`, sebuah program kecil yang membaca JSON dan menjawab pertanyaan tentangnya. Dua bentuk mencakup kebanyakan perjumpaan pertama. Cetak tiga field dari setiap baris sebuah log JSON, sebagai tabel yang rapi:

```bash
jq -r '[.ts, .level, .msg] | @tsv' app.log
```

Simpan hanya baris-baris yang field `level`-nya berkata `error`:

```bash
jq 'select(.level == "error")' app.log
```

Setiap flag di sana nyata dan memikul beban: `-r` meminta keluaran teks mentah alih-alih string JSON berkuotasi, `@tsv` memformat sebuah array sebagai nilai yang dipisahkan tab, dan `select(...)` adalah saringan milik `jq`. Kamu akan menemui `jq` lagi di skill jaringan, membaca catatan peringatan JSON milik Suricata — satu alat, kedua bahan mentah, yang khas untuk lapisan keahlian ini.

## Bukti A: log autentikasi Linux, dibaca baris demi baris

> **Ide besar:** Sebuah log autentikasi adalah cerita yang diceritakan dalam hasil-hasil — diterima, gagal, dibuka, ditutup — dan ceritanya ada di *urutannya*, bukan di satu baris mana pun.

Teori selesai; berikut sebuah halaman buku harian. Kutipan di bawah berasal dari log autentikasi server rekaan kita `web-01`, pada pagi hari tanggal 4 Maret. Ia adalah jenis halaman yang digambarkan tabel sumber skill SIEM sebagai halaman yang membuktikan aktivitas SSH dan hak istimewa dengan baik. Baca seluruhnya dulu, lalu kita akan menelusurinya.

```text
Mar  4 08:57:12 web-01 sshd[2143]: Accepted publickey for bima from 198.51.100.24 port 51234 ssh2: RSA SHA256:k8Kd2mQpXvR4sT7uVwXyZ1aB3cD5eF6gH7jK9mN0pQ2r
Mar  4 08:57:12 web-01 sshd[2143]: pam_unix(sshd:session): session opened for user bima by (uid=0)
Mar  4 09:02:41 web-01 sudo:    bima : TTY=pts/0 ; PWD=/home/bima ; USER=root ; COMMAND=/usr/bin/systemctl restart nginx
Mar  4 09:02:41 web-01 sudo: pam_unix(sudo:session): session opened for user root by bima(uid=1001)
Mar  4 09:14:03 web-01 sshd[2210]: Invalid user admin from 203.0.113.77 port 40218
Mar  4 09:14:03 web-01 sshd[2210]: pam_unix(sshd:auth): authentication failure; logname= uid=0 euid=0 tty=ssh ruser= rhost=203.0.113.77
Mar  4 09:14:05 web-01 sshd[2210]: Failed password for invalid user admin from 203.0.113.77 port 40218 ssh2
Mar  4 09:14:07 web-01 sshd[2212]: Failed password for root from 203.0.113.77 port 40244 ssh2
Mar  4 09:14:09 web-01 sshd[2214]: Failed password for root from 203.0.113.77 port 40271 ssh2
Mar  4 09:14:11 web-01 sshd[2216]: Failed password for root from 203.0.113.77 port 40298 ssh2
Mar  4 09:14:11 web-01 sshd[2216]: Connection closed by authenticating user root 203.0.113.77 port 40298 [preauth]
```

**Pagi yang sah (baris 1–4).** Pukul 08:57, seorang pengguna bernama `bima` masuk dari `198.51.100.24` — dan perhatikan metodenya: `Accepted publickey`. Tidak ada kata sandi yang ditebak atau diketik; `bima` membuktikan kepemilikan sebuah kunci privat, gagasan passkey dari bab 02 yang memakai pakaian kerja, dan barisnya bahkan mencatat sidik jari kuncinya (string `SHA256:` itu), sehingga seorang penyelidik nantinya bisa bertanya kunci *yang mana*, bukan sekadar akun *yang mana*. Baris berikutnya adalah pembukaan sesinya — entri buku besar yang sedang dibuat, dalam bahasa bab 01. Lima menit kemudian, `bima` memakai `sudo` — kekuasaan tuan tanah pinjaman dari bab 02 — untuk menyalakan ulang layanan web, dan buku hariannya mencatat perintah lengkapnya. Beginilah rupa administrasi yang sehat dalam sebuah log: orang yang bernama, bukti yang kuat, tindakan hak istimewa yang tercatat, setiap langkah bisa diatribusikan.

**Ketukan di pintu (baris 5–11).** Pukul 09:14 sumbernya berubah. Sebuah alamat yang belum pernah dilihat pagi itu — `203.0.113.77` — mencoba nama akun `admin`, yang tidak ada di mesin ini (`Invalid user`), dan mesin autentikasinya menulis barisnya sendiri tentang kegagalan itu sebelum `sshd` menulis baris rangkumannya dua detik kemudian: `Failed password for invalid user admin`. Lalu upaya-upaya itu beralih ke `root` itu sendiri: tiga kegagalan dalam enam detik, masing-masing dari port sumber yang segar (setiap upaya adalah koneksinya sendiri, urutan bungkusannya sendiri), dan kemudian koneksinya tertutup *sebelum autentikasi* — `[preauth]` — klien penyerang menyerah atau pindah.

Sekarang baca kutipan itu sebagai seorang penyelidik, dan perhatikan apa yang dibuktikan dan tidak dibuktikan halaman itu:

- **Ia membuktikan upaya-upaya, dan hasil-hasilnya.** Sembilan baris, satu alamat eksternal, dua akun target, nol keberhasilan. Fakta terpenting di halaman itu adalah sebuah kata yang tidak pernah muncul dari alamat tersebut: `Accepted`. Semua yang dilakukan alamat itu *gagal*.
- **Ia tidak membuktikan siapa.** `203.0.113.77` adalah sebuah pintu, bukan seseorang — peringatan bab 02 tentang alamat berlaku untuk baris log persis seperti untuk paket. Buku harian mencatat upaya-upaya itu tiba *dari mana*, dalam istilah jaringan. Menamai seorang manusia adalah pekerjaan bukti lain.
- **Bentuknya adalah sinyalnya.** Satu kegagalan adalah salah ketik. Semburan kegagalan, terhadap nama-nama termasuk satu yang tidak ada, pada irama mesin, dari alamat tanpa riwayat keberhasilan — itulah bentuk yang dihitung dan diberi ambang oleh pola kegagalan login skill SIEM. Kamu belum menyebutnya serangan dalam sebuah laporan; kamu menyebutnya *semburan yang layak dilingkupi*: apakah alamat ini muncul di tempat lain, terhadap hal lain, dalam jendela yang sama? Pertanyaan itu adalah sebuah poros, dan bukti berikutnya menjawabnya.

Alat pertama untuk halaman seperti ini adalah yang tertua: `grep`, yang mencetak baris-baris sebuah berkas yang cocok dengan sebuah pola. Hitung kegagalannya sebelum membacanya — pengukuran sebelum narasi:

```bash
grep -c "Failed password" /var/log/auth.log
```

Tunjukkan hanya baris-baris yang melibatkan alamat yang sedang kamu lingkupi:

```bash
grep "203.0.113.77" /var/log/auth.log
```

Dan saksikan sebuah buku harian sedang ditulis, secara langsung, di mesin yang kamu administrasikan:

```bash
tail -f /var/log/auth.log
```

`grep -c` menghitung baris yang cocok; `grep` polos mencetaknya; `tail -f` mengikuti berkasnya saat baris baru tiba. Tiga perintah, tanpa platform, tanpa lisensi — dan di satu host, mereka menjawab porsi yang mengejutkan besar dari pertanyaan pertama yang nyata. SIEM ada untuk hari ketika pertanyaannya merentang ke seribu host sekaligus; keterampilan membacanya sama.

> [!TIP]
> Baca log dalam dua lintasan, selalu: lintasan menghitung dulu (berapa banyak, dari siapa, dalam rentang apa), dan lintasan membaca kedua (baris-baris sebenarnya di balik hitungannya). Hitungan menjagamu tetap jujur tentang skala; baris menjagamu tetap jujur tentang makna. Seorang analis yang membaca lebih dulu akan jatuh cinta pada cerita yang akan dikoreksi oleh hitungan.

## Bukti B: log akses web, dan bentuk sebuah penjajakan

> **Ide besar:** Sebuah log akses web adalah percakapan bab 01, yang dinotulenkan — satu baris per permintaan, dengan vonisnya terlampir — dan sebuah penjajakan terlihat sebagai permintaan yang menanyakan hal-hal yang tidak pernah ditawarkan situs itu.

Server web juga menyimpan buku harian. Kostum standarnya adalah *format log gabungan* (combined log format): satu baris per permintaan, membawa alamat pengunjung, momennya, baris permintaan dari bab 01 yang dikutip utuh, kode status, ukuran jawabannya, halaman yang mengarah ke sini, dan browser yang diklaim pengunjung. Berikut pagi 4 Maret yang sama, dari topi lain `web-01` — ia juga melayani situs toko itu:

```text
192.0.2.44 - - [04/Mar/2026:10:02:11 +0700] "GET / HTTP/1.1" 200 4821 "-" "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
192.0.2.44 - - [04/Mar/2026:10:02:12 +0700] "GET /products/shoes HTTP/1.1" 200 7310 "https://www.example-shop.com/" "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
192.0.2.44 - - [04/Mar/2026:10:02:13 +0700] "GET /images/shoes-red.png HTTP/1.1" 200 81234 "https://www.example-shop.com/products/shoes" "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
203.0.113.77 - - [04/Mar/2026:10:15:31 +0700] "GET /wp-login.php HTTP/1.1" 404 153 "-" "curl/8.5.0"
203.0.113.77 - - [04/Mar/2026:10:15:31 +0700] "GET /.env HTTP/1.1" 404 153 "-" "curl/8.5.0"
203.0.113.77 - - [04/Mar/2026:10:15:32 +0700] "GET /admin HTTP/1.1" 404 153 "-" "curl/8.5.0"
203.0.113.77 - - [04/Mar/2026:10:15:32 +0700] "GET /phpmyadmin/ HTTP/1.1" 404 153 "-" "curl/8.5.0"
```

**Kunjungan normal (baris 1–3).** Seorang pengunjung di `192.0.2.44` meminta halaman depan (`200`, 4.821 byte), mengikutinya ke halaman sepatu — perhatikan field *referer* yang menamai halaman depan sebagai asal kedatangan mereka, persis header yang didefinisikan bab 01 — dan browser kemudian mengambil gambar produk yang dirujuk halaman itu. Tiga permintaan, berjarak satu detik, semuanya berhasil, semuanya untuk hal-hal yang ditautkan situs itu. Ini adalah "sebuah halaman adalah kerumunan" dari bab 01 yang terlihat dalam sebuah buku harian: satu lirikan manusia, tiga baris log, dan urutan yang *masuk akal sebagai seseorang yang sedang menjelajah*.

**Penjajakannya (baris 4–7).** Lalu, satu jam setelah upaya SSH-nya, alamat kita `203.0.113.77` muncul di pintu web. Dalam dua detik ia menanyakan empat hal: halaman login WordPress, sebuah berkas `.env` (berkas tempat situs yang ceroboh menyimpan rahasia, di tempat yang tidak boleh bisa diambil browser mana pun), sebuah path `/admin`, dan pintu depan sebuah alat administrasi basis data. Setiap jawabannya adalah `404` — situs ini tidak punya satu pun dari hal-hal itu. Browser yang diklaim adalah `curl/8.5.0` — alat baris perintah dari bab 01, yang jujur bahwa ia adalah program, bukan seseorang. Dan referer-nya adalah `-`: tidak ada yang mengarah ke sini; permintaan-permintaan ini dibidik, bukan diikuti.

Baca secara komparatif, seperti yang ditekankan Library ini:

- Permintaan pengunjung mengikuti tautan situs itu sendiri; permintaan penjajak mengikuti *daftar periksa kelemahan situs-situs lain*. `/wp-login.php` di situs yang bukan WordPress bukanlah penjelajahan; itu adalah menanyai setiap pintu di jalan apakah ia kebetulan merupakan pintu bermerek tertentu.
- Vonis pengunjung adalah `200`; vonis penjajak seragam `404`. Rentetan yang isinya hanya 404 dari satu sumber itu sendiri adalah entri buku harian tentang niat: situs itu terus berkata "tidak ada hal semacam itu," dan si penanya terus menanyakan hal-hal yang lebih asing.
- Porosnya menggabungkan bukti-buktinya. Alamat yang sama, pagi yang sama: kegagalan kata sandi di pintu SSH pukul 09:14, permintaan daftar periksa di pintu web pukul 10:15. Dua buku harian, yang disimpan dua program berbeda, menguatkan satu cerita — satu aktor eksternal tunggal yang sedang mengerjakan sebuah daftar. *Itulah* momen bahan mentah menjadi temuan, dan ia tidak membutuhkan alat yang lebih eksotis daripada membaca dua berkas dengan satu alamat dalam pikiran.

```diff
- A run of 404 responses means the site is broken
+ A run of 404s from one source, asking for things the site never offered, is the diary recording a probe — the site answered correctly every time
```

> [!IMPORTANT]
> Perhatikan apa yang tidak bisa diberitahukan log akses kepadamu. Ia menotulenkan permintaan yang ditangani *server web*. Ia tidak berkata apa-apa tentang permintaan yang ditolak firewall sebelum tiba, tidak ada apa-apa tentang pintu SSH (buku harian program yang berbeda), dan tidak ada apa-apa tentang apa yang dilakukan pengunjung dengan halaman-halamannya sesudahnya. Setiap kesunyian sebuah log dibatasi oleh pekerjaan penulisnya. Menyatakan batas itu, dalam sebuah laporan, bukanlah kelemahan; itulah perbedaan antara bukti dan cerita rakyat.

## Apa itu paket: catatan milik kawat itu sendiri

> **Ide besar:** Sebuah paket adalah bungkusan berlabel dengan muatan di dalamnya — alamat di bagian luar, sebuah port pada labelnya, dan konten sebenarnya yang dibawa sebagai kargo.

Bab 02 membangun paketnya; bagian ini membongkar satu paket di meja kerja, karena bukti-bukti yang mengikuti membutuhkanmu mampu menunjuk setiap bagiannya. Sebuah <mark>paket</mark> yang melintasi kawat punya tiga lapis pembungkus, masing-masing ditambahkan oleh salah satu kesepakatan bab 02:

1. **Pembungkus jaringan (IP).** Label terluar: alamat sumber dan alamat tujuan — pintu mana yang mengirim bungkusan ini, dan untuk pintu mana ia ditujukan. Ini adalah bagian yang dibaca router, dan bagian yang selalu ditunjukkan sebuah tangkapan.
2. **Pembungkus transport (TCP atau UDP).** Di dalamnya, syarat-syarat pengirimannya: <mark>port</mark> sumber dan tujuan (program mana di setiap ujung), dan — untuk TCP, kurir yang hati-hati — nomor urut dan flag yang menomori bungkusan dan mengelola pembukaan dan penutupan percakapan.
3. **<mark>Muatan</mark>-nya** (payload). Kargonya sendiri: sepotong konten sebenarnya — sebagian pertanyaan DNS, sebagian permintaan HTTP, sebagian halaman yang kembali. Semua yang dimaksud protokol-protokol atas hidup di sini, sebagai byte.

```mermaid
flowchart TD
    A["One packet"]
    B["IP wrapping: source address, destination address"]
    C["Transport wrapping: ports, sequence numbers, flags"]
    D["Payload: a slice of the actual content"]
    A --> B
    B --> C
    C --> D
```

Sebuah **<mark>tangkapan</mark>** (capture) adalah berkas berisi bungkusan-bungkusan semacam itu, disalin saat mereka melintasi satu titik di jaringan, masing-masing distempel dengan momen pengamat melihatnya. Format berkas standarnya disebut <mark>pcap</mark> (packet capture), dan berkas tangkapan adalah hal terdekat yang dimiliki bidang ini dengan perekam penerbangan: ia tidak merangkum, tidak menafsirkan, dan — dalam batas apa yang diizinkan posisi pengamat untuk dilihatnya — tidak lupa. Semua hal dalam dua bukti berikutnya adalah *pembacaan* atas berkas semacam itu: bungkusan yang sama, disajikan oleh alat pada tingkat kebermanfaatan yang berbeda.

Dua batas jujur termasuk di sini, sebelum bukti-bukti membuat tangkapan tampak mahatahu. Pertama, sebuah tangkapan hanya melihat apa yang melintasi *titiknya*: sebuah sensor di jalan keluar kantor tidak melihat apa pun dari dua mesin kantor yang berbicara langsung. Kedua, enkripsi membungkus muatannya, bukan bungkusannya: di bawah TLS, labelnya tetap terbaca — alamat, port, waktu, ukuran — sementara kargonya tersegel, persis seperti dikatakan bab 01. Sebuah tangkapan atas percakapan HTTPS membuktikan percakapan itu terjadi, antara siapa, berapa lama, dan kira-kira berapa banyak yang bergerak. Apa yang *dikatakan* tetap di dalam amplop. Skill pemantauan jaringan membangun seluruh metodenya di atas perbedaan itu: metadata dulu, konten hanya di tempat yang berwenang dan memungkinkan.

## Bukti C: membaca sebuah tangkapan — pertukaran DNS

> **Ide besar:** Sebuah pertukaran DNS di kawat adalah dua bungkusan — sebuah pertanyaan dengan tiket bernomor, dan sebuah jawaban yang membawa nomor yang sama — dan tangkapan membiarkanmu menyaksikan direktori sedang ditanya.

Kembali ke lompatan pertama bab 01. Sebuah ponsel di `192.168.1.23` membutuhkan alamat `www.example-shop.com`; resolver-nya adalah router rumah di `192.168.1.1`. Berikut pertukaran itu sebagaimana dicetak `tcpdump`, alat tangkap yang diperkenalkan sepenuhnya di bagian alat. Perintah yang menghasilkan pembacaan ini adalah:

```bash
tcpdump -r morning.pcap -nn port 53
```

Dan keluarannya:

```text
09:31:04.112233 IP 192.168.1.23.53107 > 192.168.1.1.53: 6699+ A? www.example-shop.com. (38)
09:31:04.124716 IP 192.168.1.1.53 > 192.168.1.23.53107: 6699 1/0/0 A 203.0.113.40 (54)
```

Dua baris — dua paket — dan setiap bagiannya terbaca dengan apa yang kini kamu pegang:

- **Stempel waktunya** memimpin, sampai mikrodetik: pertanyaan berangkat pukul `09:31:04.112233`, jawabannya kembali 12 milidetik kemudian. Tangkapan adalah satu-satunya bahan mentah yang secara rutin berbicara dalam mikrodetik, karena di sebuah kawat, itulah skala tempat peristiwa hidup.
- **Alamatnya membawa portnya yang menyatu**: `192.168.1.23.53107` adalah ponselnya, berbicara dari port sementara yang dipilihnya untuk pertanyaan ini; `192.168.1.1.53` adalah routernya, di port 53 — pintu kebiasaan DNS, dari tabel bab 01. Pada jawabannya, pasangan itu berbalik persis, sebagaimana seharusnya sebuah balasan.
- **`6699` adalah nomor tiketnya** — ID transaksi yang distempelkan penanya pada pertanyaannya agar jawabannya bisa dicocokkan dengannya. Jawabannya membawa `6699` yang sama. (Dalam heksadesimal ini adalah `0x1a2b`; alat-alat tidak sepakat kostum mana yang dipakai untuk menunjukkan angka itu, dan mengenali nilai yang sama dalam keduanya adalah keterampilan membaca yang kecil dan nyata.)
- **`A?`** adalah pertanyaannya dalam singkatan `tcpdump`: "record `A` — alamat IPv4 — untuk nama ini?" Tanda `+` menandai sebuah flag yang dipasang penanya (ia menyambut resolver melakukan pekerjaan kaki direktori bab 01 atas namanya).
- **`1/0/0` pada jawabannya** menghitung isinya: satu record jawaban, tanpa record otoritas, tanpa tambahan — dan jawabannya sendiri: `A 203.0.113.40`, alamat yang sama yang dipakai perjalanan bab 01, tiba kini sebagai fakta yang ditangkap alih-alih narasi.

Kedua paket yang sama, ditanyakan kepada `tshark` — kembar baris perintah Wireshark — dengan saringan yang hanya menyimpan lalu lintas DNS:

```bash
tshark -r morning.pcap -Y "dns"
```

```text
    1 0.000000 192.168.1.23 → 192.168.1.1 DNS 74 Standard query 0x1a2b A www.example-shop.com
    2 0.012483 192.168.1.1 → 192.168.1.23 DNS 90 Standard query response 0x1a2b A www.example-shop.com A 203.0.113.40
```

Bungkusan yang sama, penyajian yang berbeda: nomor bingkai alih-alih waktu jam (waktu yang ditunjukkan adalah *sejak tangkapan dimulai*), tiketnya dalam heksadesimal, panjang paket di kawat (74 dan 90 byte). Tidak ada alat yang merupakan "kebenaran" sementara yang lain adalah rangkuman; keduanya adalah pembacaan atas satu berkas pcap, dan kelancarannya adalah berpindah antar pembacaan tanpa kehilangan bungkusannya.

> [!NOTE]
> Perhatikan apa arti bentuk polos DNS di kawat: pertanyaan dan jawabannya adalah muatan dalam bentuk biasa yang bisa dibaca — siapa pun yang berada di posisi untuk menangkap lalu lintas ini membaca nama apa saja yang dicari rumah tangga ini, yang persis merupakan pengintaian yang diperingatkan bab 01, kini terlihat sebagai bukti konkret alih-alih klaim.

## Bukti D: membaca sebuah tangkapan — pertukaran HTTP

> **Ide besar:** Di bawah bungkusan-bungkusannya, sebuah pertukaran HTTP persis adalah surat bab 01 — tangkapan menunjukkan pembukuan kurir di sekelilingnya, dan kemudian suratnya sendiri.

Ponsel itu sudah punya jawabannya dan kini mengambil halaman sepatu — lewat HTTP polos dalam bukti ini, dengan sengaja, agar kargonya bisa dibaca; versi tersegelnya dibahas di akhir. Pertama, bungkusan-bungkusannya, sebagaimana `tcpdump` mencetak kerangka percakapannya:

```text
09:31:05.201441 IP 192.168.1.23.49210 > 203.0.113.40.80: Flags [S], seq 3811224471, length 0
09:31:05.233102 IP 203.0.113.40.80 > 192.168.1.23.49210: Flags [S.], seq 771234881, ack 3811224472, length 0
09:31:05.233388 IP 192.168.1.23.49210 > 203.0.113.40.80: Flags [.], ack 1, length 0
09:31:05.234010 IP 192.168.1.23.49210 > 203.0.113.40.80: Flags [P.], seq 1:187, ack 1, length 186
09:31:05.268540 IP 203.0.113.40.80 > 192.168.1.23.49210: Flags [P.], seq 1:412, ack 187, length 411
```

Baca pembukuannya dengan kurir bab 02 dalam pikiran:

- **Baris 1–3 adalah handshake-nya** — sapaan formal sebelum data apa pun bergerak. `[S]` adalah bungkusan pembuka ponsel (SYN: "mari berbicara, dan penomoranku mulai dari sini"); `[S.]` adalah balasan server (SYN dan acknowledgement bersama-sama — perhatikan `ack`-nya adalah nomor awal ponsel ditambah satu, tanda terimanya); `[.]` adalah acknowledgement polos ponsel. Tiga bungkusan, tanpa kargo, dan percakapannya ada.
- **Baris 4 membawa permintaannya**: `[P.]` menandai bungkusan yang mendorong data, dan `length 186`-nya adalah 186 byte kargo — surat di bawah. Sejak sini `tcpdump` beralih ke nomor urut relatif (`seq 1:187`), menghitung byte kargo dari awal percakapan, itulah sebabnya angka-angkanya tiba-tiba tampak kecil.
- **Baris 5 membawa jawabannya**: 411 byte kargo dari server, dan `ack 187`-nya menandatangani terima setiap byte permintaan. Permintaan diterima utuh; jawaban sedang dalam perjalanan.

Dan kargonya sendiri, yang bisa dirakit oleh alat pembaca dari bungkusan-bungkusannya menjadi surat sebagaimana ia selalu ada:

```http
GET /products/shoes HTTP/1.1
Host: www.example-shop.com
User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36
Accept: text/html

HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 411

<!doctype html>
<html>…the page itself…</html>
```

Tidak ada hal di sini yang baru — itulah intinya. Baris permintaan, header `Host`, baris kosong, `200`, `Content-Length` yang menghitung byte body-nya (411 — 411 yang sama yang dilaporkan pembukuan bungkusan; para saksinya sepakat): anatomi bab 01, dipulihkan dari kawat oleh orang asing bagi percakapan itu. Ketika sebuah log dan sebuah tangkapan tidak sepakat tentang sebuah pertukaran web, bukti inilah bangku penengahnya: log berkata apa yang *dicatat* server; bungkusan berkata apa yang *melintas*.

Sekarang versi tersegelnya, dengan jujur. Seandainya ini HTTPS, label bungkusan-bungkusannya — alamat, port, waktu, handshake, ukuran — akan terbaca persis seperti di atas, dan kargonya akan menjadi derau bagi siapa pun kecuali kedua ujungnya. Tangkapan akan tetap membuktikan kunjungannya, momennya, dan bobotnya; ia tidak akan menghasilkan suratnya. Analis yang mengklaim lebih dari itu dari tangkapan terenkripsi sedang membaca daun teh, dan Library ini tidak melakukannya.

> [!TIP]
> Latih pembacaan dua tingkat itu sampai menjadi refleks: pertama pembukuannya (siapa, pintu mana, urutan apa, berapa banyak, bagaimana ia berakhir), dan hanya kemudian kargonya (apa yang sebenarnya dikatakan). Kebanyakan pertanyaan nyata — pemindaian, beaconing, eksfiltrasi, bentuk-bentuk dalam skill jaringan — dijawab seluruhnya di tingkat pembukuan, itulah sebabnya metadata hidup lebih lama daripada konten sebagai bukti.

## Alat-alatnya dalam kata-kata sederhana

> **Ide besar:** Empat alat mencakup bahan-bahan mentahnya — `grep` dan `jq` membaca log, `tcpdump` menangkap paket, dan Wireshark beserta kembarnya `tshark` membaca tangkapan — dan setiap bahasa saringan termasuk pada tepat satu momen dalam pekerjaan.

Perangkat untuk bab ini sengaja kecil. Para profesional meraih alat-alat ini setiap hari, bertahun-tahun dalam karier mereka; semua yang lebih mewah dibangun di atasnya.

**`grep`** menemukan baris. Diberi sebuah pola dan sebuah berkas, ia mencetak baris-baris yang cocok. Kamu sudah melihat bentuk penghitungnya (`-c`) dan bentuk polosnya. Satu kebiasaannya yang tak tergantikan: ia juga adalah caramu memeriksa apakah sebuah pola ada sama sekali sebelum membangun argumen di atas ketiadaannya.

**`jq`** menanyai JSON. Diberi sebuah saringan, ia mencetak bagian-bagian dari setiap baris JSON yang cocok — field yang diekstrak, baris yang dipilih, nilai yang dibentuk ulang, seperti di bagian log terstruktur. Di mana log adalah JSON, `jq` adalah apa yang `grep` bagi teks.

**`tcpdump`** menangkap dan membaca paket dari baris perintah. Ia menerima instruksinya dalam bahasa kecil dan ketat miliknya sendiri — *saringan tangkapan* (capture filter) — yang ditulis dari primitif seperti `host`, `net`, `port`, dan `portrange`, digabungkan dengan `and`, `or`, dan `not`. Tangkap lalu lintas DNS sebuah kawat yang hidup dan cetak dengan bisa dibaca:

```bash
tcpdump -i any -nn port 53
```

- **`-i any`** — dengarkan di setiap antarmuka yang dimiliki mesin ini (di mesin dengan satu koneksi jaringan, menamainya langsung, seperti pada `-i eth0`, adalah gagasan yang sama).
- **`-nn`** — cetak angka sebagai angka: jangan menerjemahkan alamat menjadi nama atau port menjadi label layanan. Analis membaca angka mentah, karena sebuah terjemahan adalah klaim mesin lain.
- **`port 53`** — saringan tangkapannya: simpan hanya bungkusan ke atau dari port 53.

Atau simpan bungkusan-bungkusannya untuk dibaca nanti, menuliskannya ke berkas pcap alih-alih ke layar:

```bash
tcpdump -i any -nn -w morning.pcap port 53
```

**`-w`** menulis tangkapan mentahnya ke berkas yang dinamai; membacanya kembali adalah `tcpdump -r morning.pcap` yang kamu lihat di Bukti C. Gerbang dari kepala bab ini berlaku dengan kekuatan penuh terhadap `-w`: sebuah berkas tangkapan adalah lalu lintas orang lain, yang disimpan.

**Wireshark** adalah pembaca grafisnya: bungkusan yang sama, disajikan sebagai daftar yang bisa kamu urutkan, warnai, dan buka — setiap paket bisa dikembangkan menjadi pembungkus-pembungkusnya, field demi field, sampai ke byte-nya. Bahasa penyaringannya adalah *saringan tampilan* (display filter): kaya, berbasis field, dan diterapkan pada tangkapan yang sudah ada — `dns`, `http.request.method == "POST"`, `ip.addr == 203.0.113.77`. Saringan tampilan menyembunyikan dan menampakkan; mereka tidak menghancurkan apa pun.

**`tshark`** adalah mesin Wireshark di baris perintah: saringan tampilan yang sama, diserahkan dengan `-Y`, dan ekstraksi field untuk mengubah tangkapan menjadi tabel:

```bash
tshark -r morning.pcap -Y "http" -T fields -e frame.number -e http.request.method -e http.host -e http.request.uri
```

Itu mencetak satu baris per permintaan HTTP dalam tangkapan: nomor bingkainya, metodenya, host-nya, dan path-nya — buku harian Bukti B, dibangun ulang dari kawat. (`-T fields` memilih keluaran daftar field; setiap `-e` menamai satu field untuk dicetak.)

| Tool | Raw material | Moment | Its filter language |
|------|--------------|--------|---------------------|
| `grep` | Text logs | Reading | A pattern matched against each line |
| `jq` | JSON logs | Reading | Field paths and `select(...)` tests |
| `tcpdump` | Live wire / pcap files | Capturing and first reading | Capture filters (BPF): `host`, `port`, `net`, `and`, `or`, `not` |
| Wireshark | Pcap files | Reading, visually | Display filters: dissector field names |
| `tshark` | Pcap files | Reading, scriptably | The same display filters, via `-Y` |

> [!WARNING]
> Jebakan pemula klasik tinggal di tabel itu: sebuah <mark>filter tangkapan</mark> dan sebuah <mark>filter tampilan</mark> adalah bahasa yang berbeda, yang diucapkan pada momen yang berbeda. Filter tangkapan diterapkan *saat bungkusan tiba* — apa yang ditolaknya hilang selamanya, tidak tercatat. Filter tampilan diterapkan *pada tangkapan yang sudah selesai* — apa yang disembunyikannya berjarak satu ketukan tombol untuk kembali. Tempelkan satu bahasa ke tempat bahasa lainnya dan kamu mendapat entah sebuah kesalahan atau, lebih buruk, hasil kosong yang diam-diam kamu salah kira sebagai bukti. Skill jaringan menyatakan aturan yang sama, karena kesalahan itu bertahan sampai ke pekerjaan profesional dengan keteraturan yang memalukan.

```diff
- Capture filters and display filters are two names for one language
+ Capture filters (BPF) decide what is kept, at capture time; display filters decide what is shown, afterwards — different languages, different moments, and what a capture filter drops can never be recovered
```

```mermaid
flowchart LR
    A["Traffic on the wire"]
    B["Capture filter: what is kept"]
    C["The pcap file: the flight recorder"]
    D["Display filter: what is shown"]
    E["The analyst reads and pivots"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## Satu pagi, tiga saksi: membangun linimasa

> **Ide besar:** Sebuah linimasa adalah bukti-bukti yang diurutkan ulang ke dalam satu bingkai — dan membangunnya sebagian besar adalah pekerjaan penerjemahan, yang dilakukan sebelum penceritaan apa pun.

Kamu kini memegang setiap saksi yang telah diperkenalkan bab ini. Kerahkan mereka bersama, sebagaimana pagi pertama seorang penyelidik bersama mereka benar-benar berjalan. Pertanyaan di atas meja: *apa yang dilakukan alamat eksternal `203.0.113.77` terhadap `web-01` pada 4 Maret, dan dalam urutan apa?*

Bahan mentahnya, yang dikumpulkan:

- Dari **log autentikasi** (Bukti A): sembilan baris antara 09:14:03 dan 09:14:11, waktu lokal server, tanpa zona yang dinyatakan — disediakan dari konteks: server menyimpan waktu Jakarta, `+07:00`.
- Dari **log akses** (Bukti B): empat permintaan antara 10:15:31 dan 10:15:32, dengan zona yang dicetak di setiap baris: `+0700`, zona yang sama tanpa titik dua.
- Dari **tangkapan perbatasan**: bungkusan untuk alamat yang sama di pintu SSH, distempel oleh jam *sensor*, yang menyimpan UTC — upaya-upaya handshake muncul di sana sejak `02:14:03Z`, dan tidak ada bungkusan dari alamat itu yang pernah menyelesaikan sebuah handshake.

Diterjemahkan ke dalam satu bingkai — UTC, bawaan profesionalnya — pagi itu terbaca sebagai satu cerita:

| Time (UTC) | Witness | What it records |
|------------|---------|-----------------|
| 02:14:03 | Auth log + capture | First failed password, for the non-existent user `admin`, from `203.0.113.77` |
| 02:14:07–02:14:11 | Auth log + capture | Three failed passwords for `root`; connection closed before authentication |
| 03:15:31–03:15:32 | Access log | Four checklist requests — `/wp-login.php`, `/.env`, `/admin`, `/phpmyadmin/` — each answered `404` |
| (whole window) | All three | No `Accepted` line; no completed SSH handshake; no `200` for that address |

Tiga sifat tabel kecil ini adalah seluruh metodenya dalam bentuk mini. Pertama, **penerjemahannya datang sebelum ceritanya**: tanpa diterjemahkan, tangkapan tampak menggambarkan insiden berbeda yang lebih awal, dan log akses menggambarkan yang lebih kemudian — tiga pagi alih-alih satu. Kedua, **setiap baris menamai saksinya**, karena entri linimasa tanpa sumber adalah sebuah pernyataan, dan analis berikutnya harus bisa menurunkan kembali setiap baris. Ketiga, **baris terakhir adalah ketiadaan yang terlingkup**, dinyatakan dengan jendela dan saksi-saksinya — pokok bahasan bagian sesudah yang berikutnya, dan perbedaan antara tabel ini dan sebuah rumor.

Perhatikan juga apa yang *tidak* dimuat linimasa itu: login sah `bima` pukul 08:57 lokal (`01:57` UTC) duduk di luar pertanyaan yang diajukan, jadi ia tidak ada di tabel — sebuah linimasa menjawab pertanyaan yang dibingkai, ia tidak menceritakan ulang seluruh buku harian. Dan pembingkaiannya sendiri, mandat yang memberimu hak atas buku-buku harian ini sejak awal, adalah urusan bab 03 dan gerbangnya, yang diselesaikan sebelum baris pertama dibaca.

## Waktu dan zona waktu: jebakan abadi

> **Ide besar:** Setiap stempel waktu adalah klaim yang dibuat oleh jam satu mesin, dalam zona waktu satu mesin — dan dua klaim hanya bisa dibandingkan setelah keduanya diterjemahkan ke bingkai bersama.

Tanyakan kepada para veteran apa yang membakar jam penyelidikan terbanyak sepanjang karier mereka dan jam akan mengungguli malware. Jebakannya punya empat gigi, dan bukti-bukti bab ini dibangun untuk menunjukkan masing-masing:

1. **Potongan yang hilang.** Baris syslog tradisional tidak membawa tahun dan tidak membawa zona waktu. `Mar  4 09:14:05` milik Bukti A lengkap hanya di dalam konteks yang harus disediakan seseorang: tahun mana, 09:14 milik siapa. Stempel waktu RFC 5424 dan `[04/Mar/2026:10:02:11 +0700]` milik log akses adalah perbaikan-perbaikannya — buku harian Bukti B menyatakan zonanya secara gamblang.
2. **Zona berbeda, bacaan jam dinding yang sama.** `web-01` menyimpan waktu lokal di Jakarta (`+07:00`). Sebuah layanan awan yang mencatat dalam <mark>UTC</mark> — zona rujukan dunia, `Z` di akhir stempel waktu seperti `2026-03-04T02:14:05Z` — mencatat *instan yang sama* dengan kegagalan login Bukti A sebagai `02:14:05`. Seorang analis yang mensejajarkan kedua buku harian itu berdasarkan angka tercetaknya menyimpulkan peristiwanya berjarak tujuh jam. Padahal mereka adalah peristiwa yang sama. Setiap linimasa lintas sumber dimulai dengan menerjemahkan setiap stempel waktu ke satu bingkai — para profesional memakai UTC sebagai bawaan — dan menuliskan terjemahannya.
3. **Jam yang melayang.** Sebuah stempel waktu hanya sebaik jam mesinnya. Mesin menjaga jam mereka tetap jujur dengan menyinkronkannya terhadap layanan waktu (protokolnya adalah NTP, yang ditemui di bagian lebih dalam bab 02); sebuah mesin yang sinkronisasinya gagal menulis buku harian yang secara seragam, dengan percaya diri, salah sebesar pelayangannya — setiap baris digeser oleh kebohongan yang sama. Mengorelasikannya terhadap sebuah tangkapan (yang jamnya adalah jam *sensor*) menghasilkan nyaris-cocok di mana-mana: peristiwa yang hampir sejajar, meleset sebesar nilai tetap. Sebuah ofset tetap adalah pengakuan sebuah jam.
4. **Pengurutan di dalam instan.** Dua baris dengan detik yang sama tidaklah serentak dalam pengertian yang berguna apa pun; buku harian berurutan berdasarkan penulisan, tangkapan berurutan berdasarkan mikrodetik. Ketika ceritanya berputar pada *mana yang lebih dulu*, buku harian beresolusi detik tidak bisa menengahi — tangkapan, atau log yang lebih halus, yang harus melakukannya.

Disiplin yang menjaga waktu tetap jujur tidaklah glamor dan bersifat mutlak: catat zona waktu setiap sumber yang kamu kutip; konversikan ke satu bingkai sebelum membandingkan; utamakan sumber yang menyatakan zonanya di dalam baris; perlakukan sumber yang tidak bisa menyatakan zonanya sebagai sumber yang waktunya kira-kira; dan periksa jam sebuah mesin terhadap peristiwa yang diketahui — sebuah *canary*, dalam kata skill-skill rujukan — sebelum membangun linimasa di atasnya. Satu momen lalu lintas yang diketahui, yang ditemukan di log maupun tangkapan pada waktu terjemahan yang cocok, membuktikan bingkai-bingkainya sepakat. Jika canary itu tidak bisa ditemukan, linimasanya yang salah di suatu tempat, bukan canary-nya.

> [!WARNING]
> Stempel waktu paling berbahaya adalah yang masuk akal. Sebuah buku harian yang meleset tujuh jam tidak tampak rusak; ia tampak seperti pagi yang tenang. Linimasa dalam laporan harus menyatakan bingkainya — "semua waktu UTC, dikonversi dari waktu lokal server +07:00" — karena pembaca yang melewati kalimat itu akan membangun ulang ceritamu dalam urutan yang salah dan tidak pernah menyadarinya.

## Ketika tidak ada baris: ketiadaan sebagai bukti

> **Ide besar:** Sebuah baris log yang hilang membuktikan tepat satu hal — bahwa sumber ini, dalam jendela ini, di bawah konfigurasi ini, tidak mencatat apa-apa — dan setiap kata dari kalimat itu adalah syarat yang harus diperiksa sebelum ketiadaannya berarti apa-apa.

Kedua skill rujukan menanam bendera mereka di tanah ini, dan sebuah bab fondasi harus menyatakannya secermat mereka. **Ketiadaan hasil bukanlah bukti ketiadaan.** Sebuah pencarian yang tidak mengembalikan apa-apa punya banyak kemungkinan penulis, dan tidak-terjadinya peristiwa yang menarik hanyalah salah satunya:

- **Sumbernya tidak pernah mengawasi.** Programnya tidak mencatat kelas peristiwa itu sama sekali, atau hanya mencatatnya pada tingkat verbositas yang tidak pernah diaktifkan siapa pun. `sshd` tidak bisa bersaksi tentang permintaan web; sebuah server web yang log aksesnya dinonaktifkan tidak punya apa-apa untuk diberitahukan kepadamu, sesibuk apa pun paginya.
- **Pengawasnya buta untuk sementara.** Disknya penuh dan baris-barisnya terjatuh; pengiriman ke penyimpanan pusat rusak pada hari Selasa dan tidak ada yang menyadarinya sampai Jumat; posisi sensornya tidak pernah melihat lalu lintas segmen itu sama sekali.
- **Retensinya kedaluwarsa.** Log disimpan untuk suatu rentang lalu dihapus, oleh kebijakan dan oleh fisika. Sebuah pertanyaan tentang Maret lalu, yang diajukan ke penyimpanan yang menyimpan sembilan puluh hari, punya jawaban yang diketahui — *tidak diketahui* — dan menyajikan hasil kosongnya sebagai negatif adalah fabrikasi, sejujur apa pun pencarian itu terasa.
- **Kuerinya salah.** Nama field dari dialek yang salah, konversi zona waktu yang diterapkan dua kali, jendela yang digambar mengelilingi pagi yang salah. Disiplin canary ada persis untuk menangkap penulis ini: cari dulu satu peristiwa yang *kamu tahu* ada di datanya. Jika canary-nya hilang, pencariannya yang rusak — titik — dan setiap negatif yang dihasilkannya batal.
- **Jamnya memindahkan peristiwanya.** Baris yang tiba terlambat, yang diindeks di bawah waktu berbeda dari yang dibawanya, duduk tepat di luar tepi jendelanya. Jendela punya tepi; periksa tepinya sebelum menyimpulkan.

Dan satu penulis lagi, yang tergelap: **buku hariannya disunting.** Log lokal sebuah mesin yang dikompromikan adalah dokumen yang bisa ditulis ulang penyerangnya. Inilah sebabnya aturan bab 02 — kirim baris dengan segera ke penyimpanan yang tidak bisa disentuh mesin — adalah aturan bukti dan bukan preferensi rumah tangga, dan mengapa para penyelidik membandingkan buku harian sebuah mesin terhadap saksi-saksi yang tidak bisa dicapainya: tangkapan di perbatasan, salinan penyimpanan pusat, buku harian ujung lain dari percakapan yang sama.

Dinyatakan secara positif, negatif profesional berbunyi seperti ini: *"Salinan penyimpanan pusat atas log autentikasi `web-01`, yang menyimpan 180 hari dan terverifikasi mengalir untuk jendela itu, tidak memuat baris `Accepted` untuk alamat tersebut antara pukul 09:00 dan 11:00 lokal; tangkapan perbatasan untuk jendela yang sama, dikonversi ke bingkai yang sama, juga tidak menunjukkan handshake SSH yang selesai darinya."* Setiap klausanya adalah syarat yang diperiksa. Sebuah negatif yang ditulis seperti itu adalah temuan. Sebuah "kami tidak menemukan apa-apa" yang polos adalah harapan.

> [!IMPORTANT]
> Pelajari bentuk kalimatnya dan tolak semua yang lain: **dicari** *apa*, **di mana**, dalam **jendela mana**, dalam **bingkai waktu mana**, dengan **celah yang diketahui apa saja**. Sebuah klaim ketiadaan yang kehilangan satu dari lima itu belumlah sebuah klaim — ia adalah draf.

## Miskonsepsi yang dipensiunkan bab ini

> **Ide besar:** Sebuah log adalah kesaksian, sebuah tangkapan adalah foto, dan keduanya bukanlah peristiwanya itu sendiri — mengacaukan catatan dengan kenyataan adalah kesalahan akar pemula.

- **"Log adalah apa yang terjadi."** Log adalah apa yang *dicatat* satu program tentang apa yang terjadi, dalam kosakatanya, mengikuti jamnya. Biasanya setia; tidak pernah peristiwanya itu sendiri.
- **"Kalau penting, pasti akan tercatat."** Program mencatat apa yang diajarkan penulisnya kepada mereka untuk diperhatikan. Seluruh kelas peristiwa tidak meninggalkan baris di mana pun sampai seseorang menambahkan instrumentasinya.

```diff
- If it is not in the log, it did not happen
+ Absence proves only that this source, in this window, with this clock and this coverage, recorded nothing — check the source, the retention, and the query before it means more
```

- **"Tingkat keparahan memberitahuku apa yang harus dikhawatirkan."** Tingkat keparahan adalah opini program yang menulis, yang ditetapkan penulisnya, untuk gagasan penulisnya tentang hari yang normal. Sebuah `Notice` tentang akun tuan tanah dari alamat asing mengungguli satu layar penuh `Error` dari printer yang rewel.
- **"Tangkapan menunjukkan semuanya."** Tangkapan menunjukkan semua yang melintasi *titiknya*, dalam bentuk yang dibawa kawat — label selalu, kargo hanya bila tidak tersegel, dan tidak ada apa-apa sama sekali dari segmen yang tidak bisa dilihatnya.
- **"Stempel waktu ya stempel waktu."** Masing-masing adalah klaim satu jam dalam kostum satu zona. Perbandingan tanpa terjemahan adalah fiksi yang berisi angka.
- **"Menghapus log lokal menghapus peristiwanya."** Ia menghapus satu salinan dari kesaksian satu saksi — dan penghapusan itu sendiri, menghadapi salinan penyimpanan pusat yang utuh dan celah yang ditinggalkannya, sering kali merupakan baris paling keras di buku harian itu.

## Bab ini dalam satu halaman

> **Ide besar:** Log adalah kesaksian dan paket adalah foto — baca keduanya terhadap empat pertanyaannya, terjemahkan waktu mereka sebelum membandingkannya, dan lingkupi setiap kesunyian.

- Sebuah **log** adalah buku harian mesin: satu baris berstempel waktu per peristiwa, ditulis pada saat kejadiannya oleh program yang mengalaminya. Sebuah **tangkapan paket** adalah perekam penerbangan kawat: bungkusan yang disalin oleh seorang pengamat, tanpa penafsiran.
- Setiap baris log punya empat tulang: **kapan** (stempel waktu), **dari apa** (host dan program), **seberapa serius** (tingkat keparahan), dan **apa yang terjadi** (pesan atau field).
- **Syslog** adalah sistem buku harian bersama; skala tingkat keparahannya berjalan dari 0 (Emergency) sampai 7 (Debug), *menurun menuju lebih buruk*. Bentuk pesan modernnya adalah **RFC 5424**, yang memperbaiki tahun dan zona waktu yang hilang pada format tradisional.
- **Log terstruktur** menulis peristiwa yang sama sebagai field bernama — biasanya JSON — menukar prosa dengan penyaringan dan penghitungan yang tepat, dengan harga berupa dialek nama field. `jq` membacanya; `grep` membaca teks.
- Sebuah **log autentikasi** menceritakan kisahnya dalam hasil dan urutan: `Accepted` melawan `Failed`, bentuk semburan melawan salah ketik tunggal. Sebuah **log akses web** menotulenkan percakapan bab 01; sebuah penjajakan tampak sebagai permintaan yang dibidik untuk hal-hal yang tidak pernah ditawarkan situs, yang dijawab `404`.
- Sebuah **paket** adalah pembungkus yang mengelilingi kargo: alamat IP di luar, port dan syarat pengiriman di dalam, muatan di dalamnya. Tangkapan membuktikan label, waktu, dan volume selalu — dan konten hanya di tempat ia melintas tanpa segel.
- Alatnya sedikit: `tcpdump` menangkap (filter tangkapan, BPF, diterapkan di kawat), Wireshark dan `tshark` membaca (filter tampilan, diterapkan sesudahnya), dan kedua bahasa itu tidak pernah bisa saling menggantikan.
- **Waktu** adalah jebakan abadi: zona, tahun yang hilang, jam yang melayang. Terjemahkan semuanya ke satu bingkai — UTC sebagai bawaan — dan buktikan bingkainya dengan sebuah canary sebelum membangun linimasa.
- **Ketiadaan** adalah pernyataan yang terlingkup atau bukan apa-apa: sumber, penyimpanan, jendela, bingkai, celah. "Tidak ada di log" tidak pernah berarti "tidak terjadi" sampai kelimanya diperiksa.

## Pertanyaan untuk direnungkan

> **Ide besar:** Jika kamu bisa melingkupi sebuah negatif dan menerjemahkan sebuah stempel waktu tanpa meraih catatan, bahan-bahan mentahnya adalah milikmu untuk dibaca.

- Bukti A menunjukkan sembilan baris tentang `203.0.113.77` dan tanpa `Accepted`. Nyatakan, dalam bentuk lima bagian yang diajarkan bab ini, persis apa yang ditetapkan dan tidak ditetapkan ketiadaan itu — lalu namai dua saksi lain yang akan kamu konsultasikan sebelum menuliskannya dalam laporan.
- Log autentikasi berkata kegagalannya terjadi pukul 09:14; sebuah konsol awan menunjukkan peristiwa yang sama pukul 02:14. Tidak ada yang salah. Jelaskan, dengan kata-kata sederhana, apa yang diklaim setiap jam dan apa yang akan kamu tulis di kepala linimasamu.
- Seorang kolega menangkap lalu lintas dengan filter `port 53` dan kemudian mengeluh tangkapannya tidak memuat lalu lintas web untuk dianalisis. Bahasa momen mana yang mereka salah pahami, dan mengapa tidak ada filter tampilan yang bisa memperbaikinya?
- Di Bukti B, field tunggal mana yang paling murah memisahkan pengunjung dari penjajak — dan apa yang akan kamu katakan dalam laporan tentang mengapa field itu bisa dibohongi, dan mengapa ia tetap layak dicatat?
- Pencarian SIEM-mu untuk login uji yang diketahui tidak mengembalikan apa-apa. Daftarkan penulis-penulis ketiadaan itu, dalam urutan kamu akan memeriksanya, dan katakan pengujian tunggal mana yang mengeliminasi penulis terbanyak sekaligus.
- Log autentikasi lokal sebuah server kosong untuk seluruh 4 Maret, sementara penyimpanan pusat memegang baris-barisnya untuk hari itu. Tuliskan dua penjelasan yang bersaing, dan satu pemeriksaan yang memisahkannya.
- Mengapa bab ini bersikeras tangkapan adalah *foto* dan log adalah *kesaksian* — dan mana dari keduanya yang akan kamu percayai tentang apakah sebuah koneksi terjadi sama sekali? Mana tentang apa yang *diputuskan* server?

## Sumber & referensi

> **Ide besar:** Format-formatnya distandardisasi secara terbuka — RFC 5424 untuk syslog, dokumentasi alatnya sendiri untuk alat-alatnya — dan kedua skill rujukan adalah kelanjutan bab ini pada kedalaman kerja.

- RFC 5424, *The Syslog Protocol* — format pesan syslog modern, nilai tingkat keparahan dan fasilitas, dan bentuk stempel waktu yang dipakai di bab ini: https://www.rfc-editor.org/rfc/rfc5424
- RFC 3164, *The BSD Syslog Protocol* — dokumen historis yang menggambarkan format tradisional yang digantikan standar modern: https://www.rfc-editor.org/rfc/rfc3164
- RFC 5737, *IPv4 Address Blocks Reserved for Documentation* — rentang `192.0.2.0/24`, `198.51.100.0/24`, dan `203.0.113.0/24` tempat bukti-bukti bab ini dibangun: https://www.rfc-editor.org/rfc/rfc5737
- Proyek tcpdump dan libpcap, *halaman man tcpdump* dan rujukan ekspresi pcap-filter — dokumentasi utama untuk filter tangkapan dan setiap flag yang dipakai di bab ini: https://www.tcpdump.org/manpages/tcpdump.1.html dan https://www.tcpdump.org/manpages/pcap-filter.7.html
- Proyek Wireshark, *Wireshark User's Guide* dan rujukan display-filter — dokumentasi utama untuk Wireshark dan `tshark`, flag mereka, dan field saringan mereka: https://www.wireshark.org/docs/wsug_html_chunked/ dan https://www.wireshark.org/docs/dfref/
- Manual `jq` — dokumentasi utama untuk bahasa saringan JSON yang dipakai di bab ini: https://jqlang.org/manual/
- Halaman man Linux untuk `grep`, `tail`, dan `sshd`, dan konvensi `auth.log` / `secure` keluarga Debian dan Red Hat — dokumentasi utama untuk alat teks dan buku harian autentikasi.
- Muse-Red, [`Arsenal/security-operations/siem-log-analysis/SKILL.md`](../Arsenal/security-operations/siem-log-analysis/SKILL.md) — rujukan operator untuk analisis log berbasis kueri yang didasari bab ini.
- Muse-Red, [`Arsenal/security-operations/network-security-monitoring/SKILL.md`](../Arsenal/security-operations/network-security-monitoring/SKILL.md) — rujukan operator untuk Zeek, Suricata, data aliran, dan pekerjaan paket yang didasari bab ini.

Catatan tentang memakai sumber-sumber ini dengan baik: RFC mendefinisikan formatnya; manual alatnya sendiri mendefinisikan flag-nya, dan perintah apa pun di bab ini bisa diperiksa terhadap mereka baris demi baris. Di mana sebuah tulisan blog dan sebuah halaman man tidak sepakat tentang sebuah flag, halaman man-lah yang benar.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
