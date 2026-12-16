# 05 — Movement, collision, shots and sight

Where an object may stand, what it touches on the way, how a player slides along a wall, what a shot or the use button
reaches, whom a blast hurts, what a moving floor or ceiling does to objects, and who can see whom.

Everything here decides the game state. The order in which cells, lines and objects are visited decides which item is
picked up first, which line acts first and which random number an effect gets. So the order is part of the rules.

## 0. Basics

### 0.1 Notation

- **a ⊗ b** is fixed-point multiplication and **a ⊘ b** fixed-point division, both from chapter 02. The multiplication rounds down.
  The division cuts off toward zero and gives the largest or smallest number if the result is too big, also when dividing by 0.
  So no rule here fails when a distance is 0.
- All sums, differences and products wrap at 32 bits (chapter 00).
- **⌊a / n⌋** is a raw number divided by *n*, rounded down, also for negative numbers.
- **Whole units** of a number are ⌊raw / 65536⌋.
- "Between" or "inside" never includes the border unless the text says so.
- Line flags have the numbers of the map file: 1 blocks everything, 2 blocks monsters, 4 is two-sided.
- A line **has a back side** if its second side number in the map isn't −1. That isn't the same as the flag two-sided, and the
  rules below say which of the two counts.

### 0.2 Results that later rules read

Some rules leave results behind. There is only one set of them for the whole game, and the latest rule that sets one wins,
whichever object it was about. They keep their values from tic to tic and from level to level. When the program starts they are 0 or none.

| Result | Set by |
|---|---|
| checked object | the position check (§3) and the teleport placement (§5): the object it is made for |
| found floor, found ceiling, found low floor | the same two |
| ceiling line: the line that last lowered the found ceiling, or none | the same two |
| touched lines and their count | the same two; the count also by crossing lines (§4.3) and by a monster that uses them (chapter 06) |
| would fit (yes or no) | an attempted move (§4) |
| last opening: lower edge, upper edge | every rule of this chapter that uses the opening of a line with a back side (§1.5), except sight (§13; in version 1.2 sight sets it too, chapter 16 §16.5.9), and the spreading of noise (chapter 06). Rules of other chapters and the picture don't set it |
| last shot range | aiming (§8) and shots (§9) |
| last aimed object | aiming |

**Checks within checks.** Damage can wake a monster, and a waking monster can take a step at once (chapters 06 and 07). If that
happens during a position check, the step's own position check overwrites the results above, even if the step fails. If the step works, it also leaves
the count of touched lines at −1 (§4.3). Rules that run afterwards use the new values. This is an original mistake that must be kept, and §3.2 and §12 depend on it.

### 0.3 Draws

Only these rules here make draws: a lost soul or missile that hits something (§3.2), puffs and blood (§9), and the blood of
crushing (§12). Damage, pickups and line specials make the draws of chapters 07 and 08. Nothing else in this chapter draws.

## 1. Lines, sides and openings

Every line has a first point and two **lengths**: second point minus first point, in x and in y, with sign. A line is
**vertical** if its x length is 0, otherwise **horizontal** if its y length is 0, otherwise diagonal. It is **rising** if both
lengths have the same sign, otherwise **falling**. Its **box** reaches from the smaller to the larger x and y of its two points.

There are four slightly different tests for the side of a point. They disagree for points on the line or very near to it, so
use the one that a rule names. All treat the line as endless.

### 1.1 Side of a line

For vertical and horizontal lines:

| Line | Point | Side |
|---|---|---|
| vertical, y length above 0 | x at most the line's x | back |
| | x above it | front |
| vertical, y length below 0 | x at most the line's x | front |
| | x above it | back |
| horizontal, x length above 0 | y at most the line's y | front |
| | y above it | back |
| horizontal, x length below 0 | y at most the line's y | back |
| | y above it | front |
| both lengths 0 | anywhere | front |

For diagonal lines, take the point's offset from the line's first point and compare two products:

- product A = (y length in whole units) ⊗ (x offset)
- product B = (y offset) ⊗ (x length in whole units)

The point is in **front if B is less than A**, otherwise on the back. So a point exactly on a diagonal line is on its back.
"In whole units" means that the plain whole number is used as a raw number.

### 1.2 Side of a trace

A trace (§7) and an object's diagonal (§7.2) are lines given by a start and two lengths. For these, and for a map line where a rule asks for
this test, vertical and horizontal lines follow the table of §1.1. For diagonal ones:

