# 01 — Game loop: start, tics, commands, game flow

What happens from starting the program to leaving it: how input becomes commands, what one tic does and in which order, how
games, levels and lives begin and end, the title loop, settings, cheats and multiplayer.

Units, rounding, draws and the glossary are in chapter 00. Differences between game versions are in chapter 16. This chapter
describes version 1.9 and The Ultimate Doom. "From Ultimate Doom on" and "before" mean the order of versions there.

## 0. Basics

### 0.1 Terms used in this chapter

| Term | Meaning |
|---|---|
| local player | the player who sits at this computer. Input, status bar, messages and hearing belong to this player. The viewed player can be a different one (§2.3) |
| edition | which game the files contain: shareware (episode 1), registered (episodes 1 to 3), retail (the four episodes of The Ultimate Doom) or Doom II (one row of maps). Chapter 16 says how it is found |
| Doom 1 | the first three editions together |
| phase | what the program is showing: level, intermission, finale or title page |
| network game | a yes/no property of the running game. It switches on the multiplayer rules of §10.1, also when nobody is connected |
| deathmatch mode | 0 cooperative, 1 deathmatch, 2 deathmatch with returning items ("altdeath") |
| pending change | a change of the game that waits for the start of the next tic (§3.2) |
| life | alive, dead, or waiting to be reborn |

There is only one pending change at a time. A new one replaces the one that waits.

### 0.2 Skill

| Skill | Value | Effects |
|---|---|---|
| I'm too young to die | 0 | uses the map's "easy" things, double ammo from pickups, half damage to players |
| Hey, not too rough | 1 | "easy" things |
| Hurt me plenty | 2 | "normal" things |
| Ultra-Violence | 3 | "hard" things |
| Nightmare! | 4 | "hard" things, double ammo, fast monsters, monsters come back, new objects have reaction time 0 |

The details are in the chapters on objects (04), monsters (06) and items (07). Monsters also come back with the option `-respawn`,
and are fast with `-fast`.

## 1. Starting the program

### 1.1 Order

1. Read the command line (§1.2) and the settings (§8).
2. Find the game file and decide edition and version (§1.3, chapter 16). Apply its patch (chapter 15).
3. Load the added files (§1.4) and the recording named on the command line.
4. Set up the network game, if any (§10). Its host decides skill, episode, map and the game options for everyone.
5. Choose what to begin with. The first matching row counts:

| Condition | Beginning |
|---|---|
| `-playdemo` | playing this recording is the pending change. The program ends after it |
| `-timedemo` | the same, without a clock (§3.6) |
| `-loadgame` | loading this saved game is the pending change |
| `-skill`, `-episode`, `-warp` or `-record` was given, or it is a network game | a new game begins at once (§4.1), before the first tic |
| otherwise | the title loop (§7) |

With `-record`, recording starts after this step and before the first tic (chapter 12).

Without other instructions the new game has skill 2, episode 1, map 1.

### 1.2 Command line

Option names ignore upper and lower case. If an option occurs twice, the first one counts. An option that needs a value is
ignored if nothing follows it.

Options that only other chapters name are described there.

| Option | Effect |
|---|---|
| `-iwad <file>` | the game file |
| `-file <files>` | adds files. All following words are file names, up to the next one that starts with `-` |
| `-skill <n>` | skill: the first character of the value as a digit, minus 1 |
| `-episode <n>` | episode: the first character as a digit. Also sets the map to 1 |
| `-warp <e> <m>` (Doom 1) | episode and map, each from the first character of its word. Without a second word the map is 1. It wins over `-episode` |
| `-warp <m>` (Doom II) | the map, read as a whole number |
| `-nomonsters` | the map's monsters are not created |
| `-respawn`, `-fast` | monsters come back; monsters are fast |
| `-deathmatch`, `-altdeath` | deathmatch mode 1; mode 2. The second wins |
| `-timer <n>` | in deathmatch, every level ends after *n* minutes |
| `-avg` | the same with 20 minutes. It wins over `-timer` |
| `-turbo [n]` | changes the players' speed, see below |
| `-record <name>`, `-maxdemo <n>`, `-playdemo <name>`, `-timedemo <name>` | chapter 12 |
| `-loadgame <n>` | loads the saved game in slot *n* |
| `-config <file>` | the settings file |
| `-solo-net` | a network game with one player |
| `-dup <n>` | one command for *n* tics (§10.3). Less than 1 is a fatal error |
| `-gameversion`, `-pack` | chapter 16 |
| `-nodeh` | doesn't apply the patch inside the game file |
| `-devparm` | developer mode: F1 saves a picture of the screen |
| `-nodraw` and the options for checking | chapter 14 |

**Skill 0 on the command line** gives skill −1. Then the map creates no things except the players and the starting places: no monsters, no
items.
Only a thing whose 16-bit flag word is negative is still created.

**Turbo.** *n* is a percentage, 200 if `-turbo` is the last word. Any other word after it is read as a number, so another option there counts
as 0. It is limited to 10 to 400. The four movement speeds of §2.4 are each
multiplied by *n*, then divided by 100, cut to whole numbers. Turning doesn't change.

**Files with options.** A word `@name` is replaced by the words in the file *name*. Words are separated by white space; a word in double
quotes may contain spaces. The words before and after it stay. `-response <file>` does the same. A missing file, an unclosed quote or 100
or more
words in all end the program with a message.

### 1.3 Finding the game file

