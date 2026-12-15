# 04 — Objects and the player's movement

How objects appear, change their state, move, fall, and disappear, and how a player's command moves the player. Types are in
`../data/things.json`, states in `../data/states.json`, flags in `../data/flags.json`.

What a move touches, how an object slides, aims and shoots is in chapter 05, monster behavior in 06, weapons, items and damage in
07, floors and special lines in 08.

## 1. One tic of a level

### 1.1 Order

Each tic of a level does this, in order:

1. Every player in the game is handled (§9), from player 0 to player 3.
2. Every object and every mover takes its turn, in order of creation. An object's turn is §4, a mover's is in chapter 08.
3. The level timer, animated textures and flats, scrolling walls and switches that return are handled, in this order (chapter 08).
4. One item may come back (§8.2).
5. The level clock goes up by 1.

So during the first tic of a level the level clock is 0, and every rule sees the value from before step 5.

Nothing of this happens, and the level clock stands still,

- while the game is paused, or
- while a menu is open in a single-player game that isn't the playback of a recording, if at least one tic of this level has
  already run.

The second rule recognizes "no tic has run yet" by the local player's eye height in the level being exactly raw 1. Loading a level
sets it to that value. If the local player's starting values are set while the level is loaded (§7.4), it becomes 0 again. So with
the menu open, the first tic of a level runs only if the local player came alive from the previous level.

### 1.2 Turns

- **Created** before step 1 (chapter 01, for example the body of a reborn player) or during step 1 or 2: the new object or mover
  comes last in the order and still takes its first turn in the same tic. That holds for missiles, puffs, blood, fog, monsters, and a door or floor that starts to move.
- **Created** during step 3 or 4: its first turn is in the next tic.
- **Removed**: from that moment it takes no turn. It isn't found by any rule that looks through all objects, and it isn't drawn.
  If it removes itself during its turn, the rest of the turn is dropped where §4 says so.
- **Paused** lifts and ceilings (chapter 08) take no turn, but keep their place in the order.

### 1.3 References to removed objects

An object may be someone's target, second target, attacker, or the object a sector heard, after it was removed. The reference
stays and is not "none". Rules that read it see the values it had when it was removed: position, health, flags, type. Only the
state check reports it as −1 (chapter 14). For saved games see chapter 12.

## 2. States

When a rule says that an object **enters a state**:

1. If it is state 0, the object is removed (§3.2) and nothing more happens.
2. The object takes the state, its duration as remaining duration, its sprite, and its picture with the full-brightness mark.
3. The state's action runs, if it has one. It can do anything: make draws, create objects, remove this object, or make it enter
   another state.
4. If the object's remaining duration is now 0, the object enters the next state, and this begins again at step 1. Otherwise it is
   done.

Two details of step 4:

- The remaining duration is read after the action, so it counts if the action changed it.
- "Next state" is the one listed for the state of step 2, also if the action has put the object into another state in between. It
  doesn't matter either if the action has removed the object.

So several states of duration 0 pass at one go, each with its action. An endless chain of them can come only from a patch. It is a fatal error.

The weapon pictures follow a similar rule with a difference (chapter 07).

## 3. Creating and removing

### 3.1 Creating an object

Creating needs a type, x and y, and a height, which is either a number, "on the floor" or "at the ceiling". In order:

1. Radius, height, flags and health come from the type.
2. The reaction time comes from the type, except on nightmare skill, where it is 0.
3. Make one draw. Its remainder by 4 is the next player.
4. The object takes the first state of its type with full duration, sprite and picture. The action of that state **doesn't** run.
5. It is placed in its sector and block (chapter 05). Floor below and ceiling above are the floor and ceiling height of the sector
   that contains the point. Nearby lines don't count until the first position check.
6. Its z is the floor below, or the ceiling above minus the height of its type, or the given number.

Everything else is 0 or none: angle, momentum, target, second target, loyalty, step count, walking direction, player, and the map
entry that it remembers (§5.2). **Every creation makes exactly this one draw**, whatever the type.

### 3.2 Removing an object

1. If it has the flag pickup and not the flag dropped, and it is neither an invulnerability nor a partial invisibility, its map
   entry and the current level clock join the list of items to come back (§8.2). This happens in every kind of game.
