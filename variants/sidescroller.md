# Variant: Side-scroller (each level is one long way from the start to the exit, seen from the side)

The player runs and jumps along one route through the map, from the start to the exit, and sees the level from the side as a cut
through its floors and ceilings. Monsters still move freely in the map and come to the route.

This variant changes the game. Where it differs from chapters 01–16, **this variant wins**; everything it does not mention stays
as specified there. It always applies (no option). A § without a chapter means a section of this variant.

**The game state is affected**: the player's body moves only on its route (§2), can jump, uses lines and aims by new rules (§3,
§4), and every player owns the three keycards. Monsters, missiles, items, damage, doors, lifts and all other rules are unchanged.
Nothing in this variant makes a draw.

## 1. The route

**Maps may be redesigned.** Not every map has a way that works from the side: a door opened by a far switch, a lift that starts raised,
or a bar that lowers elsewhere can stop the route. A build may therefore change maps for the side view, which is **free**: move, add
or remove lines, sectors and things, or give a map a route of its own. Each changed level must keep its kinds of monsters and items,
its keys and exits, the order of the levels, and must be possible to finish from the start. A map that isn't changed gets its route by
§1.1 to §1.5. A build says which maps it changed.

A route is made for a player's body from its place: when a body becomes a player's body after the things of a level are placed,
when a player is reborn, and after the body teleports (§2.5). It is made from the map as it is at that moment.

### 1.1 Squares

The map is divided into squares of 16 × 16 units, with corners at multiples of 16. A point on a border belongs to the square east
or north of it. A square is **open** if the square of 32 × 32 units around its center touches no line without a back side and no
line with flag 1 (blocks everything), by the rule for touching a line of chapter 05 §3.3. The **start square**, which contains the
place the route is made from, always counts as open.

### 1.2 Steps

From an open square, a **step** goes to one of its 8 neighbors. They are tried in this order: east, north-east, north, north-west,
west, south-west, south, south-east. A step is possible if

- the neighbor is open,
- the straight way between the two centers crosses no line without a back side and no line with flag 1. A way crosses a line if
  the line's ends lie on different sides of the way (chapter 05 §1.2) and the way's ends on different sides of the line (chapter
  05 §1.1), and
- for a diagonal step, the two squares that share a side with both are open too.

A step costs 16, or 23 if it is diagonal. It costs 1024 more if the floor of the sector at the neighbor's center (chapter 05 §1.3)
is more than 69 units above the floor of the sector at this square's center. 69 units is as high as a jump reaches (§2.2).

**Teleport step.** If the way crosses a line with special 39 or 97, this square's center lies on that line's front, and the
teleport of that line (chapter 08 §9 step 1) has a destination at this moment, the step is a teleport step. Of several such lines
the one with the lowest number counts. The neighbor and, for a diagonal step, the squares beside it need not be open; the way must still cross no blocking line. It leads to the square that contains
the destination, which counts as open. It costs 16 or 23, without the extra 1024.

### 1.3 Goal

A square is an **exit square** if it is open and the square of 64 × 64 units around its center touches a line with special 11 or
52 (chapter 05 §3.3), or if its center lies in a sector with special 11. It is a **secret exit square** if the same holds with the
specials 51 and 124. A square is **reachable** if a chain of possible steps leads to it from the start square.

The **goal** is the set of reachable exit squares. If there is none, it is the set of reachable secret exit squares. If there is
none either, the goal is the one reachable square that has the highest least cost from the start square, and of equal ones the
one farther south, then farther west. Such a route leads **nowhere**.

### 1.4 Choosing the route

Let the cost of a square be the least total cost of a chain of possible steps from it to any square of the goal. The route starts
at the start square. From a square that isn't in the goal, it takes the first step, in the order of §1.2, whose cost plus the cost
of the square it leads to equals the cost of this square. It ends at the first square of the goal. A teleport step ends the route
at once: its last point is the center of the neighbor that the step goes toward, and the route leads nowhere.

The **points** of the route are the place it was made from, then the centers of its squares in order. If the place is the start
square's center, it is the first point only once.

### 1.5 Route position

Between two points lies a **piece**. A step to the east, north, west or south is a piece of 16 units in that direction. A
diagonal one is raw 1482910 long. The first piece, from the place to the start square's center, has the distance of chapter 02 §6
and the angle of chapter 02 §5. The angles of the other pieces are exact multiples of 45°, east being 0.

