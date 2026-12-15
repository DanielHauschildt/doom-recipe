# 08 — Sectors and specials

Doors, floors, stairs, ceilings, lifts, changing lights, switches, teleports, animated and scrolling walls, and the
numbers in a map that start them.

## 0. Basics

### 0.1 Terms

| Term | Meaning |
|---|---|
| two-sided line | a line with the flag two-sided (4). The flag alone decides |
| neighbor | the sector on the other side of a two-sided line of a sector. A neighbor that shares three lines counts three times. If both sides of a line belong to the same sector, it is its own neighbor. A flagged line without a back side gives no neighbor |
| tagged sectors | all sectors whose tag equals the tag of the line, in map order. This also holds for tag 0: such a line affects every sector with tag 0 |
| player's body | here: an object that belongs to a player. Everything else, also a missile or a sliding corpse, is "another object" |
| goal | the height at which a mover arrives |

The lines of a sector are always taken in their stored order: rising line number (chapter 03).

Speeds are in units per tic. Sounds come from the middle of the sector (chapter 03) unless the text says
otherwise. "Every 8th tic" means: the level clock is divisible by 8. In this whole chapter the level clock has
the value before it is raised at the end of the tic.

### 0.2 Heights taken from the neighbors

| Name | Value | Without a neighbor |
|---|---|---|
| lowest floor | the lowest floor of the sector itself and its neighbors | own floor |
| highest floor | the highest floor of the neighbors, but at least −500 units. The sector's own floor doesn't count | −500 units |
| next floor | the lowest neighbor floor that is above the sector's own floor. If there is none, its own floor | own floor |
| lowest ceiling | the lowest ceiling of the neighbors. The sector's own ceiling doesn't count | raw 2147483647 |
| highest ceiling | the highest ceiling of the neighbors, but at least 0. The sector's own ceiling doesn't count | 0 |
| darkest light | the lowest light of the sector itself and its neighbors | own light |

**Next floor with many neighbors.** An original mistake that must be kept. Go through the lines and collect every
neighbor floor above a limit, which starts as the sector's own floor. One sector is collected once for each line. The
22nd floor collected is kept and also becomes the new limit, so that only a floor above it is collected after that. A
23rd is a fatal error. The result is the lowest of all collected floors.

Goals are added up with wraparound. Without a neighbor, the lowest ceiling minus 4 units is therefore a valid goal, far
above the level.

### 0.3 Attached mover

A door, floor, ceiling or lift is **attached** to its sector from the moment it starts. While one is attached,
rules that start movers on tagged sectors skip that sector. Lights are never attached.

- The attachment ends when the mover ends. Pausing it (§7.3, §8.3) doesn't end the attachment.
- Two rules don't look at the attachment first: some direct doors (§5.4) and the donut's ring (§6.4). The new mover then
  takes the place of the old one as the attached mover. Both go on working, each in its turn.
- When **any** door, floor, ceiling or lift of a sector ends, the sector has no attached mover anymore, even if
  another one is still working there.

A mover that ends is gone at once. Every mover takes its turn in order of creation (chapter 00), so one that a player
starts already moves in the same tic.

### 0.4 Stored values

Chapter 14 checks the values of every mover, from its creation on. A value that this chapter doesn't mention for a mover is **0**, and
a value changes only when a rule says so. "Crushing" is 0 for no and 1 for yes; stairs have 10 (§6.3). These are easy to miss:

| Mover | Value | At creation | Later |
|---|---|---|---|
| door | remaining wait | 0, except for the doors of §5.5 | counts only while the door waits. It is 0 when a normal wait is over |
| floor | new special, new flat | 0. Types 6 and 11 store them (§6.2, §6.4). Stair steps and the donut's hole have 0 too | stay, apart from the mistake in §5.4 |
| ceiling | direction before the pause | 0 | set by each pause (§7.3), and stays after the ceiling goes on |
| lift | count | 0 | §8.2 |
| lift | phase before the pause | 0 | set by each pause (§8.3), and stays after the lift goes on |

Only floors of types 6 and 11 ever give their new special and new flat to the sector (§6.1). In all others the two are only stored numbers.

## 1. When specials work

In each tic:

1. During each living player's turn, after the movement and the eye height (chapter 04): the special of the sector that
   the player stands in (§3.2). In the same turn the player may use a line or fire at one.
2. Objects and movers take their turns. Objects that move may cross lines.
3. At the end of the tic, in this order: the level timer, animated textures and flats, scrolling walls, switches
   that return (§10, §11). Then items come back (chapter 04) and the level clock is raised.

### 1.1 Crossing a line

