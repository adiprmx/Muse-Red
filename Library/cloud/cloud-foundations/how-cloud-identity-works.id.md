# Cara Kerja Identitas Cloud: Siapa Anda Ketika Tidak Ada yang Milik Anda

*Anda di sini: Library ▸ Cloud & Kubernetes ▸ Fondasi Cloud — naik ke [indeks Fondasi Cloud](README.id.md) · [cabang Cloud](../README.id.md) · [pintu depan Library](../../README.id.md)*
**Tingkat:** <kbd>Mendalami</kbd> — mengasumsikan fondasi batang (bab Library 01–03); setiap istilah baru tetap dijelaskan saat pertama kali dipakai.

```mermaid
flowchart LR
    A["Library"] --> B["Cloud and Kubernetes"]
    B --> C["Cloud Foundations"]
    C --> D["How Cloud Identity Works"]
```

Dari fondasi Anda mengetahui apa itu server: komputer yang menunggu permintaan
dan menjawabnya. Cloud dimulai dengan satu putaran sederhana — server itu bukan
milik Anda. Ia berada di gedung yang tidak akan pernah Anda masuki, dimiliki
perusahaan yang namanya tertera di tagihan, bukan di akta di laci Anda. Namun
ketika sesuatu berjalan salah di dunia sewaan itu, para penyelidik tidak pernah
bertanya "mesin mana yang gagal?" Mereka mengajukan pertanyaan yang sama dengan
yang diajukan seluruh Library ini: *siapa yang melakukan ini, dan apa yang boleh
mereka lakukan?* Di cloud pertanyaan itu justru lebih penting, bukan kurang,
karena tidak ada pintu kantor untuk dikunci dan tidak ada kabel untuk dicabut.
Yang ada hanyalah <mark>identitas</mark> — nama yang dipakai seseorang, program,
atau mesin untuk bertindak — dan izin tertulis yang melekat pada nama itu. Bab
ini membangun ide tersebut perlahan: apa yang sebenarnya Anda sewa, di mana
tanggung jawab Anda berakhir dan tanggung jawab penyedia dimulai, siapa para
aktornya, bagaimana izin dituliskan, berapa lama kunci bertahan, bagaimana
identitas tiba dari luar, di mana mesin menyimpan identitasnya sendiri,
bagaimana privilese tumbuh dengan berjalan melintasi graf izin, dan bagaimana
pembela mengawasi semuanya di dalam ingatan cloud.

> [!NOTE]
> **Sekilas:** Di cloud Anda menyewa komputer, penyedia
> mengamankan gedungnya, dan identitas adalah perimeter yang
> sesungguhnya — setiap tindakan dilakukan oleh prinsipal, di
> bawah kebijakan, dengan kredensial, dan setiap tindakan itu
> dituliskan.
> - Pembagiannya: penyedia mengamankan dunia fisik dan platform
>   di bawahnya; Anda mengamankan identitas, izin, dan data
>   yang Anda letakkan di atasnya.
> - Para aktornya: pengguna, peran, akun layanan, dan identitas
>   terkelola — manusia maupun beban kerja sama-sama bertindak
>   sebagai prinsipal.
> - Bentuk bahayanya: kunci berumur panjang yang tidak pernah
>   kedaluwarsa, kebijakan yang memberi lebih dari kebutuhan
>   pekerjaan, atau endpoint metadata yang menyerahkan
>   identitas mesin kepada siapa pun yang meminta.

**Sebelum mulai:** Anda perlu fondasi batang terlebih dahulu —
[02 · Jaringan, sistem, dan
identitas](../../02-foundations-networks-systems-and-identity.id.md), tempat
identitas dari nol dibahas: apa itu akun, apa yang dibuktikan autentikasi, dan
bagaimana otorisasi berbeda darinya. Bab 01 dan 03 di folder akar Library yang
sama juga membantu. Semua hal khusus cloud — prinsipal, kebijakan, federasi,
metadata — dijelaskan dengan kata-kata biasa saat pertama kali dipakai di sini.
Anda juga memerlukan izin: semua isi bab ini ditulis untuk akun cloud yang Anda
miliki sendiri atau yang secara eksplisit masuk dalam ruang lingkup Anda.

> [!CAUTION]
> **Gerbangnya:** Akun cloud adalah batas kepemilikan milik
> orang lain — ID akun adalah garis pagar, bukan saran. Uji
> hanya akun yang Anda miliki atau yang masuk dalam ruang
> lingkup Anda, secara tertulis, sebelum langkah aktif pertama.

**Referensi lengkap:** bab ini adalah panduan berjalan;
referensi lengkap dan padat yang menjadi sumbernya — katalog eskalasi privilese,
varian penyalahgunaan metadata, peta pivot lintas akun, dan permukaan serangan
per penyedia — adalah berkas skill:
[Arsenal/cloud/offensive-cloud/SKILL.md](../../../Arsenal/cloud/offensive-cloud/SKILL.md).
Ketika bab ini berjalan di satu jalur, skill itulah tempat seluruh petanya
berada.

## Pertama, gerbang izin — dengan kata-kata sederhana

> **Ide besar:** Akun cloud adalah batas kepemilikan, dan ruang
> lingkup tertulis adalah satu-satunya hal yang mengubah
> penyeberangannya menjadi pengujian.

Sebelum konsol mana pun dibuka, sang operator — penguji berwenang dalam kisah
ini — mencatat pekerjaan itu secara tertulis:

| Field | What to record |
|---|---|
| Accounts | Every in-scope account, subscription, or project ID, in full |
| Starting principals | Each credential or role provided, and who issued it |
| Permitted actions | Read-only enumeration only, or active proof, stated plainly |
| Prohibited actions | Anything destructive, billable at scale, or touching other tenants |
| Cross-account rules | Whether pivoting into a second in-scope account may be shown or only mapped |
| Data rules | Proof markers only; no bulk download, no personal data kept |
| Time window | Approved testing hours, and the timezone used in the logs |
| Cost guardrails | Resource types that may not be created, regions allowed, spend alerts |
| Emergency contact | Who can revoke credentials and halt testing, and how to reach them |
| Evidence location | Where raw API output and notes will be stored |

