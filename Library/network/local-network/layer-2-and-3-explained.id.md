# Layer 2 dan Layer 3, Dijelaskan: Bagaimana Jaringan Lokal Benar-Benar Bergerak

*Anda di sini: Library ▸ Serangan Jaringan ▸ Jaringan Lokal — naik ke [indeks Jaringan Lokal](README.id.md) · [cabang Network](../README.id.md) · [pintu depan Library](../../README.id.md)*
**Tingkat:** <kbd>Mendalami</kbd> — dibangun langsung di atas bab batang 02; setiap istilah baru tetap dijelaskan saat pertama kali dipakai.

```mermaid
flowchart LR
    A["Library"] --> B["Serangan Jaringan"]
    B --> C["Jaringan Lokal"]
    C --> D["Layer 2 dan Layer 3, Dijelaskan"]
```

Bab batang 02 memperkenalkan jaringan lokal dari nol: LAN adalah
sebuah lingkungan, switch menyortir surat internalnya, router
adalah jalan keluar, dan DHCP memberikan alamat serta petunjuk
arah kepada pendatang baru. Bab ini adalah anak tangga yang
lebih dalam di bawah gambaran itu. Isinya: dua sistem alamat yang dibawa
setiap mesin sekaligus, tabel yang dibangun switch dengan
diam-diam, pertanyaan teriakan yang mengikat kedua sistem itu,
dan dua orang asing penolong yang dipercaya pendatang baru.
Lalu ia berbalik, sebagaimana Library ini selalu berbalik:
setiap mekanisme bekerja karena ia *mempercayai* sesuatu, dan
penyalahgunaan klasik jaringan lokal tidak lain adalah
kepercayaan-kepercayaan itu, yang dijawab dengan tidak jujur.

> [!NOTE]
> **Sekilas:** Jaringan lokal menggerakkan lalu lintas memakai
> dua sistem alamat sekaligus — <mark>alamat MAC</mark>, yang
> terbakar ke dalam perangkat keras, dan <mark>alamat IP</mark>,
> yang disewa dari jaringan — dan sekumpulan kecil protokol
> sopan yang menerjemahkan, menetapkan, dan mencari alamat-alamat
> itu tanpa memeriksa siapa yang menjawab.
> - Alurnya: baca alamat dan rute mesin Anda sendiri, saksikan
>   logika switch dan pertukaran ARP, lalu lintasi sebuah router.
> - Balikannya: asumsi kepercayaan setiap mekanisme, disebutkan —
>   dan penyalahgunaan klasik yang diundang setiap asumsi.
> - Pertahanannya: kontrol switch dan router yang memeriksa
>   klaim yang tidak pernah diperiksa oleh protokol itu sendiri.

**Sebelum mulai:** Anda perlu fondasi batang terlebih dahulu —
[02 · Jaringan, sistem, dan identitas](../../02-foundations-networks-systems-and-identity.id.md),
yang memperkenalkan LAN, switch, router, dan DHCP dari nol, dan
[05 · Membaca log dan paket](../../05-foundations-reading-logs-and-packets.id.md),
yang mengajarkan cara membaca tangkapan paket baris demi baris.
Bab ini mengasumsikan kosakata itu dan masuk satu tingkat di
bawahnya. Anda juga memerlukan jaringan milik Anda — LAN rumah,
atau lab yang Anda bangun — karena paruh kedua bab ini adalah
tentang apa yang dapat dilakukan peserta yang tidak jujur.

> [!CAUTION]
> **Gerbangnya:** Mendengarkan pandangan mesin Anda sendiri atas
> jaringan Anda sendiri adalah belajar. Mengendus lalu lintas
> tetangga, atau memalsukan sebuah alamat, di jaringan yang
> bukan milik Anda adalah penyadapan. Setiap teknik dalam bab
> ini ditulis untuk lab atau jaringan yang Anda miliki, atau
> untuk penugasan yang ruang lingkup tertulisnya menyebutkan
> segmen, VLAN, dan protokol yang disetujui untuk diuji.

**Referensi lengkap:** bab ini adalah panduan berjalan; referensi
lengkap dan padat yang menjadi sumbernya — setiap keluarga
serangan Layer 2 dan Layer 3 secara mendalam — adalah berkas
skill: [Arsenal/network/offensive-network-attacks/SKILL.md](../../../Arsenal/network/offensive-network-attacks/SKILL.md).
Ketika bab ini berjalan di satu jalur, skill memegang seluruh
petanya.

## Pertama, gerbang izin — dengan kata-kata sederhana

> **Ide besar:** Di kabel bersama, jarak antara mengamati dan
> mengganggu adalah satu frame yang dikirim — jadi izinnya
> ditulis sebelum frame apa pun dikirim.

Skill yang didampingi bab ini berbicara blak-blakan tentang
gerbangnya: setiap teknik di cabang jaringan bersifat *aktif*.
Membaca tentang ARP tidak mengubah apa pun; mengirim satu
balasan ARP rekayasa mengubah cache di mesin sungguhan. Jadi
sebelum langkah aktif apa pun, sang operator mencatat pekerjaan
itu secara tertulis:

| Field | What to record |
|---|---|
| Target | Segments, VLAN IDs, subnets, switch and router identifiers in scope |
| Scope | Included sites, labs, ports, and protocols approved for manipulation |
| Exclusions | Segments, VLANs, devices, and protocols explicitly out of scope |
| Permission | Engagement name, authorizer, date window, and rules of engagement reference |
| Position | Physical port, access VLAN, and test host identity used for testing |
| Safety limits | Maximum frame and packet rates, prohibited flooding levels, quiet hours |
| Stop conditions | Loss of connectivity, topology storms, user impact, or device alarms that require pausing |
| Rollback | How poisoned state is flushed: cache expiry, port bounce, table clear by owner |
| Contacts | Network owner and escalation contact for suspected impact |

