#! /usr/bin/env bash
# Build script: gabungkan artikel menjadi satu bundle zip + site structure
set -euo pipefail
cd /root/sites/blog

echo "== Cek jumlah artikel =="
ls articles/*.md | wc -l

echo "== Hitung kata per artikel =="
for f in articles/*.md; do
  w=$(wc -w < "$f")
  printf "%-45s %5d kata\n" "$(basename "$f")" "$w"
done

echo "== Deteksi placeholder yang belum terisi =="
grep -n "{{" articles/*.md || echo "  (bersih, tidak ada {{placeholder}})"
