# Daftar Artikel Seri — assignment per penulis

Semua artikel ditulis sebagai file di `/root/sites/blog/articles/NN-nama-file.md` dengan nomor urut两位.

---

## Penulis A — Klaster 1: Fundamentals & Decision (artikel 1–5)

| # | File | Judul | Focus keyword |
|---|------|-------|----------------|
| 1 | `01-shared-vs-vps-vs-cloud.md` | Shared Hosting vs VPS vs Cloud Hosting: Mana yang Cocok untuk Siapa (Tabel Biaya Lengkap) | `shared hosting vs vps vs cloud hosting` |
| 2 | `02-memilih-hosting-indonesia.md` | Cara Memilih Hosting Indonesia: Checklist 12 Poin + 5 Harga Lokal | `cara memilih hosting indonesia` |
| 3 | `03-migrasi-hosting-tanpa-downtime.md` | Cara Memindahkan Website dari Hosting Lama ke Baru Tanpa Downtime | `migrasi website hosting tanpa downtime` |
| 4 | `04-vps-vs-shared-untuk-bot-telegram.md` | VPS vs Shared Hosting untuk Bot Telegram: Mana yang Cukup? | `vps vs shared hosting bot telegram` |
| 5 | `05-domain-my-id-vs-com.md` | Domain .my.id vs .com: Mana yang Lebih Worth It untuk Blog dan AdSense? | `domain my.id vs com` |

---

## Penulis B — Klaster 2: Setup Praktis (artikel 6–11)

| # | File | Judul | Focus keyword |
|---|------|-------|----------------|
| 6 | `06-pasang-tailscale-armbian.md` | Cara Pasang Tailscale di Ubuntu Armbian (Step-by-Step Lengkap) | `cara pasang tailscale ubuntu armbian` |
| 7 | `07-static-ip-networkmanager.md` | Setting IP Statis di Ubuntu Armbian via NetworkManager (Tanpa Putus Koneksi) | `setting ip statis ubuntu networkmanager` |
| 8 | `08-install-docker-armbian.md` | Install Docker di Ubuntu Armbian + Deploy Bot dalam Container | `install docker ubuntu armbian` |
| 9 | `09-nginx-ssl-letsencrypt.md` | Setup Nginx + SSL Let's Encrypt di VPS Ubuntu dari Nol | `setup nginx ssl letsencrypt vps` |
| 10 | `10-bot-docker-systemd.md` | Deploy Bot Docker dengan systemd Auto-Restart (Production-Ready) | `deploy bot docker systemd auto restart` |
| 11 | `11-backup-cron-rsync.md` | Backup Otomatis: Cron + Rsync ke Storage dengan Rotasi | `backup otomatis cron rsync` |

---

## Penulis C — Klaster 3: Optimasi & Troubleshooting (artikel 12–16)

| # | File | Judul | Focus keyword |
|---|------|-------|----------------|
| 12 | `12-percepat-wordpress-shared-hosting.md` | 9 Cara Mempercepat Website WordPress di Shared Hosting | `mempercepat wordpress shared hosting` |
| 13 | `13-core-web-vitals.md` | Core Web Vitals: Cara Diagnosa dan Perbaiki di Hosting Murah | `core web vitals hosting murah` |
| 14 | `14-troubleshooting-vps.md` | Troubleshooting VPS: 12 Masalah Umum dan Cara Diagnosanya | `troubleshooting vps` |
| 15 | `15-proxy-vpn-tailscale.md` | Proxy vs VPN vs Tailscale: Kapan Pakai yang Mana? | `proxy vs vpn vs tailscale` |
| 16 | `16-keamanan-vps.md` | Keamanan VPS: Firewall, Fail2ban, SSH, dan Update Otomatis | `keamanan vps ubuntu` |

---

## Penulis D — Klaster 4: WordPress & Content (artikel 17–20)

| # | File | Judul | Focus keyword |
|---|------|-------|----------------|
| 17 | `17-plugin-wordpress-wajib.md` | Plugin WordPress Wajib dan yang Justru Harus Dihindari | `plugin wordpress wajib` |
| 18 | `18-email-profesional-domain.md` | Cara Setup Email Profesional @domain (Panduan Praktis) | `setup email profesional domain` |
| 19 | `19-sitemap-search-console.md` | Membuat Sitemap dan Daftar ke Google Search Console (Panduan Lengkap) | `sitemap google search console` |
| 20 | `20-monetisasi-adense-affiliate.md` | Cara Monetisasi Blog: AdSense vs Affiliate vs Hosting Referral | `monetisasi blog adsense affiliate` |

---

## Penulis E — Penulis Cadangan / QA (artikel 1–5, revisi bila perlu)

Menyediakan revisi dan dua artikel tambahan sebagai cadangan kalau ada yang bermasalah.

---

## Catatan untuk semua penulis

Baca `/root/sites/blog/BRIEF.md` **sebelum** menulis. Ikuti format, panjang, dan larangan di sana secara ketat.

Data nyata STB yang boleh dipakai sebagai contoh otentik:
- hostname `armbian`, Armbian OS 26.11.0 (Ubuntu Noble 24.04 base), kernel `6.12.111-ophub`, arch ARM64
- NetworkManager 1.46.0, static IP `192.168.1.100/24`, gateway `192.168.1.1`, DNS `8.8.8.8` + `1.1.1.1`
- Tailscale 1.104.7, node `armbian`, Tailscale IP `100.125.55.62`, IPv6 `fd7a:115c:a1e0::3a32:373f`
- systemd 255, rsync 3.2.7, RAM 1.8 GB
- CPU: cek sendiri lewat `lscpu` kalau perlu detail