Aturan yang mengikuti catatan itu, dalam bahasa sehari-hari:
lab dulu, karena satu pengumuman buruk dapat mengganggu seluruh
segmen; satu variabel dalam satu waktu, sehingga efek yang
teramati memiliki satu sebab; laju terendah yang membuktikan
maksudnya — segelintir frame membuktikan cache dapat diracuni,
sedangkan ribuan hanya membuktikan banjir itu mengganggu, yang
adalah perusakan, bukan pengujian; dan pulihkan apa yang Anda
ubah, dengan memverifikasi jaringan kembali ke garis dasarnya.

Satu pembedaan yang perlu ditanamkan sebelum kita mulai, karena
bab ini bergantung padanya. Skill menyebutkan tiga ide yang
harus dipegang penguji sepanjang waktu. <mark>Asumsi
kepercayaan</mark> (trust assumption) adalah keyakinan yang
ditaruh protokol pada pengumuman yang tidak dapat
diverifikasinya. <mark>Keadaan penerusan</mark> (forwarding
state) adalah tabel-tabel yang dapat berubah — cache, daftar
sewa, tabel routing — yang memutuskan ke mana lalu lintas
pergi. Dan <mark>posisi</mark> adalah tempat peserta duduk:
segmen mana, VLAN mana, port switch mana — karena posisi
memutuskan keadaan penerusan mana yang dapat dipengaruhinya.
Setiap penyalahgunaan nanti adalah satu asumsi kepercayaan,
yang ditemui dari satu posisi, yang mengubah satu potong
keadaan penerusan.

## Dua sistem alamat: nama yang terbakar dan alamat yang disewa

> **Ide besar:** Sebuah mesin menjawab dua nama sekaligus — satu
> yang lahir bersamanya dan tidak dapat diubah, dan satu yang
> dipinjamkan lingkungan kepadanya selama ia tinggal.

Berdirilah di lingkungan dari bab 02 dan saksikan satu
pengiriman: laptop Anda mengirim berkas ke printer di ujung
lorong. Sebelum itu dapat terjadi, dua pertanyaan harus
dijawab. *Jalan mana dan rumah mana?* — pertanyaan routing. Dan
kemudian, di dalam jalan itu: *pintu depan mana, tepatnya?*
Jaringan lokal memisahkan kedua pertanyaan itu, memberi
masing-masing sistem alamatnya sendiri, dan menjalankan
keduanya sekaligus.

Sistem pertama bekerja pada apa yang disebut model berlapis
sebagai <mark>layer 2</mark>, lapisan tautan: pengiriman di
dalam satu jaringan lokal. Alamatnya adalah <mark>alamat
MAC</mark> (Media Access Control address): 48 bit, ditulis
sebagai enam pasang digit heksadesimal yang dipisahkan titik
dua, ditetapkan pada perangkat keras jaringan itu sendiri.
Paruh pertamanya mengidentifikasi pabrikan chip —
<mark>OUI</mark>-nya — dan paruh kedua adalah nomor seri
pabrikan itu untuk chip tersebut. Ia adalah, dalam frasa yang
akan terus dipakai bab ini, nama yang terbakar ke dalam
perangkat keras: kartu Wi-Fi laptop membawa alamat MAC yang
sama di setiap kafe dan kantor. (Catatan modernnya: ponsel dan
laptop kini sering *mengacak* MAC yang mereka perkenalkan ke
setiap jaringan Wi-Fi, karena nama permanen adalah alat
pelacak.)

Sistem kedua bekerja pada <mark>layer 3</mark>, lapisan
jaringan: pengiriman *antar* lingkungan. Alamatnya adalah
<mark>alamat IP</mark> — dalam bentuk yang paling sering
ditemui bab ini, alamat IPv4 (RFC 791): 32 bit, ditulis sebagai
empat angka desimal yang dipisahkan titik, seperti
`192.168.10.50`. IPv6 (RFC 8200) adalah ide yang sama pada skala
lebih besar: 128 bit, dalam kelompok heksadesimal. Alamat IP
bukanlah sifat mesin; ia adalah sifat *masa tinggal mesin saat
ini*: jaringan meminjamkannya — biasanya melalui DHCP — dan
mengambilnya kembali ketika mesin pergi atau sewanya berakhir.

Mengapa mempertahankan keduanya? Karena setiap sistem pandai
pada pekerjaan yang justru buruk bagi yang lain. Alamat layer 3
bersifat *terstruktur*: ia mengodekan lingkungan mana tempat
mesin berada, sehingga router — yang tidak mungkin mengetahui
setiap mesin di Bumi — dapat bekerja hanya dari nama jalan.
Alamat layer 2 bersifat *final*: ia menyebutkan potongan
perangkat keras yang persis di jalan ini, sehingga lompatan
terakhir mendarat di pintu fisik.

| | MAC address (layer 2) | IP address (layer 3) |
|---|---|---|
| What it names | One network interface — one piece of hardware | One tenancy — a machine's place in one network, right now |
| Who assigns it | The hardware manufacturer, at the factory | The network the machine joins (usually via DHCP) |
| Scope | One local network — it is never routed beyond it | The whole internet — it is what routers route by |
| Changes when | The hardware changes (or the OS randomizes it per network) | The machine moves networks, or its lease is renewed differently |
| Written as | `8c:85:90:1a:2b:3c` — six hex pairs | `192.168.10.50` — four decimal numbers (IPv4) |
| Analogy | The name burned over the front door | The rented flat's address, valid while you live there |

```diff
- Alamat IP mengidentifikasi mesin itu sendiri, ke mana pun ia pergi
+ Alamat IP disewa dari jaringan tempat mesin berada; alamat MAC-lah yang dibawa perangkat keras ke mana-mana
```