The **route position** goes from 0 at the first point to the route's **length** *L*, the sum of all pieces, at the last point. The
point at position *s* lies on the piece where *s* is at least the piece's start and less than its end, or is the last point if *s*
is *L*. With *d* the distance into the piece, it is the piece's first point plus:

| Piece | x and y |
|---|---|
| east, north, west, south | *d* on that axis |
| diagonal | *d* ⊗ 46341 on each axis, with the signs of its direction |
| the first piece | *d* along its angle (chapter 00) |

## 2. Moving on the route

Each player has a route, a **route position**, a **route speed** (like a momentum, raw), a **facing**, forward or backward, and
whether **jump is held**. When a route is made, the position and speed are 0, the facing is forward and jump counts as held.

The player's body always stands at the point of its route position. Its x and y momentum stay 0. Extra bodies of a player (chapter
04 §9.8) aren't on the route and move as before.

When a player gets a body, the player gets the blue, yellow and red keycards. Locked doors on the route need no key search.

### 2.1 The command

Sideways is the movement on the route: positive is forward, toward the end. Forward and turn are 0 when a command is made, and the
game ignores them. The button 64 is **jump**. Any value of a command is allowed.

### 2.2 Walking and jumping

This replaces the player's walking (chapter 04 §9.3):

1. If sideways is above 0, the facing becomes forward; below 0, backward.
2. The body's angle becomes the **facing angle**: the angle (chapter 02 §5) from the body to the point of the route 64 units ahead,
   or behind when facing backward, but not beyond the first or last point. If that point is the body's own place, the angle stays.
3. Player on ground is decided as before.
4. On the ground the route speed gets raw sideways × 2048 added, then it is limited to −30 to +30 units. In the air it gets raw
   sideways × 512, then it is limited to −16 to +16 units.
5. If sideways isn't 0 and the body is in state 149 (`player`), it enters state 150 (`player chase 1`).
6. If jump is pressed and the command isn't a special one: if jump isn't held and player on ground is yes, the body's z momentum
   becomes 9 units. Jump now counts as held. If jump isn't pressed, it counts as not held.

A jump rises 45 units, so with the 24 units of a step (chapter 05 §4.1) the body gets onto ledges up to 69 units high.

**The chainsaw's pull** (chapter 04 §9.2 step 2) sets sideways to 100 when facing forward and −100 when facing backward, forward
and turn to 0, and jump to not pressed.

### 2.3 The route move

In the body's turn, this replaces the sideways movement (chapter 04 §4 step 1, §4.1). It happens if the route speed isn't 0.

1. The route speed is limited to −30 to +30 units.
2. The aim is the route position plus the route speed, limited to 0 to *L*.
3. The way there is gone in parts. A part ends at the aim, at the end of the piece it is in, or 15 units from its start, whichever
   comes first. For each part, the body tries to move to the point at the part's end (chapter 05 §4), and crosses lines as usual
   (chapter 05 §4.3). If that works, the route position becomes the part's end. If it fails, the route speed becomes 0 and the
   remaining parts are left out. The body never slides along a wall. If the body teleported in this part, the rest of the route move, also step 4 and 5, is left out.
4. If the route position is now 0 or *L* and the speed points beyond it, the speed becomes 0.
5. Slowing down as in chapter 04 §4.1, with the route speed in place of x and y momentum: the first row that fits of "no momentum"
   mark, z above its floor below, between −1/16 and +1/16 unit with sideways 0 (including the change of state), and otherwise ×
   raw `0xE800`.

During a route move, the bodies of other players never block the move. They are ignored as if they weren't solid.

### 2.4 Pushes

Where damage would push the body (chapter 07 §6.1), the route speed gets the strength ⊗ the cosine of the direction of the push
minus the angle of the piece that the body is on (chapter 00). The body's x and y momentum stay 0.

### 2.5 Teleports and the end of the route

When the body teleports (chapter 08 §9), a new route is made from its new place (§1). Teleports are one way: the old route is
gone.

When a route move brings the body to the last point of a route that leads to an exit square, the level is completed, as by the
normal exit (chapter 08 §2.5 *Exits*). For a route to a secret exit square it is the secret exit. On a route that leads nowhere,
the end does nothing.

