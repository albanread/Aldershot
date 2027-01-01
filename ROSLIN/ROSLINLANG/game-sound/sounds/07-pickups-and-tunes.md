# Pick-ups and tunes

A sound that tells the player "well done" is usually a small tune. Notes that rise mean success, and notes that fall mean failure. This chapter shows four ways to play them. A fifth, the built-in synths, has [chapters of its own](../synths/01-meeting-them.md).

## Notes as frequencies

!Blightward has a small function that plays a list of frequencies, one after another. An extra life uses this list:

From `apps/blightward/src/sfx.c`:

```c
static const double up[] = {1047, 1319, 1568, 2093};
tune(s, W_TRI, up, 4, 0.07, 0.12, 0.3, 0.09);
```

These are the notes C, E, G and C, a major chord climbing one octave. They start 0.07 seconds apart, and each lasts 0.12 seconds, so they overlap a little. The last lasts 0.3 seconds. The triangle wave keeps them soft.

The end of the game uses the same function with four falling notes, 0.3 seconds apart.

A pick-up can be smaller still. Scouring the land in !Blightward gives two sines, 30 ms apart:

From `apps/blightward/src/sfx.c`:

```c
play(s, (struct note){W_SINE, 1760, 1975, 0.09, 0.06, 0, 0, 1, 1.5});
play(s, (struct note){W_SINE, 2637, 0, 0.07, 0.035, 0, 0.03, 1, 1.5});
```

The first slides up from A to B, and the second is a high E. The whole sound takes 0.1 seconds and is very quiet, because it may play many times in a second.

## Tunes as text

The game pane reads tunes in ABC, where each note is a letter. !Gemsmith uses ABC for its effects as well as for its music. Matching three gems plays this:

From `apps/gemsmith/Gemsmith.lua`:

```lua
local runs = { "G2 B2 d4", "A2 ^c2 e4", "B2 ^d2 f4", "c2 e2 g4",
    "d2 f2 a2 d'2" }
for i = 1, 5 do tune("run" .. i, "Run " .. i, "4/4", "1/32", 120, "C",
    runs[i] .. "|]") end
```

`G2 B2 d4` is G, B and the D above. The unit is a thirty-second note, which lasts 62.5 ms at this speed, and the figure after a letter multiplies it. A chain of matches plays the later tunes in the list, each starting higher than the last, so the player hears the chain growing.

![The pane's own pick-up, and Gemsmith's](../pictures/pickup.png)

The upper picture is effect 3, the pick-up that the pane provides. It is a triangle wave that falls from 1,200 to 500 Hz in ten steps.

A tune can also choose the chip's voice. This is the start of a tune in !Galaxigans:

From `rosgd/ports/gamepane/galaxigans_tunes.h`:

```c
"Q:1/4=132\n"
"K:Cm\n"
"V:1\n"
"[I:chip v=0 wave=pulse pw=500 a=0 d=4 s=6 r=3 vol=12]\n"
"C2 _E2 G2 _E2 | C4\n"
```

`wave` is the shape, `pw` is the pulse width out of 4,096, and `a`, `d`, `s` and `r` are the [envelope](../guide/03-envelopes.md). !Galaxigans has 14 of these short tunes, one for each species. About every half minute, an enemy that dives brings its own tune with it.

Music and effects are on separate chips, so a shot never interrupts the tune.

## An organ

!Lamplighter plays a waltz when night falls on its street. It has its own instrument, an organ with five pipes. Two play the melody and its octave, one the bass and two the chords. The melody is a list of note numbers, with 0 where the last note is held or there is a rest:

From `apps/lamplighter/src/sfx.cpp`:

```cpp
74, 0, 79, 82, 0, 81, 79, 0, 74, 70, 0, 0, 72, 0, 75, 79, 0, 77, 75, 0,
    72, 69, 0, 0,
```

A beat lasts 0.3 seconds and there are three to a bar. The first bar is `74, 0, 79`, which is a D for two beats and a G for one. The tune has 16 bars of 0.9 seconds each, and then it repeats.

![The waltz's first four bars](../pictures/waltz.png)

Time goes from left to right in the picture and pitch from bottom to top, so it can be read like a sheet of music. Each note has several lines, because each pipe has harmonics:

From `apps/lamplighter/src/sfx.cpp`:

```cpp
const float t = (s + 0.34f * two + 0.24f * s * (1 + 2 * c2) + 0.05f
    * white()) * p.level;
```

These are the note itself, 0.34 of its octave, 0.24 of its third harmonic, and a little noise for the air in the pipe.

The other two tables have their own tunes on the same organ, a hornpipe for Lightkeeper and a galop for Signalman.

## BASIC's SOUND

The games written in BBC BASIC use the `SOUND` statement. !Artillery plays this when a match is won:

From `rosgd/ports/games/games/!Artillery/!RunImage,fd1`:

```basic
3640   SOUND 1, -10, 60, 6
3650   SOUND 1, -10, 80, 6
3660   SOUND 1, -10, 100, 12
```

The numbers are the channel, the loudness, the pitch and the length. The loudness goes from -1 to -15, which is the loudest. The pitch has 48 steps to the octave, with 53 for middle C, so these three notes rise by 20 steps each time, which is five semitones. The length is in twentieths of a second. The three notes last 0.3, 0.3 and 0.6 seconds.

Three notes on one channel wait for each other. No other timing is needed.

Every game in this group but !Simon checks whether the player has turned the sound off. !Artillery sends its other sounds through one procedure, which does this:

From `rosgd/ports/games/games/!Artillery/!RunImage,fd1`:

```basic
3700 DEF PROCbeep(ch%, pitch%, len%)
3710 IF snd% THEN SOUND ch%, -10, pitch%, len%
3720 ENDPROC
```

## See also

- [Meeting the six synths](../synths/01-meeting-them.md), for the synths that any program can play
- [BBC BASIC: sound](../../bbcbasic/library/11-sound.md)
- [The game pane: input and sound](../../programming/gamepane/04-input-and-sound.md)
