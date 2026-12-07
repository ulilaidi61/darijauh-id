# Setting IP Statis di Ubuntu Armbian via NetworkManager (Tanpa Putus Koneksi)

> **Meta:** Kata kunci fokus: `setting ip statis ubuntu networkmanager` | Kata kunci pendukung: `nmcli ip statis`, `armbian ip address`, `set ip statis ubuntu`, `networkmanager ubuntu 24.04` | Perkiraan panjang: ±800 kata

**Gambar 1 — Panel router rumah menampilkan DHCP lease STB Armbian (alt text)**

## Pendahuluan

Semua DHCP server di rumah dan apartemen di Indonesia punya satu kebiasaan yang sama: mereka mengalokasikan range subnet kecil, dan biasanya hanya segelintir perangkat yang mendapat reservasi. Begitu Anda pasang CCTV, smart TV, STB, dan beberapa Raspberry Pi, DHCP pool Anda habis. Alamat IP perangkat Anda berubah-ubah tiap lease habis.

Saya pernah mengalami hal-hal yang cukup menyebalkan akibat ini. Bot Telegram saya harusnya bisa saya hubungi lewat Tailscale, tiba-tiba tidak bisa connect, karena IP LAN berubah dan port forwarding di router menunjuk ke alamat lama. Lebih parah lagi, saat saya sedang debugging di luar rumah, saya harus minta orang rumah mencabut-pasang kabel LAN untuk tahu posisi masalahnya.

Solusinya sederhana: beri IP statis ke STB Armbian. Tapi cara yang paling sering ditunjukkan orang adalah mengedit file `/etc/network/interfaces`. Pada Armbian sekarang, file itu **tidak dipakai** sama sekali.

## Kenapa NetworkManager, bukan netplan atau interfaces

Armbian 26.11 (base Ubuntu Noble 24.04) memakai NetworkManager 1.46.0 sebagai pengelola jaringan. Ubuntu sudah niat memindahkan semua ke NetworkManager sejak 22.04 karena desktop dan server bisa punya konfigurasi yang sama.

Bisa dicek begini:

```bash
systemctl status NetworkManager --no-pager
nmcli --version
```

Di mesin saya:

```bash
nmcli --version
1.46.0
```

Konfirmasi bahwa NetworkManager yang pegang kendali:

```bash
nmcli general status
```

Kolom `STATE` harus `connected`, dan `CONNECTED TO` menunjuk ke nama koneksi, bukan `loopback`.

## Melihat koneksi yang ada

Pertama, cari nama koneksi yang aktif:

```bash
nmcli connection show
```

Output di STB saya kira-kira begini:

```
NAME                TYPE      DEVICE
Wired connection 1  ethernet  end0
```

Nama koneksi tidak selalu `Wired connection 1`. Di images Armbian yang lebih baru, nama bisa `end0` atau `eth0`. **Ganti** `CONN` di semua perintah berikut dengan nama persis dari `nmcli connection show`.

Lihat detailnya, termasuk DHCP yang aktif sekarang:

```bash
nmcli connection show "Wired connection 1" | grep -i "ipv4.method"
```

Hasilnya `ipv4.method: auto` kalau masih DHCP.

## Mengubah ke IP statis

Sekarang bagian intinya. Perintah ini mengubah tiga hal sekaligus: alamat, gateway, dan DNS.

```bash
sudo nmcli connection modify "Wired connection 1" \
  ipv4.method manual \
  ipv4.addresses 192.168.1.100/24 \
  ipv4.gateway 192.168.1.1 \
  ipv4.dns "8.8.8.8,1.1.1.1" \
  ipv4.never-default no
```

Penjelasan singkat per flag:

- `ipv4.method manual` — berhenti meminta DHCP.
- `ipv4.addresses 192.168.1.100/24` — alamat statis beserta panjang prefiks. `/24` wajib ada, kalau tidak `/24` dianggap tidak valid oleh NetworkManager.
- `ipv4.gateway 192.168.1.1` — gateway rumah.
- `ipv4.dns "8.8.8.8,1.1.1.1"` — dua resolver, ditulis dalam satu string dengan koma. Quotes wajib, kalau tidak NetworkManager akan membaca spasi sebagai pemisah argumen.
- `ipv4.never-default no` — pastikan route default tetap diarahkan ke gateway ini.

Bonus: kalau Anda ingin DNS search domain ikut diset manual, tambahkan `ipv4.dns-search ""` agar tidak ikut mewarisi nilai DHCP lama.

```bash
sudo nmcli connection modify "Wired connection 1" ipv4.dns-search ""
```

## Menerapkan tanpa putus koneksi

Ini detail yang jadi alasan utama orang tidak mau pakai `nmcli connection down` + `up`. Kedua perintah itu mematikan interface, dan kalau Anda salah konfigurasi gateway, STB Anda langsung tidak bisa dijangkau.

Ada dua cara aman.

**Cara 1 — `nmcli device reapply`** (paling aman, sesi SSH tetap hidup):

```bash
sudo nmcli device reapply end0
```

**Cara 2 — `nmcli connection up` pada koneksi yang sama**:

```bash
sudo nmcli connection up "Wired connection 1"
```

**Gambar 2 — Output `nmcli connection show` setelah perubahan ke mode manual (alt text)**

