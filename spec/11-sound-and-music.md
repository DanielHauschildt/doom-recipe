# 11 — Sound and music

When a sound starts, how loud it is and from which side it comes, which sounds give way to others, which music plays, and
how the sound and music lumps are built. Which event plays which sound is in the chapter of that event.

## 0. Influence on the rest of the game

Sound and music never change the game state and make no draws from the game sequence. Monsters hearing a shot is a separate
rule (chapter 06 §1) that doesn't depend on whether a sound can be heard.

Starting a sound can make a **display draw** (§3). The face in the status bar, the intermission and the screen melt use the same display
sequence. So every sound must be decided and counted correctly, or the picture changes. This also holds when sound is switched off
(`-nosound`, `-nosfx`, `-nodraw`): the display draws stay the same.

## 1. Terms and settings

**Sounds** are numbered in `sounds.json`, music in `music.json`. The lump of a sound is `DS` + name, that of a music track `D_` + name;
upper and lower case are the same. A **lower priority number means a more important sound**.

**Where a sound comes from** is one of these:

| Source | Position |
|---|---|
| an object | its current x and y |
| a sector | a fixed point: halfway between the smallest and the largest x of all its line ends, and the same for y (chapter 03) |
| a switch that returns | a point of its own for each running switch timer (chapter 08) |
| nowhere | none. The sound is heard everywhere at full volume: menu, messages, pickups, intermission, finale, the big bosses |

Two sounds have the same source if they come from the same object, sector or switch timer, not if they merely come from the same
position. All sounds from nowhere share one source, "nowhere". A sound of the player's own body and one from nowhere have
different sources, though both are heard alike.

**Local player**: the player who is controlled on this computer. While a recording is played back, it is the one named in it
(chapter 12). The **listener** is always the local player's body, also while another player's view is shown.

**Volume setting**: sound and music each have a menu setting from 0 to 15, 8 at first. The volume used in this chapter is the setting × 8, so
0 to 120, and 64 at first. A volume outside 0 to 127 is a fatal error.

**Channels**: the number of sounds that can play at once is a setting (`snd_channels`), 8 at first. Channels are
numbered from 0. Only the first 16 can be heard. The number of channels has no influence on display draws.

## 2. Volume and direction

### 2.1 Full volume and center

A sound from nowhere or from the listener itself has the volume of the sound setting and direction 128, the center.

### 2.2 Sounds from another source

The distance is the one of chapter 02 §6, between the listener and the source. Height doesn't count.

| Case | Volume |
|---|---|
| distance above 1200 units, and the map number isn't 8 | not audible |
| distance below 200 units | the sound setting *V* |
| any other distance, map number isn't 8 | *V* × *n* ÷ 1000 |
| any other distance, map number is 8 | 15 + (*V* − 15) × *n* ÷ 1000 |

*n* is 1200 units minus the distance, rounded down to whole units **before** multiplying. On map 8 a distance above 1200 units counts as 1200,
so *n* is 0. Both divisions cut off toward zero. A sound with a resulting volume of 0 or less is **not audible**.

With the setting at its first value (*V* = 64) a sound is therefore audible as long as *n* is at least 16.

"Map number 8" means E1M8, E2M8, E3M8, E4M8 **and** MAP08. There, distance never silences a sound; far ones stay at 15. If *V* is below 15,
far sounds are louder than near ones. An original mistake that must be kept.

### 2.3 Direction

Direction is a number from 33 to 224. 128 is the center, less is left, more is right.

1. Take the angle from the listener to the source (chapter 02) minus the listener's own angle, unsigned. If the first angle is **not greater**
   than the second, take 1 off the result (raw, wrapping). An original mistake that must be kept.
2. Direction = 128 − (96 × the sine of that angle, rounded down to a whole number). The sine comes from the table, with the
   angle without its lowest 19 bits as index.

## 3. Starting a sound

A sound number below 1 or above 109 is a fatal error (the last real sound is 108). Otherwise, in this order:

