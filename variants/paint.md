# Variant: Paint (shoot color, nobody dies)

**Builds on:** `variants/views.md`

You shoot paint. Floors keep it, monsters surrender when they are covered, and your own paint is where you hide, hurry and refill.

Everything of the variant Views applies too. Where this variant differs from chapters 01–16 or from Views, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option). A § without a chapter means a section of
this variant. Without the option `-view`, the game starts in third person.

There are two sides: **yours**, which is orange and shared by all players, and **theirs**, which is blue and belongs to the
monsters. Here *monster* means every object whose type has the flag counts as kill, and lost souls.

## 1. Winning

A level is won in one of two ways:

1. **You reach the end:** an exit, or anything else that completes the level in chapters 06 and 08.
2. **All monsters have surrendered.** This is checked after everything else in a tic (chapter 04 §1.1), if the level started with
   at least one monster. If no monster is left that hasn't surrendered, and the level has no Icon of Sin, a countdown starts at
   1050 tics. The text `ALL CLEAR` is shown, and below it `HOLD USE TO LEAVE`. In each later tic the countdown goes down by 1, and for
   each player the number of tics in a row with use pressed is counted, starting at 0. Both stand still while the level does. At 0, or when one of these numbers is 35, the
   level is completed as by a normal exit, unless it has already been completed in this tic. If a new monster appears, the
   countdown stops, the numbers for held use become 0, and it starts again at 1050 once that one has surrendered too. Until the end, every exit works as usual, also
   the secret one.

**Giving up.** A player who is stuck can start the level again. In a game that isn't a network game, a counter goes up by 1 in
each of the player's turns in which use and the button for diving (§5) are both pressed and the command isn't a special one.
Otherwise it becomes 0. This happens right before the list of §5. At 70 the player's life becomes "waiting to be reborn", so the
level starts again in the next tic, with the starting values (chapter 01 §5.1). The rest of the tic goes on as usual.

**At the start of every level** nobody dives, and the protection counter (§6), the counter for giving up and the numbers for held
use are 0.

## 2. Paint on the floor

### 2.1 Squares

The map is divided into squares of 16 × 16 units, with corners at multiples of 16. Each square is bare, yours or theirs. At the
start of a level all are bare. A square has one color, whatever the heights in it are, and keeps it when its floor moves.

Only squares **inside** the level can be painted. Take the point in the middle of the square, moved half a unit to the north. Go
east from it to the first line of the map. If two are equally near, take the one with the lower number. The square is inside if
this line has a side that faces the point. If there is no line, it isn't inside. Lines that run exactly east to west don't count.
A line through the point is at distance 0 and counts, and the point then lies to the west of it. This is worked out once, at the
start of the level, without rounding.

### 2.2 Splats

A **splat** has a place, a radius and a side. The place isn't rounded. A splat gives its color to every square that is inside the
level and

- whose middle is near enough: the square of the x difference plus the square of the y difference is at most the square of the
  radius, and
- whose middle can be reached: the straight way from the place to it crosses no line without a back side, and no line whose
  opening has a height of 0 or less.

A way crosses a line if the two ends of the line are on different sides of the way, and the two ends of the way are on different
sides of the line. A point exactly on it counts as on the right side. This is worked out without rounding. Other heights don't
matter: paint also runs down a ledge, and up.

Splats make no draws.

**When.** Every splat of an attack comes right **before** its damage: of bullets, blows, claws, charges, the arch-vile's blast and
BFG rays before the rule of damage, with the victim's place at that moment. The splat of an explosion comes right before step 1 of
chapter 04 §6.1, so before the blast, and that of a barrel right before its blast. The drips of a bullet come before the splat of
its hit, nearest first.

## 3. Your weapons

### 3.1 The tank