Without `-iwad` the program searches the current folder, then the program's folder, then the folder in the environment
variable `DOOMWADDIR`, then those in `DOOMWADPATH`, then folders that are usual on the system. In each folder it tries these names in
order and takes the first that
exists: `doom2.wad`, `plutonia.wad`, `tnt.wad`, `doom.wad`, `doom1.wad`, `doom2f.wad`, `chex.wad`, `hacx.wad`, `freedoom2.wad`,
`freedoom1.wad`, `freedm.wad`. A name given with `-iwad` is searched in the same folders if it isn't a path to a file. No game file is
a fatal error.

Name and content then decide edition and version (chapter 16). The result for the usual files:

| File | Edition | Version |
|---|---|---|
| `freedoom1.wad` | retail | Ultimate Doom |
| `freedoom2.wad` | Doom II | 1.9 |
| `doom.wad` with map E4M1 | retail | Ultimate Doom |
| `doom.wad` with E3M1 but without E4M1 | registered | 1.9, or older according to its recordings |
| `doom1.wad` | shareware | the same |
| `doom2.wad` | Doom II | the same |

### 1.4 Added files

Added files are refused with a fatal error in two cases. This doesn't apply to the Freedoom game files.

- The edition is shareware: "You cannot -file with the shareware version. Register!"
- The edition is registered and one of these lumps is missing: E2M1 to E2M9, E3M1, E3M3 to E3M9, `DPHOOF`, `BFGGA0`, `HEADA1`, `CYBRA1`,
  `spida1d1` (upper and lower case are the same): "This is not the registered version." E3M2 is not checked.

## 2. Input and commands

### 2.1 Reports from keyboard, mouse and joystick

Input arrives as reports: a key goes down, a key goes up, the mouse (which buttons are down, movement to the right and
forward), the joystick (which buttons are down, position of each axis). Reports wait in a ring of 64 places until the next command is made
(§3.5). There is no protection against overflow: if 64 wait, the ring counts as empty and they are lost.

Both Ctrl keys count as one key, and so do both Alt and both Shift keys.

If a Doom II game file has no map MAP01, all input is ignored.

### 2.2 Who gets a report

The first one that uses a report keeps it. The order is:

1. The menu (chapter 10). It sees every report, in every phase.
2. In a level, the key for changing the view (F12) goes to §2.3.
3. **During the title loop:** if a recording plays or a title page is shown, no change is pending, and the program wasn't started with
   `-playdemo`,
   then a key going down, or a mouse or joystick report with at least one button down, opens the menu. All other reports are dropped.
   Nothing reaches step 4 or later.
4. In a level: chat (chapter 10), then cheats (§9), then the automap (chapter 10). Cheats look at a key but never keep it.
5. In the finale: the finale (chapter 10).
6. The player's controls:
   - The pause key asks for a pause in the next command. It doesn't count as held.
   - Any other key is remembered as held until it goes up.
   - The mouse report sets which mouse buttons are held. Its movement **replaces** the movement that hasn't been used yet. Each direction is
     stored as movement × (mouse sensitivity + 5) ÷ 10.
   - The joystick report sets which joystick buttons are held and the axis positions. They stay until the next joystick report.

So a key typed for a cheat also counts as held. The digits after `idclev` can therefore ask for a weapon.

### 2.3 Looking through another player's eyes

F12 changes the viewed player during a level. It works outside deathmatch, and in deathmatch only if the program was started with `-playdemo`. The
viewed
player becomes the next higher number, with 3 followed by 0, until it is a player in the game or the local player. Only the view
changes. Every level start sets the viewed player back to the local player.

### 2.4 What a command contains

| Part | Range | Meaning |
|---|---|---|
| forward | 8 bits with sign | speed forward, negative is backward |
| sideways | 8 bits with sign | speed to the right, negative is left |
| turn | 16 bits with sign | added to the body's angle after multiplying by 65536, so positive is left |
| check value | 8 bits | finds computers that got out of step (§10.4) |
| chat letter | 8 bits | one letter of a chat message (chapter 10) |
| buttons | 8 bits | see below |

Values that don't fit wrap around.

**Buttons**, if the bit 128 is not set:

| Bits | Meaning |
|---|---|
| 1 | fire |
| 2 | use |
| 4 | change weapon |
| 8, 16, 32 | which weapon: its number from 0 to 7, times 8 |

**Buttons**, if the bit 128 is set. Then a living player in a level does nothing of the table above:

| Lowest two bits | Meaning |
|---|---|
| 1 | turn the pause on or off |
| 2 | save the game. The bits 4, 8 and 16 hold the slot number times 4 |
| 0 or 3 | nothing |

**An original mistake that must be kept:** a dead player (chapter 04), the intermission and the finale (chapter 10) don't look at the bit 128. For
them the lower bits keep the meaning of the first table. So a pause counts as fire in the intermission. Saving counts as use, also for a dead
player, who then waits to be reborn. In a game that isn't a network game this restarts the level, and nothing is saved (§5.1).

How a player moves, shoots and changes weapons after a command is in chapters 04 and 07. Those rules also turn the fist into the chainsaw
and the
shotgun into the super shotgun.

**Speeds**

| | Walking | Running |
|---|---|---|
| forward, backward | 25 | 50 |
| sideways | 24 | 40 |

| Turning | Value per command |
|---|---|
| the first moments | 320 |
| walking | 640 |
| running | 1280 |

### 2.5 Making a command

Everything starts at 0. The check value is the one that the game stored for this player (§10.4).

1. **Run** holds if the run key or a run button is held, or if the setting `joyb_speed` is 20 or more ("always run"). **Strafe** holds if
   the
   strafe key or a strafe button is held.
