# Dokumenter

Satu pertanyaan sejarah dijawab dalam semenit. Tanpa musik atau dialog.

**Susunan:** pertanyaan yang menyebut siapa, di mana, kapan (1 shot) · keadaan lama (2-6) · "tetapi" (2-4) · akibat, dari yang terbanyak (3-5) · hari ini, yang menjawab pertanyaan pertama (1-3).

- Satu kalimat aktif 5-12 kata per shot, disambung "tetapi" atau "maka". Istilah asing dijelaskan di kalimat yang sama.
- **Ikuti satu wajah** sampai akhir, dan **tanam satu benda** di shot pertama yang artinya dibalik di akhir. Tokoh fiktif jangan disebut orang nyata.
- Kalimat terpenting diberi `jeda` 0,5.

**Fakta.** Cari angka sebelum menulis kalimat, dan buka halaman sumbernya; ringkasan pencarian bukan sumber. Angka yang berselisih dibulatkan dengan "sekitar". Simpan satu tabel di `EP/naskah.md`: shot, klaim, tautan, kuat/sedang/lemah. Yang lemah dicek atau dilunakkan sebelum narasi direkam. Gedung, seragam, bendera, dan umur tokoh harus cocok dengan tahunnya.

```json
{"mode": "dokumenter", "judul": "...",
 "narator": {"suara": "Enzo", "style": "warm Indonesian storyteller telling a true story to a friend, natural and conversational, lively intonation with gentle rises and falls, curious, emotionally involved, flowing pace, native Indonesian pronunciation, never robotic or like a newsreader"},
 "tokoh": {"ibu": "the MOTHER (Sundanese, 32, round face, black hair in a low bun, faded mustard kebaya, dark brown batik sarong)"},
 "shot": [{"narasi": "Maret 1946, kenapa Bandung dibakar oleh orangnya sendiri?", "ucapan": "Maret sembilan belas empat puluh enam, ...", "durasi": 5,
           "adegan": "... {ibu} ...", "hindari": "Exactly one person.", "aksi": "...", "kamera": "very slow push in, straight ahead"}]}
```

`ucapan` hanya bila berbeda dari layar. Umur berbeda berarti entri `tokoh` baru. Opsional: `jeda`, `mulai`, `diam`, `musik`. Teks tampil di 74-82% tinggi gambar.

**Urutan khusus.** Tepat setelah persetujuan 1 jalankan `KIT halaman EP --buka`: isinya kartu narasi, jadi pengguna merekam di AI Studio (harus diunduh, tidak tersimpan) sementara kamu membuat gambar. `KIT beres EP` memotong rekaman, menyamakan durasi, dan membuka kartu klip bila gambarnya sudah ada. Bila ia menulis PERIKSA, minta rekaman ulang. Suara bawaan Enzo, cadangan Zali. `KIT rakit EP --pratinjau` memakai gambar diam.
