# Variant: Horde (reach the exit, then hold it)

This variant changes the game. Where it differs from chapters 01–16, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option), except in deathmatch and in a game without
monsters (`-nomonsters`): there exits work as before. A § without a chapter means a section of this variant.

The level plays as usual until someone reaches the exit. Then the exit holds shut, and six waves of monsters teleport in. Beat the last one and
the level is complete.

**The game state is affected.** The horde makes draws of the game sequence by creating objects (§4, §5), in the order given there.

## 1. The horde begins

Every rule that would complete the level **begins the horde** instead, the first time: an exit line, normal or secret (chapter 08
§2.5), and the death of the last boss where it ends the level (chapter 06 §7.1). Exit switches still change their texture. The kind of
exit, normal or secret, is remembered. Two rules still complete the level directly: the death of the Icon of Sin, and the sector
special 11.

Once the horde has begun, exit lines and boss deaths do nothing more in this level. A level start (also after a death in single
player) ends the horde without a trace: it hasn't begun in the new level.

When the horde begins, in the middle of the tic:

1. The list of **spots** is made, from the first source that gives at least one:
   1. all teleport destinations of the level, in order of creation, each with its map entry
   2. the remembered deathmatch starts, in the order of the map
   3. the map entries of all things in the THINGS lump of the map whose thing number belongs to a type with the flag counts as kill,
      or to a lost soul, in the order of the lump, whatever their options
   4. the start of player 0

   A spot has the x, y and angle of its entry. The **next spot** is the first.
2. The wave number is 0, the **countdown** 175, and the horde is in its **pause**.
3. The local player gets the message `the exit is sealed. hold it!`.

## 2. The waves

Each wave lists its monsters in the order in which they arrive: all of the first type, then all of the next.

**Doom II:**

| Wave | Monsters |
|---|---|
| 1 | 3 zombieman, 3 shotgun guy, 3 imp |
| 2 | 3 shotgun guy, 2 chaingunner, 4 imp, 2 demon |
| 3 | 2 chaingunner, 4 imp, 3 demon, 2 cacodemon, 1 hell knight |
| 4 | 2 chaingunner, 3 imp, 2 spectre, 2 cacodemon, 2 revenant, 2 hell knight |
| 5 | 2 chaingunner, 2 revenant, 2 cacodemon, 1 pain elemental, 2 hell knight, 1 mancubus, 1 arachnotron |
| 6 | 3 revenant, 2 mancubus, 1 arachnotron, 1 pain elemental, 2 baron, 1 arch-vile |

**The other editions:**

| Wave | Monsters |
|---|---|
| 1 | 4 zombieman, 2 imp |
| 2 | 3 zombieman, 3 shotgun guy, 3 imp |
| 3 | 2 shotgun guy, 4 imp, 3 demon, 2 lost soul |
| 4 | 3 shotgun guy, 4 imp, 2 demon, 2 spectre, 2 cacodemon |
| 5 | 4 imp, 3 spectre, 3 cacodemon, 3 lost soul, 1 baron |
| 6 | 4 shotgun guy, 4 imp, 2 spectre, 3 cacodemon, 2 baron |

In shareware, every cacodemon of the table is a spectre.

**Count.** Each number of the table becomes number × *f* ÷ 4, cut off, but at least 1. *f* is 2 on skills 0 and 1, 4 on skill 2, and
6 on skills 3 and 4. In a network game *f* goes up by 2 for every player in the game beyond the first.

## 3. Each tic of the horde

This happens once per tic of the level, after the items that may come back and before the level clock goes up (chapter 04 §1.1, between
steps 4 and 5), if the horde has begun. Objects created here take their first turn in the next tic.

**Pause.** The countdown goes down by 1. If it is now 0, the wave number goes up by 1, the wave's list of monsters is made (§2),
the **arrival timer** becomes 0, the horde is in its **wave**, and the local player gets the message `wave` *n* `of 6` (for example
`wave 3 of 6`). The wave then goes on in the same tic.

**Wave.** In order:

1. If monsters of the list are still waiting: if the arrival timer is 0, the next one tries to arrive (§4) and the timer becomes 10.
   Otherwise the timer goes down by 1.
2. **Monsters left** = monsters still waiting + horde monsters (§4) that exist and have health above 0.
3. If that is 0, the wave is **cleared**:
   - after waves 1 to 5: supplies arrive (§5), the local player gets the message `wave` *n* `cleared. supplies are in.`, the countdown
     becomes 350, and the horde is in its pause.
   - after wave 6: the local player gets the message `the horde is beaten!`, the countdown becomes 105, and the horde is **won**.