2. **How long a turn is held.** If a turn key or turn button is held or the joystick is to the left or right, the counter goes up by the
   number
   of tics per command (1, or the value of `-dup`). Otherwise it becomes 0. This also counts while strafe holds. Below 6 the turn value is
   320.
   From 6 on it is 640, or 1280 with run.
3. **Right and left** (key or button, and separately the joystick). With strafe each one adds or subtracts the sideways speed. Without
   strafe each
   one subtracts (right) or adds (left) the turn value. Opposite directions cancel out. Key and joystick add up.
4. **Forward and backward** by key, and separately by joystick, each add or subtract the forward speed.
5. **Strafe left and strafe right** by key or button, and separately by the joystick's strafe axis, each subtract or add the sideways
   speed.
6. The next waiting chat letter is taken.
7. **Fire** if a fire key or button is held. **Use** if a use key or button is held; this also sets the click count of the forward button
   (step 10) to 0.
8. **Weapon.** If a "next weapon" or "previous weapon" control was pressed since the last command and a level is shown, §2.6 gives the
   number.
   Otherwise the lowest held key of the eight weapon keys counts: key 1 gives number 0, key 8 gives number 7. Either way the bit for
   changing is set. The next/previous request is then forgotten, also outside a level.
9. The mouse button for forward adds the forward speed, the one for backward subtracts it.
10. **Double click.** A double click of the mouse button for forward sets use. So does a double click of the strafe button of the
    mouse or joystick. Each of the two has its own remembered position, timer and click count:
    - If the button's position differs from the remembered one and the timer is above 1: remember the new position. If it is now down, the
      count goes up
      by 1. If the count is now 2, set use and make the count 0; otherwise make the timer 0.
    - In every other case the timer goes up by the number of tics per command. If it is then above 20, the count becomes 0 and the
      remembered position
      becomes "up".

    The setting `dclick_use` 0 switches all of step 10 off.
11. **Mouse movement.** Forward movement is added to forward. Movement to the right is doubled and added to sideways with strafe. Without
    strafe it is multiplied by 8 and subtracted from turn. The movement is then used up.
12. Forward and sideways are **both** limited to the running speed for forward (50, or as changed by turbo) in both directions. Then they
    are stored in 8 bits.
13. If a pause was asked for, the buttons become exactly 129. If saving was asked for, they become 130 plus slot × 4, and the pause is
    lost. Fire, use and
    weapon of this command are lost in both cases.
14. While recording in the normal format, or with `-shorttics`, the turn is rounded: add the remainder kept from the last command, then
    round to the nearest
    multiple of 256, halves up. The difference, the sum minus the rounded value, is kept for the next command. All of this has 16
    bits.

Consequences that must be kept:

- Sideways can reach 50, more than the normal 40: hold run, strafe, a turn key and the strafe key of the same direction.
- With turbo above 255 the running speed no longer fits in 8 bits. 256 or 257 percent gives 128, stored as −128, and so running forward
  goes backward. In a recording this value is the end mark
  (chapter 12).

### 2.6 Next and previous weapon

The order is fist, chainsaw, pistol, shotgun, super shotgun, chaingun, rocket launcher, plasma rifle, BFG, and then the fist again. The
search starts at the
next weapon, or at the carried one if no change is under way. It moves one place forward or back until it finds a weapon that can be
chosen, or is back at the start.

A weapon can't be chosen if the player doesn't own it. The super shotgun can't be chosen in Doom 1, and plasma rifle and BFG not in
shareware. The
fist can't be chosen by a player who owns the chainsaw and has no berserk.

The number in the command is that of the weapon, except: chainsaw gives 0 like the fist, and super shotgun gives 2 like the shotgun.

## 3. One tic

### 3.1 Order

1. Players who left a network game are taken out (§10.5).
2. If the title loop wants its next step, it takes it now (§7).
3. For each player in the game who waits to be reborn, in number order: rebirth (§5.1).
4. Pending changes are carried out (§3.2).
5. Each player in the game, in number order, gets a command (§3.3).
6. The pause and save buttons are obeyed (§3.4).
7. The current phase does its work:
   - Level: the level itself (below), then status bar, automap and messages (chapter 10). These three also run if the level stands still.
   - Intermission, finale and title page: chapter 10 and §7.
8. The game clock goes up by 1.

**The level** does this:

1. If the game is paused, nothing.
2. If the menu is open, also nothing, except in these cases: it is a network game, a recording is playing, or the local player's eye
   height in the level is exactly raw 1.
   That value is a mark that the player came alive from the previous level and hasn't had a tic here (§4.2).
   **Making** a recording is no exception: the level stands still, but its commands are still written. The playback doesn't stand still there
   and so gets out of step.
3. Each player in the game, in number order, acts (chapter 04).
4. Objects and movers take their turn (chapter 04).
5. The time limit counts (§5.2), then wall and floor animations, scrolling walls and switch buttons work (chapter 08).
6. In deathmatch mode 2, items may return (chapter 04).
7. The level clock goes up by 1.

### 3.2 Pending changes

While a change is pending, it is carried out. If carrying it out leaves another one pending, that one follows at once, in the same tic.

| Pending change | What happens |
|---|---|
| reload the level | the level starts again (§4.2) |
| new game | §4.3 |
| load, save | chapter 12 |
| play a recording | chapter 12 |
| level completed | §6.2 |
| episode completed | the finale starts (chapter 10) |
| go to the next level | §6.4 |
| picture of the screen | it is saved to a file, with everything that is on the screen. Format, name and folder are free. The local player gets the message "screen shot" |

