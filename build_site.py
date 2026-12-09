#!/usr/bin/env python3
"""
Generator situs statis dari artikel Markdown.
Output: /root/sites/blog/site/
  - index.html (daftar artikel per klaster)
  - <slug>.html (halaman artikel, dengan markdown -> HTML)
  - about.html, contact.html, privacy-policy.html, disclaimer.html (dari legal-pages/out)
  - sitemap.xml
  - robots.txt
"""
import html
import pathlib
import re
import shutil
import subprocess
import sys
import datetime

# Path relatif ke lokasi skrip -> portabel (jalan lokal maupun di CI GitHub Actions)
ROOT = pathlib.Path(__file__).resolve().parent
ART = ROOT / "articles"
OUT = ROOT / "site"
NL = chr(10)
LEGAL = ROOT / "legal"

SITE_NAME = "Dari Jauh"          # <-- ganti
BASE_URL = "https://darijauh.id"  # <-- ganti
AUTHOR = "Ulil Aidi"                  # <-- ganti

CLUSTERS = [
    (1, 5, "Fundamentals & Decision", "Membandingkan opsi hosting dan memahami keputusan dasar sebelum beli."),
    (6, 11, "Setup Praktis", "Tutorial langkah demi langkah, bisa langsung disalin."),
    (12, 16, "Optimasi & Troubleshooting", "Mengenal diagnosa masalah performa dan keamanan server."),
    (17, 20, "WordPress & Monetisasi", "Situs, konten, dan cara menghasilkannya dari-traffic."),
    (21, 30, "Server Rumah & Blog", "Mengelola blog dan server dari STB di rumah: tunnel, domain, monitoring, dan CDN."),
    (31, 35, "STB Bekas Jadi Server", "Mengubah STB dan TV box bekas jadi server kecil, hemat listrik, dan berguna sehari-hari."),
]


def md_to_html(md: str) -> str:
    """Konversi Markdown subset ke HTML (heading, bold, italic, code, list, table, quote, hr)."""
    out = []
    lines = md.split("\n")
    i = 0
    in_code = False
    in_list = False
    in_table = False

    def close_list():
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    def close_table():
        nonlocal in_table
        if in_table:
            out.append("</tbody></table>")
            in_table = False

    def inline(s: str) -> str:
        s = html.escape(s, quote=False)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
        return s

    while i < len(lines):
        ln = lines[i]

        # code block
        if ln.strip().startswith("```"):
            close_list(); close_table()
            if in_code:
                out.append("</code></pre>")
                in_code = False
            else:
                out.append("<pre><code>")
                in_code = True
            i += 1
            continue
        if in_code:
            out.append(html.escape(ln))
            i += 1
            continue

        # table
        if ln.strip().startswith("|") and ln.strip().endswith("|"):
            close_list()
            if not in_table:
                cells = [c.strip() for c in ln.strip().strip("|").split("|")]
                out.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in cells) + "</tr></thead><tbody>")
                in_table = True
                i += 1
                # skip separator
                if i < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i]):
                    i += 1
                continue
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells) + "</tr>")
            i += 1
            continue
        close_table()

        # heading
        m = re.match(r"^(#{1,4})\s+(.*)$", ln)
        if m:
            close_list()
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
            i += 1
            continue

        # hr
        if re.match(r"^\s*---+\s*$", ln):
            close_list()
            out.append("<hr>")
            i += 1
            continue

        # blockquote (meta line)
        if ln.startswith("> "):
            close_list()
            out.append(f"<blockquote>{inline(ln[2:])}</blockquote>")
            i += 1
            continue

        # list
        m = re.match(r"^\s*[-*]\s+(.*)$", ln)
        if m:
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{inline(m.group(1))}</li>")
            i += 1
            continue

        # numbered list
        m = re.match(r"^\s*\d+[.)]\s+(.*)$", ln)
        if m:
            if not in_list:
                out.append("<ul class='ol'>")
                in_list = True
            out.append(f"<li>{inline(m.group(1))}</li>")
            i += 1
            continue

        close_list()

        # paragraph
        if ln.strip():
            out.append(f"<p>{inline(ln.strip())}</p>")
        i += 1

    close_list(); close_table()
    if in_code:
        out.append("</code></pre>")
    return "\n".join(out)


