# Mengelola repositori

[← README](../README.md) · Disusun mengikuti [Quickstart for repositories](https://docs.github.com/en/repositories/creating-and-managing-repositories/quickstart-for-repositories) dari GitHub Docs.

## Kesesuaian dengan panduan GitHub

| Langkah di panduan | Di repositori ini |
|---|---|
| Nama pendek yang mudah diingat | `video-ps2`, sama dengan nama skill |
| Deskripsi | terisi, ditambah topik untuk pencarian |
| Visibilitas | publik sejak 28 Desember 2026; dibuat privat supaya bisa diperiksa dulu |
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

## Sebelum mengunggah sesuatu

Repositori ini publik. Apa pun yang didorong ke sini bisa langsung disalin orang, dan tetap tersisa di riwayat walaupun kemudian dihapus. Periksa dulu:

- [ ] gambar dan naskah baru memang boleh dilihat dan dipakai orang (lisensinya MIT)
- [ ] tidak ada email, nama folder pribadi, atau kunci di berkas maupun pesan commit
- [ ] tidak ada lagu, foto, atau karya orang lain

## Mengamankan

Di **Settings → Advanced Security**:

- **Secret scanning** dan **Push protection** menahan kunci yang tidak sengaja ikut terunggah;
- **Private vulnerability reporting** adalah jalur yang disebut di `SECURITY.md`;
- **Dependabot alerts** memberi tahu bila ada komponen yang bermasalah.

Di **Settings → Rules → Rulesets**, buat aturan untuk `main` yang mewajibkan pull request dan lolos **Uji**.

## Ujian otomatis

`.github/workflows/uji.yml` berjalan di Windows dan Linux pada setiap push ke `main` dan pull request. Ujian macOS dijalankan manual dari tab **Actions**, karena menit macOS menghabiskan jatah lebih banyak di repositori privat.
