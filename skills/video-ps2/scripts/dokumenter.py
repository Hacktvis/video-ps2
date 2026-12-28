"""Mode dokumenter: satu narator, satu kalimat per shot, satu kata putih di layar (9:16)."""
import json, math, os, platform, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from umum import ada_audio, berkas, durasi, kredit, muat, punya, sh, waktu_srt

RATA_TENGAH = 1 if platform.machine() == "arm64" else 2   # nilai NSTextAlignmentCenter
W, H, FPS = 1080, 1920, 30
TW, TH, TY = 1000, 150, round(H * 0.78) - 75              # kotak teks, berpusat di 78% tinggi layar
KATA_PER_DETIK = 2.4
EKOR = 0.25                                               # napas setelah kalimat

def kata_layar(teks):
    """Kata yang tampil: kapital, tanpa tanda baca di tepi."""
    return [k for k in (re.sub(r"^\W+|\W+$", "", x).upper() for x in teks.split()) if k]

def jumlah_kata(teks):
    return sum(5 if re.fullmatch(r"\d{4}", k) else 1 for k in kata_layar(teks))

def waktu_kata(teks, mulai, lama):
    """Bagi durasi narasi ke tiap kata menurut panjangnya; tanda baca memberi jeda. Ini perkiraan, bukan penyelarasan."""
    bobot = []
    for x in teks.split():
        k = re.sub(r"^\W+|\W+$", "", x)
        if k:
            bobot.append((k.upper(), (26 if re.fullmatch(r"\d{4}", k) else len(k) + 2) + (4 if x[-1] in ",:;" else 0)))
    total, t, hasil = sum(b for _, b in bobot), mulai, []
    for k, b in bobot:
        d = lama * b / total
        hasil.append((k, t, t + d))
        t += d
    return hasil

def waktu_kata_suara(teks, path, sela, lama):
    """Seperti waktu_kata, tetapi jeda di tanda baca dikunci ke jeda yang terdengar di rekaman."""
    frasa = re.findall(r"[^,:;]+[,:;]?", teks)
    frasa = [f.strip() for f in frasa if re.search(r"\w", f)]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=n=-40dB:d=0.15", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    hening = list(zip([float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r)],
                      [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]))
    hening = [h for h in hening if h[0] > 0.2 and h[1] < lama - 0.2]
    if len(frasa) < 2 or len(hening) < len(frasa) - 1:
        return waktu_kata(teks, sela, lama)
    pilih = sorted(sorted(hening, key=lambda h: h[0] - h[1])[:len(frasa) - 1])
    awal, akhir = [0.0] + [h[1] for h in pilih], [h[0] for h in pilih] + [lama]
    bobot = [sum(z - a for _, a, z in waktu_kata(f.rstrip(",:;"), 0, len(f))) for f in frasa]
    for f, a, z, b in zip(frasa, awal, akhir, bobot):      # frasa dan jeda harus sebanding; kalau tidak, bagi rata
        if not 0.5 < ((z - a) / lama) / (b / sum(bobot)) < 1.8:
            return waktu_kata(teks, sela, lama)
    return [k for f, a, z in zip(frasa, awal, akhir) for k in waktu_kata(f.rstrip(",:;"), sela + a, z - a)]

def lama_bicara(ep, s):
    f = s.get("suara") and berkas(ep, s["suara"])
    if f and os.path.exists(f):
        return durasi(f), True
    return jumlah_kata(s["narasi"]) / KATA_PER_DETIK, False

def durasi_klip(s):
    return max(3, math.ceil(s["durasi"] + 0.1))

