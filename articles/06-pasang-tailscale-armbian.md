# Cara Pasang Tailscale di Ubuntu Armbian (Step-by-Step Lengkap)

> **Meta:** Kata kunci fokus: `cara pasang tailscale ubuntu armbian` | Kata kunci pendukung: `tailscale armbian 24.04`, `tailscale ubuntu arm64`, `tailscale ssh`, `tailscale subnet router` | Perkiraan panjang: ±800 kata

**Gambar 1 — STB Armbian di rak TV rumah, tersambung ke switch (alt text)**

## Pendahuluan

Rumah saya punya STB bekas Nexia yang sekarang saya pakai jadi server kecil. Instalasi internet di rumah ber-fiber, IPv6 tersedia, tapi IPv4 masih di belakang NAT router. Telegram adalah layanan yang sering hilang-hilang, dan aplikasi bot butuh koneksi yang tidak putus-putus.

Masalahnya begini: kalau saya mau SSH ke STB dari luar rumah, harus bikin port forwarding di router, lalu buka port 22 ke seluruh internet. Itu tidak nyaman, dan pemindai port di internet akan menemukan pintu itu dalam hitungan jam.

Tailscale menyelesaikan masalah itu dengan cara berbeda. Setiap node dapat satu alamat IP pribadi di rentang `100.64.0.0/10` (mirip CGNAT, tapi hanya di dalam jaringan virtual Tailscale), lalu lalu lintasannya terenkripsi WireGuard end-to-end. Tidak ada port yang dibuka di router, tidak ada DDNS yang harus dipelihara.

Ada satu hal penting yang perlu dipahami sejak awal: Tailscale itu mesh VPN, bukan VPN klasik yang mengarahkan semua lalu lintas ke satu server pusat. Kalau Anda pasang di STB rumah dan di laptop, keduanya bisa saling terhubung dan saling melihat perangkat tanpa harus lewat server VPN asing. Inilah alasan saya memakai Tailscale untuk akses ke STB, bukan OpenVPN.

## Pengecekan awal: arsitektur dan versi

Sebelum mengunduh apa pun, pastikan paket yang Anda ambil memang untuk ARM64. Salah pilih `armhf` atau `amd64` membuat Tailscale gagal start dengan pesan error yang membingungkan.

```bash
dpkg --print-architecture
uname -m
head -3 /etc/os-release
```

Di mesin saya:

```bash
dpkg --print-architecture
arm64
uname -m
aarch64
head -3 /etc/os-release
PRETTY_NAME="Armbian OS 26.11.0 (Ubuntu Noble 24.04 LTS)"
```

Paket Tailscale menyediakan build `arm64` untuk Noble, jadi aman dipakai apa adanya.

## Instalasi dari repository resmi Tailscale

Hindari `curl | sh` dari skrip installer generik kalau bisa pakai repo resmi. Repo-nya signed, jadi `apt` bisa memverifikasi GPG key-nya sendiri.

```bash
sudo apt update
sudo apt install -y curl ca-certificates gnupg

curl -fsSL https://pkgs.tailscale.com/stable/ubuntu/noble.gpg | sudo tee /usr/share/keyrings/tailscale-archive-keyring.gpg >/dev/null

echo "deb [signed-by=/usr/share/keyrings/tailscale-archive-keyring.gpg] https://pkgs.tailscale.com/stable/ubuntu noble main" | sudo tee /etc/apt/sources.list.d/tailscale.list

sudo apt update
sudo apt install -y tailscale
```

Tailscale di Ubuntu Noble dikirim sebagai service systemd, jadi `systemctl enable` manual tidak wajib. Tapi saya tetap cek:

```bash
systemctl status tailscaled --no-pager
```

Di STB saya, service `tailscaled.service` tampil active (running), diambil dari `/lib/systemd/system/tailscaled.service`. Kalau status-nya `inactive`, pancing dengan:

```bash
sudo systemctl enable --now tailscaled
```

## Login: `tailscale up` dan URL auth

Ini bagian yang sering bikin ragu: cara login. Tailscale tidak punya username dan password sendiri, autentikasi lewat browser ke akun Anda.

```bash
sudo tailscale up
```

Perintah itu mencetak URL berbentuk `https://login.tailscale.com/a/...`. Buka URL itu di browser mana pun (HP juga boleh, atau browser di PC yang berbeda dari tempat menjalankan perintah), login dengan akun Google, Apple, atau Microsoft Anda, lalu pilih **Connect** untuk mesin `armbian`.

Kalau Anda sedang di server headless dan browser di PC tidak punya akses ke jaringan yang sama, tidak masalah. URL auth hanya dipakai sekali dan berlaku singkat. Kalau ternyata kedaluwarsa, jalankan `sudo tailscale up` lagi untuk mendapat URL baru. Grup Tailscale saya ada di bawah akun `webmandaga@`.

## Verifikasi: IP, status, dan IPv6

```bash
tailscale status
tailscale ip -4
tailscale ip -6
```

Hasil di mesin saya:

```bash
tailscale ip -4
100.125.55.62
tailscale ip -6
fd7a:115c:a1e0::3a32:373f
```

