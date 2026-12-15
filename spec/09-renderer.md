# 09 — The 3D picture

What the player sees of the level: which walls, floors, objects and weapons appear on which pixels, and in which color. The chapter
also covers the screen itself, the border around a small view, and the melt between two screens. Status bar, messages, automap, menus and
everything else drawn over the view are in chapter 10.

The picture must match **pixel by pixel**. So every rounding here counts. The picture never changes the game, with one exception
that can be seen only on the automap: a line gets the flag *seen* when it is drawn (§5.1).

## 0. Notation

| Symbol | Meaning |
|---|---|
| a ⊗ b, a ⊘ b | fixed-point multiplication and division (chapter 02), with their roundings, limits and wraparound |
| a × b, a + b, a − b | ordinary calculation with 32-bit wraparound |
| ⌊a⌋ | a rounded down, also when it is negative |
| sin[α], cos[α], tan[α] | the table entry for the table index of the angle α (chapter 02). It is a fixed-point number. The tangent is also taken at the index of α itself, without adding 90° |

The **size** of a number is the number without its sign (chapter 02). "Limited to 0 to 31" means that a smaller value becomes 0
and a larger one 31. Terms of chapter 03 are used as defined there: wall piece, split, strip, flat, light table, texture width.

## 1. The screen

### 1.1 Pixels

The screen has 320 columns and 200 rows. Column 0 is at the left, row 0 at the top. Each pixel holds a color number from 0 to 255. At the
start of the program all pixels are 0.

**Nothing clears the screen between two pictures.** Each picture is drawn over the previous one. Pixels that nothing draws on keep what
they showed before. In the level this happens behind missing textures and when a limit of §15 is reached; the player then sees smeared
remains of earlier pictures. An original mistake that must be kept.

### 1.2 Drawing a flat picture

Status bar, menus, the view border and all other pictures that aren't part of the 3D view are drawn at a position x, y like this:

- The top left corner is at x minus the picture's left offset, y minus its top offset.
- If the rectangle of the picture's width and height from there doesn't lie entirely on the screen, it is a **fatal error**.
- Each pixel of each strip replaces the pixel on the screen. Light tables don't apply. Where the picture is transparent, the screen stays.

A picture can also be drawn **mirrored**: columns from right to left, but with the same corner.

### 1.3 Colors on the display

The display shows a color number through the palette in effect (`PLAYPAL`, chapter 03; which one is chosen in chapter 10) and the
brightness curve of the chosen gamma level, 0 to 4 (`gamma.json`). Each of red, green and blue is replaced by the entry of the
curve. Then the lowest two bits are cleared, because the original hardware had only 64 steps.

Curve 0 isn't neutral: it raises each value below 128 by 1.

The picture was shown on a screen with the proportions 4:3. So a pixel is 1.2 times as high as it is wide. Enlarging the picture is free and
isn't part of the comparison.

With the option `-devparm`, dots in row 199 show how long the last picture took. They are drawn last, over everything, in columns
0, 4, 8 up to 76: the first *n* of these 20 dots get color 255 and the others color 0. *n* is the number of tics of real time
since the last picture, at most 20.

## 2. Size of the view

The setting **view size** goes from 3 to 11 and is 9 at first. The setting **detail** is high at first, or low. A change takes effect
at the start of the next picture.

| View size | Width *V* | Height *H* | Left column | Top row |
|---|---|---|---|---|
| 3 to 9 | 32 × view size | 16.8 × view size, rounded down to a multiple of 8 | (320 − *V*) ÷ 2 | (168 − *H*) ÷ 2 |
| 10 | 320 | 168 | 0 | 0 |
| 11 | 320 | 200 | 0 | 0 |

So size 9 is 288 × 144 pixels, with its corner at column 16, row 12. The status bar takes rows 168 to 199, except at size 11.

In **low detail** the picture is calculated for half as many columns, and each column is shown two pixels wide. Rows stay as they are.

These numbers are used in the whole chapter:

| Symbol | High detail | Low detail |
|---|---|---|
| *d* | 1 | 2 |
| *W*, number of view columns | *V* | *V* ÷ 2 |
| *c*, middle column | *W* ÷ 2 | *W* ÷ 2 |
| *m*, middle row | *H* ÷ 2 | *H* ÷ 2 |

All divisions here come out even. **From here on "column" means a view column, 0 to *W* − 1, and "row" a view row, 0 to *H* − 1.**
View column *x* is shown on *d* screen columns, from left column + *d* × *x* on. All pixels of one view column in a row have the
same color, with the exception of §12.1.

## 3. The eye

The view is drawn while a level is shown, the automap is closed and the game clock isn't 0. It belongs to the viewed player:

- The **eye** is at x and y of the player's body, and at the player's eye height in the level (chapter 04).
- The **view angle** is the body's angle. With the option `-left` or `-right`, for a side screen in a network game, 90° or 270° is
  added to it, and no weapon is drawn.
- The **extra light** of the player, 0 to 2, comes from firing (chapter 07).
- The **fixed light table** of the player is 0 for none, 1 with the light visor or 32 with invulnerability (chapter 04).

### 3.1 Columns and angles

The view covers about 90°. Two relations connect a column with an angle relative to the view angle. Positive angles are to the left.

