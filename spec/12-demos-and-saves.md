# 12 — Recordings and saved games

A **recording** (demo) holds the commands of all players, tic by tic. Played back from the same start, they lead to the same game. A **saved game**
holds the state of a level at one moment.

Both formats store numbers with the lowest byte first, unless a table says otherwise.

## 1. Format of a recording

### 1.1 Header, 13 bytes

| Offset | Content |
|---|---|
| 0 | version, 109 |
| 1 | skill, 0 to 4 |
| 2 | episode, 1 to 4; 1 in Doom II |
| 3 | map |
| 4 | deathmatch: 0 no, 1 yes, 2 the second deathmatch mode (chapter 01) |
| 5 | monsters come back to life: 0 no, anything else yes |
| 6 | fast monsters: 0 no, anything else yes |
| 7 | no monsters: 0 no, anything else yes |
| 8 | number of the local player, 0 to 3 |
| 9 to 12 | for each player 0 to 3: whether the player is in the game |

The **local player** is the one who is controlled on the computer that records or plays (chapter 00).

### 1.2 Commands

After the header come the commands: for every tic, and within it for every player in the game in order of number, 4 bytes.

| Byte | Content |
|---|---|
| 0 | forward, signed |
| 1 | sideways, signed |
| 2 | turn: the upper byte of the 16-bit turn value. The lower byte counts as 0 |
| 3 | buttons, all 8 bits, also for pausing and saving (chapter 01) |

The consistency value and the chat character of a command are not stored.

### 1.3 End

The byte `0x80` ends the recording. It is recognized only where the first byte of a command would be. A forward value of −128 therefore also
ends it. If the marker is missing, the end of the file counts as the marker.

A recording that ends with a complete tic is 13 + 4 × players × tics + 1 bytes long.

### 1.4 Version

Only the version byte 109 is accepted. Any other ends the program with a fatal error that names the version found and the one
expected. Older game versions: chapter 16.

## 2. Recording

`-record <name>` records to the file *name*`.lmp`. The game starts at once, without the title pictures, on the level and skill given on the command line
(chapter 01).

- The header is written once, before the first tic, with the values that hold at that moment. With `-loadgame` as well, the saved game is loaded only in the first tic, so the
  header doesn't describe it: skill, episode and map in it are 0.
- **Turning is coarser while recording.** In a network game this holds for all players as soon as one of them records. When a command is made
  (chapter 01), add the rest left over from the previous command to its turn value, in 16 bits. Round that to the nearest multiple of 256, a value exactly in the middle
  upward. The difference, exact value minus rounded one, is the rest for the next command. The rest starts at 0. The game itself uses the rounded value.
- In every tic, for each player in the game in order, before the player acts: the command is written, and the player then acts on what a later playback
  would read.

**Recording ends**, with the marker added and the file written, in these cases. The program then always ends, with the message `Demo`, the file
name, `recorded`.

| Case | What is in the file |
|---|---|
| the key q is held when a command is about to be written | everything before this command |
| the space is used up: a command would start less than 16 bytes before the end of the space | everything before this command |
| the command's forward value is −128, which is only possible with `-turbo`, for example 256 | everything before this command |
| the program is quit, by menu or otherwise, or ends with a fatal error | everything so far |
| another player leaves the network game | everything so far |

The file can end in the middle of a tic with several players. The space is 131072 bytes, or with `-maxdemo <n>` *n* × 1024 bytes.

**What a recording doesn't hold:** cheats, starting a new game, changing the level by cheat and loading a saved game while recording. The game
changes, but the recording goes on with the same header, so the playback differs from then on. The same happens if the menu is open while a single-player game is recorded: the level stands still, but commands are still written (chapter 01 §3.1). Pausing and saving are buttons and are repeated in the
playback: it pauses, and it **really writes a saved game**.

## 3. Playback

### 3.1 Start

| Started by | Afterward |
|---|---|
| the title cycle (chapter 01), with the lumps `DEMO1` to `DEMO4` | the cycle goes on |
| `-playdemo <name>` | the program ends |
| `-timedemo <name>` | the program ends with a time measurement |

For the options, the file *name*, with `.lmp` added if it doesn't end in that (in upper or lower case), is loaded as an additional lump. If there is no such file, *name* is the name of a lump in the
game files. A missing lump is a fatal error.

A requested playback begins at the start of the next tic, where the game handles requests such as a new game (chapter 01):