1. If the sound plays another one instead ("plays instead" in `sounds.json`), add its volume change to the volume. If that
   makes less than 1, nothing happens. More than the sound setting counts as the sound setting. Only `chgun` is such a sound, it
   has volume change 0, and no rule of the game plays it.
2. Work out volume and direction (§2). If the source isn't the listener and isn't nowhere, the result of §2.2 replaces the volume of step 1. If it
   has exactly the listener's x and y, the direction is 128.
3. If it isn't audible, **nothing happens**: no display draw, and an older sound from the same source plays on.
4. **One display draw**, except for `itemup` (32) and `tink` (87), which make none. The value only matters for pitch (§3.1).
5. Of the sounds playing from the same source, the one on the lowest channel stops. This also holds for "nowhere": a menu
   click cuts off the message beep before it.
6. Choose a channel: the lowest free one. If none is free, take the **lowest** channel whose sound has a priority number equal to or higher
   than the new one, and stop that sound. It need not be the least important one. If there is none, the new sound is not played.
7. The sound starts on that channel.

The draw of step 4 is made even if step 6 then drops the sound. Step 5 also happens in that case.

So one source never has two sounds at a time. Sounds of different sources stop each other only through step 6.

### 3.1 Pitch

By default all sounds play at their recorded pitch. A setting (`snd_pitchshift`, off at first) can switch on variation:

- Pitch starts at 128, or at the pitch listed for a sound that plays another one instead.
- For the saw sounds (`sawup`, `sawidl`, `sawful`, `sawhit`, numbers 10 to 13) add 8 and subtract the draw's remainder by 16.
- For the others add 16 and subtract the draw's remainder by 32. For `itemup` and `tink` change nothing.
- Keep the result within 0 to 255. The sound then lasts (2 − pitch ÷ 128) times as long and sounds accordingly higher or lower.

The display draw is the same with the setting on or off.

## 4. While sounds play

Once per displayed picture, after the tics before it and before drawing, go through all channels from 0 up:

- A sound that has reached its end frees its channel.
- A sound from nowhere or from the listener stays as it is, also if the volume setting has changed.
- For any other sound, work out volume and direction again (§2) with the current positions. If it is no longer audible, it stops for good.
  Otherwise it continues with the new values. Here a source at exactly the listener's x and y does **not** count as centered.

This makes no draws. It doesn't happen while a screen melt is running.

Sounds also stop in these cases:

- When an object is removed from the level, its sound stops. So a missile's sounds end at the latest when its last state is over.
- When a level is loaded, also from a saved game or for a recording, all sounds stop.

Pausing the game pauses only the music. Sounds play to their end.

## 5. Music

### 5.1 Changing the music

- If the wanted track is the one already playing, nothing happens. It doesn't start anew, and it keeps looping or not looping as before.
- Otherwise the old track ends and the new one starts at its beginning. A new track is never paused.
- A track number below 1 or above 67, or a missing lump, is a fatal error.
- A track that doesn't loop plays once, then there is silence.
- Where the music `intro` is wanted, `introa` is played if the game file has it and the music is played by the FM synthesis of §8.

Pausing the game (chapter 01) halts the music, and ending the pause continues it at the same place. Starting a new game, loading a
saved game or starting a recording ends a pause.

### 5.2 Which music when

The tables give the names as in `music.json`, without the `D_` with which every music lump begins.

| Moment | Lump | Loops |
|---|---|---|
| title picture, Doom | `intro` | no |
| title picture, Doom II (both times in the cycle) | `dm2ttl` | no |
| level | tables below | yes |
| intermission, from its first tic, Doom | `inter` | yes |
| intermission, from its first tic, Doom II | `dm2int` | yes |
| story text, Doom | `victor` | yes |
| picture after the text of episode 3 | `bunny` | no |
| story text, Doom II | `read_m` | yes |
| cast of characters, Doom II | `evil` | yes |
| music cheat | chapter 10 | yes |

The other pictures of the title cycle (credits, help) start no music. What was playing goes on, for example the level music of the
recording before.

**Doom, episodes 1 to 3:** named like the level, so `e1m1` for E1M1. **Episode 4** uses older tracks:

| Level | Lump | | Level | Lump | | Level | Lump |
|---|---|---|---|---|---|---|---|
| E4M1 | `e3m4` | | E4M4 | `e1m5` | | E4M7 | `e2m6` |
| E4M2 | `e3m2` | | E4M5 | `e2m7` | | E4M8 | `e2m5` |
| E4M3 | `e3m3` | | E4M6 | `e2m4` | | E4M9 | `e1m9` |

**Doom II:**

| MAP | Lump | MAP | Lump | MAP | Lump | MAP | Lump |
|---|---|---|---|---|---|---|---|
| 01 | runnin | 09 | in_cit | 17 | stlks3 | 25 | adrian |
| 02 | stalks | 10 | dead | 18 | romero | 26 | messg2 |
| 03 | countd | 11 | stlks2 | 19 | shawn2 | 27 | romer2 |
| 04 | betwee | 12 | theda2 | 20 | messag | 28 | tense |
| 05 | doom | 13 | doom2 | 21 | count2 | 29 | shawn3 |
| 06 | the_da | 14 | ddtbl2 | 22 | ddtbl3 | 30 | openin |
| 07 | shawn | 15 | runni2 | 23 | ampie | 31 | evil |
| 08 | ddtblu | 16 | dead2 | 24 | theda3 | 32 | ultima |

The numbering simply goes on in `music.json`: a MAP33 plays `read_m`, MAP34 `dm2ttl`, MAP35 `dm2int`. From MAP36 on it is a fatal error.

## 6. Sound lumps and output

### 6.1 Format of a sound lump (`DS…`)

All numbers have their lowest byte first.

| Offset | Size | Content |
|---|---|---|
| 0 | 2 | format, always 3 |
| 2 | 2 | samples per second, almost always 11025, sometimes 22050 |
| 4 | 4 | number *c* of sample bytes that follow |
| 8 | *c* | samples, one unsigned byte each, mono. 128 is silence |

The first 16 and the last 16 of the *c* bytes are not played.

The lump is invalid if it is shorter than 8 bytes, if the format isn't 3, if *c* is larger than the lump length minus 8, or if *c* is 48 or less. An
invalid sound is silent. Everything in §3 happens as usual, and the next update of §4 frees its channel.

A sound that plays another one instead uses the other one's lump. A lump missing from the game files is a fatal error when the sound is first
started, unless sound is switched off. Lumps `DP…` are for the PC speaker and are not used.

### 6.2 Loudness left and right

With volume *v* (0 to 127) and direction *d* (0 to 254):

- left = (254 − *d*) × *v* ÷ 127
- right = *d* × *v* ÷ 127

Both cut off toward zero. Each side plays the samples at this number ÷ 255 of full scale. At full volume in the center, each side is at about half. All
channels are added, and sums beyond the output range are cut off at its limits.

Output rate (44100 per second at first), resampling and smoothing are free: they can't be compared exactly and don't influence anything else.

## 7. Music lumps (`D_…`)

A lump that starts with the four letters `MThd` and is shorter than 98304 bytes is an ordinary MIDI file and is played as such. Everything else is in the MUS format:

### 7.1 MUS header

All numbers have 2 bytes, lowest first.

| Offset | Content |
|---|---|
| 0 | 4 bytes: `MUS` and the byte `0x1A`. Not checked |
| 4 | length of the score in bytes. Not used |
| 6 | offset of the score from the start of the lump |
| 8 | number of primary channels. Not used |
| 10 | number of secondary channels. Not used |
| 12 | number *k* of instruments |
| 14 | 0 |
| 16 | *k* instrument numbers: 0 to 127 melodic, 135 to 181 percussion (note + 100). Only a hint for loading ahead |

### 7.2 Score

The score is a list of events. The first byte of an event holds: in bit 7 whether a waiting time follows the event, in bits 4 to 6 its type, in bits 0 to
3 its channel. Channel 15 is percussion.

