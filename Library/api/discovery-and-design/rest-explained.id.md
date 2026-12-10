# REST, Dijelaskan: Bagaimana API Berbicara, dan Di Mana Pembicaraan Itu Salah

*Anda di sini: Library ▸ Keamanan API ▸ Penemuan & Desain — naik ke [indeks Penemuan & Desain](README.id.md) · [cabang API](../README.id.md) · [pintu depan Library](../../README.id.md)*
**Tingkat:** <kbd>Mendalami</kbd> — mengasumsikan fondasi batang (bab Library 01–03); setiap istilah baru tetap dijelaskan saat pertama kali dipakai.

```mermaid
flowchart LR
    A["Library"] --> B["API Security"]
    B --> C["Discovery & Design"]
    C --> D["REST, Explained"]
```


Di bab fondasi 01 Anda bertemu pertukaran dasar web: sebuah klien mengirim
<mark>permintaan</mark>, sebuah server mengirim balik <mark>respons</mark>.
Seseorang yang membaca halaman adalah satu jenis klien. Tetapi kebanyakan permintaan
di internet modern tidak pernah disentuh mata manusia sama sekali: aplikasi ponsel
meminta pesan terbaru ke server, mesin kasir menanyakan ke layanan pembayaran apakah
sebuah kartu bagus, server satu perusahaan menanyakan cuaca ke server perusahaan
lain. Ketika kliennya adalah program, bukan manusia, pintu yang diketuknya disebut
<mark>API</mark> — application programming interface, seperangkat alamat dan aturan
yang bisa diajak bicara oleh program. Dan gaya yang dipakai hampir semua pintu itu
disebut <mark>REST</mark>. Bab ini mengajarkan REST sebagai seperangkat janji yang
dibuat dua program satu sama lain: pertama janjinya — sumber daya, metode, kode
status, ketiadaan keadaan — lalu, karena ini Muse-Red, di mana janji-janji itu
diam-diam berhenti ditepati, karena di situlah keamanan API berada.

> [!NOTE]
> **Sekilas:** REST adalah gaya percakapan: klien menamai sesuatu
> dengan URL, mengatakan apa yang harus dilakukan dengan sebuah
> metode, dan server menjawab dengan kode status dan dokumen JSON.
> - Desainnya: sumber daya sebagai kata benda, lima metode dengan
>   janji yang jujur, kode status sebagai kalimat, tanpa ingatan
>   di antara permintaan.
> - Dokumennya: OpenAPI menjelaskan seluruh percakapan dalam
>   kontrak yang bisa dibaca mesin — bila ia ada dan bila ia benar.
> - Kegagalannya: server memercayai kata klien tentang milik siapa
>   sesuatu itu, mengirim lebih dari yang diminta, tidak pernah
>   menghitung permintaan, atau memeriksa identitas dengan ceroboh
>   pada setiap panggilan.

**Sebelum mulai:** Anda perlu fondasi batang terlebih dahulu —
[01 · Cara kerja web](../../01-foundations-how-the-web-works.id.md) serta bab 02 dan
03 di folder akar Library yang sama, yang membahas bagaimana permintaan mencapai
server, apa itu URL dan header, dan bagaimana pekerjaan pengujian dibingkai dan
diizinkan. Semua yang lebih baru dari itu — sumber daya, idempotensi, kontrak —
dijelaskan dengan kata-kata biasa saat pertama kali dipakai. Anda juga memerlukan
izin: semua isi di sini ditulis untuk sistem yang Anda miliki sendiri atau yang
secara eksplisit Anda diizinkan mengujinya.

> [!CAUTION]
> **Gerbangnya:** Sebuah API adalah sistem milik seseorang yang
> memakai wajah yang bisa dibaca mesin. Menghitung endpoint-nya,
> menyelidiki versinya, atau menguji otorisasinya adalah tindakan
> yang dilakukan pada sistem itu, dan ia menjadi pengujian hanya
> bila ruang lingkup tertulis dari bab batang 03 mengatakannya —
> pintu yang bisa dijangkau bukanlah undangan, dan spesifikasi
> publik adalah dokumentasi, bukan izin.

**Referensi lengkap:** bab ini adalah panduan berjalan; referensi lengkap dan
padat yang menjadi sumbernya — alur penemuan penuh, pemulihan spesifikasi,
perluasan metode dan versi, serta disiplin bukti di balik setiap klaim di sini
— adalah berkas skill:
[Arsenal/api/api-discovery-recon/SKILL.md](../../../Arsenal/api/api-discovery-recon/SKILL.md).
Ketika bab ini menjelaskan satu ide, skill itulah tempat seluruh peta
menemukan dan memetakan API berada.

## Pertama, gerbang izin — dengan kata-kata sederhana

> **Ide besar:** Peta bukanlah slip izin — ruang lingkup dituliskan
> sebelum penyelidikan pertama dikirim.

Skill penemuan memulai, sebelum teknik apa pun, dengan catatan tertulis. Dalam
bahasa sehari-hari, operator menuliskan:

| Kolom | Yang dicatat |
|---|---|
| Target | Host, jalur dasar, dan versi API dalam ruang lingkup |
| Izin | Siapa yang mengizinkan pengujian API, dalam dokumen apa, dan apakah penyelidikan aktif diizinkan |
| Batas laju | Plafon permintaan dan jendela pengujian yang disepakati |
| Akun uji | Akun yang dibuat untuk pekerjaan ini, beserta perannya |
| Di luar lingkup | API pihak ketiga yang dipanggil aplikasi, infrastruktur bersama |
| Aturan data | Apa yang boleh disimpan, disamarkan, atau dihapus; siapa yang dihubungi, dan kapan berhenti, bila produksi memburuk |

Aturan yang mengikuti catatan itu:

- Bisa dijangkau publik tidak berarti diizinkan untuk diuji. Pintu
  yang bisa diketuk siapa pun tetaplah pintu milik seseorang.
