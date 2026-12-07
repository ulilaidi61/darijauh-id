# Monitoring Uptime Server: Gratis Tanpa Bayar Layanan Premium

> **Meta:** Kata kunci fokus: `monitoring uptime server gratis` | Kata kunci pendukung: `monitoring uptime`, `cron uptime check`, `notifikasi telegram downtime`, `uptime kuma gratis`, `monitoring server tanpa biaya` | Perkiraan panjang: ±1.050 kata

## Pendahuluan

Website mati jam tiga pagi sementara Anda tidur. Pengunjung tidak tahu dan tidak bisa memberi tahu Anda lewat email. Tidak ada yang menweet, tidak ada komplain, tidak ada traffic. Esok pagi Anda baru sadar setelah membuka Search Console dan melihat laporan "site errors" naik. Untuk blog yang monetisasinya lewat AdSense, satu jam downtime berarti hilangnya impression Adsense.

Yang memperburuk: downtime yang tidak terdeteksi lebih sulit ditangani daripada downtime yang singkat, karena Anda tidak tahu sejak kapan masalahnya ada. Blog di `darijauh.id` saya jalankan dari STB Armbian di rumah, dipublikasikan lewat Cloudflare Tunnel, jadi secara teknis bisa mati karena listrik padam, Tailscale jatuh, atau proses `cloudflared` berhenti. Dua di antaranya sudah terjadi.

Solusinya: monitoring uptime gratis yang mengirim notifikasi ke Telegram. Tidak perlu UptimeRobot berbayar, tidak perlu Prometheus dengan alertmanager. Yang perlu Anda bangun: satu skrip sederhana dan satu timer yang memanggilnya tiap beberapa menit.

## Yang perlu dipantau sebenarnya

Monitoring uptime bukan soal memantau semua hal. Untuk server rumah, tiga lapis pemeriksaan sudah lebih dari cukup:

| Lapis | Yang dicek | Contoh kegagalan |
|---|---|---|
| **Liveness** | Apakah proses inti masih hidup? | `cloudflared` mati, `nginx` mati |
| **Endpoint** | Apakah situs benar-benar merespons? | DNS salah, TLS kedaluwarsa, tunnel putus |
| **Sinyal host** | Apakah host masih hidup? | Listrik padam, Wi-Fi putus, STB mati |

Hanya lapis kedua yang penting untuk pembaca. Lapis pertama berguna untuk Anda, karena tahu lebih cepat berarti bisa restart sebelum pengunjung sempat melihat halaman error. Lapis ketiga biasanya ditangani UPS, bukan cron di server, karena kalau server-nya mati, cron-nya juga mati. Di sinilah batas self-monitoring pada satu mesin.

Prinsipnya: satu skrip, beberapa endpoint yang dicek, satu channel notifikasi.

**Gambar 1 — Tiga lapis monitoring uptime untuk server rumah (alt text)**

## Membangun skrip pemeriksa

Saya simpan skripnya di `/usr/local/bin/uptime-check.sh`, supaya bukan milik user biasa dan tidak ikut terhapus saat ada update sistem. Isinya begini:

