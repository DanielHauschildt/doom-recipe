# 03 — Game files, maps, textures, sprites, colors

This chapter describes what is in a game file and how a level comes out of it. Numbers in files have their lowest byte
first. "Signed" and "unsigned" in the tables say how to read them. Offsets count bytes from 0.

When a lump consists of records of equal size, the number of records is its length divided by the record size, rounded
down. Bytes left over at the end are ignored. Unless this chapter says otherwise, numbers that point to something that
doesn't exist are not checked. What happens then is undefined.

## 1. Game files

A game file (WAD) is a collection of named pieces of data, the **lumps**. An IWAD is a complete game. A PWAD adds to it
or replaces parts of it.

### 1.1 Layout

| Offset | Size | Type | Header |
|---|---|---|---|
| 0 | 4 | text | `IWAD` or `PWAD`. Anything else is a fatal error |
| 4 | 4 | signed | number of lumps |
| 8 | 4 | signed | offset of the directory in the file |

The directory has one entry of 16 bytes for each lump:

| Offset | Size | Type | Directory entry |
|---|---|---|---|
| 0 | 4 | signed | offset of the data in the file |
| 4 | 4 | signed | length of the data in bytes |
| 8 | 8 | text | name, filled up with zero bytes. A name of 8 letters has no zero byte |

The two kinds of file are read in the same way, with one difference: a PWAD with more than 4046 lumps is a fatal error.
If the file ends before the data of a lump does, using that lump is a fatal error.

### 1.2 Several files

The IWAD comes first, then the files named after `-file`, in that order. All lumps together form **one list**: file
after file, and within a file in the order of its directory. A lump's **number** is its place in this list, starting at
0.

- A file whose name doesn't end in the three letters `wad` (capitals or not) is a single lump: its data is the whole
  file. Its name is the file name without folders, up to the first dot, in capitals, and cut off after 8 letters.
- A file that can't be opened is left out, with a message.
- A `~` before a file name marks a file that the author is still working on. It is read again at each level start. Only
  one such file is allowed, and it must be the last.

### 1.3 Finding a lump

**By name.** Capitals and small letters count as the same. At most 8 letters are compared, and a zero byte ends a name.
If several lumps have the name, the **last one in the list** wins. So a PWAD replaces lumps of the IWAD. Whether a
missing lump is a fatal error depends on the rule that needs it; where nothing else is said, it is.

**By place.** Floor pictures and sprites are the lumps between two marker lumps. Each marker is found by name, so the
last one with that name counts:

```text
flats:    after F_START, before F_END
sprites:  after S_START, before S_END
```

Everything in between counts, also empty lumps that are markers for a part of the range. An original mistake that must
be kept: if a PWAD brings its own pair of markers, the range lies only in the PWAD, and the lumps in the IWAD are no
longer part of it.

### 1.4 Other lumps

| Lump | Contents |
|---|---|
| `ENDOOM` | text screen shown on exit: 4000 bytes, 80 × 25 pairs of character and color |
| `GENMIDI`, `DMXGUS` | instruments for music on sound cards (chapter 11) |
| names starting with `DS`, `DP`, `D_` | sounds, sounds for the PC speaker, music (chapter 11) |
| `DEMO1` to `DEMO4` | recordings (chapter 12) |
| `DEHACKED` | changes to the game's tables (chapter 15) |

Pictures for the status bar, menus, intermission and finale are in chapter 10.

## 2. Maps

A map is a lump with the map's name, followed by ten lumps. In Doom II the name is `MAP01` to `MAP32`, with a zero
before a single digit. In the other games it is `E`, the episode digit, `M` and the map digit, such as `E1M1`. Only this
first lump is found by name. The ten others are taken **by their place after it**; their own names are never checked.

| Place after the name | Contents | Usual lump name, in capitals | Record size |
|---|---|---|---|
| 1 | things (§2.1) | things | 10 |
| 2 | lines (§2.2) | linedefs | 14 |
| 3 | sides (§2.3) | sidedefs | 30 |
| 4 | points (§2.4) | vertexes | 4 |
| 5 | wall pieces (§2.5) | segs | 12 |
| 6 | subsectors (§2.6) | ssectors | 4 |
| 7 | splits (§2.7) | nodes | 28 |
| 8 | sectors (§2.8) | sectors | 26 |
| 9 | sight table (§2.9) | reject | – |
| 10 | blockmap (§2.10) | blockmap | – |

Records are numbered from 0 in the order of the lump. All numbers in maps are signed 16-bit numbers, except where a
table says otherwise. Positions, heights and offsets are in whole units and are stored as fixed-point numbers.

