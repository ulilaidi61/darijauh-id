# Server Rumah 24/7: Menghemat Listrik STB dan Menjaga Suhu

> **Meta:** Kata kunci fokus: `hemat listrik server rumah` | Kata kunci pendukung: `listrik stb armbian`, `biaya listrik server 24 jam`, `suhu stb armbian`, `server rumah hemat daya`, `armbian` | Perkiraan panjang: ±1.100 kata

## Pendahuluan

Percaya STB bisa jadi server itu mudah. Membayar tagihannya baru jadi soal lain. Banyak yang baru sadar setelah sebulan menjalankan STB Armbian nonstop, lalu membandingkan tagihan bulan itu dengan bulan sebelumnya dan menemukan selisih kecil tapi nyata. Kalau STB cuma untuk belajar, selisih itu tidak terasa. Kalau STB jadi server produksi untuk blog dan bot Telegram seperti punya saya, 24 jam sehari berarti 720 jam sebulan.

Yang perlu Anda ingat: STB sudah jauh lebih hemat dibanding PC atau server bekas. Yang menentukan bukan mengganti hardware, tapi memastikan tiga hal. Anda tahu berapa watt yang benar-benar dipakai. Perangkat lunaknya tidak membuat CPU bekerja lebih dari yang perlu. Suhunya tidak mencapai thermal throttling, karena CPU yang panas itu boros dan lambat.

Artikel ini menulis ulang apa yang saya lakukan di STB Armbian saya — hostname `armbian`, Armbian OS 26.11.0 di atas Ubuntu Noble 24.04, kernel `6.12.111-ophub`, RAM 1,8 GB — untuk menekan konsumsi daya tanpa mengorbankan uptime.

## Menghitung biaya listrik server rumah Anda

Sebelum bicara hemat, hitung dulu posisi awal Anda. Rumusnya sederhana:

```
Biaya per bulan = (Watt / 1000) × jam × tarif × 30 hari
```

Konsumsi daya STB Armbian tergantung model dan beban. Mayoritas STB Android berbasis Amlogic atau Rockchip yang dijadikan server Armbian berada di kisaran 3 sampai 10 watt dalam pemakaian normal, dan lebih tinggi kalau CPU di-push penuh. Angka pasti perangkat Anda perlu diukur sendiri, bukan ditebak.

Dengan asumsi idle 5 watt dan beban sedang 8 watt, dan tarif listrik rumah tangga golongan 1.300 VA sekitar Rp1.444,70 per kWh (per 2026, tanpa subsidi penuh), hitungan kasarnya begini:

| Beban | Watt | kWh per bulan | Estimasi biaya per bulan |
|---|---|---|---|
| Idle | 5 W | 3,6 kWh | ± Rp5.200 |
| Sedang | 8 W | 5,76 kWh | ± Rp8.300 |
| Penuh | 12 W | 8,64 kWh | ± Rp12.500 |

Angka ini estimasi kasar, bukan hasil pengukuran perangkat Anda. Titik pentingnya: **selisih antara idle dan beban penuh cuma beberapa ribu rupiah sebulan.** Kalau ada saran mengganti server rumah demi hemat listrik, bandingkan dulu dengan biaya VPS lokal. VPS KVM Rp25.000 per bulan atau Cloud VPS Rp15.000 per bulan itu jauh di atas biaya listrik STB. Dari sisi biaya operasional murni, STB rumah tetap paling murah.

Yang benar-benar perlu dijaga adalah dua hal yang tidak terlihat di tagihan: suhu dan kestabilan.

**Gambar 1 — Perkiraan biaya listrik bulanan server STB Armbian (alt text)**

## Mengukur beban nyata di Armbian

Karena STB Armbian tidak punya sensor daya yang bisa dibaca langsung, cara paling akurat adalah stopkontak pengukur daya, alat murah di antara stopkontak dan adaptor. Kalau tidak punya, Anda tetap bisa memantau beban CPU dan suhu lewat software.