2. It leaves its sector and block.
3. A sound that it is playing stops.
4. From now on §1.2 and §1.3 apply.

## 4. An object's turn

In order:

1. **Sideways movement** (§4.1), if its x or y momentum isn't 0 or if it is charging. If that removed it, the turn ends.
2. **Vertical movement** (§4.2), if its z differs from its floor below or its z momentum isn't 0. If that removed it, the turn
   ends.
3. **Animation.** If its remaining duration isn't −1, it goes down by 1. If it is now exactly 0, the object enters its next state
   (§2).
4. **Coming back to life.** Only if its remaining duration was −1 in step 3: the rule of §8.1.

### 4.1 Sideways movement

**The end of a charge.** If both x and y momentum are 0 (so it must be charging): clear charging, set all momentum to 0 and let it
enter the first state of its type. The sideways movement ends here.

**The steps.** Limit x momentum and y momentum each to the range −30 to +30 units. The stored momentum changes. The resulting
movement is done in one step or in two:

- If the x movement or the y movement is **greater than +15 units**, the first step goes half the way on both axes, divided by 2
  and cut off toward zero. A second step follows with the movement halved and rounded down.
- Otherwise one step goes the whole way.

Only positive values count for this choice. An original mistake that must be kept: an object that moves fast to the west and
south, without moving fast to the east or north, makes one step of up to 30 units and passes more easily through thin things.

Each step tries to move the object from where it is now, under the movement rules of chapter 05. If that fails:

| Object | Effect |
|---|---|
| has a player (also an extra body, §9.8) | it slides along the wall (chapter 05) |
| missile, and the attempt met a sky wall | it is removed without sound or explosion. Its turn ends |
| other missile | it explodes (§6.1) |
| anything else | x and y momentum become 0 |

**Sky wall:** look at the ceiling line (chapter 05 §0.2) when the attempt has failed: the line that last lowered the found ceiling.
The attempt met a sky wall if there is such a line and the sector on its **back** has the sky as its ceiling. A one-sided wall that
ended the attempt doesn't count, only the lines touched before it. If an object ended the attempt, there is normally no ceiling line,
because objects are tested before lines, and the missile explodes. But if the hit woke a monster that took a step at once, the ceiling
line is the one of the **monster's** last position check. So the missile can vanish on a monster that steps near a sky wall. An
original mistake that must be kept.

The second step is tried in any case. Its length was fixed at the start, so nothing that happens in the first step changes it: not
a slide, an explosion, a hit, or a teleport. An exploded missile is no longer a missile, so if its second step fails, the last row
applies.

**Slowing down.** After the steps, the first row that fits decides:

| Case | Effect on x and y momentum |
|---|---|
| has a player with the "no momentum" mark (only a saved game can set it) | both become 0 |
| missile or charging | unchanged |
| z is above its floor below | unchanged |
| corpse, with x or y momentum above +¼ unit or below −¼ unit, whose floor below differs from the floor height of the sector of its center | unchanged: it slides off the ledge |
| both between −1/16 and +1/16 unit (raw 4096, limits excluded), and it has no player, or the player's command has forward 0 and sideways 0 | both become 0. Before that, if it has a player whose **body** is in state 150, 151, 152 or 153 (`player chase 1` to `4`), the body enters state 149 (`player`) |
| anything else | each is multiplied by raw `0xE800` (0.90625), with fixed-point multiplication |

Flags, height and floor below are those after the steps. Whether it has a player is the same as at the start.

### 4.2 Vertical movement

1. **Steps up.** If it has a player and its z is less than its floor below: the player's eye height above the feet goes down by
   the difference. Then the player's change of eye height is set to (41 units − that new eye height above the feet) ÷ 8, rounded
   down.
2. Its z momentum is added to z.
3. **Floating.** If it floats and has a target, and is neither charging nor adjusting height: let *gap* be the target's z + half
   of its **own** height (rounded down) − its own z. If the gap is negative and the distance to the target is less than −3 × gap,
   z goes down 4 units. If the gap is positive and the distance is less than 3 × gap, z goes up 4 units. That it uses its own
   height is an original mistake that must be kept.