| Type | Event | Bytes that follow | Meaning |
|---|---|---|---|
| 0 | release note | 1: note in bits 0 to 6 | the note ends |
| 1 | play note | 1: note in bits 0 to 6; if bit 7 is set, 1 more with the note volume in bits 0 to 6 | the note starts. Without a volume byte it has the last note volume of this channel |
| 2 | bend | 1: 0 to 255 | 128 is no bend; the full range is ±2 semitones |
| 3 | system | 1: 10 to 14 | 10 all sounds off, 11 all notes off, 12 mono, 13 poly, 14 reset controllers |
| 4 | controller | 2: number 0 to 9, then value | 0 instrument, 1 bank, 2 modulation, 3 volume, 4 pan, 5 expression, 6 reverb, 7 chorus, 8 sustain pedal, 9 soft pedal |
| 6 | end of score | none | the track ends, or starts again if it loops |

The **waiting time** is a number in 7-bit parts, highest first: each byte adds its bits 0 to 6, and bit 7 says that another byte follows. Its unit is 1/140 second. Events
without waiting time happen together with the next event.

A lump with any other type (also 5, "end of measure"), a system or controller number outside the ranges above, or an end before the
"end of score" event is invalid as a whole. No music plays.

The last note volume is 127 for each channel when the program starts. It is not reset when a track starts or repeats, but carries over from the
track before.

### 7.3 As MIDI

| MUS | MIDI |
|---|---|
| channel 15 | channel 9 (counted from 0) |
| other channels | 0, 1, 2 … without 9, in the order in which the channels first appear in the score. At its first appearance a channel gets "all notes off" (controller 123) |
| release note | note off, velocity 0 |
| play note | note on, velocity = note volume |
| bend *b* | pitch wheel *b* × 64 |
| system 10, 11, 12, 13, 14 | controllers 120, 123, 126, 127, 121 with value 0 |
| controller 0 | program change, value in its lowest 7 bits |
| controllers 1 to 9 | controllers 0, 1, 7, 10, 11, 91, 93, 64, 67. A value above 127 becomes 127 |
| waiting time | 70 units per beat at 120 beats per minute |

The last note volume is kept for the MIDI channel, not the MUS channel.

The **music volume** limits or scales the volume of every channel. Volume 0 is silence. A pause halts the clock and silences the notes.

## 8. FM synthesis with the GENMIDI lump

The original's usual music comes from the FM chip of a sound card (OPL2), with the instruments of the lump `GENMIDI`. Any General MIDI
synthesizer is an acceptable substitute, it just sounds different. For the authentic sound, use an emulation of the chip and these rules.

### 8.1 Format of `GENMIDI`

| Offset | Size | Content |
|---|---|---|
| 0 | 8 | signature. Not checked |
| 8 | 175 × 36 | instruments: 128 melodic, then 47 for the percussion notes 35 to 81 |
| 6308 | 175 × 32 | names of the instruments, filled up with zeros |

One instrument:

| Offset | Size | Content |
|---|---|---|
| 0 | 2 | properties: 1 = fixed note, 4 = uses both voices; added up |
| 2 | 1 | fine tuning of the second voice, 128 = none |
| 3 | 1 | the fixed note |
| 4 | 16 | first voice |
| 20 | 16 | second voice |

One voice:

| Offset | Size | Content |
|---|---|---|
| 0 | 6 | modulator: tremolo and multiplier (chip register `0x20`), attack and decay (`0x60`), sustain and release (`0x80`), waveform (`0xE0`), key scaling (upper 2 bits of `0x40`), level (lower 6 bits of `0x40`) |
| 6 | 1 | feedback and connection (`0xC0`) |
| 7 | 6 | carrier: the same six values |
| 13 | 1 | unused |
| 14 | 2 | signed: semitones added to the note |

### 8.2 Playing notes

The chip has 9 voices. Channels are compared by their MUS number, where percussion is 15 and, for MIDI files, channel 9 counts as 15 and 15 as 9.

**Start of a track and of each repetition** (which comes 5 ms after the end): every channel has instrument 0, volume 100 and no bend.

**A note starts:**

1. Volume 0 means: the note ends. On the percussion channel, notes below 35 or above 81 are ignored.
2. If no voice is free, one gives way: go through the voices in use, the longest used first, and keep the last one that is a second voice or whose channel
   number is at least as high as that of the one kept so far. The one kept at the end stops.