All weapons use one **tank** of paint. It is what chapter 07 calls bullets: at most 200, or 400 with a backpack. The other three
kinds of ammo stay at 0 and have no use. The starting values (chapter 04 §7.4) are a full tank of 200 instead of 50 bullets, the
BFG owned, and 0 for the storm meter, its points and the times covered (§6). All of these carry over to the next level, like the
weapons.

| Weapon | Paint per shot | Its splats |
|---|---|---|
| fist | 0 | radius 24, at the place 40 units in front of the player, at each blow |
| chainsaw, the **roller** | 1 | radius 48, at the place 40 units in front of the player, at each attack |
| pistol | 2 | radius 32 where the bullet hits |
| chaingun | 2 | radius 32 where the bullet hits |
| shotgun | 12 | radius 24 where each pellet hits |
| super shotgun | 24 | radius 24 where each pellet hits |
| rocket launcher | 20 | radius 128 where the rocket explodes |
| plasma rifle | 2 | radius 16 under the shot in each of its turns, radius 40 where it explodes |
| BFG, the **storm** | none, see §3.3 | radius 48 under the shot in each of its turns, radius 192 where it explodes, and radius 96 under each object hit by a ray |

- **Bullets drip.** A bullet or pellet from the pistol, shotguns and chaingun also makes splats of radius 16 on its way, at 64,
  128, 192 and 256 units from the middle of the player's body along the angle of the shot. Each is made only if its distance is
  at most the fraction of the hit point (chapter 05 §9) times the range. They come before the splat where it hits. A bullet that hits nothing
  makes only these.
- **Where it hits** is the hit point of chapter 05 §9, also if there is no puff because of the sky.
- In front of the player means along the body's angle, at the moment of the blow, before the body turns. If a line without back
  side or with an opening of 0 or less is in between, the place is the player's own.
- A missile that disappears in the sky (chapter 04 §4.1) doesn't explode and makes no splat there.
- A shot of the plasma rifle or the BFG without an owner still paints for you, but gives no points.
- The splats under a flying shot come once per turn, after step 1 of chapter 04 §4, if it still has the flag missile. Its launch
  makes none.
- The second attack of the chaingun and of the chainsaw needs paint too. With less than the weapon needs it does nothing: no draw,
  no sound, no splat. The chainsaw uses its paint at the start of chapter 07 §3.5.
- A barrel explodes with a splat of radius 128, yours if the attacker of its blast belongs to a
  player, else theirs.

### 3.2 An empty tank

If there isn't enough paint for a shot, the weapon doesn't fire, and no other weapon is chosen. Chapter 07 §2.5 applies only in
§3.3. Instead:

- **In the ready state** (chapter 07 §2.3 step 4): if fire wasn't marked as held, mark it and play `noway` from the body. Then go
  on with step 6. A held button fires as soon as there is enough paint, except with the rocket launcher.
- **When an attack is over** (chapter 07 §2.6): the count of shots without a pause becomes 0, and nothing else happens.
- Where chapter 07 checks the ammo without a shot, such as while reloading, nothing happens.

In none of these cases does the body's state change, and monsters hear nothing.

The tank fills up:

- by itself: by 1 in every tic in which the level clock is divisible by 16, and by 2 in every tic in which the player dives (§5)
- by small pickups (clip, shells, rocket pickup, energy cell): 20, and 10 if dropped. By boxes and the cell pack: 80. They are
  refused if the tank is full.
- by every weapon pickup except the BFG, also the chainsaw and also in network games: 40, and 20 if dropped. It is a success if
  the weapon was new or the tank wasn't full. In a cooperative game the rest of chapter 07 §4.2 still applies, so the weapon stays
  there.
- by every backpack: to the maximum.

The easiest skill and nightmare don't double anything. Getting paint never changes the weapon.

### 3.3 The storm

Every player has a **storm meter** from 0 to 100. Every time a splat turns a square into yours that wasn't, a player gets a point.
40 points make 1 on the meter, and the rest is kept. At 100 no more points are counted, and the text `STORM READY` appears once.
The point goes to the player who fired the shot or made the blow, and for barrels and surrenders (§4.1) to the attacker. The
splats of a BFG shot, of its rays, of surrenders caused by them, and those of §6 give none.

