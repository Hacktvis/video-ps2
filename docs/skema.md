# Skema `episode.json`

[← README](../README.md) · Contoh lengkap: [`contoh/`](../contoh/README.md)

Semua mode memakai kunci berikut. **Tebal** berarti wajib.

| Kunci | Isi |
|---|---|
| **`mode`** | `"dokumenter"`, `"komedi"`, atau `"kota"` |
| **`judul`** | judul video |
| **`shot`** | daftar shot, berurutan |
| `tokoh` | nama → rupa dalam bahasa Inggris; dipanggil di adegan sebagai `{nama}` |
| `resolusi` | `"360p"` atau `"720p"`; bawaannya 720p untuk kota, 360p untuk yang lain |

`adegan`, `hindari`, `aksi`, dan `kamera` ditulis dalam bahasa Inggris karena dibaca pembuat gambar dan klip. Narasi dan dialog dalam bahasa Indonesia.

## Kunci shot untuk dokumenter dan kota

| Kunci | Arti | Bawaan |
|---|---|---|
| **`durasi`** | panjang di video, detik; pada dokumenter diganti otomatis setelah narasi dipotong | |
| **`adegan`** | isi gambar, 60-110 kata: tempat dan waktu, benda depan, tokoh, latar, tinggi kamera | |
| **`aksi`** | satu gerak kecil, dan apa yang diam | |
| **`kamera`** | gerak kamera | |
| `hindari` | jumlah orang dan larangan | kosong |
| `id` | nomor shot | `01`, `02`, ... |
| `gambar`, `klip`, `suara` | alamat berkas | `gambar/s01.png`, `klip/s01.mp4`, `suara/01.wav` |
| `diam` | `true` = klip dari gambarnya, tanpa kredit | `false` |
| `mulai` | detik awal yang dipakai dari klip | 0 (dokumenter), 0,5 (kota) |

## Dokumenter

| Kunci | Arti | Bawaan |
|---|---|---|
| **`narator`** | `{"suara": "Enzo", "style": "..."}` | |
| **`shot[].narasi`** | kalimat di layar | |
| `shot[].ucapan` | kalimat untuk narator bila berbeda, misalnya tahun yang dieja | sama dengan `narasi` |
| `shot[].jeda` | hening sebelum kalimat, detik | 0 |
| `shot[].volume_klip` | keras suara klip | 0,15 |
| `shot[].potong` | `[atas, bawah]`, bagian tinggi klip yang dibuang, misalnya `[0, 0.08]` | `[0, 0]` |
| `musik`, `volume_musik` | berkas musik dan kerasnya | tanpa musik; 0,12 |

```json
{
  "mode": "dokumenter",
  "judul": "Contoh",
  "narator": {"suara": "Enzo", "style": "warm Indonesian storyteller, natural"},
  "tokoh": {"ibu": "the MOTHER (Sundanese, 32, round face, faded mustard kebaya)"},
  "shot": [
    {
      "narasi": "Maret 1946, kenapa Bandung dibakar?",
      "ucapan": "Maret sembilan belas empat puluh enam, kenapa Bandung dibakar?",
      "durasi": 5,
      "adegan": "A street in Bandung, 1946, late afternoon. {ibu} stands ...",
      "hindari": "Exactly one person.",
      "aksi": "She turns her head slightly. Smoke rises. The houses do not move.",
      "kamera": "very slow push in, straight ahead"
    }
  ]
}
```

## Komedi

| Kunci | Arti | Bawaan |
|---|---|---|
| **`arah`** | kartu arah: `perkara` (daftar kata), `mau`, `halangan`, `aneh`, `balik`, `akhir` | |
| **`tokoh.<nama>`** | `nama`, `rupa`, `nada` (cara bicara), `suara` (untuk tts) | |
| **`set.<nama>`** | satu sudut kamera, lihat di bawah | |
| `suara` | `"tts"` = dialog direkam terpisah | dialog dari Flow |
| `musik`, `volume_musik` | berkas musik dan kerasnya | tanpa musik; 0,18 |
| `redam_hz` | batas atas suara dialog | 3000 |

**Set**

| Kunci | Arti |
|---|---|
| **`adegan`** | isi gambarnya |
| `gambar` | gambar yang sudah ada, misalnya `"../../aset/set/bram.png"` |
| `diam` | `true` untuk sisipan benda, tanpa kredit |
| `hindari`, `hindari_gerak` | larangan untuk gambar, dan untuk klip |
| `aksi`, `aksi_diam` | gerak tambahan, dan gerak saat tidak bicara |
| `kamera` | bawaannya diam total |

**Shot**

| Kunci | Arti |
|---|---|
| **`set`** | sudut yang diperlihatkan |
| `tokoh`, `teks` | siapa bicara dan kalimatnya; kosongkan untuk shot hening |
| `ucapan` | ucapan bila berbeda dari subtitle |
| `label` | tulisan di atas kepala, misalnya nama tempat |
| `durasi` | panjang shot hening; bawaannya 1,5 detik |
| `jeda` | hening sebelum bicara |
| `cara` | cara bicara khusus baris ini |
| `suara_set` | perlihatkan sudut ini sementara suaranya dari sudut lain |
| `redam_klip` | redam suara, misalnya `700` untuk suara dari balik pintu |
| `sfx`, `volume_sfx` | efek suara; keras bawaannya 0,7 |
| `mulai`, `selesai` | posisi di klip; **diisi otomatis** setelah klip datang |

Klip berisi lebih dari 10 detik ucapan dibagi otomatis menjadi `bram`, `bram-2`, dan seterusnya.

## Kota

| Kunci | Arti | Bawaan |
|---|---|---|
| **`teks.isi`** | satu kalimat di layar, paling banyak 80 huruf | |
| `asal` | asal kedua tokoh, bahasa Inggris | `"Javanese"` |
| `shot[].judul` | nama momen, tampil di kartu | |
| `shot[].jenuh` | penguat warna, paling tinggi 1,4 | 1 |
| `musik` | `{"berkas": "musik.mp3", "mulai": 12.5}`; diisi oleh `lagu --pasang` | dibuat dari kode |
| `volume_tempat` | keras suara klip | 0,4 |

Tiga tokoh sudah tersedia: `{aku}` (baju kuning), `{kawan}` (baju toska), dan `{tangan}` (tangan kanan penonton, gelang merah).
