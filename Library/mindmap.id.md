# Peta Pikiran Muse-Red

```mermaid
mindmap
  root((Muse-Red))
    Aplikasi Web (24)
      SQL Injection
      Cross-Site Scripting
      Server-Side Request Forgery
      Server-Side Template Injection
      XML External Entity
      Insecure Direct Object References
      Serangan Unggah Berkas
      Remote Code Execution
      Deserialisasi Tidak Aman
      Kondisi Balapan
      HTTP Request Smuggling
      Open Redirect
      HTTP Parameter Pollution
      Serangan GraphQL
      Bypass WAF
      Penyalahgunaan Logika Bisnis
      Cross-Site Request Forgery
      Serangan Salah Konfigurasi CORS
      Prototype Pollution
      NoSQL Injection
      Injeksi LDAP & XPath
      Penipuan & Peracunan Cache Web
      Serangan HTTP/3 & QUIC
      Keamanan WebSocket
    Keamanan API (4)
      Penemuan & Pengintaian API
      Autentikasi & Otorisasi API
      Penyalahgunaan API & Pembatasan Laju
      Pengujian Keamanan gRPC
    Autentikasi & Identitas (5)
      Serangan JWT
      Penyalahgunaan OAuth / OIDC
      Federasi SAML / SSO
      Keamanan Sesi & Cookie
      Serangan Penyedia Identitas
    Active Directory & Windows (4)
      Metodologi Active Directory
      Penyalahgunaan AD CS
      Serangan Kerberos
      Internal Windows & Mitigasinya
    Pengintaian (5)
      Perkakas OSINT
      Metodologi OSINT
      Pengintaian Sosial
      Serangan DNS: Transfer Zona & Pengambilalihan Subdomain
      Pengembangan Persona
    Serangan Jaringan (3)
      Serangan Jaringan Layer 2/3
      Man-in-the-Middle
      Eksploitasi Perangkat Edge & Jaringan
    Nirkabel & RF (11)
      Gambaran Umum Keamanan Wi-Fi
      Pengintaian Wi-Fi
      Serangan WPA2-PSK
      Serangan WPA3-SAE
      WPA Enterprise / 802.1X
      Serangan WPS
      Serangan Evil Twin
      Serangan Bluetooth & BLE
      Zigbee / Z-Wave / Mesh
      LoRaWAN, Sub-GHz & SDR
      Pemalsuan GPS & GNSS
    Cloud & Kubernetes (5)
      Serangan Multi-Cloud
      Pelarian dari Kontainer
      Keamanan Kubernetes
      Serangan Beban Kerja Microsoft 365
      Serangan Google Workspace
    Seluler (2)
      Uji Penetrasi Aplikasi Seluler
      Instrumentasi Runtime Seluler
    IoT, Firmware & Perangkat Keras (6)
      Serangan IoT & Tertanam
      Uji Penetrasi Firmware
      Antarmuka Debug Perangkat Keras
      Serangan Protokol Tertanam
      Injeksi Kesalahan & Serangan Kanal Samping
      Penilaian Keamanan RTOS
    Infrastruktur & Operasi Red Team (7)
      Akses Awal
      Operasi Red Team Lanjutan
      Pengelakan EDR
      Pengembangan Shellcode
      Infrastruktur C2
      OPSEC Red Team
      Pengembangan Keylogger
    Pengembangan Eksploit & Pwn (5)
      Pengembangan Eksploit
      Eksploitasi Biner Dasar
      Analisis Crash
      Mitigasi Eksploit
      Rantai RE ke Eksploit (Pwn)
    Fuzzing & Riset Kerentanan (4)
      Fuzzing
      Rekayasa Harness Fuzzing
      Identifikasi Bug
      Kelas Kerentanan
    Kriptografi (2)
      Serangan Implementasi Kriptografi
      Serangan TLS / SSL
    Eskalasi Privilege (2)
      Eskalasi Privilege Linux
      Eskalasi Privilege Windows
    Pasca-Eksploitasi & C2 (3)
      Pergerakan Lateral
      Mekanisme Persistensi
      Eksfiltrasi Data
    Keamanan Basis Data (1)
      Penilaian Keamanan Basis Data
    Email & Rekayasa Sosial (3)
      Kampanye Phishing
      Keamanan Email & Analisis Phishing
      Vishing & Smishing
    Rantai Pasok & CI/CD (3)
      Serangan Rantai Pasok
      Kebingungan Dependensi
      Serangan Pipeline CI/CD
    Keamanan AI / LLM (2)
      Pengujian Keamanan LLM
      Penyalahgunaan Agen AI
    OT / ICS (1)
      Keamanan OT / ICS
    Thick Client & Browser (3)
      Keamanan Thick Client
      Keamanan Ekstensi Browser
      Keamanan Aplikasi Desktop
    Rekayasa Balik (15)
      Rekayasa Balik Umum
      Rekayasa Balik APK
      Rekayasa Balik .NET / C#
      Rekayasa Balik JavaScript
      Rekayasa Balik IDA Pro
      Rekayasa Balik Ghidra
      Rekayasa Balik Binary Ninja
      Analisis radare2
      Rekayasa Balik Go / Rust
      Rekayasa Balik macOS / Mach-O
      Rekayasa Balik DSL VM
      Diffing Biner
      Patch Diff ke Eksploit
      Rekayasa Balik Protokol
      Teknik Anti-Analisis
    Analisis Malware (2)
      Analisis Malware
      Konten Deteksi Malware
    Operasi Keamanan (SOC) (5)
      Triase & Eskalasi Peringatan SOC
      SIEM & Analisis Log
      Pemantauan Keamanan Jaringan
      Operasi EDR/XDR
      SOAR & Otomatisasi SOC
    Forensik Digital & IR (3)
      Forensik Digital
      Forensik Memori
      Respons Insiden
    Perburuan Ancaman & Intelijen (3)
      Perburuan Ancaman
      Intelijen Ancaman & OSINT
      Rekayasa Deteksi
    Audit Kode (2)
      Audit Keamanan Kode Sumber
      Tinjauan Kode yang Aman
    Utilitas & Pelaporan (3)
      Pelaporan Keamanan
      Tinjauan Kasus & Bukti
      Pemeriksaan Cepat Ofensif & Triase Cepat
    Blockchain & Kontrak Pintar (3)
      Audit Kontrak Pintar
      Serangan Protokol DeFi
      Keamanan Dompet & Penandatanganan
    Keamanan Fisik (2)
      Lencana, RFID & Kontrol Akses
      Masuk Secara Fisik & Rekayasa Sosial di Lokasi
    Keamanan Otomotif (2)
      Bus CAN & ECU Kendaraan
      Key Fob & Telematika
    Telekomunikasi & 5G (1)
      Keamanan Telekomunikasi & 5G
    GRC, Kepatuhan & Privasi (4)
      GRC & Penilaian Risiko
      Rekayasa Privasi
      Metodologi Pemodelan Ancaman
      Program AppSec: SDLC Aman & Manajemen Kerentanan
    Keamanan Gim (1)
      Keamanan Gim & Anti-Cheat
    Purple Team (4)
      Operasi Purple Team
      Emulasi Musuh & Pengujian Deteksi
      Pertahanan Berbasis Informasi Ancaman
      Simulasi Pelanggaran & Serangan
```
