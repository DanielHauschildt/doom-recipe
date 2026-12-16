# Variant: Views (the same game seen from behind, at an angle and from above)

This variant adds three ways to look at the game. Where it differs from chapters 01–16, **this variant wins**; everything it does
not mention stays as specified there. It always applies. A § without a chapter means a section of this variant.

**The game state is not affected.** The state check gives the same lines in every view. Nothing in this variant makes a draw of
the game's random sequence, and nothing it looks up changes a result that other rules read later (chapter 05 §0.2). Sounds are
still heard from the local player's body.

## 1. Choosing a view

| Number | View | Camera |
|---|---|---|
| 0 | first person | the picture of chapter 09, unchanged in every pixel |
| 1 | third person | behind the player |
| 2 | isometric | high up, looking down at an angle, always from the same direction |
| 3 | from above | straight down, north is up |

The Backspace key goes to the next view, and from 3 back to 0, while a level is played and no menu, question or chat line is open.
The key is in the new setting `key_view`. The option `-view <number>` sets the view at the start; without it the view is 0. The view stays when the level changes. It is a
setting of the display: it isn't in recordings or saved games.

Backspace is handled together with F12 (chapter 01 §2.2 step 2) and is used up. It also works with the automap open and during
playback.

The automap, intermission, finale and title pages are the same in every view. For the automap, each picture in views 1 to 3 marks
as *seen* exactly the lines that view 0 would draw at that moment (chapter 09 §5.1). Nothing else of view 0 is drawn.

## 2. The screen in views 1 to 3

The screen has 640 × 400 pixels. The level fills rows 0 to 335, whatever view size is set. Below it is the status bar. The status
bar, messages, menus and everything else from chapter 10 are drawn as on the screen of 320 × 200, and each of their pixels becomes
2 × 2 pixels. A melt works on the enlarged pictures, with everything doubled. The pictures for checks (chapter 14 §5) have 640 ×
400 pixels too.

Pixels still hold color numbers, and brightness still comes from the light tables. The colors for damage, pickups and powers apply
to the whole screen as before. Each picture is drawn completely new, starting from black, so nothing of earlier pictures shows
through. The status bar is drawn completely in every picture, also if the view size is 11, without any extra display draw. There
is no view border, and the pause sign stands where it does at view size 10. After a return to view 0, the first picture starts
from black with a complete status bar and border.

There is no reference picture for views 1 to 3. They must look as described here. Rounding is free, as long as straight edges look
straight, textures don't swim, and neighboring surfaces have no gaps between them. Each view must reach at least 35 pictures per
second.

**In all three views:**

- The viewed player's own body is drawn like any other object, with the pictures of its state, in its player color (chapter 09
  §12.2).
- The weapon in the hand isn't drawn. A muzzle flash shows as the body's own attack picture, and the extra light works as in
  chapter 09.
- **Which of the eight pictures** an object shows follows chapter 09 §8.1. In view 1 the angle is the one from the camera to the
  object. In views 2 and 3 it is the fixed direction given there. View 1 of an object shows it looking at the camera.
- What is nearer to the camera hides what is farther away, decided **for each pixel**. The mistakes of chapter 09 §9 don't occur
  here. All pixels of an object have the distance of its center, and the floor it stands on never hides it.
- **Shadowed objects** darken the pixels behind them in their shape: each is looked up in light table 6.
- **The player is never lost.** Where something hides the viewed player's body, every second pixel of the body is drawn anyway,
  like a chess board. In view 2 the same holds for every living object that can be shot and whose center is visible (§4).

## 3. View 1: third person

**Place.** The camera looks in the direction of the player's body, level, neither up nor down. Its wanted place is 112 units
behind the body's center and 20 units to the right, at 53 units above the body's z.

**Walls in the way.** Follow a straight line from the body's center, at the camera's height, to the wanted place. It stops 8 units
before the first line of the map that has no back side, or whose opening doesn't contain the camera's height. The camera is at
that point. Then its height is limited to at least 8 units above the floor and at most 8 units below the ceiling of the sector it
is in. Where both aren't possible, it is in the middle.

**Smooth movement.** The body's height jumps on stairs. The height above which the camera stands therefore follows the body's z:
in each tic by a quarter of the difference, but at least 1 unit or the whole rest, and it is never more than 24 units away from
it. When something gets in the way, the camera moves closer at once. When the way is free again, its distance from the body grows
by at most 8 units per tic. At the start of a level, after a teleport and when the view or the viewed player changes, the camera
takes its place at once.

**Picture.** Perspective as in chapter 09: the view covers 90° over the 640 columns, and the middle row is 168. Walls, floors,
ceilings, sky, textures and objects follow chapter 09, with twice the pixels in each direction. The limits of chapter 09 §15 don't apply.
Brightness is calculated as for a view 320 columns wide: *V* is 320, and half the scale of this picture counts. Distances are
measured from the camera.

