# Contoh

[← README](../README.md)

Satu naskah lengkap untuk tiap mode. Gambar, klip, dan suaranya tidak disertakan, jadi alat akan menghitung semuanya sebagai "belum ada".

| Folder | Mode | Keterangan |
|---|---|---|
| [`dokumenter-jawa-suriname`](dokumenter-jawa-suriname) | dokumenter | sudah dibuat penuh; `naskah.md` memuat sumber setiap klaim |
| [`kota-gresik`](kota-gresik) | kota | sudah dibuat penuh; lagunya tidak disertakan karena milik orang lain |
| [`komedi-dua-ribu`](komedi-dua-ribu) | komedi | naskah dua tokoh dalam format baru; versi pertamanya dibuat dalam format 4:3 yang lama |

Periksa naskah dan kreditnya:

```bash
uv run --no-project skills/video-ps2/scripts/ps2.py cek contoh/komedi-dua-ribu
```

Lihat perintah gambarnya:

```bash
uv run --no-project skills/video-ps2/scripts/ps2.py prompt contoh/kota-gresik 01 06
```

Untuk membuat videonya sendiri, salin foldernya ke `episode/` di folder kerja Anda, lalu katakan kepada Claude: "lanjutkan episode kota-gresik".
