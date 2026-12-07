# Plugin WordPress Wajib dan yang Justru Harus Dihindari

> **Meta:** Kata kunci fokus: `plugin wordpress wajib` | Kata kunci pendukung: `plugin wordpress ringan`, `plugin wordpress lambat`, `plugin yoast seo`, `plugin cache wordpress` | Perkiraan panjang: ±1.000 kata

## Pendahuluan

Halaman blog yang tadinya ringan, tiba-tiba butuh 8 detik untuk terbuka di HP. Penyebabnya hampir selalu sama: plugin bertumpuk. Setiap plugin menambah PHP yang dipanggil, satu berkas CSS yang dimuat, dan satu request HTTP tambahan untuk ke CDN-nya. Di hosting shared Rp36.000/tahun, atau di STB Armbian RAM 1,8 GB yang saya pakai untuk bot Telegram, perbedaan 20 plugin dengan 7 plugin terasa banget di TTFB.

Tapi ada sisi lain. Coba hapus semua plugin, lalu buka sebuah blog teknis dengan artikel yang rapi — daftar isi, form kontak, sitemap, blok kode syntax highlighting. Blog tanpa plugin akan berantakan: tidak ada sitemap, form kontak jadi satu paragraph email, dan Anda jadi satu-satunya orang yang bisa mengedit. Yang ditolak reviewer bukan "plugin banyak" atau "plugin sedikit", tapi plugin yang tidak perlu ada di sana.

## Kenapa plugin menumpuk

Alasan paling umum bukan kebutuhan teknis, tapi rasa ingin tahu. Setiap kali baca thread X, ada satu plugin baru yang kedengarannya wajib. Karena mudah dipasang, hampir semua orang pasang sekarang, lalu sebagian besar tidak pernah dipakai lagi.

Poin kedua yang jarang dibahas: **setiap plugin adalah dependensi pihak ketiga yang bisa hilang kapan saja.** Kalau plugin yang Anda pakai di hosting shared tiba-tiba dihapus dari WordPress.org karena masalah keamanan, atau developernya menutup proyek, situs ikut hilang. Itu alasan saya menyimpan backup `wp-content` di luar hosting, bukan cuma andalkan backup di panel cPanel.

## Daftar plugin yang benar-benar dipakai

Untuk blog teknis WordPress dengan tema ringan, ini tumpukan yang saya pakai. Bukan rekomendasi universal — ini yang bekerja di situs saya.

| Plugin | Fungsi | Alasan dipakai |
|---|---|---|
| **Yoast SEO** atau **Rank Math** | Meta tag, sitemap XML, schema | Pilih satu, jangan dua-duanya |
| **WP Super Cache** atau **LiteSpeed Cache** | Cache halaman ke disk | Shared hosting cPanel biasanya pakai LiteSpeed |
| **UpdraftPlus** | Backup otomatis ke Google Drive | Restore sekali klik |
| **Contact Form 7** + **WP Mail SMTP** | Form kontak dan pengiriman email | Tanpa SMTP, mail masuk spam |
| **Akismet** atau plugin anti-spam bawaan | Filter spam komentar | Alternatif: honeypot di Contact Form 7 |
| **Table of Contents Plus** | Daftar isi di dalam artikel | Membantu navigasi artikel panjang |
| **Wordfence** (opsional) | Firewall dan keamanan login | Hanya relevan kalau pakai VPS sendiri |

Aturan mainnya: **satu fungsi, satu plugin.** Kalau dua plugin melakukan hal yang sama — dua plugin cache, atau Yoast dan SEOPress — matikan yang tidak dipakai. Plugin yang tumpang tindih bukan cuma menambah beban, tapi bisa saling menimpa aturan.

**Gambar 1 — Tumpukan plugin minimum blog teknis WordPress (alt text)**

## Dua SEO plugin sekaligus: jangan

Pertanyaan yang paling sering masuk ke kotak masuk saya: "Pakai Yoast atau Rank Math?" Dua-duanya stabil, dua-duanya bisa membuat sitemap, schema, dan meta tag. Yang perlu Anda tahu secara faktual:

- Versi gratis Yoast SEO hanya mengizinkan **satu focus keyphrase per halaman**. Fitur berbayar mengizinkan lebih banyak — menurut halaman fitur resmi Yoast, premium mendukung hingga lima kata kunci fokus plus sinonim.
- Rank Math gratis berlaku untuk jumlah website tak terbatas. Paket berbayar dibatasi pada jumlah keyword yang dilacak (500 di paket PRO, 10.000 di Business/Agency) dan jumlah situs klien yang boleh memakai lisensi.

Kalau migrasi dari Yoast ke Rank Math, fitur Impor/Export bawaan plugin memindahkan metadata dan pengaturan lama. Urutannya: uninstall yang lama dulu, baru pasang yang baru, baru import. Kalau dipasang berurutan terbalik, dua-duanya menulis tag `<title>` yang sama dan hasil akhirnya acak.

