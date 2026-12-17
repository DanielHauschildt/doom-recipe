# Variant: Time loop (the level starts again and again, and your earlier runs fight beside you)

This variant changes the game. Where it differs from chapters 01–16, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option). A § without a chapter means a section of this variant.

Each level lasts one **loop**, between 60 and 210 seconds depending on the map (§2.4). Then it starts again from its beginning, and your commands of the last loops are played back by
**ghosts**: marines in gray, brown and red who do again what you did. You win by reaching the exit within one loop, helped by up to
three earlier selves.

**The game state is affected.** Recordings hold only player 0's commands (§7). Saved games have a new part (§8).

## 1. Where it works

The time loop works in every game that isn't a network game. In such a game players 1, 2 and 3 are in the game only as ghosts (§3). A
playback whose header has player 2 or 3 in the game without player 1 is undefined. In a network game this variant changes nothing.

While the time loop works, every command's turn is rounded as while recording (chapter 01 §2.5 step 14), also when no recording is
made. So a stored command (§3.2) loses nothing.

## 2. Loops

### 2.1 Values of the time loop

| Value | Meaning |
|---|---|
| loop number | 1 for the first loop of a level, then 2, 3 and so on |
| total time | the tics of all earlier loops of this level |
| start position | the position of the game sequence when the level was entered |
| entry values | player 0's values when the level was entered (below) |
| stored loops | up to three lists of *L* commands (§2.4), in slots 1, 2 and 3 |
| current list | player 0's commands of the running loop |

### 2.2 Entering a level

Every level start that isn't a new loop (§2.4) enters the level: a new game, the next level, the level-change cheat, loading
(§8) and a playback.

1. Before step 1 of chapter 03 §3: the start position is the position of the game sequence now. The loop number is 1, the total
   time 0. No loop is stored, the current list is empty, and players 1 to 3 are not in the game.
2. After the level start: the entry values are copied from player 0: player's health, armor points, armor class, the nine weapons
   owned, the four amounts of ammo and their maximums, backpack, carried weapon, next weapon, and whether the fire and the use button
   count as held.

### 2.3 End of a loop

- **Time.** After step 7 of the level (chapter 01 §3.1), if the level clock is now *L* (§2.4) and no change is pending: "new loop, kept"
  becomes the pending change. If a change is already pending, such as an exit in this tic, that change stays and this loop isn't
  stored.
- **Death.** When player 0 waits to be reborn (chapter 01 §5.1), "new loop, dropped" becomes the pending change, in place of reloading
  the level and of any other pending change. A loop in which you died is forgotten.
- **Exit.** Completing the level ends the time loop (§4).

### 2.4 A new loop

When the pending change "new loop" is carried out:

1. **Kept:** the current list becomes the stored loop in slot ((loop number − 1) remainder 3) + 1, replacing the one that was there.
   So the three newest kept loops remain. **Dropped:** nothing is stored.
2. The level clock is added to the total time. The loop number goes up by 1. The current list becomes empty.
3. The position of the game sequence becomes the start position. The display sequence doesn't change.
4. Player 0, and players 1 to 3 for each slot that holds a stored loop, get the starting values of chapter 04 §7.4, then the entry
   values in place of those. They are in the game and alive. Player 0 keeps the cheats. Players 1 to 3 whose slot is empty are not in
   the game.
5. The level starts (chapter 01 §4.2), with the bodies of §3.1. As every level start, it begins with a screen melt. The music plays on,
   because it is the same track (chapter 11).

The same tic then goes on as after any level start (chapter 01 §3.2).

### 2.4 Length of a loop

The **loop length** *L*, in tics, is worked out when the level is entered, from the map's par time *p* in seconds (chapter 01 §6.5, also the
par times that episode 4 takes from Doom II):

- *L* = 35 × the larger of 60 and *p* ÷ 2, rounded down, at most 35 × 210.
- A map without a par time, or with a value that isn't between 1 and 1000 seconds (MAP33 and later), has *L* = 2100.

So small maps loop every minute, and big ones give each loop about half of the par time: MAP01 60 s, MAP09 135 s, MAP17 210 s. *L* stays the same
for all loops of the level.

## 3. Ghosts

A **ghost** is player 1, 2 or 3 while its slot holds a stored loop. Each ghost is drawn in its player color (chapter 03 §4.7): gray,
brown, red.

Ghosts are players in the game for every rule of chapters 04 to 09 and 11: they act after player 0 in number order, walk, shoot, use
lines, are hurt and die, and monsters look for them (chapter 06 §2.1) and attack them. F12 can show their view (chapter 01 §2.3). They
are **not** players in the game for making, checking and sending commands (chapter 01 §2, §3.3, §3.4, §10), the turbo warning,
recordings (chapter 12 §1 to §3), the status bar and the intermission (chapter 10), and the rule that a player in the game needs a
start in the map (chapter 04 §5.1).

### 3.1 Bodies

While the time loop works, the starts of players 1 to 3 (thing numbers 2 to 4) create no body. After all things of the map are placed
(chapter 03 §3 step 7), each ghost, in number order, gets a body at the start of player 0 that was placed last, by steps 2 to 7 of
chapter 04 §7.1. Creating a ghost's body makes no draw. So every loop starts with the same draws.

### 3.2 Commands

In each tic in which the level runs, player 0's command, as it reaches player 0's turn and before the chainsaw changes it (chapter 04
§9.2 step 2), is added to the current list as entry number *level clock*. It is stored in the 4 bytes of chapter 12 §1.2.

When a ghost acts (chapter 04 §9), its command is entry number *level clock* of its stored loop: forward, sideways, turn = the stored
byte × 256, buttons. A special command only releases the buttons for the ghost (chapter 04 §9.2 step 7); a ghost never pauses or
saves.

