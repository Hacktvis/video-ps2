"""Mode kota: satu kalimat piksel, tanpa narator, potongan mengikuti ketukan lagu (9:16)."""
import json, math, os, re, shutil, struct, subprocess, sys, tempfile, unicodedata, wave, zlib
import numpy as np
from umum import kredit, lari

FPS, W, H, SR = 24, 720, 1280, 48000
panjang_klip = lambda s: max(3, math.ceil(s["durasi"] + 0.5))    # klip terpendek Flow 3 detik


def batas_frame(ep):
    """Dibulatkan dari jumlah durasi, bukan per shot, supaya potongan tidak bergeser dari ketukan."""
    return np.round(np.cumsum([0] + [s["durasi"] for s in ep["shot"]]) * FPS).astype(int)


def cek(ep):
    salah, shot = [], ep["shot"]
    for s in shot:
        kosong = [k for k in ("adegan", "aksi", "kamera") if not s.get(k)]
        if kosong:
            salah.append(f"shot {s['id']}: belum ada {', '.join(kosong)}")
        for t in re.findall(r"\{(\w+)\}", s.get("adegan", "") + s.get("aksi", "")):
            if t not in ep["tokoh"]:
                salah.append(f"shot {s['id']}: {{{t}}} tidak ada di tokoh")
        if s.get("mulai", .5) + s["durasi"] > panjang_klip(s) + .01:
            salah.append(f"shot {s['id']}: mulai + durasi melewati akhir klip")
    try:
        susun_teks(ep["teks"]["isi"])
    except ValueError as e:
        salah.append(f"teks: {e}")
    detik = [panjang_klip(s) for s in shot if not s.get("diam")]
    print(f"{ep['judul']}: {len(shot)} shot, {sum(s['durasi'] for s in shot):.1f} dtk. Kredit Flow {ep['resolusi']}: {sum(kredit(x, ep['resolusi']) for x in detik)}")
    for x in salah:
        print("  MASALAH:", x)
    return not salah

