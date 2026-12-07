# Install Docker di Ubuntu Armbian + Deploy Bot dalam Container

> **Meta:** Kata kunci fokus: `install docker ubuntu armbian` | Kata kunci pendukung: `docker arm64 armbian`, `docker compose bot telegram`, `docker container armbian` | Perkiraan panjang: ±850 kata

**Gambar 1 — STB Armbian dengan Docker Compose project bot di direktori `/opt` (alt text)**

## Pendahuluan

Armbian ARM64 bukan platform yang umum di tutorial Docker, jadi banyak panduan yang Anda temukan ditulis untuk x86_64. Kalau Anda ikut begitu saja, yang terjadi bukan error yang jelas, melainkan `exec format error` saat image dijalankan. Saya pernah kehilangan hampir sejam karena hal yang sama: image `python:3.11-slim` versi lama yang saya tarik dari cache masih membawa layer `amd64`.

Mesin saya: STB Armbian OS 26.11.0, base Ubuntu Noble 24.04, kernel `6.12.111-ophub`, arsitektur `aarch64`, RAM 1.8 GB. RAM segitu yang jadi batas utama. Kalau Anda menjalankan Docker Desktop, tidak ada masalah. Tapi kalau Anda menjalankan daemon Docker di ARM64 dengan RAM 2 GB, konfigurasi default akan membuat Anda sering menyentuh swap.

Hal kedua yang jarang dibahas: di Indonesia, pulling image dari Docker Hub sering lambat dan kadang timeout di tengah jalan. Saya terbiasa memakai registry mirror lokal kalau tersedia, plus cache yang tersimpan di disk STB supaya tidak menarik ulang image yang sama.

## Uninstall versi lama dulu (kalau ada)

Beberapa image Armbian sudah membawa paket `docker.io` versi distro. Itu versi lama dengan kompatibilitas yangkyat. Bersihkan:

```bash
sudo apt remove -y docker docker-engine docker.io containerd runc
sudo rm -rf /var/lib/docker /var/lib/containerd
```

Perintah di atas menghapus cache image. Kalau Anda memang sudah punya container yang berjalan, **jangan** jalankan bagian `rm -rf` sebelum memastikan tidak ada data penting.

## Tambah repository resmi Docker

Docker tidak ada di repo Ubuntu. Repository resminya di `download.docker.com`, dan key-nya sudah signed sehingga `apt` bisa memverifikasi sendiri.

```bash
sudo apt update
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings

curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

echo "deb [arch=arm64 signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu noble stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Perhatikan `arch=arm64` yang saya tulis eksplisit di baris repo. Repository Docker untuk Noble memang sudah multi-arch, tapi menyebut arsitektur membuat `apt` tidak perlu menebak.

## Verifikasi dan konfigurasi dasar

```bash
sudo docker version
sudo docker run --rm hello-world
```

`docker version` menampilkan `Server Version` dan `Architecture: aarch64`. Kalau yang muncul `x86_64`, berarti Anda mengunduh image salah, bukan berarti Docker-nya salah.

Ajak Docker jalan otomatis setelah reboot:

```bash
sudo systemctl enable --now docker
```

### Daemon config untuk RAM terbatas

Di STB 1.8 GB, konfigurasi bawaan Docker suka menahan data di memori. Buka file konfigurasinya:

```bash
sudo mkdir -p /etc/docker
sudo nano /etc/docker/daemon.json
```

Isi dengan:

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  },
  "live-restore": true
}
```

Tiga hal penting di sini. `max-size` dan `max-file` mencegah log container tumbuh tanpa batas sampai eats disk STB yang biasanya cuma 8–16 GB. `live-restore` membuat container tetap jalan walau service `docker` direstart, jadi bot tidak downtime saat Anda `systemctl restart docker`.

Terapkan:

```bash
sudo systemctl restart docker
sudo systemctl enable docker
```

### Daemon JSON harus valid

Salah satu kutipan yang salah = Docker tidak mau start sama sekali. Cek dulu:

```bash
python3 -m json.tool /etc/docker/daemon.json
```

Kalau tidak ada error, JSON-nya valid.

## Pengguna docker tanpa sudo

Saya tidak suka mengetik `sudo docker` terus-menerus, dan menyimpan user di grup `docker` berarti user itu setara root. Untuk mesin rumah yang saya pegang sendiri, risikonya saya terima:

```bash
sudo usermod -aG docker $USER
newgrp docker
```

Verifikasi:

```bash
docker ps
```

Kalau `docker ps` masih minta sudo, jalankan `newgrp docker` di terminal baru.

## Deploy bot dalam container

Struktur direktori yang saya pakai:

```
/opt/bot/
├── docker-compose.yml
├── .env
└── bot/
    ├── Dockerfile
    ├── requirements.txt
    └── bot.py
```

**Gambar 2 — Struktur direktori project bot di `/opt/bot` (alt text)**