Aturan yang mengikuti catatan itu, dalam bahasa sehari-hari:

- Kredensial yang Anda *temukan* tidak memperluas ruang
lingkup Anda. Kunci yang ditemukan di bucket penyimpanan, citra diska, atau
repositori adalah milik akun apa pun yang memilikinya; jika akun itu tidak ada
dalam daftar di atas, berhenti dan tanyakan — jangan mengujinya.
- Akun bersama dan akun vendor berada di luar ruang lingkup
kecuali disebutkan namanya. Memetakan hubungan kepercayaan adalah satu tindakan;
menjalankannya adalah tindakan lain, dan hanya yang kedua yang memerlukan
otorisasi pihak ketiga itu sendiri.
- Akun manajemen, akun penagihan, dan penyedia identitas adalah
keputusan ruang lingkup yang terpisah, tidak pernah dianggap ikut serta secara
tersirat.
- Setiap langkah aktif harus dapat diatribusikan: bekerja
sebagai prinsipal uji yang disediakan, beri tag pada sumber daya yang dibuat
dengan pengenal penugasan, dan simpan catatan tindakan bertanda waktu.
- Utamakan bukti yang dapat dibalik. Ambil peran itu dan
langsung tunjukkan identitas pemanggil yang baru; pasang kebijakan uji yang
tidak berbahaya lalu lepaskan; buat sumber daya sekali pakai yang bertanda,
hapus di sesi yang sama, dan verifikasi penghapusannya dengan pembacaan
lanjutan.
- Jika satu langkah akan menciptakan akses menetap — pengguna
baru, kunci baru, atau kepercayaan baru — utamakan simulasi, dan lanjutkan hanya
bila ruang lingkup secara eksplisit mengizinkan bukti persistensi.

Satu pembedaan yang perlu ditanamkan dalam pikiran sebelum kita mulai. Kebijakan
yang *tampak* berprivilese berlebih adalah petunjuk, bukan temuan. Temuan ada
hanya ketika prinsipal awal, pernyataan kebijakan persis yang memungkinkan
langkah itu, tindakan yang ditunjukkan, dan privilese yang dihasilkan semuanya
tercatat. Skill menyatakannya sebagai prinsip intinya, dan bab ini memegang
garis yang sama sepanjang jalan.

```diff
- A policy that looks over-privileged is a finding
+ A finding records the principal, the enabling statement, the demonstrated action, and the resulting privilege
```

## Menyewa komputer: apa sebenarnya "cloud" itu

> **Ide besar:** Cloud bukanlah tempat di langit — ia adalah
> komputer milik orang lain, disewa per menit, dijalankan
> lewat API.

Singkirkan pemasarannya dan cloud adalah perjanjian sewa. Sebuah penyedia — tiga
nama yang paling sering Anda temui adalah <mark>AWS</mark> (Amazon Web
Services), <mark>Microsoft Azure</mark>, dan <mark>Google Cloud</mark> (GCP) —
memiliki gedung-gedung raksasa penuh komputer, diska, dan kabel jaringan. Anda
menyewa irisan dari kapasitas itu: mesin virtual yang berperilaku seperti server
kecil, bucket yang berperilaku seperti folder tanpa akhir, basis data yang
berperilaku seperti basis data yang tidak perlu Anda pasang. Anda membayar per
menit atau per permintaan, dan Anda dapat mengembalikan irisan itu kapan pun
Anda mau.

Dua konsekuensi menyewa membentuk segala hal lain dalam bab ini.

Pertama, Anda tidak pernah menyentuh mesinnya. Tidak ada kibor untuk dicolokkan
dan tidak ada tombol daya untuk ditekan lama. Setiap interaksi berjalan melalui
<mark>API</mark> — kumpulan permintaan terstruktur yang diterima sebuah layanan
lewat jaringan — atau melalui konsol web dan perkakas baris perintah yang
sendiri hanyalah klien API berbaju lebih rapi. API yang mengonfigurasi
lingkungan disebut <mark>bidang kendali</mark> (control plane): membuat mesin,
memasang diska, menyunting izin. Lalu lintas yang mengalir melalui hal-hal yang
Anda bangun — membaca objek dari bucket, mengueri basis data Anda — adalah
<mark>bidang data</mark> (data plane). Pegang pasangan istilah itu; eskalasi di
cabang ini hampir selalu terjadi di bidang kendali, sementara dampaknya mendarat
di bidang data.

Kedua, menyewa berarti batas "sistem Anda" bukan lagi gedung atau jaringan milik
Anda. Puluhan irisan pelanggan dapat berbagi satu host fisik. Yang memisahkan
irisan Anda dari irisan orang asing bukanlah dinding — melainkan perangkat lunak
penyedia yang memeriksa, pada setiap panggilan API, *identitas mana yang
meminta* dan *apakah identitas itu diizinkan*. Pemeriksaan itulah keseluruhan
permainannya; sisa bab ini adalah cara pemeriksaan itu bekerja dan cara ia
gagal.

Bentuk-bentuk penyewaan, dibandingkan:

| What you rent | Plain-words picture | Who manages the machine itself |
|---|---|---|
| Virtual machine | A whole small computer, yours to administer | You patch and run the operating system |
| Managed service | A database, queue, or bucket that just works | The provider runs it; you configure and use it |
| Function | A snippet of code that runs when called | The provider runs everything except your code |
| Container platform | Your packed-up application, run at scale | Shared: provider runs the platform, you ship the boxes |

## Pembagian tanggung jawab bersama

> **Ide besar:** Penyedia mengamankan gedungnya; kunci dan
> izin Anda adalah milik Anda — kebanyakan kegagalan cloud
> terjadi di sisi Anda dari garis yang digambar penyedia
> dengan jelas.

