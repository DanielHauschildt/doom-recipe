# Variant: Necromancer (the dead rise and fight for you)

This variant changes the game. Where it differs from chapters 01–16, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option). A § without a chapter means a section of this variant.

Dead monsters rise after a while as **thralls**: they hunt other monsters and cannot hurt
players.

## 1. The thrall flag

There is one more flag, *thrall*, with the value `0x10000000`. It is part of an object's flags, so the state check reads it like any other.
An object with it is a thrall, alive or dead: a thrall keeps the flag when it dies. An arch-vile that raises a corpse resets the
flags to those of the type (chapter 06), so that monster is hostile again.

## 2. Rising

When an object dies (chapter 07), its step count is first set to 0. This applies to every object that dies.

The following applies to an object with the flag *corpse* and a remaining duration of −1 (endless), if it isn't a thrall, its type has a raise state, and its
height isn't 0. It happens in its turn, after its movement, at the point where the nightmare rule for
monsters that come back to life would be checked (chapter 04). For such a corpse that rule is never reached. For all other objects it
applies as before.

1. The step count goes up by 1. If it is now less than 175, that is all for this tic.
2. If the level clock (not yet raised in this tic) isn't divisible by 16, that is all.
3. Check whether it fits: multiply its height by 4, check its position at the place where it lies (chapter 05), and divide the
   height by 4 again, rounding down. If the check fails, that is all. It tries again at the next opportunity, and the step count keeps
   growing. As with the arch-vile, only the position check counts, not the gap between floor and ceiling.
4. It plays `slop` and enters its type's raise state.
5. Its height is multiplied by 4. Its flags become those of its type without *counts as kill* and with *thrall*. Its
   health becomes that of its type. It has no target, its loyalty is 0 and its step count is 0. Everything else stays as it was.

Its turn ends there.

## 3. Whom a thrall hunts

Whenever a thrall looks for a player (chapter 06 §2.1), ahead or all around, it does this instead:

It examines all objects in order of creation. An object is a candidate if it is not the thrall itself, has health above 0, has
the flags *shootable* and *counts as kill*, isn't a thrall, is **less than** 1024 units away and less far than the best
candidate so far, and can be seen by the thrall. Sight is checked last. Each such object becomes the new best candidate, so of
two equally distant ones the first stays. The direction the thrall faces doesn't matter.

If there is a best candidate, it becomes the target and the search succeeds. Otherwise the search fails and the target stays as it was.
The thrall's next player never changes, and no draws are made.

When idle (chapter 06 §2), a thrall ignores the sound target of its sector, also as a target to keep, and goes straight to this search.
Ordinary monsters still look only for players. They turn on a thrall when it hurts them, by the normal rules.

## 4. Damage

- **No harm to friends.** If the attacker to blame is a thrall, and the victim is a player's body or a thrall, the damage rule
  of chapter 07 ends right after its check that the victim still has health. Nothing happens to the victim: no push, no pain, no draw. The
  roll for the amount of damage was made before and stays.
- **No revenge on friends.** A thrall that is hurt by a player or by a thrall doesn't take the attacker as its target. It keeps its target,
  loyalty and state in that step. Pain chance, pain state and everything else are unchanged. Players can hurt and kill thralls.
- **Missiles and kinship.** The rule that a missile doesn't hurt its shooter's own kind (chapter 05) applies
  only if the shooter and the object hit are both thralls or both not thralls. Otherwise the missile goes on as if they were
  of different kinds.

## 5. Death and other special cases

- A dying thrall drops no item, so the draw for creating one doesn't happen either. It doesn't count as a kill, because it lacks
  that flag.
- A dead thrall does not rise again (§2 excludes it).
- Last boss of a level (chapter 06 §7.1): nothing happens if the dying monster is a thrall. When an ordinary one dies, living
  thralls of the same type don't count as bosses that are left. The rule for Commander Keen is unchanged.
- A lost soul spat by a pain elemental that is a thrall becomes a thrall too, also when the pain elemental spits while dying. It gets
  the flag after it was found to fit, before it receives its target and charges (chapter 06 §6.8, between steps 3 and 4).

## 6. Look

A thrall, alive or dead, is drawn at full brightness, as if its picture were marked as fully bright
(chapter 09). The shadow effect and the fixed light tables (invulnerability, light visor) still take precedence.

## 7. Verification

- Kill a zombieman: at the earliest 175 tics after its death animation ends it stands up, its kill
  stays counted once, and it walks towards the nearest visible monster.
- A thrall's shots pass no damage to the player; shooting it makes it flinch but not turn on you.