1. Count how many of the four numbers x length, y length, x offset and y offset are negative. If the count is odd, the point is on the back
   if exactly one of y length and x offset is negative, otherwise in front.
2. Otherwise compare A = ⌊y length / 256⌋ ⊗ ⌊x offset / 256⌋ with B = ⌊y offset / 256⌋ ⊗ ⌊x length / 256⌋. The point is in
   front if B is less than A, otherwise on the back.

### 1.3 Subsector of a point

The map file holds a tree of dividing lines (chapter 03). Start at its last entry. Find the side of the point, go to the
front or back branch, and repeat until the branch is a subsector. If the map has no dividing lines, it is subsector 0.

The side test is that of §1.2 with one change: in step 2, use the products A and B of §1.1.

The sector **at** a point means the sector of its subsector.

### 1.4 Crossing fraction

The crossing fraction tells how far along a trace another line crosses it: 0 at the start of the trace, raw 65536 at its end. Both
are treated as endless, so it can be negative or above 65536. Let the trace start at (*x*, *y*) with lengths *p* and *q*, and
the other line start at (*u*, *v*) with lengths *r* and *s*. The fraction is

(⌊(*u* − *x*) / 256⌋ ⊗ *s* + ⌊(*y* − *v*) / 256⌋ ⊗ *r*) ⊘ (⌊*s* / 256⌋ ⊗ *p* − ⌊*r* / 256⌋ ⊗ *q*)

If the divisor is 0, the fraction is 0.

### 1.5 Opening of a line

For a line with a back side, the **upper edge** is the lower of the two sectors' ceilings, the **lower edge** is the higher of
their floors, and the **lower floor** is the lower of their floors. The **opening height** is upper edge minus lower edge and can be negative.

A line without a back side has an opening height of 0. Its edges aren't calculated: a rule that reads them gets the **last
opening**, the edges of the line looked at most recently by anyone. This is an original mistake that must be kept. It matters only for
lines that are flagged two-sided but have no back side.

## 2. Blocks and object lists

The level is covered by the blockmap, a grid of blocks of 128 × 128 units. This chapter calls a block a **cell**, because "blocks" is also what walls do. Its origin, its number of columns and rows, and the list of lines for each
cell come from the map file (chapter 03). The column of a point is its x minus the origin's x, divided by 128 units and
rounded down; the row is the same with y. Positions left of or below the origin give negative numbers. A cell outside the grid contains nothing.
Cells are numbered row × columns + column.

**Lines of a cell** are visited in the order of the cell's list. The list is used as stored, including its first entry. That entry is
normally 0, so **line 0 belongs to every such cell**. This is an original mistake that must be kept. Within one position check, one
trace or one sight check, every line is tested at most once, the first time it comes up.

**Objects of a cell.** An object belongs to the one cell that contains its center, however large it is.

- **Linking** puts an object at the **front** of two lists: the objects of the cell and the objects of the sector at its position. So the most recently linked object is
  visited first. An object with the flag "not in blockmap" has no cell, one with "not in sector list" isn't in a sector's list. An object
  outside the grid isn't in any cell and can't be hit or touched. Linking also stores which subsector and sector the object is in,
  for every object.
- Every successful move, teleport and creation links the object anew, even if it stays in the same cell.
- When a cell's objects are visited, the next one is looked up only **after** the current one was dealt with. It is whatever object now follows the
  current one in the list that the current one is in. If the current object was just linked to another cell, the visit goes on with
  the objects behind it there. If it was linked anew in the same cell, it is now at the front, and the objects behind it are visited again.
  If it was removed, the visit goes on with the object that followed it when it left. If it moved to a place outside the grid, the visit of this cell ends.
- Objects are not remembered as visited. They can come up more than once.

## 3. Position check

A position check asks whether an object could stand at a place. The place need not be where it is now. The check doesn't move the object, but it has side
effects: items are picked up, and missiles and charging lost souls hit. Moves make this check, and so do height adjustments (§12), monsters that come back to
life, arch-viles and players' starting places (chapters 04 and 06).

The object's **square** reaches from its place by its radius to each side.

### 3.1 Course

1. The object becomes the checked object. Found floor and found low floor become the floor height of the sector at the place, found
   ceiling its ceiling height. The ceiling line becomes none and the count of touched lines 0.
2. If the object has the flag "no clipping", the place is free. Nothing else happens.
3. **Objects.** Widen the square by 32 units on each side. Go through the cells from the one that contains its low edge to the one
   that contains its high edge, on each axis: columns from low to high and, within each column, rows from low to high. Test every object (§3.2).
   The first one that blocks ends the check: the place is blocked, and no line is tested.
