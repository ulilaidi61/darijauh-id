# WORKFLOW POSTING SOSIAL — DARI JAUH (draft-first)

Dokumen ini adalah SOP operasional. Dipakai bersama skill `postproxy` (terpasang di
`/root/.hermes/skills/postproxy/`) dan MCP server `postproxy` di Hermes.

## Prinsip: draft dulu, tayang setelah approval

Tidak ada konten yang tayang tanpa persetujuan eksplisit Ulil di chat Telegram.
Alur tetap:

```
Ulil kirim topik/link di Telegram
  -> Hermes susun draft (FB / IG / Threads, versi per platform)
  -> Hermes kirim draft ke chat untuk approval
  -> Ulil balas: "tayang" / "setuju" / "ubah: <catatan>"
  -> Hermes publish via Postproxy
  -> Hermes cek hasil publish + komentar 1-2 jam kemudian
```

## Endpoint yang dipakai

| Kebutuhan | Endpoint |
|---|---|
| Lihat akun terhubung | `GET /api/profiles` |
| Lihat group | `GET /api/profile_groups` |
| Placements (page_id FB) | `GET /api/profiles/:id/placements` |
| Buat draft | `POST /api/posts` (tanpa `queue_id`, `publish_at`) |
| Jadwalkan | `POST /api/posts` + `queue_id` + `queue_priority` |
| Publikasikan draft | `POST /api/posts/:id/publish` |
| Ubah draft | `PATCH /api/posts/:id` |
| Hapus dari platform | `POST /api/posts/:id/delete_on_platform` |
| Daftar komentar | `GET /api/posts/:post_id/comments?profile_id=...` |
| Balas komentar | `POST /api/posts/:post_id/comments?profile_id=...` |
| Hide komentar | `POST /api/posts/:post_id/comments/:id/hide` |
| Statistik | `GET /api/posts/stats?post_ids=...&profiles=facebook` |

Base URL: `https://api.postproxy.dev` · Auth: `Authorization: Bearer $MCP_POSTPROXY_API_KEY`

MCP server (dipakai Hermes langsung): `https://mcp.postproxy.dev/mcp`

## Aturan per platform

**Facebook Page**
- Target `page_id` wajib pada setiap post; ambil dari `placements`.
- Feed post boleh tanpa media. Reels butuh video, maks 90 detik.
- Story butuh media minimal 500x500 px.
- Link post native: FACEBOOK scraping Open Graph situs — pastikan `og:title`,
  `og:description`, `og:image` sudah benar di `build_site.py`.
- Komentar: tulis bersifat async (`pending` -> `published`/`failed`).

**Instagram**
- Wajib akun Business atau Creator. Akun personal tidak didukung.
- Koneksi bisa via Instagram Login (default) atau Facebook Login (`onboarding: "facebook"`)
  bila IG tertaut ke Page yang dikelola.
- Feed post butuh media. Caption memotong hashtag setelah 30 karakter (batas IG).

**Threads**
- Maksimal 500 karakter per post.
- Mendukung rantai post (thread chains).
- Tidak ada DM API. Komentar: list, reply, hide.

## Batas kuota (verifikasi 2026-12-03)

- Free plan: **10 post per bulan**, tanpa kartu kredit. Cukup untuk uji coba, tidak
  cukup untuk jadwal penuh.
- Batas platform tetap berlaku: X/Twitter 20 post per 24 jam per akun.
- Hourly soft limit per profil: Starter 5/jam, Scale 10/jam, Enterprise 15/jam.
- Plan berbayar mulai $17/bulan (Agentic, per profil, 5 profil termasuk).

Jadwal `JADWAL_POSTING.md` = 3-4 post/minggu = **12-16 post/bulan** -> melebihi free tier.
Solusi: pakai free tier untuk post berlink (prioritas), sisanya tetap manual lewat
Meta Business Suite, atau naik ke plan $17/bulan.

## Sandbox

Semua plan termasuk sandbox mode: Request dengan `sandbox: true` tidak menyentuh
akun sosial asli dan tidak memakai kuota. Selalu uji payload baru di sandbox dulu
sebelum publish ke akun asli.

## Status post

- Post-level: `draft`, `processing`, `processed`, `scheduled`
- Platform-level: `processing`, `published`, `failed`, `failed_waiting_for_retry`, `deleted`

`failed_waiting_for_retry` = masih dicoba. `failed` = gagal permanen -> cek log,
biasanya token OAuth kedaluwarsa (Meta token user = 60 hari) -> rekoneksi profil.

## Pemeliharaan token

Token Meta dari OAuth punya masa berlaku:

- User token: 60 hari (long-lived)
- Page token turunan user token: **tidak kedaluwarsa**, asal rantai
  derivasinya benar (Postproxy sudah tangani ini).

Kalau posting gagal massal tanpa sebab jelas, cek `expires_at` di `GET /api/profiles`,
kemudian rekoneksi akun lewat dashboard Postproxy.

## Kalau tidak ada key

`/root/sites/blog/set_postproxy_key.sh` menyimpan key ke `/root/.hermes/.env`
(variabel `MCP_POSTPROXY_API_KEY`, mode 600) dan mendaftarkan MCP server.
Jangan pernah menulis key di chat atau di file arsip backup.
