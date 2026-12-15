# 16 — Game versions

The original program exists in several versions that differ in small rules. This chapter says which version is
emulated for which game file, and what each version does differently. The other chapters describe version 1.9 of Doom II and
registered Doom, and The Ultimate Doom where that differs. These two are all that the Freedoom files need (§16.3).

## 16.1 The versions

In order of age. "Before", "from … on" and "up to" in all chapters mean the order in this table, not the release date of the game.

| # | Version | `-gameversion` | Version number in recordings |
|---|---|---|---|
| 1 | Doom 1.2 | `1.2` | none (§16.5.18); 109 is accepted too |
| 2 | Doom 1.5 | `1.5` | 109 |
| 3 | Doom and Doom II 1.666 | `1.666` | 106 |
| 4 | 1.7 and 1.7a | `1.7` | 107 |
| 5 | 1.8 | `1.8` | 108 |
| 6 | 1.9: registered Doom, Doom II | `1.9` | 109 |
| 7 | Hacx | `hacx` | 109 |
| 8 | The Ultimate Doom | `ultimate` | 109 |
| 9 | Final Doom, first release | `final` | 109 |
| 10 | Final Doom, later release | `final2` | 109 |
| 11 | Chex Quest | `chex` | 109 |

So Hacx has none of the changes that came with Ultimate Doom, and both Final Doom versions and Chex Quest have all of them,
unless a rule names a single version. "Before 1.5" means only version 1.2.

Three things are kept apart:

- The **version**: which program is emulated.
- The **edition**: how much the game file contains. It is *shareware* (1 episode), *registered* (3 episodes), *retail* (4
  episodes, The Ultimate Doom) or *Doom II* (numbered maps without episodes; also Final Doom and Hacx).
- The **game**: Doom, Doom II, TNT, Plutonia, Chex Quest or Hacx. It selects names, texts and music. Chex Quest
  counts as Doom and Hacx as Doom II, unless a rule names them.

## 16.2 How the version is chosen

This happens once at the start, after the game file is loaded and before any added file (`-file`) is. The steps follow in this order.

### 16.2.1 Game, by file name

The name of the game file without its folder, ignoring upper and lower case, decides:

| File name | Game |
|---|---|
| `doom2.wad`, `doom2f.wad`, `freedoom2.wad`, `freedm.wad` | Doom II |
| `plutonia.wad` | Plutonia |
| `tnt.wad` | TNT |
| `doom.wad`, `doom1.wad`, `freedoom1.wad` | Doom |
| `chex.wad` | Chex Quest |
| `hacx.wad` | Hacx |

With any other name, go through the lumps in the order of the file. The first that is called `MAP01` makes it Doom II, the first that is called `E1M1`
makes it Doom, whichever comes first. If there is neither, it is a fatal error ("Unknown or invalid IWAD file.").

### 16.2.2 Edition, by contents

- **Doom and Chex Quest:** retail if there is a lump `E4M1`, otherwise registered if there is a lump `E3M1`, otherwise
  shareware. A lump that is the very first in the file doesn't count here.
- **All others:** Doom II. Here the option `-pack` with `doom2`, `tnt` or `plutonia` (upper or lower case) replaces the game by Doom II, TNT or Plutonia.
  Another word is a fatal error.

### 16.2.3 Version

With `-gameversion`, the version is the one with exactly this name in §16.1. An unknown name prints the list and is a fatal error
("Unknown game version", with the name). Without the option:

| Game and edition | Version |
|---|---|
| Chex Quest | Chex Quest |
| Hacx | Hacx |
| shareware, registered, or the game Doom II | by the recordings in the file, see below |
| the game Doom, edition retail | Ultimate Doom |
| TNT, Plutonia | Final Doom, first release |

**By the recordings.** Look at the lumps `DEMO1`, `DEMO2` and `DEMO3` in this order. Skip one that is missing or is the very first lump of the file.
The first byte decides: 0 to 4 means version 1.2, 106 means 1.666, 107 means 1.7, 108 means 1.8 and 109 means 1.9. With any other
byte, look at the next one. If none decides, it is version 1.9.

**Afterwards**, in both cases:

1. Version 1.2 doesn't know the second kind of deathmatch (`-altdeath`). It becomes ordinary deathmatch.
2. Before the version Ultimate Doom, the edition retail becomes registered. So the fourth episode isn't offered.
3. Before Final Doom, the games TNT and Plutonia become Doom II.