```bash
#!/usr/bin/env bash
# uptime-check.sh — cek endpoint, kirim notifikasi Telegram kalau status berubah
set -uo pipefail

# --- konfigurasi ---
TELEGRAM_BOT_TOKEN="<token-bot-anda>"
TELEGRAM_CHAT_ID="<id-chat-anda>"
STATE_FILE="/var/lib/uptime-check.state"
URLS=(
  "https://darijauh.id/"
  "https://darijauh.id/tentang/"
)

# --- kirim telegram ---
send_telegram() {
  local message="$1"
  curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
    --data-urlencode "chat_id=${TELEGRAM_CHAT_ID}" \
    --data-urlencode "text=${message}" \
    --data-urlencode "disable_web_page_preview=true" > /dev/null
}

# --- cek satu URL ---
check_url() {
  local url="$1"
  local code
  code=$(curl -s -o /dev/null -w "%{http_code}" \
    --max-time 15 --connect-timeout 8 "$url")
  echo "${url}|${code}"
}

# --- jalankan semua cek ---
RESULTS=""
for u in "${URLS[@]}"; do
  RESULTS="${RESULTS}$(check_url "${u}")$'\n'
done

# --- bandingkan dengan state sebelumnya ---
CURRENT_STATE=$(echo -n "${RESULTS}" | md5sum | cut -d' ' -f1)
PREVIOUS_STATE=$(cat "${STATE_FILE}" 2>/dev/null || echo "")

if [ "${CURRENT_STATE}" != "${PREVIOUS_STATE}" ]; then
  {
    echo "Status berubah @ $(date '+%F %T %Z')"
    echo "---"
    echo -n "${RESULTS}"
  } | while IFS='|' read -r url code; do
    [ -z "${url}" ] && continue
    case "${code}" in
      200|301|302) echo "OK   ${code}  ${url}" ;;
      *)            echo "FAIL ${code}  ${url}" ;;
    esac
  done | send_telegram "server_check

$(cat)"
  printf '%s' "${CURRENT_STATE}" > "${STATE_FILE}"
fi
```

Logikanya: notifikasi hanya dikirim kalau status berubah. Kalau server down selama dua jam, Anda terima satu pesan, bukan 120. Itu penting, baik untuk kewarasan Anda maupun untuk kuota Telegram.

Variabel token bot dan chat ID saya simpan langsung di skrip dengan izin `chmod 700` supaya tidak terbaca user lain. Kalau lebih nyaman memisahkannya, taruh di `/etc/uptime-check.env` dengan izin `600` dan `source` file itu di baris pertama skrip.

**Gambar 2 — Alur logika skrip uptime-check.sh (alt text)**

## Menjadwalkan dengan systemd timer

Saya lebih suka systemd timer daripada cron untuk kasus ini, karena lognya bisa dibaca dengan `journalctl` dan prosesnya bisa di-restart kalau gagal. Tapi kalau Anda sudah pakai cron, tidak salah juga.

Versi systemd timer, di `/etc/systemd/system/uptime-check.service`:

```ini
[Unit]
Description=Cek uptime endpoint dan kirim notifikasi Telegram
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
ExecStart=/usr/local/bin/uptime-check.sh
```

Lalu di `/etc/systemd/system/uptime-check.timer`:

```ini
[Unit]
Description=Jalankan cek uptime tiap 5 menit

[Timer]
OnBootSec=2min
OnUnitActiveSec=5min
AccuracySec=30s

[Install]
WantedBy=timers.target
```

Aktifkan dengan:

```bash
sudo chmod 700 /usr/local/bin/uptime-check.sh
sudo systemctl daemon-reload
sudo systemctl enable --now uptime-check.timer

# status timer
systemctl list-timers uptime-check.timer

# log eksekusi terakhir
journalctl -u uptime-check.service -n 20 --no-pager
```

Kalau `OnUnitActiveSec=5min` terasa terlalu cepat, ubah ke `10min`. Tradeoff-nya jelas: makin sering dicek, makin cepat Anda tahu, tapi makin banyak request ke server sendiri. Lima menit sudah cukup menangkap outage yang berarti.

Alternatif cron, kalau Anda memang lebih suka:

```cron
*/5 * * * * /usr/local/bin/uptime-check.sh >> /var/log/uptime-check.log 2>&1
```

## Alternatif gratis yang lebih visual: Uptime Kuma

Kalau Anda mau dashboard dengan grafik uptime historis dan notifikasi ke banyak channel, Uptime Kuma adalah pilihan gratis dan self-hosted. Ia jalan sebagai kontainer Docker, jadi cocok dengan STB Armbian saya.

```bash
docker run -d \
  --name uptime-kuma \
  --restart=always \
  -p 3001:3001 \
  -v uptime-kuma:/app/data \
  --memory=512m \
  louislam/uptime-kuma:1
```

Lalu buka `http://192.168.1.100:3001` dari jaringan lokal, buat akun pertama, dan tambahkan monitor untuk domain Anda.

