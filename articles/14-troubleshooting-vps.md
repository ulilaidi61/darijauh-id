# Troubleshooting VPS: 12 Masalah Umum dan Cara Diagnosanya

> **Meta:** Kata kunci fokus: `troubleshooting vps` | Kata kunci pendukung: `vps tidak bisa ssh`, `disk vps penuh`, `nginx 502 bad gateway` | Perkiraan panjang: ±1000 kata

## Pendahuluan

Masalah di server jarang datang dengan pesan yang jelas. Yang biasanya terjadi begini: website tiba-tiba lambat, lalu cron berhenti, lalu bot Telegram tidak merespons, dan Anda baru sadar setelah satu jam berlalu. Diagnosa yang berurutan menghemat jam.

Metode yang saya pakai: **baca log dulu, baru ubah apa pun**. Urutannya sederhana dan berlaku untuk hampir semua VPS Ubuntu:

```bash
#- Cek load, disk, dan memori
uptime
df -h
free -h

#- Cek service yang gagal
systemctl --failed

#- Baca log error terbaru
journalctl -p err -n 50 --no-pager
```

Tiga perintah itu sudah menghemat sebagian besar waktu diagnosa saya. Berikut 12 masalah yang paling sering saya temui, beserta cara memastikan penyebabnya.

**Gambar 1 — Peta troubleshooting: dari symptom ke layer (alt text)**
Diagram alur: symptom (lambat, 502, timeout) diarahkan ke layer (jaringan, service, resource, aplikasi) dengan tool yang dipakai di tiap lapisan.

## 1. SSH ditolak: "Permission denied (publickey)"

Bukan berarti password salah — kalimat itu juga muncul kalau file kunci tidak ditemukan. Cek apa yang sebenarnya terjadi:

```bash
ssh -v user@ipserver
```

Baris `Offering public key: ...` memberi tahu kunci mana yang dicoba. Dari mesin lokal, periksa izin file kunci: `chmod 600 ~/.ssh/id_ed25519` (chmod 644 akan ditolak OpenSSH). Di sisi server, `~/.ssh/authorized_keys` juga harus 600 dan owned user yang benar.

Kalau Anda baru mengubah `sshd_config` dan terkunci keluar, dua opsi tersisa: **Console/Serial** di panel provider (Vultr, DigitalOcean, IDCloudHost) atau **recovery mode** yang mengizinkan login sebagai root. Selalu siapkan akses kedua sebelum mengedit konfigurasi SSH.

## 2. Website balas 502 Bad Gateway

Nginx tidak bisa communicate dengan PHP-FPM atau aplikasi backend. Cek dua-duanya:

```bash
systemctl status php8.2-fpm nginx
tail -n 50 /var/log/nginx/error.log
```

Kalau PHP-FPM mati, restart. Kalau hidup tapi socket tidak cocok, bandingkan dua konfigurasi yang harus sama persis:

```nginx
#- Di /etc/nginx/sites-available/domain
fastcgi_pass unix:/run/php/php8.2-fpm.sock;
```

vs `/etc/php/8.2/fpm/pool.d/www.conf` yang berisi `listen = /run/php/php8.2-fpm.sock`. Karakter satu saja yang beda causes 502. Setelah ubah konfigurasi, `nginx -t` dulu sebelum `systemctl reload nginx`.

## 3. Disk penuh (100%)

Symptom klasik: MySQL atau PostgreSQL berhenti, aplikasi tidak bisa menulis file. Perintah diagnosa:

```bash
df -h /
du -xh --max-depth=1 /var | sort -h | tail
```

Penyebab paling sering di VPS: file log yang tidak pernah dipangkas (`/var/log/journal/` bisa memakan belasan GB), cache APT, atau image Docker lama. Perintah pembersihan yang aman:

```bash
journalctl --vacuum-size=200M
apt-get clean
docker image prune -a   # hanya kalau Docker dipakai
```

## 4. RAM habis dan OOM killer aktif

Cek apakah kernel yang mengakhiri proses karena kehabisan memori:

```bash
dmesg -T | grep -i "out of memory" | tail
journalctl -k --since "1 hour ago" | grep -i oom
```

Kalau tiap kali service di-restart, blog atau Nginx mati bareng, ini penyebabnya. Solusi jangka pendek: tambah swap. Untuk VPS 1–2 GB, swap 1–2 GB sangat wajar:

```bash
fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
```

Solusi jangka panjang: batasi memori service. Untuk bot Python yang jalan di systemd, tambahkan di unit file:

```ini
[Service]
MemoryMax=512M
MemoryHigh=400M
```

Di STB Armbian 1.8 GB saya, hal ini penting: bot Telegram + Hermes + Docker sometimes berebut RAM. Karena itu zram (`/dev/zram0`, 896 MB) saya aktifkan sebagai swap ringkas supaya tidak menghantam storage.

## 5. Website lambat tapi CPU idle

Kalau CPU, RAM, dan disk normal, masalahnya jaringan atau I/O. Cek latensi:

```bash
ping -c 5 8.8.8.8
curl -o /dev/null -s -w "%{time_connect}s connect, %{time_starttransfer}s ttfb\n" https://domainanda.id/
```

