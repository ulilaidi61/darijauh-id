# Cara Memindahkan Website dari Hosting Lama ke Baru Tanpa Downtime

> **Meta:** Kata kunci fokus: `migrasi website hosting tanpa downtime` | Kata kunci pendukung: `pindah hosting tanpa downtime`, `rsync migrasi website`, `dns propagation indonesia`, `downtime hosting` | Perkiraan panjang: ±1100 kata

## Pendahuluan

Hampir semua tutorial migrasi hosting menulis langkah yang sama: salin file, import database, ubah DNS, selesai. Langkah itu benar — tapi ada satu jeda antara "salin file" dan "ubah DNS" yang bisa memakan berjam-jam. Selama jeda itu, visitor Anda masih masuk ke server lama, sementara Anda diam-diam mengubah isi database di server baru. Hasilnya: form yang gagal terkirim, login yang memantul, atau worse, checkout yang hilang di tengah jalan.

Yang saya pelajari dari beberapa migrasi: downtime itu bukan soal seberapa cepat Anda menyalin file. Yang menentukan adalah seberapa cepat DNS berpindah, dan seberapa siap server baru sebelum switching terjadi.

Untungnya, untuk sebagian besar website WordPress atau statis, migrasi tanpa downtime realistis. Kuncinya: salin data dua kali, dan potong hanya saat data sudah identik.

**Gambar 1 — Diagram dua tahap: pra-sinkronisasi lalu potong (alt text)**

## Kenapa jeda DNS itu saddle unnoticed

Waktu propagasi DNS di Indonesia biasanya 15 menit sampai beberapa jam, tergantung TTL record dan apakah visitor Anda memakai resolver yang cache. Kalau TTL Anda 24 jam,fficient menjadi 24 jam.

Akibatnya, urutan yang salah begini:

1. Salin file ke server baru (1 jam)
2. Import database (10 menit)
3. Ubah DNS (tunggu 6–24 jam)
4. Selama 6–24 jam: database berubah di dua tempat, traffic masih ke server lama

Untuk blog yang hanya menampilkan artikel, dampaknya kecil. Untuk toko online atau situs dengan login, dampaknya nyata: user mengisi form, submit-nya masuk ke server lama dengan session yang sudah tidak sinkron dengan database baru.

## Strategi dua tahap

Solusinya: perlakukan migrasi sebagai proses dua tahap, bukan satu.

**Tahap 1 — pra-sinkronisasi.** Salin file dan database ke server baru **sebelum** switching DNS. Ini boleh memakan berjam-jam, tidak masalah, karena traffic belum berpindah. Yang penting file dan database di server baru sudah identik dengan server lama.

**Tahap 2 — sinkronisasi final dan potong.** Saat Anda siap switching: kunci writes di server lama, lakukan rsync terakhir (beda hanya beberapa menit), salin ulang database, ubah DNS. Selisih waktu yang "hilang" tinggal beberapa detik, bukan berjam-jam.

Untuk mengunci writes di WordPress, cara paling bersih adalah maintenance mode singkat:

```bash
# di server LAMA — aktifkan mode pemeliharaan
wp maintenance-mode activate
```

Dan matikan job yang menulis (cron, queue worker) agar tidak ada data baru masuk selama jendela potong.

## Menyalin file dengan rsync

Rsync jauh lebih baik daripada `cp` atau FTP karena hanya mengirim bagian yang berubah, dan bisa dipertahankan setelah cutover.

```bash
# dari server LAMA, jalankan ke server BARU
rsync -avz --delete \
  --exclude 'wp-content/cache/' \
  --exclude 'wp-content/uploads/.tmp/' \
  --exclude '.git/' \
  -e "ssh -p 22" \
  user@server-lama:/var/www/html/ \
  user@server-baru:/var/www/html/
```

Parameter `--delete` memastikan file yang sudah dihapus di server lama ikut hilang di server baru. Tapi hati-hati: `--delete` tanpa `--exclude` bisa menghapus hal yang tidak Anda maksud. Selalu dry-run dulu:

```bash
rsync -avzn --delete --itemize-changes \
  user@server-lama:/var/www/html/ user@server-baru:/var/www/html/
```

Di STB rumah saya, rsync 3.2.7 dipakai untuk hal yang persis seperti ini. Armbian OS 26.11.0 (base Ubuntu Noble 24.04), kernel `6.12.111-ophub`, RAM 1,8 GB — RAM sekecil itu justru memaksa disiplin: satu rsync pada satu waktu, bukan beberapa paralel yang devoured CPU.