Two consequences:

- A change that is asked for during a tic, such as an exit, waits for the next tic. The rest of the current tic still runs.
- If a level is started here, the same tic goes on: it takes the players' commands and runs the new level once.

### 3.3 Commands of a tic

For each player in the game, in number order:

1. The player gets the command made for this tic. The command of a player who isn't in the game keeps its old content.
2. If a recording plays, the command is read from it. If one is being made, the command is written to it (chapter 12).
3. **Turbo warning.** A forward value above 50 marks the player. If the game clock is a multiple of 32, and the game clock ÷ 32 has the
   player's number as remainder by 4, and the player is marked: the local player gets the message "*color*:  is turbo!" and the mark is
   removed. *Color* is Green,
   Indigo, Brown or Red for players 0 to 3, and two spaces follow the colon. Each level start removes all marks.
4. In a network game, except during playback, the check value is compared (§10.4).

This happens in every phase. So intermission, finale and title pages also use up commands of a recording, and intermission and finale react
to the buttons.

### 3.4 Pause and save buttons

After all commands are there, for each player in the game, in number order, if the command has the bit 128:

- **Pause** switches between paused and running. Music stops and goes on accordingly (chapter 11).
- **Save** takes the slot number from the command and makes saving the pending change. The file is written at the start of the next
  tic. If no name was entered on this computer, the saved game is called "NET GAME".

### 3.5 Keeping time

There are 35 time steps per second. Step number = milliseconds since the start × 35 ÷ 1000, cut to a whole number.

For each new time step, the program handles the waiting reports (§2.2), then moves the menu's animation on, then makes one command (§2.5).
It makes
no command if more than 2 are already waiting to be used. So at most 3 can wait, and time that passes beyond that is lost, not caught up.

Then this repeats:

1. If no command waits, wait for the next time step.
2. Run one tic for every waiting command.
3. Set the volume and direction of all sounds for the local player (chapter 11).
4. Draw the picture (chapters 09 and 10). New time steps are looked after once more.

Pictures show the game only between such groups of tics. At the start of the program, one group of tics runs before the repeated part begins, and
nothing is drawn after it. So the first picture shows the game after the second group.

During a screen melt no tics run and no commands are made. Afterwards the rule above applies, so at most 3 tics follow at once.

With `-dup`, time steps, commands and the limits count in groups of that many tics.

### 3.6 Without a clock

With `-timedemo` each repetition makes exactly one command and runs exactly one tic, as fast as possible.

## 4. Starting games and levels

### 4.1 Starting a game

This is used for a new game, for playing a recording and for loading a saved game. It is given a skill, an episode and a map.

1. If the game is paused, the pause ends and music goes on.
2. A skill above 4 becomes 4.
3. The episode is corrected. From Ultimate Doom on, 0 becomes 4 and everything else stays. Before, less than 1 becomes 1 and more than 3
   becomes 3. Then, in shareware, an
   episode above 1 becomes 1.
4. A map below 1 becomes 1. In Doom 1, a map above 9 becomes 9.
5. **Both random sequences go back to their start.** This is the only place where that happens. Going on to the next level, or
   starting the level again after a death, doesn't do it. Loading a saved game does, because it starts a game.
6. Monsters come back if the skill is nightmare or the option `-respawn` is on.
7. Fast monsters (§4.4).
8. All four players wait to be reborn.
9. The game isn't paused, no recording is playing, the automap is closed, and the game may be saved. Episode, map and skill are stored.
10. The sky is chosen: in Doom II the texture `SKY` with number 1 for maps below 12, 2 for maps 12 to 20, 3 from map 21 on. In Doom 1 its
    number is
    the episode, or 1 for an episode outside 1 to 4.
11. The level starts (§4.2).

**An original mistake that must be kept:** the sky of Doom II is chosen only here. It doesn't change when the player walks on from level
to level. After loading a saved game
it fits the map.

### 4.2 Starting a level

1. The phase becomes "level". The next picture begins with a screen melt, even from level to level.
2. Every dead player in the game now waits to be reborn. All players' frags become 0.
3. The map is loaded and filled, as described in chapter 03: totals, the mark in the local player's eye height (raw 1), sounds and music,
   level clock 0, map, things, players in deathmatch, specials. The map is called `MAP` with two digits in Doom II, and `E`*e*`M`*m* in
   Doom 1.
   Players who wait to be reborn get their starting values (§5.1) when their body is created.
4. The viewed player becomes the local player. No change is pending.
5. All keys and buttons count as released. Unused mouse movement and the joystick position are dropped. Requests for pause or saving are
   dropped, and the game isn't paused.

The starting values set the eye height to 0 and so erase the mark of step 3. So with an open menu a level stands still from its first tic,
unless the local player came alive from the level before.

### 4.3 New game from the menu or a cheat

The new game is the pending change. When it is carried out:

1. No recording plays, it isn't a network game, and the deathmatch mode is 0.
2. Players 1, 2 and 3 are no longer in the game. The local player is number 0.
3. The options `-respawn`, `-fast` and `-nomonsters` are switched off for good.
4. The game starts (§4.1).

### 4.4 Fast monsters

This compares the new skill with the skill of the game before. When the program starts, that is 0. Loading a saved game never counts as a
change of skill, because the skill of the file is already in force (chapter 12 §6.2).

| Condition, first match counts | Effect |
|---|---|
| the option for fast monsters is on, or the skill changes **to** nightmare from another one | the durations of states 477 to 489 are halved; the missiles "baron shot", "cacodemon shot" and "imp shot" get speed 20 units |
| the skill changes **from** nightmare to another one | the same durations are doubled; the missiles get speed 15, 10 and 10 units |
| otherwise | nothing |