4. **Lines.** Go in the same order through the cells from low to high edge of the square itself. Test every line (§3.3).
   The first one that blocks ends the check: the place is blocked. Heights and touched lines found until then stay.
5. Otherwise the place is free.

A border between two cells belongs to the higher cell. Because objects come before lines, an item can be picked up through a wall and
also if the move then fails.

### 3.2 Touching another object

An object is ignored if any of these is true:

- it has none of the flags solid, pickup and shootable;
- its distance from the place, in x or in y, is at least both radii together;
- it is the checked object itself.

Height plays no role, except for missiles: you can't walk over or under anything, and items are picked up at any height.
Otherwise the first of these cases that applies counts. The first two are about the flags of the object being checked, the last two about the other object.

**Charging.** A lost soul in its charge hits whatever it touches, also an item or a decoration. Damage is roll 8 × its type's damage, with the lost soul as
both cause and attacker. After that the checked object loses the flag charging, its momentum x, y and z become 0, and it enters its type's
first state. The place is blocked. The checked object is normally the lost soul. But if the damage woke the victim and the victim tried to take a step, the
checked object is now the **victim** (§0.2): it is stopped and sent back to its own first state, and the lost soul keeps its charge
for now. An original mistake that must be kept.

**Missile.** In this order:

1. If the missile's bottom is above the object's top, or its top is below the object's bottom, the object is ignored. Equal
   heights count as a hit. Top is z plus the current height.
2. If the missile has a shooter (its target) and the object is of the same type as the shooter, or one of them is a baron and
   the other a hell knight: the shooter itself is ignored. If the object isn't a player, the place is blocked without
   damage and without a draw. A player's missile does hurt another player. A patch can switch on infighting (chapter 15); then this step only ignores the shooter.
3. If the object isn't shootable, the place is blocked if it is solid. Otherwise it is ignored.
4. Otherwise it takes damage roll 8 × the missile type's damage, with the missile as cause and its shooter as attacker. The place is blocked.

**Pickup.** If the other object has the flag pickup: if the checked object had the flag "picks up items" when the check
began, it touches the item (chapter 07). The place is blocked if the item was solid before that.

**Anything else.** The place is blocked if the other object is solid.

### 3.3 Touching a line

A line is touched if the square overlaps the line's box by more than a common border (right edge above the box's left, left edge below the box's right, and
the same with top and bottom) and, for a diagonal line, two opposite corners of the square lie on different sides (§1.1). For a rising
line these are the top left and bottom right corners, for a falling line the top right and bottom left ones.

For a touched line:

1. Without a back side it blocks.
2. Unless the checked object is a missile, a line with flag 1 blocks. A line with flag 2 also blocks, if the object doesn't belong to a player.
3. Otherwise take its opening. If the upper edge is below the found ceiling, it becomes the found ceiling, and this line
   becomes the ceiling line. If the lower edge is above the found floor, it becomes the found floor. If the lower floor is below
   the found low floor, it becomes the found low floor.
4. If its line special isn't 0, it is added at the end of the touched lines and the count goes up by 1. With more than 8 touched lines, §14.1 applies.

## 4. Moving

### 4.1 May it move?

An attempt to move an object to a place goes as follows. If it fails, the object stays where it is with all its values,
apart from the side effects of the position check.

1. "Would fit" becomes no.
2. Make the position check for the place. If it is blocked, the move fails.
3. An object with the flag "no clipping" skips the rest of this list and moves. "Would fit" stays no.
4. If found ceiling minus found floor is less than the object's height, the move fails.
5. "Would fit" becomes yes.
6. The move fails if found ceiling minus the object's z is less than its height: it would have to come down first.
7. The move fails if found floor minus the object's z is more than 24 units. A step of exactly 24 units is allowed.
8. The move fails if found floor minus found low floor is more than 24 units, unless the object has the flag "crosses ledges" or "floats".
   So monsters don't walk off high ledges.

Rules 6 and 7 don't apply to an object with the flag teleporting.

### 4.2 The move

The object leaves its lists. Its floor below and ceiling above become the found floor and found ceiling, its x and y the place,
and it is linked there. Its z doesn't change here. Chapter 04 lifts or lowers it later.

### 4.3 Crossing lines

Unless the object has the flag teleporting or "no clipping", the touched lines are now checked, **from the last touched to the first**. For each:

