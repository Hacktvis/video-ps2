# Memakai di Windows

[← README](../README.md)

Ketiga mode berjalan di Windows 10 dan 11. Buka **PowerShell** biasa; tidak perlu "Run as administrator".

## 1. Pasang programnya

```powershell
winget install Git.Git
```

```powershell
winget install Gyan.FFmpeg
```

```powershell
winget install astral-sh.uv
```

Untuk Claude Code, ikuti [panduan resminya](https://code.claude.com/docs). Tutup PowerShell, lalu buka yang baru supaya program tadi dikenali.

## 2. Pasang skill

```powershell
git clone https://github.com/Hacktvis/video-ps2.git
```

```powershell
cd video-ps2
```

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1
```

`-ExecutionPolicy Bypass` hanya berlaku untuk perintah itu; pengaturan komputer Anda tidak berubah. Pemasang memeriksa prasyarat, lalu menautkan skill ke `C:\Users\NAMA\.claude\skills\video-ps2`.

| Pilihan | Gunanya |
|---|---|
| `-Periksa` | hanya memeriksa prasyarat |
| `-Proyek FOLDER` | memasang untuk satu proyek saja |
| `-Salin` | menyalin, bukan menautkan |
| `-Hapus` | melepas tautan yang dibuat pemasang ini |

Buka sesi Claude Code baru, lalu ketik `/video-ps2`.

## 3. Coba tanpa kredit

```powershell
uv run --no-project skills\video-ps2\scripts\ps2.py cek contoh\dokumenter-jawa-suriname
```

Baris terakhirnya harus `Siap.`

## Menjalankan alat sendiri

```powershell
function KIT { uv run -q --no-project "$HOME\.claude\skills\video-ps2\scripts\ps2.py" @args }
```

```powershell
KIT cek episode\nama
```

Perintah `KIT(){ ... }` di dokumen lain ditulis untuk macOS, Linux, dan Git Bash. Di PowerShell pakai bentuk di atas; perintah sesudahnya sama.

## Bedanya dengan macOS

| | macOS | Windows |
|---|---|---|
| Kata putih dokumenter | DIN Condensed Bold | Bahnschrift, huruf DIN bawaan Windows |
| Subtitle komedi | Arial Bold | Arial Bold |
| Teks kota | huruf piksel dari kode | sama |
| Folder unduhan | `~/Downloads` | folder Downloads Anda, juga bila sudah dipindahkan |
| `perbesar` (komedi format lama) | ada | tidak ada |

Ukuran dan letak teks disamakan, jadi hurufnya sedikit berbeda tetapi susunannya sama.

Ingin huruf lain untuk dokumenter dan komedi? Tunjuk berkas `.ttf`-nya sebelum menjalankan alat:

```powershell
$env:VIDEO_PS2_HURUF = "C:\Windows\Fonts\impact.ttf"
```

## Bila macet

**`running scripts is disabled on this system`**
Pakai perintah lengkap di atas, dengan `-ExecutionPolicy Bypass`.

**`ffmpeg` atau `uv` tidak dikenali padahal sudah dipasang**
Buka PowerShell dan Claude Code yang baru. Jendela lama belum mengetahui program baru.

**`sedang dibuka program lain`**
Tutup pemutar yang sedang menayangkan `hasil.mp4`. Windows mengunci berkas yang terbuka.

**Tidak ada klip atau rekaman baru yang ditemukan**
Browser Anda mungkin menyimpan ke folder lain. Sebutkan foldernya:

```powershell
KIT ambil episode\nama "D:\Unduhan Saya"
```

**`install.sh` meminta memakai `install.ps1`**
Itu memang disengaja. Tautan yang dibuat Git Bash di Windows sebenarnya salinan, jadi pembaruan tidak akan sampai.

## Yang sudah dan belum diuji

Setiap perubahan diuji otomatis di Windows Server milik GitHub: pemasang, pencocokan klip, pemotongan suara, dan perakitan ketiga mode sampai `hasil.mp4`, dengan gambar, klip, dan suara tiruan. Alur penuh bersama Claude Code, Figma, dan Flow di komputer Windows pribadi belum pernah dicoba. Bila Anda mencobanya, laporannya sangat membantu.