Catatan penting untuk STB dengan RAM 1,8 GB: saya membatasi memori Uptime Kuma ke 512 MB dengan flag `--memory=512m`, karena tanpa batas itu pemakaiannya bisa naik melewati yang Anda_expect. Ini bukan angka baku. Kalau jumlah monitor Anda banyak dan usage ternyata naik, naikkan lagi.

Kelebihannya: grafik downtime historis, monitor berbasis kata kunci (cek apakah frasa tertentu muncul di halaman), dan notifikasi ke Discord, Slack, atau Telegram. Kekurangannya: butuh Docker dan satu komponen lagi yang harus dipelihara.

**Gambar 3 — Dashboard Uptime Kuma dengan panel status dan grafik respons time (alt text)**

## Notifikasi lain selain Telegram

Telegram jadi pilihan utama saya karena ringan, cepat, dan tidak butuh konfigurasi SMTP yang sering bermasalah di shared hosting. Alternatif lain:

**Webhook ke Discord.** Kalau sudah punya server Discord, buat channel khusus uptime lalu pakai Discord Webhook. URL-nya jadi endpoint sederhana untuk `curl`.

**Email.** Bisa lewat SMTP provider. Lebih lambat dan mudah gagal, tapi satu keunggulan: notifikasi email tetap ada kalau HP Anda sedang mati.

**Push ke HP lewat ntfy.sh.** Ini yang paling ringan dan layak dipertimbangkan untuk server dengan sumber daya terbatas. ntfy adalah layanan notifikasi publik yang bisa dipakai lewat HTTP, tanpa aplikasi tambahan yang berat. Cukup satu perintah curl:

```bash
curl -H "Title: Down" -d "https://darijauh.id/ tidak merespons" ntfy.sh/uptime-alert
```

Anda cukup subscribe ke topik `uptime-alert` di aplikasi ntfy. Arsipnya publik, jadi jangan kirim detail sensitif ke topik yang tidak diprivat-kan. ntfy menyediakan opsi topik privat dengan token.

## Kesimpulan

- Monitoring uptime tidak perlu alat berbayar. Skrip bash, satu timer systemd, dan bot Telegram sudah cukup.
- Pantau tiga lapis: proses inti hidup, endpoint merespons, dan denyut jantung host. Lapis ketiga butuh UPS, bukan cron.
- Kirim notifikasi hanya saat status berubah, supaya Anda tidak dibanjiri pesan.
- Pakai systemd timer daripada cron kalau bisa, supaya ada log di `journalctl`.
- Uptime Kuma adalah alternatif visual, tapi di STB RAM 1,8 GB Batasi memorinya, misalnya 512 MB.
- Untuk notifikasi ringan, ntfy.sh lewat curl adalah cara paling sedikit memakai sumber daya.

Langkah berikutnya untuk Anda: buat file `/usr/local/bin/uptime-check.sh` dengan isi di atas, isi token bot dan chat ID Anda, lalu jalankan sekali secara manual dengan `bash -x /usr/local/bin/uptime-check.sh` supaya alurnya terlihat di log. Setelah itu pasang timer-nya dan uji notifikasi dengan sengaja mengubah salah satu URL dalam array `URLS` menjadi URL yang pasti gagal. Kalau pesan Telegram masuk dalam lima menit, sistem Anda sudah bekerja. Biarkan jalan seminggu, periksa lognya, lalu atur ulang interval sesuai kebutuhan.

---

### Eyecatch: Tiga lapis monitoring uptime server rumah
Deskripsi diagram tiga lapis: liveness proses, respons endpoint, dan denyut jantung host.

### Caption: Notifikasi Telegram dari skrip uptime-check
Deskripsi tangkapan layar obrolan Telegram berisi pesan status berubah dengan daftar kode HTTP per URL.

### Eyecatch: Dashboard Uptime Kuma
Deskripsi tangkapan layar panel Uptime Kuma dengan kartu monitor hijau, grafik respons time, dan daftar insiden.