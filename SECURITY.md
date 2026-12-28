# Keamanan

## Versi yang didukung

Hanya rilis terbaru yang mendapat perbaikan.

## Melaporkan celah

Jangan membuka issue. Pakai **Security → Report a vulnerability** di repositori ini. Bila tombol itu belum tersedia, hubungi [pemilik repositori](https://github.com/Hacktvis) secara pribadi. Sertakan langkah untuk mengulanginya dan akibatnya.

## Yang dilakukan alat ini di komputer Anda

- Membaca folder unduhan Anda, hanya berkas `.mp4` dan `.wav` yang lebih baru daripada halaman salin episode.
- Menulis di folder episode. Gambar, klip, dan hasil lama disisihkan dengan akhiran `-v1`; potongan suara hanya diganti bila Anda memakai `--timpa`.
- Mengunduh gambar dari tautan `https://` yang diberikan kepada perintah `unduh`.
- Menjalankan `ffmpeg`, `ffprobe`, dan `curl`. Di macOS juga `osascript`, `open`, dan `swiftc` (hanya untuk `perbesar`); di Windows `explorer`; di Linux `xdg-open`.
- Di Windows, membaca satu nilai registri untuk mengetahui letak folder Downloads.

Alat ini tidak meminta, menyimpan, atau mengirim kata sandi dan kunci API. Masuk ke Figma, Flow, dan AI Studio dilakukan di layanan masing-masing.

## Saran

Skill adalah petunjuk yang diikuti Claude di komputer Anda. Baca `SKILL.md` dan `scripts/` sebelum memasang skill dari siapa pun, termasuk yang ini.