4. **On or below the floor.** If z is now at most its floor below:
   1. Ultimate Doom and later versions (chapter 16): if it is charging, its z momentum changes sign.
   2. If the z momentum is negative: when it has a player and the momentum is below −8 units, the player's change of eye height
      becomes the momentum ÷ 8, rounded down, and the object plays `oof`. In any case the z momentum becomes 0.
   3. Its z becomes its floor below.
   4. Versions before Ultimate Doom, with Doom II v1.9: if it is charging, its z momentum changes sign.
   5. If it is a missile and doesn't have the flag no clipping, it explodes (§6.1), and the vertical movement ends.
5. **In the air.** Otherwise, unless it has the flag no gravity: if its z momentum is 0 it becomes −2 units, else it goes down by
   1 unit.
6. **At the ceiling.** If z + its height is now greater than its ceiling above:
   1. If the z momentum is positive it becomes 0.
   2. Its z becomes the ceiling above minus its height, also if that is below the floor.
   3. If it is charging, its z momentum changes sign.
   4. If it is a missile and doesn't have the flag no clipping, it explodes.

What this means for a charging lost soul:

| | Falling onto the floor | Rising while on or below the floor, because the floor rose |
|---|---|---|
| Ultimate Doom and later | bounces up at the same speed | momentum becomes 0 |
| Doom II v1.9 and earlier | momentum becomes 0 | momentum turns downward, an original mistake that must be kept |

At a ceiling a rising soul stops rising, and a falling one, pressed by a lowered ceiling, turns upward.

Floors and ceilings never make a missile vanish into the sky: there it explodes. Only a wall does (§4.1).

## 5. Placing the things of a map

### 5.1 When

The things of a map are placed while it is loaded, after its lines and sectors are ready (chapter 03), in the order of the THINGS
lump. Then:

1. In deathmatch every player in the game, in order of number, first loses the reference to a body from before and then gets a
   body at a random start (§7.3).
2. The list of items to come back becomes empty.
3. Sector and line specials start (chapter 08).

In any game but deathmatch, a player who is in the game but has no start in the map is a fatal error.

In a game that isn't Doom II (chapter 16), the first thing with number 64, 65, 66, 67, 68, 69, 71, 84, 88 or 89 ends the placing:
this thing **and all that follow** are ignored. An original mistake that must be kept. The options of that thing don't matter, so
it happens on every skill.

### 5.2 One thing

An entry has x, y, an angle in degrees, a thing number and options, all signed 16-bit numbers. Check in this order:

1. Number 11, a deathmatch start: remember it, if fewer than 10 were remembered for this map. Done.
2. Number 0 or less: nothing happens.
3. Number 1 to 4, the start of player 0 to 3: remember it as that player's start, replacing an earlier one. If it isn't
   deathmatch, create the player's body there (§7.1). Done. Options don't matter.
4. If option 16 is set and it isn't a network game: nothing happens.
5. The skill must fit: option 1 for the two easiest skills, 2 for the middle one, 4 for the two hardest. If that option isn't set,
   nothing happens. With `-skill 0` the option asked for is bit 30 of the sign-extended value, so only things with negative
   options appear.
6. Find the first type in `things.json` with this thing number. If there is none, it is a fatal error.
7. In deathmatch, a type with the flag not in deathmatch isn't placed.
8. If the game runs without monsters, a lost soul and any type with the flag counts as kill isn't placed.
9. Create the object (§3.1) at x and y, at the ceiling if its type has the flag hangs from ceiling, otherwise on the floor.
10. The object remembers the whole entry, the **map entry**: x, y, angle, number, options.
11. If its remaining duration is greater than 0, make one draw. The new remaining duration is 1 + the remainder of the draw by the
    old one. So equal things don't move in step. Things with duration −1 make no draw.
12. If it has the flag counts as kill, the level's total of monsters goes up by 1. If it has counts as item, the total of items
    does.
13. Its angle is the entry's angle ÷ 45, cut off toward zero, times 45°, with wraparound. For example −90 gives 270°.
14. If option 8 is set, it gets the flag ambush.

Other options have no effect. §7 and §8 use the same rule for the angle.

## 6. Missiles, puffs and blood