1. The count of touched lines goes down by 1.
2. If the object's current position and its position before the move are on different sides of the line (§1.1), and the line
   special isn't 0 at this moment, the object crosses it: the rule for walking over lines in chapter 08 applies, with the side
   that the object came from.

When the count is 0 and nothing is left to check, it is lowered once more. So after every successful move of such an
object the **count of touched lines is −1**, also if it touched none.

A teleport placement that a crossed line tries to make sets the count to 0, even if the placement fails (§5). Then the remaining touched lines are not
checked, and the count again ends at −1.

If the move fails, the count stays as the position check left it. That is 0 or more, except after a check within the check (§0.2), which can leave −1. The same is true for a successful move of an object
with the flag teleporting or "no clipping". It is not reset at the start of a level, and is 0 when the program starts. The state check reads it (chapter 14).

## 5. Teleport placement

This puts an object directly at a place (chapter 08 says when). Walls, heights and the flag "no clipping" play no role.

1. Do step 1 of the position check (§3.1) for the place.
2. Go through the cells of the widened square in the same order as in §3.1 step 3. Ignore an object that isn't shootable, whose distance in x or in y is at
   least both radii together, or that is the arriving object itself. Anything else is in the way:
   - If the arriving object doesn't belong to a player and the map number isn't 30, the placement fails at once. The object stays where it
     was. The number 30 counts in every game.
   - Otherwise the object in the way takes 10000 damage, with the arriving object as cause and attacker. The search goes on.
3. The object moves as in §4.2, with the floor and ceiling of the sector at the place. No lines are crossed, and the count of touched lines is 0.

Its z doesn't change here.

## 6. Sliding

When a player's move is blocked (chapter 04), the player slides along the wall. The rule uses the player's full momentum, even if the blocked move was only half of it.
All steps read the momentum and position as they are at that moment.

**One try:**

1. **Find the wall.** Take the player's square. On each axis the **leading** edge is the high one if the momentum on that axis is above 0, otherwise the
   low one, also for momentum 0. The other edge is the **trailing** one. Make three traces for lines only (§7), each as long as the momentum in x
   and y, starting from the corners
   - leading x, leading y
   - trailing x, leading y
   - leading x, trailing y

   Each trace goes through its crossings until the first line that blocks:
   - A line not flagged two-sided blocks if the player's **center** is on its front (§1.1). Seen from the back it is ignored.
   - A line flagged two-sided blocks if the opening height is less than the player's height, if the upper edge minus the player's
     z is less than the height, or if the lower edge minus the player's z is more than 24 units. Otherwise it is ignored.

   The wall is the blocking line with the smallest crossing fraction of the three. If two are equal, the earlier trace wins.
2. If no line blocks, **stairstep** (below) and end.
3. **Move up to the wall.** Subtract raw 2048 from the fraction. If the result is above 0, try to move (§4) by momentum x ⊗ result and
   momentum y ⊗ result. If that fails, stairstep and end. If the result is 0 or less, go on without a move.
4. **Remainder.** The remainder is raw 65536 minus the original fraction. If it is 0 or less, end. The momentum stays as it was.
5. **Turn along the wall.** Multiply both momentum values by the remainder (⊗). This is the **rest**.
   - At a horizontal wall the rest's y becomes 0.
   - At a vertical wall its x becomes 0.
   - At a diagonal wall: the **wall angle** is the angle from (0, 0) to the wall's lengths (chapter 02), plus 180° if the player's center is on the wall's
     back (§1.1). The **turn** is the angle from (0, 0) to the rest, minus the wall angle. If the turn, unsigned, is more than 180°, add 180° to it. Then the new
     length is (distance of chapter 02 §6 of the rest) ⊗ (cosine of the turn). The new rest is that length along the wall angle, as in chapter 00.
     The cosine is taken from the table by the angle without its lowest 19 bits.
6. The rest becomes the player's momentum x and y. Try to move by it. If that works, end.
7. Otherwise start again at step 1 with the new momentum. After the **second** failed try, stairstep and end.

**Stairstep:** try to move by the full momentum y only. If that fails, try to move by the full momentum x only. The momentum itself doesn't change.

Every successful move in here crosses lines as in §4.3. A trace ignores ledges. Running faster along some walls follows from these rules and
needs no rule of its own.

## 7. Traces

A trace (also called a path) is a straight line from a start to an end. It finds the lines, or the lines and objects, that it crosses, and hands them to the rule that
made it, nearest first. Sliding, aiming, shots and the use button make traces.

