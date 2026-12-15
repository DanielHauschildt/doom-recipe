# 07 — Weapons, items, damage and death

How a player's weapons are raised, fired and changed, what items give, and what happens when something is hurt or
killed. Terms, draws, *roll* and *spread* are in chapter 00.

Weapons and their states are in `../data/weapons.json`, states in `../data/states.json`. A state can name an *action*. §10 lists every
weapon action and the rule that it stands for.

## 0. Basics

### 0.1 Weapons

| Number | Weapon | Ammo | Used per shot |
|---|---|---|---|
| 0 | fist | none | – |
| 1 | pistol | bullets | 1 |
| 2 | shotgun | shells | 1 |
| 3 | chaingun | bullets | 1 |
| 4 | rocket launcher | rockets | 1 |
| 5 | plasma rifle | cells | 1 |
| 6 | BFG | cells | 40 |
| 7 | chainsaw | none | – |
| 8 | super shotgun | shells | 2 |

Next weapon 10 means "none". Each weapon has a raise, lower, ready, fire and flash state. The fist and chainsaw have no flash.

### 0.2 Ammo

| Number | Ammo | Maximum | With backpack | One load |
|---|---|---|---|---|
| 0 | bullets | 200 | 400 | 10 |
| 1 | shells | 50 | 100 | 4 |
| 2 | cells | 300 | 600 | 20 |
| 3 | rockets | 50 | 100 | 1 |

Every player has maximums of their own. They start with the third column.

### 0.3 Words used here

- **Body**: the object of a player. Health is kept twice, for the player and for the body. Each rule says which one it uses.
- **Pickup flash** and **red flash**: the two counters that color the picture (chapter 10). They run down by 1 per tic (chapter 04).
- **Cause** and **attacker** (§6): the cause is the object that did the hitting, such as a missile. The attacker is who gets the blame.
  Either can be missing.
- **Dropped**: an item left behind by a monster. It has the flag dropped.
- **Weapon noise**: unless stated otherwise, weapon sounds come from the player's body.

## 1. The two pictures

A player has a weapon picture and a flash picture. Each has a state or is empty, a remaining duration, and a position x, y in
fixed-point screen pixels. A larger y is lower on the screen. Chapter 09 draws them, but their y and durations also decide when
the player can shoot, so they must match exactly.

### 1.1 Entering a state

1. If the state is 0 ("none"), the picture becomes empty. Its remaining duration and position keep their values. Done.
2. The picture takes the state and its duration.
3. If the state's x offset is not 0, the picture's x and y become the state's x and y offsets, in whole pixels. No state in the
   tables has an offset, but a patch can add one (chapter 15).
4. The state's action runs, if it has one. If the picture is empty afterwards, done.
5. If the picture's remaining duration is now 0, it enters the state that follows **the state it has now**, from step 1.

An action can make the same picture enter another state, with all the effects of that state. Steps 4 and 5 look at the
picture as the action left it. In this they differ from objects (chapter 04).

### 1.2 Each tic

Once in every tic of the player, also when dead (chapter 04 says at which point), this happens for the weapon picture and after that for the flash picture: If it is not empty
and its remaining duration is not −1, lower the duration by 1. If it is now 0, enter the state that follows.

After both, the flash picture takes over x and y of the weapon picture.

So a flash that starts while the weapon picture has its turn already loses its first tic in the same tic.

### 1.3 When a player enters a level

Both pictures become empty; their remaining durations and positions keep their values. The next weapon becomes the carried weapon, and the weapon is raised (§2.1).

## 2. Handling a weapon

Choosing a weapon with the keys only sets the next weapon (chapter 04). The change itself happens by these rules.

### 2.1 Raising

**Bringing up a weapon:**

1. If the next weapon is none, it becomes the carried weapon.
2. If the next weapon is the chainsaw, play `sawup`.
3. The next weapon becomes none. The picture's y becomes 128; its x stays.
4. The weapon picture enters the raise state of the weapon that was next.