After an object has moved successfully, the lines it touched that have a special are checked from the last to the first (chapter 05).
A line is crossed if the object's center was on one side before the move and is on the other side now. The side it came
**from** matters for teleports. Objects with the flag teleporting or no clipping cross nothing.

A player's body can trigger every crossing special except 125 and 126. For any other object:

1. Rocket, plasma shot, BFG shot, imp shot, cacodemon shot and baron shot trigger nothing.
2. All others trigger only **4, 10, 88, 39, 97, 125 and 126**. This includes the remaining missiles, corpses, blood and
   anything else that slides across. (Missiles still can't teleport, §9.)

A special that works **once** is set to 0 after its effect, whether or not the effect did anything: the line is used up even
if every tagged sector was busy or a teleport failed. A line crossed by an object that can't trigger it stays.

### 1.2 Using a line

How a player finds the line is in chapter 05, how a monster does it in chapter 06 §4.1. A monster always uses the line as if from
its front. Check in this order:

1. From the back side nothing happens, and the use fails. The only exception is special 124, where nothing happens either but
   the use counts as a success.
2. Another object than a player's body fails if the line has the flag secret (32), or if its special isn't 1, 32, 33 or 34.
3. Otherwise the effect follows, if the special has one for using. The use counts as a **success in any case**,
   even if nothing happened.

Whether a use succeeds matters only to monsters (chapter 06).

**Switches** are all use specials of §2 except direct doors. Their effect **starts** if at least one tagged sector had no
attached mover (more exactly in §5 to §8). Only then does the switch change its texture (§10), and a special that
works once is set to 0. Otherwise nothing changes and the switch can be used again. Exceptions: 11, 51, 138 and 139
always change the texture.

### 1.3 Shooting a line

Every line with a special that a shot reaches reacts before it is decided whether it stops the shot (chapter 05). So a shot can
trigger a line that it passes through. Only 24, 46 and 47 react to shots. A player can trigger all three, another object only 46. The effect comes first, then
the texture changes in any case (§10). 24 and 47 work once and are always set to 0; 46 can be repeated.

## 2. All line specials

"Once" and "again" say whether the line keeps its special. An asterisk marks crossing specials that objects other than players can trigger too.
Special numbers that aren't listed do nothing when crossed, used or shot.

### 2.1 Doors (§5)

| Movement | Cross once | Cross again | Use once | Use again | Shoot |
|---|---|---|---|---|---|
| open, wait, close | 4* | 90 | 29 | 63 | |
| close, wait, open | 16 | 76 | | | |
| close and stay | 3 | 75 | 50 | 42 | |
| open and stay | 2 | 86 | 103 | 61 | 46 again |
| fast, open, wait, close | 108 | 105 | 111 | 114 | |
| fast, open and stay | 109 | 106 | 112 | 115 | |
| – with blue key | | | 133 | 99 | |
| – with red key | | | 135 | 134 | |
| – with yellow key | | | 137 | 136 | |
| fast, close and stay | 110 | 107 | 113 | 116 | |

**Direct doors** have no tag. They move the sector on the back of the line, and the player uses the door itself:

| Movement | Again, no key | Again, blue | Again, yellow | Again, red | Once, no key | Once, blue | Once, yellow | Once, red |
|---|---|---|---|---|---|---|---|---|
| open, wait, close | 1 | 26 | 27 | 28 | | | | |
| open and stay | | | | | 31 | 32 | 34 | 33 |
| fast, open, wait, close | 117 | | | | | | | |
| fast, open and stay | | | | | 118 | | | |

### 2.2 Floors (§6)

| Movement | Cross once | Cross again | Use once | Use again | Shoot |
|---|---|---|---|---|---|
| lower to highest | 19 | 83 | 102 | 45 | |
| lower to lowest | 38 | 82 | 23 | 60 | |
| fast, lower to highest | 36 | 98 | 71 | 70 | |
| raise to ceiling | 5 | 91 | 101 | 64 | 24 once |
| raise to ceiling, crushing | 56 | 94 | 55 | 65 | |
| raise to next floor | 119 | 128 | 18 | 69 | |
| fast, raise to next floor | 130 | 129 | 131 | 132 | |
| raise by 24 | 58 | 92 | | | |
| raise by 24 and change | 59 | 93 | | | |
| raise by 512 | | | 140 | | |
| raise by shortest texture | 30 | 96 | | | |
| lower to lowest and change | 37 | 84 | | | |
| slow stairs | 8 | | 7 | | |
| fast stairs | 100 | | 127 | | |
| donut | | | 9 | | |

### 2.3 Ceilings (§7)

| Movement | Cross once | Cross again | Use once | Use again |
|---|---|---|---|---|
| lower to floor | | | 41 | 43 |
| raise to highest | 40 | | | |
| lower to above floor | 44 | 72 | | |
| crusher | 25 | 73 | 49 | |
| fast crusher | 6 | 77 | | |
| silent crusher | 141 | | | |
| pause ceilings | 57 | 74 | | |

Special 40 is also meant to lower the floor to the lowest one, after the ceiling. That never happens, because by then every tagged sector has
an attached mover. An original mistake that must be kept.

### 2.4 Lifts (§8)

| Movement | Cross once | Cross again | Use once | Use again | Shoot |
|---|---|---|---|---|---|
| down, wait, up | 10* | 88* | 21 | 62 | |
| fast, down, wait, up | 121 | 120 | 122 | 123 | |
| up and down forever | 53 | 87 | | | |
| raise to next floor and change | 22 | 95 | 20 | 68 | 47 once |
| raise by 24 and change | | | 15 | 66 | |
| raise by 32 and change | | | 14 | 67 | |
| pause lifts | 54 | 89 | | | |

### 2.5 Everything else

| Effect | Cross once | Cross again | Use once | Use again |
|---|---|---|---|---|
| light like the brightest neighbor (§4.5) | 12 | 80 | | |
| light 255 | 13 | 81 | | 138 |
| light 35 | 35 | 79 | | 139 |
| light like the darkest neighbor (§4.5) | 104 | | | |
| start slow strobe (§4.5) | 17 | | | |
| teleport (§9) | 39* | 97* | | |
| teleport, not for players | 125* | 126* | | |
| end the level | | 52 | 11 | |
| end the level by the secret exit | | 124 | 51 | |

A player's body that crosses 125 doesn't use it up. 48 scrolls the wall all the time (§11.2) and doesn't react to anything.

**Exits.** 11 and 51 first change the switch texture. Every exit only notes that the level is over and whether the secret
exit was taken. The rest of the tic still runs, and the level ends at the start of the next tic (chapter 01).

## 3. Sector specials

### 3.1 Table

At the start of a level (§12), and while a player stands on the floor:

| Special | At the start of the level | Special afterwards | Player on the floor |
|---|---|---|---|
| 1 | broken light | 0 | |
| 2 | strobe, dark for 15 tics | 0 | |
| 3 | strobe, dark for 35 tics | 0 | |
| 4 | strobe, dark for 15 tics | **4** | 20 damage, see below |
| 5 | | 5 | 10 damage |
| 7 | | 7 | 5 damage |
| 8 | glow | 0 | |
| 9 | adds 1 to the number of secrets in the level | 9 | secret found |
| 10 | door that closes after 30 seconds (§5.5) | 0 | |
| 11 | | 11 | 20 damage and the end of the level |
| 12 | strobe in step, dark for 35 tics | 0 | |
| 13 | strobe in step, dark for 15 tics | 0 | |
| 14 | door that opens after 5 minutes (§5.5) | 0 | |
| 16 | | 16 | 20 damage, like 4 |
| 17 | fire flicker | 0 | |
| any other | | unchanged | fatal error |

### 3.2 Standing in a special sector

This applies in each tic to every living player whose sector, the one at the body's center, has a special other than 0, and only if the height of the body
equals the sector's floor **exactly**. Above or below it nothing happens, and an unknown special does no harm.

Damage comes only when the level clock is divisible by 32. It is dealt to the player's body, with nobody to blame (chapter 07).

- **5 and 7:** 10 and 5 damage. The radiation suit protects completely.
- **4 and 16:** 20 damage. With a radiation suit, one draw is made in **every** tic, and the suit fails in this tic if
  it is below 5. Without a suit there is no draw.
- **9:** the player's count of secrets rises by 1 and the special becomes 0.
- **11:** first the cheat "cannot be hurt" is switched off. Then 20 damage as above; the suit doesn't help. Then, also in tics
  without damage, the level ends if the player's health is 10 or less.
- Every other special is a fatal error, also one that a floor rule has copied from another sector (§6.2). The specials that the start
  of the level sets to 0 are gone from all sectors by then, so they can't be copied.

A 9 that is copied like this can be found as a secret, but isn't part of the number of secrets in the level.

## 4. Lights

The light of a sector is a whole number, stored in 16 bits with a sign. A changing light works as a mover without being attached, and
several can work on the same sector. **Bright** is the sector's light when the mover is created, **dark** comes from the darkest light (§0.2).

In its turn, each kind except the glow lowers its count by 1 and does something only if the count is now exactly 0. All
comparisons use the sector's light at this moment, which another rule may have changed.

### 4.1 Broken light

Dark = the darkest light. Its longest bright time is stored as 64 and its longest dark time as 7. The first count is 1 if a
draw is 0 to 63 or 128 to 191, otherwise 65.

At count 0: if the light equals bright, it becomes dark, and the new count is one draw, remainder by 8, plus 1.
Otherwise it becomes bright, and the new count is 1 or 65 by a draw as above.

### 4.2 Strobe

Dark = the darkest light, but 0 if that equals bright. The bright time is 5 tics; the dark time is 15 or 35. The first count is
one draw, remainder by 8, plus 1. "In step" means the first count is 1, without a draw.

At count 0: if the light equals dark, it becomes bright and the count becomes the bright time. Otherwise it becomes
dark and the count becomes the dark time.

### 4.3 Fire flicker

Dark = the darkest light + 16. The first count is 4, without a draw.

At count 0: the drop is one draw, remainder by 4, × 16. If the **current** light minus the drop is less than dark, the light becomes dark.
Otherwise it becomes bright minus the drop. The count becomes 4.

### 4.4 Glow

Dark = the darkest light. The direction is −1 (darker) at first and 1 (brighter) later. Every tic the light changes by 8 in its
direction. If it is now at or beyond dark (going down) or bright (going up), the change is taken back and the direction turns around.

### 4.5 Light rules of lines

- **Fixed light (255 or 35):** every tagged sector gets this light.
- **Like the brightest neighbor (12, 80):** start with the value 0 and go through the tagged sectors. While the value is 0, replace it by the
  highest light of the sector's neighbors if that is above 0. Then the sector gets the value. Once it isn't 0, it stays for **all** later
  tagged sectors, whatever their own neighbors are. An original mistake that must be kept.
- **Like the darkest neighbor (104):** each tagged sector in turn gets its darkest light. A later sector already sees the new light of the
  earlier ones.
- **Slow strobe (17):** every tagged sector without an attached mover gets a strobe with a dark time of 35 tics that isn't in step,
  one draw each, and its sector special becomes 0.

None of these stops a light that is already changing.

## 5. Movement and doors

### 5.1 Moving a floor or ceiling

All movers move a floor or ceiling by this rule, once per tic. The result is *moved*, *blocked* or *arrived*. The
**squeeze check** (chapter 05, sector height changes) adapts all objects nearby to the new height, says whether one doesn't fit, and hurts
those that don't fit if crushing isn't 0 and the level clock is divisible by 4.

**Last step.** If one step at the mover's speed would go **beyond** the goal (not merely reach it), the height is set to the
goal, followed by a squeeze check. If something doesn't fit, the height returns to its value before this step and a second squeeze check follows. In both
cases the result is *arrived*.

**Normal step.** Otherwise the height changes by the speed and a squeeze check follows. If everything fits, the result is *moved*. If not:

| Plane | What happens | Result |
|---|---|---|
| floor going down | goes back to the old height, second squeeze check | blocked |
| floor going up, ceiling going down | if crushing is exactly 1, the new height stays. Otherwise back to the old height, second squeeze check | blocked |
| ceiling going up | the new height stays | moved |

The consequences are original behavior that must be kept:

- A mover that lands exactly on its goal has only *moved*. It arrives one tic later, with another squeeze check.
- If the goal lies on the wrong side, such as a "lowering" floor whose goal is above it, the plane jumps there in a single tic.
- A last step that is blocked counts as arrived although the plane is still short of the goal.
- Both squeeze checks can hurt, so an object can be hurt twice in one tic.

Doors never crush. Floors, ceilings and lifts pass their crushing value only where §6 to §8 say so.

### 5.2 Door types

| Number | Type | Speed |
|---|---|---|
| 0 | open, wait, close | 2 |
| 1 | close, wait, open | 2 |
| 2 | close and stay | 2 |
| 3 | open and stay | 2 |
| 4 | open after 5 minutes | 2 |
| 5 | fast, open, wait, close | 8 |
| 6 | fast, open and stay | 8 |
| 7 | fast, close and stay | 8 |

Direction: 1 opening, −1 closing, 0 waiting, 2 waiting for the 5 minutes to pass.

A tagged door starts in every tagged sector without an attached mover. Its wait is 150 tics. Its top height is the
lowest ceiling minus 4 units, for type 1 the sector's present ceiling. It starts closing for types 1, 2 and 7, otherwise opening.

| Type | Sound at the start |
|---|---|
| 1, 2 | `dorcls` |
| 7 | `bdcls` |
| 0, 3 | `doropn`, only if the top height differs from the present ceiling |
| 5, 6 | `bdopn`, only if the top height differs from the present ceiling |

Specials with a key (99 and 133 to 137) first check the user. Without a player nothing happens. The card or the skull of the right color is
enough. If the player has neither, the player gets the message "You need a blue key to activate this object" (or red, yellow), `oof` is played
without a position, and the switch doesn't work.

### 5.3 A door's turn

**Waiting (0).** The remaining wait drops by 1. If it is now exactly 0:

| Type | Effect |
|---|---|
| 0 | closes, sound `dorcls` |
| 5 | closes, sound `bdcls` |
| 1 | opens, sound `doropn` |
| others | nothing; the remaining wait goes on falling below 0 |

**First wait (2).** The same countdown. At 0, a type 4 door becomes type 0 and opens with `doropn`. Other types do nothing.

**Closing (−1).** The ceiling goes down toward the floor of the sector, at the height it has in this tic.

| Type | Arrived | Blocked |
|---|---|---|
| 0 | ends | opens again, sound `doropn` |
| 5 | ends, sound `bdcls` | opens again, sound `doropn` |
| 2 | ends | stays and tries again next tic |
| 7 | ends, sound `bdcls` | stays and tries again next tic |
| 1 | waits (0) with a remaining wait of 1050 | opens again, sound `doropn` |
| 3, 4, 6 | nothing: it stays closing and arrives again every tic | opens again, sound `doropn` |

**Opening (1).** The ceiling goes up toward the top height.

| Type | Arrived |
|---|---|
| 0, 5 | waits (0); the remaining wait is set to the wait |
| 1, 3, 6 | ends |
| 2, 4, 7 | nothing: it stays opening and arrives again every tic |

A door whose last step down is blocked therefore ends although it is still a little open. An original mistake that must be kept.

### 5.4 Direct doors

When a direct door is used:

1. For 26, 27, 28, 32, 33 and 34: if the user isn't a player, nothing more happens. If the player has neither the card nor the skull of the
   color, the player gets the message "You need a blue key to open this door" (or yellow, red), `oof` is played without a position, and nothing more happens.
2. A line without a back side is a fatal error.
3. If the sector behind the line has an attached mover and the special is **1, 26, 27, 28 or 117**: a door that is closing opens again. Otherwise
   a player makes it close at once, whether it is opening or waiting, and a monster does nothing. There is no
   sound, and nothing more happens.
4. Otherwise a new door starts, even if 31 to 34 or 118 find an attached mover; it becomes the attached one (§0.3). First the sound plays,
   `bdopn` for 117 and 118 and `doropn` for the others, always. The door opens with a wait of 150 and the top height of the lowest ceiling minus 4
   units. Specials 31 to 34 and 118 are set to 0.

**If the attached mover isn't a door** in step 3, the use changes a value of that mover as if it were the door's direction: raw −1 becomes 1, and
for a player any other value becomes −1; a monster changes only −1.

| Attached mover | Value |
|---|---|
| lift | wait. With −1, its next wait never ends in practice |
| ceiling | speed. With raw −1 it creeps the wrong way by 1/65536 unit per tic |
| floor | new special. It matters only for types that change the special on arrival |

An original mistake that must be kept.

### 5.5 Doors that start with the level

- **Sector special 10:** type 0, speed 2, waiting (0) with a remaining wait of 1050. Its top height and its wait are 0. After 30 seconds it closes. If
  it is blocked, it opens toward height 0, its top height. There its remaining wait starts at 0 and falls, so it stays for good.
- **Sector special 14:** type 4, speed 2, first wait (2) with a remaining wait of 10500, a wait of 150 and the top height of the
  lowest ceiling minus 4 units at the start of the level.

Both become the attached mover, and the sector special becomes 0.

## 6. Floors

### 6.1 A floor's turn

1. It moves toward its goal with its own crushing value (§5.1).
2. Every 8th tic it plays `stnmov`.
3. If it arrived, it ends. A floor of type 11 that goes up, or of type 6 that goes down, then gives its sector the new
   special and the new flat. Last, `pstop` plays.

If blocked, it just tries again in the next tic.

### 6.2 Floor types

A floor starts in every tagged sector without an attached mover. Direction is 1 for up and −1 for down. Crushing is 0 except for type 9.
There is no sound at the start. "Own" values are those at the start.

| Number | Type | Direction | Speed | Goal |
|---|---|---|---|---|
| 0 | lower to highest | −1 | 1 | highest floor |
| 1 | lower to lowest | −1 | 1 | lowest floor |
| 2 | fast, lower to highest | −1 | 4 | highest floor, plus 8 units if that isn't the own floor |
| 3 | raise to ceiling | 1 | 1 | lowest ceiling, but at most the own ceiling |
| 4 | raise to next floor | 1 | 1 | next floor |
| 5 | raise by shortest texture | 1 | 1 | own floor + shortest texture, see below |
| 6 | lower to lowest and change | −1 | 1 | lowest floor |
| 7 | raise by 24 | 1 | 1 | own floor + 24 units |
| 8 | raise by 24 and change | 1 | 1 | own floor + 24 units |
| 9 | raise to ceiling, crushing | 1 | 1 | as type 3, minus 8 units; crushing 1 |
| 10 | fast, raise to next floor | 1 | 4 | next floor |
| 11 | donut ring | 1 | 1/2 | §6.4 |
| 12 | raise by 512 | 1 | 1 | own floor + 512 units |

**Raise by 24 and change:** at the start the sector gets the floor flat and the sector special of the sector in front of the
line. The mover doesn't store them.

**Shortest texture:** the smallest height among the lower textures on both sides of all two-sided lines of the sector. A side without a lower texture has texture 0, which counts with the height of
the first texture in the game file. An original mistake that must be kept. If the sector has no two-sided line, the height is raw 2147483647 and the goal wraps
around: from a floor above 0 it is far below, and the floor jumps there in one tic.

**Lower to lowest and change:** the new flat starts as the sector's own, and the new special as 0. Then look for the sector to copy from:

1. Go through the two-sided lines of the moving sector. Look at the sector behind the line if the moving sector is in front of it, otherwise at
   the sector in front of it.
2. If that sector's floor equals the goal, store its flat and its sector special as the new ones and stop.
3. Otherwise go on to the next line. **But** the number of lines to go through (counted from the first, one-sided ones included) is now that of the sector just looked at, not that of
   the moving sector. Before the first two-sided line it is the moving sector's own number.

So the search may end too early or go on past the sector's last line. In that case it continues with the line list of the following sector in map order, then the next, as if
all lists were one. It stops after the last list of the map. An original mistake that must be kept.

### 6.3 Stairs

| Stairs | Speed | Step |
|---|---|---|
| slow | 1/4 | 8 units |
| fast | 4 | 16 units |

For each tagged sector without an attached mover:

1. It becomes the first step: a floor goes up, with its own floor plus one step as the goal. Its flat is the **stair flat**.
2. Go through the lines of the newest step. A line counts if it is two-sided, the newest step is **in front of** it, and the
   sector behind it has the stair flat.
3. For each line that counts, the goal height first grows by one step. If the sector behind has an attached mover, go on with the next line;
   the growth stays. Otherwise that sector becomes the next step with this goal, and step 2 starts again with it.
4. The staircase ends when no line gives a new step.

Two original mistakes must be kept: a busy sector makes the following steps higher, as in step 3. And the search for the next tagged sector goes on
from the number of the **last step**, not from the tagged sector. Tagged sectors between them can be skipped, and the search can return to lower numbers.

Every step is a floor of type **0** with direction 1 and crushing **10**. So it hurts what it squeezes, but goes back when blocked and tries again every
tic. Stairs start if at least one tagged sector had no attached mover.

### 6.4 Donut

For each tagged sector without an attached mover, which is the **hole**. From the first such sector on, the switch counts as started, even if no floor starts:

1. The **ring** is the neighbor across the first line in the hole's list. If that line gives no neighbor, the whole rule ends, also for the remaining
   tagged sectors.
2. Go through the lines of the ring to the first one whose **back** sector isn't the hole; a line without a back side counts too. It doesn't matter whether the line is flagged two-sided. The sector on
   its back is the **model**. It can be the ring itself. If no such line exists, nothing starts for this hole.
3. The ring gets a floor of type 11: direction 1, speed 1/2, goal the model's floor, new flat the model's, new special 0. It starts even if the
   ring already has an attached mover.
4. Then the hole gets a floor of type 0: direction −1, speed 1/2, the same goal.

If the line found in step 2 has no back side, use height 0 as the goal and flat number 22 as the new flat.

## 7. Ceilings

### 7.1 Ceiling types

A ceiling starts in every tagged sector without an attached mover, without a sound at the start. It stores the tag of its sector.

| Number | Type | Direction | Speed | Bottom height | Top height | Crushing |
|---|---|---|---|---|---|---|
| 0 | lower to floor | −1 | 1 | own floor | 0 | 0 |
| 1 | raise to highest | 1 | 1 | 0 | highest ceiling | 0 |
| 2 | lower to above floor | −1 | 1 | own floor + 8 units | 0 | **0** |
| 3 | crusher | −1 | 1 | own floor + 8 units | own ceiling | 1 |
| 4 | fast crusher | −1 | 2 | own floor + 8 units | own ceiling | 1 |
| 5 | silent crusher | −1 | 1 | own floor + 8 units | own ceiling | 1 |

Direction: 1 up, −1 down, 0 paused. Both heights stay as they were at the start.

### 7.2 A ceiling's turn

Paused ceilings do nothing. The others move, going up with crushing 0 and going down with their own crushing value. Then, every 8th tic, all
types except 5 play `stnmov`. Then:

| Type | Arrived at the top | Arrived at the bottom | Blocked on the way down |
|---|---|---|---|
| 0 | – | ends | nothing |
| 1 | ends | – | – |
| 2 | – | ends | speed becomes 1/8 |
| 3 | goes down | speed becomes 1, goes up | speed becomes 1/8 |
| 4 | goes down | goes up | nothing |
| 5 | `pstop`, goes down | `pstop`, speed becomes 1, goes up | speed becomes 1/8 |

A slowed crusher stays slow until it reaches the bottom, even if nothing is in its way anymore. A slowed ceiling of type 2 stays slow until it ends.

### 7.3 Pausing and the list of ceilings

- **Pause (57, 74):** every listed ceiling with the line's tag that isn't paused remembers its direction and gets direction 0. This applies to all types.
- **Resume:** the rules that start types 3, 4 and 5 first give every paused listed ceiling with the line's tag its remembered direction back, whatever its type.
  Then they start new ones. Resuming alone doesn't make a switch count as started.

Each new ceiling is entered in a list with **30** places, in the first free one, and leaves it when it ends. Paused ceilings keep their place. If the list is full, the ceiling
moves all the same but isn't listed: it can't be paused, resumed or ended. When it should end, it stays, arrives again every tic, and its sector keeps
the attached mover. An original mistake that must be kept.

## 8. Lifts

### 8.1 Lift types

A lift starts in every tagged sector without an attached mover. Crushing is always 0. It stores the tag of the line.

| Number | Type | Speed | Low | High | Wait | First phase | Sound |
|---|---|---|---|---|---|---|---|
| 0 | up and down forever | 1 | lowest floor | highest floor, but at least the own floor | 105 | one draw: even up, odd down | `pstart` |
| 1 | down, wait, up | 4 | lowest floor | own floor | 105 | down | `pstart` |
| 2 | raise by 24 or 32 and change | 1/2 | 0 | own floor + 24 or 32 units | 0 | up | `stnmov` |
| 3 | raise to next floor and change | 1/2 | 0 | next floor | 0 | up | `stnmov` |
| 4 | fast, down, wait, up | 8 | lowest floor | own floor | 105 | down | `pstart` |

Phase: 0 up, 1 down, 2 waiting, 3 paused. The count is 0 at first.

Types 2 and 3 give the sector the floor flat of the sector in front of the line at the start. Type 3 also sets the sector special to 0; type 2 keeps it.

### 8.2 A lift's turn

- **Up (0):** the floor goes up to the high height. Every 8th tic, types 2 and 3 play `stnmov`. If blocked: the count becomes the wait, the phase becomes down, sound
  `pstart`. If arrived: the count becomes the wait, the phase becomes waiting, sound `pstop`, and all types except 0 end.
- **Down (1):** the floor goes down to the low height. If arrived: the count becomes the wait, the phase becomes waiting, sound `pstop`. If blocked, it tries
  again in the next tic.
- **Waiting (2):** the count drops by 1. If it is now exactly 0, the phase becomes up if the sector's floor equals the low height, otherwise down, with sound `pstart`.
- **Paused (3):** nothing.

A lift of type 2 or 3 that is blocked goes toward height 0, its low value. There its count starts at 0 and falls below, so it waits forever in practice.

### 8.3 Pausing and the list of lifts

- **Pause (54, 89):** every lift with the line's tag that isn't paused remembers its phase and gets phase 3. This applies to all types.
- **Resume:** only the rule that starts type 0 (53, 87) does it. It first gives every paused lift with the line's tag its remembered phase back, whatever its
  type, and then starts new ones.

At most **30** lifts can exist at once, paused ones included. One more is a fatal error.

## 9. Teleport

It happens when an object crosses the line from its front to its back. From the back nothing happens. An object with the flag missile never teleports.

1. Go through the tagged sectors. In each, take the first object in order of creation that is a `teleport destination` (thing number 14) and whose center lies in the sector. The first one
   found is the only one tried. If there is none, nothing happens.
2. The object moves to its x and y by the teleport rule, which kills what stands there or fails (chapter 05). If it fails, nothing more happens.
3. Its z becomes its floor below. For a player's body, the player's eye height in the level becomes this z plus the eye height above the feet.
4. A `teleport fog` is created at the old x, y and z, and plays `telept`.
5. A second `teleport fog` is created 20 units from the destination along the destination's angle, at the object's new z, and plays `telept`.
6. A player's body gets a reaction time of 18.
7. The object gets the destination's angle, and its momentum becomes 0 on all axes.

The draws come in this order: those of the killed objects, one for the first fog, one for the second.

## 10. Switches

`../data/switches.json` lists pairs of textures. Shareware uses those with game 1, the registered game and Ultimate Doom 1 and 2, Doom II all. A missing texture is a fatal
error when the program starts.

**Changing the texture.** Only the front side of the line counts. A special that works once is set to 0 first. Then take the pairs in the order of the file, in each pair the "off" texture before the "on"
texture, and compare each one with the side's upper, middle and lower texture, in this order. At the first match:

1. `swtchn` plays (its position is below).
2. That wall part gets the other texture of the pair.
3. If the special can be repeated, the switch will return: see below.

Without a match there is no sound and no change. The exit switch was meant to have a sound of its own (`swtchx`), which is never heard.

**Returning.** There are 16 places for switches that return. If the same line already has one, nothing is added, although the texture has just changed. Otherwise the first free place stores the line,
the wall part, the texture it had, a time of 35 tics, and the sector in front of the line. If none is free, it is a fatal error.

At the end of each tic, go through the places in order. Each used one lowers its time by 1. At 0 the wall part gets the stored texture back, `swtchn` plays, and
the place is free. The tic of the use counts as the first of the 35.

**Positions of the sounds.** Both are original mistakes that must be kept.

- The sound on use comes from the middle of the sector stored in the **first** place, and counts as that sector's sound. If the first place is free, the sound has no position. The new switch isn't stored yet at this
  moment.
- The sound on return comes from a point near the center of the map's coordinates: y is 0, and x is raw the remaining time of the next place, or 0 for the last place. It moves with that time while it plays. So it is heard only near the point (0, 0).
  Each place is a sound source of its own (chapter 11).

## 11. Moving pictures

### 11.1 Animated textures and flats

`../data/animations.json` lists cycles by their first and last picture. When the program starts, a cycle is left out if its first picture doesn't exist (for a flat: if no
lump has this name). It consists of all textures or flats numbered from the first to the last, in the order of chapter 03. Fewer than 2, or a missing last picture, is
a fatal error.