Ghosts repeat commands, not results. As long as nothing in the level differs, a ghost does exactly what you did. Every difference you
make, and every changed draw, can lead it elsewhere.

### 3.3 Life

A dead ghost never waits to be reborn: use does nothing for it. It lies as a corpse until the loop ends.

### 3.4 Players don't hinder each other

Here a **body of a player** is any body that belongs to player 0 or to a ghost, extra bodies included. For two bodies of different
players:

- **Walking.** In a position check (chapter 05 §3.2) of one, the other is ignored. They walk through each other, also at the start.
- **Teleporting.** In a teleport placement (chapter 05 §5) of one, the other isn't in the way and isn't hurt.
- **Aiming and shots** (chapter 05 §8 and §9) from one ignore the other, also the rays of the BFG (chapter 07 §3.7).
- **Missiles** whose shooter is one ignore the other (chapter 05 §3.2, at its step 1).
- **Damage** (chapter 07 §6) whose attacker is one, dealt to the other, ends right after step 1. Nothing happens to the victim: no push,
  no pain, no draw. This covers blasts too.

Monsters, missiles of monsters and everything else still hit players and ghosts as usual.

### 3.5 Items

When a ghost's body touches an item (chapter 07 §5.1), steps 1 and 2 apply. Then:

1. If the item has this ghost's mark, nothing happens.
2. The item has its effect on the ghost (step 3). If it is refused, done.
3. The item gets this ghost's mark. Steps 4 to 8 don't happen: the item stays, counts for nobody, and there is no message, flash or
   sound.

Every object has three marks, one for each ghost, all unset when it is created. So a ghost collects what you collected in its loop,
and everything stays for you.

### 3.6 What only player 0 does

- **Exits.** When a ghost's body triggers line special 11, 51, 52 or 124, nothing happens; 11 and 51 don't change the switch texture.
  Sector special 11 hurts a ghost but doesn't end the level.
- **Secrets.** Sector special 9 does nothing for a ghost and stays.
- **Kills.** When the attacker of a death belongs to a ghost (chapter 07 §7 step 2), player 0's kills go up by 1 instead, if the victim
  counts as a kill.

The death of the last boss (chapter 06 §7.1) ends the level whoever killed it.

### 3.7 Automap

Outside a network game the automap also draws the arrow of each ghost in the game, after player 0's, with the first shape of chapter
10 §3.6, in color 96, 64 or 176 for player 1, 2 or 3.

## 4. Completing the level

When the level is completed (chapter 01 §6.2), before its step 1: players 1 to 3 are no longer in the game. The intermission gets, as
player 0's level clock, the total time plus the level clock, so it shows the time of all loops. Kills, items and secrets are those of
the last loop.

## 5. On the screen

In each picture of a level, after the 3D view or the automap and before message, chat and map title (chapter 10 §0.4), a text is
drawn in the font of chapter 10 §0.3: `LOOP`, a space, the loop number, two spaces, and the time left as minutes, `:` and seconds
with two digits, for example `LOOP 3  0:42`. The time left in seconds is (*L* − level clock + 34) ÷ 35, rounded down, so a loop
starts with its full length, such as `1:00`. The text starts at column *R* − 2 − *w* and row *T* + 2. *R* is the first column right of the view, *T* the top row of
the view, and *w* the width of the text. While the automap is open, *R* is 320 and *T* is 0.

In the last 10 seconds (level clock 1750 or more), the text is drawn only in pictures where the level clock ÷ 8, rounded down, is
even. In the tics in which the level clock reaches 1925, 1960, 1995, 2030 and 2065, `swtchn` is played from nowhere.

None of this changes the game.

## 6. Multiplayer and bad input

A network game has no time loop (§1). Bad values in a saved game's loop part (§8) are undefined.

## 7. Recordings

A recording holds only player 0's commands; its header has only player 0 in the game. Ghosts take their commands from the stored loops,
which a playback builds again from player 0's commands. A recording made in this variant plays correctly only in this variant. When a
playback ends (chapter 12 §3.3), players 1 to 3 leave the game with the others. What their bodies do in the rest of that tic is
undefined.

## 8. Saved games

A saved game of a game with the time loop follows chapter 12 §5 with three changes:

- Ghosts are players in the game in the file: at offset 43, in the players (§5.2) and as owners of bodies (§5.4 offset 132).
- Each object stores its marks (§3.5) at the unused offset 120: 2 for ghost 1, 4 for ghost 2, 8 for ghost 3, added.
- After the byte 7 that ends the movers, zero bytes follow until the offset is a multiple of 4, then the **loop part**. Every value has 4
  bytes:

| Content | Size |
|---|---|
| loop number | 4 |
| total time | 4 |
| start position, 0 to 255 | 4 |
| entry values in the order of §2.2; the weapons in the order of chapter 12 §5.2 offset 120, the ammo and the maximums in the order of offset 156 | 25 × 4 |
| for slots 1, 2, 3: the stored loop, *L* commands of 4 bytes; nothing for an empty slot (its player isn't in the game) | 4 × *L* each |
| length of the current list | 4 |
| the current list, 4 bytes per command | 4 each |

The byte `0x1D` follows as before. The file may have up to 217088 bytes (`0x35000`).

**Loading** (chapter 12 §6.1): players 1 to 3 that the file has in the game are ghosts. The level start of step 4 enters the level (§2.2) but
doesn't take them out of the game and gives them no body. Their values and bodies come from the file in steps 6 and 8. After step 9
the loop part is read and replaces all values of §2.1. Loading a file without a loop part, or one with a loop part in a network game,
is undefined. A network game saves no loop part.