Shortening a duration means here: one draw, and its remainder by 4 is subtracted from the remaining duration. If the result is
less than 1 it becomes 1.

### 6.1 A missile explodes

1. All momentum becomes 0.
2. It enters the death state of its type. Only the rocket has an action there, a blast (chapter 06), which happens now, with all
   its draws, while the rocket still has the flag missile.
3. Its duration is shortened.
4. It loses the flag missile.
5. It plays the death sound of its type, if there is one.

### 6.2 Launching

The **launch check** follows every launch:

1. The duration of the missile is shortened.
2. Its x, y and z each change by half of its momentum on that axis, rounded down.
3. It tries to move to the place where it now is (chapter 05). If that fails, it explodes (§6.1), also against a sky wall. It
   stays at the changed x, y and z, but its sector, floor below and ceiling above are still those from its creation.

This move starts and ends at the same point, so it never crosses a line. But it can hit: something close in front takes the damage
at once.

**A monster's missile** is launched from the monster at a target:

1. Create the missile at the monster's x and y, 32 units above the monster's z.
2. It plays the see-sound of its type, if there is one.
3. Its target becomes the monster.
4. Its angle is the angle from the monster to the target. If the target is shadowed, add spread 20.
5. Its x and y momentum are the speed of its type along this angle.
6. Flight time is the distance between monster and target divided by that speed, cut off to a whole number, at least 1. Its z
   momentum is (target's z − **monster's** z) ÷ flight time, cut off toward zero.
7. The launch check.

**A player's missile** looks for something to aim at first:

1. Aim (chapter 05) over 1024 units along the player's angle. If that finds nothing, aim 5.625° (`0x04000000`) further
   counter-clockwise, then 5.625° clockwise from the player's angle. Take the first angle that finds something, with its slope. If
   none does, take the player's own angle and slope 0. Aiming makes no draws, but it sets last shot range and last aimed object.
2. Create the missile at the player's x and y, 32 units above the player's z.
3. It plays the see-sound of its type, if there is one.
4. Its target becomes the player's body, its angle the angle found.
5. Its x and y momentum are the speed of its type along this angle, its z momentum is that speed times the slope. The horizontal
   speed doesn't drop when the missile flies up or down.
6. The launch check.

### 6.3 Bullet puff

1. Add spread 10 to the given height, two draws.
2. Create a bullet puff there.
3. Its z momentum is 1 unit.
4. Its duration is shortened.
5. If the last shot range is exactly 64 units, it enters state 95 (`bullet puff 3`), which skips the spark. A fist does that. The
   chainsaw's range is a little longer (chapter 07), so it sparks.

### 6.4 Blood

1. Add spread 10 to the given height, two draws.
2. Create blood there.
3. Its z momentum is 2 units. It falls back, because blood has gravity.
4. Its duration is shortened.
5. By damage: from 9 to 12 it enters state 91 (`blood 2`), below 9 state 92 (`blood 3`). Above 12 it stays as it is.

## 7. Creating a player's body

### 7.1 At a start

This happens at a player start of the map, or at a start chosen by §7.2 or §7.3. The player is the one that the start is for. If
this player isn't in the game, nothing happens.

1. If the player waits to be reborn: the player gets the starting values (§7.4).
2. Create an object of type `player` at the start's x and y, on the floor. This is one draw, and no second one for the duration.
3. Set the color in the body's flags to the player's number: add the number × 67108864 to the flags.
4. The angle follows the rule in §5.2 step 13. The body belongs to the player. Its health is the player's health.
5. It becomes the player's body.
6. The player is alive. Shots without a pause, red flash, pickup flash, extra light and fixed light table are 0. The message is
   none. The eye height above the feet is 41 units.
7. The weapon comes up from below (chapter 07).
8. In deathmatch the player gets all six keys.
9. For the local player the status bar and the messages start anew (chapter 10).

The eye height in the level and the change of eye height keep their values.

### 7.2 Reborn in a network game

When it happens, before the tic's commands are read, and what happens in single player (the level is loaded again) is in chapter
01. In a network game:

1. The old body no longer belongs to the player. From now on it is an ordinary corpse.
2. In deathmatch go on with §7.3.
3. Otherwise test the player's own start (below). If it is free, create the body there. If not, test the starts of players 0, 1, 2
   and 3 in this order, the own one again included. At the first free one create the body **of this player**. If none is free,
   create the body at the player's own start anyway, where it will be stuck.