Dua kata kosakata menumpang pada pemisahan ini: satu unit lalu
lintas layer 2 — header Ethernet pembawa alamat MAC, ditambah
muatannya — adalah sebuah <mark>frame</mark>. Satu unit lalu
lintas layer 3 — header IP pembawa alamat IP, ditambah
muatannya — adalah sebuah <mark>paket</mark>. Di kabel
sungguhan keduanya bersarang: setiap paket melintasi jaringan
lokal *di dalam* sebuah frame, seperti surat beralamat lengkap
di tangan tukang pos menuju satu pintu tertentu. Dan inilah
konsekuensi yang melahirkan seluruh cabang ini: ketika paket
melintasi ke lingkungan berikutnya, paket itu bertahan utuh —
IP sumber sama, IP tujuan sama — tetapi ia dibungkus ulang
dalam *frame baru di setiap lompatan*, yang dialamatkan ke MAC
router berikutnya. Siapa pun yang dapat memengaruhi MAC mana
yang ditulis mesin pada frame-nya memengaruhi ke mana lalu
lintasnya pergi secara fisik — tanpa menyentuh suratnya.

## Membaca mesin Anda sendiri: pandangan dari satu meja

> **Ide besar:** Semua yang dijelaskan bab ini sudah terlihat
> dari mesin Anda sendiri, dengan empat perintah yang tidak
> mengubah apa pun.

Temuilah para pemeran contoh terapan — sebuah jaringan lab
kecil yang biasa:

| Host | IP address | MAC address | Role |
|---|---|---|---|
| Your laptop | `192.168.10.50` | `8c:85:90:1a:2b:3c` | The desk you are sitting at |
| The gateway | `192.168.10.1` | `00:1d:7e:0a:10:01` | Router, DHCP server, and DNS forwarder in one box |
| The lab server | `192.168.10.20` | `00:0c:29:7d:3e:55` | A virtual machine on a bigger host |
| The printer | `192.168.10.60` | `b8:27:eb:5d:90:12` | Down the hall, asleep most of the time |

Keempatnya duduk dalam satu subnet, `192.168.10.0/24`. Sekarang
interogasi mesin Anda sendiri dengan alat Linux modern, `ip`:

```bash
ip addr show eth0
```

```text
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP group default qlen 1000
    link/ether 8c:85:90:1a:2b:3c brd ff:ff:ff:ff:ff:ff
    inet 192.168.10.50/24 brd 192.168.10.255 scope global dynamic noprefixroute eth0
       valid_lft 86392sec preferred_lft 86392sec
```

Bacalah ia sebagai dua sistem alamat pada baris yang berdekatan.
Baris `link/ether` adalah layer 2: nama Anda yang terbakar,
`8c:85:90:1a:2b:3c`, di samping `brd ff:ff:ff:ff:ff:ff` —
alamat <mark>broadcast</mark>, satu-satunya MAC yang berarti
*setiap mesin di jaringan lokal ini sekaligus*. Baris `inet`
adalah layer 3: alamat sewaan Anda, `192.168.10.50`, kata
`dynamic` yang mengaku bahwa DHCP meminjamkannya, dan masa
berlaku satu hari yang menghitung mundur.

Perintah kedua menunjukkan <mark>tabel routing</mark> mesin —
petunjuk arah yang dirujuknya untuk setiap paket:

```bash
ip route
```

```text
default via 192.168.10.1 dev eth0 proto dhcp metric 100
192.168.10.0/24 dev eth0 proto kernel scope link src 192.168.10.50 metric 100
```

Dua baris, dan keduanya adalah seluruh keputusan lokal-versus-
asing dari bab 02, yang dituliskan. Baris kedua mengatakan
rentang `192.168.10.0/24` itu *lokal* — dapat dijangkau langsung
di `eth0`. Baris pertama mengatakan semua yang lain — `default`
— pergi melalui `192.168.10.1`, sang <mark>gateway bawaan</mark>
(default gateway). Perhatikan apa yang *tidak* ada di tabel:
alamat MAC mana pun. Tabel routing berpikir murni di layer 3;
penerjemahan ke pintu depan terjadi di tabel berbeda — subjek
bagian ARP.

> [!TIP]
> Jalankan kedua perintah ini di mesin Anda sendiri sebelum
> membaca lebih jauh, dan simpan keluarannya di samping bab ini.
> Setiap cuplikan keluaran berikutnya akan lebih masuk akal
> dibandingkan dengan milik Anda — dan kebiasaan yang dibangun
> adalah fase pertama sang operator dalam skill: catat garis
> dasarnya. Anda tidak dapat mengenali tabel yang abnormal
> hingga Anda tahu persis seperti apa tabel normal Anda.

## Switch: ruang surat gedung

> **Ide besar:** Switch mengirim setiap frame ke satu pintu
> karena ia menyimpan buku catatan — dan buku catatan itu
> ditulis dengan mengamati, bukan dengan memeriksa.

Bab 02 menyebut switch sebagai penyortir surat internal LAN.
Inilah penyortirannya, pada kedalaman kerja. Bayangkan petugas
ruang surat yang tidak pernah diberi daftar penyewa. Pagi
pertama, sebuah surat tiba untuk nama yang tidak dikenalnya,
jadi ia dibawa ke *setiap* pintu di lantai itu — tidak efisien,
dan efektif. Tetapi petugas juga mengamati surat keluar: setiap
surat yang diserahkan penyewa memiliki alamat pengirim, dan
petugas mencatat *nama itu berasal dari pintu itu.* Dalam
sehari buku itu mencakup semua pengirim, dan hampir setiap
surat pergi langsung ke satu pintu. Buku itu tidak pernah
diverifikasi — ia adalah ingatan atas apa yang teramati.

Switch sungguhan adalah petugas itu. Buku catatannya adalah
<mark>tabel CAM</mark> (Content Addressable Memory — nama
industri switch untuk tabel alamat MAC): daftar pasangan
*alamat MAC → port switch*. Switch mempelajari entri pada saat
frame *tiba*: MAC sumbernya ditulis terhadap port itu, tanpa
pertanyaan. Pengiriman mengikuti buku itu:

- Jika MAC tujuan ada di tabel, frame keluar hanya melalui port
  itu — kasus normal, dan alasan jaringan ber-switch bukanlah
  ruangan teriakan.
