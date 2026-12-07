# Cloudflare CDN & Cache untuk Blog: Konfigurasi yang Benar

> **Meta:** Kata kunci fokus: `cloudflare cdn cache blog` | Kata kunci pendukung: `cache rule cloudflare`, `purge cache cloudflare`, `browser cache ttl`, `edge cache blog statis`, `cache status hit` | Perkiraan panjang: ±950 kata

**Gambar 1 — Blog statis dimuat cepat dari cache edge Cloudflare (alt text)**

## Pendahuluan

Ada satu momen yang membuat saya yakin soal cache. Blog saya disajikan dari STB di rumah, di belakang koneksi rumahan. Logisnya pengunjung dari Jakarta akan merasakan jeda karena harus menembus ke rumah saya dulu. Tapi ketika saya cek header respons, sebagian besar halaman tampil dari edge Cloudflare, bukan dari STB.

Artinya beban ke STB turun drastis. Permintaan pertama dari suatu wilayah mendorong Cloudflare mengambil konten dari asal. Permintaan berikutnya dijawab dari edge terdekat pengunjung. STB saya tidak ikut repot untuk halaman yang sudah tersimpan.

Cache yang benar bisa mengubah blog lambat menjadi cepat tanpa mengganti server. Cache yang salah malah menampilkan halaman lama atau memaksa setiap pengunjung menembus ke asal, sehingga manfaat CDN hilang. Artikel ini menulis konfigurasi yang saya pakai untuk blog statis.

## Bagaimana cache Cloudflare bekerja

Ada dua lapis cache yang perlu dipahami, dan sering tertukar.

Pertama, **edge cache**. Ini cache di server Cloudflare. Ketika pengunjung meminta halaman, Cloudflare mengecek apakah sudah punya salinannya. Kalau ada dan masih segar, ia menjawab langsung tanpa menyentuh server asal. Header responsnya memuat `cf-cache-status: HIT`.

Kedua, **browser cache**. Ini cache di perangkat pengunjung. Kalau aktif, browser menyimpan aset seperti gambar dan CSS, lalu tidak memintanya ulang selama masa berlaku. Ini ditentukan header `Cache-Control`, khususnya nilai `max-age`.

Keduanya bisa berjalan bersama. Edge cache meringankan beban server asal dan mempercepat pengunjung baru. Browser cache meringankan kunjungan ulang pengunjung yang sama.

**Gambar 2 — Header respons memperlihatkan cf-cache-status HIT dari edge Cloudflare (alt text)**

## Memeriksa apakah halaman benar-benar ter-cache

Cara paling cepat memastikan cache bekerja adalah melihat header respons. Saya pakai `curl` dengan flag yang hanya menampilkan header:

```bash
curl -sI https://darijauh.id | grep -i "cf-cache-status\|cache-control"
```

Nilai `cf-cache-status` yang perlu Anda kenali:

- **HIT** berarti dijawab dari cache edge. Ini yang diinginkan.
- **MISS** berarti tidak ada di cache, jadi Cloudflare mengambil dari asal. Permintaan pertama biasanya MISS.
- **DYNAMIC** berarti Cloudflare menganggap halaman tidak bisa di-cache, sering karena ada `Cookie` atau `Set-Cookie` di respons.
- **BYPASS** berarti cache dilewati, biasanya karena ada aturan yang memaksa begitu.

Kalau halaman blog statis Anda terus menunjukkan `DYNAMIC`, itu tanda ada sesuatu yang mencegah caching. Penyebab paling umum adalah header cookie yang tidak perlu dikirim untuk halaman publik.

## Yang perlu diatur untuk blog statis

Blog statis itu kasus paling bersih untuk cache, karena halaman tidak berubah sampai saya build ulang. Jadi saya ingin semua halaman HTML dan aset ter-cache selama mungkin.

Yang saya pastikan:

- **Caching Level** di Cloudflare diset **Standard**. Mode ini menghormati header asal dan meng-cache sesuai `Cache-Control`.
- **Browser Cache TTL** saya set cukup panjang, misalnya 4 jam sampai 1 hari untuk HTML. Untuk CSS, JS, dan gambar yang jarang berubah, lebih panjang lagi lebih baik.
- **Always Online** aktif, supaya kalau STB di rumah mati atau internet putus, Cloudflare masih menyajikan salinan terakhir yang tersimpan. Ini keuntungan besar untuk server rumah yang tidak menjanjikan uptime.

