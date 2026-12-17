# 00 — Words, numbers and how to read this

This is a description of how the game DOOM behaves. It says what happens, in which order and with which
numbers. It doesn't say how to write the program: any structure is fine as long as the results are the same.

It contains no game assets. Graphics, sounds, music and levels come from a game file (IWAD) that the player
supplies: an original `DOOM.WAD` or `DOOM2.WAD`, or the free Freedoom files. The English texts are in `../data/texts.json`.
The description is derived from id Software's GPL release and is under GPLv2 (`../LICENSE-GPLv2.txt`).

## 1. What "correct" means

The same player input must lead to exactly the same game state on every tic. The recordings (demos) in the game
files test this (chapter 13). So everything that affects the game state must match exactly, including the
original's mistakes, overflows and roundings. Where the text says "an original mistake that must be kept", keep it.
Picture and sound must match too, but they never influence the game.

**Order matters.** When a rule lists effects, they happen in that order. If one effect ends a rule early, the later
ones don't happen. "Nothing happens" means no effect and no random draw.

### 1.1 Exact, exact result, or free

Every rule of this description and of a variant is one of three kinds:

| Kind | What it means | Where it applies |
|---|---|---|
| **exact** | the bytes, lines and names themselves are given | everything that other programs or people exchange with the game: game files, recordings, saved games, the command line, the lines of the state check, picture and sound files |
| **exact result, free method** | what comes out must be the same in every possible case, not only in the recordings. How it is worked out doesn't matter | **every rule that isn't marked otherwise** |
| **free** | the builder decides | only what is called *free* or *undefined* |

**What comes out** is: the lines of the state check, every picture that is shown or written, which sounds start and stop with which volume and direction,
recordings, saved games, and the messages the player reads. Results count in every case, also where no recording goes: menus, automap,
intermission, finale, and anything the state check doesn't read. A build that leaves something out or only comes close says so.

**What doesn't come out**, and is therefore up to the builder: how values are stored, in which order things are worked out, what is remembered instead of being worked
out again, and how many things happen at the same time. Numbered steps tell which effect comes before which. Steps may be merged, swapped or left out if no result
can ever differ. Before you do that, look at four things that are easy to miss:

1. **Draws.** Their number and order decide all later draws, in both sequences.
2. **The order of creation** of objects and movers, and the order in which they take their turns.
3. **Values that a later rule reads:** the results that outlive a rule (§5), and the content of the previous picture (chapter 09).
4. **Original mistakes,** such as overflows. They count as results.

**These are free:**

| Subject | Chapter |
|---|---|
| window, size of the window, devices, folders, and where settings are kept | 01 §8.2 |
| output rate, resampling and smoothing of sounds | 11 §6.2 |
| the synthesizer that plays the music | 11 §8 |
| the layout of the JSON file for finding differences | 14 §5 |
| speed, as long as a person can play at 35 tics per second | |
| everything called *undefined* | 00 §5 |

**Why a rule is exact.** Every exact rule is one of two kinds:

- **needed**: changing it changes the game, that is the state check, recordings, saved games or anything a later rule of the game reads.
- **copied**: changing it changes only pictures or sounds. It is exact so that the game looks and sounds like the original.

Both kinds are exact here. A variant can make copied rules free without touching the game. These copied rules cost the most speed,
because they tie each picture to the one before it, or to the order of the game:

| Copied rule | Where | What it ties together |
|---|---|---|
| The picture isn't cleared. What no rule draws stays, and the status bar and the view border only change what has changed | 10 §0.2, §0.5, §1.2; 09 §5.4, §14.1, §15 | each picture to the one before |
| Shadows blur the pixels already on the screen, with a pattern that goes on from picture to picture | 09 §12.1 | each shadow pixel to the pixels and pictures before |
| One display sequence for the melt, the face, the intermission and the pitch of sounds | 02 §9, 10 §1.4, 11 §3 | the face to every sound and melt before it |

## 2. Numbers