### 7.1 Walking through the grid

First, if the start's x lies exactly on a border between columns (the raw distance from the grid's origin divides evenly by 128 units), the start moves
by 1 unit to higher x. The same holds for y and rows. The end stays, so the lengths are measured from the moved start.

The walk starts in the cell of the start and looks for the cell of the end. It keeps two **guides**. Let *X*₁, *Y*₁ be the start and *X*₂, *Y*₂ the end, measured from the
grid's origin. All cell positions are fixed-point numbers: *X*₁ in cells is ⌊*X*₁ / 128⌋.

- The **row guide** tells in which row the trace reaches the next border between columns. It starts at *Y*₁ in cells + part ⊗ rate, where
  the rate is (*Y*₂ − *Y*₁) ⊘ |*X*₂ − *X*₁|. The part is what is left to the border in walking direction: the fraction of *X*₁ in cells
  (its lowest 16 bits) when the end's column is lower, and raw 65536 minus that fraction when it is higher. If both columns are the same, the part is 1 and the rate 256, both fixed-point.
- The **column guide** is the same with x and y exchanged.

The walk has a fixed **direction** on each axis: one column toward the end's column and one row toward the end's row, as seen from the cell of the start. If the
start and the end have the same column, it never changes the column, and the same holds for the row. The direction stays the same even if the walk has passed the end's column or row.

At each step:

1. Collect the crossings with the lines of the cell, in their order. Then, if the trace looks for objects, those with the objects of the cell, in their order.
2. If this is the cell of the end, the walk is over.
3. If the row guide, rounded down to a whole number, is the current row: add its rate to the row guide and go one column in the direction of the walk.
4. Otherwise, if the column guide, rounded down, is the current column: add its rate to the column guide and go one row in the direction of the walk.
5. Otherwise stay. The next step visits the same cell again. Its lines are not tested again, but its objects are collected **again**.

The walk is over after 64 steps at the latest. It can miss the cell of the end by a rounding error and then go on past it until that limit. What was found until then counts.

### 7.2 What is crossed

**A line** is crossed if two points are on different sides:

- If the trace is longer than 16 units in x or in y (in either direction): the line's two points, by the side of the trace (§1.2).
- Otherwise: the trace's start and end, by the side of the line (§1.1). Such a short trace also finds lines that it would only cross if they were
  longer. An original mistake that must be kept.

**An object** is crossed if two opposite corners of its square (its position ± its current radius) are on different sides of the trace (§1.2). These are the
top left and bottom right corners if the trace's two lengths have the same sign (0 counts as positive) and are **not equal**. Otherwise they are
the bottom left and top right ones. The crossing is measured with the line from the left to the right corner of the two. Objects are found only if their center is in a visited cell,
even if their square reaches into the trace.

For both, take the crossing fraction (§1.4). If it is negative, the crossing is dropped. Otherwise it is kept, in the order of finding. With very many
crossings, §14.2 applies.

### 7.3 Going through the crossings

After the walk, the crossings are handed over by rising fraction. With equal fractions, the one found first comes first. So in the same cell a line comes before
an object. Crossings with a fraction above 65536 are never handed over. The rule that made the trace can stop it at any crossing.

## 8. Aiming

Aiming looks from an object along an angle over a range for something to shoot at, and gives a vertical **slope**: rise per unit of
distance. It makes no draw and hurts nobody.

- The trace goes from the object's x and y for (range in whole units) × (table entry), in x with the cosine and in y with the
  sine (chapter 00). This is a plain multiplication of whole numbers. It looks for lines and objects.
- The **shot height** is the shooter's z, plus half its height rounded down, plus 8 units.
- The last shot range becomes the range and the last aimed object none.
- The **window** of possible slopes goes from raw −40960 to 40960 (5/8 up and down).

At each crossing, the distance is range ⊗ fraction.

**A line** stops the trace if it isn't flagged two-sided, or if the lower edge of its opening is at or above the upper edge. Otherwise it narrows the window:

- If the two floors differ, the slope (lower edge − shot height) ⊘ distance becomes the window's bottom if it is higher.
- If the two ceilings differ, the slope (upper edge − shot height) ⊘ distance becomes the window's top if it is lower.
- If the top is now at or below the bottom, the trace stops.

A line flagged two-sided without a back side uses the last opening (§1.5) and is treated as if floors and ceilings differ.

