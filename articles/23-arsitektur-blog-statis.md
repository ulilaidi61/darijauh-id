# Arsitektur Blog Statis dari Markdown: Build Script & Generator

> **Meta:** Kata kunci fokus: `blog statis generator markdown` | Kata kunci pendukung: `generator situs statis python`, `markdown ke html`, `build script blog`, `blog tanpa database` | Perkiraan panjang: ±950 kata

**Gambar 1 — Struktur folder blog statis di editor, artikel Markdown berjajar rapi (alt text)**

## Pendahuluan

Saya pernah menjalankan blog dengan WordPress di shared hosting. Nyaman di awal, tapi lama-lama muncul dua masalah yang membuat saya tidak betah. Pertama, setiap ada kerjaan kecil, saya harus buka dashboard, klik-klik, dan berdoa plugin tidak bentrok. Kedua, situs yang cukup sederhana ternyata menyedot resource terus-menerus karena PHP dan database dieksekusi untuk setiap pengunjung.

Sekarang blog saya jalan di STB rumah ber-RAM 1,8 GB dengan arsitektur yang jauh lebih murah di sisi sumber daya: blog statis. Tidak ada PHP, tidak ada MySQL. Yang ada hanya file Markdown, satu skrip Python, dan Nginx yang menyajikan HTML jadi.

Pendekatan ini cocok untuk blog yang isinya artikel, bukan aplikasi web interaktif. Kalau blog Anda butuh login pengguna, komentar realtime, atau keranjang belanja, static bukan pilihan tepat. Tapi kalau tujuannya menulis dan dibaca, static memberi banyak ruang bernapas.

## Bentuk arsitekturnya

Arsitektur static blog itu polos. Ada tiga lapis:

1. **Sumber** berupa folder `articles/` berisi file Markdown. Satu file satu artikel.
2. **Generator**, satu skrip Python yang membaca semua Markdown lalu menghasilkan HTML, `index.html`, `sitemap.xml`, dan `robots.txt`.
3. **Server web**, Nginx yang hanya melayani file hasil build dari folder `site/`.

Alurnya satu arah. Saya edit Markdown, jalankan build, Nginx langsung menyajikan hasil barunya. Tidak ada proses di sisi server saat pengunjung datang, karena yang dikirim hanya file HTML yang sudah jadi.

Ini sekaligus alasan blog statis hemat sumber daya. Beban menghasilkan halaman dipindah dari waktu kunjungan ke waktu build. Kalau ada 1.000 pengunjung dalam sejam, server tidak menghitung apa pun 1.000 kali; ia hanya mengirim file yang sama.

**Gambar 2 — Diagram alur build: folder Markdown masuk ke generator lalu keluar HTML di folder site (alt text)**

## Struktur folder yang saya pakai

Struktur sederhana tapi cukup disiplin:

```text
blog/
├── articles/        # sumber: satu file .md per artikel
├── site/            # hasil build, disajikan Nginx
├── build_site.py    # generator Markdown -> HTML
├── build.sh         # pemeriksaan sebelum build
└── qa_check.py      # penjaga kualitas artikel
```

Folder `articles/` punya konvensi penamaan `NN-slug.md`. Angka di depan memudahkan pengurutan. Generator membaca nama file untuk menentukan urutan dan slug URL.

Slug diambil dari nama file tanpa nomor dan tanpa ekstensi. Jadi `23-arsitektur-blog-statis.md` menghasilkan halaman `23-arsitektur-blog-statis.html`. Konsistensi nama file itu penting, karena mengubah nama file berarti mengubah URL. Kalau artikel sudah terindeks mesin pencari, mengubah slug akan memecah tautan lama.

## Generator: Markdown jadi HTML

Saya tidak memakai framework besar. Generator saya adalah satu file Python yang membaca Markdown subset dan mengubahnya jadi HTML. Kenapa subset? Karena kebutuhan blog saya terbatas: heading, paragraf, bold, italic, kode inline, blok kode, daftar, tabel, blockquote, dan garis horizontal.

Konversi dilakukan baris demi baris dengan pendekatan state. Ada penanda apakah sedang berada di dalam blok kode atau di dalam daftar. Kalau menemukan pembuka ``` maka status berubah menjadi "di dalam kode", dan semua baris berikutnya dikumpulkan sampai penutup ``` ditemukan. Isi blok kode di-escape agar tanda `<` dan `>` tidak ditafsirkan sebagai tag HTML.

Untuk teks di dalam paragraf, ada tiga pola yang diproses berurutan:

- `` `kode` `` menjadi tag `<code>`
- `**teks**` menjadi tag `<strong>`
- `*teks*` menjadi tag `<em>`

