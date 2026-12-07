# Cara Memilih Hosting Indonesia: Checklist 12 Poin + 5 Harga Lokal

> **Meta:** Kata kunci fokus: `cara memilih hosting indonesia` | Kata kunci pendukung: `checklist pilih hosting`, `harga hosting cpanel`, `garansi hosting indonesia`, `vps kvm jakarta` | Perkiraan panjang: ±1100 kata

## Pendahuluan

Banyak orang memilih hosting dengan cara yang salah: buka halaman harga, ambil yang termurah, bayar. Dua bulan kemudian, ekstensi kena batas CPU, email tidak masuk, dan CS tidak bisa menjawab karena tiket masuk antrean.

Masalahnya bukan Anda kurang teliti. Masalahnya tidak ada daftar periksa yang memaksa Anda menjawab beberapa pertanyaan dasar sebelum uang moved.

Saya pernah salah pilih juga. Dulu saya ambil shared hosting termurah untuk blog pribadi, lalu ternyata butuh cron job untuk backup harian. Setelah berjalan tiga bulan, provider diam-diam memindahkan akun saya ke paket yang lebih mahal dan tidak ada yang memberi tahu sebelumnya.

Karena itu, checklist ini saya susun dari pengalaman memindahkan beberapa situs: dari shared hosting ke VPS, dari cPanel ke cPanel, dan dari server rumah berbasis STB ke VPS Jakarta.

**Gambar 1 — Lima pertanyaan sebelum membayar (alt text)**

## Lima pertanyaan yang harus terjawab dulu

Sebelum membandingkan harga, jawab lima pertanyaan ini. Kalau ada yang tidak bisa Anda jawab, hosting apa pun yang dibeli akan menyesal.

**Satu, hosting ini berbasis cPanel atau Plesk, atau VPS murni?** cPanel murah dan ramah, tapi cPanel sendiri boros RAM. Server dengan cPanel butuh minimal 1 GB agar tidak sering freeze saat cron job jalan.

**Dua, apakah resource-nya dedicated?** Shared hosting berarti CPU dan RAM dibagi dengan akun lain. Kalau provider tidak menjelaskan, tanyakan langsung lewat tiket. Jawaban "shared tapi optimal" belum tentu berarti apa-apa.

**Tiga, di mana lokasi server?** Untuk visitor Indonesia, server di Jakarta atau Singapura jauh lebih cepat daripada Amerika Serikat. Ini bukan teori: perbedaan round-trip terasa jelas di halaman yang banyak memakai JavaScript.

**Empat, apakah ada backup, dan apakah backup bisa dipulihkan sendiri?** "Backup harian" tidak berarti apa-apa kalau restore-nya harus lewat tiket CS dengan antrean 24 jam. Test restore sebelum Anda pindah.

**Lima, apakah ada migrasi gratis?** Provider yang serius punya tools migrasi sendiri. Kalau tidak, Anda akan melakukan semua manual dengan rsync dan FTP — bisa, tapi makan waktu.

## Checklist 12 poin

Berikut daftar periksa yang saya pakai sebelum menekan tombol "Beli". Saya tidak menghitung ulang dari nol setiap kali pindah; daftar ini cukup.

**Poin 1 — Lokasi datacenter.** Indonesia, Singapura, atau Hong Kong. Untuk audiens Indonesia, dua pertama yang masuk akal.

**Poin 2 — Minimum RAM.** Di bawah 1 GB, jangan arahkan WordPress. 2 GB memberi ruang untuk PHP-FPM, MariaDB, dan beberapa worker.

**Poin 3 — Model CPU.** "1 vCPU" di panel sering berarti shared core. Kalau beban Anda stabil, ini bukan masalah besar.

**Poin 4 — Storage NVMe atau SATA.** Untuk WordPress dengan database, NVMe terasa jauh lebih cepat saat cache miss.

**Poin 5 — Kuota bandwidth.** Shared hosting biasanya 100–500 GB per bulan. Kalau trafik Anda datang dari video atau unduhan besar, cek dulu angkanya.

**Poin 6 —_FOUND support.** Provider Indonesia biasanya membalas dalam Bahasa Indonesia, dan itu bukan detail kecil saat ada masalah produksi.

**Poin 7 — Jam operasional dan SLA.** Ada garansi response time atau tidak? DewaWeb Cloud Scout misalnya menyebut garansi uang kembali 90 hari — sinyal bahwa provider cukup yakin dengan produknya.

**Poin 8 — Dukungan SSL gratis.** Let's Encrypt harus sudah termasuk, bukan dijual terpisah.

**Poin 9 — Git dan SSH.** Shared hosting umumnya menyediakan SSH dengan Git. Kalau tidak, Anda akan deploy lewat FTP dan kehilangan versioning.

**Poin 10 — Backup dan frekuensi cron.** Seberapa sering backup diambil, dan apakah cron tiap menit dibolehkan.

**Poin 11 — Biaya renewal.** Ini yang paling sering bikin kaget. Bandingkan harga tahun kedua, bukan tahun pertama.

**Poin 12 — Kebijakan refund.** Provider yang mendukung refund 14–30 hari jauh lebih mudah dicoba.

