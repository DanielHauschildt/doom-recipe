# 06 — Monsters

How monsters notice, chase, attack, hurt and die. This chapter states rules: what happens, in
which order, with which numbers. How you structure the code is up to you; the order of effects
is not, because it decides which random number each effect gets.

Types and their values are in `../data/mobjinfo.json`, animation states in `../data/states.json`.
A state can name an *action*. The action runs when an object **enters** the state (chapter 04).
§12 lists every monster action name and the rule that it stands for.

## 0. Words and numbers used here

### 0.1 Numbers

- A **unit** is one map unit, stored as 65536 (chapter 02). Positions, distances, speeds of
  missiles and momentum are fixed-point. A monster's `speed` is a plain integer.
- Arithmetic is 32-bit and wraps. Angles are unsigned 32-bit; 45° is `0x20000000`.
- Division cuts off toward zero.
- A distance or speed **along an angle** always means: drop the lowest 19 bits of the angle to get the table
  index. x is the distance times the cosine entry and y the distance times the sine entry, each with the
  fixed-point multiplication of chapter 02. This also holds for momentum.
- **Distance** always means the approximate distance of chapter 02 §6 between two positions,
  x and y only.
- **Melee reach** is 64 units. **Gun range** is 2048 units.

### 0.2 Directions

A monster walks in one of eight directions, kept in its `movedir`: 0 east, 1 north-east, 2 north,
3 north-west, 4 west, 5 south-west, 6 south, 7 south-east. 8 means "none". The facing angle of
direction *d* is *d* × 45°. The opposite of none is none.

One step moves the monster by its `speed` times the direction's step. Along an axis the step is
65536. On a diagonal it is **47000** on both axes, a little more than the true 46341.

### 0.3 What a monster remembers

`target` (whom it is after), `tracer` (a second object, used by two monsters), `threshold` (how long
it refuses to change target), `reactiontime` (delay before it may shoot), `movecount` (steps left
before it picks a new direction), `movedir`, and `lastlook` (the player slot it checks next).

When any object is created, `reactiontime` is taken from its type, except on nightmare skill, where
it is 0. `lastlook` is one draw, modulo 4.

A player has a health value in the player record and another in the body (chapter 07). Looking for players
(§2.1) and the last-boss rule (§7.1) use the record. Everywhere else in this chapter, health is the object's
own value, also for a player's death cry.

### 0.4 Draws made by shared rules

A **draw** is the next value of the gameplay random sequence, 0 to 255 (chapter 02 §9). Count every
one. Draws happen in the order in which this chapter mentions them.

| Shared rule | Draws |
|---|---|
| Creating any object, even a puff or smoke | 1, for `lastlook` |
| Launching a monster missile (chapter 04) | 1 for the object; then 2 if the victim is shadowed; then 1 for its first duration; then whatever its first move triggers (impact roll, damage, crossed lines); then 1 more if that move was blocked and it explodes |
| Bullet puff | 2 for height, 1 for the object, 1 for duration |
| Blood | 2 for height, 1 for the object, 1 for duration |
| Firing a bullet (chapter 05) | the puff or blood if it hits something, then the damage rules of chapter 07 |
| Aiming, checking sight, distance, angle to a point | none |
| Moving | none by itself; things touched and lines crossed may draw |
| Dealing damage | chapter 07 §6 |
| Blast damage | none by itself; one damage event per victim |

### 0.5 Spread

**Spread *n*** means: make two draws, *first* and *second*, in that order, and take
(*first* − *second*) × 2ⁿ. The result may be negative. Add it to an angle with wraparound.

### 0.6 Shorthand for damage

"**Roll *s* × *k***" means: make one draw, take it modulo *s*, add 1, multiply by *k*.
Roll 8 × 3 therefore gives 3, 6, … 24.

## 1. Hearing a shot

Every weapon a player fires wakes monsters, also the fist and the chainsaw. This happens after the
weapon has entered its attack state (chapter 07).

The noise starts in the shooter's sector and spreads from sector to sector:

- It passes through every line flagged two-sided (4) whose opening is higher than zero at this moment
  (opening: chapter 05). A closed door stops it.
- A line flagged as sound-blocking (64) lets it through only if the noise has not passed such a line
  before. After one of them, the next one stops it.
- Each sector it reaches remembers the shooter as its sound target, and whether the noise arrived
  with zero or one blocking line behind it. It stores that as 1 or 2 in `soundtraversed`.
