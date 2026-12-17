# Variant: Stealth (the dark hides you, noise carries only so far)

This variant changes the game. Where it differs from chapters 01–16, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option). A § without a chapter means a section of this variant.

Monsters find you by looking, and how far they see you depends on the light around you, on whether you move or shoot, and on
where they look. Shots are heard only nearby. Monsters that lose you go back to sleep, and a blow from behind on a sleeping
monster does triple damage. A meter in the status bar shows how visible you are.

**The game state is affected.** Recordings keep their format; saved games hold one more value (§6).

## 1. Visibility

Every player has a **visibility** *v* from 0 to 18, worked out when a rule needs it, from the values at that moment:

*v* = ⌊*L* ÷ 16⌋ + 8 × *e* + *m* − *s*, limited to 0 to 18

- *L*: the light of the sector in whose list the player's body is (chapter 05), limited to 0 to 255.
- *e*: the player's extra light, 0 to 2 (chapter 07 §2.7). A muzzle flash lights the player up; the fist and the chainsaw have none.
- *m*: 3 if the player's last command (chapter 12 §5.2) has forward or sideways other than 0, else 0.
- *s*: 6 if the body is shadowed (partial invisibility), else 0.

The **sight range** is 96 × (*v* − 2) units, and 0 if *v* is 2 or less.

| Where the player stands | Still | Moving |
|---|---|---|
| light 0 to 47 | 64 units (only touching) | 96 to 288 |
| light 96 | 384 | 672 |
| light 160 | 768 | 1056 |
| light 255 | 1248 | 1536 |

The table only shows examples of the formula.

## 2. Noticing a player

A monster **notices** a player's body if all of this holds, checked in this order:

1. The player's health is above 0.
2. The monster can see the body (chapter 05 §13).
3. The distance (chapter 02 §6) is 64 units or less: then it notices, whatever the light and the direction. Otherwise go on.
4. The range is the sight range of that player (§1). If the monster looks only ahead, compare the angle to the body with the
   monster's own angle: take the difference, unsigned, and if it is above 180° take 360° minus it. Below 45° the range stays,
   from 45° to below 90° it is halved and rounded down, from 90° on it is 0.
5. It notices if the distance is less than the range.

Noticing makes no draws.

**Where it applies.** Wherever chapter 06 asks whether a monster can see a player's body, it asks instead whether it notices it.
When looking for a player ahead (chapter 06 §2.1 step 4), noticing looks only ahead and replaces both steps 3 and 4 there; in
every other place, also in an ambush monster's check of chapter 06 §2 step 1, it looks all around. Sight of any other object,
and sight in blasts (chapter 05 §11), stay as they are.

So an awake monster also shoots only at a player it notices (chapter 06 §3.2). In the dark it walks toward the player instead.

## 3. Hearing

The noise of a player's weapon (chapter 07 §2.4 step 4) no longer wakes everything around. It spreads from sector to sector by the
rules of chapter 06 §1, so closed doors stop it and sound-blocking lines muffle it. But sectors no longer remember a sound target.
Instead, right after the spreading, go through all objects in order of creation. An object **hears** the shot if

- its health is above 0, and its current state has the action `look for a target`,
- the sector in whose list it is was reached by this shot, and
- its distance from the shooter's body is less than the weapon's **reach**, or less than half the reach, rounded down, if the
  sector's noise value from this shot is 2.

| Weapon carried when the shot is heard | Reach in units |
|---|---|
| fist | 0: nobody hears it |
| chainsaw | 384 |
| pistol | 640 |
| plasma rifle | 768 |
| shotgun, super shotgun, chaingun, rocket launcher | 1024 |
| BFG | 1536 |

An object that hears the shot gets the shooter's body as its target. Hearing makes no draws.

**Waking** (chapter 06 §2) step 1 becomes: if the monster has a target that has the flag shootable, an ordinary monster wakes. An
ambush monster wakes only if it notices that target when it is a player's body, or sees it when it is any other object;
otherwise it keeps the target and goes on to step 2. So a monster that was hurt in its sleep, or that heard a shot, wakes at its
next look.

## 4. Losing the player

Every monster remembers the **time last seen**, a level clock value, 0 when it is created. Whenever any rule makes an object the
monster's target, the time last seen becomes the level clock.

Chasing (chapter 06 §5) has one more step, between steps 4 and 5. If the target is a player's body:

- If the monster notices it (all around), the time last seen becomes the level clock.
- Otherwise, if the level clock minus the time last seen is 175 or more (5 seconds), the monster gives up: its target becomes
  none, and it enters the first state of its type. Done.

A monster that gave up is asleep again: it can hear and notice as before, and it can be ambushed (§5).

## 5. Attacks from behind

A monster is **unaware** if its current state has the action `look for a target` and it has no target.

In the damage rule (chapter 07 §6), right after step 1, a new step: if the attacker is a player's body, the victim isn't, the
victim is unaware, there is a cause, and the cause is behind the victim, the amount is multiplied by 3. *Behind* means: the angle
from the victim to the cause minus the victim's angle, unsigned, is strictly between 90° and 270°. All later steps use the new
amount, also the push.

Only the first hit counts like this: the first damage gives the victim a target (revenge, chapter 07 §6 step 9) or kills it, and
then it is no longer unaware. Of the pellets of one shot, only the first that hits is tripled.

## 6. The visibility meter

The meter shows the local player's visibility (§1) in the status bar, over the lower part of the arms panel, and in deathmatch
over the same place of the empty bar. It is a rectangle from column 106 to 141 and from row 191 to 196.

In every picture in which the status bar is drawn, completely or not (chapter 10 §1.2), the meter is drawn last, whole:

1. The rectangle is filled with color 0 (black).
2. There are 18 segments. Segment *k*, from 1 to 18, is the column 106 + 2 × (*k* − 1), rows 192 to 195.
3. A segment with *k* at most *v* is lit: color 112 (green) for *k* up to 4, 231 (yellow) for 5 to 10, 176 (red) from 11 on.
   Other segments have color 100 (dark gray).

If the local player is dead, *v* counts as 0. The colors are numbers of `PLAYPAL` and go through the palette of the picture like
everything else. The meter has no effect on the game.

## 7. Saved games, recordings and multiplayer

Saved games keep their format. The time last seen of an object is stored at offset 120 of the object (chapter 12 §5.4), which
was unused. After loading, objects have no targets, as before, so a chasing monster first looks for a player all around (chapter 06 §5
step 4).

Recordings keep their format. In network games each player has a visibility of their own, and monsters look for players as
before, with noticing in place of sight. The meter belongs to the local player.