A start that the map doesn't have is tested with the values from the last map since the program started that had it, or with x, y
and angle 0 if there was none.

**Testing a start.**

1. The position check of chapter 05 for the player's **old body** at the start, with that body's radius and flags. If it fails,
   the start isn't free and nothing else happens.
2. The old body joins the queue of bodies. The queue holds 32. If 32 bodies have joined it since the level was loaded, the oldest
   one is removed first (§3.2).
3. Create teleport fog, at the floor height of the sector at the start, shifted in x and y by the table below.
4. The fog plays `telept`, unless the local player's eye height in the level is exactly raw 1, which means that no tic has run on
   this level.

The shift depends on the direction of the start. The values are raw. Those from 180° on are an original mistake that must be kept:
at 180° the fog appears more than 13000 units away.

| Direction | x shift | y shift | | Direction | x shift | y shift |
|---|---|---|---|---|---|---|
| 0° | 1310700 | 500 | | 180° | 500 | 876761216 |
| 45° | 926460 | 927160 | | 225° | 1311720 | −1309700 |
| 90° | −500 | 1310700 | | 270° | 500 | 500 |
| 135° | −927160 | 926460 | | 315° | 927160 | 1311720 |

### 7.3 Deathmatch

Fewer than 4 remembered deathmatch starts are a fatal error. Otherwise up to 20 times:

1. Make one draw. Its remainder by the number of remembered starts chooses one.
2. Test it. If it is free, create the body there, done.

After 20 failures create the body at the player's own start (number 1 to 4) of the map. If neither this map nor an earlier one had
it, no body is created. While the level is being loaded that is a fatal error. Later the player keeps the old body, still waits to be
reborn, and tries again at the start of the next tic.

While the level is being loaded, players have no body yet, and the test is a different one: the start is free unless the body of a
player with a lower number stands at exactly its x and y. Ignore players who aren't in the game. There is no fog, no sound, and no
body joins the queue. In all other cases it is the test of §7.2.

### 7.4 Starting values

A player who waits to be reborn gets these values. Chapter 01 says who else does.

- health 100, 50 bullets (both can be changed by a patch, chapter 15), no other ammo
- maximum ammo 200 bullets, 50 shells, 300 cells, 50 rockets
- fist and pistol owned, pistol as carried and as next weapon
- fire button held and use button held: yes, so a button that is down must first be released
- alive

Frags, kills, items and secrets stay. Everything else of the player becomes 0 or none: armor, keys, powers, backpack, cheats,
attacker, eye heights, the command, and whether the secret level was visited.

## 8. Coming back

### 8.1 Monsters

This works on nightmare skill or with the option for returning monsters (chapter 01). It happens in step 4 of the turn (§4), to an
object with remaining duration −1 and the flag counts as kill:

1. Its step count goes up by 1. It was not reset at its death, so it goes on from what the living monster had.
2. If the step count is below 420, done.
3. If the level clock isn't divisible by 32, done.
4. Make one draw. If it is above 4, done.
5. Check the position (chapter 05) of its map entry for this object, with its present radius and flags. If it fails, done. The gap
   between floor and ceiling isn't tested.
6. Create teleport fog at the object's x and y, at the floor height of its sector. It plays `telept`.
7. Create teleport fog at the place of the map entry, at the floor height of the sector there. It plays `telept`.
8. Create an object of the same type at that place, at the ceiling if its type has the flag hangs from ceiling, otherwise on the
   floor. It remembers the same map entry, takes its angle (§5.2 step 13), and gets the flag ambush if option 8 is set.
9. Its reaction time is 18.
10. The old object is removed.

The new monster makes no draw for its duration and doesn't raise the total of monsters. It takes its first turn in this tic.

A monster that wasn't placed by the map, such as one from a spawn cube, has an empty map entry and comes back at x 0, y 0. The
rule doesn't ask whether the monster is dead: a living Commander Keen stands in a state of endless duration and is replaced in the
same way.

### 8.2 Items

