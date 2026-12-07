#!/usr/bin/env python3
"""
Generator halaman legal untuk situs AdSense-ready.

Ganti placeholder di file config.json, lalu jalankan:
    python3 generate.py

Output: file .html hasil substitusi di folder ./out/
"""

import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
CONFIG = HERE / "config.json"
SRC = HERE
OUT = HERE / "out"

REQUIRED = [
    "NAMA_SITUS", "URL_SITUS", "TANGGAL", "EMAIL", "NAMA_PEMILIK",
    "PROFESI", "NICH", "KOTA", "ALAMAT / KOTA",
]


def load_config() -> dict:
    if not CONFIG.exists():
        sys.exit(f"ERROR: {CONFIG} belum ada. Salin config.example.json -> config.json lalu isi.")
    with CONFIG.open(encoding="utf-8") as f:
        cfg = json.load(f)

    missing = [k for k in REQUIRED if not str(cfg.get(k, "")).strip()]
    if missing:
        sys.exit(f"ERROR: placeholder kosong di config.json: {', '.join(missing)}")

    url = str(cfg["URL_SITUS"]).rstrip("/")
    cfg["URL_SITUS"] = url
    return cfg


def substitute(text: str, cfg: dict) -> str:
    """Ganti {{PLACEHOLDER}} dengan nilai dari config. Placeholder tak dikenal dibiarkan."""
    def repl(m):
        key = m.group(1).strip()
        val = cfg.get(key)
        return str(val) if val not in (None, "") else m.group(0)
    return re.sub(r"\{\{([^}]+)\}\}", repl, text)


def main() -> None:
    cfg = load_config()
    OUT.mkdir(exist_ok=True)

    pages = sorted(SRC.glob("*.html"))
    if not pages:
        sys.exit("ERROR: tidak ada file .html sumber ditemukan.")

    for page in pages:
        raw = page.read_text(encoding="utf-8")
        out = substitute(raw, cfg)
        dest = OUT / page.name
        dest.write_text(out, encoding="utf-8")

        leftover = re.findall(r"\{\{([^}]+)\}\}", out)
        if leftover:
            print(f"  PERHATIAN {page.name}: placeholder belum terisi -> {sorted(set(leftover))}")
        print(f"  OK {dest} ({len(out)} byte)")

    # Checklist cepat
    print("\nChecklist:")
    for p in OUT.glob("*.html"):
        body = p.read_text(encoding="utf-8").lower()
        checks = {
            "<title>": "<title>" in body,
            "meta description": 'name="description"' in body,
            "canonical": 'rel="canonical"' in body,
            "h1": "<h1" in body,
            "bahasa id": 'lang="id"' in body,
            "tanpa placeholder": "{{" not in body,
        }
        missing = [k for k, v in checks.items() if not v]
        status = "OK" if not missing else f"PERLU: {', '.join(missing)}"
        print(f"  {p.name}: {status}")

    print(f"\nSelesai. Upload isi folder {OUT} ke document root hosting (public_html).")


if __name__ == "__main__":
    main()