**In each raise state** y goes down by 6. If it is still above 32, that is all. Otherwise it becomes exactly 32 and the picture enters the
ready state of the **carried** weapon, which has its effect at once (§2.3).

Raising takes 16 steps. The first is part of bringing up the weapon.

### 2.2 Lowering

In each lower state y goes up by 6. If it is now less than 128, that is all. Otherwise:

1. If the player's life is "dead", y becomes 128 and stays there. Done.
2. If the player's health is 0, the picture becomes empty. Done.
3. The next weapon becomes the carried weapon, and it is brought up (§2.1), in the same tic.

Lowering starts from the current y, which includes the bob (§2.3), and takes its first step on entering the lower state.
How long a change takes therefore depends on how fast the player was moving.

### 2.3 Ready

On entering a ready state:

1. If the body is in state `player attack 1` or `player attack 2`, it enters state `player`.
2. If the carried weapon is the chainsaw and the picture is in state `chainsaw ready` (not `chainsaw ready 2`), play `sawidl`.
3. If there is a next weapon, or the player's health is 0: enter the lower state of the carried weapon. Done.
4. If the fire button is pressed in this tic's command, and either it was not marked as held or the carried weapon is neither the
   rocket launcher nor the BFG: mark it as held and fire (§2.4). Done, even if there was not enough ammo.
5. If the fire button is not pressed, mark it as not held.
6. Bob the weapon. Let *a* be the remainder of 128 × level clock by 8192. Then x = 1 + bob × cosine of table index *a*, and y = 32 + bob × sine
   of table index *a*, where 4096 is first subtracted from *a* if it is 4096 or more. The 1 and 32 are whole pixels, the multiplications are
   fixed-point, and the bob is the one calculated earlier in this tic (chapter 04). So y is never less than 32.

While the weapon attacks, x and y keep their last values.

Most ready states last 1 tic. The two of the chainsaw last 4 tics each, so it reacts to the buttons only every 4 tics and hums every 8.

### 2.4 Firing

1. Check the ammo (§2.5). If there is not enough, done.
2. The body enters `player attack 1`.
3. The weapon picture enters the fire state of the carried weapon. If that state has an action, the shot happens now.
4. The shot is heard by monsters (chapter 06 §1), with the player's body as the shooter. This is the same for the fist and the chainsaw.

### 2.5 Checking the ammo

There is enough if the weapon needs no ammo, or if the player has at least the number used per shot (§0.1). Otherwise a new next
weapon is chosen, the first in this list that qualifies:

| Order | Weapon | Condition |
|---|---|---|
| 1 | plasma rifle | owned, more than 0 cells, not the shareware game |
| 2 | super shotgun | owned, more than **2** shells, Doom II only |
| 3 | chaingun | owned, more than 0 bullets |
| 4 | shotgun | owned, more than 0 shells |
| 5 | pistol | more than 0 bullets; **it need not be owned** |
| 6 | chainsaw | owned |
| 7 | rocket launcher | owned, more than 0 rockets |
| 8 | BFG | owned, more than **40** cells, not the shareware game |
| 9 | fist | always |

Then the weapon picture enters the lower state of the carried weapon. The limits for the super shotgun and BFG are one higher than
needed, an original mistake that must be kept. This choice replaces a next weapon that was already set.

### 2.6 Keeping on firing

When an attack is over, the weapon checks for another shot:

- If the fire button is pressed in this tic's command, there is no next weapon, and the player's health is not 0: the count of shots fired without a
  pause goes up by 1, and the weapon fires (§2.4).
- Otherwise that count becomes 0, and the ammo is checked (§2.5). If there is not enough, the weapon is lowered.

This is also how the rocket launcher and BFG go on firing while the button is held.

### 2.7 Muzzle flash

The flash states set the player's extra light to 1 or 2, and the last one, `flash end`, sets it to 0. It only makes the picture brighter
(chapter 09).