Nothing else has an influence. In particular, `DEMO4`, added files and the recording that is being played don't change the version. A
recording of another version is a fatal error (§16.5.18).

### 16.2.4 Patches that belong to a version

After the version is chosen, unless `-nodeh` is given, these patches are applied in this order:

- If the game file has a lump `FREEDOOM`, its `DEHACKED` lump (chapter 15). If it is missing, nothing happens.
- Hacx: the `DEHACKED` lump of the game file.
- Chex Quest: the file `chex.deh`. Version 1.2: the file `doom12.deh`. They are looked for next to the game file, then where
  game files are looked for.

For the last two points a missing patch is a fatal error. These patches change object types, states and more, and without them these three versions can't be
emulated correctly. An engine may refuse them.

## 16.3 The Freedoom files

| File | Game | Edition | Version |
|---|---|---|---|
| `freedoom1.wad` | Doom | retail, because it has `E4M1` | **Ultimate Doom** |
| `freedoom2.wad` | Doom II | Doom II | **1.9**, because its `DEMO1` begins with 109 |

Renamed files give the same result. Every engine must choose these two by itself and emulate them exactly. `-gameversion` should
be accepted with all names of §16.1.

In the rules for the game state these two versions differ only in the following points:

| Rule | Ultimate Doom | 1.9 |
|---|---|---|
| Charging object hits the floor (§16.5.1) | bounces | doesn't bounce |
| Last boss outside Doom II (§16.5.2) | by episode | any boss on map 8 |
| Episode of a new game (§16.5.17) | 0 becomes 4 | limited to 1 to 3 |
| Title sequence (§16.5.19) | 7 steps | 6 steps |

## 16.4 Overview

Differences that can change the game state. "Otherwise" describes version 1.9, unless the row says something else.

| § | Subject | Versions | What they do | Otherwise |
|---|---|---|---|---|
| 16.5.1 | charging object hits the floor | from Ultimate on | reverse the vertical momentum before landing | after landing |
| 16.5.2 | last boss outside Doom II | from Ultimate on | a fixed boss per episode | any boss on map 8 |
| 16.5.3 | melee reach | 1.2 | 64 units | 44 units + radius of the victim's type |
| 16.5.4 | loyalty | 1.2 | always goes down by 1 | ends at once when the target is gone |
| 16.5.5 | demon's bite | 1.2 | no reach check, hits like a bullet | reach check, direct damage |
| 16.5.6 | revenge | 1.2 | a monster can turn on itself | not on itself |
| 16.5.7 | dropped items | Chex Quest | none | by type |
| 16.5.8 | crushed corpse | 1.2 | stays solid | becomes passable |
| 16.5.9 | sight | 1.2 | through the blocks | through the map's tree of areas |
| 16.5.10 | next higher floor, if there is none | 1.2 | height 0 | the sector's own height |
| 16.5.11 | crossing special lines | 1.2 | no specials above 98 except 104; missiles count | six kinds of missile don't count |
| 16.5.12 | sector special 17 | 1.2 | does nothing at the start | flickers like fire |
| 16.5.13 | two kinds of lowering floor | 1.2 | other goal, other neighbor | chapter 08 |
| 16.5.14 | lift that changes its flat | 1.2 | never ends | ends at the top |
| 16.5.15 | teleport | Final Doom, first release | keeps the height | placed on the floor |
| 16.5.16 | end of an episode | Chex Quest | also after map 5 | after map 8 |
| 16.5.17 | episode of a new game | from Ultimate on | 0 becomes 4 | limited to 1 to 3 |
| 16.5.18 | recordings | 1.2 | short header | 13-byte header with version number |
| 16.5.19 | title sequence | Ultimate; Final Doom, first release | 7 steps | 6 steps |

Differences in picture and sound only are in §16.6.

## 16.5 Rules that affect the game state

### 16.5.1 Charging object hits the floor (chapter 04)

This applies to any object with the flag charging that, in its vertical movement, ends at or below its floor below.

- **From Ultimate Doom on**, its vertical momentum is reversed first, and the ordinary landing follows. So a falling lost soul bounces: its momentum
  now points up, and landing leaves it alone. If the momentum pointed up before, it now points down, and landing sets it to 0.
