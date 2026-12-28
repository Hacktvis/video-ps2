#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pillow; sys_platform != 'darwin'"]
# ///
"""Satu alat untuk video PS2: mode dokumenter, komedi, kota. EP = folder episode atau berkas .json-nya.

  cek      EP                      periksa isi dan hitung kredit
  prompt   EP [NN ...]             adegan siap kirim untuk gambar yang belum ada, plus ekor gaya
  halaman  EP [--buka]             unggah/salin.html untuk pengguna: prompt Flow dan teks narasi
  unduh    EP id=URL ...           simpan gambar jadi dari Figma ke tempatnya, lalu buat lembar periksa
  beres    EP [berkas ...]         ambil unduhan baru dari ~/Downloads, lalu lanjutkan sejauh mungkin sampai hasil.mp4
  ambil    EP berkas|folder ...    cocokkan unduhan ke shot saja (--timpa untuk mengganti)
  lihat    EP gambar|klip|hasil [NN ...]   satu lembar periksa
  belah    EP rekaman.wav [tokoh]  potong rekaman per kalimat; tokoh hanya untuk komedi dengan "suara": "tts"
  lagu     EP lagu.mp3 [--pasang]  kota: cocokkan potongan ke ketukan
  perbesar EP                      komedi format lama: klip 360p ke 480p (macOS 26+)
  rakit    EP [-o x.mp4] [--pratinjau]   hasil.mp4; versi lama disimpan sebagai hasil-vN.mp4
"""
import argparse, os, subprocess, sys
if os.name == "nt" and not sys.flags.utf8_mode:             # konsol dan berkas Windows bawaannya bukan UTF-8
    sys.exit(subprocess.call([sys.executable, "-X", "utf8", *sys.argv]))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import umum

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("perintah", choices=["cek", "prompt", "unduh", "halaman", "beres", "ambil", "lihat", "belah", "lagu", "perbesar", "rakit"])
p.add_argument("ep"); p.add_argument("sisa", nargs="*")
p.add_argument("--proyek", default="https://flow.google.com"); p.add_argument("-o", "--keluar")
for x in ("--timpa", "--pasang", "--pratinjau", "--buka"):
    p.add_argument(x, action="store_true")
a = p.parse_args(); ep = umum.muat(a.ep); mode = __import__(ep["_mode"]); c = a.perintah


def khusus(m):
    if ep["_mode"] != m:
        sys.exit(f"Perintah {c} hanya untuk mode {m}; episode ini mode {ep['_mode']}.")


def rakit(ep, keluar=None):
    keluar = keluar or os.path.join(ep["_dir"], "pratinjau.mp4" if a.pratinjau else "hasil.mp4")
    if a.pratinjau:
        khusus("dokumenter")
    umum.buat_diam(ep); lama = None
    if ep["_mode"] == "komedi":
        mode.petik(ep)
    if os.path.exists(keluar) and not a.pratinjau:      # disisihkan dulu, dikembalikan bila gagal
        i, dasar = 1, os.path.splitext(keluar)[0]
        while os.path.exists(f"{dasar}-v{i}.mp4"):
            i += 1
        lama = f"{dasar}-v{i}.mp4"
        try:
            os.rename(keluar, lama)
        except PermissionError:
            sys.exit(f"{keluar} sedang dibuka program lain. Tutup pemutar videonya, lalu jalankan lagi.")
    try:
        mode.rakit(ep, keluar, a.pratinjau) if ep["_mode"] == "dokumenter" else mode.rakit(ep, keluar)
    except BaseException:
        if lama:
            if os.path.exists(keluar):
                os.remove(keluar)
            os.rename(lama, keluar)
        raise
    if keluar == os.path.join(ep["_dir"], "hasil.mp4"):
        umum.lihat(ep, "hasil", [])


def beres(ep):
    """Satu perintah setelah pengguna mengunduh: suara dulu, lalu klip, lalu rakit bila sudah lengkap."""
    mp4 = [f for f in a.sisa if f.endswith(".mp4")] or ([] if a.sisa else umum.unduhan_baru(ep, ".mp4"))
    wav = [f for f in a.sisa if f.endswith(".wav")] or ([] if a.sisa else umum.unduhan_baru(ep, ".wav"))
    bisu = [s for s in ep.get("shot", []) if s.get("suara") and (s.get("teks") or s.get("narasi")) and not umum.punya(ep, s, "suara")]
    if bisu and (ep["_mode"] == "dokumenter" or ep.get("suara") == "tts"):
        if not wav:
            sys.exit(f"Belum ada rekaman .wav baru di {umum.folder_unduhan()}.")
        if ep["_mode"] == "dokumenter":
            mode.belah(ep, wav[-1], False); mode.pas(umum.muat(a.ep))
        else:
            siapa = list(dict.fromkeys(s["tokoh"] for s in bisu))
            if len(siapa) > 1:
                sys.exit("Rekaman lebih dari satu tokoh: jalankan belah EP rekaman.wav TOKOH untuk " + ", ".join(siapa) + "\n" + "\n".join(wav))
            mode.belah(ep, wav[-1], siapa[0], False)
        umum.halaman(umum.muat(a.ep), a.proyek, a.buka); return
    if any(umum.belum(ep, u) for u in umum.unit(ep)):
        if not mp4:
            sys.exit(f"Belum ada klip baru di {umum.folder_unduhan()} sejak halaman dibuat.")
        umum.ambil(ep, mp4, a.timpa); ep = umum.muat(a.ep)
    umum.lihat(ep, "klip", [])
    if any(umum.belum(ep, u) for u in umum.unit(ep)):
        return
    rakit(ep)


if c in ("ambil", "belah", "lagu"):
    if not a.sisa:
        sys.exit("Sebutkan berkasnya.")
    for f in a.sisa[:1] if c == "belah" else a.sisa:
        if not os.path.exists(f):
            sys.exit(f"Tidak ada berkas: {f}")
if c == "cek":
    sys.exit(0 if mode.cek(ep) else 1)
elif c == "prompt":
    umum.prompt(ep, a.sisa)
elif c == "halaman":
    umum.halaman(ep, a.proyek, a.buka)
elif c == "unduh":
    umum.unduh(ep, a.sisa)
elif c == "beres":
    beres(ep)
elif c == "ambil":
    umum.ambil(ep, a.sisa, a.timpa)
elif c == "lihat":
    if not a.sisa or a.sisa[0] not in ("gambar", "klip", "hasil"):
        sys.exit("lihat EP gambar|klip|hasil [NN ...]")
    umum.lihat(ep, a.sisa[0], a.sisa[1:])
elif c == "belah":
    if ep["_mode"] == "komedi" and len(a.sisa) == 2:
        mode.belah(ep, a.sisa[0], a.sisa[1], a.timpa)
    else:
        khusus("dokumenter"); mode.belah(ep, a.sisa[0], a.timpa); mode.pas(umum.muat(a.ep))
elif c == "lagu":
    khusus("kota"); mode.lagu(ep, a.sisa[0], a.pasang)
elif c == "perbesar":
    khusus("komedi"); mode.perbesar(ep, ep["_berkas"])
else:
    rakit(ep, a.keluar)