Urutan ini penting. Proses bold sebelum italic, dan keduanya setelah kode inline. Kalau urutannya terbalik, penanda `**` di dalam blok kode bisa ikut terkonversi dan merusak tampilan potongan perintah.

Setiap artikel hasil generator punya halaman HTML sendiri, plus satu `index.html` yang mengelompokkan artikel per klaster. Generator juga membuat `sitemap.xml` dan `robots.txt` otomatis supaya mesin pencari mudah menjelajah.

## Build script untuk pemeriksaan cepat

Sebelum build penuh, saya punya skrip `build.sh` yang mengecek tiga hal. Ini mencegah artikel yang belum selesai ikut terpublikasi:

```bash
echo "== Cek jumlah artikel =="
ls articles/*.md | wc -l

echo "== Hitung kata per artikel =="
for f in articles/*.md; do
  w=$(wc -w < "$f")
  printf "%-45s %5d kata\n" "$(basename "$f")" "$w"
done

echo "== Deteksi placeholder =="
grep -nE '\{\{[^}]+\}\}' articles/*.md || echo "  (bersih)"
```

Pemeriksaan dua kurung siku ganda ini kebiasaan yang saya ambil dari kebiasaan kerja nyata. Kalau ada artikel yang masih menyimpan catatan pengingat dengan format kurung siku ganda, dia tidak boleh lolos ke publikasi. Grep sederhana cukup untuk menangkapnya.

Setelah build selesai, folder `site/` berisi hasil siap saji. Untuk deploy, saya menjalankan `rsync` dari folder itu ke server. Karena blog saya dilayani dari STB rumah, rsync-nya cukup singkat antar folder lokal, atau ke server tujuan bila memakai mesin terpisah.

## Kenapa tidak pakai generator publik

Ada banyak generator matang seperti Hugo atau Jekyll. Saya tidak menyalahkan pilihan itu, dan untuk blog besar dengan ribuan halaman, Hugo jelas lebih cepat.

Tapi untuk kasus saya ada alasan menulis sendiri:

- Blog saya belasan artikel. Kecepatan build ribuan halaman belum jadi kebutuhan.
- Saya butuh kendali penuh atas HTML yang dihasilkan, termasuk struktur `index.html` per klaster yang formatnya agak spesifik.
- Satu file Python jauh lebih mudah saya baca ulang setahun kemudian daripada tema Jekyll yang penuh Liquid template.
- Tidak ada dependensi yang harus di-update. Python bawaan sudah cukup, saya hanya memakai modul standar seperti `pathlib`, `re`, dan `html`.

Trade-off-nya jelas: kalau suatu saat butuh fitur canggih seperti taksonomi kompleks, paginasi otomatis, atau gambar responsif, menulis sendiri mulai terasa mahal waktunya. Di titik itu baru masuk akal pindah ke generator publik.

**Gambar 3 — Terminal menampilkan hasil build blog statis dan daftar artikel yang berhasil dikonversi (alt text)**

## Alur kerja menulis sehari-hari

Bagian yang paling saya sukai dari arsitektur ini adalah kebiasaan menulisnya. Menulis artikel berarti membuat satu file Markdown baru di `articles/`, menulis di editor apa pun, lalu menjalankan build. Tidak ada dashboard, tidak ada koneksi database, tidak ada login.

File Markdown itu juga portabel. Kalau besok saya pindah dari STB ke VPS, cukup salin folder blog. Kalau suatu hari saya ingin pindah ke generator publik, Markdown yang sama tetap terbaca.

Sistem ini juga cocok dengan kontrol versi. Folder blog bisa saya taruh di Git, sehingga setiap perubahan artikel punya riwayat. Kalau ada edit yang menyesal, kembalikan ke versi sebelumnya.

## Kesimpulan

- Blog statis memindahkan beban dari waktu kunjungan ke waktu build, sehingga sangat hemat sumber daya server rumah kecil.
- Arsitekturnya tiga lapis: folder Markdown sebagai sumber, satu generator Python, dan Nginx penyaji file HTML.
- Generator sendiri cukup memakai modul standar Python dan menangani subset Markdown yang benar-benar dipakai blog.
- Build script sederhana untuk menghitung kata dan mendeteksi placeholder mencegah artikel setengah jadi lolos ke publikasi.
- Kelemahan utamanya muncul saat kebutuhan fitur bertambah kompleks; di titik itu pertimbangkan generator matang seperti Hugo.

Langkah berikutnya: setelah build berjalan, publikasikan hasilnya dari STB lewat Cloudflare Tunnel dan percepat pengirimannya memakai cache Cloudflare. Keduanya ada di seri ini.