**From angle to column.** For table index *i*, from 0 (90° to the right) to 4095 (90° to the left), let *t* be tangent entry *i* and
*f* = (65536 × *c*) ⊘ tangent entry 3072.

- If *t* is above raw 131072, *X*(*i*) is 0. If *t* is below raw −131072, *X*(*i*) is *W*.
- Otherwise *X*(*i*) = ⌊(65536 × *c* − (*t* ⊗ *f*) + 65535) ÷ 65536⌋, limited to 0 to *W*.

The column of a relative angle α is *X*(table index of α + 90°).

**From column to angle.** For column *x*, let *i* be the smallest index for which *X*(*i*) is at most *x*. The angle of the column is
*A*(*x*) = *i* × 2¹⁹ − 90°.

*A*(0) is the **edge angle** *E*, half of the view. It is `0x20080000`, a little more than 45°, at every view size.

## 4. Brightness

Every pixel of the level except the sky and shadows is looked up in a light table, 0 for full brightness to 31 for darkest. It
depends on the light of the sector and on the distance.

First the **light step** *q*: ⌊sector light ÷ 16⌋ plus the extra light. The sector is the front sector for a wall, and for an
object the one in whose list it is. For walls, 1 is subtracted if both ends of the wall piece have the same y, and 1 is added if
they have the same x but not the same y. This makes corners easier to see. Then *q* is limited to 0 to 15.

| What | Light table, limited to 0 to 31 | *j* |
|---|---|---|
| walls and objects | 60 − 4 × *q* − ⌊160 × *j* ÷ *V*⌋ | ⌊scale ÷ 4096⌋, at most 47. The scale is from §5.2 or §8.2. A wall's scale counts as unsigned |
| floors and ceilings | 60 − 4 × *q* − ⌊80 ÷ (*j* + 1)⌋ | ⌊distance ÷ 2²⁰⌋, at most 127. The distance is from §6.2 and counts as unsigned |

Some things have their own brightness. The first line that fits counts:

| Case | Light table |
|---|---|
| sky | always 0, also with invulnerability or the visor. An original mistake that must be kept |
| shadowed object or weapon | none, see §12.1 |
| the player has a fixed light table | that one, for everything else |
| object or weapon whose state is full bright | 0 |
| weapon | as for objects, with *j* = 47 |

## 5. Walls

### 5.1 Which walls are visible

**The way through the level.** The walls are visited from near to far, along the tree of splits (chapter 03). Start at the last split:

1. Find the side of the split on which the eye lies (§5.6). Visit that part first, completely.
2. Then visit the other part, but only if its box may be visible. Otherwise skip everything in it, also its objects and floors.

A part is another split or a subsector. A map without splits has only subsector 0, which is visited directly.

**Is a box visible?** If the eye is strictly inside the box, yes. Otherwise two corners of the box are its left and right end as
seen from the eye:

| The eye is | Left end | Right end |
|---|---|---|
| north-west | north-east corner | south-west corner |
| north | north-east | north-west |
| north-east | south-east | north-west |
| west | north-west | south-west |
| east | south-east | north-east |
| south-west | north-west | south-east |
| south | south-west | south-east |
| south-east | south-west | north-east |

West means that x is at most the west edge, east that x is at least the east edge, and the same for south and north. If both fit because the box has no width or height, west and north count. Find the
columns between the two ends by the steps for wall pieces below, with the angles from the eye to these two corners. The box is
visible in these cases:

- The angle between the ends, as calculated in step 1, is 180° or more.
- It isn't outside the view, it covers at least one column, and at least one of its columns isn't closed yet.

**In a subsector** this happens in order:

1. Its floor and then its ceiling get a surface (§6.1).
2. If this is the first subsector of its sector in this picture, the sector's objects are looked at (§8.1).
3. Its wall pieces are visited in the order of the file.

**Columns of a wall piece.** All angles and comparisons are unsigned and wrap around.

1. Let *b* be the angle from the eye to the start point and *b*′ the one to the end point (chapter 02). If *b* − *b*′ is 180° or more, the
   wall is seen from behind and isn't drawn.
2. Subtract the view angle from both. This gives the left angle *l* and the right angle *r*. The span is *b* − *b*′.
3. If *l* + *E* is more than 2 × *E*, the left end is outside: if *l* + *E* − 2 × *E* is at least the span, the piece isn't
   visible. Otherwise *l* becomes *E*.
4. If *E* − *r* is more than 2 × *E*, the right end is outside: if *E* − *r* − 2 × *E* is at least the span, the piece isn't
   visible. Otherwise *r* becomes −*E*.
5. The piece covers the columns from the column of *l* up to, but not including, the column of *r* (§3.1). If both are the same,
   it isn't visible.

**Kinds of wall pieces.** The front sector is the sector of the subsector. The back sector is that of the wall piece (chapter 03).

| Kind | Condition | What it does |
|---|---|---|
| solid | there is no back sector | closes its columns |
| shut | the back ceiling is at or below the front floor, or the back floor is at or above the front ceiling | closes its columns |
| open | not shut, and ceiling heights or floor heights differ | leaves its columns open |
| plain | heights are the same, but the ceiling flats, floor flats or sector lights differ, or the side has a middle texture | leaves its columns open |
| nothing to see | everything above is the same and there is no middle texture | isn't drawn at all |