The list of items to come back holds at most 127. When one more joins, the oldest is dropped. It is filled in every game (§3.2),
but items come back only in the second kind of deathmatch (`-altdeath`, chapter 01).

Once per tic (§1.1 step 4), look only at the oldest one. If fewer than 1050 tics have passed since it was removed, nothing
happens. Otherwise:

1. Create item fog at the x and y of its map entry, at the floor height of the sector there. It plays `itmbk`.
2. Find the first type with the thing number of the entry. If there is none, it is a fatal error. That concerns items that the map
   didn't place.
3. Create this type at the same place, at the ceiling if it has the flag hangs from ceiling, otherwise on the floor. It remembers
   the map entry and takes its angle.
4. It leaves the list.

It makes no draw for its duration, doesn't get the flag ambush and doesn't change the total of items. Nothing tests whether the
place is free.

## 9. The player

### 9.1 The command

A command has forward and sideways (−128 to 127), turn (signed 16 bits) and buttons, which add up:

| Button | Meaning |
|---|---|
| 1 | fire |
| 2 | use |
| 4 | change weapon |
| 8, 16, 32 | the wanted weapon, 0 to 7, times 8 |
| 128 | special command, pause or save (chapter 01). The other bits then have a different meaning |

### 9.2 A player's tic

1. The body has the flag no clipping exactly if the player has the cheat for walking through walls. It is set or cleared here in
   every tic.
2. If the body has the flag just attacked, which the chainsaw sets: the command is changed to turn 0, forward 100, sideways 0, and
   the flag is cleared. The changed command holds for the rest of the tic, also for slowing down (§4.1).
3. If the player is dead, §9.6 follows instead of everything below.
4. If the body's reaction time isn't 0, it goes down by 1, and the player can't move or turn in this tic. That holds a player
   still after a teleport. Otherwise the player moves (§9.3).
5. Eye height (§9.4).
6. If the sector of the body has a special other than 0: the rules for damaging floors and secrets (chapter 08).
7. If it is a special command, all buttons now count as released.
8. Choosing a weapon (§9.5).
9. **Use.** If use is pressed and wasn't held: try to use the line in front (chapter 05), and it counts as held. If it isn't
   pressed, it counts as not held.
10. The weapon pictures take their tic (chapter 07).
11. Powers and flashes run down (§9.7).

### 9.3 Walking

1. The turn times 65536 is added to the body's angle.
2. **Player on ground** becomes yes if the body's z is at most its floor below, otherwise no.
3. On the ground, if forward isn't 0: add to the x and y momentum a push of forward × 2048 (raw) along the new angle.
4. On the ground, if sideways isn't 0: likewise sideways × 2048 along the new angle − 90°.
5. If forward or sideways isn't 0 and the body is in state 149 (`player`), it enters state 150 (`player chase 1`). This happens
   also in the air.

In the air the player can turn but not push.

### 9.4 Eye height and bob

**Bob.** It is (x momentum² + y momentum²) ÷ 4, with fixed-point multiplications, the division rounded down, and at most 16 units.
It is calculated in every tic, because the weapon picture uses it too.

**In the air.** If the player on ground value is no, or the player has the "no momentum" mark: the eye height in the level is the
body's z + the eye height above the feet. Nothing limits it to the ceiling, an original mistake that must be kept. The eye height
above the feet and its change stay as they are, and the rest of this section doesn't happen.

The player on ground value is a single one for all players. A player whom step 4 of §9.2 holds still doesn't renew it, so the
value of the player handled last before is used, maybe from the tic before.

**On the ground**, first only if the player is alive:

1. The change of eye height is added to the eye height above the feet.
2. If the eye height above the feet is more than 41 units, it becomes 41 units and the change becomes 0.
3. If it is less than 20.5 units, it becomes 20.5 units, and if the change is 0 or less, the change becomes raw 1.
4. If the change isn't 0, add ¼ unit to it. If it is now 0, it becomes raw 1.

Then for everyone: the eye height in the level is the body's z + the eye height above the feet + (bob ÷ 2) × the sine entry with
the index 409 × level clock, taken modulo 8192. The product of 409 and the clock wraps. If the result is higher than the body's
ceiling above − 4 units, it becomes that.

Eye heights never influence the game, except for the mark raw 1 (§1.1, §7.2).