- If a sector was already reached by this same shot with an equal or smaller value, the noise does
  not spread from it again. If the new value is smaller, it is stored and the noise spreads again.

Each shot raises the global visit counter `validcount` by one, and every sector reached gets that
value as its own `validcount`. Sector lines are visited in their stored order, following each
neighbor to its end before taking the next line. A sector's sound target stays until the level ends.

## 2. Waking up

While idle, a monster repeats the following check. It first sets its `threshold` to 0.

1. If its sector remembers a sound target and that object has the flag `MF_SHOOTABLE`, it becomes the monster's target.
   An ordinary monster wakes. An ambush monster wakes only if it can see the target. If it can't, it
   keeps the target anyway and goes on to step 2.
2. It looks for a player in front of it (§2.1). If it finds one, it wakes.
3. Otherwise it stays idle.

On waking it plays its see-sound, if its type has one, and then enters its see-state:

- For the three zombie see-sounds (`sfx_posit1` to `sfx_posit3`), one draw modulo 3 picks one of them.
- For the two imp see-sounds (`sfx_bgsit1`, `sfx_bgsit2`), one draw modulo 2 picks one.
- Other types make no draw.
- The spider mastermind and the cyberdemon are heard at full volume everywhere. All other sounds come
  from the monster.

### 2.1 Looking for a player

The monster checks player slots one at a time, starting with its `lastlook` and counting up, with 3
followed by 0. The **last slot** is the one just before the starting slot.

For each slot:

1. A slot without a player is skipped and counts for nothing.
2. The search ends without a result if the slot is the last slot, or if two slots with players were
   already examined in this search. The last slot itself is never examined.
3. The slot now counts as examined. It fails if the player has no health left, or if the monster
   can't see the player.
4. If the monster looks only ahead, it also fails when the player is behind it, unless the distance
   is 64 units or less. Behind means: angle to the player minus own angle, taken as unsigned, is
   strictly between 90° and 270°.
5. A player who passes becomes the target and the search succeeds.

`lastlook` follows the search and keeps the slot on which the search ended, with or without success.
In single player one search can examine the same player twice. A search makes no draws.

## 3. Reach and willingness to shoot

### 3.1 Within melee reach

A victim is within melee reach if the distance is **less than** 44 units plus the radius listed for
the victim's type, and the monster can see it. Check the distance first. Height plays no role, so a
monster can bite someone far above it. Use the type's radius, not the object's current one.
(Version 1.2 differs, chapter 16 §16.5.3.)

### 3.2 Deciding to shoot

Check in this order:

1. If the monster can't see its target: no.
2. If it was just hurt (flag `MF_JUSTHIT`): clear the flag and say yes.
3. If its `reactiontime` is not 0: no.
4. Work out a reluctance, in whole units: the distance minus 64 units, and minus another 128 units if
   its type has no melee state. Round down to whole units. It can be negative.
5. Apply the special cases, in this order:
   - Arch-vile: no, if the reluctance is above 896.
   - Revenant: no, if it is below 196. Otherwise halve it.
   - Cyberdemon, spider mastermind and lost soul: halve it.
6. Cap the reluctance at 200. For the cyberdemon cap it at 160.
7. Make one draw. If it is less than the reluctance: no. Otherwise yes.

Halving rounds down, also for negative values. Only step 7 makes a draw.

## 4. Walking

### 4.1 Taking a step

With direction "none" the step fails. A direction above 8 is a fatal error. Otherwise the monster
tries to move one step (§0.2) under the movement rules of chapter 05.

**If the move works:** it is no longer marked as adjusting its height (`MF_INFLOAT`). A monster that doesn't float gets its
height position set to its own `floorz`, which the move has just updated. The step succeeded.

**If the move is blocked:**

1. A floating monster that would fit at another height moves 4 units up if it is below the floor
   height found by the attempt, otherwise 4 units down. It is marked `MF_INFLOAT`. This counts as a
   successful step.
2. Otherwise, if the attempt touched no special lines, the step failed.
3. Otherwise its direction becomes "none", and it tries to use every special line that it touched,
   from the last one to the first, on the front side. The step succeeded if at least one use did.

After case 3 the count of touched lines is −1, as if it had been counted down past zero.

