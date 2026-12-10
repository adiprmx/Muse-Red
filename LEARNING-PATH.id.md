# Muse-Red — Jalur Pembelajaran

Rute belajar terurut untuk pembaca manusia. Setiap blok berjalan
**mulai di sini -> berikutnya -> lanjutan**; setiap skill membawa
tingkat kesulitan yang jujur, dicerminkan oleh baris `Level:` di
bagian Overview skill itu:

- **Fondasi** — orientasi, konsep inti, dan dasar-dasar metodologi.
  Baca ini terlebih dahulu di blok mana pun.
- **Operator** — materi praktisi yang bekerja: alur kerja lengkap,
  tabel teknik, perangkat nyata.
- **Lanjutan** — topik spesialis mendalam yang mengasumsikan materi
  Operator di blok yang sama (dan sering kali di blok-blok
  tetangga).

> [!TIP]
> Anda tidak perlu membaca blok sesuai urutan — pilih blok yang cocok dengan tujuan Anda — tetapi di dalam sebuah blok, ikuti rutenya dari atas ke bawah. Setiap skill berdiri sendiri; rute ada agar konsep-konsep mendarat dalam urutan mereka saling membangun.

## Mulai di Library (sayap manusia)

Skill-skill di bawah ini adalah referensi operator. Jika Anda
adalah pembaca manusia — terutama pembaca baru — mulailah di
**[Library/](Library/README.id.md)**, sayap repositori ini yang
ditulis sebagai guru: bahasa sederhana terlebih dahulu, setiap
istilah dijelaskan, materi yang sama dicapai secara bertahap.
Setiap bab Library hadir sebagai pasangan Bahasa Inggris + Bahasa
Indonesia (`chapter.md` / `chapter.id.md`); halaman ini adalah
cerminan Bahasa Indonesia dari [LEARNING-PATH.md](LEARNING-PATH.md),
dan pembaca Indonesia mengikuti rute yang sama menggunakan daun
`.id.md`.

Lima jalur di bawah ini menyelingi bab Library dengan blok yang
dibukanya. Panjat batang terlebih dahulu, jalur mana pun yang
Anda pilih:

**Batang (setiap jalur mulai di sini):** [00 · Tentang Library Ini](Library/00-about-this-library.id.md) -> [01 · Cara Kerja Web](Library/01-foundations-how-the-web-works.id.md) -> [02 · Jaringan, Sistem, dan Identitas](Library/02-foundations-networks-systems-and-identity.id.md) -> [03 · Bagaimana Pekerjaan Keamanan Dibingkai](Library/03-foundations-how-security-work-is-framed.id.md) -> [04 · Cara Kode Berjalan](Library/04-foundations-how-code-runs.id.md) -> [05 · Membaca Log dan Paket](Library/05-foundations-reading-logs-and-packets.id.md) — dengan [Glosarium](Library/concepts/glossary.id.md) terbuka di samping Anda.

