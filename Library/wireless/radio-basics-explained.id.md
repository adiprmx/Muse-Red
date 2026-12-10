# Dasar-Dasar Radio, Dijelaskan: Fisika di Balik Setiap Serangan Nirkabel

*Anda di sini: Library ▸ Nirkabel & RF — naik ke [cabang Nirkabel](README.id.md) · [pintu depan Library](../README.id.md)*
**Tingkat:** <kbd>Mendalami</kbd> — mengasumsikan fondasi batang (bab Library 01–03); setiap istilah baru tetap dijelaskan saat pertama kali dipakai.

```mermaid
flowchart LR
    A["Library"]
    B["Nirkabel & RF"]
    C["Dasar-Dasar Radio, Dijelaskan"]
    A --> B --> C
```

Anda sudah mengenal jaringan: kabel, switch, alamat, paket. Nirkabel tampak seperti cerita yang sama, hanya kabelnya dicabut. Padahal bukan. Di balik setiap percakapan Wi-Fi, Bluetooth, atau kunci pintar ada peristiwa fisik — gelombang yang bergerak menembus udara — dan gelombang itu tunduk pada fisika, bukan pada aturan perangkat lunak. Bab ini membangun gambaran fisik itu perlahan dan jujur, karena setiap skill keamanan nirkabel di library ini diam-diam mengasumsikan Anda sudah memilikinya. Di akhir bab, kata-kata seperti *kanal*, *pita*, *mode monitor*, dan *handshake* tidak lagi menjadi jargon yang harus dihafal. Semuanya akan menjadi hal yang bisa Anda bayangkan.

**Sebelum mulai:** fondasi batang dulu — [bab Library 01–03](../README.id.md) membahas cara Muse-Red berpikir tentang sistem, jaringan, dan bukti. Anda sebaiknya sudah tahu, dalam bahasa sehari-hari, apa itu alamat IP, alamat MAC, dan paket. Anda **tidak** memerlukan latar belakang radio apa pun. Anda tidak memerlukan matematika di luar kali dan bagi. Setiap angka di bab ini entah dihitung di depan Anda atau diberi label sebagai penyederhanaan yang jujur dan dibulatkan.

**Referensi lengkap:** bab ini adalah pintu depan yang ramah. Referensi kerja yang disiapkan oleh bab ini adalah [skill Wi-Fi Security Overview](../../Arsenal/wireless/offensive-wifi/SKILL.md), dengan pendampingnya [skill Wi-Fi Reconnaissance](../../Arsenal/wireless/offensive-wifi-recon/SKILL.md). Kedua file itu mengasumsikan gambaran yang dibangun di sini dan membahasnya jauh lebih dalam.

---

> [!NOTE]
> **Sekilas:**
> Di balik setiap percakapan nirkabel ada peristiwa fisik — gelombang dalam medan elektromagnetik, yang digambarkan oleh frekuensi, panjang gelombang, daya, dan fase.
> Bab ini menunjukkan bagaimana antena dan modulasi menaruh informasi ke atas gelombang itu, dan mengapa medium bersama membuat keamanan nirkabel menjadi disiplin yang berbeda.
> Lalu ia menyusuri percakapan pertemuannya — beacon, probe, asosiasi, dan jabat tangan empat arah — tempat keamanan Wi-Fi diputuskan di depan umum.
> Tangkapan, akan Anda lihat, adalah bukti dengan syarat melekat: satu radio, satu kanal, satu lebar, satu masa diam.

## 1. Sinyal radio adalah gelombang, bukan kabel
> **Ide besar:** Sinyal radio adalah gelombang dalam medan elektromagnetik: frekuensi, panjang gelombang, daya, dan fase menggambarkan setiap percakapan di cabang ini.


### 1.1 Mulailah dari sesuatu yang bisa Anda rasakan

Jatuhkan batu ke kolam. Riak menyebar keluar membentuk lingkaran. Riak itu membawa energi menjauhi titik jatuh, tetapi airnya sendiri sebagian besar tetap di tempatnya. Sinyal radio adalah peristiwa sejenis, hanya saja tidak ada benda materi yang bergelombang.

Yang bergelombang adalah <mark>medan elektromagnetik</mark> — pengaruh listrik dan magnet yang berpasangan di ruang. Frasa itu abstrak, jadi peganglah gambaran kolamnya: sesuatu di pemancar mengganggu sekitarnya, gangguan itu merambat pergi dengan sendirinya, dan penerima yang jauh bisa merasakan gangguan itu tiba.

Tiga penyederhanaan jujur, berlabel apa adanya:

- Kita akan membayangkan satu gelombang bersih yang berulang. Sinyal asli adalah campuran yang lebih berantakan, tetapi gambaran bersih ini meramalkan perilaku sinyal berantakan itu dengan benar.
- Kita akan memperlakukan gelombang sebagai merambat dalam garis lurus kecuali ada yang menghalangi, membelokkan, atau memantulkannya. Itu cukup dekat untuk setiap gagasan di bab ini.
- Kita sebagian besar akan mengabaikan polarisasi (orientasi bagian listrik dari gelombang). Polarisasi penting untuk penempatan antena, bukan untuk gagasan keamanan yang dibangun di sini.

### 1.2 Empat bilangan yang menggambarkan sebuah gelombang

Setiap percakapan radio di library ini, cepat atau lambat, digambarkan oleh empat gagasan. Pelajari empat hal ini dan sisanya hanyalah kosakata.

**<mark>Frekuensi</mark> — seberapa sering gelombang berulang.** Frekuensi menghitung berapa banyak siklus gelombang penuh yang melewati satu titik dalam satu detik. Satuannya adalah <mark>hertz</mark>, ditulis Hz. Satu hertz berarti satu siklus per detik. Sinyal Wi-Fi pada 2,4 GHz berulang sekitar 2.400.000.000 kali per detik. Huruf-huruf awalan ini adalah kata ukuran biasa:

| Awalan | Arti | Contoh |
|--------|------|--------|
| kHz | ribu hertz | 433 kHz akan sangat rendah |
| MHz | juta hertz | 868 MHz, pita meteran pintar |
| GHz | miliar hertz (ribu juta) | 2,4 GHz, pita Wi-Fi |

Jangkar kehidupan sehari-hari: listrik rumah berdengung pada 50 atau 60 Hz. Radio hidup jutaan hingga miliaran kali lebih cepat dari itu.

**<mark>Panjang gelombang</mark> — seberapa panjang satu siklus di ruang.** Jika frekuensi mengatakan seberapa *sering* gelombang berulang, panjang gelombang mengatakan seberapa *banyak ruang* yang dipakai satu pengulangan. Panjang gelombang ditulis dengan huruf Yunani lambda (λ). Ia diukur dalam meter atau sentimeter seperti panjang apa pun.

Frekuensi dan panjang gelombang terkunci bersama oleh satu fakta: gelombang merambat dengan kecepatan cahaya di udara, sangat dekat dengan 299.792.458 meter per detik. Untuk hitungan mental yang jujur kita membulatkannya menjadi 300.000.000 meter per detik dan mengatakannya terus terang.

Aturannya, dalam kata-kata sederhana:

> panjang gelombang = kecepatan cahaya ÷ frekuensi

Contoh terhitung, dengan kecepatan yang dibulatkan:

| Frekuensi | Perhitungan | Panjang gelombang |
|-----------|-------------|-------------------|
| 433 MHz | 300.000.000 ÷ 433.000.000 | sekitar 69 cm |
| 868 MHz | 300.000.000 ÷ 868.000.000 | sekitar 35 cm |
| 2,4 GHz | 300.000.000 ÷ 2.400.000.000 | 12,5 cm |
| 5 GHz | 300.000.000 ÷ 5.000.000.000 | 6 cm |
| 6 GHz | 300.000.000 ÷ 6.000.000.000 | 5 cm |

> [!IMPORTANT]
> Bacalah polanya, karena pola ini tidak pernah berhenti penting: **frekuensi lebih tinggi berarti panjang gelombang lebih pendek.** Satu kalimat itu menjelaskan ukuran antena, cara sinyal menembus dinding, dan mengapa pita yang berbeda berperilaku seperti dunia yang berbeda.

**Amplitudo dan daya — seberapa kuat gelombangnya.** Riak kolam yang lebih tinggi membawa lebih banyak energi daripada riak kecil. Kekuatan gelombang radio disebut **daya**-nya. Daya menentukan seberapa jauh sinyal tetap bisa dipakai sebelum memudar ke dalam derau latar. Bagian 2 memberikan perlakuan khususnya sendiri untuk daya, karena kerja keamanan membicarakannya terus-menerus.