```bash
# Suhu tiap inti, dalam millicelsius
cat /sys/class/thermal/thermal_zone*/temp

# Frekuensi CPU saat ini
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq

# Beban CPU tiap 2 detik
mpstat 2
```

Kalau `mpstat` belum ada, pasang dulu `sudo apt install sysstat`. Perhatikan kolom `%idle`. Kalau dalam kondisi senggang angka itu jauh di bawah 90 persen, ada proses yang diam-diam memakan CPU. Itu biaya listrik tersembunyi. Cari pelakunya:

```bash
# 10 proses yang paling banyak makan CPU
ps -eo pid,comm,%cpu,%mem --sort=-%cpu | head -11
```

Di server saya, yang biasanya muncul di urutan atas adalah `nginx`, `cloudflared` untuk Cloudflare Tunnel, dan `tailscaled` untuk Tailscale. Itu wajar, ketiganya memang jalan terus. Yang tidak wajar adalah proses yang tiba-tiba muncul dan makan CPU terus-menerus, misalnya update otomatis yang menggantung atau kontainer Docker yang crash-loop.

## Mematikan yang tidak perlu: langkah hemat daya paling efektif

Cara paling murah menurunkan konsumsi adalah mengurangi pekerjaan yang tidak dibutuhkan.

**Matikan layanan yang tidak dipakai.** Setiap layanan systemd yang jalan itu ada biayanya:

```bash
systemctl list-units --type=service --state=running
```

Kalau ada Bluetooth, CUPS (untuk printer), atau `ModemManager` yang memang tidak Anda pakai di STB, matikan dan cegah jalan saat boot:

```bash
sudo systemctl disable --now bluetooth.service
sudo systemctl disable --now cups.service
sudo systemctl disable --now ModemManager.service
```

`disable --now` mematikan sekarang dan mencegah jalan di boot berikutnya. Kalau ternyata butuh, balikkan dengan `enable --now`.

**Gunakan governor CPU yang tepat.** Governor menentukan seberapa agresif CPU naik frekuensi. Untuk server dengan beban tidak konstan, `schedutil` atau `ondemand` lebih hemat daripada `performance`, karena CPU boleh turun frekuensi saat idle.

```bash
# Cek governor aktif
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor

# Cek daftar governor yang tersedia di kernel Anda
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_available_governors
```

Di kernel `6.12.111-ophub` saya, `schedutil` biasanya sudah jadi default Armbian dan itu cukup baik. Jangan paksakan `performance` untuk server rumah. CPU akan bertahan di frekuensi tinggi meski tidak ada pekerjaan, dan itu langsung terbaca di konsumsi watt.

**Gambar 2 — Daftar layanan systemd yang aktif dan yang layak dimatikan (alt text)**

## Menjaga suhu supaya tidak throttling

Suhu adalah musuh diam-diam server rumah. Kalau CPU terlalu panas, kernel menurunkan frekuensinya untuk melindungi hardware. Efeknya dua: performa turun, dan karena CPU butuh waktu lebih lama menyelesaikan pekerjaan, energi per tugas justru naik.

```bash
# Suhu sekarang, dibagi 1000 untuk dapat Celsius
awk '{printf "%.1f°C\n", $1/1000}' /sys/class/thermal/thermal_zone0/temp

# Pantau suhu terus-menerus tiap 5 detik
watch -n 5 "cat /sys/class/thermal/thermal_zone*/temp"
```

STB Android umumnya aman sampai sekitar 70 sampai 80 derajat Celsius sebelum throttling agresif. Ambangnya tergantung SoC, jadi jangan anggap itu berlaku seragam. Yang penting: kalau idle saja sudah di atas 65 derajat, pendinginannya tidak cukup.

Langkah pendinginan yang murah dan terbukti:

**Beri jarak dan aliran udara.** STB di dalam lemari tertutup, di atas router, atau di antara kabel yang rapi itu resep panas. Letakkan di permukaan keras dan biarkan ruang di sekelilingnya.

