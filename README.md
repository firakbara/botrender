# Botrender

Bot [Orca](https://github.com/stablyai/orca) untuk merender pekerjaan beberapa tim di Google Colab. Setiap tim memakai akun Google miliknya sendiri, dan bot memilih GPU terbaik yang tersedia di akun itu.

Contoh perintah ke bot:

> Render ini di Tim 1: (link notebook Colab)

## Yang dilakukan bot

1. Membuka profil Ego Browser milik tim tersebut.
2. Memastikan email yang login di Colab cocok dengan data tim. Kalau tidak cocok, bot berhenti dan bertanya.
3. Mengecek langganan dan GPU yang tersedia, lalu memilih yang terbaik. Urutan awalnya G4, H100, A100, L4, T4, dan bisa diubah.
4. Merender, mencatat di dashboard, mengirim hasil, lalu memutus runtime.

## Yang dibutuhkan

- Orca, dengan satu bot baru
- Ego Browser (ego lite) dan skill `ego-browser`
- Python 3.9 atau lebih baru
- Satu profil Ego Browser untuk tiap tim, sudah login ke akun Google tim itu

GPU selain T4 biasanya membutuhkan langganan berbayar, seperti Google AI Pro, dan unit komputasi yang masih tersisa. Google tidak menjamin GPU tertentu selalu tersedia.

## Memasang

Buat bot baru di Orca, lalu kirim pesan ini kepadanya:

```text
Pasang dirimu dari https://github.com/firakbara/botrender
Baca AGENTS.md di repo itu dan ikuti bagian "Memasang ke bot Orca".
```

Setelah terpasang, beri tahu bot akun tiap tim. Jangan kirim kata sandi.

```text
Tim 1 = nama profil Ego = email@gmail.com
```

## Dashboard

Alamatnya http://127.0.0.1:4780 dan hanya bisa dibuka dari komputer yang menjalankannya. Kalau tidak terbuka:

- **Windows:** klik dua kali `Buka Dashboard.bat` di `skills/dashboard-render`.
- **macOS atau Linux:** jalankan `python3 server.py` di folder yang sama.

Akun tim, antrean render, dan urutan GPU bisa diubah dari dashboard. Email atau profil yang sudah dipakai satu tim akan ditolak untuk tim lain.

## Data pribadi

Data tim disimpan di `database.json` di komputer Anda. File itu sudah masuk `.gitignore`, jadi tidak ikut terunggah. Kata sandi tidak disimpan di mana pun.

## Batasan

- Pemilihan GPU sudah dites di akun gratis (T4). Render sungguhan dan GPU berbayar belum dites.
- Google melarang memakai banyak akun untuk mengakali batas Colab. Pakai akun tiap tim hanya untuk pekerjaan tim itu. Lihat [FAQ Colab](https://research.google.com/colaboratory/faq.html).

## Untuk AI

Konteks, peta file, API, dan langkah pemasangan ada di [AGENTS.md](AGENTS.md).