**Showing the flash** on its own, as the rocket launcher and BFG do before the shot: the body enters `player attack 2`, then the flash picture
enters the flash state of the carried weapon.

## 3. Attacks

### 3.1 Aiming bullets

Aim (chapter 05) from the player's body over 1024 units along its own angle. If that finds nothing, aim again
at its angle + `0x04000000` (5.625°), and if that finds nothing either, at its angle − `0x04000000`. The vertical slope of the last aim made is used, and it is 0 if
nothing was found. Only the slope is used: the bullets still fly along the body's own angle. Aiming makes no draws.

### 3.2 One bullet

Its damage is roll 3 × 5. An inaccurate bullet then adds spread 18 to the body's angle. It is fired over 2048 units with
the slope from §3.1 (chapter 05). So the damage is drawn **before** the spread, unlike for monsters.

### 3.3 Pistol, shotguns and chaingun

In this order:

1. Play the sound.
2. Chaingun only: if there are no bullets left, stop here.
3. The body enters `player attack 2`.
4. The ammo goes down by the number used per shot.
5. The flash picture enters the flash state.
6. Aim once (§3.1), then fire the bullets one after the other. Each has all its effects before the next one makes its draws.

| Weapon | Sound | Flash | Bullets |
|---|---|---|---|
| Pistol | `pistol` | the weapon's flash state | 1; accurate if the count of shots without a pause is 0 |
| Shotgun | `shotgn` | the weapon's flash state | 7, all inaccurate |
| Super shotgun | `dshtgn` | the weapon's flash state | 20, see below |
| Chaingun | `pistol` | `chaingun flash 1` from `chaingun fire 1`, `chaingun flash 2` from `chaingun fire 2` | 1; accurate if the count of shots without a pause is 0 |

The chaingun fires twice for each check of the trigger, and the count changes only with that check. So both first bullets are accurate.
With a single bullet left, the second shot is only heard.

**Super shotgun bullet:** damage roll 3 × 5; then the body's angle plus spread 19; then the slope plus spread 5 (raw). That makes 5 draws
before the bullet is fired over 2048 units.

**Super shotgun reload.** In this order the states check the ammo (§2.5), play `dbopn`, play `dbload`, and play `dbcls`. Right after
`dbcls`, the weapon already checks for another shot (§2.6). With the button held it therefore fires again at once. Only otherwise does it
go on to its last state, where it checks once more.
With too few shells the weapon goes down in the middle of reloading.

### 3.4 Fist

1. Damage is roll 10 × 2. With berserk (power not 0) it is multiplied by 10.
2. Add spread 18 to the body's angle.
3. Aim along this angle over 64 units, then strike along it with the slope found, over the same range and with this damage, by the rule for bullets (chapter 05).
4. If the aim found an object: play `punch`, then turn the body to face exactly the angle to that object.

Step 4 depends on the aim only, not on what the blow hit.

### 3.5 Chainsaw

1. Damage is roll 10 × 2. Berserk doesn't change it.
2. Add spread 18 to the body's angle.
3. Aim and strike as with the fist, but over 64 units **plus raw 1**. Because of this the puffs on a wall have sparks (chapter 04, puffs).
4. If the aim found nothing: play `sawful`. Done.
5. Play `sawhit`.
6. Turn the body. Let *D* be the angle to the object minus the body's angle, unsigned:

   | *D* | New angle of the body |
   |---|---|
   | above 180° and below `0xFCCCCCCD` | angle to the object + `0x030C30C3` |
   | `0xFCCCCCCD` or more | own angle − `0x03333333` |
   | 180° or less, and above `0x03333333` | angle to the object − `0x030C30C3` |
   | `0x03333333` or less, also 0 | own angle + `0x03333333` |

   The steps are about 4.5° and 4.29°, so the saw swings from side to side around its victim.
7. The body gets the flag just attacked. At the start of the player's next turn it drags them forward (chapter 04).

### 3.6 Rocket launcher, plasma rifle and BFG