With less than 100 on the meter, the BFG counts as not owned wherever a weapon is chosen (chapter 01 §2.6, chapter 04 §9.5).
Firing it sets the meter and the points to 0, at the moment when the paint would be used. Right after its shot is launched, the
next weapon becomes the first one of the table of chapter 07 §2.5 that the player owns, without the BFG and without looking at
ammo. This replaces any other choice. The check of chapter 07 §2.6 then doesn't look at the ammo. If a player carries the BFG in
its ready state with less than 100 on the meter and no next weapon, the same choice is made
right before step 3 of chapter 07 §2.3.

A BFG pickup gives no paint. It is refused if the meter is 100. Otherwise the meter becomes 100 and the pickup is removed, also in
network games. In the shareware game nobody owns the BFG, a BFG pickup is refused, and the meter and its points stay 0.

## 4. Monsters

### 4.1 Surrender

Paint counts as damage, with all rules and numbers of chapter 07 §6, until the health of a monster is 0 or less. Then, **instead
of dying**, it surrenders:

1. Its health becomes 0. It loses the flags solid, shootable, floats, charging, no gravity and shadowed, and gets crosses ledges
   and the flag *surrendered*, `0x10000000`. Its height stays. Its momentum x and y become 0. Its target becomes none.
2. Credit as in chapter 07 §7 step 2. A lost soul doesn't count, as before.
3. It enters the pain state of its type, without that state's action, and stays in it: its remaining duration becomes −1. It plays
   its pain sound.
4. If a player is to blame: a splat of radius 64 at its place, yours.
5. It drops its item as in chapter 07 §7 step 6.
6. The rules for the last boss and for Commander Keen (chapter 06 §7.1) apply now. All with health 0 count as beaten.

From then on it stands there until the level ends. It falls to the floor if it was in the air, and moves along with floors.
Everything passes through it. It isn't a corpse, so no arch-vile raises it, step 4 of chapter 04 §4 is left out for it, also on
nightmare, and of the squeeze check (chapter 05 §12) only steps 1 and 2 apply to it.

A lost soul that has surrendered still counts for the pain elemental's limit of lost souls (chapter 06).

This holds whatever took the last health, also a crusher, an arriving teleport or another monster. The Icon of Sin, its cubes and
barrels stay as in the original.

A monster can surrender in the middle of its own attack, because a player who is covered (§6) pushes out what stands at the
start. It then stays in the pain state. The attack goes on, except for the rest of an arch-vile's blast after its 20 damage.

### 4.2 They paint back

| Attack | Splat, theirs |
|---|---|
| bullet or pellet | radius 24 where it hits |
| claw or bite that hits, charge of a lost soul that hits anything | radius 32 under the victim, or under what the charge hit |
| shot of an imp or cacodemon | radius 32 where it explodes |
| shot of a baron or hell knight, missile of a revenant | radius 40 where it explodes |
| shot of an arachnotron | radius 24 where it explodes |
| shot of a mancubus | radius 56 where it explodes |
| rocket of a cyberdemon | radius 128 where it explodes. A rocket without an owner makes none |
| blast of an arch-vile | radius 96 under the victim |

### 4.3 On your paint

A monster that doesn't float, and the middle of whose body is over a square of yours, is slow: where it takes a step (chapter 06
§4.1), its speed is half, rounded down, but at least 1. Charging and missiles don't change.

## 5. Moving on paint

Right before step 4 of the player's tic (chapter 04 §9.2), this happens in order:

1. The protection counter (§6) goes down by 1 if it isn't 0.
2. The square under the middle of the player's body is looked up. It counts as bare if the body's z is above its floor below.
3. It is decided whether the player dives. This holds until the player's next turn.
4. On theirs, the loss of health. When diving, the healing.
5. The tank gets 1 if the level clock is divisible by 16, then 2 if the player dives, up to the maximum.