**An object** is ignored if it is the shooter or isn't shootable. Otherwise work out the slopes to its top (z + height) and to its bottom (z), each minus the shot
height, ⊘ distance. It is ignored if the top slope is below the window's bottom or the bottom slope above the window's top. Otherwise it is the
last aimed object, whoever it is, and the trace stops. The slope of the aim is the middle of the part that lies in the window: limit the top slope to
the window's top and the bottom slope to the window's bottom, add both, and divide by 2 (toward zero).

If no object was found, the slope is 0. An aim without a shooter acts as if an object of height 0 stood at x 0, y 0, z 0.

## 9. Shots

A shot of a bullet, pellet, fist or chainsaw has a shooter, an angle, a range, a slope and a damage. Trace and shot height are the same as for aiming. The last shot range becomes
the range. The last aimed object doesn't change.

At each crossing, the distance is again range ⊗ fraction.

**A line:**

1. If its line special isn't 0, the rule for shooting lines applies (chapter 08). This happens for every line the shot reaches, also if it then flies on.
2. The line is hit if one of these is true:
   - It isn't flagged two-sided.
   - Its floors differ, and (lower edge − shot height) ⊘ distance is above the slope.
   - Its ceilings differ, and (upper edge − shot height) ⊘ distance is below the slope.

   A line flagged two-sided without a back side uses the last opening, and both comparisons are made. A slope equal to an edge doesn't hit.
3. If it isn't hit, the shot flies on. If both heights are the same on both sides, it always does, also above the ceiling or below the floor.
4. If it is hit, the shot ends. The **hit point** is taken 4 units closer. If the line's **front** sector has the sky as its ceiling, there
   is no puff if the hit point is above that ceiling, or if the line has a back side whose sector also has the sky as ceiling. In every other case there is a bullet puff at
   the hit point (chapter 04).

**An object** is ignored if it is the shooter or isn't shootable. With the slopes to its top and bottom as in §8, it is also ignored if the top slope is below the shot's
slope or the bottom slope above it. Otherwise the shot ends here:

1. The hit point is taken 10 units closer. If the object has the flag "no blood", create a bullet puff there, otherwise blood for the shot's damage (chapter 04).
2. If the damage isn't 0, the object takes it, with the shooter as both cause and attacker.

**Hit point.** Its fraction is the crossing fraction minus (4 or 10 units) ⊘ range, and can be negative. Its x is the trace's start x + (x length ⊗ this fraction), and y likewise. The start
is the moved one of §7.1. Its z is the shot height + slope ⊗ (this fraction ⊗ range).

## 10. Using

When a player presses the use button (chapter 04), a trace for lines only goes 64 units from the center of the body along its angle, with end points as in §8. At each crossing:

- **A line without a line special:** if its opening height is 0 or less, the player's body makes the sound `noway` and the trace stops. Otherwise it goes on, also
  through an opening that is too small to walk through. The flag two-sided doesn't matter here.
- **A line with a special:** the player uses it (chapter 08), from the side on which the body's center is (§1.1). The trace stops, whether the use had an effect or not.

## 11. Blasts

A blast has an exploding object, someone to blame, and a strength in whole units.

Go through the cells from the one that contains the exploding object's position minus the strength to the one that contains it plus the strength, on each axis: **rows** from low to
high and, within each row, columns from low to high. This range isn't widened by the victims' size. For every object in these cells:

1. Ignore it if it isn't shootable, or if it is a cyberdemon or a spider mastermind.
2. Its blast distance is the larger of its x and y distance from the exploding object, minus its current radius, in whole units rounded down, and at least
   0. Height plays no role. If the blast distance is at or above the strength, ignore it.
3. If the **object** can see the exploding object (§13), it takes damage: strength minus blast distance. The exploding object is the cause and the one to blame is the attacker.

The exploding object and the one to blame are not spared.

## 12. Floors and ceilings that move

When chapter 08 changes the height of a floor or ceiling, it makes this **squeeze check**: all objects near the sector are adjusted. The rule is told whether the movement **crushes**, and answers whether
something **doesn't fit**. Chapter 08 may then put the height back and apply this rule a second time, with all its effects.

**Which objects.** Each sector has a fixed range of cells, its block range, worked out when the level starts (chapter 03). It covers the box around the sector's lines,
widened by 32 units.

Go through these cells, columns from low to high and, within each, rows from low to high. Every object in them is treated, also if it stands in another sector. Objects with the flag
"not in blockmap", such as missiles, puffs and blood, are not.

**For each object:**