Setiap penyedia besar menerbitkan versi tawar-menawar yang sama, biasanya
disebut <mark>model tanggung jawab bersama</mark> (shared responsibility model).
Penyedia bertanggung jawab atas keamanan *dari* cloud: gedung fisik, perangkat
keras, jaringan, dan lapisan perangkat lunak yang memisahkan irisan satu
pelanggan dari pelanggan lain. Anda bertanggung jawab atas keamanan *di dalam*
cloud: identitas yang Anda buat, izin yang Anda berikan, data yang Anda simpan,
dan konfigurasi yang Anda pilih. AWS menyatakan pembagian itu persis dengan
kata-kata tersebut dalam dokumentasi tanggung jawab bersamanya; Microsoft dan
Google menerbitkan versi mereka sendiri atas pembagian yang sama untuk Azure dan
Google Cloud.

| The provider secures | You secure |
|---|---|
| Physical buildings, guards, and cameras | The accounts and identities you create |
| Servers, disks, and network hardware | The permissions each identity is granted |
| The virtualisation layer between customers | The data you store and who may read it |
| The managed platform's own software | Your configuration choices on that platform |
| Patching the provider's own services | Patching the operating systems you run |
| The availability of the service itself | The keys and credentials you issue and keep |

Baca kembali kolom sebelah kanan itu. Hampir setiap kebocoran cloud yang
terkenal tinggal di sana: bucket penyimpanan yang dibiarkan dapat dibaca publik
karena pilihan konfigurasi, kunci akses yang dipasang di repositori publik,
peran yang diberi jauh lebih banyak daripada kebutuhan pekerjaannya. Dalam
kisah-kisah itu tidak satu pun penyerang mengalahkan gedung penyedia. Mereka
berjalan melewati pintu yang dibiarkan terbuka oleh *pelanggan* — itulah mengapa
Library ini mengajarkan identitas sebelum mengajarkan apa pun di cabang ini.

```diff
- The cloud is secure because the provider is big
+ The provider secures the building; your keys and permissions are yours
```

> [!IMPORTANT]
> Pembagian itu bergerak mengikuti bentuk layanan. Sewa mesin
> virtual mentah dan sistem operasinya adalah tanggung jawab
> Anda untuk ditambal. Sewa basis data terkelola dan penyedia
> menambal mesinnya — tetapi akun, kata sandi, dan aturan akses
> pada basis data itu tetap milik Anda. Sebelum menilai layanan
> mana pun, sebutkan di sisi garis mana setiap lapisan berada;
> berdebat tentang kegagalan tanpa peta itu adalah cara
> laporan menjadi salah.

Konsekuensi kedua yang lebih senyap: karena penyedia menjalankan platformnya,
penyedia juga *melihat* platform itu. Setiap panggilan bidang kendali adalah
peristiwa, tercatat dalam log audit yang dapat Anda baca. Log itu — ingatan
cloud — adalah kandang sang pembela, dan bagian terakhir bab ini didedikasikan
untuknya.

## Identitas adalah perimeter yang sesungguhnya

> **Ide besar:** Ketika tidak ada kantor dan tidak ada jaringan
> milik sendiri, pertanyaan "siapa yang meminta, dan bolehkah
> mereka?" menjadi dinding itu sendiri.

Pemikiran keamanan lama menggambar sebuah <mark>perimeter</mark> — batas,
biasanya tepi jaringan dengan firewall di atasnya — dan memercayai apa pun yang
berada di dalamnya. Cloud melarutkan gambaran itu. Mesin sewaan Anda mungkin
tidak memiliki "dalam" yang berarti: bucket penyimpanan memang dirancang untuk
dicapai lewat internet publik, API dipanggil dari mana pun pemanggilnya berada,
dan beban kerja di satu akun berbicara dengan basis data di akun lain. Yang
tetap dimiliki setiap interaksi itu, tanpa kecuali, adalah identitas yang
membuat permintaan dan kebijakan yang memutuskan jawabannya.

Jadi definisi kerja untuk seluruh cabang ini:

- <mark>Autentikasi</mark> menjawab *siapa yang meminta* —
kredensial yang dihadirkan membuktikan identitas, seperti yang pertama kali
dibingkai bab 02 batang.
- <mark>Otorisasi</mark> menjawab *apa yang boleh dilakukan
identitas itu* — kebijakan yang melekat padanya dievaluasi, dan permintaan
diizinkan atau ditolak.
- <mark>Izin efektif</mark> adalah apa yang tersisa setelah
setiap kebijakan yang berlaku menyampaikan pendapatnya — sering sangat berbeda
dari apa yang tampak diberikan oleh satu dokumen kebijakan mana pun.

Istilah ketiga itu layak dijeda. Kekuasaan nyata prinsipal tidak pernah dibaca
dari satu dokumen. Kebijakan identitas memberi; kebijakan sumber daya — aturan
yang ditulis pada bucket atau kunci itu sendiri — dapat memberi atau menolak
secara mandiri; batasan dan kebijakan seorganisasi dapat membatasi jangkauan
pemberian mana pun. Skill menyebut membaca satu kebijakan lalu berhenti sebagai
jebakan evaluasi paling umum di ketiga penyedia, dan memang demikian: konsol
menampilkan kebijakan yang terpasang, bukan izin efektif, dan celah di antara
kedua pandangan itulah tempat temuan eskalasi tinggal.

```mermaid
flowchart TD
    A["A request arrives at a cloud API"]
    B["Who is asking - the principal"]
    C["What credential proves it"]
    D["Evaluate every applicable policy"]
    E{"Allowed or denied"}
    F["The action runs"]
    G["The request is refused"]
    H["Either way - the call is written to the audit log"]
    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"allowed"| F
    E -->|"denied"| G
    F --> H
    G --> H
```

> [!NOTE]
> Perhatikan kotak terakhir. Diizinkan atau ditolak, panggilan
> itu tetap dituliskan. Identitas sebagai perimeter berarti
> identitas juga merupakan jejak bukti — fakta yang menjadi
> dasar bagian sang pembela.

