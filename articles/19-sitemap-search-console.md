# Membuat Sitemap dan Daftar ke Google Search Console (Panduan Lengkap)

> **Meta:** Kata kunci fokus: `sitemap google search console` | Kata kunci pendukung: `daftar google search console`, `submit sitemap`, `verifikasi domain gsc`, `indeks google` | Perkiraan panjang: ±1.050 kata

## Pendahuluan

Blog sudah live, artikel sudah terbit, tapi ketik judulnya di Google — tidak ada. Bukan karena tulisannya buruk. Google belum tahu situs itu ada, atau sudah tahu tapi belum sempat merayapi. Dua alat yang paling langsung untuk membereskan ini adalah sitemap XML dan Google Search Console.

Sitemap adalah peta URL yang bisa dibaca mesin. Search Console adalah dasbor tempat Anda memberi tahu Google “ini domain saya” dan melihat apa yang terjadi setelah itu: halaman mana yang terindeks, mana yang ditolak, dan kenapa. Keduanya gratis, tapi urutannya sering dibalik orang: submit sitemap dulu, verifikasi belakangan, lalu bingung kenapa datanya kosong.

## Sitemap itu apa, dan kapan perlu

Sitemap XML adalah file yang berisi daftar URL publik di situs Anda, biasanya di `/sitemap.xml`. Format dasarnya sederhana:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://darijauh.id/artikel-pertama/</loc>
    <lastmod>2026-12-01</lastmod>
  </url>
</urlset>
```

Untuk WordPress, Anda biasanya tidak perlu menulis file ini tangan. Plugin SEO seperti Yoast SEO atau Rank Math membuat sitemap otomatis. Yang penting: **pastikan hanya ada satu sumber sitemap utama**. Kalau Yoast aktif dan Rank Math juga aktif, bisa ada dua sitemap dengan isi berbeda.

Cek cepat dari terminal:

```bash
curl -I https://darijauh.id/sitemap.xml
curl -s https://darijauh.id/sitemap.xml | head -30
```

Respons yang sehat adalah `HTTP/2 200` (atau `200`) dengan isi XML, bukan halaman HTML 404 yang disamarkan sebagai 200. Kasus “soft 404” ini sering terjadi di konfigurasi Nginx yang salah.

**Gambar 1 — Struktur sitemap XML sederhana (alt text)**

## Pilih tipe properti: Domain atau URL Prefix

Di Google Search Console, ada dua tipe properti:

| Tipe | Cakupan | Cara verifikasi |
|---|---|---|
| **Domain** | Semua protokol dan subdomain (`http`, `https`, `www`, `m`, dll.) | DNS TXT record |
| **URL prefix** | Hanya URL yang persis sama, termasuk protokol dan prefix | File HTML, tag HTML, Google Analytics, Tag Manager, atau DNS |

Kalau Anda punya akses DNS, saya sarankan **Domain property**. Satu properti mencakup `https://darijauh.id`, `https://www.darijauh.id`, dan subdomain lain. Anda tidak perlu mendaftarkan variasi satu per satu.

URL prefix berguna kalau Anda tidak pegang DNS — misalnya blog di platform yang hanya memberi akses upload file. Tapi cakupannya sempit; lupa mendaftarkan versi `www` atau `http` bisa bikin data terpecah.

## Verifikasi Domain lewat DNS TXT

Ini langkah yang paling bersih untuk properti Domain. Urutannya:

1. Buka Search Console, klik **Add property**.
2. Pilih **Domain**, masukkan `darijauh.id` (tanpa `https://`).
3. Google akan menampilkan record TXT, bentuknya seperti `google-site-verification=...`.
4. Tambahkan record itu di DNS zone domain Anda.
5. Tunggu propagasi DNS, lalu klik **Verify**.

Di DNS provider, record-nya biasanya terlihat seperti ini:

```text
Host/Name : @  (atau kosong, tergantung provider)
Type      : TXT
Value     : google-site-verification=ISI_DARI_GOOGLE
TTL       : 3600 (atau default)
```

Kalau Anda mengelola DNS sendiri, cek propagasi dari terminal:

```bash
dig +short TXT darijauh.id | grep google-site-verification
```

Kalau perintah di atas belum menampilkan token, jangan klik Verify berulang kali dalam hitungan detik. Tunggu sampai resolver publik melihat record-nya. Waktu propagasi bisa beberapa menit, kadang lebih lama, tergantung TTL dan provider DNS.