Flats are compared by their number in the map, not by the picture that an animation shows.

**Stretches.** Walls drawn earlier are nearer. Once a solid or shut piece has covered a column, that column is **closed**: nothing
that is visited later appears in it. So a wall piece is drawn in **stretches**: each unbroken run of its columns that aren't
closed yet, from left to right. After a solid or shut piece, all its columns are closed.

Every stretch marks its line as *seen* for the automap. §15 limits the number of stretches.

### 5.2 Scale

The **scale** is the number of screen pixels per unit, as a fixed-point number. For a wall piece let

- *n* = the angle of the piece + 90°
- *s* = the size of *n* − *b*, with the difference taken as a signed number, but at most 90°. A difference of exactly 180° also
  gives 90°. *b* is the angle to the start point from §5.1 step 1, before any cutting
- *r* = the distance for drawing walls from the eye to the start point (chapter 02)
- *D* = *r* ⊗ sin[90° − *s*], the distance of the eye from the straight line through the wall
- *g*(*x*) = 90° + view angle + *A*(*x*) − *n*

The **true scale** in column *x* follows from *p* = ((65536 × *c*) ⊗ sin[*g*(*x*)]) × *d* and *w* = *D* ⊗ sin[90° + *A*(*x*)]:

- If *w* is more than ⌊*p* ÷ 65536⌋, it is *p* ⊘ *w*, but at least raw 256 and at most 64.
- Otherwise it is 64.

Only the first and the last column of a stretch use their true scale. With *x*₁ the first and *x*₂ the last column and *S*₁ and
*S*₂ their true scales, the scale in column *x* is

**S(x) = S₁ + (x − x₁) × e**, with the step *e* = (*S*₂ − *S*₁) ÷ (*x*₂ − *x*₁), cut off toward zero.

A stretch of one column has only *S*₁. Because of the rounding and the limit of 64, walls very close to the eye or seen at a flat
angle are distorted. An original mistake that must be kept.

### 5.3 Edges

The row at which a height *h* appears is calculated in 4096ths of a row. With *k* = ⌊(*h* − eye height) ÷ 16⌋:

**R(h, x) = 4096 × m − (k ⊗ S₁) − (x − x₁) × (e ⊗ k)**

- The **first row below** the height *h* is ⌊(*R* + 4095) ÷ 4096⌋.
- The **last row above** the height *h* is ⌊*R* ÷ 4096⌋.

Both can lie outside the view, and the last row above can be one less than the first row below.

**Between two skies:** if the front ceiling and the back ceiling both show the sky, the **back** ceiling height is used in place
of the front ceiling height, in all of §5.3 to §5.5. So no wall appears between two parts of the sky. The kind of the wall piece
(§5.1) and the hiding of objects (§9.1) still use the real height.

### 5.4 Rows of a wall

Each column remembers which rows are still free: *U* is the last row covered from above, *L* the first row covered from below. At
the start of each picture *U* is −1 and *L* is *H*. Both are kept as signed 16-bit numbers and wrap around.

**Which surfaces go on.** A stretch first decides whether the ceiling and the floor in front of it end here:

| | Ends at this wall if | But never if |
|---|---|---|
| ceiling | the piece is solid or shut, or ceiling heights, ceiling flats or sector lights of front and back differ | the front ceiling is at or below the eye and isn't sky |
| floor | the piece is solid or shut, or floor heights, floor flats or sector lights differ | the front floor is at or above the eye |

If the ceiling ends, its surface is prepared for this stretch (§6.1). Then the same for the floor.

**Which textures are drawn:**

| Texture | Drawn if | Area |
|---|---|---|
| middle, on a solid piece | the side has one | from the front ceiling down to the front floor |
| upper | there is a back sector, its ceiling is lower than the front ceiling, and the side has an upper texture | from the front ceiling down to the back ceiling |
| lower | there is a back sector, its floor is higher than the front floor, and the side has a lower texture | from the back floor down to the front floor |
| middle, with a back sector | the side has one | drawn later (§10) |

**In each column**, from left to right:

1. The wall's first row *a* is the first row below the front ceiling, but at least *U* + 1.
2. If the ceiling ends here, rows *U* + 1 to the smaller of *a* − 1 and *L* − 1 are added to the ceiling's surface, if there are any.
3. The wall's last row *z* is the last row above the front floor, but at most *L* − 1.
4. If the floor ends here, rows from the larger of *z* + 1 and *U* + 1 to *L* − 1 are added to the floor's surface, if there are any.
5. On a solid piece, the middle texture fills rows *a* to *z*. The column is done.
6. With an upper texture: its last row *y* is the last row above the back ceiling, but at most *L* − 1. If *y* is at least *a*,
   the texture fills rows *a* to *y*, and *U* becomes *y*. Otherwise *U* becomes *a* − 1. Without an upper texture *U* becomes *a*
   − 1 if the ceiling ends here, and otherwise stays.
7. With a lower texture: its first row *y* is the first row below the back floor, but at least *U* + 1, with the new *U*. If *y*
   is at most *z*, the texture fills rows *y* to *z*, and *L* becomes *y*. Otherwise *L* becomes *z* + 1. Without a lower texture
   *L* becomes *z* + 1 if the floor ends here, and otherwise stays.