- Subdomain atau host saudara berada dalam ruang lingkup hanya bila
  teks ruang lingkup mengatakannya. API bersembunyi di host staging,
  regional, dan warisan, dan masing-masing butuh barisnya sendiri.
- API pihak ketiga yang dipanggil aplikasi itu sendiri tidak
  otomatis berada dalam ruang lingkup. Penyedia cuaca target Anda
  tidak menyetujui pekerjaan Anda.
- Penemuan bukanlah eksploitasi. Ketika pengintaian menemukan
  endpoint yang menjawab tanpa autentikasi, catat dan serahkan;
  jangan rangkai menjadi pengambilan data.
- Jangan pernah menyimpan data pengguna nyata yang ditemukan saat
  memetakan. Samarkan token dan data pribadi dalam setiap bukti
  yang dibagikan.

```diff
- The API answered my request, so testing it must be allowed
+ The written scope names the hosts and techniques — that, and only that, is permission
```

## Dari halaman ke kontrak: apa yang membuat API berbeda

> **Ide besar:** Halaman web adalah jawaban jadi untuk manusia;
> respons API adalah bahan mentah yang dipakai program untuk
> membangun jawabannya sendiri.

Server web tradisional menjawab permintaan dengan halaman jadi: HTML, bahasa markup
yang menjelaskan struktur dokumen, sudah ditata dan diberi kata untuk dibaca
manusia. Server API menjawab dengan *bahan-bahannya* sebagai gantinya: datanya
sendiri, dalam format teks terstruktur, tanpa tata letak dan tanpa prosa.

Satu perbedaan itu menjelaskan hampir semua hal lain di bab ini:

- Karena kliennya program, percakapannya harus **bisa diprediksi**.
  Manusia bisa beradaptasi dengan halaman yang didesain ulang;
  program rusak. Jadi API adalah <mark>kontrak</mark>: kesepakatan
  yang diterbitkan tentang alamat mana yang ada, apa yang boleh
  dikirim ke masing-masing, dan apa yang akan kembali.
- Karena kliennya program, jawabannya harus **bisa dibaca mesin**
  — data terstruktur dengan kolom bernama, bukan kalimat. Itu
  tugas JSON, yang mendapat bagiannya di bagian selanjutnya.
- Karena kliennya program, tidak ada lapisan visual untuk
  bersembunyi. Halaman mungkin tidak *menampilkan* tombol kepada
  pengguna yang tidak berizin. API tidak punya tombol. Setiap
  alamat yang akan dijawab server bisa dijawab oleh siapa pun
  yang bisa membentuk permintaannya — itulah sebabnya belokan
  keamanan di akhir bab ini bukan tempelan, melainkan bayangan
  desain itu sendiri.

> [!IMPORTANT]
> Pegang titik terakhir itu. Kebanyakan kegagalan API tidak eksotis.
> Mereka adalah yang terjadi ketika pengembang membangun pintu
> seolah hanya klien sopan miliknya sendiri yang akan mengetuk —
> aplikasi resmi, yang bertanya dengan baik dan tidak pernah
> meminta catatan pelanggan lain. API tidak bisa melihat klien
> mana yang mengetuk. Ia hanya melihat permintaan. Apa pun yang
> "tidak akan pernah dilakukan" aplikasi resmi dilakukan oleh
> permintaan tulisan tangan penyerang pada hari pertama.

## Sumber daya: kata benda dalam percakapan

> **Ide besar:** REST berpikir dalam benda, bukan tindakan — URL
> menamai benda, dan metode mengatakan apa yang harus dilakukan
> terhadapnya.

Buka daftar alamat API yang khas dan sebuah pola melompat keluar. Alamat-alamatnya
dibangun dari kata benda:

```text
https://api.example.com/v1/users
https://api.example.com/v1/users/42
https://api.example.com/v1/users/42/orders
https://api.example.com/v1/orders/7
```

Setiap alamat menamai sebuah <mark>sumber daya</mark> — benda yang disimpan sistem:
pengguna, pesanan, produk, pesan. Satu benda mendapat alamat tunggal (`/users/42` —
pengguna 42), dan himpunan semua benda semacam itu mendapat alamat
<mark>koleksi</mark> (`/users`). Penyusunan bersarang menyatakan kepemilikan:
pesanan pengguna 42 tinggal di `/users/42/orders`.

Ini janji REST pertama, disiplin desain dan bukan teknologi:
**alamat menamai benda; ia tidak pernah menamai tindakan.** Anda
tidak akan menemukan `/getUser` atau `/deleteOrder` di API REST, karena kata
*melakukannya* dibawa secara terpisah, oleh metode HTTP — pokok bahasan bagian
berikutnya. Kata benda di alamat, kata kerja di metode. Pelajari kata bendanya dan
lima kata kerjanya, dan Anda bisa menebak sebagian besar peta sebuah API sebelum
melihat dokumentasi apa pun — fakta yang menjadi pijakan seluruh metode skill
penemuan, dan yang juga diandalkan para penyerang.

## Metode: lima kata kerja, lima janji

> **Ide besar:** Setiap metode adalah janji tentang apa yang akan
> dan tidak akan dilakukan permintaan — dan janji-janji itu bisa
> diperiksa.

Kata kerja sebuah permintaan HTTP adalah <mark>metode</mark>-nya. Bab 01
memperkenalkan GET; API memakai kelima perangkat kerjanya:

| Metode | Yang dimintanya | Mengubah sesuatu? | Idempoten? |
|---|---|---|---|
| GET | Baca sumber daya ini | Tidak — baca saja | Ya |
| POST | Buat sumber daya baru dalam koleksi ini | Ya | Tidak |
| PUT | Ganti sumber daya ini dengan yang saya kirim | Ya | Ya |
| PATCH | Ubah sebagian sumber daya ini | Ya | Tidak dijamin |
| DELETE | Hapus sumber daya ini | Ya | Ya |

