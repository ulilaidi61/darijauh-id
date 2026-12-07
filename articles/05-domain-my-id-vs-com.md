# Domain .my.id vs .com: Mana yang Lebih Worth It untuk Blog dan AdSense?

> **Meta:** Kata kunci fokus: `domain my.id vs com` | Kata kunci pendukung: `domain gratis hosting`, `domain my id indonesia`, `domain com untuk blog`, `adsense domain blog` | Perkiraan panjang: ±950 kata

## Pendahuluan

Saat pertama kali menyiapkan blog, saya menghabiskan waktu lebih lama memilih ekstensi domain daripada memilih tema WordPress. Bukan karena saya perfeksionis, tapi karena domain itu sulit diganti setelah blog punya backlink, akun AdSense, dan pembaca yang sudah hafal alamatnya.

Dua pilihan yang paling sering muncul di kepala orang Indonesia: `.my.id` atau `.com`. Satu terasa lokal dan murah, satu lagi terasa global dan mapan. Perbedaannya bukan cuma harga tahun pertama — tapi juga siapa pengelolanya, bagaimana AdSense membaca kepemilikan, dan berapa biaya yang Anda bayar saat renewal.

Artikel ini saya tulis dari sudut praktis: kapan `.my.id` cukup, kapan `.com` lebih masuk akal, dan apa yang harus dicek sebelum bayar.

**Gambar 1 — Perbandingan visual domain .my.id dan .com untuk blog Indonesia (alt text)**

## Apa bedanya secara teknis

`.com` adalah generic top-level domain (gTLD) yang dikelola secara global di bawah Verisign. Siapa pun di dunia bisa mendaftarkannya lewat registrar terakreditasi. Tidak ada syarat identitas khusus.

`.my.id` adalah domain tingkat kedua di bawah ccTLD `.id`, dikelola oleh PANDI (Pengelola Nama Domain Internet Indonesia). Pendaftaran `.my.id` ditujukan untuk individu; biasanya Anda diminta mengisi data identitas sesuai ketentuan registrar. Karena akarnya Indonesia, domain ini terasa lokal bagi pengunjung dalam negeri.

Dari sisi DNS dan cara kerja di server, keduanya identik. Keduanya butuh record A/AAAA, bisa dipakai dengan Cloudflare, bisa dipasang SSL Let's Encrypt, dan bisa diarahkan ke shared hosting maupun VPS yang sama.

```bash
# cek record domain yang sudah aktif
dig +short A darijauh.id
dig +short A darijauh.id

# cek WHOIS dasar
whois darijauh.id | grep -Ei "domain name|registrar|expired|status"
whois darijauh.id | grep -Ei "domain name|registrar|expiry|status"
```

Kalau Anda baru pertama kali pegang domain, perintah `dig` dan `whois` di atas layak disimpan. Keduanya menjawab pertanyaan paling dasar: domain ini sudah mengarah ke mana, dan siapa yang tercatat sebagai pemiliknya.

**Gambar 2 — Output whois dan dig untuk memeriksa kepemilikan domain (alt text)**

## Biaya: perhatikan "gratis" dan renewal

Di daftar harga yang saya pakai sebagai acuan (Oktober 2026), ada satu pola yang langsung terlihat: **HostingWebsite.co.id Plus Unlimited Rp8.000/bulan (Rp96.000/tahun)** sudah menyertakan **domain .my.id gratis**. Kalau Anda memang berencana ambil paket hosting itu, biaya domain tahun pertama praktis nol.

Bandingkan dengan pola promo di provider lain. **Hostinger Single Rp12.900/bulan promo, renewal Rp54.900/bulan (kontrak 48 bulan)** dan **Hostinger Premium Rp24.900/bulan promo, renewal Rp84.900/bulan** menunjukkan pola yang sama: murah di awal, naik di renewal. Pola ini juga sering muncul di harga domain `.com` — promo tahun pertama rendah, tahun berikutnya mengikuti harga normal registrar.

Karena saya tidak ingin menebak harga domain yang tidak tercantum di daftar acuan saya, aturan praktisnya begini: selalu buka halaman harga registrar, catat harga tahun pertama **dan** harga renewal, lalu hitung biaya tiga tahun. Jangan putuskan dari angka tahun pertama saja.

Untuk blog yang masih eksperimen, `.my.id` gratis dari paket hosting adalah cara paling murah untuk mulai tanpa komitmen.

## Dampaknya ke AdSense dan kepercayaan pembaca

Ini bagian yang sering disalahpahami. AdSense tidak secara eksplisit melarang `.my.id`. Yang AdSense lihat adalah kualitas konten, kepemilikan situs yang jelas, kebijakan privasi, dan kepatuhan terhadap kebijakan program. Ekstensi domain bukan faktor penentu utama.

Yang sering jadi masalah justru hal lain:

- **Data WHOIS berantakan.** Kalau Anda memakai privacy protection yang menutup semua data dan tidak ada halaman "Tentang" atau kontak yang jelas di situs, proses verifikasi kepemilikan bisa jadi lebih berbelit. Pastikan ada halaman kontak dan identitas situs yang nyata.
- **Blog terasa sementara.** Ini bukan soal algoritma, tapi soal persepsi. Beberapa pengunjung dan calon pengiklan masih menganggap `.com` lebih mapan. Untuk blog pribadi yang mengejar AdSense, ini efek samping kecil; untuk bisnis yang mengandalkan kepercayaan, ini patut dipikirkan.
- **Konsistensi alamat.** Begitu Anda daftar AdSense dengan satu domain, pindah domain berarti urusan redirect, verifikasi ulang, dan potensi penurunan trafik sementara. Pilih yang Anda sanggup bayar renewal-nya dalam jangka panjang.

Saya sendiri memakai `.my.id` untuk proyek-proyek kecil yang sifatnya eksperimen, dan `.com` untuk hal yang ingin saya jaga lebih dari tiga tahun. Bukan aturan mutlak, tapi cara sederhana menjaga komitmen biaya.

**Gambar 3 — Alur keputusan memilih domain .my.id atau .com (alt text)**

## Kapan pilih .my.id, kapan pilih .com

Pilih **.my.id** kalau:
- Anda sedang mencoba niche blog baru dan belum yakin akan lanjut.
- Anda ambil paket hosting yang sudah memberi domain `.my.id` gratis, misalnya **HostingWebsite.co.id Plus Unlimited Rp8.000/bulan**.
- Target pembaca utama Anda orang Indonesia dan nama domain yang Anda mau masih tersedia.
- Anda ingin memisahkan proyek pribadi dari merek utama.

Pilih **.com** kalau:
- Anda membangun merek yang ingin dikenali di luar Indonesia.
- Anda berencana memonetisasi serius dengan AdSense, afiliasi, atau jual produk digital dalam jangka panjang.
- Nama mereknya pendek, mudah dieja, dan versi `.com`-nya tersedia.
- Anda tidak mau repot migrasi domain dua tahun lagi.

Kalau ragu, saya biasanya sarankan mulai dari `.my.id` yang gratis dari paket hosting. Begitu trafik stabil dan Anda yakin dengan niche-nya, beli `.com` lalu pasang redirect 301 dari domain lama. Migrasi domain itu pekerjaan satu sore, bukan bencana — asal Anda siapkan redirect dengan benar.

## Langkah teknis setelah domain aktif

Setelah domain aktif, dua hal pertama yang saya kerjakan: arahkan DNS ke hosting, lalu paksa HTTPS. Contoh record minimum:

```text
A     @     203.0.113.10
A     www   203.0.113.10
AAAA  @     2001:db8::10   (kalau VPS punya IPv6)
```

Lalu verifikasi propagasi dari mesin lokal:

```bash
dig +short darijauh.id
curl -I http://darijauh.id
```

Kalau domain diarahkan ke VPS, pasang Nginx dan Let's Encrypt sesegera mungkin. Kalau diarahkan ke shared hosting dengan cPanel, aktifkan AutoSSL di panel. Jangan tunda HTTPS — AdSense dan browser modern sama-sama tidak suka situs yang masih polos di HTTP.

## Kesimpulan

- `.my.id` dan `.com` sama-sama valid untuk blog dan AdSense; perbedaannya ada di persepsi, pengelolaan, dan biaya jangka panjang.
- Kalau paket hosting Anda sudah memberi `.my.id` gratis (misalnya HostingWebsite.co.id Plus Unlimited Rp8.000/bulan), itu cara paling murah untuk memulai.
- Selalu hitung biaya tiga tahun termasuk renewal, bukan cuma harga promo tahun pertama.
- Pilih domain yang Anda sanggup pertahankan. Migrasi domain bisa dilakukan, tapi lebih murah kalau Anda tidak perlu melakukannya.
- Setelah domain aktif, langsung arahkan DNS, aktifkan HTTPS, dan pastikan WHOIS serta halaman kontak situs Anda jelas.

Langkah berikutnya: kalau domain sudah aktif dan hosting sudah siap, pastikan setup DNS dan SSL beres sebelum mulai isi konten. Saya bahas setup Nginx dan SSL Let's Encrypt di artikel lain seri ini.

---

### Eyecatch: Perbandingan visual domain .my.id dan .com untuk blog Indonesia
Deskripsi singkat gambar untuk FIELD.

### Caption: Output whois dan dig untuk memeriksa kepemilikan domain
Deskripsi singkat gambar untuk FIELD.

### Eyecatch: Alur keputusan memilih domain .my.id atau .com
Deskripsi singkat gambar untuk FIELD.