**Fase — gelombang sedang berada di titik mana dalam siklusnya.** Dua gelombang dengan frekuensi sama bisa tiba sejajar (puncak-puncaknya bersamaan) atau berlawanan (puncak yang satu bertemu lembah yang lain). Sejajar, keduanya saling menambah. Berlawanan, keduanya saling meniadakan. Anda tidak akan menghitung fase di bab ini, tetapi Anda memerlukan gagasannya untuk satu fakta nanti: pantulan bisa membuat sinyal kuat di satu titik dan hampir lenyap satu meter jauhnya, tanpa alasan lain selain salinan-salinannya tiba tidak sefase.

```mermaid
flowchart LR
    A["Pemancar: arus berayun dalam antena"]
    B["Gelombang merambat melalui medium bersama"]
    C["Dinding, jarak, dan derau mengambil bagiannya"]
    D["Antena penerima: gelombang mengayunkan arus"]
    E["Demodulasi memulihkan bit-bitnya"]
    A --> B --> C --> D --> E
```

### 1.3 Spektrum: sebuah lingkungan, bukan kekosongan

Semua gelombang radio, dari setiap frekuensi, membentuk satu rentang berkesinambungan yang disebut **<mark>spektrum elektromagnetik</mark>**. Cahaya tampak adalah irisan kecilnya, jauh di atas Wi-Fi. Radio adalah ujung berfrekuensi rendah dari spektrum yang sama.

Pemerintah membagi bagian radio menjadi irisan-irisan bernama dan memberi lisensi siapa yang boleh memancar di mana, dan seberapa keras. Itu bukan birokrasi demi birokrasi. Dua pemancar pada frekuensi yang sama di tempat yang sama adalah dua orang yang meneriakkan kalimat yang sama serentak: tidak ada yang bisa dipahami.

Sebagian irisan disisihkan sebagai **<mark>pita ISM</mark>** — Industrial, Scientific, and Medical — tempat perangkat tanpa lisensi berdaya rendah boleh beroperasi jika mengikuti aturan pita itu. Hampir setiap perangkat di cabang ini hidup di pita ISM:

- Pita ISM 2,4 GHz berjalan dari 2,400 sampai 2,4835 GHz. Wi-Fi, Bluetooth, Zigbee, dan oven microwave berbagi pita ini. Ya, oven itu. Ia memanaskan makanan dengan energi radio di dekat frekuensi yang sama dengan yang dipakai laptop Anda, dan itulah mengapa oven yang bocor bisa mengganggu panggilan Wi-Fi.
- Pita ISM dan jarak-pendek sub-GHz, seperti wilayah 868 MHz di Eropa dan wilayah 915 MHz di Amerika Utara, menampung meteran, alarm, dan sensor.
- Rentang 5 GHz dan 6 GHz yang dipakai Wi-Fi diatur secara berbeda (keduanya adalah pita U-NII dalam aturan Amerika Serikat), tetapi gagasannya sama: irisan bernama, dengan aturan bernama.

Simpan satu kalimat dari bagian ini:

> **frekuensi adalah alamat di ruang-waktu fisik — siapa pun yang memancar di sana, pada saat itu, terdengar oleh semua orang di dekatnya yang menala frekuensi itu.**

Keamanan nirkabel dibangun di atas kalimat tersebut.

---

## 2. Daya, jarak, dan mengapa dinding adalah masalah pendapat
> **Ide besar:** Tidak ada dinding di tepi jaringan — sinyal terus melemah sampai derau menang.


### 2.1 Daya dihitung dalam satuan yang aneh tetapi berguna

Insinyur radio mengukur daya dalam **<mark>dBm</mark>**: desibel relatif terhadap satu miliwatt. Desibel adalah skala perbandingan, bukan skala hitungan. Anda tidak memerlukan rumusnya. Anda memerlukan titik-titik patokannya, dan semuanya eksak:

| Daya | Dalam satuan sederhana | Arti sehari-hari |
|------|------------------------|------------------|
| 0 dBm | 1 miliwatt | Sinyal radio yang sangat kecil |
| 10 dBm | 10 miliwatt | Sepuluh kali 0 dBm |
| 20 dBm | 100 miliwatt | Tingkat pancar Wi-Fi yang umum |
| 30 dBm | 1 watt | Seribu kali 0 dBm |

Polanya: setiap +10 dBm mengalikan daya dengan sepuluh. Setiap +3 dBm kira-kira menggandakannya. Itulah seluruh trik skala ini: ia mengubah perkalian besar menjadi penjumlahan kecil.

> [!NOTE]
> Daya yang diterima biasanya berupa angka negatif, karena saat sinyal sampai kepada Anda, yang tersisa jauh di bawah satu miliwatt. Bacaan Wi-Fi yang sehat mungkin −50 dBm. Bacaan yang lemah dan nyaris tak terpakai mungkin −85 dBm. Semakin negatif berarti semakin lemah. Bacaan ini disebut **RSSI** — received signal strength indicator, indikator kekuatan sinyal yang diterima — dan skill reconnaissance memperingatkan, dengan benar, bahwa nilai RSSI hanya bisa dibandingkan di dalam adaptor dan antena yang sama. Perangkat keras berbeda melaporkan gelombang yang sama secara berbeda. RSSI adalah penggaris lokal, bukan penggaris universal.

### 2.2 Jarak memakan sinyal, secara teramalkan

Di ruang terbuka, gelombang menyebar seperti permukaan balon yang mengembang. Energi yang sama menutupi area yang makin luas, sehingga setiap penerima menangkap makin sedikit darinya. Konsekuensi praktisnya sederhana dan kejam:

- Gandakan jaraknya, dan (di ruang bebas) daya yang diterima jatuh menjadi kira-kira seperempatnya.
- Tidak ada dinding di tepi sebuah jaringan. Sinyal tidak berhenti di garis tanah milik Anda. Ia hanya terus melemah sampai derau yang menang.

**<mark>Derau</mark>** (noise) adalah desis latar yang didengar setiap penerima: panas di elektroniknya sendiri, pemancar jauh, mesin listrik, alam semesta itu sendiri. Sinyal hanya bisa dipakai selama ia berdiri jelas di atas lantai derau itu. Insinyur menyebut jaraknya **rasio sinyal-terhadap-derau**. Saat jarak itu menutup, pertama kecepatan turun, lalu koneksi putus. Tidak ada kejadian dramatis pada jarak tetap tertentu, dan itulah mengapa pertanyaan "seberapa jauh jaringan ini menjangkau?" tidak pernah punya satu jawaban yang jujur.

### 2.3 Material ikut memilih pada setiap gelombang

Gelombang tidak menembus bangunan tanpa berubah. Setiap material mengambil bagiannya:

| Material | Efek khas pada Wi-Fi (jujur, umum) |
|----------|-------------------------------------|
| Udara terbuka, garis pandang langsung | Kehilangan paling kecil; kasus acuan |
| Jendela kaca | Kehilangan kecil |
| Pintu kayu, dinding papan gipsum | Kehilangan sedang |
| Dinding bata | Kehilangan besar |
| Beton bertulang | Kehilangan sangat besar |
| Lembaran logam, insulasi berlapis foil | Blokade nyaris total; juga menjadi cermin |
| Tubuh manusia | Kehilangan yang terasa — sebagian besar air |

Dua aturan bersembunyi di dalam tabel itu.

Pertama, **panjang gelombang yang lebih pendek umumnya menembus material bangunan biasa lebih buruk** daripada yang lebih panjang. Itulah mengapa Wi-Fi 2,4 GHz (gelombang 12,5 cm) biasanya menjangkau lebih jauh menembus rumah daripada 5 GHz (6 cm), dan mengapa sensor sub-GHz (gelombang 35 cm dan lebih panjang) bisa terdengar melintasi sebuah ladang. Batas jujurnya: ini kecenderungan, bukan hukum — bukaan, sudut, dan material bisa membalik perbandingan tunggal mana pun. Gelombang menyelinap lewat celah yang sebanding dengan ukurannya, jadi pintu adalah jalan raya bagi setiap pita di sini, dan kusen pintu logam bisa membayangi semuanya.

> [!TIP]
> Kedua, gelombang yang terhalang sering malah **memantul**. Di dalam ruangan, penerima Anda mendengar bukan satu gelombang melainkan banyak salinan yang tiba lewat jalur berbeda, pada waktu dan fase yang sedikit berbeda. Ini disebut **multipath** (lintasan jamak). Multipath adalah alasan mengapa menggeser laptop sepuluh sentimeter bisa menyelamatkan koneksi yang sekarat: Anda berpindah keluar dari titik peniadaan.