Launching a missile for a player includes its own aiming; chapter 04 describes it, with its draws.

- **Rocket launcher:** first it shows the flash (§2.7). In its next state it uses 1 rocket, then launches a rocket.
- **Plasma rifle:** uses 1 cell. One draw decides the flash: even is `plasma rifle flash 1`, odd is the state after it in the table. Then it launches a plasma shot.
- **BFG:** first it plays `bfg`, then in its next state it shows the flash (§2.7). In the state after that it uses 40 cells, then launches a BFG shot.

### 3.7 BFG rays

In its third burst state, the BFG shot sends out 40 rays, *i* = 0 to 39. For each ray:

1. Aim over 1024 units **from the shooter**, wherever the shooter is now, along the shot's angle − 45° + *i* × `0x01999999`.
2. If nothing is found, go to the next ray.
3. Create a BFG hit at the x and y of the object found, at its z plus a quarter of its height, rounded down.
4. Make 15 draws. The damage is the sum of (draw, remainder by 8) + 1 over all of them.
5. Deal the damage (§6) with the shooter as both cause and attacker.

Several rays can hit the same object. A dead shooter still counts, and the rays then start at the corpse. If the shot has no shooter, which can happen after
loading a saved game, the rays start as if from an object at x 0, y 0, z 0 with height 0, and the damage has no cause and no attacker.

### 3.8 Rate of fire

These follow from the states. *First shot* is the number of tics after the attack begins, *repeat* the number of tics between two
attacks with the button held.

| Weapon | First shot | Repeat |
|---|---|---|
| Fist | 4 | 17 |
| Pistol | 4 | 14 |
| Shotgun | 3 | 37 |
| Super shotgun | 3 | 51 |
| Chaingun | 0, then 4 | 8, for 2 shots |
| Rocket launcher | 8 | 20 |
| Plasma rifle | 0 | 3 |
| BFG | 30 | 40 |
| Chainsaw | 0, then 4 | 8, for 2 attacks |

If the plasma rifle's button isn't held, it needs another 20 tics before it is ready.

## 4. Getting things

Each rule here either succeeds or is refused. What that means for the item is in §5.

### 4.1 Ammo

Ammo is given in loads (§0.2). *Half a load* is half that number, rounded down: 5 bullets, and 0 rockets.

1. Refused if the weapon concerned uses no ammo, or if the player has exactly the maximum.
2. On the easiest skill and on nightmare, the amount is doubled.
3. The player gets the amount, up to the maximum. This counts as a success even if most of it is lost.
4. If the player had **none** of this ammo before, the next weapon can change:

| Ammo | Carried weapon | Next weapon |
|---|---|---|
| bullets | fist | chaingun if owned, otherwise pistol |
| shells | fist or pistol | shotgun if owned |
| cells | fist or pistol | plasma rifle if owned |
| rockets | fist | rocket launcher if owned |

In all other cases the next weapon stays as it is. Shells never lead to the super shotgun.

### 4.2 Weapons

**Placed weapon in a network game, unless it is deathmatch 2.** The weapon stays for the others, so this is always refused in
the end. If the player already owns it, nothing happens. Otherwise, in this order: the pickup flash goes up by 6, the player owns the weapon, gets 5 loads of its ammo in
deathmatch or 2 in cooperative play (§4.1), and it becomes the next weapon. If it is the local player, `wpnup` is heard at full volume.
There is no message.

**In every other case**, also for dropped weapons:

1. If the weapon uses ammo, give 1 load if it was dropped, otherwise 2 loads (§4.1).
2. If the player doesn't own the weapon, they now do, and it becomes the next weapon, even if step 1 chose another one.
3. It is a success if the weapon was new or step 1 succeeded.

### 4.3 Health, armor, keys and powers

- **Health:** refused if the player's health is 100 or more. Otherwise it goes up by the amount, to at most 100, and the body's health is set to the same value.
- **Armor of class 1 or 2:** refused if the player has at least 100 × class armor points. Otherwise the player gets this class and exactly 100 × class points.
- **Key:** if the player doesn't have it yet, the pickup flash is **set** to 6 and the player has the key.
- **Powers:** each has a counter; it is active while that is not 0. Chapter 04 runs the counters each tic.

