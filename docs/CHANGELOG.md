# Ridegear Guybrave II

## 0.8.0 First public release

- Packaged both Japanese PlayStation discs for Retro Trans Automatic and manual xdelta3 installation. The translated tracks match 0.1.6 byte for byte.
- Added disc IDs SLPS-01643 and SLPS-01644 to the Retro Trans game library. Both patches require clean Track 1 BIN files.

## 0.1.6 English test build

- Removed the gradient from the English glyphs, dialogue vertex colors and translated menu labels. Retained the dark offset shadow, selection states and background shading.
- Updated the simulator to require a single white ink index and equal lighting at both ends of dialogue text.

## 0.1.5 English test build

- Changed dialogue shading from purple to white and gray. Neutralized the 16-pixel menu lettering and retained the shadow.
- Added vertex color checks, verified both patches and replayed Mission 01 including defeat, rescue, victory and cold reload. See the [test notes](QA.md).

## 0.1.4 English test build

- Reflowed multiline dialogue by pixel width and encoded common letter pairs within the existing 16-cell row. Ken's example now occupies two lines instead of three.
- Left-aligned both ship room lists and their command menus, including both Labs.
- Replayed the previously translated Mission 02 failure scroll through retry. Verified both patch decodes and simulated 2,247 rows.

## 0.1.3 English test build

- Brightened lower strokes on gray panels after inspecting equipment and card screens. Retained the lower-right shadow and row shading inspired by Getter Robo Daikessen.
- Simulated all 9,025 printable ASCII pairs, verified both rebuilt patches and cold-booted Disc 1. Checked the card list, ship, storage, item description and three-line briefing. See [font checks](QA.md).

## 0.1.2 English test build

- Switched translated game text, 81 menu graphics, 12 scroll pages and the two edited credit blocks to Fusion Pixel. Included font notices and compact variants for narrow cells.
- Added MIPS simulation with a pixel reference and buffer guards. Equipment screens showed excessive darkening near the baseline, corrected in 0.1.3.

## 0.1.1 English playtest build

- Changed the Colosseum and simulator Start prompt to "Exit match?" so the player knows that confirming ends the fight.
- Aligned Yes and No with the discard cursor in battle and ship storage.
- Translated 12 scrolling image pages across the opening and nine ending resources on each disc. Verified the training failure sequence and retry in game.
- Rebuilt and checked both patches. Played Disc 1 through the lab defense and the South Seas encounter with assists. Verified a cold memory card reload and retained treasure. See the [test notes](QA.md) for conditions and limits.

## 0.1.0 English test build

- Indexed both Japanese PlayStation discs and added reproducible extraction, script inspection, font, image, movie and patch tools.
- Added a proportional English renderer and 81 translated menu graphics. Localized the recognized dialogue, alternate routes, mission scripts, item banks, old menu variants, minigame rules, prompts and 1,068 fixed labels per disc.
- Replaced the two Japanese song-credit blocks in the ending while preserving the original audio. Standardized recurring names against the pilot profiles, loading cards and overlays.
- Fixed line endings in the older axe entries and translated two passages beyond apparent dialogue terminators.
- Verified both patch applications, re-extracted message banks, tested early gameplay and a save/load cycle, and checked the ending credit sequence in an isolated diagnostic copy.
- Open work includes full-route editorial and playback review, audio and remaining graphic coverage, and physical-console testing. See QA.md. No release was published.
