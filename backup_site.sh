#!/bin/bash
# Backup otomatis website darijauh.id -> kirim email
# Dijalankan cron harian jam 03:15 WIB
set -u

PY=$(command -v python3 || echo /usr/bin/python3)
"$PY" /root/sites/blog/backup_site.py