If floor and ceiling have the **same** surface, which happens when both show the sky (§6.1), the rows of step 4 **replace** those
that step 2 has just added in this column. The rows from step 2 are then not drawn, and the old picture stays visible there. An
original mistake that must be kept.

If a texture is missing where one is needed, nothing is drawn in its place. Whatever is visited later fills these rows, usually
the floor or ceiling behind. If nothing does, the old picture stays visible.

### 5.5 Texture on a wall

**Column of the texture.** For column *x* it is

**⌊(o − (tan[g(x)] ⊗ D)) ÷ 65536⌋**

Here *o* is *r* ⊗ sin[*s*], made negative if *n* − *b*, unsigned, is less than 180°. The x offset of the side and the offset of
the wall piece are added to it. The table index of *g*(*x*) can be 4096 or more at flat angles; the tangent table is then read
past its end (chapter 02).

**Row of the texture.** In row *y* it is

**⌊(T + (y − m) × v) ÷ 65536⌋, remainder by 128, from 0 to 127**

- *v* = ⌊(2³² − 1) ÷ *S*(*x*)⌋, with the scale as an unsigned number. The result then counts as signed.
- *T* is the height of the texture's top edge above the eye: the height from the table, minus the eye height, plus the y offset of the side.

| Texture | Top edge, normally | If the line has the flag | Top edge then |
|---|---|---|---|
| middle, on a solid piece | front ceiling | 16 | front floor + height of the texture |
| upper | back ceiling + height of the texture | 8 | front ceiling |
| lower | back floor | 16 | front ceiling |

Animated walls and switches show another texture than the map names (chapter 08). The **height** used here is that of the texture
that the map names; the picture is that of the texture shown.

The remainder is never negative: row −1 is row 127. §7 says what a column contains in rows beyond the texture's height.

### 5.6 On which side a point lies

For splits use the test that finds the subsector of a point (chapter 05). §9.2 needs the same test for a wall piece: the line then
starts at the start point of the piece, and its lengths in x and y are end point minus start point. Front is the right side, seen
from start to end.

## 6. Floors, ceilings and sky

### 6.1 Surfaces

Floors and ceilings aren't drawn sector by sector. Parts with the same height, the same flat and the same sector light form one
**surface**. In each column a surface has at most one unbroken run of rows. The division into surfaces decides where a row of the
picture starts, and so affects single pixels. It also counts for a limit (§15).

**When a subsector is visited**, its floor gets a surface if it is below the eye, and then its ceiling if it is above the eye or
is sky. They take the **first** surface of this picture, in the order of creation, that has the same height, flat (by its number
in the map) and light. If there is none, a new one is created. All parts of the sky, whatever their height and light, count as the
same.

**When a stretch ends the floor or ceiling** (§5.4), the surface is checked first: if it already has rows in any column of the
stretch, a new surface with the same properties is created. The floor or ceiling of this subsector uses the new one from then on,
also for the remaining stretches and wall pieces. This happens even if the stretch then adds no rows. Only the one that was
checked changes: if floor and ceiling had the same surface, the other keeps the old one until its own check.

After all walls, the surfaces are drawn in the order of their creation.

### 6.2 Texture on a floor or ceiling

A surface is drawn in **runs**: in each row, every longest unbroken series of columns that belong to this surface is one run. The
calculation is made for the first column of the run and then goes on in equal steps. So the same pixel can look different if the
run starts elsewhere.

For a run in row *y* that starts in column *x*:

- *h* = the size of (height of the surface − eye height)
- *t* = *h* ⊗ ((65536 × *V* ÷ 2) ⊘ the size of (65536 × (*y* − *m*) + 32768)). This is the **distance**, also for the brightness (§4)
- *l* = *t* ⊗ (1 ⊘ the size of cos[*A*(*x*)]), with the fixed-point number 1
- the place in the map: *px* = eye x + (cos[view angle + *A*(*x*)] ⊗ *l*), and *py* = −eye y − (sin[view angle + *A*(*x*)] ⊗ *l*)
- the step per column: *dx* = *t* ⊗ (cos[view angle − 90°] ⊘ (65536 × *c*)), and *dy* = *t* ⊗ −(sin[view angle − 90°] ⊘ (65536 × *c*))

Place and step are packed into one 32-bit number each, with the x value in the upper half and the y value in the lower half:

**pack(a, b) = 65536 × (⌊a ÷ 64⌋ mod 65536) + (⌊b ÷ 64⌋ mod 65536)**, where mod gives the remainder from 0 to 65535.

In the *i*-th column of the run, counted from 0, the packed place is *N* = pack(*px*, *py*) + *i* × pack(*dx*, *dy*), with
wraparound as an unsigned number. The pixel comes from the flat's

- column ⌊*N* ÷ 2²⁶⌋, 0 to 63
- row ⌊*N* ÷ 2¹⁰⌋, remainder by 64.

When the lower half overflows, it carries over into the upper half. An original mistake that must be kept.

So flats lie in a fixed grid of 64 × 64 units in the map, with their rows running south. Animated flats show another picture
(chapter 08). The light table follows from §4, with the light of the surface, and is the same for the whole run.

### 6.3 Sky

A floor or ceiling with the flat for the sky shows the sky texture in its place. The name of this flat is `F_SKY1`. Chapter 01 says which texture the sky has.

