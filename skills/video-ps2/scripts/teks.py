"""Teks di layar untuk dokumenter dan komedi. macOS memakai AppKit; Windows dan Linux memakai Pillow dengan ukuran yang disamakan."""
import functools, glob, json, os, platform, subprocess, sys

TENGAH = 1 if platform.machine() == "arm64" else 2        # nilai NSTextAlignmentCenter
PILLOW = sys.platform != "darwin" or os.environ.get("VIDEO_PS2_TEKS") == "pillow"

KATA = r"""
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

SUBTITLE = r"""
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


def gambar(gaya, jobs, tmp):
    """gaya "kata" (dokumenter) atau "subtitle" (komedi); setiap job menghasilkan satu PNG transparan."""
    if PILLOW:
        for j in jobs:
            (_kata if gaya == "kata" else _subtitle)(j)
    else:
        js, dat = os.path.join(tmp, "teks.js"), os.path.join(tmp, "teks.json")
        open(js, "w").write(KATA if gaya == "kata" else SUBTITLE)
        json.dump([{**j, "center": TENGAH} for j in jobs], open(dat, "w"))
        r = subprocess.run(["osascript", "-l", "JavaScript", js, dat], capture_output=True, text=True)
        if r.returncode:
            sys.exit("Teks gagal digambar:\n" + r.stderr[-1200:])
    for j in jobs:
        if not os.path.exists(j["out"]):
            sys.exit("Teks gagal digambar: " + j["text"])


# ---------------------------------------------------------------- Pillow
FOLDER = [os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"), os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts")] if os.name == "nt" else \
         ["/System/Library/Fonts/Supplemental", "/usr/share/fonts", "/usr/local/share/fonts", os.path.expanduser("~/.local/share/fonts")]
# Bahnschrift adalah DIN bawaan Windows, jadi paling dekat dengan DIN Condensed di macOS.
HURUF = {"sempit": ["DIN Condensed Bold.ttf", "bahnschrift.ttf", "ARIALNB.TTF", "LiberationSansNarrow-Bold.ttf", "DejaVuSansCondensed-Bold.ttf", "arialbd.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"],
         "tebal": ["Arial Bold.ttf", "arialbd.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"]}


@functools.lru_cache(None)
def cari_huruf(jenis):
    pilihan = [os.environ["VIDEO_PS2_HURUF"]] if os.environ.get("VIDEO_PS2_HURUF") else HURUF[jenis]
    ada = {}
    for f in FOLDER:
        for x in glob.glob(os.path.join(f, "**", "*.[tT][tT][fF]"), recursive=True):
            ada.setdefault(os.path.basename(x).lower(), x)
    for n in pilihan:
        if os.path.isfile(n) or n.lower() in ada:
            return n if os.path.isfile(n) else ada[n.lower()]
    sys.exit(f"Tidak ada huruf yang cocok. Pasang salah satu: {', '.join(pilihan)}; atau isi VIDEO_PS2_HURUF dengan alamat berkas .ttf.")


@functools.lru_cache(None)
def huruf(jenis, ukuran):
    from PIL import ImageFont
    f = ImageFont.truetype(cari_huruf(jenis), ukuran)
    if os.path.basename(f.path).lower() == "bahnschrift.ttf":            # satu berkas untuk semua tebal dan lebar
        f.set_variation_by_axes([a["minimum"] if a["maximum"] == 100 else a["maximum"] for a in f.get_variation_axes()])
    return f


def _tulis(j, baris, f, garis, warna):
    """baris = [(teks, y garis dasar)]; garis hitam bersudut bulat dulu, isinya di atas."""
    from PIL import Image, ImageDraw
    b = Image.new("RGBA", (j["w"], j["h"]), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    for isi, tebal in (((0, 0, 0, 255), garis), (warna, 0)):
        for t, y in baris:
            d.text((j["w"] / 2, y), t, font=f, anchor="ms", fill=isi, stroke_width=tebal, stroke_fill=isi)
    b.save(j["out"])


def _kata(j):
    tinggi = KAPITAL * j["size"]; f = huruf("sempit", 200); a = f.getbbox("H", anchor="ls")
    ukuran = tinggi / -a[1] * 200                                        # samakan tinggi huruf kapital, apa pun hurufnya
    f = huruf("sempit", ukuran); lebar = f.getlength(j["text"])
    if lebar > j["w"] - 30:
        f = huruf("sempit", ukuran * (j["w"] - 30) / lebar)
    _tulis(j, [(j["text"], DASAR_KATA)], f, j["size"] * .06, (255, 255, 255, 255))


def _subtitle(j):
    f, maks, baris = huruf("tebal", j["size"]), j["w"] * .86, []
    for k in j["text"].split():
        if baris and f.getlength(f"{baris[-1]} {k}") <= maks:
            baris[-1] += " " + k
        else:
            baris.append(k)
    tinggi = TINGGI_BARIS * j["size"]; atas = j["h"] - j["bottom"] - len(baris) * tinggi
    _tulis(j, [(t, atas + i * tinggi + NAIK * j["size"]) for i, t in enumerate(baris)], f, j["size"] * .07,
           (255, 255, 255, 255) if j.get("putih") else (250, 240, 0, 255))


# Diukur dari hasil AppKit supaya letaknya sama di semua sistem.
KAPITAL, DASAR_KATA, TINGGI_BARIS, NAIK = .712, 83, 1.113, .9
