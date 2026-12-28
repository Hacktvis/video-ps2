"""Bagian yang dipakai ketiga mode: berkas, kredit, prompt, halaman Flow, pencocok klip, lembar periksa."""
import glob, html, itertools, json, math, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

ASET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# Setiap potong kalimat di sini mencegah cacat yang pernah terjadi; jangan dipendekkan tanpa gambar uji.
# "women and children included" pernah dibuang: wajah anak langsung kembali mulus dan bermata besar.
BENTUK = ("STYLE: real-time screenshot from a 2002-2005 console game. Low-polygon models with angular silhouettes, faceted shoulders and fingers; every face, women and children "
          "included, is a few large flat polygons with hard edges and small narrow painted-on eyes, never large or round, stiff neutral expression, never smooth, cute or cartoon-like; hair one solid shape; leaves flat cut-outs. Small low-resolution "
          "textures stretched and blurred, no visible square pixels; matte, folds and light painted on; food, water and wood are painted textures too, never photoreal. "
          "Realistic proportions, filled foreground, middle and background. No outlines, brush strokes, illustration, anime, voxels, modern render, reflections, lens flare or depth blur.")
WARNA = {"kota": "COLOUR: rich, fully saturated, medium-dark and contrasty; every large surface has a clear colour of its own; deep coloured shadows; nothing pale, hazy, grey or overexposed.",
         "dokumenter": "COLOUR: warm brown, cream and olive, not greyed out; plain blue daytime sky unless the scene says otherwise; one strong red accent at most.",
         "komedi": "COLOUR: muted warm colours, bright late-afternoon sun on faces and ground, everything clearly lit, never dim."}
LARANG = "No readable text, logo, brand, game interface or border."
AKU = "short-sleeved shirt, navy trousers, brown sandals, red string bracelet on his right wrist (the right side of the picture when seen from behind), left wrist bare)"
TOKOH_KOTA = {"aku": "the YOUNG MAN ({asal}, 24, medium build, brown skin, short straight black hair, bright marigold yellow " + AKU,
              "kawan": "the FRIEND ({asal}, 24, lean, light brown skin, short wavy black hair, bright turquoise short-sleeved shirt with a small collar, beige trousers, brown sandals)",
              "tangan": "the viewer's own brown RIGHT hand and forearm, faceted fingers, red string bracelet, edge of a bright marigold yellow sleeve"}


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"Gagal: {' '.join(map(str, cmd[:6]))} ...\n{r.stderr[-1200:]}")
    return r.stdout


def lari(cmd, **k):
    r = subprocess.run(cmd, capture_output=True, **k)
    if r.returncode:
        sys.exit(f"Gagal: {cmd[0]}\n" + (r.stderr if isinstance(r.stderr, str) else r.stderr.decode(errors="replace"))[-1200:])
    return r


def durasi(path):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


