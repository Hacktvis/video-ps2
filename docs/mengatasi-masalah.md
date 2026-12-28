# Mengatasi masalah

[← README](../README.md)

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

### `Unknown encoder 'libx264'`
ffmpeg Anda dibuat tanpa H.264. Pasang versi Homebrew.

## Gambar

### `Gagal diunduh, jalankan lagi untuk: ...`
Sambungan ke Figma terputus walau sudah diulang. Jalankan `unduh` lagi hanya untuk nomor itu. Tautan Figma berlaku 7 hari.

### `BUKAN 9:16`
Gambarnya datar. Minta ukuran 1152x2048 dan buat ulang.

### `PUCAT` (mode kota)
Warnanya terlalu lemah atau terlalu terang. Sebutkan warna tiap bidang besar dan buang kata seperti *haze* atau *glare*.

## Suara

### `Belum ada rekaman .wav baru di ~/Downloads`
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

### `osascript` tidak ditemukan
Dokumenter dan komedi menggambar teksnya dengan fungsi macOS dan tidak bisa dirakit di sistem lain.

### Hasil lama hilang?
Tidak. Setiap perakitan baru menyisihkan yang lama sebagai `hasil-v1.mp4`, `hasil-v2.mp4`, dan seterusnya.

## Masih macet

Buka issue dengan formulir **Laporan masalah**. Sertakan perintah, pesan lengkap, versi macOS, dan `ffmpeg -version`. Hapus dulu nama folder pribadi dan isi yang tidak ingin dibagikan.