### 2.4 Makna keamanan dari seluruh fisika ini

Angkat fakta-fakta fisik ini ke cahaya keamanan:

- Perimeter nyata sebuah jaringan adalah di mana pun sinyalnya tetap bisa diuraikan, bukan di mana pun pemiliknya berkehendak. Skill menyebut pengukuran itu *perimeter walk* (penyusuran perimeter).
- Penyerang tidak perlu menyentuh bangunan Anda. Tempat parkir dengan garis pandang bisa cukup dekat.
- Pembela tidak bisa mematikan udara. Mereka hanya bisa menurunkan daya, membentuk cakupan, mengenkripsi semuanya, dan mengawasi ruang udara.
- *Antena yang lebih baik* menolong penyerang persis sebanyak ia menolong pembela. Fisika itu netral.

Kenetralan itu adalah pokok bahasan Bagian 5. Pertama, kita perlu menaruh informasi ke atas gelombang.

---

```diff
- Jaringan berhenti di tepi properti
+ Sinyal terus menyebar dan melemah sampai derau menang — perimeternya adalah di mana pun ia tetap bisa diuraikan
```

## 3. Antena: bagaimana listrik menjadi gelombang
> **Ide besar:** Antena menukar arus dengan gelombang pada ukuran yang ditetapkan fisika, dan gain membentuk daya, bukan menciptakannya.


### 3.1 Apa yang sebenarnya dilakukan antena

Antena adalah sepotong konduktor yang dibentuk untuk berdagang antara dua dunia: arus listrik di kabel, dan gelombang di ruang. Memancar, dan goyangan arus meluncurkan gelombang. Menerima, dan gelombang yang lewat menggoyangkan arus. Antena yang sama mengerjakan kedua tugas itu. Tidak ada "bagian pengirim" dan "bagian pendengar" yang terpisah pada antena Wi-Fi biasa.

Antena bekerja paling baik saat ukurannya berhubungan dengan panjang gelombang yang dilayaninya. Antena sederhana klasik panjangnya sekitar setengah panjang gelombang; bentuk ringkas yang umum adalah sekitar seperempat panjang gelombang. Sekarang tabel panjang gelombang dari Bagian 1 membuktikan kegunaannya:

| Pita | Panjang gelombang | Seperempat panjang gelombang | Yang Anda lihat di dunia |
|------|-------------------|------------------------------|--------------------------|
| 433 MHz | sekitar 69 cm | sekitar 17 cm | Cambuk panjang pada kit remote dan alarm lama |
| 868 MHz | sekitar 35 cm | sekitar 9 cm | Antena pendek gemuk pada meteran dan sensor |
| 2,4 GHz | 12,5 cm | sekitar 3 cm | Batang kecil dan jalur di dalam ponsel |
| 5 GHz | 6 cm | sekitar 1,5 cm | Antena yang muat di dalam tutup laptop |

Inilah mengapa ponsel bisa menyembunyikan antena Wi-Fi-nya tetapi sensor ladang memakai antena yang terlihat: fisika pita mereka menuntut ukuran yang berbeda.

### 3.2 Gain: membentuk, bukan menciptakan

Deskripsi antena sering membanggakan **<mark>gain</mark>**, diukur dalam dBi. Gain **bukan** berarti antena menciptakan daya. Ia berarti antena memusatkan daya yang sama ke beberapa arah dengan mengorbankan arah lain — seperti menangkupkan tangan di sekitar mulut, atau menukar bola lampu telanjang dengan senter. Lampu dan senter mungkin memakai energi yang sama; senter melempar berkas yang lebih kecil dan lebih terang.

```diff
- Gain berarti antena menciptakan daya
+ Gain berarti antena memusatkan daya yang sama ke beberapa arah dengan mengorbankan arah lain
```

- Antena **omnidirectional** bergain rendah menyebar sinyal kira-kira merata ke segala arah horizontal, seperti lampu telanjang. Kebanyakan access point rumahan memakai jenis ini.
- Antena **directional** bergain tinggi memusatkan berkas, seperti senter. Ia mendengar sinyal jauh di dalam berkasnya jauh lebih baik — dan nyaris tuli di belakang dirinya.

Untuk kerja keamanan ini memotong dua arah, secara harfiah. Pembela menyurvei kebocoran dengan fisika yang sama dengan yang dipakai penyerang untuk mendengarkan dari lebih jauh. Catatan antena di skill reconnaissance ada karena gain mengubah *dari mana* bukti Anda berasal.

### 3.3 Banyak antena: MIMO dalam satu paragraf jujur

Wi-Fi modern sering memakai beberapa antena sekaligus, teknik yang disebut **<mark>MIMO</mark>** — multiple input, multiple output (masukan jamak, keluaran jamak). Ingat multipath, banyaknya salinan pantulan itu? MIMO mengubah gangguan itu menjadi kapasitas ekstra, mengirim data berbeda pada jalur berbeda, atau menggabungkan salinan untuk membersihkan satu aliran. Penyederhanaan jujur: kita tidak akan membuka matematikanya. Yang penting di sini hanyalah ini: rantai antena jamak berarti banyak pandangan yang sedikit berbeda atas ruang udara yang sama, dan perangkat keras tangkapan mencatat rantai mana yang mendengar setiap frame, saat ia memang melaporkan perincian itu.

---

## 4. Menaruh informasi ke atas gelombang: modulasi
> **Ide besar:** Modulasi menulis informasi ke atas gelombang dengan memvariasikan pola yang disepakati — menukar kecepatan dengan ketahanan, dari momen ke momen.


### 4.1 Gelombang polos tidak mengatakan apa-apa

Gelombang murni yang tidak berubah tidak membawa pesan, seperti nada musik yang ditahan tidak membawa kata-kata. Untuk mengirim informasi, pemancar harus *mengubah* gelombang dalam pola yang disepakati. Mengubah gelombang untuk membawa informasi disebut **<mark>modulasi</mark>**. Memulihkan informasi di ujung sana disebut **demodulasi**.

Bayangkan tiga hal yang bisa Anda ubah dari sebuah nada:

- Seberapa keras ia — modulasi **amplitudo**.
- Seberapa tinggi nadanya — modulasi **frekuensi**.
- Ia sedang berada di titik mana dalam siklusnya — modulasi **fase**.

Sistem asli menggabungkan gagasan-gagasan ini dalam alfabet yang lebih kaya. Gagasan intinya tidak pernah berubah: pengirim memilih satu pola dari himpunan yang disepakati, penerima mengenali pola mana yang tiba, dan setiap pola yang dikenali mewakili sejumlah bit — **bit** adalah satu unit informasi ya-atau-tidak, 0 dan 1 yang menjadi bahan bangunan segala sesuatu digital.

### 4.2 Simbol, laju, dan pertukaran kecepatan-lawan-ketahanan

Setiap pola berbeda yang bisa dibuat pengirim adalah **<mark>simbol</mark>**. Jika sistem hanya punya dua simbol, setiap simbol membawa satu bit. Dengan lebih banyak simbol, setiap simbol membawa lebih banyak bit — tetapi simbol-simbol itu duduk lebih rapat di ruang-pola, sehingga derau lebih mudah mengacaukan yang satu dengan yang lain.

Pertukaran itu mengatur seluruh kehidupan nirkabel:

- Dekat access point, sinyal kuat di atas derau: penerima bisa membedakan banyak simbol, jadi radio memakai alfabet padat dan bergerak cepat.
- Jauh, atau menembus dinding: radio mundur ke alfabet jarang yang terpisah lebar. Lebih lambat, tetapi pesannya selamat.

Inilah mengapa kecepatan Wi-Fi bukan sifat tetap sebuah jaringan. Ia adalah negosiasi dari momen ke momen dengan fisika. Nama resmi untuk skema yang dipilih pada suatu saat adalah **modulation and coding scheme** (skema modulasi dan pengkodean) — *pengkodean* di sini berarti bit koreksi-kesalahan ekstra yang ditambahkan agar pola yang rusak tetap bisa dibaca. Saat skill mencatat laju atau nilai MCS sebuah frame, mereka sedang mencatat sisi pertukaran mana yang dipakai frame itu saat dikirim.

### 4.3 Membagi satu gelombang untuk banyak urusan rumah tangga

Transmisi asli bukan simbol mentah dari ujung ke ujung. Frame — bundel beralamat dan bisa diperiksa yang diperkenalkan Bagian 6 — dibungkus dalam struktur tingkat-radio: **preamble** (pembuka) tempat penerima mengunci diri, header yang menjelaskan panjang dan laju, dan muatannya sendiri. Penyederhanaan jujur: perinciannya berbeda per keluarga (Wi-Fi, Bluetooth, dan LoRa semua membungkus secara berbeda), tetapi setiap keluarga membayar pajak ini. Waktu udara yang dipakai untuk preamble dan header adalah waktu udara yang tidak dipakai untuk data Anda, dan itulah salah satu alasan kecepatan dunia nyata tidak pernah menyamai label pada kotak.

