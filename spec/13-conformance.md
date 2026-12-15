# 13 — Target, tests and order of work

## 13.1 What exactly is the target

The target is **DOS Doom version 1.9**, with all its mistakes. For the two Freedoom files this means:

| Game file | Behaves as |
|---|---|
| `freedoom1.wad` | The Ultimate Doom |
| `freedoom2.wad` | Doom II version 1.9 |

Chapter 16 says how the version is chosen and what other versions do differently. The reference that
results are compared with is a port of the original that reproduces this version, and its patches for Freedoom (chapter 15).
Where the DOS version reads memory that has no defined contents, the reference's behavior counts.

## 13.2 Decisions

In these points descriptions and ports of Doom often differ. The right column names the chapter with the full
rule. "Game" means that the rule changes the game state, "rare" that it does so only on unusual maps, and "output" that it
changes only picture or sound.

| # | Topic | Rule | Affects | Chapter |
|---|---|---|---|---|
| 1 | Version of a recording | only the version number of the emulated version is accepted: 109 for version 1.9 and Ultimate Doom. Any other is a fatal error | game | 12, 16 |
| 2 | Difference of two draws | the first draw minus the second | game | 02 |
| 3 | Fixed-point division | exact in 64 bits, cut off toward zero, with the overflow rule of chapter 02 | game | 02 |
| 4 | More than 8 touched lines | all are kept and handled. From the 9th on, storing one also overwrites other values: the 9th to 12th one side of the moving object's square, the 13th the crushing mark, the 14th the "doesn't fit" mark. The value written is `0x01C09C98` plus the line's number times 62 | rare | 05 |
| 5 | More than 128 crossings on one trace | all are kept and handled. From the 131st on they also overwrite other values, by the table in chapter 05 | rare | 05 |
| 6 | Blast | the blocks searched for victims reach exactly as many units from the center as the blast's damage, without a margin for the victims' size | game | 05 |
| 7 | Creating any object | makes one draw, for the next player | game | 04 |
| 8 | Damage that doesn't kill | always sets the victim's reaction time to 0 | game | 07 |
| 9 | Next higher floor | go through the sector's lines in order and note every neighbor floor that is higher than the comparison height, which is the starting height. The 22nd floor noted also becomes the new comparison height. A 23rd is a fatal error. The result is the lowest floor noted, or the starting height if there is none | game | 08 |
| 10 | Switch textures | shareware uses those of group 1, registered and Ultimate Doom groups 1 and 2, Doom II all three | output | 08 |
| 11 | Sky in Doom II | chosen only when a new game starts or a saved game is loaded: sky 1 below MAP12, sky 2 below MAP21, otherwise sky 3. Walking on to the next level **doesn't** change it. An original mistake that must be kept | output | 01, 09 |
| 12 | Level cheat in Doom II | starts the level as episode 0, which version 1.9 turns into 1 (chapter 16 §16.5.17). The level is accepted | game | 01 |
| 13 | Pitch of sounds | never varied. The display draws for it still happen | output | 11 |
| 14 | Sound lumps | rejected if their stated length is 48 or less, or more than the lump's size minus 8. The first and last 16 samples aren't played | output | 11 |
| 15 | Music controllers | for output as MIDI, controllers 1 to 9 become MIDI controllers 32, 1, 7, 10, 11, 91, 93, 64, 67. Controller 0 changes the instrument. System events 10 to 14 become 120, 123, 126, 127, 121 | output | 11 |
| 16 | Floors and ceilings | texture steps have 6 bits for whole texels and 10 bits for the fraction | output | 09 |
| 17 | Shadow effect in low detail | reads and writes both pixels of a pair | output | 09 |
| 18 | Animations on the intermission map | are shown | output | 10 |
| 19 | Language | English | output | 10 |
| 20 | Patch inside a Freedoom file | applied. Without it the recordings run out of step | game | 15 |
| 21 | Saved games | laid out as in chapter 12. After loading, no object has a second target | game | 12 |
| 22 | Sight table (REJECT) that is too short | the missing bytes are read as these 32-bit numbers, lowest byte first: 24 plus 4 times the length of all sector line lists together (a line counts once for each different sector it borders), then 0, 50 and `0x1D4A11`. All further bytes are 0 | rare | 03, 05 |
| 23 | Donut with a one-sided line | if the first line of the tagged sector has no second sector, the rule ends there, also for the remaining tagged sectors, but counts as activated. If the line of the ring that would give height and flat is one-sided, height 0 and flat number 22 are used | rare | 08 |
| 24 | Icon of Sin without target spots, possible after loading a saved game | the spitter does nothing. The original crashes. No recording can get there | rare | 06 |
| 25 | Values of a mover that no rule sets | 0. The exception is the crushing value of a stair step, which is **10** (rule 26) | game | 08 |
| 26 | Rising stairs | a step has type 0 and crushing value 10. Whatever blocks it is hurt as by a crusher (10 damage and blood when the level clock is divisible by 4), but unlike a crusher the step goes back to its height before the tic, and tries again in the next. Going back checks the sector again, which can hurt again. A step blocked in its last move also goes back and then **stops for good**, below its goal | game | 08 |
| 27 | Count of touched lines | after a successful move of an object that is neither teleporting nor without clipping, the count is −1, also if a crossed line teleported it. It is −1 too after a blocked monster has tried to use the lines (chapter 06 §4.1). A failed move leaves the count as the position check left it, which can be −1 if the attempt woke a monster that then took a step. The state check reads it | game | 05, 06 |
| 28 | Distance of sounds | full volume below 200 units, then falling over the next 1000 units to silence. This decides which sounds make display draws, and so which face the status bar shows | output | 11 |
| 29 | Switch returning | its sound comes from about x 0, y 0 of the map, not from the switch | output | 08, 11 |
| 30 | Wall scale | the angles whose sine is looked up count as unsigned | output | 09 |
| 31 | Status bar | only what changed is drawn. What is erased is restored from the empty bar. The background behind the face is chosen when the program starts; during a recording it is the one of player 0 | output | 10 |
| 32 | Floor that takes over a neighbor's flat and special | while looking for the neighbor, the line number can run past the end of a sector's line list. It then goes on in the lists of the following sectors, which are stored one after another | rare | 08 |

