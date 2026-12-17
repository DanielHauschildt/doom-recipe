# Variant: Roguelike (one life, a shuffled game, run after run)

This variant changes the game. Where it differs from chapters 01–16, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option), except in deathmatch and in the playback of
a recording with version 109 (§7): those run the game of chapters 01–16 unchanged. A § without a chapter means a section of this
variant.

A **run** is one game from the first map to the end of the game or to death. There is one life. The game keeps going from map to map
and from episode to episode, and what is in your pockets comes along. A **seed** decides which monsters and items stand where, so a
seed can be shared and played again.

**The game state is affected.** The shuffle (§2) uses a sequence of its own and makes no draw of the game sequence or the display
sequence, but it changes which objects are created.

## 1. The seed

The seed is a whole number from 0 to 999999999.

- **Command line.** `-seed <n>` gives the seed of the first run. The value must be 1 to 9 decimal digits and nothing else; anything
  else is a fatal error with the message `bad seed`.
- **Without `-seed`** the first run takes the number of seconds since the start of 1970 on the computer's clock, remainder by
  1000000000. In a network game, and with `-record`, it is 0 instead.
- **The next seed** is the seed of the last run plus 1, and 0 after 999999999. Every run started from the summary (§6.1) takes it.
  The menu (§1.1) suggests it too, or, before the first run of the program, the seed of the first run.

### 1.1 The seed in the menu

Choosing a skill in the menu (chapter 10 §4.3), after the question for nightmare if there is one, doesn't start the game at once.
The **seed prompt** replaces the menu on the screen, drawn like a question (chapter 10 §4.5) with these five lines, in capitals: `run seed`, an
empty line, the digits typed so far followed by `_`, an empty line, `enter starts the run`. It begins with the digits of the
suggested seed, without leading zeros (a single 0 for 0).

While it is open, every key is used up:

| Key | Effect |
|---|---|
| 0 to 9 | the digit is added, if fewer than 9 are there. A leading 0 is replaced. Sound `pstop` |
| Backspace | the last digit is removed. Sound `pstop` |
| Enter | the menu closes and a new game starts as in chapter 10 §4.3 with this seed. No digits count as 0. Sound `pistol` |
| Escape | the menu closes, nothing starts. Sound `swtchx` |
| any other | nothing |

The left mouse button and the joystick's fire button count as Enter, the right mouse button and the use button as Escape, with
the waits of chapter 10 §4.2.

## 2. The shuffle

### 2.1 The run sequence

The **run sequence** is a whole number *s* of 32 bits without a sign. At each level start, right before the things of the map are
placed (chapter 03 §3 step 7), it is set to

*s* = (seed + 7919 × *L*), remainder by 2³²,

where *L* is 10 × episode + map in Doom 1 and the map number in Doom II. So a map has the same shuffle for a seed whatever came
before it.

A **pick** first sets *s* to (1103515245 × *s* + 12345), remainder by 2³², and then gives ⌊*s* ÷ 65536⌋, remainder by 32768: a number
from 0 to 32767.

### 2.2 Which thing is replaced

In the placing of one thing (chapter 04 §5.2), right after step 5 (the skill fits), and before step 6:

1. If its thing number is in the table of §2.3, make one pick. Things of the five monster groups on a **boss map** are the
   exception: they make no pick and stay. Boss maps are MAP07 in Doom II, and map 8 of every episode and E4M6 in Doom 1 (chapter 06 §7.1).
2. Add up the weights of the **available** members of its group. *r* = pick, remainder by this sum.
3. Go through the available members in the order of the table. The first one whose weight is greater than *r* is chosen.
   Otherwise subtract its weight from *r* and go on.
4. The thing number becomes that of the chosen member. Placing goes on with it from step 6, and the map entry that the object
   remembers holds the new number.

A pick is made also when only one member is available. Things that the earlier steps leave out (other skills, network only,
deathmatch starts, player starts) make no pick. Things that step 8 leaves out because of `-nomonsters` do. The check of chapter 04 §5.1 that
ends the placing in Doom 1 looks at the number before the shuffle.

### 2.3 Groups

Each member: thing number, name, weight.

| Group | Members |
|---|---|
| light monsters | 3004 zombieman 3, 9 shotgun guy 3, 3001 imp 3, 65 chaingunner 2, 3006 lost soul 1 |
| brutes | 3002 demon 1, 58 spectre 1 |
| floaters | 3005 cacodemon 3, 71 pain elemental 1 |
| elites | 66 revenant 2, 69 hell knight 3, 3003 baron 2, 64 arch-vile 1 |
| heavies | 67 mancubus 1, 68 arachnotron 1 |
| health | 2011 stimpack 1, 2012 medikit 1 |
| bonuses | 2014 health bonus 1, 2015 armor bonus 1 |
| armor | 2018 green armor 3, 2019 blue armor 1 |
| small ammo | 2007 clip 1, 2008 shells 1, 2010 rocket pickup 1, 2047 energy cell 1 |
| big ammo | 2048 box of bullets 1, 2049 box of shells 1, 2046 box of rockets 1, 17 cell pack 1 |
| light weapons | 2005 chainsaw 1, 2001 shotgun 3, 82 super shotgun 2, 2002 chaingun 2 |
| heavy weapons | 2003 rocket launcher 3, 2004 plasma rifle 2, 2006 BFG pickup 1 |
| powers | 2023 berserk pack 1, 2024 partial invisibility 1, 2026 computer map 1, 2045 light visor 1 |
| spheres | 2013 soulsphere 2, 83 megasphere 1, 2022 invulnerability 1 |