**Aman.** GET berjanji menjadi tatapan, bukan sentuhan: ia tidak
mengubah apa pun di server. Karena GET aman, segala sesuatu di antara klien dan
server — cache, lapisan yang menyimpan salinan jawaban populer — boleh mengulang dan
memakainya kembali dengan bebas.

**<mark>Idempoten</mark>.** Sebuah metode bersifat idempoten ketika mengirim
permintaan yang sama dua kali memiliki efek yang sama dengan mengirimnya sekali.
DELETE adalah contoh terbersih: menghapus pesanan 7 dua kali meninggalkan dunia
persis seperti menghapusnya sekali — pesanan 7 hilang, dan permintaan kedua hanya
mengetahui bahwa ia sudah hilang. PUT idempoten karena alasan yang sama: mengganti
sumber daya dengan dokumen tetap mendarat di tempat yang sama berapa kali pun
diterapkan. POST secara jujur *tidak*: dua POST ke `/orders` membuat dua pesanan,
itulah sebabnya API pembayaran nyata menambahkan kunci idempotensi — cap unik dari
klien yang dipakai server untuk mengenali pengulangan sebagai permintaan yang sama,
bukan yang baru.

**Keraguan PATCH yang jujur.** PATCH menjanjikan perubahan sebagian, dan
apakah mengulangnya aman bergantung pada cara perubahan itu dirumuskan. "Tetapkan
harga ke 10" aman diulang. "Tambahkan 10 ke harga" tidak: diterapkan dua kali, ia
menambah 20. Tabel mengatakan *tidak dijamin* karena metode itu sendiri tidak bisa
menjanjikannya; rumusannya yang memutuskan. Referensi apa pun yang mencetak PATCH
sebagai idempoten begitu saja, atau tidak begitu saja, lebih rapi daripada
kebenarannya.

> [!WARNING]
> Metode adalah janji, dan implementasi bisa mengingkarinya.
> Tidak ada dalam protokol yang secara fisik menghentikan server
> menghapus data sebagai respons terhadap GET. Disiplin penemuan
> mengikuti: catat apa yang *sebenarnya* diterima dan dilakukan
> setiap rute, per metode, dari bukti langsung. Rute yang menerima
> DELETE adalah prioritas untuk pengujian otorisasi bahkan ketika
> aplikasi resmi hanya pernah membaca darinya, karena pintu itu
> menjawab kata kerja siapa pun yang mengucapkannya.

Dan inilah seluruh percakapan dalam satu pertukaran asli; setiap bagian selanjutnya
adalah komentar atas beberapa baris ini. Permintaannya adalah permintaan nyata yang
bisa Anda kirim dengan alat terminal `curl`, yang dipakai skill Library ini untuk
penyelidikan tunggal yang terkendali:

```bash
curl -s -i -H "Accept: application/json" https://api.example.com/v1/users/42
```

Flag-nya, secara jujur: `-s` membungkam meter kemajuan curl, `-i` memintanya
mencetak header respons bersama badannya, dan `-H` menambahkan header — di sini
`Accept: application/json`, klien mengumumkan format jawaban mana yang
diinginkannya. Permintaan yang dikirim curl:

```http
GET /v1/users/42 HTTP/1.1
Host: api.example.com
Accept: application/json
```