## 13.3 Order of work

A suggestion. Keep the program running at all times, and test after each step.

1. Read chapter 00, then 02 and 03: numbers, tables, random sequences, game files, maps. Test 1.
2. Chapter 15, then 04 and 05: patches, objects, states, movement, collision, sight. Test 2.
3. Chapters 06, 07 and 08: monsters, weapons, sectors. With them the tics of chapter 01, the playback of chapter 12
   and the state check of chapter 14, without picture. Test 3. Without the reference you can still check that every recording plays to its
   end without an error and that the player does sensible things in it: fights, opens doors, reaches the exit.
4. Chapters 09, 10 and 11: the 3D picture, everything drawn over it, sound. With them the picture output of chapter 14. Tests 4 and 5.
5. Playing: window, keyboard, mouse, sound output, saved games.

If a recording falls out of step, find the rule that was broken. Don't change game behavior without a rule that asks for it. If a
rule seems wrong or unclear, write down the chapter, the tic and what you did instead.

## 13.4 Tests

1. **Tables.** All files in `../data/` load. The first four random values are 0, 8, 109, 220. The cosine of index 0
   is sine entry 2048, raw 65535.
2. **Patches.** The checks of chapter 15.
3. **Recordings**, the main test. Play each of `DEMO1` to `DEMO4` of each game file with `-nodraw` and `-statehash` (chapter 14).
   It is passed if every recording is **in step** with the reference: all lines are the same, and their number too.
4. **Pictures.** Write the pictures of each recording (chapter 14) and compare the palette numbers of all 64000 pixels, and
   the palette. It is passed if test 3 is, and in each recording **at least 98 %** of the pictures are identical to the
   reference in every pixel.
5. **By hand.** Menus, status bar, automap, intermission, finale and sound, with the checks at the end of each chapter.

Only the examiner has the reference results. A builder gets this description and the data files.
