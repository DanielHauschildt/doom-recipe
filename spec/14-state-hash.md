# 14 — State check and command line

Every build must be able to write a checksum of the whole game state after every tic. Comparing two such files
shows the first tic at which two builds differ, and the section tells in which part of the game. Taking the checksum never
changes the game and makes no draw.

## 1. Checksum

It is the 32-bit FNV-1a checksum. It starts at `0x811C9DC5`. For every byte: combine the checksum with the byte by exclusive
or, then multiply by `0x01000193`, keeping 32 bits.

Every value below is written as a 32-bit number, lowest byte first. Yes is 1 and no is 0. Angles keep their 32 bits.

- **State**: its number in `states.json`. An empty weapon or flash picture is −1.
- **Object number**: objects are numbered 0, 1, 2 … in order of creation, counting only those that still exist. Loading a saved game
  creates them anew, in the order of the file. A reference to
  no object, or to one that was removed, is −1. The objects of an earlier level count as removed.
- **Sector, flat, texture**: their numbers from chapter 03. Texture 0 means none.

## 2. When

After each complete tic at the end of which a level is being played. Intermission, finale and title screens give no line.
The level clock has already been raised.
A paused tic also gives a line, with an unchanged level clock. The tic in which `-playdemo` reads the end marker (chapter 12) gives none.

## 3. Sections

Each section has its own checksum, started anew. Values follow in exactly this order.

**R — random:** the position in the game random sequence, 0 to 255.

**P — players.** For each of the four player numbers: whether the player is in the game. If so:

1. life (0 alive, 1 dead, 2 waiting to be reborn), number of the body, body x, y, z, body angle, body momentum x, y, z
2. eye height in the level, eye height above the feet, change of eye height, bob
3. health, armor points, armor class
4. carried weapon, next weapon (10 for none)
5. ammo: bullets, shells, cells, rockets; then the four maximums in the same order
6. for each of the 9 weapons whether it is owned
7. for each of the 6 keys whether it is owned: blue, yellow, red card; blue, yellow, red skull
8. the 6 powers: invulnerability, berserk, partial invisibility, radiation suit, computer map, light visor
9. whether the player has a backpack
10. kills, items, secrets
11. red flash counter, pickup flash counter, extra light, fixed light table
12. shots fired without a pause, fire button held, use button held
13. cheats (1 walk through walls, 2 cannot be hurt, 4 no momentum; added up), number of the attacker
14. weapon picture: state, remaining duration, x, y; then the same for the flash picture

**M — objects.** The count, then for every object in order of creation: type, x, y, z, angle, momentum x, y, z, floor below, ceiling
above, radius, height, health, state, remaining duration, sprite number, picture (with full brightness as 32768 added), flags, walking direction, step count,
reaction time, loyalty, next player, number of the target, number of the second target, player number (−1 if it isn't a player's body).

**S — sectors.** For every sector in map order: floor height, ceiling height, light, sector special, tag, floor flat, ceiling flat,
whether a floor, ceiling, door or lift mover is attached to it, noise value (chapter 06 §1), number of the object it heard.

**L — lines.** For every line in map order: line special, line flags without 256 (the mark "seen on the map" depends on
drawing). Then for every side in map order: x offset, y offset, upper, lower, middle texture.

**T — movers.** For every mover in order of creation, its kind and these values. Paused lifts and ceilings are included. The
numbers for types, directions and phases are in chapter 08.

| Kind | Mover | Values |
|---|---|---|
| 1 | door | type, sector, top height, speed, direction, wait, remaining wait |
| 2 | floor | type, crushing, sector, direction, new special, new flat, goal height, speed |
| 3 | ceiling | type, sector, bottom height, top height, speed, crushing, direction, tag, direction before the pause |
| 4 | lift | sector, speed, low, high, wait, count, phase, phase before the pause, crushing, tag, type |
| 5 | broken light | sector, count, bright, dark, longest bright time, longest dark time |
| 6 | strobe | sector, count, dark, bright, dark time, bright time |
| 7 | glow | sector, dark, bright, direction |
| 8 | fire flicker | sector, count, bright, dark |

After the last mover comes the count of touched lines (chapter 05).

**ALL:** level clock, game clock before this tic (the first number of the line, §4), episode, map, and the checksums of R, P, M, S, L and T. For R that is the checksum of the position as one value, although the
line shows the plain position.

## 4. Output

One line per tic, ended by a line feed, with lower-case hexadecimal numbers. P, M, S, L, T and ALL have eight digits; R is the plain
position in two digits.

```text
1204 E1M1 1205 R=3f P=0a1b2c3d M=… S=… L=… T=… ALL=…
```

The first number is the game clock before this tic: a recording starts at 0. Then come episode and map, and the level clock, which starts at 1.
Episode and map are always written as `E`*e*`M`*m*, without zeros in front, also in Doom II, whose episode is 1: MAP03 is `E1M3`, MAP23 is `E1M23`.

## 5. Command line

| Option | Meaning |
|---|---|
| `-iwad <file>` | the game file |
| `-playdemo <lump or file>` | play a recording, then exit |
| `-nodraw` | no picture and no sound; the game stays the same |
| `-statehash <file>` | write the lines of section 4 |
| `-statedump <tic>` | also write all values of section 3 for that game clock as JSON to `<file>.<tic>.json`, for finding differences. `<file>` is the one of `-statehash`; without that option the name is free. The layout of the JSON is free |
| `-maxtics <n>` | stop after *n* tics |
| `-framedump <tic> <file>` | write the picture that belongs to that line: 64000 bytes of palette numbers, 320 × 200, row by row from the top, then the 768 bytes (red, green, blue) of the palette shown. Gamma level 0, and the lowest two bits of each color value are 0 |
| `-audioout <file.wav>` | optional: the sound effects as 16-bit stereo with 11025 Hz, exactly 315 samples per channel for each picture that `-videoout` writes. The first samples belong to the first picture. What would be heard while no picture is written is left out |
| `-videoout <file>` | write the picture of every tic as 24-bit RGB, 320 × 200, one after the other. During a screen melt, only the last picture of the tic |
| `-screenblocks <n>`, `-detail <0 or 1>` | view size, 3 to 11, and low detail. Default: 9, and 0 for high detail. Other values are undefined |

Without `-nodraw`, `-videoout` and `-framedump`, a recording is played in the window at normal speed. A program without a window may play it as with `-nodraw`.

A picture belongs to a tic if it is shown after that tic and before the next. Pictures are written only while a level is played.
The very first tic of a recording is never shown, so *n* lines give *n* − 1 pictures. If the level restarts later, its first tic
**is** shown. The lines must be the same with and without pictures.

**What a builder must get right for the pictures.** With these options every setting has its default value (chapter 01 §8.2), whatever the
settings file says. After every tic, starting with the second, exactly one picture is drawn, also while nobody asked for it: later
pictures depend on earlier ones and on the draws made for them. The first picture starts with a screen melt, so the 320 draws of the
melt come after the second tic. The result is what counts: a picture that nobody asked for needn't be drawn if all later pictures and draws stay the same. During a melt no tic runs. Its steps are drawn, and only the finished new picture is written.

## 6. Score

**Tics in step** is the number of identical lines from the start. A recording is **in step** if all lines and their
number are the same. The first differing section shows where to look: R chapter 02 and every rule with draws; P chapters 04 and 07; M chapters
04 to 07; S, L and T chapter 08.
