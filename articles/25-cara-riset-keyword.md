# Cara Riset Keyword Gratis untuk Blog Indonesia (Tool dan Workflow)

> **Meta:** Kata kunci fokus: `riset keyword gratis` | Kata kunci pendukung: `cara riset keyword`, `google keyword planner gratis`, `riset keyword blog indonesia`, `keyword research tanpa tools bayar` | Perkiraan panjang: ±1.100 kata

## Pendahuluan

Kesalahan yang paling sering saya lakukan di awal menulis blog: memilih topik dulu, baru berpikir "ini cari keyword apa ya". Hasilnya konsisten. Artikel ditulis dengan susah payah, dibaca 40 orang dalam setahun, dan 30 di antaranya saya sendiri membuka ulang untuk cek typo.

Riset keyword bukan soal tools mahal. Soal urutan. Kalau urutannya benar, alat gratis saja sudah cukup menemukan topik yang benar-benar dicari orang Indonesia. Artikel ini menulis ulang workflow yang saya pakai untuk blog teknis di `darijauh.id`, semuanya pakai alat yang tidak bayar.

Satu hal yang perlu jujur dari awal: alat gratis tidak memberi angka volume pencarian yang presisi. Yang diberi adalah arah: topik mana yang punya permintaan, mana yang kosong, mana yang tidak layak diperjuangkan. Untuk keputusan "tulis atau tidak", arah sudah cukup.

## Alat gratis yang benar-benar terpakai

Ada banyak nama tools riset keyword di luar sana, tapi yang saya pakai rutin hanya empat:

| Alat | Yang didapat | Batasannya |
|---|---|---|
| Google Search sendiri | Ide keyword, "orang juga mencari", People Also Ask | Tidak ada angka volume |
| Google Search Console | Keyword yang sudah membawa klik ke situs Anda | Hanya untuk situs yang sudah ada |
| Google Keyword Planner | Rentang volume bulanan, ide turunan | Perlu akun Google Ads, angkanya rentang lebar |
| Google Trends | Musiman, perbandingan, minat wilayah | Tidak ada keyword panjang, hanya relatif |

Tools berbayar seperti Ahrefs atau Semrush memang lebih praktis, tapi untuk blog Indonesia yang baru mulai, biaya bulanan untuk tools riset sering melebihi penghasilan blog itu sendiri. Mulai dari yang gratis dulu.

**Gambar 1 — Empat alat riset keyword gratis yang dipakai berurutan (alt text)**

## Langkah 1: mulai dari seed keyword lokal

Seed keyword adalah kata awal yang menggambarkan topik blog Anda. Kuncinya: pakai bahasa yang orang Indonesia benar-benar ketik di Google, bukan istilah buku. Contoh nyata untuk blog hosting/VPS. Orang tidak mengetik "infrastruktur komputasi awan". Mereka mengetik:

- `vps murah`
- `hosting murah indonesia`
- `cara pasang ssl`
- `beda shared hosting dan vps`
- `domain my.id gratis`
- `cara buat bot telegram`
- `stb armbian server`

Cara menemukannya: ketik seed di Google, lalu gulir ke bagian "Pencarian terkait". Itu keyword yang datanya datang langsung dari perilaku pencari Indonesia. Catat semua yang relevan ke satu file teks. Lima sampai sepuluh seed sudah menghasilkan 50 sampai 100 keyword mentah.

Trik yang jarang dipakai: ketik seed lalu tekan spasi dan lihat dropdown saran Google. Lalu coba awali dengan huruf a, b, c satu per satu. Ini memunculkan keyword long-tail yang tidak muncul kalau Anda cuma melihat halaman utama.

## Langkah 2: cek niat pencari di hasil Google

Angka volume tanpa niat pencari itu menyesatkan. Keyword `hosting terbaik` volumenya besar, tapi niatnya belum tentu beli. Keyword `beli vps kvm murah` volumenya kecil, tapi orang yang mengetiknya hampir pasti siap bayar.

Cara mengeceknya: ketik keyword di Google, lihat siapa yang muncul di halaman satu.

- Kalau yang muncul semua artikel "10 rekomendasi terbaik" dengan link affiliate, itu keyword komersial.
- Kalau yang muncul forum, dokumentasi, dan tutorial, itu keyword informasional.
- Kalau yang muncul halaman produk dan harga, itu keyword transaksional.

Sesuaikan artikel dengan niat. Jangan menulis tutorial panjang untuk keyword yang pencarinya mau melihat harga.

**Gambar 2 — Analisis halaman satu Google untuk menentukan niat pencari (alt text)**

## Langkah 3: ukur seberapa sulit bersaing

Tanpa tools berbayar, cara paling jujur mengukur kesulitan adalah melihat sendiri kualitas halaman satu. Tiga pertanyaan yang saya tanyakan:

**Pertama, apakah ada situs besar yang mendominasi?** Kalau halaman satu penuh dokumentasi resmi, Wikipedia, dan media besar, keyword itu mahal untuk blog baru. Bukan mustahil, tapi butuh waktu dan banyak backlink.

**Kedua, apakah ada forum atau halaman lemah yang menempati posisi bagus?** Ini sinyal paling bagus untuk pemula. Kalau Anda melihat thread forum dari 2019 yang tetap di peringkat tiga, itu artinya Google tidak menemukan halaman modern yang lebih baik. Tulis artikel yang lebih rapi, lebih terkini, dan lebih lengkap, Anda punya peluang.

