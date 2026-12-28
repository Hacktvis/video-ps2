# Pemasangan

[← README](../README.md) · Pastikan [prasyarat](prasyarat.md) sudah ada.

> [!TIP]
> Memakai Windows? Ikuti [panduan Windows](windows.md). Halaman ini memakai perintah macOS dan Linux.

## Pilih satu cara

| Cara | Cocok bila | Pembaruan |
|---|---|---|
| [1. Tautan](#1-tautan-disarankan) | Anda ingin skillnya ada di semua proyek | `git pull` |
| [2. Plugin](#2-plugin) | Anda tidak ingin mengurus berkas | lewat `/plugin` |
| [3. Satu proyek](#3-hanya-satu-proyek) | hanya dipakai di satu folder | `git pull` |
| [4. Salinan](#4-salinan) | Anda ingin mengubah aturannya sendiri | manual |

Pakai satu cara saja. Dua salinan dengan nama yang sama membuat Anda sulit tahu mana yang sedang berjalan.

## 1. Tautan (disarankan)

```bash
git clone https://github.com/Hacktvis/video-ps2.git
```

```bash
cd video-ps2 && ./install.sh
```

Ini membuat tautan `~/.claude/skills/video-ps2`. Jangan memindahkan folder hasil unduhan sesudahnya, karena tautannya menunjuk ke sana.

## 2. Plugin

Di dalam Claude Code:

```text
/plugin marketplace add Hacktvis/video-ps2
/plugin install video-ps2@video-ps2
```

Sebagai plugin, perintahnya tampil sebagai `/video-ps2:video-ps2`.

## 3. Hanya satu proyek

```bash
./install.sh --proyek /alamat/folder/proyek
```

## 4. Salinan

```bash
./install.sh --salin
```

Berkas `video-ps2.skill` di halaman Releases adalah arsip zip dari folder skill yang sama. Membukanya di `~/.claude/skills/` memberi hasil yang sama:

```bash
unzip video-ps2.skill -d ~/.claude/skills
```

Di PowerShell:

```powershell
tar -xf video-ps2.skill -C "$HOME\.claude\skills"
```

## Memastikan terpasang

Buka sesi Claude Code **baru**, lalu ketik `/video-ps2`. Bila namanya muncul di daftar, skill sudah terbaca. Uji alatnya:

```bash
uv run --no-project skills/video-ps2/scripts/ps2.py cek contoh/kota-gresik
```

## Memperbarui

```bash
git pull
```

Mulai sesi baru sesudahnya. Baca [CHANGELOG.md](../CHANGELOG.md) untuk perubahan yang memengaruhi episode lama.

## Melepas

```bash
./install.sh --hapus
```

Perintah itu hanya melepas tautan yang dibuat pemasang ini. Salinan (cara 4) dihapus sendiri dari `~/.claude/skills/`. Folder `episode/` Anda tidak pernah disentuh.

## Repositori privat

Akun GitHub yang memasang harus punya akses. Cara termudah adalah [GitHub CLI](https://cli.github.com):

```bash
gh auth login
```

```bash
gh repo clone Hacktvis/video-ps2
```