def ada_audio(path):
    return bool(sh(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", path]).strip())


def berkas(ep, p):
    return p if os.path.isabs(p) else os.path.join(ep["_dir"], p)


def punya(ep, s, kunci):
    return bool(s.get(kunci)) and os.path.exists(berkas(ep, s[kunci]))


def kredit(detik, res):
    """Tarif Flow Omni 1.2 Flash (Des 2026): 360p 1/dtk, 720p 3/dtk, dua kali lipat mulai detik ke-11."""
    tarif = {"360p": 1, "720p": 3}[res]
    return tarif * min(detik, 10) + 2 * tarif * max(0, detik - 10)


def waktu_srt(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def muat(path):
    p = path if path.endswith(".json") else os.path.join(path, "episode.json")
    if not os.path.exists(p):
        sys.exit(f"Tidak ada {p}")
    try:
        ep = json.load(open(p, encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"{p} rusak di baris {e.lineno}: {e.msg}")
    mode = ep.get("mode") or ("komedi" if "klip" in ep or "set" in ep else "dokumenter" if "narator" in ep else "kota")
    if mode not in WARNA:
        sys.exit(f"mode harus salah satu dari: {', '.join(WARNA)}")
    ep.update(_dir=os.path.dirname(os.path.abspath(p)), _berkas=os.path.abspath(p), _mode=mode)
    ep.setdefault("resolusi", "720p" if mode == "kota" else "360p")
    if ep["resolusi"] not in ("360p", "720p"):
        sys.exit("resolusi harus 360p atau 720p")
    if mode == "kota":
        ep["tokoh"] = {k: v.replace("{asal}", ep.get("asal", "Javanese")) for k, v in {**TOKOH_KOTA, **ep.get("tokoh", {})}.items()}
    for i, s in enumerate(ep.get("shot", []), 1):
        s.setdefault("id", f"{i:02}")
        for k, v in (("gambar", f"gambar/s{s['id']}.png"), ("klip", f"klip/s{s['id']}.mp4"), ("suara", f"suara/{s['id']}.wav")):
            if k != "suara" or mode == "dokumenter":
                s.setdefault(k, v)
    if mode == "komedi":
        if ep.get("format", "4:3") not in ("4:3", "9:16", "9:16-kotak"):
            sys.exit("format harus 4:3, 9:16, atau 9:16-kotak")
        if "set" in ep:
            ep["format"] = "9:16"                 # semua episode baru tegak; 4:3 hanya untuk episode format lama
            import komedi
            komedi.siapkan(ep)
        for i, k in enumerate(ep["klip"], 1):
            k.setdefault("id", str(i)); k.setdefault("file", f"klip/k{k['id']}.mp4")
    return ep


def isi(ep, teks):
    def ganti(m):
        x = ep.get("tokoh", {}).get(m[1], m[0])
        return x.get("rupa", m[0]) if isinstance(x, dict) else x
    return re.sub(r"\{(\w+)\}", ganti, teks)


def unit(ep):
    """Satuan yang dibuat di Flow: satu gambar menjadi satu klip. Yang "diam" dibuat dari gambarnya, tanpa kredit."""
    if ep["_mode"] == "komedi":
        if "_unit" not in ep:
            sys.exit("Episode komedi format lama hanya bisa dicek dan dirakit. Episode baru memakai \"set\".")
        return ep["_unit"]
    from dokumenter import durasi_klip
    from kota import panjang_klip
    pj = panjang_klip if ep["_mode"] == "kota" else durasi_klip
    return [dict(id=s["id"], gambar=s["gambar"], klip=s["klip"], detik=pj(s), judul=s.get("judul") or s.get("narasi", ""), adegan=s.get("adegan", ""),
                 hindari=s.get("hindari", ""), diam=s.get("diam"), aksi=s) for s in ep["shot"]]


def belum(ep, u):
    return not u["diam"] and not os.path.exists(berkas(ep, u["klip"]))


def ringkas_kredit(ep):
    u = [x for x in unit(ep) if belum(ep, x)]
    return f"{sum(kredit(x['detik'], ep['resolusi']) for x in u)} kredit {ep['resolusi']} untuk {len(u)} klip"


def prompt(ep, pilih):
    """Ekor gaya dicetak sekali; tempelkan setelah setiap adegan saat memanggil pembuat gambar."""
    ekor = {"dokumenter": " Keep faces out of the band between 74% and 82% of the picture height.",
            "komedi": " Only background in the top 20% of the picture; keep faces and important objects out of the band between 68% and 80% of the picture height."}.get(ep["_mode"], "")
    print(f"UKURAN 1152x2048. EKOR (tempel setelah setiap adegan):\n{BENTUK} {WARNA[ep['_mode']]} {LARANG}{ekor}\n")
    sudah = set()
    for u in unit(ep):
        if u["gambar"] in sudah or not (u["id"] in pilih or (not pilih and not os.path.exists(berkas(ep, u["gambar"])))):
            continue
        sudah.add(u["gambar"])
        print(f"[{u['id']}] Vertical 9:16 still from an early-2000s console game. {isi(ep, u['adegan'])} {u['hindari']}\n")


def gerak(ep, s):
    if ep["_mode"] == "komedi":
        import komedi
        return komedi.gerak(ep, s)
    warna = "the rich saturated colours and deep shadows, " if ep["_mode"] == "kota" else ""
    return (f"Animate the attached image as the first frame. Keep every face, hand, outfit, object, colour, {warna}and the low-polygon early-2000s console game look exactly as they are. "
            f"ACTION: {isi(ep, s['aksi'])} Nothing else happens. The movement starts immediately in the first frame. All mouths stay closed; nobody speaks. "
            f"CAMERA: {s['kamera']}, constant speed, one continuous shot. The camera never orbits. Heads seen from behind stay seen from behind; whatever is hidden stays hidden. "
            "MOTION: stiff, slightly choppy game animation, simple cloth, no motion blur. SOUND: quiet ambience of the place only. No voice, no music. "
            "AVOID: cuts, zoom jumps, new people, extra hands or fingers, new objects, objects disappearing, new facial hair, changing clothes, text, washed-out colours, white glare, modern photoreal look.")


def unduh(ep, pasangan):
    """Ambil gambar jadi dari tautannya langsung ke tempatnya; sambungan Figma sering terputus, jadi diulang sendiri."""
    us = {u["id"]: u for u in unit(ep)}; kerja = []
    for x in pasangan:
        n, _, url = x.partition("=")
        if n not in us or not url.startswith("https://"):
            sys.exit(f"Tulis sebagai id=https://...; id yang ada: {', '.join(us)}")
        kerja.append((n, url, berkas(ep, us[n]["gambar"])))

    def satu(k):
        n, url, t = k; os.makedirs(os.path.dirname(t), exist_ok=True); baru = t + ".unduh"
        subprocess.run(["curl", "-fsSL", "--retry", "8", "--retry-all-errors", "--retry-delay", "1", "-o", baru, url], capture_output=True)
        if not os.path.exists(baru) or os.path.getsize(baru) < 10000:
            return n
        if os.path.exists(t):
            i = 1
            while os.path.exists(f"{t[:-4]}-v{i}.png"):
                i += 1
            os.rename(t, f"{t[:-4]}-v{i}.png")
        os.rename(baru, t)
    with ThreadPoolExecutor(6) as ex:
        gagal = [n for n in ex.map(satu, kerja) if n]
    if gagal:
        print("Gagal diunduh, jalankan lagi untuk: " + ", ".join(gagal))
    datar = [n for n, _, t in kerja if os.path.exists(t) and rasio(t) > .6]
    if datar:
        print("BUKAN 9:16: " + ", ".join(datar))
    kurang = list(dict.fromkeys(u["gambar"] for u in us.values() if not os.path.exists(berkas(ep, u["gambar"]))))
    if kurang:
        print("Belum ada: " + ", ".join(kurang))
    lihat(ep, "gambar", [])


def folder_unduhan():
    """~/Downloads; di Windows foldernya bisa dipindahkan, dan alamatnya tercatat di registri."""
    if os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as k:
                return os.path.expandvars(winreg.QueryValueEx(k, "{374DE290-123F-4565-9164-39C4925E467B}")[0])
        except OSError:
            pass
    return os.path.join(os.path.expanduser("~"), "Downloads")


def tampilkan(halaman_, gambar_):
    """Buka halaman di browser, dan folder gambarnya untuk diseret ke Flow."""
    if os.name == "nt":
        os.startfile(halaman_)
        if gambar_:
            subprocess.run(f'explorer /select,"{os.path.normpath(gambar_[0])}"')
    elif sys.platform == "darwin":
        subprocess.run(["open", halaman_])
        if gambar_:
            subprocess.run(["open", "-R", gambar_[0]])
    elif shutil.which("xdg-open"):
        for x in [halaman_] + ([os.path.dirname(gambar_[0])] if gambar_ else []):
            subprocess.run(["xdg-open", x])


def unduhan_baru(ep, akhiran):
    """Berkas di folder unduhan yang lebih baru daripada halaman salin."""
    h = os.path.join(ep["_dir"], "unggah", "salin.html"); sejak = os.path.getmtime(h) if os.path.exists(h) else 0
    f = glob.glob(os.path.join(glob.escape(folder_unduhan()), "*" + akhiran))
    return sorted((x for x in f if os.path.getmtime(x) > sejak), key=os.path.getmtime)


def halaman(ep, url, buka=False):
    """unggah/salin.html: semua yang harus ditempel pengguna, tanpa lewat percakapan."""
    u, kartu, total = os.path.join(ep["_dir"], "unggah"), "", 0
    os.makedirs(u, exist_ok=True)
    tombol = lambda teks, label: f'<button data-p="{html.escape(teks, quote=True)}">{label}</button> '
    rekam = lambda judul, suara, gaya, teks: (f'<article><div><h2>{html.escape(judul)}</h2><p>AI Studio, gemini-3.8-flash-tts, suara {html.escape(suara)}. Unduh WAV.</p>'
                                              + tombol(gaya + ", long silent pause of over one second between paragraphs", "Salin style") + tombol("\n\n".join(teks), "Salin teks") + "</div></article>")
    if ep["_mode"] == "dokumenter" and not all(punya(ep, s, "suara") for s in ep["shot"]):
        kartu = rekam("Narasi", ep["narator"]["suara"], ep["narator"]["style"], [s.get("ucapan", s["narasi"]) for s in ep["shot"]])
    elif ep["_mode"] == "komedi" and ep.get("suara") == "tts":
        for n, x in ep["tokoh"].items():
            b = [s for s in ep["shot"] if s.get("tokoh") == n and s.get("teks")]
            if b and not all(punya(ep, s, "suara") for s in b):
                kartu += rekam(f"Suara {n}", x.get("suara", "Fenrir"), x.get("nada", "natural"), [s.get("ucapan", s["teks"]) for s in b])
    if not kartu:                                 # panjang klip mengikuti suara, jadi kartu klip menunggu rekamannya
        for x in unit(ep):
            if not belum(ep, x):
                continue
            g = berkas(ep, x["gambar"])
            if not os.path.exists(g):
                sys.exit(f"Belum ada {x['gambar']}")
            shutil.copy(g, u); total += kredit(x["detik"], ep["resolusi"]); nama = html.escape(os.path.basename(g))
            kartu += (f'<article><img src="{nama}" alt=""><div><h2>{nama}</h2><p>{html.escape(x["judul"][:90])}<br><b>9:16 &middot; {x["detik"]} detik</b></p>'
                      + tombol(gerak(ep, x["aksi"]), "Salin prompt") + "</div></article>")
    if not kartu:
        print("Semua klip sudah ada."); return
    t = open(os.path.join(ASET, "salin.html"), encoding="utf-8").read()
    for a, b in (("__JUDUL__", html.escape(ep["judul"])), ("__URL__", html.escape(url, quote=True)), ("__RES__", ep["resolusi"]), ("__KARTU__", kartu)):
        t = t.replace(a, b)
    open(os.path.join(u, "salin.html"), "w", encoding="utf-8").write(t)
    print(f"Jadi: {os.path.join(u, 'salin.html')}, {kartu.count('<article>')} kartu, {total} kredit Flow")
    if buka:
        tampilkan(os.path.join(u, "salin.html"), sorted(glob.glob(os.path.join(u, "*.png"))))


def rasio(f):
    w, h = map(int, sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f]).strip().strip(",").split(",")[:2])
    return w / h


def baca(f, *opsi, potong=None):
    """potong = rasio tujuan; bagian tengahnya yang diambil, seperti yang dilakukan Flow."""
    tepi = f"crop='min(iw,ih*{potong:.4f})':'min(ih,iw/{potong:.4f})'," if potong else ""
    r = lari(["ffmpeg", "-v", "error", "-i", f, "-vf", tepi + "scale=180:320", *opsi, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, 320, 180, 3) / 255


def pasangkan(ep, daftar, tuju):
    """Beberapa klip bisa berasal dari gambar yang sama: bedakan dari panjang dan jadwal ucapannya, lalu utamakan unduhan terbaru."""
    if not tuju or len(daftar) == 1 == len(tuju):
        return list(zip(daftar, tuju))
    daftar = daftar[-6:]; tuju = tuju[:6]
    def biaya(f, u):
        b = 10 * abs(durasi(f) - u["detik"]) + .5 * (len(daftar) - 1 - daftar.index(f))
        baris = u["aksi"].get("baris") if ep["_mode"] == "komedi" else None
        if baris and not u["aksi"]["tts"]:
            import komedi
            r = [s["_waktu"][1:] for s in baris]; w = komedi.cari_ucapan(f, len(r), r)
            b += sum(abs(x[0] - y[0]) for x, y in zip(w, r)) if w else 8
        return b
    c = {(f, u["id"]): biaya(f, u) for f in daftar for u in tuju}; n = min(len(daftar), len(tuju))
    pilihan = ((sum(c[f, u["id"]] for f, u in zip(fs, us)), list(zip(fs, us))) for us in itertools.combinations(tuju, n) for fs in itertools.permutations(daftar, n))
    return min(pilihan, key=lambda x: x[0])[1]


def ambil(ep, masuk, timpa):
    """Klip dikenali dari bingkai pertama."""
    klip = sorted((f for x in masuk for f in (glob.glob(os.path.join(glob.escape(x), "*.mp4")) if os.path.isdir(x) else [x])), key=os.path.getmtime)
    semua, kelompok = [u for u in unit(ep) if not u["diam"]], {}
    for u in semua:
        kelompok.setdefault(berkas(ep, u["gambar"]), []).append(u)
    ada_gambar = [g for g in kelompok if os.path.exists(g)]
    bentuk = {f: 16 / 9 if rasio(f) > 1 else 9 / 16 for f in klip}
    acuan = {r: {g: baca(g, "-frames:v", "1", potong=r)[0] for g in ada_gambar} for r in set(bentuk.values())}
    if not ada_gambar:
        sys.exit("Belum ada gambar untuk dicocokkan.")
    with ThreadPoolExecutor(4) as ex:
        awal = list(ex.map(lambda f: baca(f, "-frames:v", "1")[0], klip))
    cocok, asing, isi_ = {}, 0, lambda f: open(f, "rb").read()
    for f, v in zip(klip, awal):
        d = sorted((float(abs(v - x).mean()), g) for g, x in acuan[bentuk[f]].items())
        if d[0][0] > .075 or (len(d) > 1 and d[1][0] < 1.6 * d[0][0]):
            asing += 1; continue
        if bentuk[f] > 1:
            print(f"SALAH RASIO: {os.path.basename(f)} cocok dengan {kelompok[d[0][1]][0]['id']}, tetapi dibuat 16:9; ulangi dengan 9:16"); continue
        cocok.setdefault(d[0][1], []).append(f)
    if asing:
        print(f"{asing} berkas bukan milik episode ini")
    baru = []
    for g, daftar in cocok.items():
        us = kelompok[g]; ada = {isi_(berkas(ep, u["klip"])) for u in us if os.path.exists(berkas(ep, u["klip"]))}
        daftar = [f for f in daftar if isi_(f) not in ada]
        tuju = us if timpa else [u for u in us if not os.path.exists(berkas(ep, u["klip"]))]
        if daftar and not tuju:
            print(f"{us[0]['id']}: sudah ada; pakai --timpa untuk mengganti"); continue
        for f, u in pasangkan(ep, daftar, tuju):
            t = berkas(ep, u["klip"])
            if os.path.exists(t):
                i = 1
                while os.path.exists(f"{t[:-4]}-v{i}.mp4"):
                    i += 1
                os.rename(t, f"{t[:-4]}-v{i}.mp4")
            os.makedirs(os.path.dirname(t), exist_ok=True); shutil.copy(f, t); baru.append(u["id"])
            print(f"{u['id']} <- {os.path.basename(f)}")
    if ep["_mode"] == "komedi" and baru:
        import komedi
        komedi.pasang_waktu(ep, baru)
    kurang = [u["id"] for u in semua if belum(ep, u)]
    print("Semua klip lengkap." if not kurang else "Belum ada: " + ", ".join(kurang))


def buat_diam(ep):
    """Gambar diam dengan dorongan pelan, untuk benda, peta, atau dokumen. Tanpa kredit."""
    for u in unit(ep) if "_unit" in ep or ep["_mode"] != "komedi" else []:
        t = berkas(ep, u["klip"])
        if u["diam"] and not os.path.exists(t):
            os.makedirs(os.path.dirname(t), exist_ok=True); n = math.ceil(u["detik"] * 24)
            w, h = 720, 1280
            lari(["ffmpeg", "-v", "error", "-y", "-i", berkas(ep, u["gambar"]), "-vf",
                  f"scale={w * 3}:{h * 3}:force_original_aspect_ratio=increase,crop={w * 3}:{h * 3},zoompan=z='1+0.05*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={w}x{h}:fps=24",
                  "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", t])


def lihat(ep, apa, pilih):
    """Satu lembar kecil untuk dilihat, bukan satu gambar per berkas."""
    d = os.path.join(ep["_dir"], "periksa"); os.makedirs(d, exist_ok=True); keluar = os.path.join(d, f"{apa}.png")
    if apa == "gambar":
        f = list({berkas(ep, u["gambar"]): (u["id"], berkas(ep, u["gambar"])) for u in reversed(unit(ep)) if punya(ep, u, "gambar") and (not pilih or u["id"] in pilih)}.values())[::-1]
        if not f:
            sys.exit("Belum ada gambar.")
        kol = min(len(f), 8 if len(f) > 8 else 4); w = min(400, 1600 // kol) // 2 * 2; h = w * 16 // 9 // 2 * 2
        masuk = [x for _, p in f for x in ("-i", p)]
        letak = "|".join(f"{i % kol * w}_{i // kol * h}" for i in range(len(f)))
        fc = "".join(f"[{i}]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1[a{i}];" for i in range(len(f))) + "".join(f"[a{i}]" for i in range(len(f)))
        lari(["ffmpeg", "-v", "error", "-y", *masuk, "-filter_complex", fc + (f"xstack=inputs={len(f)}:layout={letak}:fill=black" if len(f) > 1 else "null"), "-frames:v", "1", keluar])
        for n, p in f:
            x = baca(p, "-frames:v", "1").reshape(-1, 3); c, y = x.max(1) - x.min(1), x @ [.2126, .7152, .0722]
            luar = ep["_mode"] == "kota" and (c.mean() < .18 or y.mean() > .5 or (y > .9).mean() > .04)
            print(f"{n}: warna {c.mean():.2f} terang {y.mean():.2f}" + ("  PUCAT" if luar else ""))
        if ep["_mode"] == "kota":
            print("Sasaran rata-rata warna 0.24-0.32")
    else:
        f = [(u["id"], berkas(ep, u["klip"])) for u in unit(ep) if not u["diam"] and punya(ep, u, "klip") and (not pilih or u["id"] in pilih)] if apa == "klip" else [("hasil", os.path.join(ep["_dir"], "hasil.mp4"))]
        if not f or not os.path.exists(f[0][1]):
            sys.exit(f"Belum ada {apa}.")
        datar = ep["_mode"] == "komedi" and ep.get("format", "4:3") != "9:16"
        w, h, isi_ = ((197, 148, 6) if apa == "hasil" and ep.get("format", "4:3") == "4:3" else (264, 148, 6)) if datar else (132, 234, 6)
        if apa == "hasil":
            isi_ = 24
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            def strip(i):
                o = os.path.join(tmp, f"{i}.png"); p = f[i][1]
                lari(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", f"fps={isi_ / durasi(p) * 1.001:.5f},scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,tile={8 if apa == 'hasil' else isi_}x{3 if apa == 'hasil' else 1}", "-frames:v", "1", o])
                return o
            with ThreadPoolExecutor(4) as ex:
                s = list(ex.map(strip, range(len(f))))
            kol = 1 if datar or len(s) < 5 else 2
            letak = "|".join(f"{i % kol * w * isi_}_{i // kol * h}" for i in range(len(s)))
            lari(["ffmpeg", "-v", "error", "-y", *[x for o in s for x in ("-i", o)], "-filter_complex", f"xstack=inputs={len(s)}:layout={letak}:fill=black" if len(s) > 1 else "null", "-frames:v", "1", keluar])
        if apa == "klip":
            print("Urutan (kiri-kanan, atas-bawah): " + " ".join(n for n, _ in f))
    print(keluar)
