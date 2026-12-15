# 02 — Calculating, angles, distance, random numbers

The game's positions, aims and hits come out of the calculations in this chapter. Their results must match to the last
digit, with every rounding and overflow. Chapter 00 §2 explains whole numbers, fixed-point numbers, angles, division and
halving.

## 1. Limits and sizes

- The **highest number** is 2147483647 (`0x7FFFFFFF`), the **lowest number** is −2147483648 (`0x80000000`).
- The **size** of a number is the number without its sign. The size of the lowest number is the lowest number itself, so
  it stays negative. Changing the sign of the lowest number also leaves it as it is.
- A **signed 16-bit** number goes from −32768 to 32767.
- Multiplying by a power of two wraps around like any other multiplication, also for negative numbers.

## 2. Fixed-point multiplication

The product of two fixed-point numbers *a* and *b* is **a × b ÷ 65536, rounded down**. Calculate a × b exactly (it needs
64 bits), round toward the lower number, also when the result is negative, and then keep the lowest 32 bits as a signed
number. So raw −1 times raw 1 gives raw −1, not 0. A result that is too large wraps around without an error.

## 3. Fixed-point division

To divide *a* by *b*:

1. Divide the size of *a* by 16384, rounding down. If the result is **at least** the size of *b* (both compared as
   signed numbers), the quotient is too large to calculate. The result is then the highest number if *a* and *b* have
   the same sign, and the lowest number if they have different signs. Zero counts as positive here.
2. Otherwise the result is **a × 65536 ÷ b, cut off toward zero**. Calculate it exactly, then keep the lowest 32 bits as
   a signed number.

Unusual cases that follow from this:

| Case | Result |
|---|---|
| *b* is 0 and *a* is 0 or more | highest number |
| *b* is 0 and *a* is negative, but not the lowest number | lowest number |
| *a* and *b* are both 0 | highest number |
| *a* is 0, *b* is any other number except the lowest | 0 |
| *b* is the lowest number and *a* is 0 or more | lowest number |
| *b* is the lowest number and *a* is negative | highest number |
| *a* is the lowest number, *b* is neither 0 nor the lowest number | always step 2. Between raw −65535 and raw 65535, and at raw −65536, the quotient doesn't fit into 32 bits and wraps |
| *a* is the lowest number and *b* is 0 | fatal error |

In every other case the quotient of step 2 fits.

## 4. Angles and their tables

All calculations with angles wrap around at a full turn. When a signed number is added to an angle, such as a spread,
the sum wraps in the same way. A multiple of 45° is the multiple times `0x20000000`, wrapped: −2 × 45° is 270°
(`0xC0000000`).

| Angle | Raw value |
|---|---|
| 45° | `0x20000000` |
| 90° | `0x40000000` |
| 180° | `0x80000000` |
| 270° | `0xC0000000` |

The **table index** of an angle is the angle divided by 2¹⁹, rounded down, with the angle taken as an unsigned number: 0
to 8191. One step is about 0.044°.

| Table | Entries | What an entry means |
|---|---|---|
| sine | 10240 | Entry *i* is about the sine of (*i* + ½) steps, as a fixed-point number. The entries go from −65535 to 65535, and none is 0. Entry 0 is 25. The last 2048 entries are only there for the cosine |
| cosine | – | Entry *i* is sine entry *i* + 2048, for *i* from 0 to 8191 |
| tangent | 4096 | Entry *i* is about the tangent of (*i* − 2048 + ½) steps, as a fixed-point number. It covers −90° to 90°. The index of an angle in that range is the table index of the angle plus 90° |
| arctangent | 2049 | Entry *i* is the angle whose tangent is *i* ÷ 2048, from 0 to exactly 45° |

Read them from the data files (chapter 00). Values calculated anew are not the same.

Some rules read past the end or before the start of a table, an original mistake that must be kept where a chapter
mentions it. For those, the sine table follows directly after the tangent table. So tangent entry 4096 + *k* is sine
entry *k*, and sine entry −*k* is tangent entry 4096 − *k*.

## 5. Angle from one point to another

This is the direction in which the second point lies, as seen from the first. All aiming, chasing and turning uses it,
and so does the 3D picture.

Subtract the first point from the second. This gives the x difference and the y difference, with wraparound. If both are
0, the angle is 0. Otherwise the **longer side** and **shorter side** are the sizes of the two differences, as the table
assigns them. The angle consists of a fixed part and a **partial angle** that is added or subtracted:

| x difference | y difference | Size of x compared with size of y | Angle | Longer side |
|---|---|---|---|---|
| 0 or more | 0 or more | larger | partial angle | x |
| 0 or more | 0 or more | equal or smaller | 90° − raw 1 − partial angle | y |
| negative | 0 or more | equal or smaller | 90° + partial angle | y |
| negative | 0 or more | larger | 180° − raw 1 − partial angle | x |
| negative | negative | larger | 180° + partial angle | x |
| negative | negative | equal or smaller | 270° − raw 1 − partial angle | y |
| 0 or more | negative | equal or smaller | 270° + partial angle | y |
| 0 or more | negative | larger | 0 − partial angle | x |