1. Note whether it stands on the floor: its z is equal to its floor below. Make the position check (§3) for its current position, with all side
   effects. The result, free or blocked, is ignored. Its floor below and ceiling above become the found floor and found ceiling. If the check was blocked by an object, no
   lines were tested, so these are the heights of its own sector only.
2. If it stood on the floor, its z becomes its floor below. Otherwise, if its top is above its ceiling above, it is lowered until the top touches it.
3. If ceiling above minus floor below is at least its height, it fits and nothing else happens.
4. If its health is 0 or less, it is squashed: it enters the state `crushed remains`, loses the flag solid, and its height and radius become 0. This also
   happens to dead players. (Version 1.2 leaves it solid.)
5. Otherwise, if it has the flag dropped, it is removed.
6. Otherwise, if it isn't shootable, nothing happens.
7. Otherwise something **doesn't fit**. If the movement crushes and the level clock divides evenly by 4, the object takes 10 damage without cause and attacker. Then create
   blood at its x and y and at its z plus half its height (toward zero, with the height it has after the damage). The blood's momentum x becomes spread 12, then its
   momentum y becomes spread 12. This blood is not changed by the usual rules for blood from a shot: no shorter duration, no momentum z, no state by damage.

Only case 7 makes the answer "doesn't fit". Squashed, dropped and other objects never stop a floor or ceiling. The moving blood can cross lines like a monster (chapter 08).

## 13. Sight

Whether one object, the **viewer**, can see another, the **seen** one. There is no field of view here; chapter 06 adds it where needed. Sight isn't
always mutual, because the eye height belongs to the viewer.

### 13.1 The table of hidden sectors

The map file has a table with one bit for each pair of sectors (chapter 03). The number of the bit is viewer's sector × number of
sectors + seen object's sector, counted from the lowest bit of the first byte. If it is set, the answer is no and nothing else is checked. The
sectors are those in which the objects were last linked (§2).

If the table is too short, chapter 03 gives the values of the missing bytes.

### 13.2 The line of sight

The **eye height** is the viewer's z plus its height minus a quarter of its height (rounded down). The **window** goes from the seen object's bottom to its top, both minus the
eye height. The **sight line** goes from the viewer's x and y to the seen object's.

Sight visits subsectors by the tree of dividing lines (§1.3), from its last entry on. At each dividing line, find the side of the viewer by the **sight side test** below, where "on the line"
counts as front. Visit that branch. If the seen object has the same side, the other branch is left out. If it is on the other side or exactly on the line, the
other branch is visited too. If the map has no dividing lines, only subsector 0 is visited.

In each visited subsector, test the lines of its wall pieces. Each line counts once:

1. The sight line doesn't cross it if both points of the line have the same side of the sight line, or if viewer and seen object have the same side of
   the line. Use the sight side test; "on the line" is a side of its own.
2. A crossed line without a back side, or not flagged two-sided, blocks the sight.
3. A crossed line whose sectors have the same floor and the same ceiling height doesn't matter.
4. Otherwise, if the higher floor is at or above the lower ceiling, it blocks the sight.
5. Otherwise take the crossing fraction (§1.4) along the sight line. If the floors differ, (higher floor − eye height) ⊘ fraction becomes the window's bottom if it
   is higher. If the ceilings differ, (lower ceiling − eye height) ⊘ fraction becomes the window's top if it is lower. If the top is now at or
   below the bottom, the sight is blocked.

If no line blocks, the viewer sees the object. The window is compared only in step 5, so an object of height 0 can be seen if no such line is in between. The order in which lines are tested makes no difference.
Sight doesn't change the last opening.

### 13.3 Sight side test

It gives front, back or on the line.

- **Vertical line:** on the line if the point's x equals the line's x. Otherwise the table of §1.1.
- **Horizontal line:** on the line if the point's **x** equals the line's **y**, an original mistake that must be kept. Otherwise the table of §1.1, so
  a point that is really on the line counts as below it.
- **Diagonal line:** take the two lengths and the point's two offsets from the first point in whole units, each rounded down. Compare A = y length × x offset with B = y offset × x length, as plain whole numbers that wrap
  at 32 bits. Front if B is less than A, on the line if they are equal, otherwise back.

A line of length 0 counts as vertical.

In version 1.2, sight works differently (chapter 16 §16.5.9).

## 14. Two overflows

The original kept touched lines and crossings in lists of fixed length and didn't check whether they were full. What came after the end changed other values. Both are
original mistakes that must be kept, with exactly these effects. Nothing gets lost: all touched lines and all crossings are still used as usual.

