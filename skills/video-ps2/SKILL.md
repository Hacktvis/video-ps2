---
name: video-ps2
description: Membuat video pendek 9:16 bergaya cutscene game PlayStation 2 dari ide sampai MP4, dengan gambar Figma dan klip Google Flow. Tiga mode - dokumenter (sejarah atau penjelasan dengan satu narator), komedi (skit atau serial berdialog dengan tokoh tetap), kota (rasanya sebuah tempat, satu kalimat, mengikuti lagu). Pakai untuk Reels, TikTok, atau Shorts bergaya PS2 atau game lawas, "apa yang terjadi pada ...", "kenapa dulu ...", skit, episode berikutnya, "siapa bilang ... cuma ...", "rasanya jadi/di ...", dan untuk melanjutkan episode yang ada, walaupun "PS2" tidak disebut. Bukan untuk adegan game dengan HUD dari kode (skill ps2).
---

# Video PS2

Setiap gambar 9:16 menjadi bingkai pertama satu klip. Baca **satu** berkas mode, lalu mulai:

| Mode | Kapan | Bentuk |
|---|---|---|
| `references/dokumenter.md` | sejarah, "kenapa dulu" | narator, 14-18 shot, sekitar 60 dtk |
| `references/komedi.md` | skit, serial | dialog, 12-16 shot dari 3-5 gambar, sekitar 30 dtk |
| `references/kota.md` | rasa sebuah tempat | satu kalimat, 8 shot, lagu, sekitar 14 dtk |

Mulai setiap perintah Bash dengan `KIT(){ uv run -q --no-project "<folder skill>/scripts/ps2.py" "$@"; }`. Di PowerShell: `function KIT { uv run -q --no-project "<folder skill>/scripts/ps2.py" @args }`. `EP` = `episode/<nama>` di folder kerja.

## Alur

1. **Tulis** `EP/episode.json` menurut skema di berkas mode. `KIT cek EP` sampai tanpa MASALAH.
2. **PERSETUJUAN 1: naskah dan anggaran.** Satu tabel naskah, hal yang lemah atau improvisasi, jumlah gambar + 2 cadangan, kredit Flow dari `cek`. Tanyakan sekalian semua yang belum jelas.
3. **Gambar.** `KIT prompt EP` mencetak adegan yang belum ada gambarnya dan satu EKOR. Buat satu file Figma per episode, lalu panggil `generate_image` untuk semuanya dalam satu giliran: `gpt-image-2.5-sunburst`, 1152x2048, isi `adegan + EKOR`. `KIT unduh EP id=URL id=URL ...` menyimpan dan membuat lembar periksa. Ulang sendiri yang cacat dalam batas 2 cadangan.
4. **PERSETUJUAN 2: gambar.** Tunjukkan satu lembar itu dan sebutkan yang masih kurang. Setelah ini gambar terkunci, karena klip jauh lebih mahal.
5. **Klip.** `KIT halaman EP --buka`. Pengguna mengirim di Flow dan mengunduh.
6. `KIT beres EP` mengambil unduhan baru, membuat lembar klip, dan merakit `hasil.mp4` bila sudah lengkap. Lihat `periksa/klip.png` dan `periksa/hasil.png`, perbaiki yang perlu, serahkan.

Di antara dua persetujuan kerjakan terus tanpa bertanya. Berhenti hanya bila anggaran akan terlampaui atau giliran pengguna. Jangan menulis prompt Flow di percakapan, jangan membaca `salin.html`, dan lihat satu lembar per tahap; perbesar hanya yang meragukan (`KIT lihat EP klip 03`).

## Menulis gambar dan gerak

`adegan` (Inggris, 60-110 kata): tempat dan waktu, benda depan, tokoh dan arah pandang, latar, tinggi kamera. **Sebut warna setiap bidang besar.** Jumlah orang dan larangan di `hindari`.

- Tokoh dikenali dari baju dan siluet; `rupa` ditulis sama persis setiap kali, karena Figma hanya menerima teks.
- Benda dan makanan lokal dijelaskan bentuk dan ukurannya, bukan hanya namanya.
- Dari belakang, tangan kanan ada di sisi kanan gambar. Hindari orang kedua yang terpotong di tepi.
- Kata bleached, haze, bloom, dan glare membuat gambar pucat.
- Periksa jari, wajah (bersudut, mata kecil), baju, benda khas, tahun, dan tulisan acak.

`aksi`: satu gerak kecil yang cocok dengan gambar yang **sudah jadi**, dan sebutkan yang diam. Aman: menoleh sedikit, kain, daun, asap, berjalan dari belakang, kendaraan lurus. Rawan: memakai, melepas, mengoper benda.
`kamera`: `very slow push in, straight ahead` · `almost static, a very slight drift forwards` (atau `backwards`) · `follows slowly behind them at a constant distance` · `moves forward together with the boat, looking straight ahead`. Jangan memutar.

`"diam": true` membuat klip dari gambarnya tanpa kredit: peta, dokumen, benda. Perbaikan tanpa kredit: `mulai`, `potong: [atas, bawah]`, `volume_klip`. Ulang klip hanya bila cacatnya di tengah atau di wajah.

## Bukan bagianmu

- **Mendengar.** Laporkan ukuran saja; minta pengguna menilai suara dan musik.
- **Mengirim di Flow.** Panel browser Claude ditolak dengan "unusual activity", browser pengguna berhasil. Jangan diakali atau diulang.
- Syarat layanan dan dialog simpan. Meniru orang nyata tanpa izin, tokoh game, merek, atau logo.
- Lagu milik orang lain bisa dibisukan saat diunggah; ingatkan sekali.

Tarif (Des 2026): 360p 1 kredit/dtk, 720p 3, dua kali lipat mulai detik ke-11, klip terpendek 3 dtk. Bila layar berbeda dari catatan ini, percayai layarnya dan perbarui catatannya.
