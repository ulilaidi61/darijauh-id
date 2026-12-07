# Proxy vs VPN vs Tailscale: Kapan Pakai yang Mana?

> **Meta:** Kata kunci fokus: `proxy vs vpn vs tailscale` | Kata kunci pendukung: `tailscale armbian`, `exit node tailscale`, `proxy server ubuntu` | Perkiraan panjang: ±1000 kata

## Pendahuluan

Tiga hal ini sering dianggap sama karena sama-sama "mengubah alamat IP terlihat". Padahal mechanism-nya berbeda jauh, dan salah pilih bisa jadi mahal. Di server rumah saya sendiri, ketiganya dipakai bersamaan untuk keperluan berbeda.

Konteks saya: STB Armbian dengan IP lokal `192.168.1.100/24`, dan Tailscale yang memberi node `armbian` IP `100.125.55.62` serta IPv6 `fd7a:115c:a1e0::3a32:373f`. Bot Telegram jalan di sana. Dari sinilah saya melihat dengan jelas kapan masing-masing alat berguna.

## Proxy: Untuk Pengalihan Lapisan Aplikasi

Proxy bekerja di level aplikasi. Klien(web browser, curl, aplikasi) dirancang untuk mengirim permintaan ke proxy, lalu proxy meneruskannya ke tujuan. Semua traffic melewati proxy, sehingga proxy bisa membaca, memfilter, atau mengubah konten HTTP.

Yang paling sering dipakai pembaca: **HTTP/HTTPS proxy** untuk akses keluar dengan IP berbeda, dan **SOCKS5 proxy** untuk traffic non-HTTP. Contoh di server Ubuntu:

```bash
apt install -y tinyproxy
```

Konfigurasi ada di `/etc/tinyproxy/tinyproxy.conf`. Baris yang paling sering diubah:

```
Port 8888
Allow 192.168.1.0/24
```

Sanal Allow itu penting. Tinyproxy secara default menolak semua koneksi dari luar localhost, dan itu memang benar. Kalau Anda membukanya ke internet tanpa batas, Anda menjadi proxy terbuka yang bisa disalahgunakan orang lain.

Proxy cocok kalau: Anda butuh IP keluar berbeda untuk satu aplikasi, atau butuh filtering konten di level aplikasi. Proxy tidak cocok kalau: Anda ingin semua traffic perangkat ikut terproteksi — dafür VPN.

**Gambar 1 — Perbedaan lapisan: proxy, VPN, dan mesh VPN (alt text)**
Diagram tiga baris: proxy di lapisan aplikasi, VPN di lapisan transport, Tailscale sebagai mesh VPN di lapisan jaringan dengan peer-to-peer.

## VPN: Enkripsi Seluruh Traffic

VPN membuat tunnel terenkripsi antara perangkat Anda dan server VPN. Semua traffic keluar dari perangkat itu melewati tunnel, sehingga alamat IP publik asli tidak terlihat dan traffic di tengah jalan tidak bisa dibaca.

Tunnel bisa berupa **full tunnel** (semua traffic lewat VPN) atau **split tunnel** (hanya sebagian). Contoh yang paling umum dipakai: WireGuard, karenaOOK-nya sangat rendah dan konfigurasi singkat. Di server Ubuntu:

```bash
curl -fsSL https://wireguard.com/install.sh | sh
apt install -y wireguard
```

Buat kunci dan konfigurasi:

```bash
wg genkey | tee privatekey | wg pubkey > publickey
```

Isi `/etc/wireguard/wg0.conf`:

```ini
[Interface]
Address = 10.8.0.1/24
ListenPort = 51820
PrivateKey = <kunci-privat-server>
PostUp = iptables -A FORWARD -i wg0 -j ACCEPT; iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
PostDown = iptables -D FORWARD -i wg0 -j ACCEPT; iptables -t nat -D POSTROUTING -o eth0 -j MASQUERADE

[Peer]
PublicKey = <kunci-publik-klien>
AllowedIPs = 10.8.0.2/32
```

`AllowedIPs` adalah routed subnet untuk klien. Di server ini `AllowedIPs = 0.0.0.0/0, ::/0` untuk full tunnel.

Kelebihan utama VPN dibanding proxy: enkripsi ada, dan tidak perlu mengubah konfigurasi tiap aplikasi. Kekurangannya: semua traffic harus lewat satu titik (server VPN), jadi latensi ke server itu dan bandwidth jadi bottleneck. Untuk pengguna Indonesia, server VPN di Singapura atau VPS Jakarta biasanya jadi pilihan.

