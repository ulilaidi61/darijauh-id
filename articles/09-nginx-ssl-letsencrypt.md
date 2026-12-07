# Setup Nginx + SSL Let's Encrypt di VPS Ubuntu dari Nol

> **Meta:** Kata kunci fokus: `setup nginx ssl letsencrypt vps` | Kata kunci pendukung: `certbot nginx ubuntu`, `ssl gratis letsencrypt`, `konfigurasi nginx vps`, `https ubuntu` | Perkiraan panjang: ±900 kata

**Gambar 1 — Diagram domain publik menuju reverse proxy Nginx di VPS (alt text)**

## Pendahuluan

VPS baru dari provider lokal seperti Biznet Gio, IDCloudHost, atau Niagahoster biasanya datang dalam kondisi polos: SSH jalan, port 22 terbuka, tidak ada web server. Anda punya domain, Anda punya IP publik, tapi belum ada apa-apa yang menerima HTTP.

Banyak tutorial berhenti di "install Nginx, buka browser, selesai". Itu belum selesai. Tanpa HTTPS, browser modern menandai situs Anda sebagai "Not Secure", dan beberapa API (termasuk webhook Telegram) menolak mengirim data ke endpoint HTTP biasa. SSL dari Let's Encrypt itu gratis, tapi proses penerbitannya ada syarat dan ada jebakan kecil yang sering memakan waktu.

Saya akan menulis langkahnya urut dari nol: Nginx, firewall, virtual host, lalu Certbot. Perintah-perintah ini saya pakai di Ubuntu Noble 24.04, tapi berlaku juga untuk Ubuntu 22.04 dengan sedikit perbedaan nama paket.

## Persiapan: DNS dan firewall

Sebelum menyentuh Nginx, pastikan dua hal ini sudah benar.

**Pertama, DNS.** Domain Anda harus punya A record yang menunjuk ke IP publik VPS. Propagasi DNS di Indonesia bisa beberapa menit sampai beberapa jam, tergantung resolver ISP. Cek dari VPS itu sendiri:

```bash
dig +short yourdomain.example A
```

Hasilnya harus IP publik VPS Anda. Kalau masih kosong, jangan lanjut ke Certbot, karena validasi HTTP-01 akan gagal.

**Kedua, firewall.** Ubuntu Noble biasanya memakai `ufw`. Buka port 80 dan 443:

```bash
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable
sudo ufw status
```

`Nginx Full` membuka 80 (HTTP) dan 443 (HTTPS). Kalau Anda hanya butuh HTTPS nanti, tetap buka 80 sekarang karena Certbot perlu itu untuk verifikasi.

## Install Nginx

```bash
sudo apt update
sudo apt install -y nginx
sudo systemctl enable --now nginx
sudo systemctl status nginx --no-pager
```

Kalau statusnya `active (running)`, buka browser dan arahkan ke `http://IP_VPS_ANDA`. Halaman default Nginx "Welcome to nginx!" harus muncul.

Kalau tidak muncul, cek dua hal: apakah `ufw` benar-benar sudah mengizinkan `Nginx Full`, dan apakah provider VPS punya firewall layer lain di panel mereka (Biznet Gio dan beberapa provider lokal punya Security Group terpisah di dashboard).

## Struktur direktori yang rapi

Jangan taruh file situs langsung di `/var/www/html`. Buat direktori per domain supaya nanti kalau Anda menambah situs lain, tidak bercampur.

```bash
sudo mkdir -p /var/www/yourdomain.example/html
sudo chown -R $USER:$USER /var/www/yourdomain.example/html
sudo chmod -R 755 /var/www/yourdomain.example
```

Buat file tes sederhana:

```bash
nano /var/www/yourdomain.example/html/index.html
```

```html
<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <title>Situs Aktif</title>
</head>
<body>
  <h1>Nginx jalan.</h1>
</body>
</html>
```

## Konfigurasi server block

Buat file konfigurasi baru, jangan edit `default` kalau tidak perlu:

```bash
sudo nano /etc/nginx/sites-available/yourdomain.example
```

**Gambar 2 — File konfigurasi server block Nginx untuk satu domain (alt text)**

Isi minimal:

```nginx
server {
    listen 80;
    listen [::]:80;

    server_name yourdomain.example www.yourdomain.example;
    root /var/www/yourdomain.example/html;
    index index.html index.htm;

    location / {
        try_files $uri $uri/ =404;
    }

    access_log /var/log/nginx/yourdomain.access.log;
    error_log  /var/log/nginx/yourdomain.error.log;
}
```

Aktifkan dengan symlink ke `sites-enabled`, lalu hapus default kalau Anda tidak pakai:

```bash
sudo ln -s /etc/nginx/sites-available/yourdomain.example /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
```

Tes konfigurasi sebelum reload. Ini kebiasaan yang menyelamatkan Anda dari downtime akibat typo:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

