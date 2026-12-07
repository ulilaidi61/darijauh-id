# Deploy Bot Docker dengan systemd Auto-Restart (Production-Ready)

> **Meta:** Kata kunci fokus: `deploy bot docker systemd auto restart` | Kata kunci pendukung: `systemd docker compose`, `bot telegram auto start`, `docker restart policy`, `systemd unit docker` | Perkiraan panjang: ±900 kata

**Gambar 1 — Diagram alur boot: systemd memulai Docker Compose, container bot naik (alt text)**

## Pendahuluan

Bot Telegram saya jalan di STB Armbian rumah. Masalah klasiknya bukan kode bot, tapi listrik dan reboot. PLN di beberapa area masih suka mati sebentar, router ikut mati, STB reboot, lalu bot tidak pernah bangun lagi karena tidak ada yang menyuruhnya start.

Docker punya `restart: unless-stopped`, dan itu bagus. Tapi itu hanya bekerja kalau daemon Docker-nya sendiri hidup. Kalau service Docker belum aktif, atau kalau Anda ingin satu perintah `systemctl status bot` yang merangkum semuanya, Anda butuh satu lapis lagi: unit systemd yang mengelola `docker compose`.

Artikel ini saya tulis dari setup nyata di `armbian` (Armbian 26.11.0, Ubuntu Noble 24.04, kernel `6.12.111-ophub`, systemd 255, Docker Compose plugin). Target akhirnya: setelah reboot, bot naik sendiri; kalau crash, bot restart; dan saya bisa cek statusnya dengan satu perintah.

## Kenapa tidak cukup pakai restart policy Docker saja

`restart: unless-stopped` adalah kebijakan di level container. Dia bekerja ketika daemon Docker sudah berjalan. Ada tiga kasus yang tidak ditutup rapi oleh policy ini saja:

1. **Boot pertama setelah listrik hidup.** Docker daemon butuh waktu untuk start. Compose project tidak otomatis diangkat kecuali ada yang memanggilnya.
2. **Anda ingin kontrol terpusat.** `systemctl restart bot` lebih mudah diingat daripada `cd /opt/bot && docker compose restart`.
3. **Logging dan dependency.** systemd bisa menunggu jaringan siap, menunggu Docker aktif, dan mengarahkan log ke journald dengan rapi.

Kombinasi yang saya pakai: `restart: unless-stopped` di `docker-compose.yml` untuk crash container, ditambah unit systemd untuk lifecycle project saat boot.

## Struktur project

Saya taruh project di `/opt/bot`:

```
/opt/bot/
├── docker-compose.yml
├── .env
└── bot/
    ├── Dockerfile
    ├── requirements.txt
    └── bot.py
```

Contoh `docker-compose.yml` minimal:

```yaml
services:
  bot:
    build: ./bot
    container_name: telegram-bot
    restart: unless-stopped
    env_file:
      - .env
    environment:
      - TZ=Asia/Jakarta
    volumes:
      - ./bot/data:/app/data
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
```

Pastikan project ini bisa naik manual dulu sebelum dibungkus systemd:

```bash
cd /opt/bot
docker compose up -d
docker compose ps
docker compose logs --tail=20 bot
```

Kalau manual saja belum benar, jangan lanjut ke systemd. Unit systemd hanya akan mengulang kegagalan yang sama dengan lebih cepat.

## Menulis unit systemd

Buat file unit di `/etc/systemd/system/bot.service`:

```bash
sudo nano /etc/systemd/system/bot.service
```

**Gambar 2 — Isi file unit `bot.service` di `/etc/systemd/system/` (alt text)**

Isi dengan:

```ini
[Unit]
Description=Telegram Bot (Docker Compose)
Requires=docker.service
After=docker.service network-online.target
Wants=network-online.target

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/bot
ExecStart=/usr/bin/docker compose up -d --remove-orphans
ExecStop=/usr/bin/docker compose down
ExecReload=/usr/bin/docker compose pull && /usr/bin/docker compose up -d --remove-orphans
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

Penjelasan bagian-bagian penting:

- `Requires=docker.service` dan `After=docker.service` memastikan Docker daemon sudah aktif sebelum Compose dijalankan.
- `Wants=network-online.target` berguna untuk bot yang butuh koneksi keluar saat start. Tanpa ini, bot bisa start sebelum interface jaringan siap.
- `Type=oneshot` dengan `RemainAfterExit=yes` cocok untuk `docker compose up -d`, karena perintahnya selesai cepat sementara containernya tetap jalan di belakang.
- `--remove-orphans` membersihkan container lama yang sudah tidak ada di compose file. Ini mencegah sampah container menumpuk setelah Anda mengubah nama service.
- `ExecReload` memberi saya jalur update cepat: `systemctl reload bot` akan pull image baru lalu recreate container.

Simpan, lalu aktifkan:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now bot.service
sudo systemctl status bot.service --no-pager
```

