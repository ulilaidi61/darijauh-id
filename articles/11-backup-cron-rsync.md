# Backup Otomatis: Cron + Rsync ke Storage dengan Rotasi

> **Meta:** Kata kunci fokus: `backup otomatis cron rsync` | Kata kunci pendukung: `rsync backup linux`, `cron backup rotasi`, `backup server ke storage`, `rsync incremental backup` | Perkiraan panjang: ±900 kata

**Gambar 1 — Diagram alur backup harian dari STB Armbian ke storage eksternal (alt text)**

## Pendahuluan

SD card itu barang konsumsi. Di STB Armbian yang saya pakai sebagai server rumah, SD card adalah satu-satunya media penyimpanan. Kalau dia mati, yang hilang bukan cuma OS, tapi juga data bot, konfigurasi Docker, dan file `.env` yang tidak ada duanya.

Saya pernah meremehkan ini. Suatu hari STB tidak mau boot, dan saya baru sadar backup terakhir saya adalah salinan manual tiga minggu sebelumnya. Sejak itu, backup bukan opsi. Backup adalah bagian dari setup.

Artikel ini membahas pola yang saya pakai: `rsync` untuk menyalin data, `cron` untuk menjadwalkan, dan rotasi direktori berbasis tanggal supaya storage tidak penuh. Semua perintah di sini jalan di Armbian OS 26.11.0 (Ubuntu Noble 24.04), dengan `rsync 3.2.7` dan `systemd 255`.

## Apa yang perlu dibackup, dan apa yang tidak

Jangan backup semuanya. Backup yang terlalu besar lambat, mahal ruangnya, dan susah di-restore.

Yang saya backup dari STB:

- `/opt/bot/` — source bot, `docker-compose.yml`, `.env`, data volume.
- `/etc/nginx/` — kalau Nginx ada di mesin ini.
- `/etc/systemd/system/bot.service` — unit systemd kustom.
- `/root/.ssh/` — kunci dan `authorized_keys`.

Yang saya **tidak** backup:

- `/var/lib/docker/overlay2/` — layer image bisa ditarik ulang.
- `/tmp`, `/var/tmp`, cache apt.
- File log besar yang sudah dirotasi.

Prinsipnya: backup data dan konfigurasi yang tidak bisa direkonstruksi dengan cepat. Image container bisa di-build ulang; token bot yang hilang tidak.

## Menyiapkan target backup

Target bisa banyak hal: HDD USB yang nempel di STB, NFS share, server lain lewat SSH, atau storage di jaringan lokal. Untuk contoh ini, saya pakai direktori mount di `/mnt/backup`.

Pastikan mount point-nya nyata dan punya ruang:

```bash
df -h /mnt/backup
ls -ld /mnt/backup
```

Kalau `/mnt/backup` ternyata masih di partisi root (bukan mount terpisah), backup Anda tidak melindungi apa-apa saat disk utama mati. Ini kesalahan yang sangat umum. Cek dengan:

```bash
findmnt /mnt/backup
```

Kalau tidak ada output, berarti itu hanya direktori biasa, bukan mount point.

## Skrip backup dengan rsync

Buat skrip di `/usr/local/bin/backup-bot.sh`:

```bash
sudo nano /usr/local/bin/backup-bot.sh
```

**Gambar 2 — Cuplikan skrip `backup-bot.sh` dengan `rsync -aH --relative` (alt text)**

Isi:

```bash
#!/usr/bin/env bash
set -euo pipefail

SRC_DIRS=(
  "/opt/bot"
  "/etc/systemd/system/bot.service"
  "/root/.ssh"
)
DEST_BASE="/mnt/backup/armbian"
DATE="$(date +%F)"
DEST="$DEST_BASE/$DATE"
LATEST="$DEST_BASE/latest"
LOG_FILE="/var/log/backup-bot.log"

mkdir -p "$DEST"

{
  echo "[$(date '+%F %T')] Backup mulai"

  for SRC in "${SRC_DIRS[@]}"; do
    if [ -e "$SRC" ]; then
      rsync -aH --delete --relative "$SRC" "$DEST/"
      echo "[$(date '+%F %T')] OK: $SRC"
    else
      echo "[$(date '+%F %T')] SKIP (tidak ada): $SRC"
    fi
  done

  rm -f "$LATEST"
  ln -s "$DEST" "$LATEST"

  echo "[$(date '+%F %T')] Backup selesai: $DEST"
} >> "$LOG_FILE" 2>&1
```

Lalu jadikan executable:

```bash
sudo chmod 700 /usr/local/bin/backup-bot.sh
```

Beberapa catatan penting tentang skrip ini:

- `set -euo pipefail` membuat skrip berhenti saat ada error. Lebih baik backup gagal terang-terangan daripada diam-diam tidak lengkap.
- `rsync -aH` mempertahankan permission, timestamp, symlink, dan hard link. `--delete` membuat mirror bersih, tapi hanya di dalam target `--relative` yang sama.
- `--relative` mempertahankan struktur path penuh, jadi `/opt/bot` tersimpan sebagai `$DEST/opt/bot`, bukan tercampur di root backup.
- Symlink `latest` memudahkan restore cepat tanpa harus mengingat tanggal.