Dan respons yang kembali:

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"id": 42, "name": "Rani Puspita", "email": "rani@example.com", "role": "user"}
```

Metode, alamat, status, dan badan JSON: kata benda, kata kerja, putusan, dan data.
Itulah percakapan REST yang lengkap; bagian berikutnya membahas bagian-bagiannya
satu per satu.

## Kode status: kalimat-kalimat server

> **Ide besar:** Kode status adalah putusan satu kata server atas
> permintaan Anda — pelajari keluarganya dan Anda bisa membaca
> suasana API apa pun sekilas.

Setiap respons dibuka dengan <mark>kode status</mark> tiga digit. Bab 01 bertemu
yang terkenal secara informal; inilah sistem di baliknya — digit pertama adalah
keluarganya:

| Keluarga | Arti | Anggota yang umum |
|---|---|---|
| 1xx | Informasional — tunggu dulu | Jarang dilihat klien API |
| 2xx | Sukses — selesai | 200 OK, 201 Created, 204 No Content |
| 3xx | Pengalihan — ia pindah | 301 Moved Permanently, 302 Found |
| 4xx | Kesalahan klien — permintaan Anda yang salah | 400, 401, 403, 404, 405, 429 |
| 5xx | Kesalahan server — kesalahan ada pada kami | 500 Internal Server Error |

Anggota-anggota yang benar-benar hidup bersama pembaca API:

- **200 OK** — permintaan berhasil; badan membawa jawabannya.
- **201 Created** — POST berhasil dan sumber daya baru ada;
  API yang baik menambahkan header `Location` yang menamai alamatnya.
- **204 No Content** — sukses tanpa apa pun untuk dikatakan balik;
  balasan yang biasa untuk DELETE.
- **400 Bad Request** — permintaannya cacat atau gagal validasi:
  *Saya bahkan tidak bisa menilai ini.*
- **401 Unauthorized** — terlepas dari namanya, ini berarti
  *tidak terautentikasi*: tidak ada bukti identitas yang diterima.
- **403 Forbidden** — identitas diterima, izin ditolak.
- **404 Not Found** — tidak ada sumber daya di alamat ini — atau
  server berpura-pura tidak ada, kepura-puraan yang dibahas di bawah.
- **405 Method Not Allowed** — alamatnya ada tetapi tidak untuk
  kata kerja itu; respons yang baik mencantumkan yang diizinkan
  dalam `Allow`.
- **429 Too Many Requests** — batas laju yang berbicara; ia
  mendapat bagiannya sendiri nanti.
- **500 Internal Server Error** — server gagal pada permintaan yang
  seharusnya bisa ditanganinya. Dalam penemuan, 500 adalah bukti
  rute ada; tidak pernah undangan untuk terus menghantamnya.

> [!NOTE]
> Pembedaan 401/403 layak ditanam dalam ingatan, karena laporan
> terus-menerus mengaburkannya dan pengaburan itu menyembunyikan
> temuan. 401 adalah tentang *identitas*; 403 tentang *izin* —
> identitas selesai, kewenangan ditolak. Rute yang menjawab 200
> untuk permintaan *berhak istimewa rendah* yang seharusnya 403
> memiliki kegagalan otorisasi — kelas bug terpenting di bab ini.

### Kode-kode yang berbohong

> **Ide besar:** Kode status adalah klaim yang dibuat server, bukan
> fakta tentang dunia — penemuan memperlakukan perbedaan, bukan
> label, sebagai bukti.

Server tidak selalu memaksudkan kodenya. Tiga komplikasi jujur:

Pertama, sebagian API menjawab **200 untuk semuanya** dan mengubur putusan
sesungguhnya di badan JSON —
`{"success": false, "error": "..."}`. Kode mengatakan sukses;
badan mengatakan penolakan. Keduanya adalah bagian respons, dan pembaca yang
berhenti pada kode telah membaca setengah kalimat.

Kedua, server menyembunyikan sesuatu di balik **404 dengan sengaja**. API yang
menjawab 403 untuk catatan pelanggan lain mengonfirmasi catatan itu ada; API yang
menjawab 404 menjaga rahasianya. Kode yang sama juga adalah yang dikembalikan rute
yang benar-benar tidak ada — itulah sebabnya skill penemuan mengajarkan sidik jari,
bukan label: sebelum penyelidikan apa pun, kirim
*jalur kontrol yang sudah pasti salah* dan catat persis seperti apa "tidak ada
apa-apa di sini" sesungguhnya dari server ini — status, badan, panjang, header.
Hanya terhadap sidik jari itulah 404 yang berbeda berarti *ada sesuatu di sini
tetapi disembunyikan*, dan respons yang seragam di setiap jalur tebakan berarti
penangkap-semua (catch-all) menjawab semuanya dan belum ada apa pun yang ditemukan.

Ketiga, gateway — lapisan pengarah lalu lintas di depan API yang sesungguhnya —
punya kebiasaannya sendiri: sebuah <mark>WAF</mark> (web application firewall,
filter yang memblokir permintaan yang dinilainya bermusuhan) mungkin
mengembalikan 403 untuk setiap penyelidikan terlepas dari rute di belakangnya,
jadi dinding 403 menjelaskan filternya, bukan permukaannya.

```diff
- A 404 response proves nothing exists at that address
+ A 404 that differs from the control-path fingerprint is evidence something is being hidden
```

Skill penemuan membaca kode yang sama sebagai sinyal kerja: 401 mencatat rute yang
ada dan menginginkan autentikasi; 403 rute yang ada dan menolak; 405 menamai metode
yang sah dalam header `Allow`-nya; 429 memberitahu Anda sebuah batas ada dan untuk
mundur. Perbedaan itu penting — penguji yang mencatatnya secara terpisah memiliki
peta; yang mencatat "gagal" memiliki tumpukan.

## JSON: dialek muatannya

> **Ide besar:** JSON adalah data yang ditulis agar mesin maupun
> manusia lelah bisa membacanya — kolom bernama, nilai polos,
> tanpa upacara.

Lihat lagi badan respons dari pertukaran yang dikerjakan — dokumen satu baris
yang membawa catatan pengguna 42. Itulah <mark>JSON</mark> — JavaScript Object
Notation, format teks untuk data terstruktur. Seluruh tata bahasanya muat dalam
satu napas: sebuah **objek** adalah himpunan pasangan nama–nilai dalam kurung
kurawal; sebuah **array** adalah daftar berurutan dalam kurung siku; nilai
adalah teks dalam tanda kutip, angka, `true`/`false`, `null`, atau objek atau
array lain yang bersarang di dalamnya. Hanya itu saja. JSON memenangkan dunia
API bukan karena kekuatan melainkan karena kecocokan: setiap bahasa membaca dan
menulisnya, dan manusia pun bisa membacanya.

Dua sifat penting untuk belokan keamanan nanti. Pertama, JSON **permisif terhadap
tambahan**: respons mungkin membawa kolom yang tidak pernah diminta klien dan tidak
pernah ditampilkannya — formatnya tidak keberatan, dan kebanyakan klien pun tidak,
mereka mengabaikan yang tidak dipakai. Ingat itu pada paparan data berlebih: kolom
tambahan itu tidak terlihat di aplikasi dan terlihat sepenuhnya dalam respons
mentah. Kedua, JSON **tidak punya pendapat tentang tipe di luar dasar-dasarnya**:
apakah `id` angka atau string, apakah sebuah kolom boleh absen — kontrak yang harus
mengatakannya, dan server yang harus memeriksa, karena formatnya tidak akan
melakukannya.

> [!TIP]
> Alat kerja untuk membaca JSON di terminal adalah `jq`, program
> kecil yang mengurai JSON dan mencetaknya dalam bentuk untuk mata
> manusia: salurkan keluaran curl ke dalamnya — `curl -s https://api.example.com/v1/users/42 | jq .`
> — dan `.` meminta jq mencetak seluruh dokumen, terindentasi.
> Skill penemuan memasangkan keduanya terus-menerus: curl
> mengambil dengan jujur, jq membuat jawabannya terbaca, dan
> tidak satu pun mengarang apa pun.

## URL sebagai alamat sesuatu

> **Ide besar:** URL API adalah alamat pos untuk sepotong data —
> dan setiap bagian alamat adalah tempat informasi, dan kesalahan,
> bisa tinggal.

Bedah satu alamat sepenuhnya —
`https://api.example.com/v1/users/42/orders?status=open&page=2`:

- `https` — skemanya: HTTP yang dibawa di dalam enkripsi, seperti
  dijelaskan bab 01.