1. Check the version (§1.4).
2. Take deathmatch, the three monster options, the local player and the players in the game from the header.
3. If **player 1** is in the game, it is a network game. Players 2 or 3 alone don't make it one; then the
   rules for a single player apply. An original mistake that must be kept. The options `-solo-net` and `-netdemo` also make it a network game.
4. Start a new game with skill, episode and map from the header (chapter 01). This resets both random sequences, applies the rules for fast
   monsters (chapter 06 §5.1) and loads the level.
5. The playback now runs, and saving is not possible from the menu.

The **first command is used in the same tic** in which the level was loaded.

### 3.2 Each tic

For each player in the game in order of number, the next 4 bytes replace forward, sideways, turn and buttons of the command. Consistency value and chat character stay as the local
input made them. They don't influence the game. The consistency of computers in a network (chapter 01) is not checked.

Playback runs at normal speed, 35 tics per second. With `-timedemo` it runs as fast as possible, with one picture per tic, and `-nodraw` omits
the pictures.

All tics use up commands, also intermission, story text and the cast of characters. These react to the recorded buttons. While the game is paused by a recorded
button, commands are used up too.

The menu doesn't stop the game during playback. In a playback from the title cycle any key or mouse button opens the menu. With `-playdemo` or
`-timedemo`:

- With `-playdemo` keys work as in a game: menu, chat, cheats and automap react to them.
- With `-timedemo` any key opens the menu, as in the title cycle.

Changing the viewed player (chapter 01) is possible in every playback of a game that isn't a deathmatch, and with `-playdemo` also in a deathmatch.

### 3.3 End

When the marker is read for a player, the playback ends **at that point of the tic**:

- With `-timedemo` the program ends with the message `timed`, the game clock, `gametics in`, the 35ths of a second that passed since the recording's level was loaded, `realtics`.
- Otherwise it is no longer a network game or deathmatch. Players 1 to 3 leave the game, the monster options are off, and the local player is player 0. With
  `-playdemo` the program then ends. In the title cycle the next item follows at the start of the next tic.

In the title cycle the rest of this tic still runs. Player 0 stays in the game and acts on the local input if the marker came in place of player 0's command.
This tic doesn't belong to the recording.

The changes that fast monsters made to durations and missile speeds are **not** undone at the end. So every recording with fast monsters in the same
run of the program halves the durations again (chapter 06 §5.1), also when the title cycle repeats it.

## 4. Saving

### 4.1 Files

A saved game has a slot number, 0 to 5 in the menu. The file is `doomsav`*slot*`.dsg` in the folder for saved games. In the original that is the current
folder, or `c:\doomdata` with `-cdrom`. `-savedir <folder>` chooses another one.

### 4.2 Sequence

1. The menu (chapter 10) asks for a slot and a description, and allows saving only while a level is played and not during a playback. It is allowed while recording.
2. The next command that is made carries the save button with the slot instead of its other buttons (chapter 01). So in this tic the player doesn't fire, use or change weapons.
3. When a tic uses that command, saving is requested. It happens at the **start of the next tic**, before commands are read. If something else is
   requested in the meantime, such as the end of the level in that same tic, nothing is saved.
4. In a network game every computer writes its own file. Where no description was entered, it is `NET GAME`. The same holds for a playback.
5. After writing, the description is forgotten and the local player gets the message "game saved." (chapter 10).

The file is at most 180224 bytes (`0x2C000`). A longer one is a fatal error, "Savegame buffer overrun", and the previous file of this slot stays.

## 5. Format of a saved game

### 5.1 Overview

| Offset | Size | Content |
|---|---|---|
| 0 | 24 | description, filled up with zeros |
| 24 | 16 | the text `version 109`, filled up with zeros |
| 40 | 1 | skill |
| 41 | 1 | episode |
| 42 | 1 | map |
| 43 | 4 | for each player 0 to 3 whether in the game |
| 47 | 3 | level clock, 24 bits, **highest byte first** |
| 50 | | players (§5.2) |
| | | map (§5.3) |
| | | objects (§5.4) |
| | | movers (§5.5) |
| last | 1 | `0x1D` |

**Alignment.** Before each player, each object and each mover, zero bytes are added until the offset in the file is a multiple of 4. For objects and movers
this happens **after** the byte that gives their kind. Nothing is added before that byte and before the map part.

In the tables below every value without a size has 4 bytes. **Unused** means: write 0 and ignore it when loading. Yes is 1 and no is 0. Sound positions, links and other
internal values aren't stored. States, types, textures, flats and sectors are stored as their numbers (chapter 14).

### 5.2 Players