What a monster can use (chapter 08): a line not flagged secret whose special is 1, 32, 33 or 34.
Such a use always counts as a success. The last three are locked doors, which **don't open** for
monsters. The monster then stands at the door, believing it succeeded, and picks a new way next time.

### 4.2 Trying a direction

To try a direction, set it and take a step. If the step succeeds, one draw modulo 16 becomes the new
`movecount`. A failed try makes no draw of its own, but it is a real attempt and can have side effects.

### 4.3 Choosing a new direction

A monster without a target must not get here; treat it as a fatal error. Remember the current
direction as *old*, and its opposite as *back*.

The **x wish** is east if the target is more than 10 units to the east, west if more than 10 units to
the west, otherwise none. The **y wish** is north or south by the same rule.

Try the following in order and stop at the first direction that works:

1. **Diagonal.** If both wishes exist, the diagonal that combines them, unless it is *back*.
2. **Straight.** Make one draw, always. If it is above 200, or if the target is farther away in y than
   in x, the y wish goes first. Otherwise the x wish does. Leave out a wish that is none or *back*.
   Try the first, then the second.
3. **Old way.** *old*, if it is not none.
4. **Any way.** Make one draw. If it is odd, go through directions 0 to 7 upward, otherwise 7 to 0
   downward. Leave out *back*.
5. **Back.** *back*, if it is not none.

If nothing works, the direction becomes none.

## 5. Chasing

An awake monster does the following each time it enters a chase state. Each "done" ends it.

1. **Reaction.** If `reactiontime` is not 0, lower it by 1.
2. **Loyalty.** If `threshold` is not 0: set it to 0 if there is no target or the target has no
   health, otherwise lower it by 1. (Version 1.2: chapter 16 §16.5.4.)
3. **Turning.** If it has a direction, round its angle down to a multiple of 45°, then turn it 45°
   toward that direction unless it already faces it. Turn clockwise if own angle minus direction
   angle, read as a signed number, is positive. At exactly 180° the difference is negative, so it turns
   counter-clockwise.
4. **Lost target.** If it has no target, or the target doesn't have the flag `MF_SHOOTABLE`: look for a player all around
   (§2.1). If one is found, done. Otherwise return to the idle state, done.
5. **Pause after an attack.** If it just attacked (`MF_JUSTATTACKED`): clear the flag. Unless the skill
   is nightmare or fast monsters are on, choose a new direction (§4.3). Done.
6. **Melee.** If its type has a melee state and the target is within melee reach: play the attack
   sound if its type has one, enter the melee state, done.
7. **Shooting.** If its type has a missile state, and either `movecount` is 0 or the skill is
   nightmare or fast monsters are on, and it decides to shoot (§3.2): enter the missile state, then set
   `MF_JUSTATTACKED`, done.
8. **Changing player.** In a multiplayer game, if `threshold` is 0 and it can't see its target: look
   for a player all around. If one is found, done.
9. **Walking.** Lower `movecount` by 1. If it is now below 0, choose a new direction without taking a
   step first. Otherwise take a step, and choose a new direction if the step fails.
10. **Noise.** If its type has an active sound: make one draw, and play the sound if it is below 3.

"Multiplayer game" includes the playback of a multiplayer demo.

Three monsters make a sound and then chase by the same rules: `sfx_hoof` and `sfx_metal` for the two
kinds of cyberdemon and mastermind footstep, and `sfx_bspwlk` for the arachnotron (§12).

### 5.1 Fast monsters

At the start of a new game (chapter 01), if fast monsters are on, or the skill changes to nightmare
from another one:

- The duration of states 477 to 489 (demon running, attacking, in pain) is halved, rounding down.
- Missiles of the baron and hell knight, the cacodemon and the imp fly at 20 units per tic.

When the skill changes from nightmare to another one and fast monsters are off, those durations are
doubled and the missile speeds become 15, 10 and 10 units. These changes are global and stay. With fast
monsters on, every new game halves the durations again.

Nightmare also makes monsters come back to life (chapter 04) and removes their reaction delay (§0.3).

## 6. Attacks

Unless stated otherwise, an attack does nothing at all if the monster has no target.

### 6.1 Facing the target

Facing ends the monster's ambush behavior (clears `MF_AMBUSH`) and turns it exactly toward the target.
If the target is shadowed (`MF_SHADOW`, such as a player with partial invisibility or a spectre), add
spread 21 to the angle. Without a target, facing does nothing.

### 6.2 Bullets