Lines along the route work as usual: the body crosses a line where its route crosses it, and walk-over doors, lifts, stairs,
traps and exits do what chapter 08 says. Lines beside the route are never crossed. A door, raised floor or lift that is in the way
stops the body until it opens or moves.

## 3. Using

This replaces how a player finds the line to use (chapter 05 §10). When use is pressed and wasn't held, these lines count:

- the line's special has an effect when used (the use columns of chapter 08 §2, with direct doors),
- the body's center is on its front (chapter 05 §1.1), and
- the square of 128 × 128 units around the body's center touches it (chapter 05 §3.3).

The player uses the one whose middle is nearest to the body's center (chapter 02 §6), as in chapter 08 §1.2. The middle is the
average of its two ends, halved rounding down. Of equally near ones, the one with the lower number counts. If no line counts,
nothing happens, without a sound.

## 4. Shooting

The player shoots at the nearest thing on the route in front. Right before the aiming of every player attack (chapter 07 §3.3
step 6, each of the chaingun's two shots, the fist and chainsaw before their spread, and chapter 04 §6.2 step 1 for rockets, plasma
and BFG shots), the body's angle becomes the angle (chapter 02 §5) from the body to its **target**, or the facing angle if there is
none. Then chapter 07 and 04 go on unchanged, with their aims, slopes and spreads.

The target is the nearest object (chapter 02 §6) of those that meet all of these, and of equally near ones the first in order of
creation:

- it is shootable and has health above 0,
- it isn't the player's own body, isn't a barrel, and isn't a player's body unless it is a deathmatch,
- it is at most 1024 units from the body (chapter 02 §6),
- its center is at most 128 units in x and in y from some point of the player's route,
- the angle to it differs from the facing angle by less than 90°, either way, and
- the body can see it (chapter 05 §13).

## 5. Monsters, missiles and other players

Monsters and missiles are not bound to the route. They move, see, chase and shoot on the map as in chapters 04 to 06, and a
player's shots fly on the map from the body to the target.

In a network game every player has an own route, made from the own start, and in deathmatch from the deathmatch start.

## 6. Controls

This replaces steps 2 to 5, 9 to 11 and 14 of chapter 01 §2.5. Run, chat letter, fire, use, weapon, the limit, pause and save
stay.

| Control | Effect |
|---|---|
| `key_right`, `key_straferight`, joystick right | forward on the route |
| `key_left`, `key_strafeleft`, joystick left | backward on the route |
| `key_up`, joystick up, the mouse buttons for strafe and for forward | jump |
| `key_down`, `key_strafe`, mouse movement, double clicks | nothing |

Forward and backward together give 0. The speed is 25 walking and 50 running, changed by turbo (chapter 01 §1.2).

## 7. The picture

### 7.1 The screen

The screen has 640 × 400 pixels. The level fills rows 0 to 335, whatever view size is set. Below it is the status bar. Status bar,
messages, menus and everything else from chapter 10 are drawn as on the screen of 320 × 200, and each of their pixels becomes 2 × 2
pixels. A melt works on the enlarged pictures. Each picture is drawn new from black and with the whole status bar. There is no view
border, and the pause sign stands where it does at view size 10. The weapon isn't drawn. The automap, intermission, finale and
title pages are unchanged. For the automap, each picture marks as seen exactly the lines that the picture of chapter 09 would draw
at that moment.

The picture must look as described here. Rounding is free, as long as straight edges look straight, textures don't swim and
neighboring surfaces have no gaps. It must reach at least 35 pictures per second.

**Brightness** doesn't depend on distance. The light table is 31 − 2 × *q*, where *q* is ⌊sector light ÷ 16⌋ plus the extra light,
limited to 0 to 15. A fixed light table (chapter 04 §9.7) replaces it for everything but the sky, and full-bright states use 0.

### 7.2 Camera

The picture follows the viewed player along the route at 3/4 pixel per unit. Column *x* shows route position *c* + (*x* − 320) ×
4/3, where *c* is the viewed player's route position. Row *y* shows the height *h* + (240 − *y*) × 4/3. The height *h* follows the
viewed body's floor below: in each tic by a quarter of the difference, but at least 4 units or the whole rest, and it is never more
than 64 units away from the body's z. At the start of a level, after a teleport and when the viewed player changes, it is there at
once.