Untuk properti URL prefix, opsi verifikasi file HTML juga sederhana: unduh file verifikasi dari Google, upload ke root situs, lalu pastikan bisa dibuka di browser. Jangan hapus file itu setelah verifikasi; beberapa panduan menyarankan membiarkannya tetap ada.

**Gambar 2 — Alur verifikasi Domain property di Search Console (alt text)**

## Submit sitemap

Setelah properti terverifikasi:

1. Buka menu **Sitemaps** di sidebar kiri.
2. Masukkan path sitemap, misalnya `sitemap_index.xml` atau `sitemap.xml`.
3. Klik **Submit**.

Status “Success” berarti Google berhasil membaca sitemap. Itu **bukan** berarti semua URL langsung terindeks. Indeksasi adalah proses terpisah: Google merayapi, mengevaluasi, lalu memutuskan apakah halaman layak masuk indeks.

Untuk memastikan sitemap juga mudah ditemukan crawler lain, tambahkan baris ini di `robots.txt`:

```text
User-agent: *
Allow: /

Sitemap: https://darijauh.id/sitemap_index.xml
```

Kalau Anda pakai WordPress dan plugin SEO, cek dulu apakah `robots.txt` virtual sudah ada. Jangan membuat dua aturan yang saling bertabrakan.

## Cek status indeks dengan cara yang benar

Dua tempat yang sering saya pakai di Search Console:

- **URL Inspection**: masukkan satu URL, lihat apakah “URL is on Google”. Di sini juga ada tombol “Request indexing” untuk URL individual. Gunakan secukupnya; ini bukan alat bulk indexing.
- **Pages (Indexing)**: lihat alasan halaman tidak terindeks, seperti “Crawled - currently not indexed”, “Discovered - currently not indexed”, atau “Blocked by robots.txt”.

Jangan panik kalau halaman baru belum masuk indeks dalam sehari. Yang bisa Anda kontrol: pastikan halaman bisa di-crawl, tidak diblokir `noindex`, ada di sitemap, dan isinya bukan salinan tipis dari halaman lain.

Yang tidak perlu Anda lakukan: mencari “Indexing API” untuk artikel blog biasa. Indexing API Google punya batasan penggunaan dan tidak ditujukan untuk konten blog umum.

**Gambar 3 — Tampilan status indeks di Search Console (alt text)**

## Masalah umum yang saya temui

**Sitemap terbaca tapi 0 halaman terindeks.** Biasanya konten terlalu tipis, situs baru, atau banyak URL kanonik yang menunjuk ke tempat lain. Perbaiki konten dulu, bukan submit ulang sitemap lima kali.

**Verifikasi DNS gagal.** Token salah salin, record ditaruh di host yang salah, atau ada spasi tambahan di akhir value. Cek pakai `dig` sebelum klik Verify.

**URL terindeks tapi judul/deskripsi di hasil pencarian aneh.** Google bisa menulis ulang snippet. Pastikan `<title>` dan meta description unik, tapi jangan anggap itu jaminan tampil persis sama.

**Sitemap berisi URL yang di-noindex.** Ini sinyal campur aduk. Sitemap seharusnya hanya berisi URL kanonik yang memang ingin diindeks.

## Kesimpulan

- Buat sitemap XML yang bersih, satu sumber utama, dan hanya berisi URL kanonik.
- Pilih properti **Domain** kalau Anda punya akses DNS; pakai verifikasi DNS TXT.
- Submit sitemap di Search Console, lalu pantau status di laporan **Pages** dan **URL Inspection**.
- Indeksasi butuh waktu dan kualitas konten; tidak ada tombol instan yang sah untuk artikel biasa.

Langkah berikutnya: setelah sitemap ter-submit, buka laporan Pages seminggu kemudian. Catat URL yang “Crawled - currently not indexed”, lalu perbaiki isi halaman itu sebelum menambah artikel baru. Kualitas halaman yang sudah ada sering lebih menentukan daripada jumlah URL yang Anda kirim.

---

### Eyecatch: Dashboard Google Search Console dengan sitemap ter-submit
Deskripsi ilustrasi dasbor Search Console menampilkan status sitemap Success dan daftar URL.

### Caption: Alur verifikasi domain dan submit sitemap
Deskripsi diagram langkah Add property, verifikasi DNS TXT, submit sitemap, dan cek Pages.