Kalau statusnya `active (exited)`, itu normal untuk `Type=oneshot` dengan `RemainAfterExit=yes`. Yang penting, `docker compose ps` di `/opt/bot` menunjukkan container `Up`.

## Verifikasi setelah reboot

Ini langkah yang banyak orang lewati. Jangan percaya sebelum Anda lihat sendiri.

```bash
sudo reboot
```

Setelah mesin hidup lagi, masuk dan cek:

```bash
systemctl is-enabled bot.service
systemctl status bot.service --no-pager
docker compose -f /opt/bot/docker-compose.yml ps
docker compose -f /opt/bot/docker-compose.yml logs --tail=30 bot
```

Kalau bot tidak naik, journald biasanya langsung memberi petunjuk:

```bash
journalctl -u bot.service -b --no-pager -n 100
```

## Menangani crash dan health

Restart policy Docker menangani crash proses di dalam container. Tapi kalau container hidup tapi bot-nya hang (misalnya deadlock, atau koneksi Telegram macet tanpa exception), Docker tidak akan restart karena proses utama masih jalan.

Untuk kasus itu, ada dua pendekatan.

**Pendekatan sederhana: healthcheck di Compose.** Tambahkan di service bot:

```yaml
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('https://api.telegram.org', timeout=5)"]
      interval: 60s
      timeout: 10s
      retries: 3
      start_period: 30s
```

Healthcheck ini hanya memeriksa konektivitas keluar ke API Telegram, bukan logika bot Anda. Tapi untuk bot sederhana, ini sudah cukup untuk mendeteksi STB kehilangan koneksi total.

**Pendekatan lebih tegas: systemd watchdog tidak langsung cocok** untuk container `oneshot`. Untuk bot Docker, saya lebih sering memakai kombinasi healthcheck + skrip cron kecil yang menjalankan `docker compose up -d` kalau container tidak sehat. Simpel dan bisa diaudit.

## Update bot tanpa downtime panjang

Alur update yang saya pakai:

```bash
cd /opt/bot
git pull
docker compose build
docker compose up -d --remove-orphans
docker image prune -f
```

Atau, kalau image sudah dipublish ke registry:

```bash
sudo systemctl reload bot.service
```

Karena `ExecReload` sudah saya definisikan tadi, satu perintah ini melakukan pull dan recreate.

## Kesalahan yang sering saya lihat

**Path relatif di Compose.** Kalau `WorkingDirectory` salah, `docker compose` tidak menemukan `.env` atau `Dockerfile`. Selalu set `WorkingDirectory=/opt/bot` secara absolut.

**Menaruh secret di unit file.** Jangan tulis token bot di `Environment=` systemd. Simpan di `.env` dengan permission `600`, dan panggil lewat `env_file` di Compose.

**Lupa `daemon-reload`.** Setiap kali mengubah file unit, jalankan `sudo systemctl daemon-reload`. Tanpa itu, systemd masih memakai versi lama.

**Pakai `docker compose` vs `docker-compose`.** Di Ubuntu Noble dengan Docker resmi, yang benar adalah plugin `docker compose` (spasi). Binary lama `docker-compose` (strip) mungkin tidak ada. Cek dengan `docker compose version`.

## Kesimpulan

- `restart: unless-stopped` di Docker menangani crash container, tapi tidak menggantikan unit systemd untuk lifecycle boot.
- Gunakan unit `Type=oneshot` + `RemainAfterExit=yes` dengan `ExecStart=/usr/bin/docker compose up -d`.
- Selalu verifikasi dengan reboot nyata, bukan hanya `systemctl start`.
- Simpan token di `.env`, bukan di unit file, dan pastikan `WorkingDirectory` absolut.
- Untuk bot yang hang tanpa crash, tambahkan `healthcheck` di Compose sebagai jaring pengaman.

Langkah berikutnya: setelah bot stabil, pasang backup otomatis dengan cron dan rsync supaya data bot dan konfigurasi tidak hilang saat SD card STB bermasalah.

---

**Gambar 3 — `journalctl -u bot.service -b` menampilkan urutan start saat boot (alt text)**

**Gambar 4 — Kolom health `healthy` pada output `docker compose ps` (alt text)**