CSS = """
:root{--bg:#0f1115;--card:#171a21;--fg:#e6e8ee;--mut:#9aa3b2;--acc:#4da3ff;--bd:#242832}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.7 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:820px;margin:0 auto;padding:24px 20px}
header{border-bottom:1px solid var(--bd);background:var(--card)}
header .wrap{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;padding-top:14px;padding-bottom:14px}
.brand{font-weight:700;font-size:1.15rem;color:var(--fg)}
nav a{margin-left:16px;font-size:.92rem;color:var(--mut)}
h1{font-size:1.9rem;line-height:1.25;margin:.6em 0 .3em}
h2{font-size:1.35rem;margin:1.6em 0 .5em;border-left:3px solid var(--acc);padding-left:10px}
h3{font-size:1.1rem;margin:1.3em 0 .4em}
h4{font-size:1rem;margin:1.1em 0 .3em;color:var(--mut)}
p{margin:.85em 0}
blockquote{margin:1em 0;padding:.7em 1em;border-left:3px solid var(--acc);background:var(--card);color:var(--mut);font-size:.9em;border-radius:0 6px 6px 0}
pre{background:#0a0c10;border:1px solid var(--bd);border-radius:8px;padding:14px 16px;overflow-x:auto;font-size:.86rem;line-height:1.55}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;background:#1c2029;padding:2px 6px;border-radius:4px;font-size:.88em}
pre code{background:none;padding:0}
table{width:100%;border-collapse:collapse;margin:1.2em 0;font-size:.92rem}
th,td{border:1px solid var(--bd);padding:9px 11px;text-align:left;vertical-align:top}
th{background:var(--card);font-weight:600}
ul{padding-left:1.2em}li{margin:.4em 0}
hr{border:0;border-top:1px solid var(--bd);margin:2em 0}
footer{border-top:1px solid var(--bd);margin-top:3em;padding:1.6em 0;color:var(--mut);font-size:.88rem}
footer a{margin:0 10px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px;margin:1.4em 0}
.card{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:16px}
.card h3{margin:.2em 0 .5em;font-size:1.02rem}
.card p{margin:.4em 0;font-size:.88rem;color:var(--mut)}
.tag{display:inline-block;font-size:.72rem;color:var(--mut);border:1px solid var(--bd);border-radius:99px;padding:2px 9px;margin-bottom:.5em}
img{max-width:100%;height:auto;border-radius:8px;border:1px solid var(--bd)}
.cls{margin:2.2em 0 1em}
.cls h2{margin-bottom:.3em}
.cls .desc{color:var(--mut);font-size:.9rem;margin:.2em 0 .8em}
@media(max-width:600px){h1{font-size:1.5rem}header .wrap{flex-direction:column;align-items:flex-start}}
"""


def slug_from(path: pathlib.Path) -> str:
    return path.stem


def title_from(md: str) -> str:
    m = re.search(r"^#\s+(.*)$", md, re.M)
    return m.group(1).strip() if m else path_safe_title()


def path_safe_title() -> str:
    return "Artikel"


def meta_from(md: str) -> tuple[str, str]:
    m = re.search(r"^>\s*\*\*Meta:\*\*\s*Kata kunci fokus:\s*`([^`]+)`", md, re.M)
    focus = m.group(1) if m else ""
    m2 = re.search(r"Kata kunci pendukung:\s*(.+?)\s*\|", md)
    kw = m2.group(1) if m2 else ""
    return focus, kw



def pub_dates() -> dict:
    """Tanggal publikasi tiap artikel dari commit git pertama (fallback: mtime file)."""
    out = subprocess.run(
        ["git", "-C", str(ROOT), "log", "--diff-filter=A", "--name-only",
         "--format=COMMIT|%ad", "--date=short"],
        capture_output=True, text=True).stdout
    dates, cur = {}, None
    for line in out.splitlines():
        if line.startswith("COMMIT|"):
            cur = line.split("|", 1)[1].strip()
        elif line.strip().startswith("articles/") and line.strip().endswith(".md"):
            dates.setdefault(line.strip(), cur)
    result = {}
    for art in sorted(ART.glob("*.md")):
        key = f"articles/{art.name}"
        iso = dates.get(key)
        if not iso:
            iso = datetime.date.fromtimestamp(art.stat().st_mtime).isoformat()
        result[art.name] = iso
    return result