### 2.1 Things

| Offset | Field |
|---|---|
| 0 | x |
| 2 | y |
| 4 | angle in degrees |
| 6 | thing number, as in `things.json` |
| 8 | options |

| Option | Meaning |
|---|---|
| 1 | appears on skill values 0 and 1 (chapter 01 §0.2) |
| 2 | appears on skill value 2 |
| 4 | appears on skill values 3 and 4 |
| 8 | ambush: the object gets the flag ambush |
| 16 | appears only in a network game |

Several options add up. Other bits have no meaning. Chapter 04 says which things appear and how they are placed.

### 2.2 Lines

| Offset | Field |
|---|---|
| 0 | first point |
| 2 | second point |
| 4 | line flags |
| 6 | line special |
| 8 | tag |
| 10 | front side |
| 12 | back side, or −1 for none |

| Line flag | Meaning |
|---|---|
| 1 | blocks all objects except missiles (chapter 05) |
| 2 | blocks monsters |
| 4 | two-sided |
| 8 | the upper texture starts at the top edge (chapter 09) |
| 16 | the lower or middle texture starts at the bottom edge (chapter 09) |
| 32 | secret: the automap shows it as an ordinary wall, and monsters can't use it |
| 64 | blocks sound (chapter 06) |
| 128 | never shown on the automap |
| 256 | seen: shown on the automap. The game sets it when the line is drawn |

When the level is loaded, each line also gets:

- its **length in x and y**: second point minus first point, with wraparound.
- its **bounding box**: the smaller and larger x, and the smaller and larger y, of its two points.
- its **slope**: *vertical* if its x length is 0. Otherwise *horizontal* if its y length is 0. Otherwise *rising* if its
  y length divided by its x length (chapter 02 §3) is above 0, and *falling* if not.
- its **front sector** and **back sector**: the sectors of its front and back side. A side number of −1 means that there
  is none. A line must have a front sector; one without is a fatal error.

The back sector depends only on the back side, and **not** on the flag two-sided.

### 2.3 Sides

| Offset | Size | Field |
|---|---|---|
| 0 | 2 | x offset of the textures |
| 2 | 2 | y offset of the textures |
| 4 | 8 | name of the upper texture |
| 12 | 8 | name of the lower texture |
| 20 | 8 | name of the middle texture |
| 28 | 2 | sector |

The names become texture numbers (§4.3). An unknown name is a fatal error.

### 2.4 Points

x at offset 0 and y at offset 2.

### 2.5 Wall pieces

A wall piece is the part of one side of a line that borders one subsector.

| Offset | Field |
|---|---|
| 0 | start point |
| 2 | end point |
| 4 | angle: the upper 16 bits of an angle; the lower 16 bits are 0 |
| 6 | line |
| 8 | which side of the line it belongs to: 0 front, 1 back |
| 10 | offset: distance along the line from the start of the side to the start of the piece |

A piece uses the textures of its side. Its **front sector** is the sector of that side. If that side doesn't exist, it
is a fatal error.

Its **back sector** depends on the line's flag two-sided, unlike the back sector of a line:

- Without the flag, it has none, even if the line has a side there.
- With the flag, it is the sector of the line's other side.
- With the flag, but without an existing other side, it is a made-up sector with its floor at raw 1675863, its ceiling
  at raw 7341812, and 0 for its light, special, tag, floor flat and ceiling flat. An original mistake that must be kept.

### 2.6 Subsectors

The number of wall pieces at offset 0, and the first wall piece at offset 2. The pieces of a subsector follow each
other. A subsector belongs to the front sector of its first wall piece.

### 2.7 Splits

A split divides an area by a straight line into a right and a left part. Together the splits form a tree that leads to
the subsectors.

| Offset | Field |
|---|---|
| 0, 2 | x, y of a point on the dividing line |
| 4, 6 | direction of the dividing line, in x and y |
| 8 to 14 | box around the right part: top, bottom, left, right |
| 16 to 22 | box around the left part, in the same order |
| 24 | right part, unsigned |
| 26 | left part, unsigned |

A part with its highest bit (32768) set is a subsector; the remaining 15 bits are its number. Otherwise it is the number
of another split. The tree starts at the **last** split. A map without splits has only subsector 0.

To find the subsector of a point, start at the last split and go on to the part that the point lies in, until that part
is a subsector. The test for the side, with its roundings, is in chapter 05. The **sector of an object** is the one that
its subsector belongs to.

### 2.8 Sectors

