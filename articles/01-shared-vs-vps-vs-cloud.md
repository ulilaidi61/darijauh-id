# Shared Hosting vs VPS vs Cloud Hosting: Mana yang Cocok untuk Siapa (Tabel Biaya Lengkap)

> **Meta:** Kata kunci fokus: `shared hosting vs vps vs cloud hosting` | Kata kunci pendukung: `harga hosting indonesia`, `shared hosting cpanel`, `vps kvm jakarta`, `hosting untuk wordpress` | Perkiraan panjang: ±1000 kata

## Pendahuluan

Shared hosting Rp3.000 per bulan itu kelihatan mustahil murah. Tapi saya pernah hampir menyewa VPS Rp25.000 per bulan untuk sebuah website yang jelas-jelas butuh resource di luar jangkauan shared hosting: cron job tiap 5 menit, dua container Docker, dan satu bot Telegram yang harus tetap hidup walau tidak ada yang membuka websitenya.

Masalahnya bukan shared hosting itu buruk. Masalahnya harga murah itu mendorong orang salah pilih, lalu kaget saat tahun kedua tagihan naik dua kali lipat karena masa promo sudah habis.

Ada satu hal yang sering saya lihat di forum hosting Indonesia: orang menyamakan "cloud hosting" dengan "VPS". Keduanya memang sama-sama server, dan selisih harganya bisa bikin Anda menyewa resource 5–10 kali lipat lebih besar dari yang sebenarnya dipakai.

Artikel ini membandingkan ketiganya dari sisi yang jarang dibahas: bukan fitur marketing, tapi apa yang benar-benar Anda dapat saat jam dua pagi ketika server Anda sedang bermasalah.

## Tiga model, satu perbedaan fundamental

Shared hosting = satu server fisik, banyak akun, resource dibagi. Provider menjalankan Apache/Nginx/LiteSpeed sebagai *user* berprivilege rendah. Anda punya akses cPanel, FTP, dan PHPMyAdmin; tidak ada `root`, tidak bisa pasang Docker, dan `exec()` PHP biasanya diblokir.

VPS = satu virtual machine dengan `root` penuh di atas hypervisor KVM. Virtual disk, RAM, dan CPU dipatok dengan angka pasti. Yang Anda punya praktis sama dengan server fisik: bisa pasang Nginx, Docker, systemd, VPN, apa saja.

Cloud hosting = nama dagang untuk "server dengan resource add-on elastic dan SLA lebih ketat". Bedanya dengan VPS ada di dua hal: resource bisa naik-tauk sendiri saat trafik melonjak, dan provider menagih sesuai pemakaian. Kadang "cloud hosting" di pasar lokal sebenarnya cuma VPS dengan panel yang lebih cantik — jadi selalu cek apakah resource-nya dedicated atau shared di halaman detail.

Bisa dicek dari server sendiri:

```bash
free -h
nproc
df -h /
systemctl list-timers --all
```

Kalau `free -h` menunjukkan RAM total hanya 200–500 MB dan tidak ada `docker.service`, Anda di shared hosting. Kalau `root` bisa login dan `nproc` menunjukkan angka pasti, Anda di VPS.

**Gambar 1 — Tumpukan layer hosting dari shared hosting sampai VPS (alt text)**

## Tabel biaya dari provider Indonesia (Oktober 2026)

Harga berikut saya ambil apa adanya dari halaman harga provider lokal. Perbandingan ini penting karena banyak artikel membandingkan fitur tanpa menyebut rupiah, padahal selisih yang terasa di dompet justru yang utama.

| Produk | Harga | Yang Anda dapat |
|---|---|---|
| HostingWebsite.co.id Hemat | Rp3.000/bln (Rp36.000/thn) | 1 website, 1 GB NVMe, cPanel |
| HostingWebsite.co.id Plus Unlimited | Rp8.000/bln (Rp96.000/thn) | unlimited website, 10 GB NVMe, domain .my.id gratis |
| HostingWebsite.co.id Cloud Hosting | Rp6.250/bln | Cloud dengan resource add-on |
| VPS KVM Jakarta (HostingWebsite.co.id) | Rp25.000/bln | KVM, NVMe, root, Docker siap, Ubuntu/Debian/AlmaLinux |
| Hosting Lifetime | Rp149.000 sekali bayar | unlimited website, 20 GB NVMe, tanpa renewal, backup harian |
| Jagoan Hosting ICON | Rp25.000/bln | 1 core, 1 GB RAM, 5 GB SSD |
| IDCloudHost Cloud VPS | Rp15.000/bln | Cloud VPS |
| IDCloudHost Starter Pro | Rp15.000/bln atau Rp170.000/thn | Cloud VPS |
| DewaWeb Cloud Scout | Rp35.000/bln (Rp420.000/thn) | 3 GB NVMe, 512 MB RAM, 0,5 core, LiteSpeed Enterprise, Redis, garansi uang kembali 90 hari |
| Rumahweb Entry | Rp15.000/bln | 1 GB, 3 website, domain gratis 1 tahun |
| Hostinger Single | Rp12.900/bln promo, renewal Rp54.900/bln (kontrak 48 bulan) | Shared |
| Hostinger Premium | Rp24.900/bln promo, renewal Rp84.900/bln | Shared |
| OmniHost Lifetime Cloud | Rp199.000 sekali bayar | Cloud lifetime |
| OmniHost Lifetime Hosting | Rp100.000 sekali bayar | Hosting lifetime |