def build_feed(entries, bodies, dates) -> str:
    """RSS 2.0 feed dari seluruh artikel (urutan terbaru lebih dulu)."""
    def esc(s: str) -> str:
        return html.escape(s, quote=False)

    # urutkan terbaru lebih dulu (standar feed)
    def sort_key(e):
        iso = dates.get(f"{e[1]}.md", "") or "0000-00-00"
        return (iso, e[0])

    items = []
    for num, slug, title, _focus, _kw, desc in sorted(entries, key=sort_key, reverse=True):
        iso = dates.get(f"{slug}.md", "") or datetime.date.today().isoformat()
        stamp = f"{iso}T08:00:00+07:00"
        link = f"{BASE_URL}/{slug}.html"
        body = bodies.get(slug, "")
        items.append(
            "    <item>" + NL
            + f"      <title>{esc(title)}</title>" + NL
            + f"      <link>{link}</link>" + NL
            + f'      <guid isPermaLink="true">{link}</guid>' + NL
            + f"      <pubDate>{stamp}</pubDate>" + NL
            + f"      <description>{esc(desc)}</description>" + NL
            + f"      <content:encoded><![CDATA[{body}]]></content:encoded>" + NL
            + "    </item>"
        )

    head = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/"',
        '     xmlns:atom="http://www.w3.org/2005/Atom">',
        "  <channel>",
        f"    <title>{esc(SITE_NAME)}</title>",
        f"    <link>{BASE_URL}/</link>",
        "    <description>Panduan praktis hosting, VPS, dan self-hosting dalam Bahasa Indonesia.</description>",
        "    <language>id</language>",
        f'    <atom:link href="{BASE_URL}/feed.xml" rel="self" type="application/rss+xml"/>',
        "    <lastBuildDate>" + datetime.datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0700") + "</lastBuildDate>",
    ]
    tail = ["  </channel>", "</rss>", ""]
    return NL.join(head + items + tail)


def page_shell(title: str, desc: str, content: str, extra_head: str = "") -> str:
    # Kalau title sudah memuat SITE_NAME, jangan tambah ganda
    full_title = title if SITE_NAME in title else f"{title} — {SITE_NAME}"
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:type" content="article">
<meta property="og:image" content="{BASE_URL}/assets/og-image.png">
<meta property="og:url" content="{BASE_URL}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc, quote=True)}">
<meta name="twitter:image" content="{BASE_URL}/assets/og-image.png">
<link rel="icon" href="/assets/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/assets/favicon-16.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/style.css">
<link rel="alternate" type="application/rss+xml" title="{SITE_NAME}" href="/feed.xml">
{extra_head}
</head>
<body>
<header><div class="wrap">
  <a class="brand" href="/"><img src="/assets/logo.png" alt="{SITE_NAME}" style="height:36px;vertical-align:middle;margin-right:8px">{SITE_NAME}</a>
  <nav>
    <a href="/">Beranda</a><a href="/about.html">Tentang</a><a href="/contact.html">Kontak</a>
    <a href="/privacy-policy.html">Privasi</a><a href="/disclaimer.html">Disclaimer</a>
  </nav>
</div></header>
<main class="wrap">
{content}
</main>
<footer><div class="wrap">
  <p>&copy; {datetime.date.today().year} {SITE_NAME}. Hak cipta dilindungi.</p>
  <p><a href="/about.html">Tentang</a><a href="/contact.html">Kontak</a><a href="/privacy-policy.html">Kebijakan Privasi</a><a href="/disclaimer.html">Disclaimer</a><a href="/sitemap.xml">Sitemap</a><a href="/feed.xml">RSS</a><a href="https://www.facebook.com/profile.php?id=61596802485259" target="_blank" rel="noopener">Facebook</a></p>
