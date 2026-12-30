# Rebuild from the project root

Use Python 3.11, the packages in tools/requirements.txt, FFmpeg on PATH and a Java 17 JDK. Place the Windows xdelta3 executable at work/emulator/xdelta3.exe. Extract [jPSXdec 2.1 beta](https://github.com/m35/jpsxdec/releases/tag/v2.1) under work/emulator/jpsx with both JAR files together. The ZIP used here has SHA-256 e11787a2e05b6a4b6ee07972439e50da9e6798f0ca505e748f4969b3d91cd45b. The renderer uses [Fusion Pixel proportional Latin OTF](https://github.com/TakWolf/fusion-pixel-font/releases/tag/2026.11.10) at 12 px with a 10 px scroll fallback with its SIL Open Font License in tools/font. The original media must stay at the project root.

~~~powershell
py -3.11 -m pip install -r tools/requirements.txt
New-Item -ItemType Directory -Force work/output,work/ui | Out-Null
py -3.11 tools/disc.py --save
py -3.11 tools/movies.py --save
py -3.11 tools/vwf.py
py -3.11 tools/sim_font.py
py -3.11 tools/tim.py --preview
py -3.11 tools/scrolls.py
py -3.11 tools/build.py
py -3.11 tools/build.py --write --delta
py -3.11 tools/check.py --save
~~~

Use normal Python with assertions enabled. Stop on any error. The build writes large local test files. The sector reader extracts the 2048-byte data view, with full raw movie sectors kept separately. DUMMY.DA is a virtual extent. Use the original media for XA, CD audio and raw sector work.

Editable English inputs are in work/translation/en. Local TXT overrides take precedence. Run strip_jp.py --save before committing to refresh the English-only JSON copies. Keep Japanese script dumps and emulator files local. The fixed-label JSON uses file offsets, byte limits and original hashes. Credit timings use the zero-based decoded frame number. Special shared tables are in tools/items.py and tools/legacy.py.

## Editing

Use the four exact BIN names in [source.json](source.json) and their two matching CUEs. After extracting both discs and the movies, edit the [English JSON](../work/translation/en) before rebuilding. Change one line in scene01.en.json to test the opening briefing. Keep array order, numeric IDs, control markers, and page separators intact. Consult the [glossary](../work/glossary/en.json) and compare the meaning against your local original. Review clarity and character voice, then proofread the final line in game.

Run the build and check commands again after editing. The checker regenerates the coverage CSVs and output hashes. Expect different output hashes after a translation change. Use an in-game save before the scene loads. Never commit source dumps or translated working files that retain Japanese dialogue.

For optional local analysis, run `py -3.11 tools/messages.py --save` and `py -3.11 tools/export.py --save`. The optional speech analysis in tools/speech.py requires faster-whisper and is independent of the patch build. The DuckStation controller described in [debug_tools.md](debug_tools.md) is a separate local test installation.
