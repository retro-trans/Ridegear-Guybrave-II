# Ridegear Guybrave II — translation project

An English fan translation of *Ridegear Guybrave II* for PlayStation. This project supports the Japanese two-disc edition, **SLPS-01643** and **SLPS-01644**.

![Mission briefing](work/ui/016-dialogue.png) ![Ship menu](work/ui/016-ship.png)

## Contribute

Help us proofread the dialogue and test alternate pilots, later missions and the disc change. Join the [Retro Trans Discord](https://discord.gg/nZBZfTDfCP) or [open an issue](https://github.com/retro-trans/Ridegear-Guybrave-II/issues). Include your build number, disc, mission, pilot and a screenshot. For a crash or a missing line, tell us what you did just before it happened.

## Play it

**[Download v0.8.0](https://github.com/retro-trans/Ridegear-Guybrave-II/releases/tag/v0.8.0)** is the first public release. It covers dialogue, menus, equipment, training instructions, scrolling story pages and two song-credit blocks. You can [build it locally](docs/BUILD.md) using your own discs.

### Apply

Use [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest) in Automatic mode with each clean Track 1 BIN separately. For manual patching, download both patches into `work/output`. Each patch takes the original raw Track 1 BIN from the matching disc.

| Japanese source | Full patch |
| --- | --- |
| Disc 1 · SLPS-01643 | [Guybrave-II-0.8.0-D1.xdelta](https://github.com/retro-trans/Ridegear-Guybrave-II/releases/download/v0.8.0/Guybrave-II-0.8.0-D1.xdelta) |
| Disc 2 · SLPS-01644 | [Guybrave-II-0.8.0-D2.xdelta](https://github.com/retro-trans/Ridegear-Guybrave-II/releases/download/v0.8.0/Guybrave-II-0.8.0-D2.xdelta) |

Compare all four source tracks with [the original SHA-256 values](docs/source.json). Keep your originals separate. If you already built both discs, open the Disc 1 CUE in `work/output`. To apply the two local deltas to another clean set, run this PowerShell example from the folder containing the original BIN and CUE files, with the patches in `work/output` and xdelta3 on PATH.

~~~powershell
New-Item -ItemType Directory -Path English -ErrorAction Stop | Out-Null
foreach ($d in 1,2) {
    $base = "Ridegear Guybrave II (Japan) (Disc $d)"
    $track = "$base (Track 1).bin"
    xdelta3 -d -s "$track" "work/output/Guybrave-II-0.8.0-D$d.xdelta" "English/$track"
    if ($LASTEXITCODE) { throw "Disc $d failed" }
    Copy-Item "$base (Track 2).bin","$base.cue" -Destination English
    Get-FileHash "English/$track" -Algorithm SHA256
}
~~~

Compare each patched hash with `track_sha256` in [coverage.json](docs/coverage.json). Open the new Disc 1 CUE. Circle confirms, Cross cancels and Start skips the opening movie. Back up your memory card and load an in-game save after changing builds. Early test saves worked across builds. Cross-disc save compatibility still needs testing.

## Check the translation

After building, search by English phrase or message ID. The local checker shows the original line, its English translation, offsets and encoded bytes.

~~~powershell
py -3.11 -X utf8 tools/check.py --find "worry too much"
~~~

The [Disc 1](docs/coverage1.csv) and [Disc 2](docs/coverage2.csv) tables let reviewers search English text without extracting the script.

## Translate it

Follow the [editing guide](docs/BUILD.md). Extract both discs with `py -3.11 tools/disc.py --save` and `py -3.11 tools/movies.py --save`. Edit [the English JSON files](work/translation/en), then run `py -3.11 tools/build.py --write --delta` and `py -3.11 tools/check.py --save`. Preserve the message IDs and control markers.

## What is here

| Path | Purpose |
| --- | --- |
| [tools](tools) | Disc extraction, text layout, font rendering, patching and verification |
| [work/translation/en](work/translation/en) | English text and credit placement |
| [work/glossary](work/glossary) | Names, equipment terms and editorial decisions |
| [work/ui](work/ui) | Example screens and layout measurements |
| [docs](docs) | Track hashes, build notes, test results and change history |

## Using these tools

Use Python 3.11 with [the pinned dependencies](tools/requirements.txt), FFmpeg, a Java 17 JDK, jPSXdec and xdelta3. The [build guide](docs/BUILD.md) gives the directory layout and commands. Run `py -3.11 tools/sim_font.py` after extraction to check the PlayStation text renderer against a reference rasterizer.

## Do not sell this

Supply your own game. You may fork, modify and share the original project work and make further translations for noncommercial use with credit. The tools use PolyForm Noncommercial 1.0.0. The translation, documentation and original patch contributions use CC BY-NC 4.0. See [the license and exclusions](LICENSE.md).

## Credits

- **pow** — project lead
- **Retro Trans** — translation project
- **OpenAI Codex** assisted with translation, editing, tooling and emulator testing.
- [Fusion Pixel Font](https://github.com/TakWolf/fusion-pixel-font) by TakWolf and contributors supplies the letterforms.
- [jPSXdec](https://github.com/m35/jpsxdec), [FFmpeg](https://ffmpeg.org/), [xdelta3](https://github.com/jmacd/xdelta), [DuckStation](https://github.com/stenzek/duckstation) and [Unicorn](https://www.unicorn-engine.org/) support building and testing.
- [PSX DataCenter](https://psxdatacenter.com/games/SLPS-01643.html) provided the Japanese cover scan used in the [social preview](docs/social-preview.png).

## Status

Each disc has 34,477 translated message references covering 3,916 distinct strings. The discs share message banks. The project has had accuracy, editorial and proofreading passes. A full independent human review is still open.

The 0.8.0 output matches the verified 0.1.6 disc hashes. Earlier assisted tests reached South Seas Search. Build 0.1.5 passed a Mission 1 clear, rescue and cold reload. Build 0.1.6 reproduced both patches from English-only sources and passed the briefing and menu checks. Full routes, natural endings, disc switching and real hardware remain unverified. See [QA](docs/QA.md) and the [changelog](docs/CHANGELOG.md).
