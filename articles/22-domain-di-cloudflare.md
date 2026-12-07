# Mengelola Domain .id di Cloudflare: DNS, Proxy, dan Bot Policy

> **Meta:** Kata kunci fokus: `domain di cloudflare` | Kata kunci pendukung: `dns cloudflare`, `proxy cloudflare oranye`, `bot fight mode`, `domain .id`, `nameserver cloudflare` | Perkiraan panjang: ±950 kata

**Gambar 1 — Dashboard Cloudflare menampilkan zona domain aktif (alt text)**

## Pendahuluan

Beli domain itu bagian mudahnya. Bagian yang sering membuat orang bingung justru setelahnya: kenapa situs belum bisa dibuka, kenapa email tidak masuk, dan kenapa setelah pindah server halaman yang tampil masih yang lama.

Saya pernah mengalaminya sendiri. Domain `.id` pertama saya saya arahkan ke server, tunggu berjam-jam, dan halaman masih error. Ternyata masalahnya bukan di server, tapi di record DNS yang saya isi salah tipe. Karena itu saya memindahkan pengelolaan DNS ke Cloudflare, dan sejak itu pindah-pindah server hanya soal mengubah satu record.

Artikel ini menulis cara saya mengelola domain `.id` di Cloudflare untuk blog yang di-host di STB rumah. Fokusnya tiga: DNS, proxy, dan kebijakan bot.

## Menghubungkan domain ke Cloudflare

Domain `.id` dikelola registar lokal seperti Pandi sebagai pengelola utama, dan biasanya Anda membeli lewat reseller lokal. Di sana Anda akan menemukan kolom **Nameserver**. Cloudflare memberi dua nama nameserver saat Anda menambahkan situs, misalnya `xxx.ns.cloudflare.com` dan `yyy.ns.cloudflare.com`.

Isi dua nameserver itu di panel registrar, ganti nameserver bawaan registrar. Setelah itu yang mengelola record DNS Anda adalah Cloudflare, bukan panel registrar. Perubahan nameserver tidak instan; propagasi bisa beberapa menit sampai beberapa jam. Cloudflare akan mengirim email saat zona aktif.

Satu hal yang perlu diperhatikan: mengubah nameserver **tidak** memindahkan domain itu sendiri. Kepemilikan domain tetap di registrar tempat Anda membeli. Yang pindah hanya otoritas DNS. Kalau nanti domainnya mau diperpanjang, tetap bayar ke registrar asal.

## Membaca tipe record yang dipakai

Empat tipe record yang paling sering saya sentuh:

- **A** mengarahkan hostname ke alamat IPv4. Misal `darijauh.id` ke `192.168.1.100` hanya bila itu IP publik; kalau STB di belakang NAT, ini tidak dipakai langsung.
- **AAAA** sama seperti A tapi untuk IPv6. Saya memakai ini untuk alamat `fd7a:115c:a1e0::3a32:373f` milik Tailscale saat ingin mengakses STB dari jaringan pribadi saja.
- **CNAME** mengarahkan hostname ke hostname lain. Tunnel Cloudflare membuat CNAME ini otomatis, menunjuk ke `...cfargotunnel.com`.
- **MX** mengatur ke mana email domain dikirim.

CNAME tidak boleh dipakai di root domain (`darijauh.id`), hanya di subdomain. Untuk root, pakai A atau AAAA. Ini aturan DNS klasik yang masih berlaku.

**Gambar 2 — Tabel DNS records di Cloudflare dengan kolom tipe, nama, dan konten (alt text)**

## Awan oranye: proxy atau DNS-only

Setiap record di Cloudflare punya ikon awan. Oranye berarti **proxied**, abu-abu berarti **DNS only**. Ini pilihan yang sering disalahpahami.

Saat oranye, lalu lintas masuk lewat Cloudflare. Alamat IP asli server Anda tersembunyi, dan fitur cache, SSL, serta perlindungan DDoS aktif. Ini yang saya pakai untuk blog publik.

Saat abu-abu, Cloudflare hanya menjawab pertanyaan DNS lalu langsung menunjukkan IP asli server. Tidak ada cache, tidak ada perlindungan. Ini berguna untuk hal-hal tertentu, misalnya record yang dipakai koneksi langsung atau layanan yang tidak kompatibel dengan proxy.