## Prinsipal: siapa (atau apa) yang bertindak

> **Ide besar:** Prinsipal adalah identitas apa pun yang dapat
> bertindak — seseorang, program, atau mesin — dan di cloud
> kebanyakan prinsipal bukanlah manusia sama sekali.

Aktor dalam permintaan cloud disebut <mark>prinsipal</mark>. Manusia adalah
prinsipal, tetapi mereka minoritas. Setiap mesin virtual, fungsi, dan kontainer
yang perlu membaca bucket atau memanggil API juga bertindak di bawah
identitasnya sendiri, karena API akan mengajukan pertanyaan yang sama kepadanya.
Keluarga-keluarganya, dengan kata-kata sederhana, beserta nama masing-masing
penyedia untuk mereka — skill menekankan kosakata penyedia dalam bukti, karena
peran, penugasan peran, dan ikatan adalah tiga objek berbeda dalam tiga sistem
berbeda:

| Principal kind | Plain-words picture | AWS name | Azure name | GCP name |
|---|---|---|---|---|
| Human user | A person with a login | IAM user | Entra ID user | Google account |
| Assumed role | A hat a principal puts on for a while | IAM role | Role assignment on a scope | Service account impersonation |
| Workload identity | The identity a machine or app runs as | IAM role on an instance profile | Managed identity | Service account |
| Service account | A login that belongs to an application, not a person | IAM role or user for a service | Service principal | Service account |
| Federated identity | An outsider vouched in by a trusted issuer | Federated session via an identity provider | Federated identity credential | Workload identity pool identity |

<mark>Peran</mark> (role) bukanlah seseorang dan bukan pula login. Ia adalah
bundel izin dengan lembar pendaftaran — kebijakan kepercayaan — yang menyatakan
siapa yang boleh memakainya. Prinsipal *mengambil* (assume) sebuah peran,
menerima kredensial sementara untuknya, dan bertindak dengan izin peran itu
sampai sesinya kedaluwarsa. Peran adalah cara cloud memilih pekerjaan dilakukan:
tidak ada identitas permanen untuk pekerjaan itu, hanya topi yang diambil dan
diletakkan kembali.

<mark>Akun layanan</mark> (service account) adalah identitas yang dimiliki
sebuah aplikasi. Pekerjaan pencadangan malam, server web, jalur penyebaran —
masing-masing harus bertindak sebagai dirinya sendiri, dengan tepat izin yang
dibutuhkan pekerjaannya, sehingga tindakannya dapat diatribusikan kepadanya dan
komprominya dibatasi oleh pemberiannya.

<mark>Identitas terkelola</mark> (managed identity) adalah penyempurnaan yang
dijalankan penyedia atas ide yang sama, dinamai demikian di Azure dan
dicerminkan semangatnya di tempat lain: platform itu sendiri menerbitkan dan
merotasi kredensial beban kerja, sehingga tidak ada manusia yang pernah memegang
— atau membocorkan — berkas kunci untuknya. Di mana identitas terkelola ada,
kunci akun layanan yang tersimpan biasanya adalah sisa lama yang layak
dipertanyakan.

> [!WARNING]
> Identitas bawaan adalah jebakan yang senyap. Penyedia membuat
> sebagian akun layanan secara otomatis — akun layanan Compute
> Engine bawaan di GCP adalah contoh buku teksnya — dan beban
> kerja yang dibiarkan berjalan sebagai akun bawaan mewarisi
> peran proyek luas apa pun yang dibawa akun itu. Skill
> memperlakukan "beban kerja mana yang berjalan sebagai akun
> bawaan" sebagai pernyataan radius ledakan untuk setiap
> temuan metadata, karena identitas mesin yang dicuri bernilai
> persis sebesar apa yang boleh dilakukan akunnya.

## Kebijakan: slip izin dalam bentuk tertulis

> **Ide besar:** Izin di cloud bukanlah perasaan atau jabatan —
> ia adalah dokumen tertulis, dievaluasi oleh mesin, dan
> dokumen itulah kebenaran dasarnya.

<mark>Kebijakan</mark> (policy) adalah dokumen terstruktur — biasanya JSON,
format teks berfield bernama yang diperkenalkan batang — yang menyatakan
tindakan apa yang boleh dilakukan prinsipal, pada sumber daya mana, dan kadang
dalam kondisi apa. *Tindakan* adalah satu operasi API, seperti membaca objek.
*Sumber daya* adalah hal yang dikenai tindakan, dinamai dengan
string pengenal yang panjang. Evaluasinya mekanis: permintaan tiba, kebijakan
dikumpulkan, jawaban jatuh dengan sendirinya. Tidak ada petugas untuk dirayu dan
tidak ada meja pengecualian.

