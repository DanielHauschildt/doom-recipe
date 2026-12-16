# Variant: Superhot (time moves when you move)

This variant changes the game. Where it differs from chapters 01–16, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option). A § without a chapter means a section of this variant.

## 1. Moving tics and frozen tics

In every tic in which the level runs (it doesn't run while the game is paused or a menu stops it, chapter 01), the
world either moves or is frozen. This is decided before any player takes their turn. The world moves if at least one of these is true:

- The level clock, before this tic raises it, is divisible by 8.
- A player in the game isn't alive (dead, or waiting to be reborn).
- The command of a player in the game for this tic has a forward or sideways movement that isn't 0.
- The command of a player in the game has the fire, use or change-weapon button pressed, and isn't a special command
  (pause or save, chapter 01).

The command counts as it was delivered, before the player's turn changes anything in it. Turning alone does not move time. A player
standing still sees the world run at 1/8 speed.

Then the tic goes on:

1. Every player in the game takes their turn (chapter 04), in moving and in frozen tics.
2. If the world moves: all objects and movers take their turn, then the level's animations, scrolling walls, switch
   timers and time limit, then the return of items, all as usual.
3. If it is frozen: only §2 happens instead of step 2.
4. The level clock goes up by 1, always.

## 2. A frozen tic

Go through objects and movers in the usual order (order of creation). Only objects that are the body of a player take their turn,
including the extra bodies that some maps have for a player (voodoo dolls). These keep moving and animating as usual. Objects and movers that
were removed disappear for good as usual. Everything else stands still: monsters, missiles, puffs, items, doors, lifts,
lights, scrolling walls, animated textures, switch timers, the level's time limit and the return of items. The remaining duration of a frozen
object's state doesn't go down, and it makes no draws.

Weapon pictures, power timers, damaging floors and the counters for the red and the pickup flash belong to the player's turn
and run in every tic. Status bar, sound and drawing are unchanged.

## 3. Verification

- A player who sends empty commands: the remaining durations of monsters' states change only in tics before which the level
  clock was divisible by 8.
- A rocket fired by a player who then stands still hangs in the air and moves every 8th tic.
