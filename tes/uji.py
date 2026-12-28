#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pillow"]
# ///
"""Ujian otomatis tanpa kredit: gambar, klip, dan suara dibuat dari kode.

    uv run --no-project tes/uji.py            semua ujian yang bisa jalan di komputer ini
    uv run --no-project tes/uji.py -k kota    hanya yang namanya memuat "kota"

Isi UJI_SIMPAN dengan alamat folder untuk menyimpan contoh teks yang digambar di komputer ini.
"""
import json, os, pathlib, re, subprocess, sys, tempfile, unittest, wave
import numpy as np

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(AKAR, "skills", "video-ps2")


def alat(*a, gagal=False, **env):
    r = subprocess.run([sys.executable, os.path.join(SKILL, "scripts", "ps2.py"), *map(str, a)], capture_output=True, encoding="utf-8", env={**os.environ, **env})
    if not gagal and r.returncode:
        raise AssertionError(f"ps2.py {' '.join(map(str, a))}\n{r.stdout}\n{r.stderr}")
    return r.stdout + r.stderr


def ff(*a, masuk=None):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], input=masuk, check=True, capture_output=True)


def detik(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout)


def ukuran(f):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f],
                          capture_output=True, text=True, check=True).stdout.strip().strip(",")


def gambar(f, benih, w=432, h=768):
    """Petak warna acak yang besar: tiap benih memberi gambar yang jelas berbeda."""
    os.makedirs(os.path.dirname(f), exist_ok=True)
    x = np.random.default_rng(benih).integers(0, 256, (8, 5, 3), dtype=np.uint8)
    ff("-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "5x8", "-i", "-", "-vf", f"scale={w}:{h}:flags=neighbor", "-frames:v", "1", f, masuk=x.tobytes())


def klip(dari, ke, lama, ukur="360:640"):
    os.makedirs(os.path.dirname(ke), exist_ok=True)
    ff("-loop", "1", "-i", dari, "-f", "lavfi", "-i", "sine=f=220:r=48000", "-t", lama, "-vf", f"scale={ukur}", "-r", "24", "-af", "volume=0.05",
       "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", ke)


def rekaman(f, panjang, jeda=1.2, sr=24000):
    """Nada selama tiap kalimat, hening di antaranya: tiruan rekaman AI Studio."""
    t = lambda d: np.arange(int(d * sr)) / sr
    x = np.concatenate([y for d in panjang for y in (.3 * np.sin(2 * np.pi * 180 * t(d)), np.zeros(int(jeda * sr)))])
    with wave.open(f, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype("<i2").tobytes())


def simpan(d, ep):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "episode.json"), "w", encoding="utf-8") as f:
        json.dump(ep, f, ensure_ascii=False)


def baca(d):
    with open(os.path.join(d, "episode.json"), encoding="utf-8") as f:
        return json.load(f)