- `api.example.com` — host-nya: pintu server siapa ini. API sering
  tinggal di nama host sendiri — `api.`, `gateway.`, `graphql.` —
  kebiasaan penamaan yang dibaca skill penemuan sebagai petunjuk
  saat berburu permukaan yang tidak disebutkan siapa pun.
- `/v1` — awalan versi, pokok bahasan bagian selanjutnya.
- `/users/42/orders` — jalurnya: alamat sumber daya, kata benda
  bersarang turun ke benda tertentu — pesanan pengguna 42.
- `?status=open&page=2` — <mark>string kueri</mark>: pengubah
  setelah tanda tanya, sebagai pasangan nama–nilai yang digabung
  `&`. Mereka tidak menamai benda yang berbeda; mereka
  *menyaring, mengurutkan, dan membagi halaman* benda yang
  dinamai. `status=open` hanya menyimpan pesanan terbuka; `page=2`
  meminta irisan kedua dari daftar panjang.

String kueri layak mendapat hormat penguji. Paginasi, penyaringan, pengurutan, dan
pemilihan kolom semuanya tinggal di sana, dan skill penemuan mengatalogkannya
endpoint demi endpoint, karena setiap parameter adalah pertanyaan yang disetujui
server untuk dijawab dan karenanya tempat pemeriksaannya bisa gagal. Parameter urut
yang ditempel tanpa sanitasi ke kueri basis data adalah injeksi yang menunggu;
parameter `fields` yang bisa menamai kolom yang tidak pernah ditampilkan aplikasi
adalah paparan yang menunggu. Alamat itu terlihat seperti perpipaan; bacalah sebagai
tulisan kecil kontrak, yang ditulis di depan publik.

## Ketiadaan keadaan: server tanpa ingatan

> **Ide besar:** Setiap permintaan harus membawa semua yang
> dibutuhkan server — API tidak mengingat apa pun tentang
> permintaan terakhir Anda, secara desain.

Fakta terdalam bab 01 kembali di sini memakai nama API-nya. HTTP bersifat
<mark>stateless</mark>: protokol itu sendiri tidak menyimpan ingatan di antara
permintaan. REST mengangkat fakta itu menjadi aturan desain. Setiap permintaan harus
**lengkap dengan sendirinya** — membawa bukti identitasnya, parameternya, semuanya —
karena server berjanji memperlakukannya sebagai ketukan orang asing setiap kali.

Mengapa merancang kelupaan? Karena ingatan mahal dalam skala besar. Server yang
tidak mengingat apa pun bisa menyerahkan permintaan apa pun ke mesin mana pun dari
seribu mesin identik; yang mengingat sesi harus melacak mesin mana memegang ingatan
siapa. Ketiadaan keadaan adalah yang membuat API tumbuh dengan menambah mesin, bukan
dengan membeli mesin yang lebih besar.

Namun perhatikan apa yang dipaksakannya. Jika server tidak menyimpan sesi,
*bukti identitas itu sendiri harus bepergian bersama setiap permintaan* —
dalam header, pada setiap panggilan, tanpa pengecualian. Konsekuensi itu adalah
jembatan bab ini: token dalam header `Authorization`, diperiksa segar pada setiap
permintaan, adalah tempat autentikasi REST tinggal, dan bab cabang Auth tentang JSON
Web Token — [panduan JWT](../../auth/tokens-and-sessions/jwt-walkthrough.id.md) —
adalah tempat bukti itu dibongkar sepotong demi sepotong.

> [!IMPORTANT]
> Ketiadaan keadaan juga membentuk otorisasi. API tanpa keadaan
> harus memutuskan, pada *setiap* permintaan, apakah *pemanggil
> ini* boleh melihat *objek ini* — dan keputusan yang dibuat ulang
> dengan sempurna pada setiap permintaan akan, dalam kode nyata,
> kadang dibuat dengan jalan pintas: memeriksa bahwa pemanggil
> sudah masuk, dan lupa memeriksa bahwa objek itu miliknya. Jalan
> pintas itu punya nama, dan ia adalah kegagalan pertama belokan
> keamanan.

## Pembuatan versi: kontrak berubah tanpa rusak

> **Ide besar:** API yang diterbitkan tidak bisa mengubah janjinya
> di bawah program yang sudah dibangun di atasnya — jadi janji
> lama tetap hidup di bawah alamat baru: v1 di samping v2.

Program bergantung pada kontrak secara persis. Jika API mengganti nama kolom atau
mengubah bentuk jawaban, setiap klien yang dibangun melawan bentuk lama rusak pada
hari perubahan itu dikirim. Jadi API **dibuat versinya**: kontrak mendapat nomor,
yang paling sering dibawa di jalur — `/v1/`, `/v2/` — dan versi baru diterbitkan di
samping yang lama, bukan di atasnya. Awalan itu terlihat seperti pembukuan;
bacalah ia sebagai garis waktu yang dibuat terlihat — dan garis waktu, dalam
pekerjaan keamanan, adalah tempat hal-hal yang terlupakan tinggal.

> [!WARNING]
> Versi lama jarang mati sesuai jadwal, dan jarang menerima
> perbaikan versi baru. Pemeriksaan yang ditambahkan ke v2 —
> uji otorisasi, batas laju, aturan validasi — secara rutin tidak
> pernah di-backport ke v1 yang masih dipakai klien tertua, dan
> v1 terus menjawab di host yang sama, dengan data yang sama, di
> bawah aturan lama. Karena itu skill penemuan memperlakukan
> perluasan versi sebagai langkah inti: coba setiap bentuk rute
> yang terkonfirmasi di bawah awalan yang lebih lama, yang lebih
> baru, dan tanpa awalan, mencatat matriksnya dengan jujur. Sel
> kosong berarti belum teruji, bukan aman — dan v1 yang hidup di
> samping v2 yang mengeras adalah temuan yang bisa diandalkan.