| Power | Effect of getting it | Refused |
|---|---|---|
| invulnerability | counter becomes 1050 | never |
| partial invisibility | counter becomes 2100, and the body becomes shadowed | never |
| light visor | counter becomes 4200 | never |
| radiation suit | counter becomes 2100 | never |
| berserk | gives 100 health by the rule above (it doesn't matter if that is refused), then the counter becomes 1 | never |
| computer map | counter becomes 1 | if it is not 0 |

Getting a power again starts its full time anew. It is not added.

## 5. Items

### 5.1 Touching an item

Chapter 05 says when an object that picks up items touches one. Then:

1. If the item's z minus the toucher's z is more than the toucher's height, or less than −8 units, nothing happens.
2. If the toucher's own health is 0 or less, nothing happens. This is for a corpse that slides over items.
3. The item has its effect (§5.2). If it is refused, done: the item stays, without message, flash or sound.
4. The player gets the message.
5. If the item has the flag counts as item, the player's items go up by 1.
6. The item is removed. Chapter 04 says which ones come back.
7. The pickup flash goes up by 6.
8. If it is the local player, the sound is heard at full volume.

### 5.2 What each item does

The item's current **sprite** decides, not its type. The table names the type that has this sprite in the unpatched data files; each
type here has a sprite of its own. A pickup with any other sprite is a fatal error. The text names are the ones that a patch uses
(chapter 15).

| Item (thing number) | Effect | Text | Sound |
|---|---|---|---|
| green armor (2018) | armor of class 1 | GOTARMOR | `itemup` |
| blue armor (2019) | armor of class 2 | GOTMEGA | `itemup` |
| health bonus (2014) | health + 1, at most 200; the body's health becomes the same. Never refused | GOTHTHBONUS | `itemup` |
| armor bonus (2015) | armor points + 1, at most 200; armor class 0 becomes 1. Never refused | GOTARMBONUS | `itemup` |
| soulsphere (2013) | health + 100, at most 200; the body's health becomes the same. Never refused | GOTSUPER | `getpow` |
| megasphere (83) | refused outside Doom II. Health and the body's health become 200, then armor of class 2 (it doesn't matter if that is refused) | GOTMSPHERE | `getpow` |
| blue keycard (5) | blue card, see below | GOTBLUECARD | `itemup` |
| yellow keycard (6) | yellow card | GOTYELWCARD | `itemup` |
| red keycard (13) | red card | GOTREDCARD | `itemup` |
| blue skull key (40) | blue skull | GOTBLUESKUL | `itemup` |
| yellow skull key (39) | yellow skull | GOTYELWSKUL | `itemup` |
| red skull key (38) | red skull | GOTREDSKULL | `itemup` |
| stimpack (2011) | 10 health | GOTSTIM | `itemup` |
| medikit (2012) | 25 health | GOTMEDINEED if the player's health is below 25 **after** healing, otherwise GOTMEDIKIT | `itemup` |
| invulnerability (2022) | the power | GOTINVUL | `getpow` |
| berserk pack (2023) | the power; then, unless the carried weapon is the fist, the fist becomes the next weapon | GOTBERSERK | `getpow` |
| partial invisibility (2024) | the power | GOTINVIS | `getpow` |
| radiation suit (2025) | the power | GOTSUIT | `getpow` |
| computer map (2026) | the power | GOTMAP | `getpow` |
| light visor (2045) | the power | GOTVISOR | `getpow` |
| clip (2007) | 1 load of bullets; half a load if dropped | GOTCLIP | `itemup` |
| box of bullets (2048) | 5 loads of bullets | GOTCLIPBOX | `itemup` |
| rocket pickup (2010) | 1 load of rockets | GOTROCKET | `itemup` |
| box of rockets (2046) | 5 loads of rockets | GOTROCKBOX | `itemup` |
| energy cell (2047) | 1 load of cells | GOTCELL | `itemup` |
| cell pack (17) | 5 loads of cells | GOTCELLBOX | `itemup` |
| shells (2008) | 1 load of shells | GOTSHELLS | `itemup` |
| box of shells (2049) | 5 loads of shells | GOTSHELLBOX | `itemup` |
| backpack (8) | if the player has no backpack: all four maximums double and the player has one. Then always 1 load of bullets, shells, cells and rockets, in this order. Never refused | GOTBACKPACK | `itemup` |
| BFG pickup (2006) | the weapon, always as placed | GOTBFG9000 | `wpnup` |
| chaingun pickup (2002) | the weapon, as placed or dropped | GOTCHAINGUN | `wpnup` |
| chainsaw pickup (2005) | the weapon, always as placed | GOTCHAINSAW | `wpnup` |
| rocket launcher pickup (2003) | the weapon, always as placed | GOTLAUNCHER | `wpnup` |
| plasma rifle pickup (2004) | the weapon, always as placed | GOTPLASMA | `wpnup` |
| shotgun pickup (2001) | the weapon, as placed or dropped | GOTSHOTGUN | `wpnup` |
| super shotgun pickup (82) | the weapon, as placed or dropped | GOTSHOTGUN2 | `wpnup` |

