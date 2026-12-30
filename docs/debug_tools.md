# Debugging Guybrave II 0.1.4

Run from the project root with Python 3.11. Use the private controller under work/emulator only. Its copied DuckStation profile uses the desktop GuybraveII_Private_01, muted output and zero normal and fast-forward volumes. Its debugger uses GUY_PORT (24943 by default). The portable profile, BIOS, original media and extracted data stay local.

| Command | Purpose |
| --- | --- |
| py -3.11 work/emulator/duck.py status | Check for an existing game |
| py -3.11 work/emulator/duck.py start (Get-ChildItem 'work/output/*Disc 1*.cue').FullName --debug | Fresh boot, private desktop |
| py -3.11 work/emulator/duck.py act start wait:3500 | Skip movie, advance or capture |
| py -3.11 work/emulator/duck.py debug regs | Inspect PC, stack and registers |
| py -3.11 work/emulator/duck.py debug until 8003d634 --timeout 5 | Break on rendering the next cell |
| py -3.11 work/emulator/duck.py debug dumpram work/source/live.ram | Capture main RAM at a paused frame |
| py -3.11 work/emulator/duck.py stop | Close this project's instance |
| py -3.11 tools/mips.py 8003d634 60 | Disassemble original executable |
| py -3.11 -X utf8 tools/check.py --find "memory card slot" | Find IDs, offsets, source and inserted bytes |
| py -3.11 -X utf8 tools/pending.py M16 INTMSG13 | Inspect unique unmatched lines in specified resources |
| py -3.11 tools/tim.py TOPMODE.DAT | Inspect short 4-bit menu textures by index |
| py -3.11 tools/tim.py --preview | Rebuild menu tile contact sheet |
| py -3.11 tools/vwf.py | Exercise font conversion, assembly and glyph preview |
| py -3.11 tools/sim_font.py | Execute the English glyph routine and check packed pixel rows and guards |

## RAM map

Both executables have identical contents. File offset 0x800 loads at 0x80010000. The entry point is 0x8004CFD8. The patched glyph routine at 0x8003D634 redirects to 0x80087BA0. The original BIOS font lookup wrapper is at 0x8003D608. Calls at 0x8003DE4C, 0x8003F548 and 0x8003F6FC supply input in a0 and the output tile in a1. The row buffer starts at caller sp+16, with up to 16 cells of 128 bytes each. The game rearranges these tiles at 0x8003DECC. Never overwrite the live stack or GPU command buffers.

The patch uses existing zero runs in the executable for 16-byte glyph records at 0x80088400 and 0x800870C0, for 30 two-byte pairs at 0x80088800 and for the renderer. These regions were checked in the card screen RAM dump. The reserved ranges sit near old profile, item and treasure text. Other scenes could reuse them. No RAM expansion or emulator-specific services are required by the patch. Real hardware, load timing, extended Shift-JIS glyph collisions and all possible callers remain unverified.

Original TOP_MSG loaded at 0x8011B6E4 on the Disc 1 load screen. Look up the rebuilt relative offset in coverage1.csv before inspecting a row. This address depends on the active overlay.

## Reproduction

Skip the opening movie with Start. Press Start at the title. Wait for the smaller four-entry menu. Circle confirms and Cross cancels. Load Game shows card prompt 101. New Game on Disc 2 requests Disc 1. On Disc 1 advance the bridge conversation with Circle, enter Command, try Mission Map, then Start Mission, and select Ken. Check both cursor positions before confirming. The first battle recovery sequence shows Walrus 2. Screens in work/ui record these visits across development builds. See QA.md for final build tests.

No persistent savestates. Controller input and screenshots work via emulator controls. No verified game input hook, interpreter thread layout, safe live script buffer, idle check or scene injection. Do not hot reload script tables or restore an old state for verification. Use the private debugger to inspect the paused game, then boot clean after a rebuild.
