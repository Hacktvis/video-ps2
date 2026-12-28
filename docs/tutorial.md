# Tutorial: satu dokumenter dari awal sampai jadi

[← README](../README.md)

Contoh ini mengikuti pembuatan "Orang Jawa di Suriname": 16 shot, 59,5 detik, 68 kredit Flow. Naskahnya ada di [`contoh/dokumenter-jawa-suriname`](../contoh/dokumenter-jawa-suriname).

## 1. Buka folder kerja

```bash
mkdir -p ~/video-saya && cd ~/video-saya && claude
```

Semua video akan disimpan di `episode/<nama>/` di dalam folder ini.

## 2. Ceritakan idenya

```text
/video-ps2 Kenapa puluhan ribu orang Jawa tinggal di Amerika Selatan?
```

Claude mencari sumber, menulis satu kalimat per shot, lalu mencatat klaim, tautan, dan kekuatannya di `naskah.md`.

## 3. Persetujuan 1: naskah dan anggaran

Yang perlu Anda perhatikan:

- **Fakta lemah** yang ditandai. Minta dicek, dilunakkan ("kabarnya", "sekitar"), atau dibuang.
- **Kalimatnya** saat dibaca keras. Setelah direkam, mengubahnya berarti merekam ulang.
- **Jumlah gambar dan kredit.** Angkanya dihitung alat, bukan ditebak.

## 4. Rekam narasi sambil menunggu gambar

Halaman `unggah/salin.html` terbuka berisi satu kartu narasi.

1. **Salin style**, tempel di kolom gaya bicara AI Studio.
2. **Salin teks**, tempel di kolom teks. Biarkan baris kosong antarkalimat, karena di sanalah rekaman dipotong.
3. Pilih suara Enzo, buat, lalu dengarkan nama orang, nama tempat, dan tahun.
4. Unduh WAV dan biarkan di Downloads.

## 5. Persetujuan 2: gambar

Claude menunjukkan satu lembar berisi semua gambar. Periksa:

- tokoh yang sama terlihat sebagai orang yang sama;
- jumlah orang dan tangan;
- benda, baju, dan bangunan cocok dengan tahunnya;
- tidak ada tulisan acak.

Setelah ini gambar dikunci, karena klip jauh lebih mahal.

## 6. Dengarkan pratinjau

Claude memotong rekaman per kalimat dan menyamakan panjang setiap shot. Anda bisa meminta pratinjau dari gambar diam, tanpa kredit:

```text
buatkan pratinjaunya dulu
```

## 7. Buat klip di Flow

Halaman `salin.html` sekarang berisi satu kartu per klip.

1. Seret semua gambar di folder `unggah/` ke proyek Flow.
2. Untuk tiap kartu: pilih gambarnya sebagai **Start**, atur panjangnya, tempel perintahnya, kirim.
3. Unduh semuanya. Nama berkas dan urutannya bebas.

Kirim dua kartu dulu, sebaiknya yang memperlihatkan wajah dan tangan, sebelum mengirim sisanya.

## 8. Serahkan ke Claude

```text
sudah saya unduh semuanya
```

Setiap klip dikenali dari bingkai pertamanya, dirakit, lalu diperiksa: wajah, jumlah orang, bingkai hitam, dan keras suara. Hasilnya:

```text
episode/jawa-suriname/hasil.mp4     1080x1920
episode/jawa-suriname/hasil.srt     takarir
```

## 9. Perbaiki tanpa kredit bila bisa

| Keluhan | Permintaan |
|---|---|
| suara klip mengganggu | "kecilkan suara klip shot 12" |
| awal klip kaku | "mulai shot 05 setengah detik lebih lambat" |
| benda diam bergerak aneh | "jadikan shot 03 gambar diam" |

Klip dibuat ulang hanya bila cacatnya di tengah gambar atau di wajah.

## Membagikan

Baca [etika dan hak cipta](etika-hak-cipta.md) sebelum mengunggah, terutama soal label AI dan lagu.