The sky is drawn column by column. For column *x* the texture column is ⌊(view angle + *A*(*x*)) ÷ 2²²⌋, so 1024 columns make a
full turn. The row is calculated as in §5.5, with *T* = 100 units and *v* = ⌊⌊65536 × 320 ÷ *W*⌋ ÷ *d*⌋.

So the sky doesn't move when the eye moves. Its rows repeat after 128: at full size, rows from 128 on show its top again. In small
views it is shrunk in height. An original mistake that must be kept.

## 7. What a texture column contains

Walls, sky, sprites and walls with holes read a column as a series of bytes: pixel 0, pixel 1 and so on. Chapter 03 says how the
columns of a texture are made. For walls, with or without holes, and for the sky, the column number is first replaced by its remainder by the texture width (the
largest power of two that isn't greater than the real width). The remainder is never negative.

Nothing checks whether the pixel exists. **Original mistakes that must be kept:**

| Column | What comes after its last pixel |
|---|---|
| of a texture, taken from one patch | the bytes that follow in the patch's file: the rest of the strip, the two unused bytes and the head of the next strip, the following strips and columns |
| of a texture, put together from several patches | the next column that was put together for this texture |
| of a sprite strip | the bytes that follow in the sprite's file |

A patch column without any strip has no first pixel. It is read from 3 bytes after its beginning, so from the third byte after its
end mark.

So a wall higher than its texture repeats only if the texture is 128 high. Lower textures show stray colors in the rows between
their height and 127. Higher textures show only their first 128 rows. Pixels that no patch covers in a put-together column are 0.
A column without any patch is undefined; use the first put-together column of the texture. A patch column with gaps shows the
heads of its strips as colors.

**After the end of the file** the original shows unrelated memory. Use 0.

**After the last put-together column** of a texture it shows unrelated memory too. The closest match is this. Let *n* be the size
of all put-together columns of the texture in bytes, rounded up to a multiple of 8. From byte *n* on, 32-bit numbers with the
lowest byte first follow:

| Byte | Value |
|---|---|
| *n* | *n* + 40 |
| *n* + 16 | 1 |
| *n* + 20 | `0x1D4A11` |

All other bytes are 0, also those between the last column and byte *n*.

## 8. Objects

### 8.1 Which objects are drawn

When the first subsector of a sector is visited, all objects in the sector's list are looked at, in the order of the list (chapter
05: the one linked last comes first). It doesn't matter whether their own part of the sector is visible. Objects of a sector whose
subsectors are all skipped aren't drawn. Objects that aren't in a sector's list, such as those with the flag not in sector list,
never appear.

For each object, let *ox* and *oy* be its x and y minus those of the eye, and *C* and *Z* the entries cos[view angle] and sin[view angle].

1. Its **depth** is (*ox* ⊗ *C*) + (*oy* ⊗ *Z*). If it is less than 4 units, the object isn't drawn.
2. Its **side distance** is *q* = (*ox* ⊗ *Z*) − (*oy* ⊗ *C*), positive to the right. If the size of *q* is more than 4 × depth,
   it isn't drawn. 4 × depth wraps around, so objects at a depth of 8192 units or more can vanish. An original mistake that must
   be kept.