Each shooter aims along its own angle over gun range, which gives the vertical slope (chapter 05). Every
bullet then flies at the monster's angle plus its own spread 20, with that slope, over gun range.
Its damage is roll 5 × 3. For each bullet the spread comes first, then the damage, then the bullet is
fired.

| Shooter | Order | Bullets |
|---|---|---|
| Zombieman | face, aim, sound `sfx_pistol` | 1 |
| Shotgun guy, spider mastermind | sound `sfx_shotgn`, face, aim | 3, all from the same aim |
| Chaingunner, SS soldier | sound `sfx_shotgn`, face, aim | 1 |

**Keeping on firing.** Between bursts, the chaingunner and SS soldier face the target, then make one draw.
Below 40 they simply go on firing. Otherwise they return to their see-state if the target is missing, has
no health or can't be seen. The mastermind and the arachnotron do the same with 10 instead of 40.
Here the draw happens even without a target.

### 6.3 Claws, bites and simple missiles

The monster faces the target, except where the table says no. If the target is within melee reach it
strikes: sound, then damage roll, then damage, with the monster as both cause and attacker. If not, it
launches its missile at the target (chapter 04).

| Monster | Faces first | Sound of the strike | Strike | Missile |
|---|---|---|---|---|
| Imp | yes | `sfx_claw` | roll 8 × 3 | `MT_TROOPSHOT` |
| Demon, spectre | yes | none here | roll 10 × 4 | none |
| Cacodemon | yes | none | roll 6 × 10 | `MT_HEADSHOT` |
| Baron, hell knight | **no** | `sfx_claw` | roll 8 × 10 | `MT_BRUISERSHOT` |
| Revenant, fist | yes | `sfx_skepch`, **after** the roll | roll 10 × 6 | none |
| Cyberdemon | yes | – | never strikes | `MT_ROCKET` |
| Arachnotron | yes | – | never strikes | `MT_ARACHPLAZ` |

The demon's bite is heard when it enters its melee state (§5 step 6). Before its punch the revenant
faces the target and plays `sfx_skeswg`. For version 1.2 demons see chapter 16 §16.5.5.

### 6.4 Revenant: homing missile

**Launch.** Face the target. Launch `MT_TRACER` as if the revenant stood 16 units higher, and put the
revenant back. Then shift the missile by one tic of its x and y momentum without updating its map links,
and make the target its `tracer`. Do this even if the missile already exploded.

**In flight.** On entering each of its flight states the missile checks the game's tic counter
`gametic`, which starts at 0 when the program starts and goes up by 1 after every game tic. Nothing
resets it: not a new level, a new game or another demo. Unless it
is divisible by 4, nothing happens. Otherwise:

1. Create a bullet puff at its position. (The puff rule of chapter 04 looks at the range of the last aim or shot made by anyone, so it can be the sparkless kind.)
2. Create `MT_SMOKE` one tic of x and y momentum behind it, at its height, rising 1 unit per tic. One
   draw modulo 4 shortens its first duration, to no less than 1.
3. If the tracer is missing or has no health, stop here.
4. Turn toward the tracer by at most `0x0C000000` (16.875°). Turn clockwise if target angle minus own
   angle, unsigned, is above 180°, otherwise counter-clockwise. If that turns past the target angle, face
   it exactly. Take the test after turning, with the same unsigned difference: past means it is now below
   180° after a clockwise turn, or above 180° after a counter-clockwise one.
5. Set the x and y momentum from the new angle and the type's speed.
6. Flight time is the distance to the tracer divided by the type's speed, at least 1. Wanted climb is
   (tracer height position + 40 units − own) divided by the flight time. If the wanted climb is less than
   the current vertical momentum, lower that by 1/8 unit, otherwise raise it by 1/8 unit.

### 6.5 Mancubus

It gets ready by facing the target and playing `sfx_manatk` (both happen without checking for a target).
It then fires three volleys of two `MT_FATSHOT`. *Swing* is 11.25° (`0x08000000`). For each volley, face
the target first.

| Volley | The monster's own angle | First shot | Second shot |
|---|---|---|---|
| 1 | + swing | straight at the target | turned + swing |
| 2 | − swing | straight at the target | turned − 2 × swing |
| 3 | unchanged | turned − ½ swing | turned + ½ swing |

