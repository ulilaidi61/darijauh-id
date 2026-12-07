# 9 Cara Mempercepat Website WordPress di Shared Hosting

> **Meta:** Kata kunci fokus: `mempercepat wordpress shared hosting` | Kata kunci pendukung: `plugin cache wordpress`, `litespeed cache`, `optimasi wordpress hosting` | Perkiraan panjang: ±1000 kata

## Pendahuluan

Shared hosting murah di Indonesia sering dijual dengan jargon yang sama: "unlimited disk", "unlimited bandwidth", "burst CPU tinggi". Yang tidak disebut adalah batas CPU, jumlah proses PHP, dan apakah Redis atau memcached tersedia. WordPress sendiri bukan penyebab lambat. Arsitektur shared hosting yang membuat satu proses berat bisa menahan seluruh permintaan dalam antrean.

Saya pernah menguji situs WordPress di beberapa paket shared hosting lokal. Polanya konsisten: halaman depan yang secara teori cuma query database ringan tetap bisa butuh 5–8 detik. Penyebabnya bukan themes atau plugins, tapi PHP handler yang antre, cache layer yang tidak pernah menyala, dan tabel `wp_options` yang membengkak sampai timeout.

Sebelum optimasi, ukur dulu. Tanpa angka, optimasi cuma tebakan.

**Gambar 1 — Peta lokasi bottleneck WordPress (alt text)**
Diagram alur: permintaan browser → cache/CDN → shared hosting (antrean PHP) → database, dengan titik bottleneck ditandai di tiap lapisan.

## Tahap 1: cari bottleneck-nya

Buka **Lighthouse** di Chrome (tab Performance) dan **PageSpeed Insights**. Keduanya memberi diagnostic berbeda: Lighthouse meniru loading di jaringan simulasi, PageSpeed menggabungkan lab data dengan field data. Catat LCP, TBT, dan CLS, lalu buka **View Source** untuk melihat theme dan versi PHP yang dipakai.

Untuk sisi server, pasang plugin **Query Monitor** di staging. Plugin ini mencatat query mana yang paling lama, hook mana yang berat, dan siapa yang memanggil ulang. Di shared hosting yang sama, saya menemukan `wp_options` dengan `autoload=yes` menumpuk ribuan baris — penyebab timeout PHP yang klasik.

Cek juga TTFB lewat terminal:

```bash
curl -o /dev/null -s -w "TTFB: %{time_starttransfer}s Total: %{time_total}s\n" https://domainanda.id/
```

Kalau TTFB sudah di atas 1 detik, masalah ada di server, bukan di browser.

## Tahap 2: 9 cara yang benar-benar bergerak

**1. Nyalakan cache page yang memang tersedia.** Shared hosting Indonesia banyak memakai LiteSpeed (CloudLinux). Kalau cPanel Anda punya menu "LiteSpeed Cache", atau respons HTTP membawa header `X-LiteSpeed-Cache: hit`, pasang plugin **LiteSpeed Cache**. Plugin ini bicara lewat API native LiteSpeed, bukan meniru caching lewat PHP. Untuk hosting Apache atau Nginx biasa, pakai **WP Super Cache**.

**2. Pindah ke PHP 8.x.** Buka **MultiPHP Manager** atau **PHP Selector** di cPanel. PHP 8.2 dengan OPcache aktif membuat WordPress memakai memori jauh lebih hemat. Kalau ada akses SSH, cek `php -i | grep opcache.enable`.

**3. Rampingkan plugin dan tema.** Elementor dan beberapa page builder lain bisa menyumbang porsi besar waktu render. Tema ringan seperti **GeneratePress**, **Astra**, atau **Hello Elementor** memangkas banyak. Targetkan di bawah 15 plugin aktif dan matikan plugin yang tidak dipakai tiap bulan — plugin yang tidak aktif tetap menambah hook di halaman admin.

**4. Optimalkan gambar.** Unggah WebP, batasi lebar maksimal sekitar 1600px untuk konten, dan pakai `loading="lazy"` (bawaan sejak WordPress 5.5) untuk gambar di bawah fold. Plugin **ShortPixel** atau **Smush** untuk kompresi. Targetkan sekitar 300KB gambar per halaman.

**5. Tunda JavaScript non-kritis.** Slider, chat widget, dan tracking script menahan render. **Autoptimize** menggabungkan dan menunda file, **Perfmatters** punya fitur "Delay JavaScript Execution" yang menunda skrip sampai interaksi pertama. **WP Rocket** (berbayar) melakukan ini otomatis.