- **Before**, the ordinary landing comes first, and the momentum is reversed afterwards. So a falling lost soul ends with momentum 0. If the momentum
  pointed up, for example because a rising floor caught up with it, it now points **down**. An original mistake that must be kept.

"Ordinary landing" is everything chapter 04 says about an object with downward momentum that reaches the floor, and placing it on the floor. The explosion of a
missile comes after both. Hitting the ceiling is the same in every version.

### 16.5.2 Last boss outside Doom II (chapter 06 §7.1)

Only the choice of which boss counts depends on the version. The other conditions and what happens
afterwards are as in chapter 06, and so is all of Doom II.

- From Ultimate Doom on: the table in chapter 06 §7.1.
- Before: any boss type counts on map 8 of any episode, except that a baron counts only in episode 1.
  On other maps nothing happens.

"Boss" here means any type whose death states have the action `last boss`: mancubus, baron,
spider mastermind, arachnotron and cyberdemon. Before Ultimate Doom, a cyberdemon dying on E1M8 lowers the floors with tag 666 like a
baron, and a mancubus dying on E3M8 ends the level. Both need all others of their kind to be dead.

### 16.5.3 Melee reach (chapter 06 §3.1)

Before version 1.5 the limit is 64 units for every victim. From 1.5 on it is 44 units plus the radius of the
victim's type. Everything else in the rule is the same.

### 16.5.4 Loyalty to a target (chapter 06 §5 step 2)

In version 1.2 a loyalty that is not 0 always goes down by 1. Later versions set it to 0 when the target is
missing or has no health.

### 16.5.5 Bite of the demon and spectre (chapter 06 §6.3)

- Before version 1.5 there is no reach check: the damage roll (roll 10 × 4) always makes its draw.
- In version 1.2 the bite is then fired like a bullet (chapter 05) along the demon's angle, with slope 0, a range of
  64 units and the rolled damage. Later versions deal the damage to the target directly.

### 16.5.6 Revenge on oneself (chapter 07)

A hurt monster that survives can take its attacker as its target. From version 1.5 on it never does so if it is itself the attacker, for example
when a barrel that it shot hurts it. In version 1.2 it does, under the same conditions as for any other attacker, with everything that follows from it.

### 16.5.7 Dropped items (chapter 07)

In Chex Quest a dying monster leaves no item. Its death rule ends just before that, so the draw for creating the item doesn't happen either.

### 16.5.8 Crushed corpses (chapter 05)

When a corpse is crushed to remains, it normally stops being solid. In version 1.2 it stays as solid as it was. Its radius
and height become 0 in every version.

### 16.5.9 Sight in version 1.2 (chapter 05)

The check against the sight table, the eye height of the viewer (three quarters of its height) and the two slopes to the top and bottom of the other object are the
same as in later versions. What follows is different. The line of sight goes through the blocks by the rule for traces in chapter 05, from the center of the
viewer to the center of the other object, with all details of that rule: the start moved off a block border, at most 64 blocks, every line once.

**Collecting.** For each line in a block, in order:

1. The line is crossed only if its two points lie on different sides of the trace, **and** the two ends of the trace lie on different sides of the
   line. Both tests use the side of a trace of chapter 05 §1.2, also for short traces; in the second, the line from its first to its second point takes the place of the trace. A line that isn't crossed is skipped.
2. If the line has no second sector, the view is blocked, and the check ends at once with "can't see". The two-sided flag doesn't matter.
3. Otherwise the crossing is noted with its position along the trace (0 at the start, 1 at the end). Positions below 0 are noted too. The rule for too many crossings
   applies (chapter 05).

**Checking.** When all blocks are done, take the crossings with positions up to 1 in order of position, the lowest first, and of equal ones
the one noted first. For each:

1. If the line's opening is not higher than 0, the view is blocked.
2. If the two floors differ in height: the slope from the viewer's eye to the bottom of the opening is (bottom − eye height) divided by the position, in
   fixed-point. If it is above the lower slope, it replaces it.
3. If the two ceilings differ in height: the slope to the top of the opening, calculated in the same way, replaces the upper slope if it is below it.
4. If the upper slope is now not above the lower one, the view is blocked.

If nothing blocks, the viewer sees the other object. Unlike in later versions, each opening looked at here becomes the last opening (chapter 05 §0.2).

### 16.5.10 Next higher floor (chapter 08)

