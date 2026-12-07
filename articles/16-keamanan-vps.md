# Keamanan VPS: Firewall, Fail2ban, SSH, dan Update Otomatis

> **Meta:** Kata kunci fokus: `keamanan vps ubuntu` | Kata kunci pendukung: `fail2ban ubuntu`, `ufw firewall vps`, `ssh key ubuntu` | Perkiraan panjang: ±1000 kata

## Pendahuluan

VPS diuji orang lain begitu IP Anda masuk daftar scan._scan otomatis terhadap port 22, 21, dan 3306 terjadi terus-menerus, dan sebagian besar brute force dilakukan dalam hitungan menit setelah IP Anda aktif.

Hal yang perlu jelas sejak awal: tidak ada server yang "aman" mutlak. Yang bisa dilakukan adalah memperkecil attack surface, membatasi dampak, dan memastikan ada jejak log kalau ada yang masuk. Untuk server rumah saya sendiri (STB Armbian, Tailscale sebagai satu-satunya jalan masuk), permukaan seranganya jauh lebih kecil daripada VPS yang port 22-nya terbuka ke internet.

Empat lapis yang saya terapkan: firewall, fail2ban, SSH berbasis kunci, dan update otomatis. Urutannya penting — pasang firewall dulu, baru fail2ban, baru matikan password SSH. Urutan terbalik bisa mengunci Anda keluar.

**Gambar 1 — Empat lapis keamanan VPS (alt text)**
Diagram berlapis: jaringan, firewall, fail2ban, konfigurasi SSH, dan update otomatis di lapisan sistem.

## Lapis 1: Firewall dengan UFW

UFW adalah wrapper iptables yang masuk akal untuk diagnosedhuman. Install dan set default:

```bash
sudo apt update && sudo apt install -y ufw
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

Aturan allow **harus** dimasukkan sebelum `ufw enable`. Kalau tidak, Anda mengunci SSH dan hanya bisa pulih lewat console provider.

Cek hasilnya:

```bash
sudo ufw status verbose
```

Kalau VPS Anda perlu IPv6, edit `/etc/default/ufw` dan pastikan `IPV6=yes`, karena CloudLinux dan sebagian distro lain punya bug yang membuat aturan IPv6 diabaikan.

Untuk VPS yang hanya diakses lewat Tailscale, aturan firewall bisa lebih ketat: tolak semua yang masuk, lalu izinkan hanya interface tailscale.

```bash
sudo ufw allow in on tailscale0
```

Di STB Armbian saya, saya tidak memakai UFW untuk interface `tailscale0` karena Tailscale sudah mengainmentkan firewall sendiri lewat `tailscale0`. Aturan yang benar-benar saya pakai di rumah: port 80/443 untuk reverse proxy, port 22 hanya dari jaringan lokal.

## Lapis 2: Fail2ban

Fail2ban memantau log, menghitung kegagalan login, lalu memblokir IP pelaku sementara lewat firewall. Install:

```bash
sudo apt install -y fail2ban
```

Konfigurasi utama ada di `/etc/fail2ban/jail.local` (file ini tidak ditimpa saat upgrade, berbeda dari `jail.conf`):

```ini
[DEFAULT]
bantime = 1h
findtime = 10m
maxretry = 5
ignoreip = 127.0.0.1/8 192.168.1.0/24 ::1

