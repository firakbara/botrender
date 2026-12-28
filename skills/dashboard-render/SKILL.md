---
name: dashboard-render
description: Dashboard, database, dan alur render beberapa tim di Google Colab lewat Ego Browser. Pakai sebelum setiap render, saat mengecek spek GPU terbaik, dan saat akun tim, antrean, atau urutan GPU dilihat atau diubah.
---

# Dashboard render

- Jalankan: `python server.py` di folder ini, lalu http://127.0.0.1:4780 (pemilik: klik dua kali `Buka Dashboard.bat`).
- Data: `database.json` (`tim`, `render`, `gpu`, `profil_ego`). Ini satu-satunya sumber pemetaan tim ke akun. Jangan simpan sandi.
- Ubah data lewat API saat server hidup (POST JSON): `/api/tim`, `/api/render`, `/api/render/ubah`, `/api/render/hapus`, `/api/gpu`. API menolak akun ganda.
- `database.json` dibuat otomatis dari `database.example.json` saat pertama dijalankan. Isinya email tim, jadi jangan pernah diunggah atau dibagikan.
- Isi atau segarkan daftar profil Ego: baca `(await profiles()).profiles` di `ego-browser nodejs`, lalu POST ke `/api/profil` dengan `{"profil":[{"id":"Profile 1","nama":"..."}]}` (`name` dari Ego menjadi `nama`).
- Dashboard hanya mencatat; yang merender adalah bot.

## Merender satu pekerjaan

Jalankan `ego-browser skill` dulu untuk panduan API-nya.

1. Ambil `profileId` dan `email` tim pekerjaan itu. Kosong = berhenti dan tanya pemilik.
2. `createTaskSpace(nama, { profileId })`, buka notebook. Email di tombol `Google Account: ...` harus sama dengan email tim. Beda = berhenti.
3. Cek langganan: `Additional connection options` > `View resources`. "You are not subscribed" atau "zero compute units" = akun gratis, hanya T4. Lapor ke pemilik sebelum merender.
4. Pilih spek terbaik (wajib setiap kali, ketersediaan berubah-ubah): menu Runtime, klik `div:text-is("Change runtime type")`, lalu baca radio berlabel `<nama> GPU`. Yang `disabled` tidak tersedia. Pilih yang pertama tersedia menurut urutan `gpu` di database, aktifkan High-RAM bila ada, lalu `Save`.
5. Tidak dapat saat menyambung = turun satu tingkat di akun yang sama. Jangan pindah akun.
6. Buktikan dengan `!nvidia-smi --query-gpu=name,memory.total --format=csv,noheader`, lalu set status `jalan` dan `gpu`.
7. Selesai: isi `hasil` dan status, lalu `Disconnect and delete runtime` supaya unit tidak terbuang.

Mengisi sel: `page.focus('css:textarea[aria-label="Editor content"]')`, bukan `click` (terhalang toolbar sel), lalu `keyboard.insertText` dan `ControlOrMeta+Enter`. Baca hasilnya dari `page.snapshot()`.
