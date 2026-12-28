# Komedi

Perkaranya jelas sejak kalimat pertama, jawabannya disembunyikan sampai akhir.

Baca `serial.md` di folder kerja (premis, tokoh, kalimat khas). Bila belum ada, tanyakan rupa, perilaku, kalimat khas, dan tujuannya. Tambahkan episode baru ke daftarnya setelah selesai.

## Naskah

Isi `arah` dulu dan tunjukkan di atas tabel naskah: `perkara` (kata benda konkret), `mau`, `halangan`, `aneh` (satu saja: "X diperlakukan seperti Y"), `balik`, `akhir`.

- **Dua baris pertama** menyebut perkara, keinginan, dan sikap lawan: "PARKIR dua ribu?! Mobilku DUA MILIAR!", bukan "DUA RIBU?!".
- **Tengah:** satu pola tiga kali, makin spesifik, emosional, atau besar taruhannya, disambung "tetapi" atau "maka". Orang yang tenang tidak ikut melucu.
- **Akhir:** petunjuknya sudah pernah terlihat, satu shot hening, kalimat terakhir memanggil pembuka, potong.
- Satu baris 4-5 kata per shot, teriakan KAPITAL. Jangan merendahkan suku, agama, atau kondisi fisik.

## Satu gambar per sudut kamera

Buat satu gambar per sudut (`set`); klipnya berisi semua baris tokoh itu, dan alat memotongnya selang-seling. Set biasa: tiap tokoh setengah badan, satu `lebar` tanpa dialog, satu sisipan benda `diam`. Simpan gambarnya di `aset/set/` dan pakai lagi di episode berikutnya.

**Komposisi (teruji):** satu orang di tengah, setengah badan, "his eyes at about one third of the picture height", sebut apa yang ada di atas kepalanya. Dua orang berdiri rapat, benda pendukung di belakang. Label tampil di atas kepala, subtitle di 70-78%.

```json
{"mode": "komedi", "judul": "Dua Ribu", "arah": {"perkara": ["parkir"], "mau": "", "halangan": "", "aneh": "", "balik": "", "akhir": ""},
 "tokoh": {"bram": {"nama": "Bram", "rupa": "BRAM (Indonesian man, 32, square face, slicked-back black hair, thin goatee, black shirt with large gold diamonds, white trousers)", "nada": "shouts, offended", "suara": "Fenrir"}},
 "set": {"bram": {"gambar": "../../aset/set/bram-ruko-tegak.png", "adegan": "{bram} from the waist up in the centre ...", "aksi_diam": "he freezes and swallows"},
         "lebar": {"adegan": "Full-body shot of both, close together in the middle ...", "aksi_diam": "both stand still"},
         "telapak": {"adegan": "Close-up of an open weathered palm, dark suit sleeve.", "diam": true}},
 "shot": [{"set": "bram", "tokoh": "bram", "teks": "PARKIR dua ribu?!", "label": "PARKIR RUKO"}, {"set": "lebar"}, {"set": "telapak", "tokoh": "darto", "teks": "Hm. Dua ribu."}]}
```

Opsional. **Shot:** `suara_set: "bram"` (perlihatkan set lain sementara Bram bicara; sisipan `diam` otomatis memakai klip tokohnya), `durasi` (hening 1,5), `jeda`, `cara`, `ucapan`, `label`, `redam_klip` (700 = dari balik pintu), `sfx`. **Set:** `hindari`, `hindari_gerak`, `aksi`, `kamera`. **Episode:** `musik`, `volume_musik`, `redam_hz`.

Alat menjadwalkan ucapan, membagi klip di atas 10 detik (`bram`, `bram-2`), dan menulis waktu yang sebenarnya ke `mulai` dan `selesai`. Isi sendiri hanya bila ia melaporkan jeda tidak jelas. Flow sering menambah gerak yang cocok dengan ucapan; benda yang harus tepat rupanya dijadikan sisipan. Yang gagal diulang per set.

**Suara.** Bawaan: dialog asli Flow, bibirnya pas, sekitar 37 kredit untuk 30 detik; ucapannya jelas, dan suara dua klip terpisah terukur mirip. `"suara": "tts"`: sekitar 18 kredit, dan klipnya bisa dipakai ulang di episode lain, tetapi bibirnya tidak pas; pengguna merekam per tokoh dari `halaman`, lalu `KIT belah EP rekaman.wav bram`.