Dari Indonesia, connectivity ke server di luar negeri sering jadi sasaran. Solusinya realistic: pasang CDN di depan, atau pilih datacenter di Jakarta/Singapore.

## 6. Certificate SSL expired

Cek tanggal berlaku:

```bash
echo | openssl s_client -connect domainanda.id:443 2>/dev/null | openssl x509 -noout -dates
```

Certbot biasanya sudah menjadwalkan renewal via systemd timer:

```bash
systemctl list-timers | grep certbot
systemctl status certbot.timer
```

Kalau timer tidak ada tapi cron harian ada, `certbot renew` bisa gagal diam-diam kalau port 80 tidak terbuka atau_rate limit sering kena.

## 7. Cron job tidak jalan

Cron yang salah biasanya karena PATH minimal dan environment terbatas. `cron` hanya punya PATH sempit, jadi skrip yang memanggil `docker` atau `python` dari lokasi tidak standar gagal.

```bash
crontab -l
sudo crontab -l          # job root
grep CRON /var/log/syslog | tail
```

Selalu tulis path absolut dan arahkan output ke file log, supaya Anda tahu hasilnya:

```bash
*/15 * * * * /usr/bin/docker exec bot-telegram /app/run.sh >> /var/log/bot.log 2>&1
```

## 8. DNS tidak resolve ke IP baru

Setelah pindah VPS, DNS sering masih mengarah ke IP lama karena TTL. Cek:

```bash
dig +short domainanda.id
dig +short @8.8.8.8 domainanda.id
```

Kalau berbeda, tunggu TTL atau paksa resolve dari DNS publik. Jangan lupa IPv6: kalau AAAA record masih menunjuk IP lama, sebagian visitor akan masuk ke server yang salah. Ini yang sering bikin "udah update tapi kok masih Slowly".

## 9. Port tertutup (connection refused vs timeout)

`Connection refused` artinya tidak ada yang listen. `Timeout` artinya ada firewall yang drop. Bedakan:

```bash
ss -tulpn | grep -E ':(80|443|22)\b'
sudo ufw status verbose
```

Di VPS kecil, `ufw` plus `fail2ban` biasanya cukup; `firewalld` tidak perlu install dua-duanya.

## 10. Timezone dan jam server meleset

Jam yang salah merusak TLS, log, dan cron. Perbaiki:

```bash
timedatectl set-timezone Asia/Jakarta
timedatectl
```

Pastikan juga `systemd-timesyncd` atau NTP aktif: `timedatectl show -p NTPSynchronized`.

## 11. Update causing service restart saat runtime

`unattended-upgrades` bisa me-restart service di tengah jam sibuk. controlled:

```bash
sudo systemctl edit apt-daily.timer
```

Isi:

```ini
[Timer]
OnCalendar=
OnCalendar=*-*-* 05:00:00
Persistent=true
```

## 12. Log berputar dan eating disk

Cek growth log:

```bash
journalctl --disk-usage
du -sh /var/log/*
```

Untuk aplikasi yang log agresif, pakai `logrotate` dengan batas ukuran, bukan hanya harian.

**Gambar 2 — Tampilan journalctl untuk service yang gagal (alt text)**
Terminal menampilkan `journalctl -u php8.2-fpm -n 30 --no-pager` dengan baris error tentang socket yang tidak ditemukan.

## Urutan diagnosa yang saya pakai

1. **Login masih bisa?** Kalau tidak, ke masalah 1 (SSH).
2. **`systemctl --failed`** — ada service yang merah?
3. **`df -h` dan `free -h`** — sumber daya habis?
4. **`journalctl -p err -n 50`** — pesan error terakhir.
5. **Log aplikasi** — `/var/log/nginx/error.log`, log Docker (`docker logs -f nama-container`).

Jangan pernah melakukan lima hal ini sekaligus. Satu perubahan, satu pengukuran. Itu prinsip yang berlaku untuk server rumah saya di STB Armbian maupun VPS produksi mana pun.

## Kesimpulan

- Mulai dari `uptime`, `df -h`, `free -h`, `systemctl --failed`, lalu `journalctl -p err -n 50`.
- 502 hampir selalu mismatch socket PHP-FPM; disk penuh hampir selalu log atau image Docker.
- RAM habis: cek `dmesg | grep -i oom`, pasang swap, dan batasi memori dengan `MemoryMax` di systemd.
- SSH: siapkan akses console sebelum mengedit `sshd_config`, dan selalu `chmod 600` kunci.
- Cron: path absolut plus redirect ke file log.

Langkah berikutnya: jalankan lima perintah diagnostik itu sekarang pada VPS Anda dan simpan output-nya. Snapshot sebelum bersih-bersih jauh lebih berguna daripada tebakan setelah semuanya sudah dihapus.

---

**Gambar 3 — Grafik RAM STB Armbian 1.8 GB saat bot berjalan (alt text)**
Terminal menampilkan `free -h` dengan total 1.8 Gi, swap 896 Mi di /dev/zram0, dan load average di bawah 1.

### Eyecatch: Troubleshooting VPS
Deskripsi visual: terminal Linux dengan output journalctl dan diagram dua belas masalah troubleshooting.

### Caption: Perbandingan koneksi refused dan timeout
Deskripsi visual: dua diagram jaringan, satu yang koneksi ditolak dan satu yang paket hilang di firewall.