- **Whole numbers** in game rules have 32 bits with a sign and **wrap around** when they overflow. Never use
  wider numbers or decimals unless a rule says so.
- **Division** cuts off toward zero. **Halving** (and "shifting right") rounds down, also for negative values. The
  text says which one applies; for negative odd numbers they differ.
- **Remainder** takes the sign of the number that is divided.
- **Fixed-point number**: counts 1/65536ths. Positions, distances, sizes, momentum and missile speeds are
  fixed-point. **1 unit** = 65536. A size written "64 units" is stored as 64 × 65536. Where a number is meant as stored, the
  text says **raw**.
- **Angle**: an unsigned 32-bit number where a full turn is 2³². 0 is east, 90° (`0x40000000`) is north. Angles
  wrap. "Clockwise" lowers the number. An angle difference is unsigned unless the text says signed.
- **Along an angle**: the angle without its lowest 19 bits is the table index, 0 to 8191. x is the length times the
  cosine entry and y the length times the sine entry, each with fixed-point multiplication (chapter 02).
- **Symbols**: *a* ⊗ *b* and *a* ⊘ *b* are fixed-point multiplication and division (chapter 02). ⌊*a*⌋ is *a* rounded down, also
  when negative. The **size** of a number is the number without its sign.
- **Distance**: the approximate distance of chapter 02 §6, from x and y only.

## 3. Random numbers

There are two sequences that read the same table (chapter 02 §9).

- A **draw** takes the next value, 0 to 255, of the **game** sequence. Its number and order keep recordings in step,
  so count every draw, even if it only chooses a sound. Chapter text marks the order. Creating any object makes one draw.
- A **display draw** takes the next value of the **display** sequence, for things that never influence the game.
- **Roll *s* × *k***: one draw, its remainder by *s*, plus 1, times *k*.
- **Spread *n***: two draws, (first − second) × 2ⁿ, added with wraparound.

## 4. Time

A **tic** is one step of the game, 35 per second. The **game clock** counts all tics since the program started and is never
reset. The **level clock** counts tics since the level started.

## 5. Glossary

Every chapter uses these terms. Those in the table of chapter 14 are also what the state check reads.

**Objects**

| Term | Meaning |
|---|---|
| object | anything in the level that isn't part of the map: players, monsters, missiles, items, decorations, puffs |
| type | one of the 137 kinds of object in `things.json` |
| state | one of the 967 animation steps in `states.json`. It shows one picture for its duration, then the next state follows. Duration −1 means forever. State 0 ("none") removes the object |
| action | an effect that runs when an object or weapon **enters** a state. `states.json` gives its label |
| x, y, z | position of the center; z is the height of its **bottom** |
| radius, height | size. The radius is half the side of a square, not of a circle |
| momentum x, y, z | movement per tic |
| floor below, ceiling above | the heights between which the object stands. They are stored per object and updated only when a rule says so |
| health | remaining health of the object |
| flags | yes/no properties, in `flags.json` |
| target | whom it is after; for a missile, who fired it |
| second target | another object that two monsters and the homing missile remember |
| loyalty | how long a monster refuses to change its target |
| reaction time | delay before it acts |
| walking direction | 0 to 7, or 8 for none (chapter 06 §0.2) |
| step count | steps left before a monster picks a new direction |
| next player | the player number a monster checks next, 0 to 3 |
| mover | something that works each tic without being an object: a moving door, floor, ceiling or lift, or a changing light |
| order of creation | objects and movers take their turn each tic in the order in which they were created. A new one comes last. Chapter 04 §1.2 says when its first turn is |

**Players**

| Term | Meaning |
|---|---|
| player | one of up to four players, numbered 0 to 3. The player's **body** is an object |
| local player | the player who sits at this computer. Input, status bar, messages and hearing belong to this player |
| viewed player | the player whose view is shown. Usually, but not always, the local player |
| player's health | a value of its own besides the body's health. It is never below 0; the body's can be |
| command | a player's input for one tic: forward, sideways, turn, buttons |
| weapon picture, flash picture | the two pictures of the weapon in front of the view. Each has a state, a remaining duration and a position |
| carried weapon, next weapon | the weapon in hand, and the one being changed to |