**Won.** The countdown goes down by 1. At 0 the level is completed by the remembered kind of exit, as if the exit had been taken now,
unless a change is already pending.

## 4. A monster arrives

The spots are tried in turn, starting with the next spot, each at most once, and after the last comes the first. A spot **fits** if
the position check of chapter 05 succeeds for an object of the monster's type, with that type's radius, height and flags, standing
at the spot on the floor of the sector there. Only that check counts, not the gap between floor and ceiling. It makes no draw and
leaves the results that outlive a rule (chapter 00 §5) as they were. At the first spot that fits:

1. Create a teleport fog at the spot, at the floor height of the sector there. It plays `telept`.
2. Create the monster at the spot, on the floor. Its angle follows the spot's angle by chapter 04 §5.2 step 13. Its map entry is the
   spot's x, y and angle, the type's thing number and the options 7.
3. It is a **horde monster**. This mark isn't a flag: an arch-vile that raises it keeps the mark, and a horde monster that comes
   back on nightmare (chapter 04 §8.1) gives the mark to the new one. Lost souls that a pain elemental spits aren't horde monsters.
4. The level's total of monsters goes up by 1, except for a lost soul.
5. Its target is the body of the living player in the game nearest to the spot (distance, chapter 00), of two equally near the
   lower number. If no player is alive, it has no target and stays in its first state. Otherwise it enters its see state, without
   a see sound.
6. It leaves the list. The next spot becomes the one after this spot.

If no spot fits, nobody arrives in this tic, and the monster keeps waiting.

## 5. Supplies

After waves 1 to 5, these items arrive, in this order, each at the next spot, which then moves on by one. Nothing tests whether the
spot is free.

| After wave | Items |
|---|---|
| 1 | stimpack, clip, shells |
| 2 | medikit, box of bullets, box of shells, rocket pickup |
| 3 | medikit, medikit, box of shells, box of rockets, energy cell, green armor |
| 4 | medikit, box of bullets, box of shells, box of rockets, cell pack |
| 5 | soulsphere, box of shells, box of rockets, cell pack, blue armor |

In shareware, energy cells and cell packs are left out and don't move the next spot. For each item:

1. Create an item fog at the spot, at the floor height of the sector there. It plays `itmbk`.
2. Create the item at the spot, on the floor. Its map entry is made as in §4 step 2. It isn't dropped, so it gives the full amount,
   and it doesn't change the total of items.

## 6. On the screen

While the horde has begun, two lines in the font of chapter 10 §0.3 stand at the top right, each right-aligned to end at x 318:

| y | Text |
|---|---|
| 3 × (font height + 1) | `wave` *n*`/6`, where *n* is the running wave, or in a pause the coming one; after the last `wave 6/6` |
| 4 × (font height + 1) | in a pause `next in` and the seconds left, the countdown ÷ 35 rounded up; in a wave `left` and the monsters left; when won `cleared` |

A word and its number are separated by one space. Texts of this variant are given in small letters; the font draws them as capitals.
They are drawn after the message, the chat line and the map title, also with the automap open. Before each picture, the view border
behind these two rows is restored like that behind the message (chapter 10 §0.5).

Messages of the horde are ordinary messages of the local player (chapter 10 §2.2). The intermission counts horde monsters in the
kills, because they raise the total.

## 7. Multiplayer, recordings and saved games

In a cooperative network game, dead players come back as usual, and the waves don't wait for them.

**Recordings** keep their format. Recordings made without this variant get out of step when an exit is reached.

**Saved games** hold the horde. The byte at offset 150 of every object (chapter 12 §5.4) is 1 for a horde monster and 0 otherwise. After
the end byte `0x1D` follow 16 bytes:

| Offset | Size | Content |
|---|---|---|
| 0 | 1 | 0 not begun, 1 pause, 2 wave, 3 won |
| 1 | 1 | kind of exit: 0 normal, 1 secret |
| 2 | 1 | wave number |
| 3 | 1 | monsters of the wave's list that have left it |
| 4 | 4 | countdown |
| 8 | 4 | arrival timer |
| 12 | 4 | number of the next spot, from 0 |

Loading makes the list of spots again by §1 step 1, from the loaded level. A saved game without these 16 bytes is loaded with the horde
not begun.

Anything not covered here is undefined.
