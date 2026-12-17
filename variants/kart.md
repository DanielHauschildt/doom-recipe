# Variant: Kart racing (race the monsters through the level)

**Builds on:** `variants/views.md`

Every level becomes a race course from its start to its exit. You drive against seven monsters for three laps, grab power packs,
fire seeker rockets and plasma, drop slicks of gore, drift through corners, and must finish in the first three to go on.

Everything of the variant Views applies too. Where this variant differs from chapters 01–16 or from Views, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option). A § without a chapter means a section of
this variant.

**The game state is changed.** Draws, objects, recordings and the flow of the game all differ from chapters 01–16.

**The view is always 1** (Views §3), third person. The view key does nothing and `-view` is ignored. There is no aiming mark.

## 1. Words

| Term | Meaning |
|---|---|
| racer | a player's body, or a rival (§5). Racers are numbered in **racer order**: players 0 to 3 in the game, then rivals in the order of §5 |
| *f*, *g* | a racer's speed forward along its angle, and sideways to the left, both fixed-point. *f* = x momentum ⊗ cos *a* + y momentum ⊗ sin *a*, *g* = y momentum ⊗ cos *a* − x momentum ⊗ sin *a*, with *a* the body's angle and the table entries of chapter 00 §2. **Setting** *f* and *g* makes x momentum = *f* ⊗ cos *a* − *g* ⊗ sin *a* and y momentum = *f* ⊗ sin *a* + *g* ⊗ cos *a* |
| on the ground | the body's z is at most its floor below |
| race clock | the level clock − 105. The race starts when it is 0 |
| burst, shield, spin, roll, stall | counters of a racer in tics, 0 when not running. Each goes down by 1 in the racer's tic (§3.3 step 9). They, the held power, the drift and its charge are 0 or none at every level start |
| course square, distance | §2.2 |

## 2. The course

### 2.1 At the start of a level

The map is loaded and its things are placed as in chapter 04 §5, with these differences:

- Starts of players are only remembered; no body is created at them. The start of player 0 must exist, else it is the fatal error
  of chapter 04 §5.1. Deathmatch starts are remembered and never used, also in deathmatch, and no fatal error is made for missing ones.
- Types with the flag counts as kill, lost souls, the Icon of Sin, cube spitters and cube targets are not placed.
- A thing whose type has the flag pickup is placed as a **power pack** instead (§6.1): a `backpack` (type 71) at its place, with
  the thing's entry as its map entry.
- Everything else, such as barrels, decorations and teleport destinations, is placed as usual.

Then, after step 3 of chapter 04 §5.1, in this order:

1. **The doors open.** Each sector on the back of a line with special 1, 26, 27, 28, 31, 32, 33, 34, 117 or 118, and each sector
   tagged by a line with special 2, 4, 29, 46, 61, 63, 86, 90, 99, 103, 105, 106, 108, 109, 111, 112, 114, 115 or 133 to 137, gets
   the lowest ceiling of its neighbors (chapter 08 §0.2) − 4 units as its ceiling, if that is higher than its ceiling now. No sound,
   no mover. Then these lines, and the lines with special 3, 16, 42, 50, 75, 76, 107, 110, 113 or 116, get special 0. Sectors with
   special 10 or 14 get special 0.
2. **The course is built** (§2.2). Then lines with special 11, 51, 52 or 124 get special 0, and sectors with special 11 too. No
   line or sector ends the level in this variant.
3. **The grid is filled** (§2.4): first the players' bodies in number order, then the rivals.

### 2.2 Squares, moves and distances

The map is divided into **squares** of 32 × 32 units with corners at multiples of 32, over the range from the lowest to the highest
x and y of the map's vertices. A square is named by its row (y ÷ 32, rounded down) and column (x ÷ 32, rounded down). Its
center is at the middle. All of §2 is worked out once, after the doors opened, without rounding, and changes no result of chapter 05 §0.2.

A square is **open** if its center is inside the level and the sector at its center has a ceiling at least 56 units above its floor.
*Inside*: go east from the center, moved half a unit north, to the first line met; if two are equally near, the lower number. The center is inside if that line has
a side facing the center. Lines that run exactly east to west don't count. No line means outside.

A **move** goes from an open square to one of its 8 neighbors that is open. It is allowed unless the straight way between the two
centers crosses a line that