Kapan saya memakai abu-abu? Untuk subdomain yang dipakai alat internal, dan untuk record yang butuh port non-standar. Cloudflare proxy hanya menerima port tertentu seperti 80, 443, dan beberapa port lain. Kalau aplikasi Anda jalan di port 3000 dan Anda tidak mau memasang reverse proxy, lebih mudah set DNS-only.

Kalau Anda mengubah record untuk memindahkan server, ingat ini: perubahan record DNS berlaku cepat, tapi cache Cloudflare bisa membuat halaman lama masih tampil. Solusinya bukan mengubah DNS lagi, tapi membersihkan cache. Buka **Caching**, lalu **Purge Everything**.

## SSL mode: kenapa muncul error redirect

Ini jebakan klasik. Setelah proxy oranye aktif dan situs Anda jalan, kadang muncul loop redirect atau error 526. Penyebabnya biasanya SSL mode di Cloudflare tidak cocok dengan server asal.

Cloudflare menyediakan beberapa mode. **Flexible** membuat Cloudflare mengakses server asal lewat HTTP biasa. **Full** mengakses lewat HTTPS tanpa memvalidasi sertifikat asal. **Full (strict)** mengakses lewat HTTPS dan memvalidasi sertifikat valid.

Untuk blog dari STB saya lewat tunnel, mode ini tidak terlalu jadi masalah karena `cloudflared` yang menangani sisi asal. Tapi kalau Anda memakai server VPS biasa dengan Nginx, saya sarankan **Full (strict)** dan pasang sertifikat valid di Nginx. Jangan biarkan **Flexible**, karena Cloudflare mengakses asal lewat HTTP dan bisa memicu redirect tak berujung kalau Nginx Anda memaksa HTTPS.

## Kebijakan bot dan pembatasan

Setelah proxy aktif, Cloudflare mulai menyaring trafik. Ini bagian yang paling terasa manfaatnya untuk server rumah ber-RAM kecil seperti STB saya.

Fitur yang saya nyalakan:

- **Bot Fight Mode** di bagian keamanan. Ini otomatis menantang permintaan yang terdeteksi sebagai bot jahat. Gratis, tanpa konfigurasi rumit.
- **Security Level** saya set Medium. Terlalu tinggi membuat pengunjung asli sering kena tantangan.
- **Always Use HTTPS** supaya semua permintaan HTTP diarahkan ke HTTPS.

Hati-hati dengan satu hal. Kalau Anda menjalankan bot Telegram atau layanan yang diakses lewat webhook, fitur keamanan yang terlalu agresif bisa memblokir permintaan sah dari server Telegram. Untuk kasus itu, saya membuat aturan khusus di **WAF** yang memberi pengecualian pada path webhook, atau memakai subdomain terpisah dengan proxy dimatikan.

**Gambar 3 — Panel WAF dan Bot Fight Mode yang diaktifkan untuk zona domain (alt text)**

## Hal kecil yang sering terlupakan

Setelah domain aktif di Cloudflare, ada dua hal yang sering luput.

Pertama, **email tidak jalan setelah pindah nameserver**. Karena MX record ikut diatur Cloudflare sekarang. Kalau sebelumnya Anda memakai layanan email dari registrar, salin dulu MX dan SPF record sebelum mengganti nameserver. Kalau lupa, email masuk akan berhenti sampai record MX dikembalikan.

Kedua, **DNS over HTTPS** untuk perangkat sendiri. Cloudflare menyediakan `1.1.1.1` yang bisa dipakai sebagai DNS resolver. Di STB saya, resolver di NetworkManager mengarah ke `8.8.8.8` dan `1.1.1.1`, jadi query DNS STB tidak bergantung pada DNS bawaan router.

## Kesimpulan

- Mengelola domain `.id` di Cloudflare dimulai dari mengganti nameserver di registrar, bukan memindahkan domain.
- Kenali empat record inti: A dan AAAA untuk IP, CNAME untuk hostname lain, MX untuk email. CNAME tidak bisa dipakai di root domain.
- Awan oranye mengaktifkan proxy dan perlindungan, abu-abu melewatkan IP asli. Pilih sesuai kebutuhan port dan jenis layanan.
- Set SSL mode ke Full (strict) bila server asal punya sertifikat valid, untuk menghindari loop redirect.
- Nyalakan Bot Fight Mode, tapi buat pengecualian untuk webhook bot supaya tidak terblokir.

Langkah berikutnya: kalau domain sudah aktif dan DNS benar, publikasikan blog dari STB memakai Cloudflare Tunnel seperti di artikel sebelumnya di seri ini.