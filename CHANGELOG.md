# Catatan perubahan

Format mengikuti [Keep a Changelog](https://keepachangelog.com/id-ID/1.1.0/) dan [Semantic Versioning](https://semver.org/lang/id/).

## [1.1.0] - 2026-12-28

### Ditambahkan
- Dukungan Windows 10/11 dan Linux untuk ketiga mode. Teks di layar digambar dengan Pillow di luar macOS.
- Pemasang `install.ps1` dan [panduan Windows](docs/windows.md).
- `VIDEO_PS2_HURUF` untuk memilih huruf sendiri di luar macOS.
- Ujian otomatis di Windows.

### Diperbaiki
- Perakitan tidak lagi gagal bila alamat folder sementara mengandung tanda petik.
- Folder Downloads yang dipindahkan di Windows dikenali.

Hasil di macOS tidak berubah.

## [1.0.0] - 2026-12-28

Rilis pertama. Menggabungkan tiga skill terpisah (dokumenter, komedi, kota) menjadi satu.

### Ditambahkan
- Satu alat `ps2.py` untuk ketiga mode, dengan dua kali persetujuan.
- Komedi dengan satu gambar per sudut kamera, dialog dipotong selang-seling.
- Semua gambar, klip, dan hasil 9:16.
- Contoh lengkap untuk tiap mode dan ujian otomatis tanpa kredit.

### Diperbaiki
- Durasi shot dokumenter kini benar-benar mengikuti rekaman, walaupun `episode.json` tidak menulis `id` atau nama berkas suara.
- Klip dengan gambar penuh daun tidak lagi ditolak sebagai milik episode lain.