Every shot is launched straight at the target by the normal missile rule. A turned shot then gets its
angle changed, and its x and y momentum set from the new angle and the type's speed. Its vertical
momentum stays. This also applies to a shot that exploded at launch. Turning the monster itself doesn't
affect the shots. The volleys never check whether there is a target. If there is
none, which can happen after loading a savegame, act as if it were an unshadowed object at x 0, y 0, height 0.

### 6.6 Arch-vile

**Raising the dead.** When the arch-vile chases and has a direction, it first looks for a corpse at the
place one step ahead. It takes the square reaching 64 units to each side of that place and searches the blockmap cells
from the one that contains the square's low edge to the one that contains its high edge, on each axis. A
border belongs to the cell that starts there. Go through x from low to high and, within each, y from low to
high. Within a cell, take objects in the cell's list order, the most recently linked first (chapter 05).

An object qualifies if it is a corpse in a state of endless duration, its type has a raise state, and it
is no farther than the two type radii together (its own plus the arch-vile's 20 units) from the place, on
each axis. Its x and y momentum are then set to 0. Last, it must fit: multiply its height by 4, check its
position (chapter 05), and divide the height by 4 again. If it doesn't fit, the search goes on.
Only the position check counts: the gap between floor and ceiling is not compared with the height, so a
corpse can rise under a ceiling that is too low.

For the first corpse that fits:

1. The arch-vile turns to the corpse under the facing rule (§6.1), which makes draws for a dead spectre.
   Its target stays the same.
2. It enters state `S_VILE_HEAL1`. The corpse plays `sfx_slop` and enters its raise state.
3. The corpse's height is multiplied by 4. Its flags and health are reset to its type's values and its
   target is removed. Everything else stays as it was.
4. The arch-vile doesn't chase in this step.

If none fits, it chases as usual (§5). A raised monster counts as a kill again when it dies. A corpse
crushed by a door or ceiling has height and radius 0 and keeps them when raised. It then walks through
things and bullets miss it: the well-known ghost.

**Fire attack.** It starts with `sfx_vilatk`. Then:

- **Marking the victim.** Face the target. Create `MT_FIRE` at x = target x, y = **target x** (an original
  mistake that must be kept) and the target's height. The fire becomes the arch-vile's tracer. The fire's
  own target is the arch-vile and its tracer is the victim. Then move the fire by the next rule.
- **Keeping the fire on the victim.** In most of its states the fire moves. If it has no tracer, nothing
  happens. If the arch-vile can't see the victim, it stays. Otherwise it is placed 24 units in front of the
  victim, in the direction the **victim** faces, at the victim's height, with its map links updated. Its
  `floorz` and `ceilingz` are not updated and keep the values from the place where it was created. Some
  states also play `sfx_flame` first (§12). The state with `sfx_flamst` is only ever the creation state, and
  creating an object doesn't run an action, so that sound is never heard.
- **The blast.** Face the target. If it can't be seen, nothing more happens. Play `sfx_barexp`, then deal 20 damage to the victim, with the
  arch-vile as both cause and attacker. Set the victim's vertical momentum to 1000 units divided by its type's mass, even if it took no
  damage or died. Then, if the fire exists, put it 24 units from the victim toward the arch-vile, measured
  along the **arch-vile's** angle, without updating map links. Only x and y change,
  its height stays. It causes a blast of 70 (chapter 05), for
  which the arch-vile is to blame.

### 6.7 Lost soul

It charges: it is marked as flying (`MF_SKULLFLY`), plays its attack sound, and faces the target. Its x and
y momentum are 20 units per tic along its angle. Flight time is the distance divided by 20 units, at least
1. Its vertical momentum is (target's middle − own height position) divided by the flight time, where the
target's middle is its height position plus half its height.

Hitting something deals roll 8 × its type's damage and ends the charge (chapter 05). Walls and floors:
chapter 04.

### 6.8 Pain elemental

**Attack:** face the target, then spit a lost soul along its own angle. **Death:** become passable (§7),
then spit three lost souls at its angle + 90°, + 180° and + 270°. The death rule doesn't need a target.

To spit one:

1. Count all lost souls in the level, dying ones included. If there are more than 20, stop.
2. Create `MT_SKULL` 8 units above the pain elemental's height position and, along the given angle, at
   distance 4 units + 3 × (both type radii added) ÷ 2. For the pain elemental that is 4882432.
3. Try to move it to the place where it already is. If that fails, it takes 10000 damage at once with the
   pain elemental as cause and attacker, under all rules of chapter 07, and nothing more happens.
4. Otherwise it gets the pain elemental's target and charges (§6.7). Without a target it just hovers.

## 7. Pain and death

- **Pain:** play the pain sound if the type has one.
- **Becoming passable:** clear `MF_SOLID`.
- **Death cry:** if the type has no death sound, nothing. For the zombie sounds (`sfx_podth1` to
  `sfx_podth3`) one draw modulo 3 picks one, and for the imp sounds (`sfx_bgdth1`, `sfx_bgdth2`) one draw
  modulo 2. Others make no draw. Mastermind and cyberdemon are heard everywhere at full volume.
- **Being blown apart:** play `sfx_slop`.
- **Player's death cry:** `sfx_pldeth`, or `sfx_pdiehi` in Doom II when health is below −50.
- **Explosion** of rockets and barrels: a blast of 128 at the object (chapter 05). To blame is the object's
  target: the shooter of a rocket, or whoever last hurt the barrel (chapter 07).

### 7.1 Last boss of a level

When a mancubus, baron, spider mastermind, arachnotron or cyberdemon reaches this point of its death, the
level may change. These are the rules from Ultimate Doom on; for older versions see chapter 16 §16.5.2.

| Game | Level | Boss that counts | What happens |
|---|---|---|---|
| Doom II | MAP07 | mancubus | floors with tag 666 sink to the lowest neighbor |
| Doom II | MAP07 | arachnotron | floors with tag 667 rise by the shortest lower texture |
| Doom | E1M8 | baron | floors with tag 666 sink to the lowest neighbor |
| Doom | E2M8 | cyberdemon | the level ends |
| Doom | E3M8 | spider mastermind | the level ends |
| Doom | E4M6 | cyberdemon | doors with tag 666 open fast and stay open |
| Doom | E4M8 | spider mastermind | floors with tag 666 sink to the lowest neighbor |
| Doom, other episodes | map 8 | any of them | the level ends |

It happens only if at least one player in the game has health left, and no **other** object of the same type
has. A boss whose death animation is still running counts as dead.

**Commander Keen:** becomes passable. If no other Keen has health left, doors with tag 666 open and stay
open, at normal speed.

Floor and door movements are in chapter 08: `lowerFloorToLowest`, `raiseToTexture`, `blazeOpen`, `open`.

## 8. Icon of Sin

**Waking.** The spitter lists all `MT_BOSSTARGET` objects in the order of the object list, starts with the
first, and plays `sfx_bossit` for everyone. The original has room for 32. The list isn't in savegames.

**Pain:** `sfx_bospn` for everyone. **Death:** at the end, the level ends.

**Death explosions.** From 196 units left of the Icon in steps of 8 units, as long as the x offset is below
+320 units (65 times), at y 320 units below the Icon's: create one explosion as below, with one draw for
height first. Then play `sfx_bosdth` for everyone.

**One explosion**, in this order:

1. Height = draw × 2 units + 128. The 128 is a raw fixed-point value, not 128 units.
2. Create `MT_ROCKET` there.
3. Its vertical momentum = draw × 512 (raw).
4. Enter state `S_BRAINEXPLODE1`.
5. One draw modulo 8 shortens its duration, to no less than 1.

When an explosion reaches its last state, it creates the next one at its own y, with x shifted by
(first draw − second draw) × 2048 (raw). These two draws come before the height. The chain goes on until the
level ends. They are real rockets without an owner.

**Spitting cubes.**

1. Flip a switch that starts at 0 when the program starts and is never reset, not even by a new game. On the
   two easiest skills, do nothing when it is now 0.
2. Take the current target spot and advance to the next, returning to the first after the last.
3. Launch `MT_SPAWNSHOT` at the spot. Its target becomes the spot.
4. Its `reactiontime` = (spot y − spitter y) ÷ the cube's y momentum ÷ the duration listed for its
   current **state** (3), each division cutting off toward zero.
5. Play `sfx_bospit` for everyone.

The original crashes if there are no spots or if the y momentum is 0.

**Flying cube.** On entering each flight state it lowers `reactiontime` by 1 and goes on unless it is now
exactly 0. One of these states plays `sfx_boscub` first. A cube that starts at 0 or less flies forever. At 0 it arrives (without a target spot, act as if the spot were at 0, 0, 0):

1. Create `MT_SPAWNFIRE` at the spot, with the sound `sfx_telept`.
2. Make one draw to choose the monster:

| Draw below | Monster | | Draw below | Monster |
|---|---|---|---|---|
| 50 | imp | | 172 | revenant |
| 90 | demon | | 192 | arachnotron |
| 120 | spectre | | 222 | mancubus |
| 130 | pain elemental | | 246 | hell knight |
| 160 | cacodemon | | otherwise | baron |
| 162 | arch-vile | | | |

3. Create the monster at the spot. It looks for a player all around and enters its see-state if it finds one.
4. Move it to its own place by the teleport rule, which kills whatever stands there (chapter 05).
5. Remove the cube.

## 9. Monster summary

From `mobjinfo.json`, in map units. *Run* is the tics per chase state. Every monster has a
`reactiontime` of 8.

| Type (idx) | Ednum | HP | Speed | Run | R/H | Mass | Pain | Melee | Ranged | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| MT_POSSESSED (1) | 3004 | 20 | 8 | 4 | 20/56 | 100 | 200 | – | A_PosAttack 1 bullet 3..15 | drops MT_CLIP |
| MT_SHOTGUY (2) | 9 | 30 | 8 | 3 | 20/56 | 100 | 170 | – | A_SPosAttack 3×3..15 | drops MT_SHOTGUN |
| MT_VILE (3) | 64 | 700 | 15 | 2 | 20/56 | 500 | 10 | – | fire: 20 + launch + radius 70 | raises corpses; missile only within 896 (adj. dist) |
| MT_UNDEAD (5) | 66 | 300 | 10 | 2 | 20/56 | 500 | 100 | A_SkelFist 6..60 | MT_TRACER homing (dmg 10, spd 10) | no missile if adj. dist <196 |
| MT_FATSO (8) | 67 | 600 | 8 | 4 | 48/64 | 1000 | 80 | – | 6× MT_FATSHOT (dmg 8, spd 20) | A_BossDeath MAP07 |
| MT_CHAINGUY (10) | 65 | 70 | 8 | 3 | 20/56 | 100 | 170 | – | A_CPosAttack burst, refire 40/256 | drops MT_CHAINGUN |
| MT_TROOP (11) | 3001 | 60 | 8 | 3 | 20/56 | 100 | 200 | claw 3..24 | MT_TROOPSHOT (dmg 3, spd 10/20 fast) | melee & missile share a state |
| MT_SERGEANT (12) | 3002 | 150 | 10 | 2 | 30/56 | 400 | 180 | bite 4..40 | – | fast: states 477–489 halved |
| MT_SHADOWS (13) | 58 | 150 | 10 | 2 | 30/56 | 400 | 180 | bite 4..40 | – | MF_SHADOW |
| MT_HEAD (14) | 3005 | 400 | 8 | 3 | 31/56 | 400 | 128 | – (no melee state; its ranged attack bites within reach for 10..60) | MT_HEADSHOT (dmg 5, spd 10/20) | MF_FLOAT, NOGRAVITY |
| MT_BRUISER (15) | 3003 | 1000 | 8 | 3 | 24/64 | 1000 | 50 | claw 10..80 | MT_BRUISERSHOT (dmg 8, spd 15/20) | A_BossDeath E1M8 |
| MT_KNIGHT (17) | 69 | 500 | 8 | 3 | 24/64 | 1000 | 50 | claw 10..80 | MT_BRUISERSHOT | no A_BossDeath |
| MT_SKULL (18) | 3006 | 100 | 8 | 6 | 16/56 | 50 | 256 | – | charge 20 u/tic, hit 3..24 | not COUNTKILL; float |
| MT_SPIDER (19) | 7 | 3000 | 12 | 3 | 128/100 | 1000 | 40 | – | A_SPosAttack ×2/cycle, refire 10/256 | full-volume sounds |
| MT_BABY (20) | 68 | 500 | 12 | 3 | 64/64 | 600 | 128 | – | MT_ARACHPLAZ (dmg 5, spd 25), refire 10 | A_BossDeath MAP07 |
| MT_CYBORG (21) | 16 | 4000 | 16 | 3 | 40/110 | 1000 | 20 | – | 3× MT_ROCKET (dmg 20) | dist halved, capped 160 |
| MT_PAIN (22) | 71 | 400 | 8 | 3 | 31/56 | 400 | 128 | – | spits MT_SKULL | 3 skulls on death |
| MT_WOLFSS (23) | 84 | 50 | 8 | 3 | 20/56 | 100 | 170 | – | 2× A_CPosAttack, refire 40 | drops MT_CLIP |
| MT_KEEN (24) | 72 | 100 | 0 | – | 16/72 | 10000000 | 256 | – | – | A_KeenDie tag 666 |
| MT_BOSSBRAIN (25) | 88 | 250 | 0 | – | 16/16 | 10000000 | 255 | – | – | not COUNTKILL; death exits |
| MT_BOSSSPIT (26) | 89 | 1000 | 0 | – | – | – | – | – | MT_SPAWNSHOT cubes | NOBLOCKMAP|NOSECTOR |

A missile that hits deals roll 8 × its type's damage (chapter 05).

## 10. Easy to get wrong

1. Draws that only choose a sound still count.
2. The draw in §4.3 step 2 happens even when the distances already decide the order.
3. Melee ignores height; the radius comes from the victim's type.
4. Locked doors count as success for monsters.
5. Baron and hell knight don't face the target in their attack.
6. The homing missile follows `gametic`, not the level time.
7. The arch-vile's fire appears at (x, x).
8. 21 lost souls can exist, because the limit is checked before the next one is made.

## 11. Verification

- With scripted draws: on an unshadowed target a zombieman's attack makes 3 draws and then fires, so the
  bullet's own draws follow. A shotgun guy does this three times: 3 draws, bullet 1 with its own draws, 3 draws,
  bullet 2 with its own draws, and so on. The Icon's death explosions make 260.
- §3.2: test distances around 896 (arch-vile), 196 (revenant) and the caps 160 and 200.
- §4.3: block every way and compare the order of tries, with exactly two draws.
- §1: two sound-blocking lines in a row let a shot through the first only.

## 12. Which action name means which rule

`states.json` names these actions. The names are only labels that link a state to a rule.

| Action | Rule |
|---|---|
| `A_Look` | §2 |
| `A_Chase` | §5 |
| `A_Hoof`, `A_Metal`, `A_BabyMetal` | play `sfx_hoof`, `sfx_metal`, `sfx_bspwlk`, then §5 |
| `A_FaceTarget` | §6.1 |
| `A_PosAttack`, `A_SPosAttack`, `A_CPosAttack` | §6.2 zombieman, shotgun guy, chaingunner |
| `A_CPosRefire`, `A_SpidRefire` | §6.2 keeping on firing, with 40 and 10 |
| `A_TroopAttack`, `A_SargAttack`, `A_HeadAttack`, `A_BruisAttack`, `A_CyberAttack`, `A_BspiAttack` | §6.3 imp, demon, cacodemon, baron, cyberdemon, arachnotron |
| `A_SkelWhoosh`, `A_SkelFist` | §6.3 before the punch, the punch |
| `A_SkelMissile`, `A_Tracer` | §6.4 launch, in flight |
| `A_FatRaise`, `A_FatAttack1`, `A_FatAttack2`, `A_FatAttack3` | §6.5 get ready, volleys 1 to 3 |
| `A_VileChase` | §6.6 raising the dead |
| `A_VileStart`, `A_VileTarget`, `A_VileAttack` | §6.6 start sound, marking, blast |
| `A_Fire`, `A_FireCrackle`, `A_StartFire` | §6.6 keeping the fire on the victim: silent, with `sfx_flame`, with `sfx_flamst` |
| `A_SkullAttack` | §6.7 |
| `A_PainAttack`, `A_PainDie` | §6.8 |
| `A_Pain`, `A_Fall`, `A_Scream`, `A_XScream`, `A_PlayerScream`, `A_Explode` | §7 in this order: pain, passable, death cry, blown apart, player's cry, explosion |
| `A_BossDeath`, `A_KeenDie` | §7.1 |
| `A_BrainAwake`, `A_BrainPain`, `A_BrainScream`, `A_BrainDie` | §8 waking, pain, death explosions, the level ends |
| `A_BrainExplode` | §8 the next explosion |
| `A_BrainSpit`, `A_SpawnFly`, `A_SpawnSound` | §8 spitting, flying cube, flying cube with `sfx_boscub` |

`A_OpenShotgun2`, `A_LoadShotgun2` and `A_CloseShotgun2` belong to the player's super shotgun (chapter 07).
