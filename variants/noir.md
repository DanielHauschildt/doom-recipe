# Variant: Noir (black and white, only red survives)

This variant changes the look. Where it differs from chapters 01–16, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option). A § without a chapter means a section of this variant. The game
state is not affected: the state check gives the same lines as the unchanged game.

## 1. Palette

Every palette that is shown (all 14 in `PLAYPAL`, in levels and on every other screen) is converted color by color,
**before** the brightness correction and the clearing of the lowest two bits (chapter 09).

Red, green and blue are the bytes from `PLAYPAL`. All divisions round down.

- **Red survives.** If red is at least 80, at least twice green and at least twice blue, red stays, and green and blue are each divided by 4.
- **Everything else turns grey.** Its brightness is *y* = (77 × red + 150 × green + 29 × blue) ÷ 256. For more contrast, the grey value is
  *y*² ÷ 128 if *y* is below 128, otherwise 255 − (255 − *y*)² ÷ 128, with the division rounded down before subtracting. Red, green
  and blue all get this value.

Palette numbers, light tables and all drawing stay as they are. The palette written by `-framedump`
and the colors in `-videoout` are the converted ones. The palettes for damage are tinted red, so
more of their colors pass the red test: the screen bleeds color when the player is hit.

## 2. Deeper shadows

Wherever the renderer works out a light step (chapter 09) from the light of a sector, that is the sector's light divided by 16, rounded down,
plus the player's extra light, subtract 2. Do this before the correction for walls that run along an axis, and
before limiting the number to the range 0 to 15. It applies to walls, see-through middle textures, floors and
ceilings, objects, and the player's weapon pictures. Full-bright pictures, fixed light tables, the sky
and the shadow effect are unchanged.

## 3. Verification

- The state check of every recording gives the same lines as without this variant.
- Red, green, blue (255, 255, 255) stays white, (0, 0, 0) black and (255, 0, 0) pure red. (0, 255, 0) becomes grey 168.
