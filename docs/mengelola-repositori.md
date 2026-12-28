# Mengelola repositori

[← README](../README.md) · Disusun mengikuti [Quickstart for repositories](https://docs.github.com/en/repositories/creating-and-managing-repositories/quickstart-for-repositories) dari GitHub Docs.

## Kesesuaian dengan panduan GitHub

| Langkah di panduan | Di repositori ini |
|---|---|
| Nama pendek yang mudah diingat | `video-ps2`, sama dengan nama skill |
| Deskripsi | terisi, ditambah topik untuk pencarian |
| Visibilitas | privat saat dibuat |
| README | [README.md](../README.md) dan [README.en.md](../README.en.md) |
| Commit pertama dengan pesan yang jelas | ya |
| Langkah lanjut: mengamankan repositori | [SECURITY.md](../SECURITY.md) dan bagian di bawah |

## Mengubah sesuatu

Kerjakan di cabang sendiri, bukan langsung di `main`:

```bash
git switch -c perbaiki-sesuatu
```

```bash
uv run --no-project tes/uji.py
```

```bash
git commit -am "Perbaiki sesuatu"
```

```bash
git push -u origin perbaiki-sesuatu
```

```bash
gh pr create --fill
```

## Merilis versi baru

1. Naikkan `version` di `.claude-plugin/plugin.json`.
2. Tulis perubahannya di `CHANGELOG.md`.
3. Buat paketnya dari folder `skills`:

   ```bash
   (cd skills && zip -qr ../video-ps2.skill video-ps2 -x '*__pycache__*' '*.DS_Store')
   ```

4. Terbitkan:

   ```bash
   gh release create v1.1.0 video-ps2.skill --title "v1.1.0" --notes "Isi perubahan"
   ```

## Membuka ke publik

Periksa dulu, karena yang sudah publik bisa disalin orang walau kemudian ditutup lagi:

- [ ] gambar dan naskah di `contoh/` dan `docs/gambar/` memang boleh dilihat dan dipakai orang (lisensinya MIT)
- [ ] riwayat commit tidak memuat email atau data pribadi
- [ ] tautan dan perintah di README masih benar

Lalu di GitHub: **Settings → General → Danger Zone → Change visibility**, atau:

```bash
gh repo edit Hacktvis/video-ps2 --visibility public --accept-visibility-change-consequences
```

## Mengamankan

Di **Settings → Advanced Security**:

- nyalakan **Dependabot alerts**;
- setelah publik, nyalakan **Secret scanning** dan **Push protection**;
- nyalakan **Private vulnerability reporting**, jalur yang disebut di `SECURITY.md`.

Di **Settings → Rules → Rulesets**, buat aturan untuk `main` yang mewajibkan pull request dan lolos **Uji**. Ketersediaannya untuk repositori privat tergantung paket GitHub Anda.

## Ujian otomatis

`.github/workflows/uji.yml` berjalan di Linux pada setiap push ke `main` dan pull request. Ujian macOS, yang mencakup perakitan dokumenter dan komedi, dijalankan manual dari tab **Actions**, karena menit macOS menghabiskan jatah lebih banyak di repositori privat.
