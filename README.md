<div align="center">

# video-ps2

**Skill Claude Code untuk membuat video pendek 9:16 bergaya cutscene PlayStation 2, dari ide sampai MP4.**

[![Uji](https://github.com/Hacktvis/video-ps2/actions/workflows/uji.yml/badge.svg)](https://github.com/Hacktvis/video-ps2/actions/workflows/uji.yml)
[![Lisensi: MIT](https://img.shields.io/badge/lisensi-MIT-blue.svg)](LICENSE)
![Platform: macOS, Windows, Linux](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey.svg)

Bahasa Indonesia · [English](README.en.md)

| Dokumenter | Komedi | Kota |
|:---:|:---:|:---:|
| <img src="docs/gambar/dokumenter.gif" width="220" alt="Cuplikan dokumenter: perempuan Jawa membawa kain batik di pelabuhan Paramaribo"> | <img src="docs/gambar/komedi.gif" width="220" alt="Cuplikan komedi: pria berkemeja wajik emas marah soal parkir, dengan subtitle kuning"> | <img src="docs/gambar/kota.gif" width="220" alt="Cuplikan kota: dua teman naik perahu, ke mal, dan makan nasi krawu di Gresik"> |
| Satu pertanyaan sejarah, satu narator | Skit berdialog dengan tokoh tetap | Rasa sebuah tempat, satu kalimat, satu lagu |

</div>

## Daftar isi

- [Apa ini](#apa-ini)
- [Yang dikerjakan siapa](#yang-dikerjakan-siapa)
- [Hasil yang sudah dibuat](#hasil-yang-sudah-dibuat)
- [Prasyarat](#prasyarat)
- [Pemasangan](#pemasangan)
- [Mulai cepat](#mulai-cepat)
- [Tiga mode](#tiga-mode)
- [Alur kerja](#alur-kerja)
- [Biaya](#biaya)
- [Struktur repositori](#struktur-repositori)
- [Batasan yang perlu diketahui](#batasan-yang-perlu-diketahui)
- [Dokumentasi lengkap](#dokumentasi-lengkap)
- [Berkontribusi](#berkontribusi)
- [Lisensi dan penghargaan](#lisensi-dan-penghargaan)

## Apa ini

Skill adalah folder berisi petunjuk dan alat yang dibaca Claude saat dibutuhkan. Skill ini mengajari Claude menulis naskah, membuat gambar di Figma, menyiapkan perintah klip untuk Google Flow, lalu merakit semuanya menjadi video siap unggah.

Yang dihemat bukan hanya waktu. Klip video jauh lebih mahal daripada gambar, dan gambar lebih mahal daripada teks. Karena itu pekerjaan disusun dari yang termurah, dan Anda menyetujuinya dua kali sebelum kredit klip terpakai.

Yang sudah diurus alatnya:

- **Gaya tetap.** Satu blok gaya yang sudah diuji menjaga wajah bersudut, tekstur rendah, dan warna di setiap gambar.
- **Hitungan kredit** sebelum apa pun dibuat.
- **Halaman salin-tempel** untuk Flow dan AI Studio, sehingga perintah panjang tidak perlu lewat percakapan.
- **Pencocokan otomatis.** Unduhan dikenali dari bingkai pertamanya; nama berkas dan urutannya bebas.
- **Pemotongan suara** per kalimat, lalu durasi shot menyesuaikan narasinya.
- **Perakitan**: teks di layar, takarir `.srt`, dan keras suara yang rata.

## Yang dikerjakan siapa

| Tahap | Claude | Anda |
|---|---|---|
| Riset dan naskah | menulis, memberi tautan sumber, menandai fakta lemah | menyetujui naskah dan anggaran |
| Gambar | membuat di Figma, memeriksa, mengulang yang cacat | menyetujui semuanya sekaligus |
| Suara narator | menyiapkan teks dan gaya bicara | merekam di AI Studio, mendengarkan |
| Klip | menyiapkan gambar dan perintah per kartu | mengirim di Flow dari browser sendiri, mengunduh |
| Perakitan | mencocokkan, memotong, merakit, memeriksa | menonton dan menilai |

Claude tidak bisa mendengar, jadi penilaian suara selalu di tangan Anda.

## Hasil yang sudah dibuat

| Video | Mode | Panjang | Gambar | Kredit Flow |
|---|---|---|---|---|
| Orang Jawa di Suriname | dokumenter | 59,5 detik, 16 shot | 16, ditambah 2 ulangan | 68 (360p) |
| Siapa bilang Gresik cuma pabrik | kota | 14,7 detik, 8 shot | 8 terpakai | 72 menurut hitungan alat (720p) |
| Dua Ribu (naskah contoh) | komedi | sekitar 27 detik, 13 shot | 5 | 36 (360p), perkiraan |

<details>
<summary><b>Lembar gambar dokumenter</b> (16 shot)</summary>

![Enam belas gambar dokumenter tentang orang Jawa di Suriname](docs/gambar/lembar-dokumenter.jpg)
</details>

<details>
<summary><b>Lembar gambar kota</b> (8 shot)</summary>

![Delapan gambar mode kota tentang Gresik dan Bawean](docs/gambar/lembar-kota.jpg)
</details>

<details>
<summary><b>Lembar hasil komedi</b> (uji satu tokoh)</summary>

![Potongan video komedi dengan label dan subtitle](docs/gambar/lembar-komedi.jpg)
</details>

Naskah ketiganya ada di [`contoh/`](contoh/README.md) dan bisa langsung diperiksa tanpa kredit.

## Prasyarat

| Kebutuhan | Untuk | Cara mendapatkan |
|---|---|---|
| **macOS, Windows 10/11, atau Linux** | menjalankan alatnya | dipakai sehari-hari di macOS; Windows dan Linux lewat ujian otomatis |
| **Claude Code** | menjalankan skill | [panduan pemasangan](https://code.claude.com/docs) |
| **ffmpeg** | merakit video | macOS: `brew install ffmpeg` · Windows: `winget install Gyan.FFmpeg` |
| **uv** | menjalankan alat Python; Python dan pustakanya diurus otomatis | macOS: `brew install uv` · Windows: `winget install astral-sh.uv` |
| **Akun Figma + konektornya** | membuat gambar | [cara menghubungkan](docs/prasyarat.md#2-figma) |
| **Akun Google Flow** | membuat klip | [flow.google.com](https://flow.google.com) |
| **Akun Google AI Studio** | suara narator (dokumenter) | [aistudio.google.com](https://aistudio.google.com) |

Penjelasan tiap baris, cara memeriksanya, dan apa yang terjadi bila tidak ada: [docs/prasyarat.md](docs/prasyarat.md).

## Pemasangan

**Cara 1, disarankan.** Unduh repositori lalu tautkan:

```bash
git clone https://github.com/Hacktvis/video-ps2.git
```

Di macOS dan Linux:

```bash
cd video-ps2 && ./install.sh
```

Di Windows (PowerShell biasa, tanpa admin):

```powershell
cd video-ps2
```

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1
```

Pemasang memeriksa prasyarat dan tidak pernah menimpa skill yang sudah ada. Buka sesi Claude Code baru sesudahnya.

**Cara 2, sebagai plugin.** Ketik di dalam Claude Code:

```text
/plugin marketplace add Hacktvis/video-ps2
/plugin install video-ps2@video-ps2
```

Cara lain (satu proyek saja, salinan tanpa tautan, berkas `.skill`), memperbarui, dan melepas: [docs/pemasangan.md](docs/pemasangan.md).

> [!NOTE]
> Selama repositori ini privat, kedua cara hanya berhasil untuk akun GitHub yang diberi akses.

## Mulai cepat

1. Buat folder kerja kosong dan buka Claude Code di sana.
2. Ketik `/video-ps2`, atau cukup ceritakan idenya:

   ```text
   Buat dokumenter PS2: kenapa ada kampung Jawa di Amerika Selatan?
   ```

   ```text
   Buat skit PS2: orang pamer mobil mewah tetapi menolak bayar parkir dua ribu
   ```

   ```text
   Buat video PS2 "siapa bilang Gresik cuma pabrik"
   ```

3. Setujui naskah dan anggarannya, lalu gambarnya. Claude memandu sisanya.

Ingin mencoba alatnya tanpa akun dan tanpa kredit? Periksa salah satu contoh:

```bash
uv run --no-project skills/video-ps2/scripts/ps2.py cek contoh/dokumenter-jawa-suriname
```

Hasil yang diharapkan:

```text
Orang Jawa di Suriname: 16 shot, 59.5 dtk, 2.3 kata/dtk. Belum ada: 16 gambar, 16 suara, 68 kredit 360p untuk 16 klip
Siap.
```

## Tiga mode

| | Dokumenter | Komedi | Kota |
|---|---|---|---|
| Isi | satu pertanyaan sejarah dijawab dalam semenit | pertengkaran kecil dengan pembalikan di akhir | delapan momen di satu tempat |
| Bentuk | 14-18 shot, sekitar 60 detik | 12-16 shot dari 3-5 gambar, sekitar 30 detik | 8 shot, sekitar 14 detik |
| Suara | satu narator, tanpa musik | dialog dari Flow, agak teredam | satu lagu, potongan mengikuti ketukan |
| Teks | satu kata putih | subtitle kuning dan label | satu kalimat piksel |
| Warna | cokelat, krem, zaitun | hangat, sore hari | jenuh dan kontras |
| Klip bawaan | 360p | 360p | 720p |

Mode dipilih Claude dari permintaan Anda. Rinciannya: [docs/mode.md](docs/mode.md).

## Alur kerja

```mermaid
flowchart TD
    A[Ide Anda] --> B[Naskah dan hitungan kredit]
    B --> C{Persetujuan 1}
    C -->|ubah| B
    C -->|setuju| D[Gambar 9:16 di Figma]
    C -->|dokumenter| E[Anda merekam narasi di AI Studio]
    D --> F{Persetujuan 2}
    F -->|ulang| D
    F -->|kunci| G[Halaman kartu klip]
    E --> G
    G --> H[Anda mengirim di Flow dan mengunduh]
    H --> I[Dicocokkan, dirakit, diperiksa]
    I --> J[hasil.mp4 dan hasil.srt]
```

Semua berkas satu video tinggal di satu folder, `episode/<nama>/`, sehingga pekerjaan bisa dilanjutkan di sesi lain.

## Biaya

Tarif yang dipakai alat ini dicatat pada Desember 2026 dan bisa berubah:

| Resolusi | Detik 1-10 | Mulai detik 11 |
|---|---|---|
| 360p | 1 kredit per detik | 2 kredit per detik |
| 720p | 3 kredit per detik | 6 kredit per detik |

Klip terpendek 3 detik. Gambar Figma memakai kredit AI Figma secara terpisah. Cara menghitung, contoh, dan cara menghemat: [docs/biaya.md](docs/biaya.md).

## Struktur repositori

```text
video-ps2/
├── README.md, README.en.md
├── install.sh, install.ps1     pemasang untuk macOS/Linux dan Windows
├── skills/video-ps2/           skillnya; hanya folder ini yang dibaca Claude
│   ├── SKILL.md                alur dan aturan umum
│   ├── references/             aturan tiap mode
│   ├── scripts/                ps2.py dan modulnya
│   └── assets/                 templat halaman salin dan contoh gaya
├── contoh/                     satu naskah lengkap per mode
├── docs/                       dokumentasi
├── tes/uji.py                  ujian otomatis tanpa kredit
├── .claude-plugin/             keterangan untuk pemasangan sebagai plugin
└── .github/                    ujian otomatis dan formulir laporan
```

## Batasan yang perlu diketahui

- **Belum bisa sepenuhnya otomatis.** Klip dikirim oleh Anda. Saat dicoba, Flow menolak pengiriman dari browser yang dikendalikan Claude dengan pesan "unusual activity", dan skill ini tidak mencoba mengakalinya.
- **Windows dan Linux diuji otomatis**, dengan bahan tiruan. Alur penuh bersama Figma dan Flow sejauh ini baru dijalankan di macOS. Huruf di layar sedikit berbeda; lihat [panduan Windows](docs/windows.md).
- **Komedi format baru** (satu gambar per sudut kamera) sudah diuji dengan satu tokoh di Flow, belum dengan satu episode penuh dua tokoh.
- **Figma hanya menerima teks**, jadi wajah tokoh mirip antargambar, tidak identik.
- **Waktu kata di layar** adalah perkiraan yang dikunci ke jeda rekaman, bukan pengenalan ucapan.
- Tarif, nama model, dan tampilan Flow, Figma, serta AI Studio dapat berubah kapan saja.

## Dokumentasi lengkap

| Dokumen | Isi |
|---|---|
| [Prasyarat](docs/prasyarat.md) | komputer, program, akun, dan cara memeriksanya |
| [Pemasangan](docs/pemasangan.md) | semua cara memasang, memperbarui, melepas |
| [Windows](docs/windows.md) | memasang, memakai, dan mengatasi masalah di Windows |
| [Tutorial](docs/tutorial.md) | satu dokumenter dari awal sampai jadi |
| [Mode](docs/mode.md) | cara kerja dokumenter, komedi, dan kota |
| [Perintah](docs/perintah.md) | semua perintah `ps2.py` |
| [Skema episode](docs/skema.md) | setiap kunci di `episode.json` |
| [Biaya](docs/biaya.md) | hitungan kredit dan cara menghemat |
| [Mengatasi masalah](docs/mengatasi-masalah.md) | pesan kesalahan dan jalan keluarnya |
| [Cara kerja](docs/cara-kerja.md) | isi mesin dan alasan di baliknya |
| [Etika dan hak cipta](docs/etika-hak-cipta.md) | fakta, tokoh nyata, lagu, label AI |
| [Mengelola repositori](docs/mengelola-repositori.md) | memperbarui, merilis, membuka ke publik |

## Berkontribusi

Laporan masalah dan perbaikan diterima. Baca [CONTRIBUTING.md](CONTRIBUTING.md) dan [kode etik](CODE_OF_CONDUCT.md). Celah keamanan dilaporkan lewat jalur di [SECURITY.md](SECURITY.md), bukan lewat issue.

## Lisensi dan penghargaan

Kode, dokumen, naskah contoh, dan gambar contoh di repositori ini berlisensi [MIT](LICENSE).

- Metode komedi berangkat dari video *How to Make Viral AI Animation Videos with Claude* karya Dan Kieft, lalu disesuaikan untuk Figma, Flow, dan AI Studio. Petunjuk di sini ditulis sendiri.
- Bentuk mode kota terinspirasi dari video pendek bertema kota yang beredar di media sosial. Videonya tidak disertakan.
- Untuk adegan game PS2 lengkap dengan HUD yang digambar dari kode, lihat skill `ps2` di [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills) karya Artem Novitckii. Itu proyek terpisah.

Proyek ini tidak berafiliasi dengan Sony, Anthropic, Google, atau Figma. PlayStation adalah merek dagang Sony Interactive Entertainment dan disebut hanya untuk menggambarkan gaya visual.
