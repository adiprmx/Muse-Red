# MODERNITY — status setiap teknik (audit 2026)

Repo ini sengaja memuat dua lapis: **teknik yang masih dipakai hari ini** dan
**teknik lama yang masih jadi fallback**. Yang lama tidak dihapus karena sering
satu-satunya jalan di environment warisan, tapi ditandai di sini supaya tidak
dipakai sebagai asumsi utama.

Legenda: `CURRENT` = masih efektif dan umum · `NICHE` = hanya di kondisi tertentu ·
`LEGACY` = dipertahankan sebagai fallback, jangan jadi rencana A.

## Web

| Modul | Status | Catatan 2026 |
|---|---|---|
| `sqli` | CURRENT | masih di OWASP Top 10; WAF memaksa tamper, UNION tetap jalan di app internal |
| `xss` | CURRENT | CSP ketat menggeser ke DOM XSS + gadget |
| `ssrf` | CURRENT | target bergeser ke IMDSv2, GCP metadata, dan internal API |
| `xxe` | NICHE | parser modern mati default; hidup di integrasi lama, SOAP, DOCX |
| `ssti` | CURRENT | framework modern (Jinja2 sandbox, Twig) tetap bocor |
| `deserialization` | CURRENT | Java gadget masih juara di enterprise; pickle di ML pipeline |
| `smuggle` | NICHE | HTTP/2 front-end mematikan CL.TE klasik; desync masih ada di CDN tertentu |
| `race` | CURRENT | single-packet attack (2023) masih pola terbaik untuk double-spend |
| `graphql` | CURRENT | introspection mati, tapi field suggestion + alias brute tetap jalan |
| `jwt` | CURRENT | alg confusion jarang, tapi weak secret + kid injection masih umum |
| `cors` | CURRENT | misconfig masih lazim di API internal |
| `cache-deception` | CURRENT | delimiter path masih lolos di CDN |
| `hpp` | NICHE | framework modern menormalkan duplikat; masih relevan di WAF bypass |
| `nosql` | CURRENT | Mongo/Elastic injection masih ketemu |
| `ldap-xpath` | NICHE | kode lama, tapi masih muncul di produk enterprise |
| `prototype-pollution` | CURRENT | gadget server-side masih menghasilkan RCE |
| `business-logic` | CURRENT | paling tidak bisa diotomasi, paling tinggi nilainya |
| `websocket` | CURRENT | CSWSH masih sering karena origin tidak dicek |
| `rce` | CURRENT | command injection tidak pernah mati |
| `open-redirect` | CURRENT | dipakai sebagai rantai SSRF/OAuth |
| `http3` | CURRENT | QUIC makin umum; permukaan baru (0-RTT replay, VN abuse) |
| `upload` | CURRENT | bypass ekstensi/content-type masih hidup |

## API

| Modul | Status | Catatan |
|---|---|---|
| `api-discovery` | CURRENT | OpenAPI bocor di staging |
| `api-authz` | CURRENT | BOLA/BFLA = bug #1 di API modern |
| `rate-limit` | CURRENT | limiter sering hanya per-IP |
| `grpc` | CURRENT | reflection terbuka di service internal |

## Auth / AD

| Modul | Status | Catatan |
|---|---|---|
| `kerberos` (AS-REP/kerberoast) | CURRENT | masih jadi jalur pertama di AD |
| `adcs-abuse` | CURRENT | ESC1-ESC13 masih hidup; ESC13 paling baru |
| `m365` | CURRENT | GetCredentialType + device code phishing adalah pola sekarang |
| `gws` | NICHE | recon DNS; serangan nyata pindah ke OAuth consent |

## Cloud

| Modul | Status | Catatan |
|---|---|---|
| `cloud` (bucket enum) | NICHE | bucket publik makin jarang, tapi masih ada |
| `metadata` | CURRENT | IMDSv2 wajib token; SSRF harus bisa PUT |
| `kubernetes` | CURRENT | SA token + kubelet anon masih ketemu |
| `container-escape` | CURRENT | docker.sock dan hostPath belum hilang |

## Malware / post-ex

| Modul | Status | Catatan |
|---|---|---|
| `shellcode` | CURRENT | RW→RX + XOR tetap relevan |
| `edr-evasion` | NICHE | AMSI patch klasik sudah dilog; indirect syscall + sleep obfuscation masih |
| `keylogger` | LEGACY | `WH_KEYBOARD_LL` adalah signature paling dicari EDR; pakai hanya di lab |
| `c2` | CURRENT | HTTP/RC4 kanal masih dasar yang benar; tambahkan jitter + profile |
| `persistence` | CURRENT | mekanisme klasik masih jalan, deteksi juga sudah matang |
| `lateral` | CURRENT | WMI/WinRM masih jalur utama |
| `exfiltration` | CURRENT | DNS/HTTPS chunk masih efektif |