## Lima harga lokal yang layak dibandingkan

Ini lima harga yang saya pakai sebagai titik acuan. Semua angka diambil apa adanya dari halaman harga provider, Oktober 2026.

**1. HostingWebsite.co.id Hemat — Rp3.000/bulan (Rp36.000/tahun).** Satu website, 1 GB NVMe, cPanel. Ini titik masuk paling murah yang masih waras. Cocok untuk satu blog pribadi atau landing page. Kalau dalam sebulan Anda butuh website kedua, langsung naik ke paket Plus.

**2. HostingWebsite.co.id Plus Unlimited — Rp8.000/bulan (Rp96.000/tahun).** Unlimited website, 10 GB NVMe, domain .my.id gratis. Ini nilai terbaik kalau Anda punya banyak domain kecil dan tidak ingin mencatat hosting terpisah untuk setiap domain.

**3. IDCloudHost Starter Pro — Rp15.000/bulan atau Rp170.000/tahun.** Varian Cloud VPS-nya juga Rp15.000/bulan. Kalau Anda butuh keleluasaan menjalankan container, harga masuk yang wajar.

**4. VPS KVM Jakarta — Rp25.000/bulan.** KVM, NVMe, akses root, Docker siap, pilihan Ubuntu/Debian/AlmaLinux. Ini titik masuk standar saya untuk workload yang butuh kontrol.

**5. DewaWeb Cloud Scout — Rp35.000/bulan (Rp420.000/tahun).** 3 GB NVMe, 512 MB RAM, 0,5 core, LiteSpeed Enterprise, Redis, garansi uang kembali 90 hari. Menarik kalau Anda menghargai fitur ekstra, tapi RAM 512 MB harus diperlakukan realistis: tanpa Docker, bot ringan dan website statis saja.

Ada beberapa pilihan lain yang layak masuk catatan: **Jagoan Hosting ICON Rp25.000/bulan** (1 core, 1 GB RAM, 5 GB SSD), **Rumahweb Entry Rp15.000/bulan** (1 GB, 3 website, domain gratis 1 tahun), serta paket tanpa renewal seperti **Hosting Lifetime Rp149.000** dan **OmniHost Lifetime Hosting Rp100.000** yang dibayar sekali. Untuk Hostinger, paket Single Rp12.900/bulan promo tapi renewal Rp54.900/bulan dengan kontrak 48 bulan, sedangkan Premium Rp24.900/bulan promo dengan renewal Rp84.900/bulan.

**Gambar 2 — Tabel perbandingan lima harga hosting Indonesia (alt text)**

## Cara cek performa hosting sebelum commit

Kalau provider mengizinkan refund, ini cara paling murah untuk evaluasi: daftar, bayar, lalu uji sendiri.

```bash
# cek latency dari mesin lokal ke DC provider
ping -c 20 www.contoh-id.co.id

# cek HTTP response time
curl -o /dev/null -s -w "TTFB: %{time_starttransfer}s | Total: %{time_total}s\n" https://www.contoh-id.co.id/

# cek HTTP/2, kompresi, dan HSTS
curl -sI https://www.contoh-id.co.id/ | grep -Ei "http/|content-encoding|strict-transport"
```

Dari sisi server, saya juga selalu melihat pemakaian resourceAPS, bukan cuma login SSH sekali:

```bash
uptime
free -h
journalctl -p err -n 30 --no-pager
```

Pada STB rumah saya, hostname `armbian` dengan Armbian OS 26.11.0 (base Ubuntu Noble 24.04), kernel `6.12.111-ophub`, RAM 1,8 GB, uptime berjalan berbulan-bulan tanpa load spike yang berarti. Angka RAM itu setara dengan paket VPS entry di tabel di atas. Jadi ada alasan jelas memilih VPS 1 GB daripada shared hosting yang batasannya tidak sepenuhnya Anda kendalikan.

**Gambar 3 — Checklist 12 poin sebagai diagram alur (alt text)**

## Kesimpulan

- Jangan pernah membeli hosting tanpa menjawab lima pertanyaan dasar: panel, resource dedicated, lokasi, backup, dan migrasi.
- Bandingkan harga renewal dan kebijakan refund, bukan cuma harga bulan pertama.
- Murah itu relatif: shared hosting Rp3.000 cukup untuk satu blog; VPS Rp25.000 masuk akal begitu Anda butuh root, Docker, atau bot yang jalan 24/7.
- Selalu uji latency dan response time dari koneksi Indonesia Anda sendiri sebelum commit.
- Kalau ragu antara dua paket, pakai periode refund sebagai alat uji, bukan alasan untuk menunda.

Langkah berikutnya setelah hosting cocok adalah menyiapkan domain dan arahkan DNS-nya; saya bahas domain .my.id vs .com di artikel terpisah seri ini.

---

### Eyecatch: Checklist memilih hosting Indonesia dalam bentuk daftar periksa
Deskripsi singkat gambar untuk FIELD.

### Caption: Lima harga hosting lokal yang paling masuk akal
Deskripsi singkat gambar untuk FIELD.

### Eyecatch: Diagram alur lima pertanyaan sebelum membeli hosting
Deskripsi singkat gambar untuk FIELD.