If no neighbor has a higher floor, version 1.2 uses height 0 as the next higher floor. Later versions use the sector's own floor height.

### 16.5.11 Crossing special lines (chapter 08)

- **Version 1.2:** a line whose special is above 98 does nothing when crossed, whoever crosses it, except special 104.
- **Later versions:** nothing happens if what crosses isn't a player's body and is of one of these types: rocket, plasma shot, BFG shot,
  imp shot, cacodemon shot, baron shot. Other missiles count like monsters.

Then, in all versions, objects that aren't players' bodies trigger only the specials that chapter 08 allows for them (4, 10, 39, 88, 97, 125, 126). So in version 1.2
any missile opens the door of special 4 and lowers the lifts of 10 and 88. Teleports never move missiles, but a missile uses up the
teleport that works only once (39).

### 16.5.12 Sector special 17 (chapter 08)

In version 1.2 a sector with special 17 doesn't flicker: no mover is created, and the sector keeps the number. A player who
stands on its floor then causes the fatal error for an unknown sector special.

### 16.5.13 Two kinds of lowering floor (chapter 08)

- **Fast lowering to just above the highest neighbor floor** (line specials 36, 70, 71 and 98). Version 1.2 always adds 8 units to the height of the highest
  neighbor floor. Later versions add them only if that height differs from the sector's own floor height.
- **Lowering that takes over a neighbor's flat and special** (37 and 84). Later versions take both from the first neighbor, in the order of the
  sector's lines, whose floor is at the goal height. Version 1.2 takes them from the neighbor at the first two-sided line, whatever its height.

### 16.5.14 Lift that rises to the next floor and changes its flat (chapter 08)

This is the lift of line specials 20, 22, 47, 68 and 95. From version 1.5 on it ends when it has reached the top.

In version 1.2 it doesn't end. At the top it plays its stop sound once and waits, with a wait of 0. The remaining wait goes down by 1 in each following tic, to −1, −2 and so on,
and the lift would start again only when it is exactly 0 after that, which takes 2³² tics. So it stays in the list of lifts forever,
and the sector counts as moving: no other floor, ceiling, door or lift can start there.

### 16.5.15 Teleport (chapter 08)

After a successful teleport, the object is placed on its new floor below. Only the first release of Final Doom leaves its height unchanged. A
player's eye height and the height of the fog at the destination are then taken from this unchanged height. Everything else is the same.

### 16.5.16 End of an episode (chapter 01)

Outside Doom II, finishing map 8 ends the episode and starts the finale, and finishing map 9 marks the secret level as visited for all four player numbers. In Chex
Quest, map 5 ends the episode too.

### 16.5.17 Episode and map of a new game (chapter 01)

Every new game corrects the wanted numbers in this order, also when a recording, a cheat or `-warp` starts it:

1. A skill above nightmare becomes nightmare.
2. From Ultimate Doom on, episode 0 becomes 4, and no other episode is changed. Before, an episode below 1 becomes 1 and one above 3 becomes 3.
3. In the shareware edition an episode above 1 becomes 1.
4. A map below 1 becomes 1. Outside Doom II a map above 9 becomes 9.

So from Ultimate Doom on, an episode of 5 or more stays, and the game looks for a map such as `E5M1`. A missing map is a fatal error.

### 16.5.18 Recordings (chapter 12)

**Playing.** The first byte of a recording is its version number, if it is above 4. A first byte from 0 to 4 is the skill, and the recording
has the **short header** of version 1.2.

- A recording with a version number plays only if the number is the one of the emulated version (§16.1).
- A recording with a short header plays only in version 1.2.
- Anything else is a fatal error that names the number read and the one expected ("Demo is from a different game version!"). That includes 110,
  the number of the published source, and 111, an unofficial format with finer turning.

| Header | Bytes |
|---|---|
| normal, 13 bytes | version number, skill, episode, map, deathmatch, respawning monsters, fast monsters, no monsters, number of the local player, then for players 0 to 3 whether they are in the game |
| short, 7 bytes | skill, episode, map, then for players 0 to 3 whether they are in the game |

With a short header the five missing values are 0.

**Recording.** Version 1.2 writes the short header. All others write the normal one with their version number.

**Saved games** carry the number of §16.1 in their version text, for example `version 106` for 1.666 and `version 109` for 1.2. Only the text of the emulated
version is accepted (chapter 12 §6.1).