The states are those in which the demon and the spectre walk, bite and feel pain. Halving rounds down. Other effects of fast monsters are
in chapter 06.

**Original mistakes that must be kept:**

- With the option on, **every** start of a game halves the durations again, down to 0. This includes loading a saved game, and every
  recording whose
  header switches the option on.
- Ending such a game doesn't undo anything. Only a change from nightmare to another skill doubles the durations and slows the missiles. 0
  stays 0.

## 5. Lives and the time limit

### 5.1 Coming back after death

A dead player waits to be reborn after pressing use (chapter 04). At the start of the next tic (§3.1 step 3):

- **Not a network game:** reloading the level becomes the pending change, in place of any other. The whole level starts again (§4.2). The
  random sequences are not reset. A recording, made or played, goes on without a gap: the tic that loads the level also uses the next
  command and runs the level once (§3.2).
- **Network game:** the level goes on. The player gets a new body at once, as described in chapter 04: in deathmatch at a random deathmatch
  start, otherwise at the own start or, if that isn't free, at the start of another player. The draws are made here, before any command of
  the tic is read.

In both cases the player gets the starting values of chapter 04: 100 health, fist, pistol, 50 bullets. Frags, kills, items and secrets
stay, unless the level starts again. Every player gets these values at the start of a game too, because all of them wait to be reborn then
(§4.1).

### 5.2 Time limit

It exists only in deathmatch with a limit above 0 minutes (`-timer`, `-avg`). Each level start sets it anew. When it runs out, the level
ends as with a normal exit. Chapter 08 says how it counts.

## 6. Finishing a level

### 6.1 Exits

Exit lines (chapter 08), the death of the last boss (chapter 06) and the time limit complete the level. There are two kinds, normal and
secret. The secret exit counts as normal in a Doom II file without
MAP31. Level completed becomes the pending change; the kind that was asked for last counts.

### 6.2 When the level is completed

1. Each player in the game loses all powers and keys. The body is no longer shadowed. Extra light, fixed light table, red flash counter
   and pickup flash counter
   become 0. Everything else stays.
2. The automap closes.
3. In Doom 1, completing map 8 of any episode completes the episode: the finale follows at once, without intermission. Nothing of the next
   steps happens.
4. In Doom 1, when map 9 is completed, all four players are noted as having visited the secret level.
5. The next map is chosen (§6.3).
6. The intermission starts (chapter 10). It is given: episode, completed map, next map, whether the local player has visited the secret
   level, the level's
   totals of kills, items and secrets, the par time, the local player's number, and for each of the four players: whether in the game,
   kills, items, secrets, level clock, frags.

### 6.3 The next map

| Edition | Completed map | Normal exit | Secret exit |
|---|---|---|---|
| Doom 1 | 1 to 7 | the following map | map 9 |
| Doom 1 | 9 | episode 1: map 4. Episode 2: map 6. Episode 3: map 7. Episode 4: map 3 | map 9 again |
| Doom II | 15 | 16 | 31 |
| Doom II | 31 | 16 | 32 |
| Doom II | 32 | 16 | unchanged |
| Doom II | all others | the following map | unchanged |

"Unchanged" is an original mistake that must be kept: the next map is the one chosen at the last completed level since the program
started, or map 1 if there was none.
In Doom 1, map 9 of an episode above 4 also leaves it unchanged for the normal exit.

### 6.4 After the intermission

When the intermission ends, going to the next level becomes the pending change. If the exit was secret, the local player is noted as
having visited the secret
level.

In Doom II a text screen comes first, at once and in place of the pending change, after maps 6, 11, 20 and 30, and after maps 15 and 31 if
the exit was secret. When the text is finished, going to the next level is
pending again; after map 30 the parade of monsters follows instead (chapter 10).

Going to the next level makes the next map the current one and starts it (§4.2). Skill and the random
sequences carry on. A living player keeps everything that §6.2, §4.2 and the creation of the body (chapter 04) don't change: health, armor, weapons,
ammo, backpack, cheats, and whether fire and use count as held. A dead player gets the starting values (§4.2).

### 6.5 Par times

In seconds. The intermission gets them multiplied by 35.

| Doom 1 | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 |
|---|---|---|---|---|---|---|---|---|---|
| E1 | 30 | 75 | 120 | 90 | 165 | 180 | 180 | 30 | 165 |
| E2 | 90 | 90 | 90 | 120 | 90 | 360 | 240 | 30 | 170 |
| E3 | 90 | 45 | 90 | 150 | 90 | 90 | 165 | 30 | 135 |

| Doom II maps | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 | +10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 30 | 90 | 120 | 120 | 90 | 150 | 120 | 120 | 270 | 90 |
| 10 | 210 | 150 | 150 | 150 | 210 | 150 | 420 | 150 | 210 | 150 |
| 20 | 240 | 150 | 180 | 150 | 150 | 300 | 330 | 420 | 300 | 180 |
| 30 | 120 | 30 | | | | | | | | |

Episode 4 has no par times; map *m* gets the Doom II time of map *m* + 1, but the intermission doesn't show it (chapter 10). MAP33, which
some files have, gets the raw value −168538955 without
multiplying.

## 7. The title loop

Without a game to start, the program shows title pages and plays the recordings of the game file in turn. A step is taken at the start of
the next tic after the one before has ended.

Each step first does this: the local player is alive, the game isn't paused and can't be saved, and any pending change is dropped. Then:

| Step | Doom 1 | Doom II |
|---|---|---|
| 1 | page `TITLEPIC`, 170 tics, music `intro` | page `TITLEPIC`, 385 tics, music `dm2ttl` |
| 2 | recording `DEMO1` | the same |
| 3 | page `CREDIT`, 200 tics | the same |
| 4 | recording `DEMO2` | the same |
| 5 | page, 200 tics: `CREDIT` from Ultimate Doom on, `HELP2` before | page `TITLEPIC`, 385 tics, music `dm2ttl` |
| 6 | recording `DEMO3` | the same |
| 7 | recording `DEMO4`, only in the version Ultimate Doom (and the first Final Doom, chapter 16) | – |

After the last step it begins again with step 1. Ending a game from the menu (chapter 10) also leads to step 1. A step without music in the table leaves the music as it is.

A page is shown for **one tic more** than the table says: the counter goes down by 1 per tic, starting in the tic in which the page
appears, and the page ends when it falls below 0. The page is a full picture
drawn at the top left corner.

A recording becomes the pending change and so starts in the same tic. When it ends, the next step follows at the start of the next tic;
what the end of a recording resets is in chapter 12. A
missing recording is a fatal error, also in step 7.

### 7.1 Leaving the program

Quitting writes the settings file and a recording that is being made. Then the text screen of the lump `ENDOOM` appears: 25 rows of 80
characters, each as a character byte (DOS character set) and a color byte (lowest 4 bits text color, the next 3 background, the highest
blinking). It may be left out when the program was started for a check (chapter 14) or has no window.

## 8. Settings

### 8.1 The file

The settings are in the text file `default.cfg` in the user's settings folder, or in the file given with `-config`. It is read at the
start and written when the program ends
normally. A missing file is no error.

Each line has a name, white space, and a value up to the end of the line. Unknown names and lines without a value are ignored. Characters
at the end that can't be
printed are removed. Text stands in double quotes, which are removed. Numbers are decimal, hexadecimal after `0x`, or octal after a
leading 0.

When writing, each setting gets one line: the name, spaces up to column 30 (at least one), the value.

Keys are stored as keyboard numbers (scan codes). Anything outside 0 to 127, and any number not listed, means "no key".