3. Its picture is found: sprite and picture are those of the object. If they don't exist, it is a fatal error.
4. If the picture has eight views, the view is ⌊(angle from the eye to the object − the object's angle + 202.5°) ÷ 45°⌋ + 1,
   calculated with unsigned wraparound. So view 1 shows an object that looks at the eye. The lump and whether it is mirrored
   depend on the view (chapter 03).

### 8.2 Size and place

Let the **column scale** be *a* = (65536 × *c*) ⊘ depth. The width and the offsets of the picture are in pixels, where one pixel
is one unit.

- First column: *x*₁ = ⌊(65536 × *c* + ((*q* − left offset) ⊗ *a*)) ÷ 65536⌋. If it is more than *W*, the object isn't drawn.
- Last column: *x*₂ = ⌊(65536 × *c* + ((*q* − left offset + width) ⊗ *a*)) ÷ 65536⌋ − 1. If it is below 0, the object isn't drawn.

Each object that gets past these tests counts for the limit of 128 in §15, even if it turns out that no pixel is visible. It is
drawn in those columns that are in the view.

- **Scale** *S* = *a* × *d*. It decides the brightness (§4), the order and what hides the object (§9).
- **Column of the picture** in column *x*: with *i* = 1 ⊘ *a* (1 as a fixed-point number), it is ⌊(*x* − *x*₁) × *i* ÷ 65536⌋.
  Mirrored it is ⌊(65536 × width − 1 − (*x* − *x*₁) × *i*) ÷ 65536⌋. If this column doesn't exist in the picture, it is a fatal
  error.
- **Top edge** *T* = the object's z + top offset − eye height.
- **Row step** *v* = ⌊*i* ÷ *d*⌋.

### 8.3 Drawing a column with strips

Objects, weapons and walls with holes are drawn strip by strip, from the top down. With *T*, *v* and the scale *S*, for a strip
that starts at row *t* of the picture and has *n* pixels:

- It begins at *e* = 65536 × *m* − (*T* ⊗ *S*) + *S* × *t* and ends at *e* + *S* × *n*.
- It covers rows ⌊(*e* + 65535) ÷ 65536⌋ to ⌊(*e* + *S* × *n* − 1) ÷ 65536⌋.
- Only rows below the column's **upper limit** and above its **lower limit** are drawn (§9).
- In row *y* it shows pixel ⌊(*T* − 65536 × *t* + (*y* − *m*) × *v*) ÷ 65536⌋, remainder by 128 from 0 to 127, counted from the
  first pixel of the strip.

By rounding, the pixel can lie just outside the strip. §7 says what is there.

## 9. What hides an object

Objects aren't compared with walls pixel by pixel. Each is compared as a whole with every stretch of §5. The known errors follow
from this: objects that stick through a wall, are cut off at a step next to them, or cover each other wrongly. Original mistakes
that must be kept.

### 9.1 What a stretch hides

A stretch can hide the lower part of objects behind it, the upper part, or both. For each column it keeps a limit for either.

| It hides | Condition | Only objects |
|---|---|---|
| below | the piece is solid | all |
| below | the front floor is higher than the back floor | whose z is less than the front floor |
| below | otherwise: the back floor is above the eye | all |
| above | the piece is solid | all |
| above | the front ceiling is lower than the back ceiling | whose top edge (z + top offset) is above the front ceiling |
| above | otherwise: the back ceiling is below the eye | all |

Then these two cases change the result:

- **Shut pieces.** If the back ceiling is at or below the front floor, it hides below, for all objects. If the back floor is at or
  above the front ceiling, it hides above, for all objects.
- **Middle texture on a piece with a back sector.** If the stretch so far doesn't hide below, it now does, for all objects. The
  same for above.

"All" has one exception: an object with z or top edge at the highest or lowest number.

**The limits in each column:**

| Limit | Normally | Exception |
|---|---|---|
| lower: only rows above it are visible | *L* of the column after this stretch was drawn | −1 if the piece is solid or the back ceiling is at or below the front floor: nothing is visible |
| upper: only rows below it are visible | *U* of the column after this stretch was drawn | *H* if the piece is solid or the back floor is at or above the front ceiling: nothing is visible |

### 9.2 Order of drawing and hiding

All objects of §8 are drawn in the order of their scale, smallest first. With the same scale, the one that was looked at first is
drawn first.

Before an object is drawn, all stretches are compared with it, from the last drawn to the first. Stretches that share no column
with it, and those that hide nothing and have no middle texture to draw later, are left out. Only the columns that both share are
affected. Let the larger and the smaller scale be those of the stretch's two ends.

1. The stretch is **behind** the object if its larger scale is less than the object's. It is also behind if its smaller scale is
   less than the object's and the object's x and y lie on the front side of the wall piece (§5.6).
2. If it is behind and has a middle texture with holes, that texture is drawn now in the shared columns (§10). The stretch has no
   other effect.
3. If it isn't behind, it hides the object by the rules of §9.1: in each shared column, its lower limit applies if it hides below
   and the object has no lower limit in this column yet. The same for the upper limit.

So in each column the **first** stretch found, which is the one visited last, decides. A lower limit of exactly −2 counts as "no
limit yet". An original mistake that must be kept.

Columns that have no limit at the end get −1 as upper and *H* as lower limit. Then the object is drawn.

## 10. Walls with holes

The middle texture of a wall piece that has a back sector can have transparent parts, such as bars. It is drawn per stretch, after
the floors:

- while the objects are drawn, as soon as one is in front of it (§9.2)
- for all columns that remain, after the last object: stretch by stretch, from the last to the first.

Each column of a stretch is drawn only once.

In column *x*:

- The texture column is calculated as in §5.5, and its lowest 16 bits are kept as a signed number. If this number is 32767, the
  column is never drawn.
- *S* = *S*(*x*) and *v* = ⌊(2³² − 1) ÷ *S*⌋, as for walls.
- *T* is the height of the texture's top edge minus the eye height, plus the y offset of the side. The top edge is at the lower
  one of the front and back ceiling. If the line has the flag 16, it is at the higher one of the two floors plus the height of the
  texture. This is the height of the texture shown, also when it is animated, unlike in §5.5. Skies make no difference here.
- It is drawn strip by strip (§8.3) between the limits that this stretch keeps (§9.1).
- The brightness is that of a wall (§4), with the light of the front sector of the wall piece itself.

The texture appears **only once** in height and doesn't repeat.

**Head of the strips.** The strips of a column are read from 3 bytes before the column's first pixel (§7). For a column taken from
one patch this is correct. A column put together from several patches has no strips: its colors are read as if they were heads of
strips, and wrong lengths and rows result. An original mistake that must be kept. For the first put-together column of a texture
nothing is drawn. For others the drawing stops where the put-together columns end.

## 11. The weapon

After everything else, the weapon picture and then the flash picture are drawn, each if it isn't empty (chapter 07). Nothing hides
them. They are drawn like an object, with these differences:

- The picture is view 1 of the state's sprite, or its only one. If it doesn't exist, it is a fatal error.
- The column scale is *a* = ⌊65536 × *W* ÷ 320⌋. The step *i* is ⌊65536 × 320 ÷ *W*⌋, not 1 ⊘ *a*.
- In place of the side distance *q* stands the x of the picture minus 160 units.
- *T* = 100.5 units − y of the picture + top offset.
- They have no limit in number. The upper limit is −1 and the lower limit *H* in all columns.
- The brightness comes from the light of the sector that the player's body is in (§4).
- They are shown as a shadow (§12.1) if the player's invisibility still lasts more than 128 tics, or if the remaining tics have a
  remainder by 16 of 8 or more. So it blinks at the end.
- The player's color (§12.2) doesn't change them.

The weapon's height is fixed to the middle of a 200-row picture. At view size 11 it therefore sits 16 rows lower in the view than
at size 10, and more of it is cut off.

## 12. Special colors

### 12.1 Shadows

Objects with the flag shadowed, and the weapon while the player is invisible, aren't drawn with their own colors. They blur what
is already on the screen.

- The rows covered are found as in §8.3, with the limits of the column. After that, a strip never draws in the first and last row of the view: if it starts at row 0, it
  starts at row 1; if it ends at row *H* − 1, it ends at *H* − 2.
- Each pixel takes the color that is now in the row below it or above it, in the same screen column, changed by **light table 6**.
- Whether below or above follows a fixed pattern of 50 steps:

| Steps | + is the row below, − the row above |
|---|---|
| 1 to 10 | + − + − + + − + + − |
| 11 to 20 | + + + − + + + − − − |
| 21 to 30 | − + − − + + + + − + |
| 31 to 40 | − + + − − + + − − − |
| 41 to 50 | − + + + + − + + − + |

The pattern goes on by one step for each row of each strip drawn this way, and starts again after step 50. It starts at step 1
when the program starts and is **never** set back: not at a new object, a new picture or a new level. The order is: object by
object, columns from left to right, strips and rows from the top down. Because each pixel changes the screen, it affects the
pixels after it.

In low detail both screen columns of a view column use the same step, but each reads its own neighbor. The step goes on only once per row.

A strip without a visible row uses no step. Neither full brightness nor the fixed light table has an effect on a shadow.

### 12.2 Player colors

The flag value color (bits 26 and 27 of the flags) of an object is 0 for the first player, 1, 2 or 3 for the others. Before the
light table is applied, the 16 green colors `0x70` to `0x7F` are replaced by 16 others in the same order. All other colors stay.

| Value | First of the 16 colors | Look |
|---|---|---|
| 1 | `0x60` | gray |
| 2 | `0x40` | brown |
| 3 | `0x20` | red |

Objects with a value other than 0 have one more difference: in §8.3 there is **no** remainder by 128. If the pixel number is −1,
the byte just before the strip's first pixel is shown. Shadowed objects ignore the value.

## 13. Order of the whole picture

1. The status bar is drawn (chapter 10). When the automap is open, it is drawn before that, and steps 2 to 6 and the view border
   don't happen.
2. Walls, in the order of visiting (§5). Floors and ceilings are only recorded.
3. Surfaces, in the order of creation (§6).
4. Objects from far to near, with the walls with holes behind them (§9.2).
5. The remaining walls with holes (§10).
6. The weapon (§11).
7. Messages (chapter 10), the view border (§14), the pause sign and the menu (chapter 10), in this order.

Later steps cover earlier ones. Where two rules draw the same pixel, the later one counts.

## 14. Border and melt

### 14.1 The view border

At view sizes 3 to 9, rows 0 to 167 outside the view show a pattern with a frame:

1. The flat `GRNROCK` in Doom II, otherwise `FLOOR7_2`, repeated every 64 pixels from the screen's top left corner.
2. Pictures around the view, drawn by §1.2 in this order. With the view from column *l* to *r* and from row *t* to *b*:

| Picture | Positions |
|---|---|
| `BRDR_T` | x = *l*, *l* + 8, … up to *r*; y = *t* − 8 |
| `BRDR_B` | the same x; y = *b* + 1 |
| `BRDR_L` | x = *l* − 8; y = *t*, *t* + 8, … up to *b* |
| `BRDR_R` | x = *r* + 1; the same y |
| `BRDR_TL`, `BRDR_TR`, `BRDR_BL`, `BRDR_BR` | the corners: x = *l* − 8 or *r* + 1, y = *t* − 8 or *b* + 1 |

The border isn't drawn in every picture. A counter says for how many more pictures it is needed. When the size of the view
or the detail changes, the counter becomes 3. In each picture with a view smaller than 320 columns and the automap closed, it also becomes 3 if

- the menu is open, or was open in the previous picture,
- or the mark "automap hides the view" (chapter 10 §0.5) was set at the previous picture. This is the case after the automap was open,
  but the mark can also stay set with the automap closed,
- or this is the first picture of the level phase, or the first one after a change of the view size or the detail.

Then, if the counter isn't 0, the whole border is drawn and the counter goes down by 1. So what the menu leaves on
the border stays until the next time it is drawn. Chapter 10 says when a message line restores the border behind it.

### 14.2 The melt

When one kind of screen follows another, the old picture melts away. This happens if

- the phase (level, intermission, finale, title pages; chapter 01) is not the one of the previous picture. Before the first
  picture it counts as title pages, so a program that starts with the title pages starts without a melt. One that
  starts with a level starts with a melt
- or a level starts, also when the previous picture already showed a level
- or a rule in chapter 10 asks for it.

The new picture is first drawn completely, with the menu, on top of the old one. Then the old picture is shown again and the melt
begins. No tics run during the melt.

The screen is divided into 160 bands, each two pixels wide and 200 high. Each has an **offset**. The start values need **320
display draws**, all made at the start of the melt, after the new picture was drawn:

1. The first offset is −(draw, remainder by 16).
2. Each next offset is the one before + (draw, remainder by 3) − 1. If that is above 0, it becomes 0. If it is −16, it becomes −15.

320 offsets are made this way, but only the first 160 are used, from left to right. An original mistake that must be kept.

In each **step** of 1/35 second, every band moves:

| Offset | Change |
|---|---|
| below 0 | + 1. The band still waits |
| 0 to 15 | + offset + 1 |
| 16 to 199 | + 8 |
| 200 | none. The band is done |

An offset never becomes more than 200. With an offset *f* of 0 or more, the band shows the new picture in rows 0 to *f* − 1, and
below it the old picture moved down by *f* rows. With a negative offset it shows the old picture.

Each time the screen is refreshed, as many steps are made as 35ths of a second have passed, at least one. The menu, if it is open,
is drawn over every refresh. The melt ends with the first refresh in which no band has changed in any of its steps.

## 15. Limits

| Limit | What happens beyond it |
|---|---|
| 256 stretches of walls in a picture | further stretches aren't drawn, change no rows or surfaces, hide no objects and don't mark their line as seen. Their columns are still closed if the piece is solid or shut, so there the old picture shows through |
| 128 objects in a picture | further objects aren't drawn. The count is in the order in which they are looked at, not by distance |
| 128 surfaces in a picture | creating the 129th is a fatal error |
| 32 closed areas | fatal error, see below |
| 20480 remembered columns | fatal error after all walls were visited and before the surfaces are drawn, see below |

**Closed areas.** A counter starts at 2 in each picture. A closed area is an unbroken run of closed columns; what lies left of the
view and what lies right of it are two more. When a solid or shut piece closes its columns, count the closed areas that overlap
these columns or lie directly next to them:

- none: the counter goes up by 1.
- one: it stays.
- *n* areas, 2 or more: it changes by 2 − *n*. An original mistake that must be kept: one more than the true number remains each time.

If the counter is above 32 after all wall pieces of a subsector, it is a fatal error.

**Remembered columns.** For each stretch, add its number of columns once for each of these that applies:

- it has a middle texture and a back sector
- it hides above (§9.1), and its upper limit isn't the fixed value *H*
- it hides below, and its lower limit isn't the fixed value −1.

**Drawing outside the screen.** If a column of a wall, the sky, an object or a weapon is to be drawn with a first row below 0 or a
last row of 200 or more, it is a fatal error. This can only follow from the 16-bit limits of §5.4.

## 16. Known oddities

These all follow from the rules above and must be kept. They need no rule of their own.

| What the player sees | Where it comes from |
|---|---|
| thin vertical lines of floor color below a wall end | points of wall pieces are rounded to whole units in the map file, and angles and columns are rounded too (§3.1) |
| long walls that shake when the player moves | roundings in angle and distance (chapter 02) |
| walls at the player's nose that are too small or stretched | the limit of the scale (§5.2) |
| remains of old pictures | missing textures (§5.4) and limits (§15) |
| stray colored pixels on walls | textures that aren't 128 high (§7) |
| bars made of several patches that show colored columns | §10 |
| walls running east–west darker, north–south brighter | §4 |
| normal sky while everything else is gray | §4 |
| the weapon lower at full size | §11 |

## 17. Checks

**Values that can be calculated**

| Value | Result |
|---|---|
| *f* (§3.1) for *W* = 320, 288, 160 | raw 10477766, 9429989, 5238883 |
| *A*(0), *A*(*c*) | `0x20080000` and 0, at every width |
| *A*(319) for *W* = 320 | `0xE0200000` |
| *X*(2048) | *c* |
| light table of a floor with *q* = 10 at *j* = 0, 4, 9, 19, 39, 127 | 0, 4, 12, 16, 18, 20 |
| light table of a floor with *q* = 8, *j* = 9 | 20 |
| light table of a wall with *q* = 10, *V* = 320, at *j* = 0 and 47 | 20 and 0 |
| counter of closed areas (§15) after one solid wall across the whole view | 2 |
| the same after a solid wall that touches neither edge of the view | 3 |

**Things to look at**

- Each view size from 3 to 11 in high and low detail: place of the view, border, sky and weapon. In low detail all pixels come in
  pairs, except in shadows.
- Open the menu over a small view and close it: no remains on the border.
- A spectre and a half-invisible player: the blur flickers also when nothing moves and the game goes on.
- Invulnerability: everything gray, with a normal sky. Visor: everything bright, also far away.
- Firing in a dark room makes walls, floors and objects brighter for a moment.
- Multiplayer: the four players are green, gray, brown and red.
- An object behind bars is covered by them; one in front of them covers them.
- In Doom II, walk from MAP11 to MAP12: the sky stays the same (chapter 01).
- Each change between title, level, intermission and finale melts, and so does every new level.
- Two runs of the same recording with one picture per tic give the same pictures from start to end. In a second
  recording played after it, shadows can differ, because their pattern goes on.