**Ketiga, apakah judul yang ada benar-benar menjawab keyword?** Sering ada keyword panjang seperti "cara pasang tailscale di armbian" yang halaman satu-nya diisi artikel umum tentang VPN. Itu celah. Artikel yang persis menjawab keyword lebih spesifik akan menang di niche-nya.

Google Keyword Planner bisa dipakai untuk melengkapi. Setelah akun Google Ads dibuat dan mode "Tanpa kampanye" dipilih, masuk ke Penelusuran Kata Kunci, masukkan daftar seed, pilih lokasi dan bahasa Indonesia. Volume yang muncul adalah rentang, misalnya "1 ribu - 10 ribu", cukup untuk memilah mana yang layak prioritas.

## Langkah 4: pakai Search Console untuk keyword yang sudah punya jejak

Kalau blog Anda sudah terdaftar di Search Console dan sudah punya beberapa artikel, sumber keyword paling murah ada di sana. Buka Laporan Hasil Penelusuran, urutkan berdasarkan tayangan.

Perhatikan keyword yang **tayangnya banyak tapi kliknya sedikit**. Google sudah menampilkan halaman Anda untuk keyword itu, tapi judul atau cuplikannya belum cukup meyakinkan. Perbaiki judul dan paragraf pembuka, tanpa mengubah URL artikel. Saya pernah menaikkan klik hanya dengan mengubah judul supaya persis memuat frasa yang orang ketik.

Keyword yang sudah berperingkat di halaman dua (posisi 11 sampai 20) adalah target perbaikan paling efisien. Menambah satu subbagian atau memperjelas satu langkah bisa mendorongnya naik ke halaman satu.

## Langkah 5: cek musiman dengan Google Trends

Sebelum memutuskan, buka Google Trends, bandingkan dua sampai tiga keyword, filter Wilayah Indonesia, lihat periode 12 bulan.

Yang perlu dicari bukan cuma tinggi rendahnya minat, tapi bentuk kurvanya. Kalau kurvanya naik-turun teratur tiap tahun, itu keyword musiman. Bukan berarti buruk, tapi Anda harus tahu. Artikel tentang "hosting untuk toko online" melonjak menjelang Ramadhan dan akhir tahun. Artikel tentang "cara set IP statis" datang sepanjang tahun.

Trends juga menunjukkan minat per wilayah. Untuk topik seperti VPS atau hosting, minat terkonsentrasi di kota besar seperti Jakarta, Surabaya, dan Bandung. Ini membantu memutuskan apakah perlu menulis versi yang lebih teknis atau lebih ramah pemula.

**Gambar 3 — Kurva minat pencarian keyword di Google Trends wilayah Indonesia (alt text)**

## Kesalahan riset keyword pemula

Tiga yang paling sering saya lihat, termasuk dari pengalaman sendiri:

**Fokus ke angka besar.** Keyword bervolume puluhan ribu biasanya juga paling sulit. Untuk blog baru, keyword panjang dengan volume kecil tapi jelas jauh lebih produktif.

**Mengabaikan bahasa lokal.** Keyword "cloud hosting" dan "hosting cloud" dianggap sama oleh sebagian tools, tapi perilaku pencari Indonesia bisa berbeda. Cek dua-duanya.

**Riset lalu tidak menulis.** Riset keyword yang tidak berujung artikel sama saja dengan tidak riset. Satu keyword yang sudah terverifikasi layak lebih baik daripada 200 ide di spreadsheet.

## Kesimpulan

- Riset keyword gratis itu cukup untuk blog Indonesia yang baru mulai: Google Search, Search Console, Keyword Planner, dan Trends.
- Mulai dari seed keyword berbahasa lokal, kumpulkan dari Pencarian terkait dan dropdown saran Google.
- Cek niat pencari lewat halaman satu Google sebelum memutuskan jenis artikel.
- Ukur kesulitan dengan melihat kualitas halaman satu, bukan cuma angka volume.
- Manfaatkan Search Console untuk keyword yang sudah punya tayangan, terutama yang berperingkat di halaman dua.
- Cek musiman di Google Trends supaya tidak salah ekspektasi trafik.

Langkah berikutnya: buka Google Search Console blog Anda sekarang, urutkan keyword berdasarkan tayangan, dan tandai tiga keyword yang tayangnya di atas 500 tapi kliknya di bawah 20. Itu target perbaikan tercepat yang Anda punya. Perbaiki judul dan paragraf pembuka untuk ketiganya, tunggu dua sampai tiga minggu, lalu bandingkan kliknya. Setelah workflow ini terasa natural, baru mulai riset keyword untuk artikel baru.

---

### Eyecatch: Empat alat riset keyword gratis untuk blog Indonesia
Deskripsi ilustrasi empat ikon alat: hasil pencarian Google, dashboard Search Console, Keyword Planner, dan Google Trends.

### Caption: Analisis niat pencari dari halaman satu Google
Deskripsi tangkapan layar halaman hasil pencarian dengan anotasi tiga jenis niat: informasional, komersial, dan transaksional.

### Eyecatch: Keyword berpeluang di Search Console
Deskripsi tangkapan layar tabel laporan hasil penelusuran dengan kolom tayangan, klik, dan posisi rata-rata, plus penanda baris berpeluang.