- **Jalur ofensif:** batang -> [Lapisan 2 dan Lapisan 3, Dijelaskan](Library/network/local-network/layer-2-and-3-explained.id.md) -> [REST, Dijelaskan](Library/api/discovery-and-design/rest-explained.id.md) -> [Injeksi SQL, Langkah demi Langkah](Library/web/injection/sql-injection-walkthrough.id.md) -> [JWT, Langkah demi Langkah](Library/auth/tokens-and-sessions/jwt-walkthrough.id.md) -> [Menelusuri Alur Kerja Rekonaisans](Library/recon/osint/recon-workflow-walkthrough.id.md) -> [Cara Kerja Active Directory](Library/active-directory/directory-foundations/how-active-directory-works.id.md) -> [Akses Awal, Dijelaskan](Library/infrastructure/initial-access-and-ops/initial-access-explained.id.md) -> [TLS, Dijelaskan](Library/cryptography/applied-crypto/tls-explained.id.md) -> [Fuzzing, Dijelaskan](Library/fuzzing/fuzzing-craft/fuzzing-explained.id.md) -> lalu Blok 1, 2, dan 5 di bawah.
- **Jalur defensif:** batang -> [Menelusuri Triase Alert SOC](Library/security-operations/alert-triage/soc-alert-triage-walkthrough.id.md) -> lalu Blok 10 di bawah (operasi, forensik, ancaman, audit, pelaporan).
- **Jalur ungu:** batang -> bab-bab jalur ofensif dan defensif -> lalu Blok 11 di bawah.
- **Jalur rekayasa balik:** batang -> [Membaca Biner](Library/reverse-engineering/first-steps/reading-a-binary.id.md) -> lalu Blok 9 di bawah.
- **Penyimpangan konsep-dulu (jalur mana pun):** [Dasar-Dasar Radio, Dijelaskan](Library/wireless/radio-basics-explained.id.md) sebelum Blok 3; [Apa Sebenarnya Crash Itu](Library/exploit-dev/memory-corruption/what-a-crash-really-is.id.md) sebelum Blok 6.
- **Penyimpangan sejarah (jalur mana pun):** [sayap Sejarah](Library/history/README.id.md) — [Bagaimana Profesi-Profesi Itu Terpisah](Library/history/how-the-professions-split.id.md), [Peristiwa Penting (Landmark), Dijelaskan](Library/history/landmark-incidents-explained.id.md), [Bagaimana Web Memperoleh Permukaan Serangannya](Library/history/how-the-web-got-its-attack-surface.id.md), dan [Bangkitnya SOC](Library/history/the-rise-of-the-soc.id.md) — baca kapan pun sesudah batang, untuk kisah di balik skill-skillnya.
- **Daun cabang baru (jalur mana pun):** [Cara Kerja Identitas Cloud](Library/cloud/cloud-foundations/how-cloud-identity-works.id.md), [Pengujian Aplikasi Seluler, Dijelaskan](Library/mobile/app-testing/mobile-app-pentesting-explained.id.md), dan [Pengujian Firmware, Dijelaskan](Library/iot/firmware/firmware-pentesting-explained.id.md) membuka cabang cloud, mobile, dan IoT — panjat mereka sebelum baris cloud, mobile, dan IoT di Blok 4.

> [!NOTE]
> Pintu depan Library sendiri — [Library/README.id.md](Library/README.id.md) — menggambar seluruh pohon dan menyebutkan nama setiap bab yang masih harus ditumbuhkan; ketika daun baru mendarat, mereka dijalin ke dalam jalur-jalur ini. Seluruh kanopi Arsenal dalam satu halaman: [Library/mindmap.id.md](Library/mindmap.id.md).

## Blok 1 — Web, API & identitas

Mulai: `offensive-sqli` (Fondasi) -> `offensive-xss` (Operator) -> `offensive-ssrf` (Operator) -> `offensive-idor` (Fondasi) -> `offensive-business-logic` (Operator)

Lalu: `offensive-ssti` (Operator) -> `offensive-xxe` (Operator) -> `offensive-file-upload` (Operator) -> `offensive-deserialization` (Lanjutan) -> `offensive-request-smuggling` (Lanjutan) -> `offensive-race-condition` (Operator) -> `offensive-parameter-pollution` (Operator) -> `offensive-open-redirect` (Fondasi) -> `offensive-graphql` (Operator) -> `offensive-waf-bypass` (Lanjutan) -> `offensive-rce` (Lanjutan)

Kedalaman web gelombang 2: `offensive-csrf` (Operator) -> `offensive-cors` (Operator) -> `offensive-cache-deception` (Operator) -> `offensive-nosql-injection` (Operator) -> `offensive-ldap-xpath-injection` (Operator) -> `offensive-prototype-pollution` (Lanjutan)

Kedalaman protokol: `offensive-http3-attacks` (Operator) -> `offensive-websocket-security` (Operator)

