# Mengubah STB Bekas Jadi Server Canggih: Panduan Armbian di Amlogic S905X

> **Meta:** Kata kunci fokus: `stb hg680p armbian` | Kata kunci pendukung: `aml s905x`, `tv box jadi server`, `armbian stb bekas`, `server rumah murah`, `linux di tv box`, `zte b860h armbian` | Perkiraan panjang: ±1000 kata

**Gambar 1 — STB Fiberhome HG680P dibuka, papan Amlogic S905X terlihat (alt text)**

## Kenapa STB bekas?

Fiberhome HG680P adalah STB yang banyak diberikan ISP menggunakan chip Amlogic S905X: Quad-Core 1,5 GHz, RAM 2 GB DDR3, dan penyimpanan 8 GB eMMC. Setelah pelanggan pindah paket atau mengembalikan alat, STB ini sering disimpan hingga akhirnya dibuang. Padahal spesifikasi itu setara dengan Raspberry Pi 3 class — cukup untuk jadi server kecil di rumah.

Bisa diinstall Armbian (berbasis Debian/Ubuntu), jadi headless server tanpa monitor, dikontrol lewat SSH dari laptop atau HP.

Model yang sering dipakai untuk percobaan pertama ternyata bukan cuma HG680P. ZTE B860H dan beberapa STB sejenis memakai chipset S905X dengan kombinasi yang mirip: eMMC 8 GB, RAM 1-2 GB, dan port LAN 100 Mbps. Setelah lepas dari firmware ISP, kotak yang tadinya tidak ada lagi nilai jualnya berubah jadi alat kerja yang menarik, bukan karena kinerjanya tapi karena biaya listriknya.

**Gambar 3 — Papan Amlogic S905X dengan heatsink dan RAM DDR3 (alt text)**

## Spesifikasi HG680P

- **CPU:** Amlogic S905X, 4 core ARM Cortex-A53, 1,5 GHz
- **RAM:** 2 GB DDR3
- **eMMC:** 8 GB
- **Port:** 2x USB 2.0, MicroSD, HDMI, LAN 100 Mbps, Optical S/PDIF

LAN 100 Mbps masih cukup untuk blog, bot Telegram, dan monitoring. Kuota RAM 2 GB pas untuk Nginx + beberapa komponen ringan.

Bandingkan dengan Raspberry Pi 4 yang kemampuannya jauh lebih besar tapi harganya 5–6 kali lebih mahal. Untuk beban web ringan, selisihnya nyaris tidak terasa: yang menentukan adalah konektivitas dan stabilitas, bukan angka core.

**Gambar 2 — Rangkaian STB HG680P dengan kabel LAN dan MicroSD (alt text)**

## Prasyarat

1. STB Fiberhome HG680P (atau sejenis dengan chip Amlogic S905X, misalnya ZTE B860H).
2. Kartu MicroSD atau flashdisk USB minimal 8 GB.
3. PC/laptop untuk menulis image, aplikasi balenaEtcher atau Rufus.
4. Kabel LAN untuk koneksi stabil (disarankan headless).
5. Adaptor HDMI dan monitor TV (opsional, hanya untuk setup awal).

Pastikan adaptor daya yang dipakai minimal 2 A. STB memang boros listrik kecil, tapi board yang kekurangan tegangan bisa gagal boot setelah beberapa menit menyala — gejalanya kernel panic saat suspend atau restart acak.

## Memasang Armbian

Unduh image Armbian untuk Amlogic S905X dari komunitas `armbian-for-tvboxes` atau build `amlogic_s905x`. Tulis ke MicroSD dengan balenaEtcher.

Colok MicroSD ke STB, nyalakan, dan colok kabel LAN. STB biasanya otomatis mencoba boot dari slot kartu. Tunggu sekitar 2 menit, lalu buka terminal lewat SSH:

```bash
ssh root@192.168.1.xxx
```

Password default biasanya `1234`. Ganti password saat pertama kali masuk.

Buat user biasa dan sudo jika diperlukan, lalu setting IP statis lewat NetworkManager (lihat artikel setup IP statis di seri ini).

## Pasang ke eMMC (opsional)

Boot dari MicroSD lebih lambat dan cepat korosi. Untuk paket jangka panjang, install Armbian ke eMMC internal:

```bash
sudo armbian-install
```

Ikuti layar menu, pilih eMMC sebagai target. Setelah selesai, cabut MicroSD dan reboot — STB boot langsung dari eMMC internal.

Untuk STB yang eMMC-nya sudah penuh atau masih ada image lama dari ISP, jalankan `armbian-install` dengan flag wipe lebih dulu supaya partisi tidak bentrok:

```bash
sudo armbian-install -r   # install ke eMMC
sudo armbian-install -w   # wipe partisi pabrikan
```

Setelah pindah ke eMMC, ruang 8 GB akan cepat penuh karena image Armbian sendiri sudah memakan sekitar 4 GB. Sisanya sebaiknya dialokasikan sebagai partisi data, bukan disimpan di root.

## Aplikasi yang bisa dipasang

Dengan spesifikasi 2 GB RAM / 8 GB eMMC, pilih aplikasi ringan:

- **Nginx** — layani blog statis dari artikel sebelumnya di seri ini.
- **Cloudflare Tunnel** — publish blog tanpa buka port router (lihat artikel tunnel STB).
- **Tailscale** — akses STB dari mana saja lewat jaringan private virtual.
- **Uptime Kuma (Docker)** — monitoring server dan situs lain, notifikasi ke Telegram.
- **Pi-hole** — pemblokir iklan tingkat jaringan untuk semua perangkat di rumah.
- **Bot Telegram** — kontrol STB atau notifikasi monitoring lewat chat.

Semua berjalan nyaman di STB bekas dengan konsumsi listrik sekitar 5–10 watt, jauh irit dibanding PC atau laptop jadul.

## Performa nyata: apa yang terasa dan apa yang tidak

Jujurnya, di angka 4 core Cortex-A53, yang terasa adalah single-thread: request PHP yang kompleks, build Node.js, atau enkripsi TLS massal akan terasa lambat dibanding VPS entry di datacenter. Yang tidak terasa: menyajikan blog statis, webhook bot Telegram, atau request API kecil.

Dua hal yang paling sering membuat orang salah pilih STB:

**Swap itu wajib, bukan opsional.** Dengan RAM 2 GB, Docker + Uptime Kuma + bot bisa menyentuh batas. Aktifkan ZRAM supaya kernel mengompres page yang jarang dipakai, dan simpan swapfile di disk eksternal — eMMC punya write endurance terbatas dan swapfile yang aktif-menerus memperpendek umurnya.

**Semua aplikasi berat sebaiknya jalan di Docker, bukan di host.** Dengan begitu satu container yang eats RAM tidak menjatuhkan seluruh sistem, dan upgrade aplikasi tidak menyentuh base system.

## Catatan yang perlu diperhatikan

Pertama, WiFi bawaan HG680P kadang butuh firmware tambahan agar berfungsi di Armbian. Komunitas sudah menyediakan driver WiFi khusus HG680P. Kalau ragu, gunakan kabel LAN — lebih stabil untuk server.

Kedua, eMMC 8 GB cukup untuk OS + beberapa aplikasi, tapi jangan gunakan untuk menyimpan file besar. Pasang disk eksternal lewat USB jika butuh penyimpanan lebih.

Ketiga, ventilasi. STB bekas sering ditutup di rak TV sempit. Pastikan udara melingkar, atau tambahkan kipas kecil agar tidak overheat saat beban tinggi.

Keempat, jangan simpan satu-satunya salinan data di STB. Kalau STB mati, blog ikut mati. Backup otomatis ke storage lain dan ke email jauh lebih penting daripada redundancy di dalam satu mesin yang sama.

## Kesimpulan

STB bekas Fiberhome HG680P dan sejenisnya (chip Amlogic S905X) bisa jadi server rumah yang canggih dengan biaya hampir nol. Armbian mengubahnya menjadi Linux siap pakai: blog, tunnel, monitoring, bot, hingga Pi-hole. Pilihan praktis bagi yang mau belajar sysadmin tanpa harus beli hardware baru.

Langkah berikutnya: pasang Cloudflare Tunnel agar blog dari STB ini bisa diakses dari internet tanpa membuka port router. Panduannya ada di artikel sebelumnya di seri ini.
