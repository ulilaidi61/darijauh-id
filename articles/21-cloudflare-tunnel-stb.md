# Cara Publikasikan Blog dari STB Rumah Pakai Cloudflare Tunnel (Tanpa Buka Port)

> **Meta:** Kata kunci fokus: `cloudflare tunnel stb` | Kata kunci pendukung: `cloudflared armbian`, `tunnel tanpa port forwarding`, `server rumah cloudflare`, `nginx stb` | Perkiraan panjang: ±900 kata

**Gambar 1 — STB Armbian berdiri sebagai server rumah, kabel LAN menyambung ke router (alt text)**

## Pendahuluan

STB bekas yang tadinya buat nonton sekarang jadi server kecil di rak TV saya. Hostname `armbian`, RAM 1,8 GB, jalan Armbian berbasis Ubuntu Noble 24.04. Blog pribadi saya sudah hidup dari mesin ini. Masalahnya satu: internet rumah saya dapat IPv4 di belakang NAT dari ISP, dan IPv4 publik statis itu bukan barang gratis.

Cara lama orang menyiasatinya adalah port forwarding. Buka port 80 dan 443 di router, arahkan ke IP lokal STB, pasang DDNS karena IP publik bisa berubah-ubah. Cara ini jalan, tapi ada dua hal yang saya tidak suka. Pertama, IP publik rumah jadi kelihatan. Kedua, setiap pemindai port otomatis akan menemukan port yang terbuka dalam hitungan jam, dan log Nginx langsung penuh percobaan login.

Cloudflare Tunnel membalik polanya. STB saya yang membuat koneksi keluar ke Cloudflare, bukan dunia luar yang masuk ke rumah. Tidak ada port yang dibuka di router, tidak ada DDNS yang harus dipelihara, dan IP publik rumah tidak terekspos sama sekali.

## Cara kerjanya secara singkat

Ada satu daemon bernama `cloudflared` yang berjalan di STB. Ia membuka koneksi keluar (outbound) ke edge Cloudflare lewat port 443, memakai protokol berbasis QUIC. Karena koneksi ini **keluar**, firewall rumah dan NAT router tidak menghalanginya. Ini sama seperti saat Anda buka browser dan mengakses situs biasa.

Pengunjung membuka `darijauh.id`, permintaan mendarat di edge Cloudflare terdekat. Cloudflare mengirimkan permintaan itu ke tunnel yang sudah tersambung dengan STB saya. `cloudflared` lalu meneruskannya ke Nginx lokal di `127.0.0.1`. Jawaban mengikuti jalur yang sama ke belakang.

Tidak ada satu pun port inbound yang perlu saya buka. Kalau besok saya pindah rumah dan ganti ISP, tunnel tetap hidup tanpa saya sentuh, karena yang penting hanya koneksi keluar.

**Gambar 2 — Diagram alur: pengunjung ke edge Cloudflare lalu ke tunnel STB (alt text)**

## Prasyarat sebelum mulai

Ada tiga hal yang harus sudah siap:

1. Domain sudah aktif dan DNS-nya dikelola di Cloudflare. Kalau belum, lihat artikel tentang mengelola domain di Cloudflare di seri ini.
2. STB sudah terpasang Nginx dan situs bisa dibuka dari jaringan lokal. Saya cek dulu dengan `curl` ke IP lokal `192.168.1.100`.
3. Akun Cloudflare yang sama dipakai untuk domain tersebut.

Saya tidak menyarankan memasang `cloudflared` di perangkat yang IP-nya berubah-ubah. Karena itu di STB saya, IP statis `192.168.1.100/24` sudah saya kunci lewat NetworkManager. Kalau IP berubah, Nginx dan tunnel bisa saling kehilangan.

## Memasang cloudflared di ARM64

`cloudflared` tersedia sebagai binary tunggal, termasuk build untuk ARM64. Cara paling rapi di Armbian adalah memasang dari repositori resmi Cloudflare supaya update-nya ikut lewat `apt`:

```bash
sudo mkdir -p --mode=0755 /usr/share/keyrings
curl -fsSL https://pkg.cloudflare.com/cloudflare-main.gpg | sudo tee /usr/share/keyrings/cloudflare-main.gpg >/dev/null
echo "deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared noble main" | sudo tee /etc/apt/sources.list.d/cloudflared.list
sudo apt update
sudo apt install -y cloudflared
```

Cek bahwa binary-nya betul untuk arsitektur ARM:

```bash
cloudflared --version
dpkg --print-architecture
```

Di STB saya hasilnya `arm64`. Kalau `dpkg --print-architecture` di mesin Anda menunjukkan `armhf` atau `amd64`, ganti nama distribusi di baris repo sesuai, tapi untuk Armbian Noble di STB biasanya memang `arm64`.

## Membuat tunnel dan mengarahkan hostname

Saya pilih metode tunnel berbasis dashboard karena konfigurasinya tersimpan di sisi Cloudflare. Kalau STB rusak, saya tinggal pasang `cloudflared` baru, jalankan satu perintah login, dan tunnel hidup lagi tanpa menyalin file konfigurasi.

