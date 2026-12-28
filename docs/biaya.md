# Biaya

[← README](../README.md)

> [!IMPORTANT]
> Tarif di bawah dicatat pada Desember 2026 untuk Omni 1.2 Flash. Bila layar Flow menunjukkan angka lain, percayai layarnya dan perbarui `kredit()` di [`umum.py`](../skills/video-ps2/scripts/umum.py).

## Rumus kredit Flow

| Resolusi | Detik 1-10 | Detik 11 ke atas |
|---|---|---|
| 360p | 1 per detik | 2 per detik |
| 720p | 3 per detik | 6 per detik |

- Panjang klip dibulatkan ke atas ke detik penuh, paling pendek 3 detik.
- Contoh: klip 5 detik di 360p = 5 kredit; di 720p = 15. Klip 12 detik di 360p = 10 + 2 × 2 = 14.

Alat menghitungnya untuk seluruh episode, dan hanya untuk klip yang belum ada:

```bash
uv run --no-project skills/video-ps2/scripts/ps2.py cek contoh/komedi-dua-ribu
```

## Contoh

| Contoh | Gambar | Klip | Kredit Flow |
|---|---|---|---|
| Dokumenter, 59,5 detik | 16 | 16 | 68 di 360p |
| Komedi, 27 detik | 5 | 6 | 36 di 360p |
| Kota, 14,7 detik | 8 | 8 | 72 di 720p |

Di luar itu ada kredit AI Figma untuk setiap gambar, termasuk ulangan. Skill membatasi ulangan paling banyak 2 gambar per episode tanpa bertanya lagi.

## Cara menghemat

1. **Jangan melewatkan persetujuan gambar.** Gambar yang cacat menghasilkan klip yang cacat.
2. **Uji satu atau dua klip dulu**, terutama yang ada wajah dan tangannya.
3. **Pakai gambar diam** untuk peta, dokumen, dan benda: `"diam": true` tidak memakai kredit.
4. **Tetap di 360p** untuk dokumenter dan komedi. Gambarnya memang sengaja bergaya resolusi rendah.
5. **Hindari klip di atas 10 detik**, karena detik selanjutnya dua kali lipat.
6. **Pakai lagi gambar sudut** komedi dari episode sebelumnya.
7. **Coba perbaikan tanpa kredit**: `mulai`, `potong`, dan `volume_klip` sebelum membuat klip baru.
