# 0.1.6 verification

## Text inventory

Both discs contain the same message banks. Do not add their counts together to estimate story length.

| Per disc | Count | Verification |
| --- | ---: | --- |
| Recognized DAT resources | 90 | Round-trip original byte comparison |
| Non-null message references | 35,198 | Read back from rebuilt BIN by file, group, message ID and index |
| Inserted references | 34,477 | 3,916 distinct original strings |
| Controls or empty records | 668 | 31 distinct, including waits and timed triggers |
| Middle-dot separators | 53 | One original punctuation glyph retained |
| Fixed executable and overlay labels | 1,068 | Length, source hash and rebuilt file comparison |
| TIM menu tiles | 81 | Width check and rebuilt file comparison |

[Disc 1](coverage1.csv) and [Disc 2](coverage2.csv) include offsets, hashes, English text and insertion state. Shared strings, repeated item banks and aliases explain the difference between references and distinct entries. The control check compares the commands before the first end marker, including timed operands and icon values, plus the number of terminators. Two extra passages after the apparent end in INTMSG20 and INTMSG32 were translated. Original trailing speaker annotations remain outside displayed dialogue. The older SELECT/STA_MSG table contains a combined description and input record and four axe entries with no end command. Their special formatting is preserved.

The build compares every sector outside the edit set and checks Mode 2 Form 1 EDC and ECC for each edited sector. 1,547 sectors changed on Disc 1 and 3,903 on Disc 2. Both xdelta3 decodes matched the output SHA-256 values in coverage.json. The second audio tracks match the clean inputs.

## Language review

- Accuracy checks included the mission and intermission order, branching options, equipment effects, minigame controls, the distinction between Vanishing Drive and Vanishing Motor, and the extra two passages. The optional scenes and older menu variants are included.
- The dialogue pass keeps Ken informal, Raiden formal and Jonny self-assured. The loading art and executable provided spellings for Momolita, Nayulita, Dr. Kemoo, Mips and Zecta. See the glossary for conflicting original spellings. Some equipment labels are shortened to stay in their allocated slots.
- Proof checks covered repeated character spellings, duplicate keys, supported characters, fixed slots, line wrapping and controls. JSON-only translation input reproduced all 3,916 entries. These checks do not constitute a second independent line-by-line review. Speaker attribution, timing, abbreviated names and alternate endings still need context checks on full routes.

## Movies and graphics

The two inventories contain 15 STR entries representing 11 separate clips. Frame sampling and a local speech-recognition pass found no confirmed spoken lines requiring additional captions in AXELA, GB2ELIM, GB2EMPR, GB2EMPR2, GB2MARS1, GB2MARS2, GB2SS, GB2TRNS or GB2TRNS2. AXELA had one unconfirmed automatic hit. GB2OP has an English logo. Original songs and voice audio are preserved. There are no added song lyrics. Automatic speech detection can miss lines. The XADAT banks and songs have not been fully audited by ear. No claim of complete audio caption coverage is made.

