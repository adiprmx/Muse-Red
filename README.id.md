# Muse-Red

**Kumpulan skill keamanan ofensif, defensif, dan reverse engineering untuk Muse — file `SKILL.md` siap pasang yang mengubah Muse (agen AI personal dari Meta) menjadi operator keamanan yang paham konteks.**

[English](README.md)

> [!IMPORTANT]
> **Status: privat, sedang dibangun.** Library ini dibangun per batch dan tetap privat sampai setiap skill lolos standar kedalaman dan audit perbandingan melawan library sejenis lolos di semua sisi.

## Ringkasan

`muse-red` adalah library skill keamanan untuk sistem skill Muse. Setiap skill adalah satu file `SKILL.md` yang terstruktur dan mandiri, berisi metodologi ahli untuk satu permukaan spesifik — dari SQL injection sampai shellcode, dari reverse engineering berbasis Ghidra sampai threat hunting.

Total katalog saat ini: **155 skill dalam 36 kategori.** Satu `SKILL.md` induk di root repo memetakan dan mengarahkan seluruh library; setiap file spesialis berdiri sendiri sepenuhnya.

> [!CAUTION]
> **Kegunaan:** pengujian keamanan berizin (red team), triase bug bounty, riset keamanan, persiapan CTF, dan eksplorasi permukaan serangan secara metodis — hanya pada sistem milik sendiri atau yang izin tertulisnya jelas. Lihat [SECURITY.md](SECURITY.md).

## Untuk siapa library ini (urutan prioritas)

1. **Muse (agen AI personal dari Meta) — audiens utama.** Jalur pasang, deskripsi trigger, dan referensi tooling ditulis untuk Muse lebih dulu; `SKILL.md` di root adalah entrypoint dan router Muse.
2. **AI lain.** Setiap skill adalah Markdown polos yang portabel dengan frontmatter `name`/`description` standar (format Agent Skills terbuka), tanpa sintaks proprietary Muse, sehingga Claude dan agen lain bisa memuat file yang sama. Arahkan agen ke indeks `SKILL.md` root, lalu biarkan ia membuka satu skill spesialis yang cocok dengan tugasnya.
3. **Manusia nyata yang mau nyontek & belajar.** Silakan salin dan pelajari — memang untuk itu library ini dibuat, dan lisensinya sendiri, Muse-Red License (MRL), secara eksplisit mengizinkan dengan syarat atribusi. Pintu masuk untuk manusia adalah **[Library](Library/README.id.md)**: satu sayap penuh di repo ini yang ditulis sebagai guru — bahasa sederhana dulu, setiap istilah dijelaskan, bab-babnya mulai dari nol mutlak sampai kedalaman profesional penuh, dan setiap bab tersedia dalam Bahasa Inggris dan Bahasa Indonesia. [LEARNING-PATH.md](LEARNING-PATH.id.md) menyusun setiap kategori menjadi rute belajar berurutan (mulai dari sini -> lanjut -> tingkat lanjut) lengkap dengan level kesulitan per skill (Foundations / Operator / Advanced), jadi repo ini bisa dipelajari seperti buku teks.

## Cara pasang

Di Muse.ai: minta Muse kamu memasang pack dari repo ini, lalu sebutkan target dan scope yang berizin. Di lokal/VM:

```bash
git clone https://github.com/adiprmx/Muse-Red ~/workspace/custom-skills/muse-red
```

Detail kategori, standar penulisan skill, dan roadmap lengkap ada di [README.md](README.md) (Inggris) dan [CONTRIBUTING.md](CONTRIBUTING.md).

## Lisensi

Muse-Red License (MRL) v1.0 — lisensi buatan proyek ini sendiri: boleh dipakai, disalin, diubah, dipelajari, dan disebarluaskan (termasuk untuk layanan berbayar) dengan atribusi; pack turunan tetap memakai lisensi yang sama; nama Muse-Red sendiri tidak dilisensikan. Lihat [LICENSE](LICENSE).

## Penafian

Muse-Red adalah proyek independen, tidak berafiliasi dengan Meta maupun Anthropic.