### 14.1 More than 8 touched lines

Each touched line from the 9th on writes the number `0x01C09C98` + 62 × (line number in the map), taken as raw, to one place, when it is added to the touched lines:

| Touched line | Effect |
|---|---|
| 9th | the top edge of the checked square becomes this number |
| 10th | its bottom edge |
| 11th | its left edge |
| 12th | its right edge |
| 13th | if this position check is part of moving a floor or ceiling (§12): from now until that rule ends, the movement crushes, also for the current object |
| 14th | in the same case: everything that was found not to fit so far is forgotten. The answer is "doesn't fit" only if case 7 of §12 happens again later |
| 15th and later | none |

The changed edges count for all further lines of this position check, for the box and for the corners. The cells to visit and the place stay the same.

### 14.2 More than 130 crossings

The crossings of one trace are counted in the order in which they were found. From the 131st on, they change other values at the moment they are found. **Kind** is 1 for a line and 0 for an object. Values are raw.

| Crossing | Effect |
|---|---|
| 131st | the lower edge of the last opening becomes the kind |
| 143rd | the slope that a player's gun found with its last aim (chapter 07) becomes the kind. It counts for the remaining pellets of the same shot |
| 144th to 147th | the starting places of the players change, see below |
| 148th | the grid's number of columns becomes the kind |
| 149th | the grid's origin x becomes the crossing fraction, its origin y the kind |
| 150th | the grid's number of rows becomes the crossing fraction |
| all others | none |

The grid values count at once, also for the rest of the current walk, which keeps its cell numbers, its end cell and its guides. They stay until a level is loaded. Then:

- The lists of objects and lines keep their cell **numbers**. A column and row now lead to another number, row × columns + column. Cells outside the new grid contain nothing.
- If an object leaves its list while it is first in it, the object behind it becomes the first object of the cell in which the leaving object's **current position** now lies. If that
  position is outside the grid, no cell changes. Usually this is the same cell. After such an overflow it can be another one, and the old cell then still starts with the object that left.
- The cell range of each sector (§12) stays as it was worked out.
- The grid on the automap uses the new origin.

The starting place of a player consists of five 16-bit numbers: x, y, angle, type and options (chapter 03). They matter when a player is reborn. **Low** and **high** are the lower and upper
16 bits of the crossing fraction, as signed numbers.

A body that is made at a changed start belongs to the player whose number is the type − 1. If that player isn't in the game, or the type is 0, no body is made. With any other type outside 1 to 4
the result is undefined.

| Crossing | Player number | What changes |
|---|---|---|
| 145th | 0 | angle = low, type = high, options = kind |
| | 1 | x = 0 |
| 146th | 1 | type = low, options = high |
| | 2 | x = kind, y = 0 |
| 147th | 2 | options = low |
| | 3 | x = high, y = kind, angle = 0 |

In the original, a few more values get a memory address, which has no defined value: with the 131st crossing the upper edge of the last opening; with the 144th x and y of player 0;
with the 145th y and angle of player 1; with the 146th angle and type of player 2; with the 147th type and options of player 3. Leave these unchanged.

## 15. Checks

1. A point exactly on a line that runs north is on its back, on one that runs south in front, on one that runs east in front, on one that runs west on
   its back, and on a diagonal line on its back.
2. A player can climb a step of 24 units, but not one of 24 units and raw 1. A monster can't walk down a ledge of more than 24 units.
3. A player, 32 units wide, doesn't touch walls that are exactly 32 units apart when centered between them. Any closer, and they block.
4. Walking against a wall at a slant, the player keeps moving along it. Walking straight against a horizontal or vertical wall, the player stops.
5. A player can pick up an item on a narrow, high pillar by walking against the pillar.
6. After a successful walk of any normal object the count of touched lines is −1. After a blocked move it is 0 or more, unless the attempt woke a monster that then took a step.
7. If two objects stand in the same cell, the one that moved last is tested first.
8. A player who arrives by teleport on a monster kills it. A monster can't teleport onto another object, except on map 30.
9. A shot into an open sky leaves no puff. A puff on a wall makes four draws, besides those for damage and spread.
10. A rocket that explodes next to a cyberdemon doesn't hurt it by its blast. A monster behind a wall isn't hurt by a blast.
11. A door that closes on a corpse turns it into crushed remains and closes fully. One that closes on a dropped clip removes the clip.
12. A crushing ceiling hurts an object only on every fourth tic.
