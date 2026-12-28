<div align="center">

# video-ps2

**A Claude Code skill that makes vertical 9:16 shorts in the look of PlayStation 2 cutscenes, from idea to MP4.**

[![Tests](https://github.com/Hacktvis/video-ps2/actions/workflows/uji.yml/badge.svg)](https://github.com/Hacktvis/video-ps2/actions/workflows/uji.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Platform: macOS, Windows, Linux](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey.svg)

[Bahasa Indonesia](README.md) · English

| Documentary | Comedy | City |
|:---:|:---:|:---:|
| <img src="docs/gambar/dokumenter.gif" width="220" alt="Documentary clip: a Javanese woman holding a batik bundle in the harbour of Paramaribo"> | <img src="docs/gambar/komedi.gif" width="220" alt="Comedy clip: a man in a gold diamond shirt complaining about parking, yellow subtitles"> | <img src="docs/gambar/kota.gif" width="220" alt="City clip: two friends on a boat, at a mall and eating nasi krawu in Gresik"> |
| One history question, one narrator | A dialogue skit with recurring characters | The feel of a place, one sentence, one song |

</div>

> [!NOTE]
> The videos, the skill's instructions, the tool's messages and the detailed documents are in Indonesian. You can talk to Claude in English, but narration and dialogue have only been tested in Indonesian.

## Contents

- [What it is](#what-it-is)
- [Who does what](#who-does-what)
- [Results so far](#results-so-far)
- [Requirements](#requirements)
- [Installation](#installation)
- [Quick start](#quick-start)
- [The three modes](#the-three-modes)
- [Workflow](#workflow)
- [Cost](#cost)
- [Commands](#commands)
- [Limitations](#limitations)
- [Troubleshooting](#troubleshooting)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [License and credits](#license-and-credits)

## What it is

A skill is a folder of instructions and tools that Claude reads when it needs them. This one teaches Claude to write a script, create images in Figma, prepare clip prompts for Google Flow and assemble everything into a video that is ready to upload.

Clips cost far more than images, and images more than text. The work therefore runs from cheapest to most expensive, and you approve it twice before any clip credits are spent.

The tool takes care of:

- **A fixed look.** One tested style block keeps faces angular, textures low-resolution and colours consistent.
- **Credit estimates** before anything is made.
- **Copy-and-paste pages** for Flow and AI Studio, so long prompts never pass through the chat.
- **Automatic matching.** Downloads are recognised by their first frame; file names and order do not matter.
- **Narration cutting** per sentence, after which each shot follows the length of its audio.
- **Assembly** with on-screen text, `.srt` captions and even loudness.

## Who does what

| Stage | Claude | You |
|---|---|---|
| Research and script | writes, links sources, flags weak facts | approve script and budget |
| Images | creates them in Figma, checks, redoes flawed ones | approve them all at once |
| Narration | prepares text and speaking style | record in AI Studio, listen |
| Clips | prepares an image and a prompt per card | submit in Flow from your own browser, download |
| Assembly | matches, cuts, assembles, checks | watch and judge |

Claude cannot hear, so judging the sound is always up to you.

## Results so far

| Video | Mode | Length | Images | Flow credits |
|---|---|---|---|---|
| The Javanese of Suriname | documentary | 59.5 s, 16 shots | 16, plus 2 redone | 68 (360p) |
| Who says Gresik is only factories | city | 14.7 s, 8 shots | 8 used | 72 by the tool's estimate (720p) |
| Dua Ribu (example script) | comedy | about 27 s, 13 shots | 5 | 36 (360p), estimate |

<details>
<summary><b>Contact sheets</b></summary>

![Sixteen documentary images](docs/gambar/lembar-dokumenter.jpg)
![Eight city images](docs/gambar/lembar-kota.jpg)
![Comedy frames with a label and subtitles](docs/gambar/lembar-komedi.jpg)
</details>

## Requirements

| Need | For | How to get it |
|---|---|---|
| **macOS, Windows 10/11 or Linux** | running the tools | in daily use on macOS; Windows and Linux through automated tests |
| **Claude Code** | running the skill | [installation guide](https://code.claude.com/docs) |
| **ffmpeg** with libx264 | assembling video | macOS: `brew install ffmpeg` · Windows: `winget install Gyan.FFmpeg` |
| **uv** | running the Python tools; Python and its libraries are handled for you | macOS: `brew install uv` · Windows: `winget install astral-sh.uv` |
| **Figma account and connector** | creating images; uses Figma AI credits | `claude mcp add --transport http figma https://mcp.figma.com/mcp`, then `/mcp` |
| **Google Flow account** | creating clips; uses Flow credits | [flow.google.com](https://flow.google.com) |
| **Google AI Studio account** | the narrator's voice (documentary) | [aistudio.google.com](https://aistudio.google.com) |

Allow about 140-230 MB of disk space per finished video. Your browser should download to your Downloads folder.

Check the programs from the repository folder:

```bash
./install.sh --periksa
```

On Windows: `powershell -ExecutionPolicy Bypass -File install.ps1 -Periksa`.

`ada` means present; `KURANG` means missing.

Every change is tested automatically on Windows and Linux with synthetic images, clips and audio, all the way to a finished video in all three modes. The full workflow with Figma and Flow has so far only been run on macOS. Intel Macs have not been tested.

## Installation

**Option 1, recommended.** Clone and link:

```bash
git clone https://github.com/Hacktvis/video-ps2.git
```

On macOS and Linux:

```bash
cd video-ps2 && ./install.sh
```

On Windows, in a normal PowerShell window without admin rights:

```powershell
cd video-ps2
```

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1
```

This links the skill into `~/.claude/skills`. The installer never overwrites an existing skill. Start a new Claude Code session afterwards.

| macOS, Linux | Windows | Result |
|---|---|---|
| `./install.sh --proyek FOLDER` | `install.ps1 -Proyek FOLDER` | installs for a single project |
| `./install.sh --salin` | `install.ps1 -Salin` | copies instead of linking |
| `./install.sh --hapus` | `install.ps1 -Hapus` | removes the link it made |
| `git pull` | `git pull` | updates a linked installation |

**Option 2, as a plugin.** Inside Claude Code:

```text
/plugin marketplace add Hacktvis/video-ps2
/plugin install video-ps2@video-ps2
```

While this repository is private, both options only work for GitHub accounts that have been given access.

## Quick start

1. Create an empty working folder and open Claude Code in it.
2. Type `/video-ps2`, or simply describe the idea:

   ```text
   Make a PS2 documentary: why are there Javanese villages in South America?
   ```

3. Approve the script and budget, then the images. Claude guides you through the rest.

To try the tool with no accounts and no credits, check an example:

```bash
uv run --no-project skills/video-ps2/scripts/ps2.py cek contoh/dokumenter-jawa-suriname
```

It should end with `Siap.` ("Ready").

## The three modes

| | Documentary | Comedy | City |
|---|---|---|---|
| Content | one history question answered in a minute | a small quarrel with a twist at the end | eight moments in one place |
| Form | 14-18 shots, about 60 s | 12-16 shots from 3-5 images, about 30 s | 8 shots, about 14 s |
| Sound | one narrator, no music | dialogue from Flow, slightly muffled | one song, cuts follow the beat |
| Text | one white word at a time | yellow subtitles and labels | one pixel-font sentence |
| Colour | brown, cream, olive | warm late afternoon | saturated, high contrast |
| Default clips | 360p | 360p | 720p |

**Documentary** follows one face, usually a fictional person who stands for a group, and plants one object whose meaning reverses at the end. Every claim is logged with a source and a strength.
**Comedy** makes one image per camera angle and lets each character speak all their lines in one clip; the tool then intercuts them. That keeps faces and voices steady.
**City** balances town and nature from morning to the next dawn. Without a song, simple music is generated in code.

## Workflow

```mermaid
flowchart TD
    A[Your idea] --> B[Script and credit estimate]
    B --> C{Approval 1}
    C -->|change| B
    C -->|approve| D[9:16 images in Figma]
    C -->|documentary| E[You record the narration in AI Studio]
    D --> F{Approval 2}
    F -->|redo| D
    F -->|lock| G[Clip card page]
    E --> G
    G --> H[You submit in Flow and download]
    H --> I[Matched, assembled, checked]
    I --> J[hasil.mp4 and hasil.srt]
```

Everything for one video lives in `episode/<name>/`, so you can continue in another session.

## Cost

Rates recorded in December 2026; trust Flow's own screen if it differs.

| Resolution | Seconds 1-10 | From second 11 |
|---|---|---|
| 360p | 1 credit per second | 2 credits per second |
| 720p | 3 credits per second | 6 credits per second |

The shortest clip is 3 seconds. Figma AI credits are separate. To save credits, never skip the image approval, test one or two clips first, and use still images (`"diam": true`) for maps, documents and objects.

## Commands

Claude normally runs these for you.

| Command | Purpose |
|---|---|
| `cek EP` | validate and estimate credits |
| `prompt EP` | print the image prompts that are still missing |
| `unduh EP 01=URL ...` | save finished images |
| `halaman EP --buka` | build and open the copy page |
| `beres EP` | take new downloads and continue as far as possible |
| `lihat EP gambar\|klip\|hasil` | make a contact sheet |
| `lagu EP song.mp3 --pasang` | match a city video to a song |
| `rakit EP` | assemble; older results are kept as `hasil-v1.mp4` and so on |

`EP` is the episode folder. The full list is in [docs/perintah.md](docs/perintah.md), and every `episode.json` key in [docs/skema.md](docs/skema.md) (both in Indonesian).

## Limitations

- **Not fully automatic.** You submit the clips. When tried, Flow rejected submissions from a browser controlled by Claude with an "unusual activity" message, and this skill does not try to get around that.
- **On-screen fonts differ slightly** outside macOS: Windows uses Bahnschrift instead of DIN Condensed. Size and position are matched.
- **The new comedy format** has been tested in Flow with one character, not yet with a full two-character episode.
- **Figma takes text only**, so faces are similar between images, not identical.
- **Word timing** on screen is an estimate anchored to pauses in the recording, not speech recognition.
- Prices, model names and the screens of Flow, Figma and AI Studio can change at any time.

## Troubleshooting

| Problem | Fix |
|---|---|
| `running scripts is disabled` on Windows | use the full command with `-ExecutionPolicy Bypass` |
| `/video-ps2` does not appear | start a new session; check that `~/.claude/skills/video-ps2/SKILL.md` exists |
| Flow says "unusual activity" | submit from your own browser |
| `Belum ada rekaman .wav baru` | no new WAV was found in Downloads; pass the file: `beres EP recording.wav` |
| `Hanya ada N jeda, butuh M` | the sentences were read too close together; record again with longer pauses |
| `berkas bukan milik episode ini` | the clip does not look like any image; copy it by hand to `klip/sNN.mp4` if you are sure |
| `SALAH RASIO` | the clip was made in 16:9; make it again in 9:16 |

More in [docs/mengatasi-masalah.md](docs/mengatasi-masalah.md) (Indonesian).

## Documentation

All in Indonesian: [requirements](docs/prasyarat.md) · [installation](docs/pemasangan.md) · [Windows](docs/windows.md) · [tutorial](docs/tutorial.md) · [modes](docs/mode.md) · [commands](docs/perintah.md) · [episode schema](docs/skema.md) · [cost](docs/biaya.md) · [troubleshooting](docs/mengatasi-masalah.md) · [how it works](docs/cara-kerja.md) · [ethics and copyright](docs/etika-hak-cipta.md) · [managing the repository](docs/mengelola-repositori.md)

## Contributing

Issues and pull requests are welcome in Indonesian or English. Run `uv run --no-project tes/uji.py` first and read [CONTRIBUTING.md](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md). Report vulnerabilities through [SECURITY.md](SECURITY.md), not an issue.

## License and credits

Code, documents, example scripts and example images are under the [MIT license](LICENSE).

- The comedy method started from Dan Kieft's video *How to Make Viral AI Animation Videos with Claude* and was adapted for Figma, Flow and AI Studio. The instructions here were written from scratch.
- The city mode was inspired by city-themed shorts circulating on social media. None of that footage is included.
- For a full PS2 game scene with a HUD drawn in code, see the `ps2` skill in Artem Novitckii's [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills), a separate project.

This project is not affiliated with Sony, Anthropic, Google or Figma. PlayStation is a trademark of Sony Interactive Entertainment and is mentioned only to describe a visual style.
