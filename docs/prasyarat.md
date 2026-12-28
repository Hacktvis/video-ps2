# Prasyarat

[← README](../README.md)

Periksa semuanya sekaligus dari folder repositori:

```bash
./install.sh --periksa
```

Di Windows:

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1 -Periksa
```

## 1. Komputer dan program

| Kebutuhan | Teruji dengan | Wajib? | Bila tidak ada |
|---|---|---|---|
| macOS, Windows 10/11, atau Linux | macOS 27.2 Apple Silicon; Windows dan Ubuntu di GitHub | ya | |
| Claude Code | 2.1 | ya | skill tidak berjalan |
| ffmpeg dan ffprobe | 9.1, dengan libx264 | ya | tidak ada yang bisa diperiksa atau dirakit |
| uv | 0.14 | ya | alat Python tidak berjalan |
| curl | bawaan macOS dan Windows 10 ke atas | ya | gambar Figma tidak bisa diunduh otomatis |
| Xcode Command Line Tools | Swift 6 | tidak | hanya perintah `perbesar` untuk episode format lama yang butuh, itu pun di macOS 26 ke atas |

Python 3.10 ke atas, `numpy`, dan `pillow` **tidak perlu** dipasang sendiri; `uv` mengunduh dan menyimpannya terpisah saat pertama dipakai. Huruf yang dipakai (DIN Condensed Bold dan Arial Bold) sudah ada di macOS.

Di Windows, hurufnya Bahnschrift dan Arial Bold, juga bawaan. Di Linux, pasang Liberation Sans atau DejaVu Sans.

Windows dan Linux diuji otomatis di GitHub dengan bahan tiruan, untuk ketiga mode sampai jadi video. Alur penuh bersama Figma dan Flow sejauh ini baru dijalankan di macOS. Mac dengan prosesor Intel belum diuji.

### Memasang program di Windows

Lihat [panduan Windows](windows.md#1-pasang-programnya).

### Memasang program di macOS dengan Homebrew

Bila `brew` belum ada, ikuti petunjuk di [brew.sh](https://brew.sh). Lalu:

```bash
brew install ffmpeg uv
```

Periksa bahwa ffmpeg bisa menulis H.264:

```bash
ffmpeg -hide_banner -encoders | grep libx264
```

### Ruang kosong

Satu dokumenter lengkap memakai sekitar 160-230 MB (gambar, klip, suara, dan hasil), satu video kota sekitar 140 MB.

## 2. Figma

Dipakai untuk membuat gambar lewat konektor resmi Figma (MCP).

1. Siapkan akun Figma dengan kredit AI dan tim tempat Anda boleh membuat berkas.
2. Hubungkan konektornya. Di aplikasi Claude: **Settings → Connectors → Figma**. Di terminal:

   ```bash
   claude mcp add --transport http figma https://mcp.figma.com/mcp
   ```

3. Di sesi Claude Code, ketik `/mcp`, pilih `figma`, dan masuk dengan akun Anda.

Model yang dipakai: `gpt-image-2.5-sunburst`, ukuran 1152x2048 (hasilnya 864x1536). Setiap gambar memakai kredit AI Figma; besarnya tergantung paket Anda.

**Tidak punya Figma?** Pembuat gambar lain bisa dipakai asalkan hasilnya 9:16. Jalankan perintah `prompt`, tempel teksnya di alat Anda, lalu simpan hasilnya sebagai `gambar/s01.png`, `s02.png`, dan seterusnya di folder episode. Gayanya hanya diuji dengan model di atas.

## 3. Google Flow

Dipakai untuk mengubah gambar menjadi klip.

- Buka [flow.google.com](https://flow.google.com) dengan akun Google Anda.
- Pengaturan yang dipakai: **Video, Frames, 9:16, Omni 1.2 Flash, x1**, dengan resolusi dan panjang seperti tertulis di kartu.
- Jatah kredit dan panjang klip yang boleh dibuat tergantung paket. Lihat [bantuan kredit Flow](https://support.google.com/flow/answer/16526234).

Klip harus dikirim dari browser Anda sendiri. Lihat [mengapa](mengatasi-masalah.md#flow-menolak-dengan-unusual-activity).

## 4. Google AI Studio

Hanya untuk narator dokumenter, atau komedi dengan `"suara": "tts"`.

- Buka [aistudio.google.com](https://aistudio.google.com), pilih pembuatan suara, model `gemini-3.8-flash-tts`.
- Suara bawaan: Enzo, cadangan Zali.
- Unduh sebagai **WAV**. Rekaman tidak tersimpan otomatis di sana.

## 5. Folder unduhan

- Alat membaca berkas baru di folder Downloads Anda. Bila macOS menanyakan izin untuk aplikasi terminal atau Claude, izinkan. Bila Anda tidak mau, sebutkan berkasnya langsung: `ps2.py beres EPISODE berkas1.mp4 berkas2.mp4`.
- Unduhan di browser harus masuk ke folder Downloads bawaan, atau sebutkan berkasnya seperti di atas.

## Daftar periksa

- [ ] Pemeriksaan prasyarat tidak menampilkan KURANG
- [ ] `/mcp` di Claude Code menunjukkan Figma terhubung
- [ ] Flow terbuka dan sisa kreditnya cukup
- [ ] AI Studio terbuka (khusus dokumenter)
- [ ] Browser mengunduh ke folder Downloads