| Number | Key | Number | Key |
|---|---|---|---|
| 1 | Escape | 51, 52, 53 | `,` `.` `/` |
| 2 to 11 | 1 to 9, 0 | 55 | keypad `*` |
| 12, 13 | `-` `=` | 56 | Alt |
| 14, 15 | Backspace, Tab | 57 | space |
| 16 to 25 | q w e r t y u i o p | 58 | Caps Lock |
| 26, 27 | `[` `]` | 59 to 68 | F1 to F10 |
| 28 | Enter | 69, 70 | Pause, Scroll Lock |
| 29 | Ctrl | 71, 72, 73 | Home, up, Page Up |
| 30 to 38 | a s d f g h j k l | 74, 75, 76 | `-`, left, keypad 5 |
| 39, 40, 41 | `;` `'` and the backtick | 77, 78, 79 | right, keypad `+`, End |
| 42, 54 | Shift (written as 54) | 80, 81 | down, Page Down |
| 43 | `\` | 82, 83 | Insert, Delete |
| 44 to 50 | z x c v b n m | 87, 88, 126 | F11, F12, Print Screen |

### 8.2 The settings

Mouse and joystick buttons are numbered from 0. For the mouse 0 is left, 1 right and 2 the middle. −1 means "no button".

| Name | Meaning | Default |
|---|---|---|
| `mouse_sensitivity` | mouse speed (§2.2) | 5 |
| `sfx_volume`, `music_volume` | loudness of sounds and of music, 0 to 15 | 8, 8 |
| `show_messages` | messages on | 1 |
| `key_right`, `key_left`, `key_up`, `key_down` | turn and walk | arrow keys (77, 75, 72, 80) |
| `key_strafeleft`, `key_straferight` | step sideways | `,` and `.` (51, 52) |
| `key_fire` | fire | Ctrl (29) |
| `key_use` | use | space (57) |
| `key_strafe` | strafe while held | Alt (56) |
| `key_speed` | run while held | Shift (54) |
| `use_mouse` | mouse on | 1 |
| `mouseb_fire`, `mouseb_strafe`, `mouseb_forward` | mouse buttons | 0, 1, 2 |
| `use_joystick` | joystick on | 0 |
| `joyb_fire`, `joyb_strafe`, `joyb_use`, `joyb_speed` | joystick buttons | 0, 1, 3, 2 |
| `screenblocks` | size of the view (chapter 09) | 9 |
| `detaillevel` | 0 high, 1 low | 0 |
| `snd_channels` | sounds at the same time | 8 |
| `usegamma` | brightness level, 0 to 4 | 0 |
| `chatmacro0` to `chatmacro9` | ready-made chat messages | see below |

The chat messages 0 to 9 are: "No", "I'm ready to kick butt!", "I'm OK.", "I'm not looking too good!", "Help!", "You suck!", "Next time,
scumbag...", "Come here!", "I'll take care of it.",
"Yes".

**Further controls**, which the DOS version didn't have. They may be kept in a second file (`-extraconfig`):

| Name | Default |
|---|---|
| `mouseb_speed` | 3 |
| `mouseb_strafeleft`, `mouseb_straferight`, `mouseb_turnleft`, `mouseb_turnright`, `mouseb_backward`, `mouseb_use`, `mouseb_prevweapon`, `mouseb_nextweapon` | −1 |
| `joyb_strafeleft`, `joyb_straferight`, `joyb_prevweapon`, `joyb_nextweapon` | −1 |
| `dclick_use` | 1 |
| `key_pause`, `key_spy` (change the view), `key_demo_quit` (end a recording, chapter 12) | Pause, F12, q |
| `key_weapon1` to `key_weapon8` | keys 1 to 8 |
| `key_prevweapon`, `key_nextweapon` | none |

Keys for the menu, automap and chat are in chapter 10. Settings for window, devices and folders are free to choose.

Settings never influence the game directly. They only change which commands the local player gives.

## 9. Cheats

### 9.1 Recognizing them

Every key that goes down during a level, and that the chat didn't take, is compared with the cheats. Each cheat has its own progress:

- If the key is the next letter of the cheat, the progress goes up by one.
- Otherwise the progress goes back to the start. The wrong key is **not** tried again as a first letter. So `iiddqd` doesn't work.
- `idclev` and `idmus` then take two more keys, whatever they are.
- After the last key the cheat happens, and its progress starts again.

Keys count without Shift. Progress survives the end of a level.

### 9.2 Where they work

Cheats never work in a network game. All except `idclev` also don't work on nightmare skill. Where a cheat doesn't work, its progress
stands still.

A cheat acts at once, between two tics, and isn't part of any command. So a recording made with cheats gets out of step, and cheats typed
during the playback with `-playdemo` change its course.

### 9.3 Order

A key is offered to the cheats in this order. In a group marked "first only", the cheats after the one that happens don't get this key and
keep their progress.

1. First only: `iddqd`, `idfa`, `idkfa`, `idmus`, walking through walls.
2. All six: `idbeholdv`, `idbeholds`, `idbeholdi`, `idbeholdr`, `idbeholda`, `idbeholdl`.
3. First only: `idbehold`, `idchoppers`, `idmypos`.
4. `idclev`.

### 9.4 What they do

All of them act on the local player and show a message.

| Cheat | Effect | Message |
|---|---|---|
| `iddqd` | switches "cannot be hurt" on or off. Switching it on sets the health of the player and the body to 100 | "Degreelessness Mode On" or "Degreelessness Mode Off" |
| `idfa` | armor 200 of class 2, all nine weapons, every ammo at the player's maximum | "Ammo (no keys) Added" |
| `idkfa` | the same and all six keys | "Very Happy Ammo Added" |
| `idspispopd` in Doom 1, `idclip` in Doom II | switches walking through walls on or off | "No Clipping Mode ON" or "No Clipping Mode OFF" |
| `idbeholdv`, `s`, `i`, `r`, `a`, `l` | in this order: invulnerability, berserk, partial invisibility, radiation suit, computer map, light visor. If the player doesn't have the power, it is given as by its item (chapter 07). If the player has it, berserk becomes 0, and any other becomes 1. It then ends on the next tic, except the computer map, which stays on | "Power-up Toggled" |
| `idbehold` | nothing, only the message | "inVuln, Str, Inviso, Rad, Allmap, or Lite-amp" |
| `idchoppers` | gives the chainsaw. Invulnerability becomes 1, so it lasts a single tic, also if more was left | "... doesn't suck - GM" |
| `idmypos` | nothing, only the message | "ang=0x*a*;x,y=(0x*x*,0x*y*)" with angle, x and y of the body in lower-case hexadecimal |
| `idmus` + 2 keys | changes the music (§9.5) | "Music Change", or "impossible selection" in capital letters |
| `idclev` + 2 keys | starts a new game (§9.6) | "Changing Level..." |

`idfa` and `idkfa` also give weapons that the edition doesn't have.

A patch can change the key sequences (chapter 15).

### 9.5 Music

The value of a key is its character code minus that of "0". *a* is the first key, *b* the second.

- **Doom II, and Doom 1 before Ultimate Doom:** number *n* = 10 × *a* + *b*. If *n* is above 35, the selection is impossible. Otherwise
  the piece is the one *n* − 1 places after `runnin` in `music.json`.
- **From Ultimate Doom on, in Doom 1:** number *n* = 9 × (*a* − 1) + (*b* − 1). If *n* is above 31, the selection is impossible. Otherwise
  the piece is the one *n* places after `e1m1`.

There is no check for numbers that are too small. They count backward in the list. A place before the first piece, or music that the game
file lacks, is a fatal error.
The new music repeats. If it is already playing, it just goes on.

### 9.6 Changing the level

In Doom 1 the first key is the episode and the second the map. The cheat does nothing, without a message, unless the episode is 1 to 4 (4
only from Ultimate Doom on) and the map is 1 to 9. In Doom II both keys are the map number, which
must be 1 to 40.

A new game with the current skill becomes the pending change, as in §4.3. The player starts with nothing, and options such as `-fast` end.
A map that the game file doesn't have is a fatal error.

## 10. Multiplayer

### 10.1 What is different in a network game

| Rule | Network game | Otherwise |
|---|---|---|
| a dead player comes back | at a start, the level goes on (§5.1) | the level starts again |
| open menu | the level goes on | the level stands still, except while a recording is played (§3.1) |
| cheats | off | on |
| things that the map marks as multiplayer only | are created | are left out |
| weapons lying in the map | stay after being picked up, except in deathmatch mode 2 (chapter 07) | disappear |
| intermission | table of all players | one player's numbers |

A recording counts as a network game if its header has player 1 (the second player) in the game, or with the option `-solo-net` (chapter
12). Then all of this applies to it.

### 10.2 Computers in step

Every computer runs the whole game. Only commands are exchanged. A tic runs only when the commands of all players in the game for this tic
are there, and every computer
uses the same ones. All start with the same skill, episode, map, deathmatch mode, time limit, the options for monsters, the same commands
per tic and the same game files. Each has its own local
player; the players are numbered from 0 without gaps.

A computer makes its commands ahead, but never more than 9 wait for their tic. If commands of others are missing for 5 time steps or
longer, the menu
still reacts and the picture is drawn, but no tic runs.

How the computers exchange commands is free, as long as these rules hold. §10.6 describes the format of the original.

### 10.3 One command for several tics

With `-dup` *n*, each command is used for *n* tics in a row. From the second of them on, its chat letter is 0, and if it has the bit 128,
its buttons are 0. So a pause or
save happens once.

### 10.4 Check value

In a network game, except during playback, after a player's command was taken, and only in the first tic of each command:

1. If the game clock is above 128, the check value in the command must be the one stored here for this player. Otherwise the program ends
   with "consistency failure (*x* should be *y*)",
   first the command's value, then the stored one.
2. A new value is stored: the lowest 8 bits of the body's x, or the position in the **display** random sequence if the player has no body.

128 values per player are kept, one for each command number with the same remainder by 128. A command carries the value stored in its own
place when it is made. So it is compared with the state one round earlier.

### 10.5 Leaving

When a player leaves, the player is no longer in the game from the next tic on. The body stays in the level. The local player gets the
message "Player *n* left the game", counted from 1. A recording that is
being made ends (chapter 12). Leaving isn't checked while a recording plays.

### 10.6 Packets of the original

Only needed to play with computers that run the original. It differs from §10.2 and §10.4 in some numbers: 12 commands are kept instead of
128, the check value has 16 bits, and at most 5 commands wait.

All numbers are stored lowest byte first. A packet has 8 bytes plus 8 per command, and any other length is dropped.

| Byte | Size | Content |
|---|---|---|
| 0 | 4 | lowest 28 bits: checksum. Added to it: `0x80000000` the sender leaves, `0x40000000` please send again, `0x20000000` setup, `0x10000000` end the game for all |
| 4 | 1 | from which command number on to send again (lowest 8 bits) |
| 5 | 1 | number of the first command in this packet (lowest 8 bits) |
| 6 | 1 | player number. 128 is added for a computer that only watches |
| 7 | 1 | number of commands |
| 8 | 8 each | forward (1 byte), sideways (1), turn (2), check value (2), chat letter (1), buttons (1) |

**Checksum.** The bytes from 4 on are read as 32-bit numbers. The checksum is `0x1234567` plus the sum of each number times its place,
counted from 1, and of this the lowest 28 bits. The Unix version always uses 0. A packet with a wrong checksum is dropped.

**Full numbers.** A received 8-bit number belongs to the full command number near the one that the receiver makes next. Take the
receiver's number with its lowest 8 bits replaced by
the received ones. If the received bits are more than 64 above the receiver's own, subtract 256. If they are more than 64 below, add 256.

**Setup.** Player 0 sends a setup packet without commands to all until every other computer has answered with any packet. The others wait
for it. Escape cancels. Byte 4 holds the skill, plus 16 for `-respawn`, 32 for
`-nomonsters` and 64 times the deathmatch mode. Byte 5 holds 64 times the episode plus the map. Byte 6 holds the version, 109 for version
1.9; a different version is a fatal error. Fast monsters are **not** sent, so every player must give the
option.

**Commands.** Each packet holds all commands from the first one that the receiver may still lack. With `-extratic` the last one sent
before is repeated as a precaution. For a received packet:

- A packet whose last command is already known is dropped.
- If commands between the known ones and the packet are missing, it is dropped, and the following packets to that computer ask for all
  from the first missing one.
- Otherwise the new commands are added.
- A request to send again is obeyed, and then further requests are ignored for the next 10 packets from that computer.

**Pace.** All computers except the one with the lowest player number in the game adapt. If one isn't ahead of that computer, it makes its
next command one step earlier. If it was too far ahead four times in a row, it leaves one step out.

**Leaving.** The leaving packet is sent four times to everybody, with 1/70 second between.

## 11. Checks

Anyone can check these in a running game or by looking at the commands.

- Without input, a command contains only zeros, apart from the check value, and 35 tics run per second.
- Holding the right arrow gives a turn of −320 in the first 5 commands, and −640 from the sixth on, or −1280 with run.
- Run and forward give 50. Sideways gives 24 walking and 40 running. Run, strafe, turn right and step right together give 50.
- Key 3 gives buttons 20. The pause key gives 129 in exactly one command. Saving in slot 3 gives 142, and the file is written at the start
  of the next tic.
- Title loop in Ultimate Doom: the title picture stays for 171 tics, the credits for 201. In Doom II the title picture stays for 386 tics.
- The first draw after the start of a new game is not the first but the second value in `random.json`: 8. Level setup uses up the first
  draws, so check it with a map without things.
- After death in a single-player game the level starts again, but monsters behave differently than the first time, because the random
  sequence goes on.
- With `-fast -skill 3`, demons walk twice as fast as without.
- E1M9 leads to E1M4, E2M9 to E2M6, E3M9 to E3M7, E4M9 to E4M3. The secret exit of MAP15 leads to MAP31, that of MAP31 to MAP32, and MAP32
  leads to MAP16.
- In Doom II the sky of MAP01 is still there on MAP12 if you walked there. After `idclev12` it is the second one.
- `iddqd` works, `iiddqd` doesn't. On nightmare only `idclev` works.