---

## 5. Mengapa keamanan nirkabel adalah disiplin yang berbeda
> **Ide besar:** Di udara, jaringan Anda sudah datang kepada penyerang: mediumnya adalah ruangan itu, dan mendengarkan tidak meninggalkan jejak.


### 5.1 Gambaran berkabel yang sudah Anda kenal

Pada jaringan berkabel, mediumnya privat secara bawaan. Kabel membawa sinyal di antara port bernama. Untuk mendengarkan, penyerang umumnya harus lebih dulu mendapat akses fisik, menguasai switch, atau memiliki endpoint. Gedung, rak yang terkunci, dan kabel itu sendiri semuanya adalah bagian diam dari model keamanan — begitu diamnya sampai orang lupa bahwa mereka adalah bagian sama sekali.

### 5.2 Gambaran nirkabel: mediumnya adalah ruangan itu

Nirkabel mencabut setiap bagian diam itu.

- **Mediumnya adalah udara bersama.** Setiap perangkat dalam jangkauan memancar ke dalam, dan bisa mendengarkan, ruang yang sama.
- **Mendengarkan tidak meninggalkan jejak.** Penerima hanya menerima. Ia tidak menarik perhatian, tidak meminta izin, dan tidak bergabung dengan apa pun. Tidak ada entri log untuk "seseorang mendengar beacon kita", karena mendengar bukanlah peristiwa yang bisa dideteksi pemancar.
- **Identitas di pintu lemah secara desain.** Pemancar *mengklaim* alamat dan nama jaringan. Tidak ada apa pun di gelombang itu sendiri yang membuktikan klaim tersebut. Bukti, di tempat ia ada, ditambahkan belakangan oleh protokol — dan Bagian 6 menunjukkan persis di mana bukti-bukti itu mulai dan berhenti.
- **Jangkauan adalah negosiasi, bukan batas.** Daya, antena, derau, dan kesabaran menentukan siapa yang "dalam jangkauan" hari ini. Antena directional di tangan yang sabar memperpanjangnya jauh melewati tempat parkir.

Jadi ringkasan satu baris yang jujur untuk seluruh cabang ini:

> Pada kabel, penyerang harus datang ke jaringan Anda.
> Di udara, jaringan Anda sudah datang kepada mereka.

### 5.3 Apa yang mengikuti dari itu, secara praktis

Karena siapa pun dalam jangkauan berdiri di depan pintu, keamanan nirkabel bersandar pada pilar yang berbeda dari keamanan berkabel:

1. **Enkripsi harus diasumsikan perlu, selalu.** Pada kabel, enkripsi adalah pertahanan berlapis. Di udara, ia adalah satu-satunya dinding yang ada.
2. **Percakapan sebelum enkripsi itu penting.** Perangkat harus menemukan satu sama lain dan menyepakati kunci *secara terbuka, di depan semua orang yang mendengarkan*. Melindungi percakapan pembuka itu adalah masalah yang sulit dan menarik — ia adalah sebagian besar Bagian 6.
3. **Obrolan manajemen adalah permukaan serangan.** Frame yang mengatur jaringan, selama sebagian besar sejarah Wi-Fi, dikirim tanpa perlindungan. Memalsukannya karena itu gratis, dan banyak serangan nirkabel klasik persis adalah pemalsuan itu.
4. **Inventaris adalah kontrol keamanan.** Anda tidak bisa melindungi radio yang tidak Anda ketahui keberadaannya. Karena itu ada satu skill utuh yang didedikasikan untuk reconnaissance: memetakan ruang udara sebelum menilainya.

> [!IMPORTANT]
> Semua ini tidak membuat nirkabel tanpa harapan. Ia membuatnya *jujur*: setiap kontrol harus bekerja di depan hadirin yang mendengar semuanya dan bisa berbicara atas nama siapa pun sampai terbukti sebaliknya.

---

## 6. Kanal dan pita: mengatur udara
> **Ide besar:** Kanal mengubah spektrum berkesinambungan menjadi ruang parkir bernomor — dan satu radio hanya bisa duduk di tepat satu ruang pada satu saat.


### 6.1 Apa itu kanal

Pemancar tidak memakai satu frekuensi eksak. Sinyalnya menyebar pada rentang frekuensi kecil di sekitar pusat, seperti nada penyanyi punya badan, bukan hanya titik tinggi nada. Rentang itu adalah **<mark>bandwidth</mark>** sinyal — lebarnya, diukur dalam hertz seperti frekuensi itu sendiri.

**<mark>Kanal</mark>** adalah frekuensi pusat bernama yang disepakati (ditambah lebar yang disepakati) di dalam sebuah pita. Kanal mengubah spektrum yang berkesinambungan menjadi tempat parkir bernomor yang bisa disepakati perangkat: "tala ke kanal 6" adalah instruksi yang bisa diikuti kedua ujung dengan tepat.

### 6.2 Pita 2,4 GHz, ramai secara jujur

Pada pita 2,4 GHz, kanal Wi-Fi diberi nomor 1 sampai 11 dalam aturan FCC (Amerika Serikat), 1 sampai 13 dalam kebanyakan aturan ETSI (Eropa), dan kanal 14 ada di Jepang hanya untuk 802.11b lama. Pusat kanal hanya berjarak 5 MHz satu sama lain, tetapi sinyal Wi-Fi selebar 20 MHz yang normal — seperti kata lebarnya — lebarnya sekitar 20 MHz. Bayangkan gambarnya: tempat berjarak 5, mobil selebar 20. Kebanyakan kanal bertetangga tumpang tindih dengan berat.

Itulah mengapa skill mengulang satu rencana seperti pepatah: **dalam rencana FCC, hanya kanal 1, 6, dan 11 yang tidak saling tumpang tindih pada lebar 20 MHz.** Setiap kombinasi lain berbagi spektrum dan karenanya berbagi waktu udara dan interferensi. Interferensi, dalam kata sederhana, adalah energi lain di kanal Anda yang membuat simbol Anda lebih sulit dibaca — Wi-Fi tetangga, loncatan Bluetooth, oven yang bocor.

> [!TIP]
> Kanal lebih lebar ada di sini (40 MHz), tetapi pada pita sesempit ini mereka menelan dua dari tiga ruang bersih sekaligus, dan itulah mengapa desain yang hati-hati biasanya tetap pada 20 MHz di 2,4 GHz.

### 6.3 Pita 5 GHz: lebih banyak ruang, lebih banyak aturan

Rentang 5 GHz menawarkan jauh lebih banyak kanal, dikelompokkan dalam blok yang disebut pita U-NII. Rencana yang dipakai skill, dalam garis besar:

| Blok | Kanal (contoh) | Aturan khusus |
|------|----------------|---------------|
| U-NII-1 | 36–48 | Penggunaan dalam ruang biasa |
| U-NII-2A | 52–64 | DFS (lihat di bawah) |
| U-NII-2C | 100–144 | DFS (lihat di bawah) |
| U-NII-3 | 149–165 | Penggunaan biasa |

**DFS** berarti Dynamic Frequency Selection (seleksi frekuensi dinamis). Sebagian kanal 5 GHz berbagi dengan radar. Perangkat Wi-Fi yang memakainya harus mendengarkan radar, dan mengosongkan kanal jika radar muncul. Jadi access point yang lenyap dari kanal DFS mungkin sedang menaati hukum, bukan gagal — perincian yang ditekankan skill reconnaissance, karena salah membacanya merusak inventaris.

Dengan lebih banyak ruang, kanal lebih lebar menjadi praktis: lebar 40, 80, bahkan 160 MHz adalah hal normal di sini. Lebar membeli kecepatan (lebih banyak spektrum per aliran simbol) dengan harga yang diwajibkan skill untuk Anda catat: **tangkapan yang lebih sempit daripada lebar jaringan akan melewatkan atau merusak frame yang lebar.** Perangkat pendengar Anda harus setidaknya selebar percakapan yang Anda klaim telah Anda dengar.

### 6.4 Pita 6 GHz: kawasan baru yang bersih