| Square | Effect |
|---|---|
| bare | none |
| yours | the pushes of walking are 5/4 as strong |
| yours, diving | the pushes of walking are 7/4 as strong |
| theirs | the pushes of walking are half as strong. In every 16th tic of the level clock the health of player and body goes down by 1, if the player's health is above 50. This is no damage: no flash, no pain, no draw. A radiation suit prevents both |

Multiply the push before it is split into x and y, and round down.

**Fast movement.** For an object that belongs to a player, chapter 04 §4.1 also makes two steps if its x or y movement is less
than −15 units, with the same halves. Otherwise a fast player could jump over lines to the west and south without setting them
off.

**Diving.** A player dives in a tic if the button for diving is pressed, the square is yours, and the command isn't a special one.
The button is the value 64 of a command's buttons. Its key is `c`, in the new setting `key_dive`, and the right mouse button, in
the new setting `mouseb_dive`, which is 1. `mouseb_strafe` is −1 by default. Diving has no double click. This holds in all views.
While diving:

- **You can't shoot.** The fire button counts as not pressed. An attack that has already started goes on.
- **You heal.** In every tic in which the level clock is divisible by 8, the health of player and body goes up by 1 if it is below
  100.
- **You are hidden.** A monster that is 128 units or more away can't see you: wherever chapter 06 asks whether it sees you, the
  answer is no, without a check of the line of sight. If it has you as target, it also doesn't decide to shoot. It goes on walking
  toward you.
- You can still be hit.

## 6. When you are covered

A player never dies. If the player's health is 0 after step 4 of chapter 07 §6.2, steps 5 and 6 there still follow. Then comes the
list below, and steps 6 to 9 of chapter 07 §6 are left out. The frag counts as in chapter 07 §7, steps 2 and 3, in every kind of
game.

1. The protection counter becomes 105. While it isn't 0, the player can't be hurt: the rule of damage ends at chapter 07 §6.2 step
   2, whatever the amount.
2. A splat of radius 96 at the player's place, theirs.
3. The player gets 100 health and a full tank. Weapons, keys, armor, powers and the storm meter stay. The body gets 100 health and
   no target.
4. The body goes back to the player's own start by steps 2 to 7 of chapter 08 §9, with the start as the destination. The body's
   state and the weapon pictures don't change. Afterwards the checked object, the found heights, the ceiling line and the count of
   touched lines (chapter 05 §0.2) have the values from before.
5. A splat of radius 64 at the new place, yours.
6. The number of times the player was covered goes up by 1.

The level goes on, with its paint and its monsters. Sector special 11 ends the level as before.

**Deathmatch.** The place is a deathmatch start. Up to 20 times: one draw, and its remainder by the number of deathmatch starts
chooses one, then the position check for the body there. The first free one is taken, and after 20 failures the last one drawn.
Without any deathmatch start it is the player's own start.

**Several players.** Two bodies of players don't block each other while they overlap at the start of a move.

**Extra bodies** that some maps have for a player can't be hurt: for them the rule of damage ends before its step 1, without a
push or a draw.

## 7. Look

People judge the look by eye, as there are no reference pictures. The colors, sizes, numbers and times named here are exact. Patterns are free: the waves of edges,
spots, blotches, drops, the flag and the splashes on the screen.

Paint never hides what is there: the texture below stays visible. The numbers of colors here are those of `PLAYPAL`. Orange is 208
to 223 and blue is 192 to 207, both from light to dark.

- **Floors.** In a painted square, each pixel of the flat gets a color of the side instead: the lighter the color of the flat, the
  lighter the paint. The middle of the flat's range lands on 214 or 198. Then it goes through the light table as usual. The edges
  of painted areas are wavy, not square: look the color up at a place moved by up to 6 units, by a fixed pattern that depends only
  on the place in the map. A few small lighter spots make it look wet. Paint lies still on the floor when the view moves. This
  holds in all four views, and on floors with liquid too.
