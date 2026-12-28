# Berkontribusi

Terima kasih sudah tertarik. Laporan yang jelas sama berharganya dengan kode.

## Melaporkan atau mengusulkan

Pakai formulir di tab **Issues**. Untuk celah keamanan, ikuti [SECURITY.md](SECURITY.md).

## Menyiapkan

```bash
brew install ffmpeg uv
```

Di Windows, lihat [docs/windows.md](docs/windows.md#1-pasang-programnya).

```bash
git clone https://github.com/Hacktvis/video-ps2.git && cd video-ps2
```

```bash
uv run --no-project tes/uji.py
```

## Aturan mengubah

- **Cabang terpisah** dan pull request; satu perubahan per pull request.
- **Perbaikan bug disertai ujian** yang gagal sebelum diperbaiki.
- **Gaya gambar** (`BENTUK` dan `WARNA` di `umum.py`) hanya diubah dengan gambar sebelum dan sesudah. Bagian yang tampak berlebihan biasanya mencegah cacat yang pernah terjadi.
- **`SKILL.md` dan `references/`** dibaca Claude setiap kali, jadi buat sependek mungkin. Penjelasan panjang masuk ke `docs/`.
- **Jangan memakai fungsi yang hanya ada di satu sistem** tanpa jalur untuk sistem lain. Ujian berjalan di Windows dan Linux pada setiap pull request.
- **Tarif dan nama model** disertai bulan dan tautan sumbernya.
- **Bahasa:** petunjuk dan pesan dalam bahasa Indonesia yang sederhana; `adegan` dan gerak dalam bahasa Inggris. Bila `README.md` berubah, sesuaikan `README.en.md`.
- Jangan menyertakan lagu, wajah orang nyata, merek, atau karya orang lain.

## Pesan commit

Satu baris yang menjelaskan akibatnya, misalnya: `Terima klip yang gambarnya penuh daun`.

Dengan mengirim kontribusi, Anda setuju kontribusi itu berlisensi [MIT](LICENSE).
