# Cara kerja

[← README](../README.md)

## Dua bagian

1. **Petunjuk untuk Claude**: `SKILL.md` berisi alur umum, dan `references/<mode>.md` berisi aturan satu mode. Claude hanya membaca satu berkas mode, supaya hemat token.
2. **Alat**: `scripts/ps2.py` mengerjakan semua yang harus tepat dan bisa diulang: menghitung, memotong, mencocokkan, merakit.

| Berkas | Isi |
|---|---|
| `ps2.py` | pembaca perintah |
| `umum.py` | gaya gambar, kredit, halaman salin, pencocokan klip, lembar periksa |
| `dokumenter.py` | pemotongan narasi, kata di layar, perakitan |
| `komedi.py` | jadwal ucapan, pencarian ucapan di klip, subtitle, perakitan |
| `teks.py` | kata putih dan subtitle: AppKit di macOS, Pillow di sistem lain |
| `kota.py` | ketukan lagu, musik dari kode, huruf piksel, perakitan |
| `upscale.swift` | pembesar klip lama, dipakai hanya oleh `perbesar` |

## Keputusan rancangan

**Satu gambar menjadi bingkai pertama satu klip.** Kesalahan ditemukan di gambar, saat masih murah. Klip juga jadi bisa dikenali dari bingkai pertamanya.

**Gaya ditulis sekali.** Blok `BENTUK` dan `WARNA` di `umum.py` ditempel di setiap gambar. Setiap potong kalimatnya mencegah cacat yang pernah terjadi. Contohnya, saat "women and children included" dibuang, wajah anak kembali mulus dan bermata besar. Jangan memendekkannya tanpa gambar uji.

**Durasi mengikuti suara, bukan sebaliknya.** Kartu klip baru dibuat setelah narasi dipotong, supaya tidak membeli detik yang tidak dipakai.

**Halaman salin, bukan percakapan.** Perintah Flow yang panjang tidak pernah lewat percakapan, jadi tidak menghabiskan token dan tidak berubah saat disalin.

## Pencocokan klip

Bingkai pertama klip dan semua gambar episode diperkecil ke 180x320, lalu dihitung rata-rata selisih warnanya. Klip diterima bila:

- selisihnya paling banyak 0,075; dan
- gambar terdekat kedua paling sedikit 1,6 kali lebih jauh.

Batas itu diuji pada Desember 2026 dengan klip dari tiga episode: semua klip asli diterima, dan tidak satu pun dari 165 pasangan silang antarepisode lolos. Klip yang berasal dari gambar yang sama dibedakan dari panjang dan jadwal ucapannya.

## Pemotongan narasi

Alat mencari hening di bawah -40 dB dan memakai jeda-jeda terpanjang sebagai batas kalimat. Bila jeda antarkalimat hampir sama dengan jeda di koma, atau panjang sebuah potongan tidak masuk akal, alat menulis PERIKSA.

## Suara

Hasil dokumenter dan komedi diratakan ke -14 LUFS. Suara klip dokumenter dipasang pelan (15%) sebagai suasana. Dialog komedi diredam di atas 3000 Hz supaya terdengar seperti cutscene lama.

## Ujian

`tes/uji.py` membuat gambar, klip, dan suara tiruan dari kode, lalu menjalankan alurnya sampai `hasil.mp4` untuk setiap mode, tanpa akun dan tanpa kredit.

```bash
uv run --no-project tes/uji.py
```
