# Variant: Top-down shooter (seen from above, move with one hand, aim with the other)

**Builds on:** `variants/views.md`

The game is always seen straight down, north up. The keys move the player in directions of the screen, and the mouse or a
second set of keys aims. The body always faces where it aims, and it shoots where it faces.

Everything of the variant Views applies too. Where this variant differs from chapters 01–16 or from Views, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option). A § without a chapter means a section of
this variant.

**The game state is affected**, but only through the command and the player's aiming: a command holds absolute values for
movement and facing (§1), the body moves by them (§2), and a player's shots look for a target only straight ahead (§4). Monsters,
items, damage, doors and every other rule of the game are unchanged. Nothing in this variant makes a draw.

## 1. The command

| Part | Range | Meaning |
|---|---|---|
| north | 8 bits with sign | speed to the north, negative is south |
| east | 8 bits with sign | speed to the east, negative is west |
| facing | 16 bits without sign | the angle the body faces, divided by 65536 |
| check value, chat letter, buttons | as in chapter 01 §2.4 | unchanged |

North takes the place of forward, east that of sideways and facing that of turn: in the command, in network packets (chapter 01
§10.6) and in the last command of a saved game (chapter 12 §5.2, offset 8). Every rule that reads forward or sideways of a player's
command reads north or east instead: slowing down (chapter 04 §4.1) looks at north 0 and east 0, and the turbo warning (chapter
01 §3.3) at north or east above 50. Any value of each part is allowed.

## 2. How the body moves

Step 1 to 4 of the player's walking (chapter 04 §9.3) are replaced by these:

1. The body's angle becomes facing × 65536.
2. Player on ground is decided as before.
3. On the ground, raw east × 2048 is added to the x momentum and raw north × 2048 to the y momentum. This is a plain addition,
   without the angle tables.
4. If north or east isn't 0 and the body is in state 149 (`player`), it enters state 150 (`player chase 1`), also in the air.

**The chainsaw's pull** (chapter 04 §9.2 step 2) changes the command to north 0 and east 0, and in this tic step 1 above doesn't
change the angle. Instead of step 3, on the ground the body gets a push of raw 100 × 2048 along its angle (chapter 00).

Where chapter 04 says the player can't move or turn (reaction time, death), the body's angle and momentum don't change by the
command, as before. A teleport still gives the body the destination's angle; the next command sets it again.

## 3. Making a command

This replaces chapter 01 §2.5 steps 2 to 5, 9 to 11 and 14, and Views §4 *Moving*, *Aiming with the mouse*, *Aiming without the
mouse* and *Commands*. The other steps of chapter 01 §2.5 stay: run, chat letter, fire, use, weapon, the limit of step 12, pause
and save. Strafe holds as before, but only for the rule of the facing below.

### 3.1 Keys

| Setting | Default | Meaning |
|---|---|---|
| `key_up`, `key_down`, `key_left`, `key_right` | w, s, a, d (17, 31, 30, 32) | move north, south, west, east |
| `key_strafeleft`, `key_straferight` | `,` and `.` (51, 52) | move west, east |
| `key_aimup`, `key_aimdown`, `key_aimleft`, `key_aimright` (new) | the arrow keys (72, 80, 75, 77) | aim north, south, west, east |
| `key_strafe`, `mouseb_strafe` | Alt, right button | while held, aiming keys aside, the facing stays |

The joystick moves like the movement keys: an axis that isn't in the middle counts as the key of its direction. It can't aim. The
mouse buttons for forward, backward and turning do nothing, and there is no double click.

### 3.2 Movement

*v* is 1 if north is held and south isn't, −1 for the opposite, otherwise 0. *h* is the same for east and west.

| Held | Walking | Running |
|---|---|---|
| one direction | 25 on its axis | 50 on its axis |
| two directions, *v* and *h* both not 0 | 18 on each axis | 35 on each axis |

North is *v* × that number, east *h* × that number. Turbo multiplies the four numbers by its percentage and divides by 100, cut to
whole numbers. Mouse movement adds nothing; it only moves the pointer.

### 3.3 Facing

The local player has a **wanted facing**. It becomes the body's angle divided by 65536 whenever the local player gets a body: at the
start of a level, after being reborn and after loading. Each command carries the wanted facing after this rule:

1. If an aiming key is held: *a* is 1 if aim north is held and aim south isn't, −1 for the opposite, otherwise 0, and *b* the same
   for east and west. If *a* or *b* isn't 0, the wanted facing becomes the direction of the table below.
