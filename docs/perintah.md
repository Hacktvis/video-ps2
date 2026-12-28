# Perintah `ps2.py`

[← README](../README.md)

Biasanya Claude yang menjalankannya. Halaman ini berguna bila Anda ingin menjalankannya sendiri.

## Memanggilnya

```bash
uv run --no-project skills/video-ps2/scripts/ps2.py PERINTAH EPISODE [pilihan]
```

`EPISODE` adalah folder yang berisi `episode.json`, atau berkas `.json`-nya. Agar pendek, buat fungsi di terminal:

```bash
KIT(){ uv run -q --no-project ~/.claude/skills/video-ps2/scripts/ps2.py "$@"; }
```

Di PowerShell:

```powershell
function KIT { uv run -q --no-project "$HOME\.claude\skills\video-ps2\scripts\ps2.py" @args }
```

## Daftar perintah

| Perintah | Mode | Gunanya |
|---|---|---|
| `cek EP` | semua | memeriksa isi dan menghitung kredit; keluar dengan kode 1 bila ada MASALAH |
| `prompt EP [ID ...]` | semua | mencetak perintah gambar yang belum ada, plus satu ekor gaya |
| `unduh EP ID=URL ...` | semua | menyimpan gambar Figma ke tempatnya dan membuat lembar periksa |
| `halaman EP [--buka]` | semua | membuat `unggah/salin.html`: kartu narasi, lalu kartu klip |
| `beres EP [berkas ...]` | semua | mengambil unduhan baru, lalu melanjutkan sejauh mungkin sampai `hasil.mp4` |
| `ambil EP berkas\|folder ...` | semua | hanya mencocokkan klip ke shot |
| `lihat EP gambar\|klip\|hasil [ID ...]` | semua | membuat satu lembar periksa di `periksa/` |
| `belah EP rekaman.wav [tokoh]` | dokumenter, komedi | memotong rekaman per kalimat; `tokoh` hanya untuk komedi dengan `"suara": "tts"` |
| `lagu EP lagu.mp3 [--pasang]` | kota | mencari ketukan dan mengusulkan panjang shot |
| `rakit EP [-o berkas.mp4]` | semua | merakit; hasil lama disimpan sebagai `hasil-v1.mp4`, `-v2`, dan seterusnya |
| `rakit EP --pratinjau` | dokumenter | merakit dari gambar diam, tanpa klip |
| `perbesar EP` | komedi format lama | memperbesar klip 360p ke 480p, hanya macOS 26 ke atas |

## Pilihan

| Pilihan | Berlaku untuk | Arti |
|---|---|---|
| `--timpa` | `ambil`, `beres`, `belah` | mengganti yang sudah ada; klip lama tetap disimpan sebagai `-v1` |
| `--buka` | `halaman`, `beres` | membuka halaman di browser dan folder gambarnya |
| `--pasang` | `lagu` | menulis usulan ke `episode.json` |
| `--pratinjau` | `rakit` | lihat di atas |
| `-o`, `--keluar` | `rakit` | nama berkas hasil |
| `--proyek URL` | `halaman`, `beres` | tautan proyek Flow di halaman salin |

## Urutan biasa

```bash
KIT cek episode/nama
```

```bash
KIT halaman episode/nama --buka
```

```bash
KIT beres episode/nama
```

`beres` boleh dijalankan berkali-kali. Ia hanya melihat berkas di folder unduhan yang lebih baru daripada `salin.html`, dan melaporkan apa yang belum ada.

## Isi folder episode

```text
episode/nama/
├── episode.json     satu-satunya sumber kebenaran
├── naskah.md        fakta dan sumber (dokumenter)
├── gambar/          s01.png ...
├── suara/           01.wav ... (narasi yang sudah dipotong)
├── klip/            s01.mp4 ...
├── unggah/          salinan gambar dan salin.html
├── periksa/         lembar gambar, klip, dan hasil
├── hasil.mp4
└── hasil.srt
```
