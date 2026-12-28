#!/usr/bin/env bash
# Memasang skill video-ps2 untuk Claude Code. Tidak pernah menimpa atau menghapus skill lain.
set -euo pipefail

AKAR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SUMBER="$AKAR/skills/video-ps2"
FOLDER="$HOME/.claude/skills"
CARA="tautan"
KERJA="pasang"

bantuan() {
  cat <<'B'
Pemakaian: ./install.sh [pilihan]

  (tanpa pilihan)   tautkan skill ke ~/.claude/skills, jadi "git pull" langsung memperbaruinya
  --salin           salin berkasnya, bukan menautkan
  --proyek FOLDER   pasang hanya untuk satu proyek, di FOLDER/.claude/skills
  --periksa         hanya periksa prasyarat
  --hapus           lepaskan tautan yang dibuat pemasang ini
B
}

case "$(uname)" in
  MINGW*|MSYS*|CYGWIN*) echo "Di Windows pakai pemasang ini: powershell -ExecutionPolicy Bypass -File install.ps1"; exit 1 ;;
esac

while [ $# -gt 0 ]; do
  case "$1" in
    --salin) CARA="salin" ;;
    --proyek) [ $# -ge 2 ] || { echo "Sebutkan foldernya setelah --proyek."; exit 2; }
              FOLDER="$(cd "$2" && pwd)/.claude/skills"; shift ;;
    --periksa) KERJA="periksa" ;;
    --hapus) KERJA="hapus" ;;
    -h|--help) bantuan; exit 0 ;;
    *) echo "Pilihan tidak dikenal: $1"; bantuan; exit 2 ;;
  esac
  shift
done
TUJUAN="$FOLDER/video-ps2"

periksa() {
  local kurang=0
  ada() { if command -v "$1" >/dev/null 2>&1; then echo "  ada     $1"; else echo "  KURANG  $1  ($2)"; kurang=1; fi; }
  echo "Prasyarat:"
  ada ffmpeg "brew install ffmpeg"
  ada ffprobe "ikut terpasang bersama ffmpeg"
  ada uv "brew install uv"
  ada curl "bawaan macOS"
  if [ "$(uname)" = "Darwin" ]; then
    ada osascript "bawaan macOS"
  elif ! fc-list 2>/dev/null | grep -qiE 'Liberation|DejaVu'; then
    echo "  CATATAN huruf Liberation Sans atau DejaVu Sans tidak ditemukan; pasang salah satunya untuk teks di layar."
  fi
  return $kurang
}

case "$KERJA" in
  periksa) periksa ;;
  hapus)
    if [ -L "$TUJUAN" ] && [ "$(readlink "$TUJUAN")" = "$SUMBER" ]; then
      rm "$TUJUAN"; echo "Tautan $TUJUAN dilepas."
    elif [ -e "$TUJUAN" ] || [ -L "$TUJUAN" ]; then
      echo "$TUJUAN bukan tautan ke repositori ini, jadi dibiarkan. Hapus sendiri bila memang tidak dipakai."; exit 1
    else
      echo "Tidak ada yang terpasang di $TUJUAN."
    fi ;;
  pasang)
    periksa || echo "Skill tetap dipasang; lengkapi yang KURANG sebelum dipakai."
    if [ -L "$TUJUAN" ] && [ "$(readlink "$TUJUAN")" = "$SUMBER" ]; then
      echo "Sudah terpasang di $TUJUAN."; exit 0
    fi
    if [ -e "$TUJUAN" ] || [ -L "$TUJUAN" ]; then
      echo "Sudah ada sesuatu di $TUJUAN, jadi tidak ditimpa. Pindahkan dulu, lalu jalankan lagi."; exit 1
    fi
    mkdir -p "$FOLDER"
    if [ "$CARA" = "salin" ]; then cp -R "$SUMBER" "$TUJUAN"; else ln -s "$SUMBER" "$TUJUAN"; fi
    echo "Terpasang di $TUJUAN. Buka sesi Claude Code baru, lalu ketik /video-ps2." ;;
esac