| Offset | Size | Field |
|---|---|---|
| 0 | 2 | floor height |
| 2 | 2 | ceiling height |
| 4 | 8 | name of the floor flat |
| 12 | 8 | name of the ceiling flat |
| 20 | 2 | light |
| 22 | 2 | sector special |
| 24 | 2 | tag |

The names become flat numbers (§4.4). At the start of a level no sector has a mover, an object that it heard, or a noise
value (chapter 06).

When everything is loaded, each sector also gets three things:

**Its list of lines**: every line whose front or back sector it is, in the order of the line numbers. A line with the
same sector on both sides is in the list once. Many rules of chapters 06 and 08 go through this list, and its order
matters. Placed one after the other in sector order, the lists of all sectors form one long list. A rule in chapter 08
reads on into the next sector's part.

**Its center**, from which its sounds come. It is the middle of a box around its lines:

1. The west and south edges start at the highest number, the east and north edges at the lowest.
2. Go through the lines in the order of the list, and for each line through its first and then its second point. If the
   point's x is less than the west edge, it becomes the new west edge. **Only otherwise**, if it is greater than the
   east edge, it becomes the new east edge. Treat y in the same way with the south and the north edge.
3. The center's x is the sum of the west and east edges, with wraparound, divided by 2 and cut off toward zero. The
   center's y is found the same way from south and north. Its z is 0.

"Only otherwise" is an original mistake that must be kept: a point that moves the west edge never moves the east edge.
If each point is further west than the one before, the east edge keeps its start value. The center of a sector without
lines is at (0, 0).

**Its block range**: the blocks in which objects are checked when the sector moves (chapter 05). It comes from the edges
of the same box, as found in step 2. The column or row of an edge is (edge − origin of the blockmap ± 32 units) ÷ 128
units, with wraparound, rounded down. The 32 units are added for east and north, and subtracted for west and south. East
is at most the last column and north at most the last row. West and south are at least 0. The opposite limits are not
checked.

### 2.9 Sight table

One bit for each pair of sectors. If the bit is set, there is no line of sight between them (chapter 05).

For an object in sector *a* that looks at one in sector *b*, the bit has the number *a* × number of sectors + *b*. Bit
number *n* is in byte *n* ÷ 8, rounded down. Within the byte it is the bit with the value 2 to the power of the
remainder of *n* ÷ 8, so the lowest bit comes first.

A full table has (number of sectors)² ÷ 8 bytes, rounded up. If the lump is shorter, the bytes after its end are the
following 16, and after those 0. An original mistake that must be kept.

| Missing bytes | Value |
|---|---|
| first to fourth | 4 × *n* + 24 as a 32-bit number, where *n* is the length of the lists of lines (§2.8) of all sectors together |
| fifth to eighth | 0 |
| ninth to twelfth | 50, 0, 0, 0 |
| thirteenth to sixteenth | `0x11`, `0x4A`, `0x1D`, 0 |

### 2.10 Blockmap

A list of signed 16-bit numbers. The map lies under a grid of blocks of 128 × 128 units.

| Place in the list | Contents |
|---|---|
| 0, 1 | x and y of the origin, the southwest corner of the grid |
| 2 | number of columns |
| 3 | number of rows |
| from 4 on | for each block, the place in this list where its line list starts. The blocks go row by row from the south, and in a row from west to east |
| after that | the line lists: line numbers, ended by −1 |

The column of a position is (x − x of the origin) ÷ 128 units, rounded down, with wraparound in the subtraction. The row
is found the same way from y. Positions west or south of the origin give negative numbers.

**An original mistake that must be kept:** it is usual to start each line list with a 0 that isn't meant as a line. The
game doesn't skip it. So line 0 counts as present in every block whose list starts that way (chapter 05).

The game never creates a blockmap itself. At the start of a level there are no objects in any block.

## 3. Level start

A level start happens in this order. Draws are made only in steps 7, 8 and 10.

1. The totals of kills, items and secrets in the level become 0, and so do the kills, items and secrets of all four
   players. The highest frag count for the intermission is 0 and the par time is 180 seconds until chapter 01 replaces
   it.
2. The eye height in the level becomes raw 1 for the local player, even if another player's view is shown.
   This is the sign that no tic of the level has run yet (chapter 04).
3. All sounds stop and the level's music is chosen (chapter 11).
4. All objects and movers of the previous level are gone.
5. The map is found by its name. If it is missing, it is a fatal error. The level clock becomes 0.
6. The map is loaded, with everything from §2. The queue of dead players' bodies and the list of deathmatch starts
   (chapter 04) are emptied.