3. Take the voice that has been free the longest, for the instrument's first voice.
4. If the instrument uses both voices and another voice is free, take that one for the second. No voice has to give way for it.

A percussion instrument is chosen by its note and plays note 60. An instrument with a fixed note plays that one. Changing a channel's instrument affects
only later notes. On a bend all sounding notes of the channel follow, and they then count as the most recently used.

**Pitch.** Add the voice's semitones, unless the note is fixed. Below 0 add 12, above 95 subtract 12, until it is within 0 to 95. The
pitch index is 64 + 32 × note + (bend ÷ 2, rounded down, − 64). For the second voice add fine tuning ÷ 2 (rounded down) − 64. An index below 0 becomes 0.
For an index below 284 the octave is 0. Otherwise the octave is (index − 284) ÷ 384, at most 7, and the remainder plus 284 replaces the index. The chip's
frequency number is 306.8 × 2^(index ÷ 384), to the nearest whole number; the original's own table differs from that by at most 1. Only index 667 stands
out with 876.

**Loudness.** The channel's volume is the last volume controller, but at most the current music volume and at most the music volume at the
start of the track or repetition. When the player changes the music volume, the limit of the start no longer applies until the next volume controller; the percussion
channel then takes the music volume itself. With *M* from the table below, the carrier's level is

63 − (*M*(note volume) × 2 × (*M*(channel volume) + 1) ÷ 512, rounded down).

If the connection bit (1) of the voice is set and the modulator's level isn't 63, the modulator gets the larger number of its own level and the carrier's.
Key scaling bits are kept. Values of *M* for 0 to 127, row by row:

| | +0 | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 | +10 | +11 | +12 | +13 | +14 | +15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **0** | 0 | 1 | 3 | 5 | 6 | 8 | 10 | 11 | 13 | 14 | 16 | 17 | 19 | 20 | 22 | 23 |
| **16** | 25 | 26 | 27 | 29 | 30 | 32 | 33 | 34 | 36 | 37 | 39 | 41 | 43 | 45 | 47 | 49 |
| **32** | 50 | 52 | 54 | 55 | 57 | 59 | 60 | 61 | 63 | 64 | 66 | 67 | 68 | 69 | 71 | 72 |
| **48** | 73 | 74 | 75 | 76 | 77 | 79 | 80 | 81 | 82 | 83 | 84 | 84 | 85 | 86 | 87 | 88 |
| **64** | 89 | 90 | 91 | 92 | 92 | 93 | 94 | 95 | 96 | 96 | 97 | 98 | 99 | 99 | 100 | 101 |
| **80** | 101 | 102 | 103 | 103 | 104 | 105 | 105 | 106 | 107 | 107 | 108 | 109 | 109 | 110 | 110 | 111 |
| **96** | 112 | 112 | 113 | 113 | 114 | 114 | 115 | 115 | 116 | 117 | 117 | 118 | 118 | 119 | 119 | 120 |
| **112** | 120 | 121 | 121 | 122 | 122 | 123 | 123 | 123 | 124 | 124 | 125 | 125 | 126 | 126 | 127 | 127 |

Of the other controllers only "all notes off" has an effect. Pan has none, as the chip is mono. A pause silences the melodic voices, while percussion fades out.

## 9. Verification

- With sound setting 8, outside map 8: a source 1184 units east of the listener is audible with volume 1 and makes a display draw. At 1185 units it isn't and makes
  none.
- At 600 units the volume is 38. Looking exactly at the source gives direction 129. With the source exactly to the left it is 33 or more,
  with the source exactly to the right up to 224.
- On E1M8 a sound 3000 units away has volume 15. On E1M7 it can't be heard.
- Two quick pistol shots: the second stops the first. A pickup sound during a shot doesn't stop it.
- With all channels busy with sounds of equal priority, a new one of the same priority replaces that on channel 0. One with a higher number isn't
  played, but still makes its display draw.
- Run the same recording with and without sound: status bar face and intermission are the same.
- Load every map and compare the music with §5.2.