Berikut satu dokumen kebijakan asli yang kecil dalam bentuk IAM AWS — JSON yang
valid secara sintaksis, sengaja dibentuk privilese-terkecil, memberikan akses
hanya-baca ke satu bucket penyimpanan bernama dan tidak ada yang lain:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadOneBucketOnly",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::example-reports-bucket",
        "arn:aws:s3:::example-reports-bucket/*"
      ]
    }
  ]
}
```

Bacalah seperti sang pengevaluasi membacanya:

- `Statement` adalah daftar slip izin individual; dokumen ini
membawa tepat satu. (`Version` di atasnya menamai revisi bahasa kebijakan — pola
baku dalam setiap kebijakan AWS.)
- `Effect` bernilai `Allow` — nilai lainnya adalah `Deny`, dan
penolakan eksplisit mengalahkan pemberian mana pun dalam evaluasi AWS.
- `Action` menamai dua operasi yang diberikan: membaca objek,
dan mendaftar isi bucket. Tidak ada yang lain.
- `Resource` menamai satu bucket itu, dan objek-objek di
dalamnya — dua baris karena bucket dan isinya dialamatkan secara berbeda. Tidak
ada wildcard lintas bucket, tidak ada layanan lain, tidak ada tindakan tulis
sama sekali.

Bentuk itu — satu pekerjaan, satu bucket, hanya baca — adalah <mark>privilese
terkecil</mark> (least privilege) dalam ukuran mini: setiap prinsipal memegang
tepat izin yang dibutuhkan pekerjaannya, dan tidak lebih. Bentuk lawannya sama
mudahnya dikenali: `Action` berupa `"*"`, `Resource` berupa `"*"`, pemberian
administrator. Ia kadang sah untuk administrator sejati. Dilekatkan pada beban
kerja atau jalur penyebaran "agar kesalahannya hilang", ia mengubah kompromi apa
pun atas prinsipal itu menjadi kompromi atas akunnya.

> [!TIP]
> Ketika Anda meninjau kebijakan, bacalah wildcard terlebih
> dahulu. `*` dalam daftar tindakan berarti "setiap operasi
> yang dimiliki layanan ini"; `*` dalam daftar sumber daya
> berarti "setiap hal dari jenis ini". Salah satunya saja
> adalah pertanyaan untuk diajukan dengan lantang. Keduanya
> bersamaan, pada prinsipal yang menjalankan kode atau
> menjawab permintaan, adalah bentuk temuan serius yang
> paling umum di cabang ini.

Ide dokumen yang sama memakai tiga dialek:

| Policy concept | AWS form | Azure form | GCP form |
|---|---|---|---|
| The grant document | Identity policy attached to a principal | Role definition assigned at a scope | Role bound in an allow policy |
| Who may wear a role | Trust policy on the role | Role assignment at a scope | Allow policy on the service account |
| The cap above grants | Permission boundary and SCP | Deny assignments, management-group inheritance | Deny policies, organisation policy constraints |
| The resource's own say | Resource policy on the bucket, key, or queue | Resource-scope assignments | Allow policy on the resource itself |

> [!NOTE]
> **Efektif, bukan terpasang.** Urutan evaluasi skill untuk
> AWS berjalan: penolakan eksplisit, lalu SCP organisasi, lalu
> batas izin, lalu kebijakan sesi, lalu kebijakan sumber daya,
> lalu kebijakan identitas. Azure mengurangi melalui
> `NotActions` dan penugasan penolakan; GCP mewarisi ikatan ke
> bawah dari organisasi ke folder ke proyek. Penyedianya
> berbeda; pelajarannya tidak — jangan pernah menandatangani
> temuan hanya dari satu dokumen.

## Kredensial: kunci berumur panjang versus yang sementara

> **Ide besar:** Bahaya kredensial diukur dalam waktu — kunci
> yang tidak pernah kedaluwarsa adalah rahasia yang hanya
> perlu bocor satu kali.

Identitas dibuktikan dengan <mark>kredensial</mark>, dan kredensial cloud datang
dalam dua keluarga besar dengan bentuk risiko yang berlawanan.

<mark>Kredensial berumur panjang</mark> adalah kunci yang tetap berlaku sampai
seseorang menghapusnya: pasangan kunci akses AWS milik pengguna IAM, berkas
kunci akun layanan GCP yang dapat diunduh, rahasia klien prinsipal layanan
Azure. Mereka sederhana dan mudah dipindahkan — dan justru di situlah bahayanya.
Mereka bekerja dari mana saja, mereka bertahan melewati perubahan kata sandi,
dan mereka ditemukan, lagi dan lagi, di repositori kode publik, citra diska, log
pembangunan, dan lampiran tiket. Mencabut kunci menghentikan penggunaan di masa
depan, tetapi skill mencatat kehalusan yang dilupakan penguji: mencabut kunci
berumur panjang tidak mencabut sesi yang sudah diterbitkan darinya — pencabutan
sesi adalah tindakan terpisah.

<mark>Kredensial sementara</mark> diterbitkan untuk satu sesi dan kedaluwarsa
dengan sendirinya: kredensial peran yang diambil, sesi masuk SSO, token yang
diterbitkan metadata. Umurnya berjalan dari menit hingga beberapa jam.
Kredensial sementara yang bocor adalah api dengan pemadam bawaan — tetap
berbahaya di dalam jendelanya, tidak berguna sesudahnya. Itulah mengapa penyedia
mendorong setiap beban kerja dan kebanyakan manusia ke arah peran dan federasi:
bukan karena kredensial sementara tidak dapat dicuri, tetapi karena pencurian
itu memiliki tenggat.

| Credential kind | Lifetime | Typical home | If it leaks |
|---|---|---|---|
| Access key / service account key file | Until deleted | A config file, a CI secret store, a laptop | Works from anywhere until revoked; the classic breach opener |
| Client secret on an app registration | Until rotated or expired by policy | Application configuration | Same shape: portable, quiet, long window |
| Assumed-role session credentials | Minutes to hours | Memory of the process that assumed the role | Expires on its own; replay window is the session |
| Metadata-issued credentials | Minutes to hours, auto-rotated | The workload itself, fetched on demand | Expires fast, but renewable while the workload can be reached |
| Federated / SSO session | Minutes to hours | A browser or CLI session after sign-in | Bounded by session policy and sign-in controls |

```diff
- A long-lived key is fine because nobody knows it
+ A long-lived key only has to leak once; a temporary credential carries its own expiry
```

> [!IMPORTANT]
> Bagi penguji, jenis kredensial mengubah disiplin bukti.
> Catat jenis dan umur pada kartu identitas untuk setiap
> prinsipal awal, catat tanda waktu pada setiap bukti yang
> dibuat dengan kredensial berumur pendek agar buktinya tetap
> dapat ditafsirkan setelah kedaluwarsa, dan perlakukan setiap
> kredensial yang ditemukan selama pengujian sebagai milik
> keputusan ruang lingkup akunnya sendiri — ditemukan tidak
> sama dengan diizinkan.

## Federasi dan SSO: membawa identitas Anda sendiri

> **Ide besar:** Federasi membiarkan identitas yang dibuktikan
> di tempat lain ditukar dengan sesi cloud berumur pendek —
> tanpa kata sandi kedua, dan tanpa kunci berumur panjang
> untuk dibocorkan.

Tidak ada yang menginginkan set kata sandi kedua untuk konsol cloud.
<mark>Federasi</mark> adalah pengaturan yang menghindarinya: <mark>penyedia
identitas</mark> tepercaya — sistem masuk perusahaan Anda, atau platform seperti
GitHub untuk jalur otomatis — membuktikan siapa seseorang, dan penyedia cloud
menerima bukti itu lalu menerbitkan sesi berumur pendeknya sendiri sebagai
tukaran. <mark>Single sign-on</mark> (SSO) adalah nama yang menghadap manusia
untuk pengalaman yang sama: masuk satu kali, di pintu yang sudah Anda percayai,
dan berjalan memasuki banyak ruangan.

Pertukarannya, langkah demi langkah:

1. Prinsipal masuk di penyedia identitas — seseorang dengan
akun perusahaannya, atau jalur yang menghadirkan token yang diterbitkan
platformnya.
2. Penyedia menerbitkan asersi atau token bertanda tangan yang
menyatakan siapa prinsipal itu, dan kadang dari grup atau repositori mana klaim
itu berasal.
3. Penyedia cloud memeriksa tanda tangan terhadap kepercayaan
yang dikonfigurasikannya, dan klaim terhadap kondisi kepercayaan itu.
4. Jika keduanya lulus, cloud menerbitkan kredensial sementara
untuk peran tertentu — sesi yang dipilih bab ini.

Keamanan seluruh pengaturan itu tinggal di kondisi langkah 3, dan katalog pivot
skill menamai kelemahan klasiknya dengan gamblang: kepercayaan yang kondisi
subjeknya terlalu luas. Peran CI yang memercayai "repositori mana pun, cabang
mana pun" dari platform hosting kode dapat diambil oleh token yang diterbitkan
di repositori publik milik orang asing. Kepercayaan dengan pengenal eksternal
per pelanggan — <mark>ID eksternal</mark> (external ID) AWS, rahasia bersama
yang dituntut kebijakan kepercayaan — runtuh menjadi sekadar ketersamaran ketika
pengenal itu dapat ditebak atau dipakai bersama oleh setiap pelanggan satu
vendor.

| Federation flavour | Who vouches | Typical session | Weak condition to look for |
|---|---|---|---|
| Workforce SSO | The company identity provider | Console and CLI access for people | One group granting admin in many accounts |
| CI/CD pipeline | The pipeline platform's token issuer | A deployment role in one account | Subject claim accepting any repo or any branch |
| Vendor / third-party access | The vendor's account, via an external ID | A support or integration role | External ID missing, guessable, or shared |
| Workload identity federation | Another cloud or a Kubernetes cluster | A service account or role session | Pool or issuer configured more broadly than the workload set |

> [!TIP]
> Membaca kepercayaan federasi, bacalah kondisinya sebelum
> izinnya. Kekuasaan peran di sisi seberang memang penting,
> tetapi blok kondisi itulah yang memutuskan *siapa di dunia
> ini* yang dapat mencapainya — dan "siapa" yang ditulis
> terlalu luas adalah temuannya, bahkan ketika perannya
> sendiri tampak sederhana.

## Layanan metadata: identitas mesin itu sendiri

> **Ide besar:** Mesin sewaan membawa identitasnya pada alamat
> tetap di dalam dirinya sendiri — dan apa pun yang dapat
> meminta atas nama mesin itu dapat meminjam identitas tersebut.

Beban kerja memerlukan kredensial, tetapi menyimpan berkas kunci di mesin akan
menciptakan kembali masalah kunci berumur panjang di lingkungan terburuknya.
Jawaban penyedia adalah <mark>layanan metadata instans</mark> — IMDS, dalam
ejaan AWS — layanan kecil yang hanya dapat dicapai dari dalam mesin itu sendiri,
pada alamat link-local `169.254.169.254`. Beban kerja bertanya kepadanya: *siapa
saya, dan bolehkah saya mendapat kredensial?* Layanan menjawab dengan identitas
yang melekat pada mesin itu dan satu set kredensial sementara untuknya, dirotasi
secara otomatis. Tidak ada berkas kunci di mana pun. Endpoint identitas
terkelola Azure dan server metadata GCP di `metadata.google.internal` adalah ide
yang sama dalam dialek mereka masing-masing.

```mermaid
flowchart TD
    A["A workload starts on a rented machine"]
    B["It asks the metadata service at 169.254.169.254"]
    C["The service names the attached identity"]
    D["Temporary credentials are issued for that identity"]
    E["The workload calls cloud APIs as that identity"]
    F["Credentials expire and are quietly rotated"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Elegan — dan, memang dirancang demikian, memercayai. Layanan metadata tidak
dapat membedakan beban kerja itu sendiri dari
*apa pun lain yang dapat membuat mesin mengeluarkan
permintaan*. Celah itulah jalur pencurian klasiknya, dan skill mengatalogkannya
sebagai keluarga kelas satu: cacat <mark>server-side request forgery</mark>
(SSRF) dalam aplikasi — aplikasi dapat dibujuk mengambil URL pilihan penyerang —
diarahkan ke alamat metadata, dan aplikasi dengan patuh mengambil kredensial
mesinnya sendiri lalu mengembalikannya. Proksi yang salah konfigurasi dapat
meneruskan permintaan itu. Kontainer yang berbagi jalur jaringan host dapat
bertanya ke layanan metadata host dan menerima identitas *host* — biasanya jauh
lebih kuat daripada identitas kontainer itu sendiri. Kredensial yang dipanen
kemudian dibuktikan, satu kali, dengan menyelesaikan identitas pemanggilnya, dan
pengujian berhenti: berkeliaran dengan identitas mesin pinjaman adalah keputusan
ruang lingkup terpisah, tidak pernah kelanjutan.

Para penyedia telah mengeraskan pintunya, masing-masing dengan caranya:

| Provider | The hardening | What it changes |
|---|---|---|
| AWS | IMDSv2: a token must first be requested with a PUT, and a hop limit caps how far the answer travels | Plain SSRF GET requests and most proxy forwards stop working |
| Azure | Requests must carry the `Metadata: true` header | Header-blind SSRF filters become a testable control |
| GCP | Requests must carry the `Metadata-Flavor: Google` header; legacy endpoints without the check are the classic prize | Old-style endpoints are the exposure to hunt for |

> [!WARNING]
> Batas hop layak mendapat kalimatnya sendiri, karena ia adalah
> kontrol yang dengan senyap memutuskan pertanyaan kontainer.
> Batas 1 berarti jawaban metadata mati di mesin itu sendiri;
> batas 2 atau lebih membiarkan kontainer dan proksi mencapai
> layanan seolah mereka adalah host-nya. Aturan skill:
> verifikasi dari *dalam* kontainer, bukan hanya dari host —
> kontrol yang diperiksa dari posisi yang salah adalah kontrol
> yang diasumsikan, bukan diuji.

## Eskalasi privilese: berjalan melintasi graf izin

> **Ide besar:** Di cloud, eskalasi jarang berupa kunci yang
> rusak — ia adalah jalur melalui izin-izin yang masing-masing,
> secara individual, diberikan dengan sengaja.

Kembali ke ide izin efektif dan lihatlah dari sisi lain. Gambar setiap prinsipal
sebagai titik, dan gambar panah dari prinsipal A ke prinsipal B kapan pun suatu
izin membiarkan A
*menjadi* B atau *bertindak dengan kekuasaan B*: A boleh
mengambil peran B; A boleh membuat kunci untuk B; A boleh menyerahkan peran B ke
fungsi yang dikendalikan A, dan menjalankan kode sebagai B; A boleh menyunting
kebijakan — kebijakannya sendiri, atau kebijakan kepercayaan B — dan menggambar
ulang petanya sendiri. Gambar itu adalah <mark>graf izin</mark>, dan
<mark>eskalasi privilese</mark> hanyalah perjalanan menyusuri panah-panahnya
dari prinsipal kecil ke prinsipal besar. Skill mengatalogkan panah-panah itu
menurut primitif izin, bukan menurut nama jalur bermerek, karena primitifnya
stabil sementara hitungan dalam katalog terbitan terus dipecah ulang.

Bentuk panah klasik, pada tingkat konsep:

| Arrow shape | The enabling permission, in plain words | Where the walk lands |
|---|---|---|
| Edit your own policy | May create a new version of a policy attached to you | You grant yourself the missing permission directly |
| Attach a policy | May attach policies to yourself or your group | You wear a stronger managed policy, then remove it |
| Assume a role | The role's trust policy names you, and its conditions are met | You act as the role until the session expires |
| Pass a role to compute | May hand a stronger role to a function or machine you can run | The workload's identity — the prize is the execution role, not you |
| Create credentials for another | May mint a key or token for a stronger principal | You act as that principal directly |
| Impersonate a service account | May request tokens for a service account (GCP's Token Creator shape) | Every workload identity under a broad binding |
| Edit a trust or binding | May rewrite who may assume or impersonate | You add yourself to the sign-up sheet, then walk in |
| Read a secret and reuse it | May read a stored credential belonging to another system | Sideways, into whatever that secret unlocks |
| Climb through a directory group | May add yourself to a group that carries assignments | The group's inherited roles become yours |

```mermaid
graph TD
    A["Low-privilege principal"]
    B["May assume a mid-tier role"]
    C["Role may pass a stronger role to a function"]
    D["Function runs as the strong role"]
    E["Strong role may edit policies"]
    F["Account-level control"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Bacalah rantai itu seperti skill menuntut temuan dibaca: setiap panah ada karena
satu pernyataan tertulis mengizinkannya, dan temuan yang lengkap menamai
prinsipal awal, pernyataan yang memungkinkan di setiap lompatan yang penting,
tindakan yang ditunjukkan, dan privilese yang dihasilkan. Jalur berantai dicatat
sebagai satu jalur serangan, bukan sebagai pengamatan yang berserakan.

Apa yang menghentikan perjalanan? Pembatas yang sama yang membuat izin efektif
lebih kecil daripada yang terpasang: batas izin, kebijakan organisasi yang
menolak tindakan itu secara langsung, kondisi kepercayaan yang menuntut ID
eksternal atau konteks MFA yang tidak dimiliki sesi, perimeter yang membiarkan
impersonasi berhasil sementara jalur datanya tetap menolak. Jalur yang terhalang
juga adalah temuan — kontrolnya, disebutkan namanya, beserta langkah yang
dihalanginya.

```diff
- Privilege escalation means exploiting the cloud provider's software
+ Privilege escalation means walking permission edges the customer's own policies created
```

> [!IMPORTANT]
> Disiplin bukti untuk keluarga ini adalah yang paling ketat
> dalam skill. Bekerja dari yang paling tidak invasif terlebih
> dahulu — simulasi, lalu bukti hanya-baca, lalu langkah aktif
> minimal yang diizinkan ruang lingkup. Ambil peran itu dan
> langsung tunjukkan identitas pemanggil yang baru. Tanam
> rahasia kanari alih-alih pernah membaca yang asli. Buat hanya
> sumber daya sekali pakai yang bertanda, hapus di sesi yang
> sama, dan verifikasi penghapusannya. Satu lompatan yang
> terbukti, tercatat lengkap, mengalahkan sepuluh yang masuk
> akal.

## Sudut pandang pembela: cloud mengingat

> **Ide besar:** Setiap panggilan API dituliskan — log audit
> adalah ingatan cloud, dan pertahanan adalah disiplin untuk
> benar-benar membacanya.

Karena segala hal di cloud terjadi melalui API, segala hal dapat dicatat, dan
secara bawaan kisah manajemen sebagian besar memang dicatat. AWS mencatat
aktivitas bidang kendali di <mark>CloudTrail</mark>; Azure di Activity Log-nya;
Google Cloud di Cloud Audit Logs. Bersama-sama mereka adalah keluarga <mark>log
audit</mark> — ingatan cloud tentang siapa melakukan apa, dari mana, dan kapan.
Pertanyaan sang pembela semuanya dimulai di sana. Apakah langkah eskalasi itu
muncul? Di bawah prinsipal mana, pukul berapa, dari sumber mana? Apakah ada yang
memberi peringatan atas pengambilan peran oleh prinsipal yang tidak biasa, atas
penyuntingan kebijakan, atas pembuatan kunci untuk pengguna lain?

Celah-celah jujurnya adalah bagian dari gambaran itu, dan skill menamainya
sebagai temuan tersendiri:

- <mark>Pencatatan akses data</mark> (data-access logging) —
catatan pembacaan dan penulisan *di dalam* layanan, sebagai lawan dari panggilan
manajemen — mati secara bawaan di beberapa tempat, dan harus diaktifkan dengan
sengaja.
- Sebagian panggilan identitas hanya muncul di sana:
impersonasi akun layanan GCP, misalnya, terlihat di log Data Access untuk IAM
Credentials API, yang harus dinyalakan.
- Retensi terbatas; log yang menyimpan tujuh hari tidak
mengingat apa pun tentang eskalasi senyap bulan lalu.
- Bukti yang tidak pernah tercatat adalah temuan deteksi — dan
bukti yang tidak pernah *diperiksa* operator adalah pekerjaan yang belum
selesai.

Tugas penutup penguji mengikuti langsung darinya: konfirmasi setiap langkah
aktif muncul di log audit akun dengan prinsipal uji dan tanda waktu yang benar,
serahkan kepada pemilik catatan tindakan dan kueri persis yang menemukan
aktivitas uji itu — siap menjadi deteksi — dan tandai setiap celah antara apa
yang dilakukan dan apa yang tercatat.

| Defender's check | What "good" looks like | The gap worth reporting |
|---|---|---|
| Management events logged | Every control-plane call recorded by default | A proven step missing after the normal delivery delay |
| Data-access logging | Enabled for the sensitive services in use | Impersonation or secret reads invisible by configuration |
| Alerting on identity events | Role assumption, policy edit, and key creation raise alerts | Events recorded but watched by no one |
| Retention | Long enough to investigate a slow discovery | Retention shorter than the likely detection delay |
| Test activity separable | Engagement actions attributable to the test principal | Test noise and real incidents indistinguishable |

> [!TIP]
> Kebiasaan pembela yang paling murah dan paling banyak
> menangkap: tinjau peristiwa identitas terlebih dahulu. Kunci
> baru, kondisi kepercayaan baru, pengambilan peran baru, dan
> penyuntingan kebijakan itu jarang, kecil volumenya, dan
> hampir tidak pernah tidak bersalah ketika tidak diharapkan —
> rasio sinyal-terhadap-derau yang jauh lebih baik daripada
> hitungan permintaan mentah.

Mundur selangkah dan busur bab ini tertutup. Anda menyewa komputer yang tidak
akan pernah Anda sentuh; penyedia mengamankan gedungnya, dan segala di atas
platform adalah milik Anda. Karena tidak ada dinding, identitas adalah
perimeternya: prinsipal bertindak, kebijakan memutuskan, kredensial membuktikan
— sebentar saja, jika Anda merancangnya dengan baik. Privilese tumbuh menyusuri
tepi yang digambar kebijakan Anda sendiri, yang berarti ia dapat diaudit di atas
kertas sebelum pernah dijalani dalam kemarahan. Dan di atas semuanya duduk
ingatan itu: setiap panggilan tercatat, menunggu pembela yang membacanya. Siapa
Anda, ketika tidak ada yang milik Anda, ternyata adalah satu-satunya hal yang
benar-benar pernah menjadi milik Anda untuk diamankan.

## Sumber & referensi

> **Ide besar:** Setiap klaim penyedia dalam bab ini menelusur
> ke dokumentasi penyedia itu sendiri — mulailah dari sana,
> bukan dari penuturan ulang.

- **Referensi lengkap untuk cabang ini:** [offensive-cloud](../../../Arsenal/cloud/offensive-cloud/SKILL.md)
— skill operator yang menjadi sumber bab ini: katalog eskalasi, varian metadata,
peta pivot lintas akun, dan permukaan serangan per penyedia.
- **AWS — IAM User Guide:** https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html
— pengguna, peran, kebijakan, dan cara AWS mengevaluasinya.
- **AWS — Shared Responsibility Model:** https://aws.amazon.com/compliance/shared-responsibility-model/
— pembagian penyedia-mengamankan / pelanggan-mengamankan, dalam kata-kata AWS.
- **AWS — Instance Metadata Service configuration:** https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html
— IMDSv1 dan IMDSv2, token, dan batas hop, dari sumbernya.
- **AWS — CloudTrail User Guide:** https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html
— apa yang dicatat, di mana, dan untuk berapa lama.
- **Microsoft Learn — Azure RBAC overview:** https://learn.microsoft.com/en-us/azure/role-based-access-control/overview
— definisi peran, penugasan, dan cakupan dalam model Azure.
- **Microsoft Learn — Managed identities for Azure resources:** https://learn.microsoft.com/en-us/entra/managed-identities-azure-resources/overview
— identitas beban kerja terbitan platform, dalam istilah Microsoft.
- **Google Cloud — IAM overview:** https://cloud.google.com/iam/docs/overview
— prinsipal, peran, dan kebijakan izin dalam model GCP.
- **Google Cloud — Service accounts:** https://cloud.google.com/iam/docs/service-account-overview
— identitas beban kerja, impersonasi, dan pengelolaan kunci.
- **Fondasi batang:** [02 · Jaringan, sistem, dan identitas](../../02-foundations-networks-systems-and-identity.id.md)
— identitas dari nol, tanah tempat bab ini berdiri.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