- Jika MAC tujuan *tidak* ada di tabel, switch
  <mark>membanjiri</mark> (floods) frame itu: salinannya keluar
  dari setiap port lain, seperti pagi pertama petugas. Seseorang
  menjawab, jawaban itu mengajarkan tabel, dan banjir berhenti.
- Jika tujuannya adalah alamat broadcast
  `ff:ff:ff:ff:ff:ff`, frame dibanjiri menurut definisinya:
  semua orang, setiap kali.

Entri tidak hidup selamanya. Switch mengeluarkannya karena tua
— lima menit adalah bawaan yang umum — karena penyewa pindah.
Tabel itu adalah rumor dengan masa berlaku. Pegang bentuk itu
— *dipelajari dengan mengamati, tidak pernah diverifikasi,
diam-diam berakhir* — karena Anda akan menemuinya lagi, satu
layer ke atas, dengan nama berbeda.

> [!NOTE]
> Alat yang membanjiri *setiap* frame ke setiap port, selalu,
> adalah **hub** — leluhur switch, yang kini pada dasarnya
> punah. Di hub, setiap peserta mendengar segalanya menurut
> rancangan; di switch, peserta hanya mendengar lalu lintasnya
> sendiri, broadcast, dan banjir — *kecuali seseorang mengatur
> sebaliknya*.

```diff
- Switch mengirim setiap frame ke semua orang di jaringan
+ Switch mempelajari pasangan MAC-ke-port dengan mengamati alamat sumber, dan mengirim setiap frame ke satu port yang telah dipelajarinya — membanjiri hanya apa yang belum diketahuinya
```

## ARP: berteriak "siapa yang punya alamat ini?"

> **Ide besar:** Jembatan antara kedua sistem alamat adalah
> pertanyaan yang diteriakkan tanpa penjaga — jawaban apa pun
> dipercaya, dan jawaban terakhirlah yang menang.

Sekarang celahnya. Laptop Anda ingin mengirim paket ke server
lab, `192.168.10.20`. Tabel routing sudah mengatakan *lokal —
kirim langsung*. Tetapi pengiriman langsung terjadi di layer 2,
dalam sebuah frame, dan frame memerlukan MAC tujuan — dan
laptop tidak mengetahui MAC server. Ia mengetahui alamat
sewaan; ia memerlukan nama yang terbakar. Protokol yang
menerjemahkan antara kedua sistem itu adalah <mark>ARP</mark>,
Address Resolution Protocol, yang dispesifikasikan dalam RFC
826 pada 1982, untuk ruangan yang penuh rekan kerja.

Metode ARP sangat sederhana. Laptop menyusun pertanyaan kecil —
*siapa yang punya 192.168.10.20? Beri tahu 192.168.10.50* —
membungkusnya dalam frame yang dialamatkan ke MAC broadcast, dan
meneriakkannya ke seluruh jaringan lokal. Setiap mesin mendengar
pertanyaan itu; hanya mesin yang memegang `192.168.10.20` yang
diharapkan menjawab, dengan frame yang mengatakan, pada
dasarnya: *192.168.10.20 ada di 00:0c:29:7d:3e:55.* Laptop
menulis pasangan itu ke buku catatannya sendiri — <mark>cache
ARP</mark>, atau tabel tetangga — dan kini dapat menyusun frame
untuk server secara langsung.

Baca buku catatan mesin Anda dengan `arp -a` atau `ip neigh`:

```bash
arp -a
ip neigh
```

```text
_gateway (192.168.10.1) at 00:1d:7e:0a:10:01 [ether] on eth0
lab-server (192.168.10.20) at 00:0c:29:7d:3e:55 [ether] on eth0
printer (192.168.10.60) at b8:27:eb:5d:90:12 [ether] on eth0
```

```text
192.168.10.1 dev eth0 lladdr 00:1d:7e:0a:10:01 REACHABLE
192.168.10.20 dev eth0 lladdr 00:0c:29:7d:3e:55 STALE
192.168.10.60 dev eth0 lladdr b8:27:eb:5d:90:12 REACHABLE
```

Kedua keluaran itu adalah buku catatan yang sama dalam dua
dialek — `lladdr` hanyalah "alamat lapisan tautan", sang MAC.
Kata-kata keadaannya adalah penuaan cache yang dibuat terlihat:
`REACHABLE` berarti baru dikonfirmasi; `STALE` berarti melewati
jendela kesegarannya, untuk divalidasi ulang saat dibutuhkan.

Dan Anda dapat menyaksikan teriakannya sendiri dengan
`tcpdump`, alat tangkap standar, dan filter `arp`:

```bash
sudo tcpdump -i any -nn arp
```

```text
14:02:11.104213 ARP, Request who-has 192.168.10.1 tell 192.168.10.50, length 46
14:02:11.104688 ARP, Reply 192.168.10.1 is-at 00:1d:7e:0a:10:01, length 46
14:02:11.105001 IP 192.168.10.50.51514 > 192.168.10.1.53: 4242+ A? printer.lab.example. (37)
```

Ini adalah tangkapan lab, dari jaringan dalam tabel di atas,
dan ia memberi hasil bila dibaca perlahan. Benderanya penting
pertama-tama: `-nn` memberi tahu tcpdump untuk *tidak*
menerjemahkan angka menjadi nama. Baris satu adalah teriakannya:
laptop Anda menanyai seluruh ruangan siapa yang memegang alamat
gateway. Baris dua, kurang dari setengah milidetik kemudian,
adalah gateway yang menjawab dengan MAC-nya. Baris tiga adalah
hasilnya: paket IP biasa — kueri DNS, subjek bagian berikutnya
— yang akhirnya dapat pergi, karena frame yang ditumpanginya
akhirnya dapat dialamatkan. Perhatikan urutannya. Layer 3
menunggu layer 2. Selalu begitu.

