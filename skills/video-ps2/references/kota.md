# Kota

Delapan momen, satu kalimat, satu lagu. Penonton melihat dua teman, lalu tangannya sendiri yang bergerak.

**Kalimat:** huruf kecil, menggantung dengan "…", paling banyak 80 huruf. Paling kuat bila membantah cap sempit ("siapa bilang gresik cuma pabrik…"), dan shot 01 langsung membantahnya.

**Momen:** 01 pemandangan terkuat, sudah bergerak, mata sendiri · 02 ikon kota, dari belakang · 03 makanan khas, tangan sendiri · 04 alam tenang, dari belakang · 05 kehidupan kecil (anak, hewan), kamera rendah diam · 06 perjalanan senja, mata sendiri · 07 malam ramai, benda khas berpindah tangan · 08 berdua membawa benda itu pulang.

Boleh diubah, asalkan kota dan alam seimbang, waktu maju dari pagi ke fajar, dan melihat berganti dengan mengalami. Cari **benang merah warna** dari tempat itu sendiri (Gresik: merah-kuning-biru dari damar kurung dan mosaik mal). Fajar shot 08 merah muda dan biru pucat, supaya tidak kembar dengan senja shot 06.

**Riset:** ikon, makanan, alam, kampung lama, kerajinan; catat ciri yang bisa digambar. Rupa bangunan jarang tertulis, jadi lihat satu fotonya di browser. Pisahkan fakta dari improvisasi di persetujuan 1.

```json
{"mode": "kota", "judul": "...", "asal": "Javanese", "teks": {"isi": "siapa bilang gresik cuma pabrik…"},
 "tokoh": {"lentera": "damar kurung, a box-shaped four-sided paper lantern, flat painted sides"},
 "shot": [{"judul": "Tiba di Bawean", "durasi": 2.0, "adegan": "First-person view from a small wooden boat ... {tangan} grips the edge ... {kawan} near the bow, seen from behind ...",
           "hindari": "Exactly one hand of the viewer.", "aksi": "...", "kamera": "moves forward together with the boat, looking straight ahead"}]}
```

`{aku}` (baju kuning), `{kawan}` (toska), dan `{tangan}` (kanan, gelang merah) sudah tersedia. Durasi: 2,0 · 1,7 x6 · 2,1. Opsional: `mulai` (0,5), `jenuh` (penguat warna, maks 1.4), `volume_tempat` (0.4), `resolusi` (bawaan 720p). Teks tampil di 23-26% tinggi gambar pada shot 01 dan 02. Lembar gambar menandai yang PUCAT; sasaran rata-rata 0,24-0,32.

**Lagu:** `KIT lagu EP lagu.mp3 --pasang` sebelum `beres`: bas masuk di potongan pertama, potongan mengikuti ketukan. Bila bas tidak pernah masuk, pilih `musik.mulai` sendiri dan katakan ketukannya belum dicocokkan. Tanpa lagu, musik dibuat dari kode. Atur `mulai` tiap shot supaya peristiwanya utuh.