Langkah pertama adalah autentikasi:

```bash
cloudflared tunnel login
```

Perintah ini mencetak sebuah URL. Buka di browser, pilih zona domain, dan Cloudflare akan menaruh sertifikat `cert.pem` di `~/.cloudflared/`. Saya jalankan perintah ini sebagai user biasa, bukan root, supaya file sertifikatnya tidak berserakan.

Lalu buat tunnel:

```bash
cloudflared tunnel create blog-stb
```

Cloudflare mencetak sebuah UUID dan membuat file kredensial `~/.cloudflared/<UUID>.json`. Simpan UUID itu, akan dipakai lagi nanti. Setelah itu arahkan hostname ke tunnel:

```bash
cloudflared tunnel route dns blog-stb darijauh.id
```

Perintah ini otomatis membuat record CNAME di Cloudflare yang menunjuk ke `<UUID>.cfargotunnel.com`. Saya tidak perlu mengisi record DNS manual.

## Menulis file konfigurasi

Buat `~/.cloudflared/config.yml`:

```yaml
tunnel: blog-stb
credentials-file: /home/<user>/.cloudflared/<UUID>.json
ingress:
  - hostname: darijauh.id
    service: http://127.0.0.1:80
  - service: http_status:404
```

Baris `ingress` terakhir wajib ada. Tanpa `http_status:404` di paling bawah, `cloudflared` menolak start karena ingress rule dianggap tidak lengkap. Ini kesalahan yang paling sering saya lihat.

Situs saya dilayani Nginx di port 80 lokal, jadi `service` mengarah ke `http://127.0.0.1:80`. Kalau Anda memakai aplikasi lain, tinggal ganti port atau protokolnya, misalnya `http://localhost:3000` untuk aplikasi Node.

Uji dulu tanpa daemon:

```bash
cloudflared tunnel run blog-stb
```

Buka domain dari HP dengan data seluler, bukan WiFi rumah, supaya benar-benar lewat internet. Kalau halaman muncul, tunnel sudah benar. Matikan dengan `Ctrl+C`.

## Menjadikan service systemd

Agar tunnel ikut hidup saat STB reboot, daftarkan sebagai service. Kalau Anda pakai metode dashboard, `cloudflared` punya perintah pemasangannya sendiri:

```bash
sudo cloudflared service install
```

Perintah itu membuat unit `cloudflared.service`. Setelah itu cek statusnya:

```bash
systemctl status cloudflared --no-pager
```

Di STB saya service ini tampil active (running), dikelola systemd 255. Tampilan persisnya bisa sedikit berbeda tergantung versi `cloudflared` yang terpasang. Kalau ternyata `inactive`, jalankan `sudo systemctl enable --now cloudflared`.

Untuk memastikan tunnel benar-benar tersambung dari sisi Cloudflare, saya cek lewat dashboard bagian tunnel dan melihat statusnya **Connected**. Bisa juga lewat log:

```bash
sudo journalctl -u cloudflared -f
```

Kalau muncul baris `Registered tunnel connection`, koneksi ke edge sudah terpasang.

**Gambar 3 — Terminal Armbian menampilkan status service cloudflared aktif (alt text)**

## Beberapa hal yang saya pelajari

Pertama, jangan taruh `cloudflared` di belakang Nginx lagi. Tunnel itu harus jadi lapisan paling depan yang menerima trafik dari Cloudflare, lalu meneruskan ke Nginx lokal. Memasangnya terbalik hanya menambah lapisan tanpa manfaat.

Kedua, karena semua trafik lewat Cloudflare, sertifikat TLS untuk pengunjung ditangani Cloudflare. Saya tidak perlu memasang Let's Encrypt di Nginx untuk domain yang dipublikasikan lewat tunnel. Nginx cukup melayani HTTP di `127.0.0.1` karena lalu lintasnya tidak pernah keluar dari mesin.

Ketiga, log Nginx saya sekarang jauh lebih bersih. Tidak ada lagi banjir percobaan brute force, karena port 22 dan port web tidak pernah terekspos ke internet.

## Kesimpulan

- Cloudflare Tunnel mempublikasikan blog dari STB rumah tanpa membuka satu pun port inbound dan tanpa IP publik statis.
- Komponen utamanya adalah daemon `cloudflared` di STB, record CNAME otomatis di Cloudflare, dan Nginx lokal sebagai backend.
- Langkah intinya: login, `tunnel create`, `tunnel route dns`, tulis `config.yml` dengan baris `http_status:404` di akhir, lalu `service install`.
- Konfigurasi tunnel tersimpan di sisi Cloudflare, jadi memindahkan server hanya butuh satu perintah login ulang.

Langkah berikutnya: setelah tunnel hidup, atur cache dan aturan CDN di Cloudflare agar beban ke STB turun. Panduannya ada di artikel tentang Cloudflare CDN dan cache di seri ini.