The sizes are compared as signed numbers, so a difference that is the lowest number counts as the smaller one. The
missing raw 1 in three rows is an original mistake that must be kept.

**Partial angle.** It is an entry of the arctangent table. For the index, take both sides as unsigned numbers:

- If the longer side is less than raw 512, the index is 2048, whatever the shorter side is. So for points that are very
  close together the partial angle is 45°, even if they lie exactly in line.
- Otherwise the index is (shorter side × 8) ÷ (longer side ÷ 256), both divisions rounded down, but at most 2048.

**An original mistake that must be kept:** shorter side × 8 keeps only its lowest 32 bits. From 8192 units upward it
wraps around, and the angle is wrong.

So a point exactly to the north is at `0x3FFFFFFF` and not at 90°, and a point exactly to the west is at `0x7FFFFFFF`.
Points exactly to the east and south are at 0 and `0xC0000000`.

## 6. Distance

The game uses an approximation that is up to about 12 % too large. Take the sizes of the x difference and the y
difference. The distance is their sum minus half of the smaller one (compared as signed numbers):

**distance = larger + smaller − smaller ÷ 2**, with the half rounded down.

The sum wraps around. Height plays no role.

## 7. Distance for drawing walls

Only the 3D picture uses this more exact distance from the eye to a point. Take the sizes of the x difference and the y
difference.

1. If both are 0, the distance is 0.
2. Divide the smaller size by the larger one (§3). Divide the result by 32, rounding down. This is the index of an entry
   in the arctangent table.
3. Add 90° to that entry. The distance is the larger size divided (§3) by the sine entry for this angle.

## 8. Numbers in files

Numbers of two or four bytes in game files, recordings and saved games have their lowest byte first. Numbers with a sign
use two's complement. Chapter 03 says for each number in a game file whether it has a sign.

## 9. Random numbers

Both sequences read `random.json`, a list of 256 values from 0 to 255. Each sequence has its own **position** in the
list, 0 to 255.

To draw, move the position one further, with 255 followed by 0. The value at the **new** position is the result. So from
position 0 the first draw gives the second value in the list, 8, and not the 0 at its start. After 256 draws the
sequence repeats.

- The **game sequence** is used for everything that affects the game. It is also used for a few things that don't, such
  as which sound a monster makes. These draws count too, because they move the position.
- The **display sequence** is used only by the screen melt (chapter 09), the face and the intermission animations
  (chapter 10), and the pitch of sounds (chapter 11). No rule of the game draws from it, and nothing in the display
  draws from the game sequence. Chapter 01 says where its position is sent to the other computers in a network game.

**Start.** Both positions are 0 when the program starts. Both are set to 0 again each time a game is started with a
skill, episode and map:

- a new game from the menu, from the command line or by the level-change cheat
- the start of recording and of playing back a recording
- loading a saved game

They are **not** set back when the next level begins or when a level restarts after the player's death. Saved games
don't contain them. A loaded game first starts its level anew, with all draws of the level start (chapter 03), and only
then replaces the objects. It goes on from the position that the level start has reached.

**Order.** When a rule needs two draws for a difference, as in a *spread*, the first draw is the one that is subtracted
from. The difference lies between −255 and 255. If a draw depends on a condition, it happens only if the conditions
named before it are met.

## 10. Checks

| Calculation | Result |
|---|---|
| 3 units × 5 units | 15 units |
| raw −1 × raw 1 | raw −1 |
| highest number × highest number | raw −65536 |
| 1 unit ÷ 0 | highest number |
| raw −1 ÷ 0 | lowest number |
| 0 ÷ 0 | highest number |
| 1 unit ÷ 3 units | raw 21845 |
| −1 unit ÷ 3 units | raw −21845 |
| highest number ÷ raw 131072 | raw 1073741823 |
| highest number ÷ raw 131071 | highest number |
| Partial angle with longer side raw 100, shorter side 0 | 45° |
| Partial angle with longer side `0x40000000`, shorter side `0x20000000` | 0 |
| Angle from (0, 0) to (1 unit, 0) | 0 |
| Angle from (0, 0) to (0, 1 unit) | `0x3FFFFFFF` |
| Angle from (0, 0) to (−1 unit, 0) | `0x7FFFFFFF` |
| Angle from (0, 0) to (0, −1 unit) | `0xC0000000` |
| Angle from (0, 0) to (1 unit, 1 unit) | `0x1FFFFFFF` |
| Angle from (0, 0) to (raw 100, 0) | `0x20000000` |
| Distance for differences of 3 and 4 units | 5.5 units (raw 360448) |
| First five draws after the start | 8, 109, 220, 222, 241 |
| Draws 256 and 257 after the start | 0, 8 |