2. Otherwise, if the mouse aims (§3.4) and the local player's own view is shown: the direction from the body to the pointer (§3.4).
3. Otherwise, if no aiming key is held, the mouse doesn't aim, strafe doesn't hold and *v* or *h* isn't 0: the direction of
   movement, from the same table with *a* = *v* and *b* = *h*.
4. Otherwise it stays.

| *b* \ *a* | 1 (north) | 0 | −1 (south) |
|---|---|---|---|
| 1 (east) | 8192 | 0 | 57344 |
| 0 | 16384 | stays | 49152 |
| −1 (west) | 24576 | 32768 | 40960 |

### 3.4 The mouse

Moving the mouse or pressing one of its buttons makes the mouse aim. Pressing an aiming key makes it stop. At the start of the
program it doesn't aim.

While it aims, the pointer of Views §4 is shown and moves with the mouse. The point that it shows on the map is found as in Views
§4, with the scale of §5: if the pointer is on the picture of a drawn, living object that can be shot, it is that object's center;
otherwise it is (column − 320) ÷ *k* units east and (168 − row) ÷ *k* units north of the body's center, where *k* is the scale in
pixels per unit. If this point is less than 16 units (chapter 02 §6) from the body's center, the wanted facing stays. Otherwise it
becomes the angle from the body's center to the point (chapter 02 §5), divided by 65536 and rounded down.

The rounding of this point and angle is free: only the command that results counts for the game.

## 4. Shooting where the body faces

The player can't aim up or down, and aiming no longer looks to the sides:

- **Bullets** (chapter 07 §3.1): aim once over 1024 units along the body's angle. Its slope is used, or 0 if it found nothing.
  There is no second and third aim at ± 5.625°.
- **A player's missile** (chapter 04 §6.2 step 1): aim once over 1024 units along the body's angle. The missile flies along that
  angle with the slope found, or with slope 0 if it found nothing.
- Fist, chainsaw and the BFG's rays stay as they are.

So everything the player fires goes exactly where the body faces, and only its height follows the target.

## 5. The picture

The view is always view 3 of Views (from above, north up). Backspace and the setting `key_view` do nothing, and the option `-view`
is ignored. There is no camera height: the picture is a plan.

**Scale.** The scale *k* has three sizes, 3/8, 1/2 and 3/4 pixel per unit, instead of those of Views §4 *Zoom*. The game starts at
1/2. The keys `-` and `=` change it as in Views §4. Everything that Views §6 places with 3/4 uses *k*.

Everything else of the picture is Views §2, §4 and §6: monsters and items stand upright, seen from the south, with the picture of
the direction they face (so the player's body shows where it aims), what the player knows, floors, lines, shadows and the aiming
line.

**Over the picture**, in this order:

1. **Target mark.** If an aim over 1024 units along the body's angle, as for bullets, would find an object, a square of 4 × 4
   pixels in the brightest white marks its center. It is worked out without changing any result of chapter 05 §0.2. A dead player
   has none.
2. **Warnings.** For each living object with the flag counts as kill, and each lost soul, whose target is the viewed player's body,
   whose center is visible (Views §4), and whose place is outside rows 0 to 335 or columns 0 to 639: a filled triangle, 9 pixels
   wide and 6 deep, in `PLAYPAL` color 176 (red), at the edge of the level area where the straight line from column 320, row 168
   to the object's place leaves it. Its tip points outward and touches the edge.
3. The pointer, while the mouse aims.

The status bar, messages and menus stay as in Views §2.

**Sound.** Left and right of sounds (chapter 11) are worked out as if the listener faced 90°, so a sound east of the player comes
from the right of the screen.

## 6. Recordings, network games and saved games

**Recordings.** The version byte is 110. Each command has 5 bytes: north, east, facing (lowest byte first), and buttons. The
rounding of turns while recording (chapter 01 §2.5 step 14, chapter 12 §2) doesn't happen: the facing is stored whole. The end
mark is still `0x80` where a command's first byte would be, so a recording that ends with a complete tic is 13 + 5 × players ×
tics + 1 bytes long.

Playing a recording whose version byte isn't 110 with `-playdemo` or `-timedemo` is the fatal error of chapter 12 §1.4, which names
110 as expected. In the title loop (chapter 01 §7) such a recording, also `DEMO1` to `DEMO4` of the game file, is skipped: its step
ends at once, and the next step follows at the start of the next tic.

**Network games.** The setup packet (chapter 01 §10.6) holds the version 110. All players play by these rules.

**Saved games** keep their format and the text `version 109`. Pointer, scale, whether the mouse aims and the wanted facing are
settings of this computer and aren't saved.