**Keys.** The message comes only if the player doesn't have the key yet. Then the player gets the key (§4.3). In a network game that is
all: the key stays, and there is no sound and no further flash. Otherwise steps 5 to 8 of §5.1 follow, also for a key that the player already has.

The GOTMEDINEED text can never appear, because healing by 25 leaves at least 25. This is an original mistake that must be kept.

In version 1.2 the items with `getpow` play `itemup` instead (chapter 16).

### 5.3 Texts

| Name | English text |
|---|---|
| GOTARMOR | "Picked up the armor." |
| GOTMEGA | "Picked up the MegaArmor!" |
| GOTHTHBONUS | "Picked up a health bonus." |
| GOTARMBONUS | "Picked up an armor bonus." |
| GOTSTIM | "Picked up a stimpack." |
| GOTMEDINEED | "Picked up a medikit that you REALLY need!" |
| GOTMEDIKIT | "Picked up a medikit." |
| GOTSUPER | "Supercharge!" |
| GOTBLUECARD | "Picked up a blue keycard." |
| GOTYELWCARD | "Picked up a yellow keycard." |
| GOTREDCARD | "Picked up a red keycard." |
| GOTBLUESKUL | "Picked up a blue skull key." |
| GOTYELWSKUL | "Picked up a yellow skull key." |
| GOTREDSKULL | "Picked up a red skull key." |
| GOTINVUL | "Invulnerability!" |
| GOTBERSERK | "Berserk!" |
| GOTINVIS | "Partial Invisibility" |
| GOTSUIT | "Radiation Shielding Suit" |
| GOTMAP | "Computer Area Map" |
| GOTVISOR | "Light Amplification Visor" |
| GOTMSPHERE | "MegaSphere!" |
| GOTCLIP | "Picked up a clip." |
| GOTCLIPBOX | "Picked up a box of bullets." |
| GOTROCKET | "Picked up a rocket." |
| GOTROCKBOX | "Picked up a box of rockets." |
| GOTCELL | "Picked up an energy cell." |
| GOTCELLBOX | "Picked up an energy cell pack." |
| GOTSHELLS | "Picked up 4 shotgun shells." |
| GOTSHELLBOX | "Picked up a box of shotgun shells." |
| GOTBACKPACK | "Picked up a backpack full of ammo!" |
| GOTBFG9000 | "You got the BFG9000!  Oh, yes." (two spaces) |
| GOTCHAINGUN | "You got the chaingun!" |
| GOTCHAINSAW | "A chainsaw!  Find some meat!" (two spaces) |
| GOTLAUNCHER | "You got the rocket launcher!" |
| GOTPLASMA | "You got the plasma gun!" |
| GOTSHOTGUN | "You got the shotgun!" |
| GOTSHOTGUN2 | "You got the super shotgun!" |

