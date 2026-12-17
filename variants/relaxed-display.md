# Variant: Relaxed display (same game, looser pictures)

This variant makes the copied rules of chapter 00 §1.1 that cost the most speed free. Where it differs from chapters 01–16, **this
variant wins**; everything it does not mention stays as specified there. It always applies (no option). A § without a chapter means a
section of this variant. The game is not affected: the state check gives the same lines as the unchanged game, for every recording.

## 1. Every picture is complete

Each picture is drawn without the one before it.

- **Pixels no rule draws are free.** This is the case behind missing textures (09 §5.4) and beyond the limits of 09 §15, and anywhere
  else the spec says that the old picture stays. They may have any color.
- **The status bar** is drawn completely (10 §1.2) in every picture that shows it, without the holes in the arms panel.
- **The view border**, when the view is narrower than 320 and the automap is closed, is drawn completely in every picture of a level,
  before message and chat line, so these are always seen over it. The strips behind texts (10 §0.5) and the counter of 09 §14.1 fall away.
- Menus, the pause sign, the automap and the screens that aren't levels are drawn as specified.
- The melt (09 §14.2) still shows the old picture. Its offsets come from §3.

## 2. Shadows

A shadow pixel takes the color from the row directly below or directly above it, changed by light table 6 as in 09 §12.1. It reads the
picture as it is before this object is drawn, so the pixels of the same object don't change each other. Whether below or above is
free, with these limits:

- Over many pixels, both happen about equally often, without a pattern a person can see.
- Two pictures that differ in their game clock should differ in their choice, so that the blur flickers.
- The choice may depend only on the game clock, the position on the screen and the object, so that a picture can be drawn without the
  ones before it.

## 3. Display draws

The face (10 §1.4), the melt (09 §14.2), the intermission (10 §5) and sounds (11 §3) each have their own display sequence. All four read
the same table as before (02 §9), start at position 0, and are set to 0 at the same moments as the display sequence. Each takes its draws
in the order its own chapter gives. The face therefore depends only on the game.

## 4. Checks

- The state check of every recording gives the same lines as without this variant.
- Pictures look like those of the unchanged game. A person playing both can't tell them apart, except for the blur of shadows, the
  face's glances, and messages over the view border.
- Each picture can be drawn from the game state at its tic alone.