Sky above a wall hides everything behind that wall, as in chapter 09 §5.1 and §5.4. Where a needed texture is missing, the flat
behind it goes on; what then remains is black. In views 1 to 3, a texture repeats by its own height.

**Close camera.** If the camera is 24 to 48 units from the body's center, only every second pixel of the body is drawn. Below 24
units the body isn't drawn. This goes before the rule that the player is never lost. These distances are measured on the map,
without the height.

**Aiming mark.** Shots fly from the body, not from the camera. A mark of 4 × 4 pixels, in the brightest white, shows what would be
hit. Its line starts at the body, at the height from which it shoots, along its angle, and is at most 1024 units long. It has the
slope that aiming would give for this angle (chapter 05 §8), worked out without changing any result of chapter 05 §0.2. It ends at
the first living object that can be shot, or at the first line that a shot with this slope would hit. The mark is drawn over
everything in the level. If nothing is hit, there is no mark. A dead player has none. There is none either where the shot ends in
the sky.

## 4. What views 2 and 3 have in common

**The center** of the picture, column 320 and row 168, is the viewed player's body at its x and y, at a height that follows the
player's floor: in each tic by a quarter of the difference, but at least 4 units or the whole rest, and it is never more than 64
units away from the body's z. At the start of a level, after a teleport and when the view or the viewed player changes, it is
there at once.

**Ceilings and sky** are never drawn. Floors show their flat with chapter 09's alignment to the map, also animated ones. A floor
with the flat of the sky is black.

**Brightness** doesn't depend on distance. The light table is 31 − 2 × *q*, where *q* is the light step of chapter 09 §4 from the
sector's light and the extra light, limited to 0 to 15, without the correction for walls. Full-bright pictures and fixed light
tables work as there.

**What the player knows.** Draw a straight line on the map from the viewed player's body to a point. The point is **visible** if
the line crosses no line of the map that has no back side or whose opening has a height of 0 or less. Direction and height don't
matter. A point on a wall counts as visible if the point one unit in front of it is. The level is divided into squares of 16 × 16
units, remembered for each sector by itself: a square is **known** for a sector once its center, or one of 8 points spread evenly
along its edge, lies in that sector and was visible. A wall belongs to the sector in front of it.

Known squares are kept for each player and brought up to date after every tic, in every view. They are empty after the start of a
level and after loading. With the computer map (chapter 07 §4.3), everything counts as known. Where a narrow piece of a sector
holds none of these 9 points, it is known together with the nearest point of the same sector.

| The point is | It is drawn |
|---|---|
| visible | normally |
| not visible, but known | 12 light tables darker, at most 31; with a fixed light table always 31 |
| neither | not at all, and it hides nothing |

A point that is only known never hides a visible one: where both fall on a pixel, the nearest visible one is shown. Pixels without
any point are black. The edges of the visible area follow the walls exactly and not the squares. An object is drawn, always whole,
if the point at its center is visible; otherwise it isn't.

**Aiming line.** From the body along its angle runs a dotted line on the floor, one pixel in every eight, in a dark red, up to the
first line of the map that has no back side or an opening of 0 or less, and at most 1024 units. A dead player has none.

**Zoom.** The keys for the view size, `-` and `=`, go one size down or up between one half, normal and one and a half, and stop at
the ends. The size applies to everything in the level except the width of lines. The view size of chapter 09 doesn't change. With
the automap, a menu or the chat open, the keys keep their meaning from chapter 10. The zoom stays when the level changes. Neither
zooming nor changing the view makes a sound.

**Moving.** The movement keys mean directions on the screen. W, A, S and D work like the arrow keys, and the keys for strafe left
and right like left and right. Up is 45° on the map in view 2 and 90° in view 3. Right is 90° less, and two keys together give the
direction halfway between them on the map. With the automap open, up is 90°.

**Aiming with the mouse.** Moving the mouse or pressing one of its buttons switches to aiming with the mouse. It stays on, also
while the mouse rests, until the fire key on the keyboard is pressed after at least 2 seconds without mouse movement or button.
Changing the view doesn't end it.

- The **pointer** is a cross of 9 × 9 pixels in the brightest white. It starts at column 320, row 100, moves with the mouse and
  stays in rows 0 to 335. Mouse movement adds nothing to forward, sideways or turn in these views. The mouse buttons for fire, use
  and strafe work as before. Those for moving and turning do nothing, and there is no double click.
- If the pointer is on the picture of a drawn, living object that can be shot, the player looks at that object's center. Otherwise
  the pointer is a point at the height of the player's floor, and the player looks there. For view 2 at normal zoom, with *a* =
  column − 320 and *b* = 168 − row, that point is *e* = 0.8 × *a* + 1.6 × *b* to the east and *n* = 1.6 × *b* − 0.8 × *a* to the
  north of the center.
- If the point is closer than 16 units to the body's center, the direction doesn't change.

**Aiming without the mouse.** The player looks in the direction of movement and keeps the last direction when standing. While the
strafe key is held, the direction stays.