```mermaid
flowchart TD
    A["A route is confirmed under v2"]
    B["Try the same shape under v1"]
    C["Try the same shape with no prefix"]
    D["Try the same shape on sibling hosts in scope"]
    E["Record each cell: tested, hit, miss, or blocked"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## Dokumentasi dan OpenAPI: kontrak yang dituliskan

> **Ide besar:** OpenAPI adalah kontrak sebagai berkas yang bisa
> dibaca mesin — yang berarti ia bisa diperiksa melawan API yang
> hidup, dan perbedaannya adalah temuan.

Kontrak yang menjadi sandaran program seharusnya bisa dibaca oleh program itu
sendiri. Itulah <mark>OpenAPI</mark>: sebuah spesifikasi — format buku aturan publik
— untuk menjelaskan API REST dalam satu dokumen terstruktur, biasanya JSON atau
kerabat dekatnya YAML. Ia menyatakan servernya, setiap jalur, setiap metode pada
setiap jalur, parameter yang diterima masing-masing, bentuk permintaan dan respons,
dan skema keamanan yang menjaganya. Serahkan ke alat dan ia bisa membangkitkan kode
klien; serahkan ke penguji dan ia adalah peta — *bila* ia benar.

API yang dibangun di atas kerangka kerja umum sering menerbitkan dokumen di alamat
yang bisa diprediksi; skill penemuan menyimpan daftar standarnya:

| Pola lokasi | Yang tinggal di sana |
|---|---|
| `/openapi.json` | Dokumen OpenAPI, bentuk JSON — jalur modern paling umum |
| `/openapi.yaml` | Dokumen yang sama dalam bentuk YAML |
| `/swagger.json` | Nama era Swagger yang lebih lama untuk ide yang sama |
| `/api-docs` | Bawaan kerangka kerja umum untuk dokumen |
| `/docs` atau `/swagger-ui/` | Dokumentasi yang dirender atau interaktif, yang menamai atau menyiratkan dokumen di belakangnya |

(Swagger adalah nama yang lebih lama dari keluarga spesifikasi yang sama.)
Pemeriksaan yang sama berulang di bawah setiap awalan dasar yang dipakai API —
dokumen di `/v1/openapi.json` sama petanya dengan yang di akar.

Dua disiplin mengatur dokumen setelah ditemukan, keduanya langsung dari skill.
Pertama, **arsipkan sebagai bukti**: simpan berkas mentahnya dan perlakukan sebagai
potret bertanggal, karena API yang hidup mungkin sudah bergerak. Kedua, **bandingkan
dengan kenyataan**: tandai setiap operasi sebagai hanya-dinyatakan, hanya-diamati,
atau keduanya. Dokumen adalah hipotesis; API yang hidup adalah kebenarannya.
Dinyatakan tetapi tidak bisa dijangkau adalah dokumentasi mati. Diamati tetapi tidak
dinyatakan — endpoint yang dipanggil aplikasi yang tidak pernah disebutkan kontrak —
adalah tangkapan paling berharga fase penemuan, karena permukaan tak terdokumentasi
tak diawasi siapa pun.

> [!CAUTION]
> Menemukan spesifikasi bukanlah menemukan izin. Apakah endpoint
> skema boleh ditanya sama sekali adalah pertanyaan ruang
> lingkup, dicatat sebelum pekerjaan aktif dimulai — dan
> spesifikasi yang disajikan dalam produksi sendiri adalah
> catatan pertahanan: peta pintu itu, diserahkan kepada siapa pun
> yang meminta, layak berada di belakang kontrol akses yang sama
> dengan pintunya, atau di luar produksi sama sekali.

## Belokan keamanan: di mana REST rusak

> **Ide besar:** Kegagalan REST bukanlah kerusakan desain — mereka
> adalah janji desain, yang ditepati klien dan diam-diam
> dijatuhkan server.

Semua di atas adalah kontrak sebagaimana dirancang. Sekarang jalanilah sebagai
penguji. Pola di keempat kegagalan: klien resmi berperilaku indah — ia hanya meminta
benda milik penggunanya sendiri, mengetuk dengan kecepatan manusia, menyajikan
tokennya dengan sopan. Server, yang dibangun melawan klien itu, sering tidak
memeriksa apa pun yang tidak pernah dilanggar klien. Keahlian penyerang adalah
membentuk permintaan yang tidak pernah dibentuk klien itu.

### Otorisasi tingkat objek yang rusak: ini milik siapa?

> **Ide besar:** Sudah masuk membuktikan siapa Anda; ia tidak
> mengatakan apa pun tentang apakah objek ini milik Anda — dan
> server yang hanya memeriksa yang pertama memiliki bug serius
> paling umum pada API.

Kembali ke pertukaran yang dikerjakan. Permintaan terautentikasi — yang membawa
token sah untuk pengguna 41 — meminta sumber daya berdasarkan nama:

```bash
curl -s -i -H "Accept: application/json" -H "Authorization: Bearer TOKEN-OF-USER-41" https://api.example.com/v1/users/42
```

Alamat menamai pengguna 42. Token itu milik pengguna 41. Dua pertanyaan berbeda kini
berdiri di depan server:

1. **Autentikasi** — apakah pemanggil ini benar-benar pengguna 41?
   Token yang menjawabnya.
2. **<mark>Otorisasi</mark>** — bolehkah pengguna 41 melihat
   catatan pengguna 42? Hanya pemeriksaan di sisi server — pemilik
   token melawan pemilik objek — yang bisa menjawabnya.

<mark>Otorisasi tingkat objek yang rusak</mark> adalah kegagalan pemeriksaan kedua
itu: server memverifikasi pemanggil adalah *seseorang* lalu menyajikan objek *milik
siapa pun*, karena pengenal dalam alamat — si `42` — diterima atas dasar percaya. Ia
adalah bentuk API dari cacat yang disebut pekerjaan web lama IDOR (insecure direct
object reference): otorisasi yang seharusnya berdiri di antara orang asing dan objek
itu tidak pernah ditulis. Ia memuncaki daftar risiko API dari tahun ke tahun karena
alasan sederhana: pengenal bisa diprediksi. Jika alamat pengguna 41 sendiri adalah
`/users/41`, maka `/users/42` bukanlah tebakan — ia adalah aritmetika.

Pengujian yang jujur itu kecil dan ketat:

- Pakai **dua akun uji milik Anda sendiri**, pada tingkat hak
  istimewa yang sama. Akun A membaca objeknya sendiri: garis dasar.
- Akun A lalu meminta objek akun B, tidak mengubah apa pun selain
  pengenalnya. Penerimaan — data B di tangan A — adalah bukti
  yang lengkap. Berhenti di sana.
- Jangan pernah menjalankan pengujian terhadap pengenal pengguna
  nyata. Akun uji kedua membuktikan cacat itu sepenuhnya; catatan
  orang asing menambah kerugian, bukan bukti.

```diff
- The request carried a valid login, so serving the record was correct
+ Authentication proved who asked; only an ownership check may decide whether they get it
```

> [!WARNING]
> Bentuk yang sama berulang di setiap tingkat penyusunan bersarang.
> `/users/42/orders/7` menanyakan apakah pesanan 7 milik pengguna
> 42 *dan* apakah pemanggil boleh membaca pengguna 42; menukar
> salah satu angka adalah pengujiannya sendiri. Pengenal buram —
> string panjang yang terlihat acak alih-alih angka berhitung —
> memperlambat tebakan tetapi tidak memperbaiki apa pun: string
> itu tetap bepergian dalam alamat dan tautan bersama, dan ketika
> ia bocor, hanya pemeriksaan kepemilikan yang berdiri.

### Paparan data berlebih: jawaban yang tidak dipangkas siapa pun

> **Ide besar:** Aplikasi menampilkan empat kolom; API mengirim
> empat belas — dan respons mentah, bukan layar, adalah yang
> dibaca penyerang.

Ingat sifat permisif JSON. Endpoint yang dibangun untuk satu layar sering menjawab
dengan seluruh catatan server untuk objek itu, karena membuat serial seluruh catatan
adalah kode yang paling mudah ditulis, dan klien hanya menampilkan kolom yang
dibutuhkannya. Layar menunjukkan nama dan avatar; respons mentah membawa email,
nomor telepon, penanda internal, mungkin kolom khusus staf. Itulah <mark>paparan
data berlebih</mark>: API mengirim lebih dari yang dibutuhkan klien yang meminta,
memercayai klien untuk menyaring — dan penyerang adalah klien yang tidak menyaring
apa pun.

Jangan pernah menilai endpoint dari yang ditampilkan aplikasi. Nilailah dari
respons mentahnya:

```bash
curl -s -H "Accept: application/json" -H "Authorization: Bearer TOKEN-OF-USER-41" https://api.example.com/v1/users/41 | jq .
```

Baca setiap kolom catatan akun uji *Anda sendiri* dan tanyakan, untuk masing-masing:
apakah layar yang memakai endpoint ini menampilkannya, atau membutuhkannya? Kolom
tanpa jawaban adalah temuannya. Perbaikan itu milik server: bentuklah setiap jawaban
sesuai yang dibutuhkan pemanggilnya, kolom demi kolom, alih-alih menyerahkan catatan
dan berharap.

### Batas laju yang hilang: pintu yang tidak pernah menghitung

> **Ide besar:** Manusia mengetuk beberapa kali semenit; skrip
> mengetuk sepuluh ribu — dan API yang tidak pernah menghitung
> tidak bisa membedakannya.

Tidak ada dalam desain REST yang membatasi seberapa *sering* klien boleh meminta.
Batas itu adalah mekanisme terpisah yang disengaja: sebuah <mark>batas laju</mark>,
hitungan permintaan per pemanggil per jendela waktu, yang melampauinya server
menjawab 429. Di mana batas itu hilang, perbedaan antara manusia dan skrip
menghilang, dan beberapa kerugian masuk:

- **Enumerasi.** Kegagalan otorisasi di atas buruk dengan satu
  pengenal yang ditukar; tanpa batas, penyerang menelusuri *setiap*
  pengenal — 1, 2, 3, ke atas — dan memanen koleksinya.
- **Tebakan kredensial.** Endpoint pemeriksa kode tanpa batas
  menerima tebakan dengan kecepatan mesin: kode konfirmasi enam
  digit adalah sejuta kemungkinan — bukan apa-apa bagi skrip,
  keabadian bagi manusia.
- **Biaya dan kelelahan.** Setiap permintaan membelanjakan kerja
  server. Tanpa hitungan, satu pemanggil bisa membelanjakan
  semuanya — penolakan layanan yang tidak butuh botnet.

Skill penemuan bertemu batas itu dari sisi lain: ketika penyelidikan menghasilkan
429, itulah batas yang mengumumkan dirinya — catat, mundur, dan tetaplah di dalam
plafon permintaan yang diizinkan, karena batas ruang lingkup mengikat penguji
terlebih dahulu. Menguji apakah batas *ada* dilakukan dengan lembut: semburan kecil
yang terhitung terhadap endpoint akun uji, mengamati 429 pertama — tidak pernah
banjir. Keahlian mendalamnya milik daun terencana
`rate-limits-and-abuse` di ranting auth-on-apis.

### Autentikasi pada setiap permintaan: token di header

> **Ide besar:** Ketiadaan keadaan memindahkan seluruh beban
> identitas ke satu header, diperiksa segar pada setiap permintaan
> — jadi pemeriksaan itu sebaiknya nyata, setiap kali.

Kegagalan terakhir adalah jembatan yang dijanjikan sebelumnya. API tanpa keadaan
menerima bukti pemanggilnya dalam header
`Authorization`, paling umum sebagai <mark>token Bearer</mark> —
token yang kepemilikannya saja memberi kewenangan, seperti tiket penitipan mantel
menebus mantel siapa pun yang menyerahkannya:

```http
GET /v1/users/41 HTTP/1.1
Host: api.example.com
Accept: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9
```

Semua yang diminta desain ini dari server, ia minta pada setiap permintaan: Apakah
token ini asli — ditandatangani kami, tidak diubah, tidak kedaluwarsa? Apakah ia
*jenis* token yang tepat untuk panggilan API? Apakah pemiliknya diizinkan objek ini
— pertanyaan kegagalan pertama, tiba lagi pada setiap panggilan? Kegagalan bab JWT
adalah yang terjadi ketika pertanyaan pertama dijawab dengan ceroboh; kegagalan
pertama bab ini adalah yang terjadi ketika pertanyaan ketiga tidak pernah diajukan.
Kunci API — rahasia berumur panjang untuk program, bukan manusia — membawa beban
yang sama dengan perlindungan yang lebih sedikit; pembahasan penuhnya menunggu di
daun terencana
`api-keys-tokens-and-authorization`.

> [!TIP]
> Ketika Anda bertemu API baru, header adalah ringkasan jujur
> tercepat tentang postur keamanannya. Token pada setiap rute, 401
> yang menamai skema yang diharapkan, 403 yang berbeda bersih
> darinya — itulah pintu yang pemeriksaannya dirancang. Rute yang
> menjawab sama dengan header dihapus, atau token yang diterima
> lama melewati kedaluwarsanya, menceritakan kisah sebaliknya.

```mermaid
flowchart TD
    A["A request arrives, carrying a token"]
    B{"Is the token genuine and unexpired?"}
    C["401 - identity not proven"]
    D{"May this caller touch this object?"}
    E["403 - or a careful 404"]
    F{"Is this caller within the rate limit?"}
    G["429 - slow down"]
    H["Serve exactly the fields this caller needs"]
    A --> B
    B -->|"no"| C
    B -->|"yes"| D
    D -->|"no"| E
    D -->|"yes"| F
    F -->|"no"| G
    F -->|"yes"| H
