# Variant: Turn-based (the world waits for your next move)

This variant changes the game. Where it differs from chapters 01–16, **this variant wins**;
everything it does not mention stays as specified there. It always applies (no option). A § without a chapter means a section of this variant.

Nothing moves until you act. Each action, a step or a shot, lets the whole world run for a fixed stretch of time, and then everything
stands still again while you look around and aim. Aiming is free; walking, shooting, using, changing weapons and turning far cost time.

**The game state is affected.** Recordings keep their format (§7).

## 1. Where it works

In every game that isn't a network game. Only player 0's commands decide. In a network game this variant changes nothing.

## 2. Running and waiting tics

Every tic in which the level would run (chapter 01 §3.1: not paused, not stopped by the menu) is either a **running tic** or a **waiting
tic**. It is decided after the commands of the tic are there and the pause and save buttons are obeyed (chapter 01 §3.1 step 6). The
tic runs if one of these is true, otherwise it waits:

- Player 0 isn't alive.
- An action is under way (§3.4).
- Player 0's command starts an action (§3.1).

**A running tic** is the level as in chapter 01 §3.1, with player 0's command as §4 says.

**A waiting tic** only makes the free turn (§3.3). Nothing else of the level happens: no player acts, no object or mover takes its turn,
no animation, scrolling wall, switch timer or returning item works, and the level clock stays. Status bar, automap and messages work as
usual (chapter 01 §3.1 step 7), and the picture is drawn as usual. Sounds that are playing play on. The game clock goes up as always.

## 3. Actions

### 3.1 What starts an action

Player 0's command, as it was delivered, starts an action unless it is a special command (chapter 01 §2.4). The first row that fits
counts:

| Command | Action |
|---|---|
| fire pressed | weapon action |
| change weapon pressed | weapon action |
| forward or sideways not 0 | step |
| use or wait (§3.2) pressed | step |
| the turn would take the body's angle more than 45° away from the anchor (§3.3) | step |
| anything else | none, the tic waits |

The turn takes the angle too far if the body's angle plus turn × 65536, minus the anchor, taken as unsigned, is more than 45° and less
than 315°. A special command never starts an action.

### 3.2 Waiting on purpose

The new button **wait** has the value 64 in the command (chapter 01 §2.4). It is pressed while the key in the new setting `key_wait`
is held, by default `z` (44). It has no effect of its own anywhere, also not in the intermission and the finale. It only starts a step,
so the world runs while you stand still.

### 3.3 Free turn and anchor

In a waiting tic, if player 0 has a body, the turn of the command × 65536 is added to the body's angle. The view follows at once. This
is the only change in a waiting tic.

The **anchor** is an angle. At the end of every running tic, and whenever player 0 gets a body (level start, rebirth, loading), it
becomes the angle of player 0's body. So between two actions you can turn up to 45° to either side for free. Turning farther is a step.

### 3.4 How long an action lasts

The tic in which the command starts the action is its first tic. Only tics in which the level runs count; a pause in the middle of an
action holds it.

- A **step** lasts 8 tics.
- A **weapon action** lasts at least 8 tics. It ends after the first tic, from the 8th on, at whose end player 0's weapon picture is in
  a ready state (a state with the action `weapon ready`, chapter 07 §2.3). It ends after the 105th tic in any case.

An action ends at once when player 0 dies, and every level start ends it. The tic after an action waits unless its own command starts
the next one. So holding a key down acts again and again, and the world runs on.

## 4. The command during an action

In the first tic of an action, player 0 uses the command as delivered.

In every later tic of it, player 0 uses the **repeated command** instead: forward, sideways and buttons of the first tic, and turn 0.
For a weapon action, fire is pressed in the repeated command only in tics 2 to 8, and in later tics only as long as no earlier tic of the
action ended with the weapon picture in a state that is neither a ready state nor a state with the action `raise weapon`.

So one weapon action is one whole shot, with its reload, or one whole change of weapon. Weapons that shoot again while fire is held
(chaingun, plasma rifle, chainsaw, fist) keep shooting during the first 8 tics, then finish and return to ready.

The delivered commands of later tics are still made, sent and recorded as usual. Their pause and save buttons work (chapter 01 §3.4);
everything else in them is ignored. The chainsaw's change of the command (chapter 04 §9.2 step 2) applies to the repeated command as
usual.

## 5. Death

While player 0 isn't alive, every tic runs and uses the command as delivered. The death plays out in real time, and use restarts the
level as usual (chapter 01 §5.1). The first tic of the new level waits unless its command starts an action.

## 6. What a waiting tic doesn't stop

Menus, the automap, chat, cheats, F12, saving and loading work as usual while the world waits. A cheat that changes player 0, such as
all weapons, takes effect at once. The level clock, and so the intermission's time, counts only running tics.

## 7. Recordings, saved games and bad input

- **Recordings** hold every tic's command, waiting or running, in the format of chapter 12, with the wait button in the buttons byte. A
  playback makes the same decisions. A recording made in this variant plays correctly only in this variant.
- **Saved games** are unchanged. After loading, no action is under way, and the first tic waits unless its command starts an action.
- **Network game:** no change (§1).
- `-dup` and `-turbo` work on the delivered commands as usual.