## Menyalin database dengan aman

Untuk MySQL/MariaDB, dump-and-restore adalah cara yang paling bisa diprediksi. Yang penting: dump **konsisten**. Untuk InnoDB, tambahkan flag single-transaction supaya tabel tidak terkunci.

```bash
# dump dari server lama
mysqldump --single-transaction --quick --routines --triggers \
  -u admin -p nama_db | gzip > db.sql.gz

# salin ke server baru
scp db.sql.gz user@server-baru:/tmp/

# restore di server baru
gunzip -c /tmp/db.sql.gz | mysql -u admin -p nama_db
```

Jangan lupa adjust `wp-config.php` di server baru: `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, dan `WP_HOME`/`WP_SITEURL` sementara. Kalau `WP_HOME` masih menunjuk domain lama, WordPress akan mengarahkan visitor ke server lama – capitalism bentuk halus.

## Menit penentu: potong DNS

Inilah bagian yang paling sering bikin salah. Urutannya:

```bash
# 1. dari mesin Anda, catat IP lama dan baru
dig +short A contoh-id.co.id

# 2. di server baru, pastikan domain sudah Anda allow (Nginx)
sudo nginx -t && sudo systemctl reload nginx

# 3. simulasi: paksa resolusi ke IP baru
curl -H "Host: contoh-id.co.id" --resolve contoh-id.co.id:443:IP_BARU https://contoh-id.co.id/ -I
```

Baris `--resolve` itu kunci: Anda menguji server baru **sebelum** DNS berubah, dengan Host header yang benar. Kalau hasilnya benar dan cert SSL-nya sesuai, Anda siap switching.

Setelah itu baru ubah record A di panel domain. Kalau DNS Anda dikelola di Cloudflare, turunkan TTL ke 300 detik **minimal 24 jam sebelum** cutover, supaya cache yang sudah ada tidak menahan Anda.

## Verifikasi setelah switching

```bash
# cek apakah visitor sudah sampai server baru
dig +short contoh-id.co.id
curl -sI https://contoh-id.co.id/ | grep -i server

# cek database: apakah data terakhir masuk?
mysql -u admin -p -e "SELECT post_date FROM wp_posts ORDER BY post_date DESC LIMIT 5;" nama_db
```

Lalu naikkan TTL kembali ke nilai normal setelah 24 jam, dan pasang monitor uptime sederhana supaya Anda tahu kalau ada yang tidak beres sebelum user yang memberitahu.

**Gambar 2 — Urutan langkah cutover dari pra-sinkronisasi sampai verifikasi (alt text)**

## Kalau server lamanya shared hosting

Untuk cPanel, langkah rsync butuh shell. Kalau hosting lama Anda tidak punya SSH, alternatifnya:

```bash
# unduh arsip dari cPanel lewat browser, atau
wget --mirror --no-parent --convert-links \
  --adjust-extension --execute robots.txt \
  https://contoh-id.co.id/
```

Untuk database, pakai phpMyAdmin → Export → SQL, lalu import di server baru lewat phpMyAdmin atau command line. Tidak sebersih rsync, tapi untuk situs 500 MB-an masih realistis.

**Gambar 3 — Perbandingan jalur migrasi dari shared hosting cPanel dan dari VPS (alt text)**

## Kesimpulan

- Downtime ditentukan oleh jendela potong, bukan durasi salinan. Persempit jendela itu dengan pra-sinkronisasi.
- Gunakan `rsync --delete` dengan `--dry-run` dulu; `scp` dan `cp` hanya pilihan terakhir.
- Turunkan TTL DNS di H-24 jam, dan uji server baru dengan `curl --resolve` sebelum record A diubah.
- Kunci writes di server lama (maintenance mode) selama jendela potong supaya tidak ada data yang nyasar ke dua database.
- Simpan server lama tetap hidup 24–48 jam setelah switching sebagai jaring pengaman, baru matikan.

Kalau Anda butuh contoh otomatisasi cron untuk backup berkala selama masa transisi, saya bahas di artikel backup cron dan rsync di seri ini.

---

### Eyecatch: Diagram migrasi hosting dua tahap tanpa downtime
Deskripsi singkat gambar untuk FIELD.

### Caption: Urutan cutover DNS dari pra-sinkronisasi sampai verifikasi
Deskripsi singkat gambar untuk FIELD.

### Eyecatch: Perbandingan jalur migrasi dari cPanel dan dari VPS
Deskripsi singkat gambar untuk FIELD.