[sshd]
enabled = true
port = ssh
filter = sshd
logpath = /var/log/auth.log
maxretry = 5
bantime = 1h
```

Di Ubuntu, `sshd` jail sudah aktif secara default. Yang perlu Anda tambahkan biasanya: `ignoreip` untuk IP rumah dan IP statis Anda sendiri, supaya Anda tidak mengunci diri sendiri setelah mengetik password salah tiga kali.

Restart dan cek status:

```bash
sudo systemctl restart fail2ban
sudo fail2ban-client status sshd
```

Kalau `logpath` tidak ditemukan (log masuk ke journald pada beberapa setup minimal), buat jail dengan `backend = systemd`. Fail2ban versi di Ubuntu Noble sudah mendukung ini.

## Lapis 3: SSH tanpa password

Password SSH adalah target paling murah untuk diperCoords. Ganti dengan autentikasi kunci:

```bash
ssh-keygen -t ed25519 -C "vps-anda"
ssh-copy-id user@vipserver
```

Lalu matikan autentikasi password. Edit `/etc/ssh/sshd_config`:

```
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
```

Perhatikan `PermitRootLogin no` — dengan `prohibit-password` pun login root via kunci masih diizinkan. Yang ingin kita matikan total adalah password.

Restart SSH (pakai `restart` agar koneksi baru pasti ambil konfigurasi baru):

```bash
sudo systemctl restart ssh
```

Selalu punya sesi SSH kedua yang terbuka saat mengubah konfigurasi ini. Kalau sesi pertama putus karena salah konfigurasi, sesi kedua masih hidup.

Tambahan yang masuk akal: ganti port default. Ini **tidak** membuat server lebih aman secara kriptografis, tapi mengurangi log noise dari scanner otomatis. Yang benar-benar menahan scanner adalah fail2ban plus firewall.

## Lapis 4: Update Otomatis

Patch keamanan yang tertunda adalah celah yang paling seringdieksploitasi. Di Ubuntu, paket `unattended-upgrades` sudah terpasang:

```bash
sudo apt install -y unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
```

Konfigurasi di `/etc/apt/apt.conf.d/50unattended-upgrades` menentukan paket mana yang di-update otomatis. Untuk VPS produksi, saya memilih paket keamanan di-upgrade dan tidak meng-restart service tanpa izin:

```
Unattended-Upgrade::Allowed-Origins {
        "${distro_id}:${distro_codename}-security";
};
Unattended-Upgrade::Automatic-Reboot "false";
```

Kalau Anda aktifkan auto-reboot, jadwalkan jam sepi. Blog yang ramai shouldn’t restart di jam sibuk.

Untuk kasus VPS yang butuh konsistensi lebih tinggi, saya lebih suka memicu restart dari cron yang saya kontrol sendiri:

```bash
0 4 * * * /usr/sbin/needrestart -r a >> /var/log/needrestart.log 2>&1
```

## Root login dan user non-root

Jalankan aplikasi sebagai user biasa, bukan root. Untuk service systemd, buat user khusus:

```bash
sudo adduser --system --group --home /var/lib/aplikasi aplikasi
sudo chown -R aplikasi:aplikasi /var/lib/aplikasi
```

Lalu di unit file systemd, set `User=aplikasi`. Ini membatasi damage kalau aplikasi dieksploitasi.

## Backup: keamanan bukan hanya prevention

Compromise itu nyata. Kalau Anda hanya punya satu server,Wm rsync ke storage lain adalah broker. Di seri ini sudah ada artikel tentang backup otomatis dengan cron dan rsync. Kuncinya: backup di luar mesin itu sendiri, dan uji restore secara berkala. Snapshot di provider yang sama tidak protecting dari kehilangan akun.

## Checklist-ringkas

1. UFW: default deny incoming, allow hanya 22/80/443.
2. Fail2ban: `maxretry=5`, `bantime=1h`, `ignoreip` untuk IP Anda.
3. SSH: kunci saja, `PermitRootLogin no`, `PasswordAuthentication no`.
4. `unattended-upgrades` untuk patch keamanan.
5. Akses lewat Tailscale, port 22 tidak dibuka ke internet kalau bisa dihindari.
6. User non-root untuk service aplikasi.

## Kesimpulan

- Firewall, fail2ban, SSH berbasis kunci, dan update otomatis adalah empat lapis minimum yang masuk akal.
- Urutan instalação penting: firewall dulu, baru fail2ban, baru matikan password.
- Selalu sisakan akses console provider dan sesi SSH kedua sebelum mengubah aturan.
- Di server rumah dengan Tailscale, permukaan serangan jauh lebih kecil tanpa perlu UFW yang rumit.
- Update otomatis tanpa uji restore hanya rasa aman semu.

Langkah berikutnya: jalankan `sudo ufw status verbose` dan `sudo fail2ban-client status sshd` di VPS Anda. Kalau salah satu tidak ada, perbaiki hari ini juga, bukan besok.

---

**Gambar 2 — Status fail2ban per IP yang diblokir (alt text)**
Terminal menampilkan daftar IP yang sedang diblokir fail2ban, lengkap dengan jumlah percobaan login gagal.

**Gambar 3 — File jail.local fail2ban (alt text)**
Tampilan isi `/etc/fail2ban/jail.local` dengan blok `[DEFAULT]` dan `[sshd]`.

### Eyecatch: Keamanan VPS Ubuntu
Deskripsi visual: perisai firewall di depan terminal SSH dengan ikon kunci dan jam untuk update otomatis.

### Caption: Aturan UFW
Deskripsi visual: output `ufw status verbose` menampilkan daftar port yang diizinkan.
