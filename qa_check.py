#!/usr/bin/env python3
"""
Cek kualitas batch artikel:
- jumlah kata
- placeholder tersisa
- karakter korup (CJK/Cyrillic nyasar)
- heading H1 ada
- minimal 3 blok gambar
- memuat kata kunci fokus
"""
import pathlib
import re
import sys

ART = pathlib.Path("/root/sites/blog/articles")

FOCUS = {
    "01-shared-vs-vps-vs-cloud.md": ["shared hosting", "vps", "cloud"],
    "02-memilih-hosting-indonesia.md": ["memilih hosting", "hosting indonesia"],
    "03-migrasi-hosting-tanpa-downtime.md": ["migrasi", "hosting"],
    "04-vps-vs-shared-untuk-bot-telegram.md": ["vps", "bot telegram"],
    "05-domain-my-id-vs-com.md": ["my.id", ".com"],
    "06-pasang-tailscale-armbian.md": ["tailscale", "armbian"],
    "07-static-ip-networkmanager.md": ["networkmanager", "ip statis"],
    "08-install-docker-armbian.md": ["docker", "armbian"],
    "09-nginx-ssl-letsencrypt.md": ["nginx", "let's encrypt"],
    "10-bot-docker-systemd.md": ["systemd", "docker"],
    "11-backup-cron-rsync.md": ["cron", "rsync"],
    "12-percepat-wordpress-shared-hosting.md": ["wordpress", "shared hosting"],
    "13-core-web-vitals.md": ["core web vitals", "lcp"],
    "14-troubleshooting-vps.md": ["troubleshooting", "vps"],
    "15-proxy-vpn-tailscale.md": ["proxy", "vpn", "tailscale"],
    "16-keamanan-vps.md": ["firewall", "fail2ban"],
    "17-plugin-wordpress-wajib.md": ["plugin", "wordpress"],
    "18-email-profesional-domain.md": ["email", "domain"],
    "19-sitemap-search-console.md": ["sitemap", "search console"],
    "20-monetisasi-adense-affiliate.md": ["adsense", "affiliate"],
    "21-cloudflare-tunnel-stb.md": ["cloudflare tunnel", "stb"],
    "22-domain-di-cloudflare.md": ["domain", "cloudflare"],
    "23-arsitektur-blog-statis.md": ["blog statis", "markdown"],
    "29-cloudflare-cdn-cache.md": ["cloudflare", "cache"],
    "30-roadmap-monetisasi.md": ["roadmap", "monetisasi", "adsense"],
}

# Skrip non-Latin = sinyal korup generatif
CORRUPT = re.compile("[Ѐ-ӿ一-鿿぀-ヿ가-힯฀-๿԰-֏֐-׿؀-ۿ]")

def check(p: pathlib.Path) -> dict:
    t = p.read_text(encoding="utf-8")
    words = len(t.split())
    # strip fenced code blocks before counting headings / keywords
    t_nocode = re.sub(r"```.*?```", "", t, flags=re.S)

    res = {
        "words": words,
        "placeholder": re.findall(r"\{\{[^}]+\}\}", t),
        "corrupt": sorted(set(CORRUPT.findall(t))),
        "h1": len(re.findall(r"^#\s+\S", t_nocode, re.M)),
        "h2": len(re.findall(r"^##\s+\S", t_nocode, re.M)),
        "imgs": len(re.findall(r"\*\*Gambar \d+", t)),
        "meta": bool(re.search(r"^>\s*\*\*Meta:", t, re.M)),
        "konsimpulan": bool(re.search(r"^##\s*Kesimpulan", t, re.M)),
    }
    low = t_nocode.lower()
    kws = FOCUS.get(p.name, [])
    res["kw_missing"] = [k for k in kws if k not in low]
    return res

def main() -> None:
    files = sorted(ART.glob("*.md"))
    if not files:
        sys.exit("Tidak ada artikel ditemukan di %s" % ART)

    problems = 0
    total_words = 0
    print(f"{'FILE':<45}{'WORDS':>6}{'H2':>4}{'IMG':>5}  STATUS")
    print("-" * 90)
    for f in files:
        r = check(f)
        total_words += r["words"]
        issues = []
        if r["words"] < 700:
            issues.append("pendek")
        if r["words"] > 1500:
            issues.append("terlalu panjang")
        if r["placeholder"]:
            issues.append(f"placeholder {r['placeholder']}")
        if r["corrupt"]:
            issues.append(f"KORUP {r['corrupt']}")
        if r["h1"] != 1:
            issues.append(f"h1={r['h1']}")
        if r["imgs"] < 3:
            issues.append(f"gambar={r['imgs']}")
        if not r["meta"]:
            issues.append("meta hilang")
        if not r["konsimpulan"]:
            issues.append("tanpa kesimpulan")
        if r["kw_missing"]:
            issues.append(f"kw hilang {r['kw_missing']}")

        status = "OK" if not issues else " | ".join(issues)
        if issues:
            problems += 1
        print(f"{f.name:<45}{r['words']:>6}{r['h2']:>4}{r['imgs']:>5}  {status}")

    print("-" * 90)
    print(f"Total: {len(files)} artikel, {total_words} kata, {problems} artikel perlu perbaikan")
    sys.exit(1 if problems else 0)

if __name__ == "__main__":
    main()