**Gambar 2 — Output `tailscale status` dan `tailscale ip -4` di terminal Armbian (alt text)**

`100.125.55.62` adalah alamat Tailscale IPv4. `fd7a:115c:a1e0::3a32:373f` adalah alamat IPv6 yang otomatis dialokasikan dari ULA `fd7a:115c:a1e0::/48` milik tailnet. Jangan kaget kalau IPv6-nya tetap berawalan `fd7a:`. Itu normal, itu CGNAT internal Tailscale, bukan alamat publik.

Untuk memastikan jalur keluar dari node:

```bash
tailscale netcheck
```

`netcheck` melaporkan apakah Anda konek langsung ke DERP, atau harus lewat relay. Di koneksi rumah Indonesia umumnya hasil DERP-nya mencion beberapa lokasi di Asia, dan itu wajar.

## Dipakai harian: SSH lewat Tailscale

Ini bagian yang paling sering saya pakai. Dari laptop mana pun yang sudah login ke tailnet yang sama:

```bash
ssh root@100.125.55.62
```

Kalau Anda lebih suka memakai nama, Tailscale punya MagicDNS. Nama node mengikuti nama host mesin, yaitu `armbian`, lalu domain `.ts.net` ditambahkan:

```bash
ssh root@armbian
```

Agar tidak mengetik password tiap kali, salin kunci publik ke node-nya sekali:

```bash
ssh-copy-id root@100.125.55.62
```

## Fitur yang sering luput: Tailscale SSH

Tailscale punya fiturnya sendiri untuk SSH lewat WireGuard, tanpa membuka port SSH ke publik sama sekali. Aktifkan di node server:

```bash
sudo tailscale up --ssh
```

Sekarang `ssh root@armbian` dari client lain lewat Tailscale SSH. Aturan aksesnya dibaca dari file `/etc/ssh/tailscale.conf`, contoh:

```bash
sudo nano /etc/ssh/tailscale.conf
```

```
"root" {
    autogroup:nonroot
}
```

Artinya akun root tidak boleh login lewat Tailscale SSH, dan otomatis dialihkan ke user non-root. Kalau ini membingungkan, simpan dulu defaults Tailscale SSH, yang hanya mengizinkan akun non-root.

## Menjadikan STB sebagai subnet router

Karena STB saya berada di jaringan rumah `192.168.1.0/24`, saya jadikan dia subnet router supaya device lain bisa menjangkau `192.168.1.100` dari mana saja:

```bash
sudo tailscale up --advertise-routes=192.168.1.0/24
```

Setelah itu, di console Tailscale Anda perlu menyetujui routing untuk node `armbian`. Dari situ laptop saya di luar rumah bisa `ssh root@192.168.1.100` langsung.

Ada dua hal yang perlu dipastikan. Pertama, Tailscale otomatis mengaktifkan IP forwarding, tapi tidak pernah salah. Kedua, jika Anda memakai `ufw`, izinkan trafik dari antarmuka Tailscale:

```bash
sudo ufw allow in on tailscale0
```

## Troubleshooting yang sering terjadi

**`failed to connect to local tailscaled`** — service-nya belum jalan. Cek `systemctl status tailscaled`, lalu `sudo systemctl restart tailscaled`.

**Status `NeedsLogin`** — URL auth kedaluwarsa atau Anda ter-logout. Jalankan `sudo tailscale up` lagi.

**Tailscale aktif tapi tidak ada IP** — `tailscale status` akan menampilkan `Logged out`. Periksa juga jam sistem, karena sertifikat Tailscale sensitif terhadap akurasi waktu:

```bash
timedatectl
```

**Paket `tailscale` tidak ditemukan** — Anda berada di rilis Ubuntu lama. Tambahkan `noble` (atau `jammy`, sesuai versi Anda) di `/etc/apt/sources.list.d/tailscale.list`, lalu `sudo apt update`.

## Kesimpulan

- Tailscale di ARM64 Armbian cukup GPG key plus satu baris repo, lalu `sudo apt install -y tailscale`. Tidak ada binary yang perlu dikompilasi.
- Login selalu lewat `sudo tailscale up` yang memberi URL auth, buka di browser mana pun, sekali klik **Connect**.
- Cek hasilnya dengan `tailscale ip -4` dan `tailscale ip -6`. Keduanya harus terisi kalau node sudah aktif.
- Aktifkan `--ssh` supaya port SSH tidak pernah menyentuh internet publik, dan `--advertise-routes=192.168.1.0/24` kalau Anda butuh menjangkau device LAN dari luar.
- Kalau `tailscale status` bilang `Logged out` setelah restart, hampir selalu karena service `tailscaled` belum `enabled`.

Langkah berikutnya: setelah node Tailscale aktif, rapikan jaringan lokal dulu supaya alamat `192.168.1.100` tidak berganti-ganti, baru lanjut ke Docker dan bot.

---

**Gambar 3 — Diagram laptop, HP, dan STB Armbian saling terhubung lewat relay WireGuard (alt text)**

**Gambar 4 — Perpindahan file dari laptop ke STB memakai `scp` lewat Tailscale (alt text)**