</div></footer>
</body>
</html>"""


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    # copy aset statis (logo, favicon, og-image) bila ada
    ASSETS_SRC = ROOT / "assets"
    if ASSETS_SRC.exists():
        shutil.copytree(ASSETS_SRC, OUT / "assets")

    articles = sorted(ART.glob("*.md"))
    if not articles:
        sys.exit(f"Tidak ada artikel di {ART}")

    entries = []
    bodies = {}
    for p in articles:
        md = p.read_text(encoding="utf-8")
        slug = slug_from(p)
        title = title_from(md)
        focus, kw = meta_from(md)
        num = int(re.match(r"(\d+)", p.name).group(1))

        # buang blok "Gambar N" dari konten (deskripsi gambar, bukan konten)
        body_md = re.sub(r"\*\*Gambar \d+ — .*?\(.*?\)\*\*", "", md)
        body = md_to_html(body_md)

        # meta description dari paragraf pertama (bukan dari keyword)
        m_desc = re.search(r"^>\s*\*\*Meta:.*$", md, re.M)
        after_meta = md.split("\n", 1)[1] if m_desc else md
        after_meta = re.sub(r"\*\*Gambar \d+ — .*?\(.*?\)\*\*", "", after_meta)
        paras = [p.strip() for p in re.split(r"\n\s*\n", after_meta) if p.strip() and not p.strip().startswith("#") and not p.strip().startswith(">")]
        desc_src = paras[0] if paras else title
        desc_src = re.sub(r"\*\*([^*]+)\*\*", r"\1", desc_src)
        desc_src = re.sub(r"`([^`]+)`", r"\1", desc_src)
        desc = re.sub(r"\s+", " ", desc_src)[:158].rstrip(". ") + "."

        html_text = page_shell(title, desc, body)
        (OUT / f"{slug}.html").write_text(html_text, encoding="utf-8")
        entries.append((num, slug, title, focus, kw, desc))
        bodies[slug] = body
        print(f"  {slug}.html")

    # index
    cards = []
    for lo, hi, name, desc_c in CLUSTERS:
        rows = [e for e in entries if lo <= e[0] <= hi]
        if not rows:
            continue
        lis = "\n".join(
            f'<div class="card"><span class="tag">#{e[0]:02d}</span>'
            f'<h3><a href="/{e[1]}.html">{html.escape(e[2])}</a></h3>'
            f'<p>{html.escape(e[5])}</p></div>'
            for e in rows
        )
        cards.append(f'<section class="cls"><h2>{name}</h2><p class="desc">{desc_c}</p><div class="grid">{lis}</div></section>')

    index = page_shell(
        f"{SITE_NAME} — Panduan Hosting, VPS, dan Self-Hosting Indonesia",
        "Panduan praktis hosting, VPS, dan self-hosting dalam Bahasa Indonesia: perbandingan hosting, tutorial setup, optimasi WordPress, dan monetisasi blog.",
        f"<h1>{SITE_NAME}</h1>"
        "<p>Catatan lapangan dari admin yang menjalankan servernya sendiri di rumah: perbandingan hosting, "
        "tutorial setup yang bisa disalin, troubleshooting, dan cara monetize dari blog.</p>"
        + "\n".join(cards),
    )
    (OUT / "index.html").write_text(index, encoding="utf-8")
    (OUT / "style.css").write_text(CSS, encoding="utf-8")

    # legal pages -> bungkus dengan shell situs (nav, footer, canonical)
    if LEGAL.exists():
        for f in sorted(LEGAL.glob("*.html")):
            raw = f.read_text(encoding="utf-8")
            m = re.search(r"<main>(.*?)</main>", raw, re.S)
            body = m.group(1) if m else raw
            m_t = re.search(r"<title>(.*?)</title>", raw, re.S)
            legal_title = html.unescape(m_t.group(1)).strip() if m_t else f.stem
            legal_desc = ""
            m_d = re.search(r'<meta name="description" content="([^"]*)"', raw)
            if m_d:
                legal_desc = html.unescape(m_d.group(1))
            canon = f'<link rel="canonical" href="{BASE_URL}/{f.name}">'
            (OUT / f.name).write_text(
                page_shell(legal_title, legal_desc, body, extra_head=canon), encoding="utf-8"
            )
            print(f"  (legal) {f.name}")

    # file verifikasi Search Console (jangan hilang saat rebuild)
    GSC_FILE = "google078ccc111a7753e4.html"
    (OUT / GSC_FILE).write_text(
        "google-site-verification: google078ccc111a7753e4.html", encoding="utf-8"
    )
    print(f"  (gsc) {GSC_FILE}")

    # sitemap + robots
    today = datetime.date.today().isoformat()
    urls = [f"  <url><loc>{BASE_URL}/</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>"]
    for _, slug, *_ in entries:
        urls.append(f"  <url><loc>{BASE_URL}/{slug}.html</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>")
    for legal in ["about", "contact", "privacy-policy", "disclaimer"]:
        urls.append(f"  <url><loc>{BASE_URL}/{legal}.html</loc><lastmod>{today}</lastmod><changefreq>yearly</changefreq><priority>0.3</priority></url>")
    urls.append(f"  <url><loc>{BASE_URL}/feed.xml</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>0.3</priority></url>")
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"
    (OUT / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    robots = (
        f"User-agent: *\nAllow: /\n\n"
        f"Sitemap: {BASE_URL}/sitemap.xml\n"
    )
    (OUT / "robots.txt").write_text(robots, encoding="utf-8")

    # feed RSS (untuk reader, dan untuk export ke Blogger/Filebeat RSS later)
    dates = pub_dates()
    (OUT / "feed.xml").write_text(build_feed(entries, bodies, dates), encoding="utf-8")
    print(f"  (feed) feed.xml ({len(entries)} item)")

    print(f"\nSelesai: {len(entries)} artikel + {len(CLUSTERS)} klaster -> {OUT}")


if __name__ == "__main__":
    main()