def cek(ep):
    masalah, catatan = [], []
    for s in ep["shot"]:
        n, d = s["id"], s["durasi"]
        kosong = [k for k in ("narasi", "adegan", "aksi") if not s.get(k) or "[" in s[k]]
        if kosong:
            masalah.append(f"shot {n}: {', '.join(kosong)} belum diisi")
        perlu, asli = lama_bicara(ep, s)
        perlu += s.get("jeda", 0)
        if perlu > d + 0.05:
            if asli:                              # sebelum direkam cuma perkiraan; belah menyamakan durasinya
                masalah.append(f"shot {n}: narasi {perlu:.1f} dtk, shot hanya {d:.1f} dtk")
        elif asli and d - perlu > 1.6:
            catatan.append(f"shot {n}: {d - perlu:.1f} dtk tanpa narasi")
        if not 1.5 <= d <= 6:
            catatan.append(f"shot {n}: {d} dtk; patokan 3-5 dtk")
        if jumlah_kata(s["narasi"]) > 16:
            catatan.append(f"shot {n}: kalimat panjang ({jumlah_kata(s['narasi'])} kata ucapan)")
        for t in re.findall(r"\{(\w+)\}", s.get("adegan", "") + s.get("aksi", "")):
            if t not in ep.get("tokoh", {}):
                masalah.append(f"shot {n}: tokoh {{{t}}} tidak ada di daftar tokoh")
    total = sum(s["durasi"] for s in ep["shot"])
    kata = sum(jumlah_kata(s["narasi"]) for s in ep["shot"])
    if not 45 <= total <= 75:
        catatan.append(f"panjang {total:.0f} dtk; patokan 45-75 dtk")
    for s in ep["shot"]:
        if punya(ep, s, "klip") and durasi(berkas(ep, s["klip"])) + 0.1 < s.get("mulai", 0) + s["durasi"]:
            masalah.append(f"shot {s['id']}: klip lebih pendek dari yang dibutuhkan ({s.get('mulai', 0) + s['durasi']:.1f} dtk)")
    from umum import ringkas_kredit
    ada = {k: sum(punya(ep, s, k) for s in ep["shot"]) for k in ("gambar", "suara")}; n = len(ep["shot"])
    print(f"{ep['judul']}: {n} shot, {total:.1f} dtk, {kata / total:.1f} kata/dtk. Belum ada: {n - ada['gambar']} gambar, {n - ada['suara']} suara, {ringkas_kredit(ep)}")
    for c in catatan:
        print("  catatan:", c)
    for m in masalah:
        print("  MASALAH:", m)
    print("Siap." if not masalah else f"{len(masalah)} masalah harus diperbaiki.")
    return not masalah

def belah(ep, rekaman, timpa):
    """Potong satu rekaman di jeda-jeda terpanjang, satu berkas per shot."""
    shot, n = ep["shot"], len(ep["shot"])
    ada = [s["suara"] for s in shot if os.path.exists(berkas(ep, s["suara"]))]
    if ada and not timpa:
        sys.exit(f"{len(ada)} berkas suara sudah ada, misalnya {ada[0]}. Pakai --timpa untuk menggantinya.")
    total = durasi(rekaman)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", rekaman, "-af", "silencedetect=n=-40dB:d=0.12", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    a = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r)]
    z = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    if len(z) < len(a):
        z.append(total)
    hening = list(zip(a, z))
    awal = hening.pop(0)[1] if hening and hening[0][0] <= 0.05 else 0.0
    akhir = hening.pop()[0] if hening and hening[-1][1] >= total - 0.05 else total
    if len(hening) < n - 1:
        sys.exit(f"Hanya ada {len(hening)} jeda, butuh {n - 1}. Rekam ulang dengan jeda lebih panjang antarkalimat.")
    urut = sorted(hening, key=lambda h: h[0] - h[1])
    pilih = sorted(urut[:n - 1])
    batas = [awal] + [t for h in pilih for t in h] + [akhir]
    potong = [(batas[2 * i], batas[2 * i + 1]) for i in range(n)]
    ragu = []
    if len(urut) >= n and (urut[n - 2][1] - urut[n - 2][0]) < 1.25 * (urut[n - 1][1] - urut[n - 1][0]):
        ragu.append("jeda antarkalimat hampir sama dengan jeda di koma; potongannya bisa salah")
    kata = [jumlah_kata(s["narasi"]) for s in shot]
    tempo = sum(kata) / sum(y - x for x, y in potong)
    for s, k, (x, y) in zip(shot, kata, potong):
        if not 0.6 < (k / tempo) / (y - x) < 1.6:
            ragu.append(f"shot {s['id']}: {y - x:.1f} dtk, perkiraan {k / tempo:.1f} dtk")
    if ragu:
        print("PERIKSA sebelum dipakai:\n  " + "\n  ".join(ragu))
    for s, (x, y) in zip(shot, potong):
        out = berkas(ep, s["suara"])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        x, y = max(0, x - 0.04), min(total, y + 0.10)
        sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{x:.3f}", "-t", f"{y - x:.3f}", "-i", rekaman, "-ac", "1", "-c:a", "pcm_s16le", out])
    print(f"Jadi: {n} berkas suara, tempo {tempo:.1f} kata/dtk.")