### 9.5 Choosing a weapon

If the button for changing is pressed, the wanted weapon is the number in the command: 0 fist, 1 pistol, 2 shotgun, 3 chaingun, 4
rocket launcher, 5 plasma rifle, 6 BFG, 7 chainsaw. Then:

1. If it is the fist and the player owns the chainsaw, it becomes the chainsaw, unless the player carries the chainsaw **and** has
   berserk.
2. In Doom II, if it is the shotgun and the player owns the super shotgun and doesn't carry it, it becomes the super shotgun.
3. If the player owns the weapon and doesn't already carry it, it becomes the next weapon. In the shareware game this doesn't work
   for the plasma rifle and the BFG.

Ammo doesn't matter here. The change itself happens when the weapon picture allows it (chapter 07).

### 9.6 Dead

1. The weapon pictures take their tic (chapter 07).
2. If the eye height above the feet is more than 6 units, it goes down by 1 unit. If it is then less than 6 units, it becomes 6
   units. The change of eye height becomes 0.
3. Player on ground is set as in §9.3 step 2.
4. Eye height and bob as in §9.4.
5. **Looking at the killer.** If the player has an attacker other than the own body, compare the angle from the body to the
   attacker with the body's angle. Let the difference be the first minus the second, unsigned. *Small* is `0x038E38E3`, almost 5°.
   - If the difference is less than *small*, or greater than 2³² − *small*: the body faces the attacker exactly, and the red flash
     counter goes down by 1 if it isn't 0.
   - Otherwise the body turns by *small*, counter-clockwise if the difference is less than 180°, else clockwise. The red flash
     stays.
6. Without such an attacker, the red flash counter goes down by 1 if it isn't 0.
7. If button 2 is set, the player now waits to be reborn. This also looks at the buttons of a special command, and the one for
   saving a game contains 2 (chapter 01). So saving while dead counts as pressing use.

Nothing else of §9.2 happens: powers and the pickup flash stand still, sector specials do nothing, and a button that was held
still counts as held.

### 9.7 Powers and flashes

Each counter below changes only if it isn't 0. In order:

1. Berserk goes **up** by 1. It shows how long ago it was taken.
2. Invulnerability goes down by 1.
3. Partial invisibility goes down by 1. When it reaches 0, the body loses the flag shadowed.
4. Light visor and radiation suit go down by 1. The computer map never ends.
5. The red flash and the pickup flash go down by 1.

Then the fixed light table is set. A power counts here as **showing** if more than 128 tics are left or if the remaining tics
modulo 16 are 8 or more. That makes it blink at the end.

| Case, first that fits | Fixed light table |
|---|---|
| invulnerable | 32 (inverted colors) if it is showing, else 0, even with a light visor |
| light visor | 1 (almost full brightness) if it is showing, else 0 |
| otherwise | 0 |

### 9.8 Extra bodies

If a map has several starts for the same player, each creates a body (§7.1). The last one is the player's body, and the commands
move only this one. The others are known as voodoo dolls. They also belong to the player, so:

- They pick up items for the player and pass damage on to the player (chapter 07), and they trigger lines as a player does
  (chapter 08).
- They slide along walls, and their slowing down looks at the player's command.
- When such a body steps up or lands hard, the player's eye moves (§4.2). When one comes to rest, the player's real body stops its
  walking animation (§4.1).

The starting values are given only at the first of these starts, because the player is alive afterwards. Step 6 and 7 of §7.1
happen for each.

## 10. Flags

This is what each flag does. "05" and the like name the chapter with the details. A flag comes from the type unless the table says
otherwise.