**6. Setel ulang `wp-config.php`.** Tambahkan baris ini:

```php
define('WP_MEMORY_LIMIT', '256M');
define('WP_CACHE', true);
define('DISABLE_WP_CRON', true);
```

`DISABLE_WP_CRON` memindahkan cron WordPress ke cron sistem supaya request tidak dipakai untuk pekerjaan latar. Pastikan tetap ada cron sistem yang nyata.

**7. Bersihkan database.** Revisi lama, transients, dan `wp_options` yang membengkak adalah penyebab timeout fatal paling sering. **WP-Optimize** atau **Auto-Optimize** bisa membersihkan sisa revisi di tabel `wp_posts`. Hati-hati: plugin yang salah pilih bisa menghapus data — backup dulu.

**8. Batasi heartbeat.** WordPress melakukan AJAX heartbeat tiap 60 detik saat admin terbuka. Di shared hosting yang SHARE prosesnya, ini terasa. Tambahkan filter `heartbeat_nopriv` dan `heartbeat_settings` di `functions.php` untuk membatasi frekuensi.

**9. Pasang CDN di depan hosting.** Cloudflare paket gratis sudah cukup untuk memindahkan aset statis dan mengurangi beban origin. Aktifkan **Always Use HTTPS** dan **Early Hints**, lalu buat aturan *bypass* cache untuk halaman yang butuh login.

## Object cache: apa yang realistis di shared hosting

Ini yang paling sering ditanya. **Redis Object Cache** (plugin resmi dari Till Krüss) butuh server Redis, dan sebagian besar shared hosting murah tidak menyediakannya. Kalau hosting hanya punya memcached, pakai **Memcached Object Cache**.

Kalau memang tidak ada object cache sama sekali, jangan dipaksa. Saat itu baru layak pindah ke VPS dan memasang Redis, di sanalah peningkatan baru terasa. Untuk pembaca lain: di VPS 2 GB RAM, alokasi Redis 128–256MB sudah cukup untuk blog dengan ribuan pengunjung.

Di server rumah kecil, saya punya aturan sendiri: STB Armbian 1.8 GB tidak pernah saya beri Redis untuk WordPress. RAM itu dipakai bot Telegram dan Hermes. Halaman WordPress cukup dilayani Nginx + PHP-FPM + cache page di disk. Cache Redis hanya masuk akal di VPS yang memang khusus untuk WordPress.

**Gambar 2 — Pemetaan bottleneck ke solusi (alt text)**
Tabel: gejala (TTFB tinggi, LCP besar, TBT tinggi, CLS bergeser) dipetakan ke penyebab (antrean PHP, gambar besar, JS blocking, font web) dan plugin yang mengatasinya.

## Kapan harus pindah dari shared hosting

Tiga tanda jelas: CPU burst limit kena tiap malam (cPanel menampilkan "CPU Usage > 100%"), traffic tumbuh tapi response time tetap datar, dan Anda butuh TLS modif atau worker background. Saat itu VPS lebih masuk akal. Shared hosting memang tidak bisa menawarkan isolation resource.

## Kesimpulan

- Ukur dulu dengan Lighthouse, PageSpeed Insights, dan Query Monitor.
- Nyalakan cache native (LiteSpeed Cache atau WP Super Cache), pindah ke PHP 8.x, dan Optimalkan gambar WebP.
- Tunda JavaScript, rapikan `wp-config.php`, bersihkan database, dan pasang CDN gratis.
- Object cache realistis di VPS, bukan di shared hosting murah, dan jangan dipaksakan di server rumah 1.8 GB.
- Kalau CPU shared tetap jadi bottleneck, migrasi ke VPS lebih murah daripada terus berganti paket hosting.

Langkah berikutnya yang konkret: jalankan audit PageSpeed Insights untuk domain Anda, catat skor LCP, lalu kerjakan poin 1, 2, dan 4 lebih dulu. Ketiganya biasanya memberi hasil paling besar di shared hosting.

---

**Gambar 3 — Struktur folder cache di direktori WordPress (alt text)**
Tampilan isi `wp-content/cache/`, folder `wp-content/litespeed/`, dan file `advanced-cache.php` yang ditulis WordPress saat konstanta `WP_CACHE` aktif.

### Eyecatch: T Nine optimization points WordPress shared hosting
Deskripsi visual: lini masa dengan sembilan titik bertanda, latar server rack dan panel hosting cPanel.

### Caption: WordPress cache folder
Deskripsi visual: tangkapan layar direktori `wp-content` dengan folder cache dan plugin aktif.