- has no back side, or has flag 1 (blocks everything) or flag 2 (blocks monsters), or
- has an opening of less than 56 units, or
- has, on the side of the destination, a floor more than 24 units above the floor on the side of the start.

A way crosses a line as in chapter 05 §1.1 when its ends are on different sides of the line and the line's ends are on different
sides of the way. Also the destination's floor may not be more than 24 units above the start's. A diagonal move is allowed only
if both orthogonal moves that make the same corner are allowed. Going down is always allowed, from any height.

**Cost** of a move: 32 for orthogonal, 45 for diagonal, times 2 if the destination's sector is *slow* and times 3 if it is
*spinning* (§3.2); both apply as times 3.

**Start square:** the open square whose center is nearest to the start of player 0 (chapter 00 distance), ties to the lower row, then the
lower column.

**Goal squares:** the open squares whose center is at most 64 units from a line with special 11 or 52 (nearest point of the line,
exact distance), and the open squares in sectors with special 11. If none of them can be reached from the start square by moves,
take the same for specials 51 and 124. If still none can be reached, or if the distance of the start square (below) would be less
than 2048 units, the goal is a single square: the one that can be reached from the start square at the highest total cost, ties
to the lower row, then the lower column.

**Distance** of a square: the lowest total cost of moves from it to any goal square, in units. Squares with a distance are **course squares**. Its **next square** is the neighbor reached by an allowed move that gives the lowest cost of the move
plus the neighbor's distance; ties in the order east, north-east, north, north-west, west, south-west, south, south-east. Goal squares
have none.

*D* is the distance of the start square. A course with *D* below 256 units is undefined.

### 2.3 Laps

The race has 3 laps if *D* is at least 8192 units, otherwise 24576 ÷ *D*, rounded up, at most 9.

A lap ends when the center of a racer's body lies in a goal square (§4.1 step 1). The racer is then **warped** to the grid (§2.4). It
keeps *f*, gets *g* = 0 and the grid angle, and its z momentum and z stay relative to its floor (z becomes its new floor below plus
the height it had above its old one). A teleport fog is created at the old place and then at the new one, at the
body's z, and each plays `telept`. The racer's last course square becomes the start square.

**Progress** of a racer: laps done × *D* + *D* − distance of its last course square: the course square that its center was last
in. At the start that is the start square.

### 2.4 The grid

The **grid angle** is the angle from the center of the start square to the center of the square reached by following next squares
4 times (fewer if a goal comes first).

There are 12 **slots**. Slot *s* is at the start of player 0, moved back (against the grid angle) by 72 × (*s* ÷ 2, cut) units,
and 24 units to the left of the grid angle for even *s*, to the right for odd *s*. At the start of a level, racers take slots in
this order: rival 1 slot 0, rival 2 slot 1 and so on, then the players in number order in the slots after the last rival. A racer whose slot fails
(below) tries the point 32 units farther back, up to 8 times; after that it is put at the slot anyway. When warped after a lap it
takes the first slot in order that doesn't fail, or slot 0 if all fail.

A point **fails** if it isn't in an open square, or if the position check of chapter 05 for the racer's body there is
blocked or its found ceiling − found floor is less than 56 units. The check is made with radius 16 and the racer's flags. Racers that overlap at the start of a move don't block each other.

A player's body is created at the slot by chapter 04 §7.1, with the grid angle. A rival is created at the slot on the floor, with
the grid angle (one draw each). Moving a racer to a slot works as chapter 05 §5 step 3.

## 3. Driving

### 3.1 Controls

The command keeps its format. For a racer it means:

| Part | Meaning |
|---|---|
| forward above 0 | throttle |
| forward below 0 | brake, and reverse when stopped |
| turn | steering, positive is left. Its size counts, up to 640 |
| sideways, weapon bits | nothing |
| fire (1) | use the held power (§6), when pressed and not pressed in the racer's previous command |
| use (2) | drift (§3.3). It also still uses lines (chapter 04 §9.2 step 9) |

Racers have no weapons. The weapon pictures stay in state 0, chapter 07 §1 and §2 don't happen, and fire never shoots.

### 3.2 Floors

Where the body's center is, on the ground:

- **slow**: the sector's floor flat name begins with `nukage`, `fwater`, `swater`, `lava`, `blood` or `slime` (in any case), or the sector has
  special 4, 5, 7, 11 or 16.