Kalau `nginx -t` mengembalikan `syntax is ok` dan `test is successful`, baru reload. Kalau ada error, Nginx akan memberi tahu baris dan file yang bermasalah.

## Pasang Certbot dan terbitkan sertifikat

Certbot adalah alat resmi dari EFF untuk mendapatkan sertifikat Let's Encrypt. Di Ubuntu, pasang dari repo distro:

```bash
sudo apt install -y certbot python3-certbot-nginx
```

Terbitkan sertifikat untuk domain dan www sekaligus:

```bash
sudo certbot --nginx -d yourdomain.example -d www.yourdomain.example
```

Certbot akan menanyakan beberapa hal: email untuk notifikasi kedaluwarsa, apakah Anda setuju Terms of Service, dan apakah mau redirect HTTP ke HTTPS. Pilih redirect. Certbot akan mengedit file server block Anda, menambahkan blok `listen 443 ssl`, path sertifikat, dan redirect 301 dari port 80.

Sertifikat tersimpan di `/etc/letsencrypt/live/yourdomain.example/`. File pentingnya: `fullchain.pem` (sertifikat + chain) dan `privkey.pem` (kunci privat). Jangan pernah menyalin `privkey.pem` ke tempat lain tanpa alasan kuat.

## Verifikasi HTTPS

```bash
sudo nginx -t
sudo systemctl reload nginx
curl -I https://yourdomain.example
```

Respons harus menampilkan `HTTP/2 200` atau `HTTP/1.1 200` dengan header yang wajar. Kalau browser masih menampilkan peringatan, biasanya karena ada mixed content (halaman HTTPS memuat gambar atau script lewat HTTP). Cek di Developer Tools browser, tab Console.

Uji juga dari luar VPS, karena kadang DNS lokal Anda cache lama. Dari HP dengan data seluler, buka `https://yourdomain.example`.

## Auto-renewal dan dry run

Sertifikat Let's Encrypt berlaku 90 hari. Certbot memasang systemd timer yang otomatis me-renew sebelum kedaluwarsa. Cek:

```bash
systemctl list-timers | grep certbot
sudo certbot renew --dry-run
```

`--dry-run` penting. Ini mensimulasikan renewal tanpa benar-benar menerbitkan sertifikat baru. Kalau dry run gagal, renewal asli nanti juga akan gagal, dan Anda baru tahu setelah situs Anda mati.

Penyebab gagal renewal yang paling sering saya lihat: port 80 ditutup di firewall, atau Nginx dikonfigurasi ulang sehingga `/.well-known/acme-challenge/` tidak bisa diakses. Kalau Anda pakai redirect agresif, pastikan lokasi challenge tetap bisa dilayani lewat HTTP.

## Hardening kecil yang layak dipasang

Tambahkan header keamanan dasar di blok server HTTPS. Buka kembali file konfigurasi domain dan sisipkan di dalam `server { ... }` yang listen 443:

```nginx
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
```

Setelah itu `sudo nginx -t && sudo systemctl reload nginx`.

Satu hal lagi: sembunyikan versi Nginx. Di `/etc/nginx/nginx.conf`, di dalam blok `http { ... }`, pastikan ada:

```nginx
server_tokens off;
```

Ini tidak membuat Anda aman secara ajaib, tapi mengurangi informasi yang diberikan ke pemindai otomatis.

## Reverse proxy untuk aplikasi di belakang Nginx

Kalau Anda menjalankan bot atau aplikasi di container Docker yang listen di `127.0.0.1:8080`, Nginx bisa jadi pintu depannya. Ganti blok `location /` dengan:

```nginx
location / {
    proxy_pass http://127.0.0.1:8080;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

Reload Nginx setelah tes. Ini pola yang sama yang nanti dipakai saat Anda menaruh webhook bot di belakang HTTPS.

## Kesimpulan

- Pastikan A record domain sudah mengarah ke IP VPS sebelum menjalankan Certbot, kalau tidak validasi HTTP-01 gagal.
- Buka `OpenSSH` dan `Nginx Full` di `ufw`, dan cek juga firewall di panel provider VPS.
- Selalu `sudo nginx -t` sebelum `reload`. Satu typo di config bisa membuat semua situs di VPS Anda down.
- Jalankan `sudo certbot renew --dry-run` setelah instalasi pertama. Jangan tunggu 90 hari untuk tahu renewal Anda rusak.
- Simpan `privkey.pem` tetap di `/etc/letsencrypt/live/...` dengan permission default; jangan salin sembarangan.

Langkah berikutnya: kalau Anda sudah punya bot berjalan di Docker, bungkus prosesnya dengan unit systemd supaya auto-start setelah reboot dan auto-restart saat crash.

---

**Gambar 3 — Output `certbot --nginx` saat menerbitkan sertifikat untuk domain (alt text)**

**Gambar 4 — Output `certbot renew --dry-run` berhasil tanpa error (alt text)**