| Flag | Effect |
|---|---|
| pickup | An object that picks up items takes it when they touch (05, 07). When removed, it can come back (§3.2) |
| solid | Blocks others (05). Cleared when a monster becomes passable while dying (06), when a player dies (07), and when a corpse is crushed (05) |
| shootable | Can be damaged. Bullets and aiming find it, and blasts, crushers, missiles, charging souls and arriving teleports hurt it (05). Monsters give up a target without it (06). Cleared at death (07) |
| not in sector list | Isn't in its sector's list of objects, so it isn't drawn (05, 09) |
| not in blockmap | Others can't find it: it can't be touched, shot, blasted, crushed, or lifted by a moving floor. It can still move and hit others itself (05) |
| ambush | The monster waits until it sees its target (06). Set by option 8 of the map (§5.2, §8.1), cleared when the monster faces its target |
| just hurt | The monster will shoot back without hesitating (06). Set by damage that causes pain (07), cleared by that decision |
| just attacked | A monster first walks on before it attacks again (06). For a player: pulled forward for a tic (§9.2), set by the chainsaw (07) |
| hangs from ceiling | Is placed at the ceiling by §5.2 and §8. Only the flag in the type counts. It has no other effect; what keeps it up is no gravity |
| no gravity | Doesn't fall (§4.2). Cleared at death, except for the lost soul (07) |
| crosses ledges | May move over a drop of more than 24 units (05). Set at death (07) |
| picks up items | Takes pickups that it touches (05, 07) |
| no clipping | Passes through everything: position checks and moves always succeed, and it crosses no special lines (05). As a missile it doesn't explode at floor or ceiling (§4.2). Damage doesn't push it (07). For a player it follows the cheat (§9.2) |
| slides | No effect |
| floats | Moves up and down toward its target (§4.2), changes height to pass obstacles (06), may cross ledges (05), and isn't put on the floor after a step (06). Cleared at death (07) |
| teleporting | Moves skip the tests for a step up and for head room at its current z, and cross no special lines (05). No type has it, and no rule sets it |
| missile | Hits what it touches, except its shooter, passes over and under things, and ignores lines that block only walkers (05). It doesn't slow down, and explodes when blocked or at floor and ceiling (§4). Teleporters ignore it (08). Cleared when it explodes |
| dropped | Set on the item that a dying monster leaves (07). It gives less ammo (07), never comes back (§3.2), and disappears when crushed (05) |
| shadowed | Is drawn as a flickering shadow (09). Monsters aim badly at it (§6.2, 06). For a player it lasts as long as partial invisibility (07, §9.7) |
| no blood | Bullets make a puff on it, not blood (05) |
| corpse | Set at death (07). Can be raised by an arch-vile (06), and slides off ledges (§4.1) |
| adjusting height | Set while a floating monster changes height to pass an obstacle, cleared by its next free step (06). Meanwhile it doesn't float toward its target (§4.2) |
| counts as kill | Counts for the level's total of monsters (§5.2), and its death for the kills (07). It can come back (§8.1), and isn't placed in a game without monsters (§5.2) |
| counts as item | Counts for the level's total of items (§5.2), and for the player's items when taken (07) |
| charging | A lost soul in flight (06). It deals damage to the first thing that it touches, which ends the charge (05). It doesn't slow down or float, and floor and ceiling act as in §4.2. Damage takes its momentum away and causes it no pain (07). Cleared at death and when it has no x and y momentum (§4.1) |
| not in deathmatch | Isn't placed by the map in deathmatch (§5.2) |
| color | Two bits for the color of a player's clothes: 0 green, 1 gray, 2 brown, 3 red (§7.1, 09) |

## 11. Verification

- After loading a map in single player, the number of draws made so far is one for each object created, plus one for each thing
  other than a player whose first state has a duration above 0, plus the draws of light specials (chapter 08).
- A chain of states with duration 0 runs all its actions in one tic. If its last state is followed by state 0, the object is gone
  in the same tic.
- A missile launched by a monster in its turn has already moved twice at the end of the tic: the half step of the launch and its
  first turn.
- An object without a player on the floor, with x momentum of 10 units and free space, has raw `0x91000` after one tic. With raw
  `0xFFF` it has 0, with raw `0x1000` it has raw `0xE80`.
- An object that moves 30 units per tic west makes one attempt, and one that moves 30 units east makes two attempts of 15 units.
- An object that falls from rest has z momentum −2, −3, −4 units after its first three tics in the air, and starts to move in the
  second.
- A charging lost soul that meets the floor: compare the two versions in the table of §4.2.
- A corpse on nightmare makes draws for coming back only when the level clock is divisible by 32, and never before its step count
  is 420.
- A rocket fired at a sky wall vanishes without a sound. When it reaches a sky ceiling from below, it explodes.