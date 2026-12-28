# Mengatasi masalah

[← README](../README.md) · Khusus Windows: [windows.md](windows.md#bila-macet)

## Pemasangan

### `/video-ps2` tidak muncul
Mulai sesi Claude Code baru. Lalu pastikan berkas ini ada:

```bash
ls ~/.claude/skills/video-ps2/SKILL.md
```

Bila tidak ada, tautannya mungkin putus karena folder repositori dipindahkan. Jalankan `./install.sh` lagi; bila ia menolak karena sudah ada sesuatu di sana, lepaskan dulu tautan lamanya.

### `command not found: uv` atau `ffmpeg`
```bash
brew install uv ffmpeg
```

Di Windows: `winget install astral-sh.uv` dan `winget install Gyan.FFmpeg`, lalu buka terminal baru.

### `Unknown encoder 'libx264'`
ffmpeg Anda dibuat tanpa H.264. Pasang versi Homebrew, atau Gyan.FFmpeg di Windows.

## Gambar

### `Gagal diunduh, jalankan lagi untuk: ...`
Sambungan ke Figma terputus walau sudah diulang. Jalankan `unduh` lagi hanya untuk nomor itu. Tautan Figma berlaku 7 hari.

### `BUKAN 9:16`
Gambarnya datar. Minta ukuran 1152x2048 dan buat ulang.

### `PUCAT` (mode kota)
Warnanya terlalu lemah atau terlalu terang. Sebutkan warna tiap bidang besar dan buang kata seperti *haze* atau *glare*.

## Suara

### `Belum ada rekaman .wav baru di ...`
Rekamannya belum diunduh, berformat selain WAV, atau dibuat sebelum `salin.html`. Sebutkan berkasnya langsung:

```bash
KIT beres episode/nama ~/Downloads/rekaman.wav
```

### `Hanya ada N jeda, butuh M`
Kalimatnya dibacakan terlalu rapat. Rekam ulang dan pastikan gaya bicaranya memuat permintaan jeda; tombol **Salin style** sudah menyertakannya.

### `PERIKSA sebelum dipakai`
Potongannya mungkin jatuh di tengah kalimat. Dengarkan berkas di `suara/` untuk shot yang disebut, dan rekam ulang bila salah.

## Klip

### Flow menolak dengan "unusual activity"
Ini terjadi saat klip dikirim dari browser yang dikendalikan Claude. Kirim dari browser Anda sendiri. Skill sengaja tidak mencoba mengakalinya.

### `N berkas bukan milik episode ini`
Klip itu tidak mirip dengan gambar mana pun di episode. Penyebab yang biasa: klip episode lain, atau bingkai pertamanya sudah berubah jauh. Bila Anda yakin itu miliknya, salin sendiri:

```bash
cp ~/Downloads/klip-saya.mp4 episode/nama/klip/s15.mp4
```

### `SALAH RASIO`
Klip dibuat 16:9. Ulangi di Flow dengan 9:16.

### `sudah ada; pakai --timpa untuk mengganti`
Tambahkan `--timpa`. Klip lama disimpan sebagai `s05-v1.mp4`.

### `klip lebih pendek dari yang dibutuhkan`
Panjang klip di Flow tidak sesuai kartu. Buat ulang dengan panjang yang tertulis, atau kurangi `mulai` pada shot itu.

## Perakitan

### `Tidak ada huruf yang cocok`
Di Linux, pasang Liberation Sans atau DejaVu Sans, misalnya `sudo apt install fonts-liberation`. Atau tunjuk berkas `.ttf` lewat `VIDEO_PS2_HURUF`.

### `sedang dibuka program lain`
Tutup pemutar yang sedang menayangkan `hasil.mp4`, lalu jalankan lagi.

### Hasil lama hilang?
Tidak. Setiap perakitan baru menyisihkan yang lama sebagai `hasil-v1.mp4`, `hasil-v2.mp4`, dan seterusnya.

## Masih macet

Buka issue dengan formulir **Laporan masalah**. Sertakan perintah, pesan lengkap, versi sistem operasi, dan `ffmpeg -version`. Hapus dulu nama folder pribadi dan isi yang tidak ingin dibagikan.