- **Walls.** Where a shot hits a wall, it leaves a round splat with a ragged edge, as wide as the one on the floor but at most 64
  units, with two or three drops running down. It covers only the part of the wall that was hit, and moves along when that part
  moves, such as a door. The newest 512 are kept. They are only for the eye and have no effect.
- **Monsters** show how much is missing: the share of their pixels that is orange is the share of health that is gone, in blotches
  that stay in place on the body. A monster that has surrendered is completely orange, with its shading, and holds up a small
  white flag on a stick above its head, 14 pixels wide, that waves slowly.
- **Shots and splashes.** Your shots, puffs and all blood from monsters are orange. The shots of monsters, and blood from players,
  are blue. The explosion of a rocket is a burst of the side's color. The states and draws of all these objects stay the same. No
  object shows blood or flesh: items of decoration that do are left out of the picture.
- **Diving.** The body isn't drawn. A flat round bulge in the paint, 32 units wide, shows where you are, with a wake when you
  move. In first person the eye sinks to 12 units above the floor within 8 tics, and the weapon isn't drawn. This is only for the
  eye; the eye height of chapter 04 doesn't change.
- **Covered.** When you are covered, blue splats cover the screen and run off it within 35 tics. The red flash becomes a blue one:
  where chapter 10 would show a red palette, the picture gets the same strength of blue.
- **Automap.** The painted squares that the player knows (Views §4) are filled in their color, below the lines.

**On the screen.** At the upper right, in the small font, three lines: `PAINT` with the share that is yours in percent, `LEFT`
with the number of monsters that haven't surrendered, and `STORM` with the meter. In the status bar the tank stands where the ammo
was, with every weapon, also with the fist.

**Share.** It is the number of squares of yours × 100 ÷ the number of squares inside the level, rounded down.

**Intermission.** The row for kills counts surrenders. Below the secrets comes one more row, `PAINTED` in the small font and the
share in percent, which counts up like the others, after the secrets. This row is only on the page for a single player.

**Sound.** All sounds stay as they are, except that `slop` and the death sounds of monsters are never played.

## 8. Recordings, saved games and the state check

Recordings keep their format, because diving is part of a command. Saved games also hold all squares and all numbers of this
variant. Wall splats aren't saved.

The state check gets one more section, **K**, written between T and ALL as ` K=` and eight digits. ALL then also contains the
checksum of K, after that of T. K contains:

1. the number of squares inside the level, the number that is yours, the number that is theirs
2. the countdown of §1, or −1 if it isn't running, also at the start of a level
3. for each of the four player numbers that is in the game: storm meter, points toward the next 1, whether the player dives,
   protection counter, times covered, the counter for giving up, the number of tics in a row that use was held during the
   countdown
4. every square, row by row from south to north and from west to east: 0 bare, 1 yours, 2 theirs. Columns run from ⌊lowest x ÷ 16⌋
   to ⌊highest x ÷ 16⌋ of the end points of all lines, and rows likewise with y

## 9. Verification

- The share is 0 at the start of a level. After a shot at the floor or a wall nearby, it isn't less than before.
- A splat next to a thin wall doesn't reach the floor behind it. When a door is open, it does reach through.
- An imp hit by paint until its health is 0 stands still with a flag, can be walked through, and stays counted once. A cacodemon
  sinks to the floor.
- On a map with a single monster: after it surrenders, the level ends 1050 tics later, or as soon as the player has held use for a
  second.
- With an empty tank, diving fills it in 97 or 98 tics, depending on the level clock.
- A player who dives and runs west over a line that ends the level ends it, every time.
- A diving player with an imp 300 units away and in plain sight isn't shot at. At 100 units it can be.
- At health 0 the player stands at the start with 100 health, and the paint is still there.
- Recordings made with this variant give the same state lines in all four views.
