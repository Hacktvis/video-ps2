# Memasang skill video-ps2 untuk Claude Code di Windows. Tidak pernah menimpa atau menghapus skill lain.
# Berkas ini sengaja hanya memakai huruf ASCII supaya terbaca benar oleh Windows PowerShell 5.1.
[CmdletBinding()]
param(
  [switch]$Salin,
  [string]$Proyek,
  [switch]$Periksa,
  [switch]$Hapus,
  [switch]$Bantuan
)
$ErrorActionPreference = 'Stop'

if ($Bantuan) {
  Write-Host @'
Pemakaian: .\install.ps1 [pilihan]

  (tanpa pilihan)   tautkan skill ke .claude\skills di folder pengguna; "git pull" langsung memperbaruinya
  -Salin            salin berkasnya, bukan menautkan
  -Proyek FOLDER    pasang hanya untuk satu proyek, di FOLDER\.claude\skills
  -Periksa          hanya periksa prasyarat
  -Hapus            lepaskan tautan yang dibuat pemasang ini
'@
  exit 0
}

$sumber = Join-Path $PSScriptRoot 'skills\video-ps2'
$rumah = if ($env:USERPROFILE) { $env:USERPROFILE } else { $HOME }
$folder = Join-Path $rumah '.claude\skills'
if ($Proyek) { $folder = Join-Path (Resolve-Path -LiteralPath $Proyek).Path '.claude\skills' }
$tujuan = Join-Path $folder 'video-ps2'

function Test-Prasyarat {
  $lengkap = $true
  Write-Host 'Prasyarat:'
  foreach ($p in @(@('ffmpeg', 'winget install Gyan.FFmpeg'), @('ffprobe', 'ikut terpasang bersama ffmpeg'), @('uv', 'winget install astral-sh.uv'), @('curl.exe', 'bawaan Windows 10 ke atas'))) {
    if (Get-Command $p[0] -ErrorAction SilentlyContinue) { Write-Host "  ada     $($p[0])" }
    else { Write-Host "  KURANG  $($p[0])  ($($p[1]))"; $lengkap = $false }
  }
  if (-not $lengkap) { Write-Host '  Sesudah memasang yang KURANG, buka jendela terminal baru.' }
  return $lengkap
}

function Test-TautanKami {
  $i = Get-Item -LiteralPath $tujuan -Force -ErrorAction SilentlyContinue
  if (-not $i -or -not $i.LinkType) { return $false }
  return ([string](@($i.Target)[0])).TrimEnd('\') -eq $sumber.TrimEnd('\')
}

if ($Periksa) { if (Test-Prasyarat) { exit 0 } else { exit 1 } }

if ($Hapus) {
  if (Test-TautanKami) {
    [System.IO.Directory]::Delete($tujuan)      # hanya melepas tautan; isi repositori tidak tersentuh
    Write-Host "Tautan $tujuan dilepas."; exit 0
  }
  if (Test-Path -LiteralPath $tujuan) {
    Write-Host "$tujuan bukan tautan ke repositori ini, jadi dibiarkan. Hapus sendiri bila memang tidak dipakai."; exit 1
  }
  Write-Host "Tidak ada yang terpasang di $tujuan."; exit 0
}

if (-not (Test-Prasyarat)) { Write-Host 'Skill tetap dipasang; lengkapi yang KURANG sebelum dipakai.' }
if (Test-TautanKami) { Write-Host "Sudah terpasang di $tujuan."; exit 0 }
if (Test-Path -LiteralPath $tujuan) {
  Write-Host "Sudah ada sesuatu di $tujuan, jadi tidak ditimpa. Pindahkan dulu, lalu jalankan lagi."; exit 1
}
New-Item -ItemType Directory -Force -Path $folder | Out-Null
if ($Salin) { Copy-Item -LiteralPath $sumber -Destination $tujuan -Recurse }
else { New-Item -ItemType Junction -Path $tujuan -Target $sumber | Out-Null }   # junction tidak butuh izin admin
Write-Host "Terpasang di $tujuan. Buka sesi Claude Code baru, lalu ketik /video-ps2."
exit 0