7. The things of the map are placed, in the order of the lump (chapter 04). This includes the players' bodies, except in
   deathmatch.
8. In deathmatch, each player in the game gets a body at a random start, in the order of the player numbers (chapter
   04).
9. The list of items to come back (chapter 04) is emptied.
10. The sector specials and line specials start (chapter 08).

The position of the random sequence is not reset here (chapter 02 §9).

## 4. Pictures

### 4.1 Picture format

Walls, sprites and the pictures of menus and status bar share one format. Only the pixels that are visible are stored.

| Offset | Type | Field |
|---|---|---|
| 0 | signed 16-bit | width |
| 2 | signed 16-bit | height |
| 4 | signed 16-bit | left offset: how far the picture's left edge is to the left of its anchor point |
| 6 | signed 16-bit | top offset: how far its top edge is above the anchor point |
| 8 | signed 32-bit, one per column | offset of each column from the start of the lump |

A column is a series of **strips**, each a vertical run of pixels:

| Offset | Size | Field |
|---|---|---|
| 0 | 1 | row of the first pixel, 0 to 254. 255 ends the column, with no further fields |
| 1 | 1 | number of pixels *n* |
| 2 | 1 | unused |
| 3 | *n* | the pixels, as color numbers |
| 3 + *n* | 1 | unused |

The next strip follows directly. Rows always count from the top of the picture. Rows that no strip covers are
transparent.

### 4.2 Wall textures

A wall texture is put together from one or more pictures (**patches**).

**`PNAMES`** lists the patches: their number as a signed 32-bit number, then a name of 8 bytes for each. Each name is
found like any other lump (§1.3). A missing patch is a fatal error only if a texture uses it.

**`TEXTURE1`** and **`TEXTURE2`** define the textures. `TEXTURE2` may be missing. Each starts with the number of
textures, a signed 32-bit number. Then follows for each texture its offset from the start of the lump, also signed
32-bit. An offset greater than the length of the lump is a fatal error.

| Offset | Type | Texture |
|---|---|---|
| 0 | 8 bytes | name |
| 8 | 4 bytes | unused |
| 12 | signed 16-bit | width |
| 14 | signed 16-bit | height |
| 16 | 4 bytes | unused |
| 20 | signed 16-bit | number of patches |
| 22 | 10 bytes each | the patches |

| Offset | Type | Patch in a texture |
|---|---|---|
| 0 | signed 16-bit | column of the texture where the patch's left edge lies. It can be negative |
| 2 | signed 16-bit | row of the texture where its top edge lies. It can be negative |
| 4 | signed 16-bit | number of the patch in `PNAMES`, from 0 |
| 6 | 4 bytes | unused |

The left and top offsets in the patch's own picture are ignored.

**Width.** A texture repeats after the largest power of two that isn't greater than its width. A texture with a width of
72 repeats after 64 columns, and its last 8 columns are never shown. An original mistake that must be kept.

**How columns are made.** For each column, count the patches that cover it. What lies outside the texture's width
doesn't count.

- **One patch:** the texture uses the column of the patch as it is in the file, starting at the first pixel of its first
  strip. It ignores the row of the patch in the texture and the row of the strip. An original mistake that must be kept.
- **Several patches:** the column is put together. Each patch, in the order of the texture, writes the pixels of its
  strips at its row plus the strip's row, and later patches cover earlier ones. Pixels below the texture are cut off.
  Pixels above it are cut off in number, but **an original mistake that must be kept**: the pixels that remain are the
  first of the strip and not the last.
- The columns put together this way are stored one after the other from left to right, each with the height of the
  texture. If a texture's stored columns before the current one already take more than 65536 bytes minus the height, it
  is a fatal error.
- **No patch:** a message is written, and for this texture the steps after it stop: columns further right with several
  patches are not put together, and use the column of their last patch like a column with one patch. Chapter 09
  §7 says what the empty column shows.

Only the lowest 16 bits of a column's position in its patch or in the stored columns are kept. The number of patches on
a column is kept as 8 bits, so 256 patches count as none.

Walls read 128 rows from the start of a column, whatever the texture's height is. What appears when that goes past the
column's end, and when a column that was put together is used for a wall with holes, is in chapter 09.

### 4.3 Texture numbers

Textures are numbered from 0, first those of `TEXTURE1`, then those of `TEXTURE2`.

- A name that starts with `-` means no texture, number 0.
- Otherwise the **first** texture with the name counts, unlike for lumps. Capitals and small letters are the same, and
  at most 8 letters are compared.