All other things stay as they are: player and deathmatch starts, keys, the backpack, the radiation suit, barrels, teleport
destinations, decorations, the cyberdemon, the spider mastermind, the SS soldier, Commander Keen and the parts of the Icon of Sin.

**Available** are all members, except:

- in every edition but Doom II: chaingunner, pain elemental, revenant, hell knight, arch-vile, mancubus, arachnotron, super shotgun
  and megasphere
- in shareware, also: cacodemon, plasma rifle, BFG pickup, energy cell and cell pack

## 3. One life

**A single player** who is dead and presses use (chapter 04 §9.6 step 7) doesn't wait to be reborn. Instead the **end of the run**
becomes the pending change. The level isn't loaded again.

**In a cooperative network game** a dead player never waits to be reborn while the level lasts, and use does nothing. At the start of
the next level the player comes back with the starting values, as chapter 01 §4.2 says for dead players. At the end of every tic of a
level (chapter 01 §3.1, after step 7 of the level), if no player in the game is alive and no change is pending, the end of the run
becomes the pending change.

Health, armor, weapons, ammo and the backpack of a living player carry over from level to level as in chapter 01 §6.4. Keys and
powers are lost at the end of each level, as before.

## 4. From map to map

The run follows the next map of chapter 01 §6.3, so secret exits and secret levels work as usual. In addition:

- **End of a Doom 1 episode.** After map 8 the finale text comes as before (chapter 10 §6.1). It ends in the first tic in which, with the finale
  clock above 50, any player has buttons other than 0 in the command, or when the end picture would follow (step 4 there). If the
  edition has a next episode (episodes 1 in shareware, 1 to 3 in registered, 1 to 4 in retail), going to the next level then becomes the
  pending change, with map 1 of the next episode as the next map. Otherwise the run is complete.
- **End of Doom II.** After the text that follows MAP30, the run is complete instead of the cast.
- **The sky** is chosen at every level start by the rule of chapter 01 §4.1 step 10, with the episode and map of that level.

When the run is complete, the end of the run becomes the pending change, marked as complete.

## 5. The run's numbers

A run keeps these numbers. A new run sets them all to 0 or none:

- maps cleared
- the local player's kills, items and secrets, added up over the levels
- the totals of kills, items and secrets of those levels, added up
- time: the level clocks of those levels, added up
- the map reached: the last level entered
- whether a cheat took effect (chapter 01 §9.4)

When a level is completed (chapter 01 §6.2, before step 1), maps cleared goes up by 1, and the level's numbers are added. When the end
of the run is carried out after a death, the numbers of the level in which it happened are added, but not to maps cleared.

## 6. The run summary

### 6.1 Carrying out the end of the run

1. The automap closes. The phase becomes **summary**, a kind of screen of its own, so the next picture begins with a screen melt.
2. The music of the intermission starts (chapter 11 §5.2).
3. The summary clock becomes 0, and no change is pending.

**Each tic** of the summary, the summary clock goes up by 1, then the buttons of all players in the game are looked at as in the
intermission (chapter 10 §5.2 step 2). If someone hurries and the summary clock is above 70, the **next run** becomes the pending change.

**The next run** starts a game (chapter 01 §4.1) with the same skill, the episode in which the run before began (1 in Doom II), map 1,
and the next seed (§1). Everything of chapter 01 §4.1 holds, so both random sequences go back to their start. A network game stays one.

The menu works during the summary as in the intermission. Ending the game leads to the title loop.

### 6.2 Drawing

Each picture is drawn completely. The flat `floor4_8` in Doom 1, `rrock14` in Doom II, covers the picture in tiles of 64 × 64 from the top
left corner. Then texts in the font of chapter 10 §0.3, which draws small letters as capitals:

| y | Left text at x 64 | Value, right-aligned to end at x 256 |
|---|---|---|
| 20 | the title, centered: `run complete` or `run over` | |
| 44 | `seed` | the seed, in decimal |
| 56 | `reached` | the map reached, as `E2M4` or `MAP14` |
| 68 | `maps cleared` | the number |
| 80 | `kills` | kills, ` / `, total of kills |
| 92 | `items` | the same for items |
| 104 | `secrets` | the same for secrets |
| 116 | `time` | hours, `:`, minutes with two digits, `:`, seconds with two digits, from the added time ÷ 35 cut off |
| 140 | `cheats used`, centered, only if a cheat took effect | |
| 172 | `press fire for the next run`, centered, only when the summary clock is above 70 | |
| 184 | `next seed` and the next seed, as one text with a space between, centered, at the same time | |

Centered means x = 160 − width ÷ 2, rounded down. Numbers have no leading zeros, except the two digits of minutes and seconds.

## 7. Saving, cheats and recordings

**Saving and loading are switched off.** The menu items save and load, quick save and quick load show a new note, also where they
would show another one. Its text is "you can't save or load during a run!", an empty line, and "press a key.". `-loadgame` is ignored. A save button in a
command does nothing (chapter 01 §3.4); for a dead player it still counts as use.

**Cheats** work as usual and mark the run. `idclev` starts a new run on the chosen map, with the same seed and the mark kept; the next
run after it starts on map 1 of that map's episode.

**`-warp` and `-episode`** choose where the first run starts. Every later run starts on map 1 of the episode in which the run before
began.

**Recordings** have the version byte 150 and a header of 17 bytes: the 13 bytes of chapter 12 §1.1, then the seed of the first run in 4
bytes, lowest byte first. The rest of the format is unchanged. A playback of version 150 uses that seed. A playback of version 109
runs without this variant. Any other version is a fatal error as before. The next run is started by a button in a command, so a
recording goes on through it and stays in step.

Bad input, such as a map that the game file lacks, is a fatal error as before. Anything not covered here is undefined.
