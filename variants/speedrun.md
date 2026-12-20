# Variant: Speedrun (race against the ghost of your best run)

This variant changes the game. Where it differs from chapters 01–16, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option). A § without a chapter means a section of this variant.

Each level is a race against the clock. A timer runs while you play. When you complete a level faster than ever before on this skill,
your run is kept as the **best run**. The next time you play that level, its **ghost** runs beside you: a shadowy marine that moves
exactly as you moved in your best run. When you reach a place that your best run also reached, you see how far ahead or behind you are.

**The game state is not affected.** Nothing of this variant changes the game, the game sequence, the display sequence or the sounds.
Recordings and saved games are exactly as specified. While a recording plays without `-ghost` (§3), every picture is exactly as
specified.

## 1. Runs

A **run** begins at every level start (chapter 01 §4.2): a new game, the next level, the level-change cheat, a restart (§2), and the
reload after player 0's death (chapter 01 §5.1). Loading a saved game also begins a run. A run ends at the next level start or
when the level is completed (chapter 01 §6.2), by any exit. Its **time** is the level clock at that moment, in tics.

At the beginning of every run, everything of the earlier run is dropped: its track, its noted sectors, its split (§4), and its
ghost, which is chosen again (§3).

A completed run **counts** only if all of these hold:

- It isn't a network game, the deathmatch mode is 0, and player 0 is the only player in the game.
- No recording plays. Making a recording (`-record`) is allowed.
- The run didn't begin by loading a saved game.
- The skill is 0 to 4 (chapter 01 §0.2).
- No file was added with `-file` and no patch with `-deh`, apart from the patch inside the game file (chapter 15).
- During the run the options `-nomonsters`, `-respawn` and `-turbo` were off. `-fast` is allowed.
- Since the last new game (chapter 01 §4.1), no cheat code (chapter 01 §9) took effect, except `iddt`, `idmus` and `idmypos`.
  A restart (§2) is a new game, so it starts afresh.

The **key** of a run is: the name of the game file in use (chapter 01 §1.3) without its folder and without a last part `.wad` in any
case, in small letters; the map name in small letters (`e1m1`, `map01`); and the skill plus 1, from 1 to 5. Secret and normal exits
have the same key.

### 1.1 Recording a run

At the end of every tic of the run in which the level runs, after step 5 of chapter 04 §1.1, one **track entry** is noted from player
0's body: x, y, z and angle; the sprite and frame of its state (chapter 04), with the full-bright flag; and the flag "body exists",
which is false only while player 0 has no body. When the level clock is now *n* + 1, this is entry *n*. So entry 0 belongs to the first
tic of the level.

At the same moment the **sector of player 0** is noted: the sector of the subsector that holds the body's x and y (chapter 05 §1.3).
The first time in the run that a sector is noted, its **split time** is the level clock after the tic.

### 1.2 A new best run

When a run that counts is completed, the **best run file** of its key (§6) is read. If there is none, or it doesn't follow §6, or the
run's time is less than the file's time, the run is written to it, replacing what was there. Equal times keep the old file. This also
happens when `-noghost` or `-ghost` was given. If the file can't be written, nothing is reported and the game goes on.

In Doom 1, completing map 8 goes straight to the finale (chapter 01 §6.2 step 3). The file is still written.

## 2. Restart

The key Backspace (scan code 14) restarts the level. It is a step of chapter 01 §2.2 between step 4's chat and its cheats: in a level,
when Backspace goes down and the game isn't paused, a new game of the current episode and map on the current skill becomes the pending
change, in place of any other, as with the level-change cheat (chapter 01 §9.6, §4.3), but without a message. The key is used up, so
neither cheats nor the controls see it. Player 0 starts with nothing. While a recording plays or is being made, and in a network game,
Backspace does nothing here and goes on to the cheats and the controls as usual.

## 3. The ghost

At the beginning of every run the ghost is chosen:

1. In a network game, with deathmatch, or with more than one player in the game: no ghost.
2. If `-noghost` was given: no ghost.
3. If `-ghost <file>` was given: that file, if it follows §6 and its skill, episode and map equal the run's; otherwise no ghost. Its
   key is never replaced by a best run file.
4. While a recording plays without `-ghost`: no ghost.
5. Otherwise the best run file of the run's key, if it exists and follows §6.

The file is read in full at this moment. A file that can't be read or doesn't follow §6 means no ghost, without a message.

While the level runs, the ghost shows track entry *c* − 1 of its file, where *c* is the level clock. The ghost is **shown** when *c* is
from 1 to the number of entries and that entry has "body exists".

### 3.1 Drawing

The ghost is drawn in the 3D view when it is shown. It is one more object for the rules of chapter 09 §8 to §12:

- Its x, y, z, angle, sprite, frame and full-bright flag are those of the entry.
- It has the flag shadowed, so it blurs what is behind it (chapter 09 §12.1). It has no color translation.
- Its sector is the sector of the subsector that holds its x and y (chapter 05 §1.3). It is looked at when that sector's objects
  are looked at (chapter 09 §8.1), right after the last object of the sector's list. It counts for the limit of 128 objects (chapter
  09 §15) in that order.
