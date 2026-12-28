"""Mode komedi: dialog tokoh, beberapa shot per klip, subtitle kuning, suara teredam."""
import json, math, os, platform, re, subprocess, sys, tempfile
import numpy as np
from umum import ada_audio, berkas, durasi, kredit, sh, waktu_srt

KATA_PER_DETIK = 2.2
MAKS_KATA = 9
RATA_TENGAH = 1 if platform.machine() == "arm64" else 2   # nilai NSTextAlignmentCenter
FPS = 24
KANVAS = {"4:3": (960, 720), "9:16": (1080, 1920), "9:16-kotak": (1080, 1920)}
_bingkai = {}

def bingkai(path, mulai, lama):
    """Potongan ffmpeg untuk membuang garis hitam atas-bawah yang kadang ditambahkan Omni.
    Diperiksa per shot, karena dalam satu klip garisnya bisa ada di satu shot saja."""
    kunci = (path, mulai, lama)
    if kunci not in _bingkai:
        # abaikan tepi shot supaya sisa frame dari shot sebelah tidak ikut dihitung
        tepi = min(0.15, lama / 4)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(mulai + tepi), "-t", str(lama - 2 * tepi), "-i", path, "-an", "-vf", "cropdetect=limit=20:round=2:reset=0",
                            "-f", "null", "-"], capture_output=True, text=True)
        w, h = map(int, sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", path]).strip().split(",")[:2])
        hasil = ""
        temuan = re.findall(r"crop=(-?\d+):(-?\d+):(\d+):(\d+)", r.stderr)
        if temuan:
            _, th, _, ty = map(int, temuan[-1])
            atas, bawah = ty, h - th - ty
            # hanya garis yang simetris dan tipis; adegan gelap tidak boleh ikut terpotong
            if min(atas, bawah) >= 4 and abs(atas - bawah) <= 6 and atas + bawah <= h * 0.25:
                # tepi garis hitam makin lebar setelah diperbesar, jadi sisihkan lebih banyak
                sisih = 2 if h <= 360 else round(h / 160) * 2
                hasil = f"crop={w}:{(th - 2 * sisih) // 2 * 2}:0:{ty + sisih},"
        _bingkai[kunci] = hasil
    return _bingkai[kunci]

ISI_ARAH = {"perkara": "kata benda yang dipersoalkan", "mau": "tokoh ini ingin apa", "halangan": "tetapi apa yang menghalangi",
            "aneh": "satu hal yang tidak wajar", "balik": "pembalikannya", "akhir": "kalimat terakhir"}

BATAS_PERKARA = 6.0       # detik; penonton harus sudah tahu ini tentang apa

def cek_arah(ep):
    """Apakah arah cerita jelas sejak awal? Lihat references/komedi.md, bagian Naskah."""
    arah = ep.get("arah")
    if not arah:
        return [], ["belum ada kartu arah (kunci 'arah')"]
    masalah = [f"kartu arah: '{k}' kosong ({v})" for k, v in ISI_ARAH.items() if not arah.get(k)]
    kata = arah.get("perkara") or []
    kata = [k.lower() for k in ([kata] if isinstance(kata, str) else kata)]
    if not kata:
        return masalah, []
    t, baris = 0.0, 0
    for klip in ep["klip"]:
        for s in klip["shot"]:
            if s.get("teks"):
                baris += 1
            layar = f"{s.get('teks', '')} {s.get('label', '')}".lower()
            if any(k in layar for k in kata):
                mulai = t + (0 if any(k in s.get("label", "").lower() for k in kata) else s.get("jeda", 0))
                if baris > 2 or mulai > BATAS_PERKARA:
                    masalah.append(f"perkara '{'/'.join(kata)}' baru disebut di detik {mulai:.0f} (baris {baris}); harus di dua baris pertama")
                return masalah, []
            t += s["selesai"] - s["mulai"]
    return masalah + [f"perkara '{'/'.join(kata)}' tidak pernah disebut; penonton tidak tahu ini tentang apa"], []

def cek(ep):
    masalah, catatan = cek_arah(ep)
    total = 0.0
    tokoh = ep.get("tokoh", {})
    for klip in ep["klip"]:
        n, d = klip["id"], klip["durasi"]
        if not (isinstance(d, int) and 3 <= d <= 15):
            masalah.append(f"klip {n}: durasi {d} harus bilangan bulat 3-15 detik")
        elif d > 10:
            catatan.append(f"klip {n}: {d} dtk; detik ke-11 dst. berharga dua kali lipat dan butuh paket berbayar")
        if len(klip.get("referensi", [])) > 6:
            masalah.append(f"klip {n}: lebih dari 6 gambar referensi")
        akhir = 0.0
        for i, s in enumerate(klip["shot"], 1):
            nama = f"klip {n} shot {i}"
            m, k = s["mulai"], s["selesai"]
            if k <= m:
                masalah.append(f"{nama}: selesai harus lebih besar dari mulai"); continue
            if "file" not in s and m < akhir - 1e-6:
                masalah.append(f"{nama}: tumpang tindih dengan shot sebelumnya")
            if "file" not in s and k > d + 0.11:   # sama dengan toleransi di rakit; sisanya menahan frame terakhir
                masalah.append(f"{nama}: melewati durasi klip ({k} > {d})")
            if "file" not in s:
                akhir = k
            pj = k - m
            total += pj
            if s.get("teks"):
                if tokoh and s.get("tokoh") not in tokoh:
                    masalah.append(f"{nama}: tokoh '{s.get('tokoh')}' tidak ada di daftar tokoh")
                kata = len(s["teks"].split())
                if kata > MAKS_KATA:
                    catatan.append(f"{nama}: {kata} kata; target 4-5, maksimal {MAKS_KATA}")
                suara = s.get("suara") and berkas(ep, s["suara"])
                if suara and os.path.exists(suara):
                    perlu = s.get("jeda", 0) + durasi(suara) / s.get("tempo", 1)
                    sumber = "suara asli"
                else:
                    perlu = s.get("jeda", 0) + kata / KATA_PER_DETIK
                    sumber = "perkiraan"
                if perlu > pj + 0.15 and not ("_unit" in ep and sumber == "perkiraan"):
                    pesan = f"{nama}: dialog butuh {perlu:.1f} dtk ({sumber}), shot hanya {pj:.1f} dtk"
                    (masalah if sumber == "suara asli" else catatan).append(pesan)
            elif pj > 4:
                catatan.append(f"{nama}: {pj:.1f} dtk tanpa dialog; contoh di video rata-rata sekitar 2 dtk")
    shot = sum(len(k["shot"]) for k in ep["klip"])
    print(f"{ep.get('judul', 'episode')}: {shot} shot, {total:.1f} dtk, "
          f"rata-rata {total / max(shot, 1):.1f} dtk/shot")
    if "_unit" in ep:
        from umum import ringkas_kredit
        g = len({u["gambar"] for u in ep["_unit"] if not os.path.exists(berkas(ep, u["gambar"]))})
        print(f"Biaya: {g} gambar baru, {ringkas_kredit(ep)}")
    for c in catatan:
        print("  catatan:", c)
    for m in masalah:
        print("  MASALAH:", m)
    print("Siap." if not masalah else f"{len(masalah)} masalah harus diperbaiki.")
    return not masalah

JXA = r"""
ObjC.import('AppKit'); ObjC.import('CoreGraphics');
function run(a) {
  const jobs = JSON.parse($.NSString.stringWithContentsOfFileEncodingError(a[0], 4, null).js);
  for (const j of jobs) {
    const rep = $.NSBitmapImageRep.alloc.initWithBitmapDataPlanesPixelsWidePixelsHighBitsPerSampleSamplesPerPixelHasAlphaIsPlanarColorSpaceNameBytesPerRowBitsPerPixel(
      null, j.w, j.h, 8, 4, true, false, $.NSDeviceRGBColorSpace, 0, 0);
    $.NSGraphicsContext.saveGraphicsState;
    $.NSGraphicsContext.setCurrentContext($.NSGraphicsContext.graphicsContextWithBitmapImageRep(rep));
    const ps = $.NSMutableParagraphStyle.alloc.init; ps.setAlignment(j.center);
    const font = $.NSFont.fontWithNameSize('Arial-BoldMT', j.size);
    const draw = (color, stroke) => {
      const d = $.NSMutableDictionary.alloc.init;
      d.setObjectForKey(font, 'NSFont'); d.setObjectForKey(ps, 'NSParagraphStyle');
      d.setObjectForKey(color, 'NSColor');
      if (stroke) { d.setObjectForKey(color, 'NSStrokeColor'); d.setObjectForKey($(stroke), 'NSStrokeWidth'); }
      const s = $.NSString.alloc.initWithUTF8String(j.text);
      const box = s.boundingRectWithSizeOptionsAttributes($.NSMakeSize(j.w * 0.86, j.h), 1, d);
      s.drawWithRectOptionsAttributes($.NSMakeRect(j.w * 0.07, j.bottom, j.w * 0.86, Math.ceil(box.size.height)), 1, d);
    };
    $.CGContextSetLineJoin($.NSGraphicsContext.currentContext.CGContext, 1);  // sudut bulat, tanpa duri di huruf M
    draw($.NSColor.blackColor, 14);
    draw(j.putih ? $.NSColor.whiteColor : $.NSColor.colorWithSRGBRedGreenBlueAlpha(0.98, 0.941, 0, 1), 0);
    $.NSGraphicsContext.restoreGraphicsState;
    rep.representationUsingTypeProperties(4, $()).writeToFileAtomically(j.out, true);
  }
}
"""

# ---------------------------------------------------------------- satu gambar per sudut kamera
MAKS_KLIP, JEDA = 10, .5          # detik ke-11 dst. dua kali lipat; jeda antarbaris harus terdengar supaya bisa dipotong


def lama_baris(ep, s):
    if s.get("durasi"):
        return s["durasi"]
    if not s.get("teks"):
        return 1.5
    if ep.get("suara") == "tts" and os.path.exists(berkas(ep, s["suara"])):
        return s.get("jeda", 0) + durasi(berkas(ep, s["suara"])) / s.get("tempo", 1) + .2
    return max(1.2, s.get("jeda", 0) + len(s["teks"].split()) / KATA_PER_DETIK + .3)


def siapkan(ep):
    """Ubah "set" (sudut kamera) dan "shot" menjadi satuan klip Flow, lalu ke bentuk yang dibaca perakit."""
    tts = ep.get("suara") == "tts"; ep["_unit"] = []
    for i, s in enumerate(ep["shot"], 1):
        if s.get("set") not in ep["set"]:
            sys.exit(f"shot {i}: set '{s.get('set')}' tidak ada; pilihannya {', '.join(ep['set'])}")
        if s.get("teks") and s.get("tokoh") not in ep["tokoh"]:
            sys.exit(f"shot {i}: tokoh '{s.get('tokoh')}' tidak ada di daftar tokoh")
        s.update(_no=i)
        if s.get("teks") and not tts and "suara_set" not in s and ep["set"][s["set"]].get("diam") and s["tokoh"] in ep["set"]:
            s["suara_set"] = s["tokoh"]           # gambar diam tidak bersuara; dialognya diucapkan di klip tokohnya
        if s.get("suara_set") and s["suara_set"] not in ep["set"]:
            sys.exit(f"shot {i}: suara_set '{s['suara_set']}' tidak ada")
        if s.get("teks") and tts:
            s.setdefault("suara", f"suara/{i:02}-{s['tokoh']}.wav")
    for n, x in ep["set"].items():
        x.setdefault("gambar", f"gambar/{n}.png"); x.setdefault("klip", f"klip/{n}.mp4")
        pinjam = [s for s in ep["shot"] if s.get("suara_set") == n and not tts]
        isi_ = [s for s in ep["shot"] if s.get("suara_set", n) == n and (s["set"] == n or s in pinjam)]
        lihat_ = [s for s in ep["shot"] if s["set"] == n and s.get("suara_set", n) != n and not tts]      # tampil di sini, suaranya dari set lain
        isi_ += [dict(_no=s["_no"], set=n, durasi=lama_baris(ep, s), _tampil=s) for s in lihat_]
        if not isi_:
            continue
        ucap, hening = [s for s in isi_ if s.get("teks") and not x.get("diam")], [s for s in isi_ if not s.get("teks") or x.get("diam")]
        lama = {s["_no"]: lama_baris(ep, s) for s in isi_}; bagian = [[]]
        if tts and ucap:                       # satu rentang bicara umum, dipakai ulang untuk semua baris
            a, b = x.get("bicara", (0, min(6, max(max(lama[s["_no"]] for s in ucap), sum(lama[s["_no"]] for s in ucap) / 2)))); t = a
            for s in ucap:
                t = t if t + lama[s["_no"]] <= b + .01 else a
                s["_rencana"] = (0, t, t + lama[s["_no"]]); t += lama[s["_no"]]
            bagian[0], t = list(ucap), b
        else:
            t = .2
            for s in ucap:                     # setiap baris punya waktunya sendiri di dalam klip
                if bagian[-1] and t + lama[s["_no"]] > MAKS_KLIP - .2:
                    bagian.append([]); t = .2
                s["_rencana"] = (len(bagian) - 1, t, t + lama[s["_no"]]); bagian[-1].append(s); t += lama[s["_no"]] + JEDA
        if hening:                             # shot tanpa dialog berbagi satu ekor hening
            pj = max(lama[s["_no"]] for s in hening); jumlah = min(max(pj, 3 if not ucap else pj), max(pj, sum(lama[s["_no"]] for s in hening)))
            a, b = x.get("hening", (t, t + jumlah))
            if not ucap and "hening" not in x:
                a, b = 0, jumlah
            if b > MAKS_KLIP and not x.get("diam") and "hening" not in x:
                bagian.append([]); a, b = 0, jumlah
            t = a
            for s in hening:
                t = t if t + lama[s["_no"]] <= b + .01 else a
                s["_rencana"] = (len(bagian) - 1, t, t + lama[s["_no"]]); t += lama[s["_no"]]
            x["_hening"] = (len(bagian) - 1, a, b)
        for j in range(len(bagian)):
            milik = [s for s in isi_ if s["_rencana"][0] == j]; akhir = max([s["_rencana"][2] for s in milik] + ([x["_hening"][2]] if x.get("_hening", (None,))[0] == j else []) + ([x["bicara"][1]] if "bicara" in x else []))
            berkas_ = x["klip"] if j == 0 else f"{x['klip'][:-4]}-{j + 1}.mp4"
            u = dict(id=n if j == 0 else f"{n}-{j + 1}", gambar=x["gambar"], klip=berkas_, detik=max(3, math.ceil(akhir - .05)) if not x.get("diam") else akhir + .2, diam=x.get("diam"),
                     judul=x.get("judul", n) + (f", {len(bagian[j])} baris" if bagian[j] else ""), adegan=x.get("adegan", ""), hindari=x.get("hindari", ""))
            u["aksi"] = dict(set=x, baris=bagian[j], tts=tts and bool(ucap), hening=x.get("_hening") if x.get("_hening", (None,))[0] == j else None, unit=u)
            ep["_unit"].append(u)
            for s in milik:
                if "_tampil" in s:                # rekam posisi gambarnya di shot asli
                    s["_tampil"]["_gambar"] = (berkas_, s["_rencana"][1])
                else:
                    s["file"] = berkas_
    shot = []
    for s in ep["shot"]:
        r = s["_waktu"] = s.pop("_rencana"); d = {k: v for k, v in s.items() if k not in ("durasi", "suara") and k[0] != "_"}
        d["mulai"], d["selesai"] = round(s.get("mulai", r[1]), 2), round(s.get("selesai", s.get("mulai", r[1]) + r[2] - r[1]), 2)
        if "_gambar" in s:                        # gambar dari satu set, suara dari set lain
            m, k = d["mulai"], d["selesai"]; ep.setdefault("_petik", []).append((s["file"], m, k, f"suara/petik-{s['_no']:02}.wav"))
            d.update(file=s["_gambar"][0], mulai=round(s["_gambar"][1], 2), selesai=round(s["_gambar"][1] + k - m, 2), suara=f"suara/petik-{s['_no']:02}.wav")
        if tts and s.get("teks"):
            d["suara"] = s["suara"]
        if tts:
            d.setdefault("audio_klip", False)
        shot.append(d)
    ep["klip"] = [{"id": "1", "file": shot[0]["file"], "durasi": 3, "shot": shot}]


def gerak(ep, a):
    """Prompt gerak satu sudut kamera: siapa bicara, kapan, dan kapan diam."""
    x, u, baris = a["set"], a["unit"], a["baris"]; from umum import isi
    b = ["Animate the attached image as the first frame. Keep every face, hand, outfit, object, colour and the low-polygon early-2000s console game look exactly as they are."]
    diam = x.get("aksi_diam", "stares, blinks and barely moves")
    if baris and not a["tts"]:
        b.append("DIALOGUE in Indonesian, only these lines, at these times, each spoken once by the named person in the same voice throughout, with small stiff mouth movements:")
        for s in baris:
            t = ep["tokoh"][s["tokoh"]]; _, m, k = s["_waktu"]
            b.append(f"{m:.1f}-{k:.1f} s, {t.get('nama', s['tokoh'])} {s.get('cara') or t.get('nada', 'says')}: \"{s.get('ucapan', s['teks'])}\"")
        b.append("Between the lines there is a clear silent pause with the mouth closed.")
    elif baris:
        w = x.get("bicara", (0, max(s["_waktu"][2] for s in baris)))
        b.append(f"From {w[0]:g} to {w[1]:.0f} s the person talks without a break, with small stiff mouth movements. No voice is heard.")
    if a["hening"]:
        _, m, k = a["hening"]; b.append(f"From {m:.1f} to {k:.1f} s nobody speaks, all mouths are closed; {isi(ep, diam)}.")
    if x.get("aksi"):
        b.append(f"ACTION: {isi(ep, x['aksi'])}")
    b.append(f"CAMERA: {x.get('kamera', 'completely still, locked off')}, one continuous shot, no cuts. The camera never orbits.")
    b.append("MOTION: stiff, slightly choppy game animation, simple cloth, no motion blur. SOUND: " + ("the dialogue, dry and close, and " if baris and not a["tts"] else "") + "quiet ambience of the place. No music.")
    b.append("AVOID: subtitles or text, other voices, extra words, new people, extra fingers, objects appearing or disappearing, changing clothes, zoom, modern photoreal look." + (f" {x['hindari_gerak']}" if x.get("hindari_gerak") else ""))
    return " ".join(b)


def petik(ep):
    """Ambil suara satu baris dari klip tokohnya, untuk shot yang memperlihatkan hal lain."""
    for f, m, k, w in ep.get("_petik", []):
        if os.path.exists(berkas(ep, f)):
            os.makedirs(os.path.dirname(berkas(ep, w)), exist_ok=True)
            sh(["ffmpeg", "-v", "error", "-y", "-ss", str(m), "-t", f"{k - m:.3f}", "-i", berkas(ep, f), "-vn", "-ac", "1", berkas(ep, w)])


def cari_ucapan(path, n, rencana=None):
    """Potong klip di n-1 jeda terpanjang; jeda di dekat batas yang dijadwalkan diutamakan daripada jeda di koma. -> [(mulai, selesai)] atau None bila jedanya kurang."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-af", "highpass=f=120,lowpass=f=4000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.int16) / 32768; h = 320
    if len(x) < h * 10:
        return None
    db = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-5); dasar, puncak = np.percentile(db, 8), np.percentile(db, 95)
    if puncak - dasar < 10:
        return None
    ada = np.convolve(db, np.ones(5) / 5, "same") > dasar + .45 * (puncak - dasar)
    e = np.flatnonzero(np.diff(np.r_[0, ada.astype(int), 0])).reshape(-1, 2) * h / 16000
    e = [list(z) for z in e if z[1] - z[0] > .12]
    batas = [(rencana[i][1] + rencana[i + 1][0]) / 2 for i in range(n - 1)] if rencana else []
    def nilai(i):
        a, b = e[i][1], e[i + 1][0]
        return b - a - (.3 * min(min(abs((a + b) / 2 - x) for x in batas), 1.5) if batas else 0)
    while len(e) > n:                          # gabungkan mulai dari jeda yang paling tidak penting
        i = min(range(len(e) - 1), key=nilai); e[i][1] = e.pop(i + 1)[1]
    if len(e) < n:
        return None
    akhir = len(x) / 16000; hasil = []
    for i, (a, b) in enumerate(e):
        kiri, kanan = (e[i - 1][1] + a) / 2 if i else 0, (b + e[i + 1][0]) / 2 if i < n - 1 else akhir - .05
        hasil.append((round(float(max(a - .15, kiri)), 2), round(float(min(b + .3, kanan)), 2)))
    return hasil


def pasang_waktu(ep, baru):
    """Setelah klip datang: catat waktu ucapan yang sebenarnya, atau rentang bicara untuk mode tts, ke episode.json."""
    asli = json.load(open(ep["_berkas"], encoding="utf-8"))
    for u in ep["_unit"]:
        a = u["aksi"]
        if u["id"] not in baru:
            continue
        x = asli["set"][u["id"] if u["id"] in asli["set"] else u["id"].rsplit("-", 1)[0]]
        if a["tts"]:
            x["bicara"] = [0, round(max(s["_waktu"][2] for s in a["baris"]), 2)]
            if a["hening"]:
                x["hening"] = [round(v, 2) for v in a["hening"][1:]]
        elif a["baris"]:
            w = cari_ucapan(berkas(ep, u["klip"]), len(a["baris"]), [s["_waktu"][1:] for s in a["baris"]])
            if not w:
                print(f"  {u['id']}: jeda antarbaris tidak jelas; isi mulai dan selesai sendiri, atau ulang klipnya"); continue
            kata = [len(s["teks"].split()) for s in a["baris"]]; tempo = sum(kata) / sum(k - m for m, k in w)
            ragu = [s["_no"] for s, c, (m, k) in zip(a["baris"], kata, w) if not .45 < (c / tempo) / (k - m) < 2.2]
            for s, (m, k) in zip(a["baris"], w):
                asli["shot"][s["_no"] - 1].update(mulai=m, selesai=k)
            print(f"  {u['id']}: {len(w)} baris ditemukan" + (f"; periksa shot {', '.join(map(str, ragu))}" if ragu else ""))
    json.dump(asli, open(ep["_berkas"], "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def belah(ep, rekaman, tokoh, timpa):
    """Mode tts: satu rekaman per tokoh, dipotong menjadi satu WAV per baris dengan cara yang sama seperti narasi."""
    import dokumenter
    baris = [s for s in ep["shot"] if s.get("teks") and s.get("tokoh") == tokoh]
    if not baris:
        sys.exit(f"Tokoh '{tokoh}' tidak punya baris; pilihannya {', '.join(ep['tokoh'])}")
    dokumenter.belah({"_dir": ep["_dir"], "shot": [dict(id=str(s["_no"]), suara=s["suara"], narasi=s["teks"]) for s in baris]}, rekaman, timpa)


def gambar_subtitle(jobs, tmp):
    js, dat = os.path.join(tmp, "sub.js"), os.path.join(tmp, "sub.json")
    open(js, "w").write(JXA)
    json.dump(jobs, open(dat, "w"))
    sh(["osascript", "-l", "JavaScript", js, dat])
    for j in jobs:
        if not os.path.exists(j["out"]):
            sys.exit("Subtitle gagal digambar: " + j["text"])

def rakit(ep, keluar):
    if not cek(ep):
        sys.exit("Perbaiki masalah di atas dulu.")
    fmt = ep.get("format", "4:3")
    W, H = KANVAS[fmt]
    vw, vh = (1080, 810) if fmt == "9:16-kotak" else (W, H)
    redam = ep.get("redam_hz", 3000)
    lembut = ep.get("tekstur_ps2", True)
    keluar = keluar or os.path.join(ep["_dir"], "hasil.mp4")
    shots = [(k, s) for k in ep["klip"] for s in k["shot"]]
    for k, s in shots:
        f = s.get("file", k["file"])      # shot boleh diambil dari hasil generasi lain
        if not os.path.exists(berkas(ep, f)):
            sys.exit(f"Klip {k['id']} belum ada: {f}")
        if s["selesai"] > durasi(berkas(ep, f)) + 0.1:
            sys.exit(f"Klip {k['id']}: {f} hanya {durasi(berkas(ep, f)):.1f} dtk, shot diminta sampai {s['selesai']} dtk")
        for kunci in ("suara", "sfx"):
            if s.get(kunci) and not os.path.exists(berkas(ep, s[kunci])):
                sys.exit(f"Berkas {kunci} belum ada: {s[kunci]}")
    with tempfile.TemporaryDirectory() as tmp:
        jobs, srt, t = [], [], 0.0
        uk = round(vh * 0.05) if fmt != "9:16" else 62
        dasar = {"4:3": 34, "9:16": 420, "9:16-kotak": (H - vh) // 2 + 34}[fmt]
        for i, (_, s) in enumerate(shots):
            pj = round((s["selesai"] - s["mulai"]) * FPS) / FPS
            if s.get("teks"):
                jobs.append(dict(text=s["teks"], w=W, h=H, size=uk, bottom=dasar, center=RATA_TENGAH,
                                 out=os.path.join(tmp, f"s{i}.png")))
                srt.append((t + s.get("jeda", 0), t + pj, s["teks"]))
            if s.get("label"):       # keterangan di atas gambar, misalnya nama kasus atau tempat
                puncak = {"4:3": H, "9:16": H - 220, "9:16-kotak": (H + vh) // 2}[fmt]
                jobs.append(dict(text=s["label"], w=W, h=H, size=uk, bottom=puncak - 26 - round(uk * 1.25), center=RATA_TENGAH,
                                 putih=True, out=os.path.join(tmp, f"l{i}.png")))
            t += pj
        if jobs:
            gambar_subtitle(jobs, tmp)
        bagian = []
        for i, (k, s) in enumerate(shots):
            klip = berkas(ep, s.get("file", k["file"]))
            frame = round((s["selesai"] - s["mulai"]) * FPS)
            pj = frame / FPS
            cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(s["mulai"]), "-t", f"{pj:.4f}", "-i", klip]
            # potong tengah ke rasio tujuan; tekstur PS2 = turunkan resolusi lalu perbesar halus
            geser = max(-1.0, min(1.0, s.get("geser", 0)))
            # "potong": [atas, bawah] = bagian tinggi yang dibuang manual, misalnya garis hitam di satu sisi
            atas, bawah = s.get("potong", [0, 0])
            tepi = f"crop=iw:ih*{1 - atas - bawah:.4f}:0:ih*{atas}," if atas or bawah else bingkai(klip, s["mulai"], pj)
            v = (f"[0:v]fps={FPS},{tepi}crop='min(iw,ih*{vw}/{vh})':'min(ih,iw*{vh}/{vw})'"
                 f":'(iw-ow)/2*(1+{geser})':'(ih-oh)/2'")
            if lembut:
                kecil = 480 / min(vw, vh)
                v += f",scale={round(vw * kecil / 2) * 2}:{round(vh * kecil / 2) * 2}:flags=area"
            v += f",scale={vw}:{vh}:flags=bilinear,setsar=1,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black"
            v += f",tpad=stop_mode=clone:stop_duration=1,trim=end_frame={frame},setpts=PTS-STARTPTS"
            n = 1
            if s.get("teks"):
                cmd += ["-i", os.path.join(tmp, f"s{i}.png")]
                mulai = s.get("jeda", 0)
                v += f"[v0];[v0][{n}:v]overlay=0:0:enable='gte(t,{mulai})'"
                n += 1
            if s.get("label"):
                cmd += ["-i", os.path.join(tmp, f"l{i}.png")]
                v += f"[v1];[v1][{n}:v]overlay=0:0"
                n += 1
            v += ",format=yuv420p[v]"
            # audio klip: dipakai kalau tidak ada suara TTS, atau kalau diminta
            asli = s.get("audio_klip", not s.get("suara")) and ada_audio(klip)
            if asli:
                src = "[0:a]"
            else:
                cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
                src = f"[{n}:a]"; n += 1
            rapi = f"apad,atrim=0:{pj:.5f},asetpts=PTS-STARTPTS"
            st = "aresample=48000,aformat=channel_layouts=stereo"
            # suara dari balik pintu atau tembok: buang nada tinggi, beri sedikit gema ruang
            balik = f"lowpass=f={s['redam_klip']}:p=2,lowpass=f={s['redam_klip']}:p=2,aecho=0.9:0.6:45:0.18," if s.get("redam_klip") else ""
            a = [f"{src}{st},{balik}volume={s.get('volume_klip', 1)},{rapi}[a0]"]
            campur = ["[a0]"]
            if s.get("suara"):
                cmd += ["-i", berkas(ep, s["suara"])]
                ms = int(s.get("jeda", 0) * 1000)
                a.append(f"[{n}:a]{st},atempo={s.get('tempo', 1)},adelay={ms}|{ms},{rapi}[a1]")
                campur.append("[a1]"); n += 1
            if s.get("sfx"):
                cmd += ["-i", berkas(ep, s["sfx"])]
                a.append(f"[{n}:a]{st},volume={s.get('volume_sfx', 0.7)},{rapi}[a2]")
                campur.append("[a2]"); n += 1
            a.append(f"{''.join(campur)}amix=inputs={len(campur)}:normalize=0[a]")
            out = os.path.join(tmp, f"b{i:03}.mov")
            sh(cmd + ["-filter_complex", v + ";" + ";".join(a), "-map", "[v]", "-map", "[a]",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-c:a", "pcm_s16le",
                      "-t", f"{pj:.5f}", out])
            bagian.append(out)
        daftar = os.path.join(tmp, "daftar.txt")
        open(daftar, "w").write("".join(f"file '{b}'\n" for b in bagian))
        # dialog dan efek diredam seperti cutscene PS2; musik tidak ikut diredam
        rantai = "acompressor=threshold=-20dB:ratio=3:attack=5:release=80"
        if redam:
            rantai = f"lowpass=f={redam}," + rantai + ",aecho=0.9:0.5:28:0.12"
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", daftar]
        fc = f"[0:a]{rantai}[d]"
        if ep.get("musik"):
            cmd += ["-stream_loop", "-1", "-i", berkas(ep, ep["musik"])]
            fc += (f";[d]asplit=2[d1][kunci];[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={ep.get('volume_musik', 0.18)}[m0]"
                   # musik mengecil sendiri saat ada dialog
                   ";[m0][kunci]sidechaincompress=threshold=0.03:ratio=4:attack=15:release=250[m]"
                   ";[d1][m]amix=inputs=2:duration=first:normalize=0[d2]")
        else:
            fc += ";[d]anull[d2]"
        fc += ";[d2]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
        sh(cmd + ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium",
                  "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{t:.4f}",
                  "-movflags", "+faststart", keluar])
        with open(os.path.splitext(keluar)[0] + ".srt", "w", encoding="utf-8") as f:
            for i, (m, k, teks) in enumerate(srt, 1):
                f.write(f"{i}\n{waktu_srt(m)} --> {waktu_srt(k)}\n{teks}\n\n")
    print(f"Jadi: {keluar} ({durasi(keluar):.1f} dtk, {W}x{H})")

def perbesar(ep, sumber):
    """Klip -> 2x dengan VideoToolbox -> turunkan ke 480 baris. Audio disalin tanpa diubah."""
    folder = os.path.join(ep["_dir"], "klip-480p")
    os.makedirs(folder, exist_ok=True)
    with open(sumber, encoding="utf-8") as f:
        baru = json.load(f)
    peta = {}
    with tempfile.TemporaryDirectory() as tmp:
        alat = os.path.join(tmp, "upscale")
        sh(["swiftc", "-O", os.path.join(os.path.dirname(os.path.abspath(__file__)), "upscale.swift"), "-o", alat])
        for i, k in enumerate(baru.get("klip", []), 1):
            k.setdefault("id", str(i)); k.setdefault("file", f"klip/k{k['id']}.mp4")
        if "set" in baru:
            sys.exit("perbesar hanya untuk episode format lama; episode baru cukup memakai resolusi 720p bila perlu.")
        for k in baru["klip"]:
            for bagian in [k] + k["shot"]:
                f = bagian.get("file")
                if not f:
                    continue
                if f not in peta:
                    peta[f] = os.path.join("klip-480p", os.path.basename(f))
                    perbesar_satu(alat, berkas(ep, f), os.path.join(ep["_dir"], peta[f]))
                bagian["file"] = peta[f]
    tujuan = os.path.splitext(sumber)[0] + "-480p.json"
    with open(tujuan, "w", encoding="utf-8") as f:
        json.dump(baru, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("Rakit dengan:", tujuan)

def perbesar_satu(alat, masuk, keluar):
    v = json.loads(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams", "-of", "json", masuk]))["streams"][0]
    w, h, fps = v["width"], v["height"], v["r_frame_rate"]
    if h >= 480:
        sys.exit(f"{masuk} sudah {w}x{h}, tidak perlu diperbesar.")
    # label warna harus ikut, kalau hilang warnanya bergeser saat dirakit
    label = []
    for kunci, opsi in (("color_space", "-colorspace"), ("color_primaries", "-color_primaries"),
                        ("color_transfer", "-color_trc"), ("color_range", "-color_range")):
        if v.get(kunci, "unknown") != "unknown":
            label += [opsi, v[kunci]]
    baca = subprocess.Popen(["ffmpeg", "-v", "error", "-i", masuk, "-map", "0:v:0", "-f", "rawvideo", "-pix_fmt", "nv12", "-"],
                            stdout=subprocess.PIPE)
    ai = subprocess.Popen([alat, str(w), str(h), "2"], stdin=baca.stdout, stdout=subprocess.PIPE)
    baca.stdout.close()
    tulis = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "nv12", "-s", f"{2 * w}x{2 * h}",
                              "-r", fps] + label + ["-i", "-", "-i", masuk, "-map", "0:v", "-map", "1:a?",
                              "-vf", f"scale={round(w * 480 / h / 2) * 2}:480:flags=lanczos,setsar=1", "-pix_fmt", "yuv420p",
                              "-c:v", "libx264", "-preset", "slow", "-crf", "14"] + label +
                             ["-c:a", "copy", "-movflags", "+faststart", keluar], stdin=ai.stdout)
    ai.stdout.close()
    if any([tulis.wait(), ai.wait(), baca.wait()]):
        sys.exit(f"Gagal memperbesar {masuk}")