def lagu(ep, sumber, pasang):
    """Cari bas yang masuk setelah bagian tanpa bas, lalu taruh di potongan pertama; panjang shot mengikuti setengah ketukan bas."""
    d, sr, n, h = ep["_dir"], 22050, 2048, 128
    x = np.frombuffer(lari(["ffmpeg", "-v", "error", "-i", sumber, "-ar", str(sr), "-ac", "1", "-f", "s16le", "-"]).stdout, np.int16) / 32768
    if len(x) < 15 * sr:
        sys.exit("Lagu terlalu pendek.")
    S = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, n)[::h] * np.hanning(n)))
    f, laju = np.fft.rfftfreq(n, 1 / sr), sr / h
    bas = S[:, (f > 25) & (f < 130)].sum(1); t = np.arange(len(bas)) / laju + n / 2 / sr
    ada = bas > .25 * np.percentile(bas, 85)
    rata = lambda a, z: ada[max(0, int(a)):int(z)].mean() if z > a else 0
    masuk = [i for i in np.flatnonzero(np.diff(ada.astype(int)) == 1) if t[i] > 2 and rata(i - 1.5 * laju, i) < .1 and rata(i + 1, i + 2.5 * laju) > .7]
    # ketukan: jarak antarnada bas, dari perubahan nada rendah
    B = np.log1p(5 * S[:, (f > 30) & (f < 240)]); nada = np.maximum(np.diff(B, axis=0), 0).sum(1)
    nada = np.convolve(nada, np.hanning(15), "same"); a0 = masuk[0] if masuk else int(5 * laju)
    y = nada[a0:a0 + int(40 * laju)]; y = y - y.mean(); L = np.arange(int(.4 * laju), int(1.4 * laju))
    ac = np.array([(y[:-l] * y[l:]).mean() for l in L]); T = float(L[ac.argmax()] / laju)
    satu = T / 2 if T > .8 else T
    banyak = max(1, round(1.73 / satu)); pj = banyak * satu
    if not masuk:
        print("Bas tidak pernah masuk setelah hening; lagu dimulai dari 0. Pilih titik mulai sendiri lewat musik.mulai."); mulai = 0.0
    else:
        mulai = round(float(t[masuk[0]]) - 2.0, 2)
        print("Bas masuk di detik " + ", ".join(f"{t[i]:.2f}" for i in masuk[:5]))
    k = len(ep["shot"]); durasi = [2.0] + [round(pj, 3)] * (k - 2) + [round(min(pj + satu, 2.4) if pj + satu <= 2.4 else pj, 3)]
    if mulai + sum(durasi) > len(x) / sr:
        sys.exit("Sisa lagu lebih pendek daripada videonya.")
    print(f"Jarak nada bas {T:.3f} detik. Usulan: musik.mulai {mulai}, durasi {durasi}, total {sum(durasi):.1f} detik")
    if pasang:
        akhir = os.path.join(d, "musik" + os.path.splitext(sumber)[1].lower())
        if os.path.abspath(sumber) != os.path.abspath(akhir):
            shutil.copy(sumber, akhir)
        ep = json.load(open(ep["_berkas"], encoding="utf-8"))
        ep["musik"] = {"berkas": os.path.basename(akhir), "mulai": max(0, mulai)}
        for s, p in zip(ep["shot"], durasi):
            s["durasi"] = p; s["mulai"] = round(min(s.get("mulai", .5), panjang_klip(s) - p - .05), 2)
        json.dump(ep, open(os.path.join(d, "episode.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print("Dipasang ke episode.json. Jalankan rakit.")

def potong_lagu(sumber, mulai, total, keluar):
    """Penguatan tetap ke -14 LUFS, supaya naik-turun lagunya tidak berubah."""
    a = ["-ss", str(mulai), "-t", f"{total:.5f}", "-i", sumber]
    log = lari(["ffmpeg", "-hide_banner", *a, "-af", "ebur128", "-f", "null", "-"], text=True).stderr
    keras = float(log.rsplit("I:", 1)[1].split("LUFS")[0])
    lari(["ffmpeg", "-v", "error", "-y", *a, "-vn", "-af", f"volume={-14.3 - keras:.2f}dB,afade=t=in:d=0.02,afade=t=out:st={total - .12:.4f}:d=0.12", "-ar", str(SR), "-ac", "2", keluar])

def buat_musik(potongan, total, keluar):
    """Nada panjang teredam dengan lonceng lembut. Bas masuk di potongan pertama, hilang di shot ke-4, lalu kembali. Ekornya melingkar supaya ulangannya mulus."""
    n = round(total * SR); rng = np.random.default_rng(7); f = lambda m: 440 * 2 ** ((m - 69) / 12)
    def taruh(buf, mulai, x):
        np.add.at(buf, (round(mulai * SR) + np.arange(len(x))) % n, x)
    def redam(x, hz):
        k = np.fft.rfftfreq(len(x), 1 / SR)
        return np.fft.irfft(np.fft.rfft(x) / (1 + (k / hz) ** 4), len(x))
    akor = [([53, 60, 64, 67, 69], 41), ([52, 59, 62, 67, 71], 40), ([50, 57, 60, 65, 69], 38), ([48, 55, 62, 64, 67], 36)]
    lama = total / 4; pad, bel, bas = np.zeros((2, n)), np.zeros((2, n)), np.zeros(n)
    for i, (nada, b) in enumerate(akor):
        t = np.arange(round((lama + 1.6) * SR)) / SR; env = np.minimum(t / .7, 1) * np.clip((lama + 1.6 - t) / 1.6, 0, 1)
        for m in nada:
            for sisi in (0, 1):
                for dt in (-.05, .04):
                    ph = 2 * np.pi * f(m + dt * (1 if sisi else -1)) * t + 1.4 * np.sin(2 * np.pi * .45 * t + i) + rng.uniform(0, 6)
                    taruh(pad[sisi], i * lama, env * sum(np.sin(k * ph) / k ** 1.5 for k in range(1, 6)) * .1)
        t = np.arange(round(lama / 2 * SR)) / SR; e = np.minimum(t / .02, 1) * np.exp(-t * .7) * np.clip((lama / 2 - t) / .08, 0, 1)
        for j in (0, 1):
            taruh(bas, (i + j / 2) * lama, e * (np.sin(2 * np.pi * f(b) * t) + .35 * np.sin(4 * np.pi * f(b) * t)) * .5)
    t = np.arange(round(1.8 * SR)) / SR
    for q, p in enumerate([2, 0, 3, 1, 4, 2, 1, 3, 0, 2, 4, 1, 3, 2, 0, 1]):
        m = [72, 76, 79, 81, 84][p]
        x = np.minimum(t / .006, 1) * np.exp(-t * 3) * (np.sin(2 * np.pi * f(m) * t) + .25 * np.sin(2 * np.pi * f(m) * 2.76 * t) * np.exp(-t * 6)) * .2
        for sisi in (0, 1):
            taruh(bel[sisi], q * total / 16 + (0 if sisi == p % 2 else .012), x * (1 if sisi == p % 2 else .6))
    t = np.arange(n) / SR; g = np.zeros(n)
    for a, z in ([(potongan[1], potongan[3]), (potongan[4], total)] if len(potongan) > 5 else [(potongan[1], total)]):
        g = np.maximum(g, np.clip((t - a) / .03, 0, 1) * np.clip((z - t) / .12, 0, 1))
    bas = redam(bas * g, 320); r = np.arange(min(n, round(2.2 * SR))) / SR; out = []
    for sisi in (0, 1):
        kering = redam(pad[sisi], 850) + redam(bel[sisi], 1700); ir = np.zeros(n); ir[:len(r)] = rng.normal(size=len(r)) * np.exp(-r * 2.6)
        gema = np.fft.irfft(np.fft.rfft(kering) * np.fft.rfft(redam(ir, 1500)), n)
        out.append(kering + .45 * gema * np.std(kering) / np.std(gema) + bas * .9 + redam(rng.normal(size=n), 2200) * .004)
    x = np.stack(out, 1); x = np.tanh(x / np.abs(x).max() * 1.3) * .7
    with wave.open(keluar, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())

B5 = "##.##"

HURUF = {k: v.split("/") for k, v in {
    "a": "//####./...##/#####/##.##/#####", "b": f"##.../##.../####./{B5}/{B5}/{B5}/####.", "c": "//.####/##.../##.../##.../.####",
    "d": f"...##/...##/.####/{B5}/{B5}/{B5}/.####", "e": "//.###./##.##/#####/##.../.####", "f": ".###/##../####/##../##../##../##..",
    "g": f"//.####/{B5}/{B5}/{B5}/.####/...##/####.", "h": f"##.../##.../####./{B5}/{B5}/{B5}/{B5}", "i": "##//##/##/##/##/##",
    "j": "..##//..##/..##/..##/..##/..##/..##/###.", "k": f"##.../##.../{B5}/####./###../####./{B5}", "l": "##/##/##/##/##/##/##",
    "m": "//#######./##.##.##/##.##.##/##.##.##/##.##.##", "n": f"//####./{B5}/{B5}/{B5}/{B5}", "o": f"//.###./{B5}/{B5}/{B5}/.###.",
    "p": f"//####./{B5}/{B5}/{B5}/####./##.../##...", "q": f"//.####/{B5}/{B5}/{B5}/.####/...##/...##", "r": "//##.##/####./##.../##.../##...",
    "s": "//.####/##.../.###./...##/####.", "t": ".##./.##./####/.##./.##./.##./..##", "u": f"//{B5}/{B5}/{B5}/{B5}/.####",
    "v": f"//{B5}/{B5}/{B5}/.###./..#..", "w": "//##.##.##/##.##.##/##.##.##/##.##.##/.#######", "x": f"//{B5}/.###./..#../.###./{B5}",
    "y": f"//{B5}/{B5}/{B5}/{B5}/.####/...##/####.", "z": "//#####/...##/.###./##.../#####",
    "0": f".###./{B5}/{B5}/{B5}/{B5}/{B5}/.###.", "1": ".##/###/.##/.##/.##/.##/.##", "2": "####./...##/...##/.###./##.../##.../#####",
    "3": "####./...##/...##/.###./...##/...##/####.", "4": f"{B5}/{B5}/{B5}/#####/...##/...##/...##", "5": "#####/##.../##.../####./...##/...##/####.",
    "6": f".###./##.../##.../####./{B5}/{B5}/.###.", "7": "#####/...##/...##/..##./..##./.##../.##..", "8": f".###./{B5}/{B5}/.###./{B5}/{B5}/.###.",
    "9": f".###./{B5}/{B5}/.####/...##/...##/.###.", " ": "...", ".": "/////##/##", ",": "/////##/##/.#", "?": "####./...##/...##/.###./.##..//.##..",
    "!": "##/##/##/##/##//##", "'": "##/##", "-": "////####", ":": "//##////##", "…": "//////#.#.#"}.items()}

def baris_piksel(teks):
    kol = []
    for h in teks:
        g = HURUF[h]; a = np.zeros((9, max(map(len, g)) + 1), bool)
        for y, b in enumerate(g):
            for x, c in enumerate(b):
                a[y, x] = c == "#"
        kol.append(a)
    return np.hstack(kol)

def susun_teks(teks):
    """Piksel teks dalam satu atau dua baris; ValueError bila tidak bisa."""
    teks = teks.lower().replace("...", "…").replace("’", "'")
    teks = "".join(c for x in teks for c in (x if x in HURUF else unicodedata.normalize("NFD", x)) if not unicodedata.combining(c))
    asing = sorted({c for c in teks if c not in HURUF})
    if asing:
        raise ValueError(f"huruf ini belum ada: {' '.join(asing)}")
    maks = (W - 40) // 3 - 4; a = baris_piksel(teks)
    if a.shape[1] <= maks:
        return a
    kata = teks.split(" ")
    pilih = min(range(1, len(kata)), key=lambda i: abs(len(" ".join(kata[:i])) - len(" ".join(kata[i:]))), default=0)
    dua = [baris_piksel(" ".join(k)) for k in (kata[:pilih], kata[pilih:])] if pilih else [a]
    lebar = max(b.shape[1] for b in dua)
    if lebar > maks:
        raise ValueError("terlalu panjang; paling banyak sekitar 80 huruf")
    return np.vstack([np.pad(b, ((0, 2), ((lebar - b.shape[1]) // 2, lebar - b.shape[1] - (lebar - b.shape[1]) // 2))) for b in dua])

def teks_png(teks, path, skala=3):
    a = np.pad(susun_teks(teks), 2); tepi = a.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            tepi |= np.roll(np.roll(a, dy, 0), dx, 1)
    a, tepi = (np.kron(z, np.ones((skala, skala), bool)) for z in (a, tepi))
    img = np.zeros((*a.shape, 4), np.uint8); img[tepi] = (12, 12, 16, 255); img[a] = 255
    ck = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ck(b"IHDR", struct.pack(">IIBBBBB", a.shape[1], a.shape[0], 8, 6, 0, 0, 0))
                           + ck(b"IDAT", zlib.compress(b"".join(b"\0" + r.tobytes() for r in img))) + ck(b"IEND", b""))

def rakit(ep, hasil):
    if not cek(ep):
        sys.exit(1)
    d = ep["_dir"]; shot, b = ep["shot"], batas_frame(ep); fr = np.diff(b); total = b[-1] / FPS; k = len(shot)
    kurang = [s["id"] for s in shot if not os.path.exists(os.path.join(d, "klip", f"s{s['id']}.mp4"))]
    if kurang:
        sys.exit("Belum ada klip: " + ", ".join(kurang))
    m = ep.get("musik")
    if m and not os.path.exists(os.path.join(d, m["berkas"])):
        sys.exit(f"Lagu tidak ada: {m['berkas']}")
    with tempfile.TemporaryDirectory() as tmp:
        png, wav = os.path.join(tmp, "t.png"), os.path.join(tmp, "m.wav")
        teks_png(ep["teks"]["isi"], png)
        potong_lagu(os.path.join(d, m["berkas"]), m["mulai"], total, wav) if m else buat_musik(b / FPS, total, wav)
        cmd, fc = ["ffmpeg", "-v", "error", "-y"], ""
        for i, s in enumerate(shot):
            klip = os.path.join(d, "klip", f"s{s['id']}.mp4"); cmd += ["-i", klip]; a = round(s.get("mulai", .5) * FPS)
            isi = float(lari(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", klip], text=True).stdout)
            if (a + fr[i]) / FPS > isi + .03:
                sys.exit(f"shot {s['id']}: klip hanya {isi:.1f} detik, butuh sampai {(a + fr[i]) / FPS:.1f}. Kurangi mulai atau durasi.")
            bunyi = lari(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", klip], text=True).stdout.strip()
            pj = fr[i] / FPS
            fc += (f"[{i}:v]fps={FPS},trim=start_frame={a}:end_frame={a + fr[i]},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                   f"setsar=1,eq=saturation={s.get('jenuh', 1)}[v{i}];")
            fc += ((f"[{i}:a]aresample={SR},aformat=channel_layouts=stereo,atrim={a / FPS:.4f}:{a / FPS + pj:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,"
                    f"afade=t=out:st={pj - .04:.4f}:d=0.04,apad,") if bunyi else f"anullsrc=r={SR}:cl=stereo,") + f"atrim=0:{pj:.5f}[a{i}];"
        cmd += ["-i", png, "-i", wav]
        fc += "".join(f"[v{i}][a{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=1[v][amb];"
        fc += f"[v][{k}:v]overlay=(W-w)/2:{round(H * .235)}:enable='between(n,5,{b[min(2, k)] - 1})',format=yuv420p[vo];"
        fc += (f"[amb]volume={ep.get('volume_tempat', .4)},lowpass=f=5000[am];[{k + 1}:a][am]amix=inputs=2:duration=first:normalize=0,"
               + ("" if m else "loudnorm=I=-14:TP=-1.5:LRA=11,") + f"alimiter=limit=0.84:level=false,aresample={SR}[a]")
        lari(cmd + ["-filter_complex", fc, "-map", "[vo]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{total:.5f}", "-movflags", "+faststart", hasil])
        log = lari(["ffmpeg", "-hide_banner", "-i", hasil, "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], text=True).stderr
        keras = log.rsplit("I:", 1)[1].split("LUFS")[0].strip()
    print(f"Jadi: {hasil}, {total:.2f} detik, {keras} LUFS, potongan di " + ", ".join(f"{x / FPS:.2f}" for x in b[1:-1]))
