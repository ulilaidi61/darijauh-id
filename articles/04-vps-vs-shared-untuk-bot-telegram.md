# VPS vs Shared Hosting untuk Bot Telegram: Mana yang Cukup?

> **Meta:** Kata kunci fokus: `vps vs shared hosting bot telegram` | Kata kunci pendukung: `bot telegram 24 jam`, `hosting bot telegram indonesia`, `vps murah jakarta`, `docker bot telegram` | Perkiraan panjang: ±1050 kata

## Pendahuluan

Pertanyaan "bisa pasang bot Telegram di shared hosting?" muncul hampir setiap minggu di grup-grup hosting Indonesia. Jawaban singkatnya: hampir tidak pernah bisa untuk bot yang harus hidup 24 jam. Jawaban panjangnya tergantung pada bentuk bot-nya.

Saya menjalankan bot Telegram sendiri di STB rumah: hostname `armbian`, Armbian OS 26.11.0 (base Ubuntu Noble 24.04), kernel `6.12.111-ophub`, ARM64, RAM 1,8 GB. Bot itu polling API Telegram terus-menerus, sesekali menulis ke database SQLite, dan tidak pernah "idle" cukup lama untuk dibunuh supervisor. Kalau STB ini saya ganti dengan shared hosting, bot itu tidak akan bertahan setengah hari.

Tapi itu tidak berarti semua bot harus di VPS. Ada titik yang jelas antara "cukup shared hosting dengan webhook" dan "harus VPS atau server rumah".

## Dua cara bot Telegram bekerja

Sebelum memilih hosting, Anda harus tahu bot Anda bekerja dalam mode apa.

**Long polling.** Bot Anda memanggil `getUpdates` atau `getUpdates` lewat library seperti `python-telegram-bot` secara terus-menerus. Proses ini harus hidup tanpa henti. Selama proses mati, pesan masuk menumpuk di sisi Telegram dan baru dikirim saat bot bangun lagi.

**Webhook.** Telegram mengirim POST request ke URL HTTPS Anda setiap ada update. Server Anda hanya perlu merespons saat ada request masuk. Kalau tidak ada pesan, tidak ada proses yang berjalan.

Perbedaan ini menentukan hosting apa yang bisa dipakai:

```bash
# cek proses bot polling yang sedang jalan
ps aux | grep bot.py

# cek apakah bot Anda mendengarkan port (webhook)
ss -tlnp | grep :8443
```

**Gambar 1 — Perbedaan alur long polling dan webhook bot Telegram (alt text)**

## Kenapa shared hosting tidak cocok untuk long polling

Shared hosting dirancang untuk menjawab request HTTP. PHP script yang hidup lebih dari 30–60 detik biasanya dibunuh. Cron job sering dibatasi hanya sekali per jam, dan proses background di-backend dibersihkan otomatis.

Ada tiga batas teknis yang sering jadi penghalang:

1. **Tidak ada akses `root` dan tidak bisa pasang systemd service.** Bot polling harus di-*daemonize*. Tanpa systemd, Anda tidak punya cara yang andal untuk menyalakan ulang saat crash.
2. **`exec()`, `proc_open()`, dan `shell_exec()` diblokir.** Banyak panel shared hosting mematikan fungsi ini demi keamanan.
3. **Resource CPU-time dibatasi.** Bot yang terus-menerus memanggil API Telegram akan memicu batasan CPU per akun.

Kalau Anda tetap memaksa, hasilnya: bot hidup 10 menit, mati, lalu hidup lagi saat cron berikutnya — dan pesan user hilang di antaranya.

## Kapan shared hosting masih bisa dipakai

Ada satu pengecualian: bot webhook dengan trafik rendah di shared hosting yang mengizinkan HTTPS dan PHP/Python via CGI. Skemanya: Telegram memanggil endpoint di domain Anda, script PHP memproses update, lalu script selesai. Tidak ada proses yang hidup terus-menerus.