class Uji(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory(); self.d = self._t.name
        self.addCleanup(self._t.cleanup)

    def dokumenter(self, n=3):
        return {"mode": "dokumenter", "judul": "Uji", "narator": {"suara": "Enzo", "style": "calm"},
                "shot": [{"narasi": f"Ini kalimat uji nomor {k}.", "durasi": 5, "adegan": "A room.", "aksi": "Nothing.", "kamera": "still"} for k in ("satu", "dua", "tiga", "empat")[:n]]}

    def test_contoh_lolos_cek(self):
        for n in sorted(os.listdir(os.path.join(AKAR, "contoh"))):
            if os.path.isdir(os.path.join(AKAR, "contoh", n)):
                with self.subTest(n):
                    self.assertNotIn("MASALAH", alat("cek", os.path.join(AKAR, "contoh", n)))

    def test_prompt_memuat_gaya_dan_tokoh(self):
        p = alat("prompt", os.path.join(AKAR, "contoh", "dokumenter-jawa-suriname"))
        self.assertIn("women and children included", p)
        self.assertEqual(len(re.findall(r"^\[\d\d\]", p, re.M)), 16)
        self.assertNotRegex(p, r"\{\w+\}")

    def test_cek_menolak_tokoh_tak_dikenal(self):
        ep = self.dokumenter(); ep["shot"][0]["adegan"] = "{hantu} stands."
        simpan(self.d, ep)
        self.assertIn("MASALAH", alat("cek", self.d, gagal=True))

    def test_dokumenter_durasi_mengikuti_suara(self):
        """Dulu dilewati diam-diam bila episode.json tidak menulis nama berkas suara."""
        simpan(self.d, self.dokumenter()); w = os.path.join(self.d, "r.wav"); rekaman(w, [2.6, 3.4, 4.0])
        alat("belah", self.d, w)
        for s, p in zip(baca(self.d)["shot"], [2.6, 3.4, 4.0]):
            self.assertTrue(p < s["durasi"] < p + 1.4, (p, s["durasi"]))

    def test_belah_menolak_rekaman_tanpa_jeda(self):
        simpan(self.d, self.dokumenter()); w = os.path.join(self.d, "r.wav"); rekaman(w, [6])
        self.assertIn("jeda", alat("belah", self.d, w, gagal=True))

    def test_ambil_mencocokkan_menolak_asing_dan_rasio(self):
        simpan(self.d, self.dokumenter()); unduhan = os.path.join(self.d, "unduhan")
        for i in (1, 2, 3):
            gambar(f"{self.d}/gambar/s0{i}.png", i)
        klip(f"{self.d}/gambar/s02.png", f"{unduhan}/a.mp4", 3); klip(f"{self.d}/gambar/s01.png", f"{unduhan}/b.mp4", 3)
        gambar(f"{self.d}/lain.png", 99); klip(f"{self.d}/lain.png", f"{unduhan}/c.mp4", 3)
        o = alat("ambil", self.d, unduhan)
        self.assertIn("02 <- a.mp4", o); self.assertIn("01 <- b.mp4", o)
        self.assertIn("1 berkas bukan milik", o); self.assertIn("Belum ada: 03", o)

    def test_kota_dari_klip_sampai_hasil(self):
        ep = baca(os.path.join(AKAR, "contoh", "kota-gresik")); ep["shot"] = ep["shot"][:4]
        simpan(self.d, ep); unduhan = os.path.join(self.d, "unduhan")
        for i in range(1, 5):
            gambar(f"{self.d}/gambar/s0{i}.png", i); klip(f"{self.d}/gambar/s0{i}.png", f"{unduhan}/x{9 - i}.mp4", 3)
        self.assertIn("4 kartu", alat("halaman", self.d))
        alat("beres", self.d, *(f"{unduhan}/{f}" for f in os.listdir(unduhan)))
        h = os.path.join(self.d, "hasil.mp4")
        self.assertEqual(ukuran(h), "720,1280"); self.assertAlmostEqual(detik(h), sum(s["durasi"] for s in ep["shot"]), delta=.15)

    def test_dokumenter_sampai_hasil(self):
        simpan(self.d, self.dokumenter()); w = os.path.join(self.d, "r.wav"); rekaman(w, [2.6, 3.4, 4.0]); alat("belah", self.d, w)
        for i in (1, 2, 3):
            gambar(f"{self.d}/gambar/s0{i}.png", i); klip(f"{self.d}/gambar/s0{i}.png", f"{self.d}/u/{i}.mp4", 6)
        alat("beres", self.d, *(f"{self.d}/u/{i}.mp4" for i in (3, 1, 2))); h = os.path.join(self.d, "hasil.mp4")
        self.assertEqual(ukuran(h), "1080,1920"); self.assertAlmostEqual(detik(h), sum(s["durasi"] for s in baca(self.d)["shot"]), delta=.15)
        self.assertTrue(os.path.exists(os.path.join(self.d, "hasil.srt")))

    def test_komedi_sampai_hasil(self):
        ep = {"mode": "komedi", "judul": "Uji", "arah": {"perkara": ["parkir"], "mau": "a", "halangan": "b", "aneh": "c", "balik": "d", "akhir": "e"},
              "tokoh": {"a": {"nama": "A", "rupa": "A MAN", "nada": "says"}},
              "set": {"a": {"adegan": "{a} stands.", "aksi_diam": "he blinks"}, "benda": {"adegan": "A coin.", "diam": True}},
              "shot": [{"set": "a", "tokoh": "a", "teks": "Parkir dua ribu?!", "mulai": .2, "selesai": 2.0}, {"set": "benda"}]}
        simpan(self.d, ep); gambar(f"{self.d}/gambar/a.png", 1); gambar(f"{self.d}/gambar/benda.png", 2)
        klip(f"{self.d}/gambar/a.png", f"{self.d}/klip/a.mp4", 3); alat("rakit", self.d)
        self.assertEqual(ukuran(os.path.join(self.d, "hasil.mp4")), "1080,1920")

    def test_teks_pillow_terbaca_dan_tidak_terpotong(self):
        """Jalur Windows dan Linux; di macOS dijalankan juga supaya kerusakannya ketahuan lebih awal."""
        from PIL import Image
        simpan_ke = os.environ.get("UJI_SIMPAN") or self.d; os.makedirs(simpan_ke, exist_ok=True); o = lambda n: os.path.join(simpan_ke, n)
        kata = [dict(text=t, w=1000, h=150, size=88, out=o(f"kata{i}.png")) for i, t in enumerate(["SURINAME", "1863", "DIPERTANGGUNGJAWABKANNYA"])]
        sub = [dict(text="PARKIR dua ribu?! Mobilku DUA MILIAR!", w=1080, h=1920, size=62, bottom=420, out=o("sub0.png")),
               dict(text="PARKIR RUKO", w=1080, h=1920, size=62, bottom=1596, putih=True, out=o("sub1.png"))]
        kode = "import sys, json; sys.path.insert(0, sys.argv[1]); import teks; k, s = json.loads(sys.argv[2]); teks.gambar('kata', k, '.'); teks.gambar('subtitle', s, '.'); print(teks.cari_huruf('sempit')); print(teks.cari_huruf('tebal'))"
        r = subprocess.run([sys.executable, "-X", "utf8", "-B", "-c", kode, os.path.join(SKILL, "scripts"), json.dumps([kata, sub])], capture_output=True, encoding="utf-8", env={**os.environ, "VIDEO_PS2_TEKS": "pillow"})
        self.assertEqual(r.returncode, 0, r.stderr); print("\n  huruf:", ", ".join(r.stdout.split("\n")[:2]), end=" ")
        for j in kata:
            x0, y0, x1, y1 = Image.open(j["out"]).getchannel("A").getbbox()
            atas = 25 if len(j["text"]) < 12 else 60          # kata yang terlalu lebar dikecilkan supaya muat
            self.assertTrue(x0 > 0 and x1 < 1000 and 5 < y0 < atas and 80 < y1 < 104, (j["text"], x0, y0, x1, y1))
        x0, y0, x1, y1 = Image.open(sub[0]["out"]).getchannel("A").getbbox()
        self.assertTrue(60 < x0 and x1 < 1020 and 1355 < y0 < 1380 and 1480 < y1 < 1505, (x0, y0, x1, y1))

    def test_folder_dengan_spasi_petik_dan_huruf_asing(self):
        d = os.path.join(self.d, "Budi's vidéo é"); simpan(d, {**self.dokumenter(), "judul": "Uji…"})
        w = os.path.join(d, "rekaman saya.wav"); rekaman(w, [2.6, 3.4, 4.0]); alat("belah", d, w)
        for i in (1, 2, 3):
            gambar(f"{d}/gambar/s0{i}.png", i)
        self.assertIn("Uji…", alat("rakit", d, "--pratinjau")); self.assertEqual(ukuran(os.path.join(d, "pratinjau.mp4")), "1080,1920")

    def test_tautan_dokumen_ada(self):
        for akar, d, fs in os.walk(AKAR):
            d[:] = [x for x in d if x not in (".git", "node_modules")]
            for f in (x for x in fs if x.endswith(".md")):
                t = pathlib.Path(akar, f).read_text(encoding="utf-8"); t = re.sub(r"```.*?```", "", t, flags=re.S)
                for u in re.findall(r"\]\(([^)#\s]+)[^)]*\)", t) + re.findall(r'src="([^"]+)"', t):
                    if not re.match(r"[a-z]+:", u) and not u.startswith("../../"):
                        self.assertTrue(os.path.exists(os.path.join(akar, u)), f"{f}: {u}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