```

Diagram alir itu adalah bab ini dalam satu gambar: empat pemeriksaan, berurutan,
pada setiap permintaan — dan setiap kegagalan di atas adalah satu pemeriksaan yang
hilang dari versi server nyata atasnya.

## Membaca API yang belum pernah Anda lihat: bab ini sebagai metode

> **Ide besar:** Kata benda, kata kerja, kode, dan dokumen — dibaca
> dalam urutan itu, API yang tidak dikenal menjelaskan dirinya
> sebelum pengujian apa pun dimulai.

Tarik benang-benangnya bersama ke dalam urutan yang benar-benar dikerjakan skill
penemuan — bab yang baru Anda baca *adalah* metode pengintaian itu, diperlambat
untuk pengajaran:

1. **Bekukan ruang lingkup.** Host, versi, teknik, batas, dan
   akun secara tertulis, sebelum langkah aktif apa pun.
2. **Kumpulkan secara pasif.** Dokumentasi, kode publik,
   spesifikasi terarsip, nama yang diungkap DNS dan sertifikat.
   Setiap kandidat dicatat dengan sumbernya; belum ada yang
   diselidiki.
3. **Amati klien yang sesungguhnya.** Jalankan aplikasi melalui
   perjalanannya dan tangkap lalu lintasnya: inventaris benih
   endpoint yang dipakai sistem itu sendiri — sebelum masuk,
   setelah masuk, dan setelah keluar, ketiganya dibandingkan.
4. **Pulihkan kontraknya.** Periksa alamat spesifikasi standar di
   bawah setiap awalan; arsipkan yang menjawab; bandingkan
   operasi yang dinyatakan melawan yang diamati.
5. **Perluas dengan hati-hati.** Metode per rute, versi per
   bentuk, host per rute — satu variabel dalam satu waktu, di
   dalam laju yang diizinkan, dengan sidik jari jalur kontrol
   dicatat dahulu agar temuan nyata bisa dibedakan dari
   penangkap-semua.
6. **Petakan parameternya, lalu serahkan dengan jujur.** Paginasi,
   penyaringan, pengurutan, pemilihan kolom — tulisan kecil
   string kueri, per endpoint. Entri terkonfirmasi, mungkin, dan
   spekulatif tetap terpisah; yang tidak diketahui dicantumkan
   dengan alasannya; permukaan admin, ekspor, massal, dan warisan
   ditandai terlebih dahulu.

> [!NOTE]
> Perhatikan apa yang tidak pernah dilakukan metode ini: ia tidak
> pernah mengacaukan peta dengan wilayahnya, atau wilayah dengan
> izinnya. Inventaris adalah bukti — setiap entri menyebut
> tangkapan, berkas, atau penyelidikan asalnya — dan fase
> otorisasi yang mengikuti menurunkan pemeriksaannya sendiri.

## Sumber & referensi

- **RFC 9110 — HTTP Semantics.** Buku aturan terkini untuk
  protokol itu sendiri: metode dan janjinya (keamanan,
  idempotensi), kode status dan keluarganya, dan kolom header
  yang dipakai bab ini.
- **Roy T. Fielding, *Architectural Styles and the Design of
  Network-based Software Architectures* (2000).** Disertasi yang
  menamai dan mendefinisikan REST — sumber daya, ketiadaan
  keadaan, dan antarmuka seragam.
- **The OpenAPI Specification.** Buku aturan untuk dokumen
  kontrak: apa yang boleh dinyatakan deskripsi OpenAPI tentang
  jalur, operasi, parameter, respons, dan skema keamanan.
- **Referensi lengkap untuk bab ini:**
  [Arsenal/api/api-discovery-recon/SKILL.md](../../../Arsenal/api/api-discovery-recon/SKILL.md)
  — alur penemuan, pemulihan spesifikasi, perluasan metode dan
  versi, dan disiplin bukti dalam kedalaman operator. Skill
  saudaranya di bawah `Arsenal/api/` memiliki pembahasan mendalam
  tentang keempat kegagalan belokan keamanan.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