Karena aset statis seperti gambar dan CSS jarang saya ubah, saya beri mereka masa cache panjang. Strategi umumnya begini: HTML boleh lebih pendek karena isinya sering diperbarui, aset beri masa panjang.

## Membersihkan cache saat konten berubah

Kelemahan cache adalah konten basi. Kalau saya baru menerbitkan artikel dan halaman `index.html` masih menunjukkan daftar lama, itu karena edge masih menyimpan versi sebelumnya.

Solusinya **Purge Cache**. Buka **Caching** lalu pilih **Purge Everything** untuk membersihkan seluruh cache zona. Cara ini paling cepat, tapi memaksa semua halaman diambil ulang dari asal untuk beberapa saat, sehingga beban ke STB sempat naik.

Alternatif yang lebih terarah adalah **Custom Purge**, membersihkan URL tertentu saja. Ini cocok kalau saya hanya menerbitkan satu artikel:

```text
https://darijauh.id/
https://darijauh.id/29-cloudflare-cdn-cache.html
```

Masukkan URL halaman utama dan halaman artikel baru. Cache untuk URL lain tetap hidup, jadi beban ke asal tidak melonjak.

Karena blog saya di-build ulang dari Markdown, kebiasaan saya adalah purge halaman utama dan halaman artikel yang baru diubah setelah setiap build. Kalau lupa, pengunjung akan melihat daftar artikel yang tidak mutakhir.

## Aturan cache untuk kontrol lebih halus

Untuk kontrol lebih rapi, Cloudflare punya **Cache Rules**. Di sini saya bisa menentukan perilaku cache berdasarkan pola URL.

Contoh aturan yang masuk akal untuk blog statis:

- Untuk path yang diakhiri `.html`, set cache ke **Eligible for cache** dan edge TTL panjang.
- Untuk aset di folder gambar, set edge TTL paling panjang, misalnya 1 bulan.
- Untuk path admin atau halaman yang butuh selalu segar, set ke **Bypass cache**.

Satu hal yang perlu saya tekankan: fitur dan tampilan panel Cloudflare berubah dari waktu ke waktu. Nama menu bisa sedikit berbeda tergantung versi dashboard yang Anda lihat. Tapi konsep edge cache, browser cache, dan purge itu tetap sama.

**Gambar 3 — Panel Caching Cloudflare dengan tombol Purge Everything dan Custom Purge (alt text)**

## Hubungannya dengan blog di STB rumah

Bagi saya, cache Cloudflare bukan sekadar percepatan. Ia bagian dari strategi menjalankan server rumah.

STB saya punya RAM 1,8 GB dan koneksi rumahan. Tanpa cache, setiap pengunjung menambah beban ke mesin dan ke bandwidth rumah. Dengan cache yang tepat, hanya permintaan pertama dari suatu wilayah yang benar-benar mencapai STB. Sisanya dijawab edge.

Selain itu ada lapisan keamanan. Karena semua trafik lewat proxy Cloudflare, IP rumah tidak terekspos, dan serangan volumetrik kecil terserap di edge sebelum menyentuh STB. Ini terasa sekali kalau dibandingkan dengan memaparkan server rumah langsung ke internet.

## Kesimpulan

- Cache Cloudflare punya dua lapis: edge cache untuk meringankan asal, dan browser cache untuk mempercepat kunjungan ulang.
- Cek keberhasilan cache lewat header `cf-cache-status`. Nilai `DYNAMIC` pada blog statis berarti ada yang mencegah caching.
- Untuk blog statis, set Caching Level Standard, beri browser TTL panjang pada aset, dan aktifkan Always Online sebagai jaring pengaman server rumah.
- Setelah build atau terbit artikel baru, bersihkan cache. Gunakan Custom Purge untuk URL tertentu agar beban asal tidak melonjak.
- Cache Rules berguna memisahkan TTL untuk HTML, gambar, dan path yang harus selalu segar.

Langkah berikutnya: setelah cache berjalan stabil, fokuslah ke sisi konten dan pendapatan. Artikel berikutnya di seri ini membahas roadmap monetisasi blog dalam enam bulan.