## 6. Dealing damage

Every kind of damage follows this rule. It has a victim, an amount, and perhaps a cause and an attacker (§0.3). For a claw they are the same monster. For slime and
crushers both are missing. The victim is an object. If it belongs to a player, "the player" below means that player.

1. If the victim doesn't have the flag shootable, or its own health is 0 or less, nothing happens.
2. If it is charging, its momentum x, y and z become 0. It is still marked as charging.
3. If it belongs to a player and the skill is the easiest, the amount is halved.
4. It is pushed (§6.1).
5. If it belongs to a player, the player's part follows (§6.2). It can end the rule.
6. The victim's own health goes down by the amount. It can go far below 0. If it is now 0 or less, the victim dies (§7). Done.
7. **Pain.** Always make one draw. If it is less than the pain chance of the victim's type and the victim is not charging, it gets the flag just hurt and enters its
   pain state.
8. Its reaction time becomes 0. So a player who has just teleported can move again after being hurt.
9. **Revenge.** If its loyalty is 0 or it is an arch-vile, and there is an attacker that is neither the victim itself nor an arch-vile: the attacker becomes the victim's target, and its
   loyalty becomes 100. If the victim is now exactly in the first state of its type and its type has a see-state, it enters that state.

Steps 7 to 9 hold for every kind of object, also for players and barrels. An idle player who feels no pain thus enters `player chase 1`.
A monster in its *second* idle state gets the target but doesn't enter its see-state here. A killing blow never changes the target, so a
barrel blames its explosion only on someone who hurt it before without destroying it.

Before version 1.5 the attacker in step 9 may be the victim itself (chapter 16).

### 6.1 Push

There is a push only if there is a cause, the victim doesn't have the flag no clipping, and the attacker is not a player whose carried weapon is
the chainsaw at this moment. That holds for anything the attacker does: if a player changes to the chainsaw while their rocket is flying, the rocket doesn't push.

- **Strength** = amount × 8192 × 100 ÷ the mass of the victim's type. The product has 32 bits and wraps around; the division
  cuts off toward zero. For amounts of 2622 and more the product overflows, and a push can go the wrong way. An amount of 10000 gives
  −397934592 before the division. An original mistake that must be kept.
- **Direction** is the angle from the cause to the victim.
- **Falling forward.** If the amount is less than 40, **and** more than the victim's own health, **and** the victim's z is more than 64 units above
  the cause's z, make one draw. If it is odd, turn the direction by 180° and multiply the strength by 4. If one of the three conditions fails, there is no draw.

The strength along the direction is added to the victim's momentum x and y.

### 6.2 The player's part

1. If the victim stands in a sector with sector special 11 and the amount is at least the victim's own health, the amount becomes that health − 1.
2. If the amount is less than 1000 and the player has the cheat "cannot be hurt" or invulnerability, the whole rule ends here. The push has already happened.
3. **Armor.** If the armor class is not 0, the armor absorbs a third of the amount for class 1, and half of it for any other class, rounded down. If the armor points are no more
   than that, it absorbs only as much as there are points, and the class becomes 0. The absorbed part is taken from the points and from the amount.
4. The player's health goes down by the rest, but not below 0.
5. The player remembers the attacker, also if there is none.
6. The red flash goes up by the rest, to at most 100.

The rest is the amount for step 6 of §6.

## 7. Death

In this order:

1. The victim loses the flags shootable, floats and charging. Unless it is a lost soul, it also loses no gravity. It gets the flags corpse and
   crosses ledges. Its height is divided by 4, rounded down.