`up` pada koneksi yang sedang dipakai akan melakukan reconnect singkat, biasanya hanya beberapa detik. Kalau Anda sedang terhubung lewat SSH **lewat IP LAN**, koneksi itu akan putus. Karena itu lewat Tailscale lebih aman, dan itulah alasan saya pasang Tailscale dulu sebelum mengubah IP statis.

Kalau ternyata konfigurasi salah dan STB tidak bisa dijangkau dari LAN, masuk lewat Tailscale (`ssh root@100.125.55.62`) atau lewat monitor langsung.

## Verifikasi

```bash
ip addr show end0
ip route
resolvectl status end0
```

Yang saya lihat di mesin saya:

```bash
ip route
default via 192.168.1.1 dev end0 proto dhcp src 192.168.1.100 metric 100
192.168.1.0/24 dev end0 proto kernel scope link src 192.168.1.100
```

Perhatikan `proto dhcp` masih muncul di route default. Ini normal pada beberapa versi: NetworkManager menyimpan attribute DHCP yang lama di route. Yang penting, `src 192.168.1.100` sudah benar.

Cek DNS:

```bash
resolvectl queryelegram.org
```

Kalau jawabannya datang, resolver jalan.

## Sekalian IPv6

Kalau ISP rumah Anda menyediakan IPv6 (punyaku memang punya), lebih baik dinyalakan sekalian daripada dimatikan. Tailscale juga paling bagus kinerjanya kalau IPv6 nyala, karena dia bisa membuat koneksi langsung tanpa lewat relay.

```bash
nmcli connection show "Wired connection 1" | grep -i ipv6
```

Kalau `ipv6.method` masih `auto`, biarkan saja — `auto` berarti SLAAC, dan alamatnya datang dari router.

## Mematikan DHCP di router

Ini langkah yang sering dilupakan, dan justru penyebab paling umum IP masih berubah.

Selama router masih mengalokasikan `192.168.1.100` ke perangkat lain lewat DHCP, akan ada dua perangkat dengan IP sama. Efeknya: koneksi jadi lambat atau putus-putus, dan `arp -a` jadi ambigu.

Solusinya: masuk ke admin router (biasanya `http://192.168.1.1`), buka menu DHCP Server, dan **exclude** `192.168.1.100` dari range DHCP. Di router Speedy/Merdeka yang saya pakai, pengaturannya ada di **LAN → DHCP Server → IP Pool**, ubah dari `192.168.1.2 – 192.168.1.254` menjadi `192.168.1.2 – 192.168.1.99`.

Alternatifnya, kalau router Anda punya fitur DHCP Reservation, daftarkan MAC address STB Anda di situ:

```bash
ip link show end0 | grep ether
```

Lalu masukkan MAC tersebut ke daftar reservation. Ini lebih rapi daripada exclude, dan IP-nya otomatis keluar dari pool DHCP.

## Kalau NetworkManager damaging

Kadang `nmcli` sendiri bisa nyangkut setelah edit, terutama kalau ada dua profile dengan nama mirip. Periksa dulu:

```bash
nmcli connection show --active
nmcli device status
```

Kalau terlihat dua koneksi ethernet aktif, nonaktifkan yang tidak dipakai:

```bash
sudo nmcli connection down "Wired connection 2"
```

Dan cek apakah `systemd-networkd` ikut aktif dan berebut:

```bash
systemctl is-active systemd-networkd
```

Kalau `active`, nonaktifkan supaya tidak berebut sama-sama:

```bash
sudo systemctl disable --now systemd-networkd
sudo systemctl restart NetworkManager
```

## Menyimpan konfigurasi supaya tahan reboot

NetworkManager menyimpan profile di `/etc/NetworkManager/system-connections/`, format `.nmconnection` (mode 600). Perubahan via `nmcli` sudah langsung tersimpan di sana, jadi tidak perlu `nmcli connection save`.

Kalau Anda perlu backup:

```bash
sudo cp -a /etc/NetworkManager/system-connections/ /root/nm-backup-$(date +%F)
```

Untuk melihat konfigurasi dalam bentuk yang bisa di-copy ke mesin lain:

```bash
nmcli connection export "Wired connection 1" headless > /tmp/wired.nmconnection
```

## Kesimpulan

- Di Armbian sekarang, jangan sentuh `/etc/network/interfaces`. Semua diatur lewat NetworkManager 1.46.0.
- `sudo nmcli connection modify "NAMA" ipv4.method manual ipv4.addresses 192.168.1.100/24 ipv4.gateway 192.168.1.1 ipv4.dns "8.8.8.8,1.1.1.1"` adalah inti semua perubahan.
- Terapkan dengan `sudo nmcli device reapply end0` supaya koneksi tidak putus, atau `connection up` kalau tidak keberatan reconnect sebentar.
- **Exclude IP dari DHCP di router.** Tanpa ini, IP masih bisa bentrok Despite sudah diset manual.
- Kalau `systemd-networkd` aktif bersamaan dengan NetworkManager, nonaktifkan salah satu supaya tidak berebut.

Setelah IP statis aman, lanjut ke artikel pasang Docker, lalu deploy bot dengan systemd auto-restart.

---

**Gambar 3 — Perbandingan sebelum dan sesudah: DHCP lease berubah vs IP statis `192.168.1.100` (alt text)**

**Gambar 4 — Halaman admin router rumah, bagian DHCP Server dengan IP `192.168.1.100` di-exclude (alt text)**