### 7.3 The cut through the level

A column whose route position is below 0 or above *L* is black. Otherwise take the point of the route there, and the sector at it
(chapter 05 §1.3), with floor *F* and ceiling *C*. Within the column, a pixel at height *z* shows:

| Height | Shows |
|---|---|
| below *F* | the ground: the sector's floor flat, with its column the route position in whole units and its row *F* − *z* in whole units, both remainder by 64 |
| *C* or above | the sector's ceiling flat in the same way, with row *z* − *C*. If the ceiling is the sky (`F_SKY1`), the sky |
| from *F* to below *C* | the back wall |

Flats use the sector's light and are animated as in chapter 08.

**Back wall.** From the point, go straight along the angle of its piece + 90° (the left of forward), at most 1024 units. The wall
for the pixel is the first line on the way that has no back side, or behind which *z* is below the floor or at or above the
ceiling. It shows the middle, lower or upper texture of the side facing the point, as chapter 09 places that texture on the line,
with the texture's column from the distance along the line from its first end, and with the textures repeating by their own height.
Its light is that of the sector in front of it, 8 light tables darker, at most 31. An upper part between two sky ceilings shows
the sky. Without a line within 1024 units, or without the texture, the pixel is black.

**Sky.** The sky texture of the map (chapter 01) is stretched over rows 0 to 335: row *y* shows its row ⌊*y* × 128 ÷ 336⌋, and its
column is ⌊(*x* + *c* × 3/8) ÷ 2⌋ in whole units, remainder by its width, so it moves at half the speed of the level. It has light
table 0.

### 7.4 Objects

An object is drawn if its center is at most 128 units in x and in y from some point of the viewed player's route. It takes the
route position of the nearest such point, by the larger of the x and y differences, and of equal ones the lower position. Its place
on the screen is that route position and its z. It stands upright at 3/4 pixel per unit, placed with the offsets of its picture
as in chapter 09 §8.2. Which of the eight pictures it shows follows chapter 09 §8.1, where the angle from the eye to the object is
the angle of that point's piece + 90°.

Objects are drawn over the cut, never hidden by it. Those farther along the angle of their piece + 90° are drawn first; of equal
ones the first in order of creation. The viewed player's body comes last. Shadowed objects darken the pixels behind them in their
shape (light table 6), players have their colors (chapter 09 §12.2), and a muzzle flash shows as the body's own attack picture.

### 7.5 Over the picture

- **Target mark.** If the viewed player would have a target now (§4), a square of 4 × 4 pixels in the brightest white marks its
  center. It is worked out without changing any result. A dead player has none.
- **Route bar.** Rows 4 and 5, columns 32 to 607: the share of the route already gone, route position ÷ *L*, in light grey from the
  left, the rest in dark grey.
- **Automap.** The viewed player's route is drawn as a line of 1 pixel in `PLAYPAL` color 231 (yellow), over the lines of the map and
  under the players.

**Sound.** Left and right (chapter 11) are worked out as if the listener faced the angle of its piece + 90°, so what lies ahead on
the route is heard from the right.

## 8. Recordings, network games and saved games

**Recordings** keep the format of chapter 12, with version byte 111. Forward and turn are recorded as 0. Playing a recording whose
version byte isn't 111 with `-playdemo` or `-timedemo` is the fatal error of chapter 12 §1.4, which names 111 as expected. In the
title loop (chapter 01 §7) such a recording, also `DEMO1` to `DEMO4` of the game file, is skipped: its step ends at once, and the
next step follows at the start of the next tic.

**Network games.** The setup packet (chapter 01 §10.6) holds the version 111.

**Saved games** have the text `version 111`; with any other text, loading ends as in chapter 12 §6.1 step 2. After the movers and
before the last byte `0x1D` comes, for each player in the game in order of number and without alignment:

| Size | Content |
|---|---|
| 4 | route speed, raw |
| 4 | route position, raw |
| 1 | facing: 0 forward, 1 backward |
| 1 | jump held: 0 no, 1 yes |
| 1 | the route leads to: 0 nowhere, 1 an exit square, 2 a secret exit square |
| 4 | number of points *n* |
| 8 × *n* | each point: x, then y, raw |

Loading takes these values; the route isn't made anew.