Dua baris paling penting di tabel ini: **Hostinger Single** dan **Hostinger Premium**. Harga promo terlihat murah, tapi kontrak 48 bulan dengan renewal Rp54.900 dan Rp84.900 membuat total kepemilikan lima tahun jauh lebih mahal daripada VPS KVM Rp25.000. Jangan hanya melihat harga yang ditampilkan; hitung harga total.

Perhatikan juga pola "sekali bayar": **Hosting Lifetime Rp149.000**, **OmniHost Lifetime Cloud Rp199.000**, **OmniHost Lifetime Hosting Rp100.000**. Ketiganya tanpa renewal. Menarik untuk situs statis, tapi baca dulu apa arti "lifetime" di kontrak — biasanya perusahaan tetap boleh mengubah kebijakan, dan "backup harian" belum tentu berarti backup ke tempat lain.

## Batas keras yang tidak bisa dinegosiasikan

Ini bagian yang paling sering dilupakan orang.

**Shared hosting tidak bisa menjalankan bot Telegram 24/7.** Bukan karena kodenya berat, tapi karena proses background dibunuh. Provider umumnya memakai supervisor dengan batas waktu atau CPU time, jadi bot Anda mati setelah beberapa jam idle. Cron juga dibatasi frekuensi, sering hanya sekali per jam.

**512 MB RAM (DewaWeb Cloud Scout) tidak cukup untuk Docker.** Docker daemon sendiri sudah makan sekitar 150–250 MB. Di RAM 512 MB, `docker` akan gagal start dengan status `OOMKilled`. Untuk bot Python saja tanpa Docker, 512 MB sudah sempit — belum termasuk cache.

**1 GB RAM (Jagoan ICON) cukup untuk bot ringan**, asalkan tidak ada proses lain yang rakus. Batasnya hampir sama dengan STB rumah saya: hostname `armbian`, Armbian OS 26.11.0 (base Ubuntu Noble 24.04), kernel `6.12.111-ophub`, ARM64, RAM 1,8 GB. Di sana saya menjalankan bot Telegram, Tailscale 1.104.7, dan beberapa container, dan RAM masih aman. Jadi 1 GB di VPS KVM setara beban yang saya angkat di rumah — tidak banyak.

Periksa sumber daya nyata di VPS Anda sendiri:

```bash
head -3 /proc/meminfo
docker stats --no-stream
sudo ufw status verbose
```

**Gambar 2 — Peta keputusan shared hosting, VPS, atau cloud hosting (alt text)**

## Kapan pilih yang mana

**Pilih shared hosting** kalau: website statis atau WordPress ringan, trafik di bawah 5.000 visitors per bulan, Anda tidak butuh SSH, dan ingin bayar Rp3.000–Rp8.000. Di titik ini saya sering merekomendasikan **HostingWebsite.co.id Plus Unlimited Rp8.000** — unlimited website plus domain .my.id gratis, cukup untuk menampung beberapa domain sekaligus.

**Pilih VPS** kalau: Anda butuh `root`, cron job tiap menit, Docker, bot, API, atau WebSocket. **VPS KVM Jakarta Rp25.000/bulan** adalah titik masuk paling logis: KVM betulan, NVMe, Docker siap, dan lokasi Jakarta yang penting untuk latency ke mayoritas pengguna Indonesia.

**Pilih cloud hosting** kalau: trafik naik-tauk tidak bisa diprediksi, atau Anda butuh SLA resmi dan scaling otomatis. **DewaWeb Cloud Scout Rp35.000/bulan** menarik untuk yang mau nilai balik 90 hari — LiteSpeed Enterprise dan Redis sudah termasuk, tapi 512 MB RAM harus Anda pakai efisien: bot ringan tanpa Docker.

**Gambar 3 — Perbandingan sumber daya: shared hosting 512 MB, VPS 1–2 GB, dan STB rumah (alt text)**

## Kesimpulan

- Shared hosting menang di harga dan kemudahan; kalah total di kontrol. Bot 24/7 mustahil di sana.
- VPS menang di kontrol. Rp25.000/bulan di Jakarta masuk akal untuk workload produksi ringan.
- Cloud hosting cocok kalau Anda butuh elastisitas atau SLA, tapi tagihan bulanan lebih tinggi dan add-on sering ditagih terpisah.
- Selalu bandingkan harga renewal, bukan harga promo. Hostinger Single Rp12.900 ke Rp54.900 adalah contoh yang perlu diwaspadai.
- Kalau ragu: mulai dari **HostingWebsite.co.id Hemat Rp3.000**, pindah ke VPS hanya saat Anda benar-benar menabrak batas shared hosting.

Kalau Anda sudah punya domain dan sekarang salah pilih hosting, artikel tentang migrasi tanpa downtime di seri ini bisa membantu Anda pindah tanpa kehilangan visitor.

---

### Eyecatch: Tiga model hosting Indonesia dalam satu ilustrasi
Deskripsi singkat gambar untuk FIELD.

### Caption: Tabel harga provider hosting Indonesia
Deskripsi singkat gambar untuk FIELD.

### Eyecatch: Peta keputusan shared hosting vs VPS vs cloud
Deskripsi singkat gambar untuk FIELD.