## Rotasi backup

Backup harian tanpa rotasi akan memenuhi storage. Saya simpan 7 hari terakhir, hapus yang lebih tua.

Tambahkan di akhir skrip, sebelum baris "Backup selesai":

```bash
find "$DEST_BASE" -maxdepth 1 -mindepth 1 -type d -name '20??-??-??' -mtime +7 -exec rm -rf {} \;
echo "[$(date '+%F %T')] Rotasi selesai (simpan 7 hari)"
```

`-mtime +7` berarti direktori yang dimodifikasi lebih dari 7 hari lalu. Sesuaikan angka ini dengan kapasitas storage Anda. Untuk STB dengan HDD USB 500 GB, 14 atau 30 hari masih masuk akal.

## Menjadwalkan dengan cron

Edit crontab root:

```bash
sudo crontab -e
```

Tambahkan baris ini untuk jalan tiap hari jam 02:30:

```cron
30 2 * * * /usr/local/bin/backup-bot.sh
```

Kenapa 02:30? Di Indonesia, jam segini trafik bot biasanya paling sepi, dan kalau listrik rumah sempat turun malam hari, biasanya sudah stabil lagi.

Pastikan cron daemon aktif:

```bash
systemctl status cron --no-pager
```

Di Ubuntu Noble, service-nya bernama `cron`. Di beberapa distro lain namanya `crond`.

## Menguji backup secara manual

Jangan tunggu besok pagi. Jalankan sekarang:

```bash
sudo /usr/local/bin/backup-bot.sh
sudo tail -n 50 /var/log/backup-bot.log
ls -lah /mnt/backup/armbian/
ls -lah /mnt/backup/armbian/latest/opt/bot/
```

Cek juga isi file penting benar-benar ada:

```bash
find /mnt/backup/armbian/latest -maxdepth 3 -type f | head
```

Kalau Anda melihat `docker-compose.yml`, `.env`, dan direktori data bot, backup dasar sudah jalan.

## Restore: bagian yang paling sering dilupakan

Backup yang tidak pernah di-restore hanya asumsi. Sekali-kali, uji restore ke direktori sementara:

```bash
sudo mkdir -p /tmp/restore-test
sudo rsync -aH /mnt/backup/armbian/latest/opt/bot/ /tmp/restore-test/bot/
diff <(find /opt/bot -type f | sort) <(find /tmp/restore-test/bot -type f | sed 's#/tmp/restore-test/bot#/opt/bot#' | sort)
```

Kalau `diff` kosong, struktur file sama. Ini bukan jaminan isi bit-perfect untuk semua kasus, tapi cukup untuk memverifikasi backup tidak kosong atau setengah jalan.

## Backup ke server lain lewat SSH

Kalau targetnya mesin lain (misalnya VPS murah atau NAS), rsync lewat SSH sangat nyaman. Siapkan kunci dulu:

```bash
ssh-keygen -t ed25519 -f /root/.ssh/id_backup -N ""
ssh-copy-id -i /root/.ssh/id_backup.pub backupuser@192.168.1.50
```

Lalu ganti perintah rsync di skrip:

```bash
rsync -aH --delete -e "ssh -i /root/.ssh/id_backup -o StrictHostKeyChecking=accept-new" \
  --relative "$SRC" backupuser@192.168.1.50:/srv/backup/armbian/$DATE/
```

Untuk host di luar jaringan lokal, pertimbangkan Tailscale agar tidak perlu buka port SSH ke internet. Di mesin saya, Tailscale sudah jalan di `100.125.55.62`, jadi target backup bisa saya arahkan ke node tailnet lain tanpa expose port publik.

## Kesimpulan

- Backup hanya data dan konfigurasi yang sulit direkonstruksi: `/opt/bot`, unit systemd, `.ssh`, dan konfigurasi service.
- `rsync -aH --delete --relative` memberi salinan yang rapi dan bisa diprediksi; `set -euo pipefail` mencegah backup setengah jadi.
- Tambahkan rotasi dengan `find -mtime +7` supaya storage tidak penuh diam-diam.
- Jadwalkan lewat cron dan uji manual hari itu juga, jangan menunggu jadwal pertama.
- Sekali waktu, lakukan restore uji ke `/tmp/restore-test`. Backup yang belum pernah di-restore belum terbukti.

Langkah berikutnya: dokumentasikan lokasi backup, jadwal rotasi, dan prosedur restore di catatan ops Anda, supaya saat SD card benar-benar mati, Anda tidak menebak-nebak.

---

**Gambar 3 — Output `ls -lah /mnt/backup/armbian/` menampilkan folder tanggal dan symlink `latest` (alt text)**

**Gambar 4 — Perintah restore uji ke `/tmp/restore-test` dan hasil verifikasi (alt text)**