def pas(ep):
    """Samakan durasi shot dengan narasi asli; shot tanpa berkas suara dibiarkan."""
    path = ep["_berkas"]
    with open(path, encoding="utf-8") as f:
        asli = json.load(f)
    for i, s in enumerate(asli["shot"]):
        lama, ada = lama_bicara(ep, ep["shot"][i])     # muat() mengisi nama berkas suara; JSON mentah belum tentu
        if ada:
            napas = 1.0 if i == len(asli["shot"]) - 1 else EKOR + 0.1
            baru = max(2.5, math.ceil((s.get("jeda", 0) + lama + napas) * 10) / 10)
            if baru != s["durasi"]:
                print(f"  shot {ep['shot'][i]['id']}: {s['durasi']} -> {baru} dtk")
            s["durasi"] = baru
    with open(path, "w", encoding="utf-8") as f:
        json.dump(asli, f, ensure_ascii=False, indent=2)
        f.write("\n")
    baru = muat(path)
    print(f"Durasi disamakan dengan suara: {sum(x['durasi'] for x in baru['shot']):.1f} dtk.")
    cek(baru)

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
    const draw = (color, stroke) => {
      const d = $.NSMutableDictionary.alloc.init;
      d.setObjectForKey($.NSFont.fontWithNameSize('DINCondensed-Bold', j.size), 'NSFont'); d.setObjectForKey(ps, 'NSParagraphStyle');
      d.setObjectForKey(color, 'NSColor');
      if (stroke) { d.setObjectForKey(color, 'NSStrokeColor'); d.setObjectForKey($(stroke), 'NSStrokeWidth'); }
      $.NSString.alloc.initWithUTF8String(j.text).drawWithRectOptionsAttributes($.NSMakeRect(0, 20, j.w, j.h - 40), 1, d);
    };
    $.CGContextSetLineJoin($.NSGraphicsContext.currentContext.CGContext, 1);
    draw($.NSColor.blackColor, 12);
    draw($.NSColor.whiteColor, 0);
    $.NSGraphicsContext.restoreGraphicsState;
    rep.representationUsingTypeProperties(4, $()).writeToFileAtomically(j.out, true);
  }
}
"""

def gambar_kata(kata, tmp):
    peta = {k: os.path.join(tmp, f"k{i}.png") for i, k in enumerate(dict.fromkeys(kata))}
    js, dat = os.path.join(tmp, "teks.js"), os.path.join(tmp, "teks.json")
    open(js, "w").write(JXA)
    json.dump([dict(text=k, w=TW, h=TH, size=88, center=RATA_TENGAH, out=p) for k, p in peta.items()], open(dat, "w"))
    sh(["osascript", "-l", "JavaScript", js, dat])
    for k, p in peta.items():
        if not os.path.exists(p):
            sys.exit(f"Teks gagal digambar: {k}")
    return peta

def rakit(ep, keluar, pratinjau):
    if not cek(ep):
        sys.exit("Perbaiki masalah di atas dulu.")
    ada = lambda s, k: punya(ep, s, k)
    if not pratinjau:
        kurang = [f"shot {s['id']}: {k}" for s in ep["shot"] for k in ("klip", "suara") if not ada(s, k)]
        if kurang:
            sys.exit("Belum lengkap (pakai --pratinjau untuk versi sementara):\n  " + "\n  ".join(kurang))
    if ep.get("musik") and not os.path.exists(berkas(ep, ep["musik"])):
        if not pratinjau:
            sys.exit(f"Musik belum ada: {ep['musik']}")
        ep = {**ep, "musik": None}
    keluar = keluar or os.path.join(ep["_dir"], "pratinjau.mp4" if pratinjau else "hasil.mp4")
    with tempfile.TemporaryDirectory() as tmp:
        waktu = []
        for s in ep["shot"]:
            lama, asli = lama_bicara(ep, s)
            sela = s.get("jeda", 0)
            waktu.append(waktu_kata_suara(s["narasi"], berkas(ep, s["suara"]), sela, lama) if asli
                         else waktu_kata(s["narasi"], sela, min(lama, s["durasi"] - sela - EKOR)))
        peta = gambar_kata([k for w in waktu for k, _, _ in w], tmp)

        def satu(i):
            s, frame = ep["shot"][i], round(ep["shot"][i]["durasi"] * FPS)
            pj = frame / FPS
            penuh = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,crop={W}:{H}"
            asli = ada(s, "klip")
            # "potong": [atas, bawah] = bagian tinggi klip yang dibuang, misalnya papan bertulisan acak di tepi
            atas, bawah = s.get("potong", [0, 0])
            tepi = f"crop=iw:ih*{1 - atas - bawah:.4f}:0:ih*{atas}," if atas or bawah else ""
            if asli:
                cmd, v = ["-ss", str(s.get("mulai", 0)), "-t", f"{pj:.4f}", "-i", berkas(ep, s["klip"])], f"[0:v]fps={FPS},{tepi}{penuh}"
            elif ada(s, "gambar"):       # gambar diam digeser pelan supaya tempo potongan terasa
                arah = "t" if i % 2 else f"({pj:.4f}-t)"
                cmd = ["-loop", "1", "-framerate", str(FPS), "-t", f"{pj:.4f}", "-i", berkas(ep, s["gambar"])]
                v = f"[0:v]scale={W * 108 // 200 * 2}:-2,crop={W}:{H}:'(iw-ow)*{arah}/{pj:.4f}':'(ih-oh)/2'"
            else:
                cmd, v = ["-f", "lavfi", "-t", f"{pj:.4f}", "-i", f"color=c=0x4a4338:s={W}x{H}:r={FPS}"], "[0:v]null"
            v += f",setsar=1,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={frame},setpts=PTS-STARTPTS[v0]"
            n = 1
            for j, (k, a, z) in enumerate(waktu[i]):
                cmd += ["-i", peta[k]]
                v += f";[v{j}][{n}:v]overlay={(W - TW) // 2}:{TY}:enable='gte(t,{a:.3f})*lt(t,{z:.3f})'[v{j + 1}]"
                n += 1
            v += f";[v{len(waktu[i])}]format=yuv420p[v]"
            rapi = f"aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{pj:.5f},asetpts=PTS-STARTPTS"
            if asli and s.get("volume_klip", 0.15) and ada_audio(berkas(ep, s["klip"])):
                a = f"[0:a]volume={s.get('volume_klip', 0.15)},{rapi}[a0]"      # suara tempat, pelan
            else:
                cmd += ["-f", "lavfi", "-t", f"{pj:.4f}", "-i", "anullsrc=r=48000:cl=stereo"]
                a = f"[{n}:a]{rapi}[a0]"; n += 1
            if ada(s, "suara"):
                cmd += ["-i", berkas(ep, s["suara"])]
                ms = int(s.get("jeda", 0) * 1000)
                a += f";[{n}:a]adelay={ms}:all=1,{rapi}[a1];[a0][a1]amix=inputs=2:normalize=0[a]"
            else:
                a += ";[a0]anull[a]"
            out = os.path.join(tmp, f"b{i:03}.mov")
            sh(["ffmpeg", "-v", "error", "-y"] + cmd + ["-filter_complex", v + ";" + a, "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
                "-preset", "veryfast", "-crf", "15", "-c:a", "pcm_s16le", "-t", f"{pj:.5f}", out])
            return out, pj

        with ThreadPoolExecutor(3) as ex:
            bagian = list(ex.map(satu, range(len(ep["shot"]))))
        total = sum(p for _, p in bagian)
        daftar = os.path.join(tmp, "daftar.txt")
        open(daftar, "w").write("".join(f"file '{b}'\n" for b, _ in bagian))
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", daftar]
        fc = "[0:a]acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120[d]"
        if ep.get("musik"):
            cmd += ["-stream_loop", "-1", "-i", berkas(ep, ep["musik"])]
            fc += (f";[d]asplit=2[d1][kunci];[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={ep.get('volume_musik', 0.12)}[m0]"
                   ";[m0][kunci]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=400[m]"
                   ";[d1][m]amix=inputs=2:duration=first:normalize=0[d]")
            fc = fc.replace("normalize=0[d]", "normalize=0[c]")
        else:
            fc += ";[d]anull[c]"
        bersuara = ep.get("musik") or any(ada(s, "suara") for s in ep["shot"])
        fc += (";[c]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" if bersuara else ";[c]anull[a]")
        sh(cmd + ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "fast", "-crf", "19",
                  "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.4f}", "-movflags", "+faststart", keluar])
        t = 0.0
        with open(os.path.splitext(keluar)[0] + ".srt", "w", encoding="utf-8") as f:
            for i, (s, (_, pj)) in enumerate(zip(ep["shot"], bagian), 1):
                f.write(f"{i}\n{waktu_srt(t + waktu[i - 1][0][1])} --> {waktu_srt(min(t + waktu[i - 1][-1][2], t + pj))}\n{s['narasi']}\n\n")
                t += pj
    print(f"Jadi: {keluar} ({durasi(keluar):.1f} dtk, {W}x{H})")