## Wireless

| Modul | Status | Catatan |
|---|---|---|
| `wpa2-psk` | LEGACY | handshake crack butuh waktu; WPA3 menggeser target |
| `wps` | LEGACY | lockout + firmware baru mematikan WPS; hanya router lama |
| `wpa-enterprise` | CURRENT | rogue AP 802.1X masih menang kalau client trust-all |
| `evil-twin` | CURRENT | efektif untuk SSID terbuka dan captive portal |
| `wifi-recon` | CURRENT | parsing scan tidak pernah basi |
| `bluetooth` | CURRENT | BLE tracking/impersonation masih relevan |
| `gnss` | NICHE | butuh SDR; NMEA spoof untuk perangkat yang validasi lemah |
| `lorawan` | NICHE | butuh SDR; analisis frame tetap berguna |
| `zigbee` | NICHE | butuh adapter; replay masih mungkin di jaringan tanpa frame counter |

## Reverse engineering / fuzzing

| Modul | Status | Catatan |
|---|---|---|
| `re-triage` | CURRENT | parser sendiri, tidak bergantung tool |
| `radare2`/`ghidra`/`ida` | CURRENT | jembatan ke tool yang dipakai industri |
| `dotnet` | CURRENT | enterprise .NET masih utama |
| `go-rust` | CURRENT | malware Go/Rust naik tajam |
| `binary-diff` | CURRENT | patch analysis untuk 1-day |
| `protocol-reverse` | CURRENT | framing inference tetap manual-first |
| `anti-analysis` | CURRENT | packer/anti-debug makin agresif |
| `fuzz-harness` | CURRENT | AFL++/libFuzzer/Atheris |
| `fuzzing` | CURRENT | mutation engine internal, tanpa dependensi |
| `bug-identification` | CURRENT | triage crash |
| `crash-analysis` | CURRENT | delta-debug minimisasi |

## Forensics / SOC / threat

| Modul | Status | Catatan |
|---|---|---|
| `memory-forensics` | CURRENT | carving tanpa Volatility, lalu serahkan ke Volatility 3 |
| `digital-forensics` | CURRENT | triage image + carve |
| `incident-response` | CURRENT | timeline pertama satu jam |
| `siem-log-analysis` | CURRENT | triage offline |
| `threat-hunting` | CURRENT | IOC sweep |
| `threat-intelligence` | CURRENT | normalisasi + STIX-lite |

## Teknik yang ditandai LEGACY dan penggantinya

| Lama | Kenapa ditinggalkan | Pengganti modern |
|---|---|---|
| WPS PIN brute | lockout, firmware mematikan | rogue AP 802.1X, evil twin, atau serang PSK via capture |
| WPA2 handshake saja | lambat, WPA3 hadir | PMKID (butuh client), atau serang enterprise |
| `nc -e` reverse shell | banyak netcat tanpa `-e` | template socat/python/mkfifo |
| AMSI patch klasik | PowerShell 5.1+ inisialisasi ulang AMSI | obfuscation + indirect syscall + AMSI provider abuse |
| DirtyPipe/PwnKit | mayoritas host sudah patch | cari misconfig (sudo, cron, capability) dulu |
| SMB1 exploit | SMB1 dimatikan | SMB2 signing/relay ke ADCS |
| UNION SQLi mentah | WAF + ORM | blind boolean + JSON/GraphQL injection |
| Keylogger userland | EDR hook `SetWindowsHookEx` | ETW/telemetry abuse atau credential theft langsung |

## Yang belum ada di repo ini (roadmap modern)

1. **Entra ID / PRT abuse** — roadtools, token theft via device code, consent phishing.
2. **MFA fatigue + push bombing** — generator + rate control.
3. **SCCM / MDT takeover** — `sccmhunter`, DP impersonation.
4. **ADCS ESC13 + relay ke ICPR** — perluasan `adcs-abuse`.
5. **AI/LLM agent exploitation** — tool-call injection, RAG poisoning (`ai-security` punya 2 skill, belum ada skrip).
6. **Cloud IAM path finding** — graph privilege escalation (AWS/Azure), bukan enum datar.
7. **HTTP/2 & HTTP/3 specific** — rapid reset, 0-RTT replay, QPACK desync.
8. **Kerberos relay** — relay ke LDAP/ADCS tanpa NTLM.
9. **Container/K8s modern** — eBPF-based evasion, service mesh bypass.
10. **Firmware/UEFI** — implant & persistence (butuh hardware).

Item 1-8 realistis dikerjakan sebagai skrip; 9-10 butuh lingkungan khusus.