- **spinning**: the sector has special 4, 11 or 16. Entering such a floor (the racer wasn't on one in its previous tic) starts a spin
  (§3.4). Being on it costs nothing more.

No floor deals damage, and sector specials do nothing else, except 9 (a secret).

### 3.3 A racer's tic

This replaces step 4 of chapter 04 §9.2 (reaction time and walking) for players, and is a rival's whole tic (§5). Until the race
starts, only step 1 happens.

1. **Before the start.** If the race clock is below 0: count the tics in a row with throttle, else make the count 0. At race
   clock 0, a player with a count of 1 to 15 gets a burst of 35. A count of 36 or more gives a stall of 18: throttle counts as neither.
   The angle doesn't change.
2. **Top speed** *T* and **acceleration** *A*. *T* is 18 units for players, and §5 for rivals. On a slow floor *T* is half of
   that. During a burst *T* is 26 units on any floor. *A* is 3/8 unit for mass 100 or less, 5/16 unit for mass up to 400, 1/4 unit
   above, and 1 unit during a burst. Mass is that of the body's type.
3. **Spin.** If spin isn't 0: the angle turns 22.5° counter-clockwise; on the ground *f* and *g* are both multiplied by 7/8, cut toward
   zero; then go to step 9. When spin reaches 0 in step 9, the angle becomes the one it had when the spin began.
4. **Drift.** *f* is worked out with the angle as it is now. A drift starts when use is pressed, the racer is on the ground, *f*
   is at least 10 units and the turn isn't 0; its direction *d* is +1 for a positive turn, −1 for a negative one. The drift ends
   when use is released or *f* is below 6 units. Released, a charge of 80 or more gives a burst of 40, a charge of 35 or more a
   burst of 18. When a drift ends, also by a spin, the charge becomes 0. While a drift goes on, its **charge** goes up by 1 if
   the racer is on the ground.
5. **Steering.** *q* is the size of *f* in 1/8192 units, at most 64, and half of that in the air. The steer is the turn, limited
   to −640 to 640. While drifting it is *d* × (480 + *k*) instead, where *k* is turn × *d* limited to −320 to 480. The angle
   changes by steer × 1024 × *q* (raw, with wraparound).
6. **Speed**, only on the ground. Work out *f* and *g* with the new angle.
   - Throttle, unless stalled: if *f* is below *T*, it goes up by *A*, but not above *T*. If it is above *T*, it goes down by 1/8 unit, by 1/2
     unit on a slow floor, but not below *T*.
   - Brake: if *f* is above 0, it goes down by 1 unit, but not below 0. Otherwise it goes down by 1/4 unit, but not below −6 units.
   - Neither: *f* moves toward 0 by 1/8 unit, without passing it.
   - **Grip:** *g* is divided by 4, cut toward zero, or multiplied by 3/4, cut toward zero, while drifting.

   Then set *f* and *g*.
7. **In the air:** momentum doesn't change. The **air count** goes up by 1. On the ground: if it is 18 or more and throttle is
   pressed, a burst of 18 follows (a landing). The air count becomes 0.
8. **Power.** Fire uses the held power (§6.3).
9. **Counters.** Burst, shield, spin, roll, stall and the volley (§6.3) go down by 1 if they aren't 0. A new burst sets its counter to the
   larger of the old value and the new one.

**Movement** is chapter 04 §4.1 with these changes for racers:

- A blocked step of a racer that isn't a player slides (chapter 05 §6) like a player's.
- **Bump.** If a step is blocked by another racer (the first one the position check touched), there is no slide. With *m* the mover's
  mass and *n* the other's, worked out without overflow and cut toward zero, the other's x and y momentum each get the mover's × *m* ÷ (*m* + *n*)
  added, and the mover's own become × *n* ÷ (*m* + *n*). A shielded racer counts with mass 2000. If the larger size of the mover's x and y momentum
  was 8 units or more, the other plays `punch`.
- **Slowing down** is only the row "both between −1/16 and +1/16 unit": x and y momentum become 0 if the command has forward 0.
  Nothing else slows a racer; its states don't change there.
- **A jump.** After the sideways movement: if the racer was on the ground at the start of its turn, *f* is at least 10 units, and
  its z is now more than 24 units above its floor below, its z momentum becomes 4 units.

A racer that teleports (chapter 08 §9) gets no reaction time and, instead of momentum 0, keeps *f* along the new angle with *g* 0.
Racers never use lines 125 and 126.

### 3.4 Spins and damage

Racers can't be hurt and never die. For a racer as victim, the rule of damage (chapter 07 §6) does only its step 1 and then starts
a **spin**: unless the racer is spinning, shielded or finished, its spin becomes 35, its drift ends with charge 0, its burst becomes 0,
and it plays the pain sound of its type. A missile that hits it directly also gives it a z momentum of 6 units. The draws that
lead up to the rule (the amount, a blast's sight check) stay. This also holds for crushers, blasts, teleports onto a racer, and
for the spinning floors and slicks.

## 4. The race

### 4.1 Each tic

The tic of chapter 04 §1.1 gets two steps:

- **After step 1:** each rival takes its tic (§5), in racer order.
- **After step 2:** for each racer in racer order:
  1. Its last course square is updated. If it is in a goal square, its lap ends (§2.3). The last lap **finishes** it instead: it isn't
     warped, and it gets its finishing place and time.
  2. **Slicks** (§6.3): if the racer is on the ground and a slick's x and y distances are both less than 36 units, the slick is removed
     and plays `slop`, and the racer spins. Its own slick counts only after 35 tics. Slicks in order of creation, at most one per tic.
  3. **Rescue.** A racer is warped to the center of its last course square, facing its next square, with all momentum 0, if
     - its center has been outside course squares for 105 tics in a row, or
     - it is a player who has held use with *f* below 1 unit for 35 tics in a row, or
     - it is a rival whose *f* has been below 1 unit for 105 tics in a row after the start.
     If that point fails (§2.4), the next squares are tried in order, up to 8. If all fail, nothing happens. Fog and `telept` as in §2.3.
  4. **Wrong way**, players only: if the angle between the body's angle and the direction from its last course square to that
     square's next one is more than 120°, and *f* is above 2 units, the count goes up by 1, else it becomes 0. At 175 the racer
     is rescued as in step 3.

  Then the **positions**: finished racers in the order of finishing, then the others by progress, higher first. Equal progress keeps
  the order of the previous tic, at first the grid order.

### 4.2 The end

The **race is over** when every player in the game has finished, or 1050 tics after the first racer finished. Those not finished
keep the position they have then. 140 tics after the race is over, the level is completed by a normal exit.

A **finished racer** loses the flags solid, shootable and picks up items, and its held power. It drives on as a rival would (§5),
without powers, also a player, whose command is replaced; it is still warped at the goal.

**Winning.** In a game that isn't a network game, the player **qualifies** with position 1, 2 or 3. Then the next map follows
by chapter 01 §6.3 (normal exit). Otherwise the next map is the same map again: a retry. In Doom 1, completing map 8 ends the
episode only if the player qualified. In a network game the next map always follows.

The race starts fresh on every level: each player gets the starting values (chapter 04 §7.4) at each level start.

## 5. Rivals

Rivals are the monsters of this race. Their number is set by the new option `-rivals <n>`, the first character as a digit, above 7
counts as 7, not a digit as 0. Without it: 7, or in a network game 8 − the number of players. With `-nomonsters` there are none: a
time trial. They are created in this order, as many as needed:

| Rival | Type | Name (the font draws it in capitals) |
|---|---|---|
| 1 | imp | `imp` |
| 2 | demon | `demon` |
| 3 | baron | `baron` |
| 4 | shotgun guy | `sergeant` |
| 5 | spectre | `spectre` |
| 6 | zombieman | `zombieman` |
| 7 | lost soul | `lost soul` |

A rival has radius 16 and height 56 whatever its type, health 100, and the flags solid, shootable, picks up items and crosses
ledges, plus shadowed for the spectre. It isn't a monster of chapter 06: it never sees, hears, chases or attacks, and doesn't count
as kill. A racer body never animates by chapter 04 §4 steps 3 and 4: a player's body stays in state 149, a rival in its first
state, and no action runs. Players' bodies get radius 16 and height 56 too.

**Top speed** of rivals: 14, 15, 16, 17 or 18 units for skill 0 to 4, plus 2 with `-fast`. **Rubber band:** with *L* the rival's
progress minus the highest progress of a player who hasn't finished, the top speed changes by −2 if *L* is more than 2048 units,
−1 if more than 1024, +1 if less than −1024, +2 if less than −2048. Without such a player it doesn't change.

**A rival's tic.** It makes a command and then takes §3.3 with it, also steps 4 to 9, as a player would.

1. **Target:** the center of the square reached from its last course square by following next squares 4 times, fewer if a goal
   comes first. δ is the signed angle from the body's angle to the direction to the target.
2. **Turn:** δ ÷ 65536, cut toward zero, limited to −640 to 640.
3. **Forward:** −50 if δ is more than 60° away from 0 and *f* is above 10 units; else 50.
4. **Use:** pressed while not drifting if the size of δ is at least 25° and *f* is at least 12 units. While drifting it stays
   pressed until the size of δ is below 8°, or δ has the sign opposite to the drift direction.
5. **Stuck:** after 35 tics in a row with *f* below 2 units after the start, it backs up for 24 tics: forward −50 and turn −640 if
   δ is positive, else 640. Then the count starts again.
6. **Fire** (§6), once the roll is over: seeker and warp at once; plasma when a racer that hasn't finished is ahead with at most
   1024 units more progress; slick when such a racer is behind with at most 768 units less progress; burst when the size of δ is
   below 10°; shield when a seeker whose second target is this rival is within 384 units. Any power is fired once it was held for 350 tics.

## 6. Power packs

### 6.1 The pack

A power pack is a `backpack` with its usual look. When a racer touches it (chapter 07 §5.1), steps 1 and 2 apply. Then, instead of steps 3 to 8:

- If the racer holds a power or its roll isn't 0, the pack is refused.
- Otherwise one draw *r* chooses a power by the table below, for the racer's position. The roll becomes 35: the power can't be used
  before it is 0. For a player: pickup flash +6, and if it is the local player, `itemup` at full volume.
- The pack isn't removed. It **rests**: it loses the flag pickup, isn't drawn, and its reaction time becomes 350. In its turn, after
  step 3 of chapter 04 §4, the reaction time of a resting pack goes down by 1; at 0 it gets the flag pickup again, an item fog is
  created at its place on the floor and plays `itmbk`.

Packs never join the list of items to come back.

### 6.2 The draw

*G* is (position − 1) × 4 ÷ number of racers, cut. Go down the column of *G*, adding up the numbers; the first power at which the sum is
above *r* is the one.

| Power | Icon | *G* 0 | *G* 1 | *G* 2 | *G* 3 |
|---|---|---|---|---|---|
| seeker | `rocka0` | 0 | 64 | 80 | 64 |
| plasma | `cella0` | 96 | 64 | 48 | 32 |
| slick | `pol5a0` | 128 | 64 | 32 | 0 |
| burst | `pstra0` | 32 | 48 | 64 | 80 |
| shield | `pinva0` | 0 | 16 | 16 | 32 |
| warp | `tfoga0` | 0 | 0 | 16 | 48 |

### 6.3 Using a power

The power is used up when fired. A **shot** of a racer is created at the body's x and y, 24 units above its z; its target is the
body, its angle the body's angle, its x and y momentum its speed along that angle, its z momentum 0. It plays the see-sound of its
type, then the launch check of chapter 04 §6.2 follows. There is no aiming.

| Power | Effect |
|---|---|
| **seeker** | a shot of type `rocket`, at speed 24 units. Its second target is the racer one position ahead that hasn't finished, or none. Its reaction time is 175 |
| **plasma** | a volley: the volley counter becomes 9. A shot of type `plasma shot` now, and when the counter is 5 and 1 after step 9 of §3.3, if the racer isn't spinning |
| **slick** | a `pool of blood and flesh`, created 40 units behind the body (angle + 180°) on the floor, with the flag dropped, the racer as target and reaction time 1050 |
| **burst** | a burst of 52 |
| **shield** | shield 175 |
| **warp** | from the last course square, follow next squares until the costs add up to 1024 or more, stopping before a goal. The racer is moved there as in a rescue (§4.1 step 3), but keeps *f*, facing the next square, with *g* 0 |

**A seeker in flight**, at the start of each of its turns while it has the flag missile:

1. Its reaction time goes down by 1. At 0 it explodes (chapter 04 §6.1) and the turn goes on as usual.
2. If it has a second target that is a racer that hasn't finished: let *b* be the angle from the seeker to it. The seeker's angle
   turns toward *b* by at most 5.625° (`0x04000000`), or becomes *b* if it is nearer. Its z momentum becomes the target's z + 24
   units − its own z, limited to −4 to 4 units.
3. Its x and y momentum become 24 units along its angle.

A seeker explodes with the blast of the rocket. Every racer it reaches spins.

**A slick** loses 1 from its reaction time after step 3 of each turn, and is removed at 0. Only slicks have the flag dropped among
pools of blood and flesh.

## 7. Look and sound

**Racer pictures** are for the eye only. A racer shows its first state's picture when the size of *f* is below 1 unit; moving, the
states of the loop that begins at its see-state, each for 2 tics of the level clock; while spinning its pain state's picture; for 8
tics after firing, the picture of its missile state, or its melee state if it has none. A shielded racer is drawn through light
table 32. A drifting racer shows, at its rear, the picture `puffa0` from a charge of 35 and `bal1a0` from 80, drawn every 4 tics, without
objects.

**The camera** looks along the body's angle, except during a spin, where it keeps the angle from before the spin.

**The panel.** The status bar is replaced by a band in rows 168 to 199 (of 320 × 200), filled with the pattern of the view border
(chapter 09). In it, in the font of chapter 10:

| Where | What |
|---|---|
| x 8, y 171 | the position with `sttnum` digits, then `ST`, `ND`, `RD` or `TH` to the right of it, and below that `/` and the number of racers |
| x 64, y 172 | `LAP 2/3`, or `FINISHED` |
| x 64, y 181 | `TIME` and the race clock |
| x 64, y 190 | `BEST` and the best lap so far, or nothing |
| box x 272 to 303, y 168 to 199 | the icon of the held power, centered. While rolling, the icons in table order, changing every 3 tics |
| right edge at x 268, y 181 | the power's name in capitals, also while the shield, burst or volley lasts |

Times are minutes, `:`, two digits of seconds, `.`, two digits of hundredths: tics × 100 ÷ 35 cut. Before the start the clock shows `0:00.00`.

**In the level**, centered, in the font of chapter 10 four times enlarged, or the `sttnum` digits four times enlarged:

| When | Text |
|---|---|
| race clock −105 to −71, −70 to −36, −35 to −1 | `3`, `2`, `1`, each with `stnmov` when it appears |
| race clock 0 to 34 | `GO`, with `getpow` |
| 70 tics after a lap ends | `LAP 2`, or `FINAL LAP` |
| 105 tics after finishing | `FINISH` and the position |
| while the wrong-way count is 35 or more, in every tic where the level clock modulo 16 is below 10 | `WRONG WAY` |

**Sounds.** The local player's body plays `sawidl` when the level clock is divisible by 8 and the size of *f* is 4 units or more. Every
other sound comes from the rules above and from chapters 01–16.

Messages from items, keys and weapons don't occur. The face, ammo, health and armor aren't shown.

## 8. The results page

It replaces the intermission (chapter 10 §5) and keeps its background, its music, its "finished" titles, and its handling of fire and
use. Below the titles, a row for each racer in final position order, starting at y 40, 16 apart:

| x | What |
|---|---|
| right edge 36 | the position, in `winum` digits |
| 48 | the name: `PLAYER 1` to `PLAYER 4` or the rival's name, with `>` before the local player's |
| right edge 220 | the best lap |
| right edge 300 | the total time, or `DNF` if not finished |

Above the rows at y 28, `BEST LAP` ends at x 220 and `TIME` at x 300. At y 184, centered, `QUALIFIED` or `TRY AGAIN` in a game that isn't a network game. When the
page appears, `barexp` plays. From its 35th tic on, a player who hurries ends it with `sgcock`, and chapter 01 §6.4 goes on.

## 9. Recordings, network games and saved games

**Recordings** have version byte 120 and a header of 14 bytes: the 13 of chapter 12 §1.1, then the number of rivals. Commands keep
their format. A value above 7 in byte 13 counts as 7. Playing a recording whose version byte isn't 120 with `-playdemo` or `-timedemo`
is the fatal error of chapter 12 §1.4, which names 120 as expected. In the title loop such a recording, also `DEMO1` to `DEMO4` of
the game file, is skipped: its step ends at once, and the next step follows at the start of the next tic.

**Network games** are races of all players, with the rivals added; cooperative and deathmatch play alike, frags and the time limit
don't occur. The setup packet (chapter 01 §10.6) holds the version 120. All computers must be given the same `-rivals`; otherwise it
is undefined.

**Saved games** don't exist. Asking to save in a level shows the note `note save without game`, and no command for saving is made.
Loading always ends as in chapter 12 §6.1 step 2.