### 16.5.19 Title sequence (chapter 01)

The sequence of title pages and recordings has 7 steps in Ultimate Doom and in the first release of Final Doom, where the last step plays `DEMO4`. In all other
versions it has 6 steps and never plays `DEMO4`. This depends on the version, not on the edition. TNT and Plutonia have no `DEMO4`, so the first release of Final
Doom stops there with a fatal error.

## 16.6 Differences in picture and sound

None of these changes the game state. "Otherwise" means all other versions.

| Subject | Versions | What they do | Otherwise |
|---|---|---|---|
| Floor that reaches its goal | 1.2 | no stop sound | `pstop`. Lifts play it in every version |
| Picking up a soul sphere, megasphere, invulnerability, berserk, partial invisibility, radiation suit, computer map or light visor | 1.2 | `itemup` | `getpow` |
| More scrolling walls than the limit | 1.2 | fatal error above 66 | fatal error above 64 |
| Sky in Doom II | Final Doom, later release; Chex Quest | chosen again at the start of every level: sky 1 below MAP12, sky 2 below MAP21, otherwise sky 3 | chosen only when a new game starts or a saved one is loaded |
| Par times | Chex Quest | 120, 360, 480, 200 and 360 seconds for maps 1 to 5 of episode 1 | chapter 01 §6.5 |
| Automap cheat `iddt` in deathmatch | up to 1.8 | works | doesn't work |
| Level name in the automap, game Doom II, from MAP33 on | up to 1.9 | empty | goes on with the names of Plutonia, then TNT |
| Level name in the automap | Chex Quest | from its own list | by game |
| Arrival of a chat message outside Doom II | 1.2 | no sound | `tink`. Doom II plays `radio` in every version |
| Music cheat `idmus` outside Doom II | before Ultimate | counts through the songs of Doom II: the two digits are read as a number from 1, starting at `runnin`. An original mistake that must be kept | the digits are episode and map |
| Music cheat with the numbering of Doom II | before 1.8 | no check for numbers that are too high | above 35: the message that it is impossible, and no change |
| Level cheat `idclev` | Chex Quest | an episode above 1 becomes 1, a map above 5 becomes 5 | chapter 01 |
| Level cheat to episode 4 | before Ultimate | ignored | accepted |
| Red tint when hurt or berserk | Chex Quest | the green palette of the radiation suit instead | red palettes |
| Numbers in the status bar | 1.2 | a number below 0 isn't drawn; 1994 is drawn | drawn with a minus sign; 1994 isn't drawn |
| New game in the menu | Chex Quest | skips the choice of the episode, as Doom II does | the choice appears outside Doom II |
| Choice of the episode | before Ultimate | 3 episodes | 4 episodes |
| Help key, and "Read This" in the main menu | from Ultimate on | open the last help page directly. It is `HELP1`, in both releases of Final Doom `HELP` | two pages, `HELP2` then `HELP1`. In Doom II the help key shows `HELP` only |
| Intermission after a level of episode 4 | from Ultimate on | background `INTERPIC` | an episode number above 3 counts as 3 less, for the background, the map and the level names |
| Text at the end of an episode | Chex Quest | appears after map 5 | after map 8 |
| Last picture of episode 1 | from Ultimate on | `CREDIT` | `HELP2` |
| Step 4 of the title sequence outside Doom II, counted from 0 | from Ultimate on | `CREDIT` | `HELP2` |
| Sprites, if files were added | 1.2 | every sprite lump is used as it is found | for the first picture named in a lump's name, the last lump with the same name counts. The second, mirrored one uses the lump as found (chapter 03 §4.5) |
| Music chip | 1.666 | an older way of driving it, which differs between Doom and Doom II | that of version 1.9 (chapter 11) |

## 16.7 Verification

- `freedoom1.wad` runs as Ultimate Doom and `freedoom2.wad` as 1.9, also after renaming the files.
- `freedoom1.wad` with `-gameversion 1.9` offers three episodes and refuses to warp to episode 4 by cheat.
- With `-gameversion 1.8` the recordings of both files are refused, because their number is 109.
- Let a lost soul charge down onto a floor. In Ultimate Doom it bounces; in version 1.9 its vertical momentum is 0 afterwards.
- The title sequence of `freedoom1.wad` plays four recordings, that of `freedoom2.wad` three.