- If the sprite number isn't a sprite of `../data/sprites.json` (numbered from 0 in its order), or the game files lack its picture, the
  ghost isn't drawn. This is not an error.

The ghost is drawn in every 3D view, also when F12 shows another player's view (chapter 01 §2.3).

The ghost is not an object of the game. Nothing can touch, see, hit or hear it, it makes no sound and takes no draw. Drawing it moves
the shadow pattern on (chapter 09 §12.1) like any shadowed object, so later shadows in the same picture can look different. That
changes no game value.

### 3.2 Automap

When the automap is open and the ghost is shown, its position is drawn as the first shape of chapter 10 §3.6, in color 96, with the
entry's angle, after step 5 of chapter 10 §3.5 and before step 6.

## 4. Splits

At the end of each tic, after §1.1: if a sector was noted for the first time in this run, it isn't the sector of entry 0, and the ghost
has a split time for that sector (§6), the **split** is the run's split time minus the ghost's, in tics. It is shown until the level
clock has gone up by 70 more. A newer split replaces it. At the beginning of a run no split is shown.

## 5. On the screen

**Times** are written as minutes, `:`, seconds with two digits, `.`, and hundredths with two digits, from a number of tics *t* ≥ 0:
whole seconds ⌊*t* ÷ 35⌋, hundredths ⌊(*t* remainder 35) × 100 ÷ 35⌋. For example 0 is `0:00.00`, 35 is `0:01.00`, 1500 is `0:42.85`,
21000 is `10:00.00`.

**When.** In every picture of a level, unless §7 applies, and unless a recording plays without `-ghost`. While the game clock is 0
a level draws nothing, so these texts aren't drawn either.

**Where in the order.** In chapter 10 §0.4 step 4, after the 3D view (or, with the automap open, after the status bar) and before
message, chat line and map title.

**How.** Each text is drawn in the font of chapter 10 §0.3, with the graphics' own offsets, as the message line is drawn (chapter 10
§2). Let *R* be the first column right of the view and *T* the top row of the view; while the automap is open, *R* is 320 and *T* is 0.
Each text starts at column *R* − 2 − *w*, or 0 if that is less, where *w* is the width of the text. It may cover the view border.

| Line | Text | Row |
|---|---|---|
| Timer | the time of the level clock | *T* + 2 |
| Best, while there is a ghost | `BEST`, a space, the ghost's time | *T* + 2 + (font height + 1) |
| Split, while one is shown | `+` for a split ≥ 0 or `-` for a negative one, then the size of the split as a time | *T* + 2 + 2 × (font height + 1) |

### 5.1 Intermission

In the single-player intermission (chapter 10 §5.4), in every picture of its statistics phase, after everything else of that phase is
drawn, one text is drawn in the font of chapter 10 §0.3, centered on column 160, with row 190 as its top row:

- `NEW BEST`, if the completed run counted and was written as the new best run (§1.2);
- otherwise, if the run had a ghost, `BEST`, a space, and the ghost's time;
- otherwise nothing.

## 6. Best run files

The best run files are in the folder `ghosts` next to the settings file in use (chapter 01 §8.1). The folder is created when the
first file is written. A file's name is its key joined with `-`, then `.ghost`: for example `freedoom2-map01-4.ghost`. All numbers are
little-endian.

| Offset | Size | Content |
|---|---|---|
| 0 | 4 | the characters `DGHO` |
| 4 | 1 | version, 1 |
| 5 | 1 | skill plus 1, 1 to 5 |
| 6 | 1 | episode (1 in Doom II) |
| 7 | 1 | map |
| 8 | 4 | the time of the run in tics, unsigned |
| 12 | 4 | number of track entries *N*, unsigned |
| 16 | 4 | number of sectors *S* of the map, unsigned |
| 20 | 20 × *N* | track entries, in order: x, y and z, 4 bytes each, signed, in units × 65536 (chapter 00); angle, 4 bytes, the raw 32-bit angle; sprite number, 2 bytes, unsigned; frame, 1 byte, the frame number with 128 added when full bright; flags, 1 byte, 1 when the body exists, else 0 |
| 20 + 20 × *N* | 4 × *S* | split time of each sector in map order, signed, −1 for a sector that the run never noted |

A file **follows this section** only if all of these hold: its size is exactly 20 + 20 × *N* + 4 × *S*; it starts with `DGHO` and
version 1; its skill is 1 to 5; *N* equals the time; *S* equals the number of sectors of the map being played; its skill, episode and
map equal those of the run; and every flags byte is 0 or 1. Anything else, such as a sprite number that doesn't exist, is checked only
when drawing (§3.1).

Writing a file replaces it as a whole: write a new file next to it, then rename it over the old one.

## 7. Multiplayer

In a network game, with deathmatch, or with more than one player in the game, nothing of this variant happens: no timer, no ghost, no
splits, no restart key and no files.