**Commands.** All this becomes ordinary commands (chapter 01 §2), so recordings work as always. The turn is the difference between
the wanted direction and the one that the body will have after all commands that are still waiting. With `-dup` *n* it is divided
by *n*. Where turns are rounded (chapter 01 §2.5), the rest isn't carried over but set to 0. The wanted movement is split into
forward and sideways for the direction after this turn. Its size is 25 for walking and 50 for running, and the sideways part is at
most 40. Turbo changes these numbers as in chapter 01. The other keys work as before.

In views 0 and 1 the controls are unchanged. The same holds in views 2 and 3 while the view of another player is shown.

## 5. View 2: isometric

The camera looks to the north-east and down. A point that is *e* units east, *n* units north and *h* units above the center
appears at

- column 320 + (*e* − *n*) × 5/8
- row 168 − (*e* + *n*) × 5/16 − *h* × 3/4

It is nearer to the camera the smaller *e* + *n* is. At the same *e* + *n*, the higher one is nearer.

**Walls.** Each side of a line is looked at by itself. Here "front" means the sector on this side, and "behind" the one on the
other side, if there is one. A side **faces the camera** if the direction from the line into its own sector is less than 90° away
from south-west. Only such sides are drawn. So the near walls of a room are missing, and you look into it.

A line is **closed** if its opening has a height of 0 or less. For each side, the first row that fits counts, and the last two can
both apply:

| Side | What is drawn | From | To |
|---|---|---|---|
| no back side | middle texture | floor | ceiling, at most 96 units above the floor |
| closed, such as a shut door | lower texture up to the floor behind, the upper one from there on | front floor | front ceiling, at most 96 units above the front floor |
| opening of more than 0 and less than 56 units | upper texture | lower one of the two ceilings | front ceiling, at most 96 units above the front floor |
| floor behind is higher | lower texture | front floor | floor behind |

The textures lie in the place that chapter 09 gives them. From an opening of 56 units on, no upper part is drawn. Between two
skies there never is one. A part without a texture isn't drawn and hides nothing.

**Fences and bars.** If a line with a back side has flag 1 (blocks everything) and a middle texture, that texture is drawn up to
64 units above the higher floor, with its holes.

**Foot lines.** For a side that isn't drawn because it faces away, a line 2 pixels wide in a dark grey marks its foot on the
floor, if the line has no back side, is closed, or is such a fence.

**Objects** stand upright on the screen at 3/4 pixel per unit. Their place is their x, y and z. The camera's direction for §2
is 45°.

## 6. View 3: from above

A point that is *e* units east and *n* units north of the center appears at column 320 + *e* × 3/4 and row 168 − *n* × 3/4. Height
doesn't move it.

**Lines of the map** are drawn over the floors:

| Line | Look |
|---|---|
| without back side | 3 pixels, light grey |
| opening of 0 or less | 3 pixels, brown; a door that needs a key has the color of the key: blue, yellow or red |
| floors that differ by more than 24 units | 2 pixels, middle grey |
| floors that differ by 1 to 24 units | 1 pixel, dark grey |
| others | not drawn |

The first row that fits counts. Lines follow the table of §4 in their brightness; a line with a back side has the better one of
its two sides. The colors are meant at full brightness (light table 0). A door needs a key if its line has one of the
key specials 26, 27, 28, 32, 33, 34, 99 or 133 to 137 (chapter 08). A secret line (chapter 10 §3.5) looks like one without back side.

**Order of drawing:** floors, dark spots, lines, aiming line, then the objects from north to south.

**Objects** stand upright on the screen at 3/4 pixel per unit, seen from the south, as in an old role-playing game: the point of
the picture that chapter 09 puts at the object's z is at its place on the map. Who stands farther south is nearer to the camera.
The camera's direction for §2 is 90°.

An object above its floor is moved up on the screen by half of that height × 3/4, and a dark spot marks the floor below it: an
ellipse as wide as the object and half as high, in which the floor is 10 light tables darker.

## 7. Verification

- The state check of every recording gives the same lines with `-view 0`, `1`, `2` and `3`.
- With `-view 0`, the pictures are the same as without this variant.
- Third person: with the back to a wall the camera comes close, the body disappears, and the picture never shows the inside of the
  wall or the black space behind it.
- Third person, standing free: the feet of the player are near row 320 and to the left of the middle.
- Isometric: a player in the middle of a large room sees the walls in the north and east with their textures, and no wall in the
  south and west. A player who walks north moves to the upper left, and one who walks east to the upper right.
- Isometric: the wall of an unknown room to the south never covers the room the player is in. A door rises visibly while it opens.
- With the mouse at rest on a monster, walk sideways: the player keeps looking at it, without trembling.
- From above: an imp in the next room behind a closed door isn't drawn. When the door opens, it appears together with the floor it
  stands on.
- In every view the body shows its back when the player looks away from the camera, and its face when it looks toward it.
- In views 2 and 3, record a game with the mouse and play it back: the same state lines.