At the end of each tic, every picture in a cycle is shown as another one of the same cycle. With *p* the number of the picture, *f* the number of the first one and *n* their count, the one shown is

*f* + the remainder of (level clock ÷ 8 + *p*) by *n*

The division cuts off. *p* is the full number, not its place in the cycle. This changes only the picture, never the texture number stored in the map. The choice stays until the
next tic of a level, also when a new level starts.

### 11.2 Scrolling walls

Every line with special 48 at the start of the level is remembered. At the end of each tic, the x offset of its **front** side grows by 1 unit, as long as the special is still 48. The wall moves to the left. More than 64
such lines are a fatal error.

## 12. Start of a level

After the map and its objects have been created (chapter 03):

1. **Level timer.** In deathmatch with a time limit above 0 (chapter 01), the level ends after that many minutes, 2100 tics each. At the end of each tic the remaining time
   drops by 1, and at exactly 0 the level ends as by a normal exit. Otherwise there is no timer.
2. **Sectors** in map order get their movers from §3.1. Specials 1, 2, 3 and 4 make one draw each, the others none.
3. **Lines** with special 48 are remembered.
4. The lists of ceilings and lifts and the places of returning switches are emptied.

## 13. Easy to get wrong

1. A mover that lands exactly on its goal needs one more tic to arrive.
2. Crossing uses up a line even if nothing happened; a switch is used up only if something started.
3. "Lower to above floor" (44, 72) slows down when blocked but never hurts.
4. Reopening or closing a direct door that already moves makes no sound. A fast door that is blocked reopens with the sound of a normal door.
5. A fast door plays its closing sound twice: when it starts to close and when it has closed.
6. With a radiation suit, specials 4 and 16 make a draw in every tic, not only in those with damage.
7. Special 17 of a **line** also removes a damage or secret special from the sector.
8. The donut's ring rises first in the order of creation, then the hole sinks.

## 14. Verification

- The number of draws in step 2 of §12 equals the number of sectors with special 1, 2, 3 or 4.
- A strobe in step changes for the first time in the first tic, then after 15 or 35 tics, then after 5. A fire flicker makes one draw every 4 tics.
- A door that opens by 64 units at speed 2 moves for 32 tics, arrives in the 33rd, and starts to close 150 tics later.
- A lift of type 1 waits 105 tics at the bottom. A blocked crusher of type 3 goes on at raw 8192 per tic, and a slow stair at raw 16384.
- Stairs: give two sectors the same tag. If the last step of the first staircase has a higher number than the second tagged sector, only the first staircase is built.
- Put an object under a door just before it closes completely: the door ends and stays slightly open.
- Use a repeatable switch twice within 35 tics: its texture returns only once, at the time set by the first use.
