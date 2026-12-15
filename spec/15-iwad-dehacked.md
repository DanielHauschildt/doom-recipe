# 15 — Patches inside game files

A game file can contain a patch: a text in the lump `DEHACKED` that changes the data files and texts of this description. The Freedoom files have one, and
their recordings were made with it. Without it they get out of step.

## 1. When a patch is used

At startup, after the game file is loaded and the version is chosen (chapter 16), but before anything else uses the data files:

- The patch is applied if the game file contains a lump named `FREEDOOM`. Other game files are not patched, even if they have a `DEHACKED` lump.
  For Hacx, Chex Quest and version 1.2 see chapter 16.
- `-nodeh` on the command line turns this off.
- `-nocheats` ignores the cheat codes of the patch.

Patches in added files and separate patch files are not part of this description.

An error ends the reading of the patch but not the game. Everything changed up to there stays. The only errors are a wrong first line and
the case at the end of §3.

## 2. Structure

The patch is made of lines. A line ends with a line feed; a carriage return just before it is ignored, and so are bytes of value 0.

The first line must be exactly one of the first two lines of this sample. Below them is an example of every kind of block that is used.

```text
Patch File for DeHackEd v3.0
Patch File for DeHackEd v2.3

# a comment
Frame 47
Duration = 4

#   *allow-extended-strings*

[STRINGS]
GOTARMOR = Put on a force field vest.
NIGHTMARE = The game is not designed to be\n\
            beatable at this skill level.

Cheat 0
No Clipping 1 = idclip
```

For every later line, white space at its start is skipped first. Then:

| Line | Effect |
|---|---|
| starts with `#` | a comment. It doesn't end a block. If it contains `*allow-extended-strings*`, text blocks are allowed from here on |
| empty | ends the current block |
| any other, inside a block | belongs to the block |
| any other, outside a block | starts a block if its first word is one of those below, in upper or lower case. Otherwise the line is ignored |

| First word | Block |
|---|---|
| `Frame` | a state, §3 |
| the word in square brackets in the sample | texts, §4. Ignored like an unknown word while text blocks aren't allowed |
| `Cheat` | cheat codes, §5 |
| `Thing`, `Weapon`, `Ammo`, `Misc`, `Sound`, `Text`, `Pointer` | exist, but are not described here because the Freedoom files don't use them. Skip them up to the next empty line. The start values and the infighting that chapters 04 and 05 mention belong to `Misc` |

A block ends **only** at an empty line. Another heading directly below a block is taken for one of its lines. Unknown words don't start a block, so the line after one is
looked at as a possible heading again. This is how the lines with `Doom version` and `Patch format` are passed over.

**Par times are not changed.** The Freedoom files have a block `[PARS]` with the par times of their levels. It is unknown here, so its lines are ignored and the
built-in par times stay.

**Lines in a block** have the form *name* = *value*, split at the first equals sign. White space around both is removed. Lines without an equals
sign are ignored.

## 3. States

The heading is `Frame` and the number of a state in `states.json`. If the number is missing or isn't 0 to 966, or if `Frame` isn't written
with exactly these upper and lower case letters, the lines of the block have no effect.

The value is a whole number: an optional sign and digits. Reading stops at the first other character; without digits it is 0. The name may be in
upper or lower case.

| Name | Changes |
|---|---|
| `Sprite number` | the sprite, by its number in `sprites.json` |
| `Sprite subnumber` | the picture and full brightness together: 32768 for full brightness plus the number of the picture (0 = A) |
| `Duration` | the duration |
| `Next frame` | the state that follows, by its number |
| `Unknown 1` | the x offset (chapter 07 §1.1) |
| `Unknown 2` | the y offset |

Other names are ignored. Actions can't be changed this way.

**State 966**, the last one, is special, an original mistake that must be kept. Its values change the fist in `weapons.json` instead: `Duration` its ammo number, `Codep frame` its
raise state, `Next frame` its lower state, `Unknown 1` its ready state, `Unknown 2` its fire state. Any other name there is an error.

## 4. Texts

The name is one of the patch names in `../data/texts.json`, in exactly the same upper and lower case. From then on the game shows the value instead of the
English text, and instead of any other text with the same wording. If a name occurs twice, the last one counts.

