# Botrender: panduan untuk AI

Repo ini berisi bot Orca yang merender pekerjaan beberapa tim di Google Colab lewat Ego Browser. Ini paket bot, bukan aplikasi yang di-build.

## Konteks

- Tiap tim punya akun Google sendiri, biasanya dengan Google AI Pro. **Satu tim = satu profil Ego Browser = satu akun Google.** Akun satu tim tidak pernah dipakai untuk tim lain, termasuk saat kuotanya habis.
- Pemilik memberi perintah seperti "render ini di Tim 1". Bot membuka profil tim itu, memeriksa akun, memilih GPU terbaik yang tersedia, merender, lalu melaporkan hasilnya.
- Dashboard lokal menyimpan pemetaan tim, antrean, dan urutan GPU. Dashboard hanya mencatat; yang merender adalah bot.

## Peta file

| File | Isi |
| --- | --- |
| `SOUL.md` | Peran, cara kerja, dan larangan bot |
| `skills/dashboard-render/SKILL.md` | Alur render langkah demi langkah. Baca sebelum merender |
| `skills/dashboard-render/server.py` | Server lokal, hanya pustaka standar Python |
| `skills/dashboard-render/index.html` | Tampilan dashboard, satu file tanpa build |
| `skills/dashboard-render/database.example.json` | Database awal yang kosong |
| `skills/dashboard-render/database.json` | Data asli. Dibuat otomatis, tidak masuk git |

## Memasang ke bot Orca

Lakukan ini bila pemilik Anda meminta memasang bot dari repo ini. "Home" adalah folder bot Anda sendiri.

1. Clone repo ke folder sementara, bukan ke dalam home.
2. Salin folder `skills/dashboard-render` ke `skills/dashboard-render` di home. Kalau di sana sudah ada `database.json`, jangan ditimpa.
3. Gabungkan isi `SOUL.md` repo ke `SOUL.md` di home tanpa menghapus aturan yang sudah ada. Sesuaikan nama bot dan jumlah tim.
4. Jangan menyalin `AGENTS.md` dan `CLAUDE.md` ke home. Orca menulis kedua file itu sendiri.
5. Periksa `python --version` (3.9 ke atas) dan `ego-browser skill`. Kalau salah satunya tidak ada, beri tahu pemilik.
6. Jalankan `python server.py` di latar belakang dari folder skill, lalu buka http://127.0.0.1:4780.
7. Isi daftar profil Ego lewat `/api/profil`. Caranya ada di `SKILL.md`.
8. Minta pemilik memberi email Google dan profil Ego tiap tim. Jangan menebak pasangan tim dan akun, dan jangan meminta kata sandi.

## API dashboard

`GET /api/db` mengembalikan seluruh database. Lainnya `POST` dengan `Content-Type: application/json`, dan mengembalikan database terbaru atau `{"error": "..."}`.

| Endpoint | Body |
| --- | --- |
| `/api/tim` | `id`, `nama`, `email`, `profileId` (kirim semuanya; yang kosong akan dikosongkan) |
| `/api/render` | `tim` (angka), `judul`, `sumber` |
| `/api/render/ubah` | `id`, lalu `status`, `gpu`, `hasil`, `catatan` seperlunya |
| `/api/render/hapus` | `id` |
| `/api/gpu` | `urutan`: semua nama GPU, terbaik lebih dulu |
| `/api/profil` | `profil`: daftar `{id, nama}` |

Status render: `antre`, `jalan`, `selesai`, `gagal`.

## Aturan saat mengubah repo

- Jangan pernah commit `database.json`, email, nama profil, atau kata sandi.
- Pertahankan penolakan akun ganda di `update_team` dan akses yang hanya dari `127.0.0.1`.
- Tanpa dependensi tambahan. Teks tampilan berbahasa Indonesia.