```mermaid
flowchart TD
    A["Paket siap untuk 192.168.10.20"]
    B{"Apakah MAC-nya ada di cache ARP?"}
    C["Susun frame dan kirim"]
    D["Broadcast permintaan ARP: siapa yang punya IP ini?"]
    E["Pemegangnya menjawab dengan MAC-nya"]
    F["Tulis IP ke MAC ke dalam cache ARP"]
    A --> B
    B -->|"ya"| C
    B -->|"tidak"| D
    D --> E
    E --> F
    F --> C
```

Sekarang kalimat-kalimat yang menjadi tujuan perjalanan bab
ini. Rancangan RFC 826 tidak mengandung autentikasi:

- ARP tidak memiliki bukti identitas. Balasan adalah *klaim* —
  "IP itu ada di MAC ini" — tanpa apa pun yang membedakan klaim
  pemegangnya dari klaim siapa pun.
- Kebanyakan sistem menerima balasan yang tidak pernah mereka
  minta. Balasan tak diminta — <mark>ARP serampangan</mark>
  (gratuitous ARP) — memperbarui entri cache yang ada, karena
  ia dirancang sebagai pengumuman kesopanan ("alamat saya
  berubah, perbarui buku Anda") untuk ruangan yang kooperatif.
- Jawaban terakhir menang. Jika dua balasan mengklaim IP yang
  sama, cache memegang mana pun yang tiba paling akhir.

> [!IMPORTANT]
> Baca ketiga sifat itu lagi, perlahan: bersama-sama mereka
> adalah paragraf paling berdampak dalam bab ini. Mesin mana
> pun di jaringan lokal dapat mengumumkan, kapan pun, *IP
> gateway ada di MAC saya* — dan setiap mesin yang mendengarnya
> akan memperbarui buku catatannya dan mulai mengalamatkan
> frame menuju gateway-nya ke sang pengumum. Tidak ada kata
> sandi ditebak, tidak ada bug dipicu. Protokol itu sekadar
> percaya, persis sebagaimana dirancang.

## Router dan lompatan ke layer 3

> **Ide besar:** Switch menggerakkan frame di dalam satu
> lingkungan; router menggerakkan paket antar lingkungan — dan
> melintasinya berarti frame dibuang dan dibangun ulang
> sementara paket berjalan terus.

Sejauh ini, semua terjadi di dalam satu jalan. Tetapi lalu
lintas laptop Anda kebanyakan ingin *pergi*: ke subnet lain di
gedung itu, atau keluar ke internet. Itulah pekerjaan router.
Misalkan subnet kedua ada di gedung itu, `192.168.20.0/24`, dan
laptop Anda mengirim paket ke `192.168.20.50` — mesin di sana.

Keputusan tabel routing adalah *asing*. Jadi laptop menyusun
frame yang dialamatkan **bukan** ke tujuannya, melainkan ke
gateway. Paket di dalamnya membawa `192.168.20.50` sebagai IP
tujuannya — ujung ke ujung, tidak berubah — sementara frame di
sekelilingnya membawa MAC gateway, `00:1d:7e:0a:10:01`, karena
gateway adalah satu-satunya mesin di jalan *ini* yang dapat
diserahi frame secara berguna. Gateway menerima frame itu,
menanggalkannya dan membuangnya — tugasnya selesai — membaca
paketnya, merujuk tabel routingnya sendiri, dan menemukan
subnet tujuan di antarmuka lain miliknya. Ia kemudian melakukan
di jalan seberang persis apa yang dilakukan laptop Anda di jalan
ini: ber-ARP untuk `192.168.20.50` bila harus, menyusun *frame
baru* yang dialamatkan ke MAC mesin itu, dan mengirimnya.
Seluruh serah-terima itu — satu router menerima paket dan
meneruskannya — adalah sebuah <mark>lompatan</mark> (hop).

Dua konsekuensi mengikuti. Pertama, router memiliki MAC dan IP
*per antarmuka* — satu identitas per jalan tempat ia berdiri.
Kedua, karena frame dibangun ulang di setiap lompatan, alamat
MAC dalam tangkapan hanya memberi tahu Anda tentang jalan
*terakhir* yang dilintasi paket — tidak pernah asal-usulnya.
Bukti layer 2 adalah bukti lokal.

Dua pekerjaan itu, berdampingan:

| | Switch (layer 2) | Router (layer 3) |
|---|---|---|
| Moves | Frames | Packets |
| Decides by | Destination MAC address | Destination IP address |
| Its notebook | CAM table: MAC → port | Routing table: network → next hop |
| Scope of one decision | Inside one subnet | Between subnets, toward the world |
| Learns its table by | Watching source MACs arrive | Configuration, and routing protocols between routers |
| Rewrites on the way through | Nothing — the frame is forwarded as received | The whole frame — a new one is built for the next street |

```mermaid
flowchart TD
    A["Laptop 192.168.10.50"]
    B["Switch: frame ke MAC gateway"]
    C["Gateway: paket dibaca, frame dibuang"]
    D["Tabel routing: 192.168.20.0/24 ada di antarmuka seberang"]
    E["Frame baru dibangun untuk jalan seberang"]
    F["Host 192.168.20.50"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## Subnet dan netmask: seberapa banyak alamat yang merupakan nama jalan

> **Ide besar:** Subnet adalah jalan, netmask adalah aturan yang
> mengatakan di mana nama jalan berakhir dan nomor rumah dimulai
> — dan setiap mesin menerapkan aturan itu pada setiap paket
> yang dikirimnya.

Bab 02 mengatakan setiap alamat berjalan berpasangan dengan
aturan untuk membedakan lokal dari asing; aturan itu kini
mendapat perjalanannya sendiri.

Alamat IPv4 adalah 32 bit. <mark>Subnet</mark> adalah apa yang
Anda peroleh ketika jaringan menyatakan: *sekian bit pertama
menyebutkan jalan; bit sisanya menyebutkan rumah.* Pernyataan
itu ditulis dengan dua cara. Sebagai <mark>netmask</mark>, ia
adalah alamat bertitik kedua yang angka satunya menandai bagian
jalan: `255.255.255.0` mengatakan tiga angka pertama adalah
jalan, yang terakhir adalah rumah. Dalam ejaan ringkas, garis
miring dan hitungan — `/24` — mengatakan hal yang sama: dua
puluh empat bit jalan. Jadi `192.168.10.0/24` menyebutkan jalan
*192.168.10* dengan rumah bernomor `.1` sampai `.254`, dan
`192.168.10.50/24` mengatakan: mesin ini rumah 50 di jalan itu.

| Piece | In `192.168.10.50/24` | Meaning |
|---|---|---|
| Network address | `192.168.10.0` | The street itself; never assigned to a machine |
| This host | `192.168.10.50` | House 50 on the street |
| Broadcast address | `192.168.10.255` | Every house on the street at once (the IP-level broadcast) |
| Default gateway | `192.168.10.1` | By convention, often house 1 — the way off the street |
| Usable houses | `.1` – `.254` | 254 addresses a /24 can hold |

Uji lokal-atau-asing kemudian adalah aritmetika murni: mask
tujuannya, mask alamat saya sendiri, bandingkan bagian jalannya.
Sama — tujuannya tetangga; ber-ARP-lah untuk MAC-nya dan kirim
langsung. Berbeda — orang asing; ber-ARP-lah untuk MAC
*gateway* dan serahkan paketnya. Di kedua cabang mesin ber-ARP
untuk *seseorang*; mask hanya memutuskan pintu depan *siapa*.

> [!WARNING]
> Netmask yang salah adalah salah satu kesalahan paling sunyi
> dalam jaringan. Atur mask terlalu lebar — `/16` padahal jalan
> itu sebenarnya `/24` — dan mesin akan ber-ARP, penuh harap dan
> selamanya, untuk alamat-alamat di jalan lain yang tidak akan
> pernah menjawab, alih-alih bertanya kepada gateway. Atur
> terlalu sempit dan ia menyerahkan bahkan lalu lintas
> tetangganya kepada gateway, yang meneruskannya kembali ke
> jalan yang sama.

## Dua orang asing yang penolong: DHCP dan DNS di LAN

> **Ide besar:** Pendatang baru di jaringan tidak tahu apa-apa —
> bukan alamatnya, bukan jalan keluar, bukan nama siapa pun —
> dan mempercayai orang asing pertama yang menjawab setiap
> pertanyaannya.

Kembalilah ke saat sebuah mesin bergabung dengan jaringan. Ia
memiliki MAC yang terbakar dan tidak ada yang lain: tidak ada
alamat IP, tidak ada gateway, tidak ada cara meminta petunjuk
arah, karena meminta memerlukan alamat. Solusinya adalah
teriakan ke dalam gelap — dan orang asing pertama yang penolong.

<mark>DHCP</mark>, Dynamic Host Configuration Protocol (RFC
2131), menjalankan pertukaran empat pesan yang diingat dari
inisialnya: <mark>DORA</mark>. Sang pendatang baru
**Menemukan** (Discovers): ia menyiarkan — di layer 2 ke
`ff:ff:ff:ff:ff:ff`, di layer 3 ke `255.255.255.255`, dari alamat
penampung `0.0.0.0` — pesan yang mengatakan *saya baru, saya
tidak punya apa-apa, adakah yang membagikan alamat?* Server DHCP
**Menawarkan** (Offers): sebuah alamat dari kolamnya, dengan
masa sewa, ditambah petunjuk arah yang membuat alamat itu dapat
dipakai — subnet mask, gateway bawaan (opsi 3, dalam penomoran
protokol), dan server DNS (opsi 6). Sang pendatang baru
**Meminta** (Requests) alamat yang ditawarkan, dalam siaran
lain, sehingga server lain yang menawarkan tahu mereka tidak
dipilih. Server **Mengakui** (Acknowledges), dan sewa dimulai.
Pertukaran itulah asal setiap fakta di baris `inet` laptop Anda
— dan ia tidak memiliki autentikasi di kedua sisi.

Orang asing kedua menjawab pertanyaan tak terhindarkan lainnya.
Mesin merutekan berdasarkan angka, tetapi manusia meminta nama
— dan bab 01 memperkenalkan <mark>DNS</mark>, Domain Name
System, sebagai direktori yang menerjemahkan. Di LAN, bentuk
yang patut diperhatikan adalah *dari mana jawaban berasal*:
alamat server DNS yang ditanyai mesin Anda diserahkan oleh
DHCP, dalam opsi 6, oleh pertukaran yang sama yang tidak dapat
diverifikasi. Di jaringan lab kita, `192.168.10.1` menerima
kueri itu (Anda melihat satu di tangkapan tcpdump di atas) dan
meneruskannya. Rantai kepercayaannya patut diucapkan
keras-keras: mesin Anda mempercayai jawaban DNS karena ia
mempercayai server yang disebutkan DHCP, dan ia mempercayai
DHCP karena DHCP menjawab. Dua orang asing, masing-masing
menjamin yang berikutnya, tidak satu pun diperiksa.

> [!NOTE]
> Tidak satu pun orang asing itu penjahat — jaringan tempat
> setiap alamat dikonfigurasi dengan tangan akan melayani
> selusin mesin dan runtuh pada yang keseratus. Maksudnya lebih
> sempit: kepenolongan mereka *tidak terautentikasi menurut
> rancangan*, sehingga pemeriksaan harus dipasang di sekeliling
> mereka — yang persis dilakukan kontrol balikan keamanan.

## VLAN: dinding tak terlihat di dalam satu switch

> **Ide besar:** VLAN adalah jalan yang digambar dalam
> konfigurasi alih-alih dalam perkabelan — satu switch fisik
> yang berperilaku sebagai beberapa switch terpisah yang tidak
> dapat saling mendengar.

Satu perabot tersisa, dan ia mengubah satu ruangan menjadi
beberapa. Jaringan yang tumbuh akhirnya menginginkan pemisahan:
PC kantor tidak boleh berbagi ruangan broadcast dengan Wi-Fi
tamu, kamera, atau departemen keuangan — karena masalah ruangan
datar bab 02 berarti setiap peserta dapat mencoba setiap trik
bab ini terhadap semua orang lain. Jawaban fisik — switch
terpisah per kelompok — mahal dan kaku. Jawaban yang
dikonfigurasi adalah <mark>VLAN</mark>, Virtual LAN, yang
distandardisasi sebagai IEEE 802.1Q.

Mekanismenya kecil. Switch diberi tahu port mana yang termasuk
jaringan virtual bernomor mana — VLAN 10 untuk staf, VLAN 20
untuk tamu, misalnya. Sejak saat itu ia menyimpan *tabel CAM
terpisah dan ruangan broadcast terpisah per VLAN*: frame yang
masuk di port VLAN 10 hanya dapat keluar melalui port VLAN 10,
dan broadcast di VLAN 20 tidak pernah terdengar di VLAN 10.
Dinding itu tak terlihat — kotak yang sama, lampu yang sama —
tetapi di layer 2 ia senyata perangkat keras terpisah. Di mana
frame harus berjalan antara dua switch dan mempertahankan
identitasnya, switch pengirim menyisipkan <mark>tag 802.1Q</mark>
kecil ke dalam frame: empat byte pembawa nomor VLAN. Tautan
yang membawa beberapa VLAN sekaligus adalah <mark>trunk</mark>;
tautan yang membawa satu VLAN, tanpa tag, untuk perangkat
akhir, adalah <mark>port akses</mark> (access port). Berbicara
antar VLAN memerlukan router — tempat kebijakan antar-VLAN
tinggal.

> [!WARNING]
> Satu rincian trunk membawa porsi balikan keamanan di bawah
> yang tidak proporsional. Setiap trunk memiliki **VLAN
> bawaan** (native VLAN): satu-satunya VLAN yang frame-nya
> melintasi trunk itu *tanpa* tag, oleh konvensi lama. Penandaan
> adalah susunan bata dinding itu; VLAN bawaan adalah pintu di
> dalamnya yang disepakati semua orang untuk dianggap dinding.
> Aturan pengerasan skill — jangan pernah membiarkan VLAN
> bawaan menjadi yang dipakai port akses — ada karena satu
> trik, yang disebutkan di bawah.

## Balikan keamanan: setiap kebaikan adalah asumsi kepercayaan

> **Ide besar:** Tidak ada dalam bab ini yang merupakan bug.
> Setiap penyalahgunaan adalah mekanisme yang melakukan persis
> apa yang dirancangnya untuk dilakukan, bagi peserta yang
> tidak pernah seharusnya berada di ruangan.

Rakitlah bab ini. Switch mempelajari siapa di mana dengan
mengamati alamat sumber yang tidak dapat diverifikasinya. ARP
mengisi setiap buku catatan dari jawaban yang tidak dapat
diverifikasinya. DHCP menyerahkan seluruh konfigurasi pendatang
baru dari server yang tidak dapat diverifikasinya, dan jawaban
DNS datang dari server mana pun yang disebutkan pertukaran itu.
VLAN memisahkan ruangan berdasarkan konfigurasi. Setiap
mekanisme punya <mark>asumsi kepercayaan</mark>, dan
penyalahgunaan klasiknya:

| Mechanism | What it trusts | The classic abuse | The control that checks it |
|---|---|---|---|
| CAM learning | A frame's source MAC is its sender's true address | MAC spoofing and, at flood scale, CAM exhaustion that turns the switch back into a hub | Port security: per-port MAC limits and violation actions |
| ARP | A reply — even an unasked one — truthfully pairs an IP with a MAC | <mark>ARP spoofing</mark> (cache poisoning): claim the gateway's IP at the attacker's MAC, and inherit its traffic | <mark>Dynamic ARP Inspection</mark>, which validates ARP against the DHCP snooping binding table |
| DHCP | The first plausible Offer is the real server; a Discover is a real newcomer | <mark>Rogue DHCP</mark>: win the offer race and hand victims an attacker gateway and DNS; or starve the pool with forged Discovers | DHCP snooping: only trusted ports may answer, offers on access ports are dropped |
| DNS on the LAN | The resolver DHCP named is honest, and its answers are true | Resolver replacement via rogue DHCP, then answer forgery from the forwarding position | Validating resolvers, DNS-over-TLS/HTTPS where deployed — and securing the DHCP that names the resolver |
| VLAN separation | Ports stay in the role configuration gave them; tags are stripped honestly | <mark>VLAN hopping</mark>: negotiate a trunk with the switch, or double-tag a frame through the native VLAN | Static access mode with negotiation disabled; a dedicated, unused native VLAN |

Ambil penyalahgunaan pertama perlahan, karena sisa cabang ini
berdiri di atasnya. **ARP spoofing** — peracunan cache — tidak
memerlukan eksploitasi dan tidak memerlukan malware. Sang
penyerang, peserta biasa di segmen itu, sekadar mengirim
balasan ARP serampangan: kepada korban, *IP gateway ada di MAC
saya*; kepada gateway, *IP korban ada di MAC saya*. Kedua buku
catatan diperbarui, persis sebagaimana RFC 826 merancangnya.
Sejak saat itu, frame yang dimaksudkan korban untuk internet
tiba di mesin penyerang — yang meneruskannya, sehingga tidak
ada yang tampak rusak — dan penyerang memegang <mark>posisi
penerusan</mark> (forwarding position): berada di jalur, dapat
mengamati semua yang dikirim korban dalam teks terang, dan
mengubah atau mengalihkan apa yang dipilihnya. Penyelaman
mendalam skill tentang ARP mencatat mekanika penguji: aktifkan
penerusan terlebih dahulu atau buktinya menjadi penolakan
layanan yang tidak disengaja; satu racun membuktikan cacatnya
tetapi memudar bersama pewaktu cache; dan bukti yang berarti
adalah cache korban sendiri, sebelum dan selama.

Dua penyalahgunaan lainnya tetap, dalam bab ini, pada tingkat
konsep — skill membawa mekanika lengkapnya. **Server DHCP
palsu** (rogue DHCP server) memenangi perlombaan kepercayaan
pendatang baru: jawab Discover lebih dulu, dan gateway serta
DNS korban adalah apa pun yang Anda katakan — Anda belum
merusak direktori, Anda *adalah* direktorinya. Dan **VLAN
hopping** menyerang dinding tak terlihat itu sendiri, dua cara:
dengan *switch spoofing*, di mana port yang dibiarkan dalam
mode dinamis dapat dibujuk menjadi trunk oleh peserta yang
berpura-pura menjadi switch lain; atau dengan *double
tagging*, di mana frame bertag 802.1Q ganda — luar untuk VLAN
bawaan, dalam untuk target — ditanggalkan tag luarnya oleh
switch pertama dan dikirim, satu arah, ke VLAN yang tidak
pernah ditetapkan untuk pengirimnya.

> [!IMPORTANT]
> Pertahanan di kolom terakhir tabel berbagi satu bentuk: karena
> protokol tidak dapat memeriksa klaim mereka, **infrastruktur
> memeriksa klaim itu untuk mereka**. DHCP snooping membangun
> satu buku catatan yang benar — IP mana disewakan ke MAC mana
> di port mana — dan Dynamic ARP Inspection menolak balasan ARP
> mana pun yang tidak setuju dengannya. Port security membatasi
> berapa MAC yang dapat dipelajari satu port. Tidak satu pun
> mengubah protokol; semuanya mengubah apakah kebohongan
> bertahan saat bersentuhan dengan switch.

> [!NOTE]
> Ke mana ini mengarah: memenangi posisi penerusan hanyalah
> awal. Apa yang dapat dilakukan penyerang *dari* posisi itu —
> membaca, merelai, dan menulis ulang percakapan orang lain,
> dan bagaimana TLS mengecilkan kuasa itu — adalah daun
> pendamping yang terencana, `mitm-explained`, di ranting yang
> sama. Batas skill sendiri sama: teknik ini *memperoleh*
> posisi; mengeksploitasi lalu lintas yang disadap adalah
> pekerjaan terpisah, dengan garis izinnya sendiri.

```mermaid
flowchart TD
    A["Satu peserta berhenti bersikap sopan"]
    B["ARP: klaim IP gateway di MAC saya"]
    C["DHCP: jawab pendatang baru lebih dulu"]
    D["VLAN: negosiasi atau tag ganda melintasi dinding"]
    E["Keadaan penerusan kini menunjuk ke penyerang"]
    F["Lalu lintas melintasi mesin yang tidak pernah dialamatkan kepadanya"]
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
```

```diff
- Serangan-serangan ini bekerja karena protokolnya rusak dan perlu diganti
+ Serangan-serangan ini bekerja karena protokol mempercayai persis sebagaimana dirancang — perbaikannya adalah infrastruktur yang memeriksa klaim yang tidak dapat diperiksa protokol
```

## Kisahnya, diceritakan ulang dalam satu napas

> **Ide besar:** Baca setiap jaringan lokal dengan cara yang
> sama: dua sistem alamat, segelintir buku catatan, dan
> pertanyaan — siapa yang dipercaya, dan atas bukti apa?

> Sebuah mesin membawa nama yang terbakar ke dalam perangkat
> kerasnya dan menyewa nama kedua dari jaringan yang
> digabunginya. Switch mengirim berdasarkan nama pertama,
> router berdasarkan nama kedua, dan ARP — pertanyaan teriakan
> dari 1982 — menerjemahkan di antara keduanya ke dalam buku
> catatan yang disimpan setiap mesin dan tidak diverifikasi
> siapa pun. DHCP menyewakan nama-nama itu, DNS mencarinya,
> VLAN membagi ruangan menjadi ruangan yang lebih sunyi, dan
> setiap kebaikan adalah asumsi kepercayaan yang menunggu
> jawaban yang tidak jujur.

Belajarlah berjalan di jaringan lokal sebagaimana Anda berjalan
di jaringan ini — menyebutkan setiap buku catatan, dan
menanyakan pada setiap entri *siapa yang memberi tahu Anda
itu, dan bagaimana Anda tahu?* — dan Anda memegang subjek
cabang ini dalam satu kebiasaan berpikir.

## Sumber & referensi

> **Ide besar:** Setiap klaim penopang dalam bab ini terlacak ke
> spesifikasi publik atau skill — periksalah, jangan percaya saja.

- RFC 826 — An Ethernet Address Resolution Protocol. The original
  ARP specification: the request/reply exchange and the cache
  update rules the security turn rests on. https://www.rfc-editor.org/rfc/rfc826
- RFC 791 — Internet Protocol. The IPv4 specification behind
  layer 3. https://www.rfc-editor.org/rfc/rfc791
- RFC 8200 — Internet Protocol, Version 6 (IPv6) Specification.
  The same layer 3 idea at 128 bits. https://www.rfc-editor.org/rfc/rfc8200
- RFC 2131 — Dynamic Host Configuration Protocol. The DORA
  exchange and the option assignments (router, DNS).
  https://www.rfc-editor.org/rfc/rfc2131
- IEEE 802.1Q — Bridges and Bridged Networks. The standard
  defining VLAN tagging, trunks, and the native VLAN.
  https://standards.ieee.org/standard/8021Q-2022.html
- tcpdump documentation — the capture tool and filter language
  used for the ARP capture in this chapter. https://www.tcpdump.org/manpages/tcpdump.1.html

Referensi lengkap untuk semua isi bab ini — keluarga ARP, DHCP,
dan VLAN secara mendalam — adalah berkas skill yang ditautkan di
bagian atas: [Arsenal/network/offensive-network-attacks/SKILL.md](../../../Arsenal/network/offensive-network-attacks/SKILL.md).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
