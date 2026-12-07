# Cara Setup Email Profesional @domain (Panduan Praktis)

> **Meta:** Kata kunci fokus: `setup email profesional domain` | Kata kunci pendukung: `email domain sendiri`, `SPF DKIM DMARC`, `email hosting cpanel`, `google workspace indonesia` | Perkiraan panjang: ±1.050 kata

## Pendahuluan

Ada momen ketika blog Anda mulai serius: pembaca menulis email, mau bertransaksi dengan Anda, atau pengiklan lokal menghubungi lewat kontak resmi. Di titik itu alamat `namablog@gmail.com` jadi masalah. Bukan cuma soal kredibilitas, tapi juga batasan operasional: akun Gmail gratis punya kuota pengiriman harian, jadi kirim email massal bukan skenario yang aman.

Solusinya email di domain sendiri. Tapi "setup email profesional" bukan sekadar bikin `nama@domainanda.com` di cPanel. Kalau Anda hanya membuat mailbox tanpa SPF, DKIM, dan DMARC, email Anda akan masuk folder spam penerima — dan Anda akan punya masalah yang lebih besar daripada yang semula.

Di bawah ini saya jalankan urutannya dari domain sampai email benar-benar masuk inbox Gmail.

## PILIHAN: HOSTING EMAIL, GOOGLE WORKSPACE, ATAU ZOHO

Tiga jalur realistis di Indonesia:

| Opsi | Struktur | Catatan biaya |
|---|---|---|
| **Email hosting di cPanel** | Email server milik hosting | Umumnya sudah termasuk paket shared hosting |
| **Google Workspace Business** | Server email Google, domain Anda | Dihitung per pengguna per bulan |
| **Zoho Mail / Titan Mail** | Server pihak ketiga | Ada paket gratis dengan batas pengguna |

Google Workspace di Indonesia ditagih dalam dolar AS pada halaman resmi, dan harga bisa berubah mengikuti paket, masa komitmen, serta pajak. Jangan andalkan angka yang beredar di artikel lama; cek langsung halaman harga resmi Google Workspace sebelum memutuskan.

Untuk satu orang yang baru mulai, email hosting bawaan shared hosting sering sudah cukup. Kalau nanti butuh Kalender, Drive, dan beberapa pengguna, baru pindah ke Workspace.

Satu aturan penting kalau memilih hosting email cPanel: **jangan campur dengan layanan lain.** Kalau Workspace yang menangani email, record MX dan SPF harus milik Google, bukan cPanel. Dua MX yang bentrok adalah penyebab klasik "email hilang".

**Gambar 1 — Perbandingan tiga jalur setup email domain (alt text)**

## LANGKAH 1: BUAT MAILBOX DI CPANEL

Di panel cPanel, buka **Email Accounts → Email Accounts**. Buat dua mailbox:

- `nama@domainanda.com` — alamat utama yang tampil di situs
- `dmarc@domainanda.com` — tempat laporan agregat DMARC masuk

Buat juga alias `redaksi@` dan `halo@` yang mengarah ke mailbox utama, kalau perlu. Format "nama (alamat)" di kolom email account.

Alamat `dmarc@` bukan alamat penerima umum, tapi file laporan DMARC memang dikirim ke alamat yang Anda tulis di tag `rua`, jadi mailbox ini sebaiknya benar-benar ada dan tidak di-forward ke mana-mana yang tidak sengaja.

## LANGKAH 2: RECORD DNS

Buka **Email Deliverability** di cPanel (di hosting cPanel modern, menu ini menggantikan "Email Auth"). Di situ Anda akan melihat status SPF, DKIM, DMARC, dan PTR untuk domain Anda.

Kalau DNS domain Anda dikelola di tempat lain (misalnya Cloudflare atau registrar terpisah), cPanel hanya menampilkan sugesti — Anda harus paste record itu sendiri di DNS provider yang sebenarnya memegang zone.

**Gambar 2 — Contoh susunan record MX, SPF, DKIM, dan DMARC di panel DNS (alt text)**

Tiga record yang wajib ada:

```
# SPF — hanya boleh SATU record ini untuk domain
# Ganti nilai include: dengan nilai yang diberikan panel hosting Anda
v=spf1 include:_spf.provider-anda.example ~all

# DKIM — selector dan nilainya disalin apa adanya dari cPanel/Email Deliverability
<selector>._domainkey  →  TXT  →  v=DKIM1; k=rsa; p=<kunci_publik>

# DMARC
_dmarc  →  TXT  →  v=DMARC1; p=none; rua=mailto:dmarc@domainanda.com
```

Tiga hal yang sering salah:

1. **SPF hanya boleh satu.** Kalau Anda pernah kirim lewat layanan lain, tambahkan `include:` di record yang sama. Dua record SPF membuat validasi gagal.
2. **DMARC butuh SPF dan DKIM valid dulu.** Kalau salah satu belum jalan, DMARC tidak aktif.
3. **PTR (reverse DNS) sering terlupakan.** Server email yang tidak punya PTR akan sering ditandai spam, dan banyak ISP memblokir langsung. Di shared hosting, PTR biasanya diatur oleh provider; kalau Anda di VPS sendiri, PTR harus dibuat manual.

Record DNS ini bisa dicek dari terminal Linux, misalnya di STB Armbian saya:

```bash
# Cek record MX, SPF, DMARC dari sisi server
dig +short MX domainanda.com
dig +short TXT domainanda.com | grep spf
dig +short TXT _dmarc.domainanda.com
dig +short -x <IP_SERVER_EMAIL>
```

Kalau `dig +short MX` kosong, mail untuk domain Anda tidak punya tujuan.

**Gambar 3 — Alur verifikasi email di Gmail: header Authentication-Results (alt text)**

## LANGKAH 3: KIRIM UJI DAN BACA HEADER

Buat email uji dari WordPress atau mail client, kirim ke Gmail, lalu minta pemilik alamat lain untuk mengecek header. Di Gmail, buka email → ikon tiga titik → **Show original** → lihat baris `Authentication-Results`.

Yang ingin Anda lihat:

```
spf=pass smtp.mailfrom=domainanda.com
dkim=pass header.d=domainanda.com
dmarc=pass header.from=domainanda.com
```

Kalau `spf=softfail`, biasanya domain masih punya `include:` yang tidak ter-resolve atau record SPF-nya tidak persis sama dengan yang di cPanel. Kalau `dkim=none`, key DKIM belum ter-publish atau selector-nya salah ketik di DNS.

Alternatif yang lebih cepat tanpa kirim ke orang lain: pakai mail-tester.com, tempel email yang baru dikirim, lalu baca skor. Skor 9 ke atas dengan ketiga baris hijau adalah target wajar.

## LANGKAH 4: WP MAIL SMTP

Untuk WordPress, `wp_mail()` bawaan sering masuk spam karena server hosting tidak punya reputasi. Plugin **WP Mail SMTP** mengirim lewat SMTP dengan autentikasi, dan mengarang header From agar cocok dengan domain.

Isi yang saya pakai:

- **Mailer:** PHPMailer atau SMTP lain sesuai host
- **SMTP Host:** `mail.domainanda.com`, port **587** (TLS) atau **465** (SSL)
- **Encryption:** TLS
- **Username/Password:** user mailbox cPanel
- **From Email:** harus sama persis dengan username mailbox

Kalau From Email berbeda dari username, Gmail sering menolak dengan pesan "The sender does not match the recipient".

## LANGKAH 5: PENTING UNTUK GOOGLE WORKSPACE

Kalau Anda memilih Workspace, langkahnya beda: verifikasi domain pakai TXT record, tambahkan user, lalu ganti MX record ke server Google sesuai panduan setup Workspace. Urutan yang salah bisa membuat email masuk ke server yang tidak lagi aktif.

Setelah email aktif, jangan lupa tambahkan batas keamanan: aktifkan **2-Step Verification**, buat **akun cadangan** (akun admin kedua tanpa akses email primer), dan catat recovery code di tempat aman. Banyak orang kehilangan akses domain karena satu-satunya admin terkunci.

## Kesimpulan

- Tentukan dulu siapa yangpegang email: hosting cPanel, Workspace, atau Zoho. Jangan mencampur.
- Buat mailbox `nama@` dan `dmarc@`, lalu isi SPF, DKIM, DMARC. Satu record SPF saja.
- Verifikasi lewat header email atau mail-tester, bukan asumsi.
- Untuk WordPress, pakai WP Mail SMTP dengan From Email yang sama dengan username.
- Aktifkan 2FA dan buat akun admin cadangan sebelum Anda butuhkannya.

Langkah berikutnya: pasang SPF/DKIM/DMARC sebelum Anda cari host baru, karena proses propagasi DNS bisa memakan waktu beberapa jam. Setelah itu, daftarkan domain di Google Search Console — panduannya ada di artikel sitemap di seri ini.

---

### Eyecatch: Email profesional domain di inbox Gmail
Deskripsi ilustrasi envelope digital berlabel domain yang masuk folder inbox smartphone.

### Caption: Tiga record DNS wajib agar email tidak masuk spam
Deskripsi diagram SPF, DKIM, dan DMARC menghubungkan server email ke DNS domain.