### Dockerfile

```dockerfile
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates tzdata \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "bot.py"]
```

`PYTHONUNBUFFERED=1` itu wajib. Tanpa itu, output `print()` bot tertahan di buffer dan Anda akan mengira botnya macet padahal hanya log yang belum dikirim.

`tzdata` juga penting untuk bot yang menjadwalkan pesan. Tanpa timezone, jam di dalam container jadi UTC, dan pesan "pagi" akan terkirim jam 15.00 WIB.

### requirements.txt

```text
python-telegram-bot==21.6
APScheduler==3.10.4
requests==2.32.3
```

Versi di-pin, bukan `latest`. Kalau bot Anda tocang di tengah malam, Anda tidak ingin dependensi berubah sendiri.

### docker-compose.yml

```yaml
services:
  bot:
    build: ./bot
    container_name: telegram-bot
    restart: unless-stopped
    env_file:
      - .env
    volumes:
      - ./bot/data:/app/data
    environment:
      - TZ=Asia/Jakarta
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
```

`restart: unless-stopped` adalah inti produksi. Kalau container crash, Docker akan start ulang. Perbedaannya dengan `always`: `unless-stopped` tidak menyalakan lagi container kalau Anda memang sengaja menghentikannya dengan `docker stop`.

Volume `./bot/data:/app/data` dipakai kalau bot menyimpan state, database SQLite, atau cache. Tanpa volume, semua hilang tiap Anda `docker compose down`.

### File .env

```bash
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_ADMIN_ID=987654321
```

```bash
chmod 600 .env
```

File ini contains credential. Jangan pernah masuk ke git. `.gitignore` minimal:

```
.env
data/
```

### Build dan jalankan

```bash
cd /opt/bot
docker compose build
docker compose up -d
docker compose ps
docker compose logs -f --tail=50 bot
```

Untuk berhenti tanpa menghapus data:

```bash
docker compose down
```

`docker compose down -v` menghapus juga volume, hati-hati.

## Images multi-arch dan registry lokal

Untuk image resmi yang sudah multi-arch, tidak perlu menentukan `--platform`. Tapi kalau Anda memakai image kustom, paksa arsitektur:

```bash
docker run --rm --platform linux/arm64 alpine:3.20 uname -m
```

Hasilnya harus `aarch64`.

Untuk mempercepat pulling dari Indonesia, daemon bisa diarahkan ke mirror. Tambah ke `/etc/docker/daemon.json`:

```json
{
  "registry-mirrors": ["https://registry.docker-cn.com"]
}
```

Perlu saya tekankan: beberapa mirror publik sekarang sudah mati atau uplink-nya tidak stabil, dan yang aktif belum tentu punya build `arm64` yang lengkap. Uji dulu sebelum andalkan:

```bash
docker pull alpine:3.20
```

Kalau armbian Anda di luar Indonesia, `registry-mirrors` lokal justru memperlambat. Cek dulu latency-nya.

## Menghemat RAM

Image `python:3.12-slim` di ARM64 juga perlu perhatian. Kalau RAM Anda 1.8 GB, tambahkan swap:

```bash
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo "/swapfile none swap sw 0 0" | sudo tee -a /etc/fstab
```

Pantau pemakaian container:

```bash
docker stats --no-stream
```

## Troubleshooting

**`exec format error`** — image yang aktif bukan ARM64. Perbaiki dengan `docker compose build --no-cache` dan pastikan `FROM` menunjuk tag multi-arch.

**`cannot connect to the docker daemon`** — service belum jalan: `sudo systemctl start docker`.

**Out of memory** — dengan RAM 1.8 GB, jalankan tidak lebih dari satu container berat. Kurangi `mem_limit` di compose:

```yaml
    mem_limit: 512m
```

**Image pull timeout** — jaringan Indonesia ke registry sedang lambat. Ulangi, atau pakai mirror yang masih hidup.

## Kesimpulan

- Pakai repo resmi `download.docker.com` dengan `arch=arm64` eksplisit, lalu `docker-ce docker-ce-cli containerd.io`.
- Set `/etc/docker/daemon.json` dengan limit log `10m`/`3` file dan `live-restore: true` supaya bot tidak downtime saat Docker restart.
- Di compose, `restart: unless-stopped` + `env_file` + volume untuk data + `TZ=Asia/Jakarta`.
- Pin semua versi dependensi di `requirements.txt`; jangan pakai `latest`.
- RAM 1.8 GB masih bisa, asal ada swap 2 GB dan image yang benar-benar `arm64`.

Langkah berikutnya: pasang Nginx dan SSL di depan container, lalu rapikan auto-restart lewat systemd.

---

**Gambar 3 — Proses `docker compose build` untuk image bot di Armbian (alt text)**

**Gambar 4 — Output `docker stats --no-stream` pada STB dengan RAM 1.8 GB (alt text)**
