![Banner Muse-Red](assets/banner.png)

<div align="center">

# MUSE-RED

### Satu library, dua sayap: arsenal untuk agen, perpustakaan untuk manusia.

**Library keamanan spektrum-penuh untuk Muse — 155 skill agen yang mengeksekusi, dan satu sayap manusia dwibahasa yang mengajar. Pengetahuan yang sama, dua pembaca, nol pengisi.**

[![Skill](https://img.shields.io/badge/SKILL-155-b91c1c?style=for-the-badge)](Arsenal/)
[![Kategori](https://img.shields.io/badge/KATEGORI-36-d97706?style=for-the-badge)](SKILL.md)
[![Library](https://img.shields.io/badge/LIBRARY-124%20FILE-0f766e?style=for-the-badge)](Library/README.id.md)
[![Lisensi](https://img.shields.io/badge/LISENSI-MUSE--RED%20(MRL)-2563eb?style=for-the-badge)](LICENSE)

[![Arsenal — untuk agen](https://img.shields.io/badge/ARSENAL-UNTUK_AGEN-0f766e?style=flat-square)](Arsenal/)
[![Library — untuk manusia](https://img.shields.io/badge/LIBRARY-UNTUK_MANUSIA-0f766e?style=flat-square)](Library/README.id.md)
[![Cara Pasang](https://img.shields.io/badge/CARA_PASANG-0f766e?style=flat-square)](#cara-pasang)
[![Jalur Belajar](https://img.shields.io/badge/JALUR_BELAJAR-0f766e?style=flat-square)](LEARNING-PATH.id.md)
[![English](https://img.shields.io/badge/README-ENGLISH-0f766e?style=flat-square)](README.md)

</div>

> [!CAUTION]
> **Hanya untuk penggunaan berizin.** Semua isi library ini dibuat untuk sistem milikmu sendiri atau yang izin pengujiannya eksplisit. Setiap skill dibuka dengan gerbang otorisasi, dan gerbang itu bukan hiasan. Baca [SECURITY.md](SECURITY.md) sebelum menjalankan apa pun.

> [!IMPORTANT]
> **Status: PUBLIK — v1.0.14.** Rilis kedalaman Arsenal + aktivasi mandiri: setiap skill minimal 900 baris, setiap skill punya Sources dan walkthrough/contoh kerja, dan clone dingin mengaktifkan dirinya lewat `AGENTS.md` + `llms.txt`. Repo ini adalah orisinal kanoniknya.

## Dua sayap, satu library

Kebanyakan paket keamanan AI memberimu segenggam checklist dangkal lalu menyebutnya cakupan — dan tidak memberi apa-apa untuk manusia yang ingin benar-benar paham pekerjaannya. Muse-Red dibangun dengan doktrin kebalikannya, dan dibangun dalam dua sayap:

> <mark>**Tidak ada skill yang rilis tipis. Tidak ada topik yang rilis hilang. Tidak ada angka di halaman ini yang berupa klaim: semuanya hasil pengukuran.**</mark>

| | <kbd>Arsenal/</kbd> — untuk agen | <kbd>Library/</kbd> — untuk manusia |
|---|---|---|
| **Pembaca** | Muse lebih dulu; agen AI lain sesudahnya | Manusia nyata, dari nol mutlak sampai kedalaman profesional |
| **Bentuk** | **155 file `SKILL.md`** dalam **36 kategori**, **224.863 baris** metodologi | **124 file**, **44.403 baris**, ditulis sebagai guru: bahasa sederhana dulu, setiap istilah dijelaskan |
| **Bahasa** | Markdown untuk agen, frontmatter `name`/`description` standar | **Dwibahasa** — setiap bab dalam Bahasa Inggris **dan** Bahasa Indonesia |
| **Cara pakai** | Dimuat saat dibutuhkan: agen membuka tepat satu skill spesialis yang cocok dengan tugasnya | Dibaca berurutan seperti buku teks, bab demi bab |
| **Mulai dari** | [`SKILL.md`](SKILL.md) di root — router-nya | [`Library/README.id.md`](Library/README.id.md) — pintu depannya |

Dua file yang menyatukan kedua sayap:

- **[`SKILL.md`](SKILL.md) — router.** Satu file induk di root memetakan seluruh Arsenal dan mengarahkan setiap tugas keamanan berizin ke skill spesialis yang tepat. Agen mulai dari sini; manusia yang mendarat di sini diarahkan ke Library.
- **[`tree.json`](tree.json) — indeks.** Peta machine-readable dari seluruh pohon repo, kedua sayap, supaya tooling (dan agen) bisa menavigasi library ini tanpa menebak-nebak path.

```text
Muse-Red/
├── SKILL.md      ← router: agen masuk dari sini, manusia diarahkan lanjut
├── tree.json     ← indeks machine-readable seluruh pohon repo
├── Arsenal/      ← 155 skill · 36 kategori · 224.863 baris · untuk agen
└── Library/      ← 124 file · 44.403 baris · Inggris + Indonesia · untuk manusia
```

### Sayap Arsenal

Setiap skill spesialis adalah satu file mandiri: gerbang otorisasi lebih dulu, alur kerja bernomor, tabel teknik alih-alih dinding prosa, pijakan adversary dari perilaku aktor nyata, walkthrough terapan, dan self-check penutup. Skill dimuat saat dibutuhkan, jadi agen hanya membawa keahlian yang persis dibutuhkan tugasnya, tidak lebih. Ke-36 kategorinya membentang dari web, API, Active Directory, wireless, dan cloud, melewati blok reverse engineering berisi 15 skill, malware, operasi keamanan, forensik, threat hunting, dan purple team — sampai ke blockchain, keamanan fisik, otomotif, telekomunikasi, dan keamanan game.

### Sayap Library

Pintu masuk untuk manusia adalah **[Library](Library/README.id.md)**: satu sayap penuh di repo ini yang ditulis sebagai guru — bahasa sederhana dulu, setiap istilah dijelaskan, bab-babnya mulai dari nol mutlak sampai kedalaman profesional penuh, dan setiap bab tersedia dalam Bahasa Inggris dan Bahasa Indonesia. [LEARNING-PATH.id.md](LEARNING-PATH.id.md) lalu menyusun ke-36 kategori menjadi rute mulai-dari-sini, lanjut, dan tingkat lanjut, lengkap dengan level kesulitan jujur per skill (Foundations / Operator / Advanced), jadi repo ini terbaca seperti buku teks, bukan tumpukan file.

> Agen mengeksekusi dari Arsenal. Manusia belajar dari Library. Tidak ada sayap yang jadi lampiran sayap lainnya.

## Untuk siapa library ini (urutan prioritas)

1. **Muse (agen AI personal dari Meta) — audiens utama.** Jalur pasang, deskripsi trigger, dan referensi tooling ditulis untuk Muse lebih dulu. `SKILL.md` di root adalah entrypoint dan router Muse menuju Arsenal.
2. **Agen AI lain.** Setiap skill adalah Markdown polos yang portabel dengan frontmatter `name`/`description` standar (format Agent Skills terbuka) dan nol sintaks proprietary Muse. Arahkan agen mana pun ke indeks `SKILL.md` di root; ia membuka satu file spesialis yang cocok dengan tugasnya. Bagian tooling menyebut kapabilitasnya lebih dulu, contoh tool-nya sesudahnya, jadi agen mana pun bisa memetakannya ke tangannya sendiri.
3. **Manusia nyata.** Silakan salin dan pelajari — memang untuk itu sayap Library dibuat. Mulai dari [Library/README.id.md](Library/README.id.md), dalam Bahasa Indonesia atau Inggris, dan pakai [LEARNING-PATH.id.md](LEARNING-PATH.id.md) untuk menyusun urutan naiknya.

Perbandingan terukur head-to-head melawan **the incumbent in red** — sensus penuh, setiap angka bisa dicek — disimpan lebih ke bawah di [README.md](README.md) (Inggris), di bagian scoreboard. Ia tidak lagi memimpin halaman, karena arsitekturnyalah intinya; scoreboard cuma kuitansinya.

## Cara pasang — salin, tempel, aktif

### Untuk pengguna Muse (tanpa terminal)

Tempel ini ke Muse kamu, persis apa adanya:

```text
Tolong pasang dan aktifkan Muse-Red dari https://github.com/adiprmx/Muse-Red — clone repo-nya, jalankan installer-nya ke lokasi custom-skills saya, baca router SKILL.md di root, lalu konfirmasi berapa skill yang terpasang dan di mana. Setelah itu tanya target dan scope berizin saya sebelum pekerjaan keamanan aktif apa pun.
```

Muse kamu akan menaruh router di `~/workspace/custom-skills/muse-red/SKILL.md` dan para spesialis di `~/workspace/custom-skills/muse-red-<skill>/SKILL.md` — kedalaman yang memang ditemukan Muse, dengan prefix supaya skill lamamu tidak pernah tertimpa.

### Untuk pengguna terminal (satu baris)

```bash
tmp=$(mktemp -d) && git clone --depth 1 https://github.com/adiprmx/Muse-Red.git "$tmp/muse-red" && "$tmp/muse-red/install.sh" --target "$HOME/workspace/custom-skills"
```

Satu baris itu clone sekaligus pasang secara non-interaktif, lalu mencetak baris `SUCCESS:` yang menyebut berapa skill terpasang dan di mana. Tanpa prompt, tanpa langkah kedua.

Mode lain dari clone yang sudah kamu punya: `./install.sh` memasang sayap `Arsenal/` ke target bawaan tanpa pernah bertanya; tambahkan `--with-library` untuk ikut menyalin sayap manusia `Library/`, `--category web` untuk satu kategori, `--dry-run` untuk melihat dulu, `--list` untuk daftar kategori.

Detail kategori, standar penulisan skill, dan roadmap lengkap ada di [README.md](README.md) (Inggris) dan [CONTRIBUTING.md](CONTRIBUTING.md).

## Lisensi

Muse-Red License (MRL) v1.0 — lisensi buatan proyek ini sendiri: boleh dipakai, disalin, diubah, dipelajari, dan disebarluaskan (termasuk untuk layanan berbayar) dengan atribusi; pack turunan tetap memakai lisensi yang sama; nama Muse-Red sendiri tidak dilisensikan. Lihat [LICENSE](LICENSE).

## Penafian

Muse-Red adalah proyek independen, tidak berafiliasi dengan Meta maupun Anthropic.