Wi-Fi juga memakai spektrum 6 GHz — 5,925 sampai 7,125 GHz dalam alokasi FCC. Itu banyak ruang baru: 59 kanal selebar 20 MHz dalam rencana Amerika Serikat, sebelum penggabungan lebar. Ada dua gaya operasi: penggunaan dalam ruang berdaya rendah, dan penggunaan daya standar yang dikoordinasikan sistem geolokasi bernama AFC, yang memeriksa lokasi terhadap pemakai lama sebelum mengizinkan pemancaran.

Fakta yang relevan bagi keamanan adalah soal aturan, bukan ruang: **di 6 GHz, hanya keamanan WPA3 atau Enhanced Open yang diizinkan. WPA2 tidak diperbolehkan di sana, dan frame manajemen terproteksi diwajibkan.** Tidak adanya jalan mundur ke teknologi lama berarti tidak ada tempat persembunyian lama. Skill overview menyebut inventaris 6 GHz "lebih bersih, dan kesalahan konfigurasi lebih terlihat" — sekarang Anda bisa melihat mengapa: buku aturan pita ini mencabut pilihan lemah lama, bukan sekadar tidak menganjurkannya.

Wi-Fi 7 (802.11be) menambahkan lebar 320 MHz di pita ini. Polanya seharusnya sudah terasa akrab sekarang: setiap generasi membeli kecepatan dengan lebar, dan lebar menaikkan syarat bagi siapa pun yang menangkap secara jujur.

### 6.5 Lebar kanal, sekali lagi, sebagai satu gambaran

| Lebar | Di mana ia normal | Artinya bagi Anda |
|-------|-------------------|-------------------|
| 20 MHz | Di mana-mana; garis dasar | Satuan tempat kanal dihitung |
| 40 MHz | 5/6 GHz; jarang bijak di 2,4 GHz | Dua kanal dasar digabungkan |
| 80 MHz | 5/6 GHz, umum dewasa ini | Empat digabungkan; tangkapan harus menyamai |
| 160 MHz | 5/6 GHz, kelas atas | Delapan digabungkan; penempatan bersih lebih sedikit |
| 320 MHz | 6 GHz, hanya Wi-Fi 7 | Enam belas digabungkan; percakapan terlebar |

**Bonding** (penggabungan) adalah kata sehari-hari untuk menjahit kanal bersebelahan menjadi satu kanal lebar. Jaringan tetap menamai satu **kanal primer** — kanal tempat beacon dan kehidupan manajemennya berpusat — dan itulah mengapa inventaris mencatat kanal primer dan lebarnya secara terpisah.

### 6.6 Satu radio, satu kanal: fakta yang membentuk seluruh recon

Satu radio biasa bisa ditala ke tepat satu kanal, pada satu lebar, pada suatu saat. Ia tidak bisa mendengar kanal 6 dan kanal 44 sekaligus, sama seperti telinga Anda tidak bisa memperhatikan dua percakapan di ruangan berbeda sekaligus. Segala sesuatu dalam reconnaissance nirkabel mengalir dari ini:

- Untuk menyurvei, radio **meloncat** (hop): ia mengunjungi kanal secara bergiliran, berdiam sebentar pada masing-masing.
- Selama ia berdiam di tempat lain, ia tuli di sini. Loncatan cepat menemukan jaringan yang keras dan melewatkan yang pelan.
- Untuk menangkap satu percakapan secara utuh, radio harus **mengunci** (lock) ke kanal itu dan tinggal. Selama terkunci, setiap kanal lain menjadi gelap baginya.
- Dua pekerjaan sekaligus berarti dua radio. Peralatan survei yang serius memang membawa beberapa radio.

> [!TIP]
> Access point memancarkan beacon kira-kira setiap 102,4 milidetik secara bawaan (intervalnya 100 unit waktu, dan satu unit waktu adalah 1024 mikrodetik). Jadi diam 250–400 ms per kanal seharusnya menangkap dua atau tiga beacon dari access point normal, sedangkan diam mendekati 100 ms adalah perjudian. Angka-angka itu — dari skill reconnaissance — hanyalah aritmetika beacon dari paragraf ini.

---

## 7. Bagaimana perangkat Wi-Fi bertemu: percakapan asosiasi
> **Ide besar:** Keamanan Wi-Fi diputuskan di tempat terbuka, dalam beacon, probe, asosiasi, dan jabat tangan empat arah, sebelum frame data apa pun dilindungi.


Bagian ini menyusuri percakapan yang diasumsikan skill keamanan sudah bisa Anda bayangkan. Nama-nama dulu, dalam kata sederhana:

- **Access point (AP)** adalah radio yang menawarkan jaringan: biasanya kotak yang terhubung kabel ke gedung.
- **Station (STA)** adalah perangkat klien apa pun: ponsel, laptop, sensor.
- Nama manusiawi jaringan adalah **SSID**-nya.
- Satu radio pada AP punya alamat perangkat kerasnya sendiri, **BSSID** — dalam praktiknya, alamat MAC radio itu. Satu kotak bisa menampung beberapa BSSID.
- Himpunan AP yang berbagi satu SSID sebagai satu penempatan adalah **ESS**, extended service set. Berjalan di antara AP-AP-nya dimaksudkan terasa mulus.

```mermaid
flowchart LR
    A["7.1 · Beacon: AP memperkenalkan diri"]
    B["7.2 · Probe: klien memanggil"]
    C["7.3 · Autentikasi Open System"]
    D["7.3 · Asosiasi: klien terpasang"]
    E["7.4 · Handshake empat arah"]
    F["Frame data terenkripsi"]
    A --> B --> C --> D --> E --> F
```

### 7.1 Beacon: jaringan memperkenalkan diri, selamanya

Kira-kira sepuluh kali per detik (setiap 102,4 ms secara bawaan), setiap radio AP menyiarkan **<mark>beacon</mark>**: frame manajemen yang mengatakan, kira-kira, "Aku ada, namaku ini, di kanal ini, dan inilah yang bisa kulakukan dan yang kutuntut."

Beacon membawa klaim kemampuan dan keamanan dalam bidang terstruktur yang disebut information element. Jantung keamanannya adalah **elemen RSN**, yang mendaftar metode enkripsi dan autentikasi yang ditawarkan jaringan. Aturan skill overview pantas ditekankan: **elemen RSN dalam beacon asli adalah kebenaran; label pada kotak adalah pemasaran.** Beacon juga, secara historis dan secara desain, dikirim dalam teks terang dan tanpa autentikasi: siapa pun bisa membaca tawarannya, dan siapa pun bisa menyalinnya. Ingat kedua separuh kalimat itu pada Bagian 7.5.

### 7.2 Probe: klien memanggil jaringan yang mereka ingat

Klien tidak diam saat mencari. Klien mengirim **probe request** yang bertanya, "ada siapa di sini?", dalam dua rasa:

- **Broadcast probe** menanyakan jaringan apa saja.
- **Directed probe** menamai SSID tertentu — yang diingat klien dan diharapkan ditemukan.

AP yang cocok menjawab dengan **probe response**, yang pada dasarnya adalah beacon yang dialamatkan ke penanya.

Directed probe punya bayangan privasi: perangkat yang memanggil nama-nama jaringan yang pernah digabunginya sedang mengumumkan tempat-tempat yang pernah ia datangi. Ponsel modern telah belajar berhati-hati — mereka mengacak alamat yang mereka pakai untuk probing dan kebanyakan memakai broadcast probe — tetapi perangkat yang lebih tua dan lebih sederhana masih membacakan daftar mereka. Skill reconnaissance mengajarkan membaca ini secara agregat, sebagai fakta populasi, tidak pernah sebagai cara mengikuti seseorang. Pegang garis itu; ia ada di skill karena alasan hukum maupun teknis.

Jaringan juga bisa menyembunyikan SSID-nya dengan mengosongkan nama pada beacon. Vonis jujur dari skill: ini menyembunyikan sedikit. Nama itu tetap muncul dalam probe response dan frame asosiasi begitu klien asli terhubung, dan ia memaksa setiap klien mem-probe nama itu dengan menyebut namanya, ke mana pun ia pergi — kebocoran di atas, dibuat permanen secara desain.

### 7.3 Autentikasi dan asosiasi: bergabung, dalam dua langkah

Setelah jaringan ditemukan, klien bergabung dalam dua langkah yang namanya menyesatkan hampir semua orang pada awalnya:

1. **Autentikasi Open System.** Meski namanya megah, pada jaringan WPA2/WPA3 langkah ini nyaris tidak membuktikan apa-apa. Ia adalah formalitas dua frame: "boleh aku lanjut?" "Boleh." Bukti identitas yang asli datang belakangan.
2. **Asosiasi.** Klien dan AP menyepakati bahwa klien kini terpasang: kemampuan dikonfirmasi, ID asosiasi diberikan, dan pasangan ini bisa bertukar frame data — yang terenkripsi, begitu kunci ada (langkah berikutnya).