Number 0 always means "no texture". So the first texture in `TEXTURE1` can never be seen on a wall.

Animated textures and switches are in chapter 08.

### 4.4 Flats

A **flat** is the picture of a floor or ceiling. It is a lump of 4096 bytes: 64 rows of 64 color numbers, from the top
row on, without a header.

The number of a flat is the number of its lump minus the number of the first lump after the start marker (§1.3). Empty
lumps in the range also take up a number. A name is looked up among **all** lumps, so the last lump with that name
counts, even if it isn't a flat. Its number can then be negative or beyond the last flat. An unknown name is a fatal
error.

Animated flats are in chapter 08. The flat that stands for the sky is in chapter 09.

### 4.5 Sprites

A **sprite** is a set of pictures that belong together. Each has a letter, and can have one view from all sides or eight
views. `sprites.json` lists the four-letter names. A state names the sprite and the picture (chapter 00).

The lumps in the sprite range are named like this:

| Place in the name | Meaning |
|---|---|
| 1 to 4 | the sprite's name, capitals or not |
| 5 | the picture: `A` is picture 0, `B` is 1 and so on. After `Z` come `[`, `\` and `]` for 26 to 28 |
| 6 | the view: 0 for all directions, 1 to 8 for one of them. 1 is from the front |
| 7 and 8 | optional: another picture and view that use the same lump **mirrored** |

The views 2 to 8 go around the object in steps of 45°. Chapter 09 says which one is shown.

For each sprite name, all lumps in the range are used in their order. Lumps that don't belong to any name in the list
are ignored. If any `-file` was given, the picture and view from places 5 and 6 use the last lump with the same **full
name** in the whole list (§1.3), so that a PWAD can replace it. The mirrored picture still uses the lump from the range.
An original mistake that must be kept. Width and offsets of a lump outside the range are undefined.

These are fatal errors:

- any other character in places 5 to 8, also a small letter for the picture
- a picture with a view 0 and also another lump, whether view 0 or one of 1 to 8
- two lumps for the same view of a picture
- a picture with some of the views 1 to 8, but not all
- a gap: a picture is missing although a later one exists

A sprite without any lump is allowed. It has no pictures.

### 4.6 Colors

**`PLAYPAL`** holds 14 palettes. Each has 256 colors of three bytes: red, green, blue, 0 to 255. That makes 10752 bytes.

| Palette | Used for |
|---|---|
| 0 | normal view |
| 1 to 8 | red: damage and the berserk pack, from weak to strong |
| 9 to 12 | yellow: items picked up, from weak to strong |
| 13 | green: radiation suit |

Chapter 10 says when each one is shown. The brightness curve of `gamma.json` is applied on the way to the display.

**`COLORMAP`** holds 34 **light tables** of 256 bytes, 8704 bytes in all. Each gives the color number that replaces
another one.

| Light table | Used for |
|---|---|
| 0 to 31 | brightness, from 0, full brightness, to 31, darkest (chapter 09) |
| 32 | invulnerability: shades of gray, with light and dark swapped |
| 33 | all black, never used |

The light visor uses light table 1 for everything.

### 4.7 Player colors

The bodies of players 1 to 3 are drawn with other colors in place of the 16 greens, color numbers 112 to 127. The *n*-th
green becomes the *n*-th color of another group. All other colors stay.

| Player | Colors | Greens are replaced by |
|---|---|---|
| 0 | green | – |
| 1 | gray | 96 to 111 |
| 2 | brown | 64 to 79 |
| 3 | red | 32 to 47 |

The object's flags hold the player number, times 67108864, under the label color. An object with 0 there keeps its
colors.

## 5. Checks

- `e1m1` and `E1M1` find the same lump. With a PWAD that has this map, it is the PWAD's lump.
- For every map of an IWAD, the length of each lump in places 1 to 8 is a multiple of its record size. The sight table
  has at least (number of sectors)² ÷ 8 bytes.
- The totals of kills and items after the level start are those that the intermission shows for this skill.
- Without a deathmatch, the number of draws at the level start is the number of objects created, plus the number of map
  things with a limited first duration, plus the number of sectors with special 1, 2, 3 or 4.
- The texture name `-` gives 0, and so does the name of the first texture in `TEXTURE1`.
- The number of textures is the sum of both texture lumps.
- All sprites of an IWAD load without an error. With a Doom IWAD the sprites that only Doom II has are without pictures.
- For player 1, color 112 becomes 96. For player 3, color 127 becomes 47. For player 2, color 111 stays 111.