**Map**

| Term | Meaning |
|---|---|
| line | a map line (linedef). Its **front** is on the right when you look from its first to its second point |
| side | the wall textures on one side of a line |
| sector | an area with one floor, ceiling and light |
| subsector | a convex piece of a sector, from the map file |
| opening | the vertical gap between the two sectors of a line: from the higher floor to the lower ceiling |
| cell | one square of the blockmap, 128 × 128 units. (The texts also say "cell" for the ammo of the plasma rifle and BFG) |
| neighbor | a sector on the other side of a two-sided line |
| line special, sector special | the number in the map that says what a line or sector does (chapter 08) |
| tag | the number that connects a line to sectors |

**The game**

| Term | Meaning |
|---|---|
| edition | what the game files contain: shareware, registered, retail (The Ultimate Doom) or Doom II (chapter 16) |
| version | which release of the program is meant, such as 1.9 (chapter 16) |
| network game | a yes/no property of the running game that switches on the rules for several players (chapter 01) |
| deathmatch | mode 1, or mode 2 in which items come back. 0 is cooperative |
| recording | a demo: the commands of all players for every tic |

**Fatal error** means: the program ends with a message on the standard error output and an exit status other than 0. The settings
file isn't written. A recording that is being made is still written.

**Making and playing recordings.** "While recording" means that a recording is being made, "playback" that one is played.

**Undefined** means that any result is allowed, as long as the program goes on.

**Results that outlive a rule.** A few rules leave a value behind that a later, unrelated rule reads:

| Term | Meaning |
|---|---|
| last opening | the opening that was looked at last (chapter 05) |
| last shot range | the range used by the last aim or shot of anyone |
| last aimed object | the object found by the last aim, or none |
| touched lines | the special lines touched by the last position check, in order, and their count |
| player on ground | whether the player handled last stood on the ground |

## 6. Data files (`../data/*.json`)

The order of the entries matters, because maps, recordings, saved games and patches refer to numbers.

| File | Contents |
|---|---|
| `things.json` | 137 object types: size, speed, health, flags, sounds, and the states they enter. Sizes and missile speeds are raw fixed-point; monster speed is in whole units |
| `states.json` | 967 states: sprite, picture ("frame", 0 = A), full brightness, duration, action, next state |
| `weapons.json` | 9 weapons: ammo and states |
| `flags.json` | the value of each flag. Several flags add up |
| `sprites.json` | 138 sprite names of four letters |
| `sounds.json`, `music.json` | sound and music names. The file's lump is `DS` + name, or `D_` + name |
| `sine.json` (10240), `tangent.json` (4096), `arctangent.json` (2049) | tables for angles. Cosine of index *i* is sine entry *i* + 2048 |
| `random.json` | the 256 random values |
| `switches.json`, `animations.json` | switch textures, and animated floors and walls |
| `texts.json` | all English texts, with a plain key each |
| `gamma.json` | 5 brightness curves of 256 values, for the display |

Use the angle tables as they are. Calculated sines differ in the last digits.

## 7. Chapters

| File | Subject |
|---|---|
| 01 | start, tics, commands, input, game flow, settings, cheats, multiplayer |
| 02 | fixed-point math, angles, distance, random numbers |
| 03 | game files, maps, textures, sprites, colors |
| 04 | objects, states, creation, physics, the player's movement |
| 05 | collision, sliding, shots, sight, blasts, crushing |
| 06 | monsters |
| 07 | weapons, items, damage, death |
| 08 | doors, floors, lifts, lights, switches, teleports |
| 09 | the 3D picture |
| 10 | status bar, messages, automap, menus, intermission, finale |
| 11 | sound and music |
| 12 | recordings and saved games |
| 13 | what exactly is the target, tests, order of work |
| 14 | state check and command line |
| 15 | patches inside game files |
| 16 | differences between game versions |