Jadi saat pemindai menunjukkan perangkat sebagai "terhubung", arti persisnya adalah *terasosiasi*. Apakah ia pernah membuktikan memegang rahasia jaringan adalah pertanyaan terpisah, dijawab oleh pertukaran yang mengikutinya. Skill bersikeras mencatat pertukaran mana yang benar-benar selesai, karena mencampuradukkan keduanya adalah cara jaringan lemah dilaporkan sebagai jaringan kuat.

### 7.4 Handshake empat arah, secara konsep

Inilah masalah yang dipecahkan handshake. Klien dan AP berbagi rahasia sejak awal — pada jaringan bergaya rumahan, frasa sandi Wi-Fi. Keduanya kini harus saling membuktikan memegangnya, menyepakati kunci enkripsi segar untuk sesi ini, dan melakukan semuanya di depan umum, di hadapan pendengar, tanpa pernah mengirim rahasianya sendiri.

Versi WPA2-Personal bekerja seperti ini, secara konsep, dengan nama hanya dipertahankan di tempat penting:

- Kedua pihak bisa menghitung kunci awal yang sama (**PMK**, pairwise master key) dari frasa sandi dan nama jaringan, memakai proses peregangan yang lambat dan disengaja — pada WPA2, fungsi PBKDF2 dengan HMAC-SHA1, dijalankan 4096 kali. Lambat adalah fitur: ia membebani setiap tebakan.
- **Pesan 1:** AP mengirim nilai acak segar (**nonce** — bilangan yang dipakai sekali).
- **Pesan 2:** klien membuat nonce-nya sendiri, menghitung kunci sesi dari kedua nonce dan PMK, dan mengirim balik nonce-nya ditambah **MIC** — message integrity code, checksum kriptografis — yang membuktikan ia bisa menghitung kunci itu.
- **Pesan 3:** AP, setelah memverifikasi MIC, mengirim buktinya sendiri dan menyerahkan kunci grup yang dipakai untuk lalu lintas broadcast, terenkripsi di bawah kunci sesi baru.
- **Pesan 4:** klien mengonfirmasi. Kedua pihak kini mengenkripsi frame data dengan kunci segar per sesi, dan percakapan pembuka berakhir.

Lalu lintas itu berjalan dalam frame bernama **<mark>EAPOL</mark>** — pembawa percakapan kunci ini di udara.

> [!IMPORTANT]
> Sekarang konsekuensi keamanannya, dinyatakan seterang yang dinyatakan skill overview: **pesan 1 dan 2 saja bisa cukup bagi pendengar untuk menguji tebakan frasa sandi secara offline, di rumah, selamanya.** Setiap tebakan bisa diregangkan, diubah menjadi kunci kandidat, dan diperiksa terhadap MIC yang ditangkap. Tidak ada apa pun di AP yang membatasi laju tebakan yang dibuat secara privat. Jadi pada jaringan WPA2-Personal, frasa sandi bukanlah satu kontrol di antara banyak kontrol — setelah penangkapan, ia secara efektif adalah keseluruhan kontrol, dan kekuatannya adalah temuannya.

Jalan pintas terkait ada pada sebagian AP: **PMKID**, pengenal yang diturunkan dari PMK, yang diserahkan sebagian AP selama pertukaran pertama untuk alasan roaming. Di tempat ia ada, pendengar bahkan mungkin tidak memerlukan klien untuk menangkap material yang bisa ditebak — percobaan asosiasi penilai sendiri bisa memancingnya keluar. Di tempat ia tidak ada, itu adalah hasil negatif yang dicatat, bukan kegagalan metode. Kedua separuhnya ada di skill; kedua separuhnya termasuk dalam laporan yang jujur.

WPA3-Personal mengganti pembuka ini dengan **SAE** — Simultaneous Authentication of Equals — pertukaran kunci terautentikasi kata sandi. Tujuan desainnya menjawab paragraf di atas secara langsung: setiap tebakan kata sandi memerlukan interaksi langsung dengan AP, dan tangkapan pasif saja seharusnya tidak menghasilkan oracle tebakan offline. Mode transisi — menawarkan WPA2 dan WPA3 bersama — membuka kembali jalur WPA2, dan itulah mengapa skill selalu mencatat *mode mana yang benar-benar dinegosiasikan*, tidak pernah hanya tajuk "WPA3".

### 7.5 Frame manajemen dan mengapa perlindungannya datang begitu lama

Beacon, probe, autentikasi, asosiasi, dan saudara malangnya — frame **deautentikasi** dan **disosiasi**, yang mengakhiri koneksi — semuanya adalah **frame manajemen**. Frame data mendapat enkripsi sejak WPA2 dan seterusnya. Frame manajemen, selama sebagian besar hidup Wi-Fi, tidak mendapat enkripsi maupun autentikasi.

Konsekuensinya adalah kalimat yang pantas dihafal: **siapa pun dalam jangkauan bisa menulis catatan sopan dengan tulisan tangan AP yang berbunyi "pergi sekarang", dan klien menaatinya.** Pemalsuan itu menggerakkan serangan gangguan dan, lebih berguna bagi penyerang, cara memaksa klien terhubung ulang — melakukan handshake empat arah segar di depan pendengar.

**Protected Management Frames (PMF)**, yang distandardisasi sebagai 802.11w, memperbaiki separuh pemalsuan: setelah kunci ada, frame manajemen penting membawa bukti kriptografis. Skill membaca dua bendera dalam elemen RSN:

| Keadaan PMF | Bendera (bacaan sederhana) | Arti jujur |
|-------------|----------------------------|------------|
| Tidak ada | Tidak mampu, tidak diwajibkan | Deauth palsu bekerja; keadaan klasik |
| Mampu / opsional | Mampu, tidak diwajibkan | Hanya klien yang menegosiasikan PMF yang terlindungi — vonis campuran, per klien |
| Diwajibkan | Mampu dan diwajibkan | Klien yang tidak bisa PMF tidak bisa bergabung; pemalsuan ditolak |

Dua batas yang ditekankan skill, diulang di sini karena keduanya adalah titik yang paling sering diklaim berlebihan dalam pelaporan nirkabel:

- PMF tidak mengenkripsi beacon, dan ia tidak mengautentikasi AP *sebelum* asosiasi. "PMF diwajibkan, maka evil twin mustahil" adalah salah. PMF menaikkan biaya trik berbantuan gangguan; mengikat identitas jaringan adalah tugas SAE atau pemeriksaan sertifikat enterprise, masing-masing dalam desainnya sendiri.
- Frame dari sebelum kunci terbentuk tetap punya batas. PMF melindungi percakapan yang sudah terbentuk, bukan seluruh bidang manajemen sejak frame pertama.

### 7.6 Tiga keluarga frame, dikumpulkan di satu tempat

Segala sesuatu di udara adalah satu dari tiga jenis. Reconnaissance kebanyakan hidup di jenis pertama; skill memilah setiap pengamatan menurut ketiganya.

| Jenis | Tugasnya | Contoh yang kini Anda kenal |
|-------|----------|-----------------------------|
| Manajemen | Mengatur siapa berada di jaringan mana | Beacon, probe, autentikasi, asosiasi, deautentikasi |
| Kontrol | Mengatur waktu udara itu sendiri, frame demi frame | RTS/CTS (meminta dan memberi giliran bicara), acknowledgement |
| Data | Membawa muatan sebenarnya | Lalu lintas Anda — terenkripsi setelah kunci ada |

---

## 8. Adaptor, mode monitor, dan apa sebenarnya tangkapan itu
> **Ide besar:** Tangkapan adalah bukti dengan syarat melekat: satu radio, satu kanal, satu lebar, satu titik, satu masa diam.


### 8.1 Adaptor punya mode, dan mode adalah pekerjaannya

Radio di laptop bisa bekerja dalam **mode** berbeda:

- **Mode managed** adalah kehidupan normal. Adaptor bergabung dengan satu jaringan, pada satu kanal, dan perangkat keras diam-diam membuang hampir segala hal lain yang didengarnya: jaringan lain, klien lain, frame manajemen, frame rusak. Sistem operasi menerima frame rapi bergaya Ethernet, seolah Wi-Fi adalah kabel.
- **<mark>Mode monitor</mark>** adalah mode penilai. Adaptor tidak bergabung dengan apa pun dan tidak memancar apa pun dengan sendirinya. Ia duduk pada satu kanal dan menyerahkan *semua yang bisa diuraikannya* ke host, dalam format frame asli Wi-Fi, termasuk frame manajemen dan kontrol.
- **Mode AP** membuat adaptor bertindak sebagai access point. Ia penting untuk kerja lab, bukan untuk mendengarkan.

