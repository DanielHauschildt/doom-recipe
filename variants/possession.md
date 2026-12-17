# Variant: Possession (take over a wounded monster and fight as it)

This variant changes the game. Where it differs from chapters 01–16, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option). A § without a chapter means a section of this variant.

Hurt a monster to half its health, step up to it and press the possess key: you now walk, turn and attack as that monster, with
its speed, health and attacks, for up to 30 seconds. Your own body stays behind, frozen and open to attack. Monsters don't know
who is inside: they fight the host only when it hurts them.

**The game state is affected.** All new values are in recordings and saved games (§9).

## 1. Words

- **Host**: the monster that a player possesses. A player has at most one host, and a monster at most one player.
- **Possession time**: a counter of the player, 0 if the player possesses nothing.
- **Possessable**: a monster of one of these types: zombieman, shotgun guy, arch-vile, revenant, mancubus, chaingunner, imp,
  demon, spectre, cacodemon, baron, hell knight, arachnotron, pain elemental, SS soldier. The lost soul, spider mastermind,
  cyberdemon, Commander Keen, Icon of Sin and cube spitter can't be possessed.
- **Free**: a host is free if its current state has the action `look for a target`, `chase`, `chase with arachnotron step` or
  `arch-vile chase`, or is the state `arachnotron sight`. A host that is attacking, in pain or dying isn't free.

## 2. The possess button

The button value 64 of a command, unused until now, is the **possess button**. It is pressed while the key `q` (113) is held, in
the new setting `key_possess`; chapter 01 §2.5 step 7 sets it like use. Step 13 there drops it with fire and use. Mouse and
joystick have none. The player remembers whether it is held, like the use button.

In the player's turn (chapter 04 §9.2), right after step 9 (use), and only if the command isn't a special one: if the possess
button is pressed and wasn't held, it counts as held, and

- without a host the player tries to possess (§3),
- with a host the possession ends (§7).

If it isn't pressed, it counts as not held.

## 3. Taking over

1. Aim from the body along its angle over 64 units (chapter 05 §8), as the fist does.
2. The attempt succeeds if the aim found an object that is possessable, has health above 0 and at most half of its type's health,
   rounded down, and isn't a host. Otherwise the body plays `noway`, and nothing more happens.
3. The possession time becomes 1050 (30 seconds).
4. The monster becomes the player's host. It loses the flag ambush. Its target and second target become none, its loyalty and
   reaction time 0. Its momentum and health stay.
5. It enters the first state of its type. The host plays `telept`.
6. The message `YOU TAKE OVER THE BODY` is shown, as a pickup message is (chapter 10).

No draws are made, apart from what entering a state may cause.

## 4. Controlling the host

While the player has a host, steps 4, 8, 9 and 10 of the player's turn (chapter 04 §9.2) don't happen: the body neither moves nor
turns, no weapon is chosen, the body uses nothing, and the weapon pictures stand still in their state, with their remaining
durations. The host uses lines instead (step 6 below). Everything else of the player's turn stays, for the body: eye height, damaging floors and secrets
under the body, powers and flashes. Wherever chapter 04 §4.1 reads the player's command for slowing down the body, the command
counts as having forward 0 and sideways 0.

In place of step 4, in this order. With a special command only step 1 happens.

1. **Time.** The possession time goes down by 1. If it is now 0, the possession ends (§7), and the rest of this list doesn't happen.
2. **Turning.** The turn × 65536 is added to the host's angle, also while it isn't free.
3. **Moving.** If the host is free and forward or sideways isn't 0, it walks:
   - Limit forward and sideways each to −50 to 50. The forward part is the type's speed × 65536 × forward ÷ 50, the sideways part
     the type's speed × 65536 × sideways ÷ 50, both raw and cut off toward zero. The step is the forward part along the host's
     angle plus the sideways part along its angle − 90° (chapter 00, along an angle).
   - The host tries to move by the whole step (chapter 05 §4). If it is blocked, it tries the x part of the step alone, and if
     that is blocked too, the y part alone. The first move that works is made.
   - After a move that works, the host loses the flag adjusting height, and a host that doesn't float is placed on its floor
     below, as in chapter 06 §4.1.
   - If all three are blocked and the host floats, it moves 4 units up or down as in chapter 06 §4.1 case 1. Otherwise nothing
     happens. A host never uses lines by walking against them.
   - Lines crossed act as for any monster (chapter 08), so it can take monster teleporters but never ends the level.

   So a running player moves the host by its type's speed in each tic: an imp 8 units, a demon 10, an arch-vile 15.
4. **Walking picture.** If the host is free: when it walked in step 3 and its state has the action `look for a target`, it
   enters its see-state (the arachnotron the state `arachnotron chase 1`). When forward and sideways are both 0 and its state
   doesn't have that action, it enters the first state of its type.
5. **Attacking.** If the host is free and fire is pressed: it aims (chapter 05 §8) from
   its own place along its angle over 2048 units, and if that finds nothing, at its angle + 5.625° and then − 5.625°. The object
   found, or none, becomes its **target**. Then:
   - If its type has a melee state, and the target is within melee reach (chapter 06 §3.1): it plays its attack sound, if its
     type has one, and enters its melee state.
   - Otherwise, if its type has a missile state, it enters that.
   - Otherwise it enters its melee state, with its attack sound.