API: `api-discovery-recon` (Fondasi) -> `api-authn-authz` (Operator) -> `api-abuse-rate-limit` (Operator) -> `grpc-security-testing` (Operator)

Identitas: `session-cookie-security` (Fondasi) -> `offensive-jwt` (Operator) -> `offensive-oauth` (Operator) -> `identity-federation` (Lanjutan) -> `offensive-idp-attacks` (Lanjutan)

## Blok 2 — Recon, jaringan & Active Directory

Mulai: `offensive-osint-methodology` (Fondasi) -> `offensive-osint` (Operator) -> `social-reconnaissance` (Operator) -> `persona-development` (Lanjutan) -> `offensive-dns-attacks` (Operator) -> `offensive-network-attacks` (Operator) -> `network-mitm` (Operator) -> `edge-device-exploitation` (Lanjutan)

Active Directory: `offensive-active-directory` (Operator) -> `kerberos-attacks` (Lanjutan) -> `adcs-abuse` (Lanjutan) -> `windows-internals` (Lanjutan)

## Blok 3 — Nirkabel & RF

Mulai: `offensive-wifi` (Fondasi) -> `offensive-wifi-recon` (Fondasi) -> `offensive-wpa2-psk` (Operator) -> `offensive-wps` (Operator)

Lalu: `offensive-wpa3-sae` (Lanjutan) -> `offensive-wpa-enterprise` (Lanjutan) -> `offensive-evil-twin` (Operator) -> `offensive-bluetooth` (Operator) -> `offensive-zigbee-zwave` (Lanjutan) -> `offensive-lorawan-sdr` (Lanjutan) -> `offensive-gps-gnss-spoofing` (Lanjutan)

## Blok 4 — Cloud, mobile & IoT

Cloud: `offensive-cloud` (Operator) -> `container-escape` (Lanjutan) -> `kubernetes-security` (Operator)

Suite SaaS: `offensive-m365` (Operator) -> `offensive-google-workspace` (Operator)

Mobile: `offensive-mobile` (Operator) -> `mobile-runtime-instrumentation` (Lanjutan)

IoT: `offensive-iot` (Fondasi) -> `firmware-pentest` (Operator) -> `hardware-interfaces` (Operator) -> `embedded-protocols` (Lanjutan) -> `fault-injection-side-channels` (Lanjutan) -> `rtos-security` (Lanjutan)

## Blok 5 — Operasi: akses awal sampai pasca-eksploitasi

Mulai: `offensive-initial-access` (Operator) -> `privesc-linux` (Operator) -> `privesc-windows` (Operator) -> `lateral-movement` (Operator) -> `persistence-mechanisms` (Operator) -> `data-exfiltration` (Operator)

Operasi lanjutan: `c2-infrastructure` (Lanjutan) -> `redteam-opsec` (Lanjutan) -> `offensive-edr-evasion` (Lanjutan) -> `offensive-shellcode` (Lanjutan) -> `keylogger-development` (Lanjutan) -> `offensive-advanced-redteam` (Lanjutan)

Pendukung: `database-security` (Operator), `crypto-implementation-attacks` (Lanjutan), `tls-ssl-attacks` (Operator)

## Blok 6 — Pengembangan eksploit & fuzzing

Mulai: `offensive-basic-exploitation` (Fondasi) -> `offensive-crash-analysis` (Operator) -> `offensive-mitigations` (Operator) -> `offensive-exploit-development` (Lanjutan) -> `pwn-chain` (Lanjutan)

Fuzzing & riset: `offensive-fuzzing` (Operator) -> `fuzzing-harness-engineering` (Lanjutan) -> `offensive-bug-identification` (Operator) -> `offensive-vuln-classes` (Fondasi)

## Blok 7 — Permukaan manusia & rantai pasok

`email-security-analysis` (Fondasi) -> `phishing-campaigns` (Operator) -> `vishing-smishing` (Operator)