Mode monitor sering dikacaukan dengan gagasan berkabel tentang mode promiscuous. Keduanya sepupu, bukan kembar. Tangkapan promiscuous berkabel melihat setiap frame pada segmennya. Tangkapan mode monitor melihat setiap frame yang **radio ini, ditala ke kanal ini, pada lebar ini, di titik ini, di atas derau, selama diam ini** bisa uraikan. Rangkaian kata itu bukan kepedanterian. Ia adalah perbedaan antara bukti dan tebakan, dan skill reconnaissance membangun seluruh metodenya — waktu diam, pola loncatan, tangkapan terkunci, lintasan berulang — di atas penghormatan terhadapnya.

```diff
- Mode monitor mendengar segala sesuatu di setiap kanal
+ Mode monitor mendengar apa yang bisa diuraikan satu radio, pada satu kanal, pada satu lebar, di satu titik
```

### 8.2 Radiotap: buku catatan lab tangkapan

Tangkapan mode monitor tidak menyimpan frame telanjang. Setiap frame didahului **<mark>header radiotap</mark>**: metadata yang ditambahkan *driver*, yang tidak pernah menjadi bagian frame di udara. Ia mencatat hal-hal seperti:

| Bidang radiotap | Apa yang diberitahukannya kepada analis |
|-----------------|------------------------------------------|
| Kanal dan frekuensi | Di kanal mana frame ini benar-benar terdengar |
| Sinyal antena (dBm) | RSSI untuk frame ini, pada antena ini |
| Derau antena (dBm) | Lantai derau pada saat itu, saat dilaporkan |
| Laju / MCS | Pertukaran modulasi mana yang dipakai pengirim |
| Cap waktu | Jam adaptor saat frame tiba |
| Indeks antena | Rantai antena mana yang mendengarnya |

> [!WARNING]
> Dua disiplin mengikuti. Pertama, mencabut radiotap menghancurkan bukti kanal dan lokasi; skill menyimpannya, selalu. Kedua, bidang yang tidak disediakan driver berarti *tidak ada*, bukan nol. Tangkapan tanpa nilai sinyal adalah tangkapan yang drivernya diam tentang sinyal — keterbatasan yang ditulis dalam catatan metode, bukan celah yang diisi angka karangan.

### 8.3 Mengapa chipset dan driver adalah takdir

> [!WARNING]
> Tidak setiap adaptor bisa mode monitor, dan klaim pemasaran bukan bukti. Yang menentukannya adalah revisi chipset yang persis dan drivernya: sebagian kombinasi berkelas acuan (skill reconnaissance menamai contoh lama dalam keluarga Atheros dan MediaTek), sebagian hanya bekerja lewat driver out-of-tree yang bisa dirusak pembaruan kernel, dan sebagian kartu bawaan terbatas atau menolak mentah-mentah. Aturan skill, dalam kata guru: **buktikan adaptor persis Anda, di mesin persis Anda, di rumah, sebelum mempercayai satu frame pun darinya di lokasi.** Adaptor yang diam-diam membuang frame tidak menghasilkan bukti kosong. Ia menghasilkan bukti yang percaya diri dan salah — jenis yang terburuk.

### 8.4 Membaca tangkapan, pada tingkat yang diasumsikan skill

Dengan mode monitor dan radiotap dipahami, file tangkapan berhenti menjadi kotak hitam. Kebiasaan kerja yang diharapkan skill hanya sedikit:

- Pilah menurut jenis frame dulu: manajemen memberi tahu klaim jaringan; data memberi tahu kehidupannya.
- Pisahkan satu BSSID pada satu waktu di ruang udara sibuk, atau Anda akan menganggap perilaku satu jaringan sebagai perilaku tetangganya.
- Perhatikan **nomor urut**: setiap pemancar menomori frame-nya. Celah dalam rangkaian satu pemancar biasanya berarti radio Anda ditala ke tempat lain saat frame-frame itu terbang — lubang yang bisa Anda buktikan, bukan keheningan yang boleh Anda tafsirkan.
- Perhatikan **bendera retry**: banyak pengiriman ulang dari satu perangkat menunjukkan perebutan, interferensi, atau perangkat di tepi cakupan. Sebuah pengamatan, dicatat skill — bukan vonis.

---

## 9. Keluarga nirkabel lain: fisika yang sama, tawar-menawar berbeda
> **Ide besar:** Keluarga lain adalah fisika yang sama dengan tawar-menawar berbeda — dan kerusakan hampir tidak pernah ada pada gelombangnya.


Segala sesuatu sejauh ini bisa digeneralisasi. Setiap keluarga di bawah adalah fisika gelombang yang sama, gagasan modulasi yang sama, masalah medium bersama yang sama — ditala ke tawar-menawar berbeda di antara jangkauan, kecepatan, daya, dan biaya. Bacalah mereka sebagai variasi, bukan subjek baru.

### 9.1 Bluetooth dan BLE: tetangga 2,4 GHz

Bluetooth hidup di pita ISM 2,4 GHz yang sama dengan Wi-Fi, tetapi mengirisnya jauh lebih tipis dan tidak pernah diam. Bluetooth Low Energy (BLE) memakai 40 kanal dengan jarak 2 MHz; tiga di antaranya — kanal 37, 38, dan 39, pada 2402, 2426, dan 2480 MHz — adalah **kanal advertising** tempat perangkat mengumumkan diri, mirip AP memancarkan beacon. Bluetooth Classic memakai 79 kanal selebar 1 MHz dan meloncat di antaranya sekitar 1600 kali per detik; BLE yang terhubung juga meloncat, mengikuti peta kanalnya sendiri. Meloncat sebagian adalah kesopanan (berbagi pita) dan sebagian ketahanan (kanal buruk hanya dikunjungi sebentar).

Bentuk keamanannya akan terasa akrab: perangkat mengiklankan diri kepada siapa pun dalam jangkauan, lalu berpasangan (pairing) — Just Works, passkey, perbandingan numerik, atau out-of-band — dan model pairing yang dipilih menentukan apakah tautannya hanya terenkripsi atau benar-benar terautentikasi. Refrain skill Bluetooth mencerminkan bab ini: kenyataan yang dinegosiasikan adalah temuannya, tidak pernah nomor versi pada kotak.

### 9.2 Zigbee, Z-Wave, dan Thread: tawar-menawar mesh

Mesh otomasi rumah menukar kecepatan dengan daya tahan baterai dan jalur yang menyembuhkan diri: perangkat saling meneruskan, jadi tidak ada satu tautan yang harus menjangkau jauh. Zigbee berjalan di atas IEEE 802.15.4 — pada 2,4 GHz, kanal bernomor 11 sampai 26, sengaja disisipkan di antara (dan sering terjepit di antara) kanal 1/6/11 milik Wi-Fi. Z-Wave menghindari keramaian itu sepenuhnya, memakai frekuensi sub-GHz — misalnya 868,42 MHz di Eropa dan 908,42 MHz di Amerika Utara — tempat panjang gelombang yang lebih panjang (sekitar 35 dan 33 cm) menyusup menembus bangunan dengan ramah.

Pelajaran keamanannya adalah tentang **kunci, bukan cipher**. Jaringan-jaringan ini umumnya berbagi satu kunci jaringan di seluruh mesh, dibagikan oleh koordinator pada saat bergabung. Jika transportasi kunci pada saat itu lemah — kunci bawaan yang dikenal luas adalah skandal historisnya — atau salinan milik satu node murah diekstrak dari memorinya, seluruh mesh terkompromi sampai kunci diganti. Baris skill mesh ini pantas dibawa: cipher jarang yang jebol; siklus hidup kunci yang jebol.

### 9.3 LoRaWAN: bisikan yang berjalan berkilometer

LoRa membidik arah berlawanan dari Wi-Fi: kecepatan sangat rendah, jangkauan sangat panjang, dengan tegukan baterai. Ia memakai modulasi chirp — simbol digambar sebagai nada yang menyapu naik atau turun dalam frekuensi — yang bisa digali penerima dari *bawah* lantai derau, menukar waktu dengan kepekaan. Di Eropa ia bekerja di sekitar 868 MHz, di Amerika Utara di sekitar 915 MHz, di bawah batas duty-cycle ketat pada banyak sub-pita: perangkat hanya boleh memancar sebagian kecil waktu.