For each player in the game, in order of number, 280 bytes:

| Offset | Content |
|---|---|
| 0 | unused |
| 4 | life: 0 alive, 1 dead, 2 waiting to be reborn |
| 8 | last command, 8 bytes: forward (1), sideways (1), turn (2), consistency value (2), chat character (1), buttons (1) |
| 16 | eye height in the level |
| 20 | eye height above the feet |
| 24 | change of eye height |
| 28 | bob |
| 32 | player's health |
| 36 | armor points |
| 40 | armor class |
| 44 | 6 powers, in the order of chapter 14 |
| 68 | 6 keys, in the order of chapter 14 |
| 92 | backpack |
| 96 | kills of each of the 4 players by this one (frags) |
| 112 | carried weapon |
| 116 | next weapon, 10 for none |
| 120 | 9 weapons, whether owned |
| 156 | 4 amounts of ammo: bullets, shells, cells, rockets |
| 172 | 4 maximums, same order |
| 188 | fire button held |
| 192 | use button held |
| 196 | cheats |
| 200 | shots fired without a pause |
| 204 | kills |
| 208 | items |
| 212 | secrets |
| 216 | unused |
| 220 | red flash counter |
| 224 | pickup flash counter |
| 228 | unused |
| 232 | extra light |
| 236 | fixed light table |
| 240 | color of the player, 0 to 3 |
| 244 | weapon picture: state, remaining duration, x, y. State 0 means none |
| 260 | flash picture: the same |
| 276 | whether the player has been to a secret level |

### 5.3 Map

All values have 2 bytes and are signed. There is no alignment within this part.

1. For each sector in map order: floor height, ceiling height, floor flat, ceiling flat, light, sector special, tag.
2. For each line in map order: flags, line special, tag. Then for its front side and its back side, as far as they exist: x offset,
   y offset, upper texture, lower texture, middle texture.

Heights and offsets are whole units, rounded down. A floor that is saved in motion goes on from the rounded height. A side that belongs to several lines is
stored with each of them.

### 5.4 Objects

For each object in order of creation: a byte 1, alignment, then 154 bytes. After the last object a byte 0.

| Offset | Content |
|---|---|
| 0 | 12 bytes unused |
| 12 | x |
| 16 | y |
| 20 | z |
| 24 | 8 bytes unused |
| 32 | angle |
| 36 | sprite number |
| 40 | picture, with full brightness as 32768 added |
| 44 | 20 bytes unused |
| 64 | radius |
| 68 | height |
| 72 | momentum x |
| 76 | momentum y |
| 80 | momentum z |
| 84 | unused |
| 88 | type |
| 92 | unused |
| 96 | remaining duration |
| 100 | state |
| 104 | flags |
| 108 | health |
| 112 | walking direction |
| 116 | step count |
| 120 | unused |
| 124 | reaction time |
| 128 | loyalty |
| 132 | 0 if it isn't a player's body, otherwise player number + 1 |
| 136 | next player |
| 140 | the entry of the map from which it was created, 5 × 2 bytes: x, y, angle, thing number, options (chapter 03) |
| 150 | unused |

The last value follows directly on the 10 bytes before it, without alignment.

### 5.5 Movers

For each mover in order of creation that is in the table below: a byte for its kind, alignment, then its values. After the last one a byte 7. Every
mover starts with 8 unused bytes, then at offset 8 a value that is 0 if the mover is **paused** and not 0 if it is running. When loading, it matters
only for ceilings and lifts; the others always run.

| Kind | Mover | Size | Values from offset 12 on |
|---|---|---|---|
| 0 | ceiling | 48 | type, sector, bottom height, top height, speed, crushing, direction, tag, direction before the pause |
| 1 | door | 40 | type, sector, top height, speed, direction, wait, remaining wait |
| 2 | floor | 42 | type, crushing, sector, direction, new special, new flat (only 2 bytes, at offset 32), goal height (at offset 34), speed |
| 3 | lift | 56 | sector, speed, low, high, wait, count, phase, phase before the pause, crushing, tag, type |
| 4 | broken light | 36 | sector, count, bright, dark, longest bright time, longest dark time |
| 5 | strobe | 36 | sector, count, dark, bright, dark time, bright time |
| 6 | glow | 28 | sector, dark, bright, direction |

Heights and speeds are raw. The numbers for types, directions and phases are in chapter 08.

Paused ceilings are stored. **Paused lifts and fire flickers are not stored.** An original mistake that must be kept.

## 6. Loading

### 6.1 Sequence