`supply-chain-attacks` (Operator) -> `dependency-confusion` (Operator) -> `cicd-pipeline-attacks` (Lanjutan)

## Blok 8 — AI, OT & klien tebal

`llm-security-testing` (Operator) -> `ai-agent-abuse` (Lanjutan)

`ot-ics-security` (Operator)

`thick-client-security` (Operator) -> `desktop-app-security` (Operator) -> `browser-extension-security` (Operator)

## Blok 9 — Rekayasa balik

Mulai: `reverse-engineering-general` (Fondasi) -> `radare2-analysis` (Operator) -> `ghidra-reverse` (Operator) -> `ida-reverse` (Operator) -> `binary-ninja-reverse` (Lanjutan)

Platform: `apk-reverse` (Operator) -> `dotnet-reverse` (Operator) -> `js-reverse` (Operator) -> `go-rust-reverse` (Lanjutan) -> `macos-reverse` (Lanjutan)

Spesialis: `anti-analysis-techniques` (Lanjutan) -> `dsl-vm-reverse` (Lanjutan) -> `protocol-reverse` (Lanjutan) -> `binary-diff` (Lanjutan) -> `patch-diff-exploit` (Lanjutan)

## Blok 10 — Tim biru: operasi, malware, forensik, ancaman, audit

Malware: `malware-analysis` (Operator) -> `malware-detection-content` (Operator)

Operasi keamanan: `soc-alert-triage` (Fondasi) -> `siem-log-analysis` (Operator) -> `network-security-monitoring` (Operator) -> `edr-xdr-operations` (Operator) -> `soar-automation` (Operator)

Forensik & respons: `digital-forensics` (Operator) -> `memory-forensics` (Lanjutan) -> `incident-response` (Operator)

Ancaman: `threat-intelligence` (Fondasi) -> `threat-hunting` (Operator) -> `detection-engineering` (Operator)

Audit kode (tim kuning): `secure-code-review` (Fondasi) -> `code-audit-sast` (Operator)

Keahlian pelaporan: `security-reporting` (Fondasi) -> `case-evidence-review` (Operator)

Keahlian penilaian cepat: `rapid-triage-fast-checking` (Operator) — metodologi yang dibatasi waktu; baca ini sebelum penugasan pertama Anda, apa pun spesialisasi Anda.

## Blok 11 — Tim ungu

Mulai setelah Blok 5 dan 10: `threat-informed-defense` (Operator) -> `adversary-emulation-testing` (Operator) -> `breach-attack-simulation` (Operator) -> `purple-team-operations` (Lanjutan)

## Blok 12 — Domain spesialis

Blockchain: `smart-contract-audit` (Operator) -> `wallet-signing-security` (Operator) -> `defi-protocol-attacks` (Lanjutan)

Fisik: `badge-rfid-access` (Operator) -> `physical-entry` (Operator)

Otomotif: `vehicle-can-ecu` (Lanjutan) -> `keyfob-telematics` (Lanjutan)

Telekomunikasi: `telecom-5g-security` (Lanjutan)

Tata kelola & privasi (tim putih): `grc-risk-assessment` (Fondasi) -> `privacy-engineering` (Operator) -> `threat-modeling` (Fondasi) -> `appsec-program` (Fondasi)

Game: `game-security-anticheat` (Operator)

---

*Tingkat diberikan berdasarkan kedalaman topik, dengan jujur: topik sempit pada tingkat Operator bukanlah "lebih rendah" — artinya seorang praktisi yang bekerja bisa mempelajarinya setelah materi Fondasi di bloknya. Jika Anda benar-benar baru dalam keamanan secara keseluruhan, mulailah dengan Blok 1 dan keahlian pelaporan Blok 10, dan baca prasyarat serta Sumber & referensi setiap skill unggulan sebagai daftar bacaan lanjutan Anda.*