LoRaWAN, lapisan jaringan di atasnya, punya kriptografi asli (AES-128, kunci per sesi, penghitung frame). Jadi, persis seperti mesh, temuannya hidup di provisioning: perangkat yang diaktivasi dengan kunci statis dan penghitung yang ter-reset, nilai join yang teramalkan, kunci yang tercetak di firmware contoh. Postur skill SDR mengatur semuanya: hanya menerima secara bawaan; memancar adalah keputusan terpisah yang berbobot hukum, diambil di dalam pelindung, pada perangkat milik sendiri, atau tidak sama sekali.

### 9.4 SDR: radio yang terbuat dari perangkat lunak

**Software-defined radio (SDR)** menggeser batasnya: alih-alih perangkat keras tetap yang mendemodulasi satu keluarga, ujung depan radio umum mengambil sampel irisan spektrum dan perangkat lunak yang melakukan demodulasi. Satu perangkat karena itu bisa *mendengarkan* hampir apa pun — sensor cuaca, pengirim tekanan ban, pager, LoRa, hal-hal yang belum bernama — lewat satu alur: survei spektrum, kenali sinyal, demodulasi, uraikan, pahami.

Keluwesan itu adalah alasan SDR menjadi instrumen pendengar universal cabang ini, dan alasan skill mengelilinginya dengan tata krama terketat cabang ini.

> [!CAUTION]
> **Gerbangnya:** Mendengar itu mudah dan biasanya tidak berbahaya bagi udara. Memancar diatur di mana-mana, berbahaya pada frekuensi terproteksi, dan tidak pernah menjadi langkah berikutnya yang kasual.

### 9.5 GNSS: sinyal yang tiba lebih lemah daripada derau

Navigasi satelit pantas mendapat kekagumannya sendiri yang jujur. Sinyal sipil utama GPS, L1, duduk pada 1575,42 MHz — panjang gelombang sekitar 19 cm. Daya terima minimum yang dispesifikasikan di permukaan adalah sekitar −158,5 dBW, kira-kira 10⁻¹⁶ watt: *di bawah* derau termal dalam bandwidth-nya sendiri. Penerima memulihkannya dengan korelasi — mencocokkan pola kode samar yang dikenal sampai ia terakumulasi keluar dari desis, seperti telinga Anda menangkap satu suara akrab dari keramaian.

Penerima mendengarkan beberapa satelit, mengukur waktu tiba kode masing-masing, dan memecahkan tiga koordinat posisinya ditambah galat jamnya sendiri — empat yang tak diketahui, jadi empat satelit adalah minimumnya.

Moral keamanannya adalah yang paling gamblang di cabang ini: kode dan format pesan sipil bersifat publik, sinyal tidak membawa bukti asal, dan apa pun yang berkorelasi, sedikit lebih keras daripada langit, akan dipercaya. Spoofing karena itu bukan bug pada penerima. Ia adalah sifat desain sinyal — dan itulah mengapa skill GNSS menguji *ketahanan* (apakah sistem menyadari, membunyikan alarm, bertahan?) di dalam tatanan laboratorium berkabel dan berpelindung, dan memperlakukan eksperimen terpancar pada pita ini sebagai garis hukum, bukan garis teknis.

### 9.6 Keluarga-keluarga itu, berdampingan

| Keluarga | Rumah khas | Skala panjang gelombang | Tawar-menawar yang dibuatnya | Di mana keamanannya biasanya jebol |
|----------|------------|--------------------------|------------------------------|-------------------------------------|
| Wi-Fi | 2,4 / 5 / 6 GHz | 12,5 / 6 / 5 cm | Kecepatan diutamakan | Percakapan pembuka; pilihan lama |
| Bluetooth / BLE | 2,4 GHz | 12,5 cm | Kenyamanan, daya rendah | Model pairing dinegosiasikan turun |
| Zigbee / Thread | 2,4 GHz (802.15.4) | 12,5 cm | Mesh, baterai | Transportasi dan penyimpanan kunci jaringan |
| Z-Wave | Sub-GHz, regional | sekitar 33–35 cm | Mesh, penembusan dinding | Penurunan di antara generasi keamanan |
| LoRaWAN | Sub-GHz, regional | sekitar 33–35 cm | Jangkauan, baterai | Provisioning: kunci statis atau bocor |
| GNSS | 1575,42 MHz (GPS L1) | sekitar 19 cm | Posisi dan waktu global | Tidak ada autentikasi untuk dijebol — percaya secara desain |

Satu fisika, enam tawar-menawar, satu moral berulang: **yang jebol hampir tidak pernah gelombangnya. Yang jebol adalah apa yang disepakati perangkat untuk dipercaya selama berbicara di atasnya.**

---

## 10. Ke mana pergi dari sini
> **Ide besar:** Reconnaissance lebih dulu, peta keamanan kedua, spesialis ketiga — pasif sebelum aktif, bukti sebelum klaim.


Anda kini memegang gambaran yang diasumsikan setiap skill nirkabel:

- Sinyal adalah gelombang: frekuensi, panjang gelombang, daya.
- Antena menukar arus dengan gelombang pada ukuran yang ditetapkan fisika.
- Modulasi menulis informasi ke atas gelombang, menukar kecepatan dengan ketahanan, dari momen ke momen.
- Mediumnya bersama dan bisa diamati, jadi siapa pun dalam jangkauan berada di depan pintu — itulah disiplinnya.
- Percakapan pertemuan Wi-Fi — beacon, probe, asosiasi, handshake empat arah — adalah tempat keamanannya diputuskan, di depan umum, sebelum satu frame data pun terlindungi.
- Tangkapan adalah bukti dengan syarat melekat: satu radio, satu kanal, satu lebar, satu diam.
- Keluarga lain adalah fisika yang sama yang memakai tawar-menawar berbeda.

Dari pintu depan ini, cabang membuka berurutan:

1. **Reconnaissance dulu.** [Skill Wi-Fi Reconnaissance](../../Arsenal/wireless/offensive-wifi-recon/SKILL.md) mengubah Bagian 8 menjadi metode: pembuktian adaptor, rencana kanal, disiplin diam, inventaris.
2. **Peta keamanan Wi-Fi.** [Skill Wi-Fi Security Overview](../../Arsenal/wireless/offensive-wifi/SKILL.md) mengklasifikasikan apa yang ditemukan inventaris Anda dan mengarahkan setiap jaringan ke cabang spesialisnya.
3. **Cabang-cabang spesialis**, masing-masing satu skill: WPA2-PSK dan masalah tebakan offline; WPA3-SAE dan penurunan mode transisi; WPA-Enterprise dan validasi sertifikat; pendaftaran WPS; dan kerja evil-twin — semuanya di bawah [Arsenal/wireless/](../../Arsenal/wireless/).
4. **Keluarga lain**, saat target Anda berbicara dengan mereka: skill Bluetooth, Zigbee/Z-Wave, LoRaWAN & SDR, dan GNSS di direktori yang sama — masing-masing kini bisa dibaca sebagai variasi bab ini.

Kerjakan berurutan, di lab atau pada jaringan yang Anda miliki atau yang secara eksplisit Anda diizinkan menilai. Pasif sebelum aktif, bukti sebelum klaim, dan fisika — seperti kini bisa Anda lihat sendiri — di bawah segalanya.

## Sumber & bacaan lanjutan
> **Ide besar:** Keluarga standar 802.11 dan spesifikasi WPA3 adalah sumber primer di balik gambaran bab ini.


- IEEE 802.11 — keluarga standar Wireless LAN; sumber utama untuk frame, kanal, dan PMF (802.11w).
- Wi-Fi Alliance, *WPA3 Specification* — SAE, H2E, dan aturan keamanan 6 GHz yang dinyatakan di Bagian 6.4.
- FCC Part 15 dan ETSI EN 300 328 / EN 301 893 — teks regulasi di balik rencana pita dan DFS.
- M. Vanhoef dan E. Ronen, "Dragonblood" (IEEE S&P 2020) — riset mode transisi dan saluran samping WPA3 yang diringkas di Bagian 7.4.
- M. Vanhoef dan F. Piessens, "Key Reinstallation Attacks" (ACM CCS 2017) — KRACK, untuk kedalaman handshake.
- J. Steube / proyek hashcat (2018) — pengungkapan tangkapan PMKID tanpa klien pada Bagian 7.4.
- Bluetooth SIG, *Bluetooth Core Specification* — rencana kanal BLE dan model pairing pada Bagian 9.1.
- LoRa Alliance, *LoRaWAN Specification* — lapisan jaringan yang diringkas di Bagian 9.3.
- GPS Interface Specification (IS-GPS-200) — sinyal L1 dan angka daya terima pada Bagian 9.5.
- Dokumentasi proyek Radiotap (radiotap.org) — format metadata tangkapan pada Bagian 8.2.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