Tapi ini hanya masuk akal kalau:
- Bot menerima kurang dari beberapa ratus pesan per hari.
- Provider mengizinkan HTTPS dengan sertifikat valid (Let's Encrypt).
- Anda tidak butuh koneksi database persisten atau queue panjang.

Untuk kebanyakan bot yang saya bangun sendiri, syarat ini jarang terpenuhi. Begitu bot butuh balasan cepat, akses database lokal, atau integrasi dengan service lain, shared hosting langsung habis napas.

## VPS: kenapa ini titik masuk yang realistis

Di VPS, Anda punya `root`, systemd, dan proses yang bisa hidup berbulan-bulan. Itu saja sudah cukup.

Paket yang saya anggap titik masuk wajar untuk bot Telegram ringan:

- **VPS KVM Jakarta (HostingWebsite.co.id) — Rp25.000/bulan.** KVM, NVMe, root, Docker siap, Ubuntu/Debian/AlmaLinux. Lokasi Jakarta menahan latency ke API Telegram cukup rendah.
- **Jagoan Hosting ICON — Rp25.000/bulan.** 1 core, 1 GB RAM, 5 GB SSD.
- **IDCloudHost Cloud VPS — Rp15.000/bulan.** Opsi termurah di daftar ini; cocok untuk bot yang benar-benar ringan.
- **IDCloudHost Starter Pro — Rp15.000/bulan atau Rp170.000/tahun.**

Bandingkan dengan STB rumah saya: RAM 1,8 GB, 4 core Cortex-A53. Beban bot polling Python dengan SQLite dan beberapa job latar jarang melewati 200 MB RAM. Artinya VPS 1 GB di atas kertas sudah cukup, asal Anda tidak menumpuk Docker image yang boros.

```bash
# cek beban bot di VPS
systemctl status bot-telegram.service
journalctl -u bot-telegram.service -n 50 --no-pager
free -h
```

**Gambar 2 — Perbandingan resource: STB rumah 1,8 GB vs VPS 1 GB (alt text)**

## Setup minimal bot dengan systemd

Di VPS Ubuntu/Debian, cara paling bersih menjalankan bot adalah service systemd. File unit sederhana:

```ini
# /etc/systemd/system/bot-telegram.service
[Unit]
Description=Bot Telegram
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=bot
WorkingDirectory=/opt/bot
ExecStart=/opt/bot/venv/bin/python /opt/bot/bot.py
Restart=always
RestartSec=5
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

Aktifkan:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now bot-telegram.service
sudo systemctl status bot-telegram.service
```

`Restart=always` dan `RestartSec=5` memastikan bot bangun lagi dalam 5 detik kalau crash. Di shared hosting, Anda tidak punya ini.

## Shared hosting, VPS, atau STB rumah?

Kalau Anda sudah punya STB atau mini PC di rumah, itu sering jadi pilihan termurah untuk bot pribadi. Biaya listrik STB Armbian saya jauh lebih kecil daripada sewa VPS bulanan, dan Tailscale 1.104.7 (node `armbian`, IP `100.125.55.62`) membuat bot tetap bisa saya akses dari luar tanpa buka port publik.

Tapi ada trade-off: listrik padam, ISP rumahan berganti IP publik, dan Anda sendiri yang jadi on-call jam dua pagi. Untuk bot yang dipakai orang lain atau yang terhubung ke pembayaran, VPS di datacenter Jakarta lebih tenang.

**Gambar 3 — Matriks keputusan: webhook di shared hosting, polling di VPS, polling di STB rumah (alt text)**

## Kesimpulan

- Bot Telegram long polling butuh proses yang hidup terus-menerus; shared hosting hampir selalu mematikan proses ini.
- Webhook bisa jalan di shared hosting, tapi hanya untuk bot bertrafik rendah dan tanpa kebutuhan background worker.
- VPS KVM Jakarta Rp25.000/bulan atau IDCloudHost Cloud VPS Rp15.000/bulan adalah titik masuk realistis untuk bot polling 24/7.
- `systemd` dengan `Restart=always` adalah cara paling sederhana menjaga bot tetap hidup.
- STB rumah seperti Armbian 1,8 GB cukup untuk bot pribadi; untuk bot produksi, pilih VPS di datacenter.

Langkah berikutnya: kalau Anda sudah memutuskan pakai VPS, siapkan Docker dan systemd supaya deploy bot bisa diulang tanpa drama. Saya bahas di artikel deploy bot Docker dengan systemd di seri ini.

---

### Eyecatch: Perbandingan alur bot Telegram polling dan webhook
Deskripsi singkat gambar untuk FIELD.

### Caption: Resource bot Telegram di STB rumah vs VPS 1 GB
Deskripsi singkat gambar untuk FIELD.

### Eyecatch: Matriks keputusan hosting untuk bot Telegram
Deskripsi singkat gambar untuk FIELD.