6. **Use.** If use is pressed and wasn't held, it counts as held, and the host uses the first special line in front of it by the
   rule of chapter 05 §10, from the host's place and angle. It uses lines as a monster does (chapter 08 §1.2): only plain doors
   open. `noway` comes from the host. If use isn't pressed, it counts as not held.

## 5. What the host's states do

The host takes its turns as an object as before (chapter 04 §4): momentum, falling, animation. Its actions change:

| Action | For a host |
|---|---|
| `look for a target`, `chase`, `arch-vile chase` | nothing |
| `chase with arachnotron step` | plays `bspwlk`, nothing else |
| `face target`, and facing inside every attack (chapter 06 §6.1) | it only loses the flag ambush. Its angle stays |
| `chaingunner keeps firing`, `mastermind keeps firing` | no draw. If fire is pressed in the player's last command, it goes on firing; otherwise it enters its see-state |
| every attack | as in chapter 06 §6, with the target of §4 step 5. A missile that chapter 06 launches at the target is launched by the rule for a player's missile (chapter 04 §6.2), with the host in place of the player; the revenant's rises 16 units higher as before. Turned mancubus shots turn from the angle found there |

So a host's attacks go where the player looks, and those that need a target do nothing without one: a melee strike with no target
within reach misses, the arch-vile's fire only appears on an object found by the aim, and a lost soul spat without a target hovers.
Bullets of a host spread as a monster's do.

**Floating.** A floating host doesn't float toward its target (chapter 04 §4.2 step 3). Instead, at that point of its turn, if it
isn't charging or adjusting height: if its z is more than 4 units below its floor below + 32 units, z goes up 4 units; if it is
more than 4 units above it, z goes down 4 units. To reach a higher ledge, it is steered against it (§4 step 3).

A host's missiles and lost souls are no friends of its kind: the rule that a missile doesn't hurt its shooter's own kind (chapter 05)
doesn't apply if the shooter or the object hit is a host.

## 6. Damage, blame and other monsters

- **The host is hurt** by the rules for monsters (chapter 07 §6), with its own health. It can feel pain, which stuns it for the
  pain state. Step 9 (revenge) is left out for a host. Afterwards the player's red flash goes up by the amount, to at most 100, and
  the player remembers the attacker, so the screen and the face react as to the player's own wounds.
- **Blame.** An attack of the host is its own, as a monster. For the credit of a death (chapter 07 §7 step 2), an attacker that
  is a host counts as the possessing player's body: kills and frags go to that player.
- **Other monsters** don't look for hosts: they look only for players' bodies (chapter 06 §2.1). They turn on a host only when
  it hurts them, by the revenge rule. A monster that already has the player's body as its target goes on hunting the body.
- **The body** stays where it was. It is solid, can be shot and is found by monsters as always. When the player's health goes down
  in a damage rule (chapter 07 §6.2 step 4), the possession ends at the end of that rule (§7).

## 7. The end of a possession

A possession ends when the possess button is pressed again (§2), when the possession time reaches 0 (§4), when the body is hurt
(§6), when the player dies, or when the host dies or is removed. In this order:

1. The possession time becomes 0. The host is no longer a host.
2. If the host is alive: its target becomes the player's body, its loyalty 0, and its reaction time that of its type (0 on
   nightmare). It enters its pain state. It is dazed for a moment and then hunts the player who left it.
3. The message `BACK IN YOUR BODY` is shown, as a pickup message is.

When the host dies, this happens right after the death rule of chapter 07 §7. If the possession ends during the player's own turn,
the turn goes on with its next step, now for the body. When a level ends, every possession ends without these steps.

## 8. What the player sees and hears

While the player has a host:

- **View** (chapter 09 §3): the eye is at the host's x and y, at its z plus its height minus a quarter of its height (rounded
  down), at most 4 units below its ceiling above, without bob. The view angle is the host's angle. The extra light counts as 0.
  The fixed light table of the player applies as before. The host itself isn't drawn, like any object at the eye. The player's
  frozen body is drawn as any other player's body.
- **No weapon** picture and no flash picture are drawn.
- **Status bar** (chapter 10 §1): the health field shows the host's health. The ammo field shows the seconds left, the possession
  time + 34 divided by 35, rounded down. Everything else shows the player's own values. The face follows its usual rules, with the
  red flash and the attacker from §6.
- **Automap**: the player's arrow is drawn at the host's place and angle, and following the player follows the host.
- **Sound** is heard from the host instead of the body (chapter 11, the listener).

Other players see the host as the monster it is. Nothing changes for them.

## 9. Recordings, saved games and multiplayer

The possess button is part of the command, so recordings keep their format.

Saved games keep their format and use unused fields (chapter 12 §5):

| Where | Offset | Content |
|---|---|---|
| player | 216 | possession time |
| player | 228 | possess button held, 1 or 0 |
| object | 92 | 0, or the number of the possessing player + 1 |

At the start of every level, for every player, the possession time is 0 and the possess button counts as not held. When a saved
game is loaded, a player whose possession time isn't 0 but who has no object marked for them gets possession time 0; an object
marked for a player whose possession time is 0 is no longer a host. Several objects marked for the same player are undefined.

In network games every player can possess, also in deathmatch. Players' bodies can't be possessed. A dead player can't possess,
and the buttons of a dead player work as before (chapter 04 §9.6).
