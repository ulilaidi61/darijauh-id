#!/usr/bin/env python3
"""Backup otomatis website darijauh.id -> kirim via email (Gmail/Zoho SMTP).

- Tarikhkan isi /var/www/darijauh.id (dokumen root yang served Nginx)
- Simpan arsip lokal di /var/backups/darijauh/
- Kirim arsip sebagai attachment ke alamat tujuan via SMTP
- Rotasi: simpan 7 arsip lokal terbaru

Kredensial SMTP dibaca dari /root/.config/backup-mail/config (mode 600), format KEY=VALUE.
Kalau file tidak ada atau SMTP gagal, backup tetap tersimpan lokal dan dicatat di log.
"""

import base64
import os
import smtplib
import ssl
import subprocess
import sys
import tarfile
import time
from email.message import EmailMessage
from pathlib import Path

DOCROOT = Path("/var/www/darijauh.id")
BACKUP_DIR = Path("/var/backups/darijauh")
CONF = Path("/root/.config/backup-mail/config")
LOG = Path("/var/log/site-backup.log")
KEEP = 30

# Sumber yang ikut di-backup besides HTML hasil build, supaya situs bisa
# dibangun ulang dan artikel tetap bisa diedit dari Markdown aslinya.
SOURCE_DIRS = [
    Path("/root/sites/blog/articles"),
    Path("/root/sites/blog/assets"),
    Path("/root/sites/legal-pages"),
]
SOURCE_FILES = [
    Path("/root/sites/blog/build_site.py"),
    Path("/root/sites/blog/qa_check.py"),
    Path("/root/sites/blog/ARTICLES.md"),
    Path("/root/sites/blog/JADWAL_POSTING.md"),
    Path("/root/sites/blog/WORKFLOW_SOSIAL.md"),
]


def log(msg: str) -> None:
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    try:
        with LOG.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def load_conf() -> dict:
    conf = {}
    if CONF.exists():
        for raw in CONF.read_text(encoding="utf-8").splitlines():
            raw = raw.strip()
            if not raw or raw.startswith("#") or "=" not in raw:
                continue
            k, v = raw.split("=", 1)
            conf[k.strip().upper()] = v.strip()
    return conf


def make_archive() -> Path:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    tar_path = BACKUP_DIR / f"darijauh-{stamp}.tar.gz"
    with tarfile.open(tar_path, "w:gz") as tar:
        # 1) dokumen root yang disajikan Nginx ke publik
        tar.add(DOCROOT, arcname="darijauh.id")
        # 2) sumber: Markdown artikel, aset, template legal, skrip build
        for src in SOURCE_DIRS:
            if src.is_dir():
                tar.add(src, arcname=f"sumber/{src.name}")
        for f in SOURCE_FILES:
            if f.is_file():
                tar.add(f, arcname=f"sumber/{f.name}")
    return tar_path


def rotate() -> None:
    archives = sorted(BACKUP_DIR.glob("darijauh-*.tar.gz"))
    for old in archives[:-KEEP] if len(archives) > KEEP else []:
        old.unlink(missing_ok=True)
        log(f"rotasi: hapus {old.name}")


def send_email(tar_path: Path, conf: dict) -> bool:
    required = ["SMTP_HOST", "SMTP_USER", "SMTP_PASS", "MAIL_TO"]
    missing = [k for k in required if not conf.get(k)]
    if missing:
        log(f"SMTP tidak dikonfigurasi (kurang: {', '.join(missing)}) - arsip tetap disimpan lokal")
        return False

    host = conf["SMTP_HOST"]
    port = int(conf.get("SMTP_PORT", "587"))
    use_ssl = conf.get("SMTP_SSL", "0") == "1"

    # Zoho Mail memblokir lampiran biner terkompresi (554 5.1.8 policy reasons),
    # jadi arsip dikirim sebagai base64 ber ekstensi .txt.
    b64_name = tar_path.name + ".txt"
    msg = EmailMessage()
    msg["From"] = conf.get("MAIL_FROM", conf["SMTP_USER"])
    msg["To"] = conf["MAIL_TO"]
    msg["Subject"] = f"Backup darijauh.id - {time.strftime('%d %b %Y %H:%M')}"
    msg.set_content(
        f"Backup otomatis website darijauh.id.\n"
        f"Waktu: {time.strftime('%Y-%m-%d %H:%M:%S %Z')}\n"
        f"Arsip: {tar_path.name} ({tar_path.stat().st_size / 1024:.0f} KB)\n"
        f"Isi: dokumen root /var/www/darijauh.id + sumber artikel\n"
        f"\n"
        f"Struktur arsip:\n"
        f"  darijauh.id/   -> HTML siap tayang (hasil build)\n"
        f"  sumber/       -> Markdown artikel, aset, template legal, skrip build\n"
        f"\n"
        f"Catatan: lampiran adalah arsip .tar.gz dalam format base64.\n"
        f"Untuk memulihkan di komputer Anda:\n"
        f"  1. Simpan lampiran sebagai {b64_name}\n"
        f"  2. base64 -d {b64_name} > darijauh-backup.tar.gz\n"
        f"  3. tar xzf darijauh-backup.tar.gz\n"
        f"\n"
        f"Untuk membangun ulang situs dari sumber:\n"
        f"  cd sumber && python3 build_site.py\n"
    )
    msg.add_attachment(
        base64.b64encode(tar_path.read_bytes()),
        maintype="text",
        subtype="plain",
        filename=b64_name,
    )

    try:
        if use_ssl:
            ctx = ssl.create_default_context()
            with smtplib.SMTP_SSL(host, port, context=ctx, timeout=60) as s:
                s.login(conf["SMTP_USER"], conf["SMTP_PASS"])
                s.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=60) as s:
                s.ehlo()
                s.starttls(context=ssl.create_default_context())
                s.ehlo()
                s.login(conf["SMTP_USER"], conf["SMTP_PASS"])
                s.send_message(msg)
        log(f"email terkirim ke {conf['MAIL_TO']} ({tar_path.name})")
        return True
    except Exception as e:  # noqa: BLE001
        log(f"GAGAL kirim email: {type(e).__name__}: {e}")
        return False


def main() -> int:
    if not DOCROOT.exists():
        log(f"ERROR: {DOCROOT} tidak ada")
        return 1
    try:
        tar_path = make_archive()
        log(f"arsip dibuat: {tar_path} ({tar_path.stat().st_size / 1024:.0f} KB)")
    except Exception as e:  # noqa: BLE001
        log(f"GAGAL membuat arsip: {type(e).__name__}: {e}")
        return 1

    rotate()
    send_email(tar_path, load_conf())
    return 0


if __name__ == "__main__":
    sys.exit(main())