Loading is requested by the menu, which refuses it in a network game, or by `-loadgame <slot>`. It happens at the start of the next tic, where the game handles
requests (chapter 01). That same tic then goes on normally, with the loaded level.

1. A missing file is a fatal error.
2. If the version text isn't exactly `version 109`, loading ends without a message. Nothing changes and the current game goes on.
3. Skill, episode, map and the players in the game are taken from the file. Deathmatch, multiplayer, the local player and the three monster options aren't in the file and stay
   as they are.
4. **A new game is started** with that skill, episode and map (chapter 01): both random sequences go to their start, and the level is loaded and filled
   with its objects, including all their draws.
5. The level clock is set from the file.
6. **Players**: all values of §5.2 replace the current ones. The player has no body for now, no attacker and no message.
7. **Map**: all values of §5.3 replace the current ones. No sector has a mover attached or remembers a sound target.
8. **Objects**: all objects and movers of the fresh level are removed (§6.2). Then the objects of the file are created in the order of the file, without draws. For each one:
   - It has no target and no second target.
   - It is linked into the map at its place, unless its flags exclude that (chapter 05). Within a block or a sector the object that comes last in the file is therefore the first in the list.
   - Its floor below and ceiling above are the heights of the sector in which its center lies, even if its edge reaches over a higher floor.
   - If it is a player's body, the player gets it as body.
9. **Movers** are created in the order of the file, after all objects. Ceilings, doors, floors and lifts are attached to their sector. Ceilings and lifts can be paused and continued
   again by their tag (chapter 08). A paused ceiling stays paused.
10. If the last byte isn't `0x1D`, or an object or mover has an unknown kind, it is a fatal error.

### 6.2 What is different after loading

- **Random numbers.** Their positions aren't stored. They are where starting this level anew leaves them: the draws of step 4 count, and the rest of loading makes none.
- **Order.** All objects come before all movers, so movers take their turn after the objects.
- **Memory of monsters and missiles.** Nobody has a target. Monsters in the middle of an attack have none (chapter 06), and missiles don't
  know who fired them. Sectors have forgotten the noise they heard, and their noise value is 0.
- **Lights** that flickered like fire stay at the light they had. **Paused lifts** are gone, and their sector is free for a new mover.
- **Switches** that were pressed and would have returned keep their pressed picture. The countdown is lost.
- **The Icon of Sin** doesn't know its spots, because the list isn't stored (chapter 06 §8).
- **Items that come back** in the second deathmatch mode: the waiting list isn't stored. But removing the fresh level's objects in step 8 is an ordinary removal. Every
  object with the flag pickup joins the list with the loaded level clock as its time, in order of creation, except dropped ones, invulnerability and partial invisibility (chapter 04).
  So items can later appear twice. An original mistake that must be kept.
- **Fast monsters.** The skill of the file is already in force when the new game starts in step 4. The rule of chapter 06 §5.1 therefore sees no change of skill.
  Loading a nightmare game from another skill doesn't make durations and missiles faster, and loading another skill from nightmare doesn't make
  them slower. With fast monsters on, each loading halves the durations again. An original mistake that must be kept.
- **Doom II sky.** It is chosen for the loaded map, which can differ from the sky before saving (chapter 01).
- **Everything else** is as after a fresh start of the level: totals for the intermission, scrolling walls, level time limit, the automap closed, the game not paused, all sounds
  stopped and the music of the level from §5 of chapter 11.
- The level clock has only 24 bits in the file. Higher ones are lost.

Afterward saving is possible, also if the game was loaded during a recording or playback. A running playback ends by loading.

## 7. Verification

Recordings:

- A turn of −640 in the first command is stored as `0xFE` and acts as −512; the next command starts with a rest of −128. 640 is stored as `0x03`, 1280 as `0x05`, −1280 as `0xFB`.
- Record a game over a level change and play it back: the state check (chapter 14) gives the same lines both times.
- After *n* tics of a recording within its first level, without a pause, the level clock is *n*.
- `-maxdemo 1` gives a file of 1010 bytes with one player, the marker included.
- Play a recording with fast monsters twice in the same run: the second time demons move with a quarter of the durations.

Saved games:

- Description at offset 0, `version 109` at 24, first player at 52, last byte `0x1D`.
- Save, load and save again at once: players, map values and objects are the same except for the differences in §6.2.
- Load the same file twice: the random position is the same both times, and equal to that after starting the level anew with the same options.
- Save while a lift is paused and a fire flicker burns: both are gone after loading. A paused ceiling can still be continued.