Unknown names are ignored. The Freedoom files contain many, for example `DOSY`, `QUITMSG1` and `PD_BLUEC`, meant for other programs.

**Place markers.** The questions `ask quicksave` and `ask quickload` contain one `%s`. If the value for one of them has a second `%s` or a marker of another kind, such as
`%d`, the English text stays. Without any `%s` the value is shown without the name of the saved game. In the other texts of menus, messages, map and finale `%` is an ordinary character.

The names `EMPTYSTRING` and `HUSTR_CHATMACRO0` to `HUSTR_CHATMACRO9` have no effect: the text `empty slot` and the ready-made chat messages (chapter 01) stay as they
are. The text `startup CD-ROM` doesn't change either, although it has a patch name.

These names aren't in `texts.json`. They change the pictures behind the finale (chapter 10). The value is a lump name, a flat or, for the cast, a picture.

| Name | Background of |
|---|---|
| `BGFLATE1`, `BGFLATE2`, `BGFLATE3`, `BGFLATE4` | the text after episode 1, 2, 3, 4 |
| `BGFLAT06`, `BGFLAT11`, `BGFLAT20`, `BGFLAT30` | the text after MAP06, MAP11, MAP20, MAP30 |
| `BGFLAT15`, `BGFLAT31` | the text before MAP31, before MAP32 |
| `BGCASTCALL` | the cast |

The backslash has a special meaning inside a text block:

- A backslash and `n` give a line break in the text.
- A backslash at the very end of a line joins the next line to this one. White space at the start of that next line is dropped. White space before the backslash stays.
- Before any other character the backslash itself is dropped and the character stays.

This is done before the line is looked at by the rules of §2, so a joined line is never a comment or an empty line. Because white space at both ends of the value is removed, line breaks there
disappear too.

## 5. Cheat codes

The number after `Cheat` has no meaning. The value becomes the new key sequence of the cheat (chapter 01). Names may be in upper or lower case, and unknown ones are ignored.

| Name | Original code | | Name | Original code |
|---|---|---|---|---|
| `Change music` | idmus | | `Berserk` | idbeholds |
| `Chainsaw` | idchoppers | | `Invisibility` | idbeholdi |
| `God mode` | iddqd | | `Radiation Suit` | idbeholdr |
| `Ammo & Keys` | idkfa | | `Auto-map` | idbeholda |
| `Ammo` | idfa | | `Lite-Amp Goggles` | idbeholdl |
| `No Clipping 1` | idspispopd | | `BEHOLD menu` | idbehold |
| `No Clipping 2` | idclip | | `Level Warp` | idclev |
| `Invincibility` | idbeholdv | | `Player Position` | idmypos |
| | | | `Map cheat` | iddt |

A new code is cut to the length of the original code. It also ends before a byte of value 255. If a code that is followed by two digits (`Change music`, `Level Warp`) becomes shorter than the
original, that cheat never works. An empty code for any other cheat makes it work at every key. `No Clipping 1` is used in Doom, `No Clipping 2` in Doom II.

## 6. What the Freedoom 0.13 files change

Both `freedoom1.wad` and `freedoom2.wad`:

| Change | Effect |
|---|---|
| state 47: duration 4 instead of 5; state 48: duration 3 instead of 4 | the flash of the super shotgun is shorter. This changes the game state |
| states 185, 419, 685, 687, 689: picture 32773 | picture F at full brightness while the zombieman, chaingunner and cyberdemon fire. The state check (chapter 14) shows the changed picture |
| texts | messages, level names, finale and others |
| par times | none, see §2 |

Only `freedoom1.wad` changes cheats: `No Clipping 1` becomes idclip. The value for `No Clipping 2`, idspispopd, is cut to idspis, but that cheat isn't used in Doom.

## 7. Verification

- With either Freedoom file, states 47 and 48 last 4 and 3 tics, and state 185 shows picture F at full brightness. With `-nodeh` they are as in `states.json`.
- Picking up a green armor shows the text of the sample in §2.
- In `freedoom1.wad`, typing idclip turns walking through walls on.