**Bersihkan debu tiap beberapa bulan.** Debu di ventilasi itu penebal isolasi. Sekali dalam 3 sampai 4 bulan, matikan STB, cabut adaptor, lalu bersihkan lubang ventilasi dengan kuas atau udara bertekanan rendah.

**Tambah heatsink atau kipas kecil kalau perlu.** Untuk STB yang suhunya tinggi terus, heatsink pasif di atas SoC sudah membantu. Kalau masih tinggi, kipas kecil 5 volt dari port USB menambah aliran udara dengan konsumsi daya yang masih bisa diterima.

**Catat suhu puncak.** Supaya Anda tahu pendinginan berhasil atau tidak, catat suhu tertinggi dalam sehari lewat cron:

```bash
echo "$(date '+%F %H:%M') $(awk '{printf "%.1f", $1/1000}' /sys/class/thermal/thermal_zone0/temp)°C" >> /var/log/suhu-stb.log
```

Setelah seminggu, baca puncaknya:

```bash
sort -t' ' -k3 -h /var/log/suhu-stb.log | tail -5
```

**Gambar 3 — Pemantauan suhu STB Armbian sepanjang hari (alt text)**

## Kalau listrik padam: jaga uptime dengan cara murah

Di banyak wilayah Indonesia, listrik padam bukan kejadian langka. Server rumah yang mati mendadak bisa merusak sistem file kalau sedang menulis ke disk. Dua perlindungan murah:

**UPS kecil untuk router dan STB.** Kapasitas 600 VA sudah cukup menjaga keduanya beberapa menit, cukup untuk listrik kembali atau untuk mematikan server dengan aman.

**Filesystem tahan mati mendadak.** Pastikan server Armbian Anda tidak terus menulis ke microSD kalau tidak perlu, karena microSD titik lemah paling sering. Pindahkan log yang rajin menulis ke tmpfs, atau pakai storage eksternal yang lebih tahan.

## Kesimpulan

- Biaya listrik STB Armbian 24/7 itu kecil, di kisaran Rp5.000 sampai Rp12.000 per bulan untuk beban 5 sampai 12 watt, jauh di bawah harga VPS lokal.
- Hitung sendiri dengan rumus `(Watt/1000) × 24 × tarif × 30`, dan ukur watt nyata dengan stopkontak pengukur daya.
- Cara hemat paling efektif: matikan layanan systemd yang tidak dipakai dan biarkan governor CPU di `schedutil`.
- Suhu lebih penting daripada watt. CPU yang throttling itu boros dan lambat.
- Lindungi uptime dari padam listrik dengan UPS kecil dan kurangi tulisan ke microSD.

Langkah berikutnya untuk Anda: jalankan `systemctl list-units --type=service --state=running` sekarang, tandai tiga layanan yang tidak Anda butuhkan, lalu matikan dengan `disable --now`. Setelah itu pantau suhu dengan `watch -n 5` selama 10 menit, catat angka puncaknya, dan ulangi seminggu kemudian setelah merapikan penempatan STB. Perubahan kecil di dua area ini yang paling menentukan apakah server rumah Anda bertahun-tahun atau cuma beberapa bulan.

---

### Eyecatch: Estimasi biaya listrik bulanan server STB Armbian
Deskripsi tabel perbandingan tiga tingkat beban: idle, sedang, dan penuh, dengan kolom watt, kWh, dan rupiah per bulan.

### Caption: Layanan systemd aktif dan kandidat untuk dimatikan
Deskripsi tangkapan layar `systemctl list-units` dengan penanda layanan yang wajar tetap jalan dan layanan yang bisa dimatikan.

### Eyecatch: Grafik suhu STB Armbian sepanjang hari
Deskripsi grafik garis suhu dari pagi sampai malam dengan garis ambang throttling dan titik puncak tertinggi.