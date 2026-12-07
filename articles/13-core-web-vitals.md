# Core Web Vitals: Cara Diagnosa dan Perbaiki di Hosting Murah

> **Meta:** Kata kunci fokus: `core web vitals hosting murah` | Kata kunci pendukung: `lcp inp cls`, `pagespeed insights`, `search console core web vitals` | Perkiraan panjang: ±1000 kata

## Pendahuluan

Core Web Vitals jadi bahan pembicaraan yang tak pernah selesai kalau Anda hanya hafal definisinya. Situasi yang lebih nyata begini: blog Anda di hosting murah, skor Google jelek, dan Anda tidak tahu mana yang harus dibenahi lebih dulu. Padahal ketiga metrik ini punya arti teknis yang jelas, dan masing-masing menunjuk bagian berbeda dari alur pemuatan halaman Anda.

Yang perlu diluruskan sejak awal: Core Web Vitals dihitung Google dari **field data** (data visitors asli), bukan dari skor lab.Skor PageSpeed Insights di atas 90 pun tidak menjamin ranking. Yang menentukan adalah apakah visiting user sebenarnyaGsucor pada data field. Untuk blog yang baru naik, data field sering belum ada, jadi lab data adalah alat diagnosa Anda sampai 28 hari data terkumpul.

## Tiga metrik, definisi, dan ambangnya

| Metrik | Yang diukur | Ambang "baik" | Ambang "jelek" |
|---|---|---|---|
| **LCP** (Largest Contentful Paint) | Waktu sampai elemen besar paling besar (gambar/heading/hero) tampil | ≤ 2,5 detik | > 4,0 detik |
| **INP** (Interaction to Next Paint) | Respons visual terhadap klik atau input pengguna | ≤ 200 ms | > 500 ms |
| **CLS** (Cumulative Layout Shift) | Total pergeseran layout selama halaman dimuat | ≤ 0,1 | > 0,25 |

Tiga angka ini adalah ambang yang dipakai Google sebagai acuan resmi (dokumentasi web.dev). Angka 75 persentil(field data) yang dipakai dalam laporan Search Console.

Perhatikan satu hal: **INP** menggantikan FID (First Input Delay) pada Maret 2024. Kalau Anda masih pursue FID,target Anda sudah usang. Di hosting murah dengan PHP lambat, INP justru metrik yang paling sering gagal, karena klik pertama memicu eksekusi PHP yang berat.

**Gambar 1 — Visual tiga metrik Core Web Vitals (alt text)**
Tiga panel: timeline LCP menunjukkan titik catat elemen besar, diagram INP menunjukkan jeda sebelum frame baru, dan diagram CLS menunjukkan pergeseran elemen yang bergeser.

## Mengukur dengan alat yang nyata

**1. PageSpeed Insights (lab).** Alamatnya `pagespeed.web.dev`, analisis URL. Bagian "Core Web Vitals Assessment" memberi LCP, INP, CLS dari lab run. Thickness ookomorph.

**2. Search Console → Core Web Vitals report.** Ini sumber kebenaran. Menu Performance, lalu filter "Web Vitals". Di sini Anda melihat data field 28 hari terakhir: jumlah URL yang "Poor", "Need Improvement", atau "Good", dikelompokkan per grup URL. Di sinilah angka 75 persentil dihitung.

**3. CrUX + field data per halaman.** Buka tab "Chrome UX Report" di PageSpeed Insights atau pasang library `web-vitals` di WordPress untuk mengirim data `{ id, metric, value }` ke backend analytics Anda sendiri. Ini memberi angka per URL, bukan per grup.

**4. DevTools Lighthouse, untuk @$jika diagnosa.** Tab Performance memberi breakdown: **TTFB**, **Largest Contentful Paint element**, **Layout Shift culprits**, dan **long tasks**. Di sinilah Anda biasanya menemukan penyebabnya.

## Diagnosis per metrik, dengan penyebab yang nyata

**LCP lambat di hosting murah** biasanya karena tiga hal: TTFB tinggi (PHP handler antre, karena shared hosting membatasi jumlah proses PHP), gambar hero besar yang tidak dikompresi, atau font web yang memblokir render. Solusinya: cache page, WebP, dan `preload` untuk gambar LCP.

Untuk TTFB, ukur dulu:

```bash
curl -o /dev/null -s -w "TTFB %{time_starttransfer}s | total %{time_total}s\n" https://domainanda.id/
```

Di shared hosting Indonesia, angka 0,6–1,2 detik masih sering muncul pada paket termurah. Itu sudah menghabiskan sebagian besar anggaran LCP 2,5 detik sebelum gambar selesai diunduh.

**INP jelek** hampir selalu caused oleh main thread yang sibuk: JavaScript besar, atau handler klik yang memanggil AJAX berat. Di WordPress,INI bisa datang dari admin bar, plugin live-search, atau lazy-load yang salah. Mitigasinya: `defer`/`async` pada script non-kritis, atau plugin Perfmatters/WP Rocket dengan fitur delay JavaScript.

**CLS tinggi** datang dari gambar tanpa dimensi eksplisit, banner Adsense yang disisipkan tanpa placeholder, atau web font yang fallback-nya beda ukuran. Perbaikannya: selalu set `width` dan `height` pada tag `<img>`, pakai `aspect-ratio` di CSS, dan reserve ruang untuk slot iklan.

**Gambar 2 — Tampilan breakdown Lighthouse (alt text)**
Panel Performance DevTools dengan bar Timing: Queueing, Stalled, DNS, Initial Connection, SSL, TTFB, lalu rentang FCP, LCP, TBT, dan CLS.

## Prioritas perbaikan di hosting murah

Urutannya tidak boleh diacak:

1. TTFB dan cache page. Kalau server lambat, semua metrik lain ikut jelek.
2. Gambar LCP: format WebP, dimensi eksplisit, dan `fetchpriority="high"`.
3. Script pihak ketiga: hapus atau tunda yang tidak dipakai.
4. Font: minimal 1–2 family, `font-display: swap`.
5. CLS: reserve space untuk iklan.

Plugin yang relevan di WordPress: **LiteSpeed Cache** atau **WP Super Cache** untuk page cache, **Perfmatters** atau **WP Rocket** untuk delay JS dan optimasi font, **ShortPixel** atau **Smush** untuk WebP, dan **WP Super Cache** untuk hal yang bersifat statis saja.

## Batas nyata: apa yang tidak bisa diperbaiki di hosting murah

Beberapa masalah tidak bisa diselesaikan di shared hosting: tidak ada Edge/CDN bawaan, tidak ada HTTP/3 yang dikontrol, PHP worker terbatas, dan tidak bisa mengunci resource CPU. Untuk hal yang butuh kontrol penuh, Anda butuh VPS, CDN, dan cache object.

Kalau Anda punya server rumah, satu opsi hybrid: taruh aset statis di CDN dan biarkan WordPress di hosting shared. Ini mengurangi beban origin tanpa perlu pindah semua.

## Kesimpulan

- Ingat ambangnya: LCP ≤ 2,5s, INP ≤ 200ms, CLS ≤ 0,1 — dengan batas "baik" itu diukur pada 75 persentil field data.
- Diagnosa dengan PageSpeed Insights, breakdown Lighthouse, dan konfirmasi lewat Search Console → Web Vitals.
- Perbaiki berurutan: TTFB dan cache dulu, baru gambar, JS, font, lalu CLS.
- Hosting shared limiting, tapi cache page + WebP + penundaan JS biasanya cukupkoa sebagian besar masalah.
- Kalau sudah rapi dan masih lambat di field data, pindahkan ke VPS + CDN.

Langkah berikutnya: jalankan PageSpeed Insights pada satu URL andalan Anda, catat LCP element yang ditunjuk Lighthouse, dan perbaiki gambar itu dulu. Satu gambar hero yang diperbaiki kadang lebih berpengaruh daripada optimizer yang Anda beli.

---

**Gambar 3 — Laporan Web Vitals di Google Search Console (alt text)**
Tampilan grafik Core Web Vitals report Search Console dengan kelompok URL berlabel Poor, Need Improvement, dan Good beserta waktunya.

### Eyecatch: Core Web Vitals hosting murah
Deskripsi visual: tiga angka LCP, INP, CLS di atas dashboard hosting cPanel dengan tanda centang hijau.

### Caption: Breakdown Lighthouse
Deskripsi visual: panel Performance Chrome DevTools menampilkan timeline Fully Loaded dengan FCP, LCP, TBT, dan CLS.