2. **Credit.**
   - If the attacker belongs to a player: that player's kills go up by 1 if the victim has the flag counts as kill. If the victim belongs to a player, the
     attacking player's *frags* against the victim's player number go up by 1, also for suicide.
   - Otherwise, in a single-player game, player 0's kills go up by 1 if the victim counts as a kill, whoever or whatever killed it. In a
     network game nobody gets it.
3. **If the victim belongs to a player:**
   - If there is no attacker at all, the player's frags against themselves go up by 1.
   - The victim is no longer solid, and the player's life becomes "dead".
   - The weapon picture enters the lower state of the carried weapon, which takes its first step at once.
   - If it is the local player and the automap is open, it closes.
4. If the victim's own health is less than minus the health of its type, and the type has a gib state, it enters that. Otherwise it enters its death
   state. The state's action runs now.
5. One draw, remainder by 4, is subtracted from the remaining duration. If the result is less than 1 it becomes 1, also if the duration was endless (−1).
6. **Drops.** A zombieman and an SS soldier leave a clip, a shotgun guy a shotgun pickup, and a chaingunner a chaingun pickup. It is created at the
   victim's x and y on the floor, and gets the flag dropped. Nothing drops in Chex Quest (chapter 16).

*Frags* are four counts per player, one for each player number (chapter 10 shows them).

Some first death states have an action that comes before the draw in step 5. Most important is the Icon of Sin, whose death explosions make many draws (chapter 06 §8).

## 8. Easy to get wrong

1. The weapon's y decides when a change is finished, and the bob is part of it.
2. Actions can change the state of the same picture; continue from the new state (§1.1).
3. The chaingun makes its sound even without ammo.
4. The player's bullets draw damage first, then spread. Monsters do it the other way round.
5. BFG rays start at the shooter but use the angle of the shot.
6. Invulnerability doesn't stop the push. Damage of 1000 or more kills even an invulnerable player.
7. The pain draw is made for every survivor, even if it can't feel pain.
8. Refused ammo depends on "exactly the maximum", so one missing bullet makes a whole box disappear.
9. The player's health stops at 0, the body's doesn't. The gib rule uses the body's.

## 9. Verification

- With scripted draws: an accurate pistol bullet makes 1 draw and an inaccurate one 3 before it flies. A super shotgun blast that hits nothing makes 100. If
  all 40 BFG rays find an object, they make 640 plus the draws of the damage rule.
- For each skill, pick up every ammo item and compare with the loads in §0.2, up to the maximum. The backpack doubles the maximums only once.
- Run out of ammo with different sets of owned weapons and compare with the list in §2.5, especially with 2 shells and with 40 cells.
- Pick up ammo while holding the fist or pistol with none of it left.
- Changing a weapon takes (128 − y) ÷ 6 lowering steps, rounded up, then 16 raising steps. The last lowering step and the first raising step are in
  the same tic.
- Hurt a player with armor of each class until the points run out. Repeat on the easiest skill and in a sector with special 11.

## 10. Which action name means which rule

| Action | Rule |
|---|---|
| `weapon ready` | §2.3 |
| `raise weapon` | §2.1, in each raise state |
| `lower weapon` | §2.2 |
| `refire` | §2.6 |
| `check reload` | §2.5 |
| `gun flash` | §2.7 showing the flash |
| `light off`, `light 1`, `light 2` | §2.7, extra light 0, 1, 2 |
| `punch` | §3.4 |
| `saw` | §3.5 |
| `fire pistol`, `fire shotgun`, `fire super shotgun`, `fire chaingun` | §3.3 |
| `open super shotgun`, `load super shotgun` | §3.3 reload: play `dbopn`, `dbload` |
| `close super shotgun` | §3.3 reload: play `dbcls`, then §2.6 |
| `fire rocket`, `fire plasma` | §3.6: use ammo and launch |
| `BFG charge sound` | §3.6: play `bfg` |
| `fire BFG` | §3.6: use 40 cells and launch |
| `BFG rays` | §3.7. This one belongs to an object, the BFG shot, not to a weapon picture |

All other actions in `states.json` are in chapter 06 §12.