## Tailscale: Mesh VPN Berbasis WireGuard

Tailscale adalah VPN mesh yang menyatukan semua perangkat Anda dalam satu jaringan virtual. Bedanya dengan VPN klasik: tidak perlu VPN server sentral. Setiap node adalah peer, dan koneksi langsung antar-peer whenever memungkinkan, lewat DERP server kalau relay diperlukan.

Di STB Armbian saya:

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up --hostname=armbian --advertise-routes=192.168.1.0/24 --accept-dns=false
```

Node `armbian` kemudian punya IP `100.125.55.62` di rentang CGNAT 100.64.0.0/10 yang tidak bisa diatak langsung dari internet. Node lain di akun `webmandaga@` bisa saling menjangkau lewat nama host `armbian` atau IP `100.125.55.62`.

**Gambar 2 — Topologi mesh Tailscale di jaringan rumah (alt text)**
Diagram node armbian, desktop, mandaga-1, dan v2151 saling terhubung langsung, dengan DERP di belakang sebagai jalur relay.

Yang paling terasa booting: `--advertise-routes=192.168.1.0/24` membuat seluruh jaringan rumah bisa dijangkau dari node lain, tapi **router harus mengaktifkan IP forwarding dan NAT**. Di Ubuntu:

```bash
sudo sysctl -w net.ipv4.ip_forward=1
echo 'net.ipv4.ip_forward=1' | sudo tee /etc/sysctl.d/99-tailscale.conf
```

Tanpa itu, subnet yang di-advertise tidak bisa dijangkau Though tunnel-nya aktif.

**Exit node** adalah fitur lain yang sering dipakai: menjadikan `armbian` sebagai gateway untuk seluruh traffic perangkat lain.

```bash
sudo tailscale up --advertise-exit-node
```

Di sisi klien: `sudo tailscale up --exit-node=armbian`. Semua traffic keluar dari rumah, memakai IP `192.168.1.100` di sisi uplink. Ini berbeda dari VPN ke VPS: yang di-masking adalah IP rumah, bukan IP server datacenter.

## Kapan pakai yang mana

**Pakai proxy** kalau Anda butuh IP keluar berbeda untuk aplikasi tertentu, atau perlu caching dan filtering di level aplikasi.

**Pakai VPN** kalau Anda ingin semua traffic dari satu perangkat melewati jalur terenkripsi ke satu server, dan Anda tidak keberatan dengan latensi itu.

**Pakai Tailscale** kalau permintaannya "saya mau bisa akses server rumah danFilled semua perangkat saya satu sama lain dengan mudah, tanpa setting IP complicated."

Untuk kasus saya sendiri: bot Telegram butuh IP keluar yang stabil, jadi saya pakai VPN atau exit node Tailscale. Remote akses ke STB dari luar rumah cukup Tailscale peer-to-peer tanpa perlu port forwarding sama sekali. Port 22 tidak pernah dibuka ke internet, dan itu salah satu poin yang paling penting.

## Kesimpulan

- Proxy bekerja di lapisan aplikasi, tidak mengenkripsi seluruh traffic, dan harus dikonfigurasi per aplikasi.
- VPN mengenkripsi traffic di lapisan transport, semua traffic lewat satu server, dan latensi server itu jadi faktor.
- Tailscale adalah mesh VPN berbasis WireGuard, minim setup, mendukung subnet routing dan exit node.
- Untuk akses server rumah dari luar: Tailscale hampir selalu lebih praktis daripada port forwarding.
- Untuk masking IP dengan latensi rendah dari Indonesia: pilih lokasi server terdekat, atau pakai exit node di rumah.

Langkah berikutnya: pasang Tailscale di satu perangkat kedua, lalu uji `tailscale ping <nama-node>` dan `ssh armbian` dari luar jaringan. Kalau keduanya jalan, Anda tidak perlu port forwarding untuk apa pun lagi.

---

**Gambar 3 — Perbandingan tabel proxy, VPN, dan Tailscale (alt text)**
Tabel dengan baris: enkripsi, cakupan traffic, titik terpusat, ease of setup, dan use case terbaik.

### Eyecatch: Proxy vs VPN vs Tailscale
Deskripsi visual: tiga ikon jarring, perisai, dan node mesh di atas diagram jaringan rumah.

### Caption: Node Tailscale di STB
Deskripsi visual: output `tailscale status` yang menampilkan daftar node dan IP masing-masing.