Setelah migrasi, selalu cek satu halaman secara manual di View Source. Kalau `<head>` hanya punya satu `<title>` dan satu meta description, migrasinya beres.

**Gambar 2 — Perbandingan satu fungsi per plugin (alt text)**

## Plugin yang sebaiknya dihindari

Ini daftar yang bukan berdasarkan markup, tapi berdasarkan perilaku nyata:

**1. Plugin "speed booster" yang menumpuk.** Kalau Anda sudah pakai LiteSpeed Cache, lalu tambah WP Rocket Lite, lalu W3 Total Cache, Anda bukan mempercepat — Anda menambah beberapa table cache di database dan hook `init` yang jalan tiap request.

**2. Plugin statistik yang memanggil server luar.** Plugin old-school yang mengambil IP visitor lewat request HTTP ke server pihak ketiga bisa menambah ratusan milidetik per halaman, dan IP visitor Anda ikut terkirim ke sana. Yang lebih baik: baca dari access log Nginx, atau pakai statistik server yang sudah ada.

**3. Plugin auto-update yang tidak punya jejak.** Plugin yang menjadwalkan update sendiri lewat `wp_schedule_event` biasanya tidak diuji di kombinasi theme + plugin Anda. Update diam-diam tanpa backup adalah pemicu outage.

**4. Plugin yang meminta kode lisensi dari orang tak dikenal.** Ada plugin freeware yang meminta Anda mengirim kode lisensi lewat form yang kelihatan mencurigakan. Yang Anda kirim bisa jadi kunci domain Anda sendiri.

**5. Plugin yang sudah lama tidak diupdate.** Cek halaman plugin di WordPress.org: "Last updated" lebih dari dua tahun lalu dan jumlah unduhan tidak bergerak — jangan pasang di blog produksi.

**Gambar 3 — Plugin yang sering membuat blog lambat (alt text)**

## Cara mengukur, bukan menebak

Sebelum uninstall apa pun, ukur dulu. Di browser buka DevTools → tab Network, reload dengan cache kosong, lalu baca dua angka: **Total Blocking Time** dan jumlah request. Catat hasilnya di file. Ini cara saya menguji dampak satu plugin: install → bersihkan cache → ukur → uninstall → bersihkan cache → ukur lagi.

Untuk sisi server, di STB Armbian saya cukup dua perintah:

```bash
# 1. Lihat 20 path yang paling sering diakses
awk '{print $7}' /var/log/nginx/access.log | sort | uniq -c | sort -rn | head -20

# 2. Lihat process yang paling banyak makan RAM
ps -eo pid,comm,rss,%cpu --sort=-rss | head -15
```

Kolom `rss` dalam KiB. Untuk WordPress di RAM 1,8 GB, kalau `php-fpm` jauh melampaui 200 MB per worker, itu tanda plugin berlebihan — bukan satu plugin ringan.

Audit dari sisi database juga cepat:

```bash
mysql -u wpuser -p wpdb -e "SELECT option_name FROM wp_options WHERE option_name LIKE '%transient%';"
```

Baris `_transient_timeout_*` yang menumpuk menandakan plugin melakukan query mahal berulang kali dan tidak pernah membersihkannya.

## Checklist sebelum pasang plugin baru

Sebelum klik "Pasang", lima pertanyaan ini saya pakai:

1. Fungsinya bisa diganti satu baris kode atau setting native WordPress?
2. Plugin ini butuh data user (tracking, form, statistik)? Kalau ya, apakah situs ini menjelaskannya dengan jujur di halaman Kebijakan Privasi?
3. Kapan terakhir diupdate, berapa unduhan, apakah ada thread WordPress.org yang dibuka dua tahun terakhir?
4. Berapa request tambahan yang ia tambahkan ke halaman depan?
5. Kalau vendor hilang besok, apakah situs saya masih bisa dibaca pembaca?

Kalau jawaban nomor 1 adalah "bisa", lewati saja.

## Kesimpulan

- Plugin banyak tidak otomatis lambat. Plugin yang salah dan tumpang tindih yang membuat lambat.
- Satu SEO plugin, satu cache plugin, satu backup plugin. Jangan dobel.
- Ukur sebelum dan sesudah setiap uninstall, jangan menilai dari kesan.
- Pasang plugin baru setelah backup `wp-content` dan export database.

Langkah berikutnya untuk blog Anda: audit 20 URL acak dari sitemap, catat yang isinya di bawah 300 kata atau halamannya kosong. Hapus atau perbaiki itu lebih berpengaruh besar daripada uninstall lima plugin. Setelah itu, daftarkan situs di Google Search Console lalu submit `sitemap.xml` — ada panduannya di artikel sitemap di seri ini.

---

### Eyecatch: Tumpukan plugin WordPress minimum untuk blog teknis
Deskripsi screenshot daftar plugin aktif di dasbor WordPress dengan penanda plugin inti dan plugin pilihan.

### Caption: Tabel plugin wajib versus plugin yang perlu dihindari
Deskripsi tabel perbandingan fungsi plugin, alasan memilih satu, dan alasan menghindari duplikasi.