GB2END uses an English replacement for the two song-credit blocks in frames 3475 through 3743 inclusive, zero-based at 15 fps, approximately 03:51.67 through 04:09.60. Placement is defined in credits.en.json and tools/credits.py. Several personal names use initials or a surname to avoid uncertain readings. The in-game credits are the primary reference. See also the [staff transcription](https://raido.moe/staff/ps1/ps1_ridegear_guybrave_2.html). The raw video-only trial delta was 2,989,837 bytes. 2,356 Form 1 sectors contain the replacement. Frame dimensions, chunk counts and audio sectors were preserved. The check compares all other sectors with the original. FFmpeg decoded the modified frames. See work/ui/end-en.png.

All 62 distinct EYE_CAT loading cards were sampled, as were the short 4-bit TIM tiles of MINI01 through MINI03 and the main SELECT menus. The original bilingual title art remains. Other graphic formats, textures within models, sound-only cues, nonstandard executable strings and unrecognized archives have no exhaustive coverage guarantee.

## 0.1.6 solid lettering

The normal text path now uses one white face index with neutral 128/128/128 lighting at both ends. The lower-right shadow remains. All 2,247 simulation rows passed. After a muted Disc 1 cold boot, file 1 showed the [Computer](../work/ui/016-computer.png), [ship menu](../work/ui/016-ship.png) and [Ken briefing](../work/ui/016-dialogue.png) with solid lettering. Both patches passed reconstruction and readback. No new full-stage or hardware run.

## 0.1.5 white and gray text

See the Mission 01 report (local archive) for the before and after pixel measurements, emulator checks, assisted clear and card reload. Vertex modulation uses the existing PS1 text polygons with no extra draw calls. Hardware and later scenes are unverified.

## 0.1.4 dialogue and menus

The 16-cell row and 240-pixel width are unchanged. The build packs 30 frequent letter pairs, checking every cell prefix against its pixel limit. The simulator tested 1,579 distinct packed spans plus the original 668 rows. All matched with guards intact. The new 60-byte table is at 0x80088800. Native Shift-JIS lead bytes 0x82 to 0x9F now overlap the English pair codes. Unidentified native text, reuse of the table region or extra render time could cause problems outside tested scenes. Physical console timing remains untested.

Muted DuckStation, cold Disc 1 boot, private card. File 1 → [Command](../work/ui/014-command.png) → [Ken](../work/ui/014-dialogue.png), 214 and 205 pixels. File 3 → Training without firing → [opening](../work/ui/014-scroll1.png), [closing](../work/ui/014-scroll3.png), [retry](../work/ui/014-retry.png) and [Lab](../work/ui/014-lab.png). File 5 → [Bridge](../work/ui/014-bridge.png) and [second Lab](../work/ui/014-lab2.png). The English SC_ED1 pages were already present from 0.1.1. Use the current output CUE and load an in-game save before the event. Older states can retain old code and textures. Disc 2 was checked by reconstruction and readback only.

## 0.1.3 Fusion Pixel verification

The 12 px proportional Latin cut supplies glyphs. Two characters and their spacing share a 15-pixel cell. Wide letters use compact forms to retain stems. The style reference was the local Getter Robo Daikessen font preview. Guybrave II uses its own palette indices 3, 1 and 2 for the face and 4 for the one-pixel lower-right shadow. The first two entries have the same value in the default palette. Menu textures use their own shading ramps. The scrolling pages and movie credits retain monochrome lettering.

Run `py -3.11 tools/sim_font.py` to execute the patched MIPS code in Unicorn. All 668 rows matched a separate tile packer using the same glyph records, including all 9,025 printable pairs, padded inputs and full 16-cell rows. Guard bytes were unchanged. The [simulation](../work/ui/fusion-simulation.png) shows the base palette enlarged 3×. It cannot model game tinting, GPU blending or PlayStation timing.

0.1.3 cold boot in muted private DuckStation, Disc 1 → Load Game → card 1 → Start Point 01. Checked [card](../work/ui/fusion-card.png), [ship](../work/ui/fusion-ship.png), Gear Bay → Storage → [stats](../work/ui/fusion-storage.png) and [Triangle description](../work/ui/fusion-description.png), then Command → Start Mission → [briefing](../work/ui/fusion-briefing.png) and [three lines](../work/ui/fusion-dialogue.png). The [0.1.2 panel](../work/ui/012-fusion-storage.png) had darker lower strokes. No live changes or states were used for final verification. Both discs passed reconstruction and asset readback. The 0.1.3 ending, scrolls and Disc 2 were not played through. The longer per-pixel loop has not been timed on hardware.

## Earlier playtest scope

The 0.1.1 playtest report (local archive) covers the Disc 1 cold boot, assisted campaign, defeat and recovery, three fixes, and a separate cold reload of South Seas Search. The 12 scrolling TIM pages in ten SC files per disc are additional to the 81 menu tiles. Their dimensions, file offsets and palettes are unchanged. See [rendered pages](../work/ui/scrolls-en.png). Only SC_ED1 was replayed in game. The other scrolls need timing and contrast checks on their own routes. Disc 2 received binary and patch checks for 0.1.1.

### Earlier 0.1.0 tests

Muted private DuckStation with ordinary memory cards. During 0.1.0 testing, fresh boots covered New Game, dialogue, command, map, pilot and choice screens, equipment stats and descriptions, an empty-slot save, a fresh-boot reload and Mission 1 combat and items. Disc 2 New Game showed the request for Disc 1. After the final spelling pass the Disc 1 output loaded the existing test save and reached the revised mission briefing. Evidence is in work/ui including save-complete.png, reload-010.png, briefing-010.png, equip-final.png, blade-final.png, gear-aid-final.png, battle-final.png and disc2-final.png.

For a separate playback check, tools/test_credits.py mapped the Disc 2 ending segment into the opening video of a temporary copy. It renumbered frames and preserved the opening audio positions. The real game player scrolled both English blocks and Start returned to the title. See credits-opening.png, credits-both.png and credits-ending.png. This diagnostic copy was removed. The distributed local test build has the ending in its original location.

No full campaign clear, natural ending transition, late-game save, cross-disc progression, minigame run, complete route review or physical-console test. A later ordinary save is needed for immediate late-game testing. See debug_tools.md for memory risks. Keep backups of existing saves.
