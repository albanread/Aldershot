# A band of six

The program [band.bas](../examples/band.bas) plays eight bars with all six synths together. It is about a hundred lines long, and this chapter goes through its main ideas. The last part shows how our own games do the same.

## Who plays what

| Synth | Part in the band |
|---|---|
| LOFI | The kick drum |
| NOISE | The snare drum and the hi-hat |
| TRIO | The bass, FAT BASS |
| ANALOG | Long soft chords, SOFT PAD |
| WHEEL | Short organ chords between the beats, JAZZ PERC |
| PHASE | The melody, BELL |

Each synth has a different place among the low and the high frequencies. The kick and the bass are at the bottom, the chords in the middle, and the bell and the hi-hat at the top. Six sounds in the same place would be a muddle.

## Keeping time

A bar is divided into sixteen steps of 12 hundredths of a second:

From `ROSLINLANG/game-sound/examples/band.bas`:

```basic
step%=12:REM centiseconds in a semiquaver
next%=TIME+20
FOR bar%=0 TO 7
  READ root%,third%,melody$
  FOR s%=0 TO 15
    REPEAT WAIT:UNTIL TIME>=next%
    next%+=step%
```

The program does not wait for 12 hundredths after each step. It adds 12 to `next%`, and waits until the clock reaches it. If one step is late, the next is still on time. A program that waited for a fixed time after each step would fall further and further behind.

## A drum pattern is a string

From `ROSLINLANG/game-sound/examples/band.bas`:

```basic
kick$ ="x.....x.x......."
snare$="....x.......x..x"
hat$  ="x.xxx.x.x.xxx.x."
IF MID$(kick$,s%,1)="x" SYS "Synth_Note",0,55,127,14,lofi%+3
```

Each character is a step, `x` is a stroke and `.` is a rest. The snare is on the second and fourth beats, as in most popular music. Edit the strings, and you have another rhythm.

## Three drums from two synths

The kick is the falling tone from [An explosion](../sounds/02-an-explosion.md). LOFI's SWP makes a triangle wave slide down, and the envelope makes it short:

From `ROSLINLANG/game-sound/examples/band.bas`:

```basic
SYS "Synth_FEPreset",lofi%,1
PROCset(lofi%,0,2):REM CHIP=8BIT
PROCset(lofi%,4,12):REM SWP
PROCset(lofi%,9,38):REM DEC
PROCset(lofi%,10,0):REM SUS
```

The snare and the hi-hat are both short noises, but the snare is lower. They have to come from one synth with one set of settings. TRK solves this, because it makes the filter follow the note:

From `ROSLINLANG/game-sound/examples/band.bas`:

```basic
SYS "Synth_FEPreset",noise%,0
PROCset(noise%,1,0):REM COLR
PROCset(noise%,2,92):REM FREQ
PROCset(noise%,3,66):REM RES
PROCset(noise%,4,127):REM TRK
```

The snare is note 60, and the hi-hat is note 90. The filter is thirty semitones higher for the hi-hat, and leaves only a hiss.

![The kick, the snare and the hi-hat of band.bas](../pictures/synths_drums.png)

## The chords

Each bar's line of DATA has a bass note, the size of the chord's third, and the melody:

From `ROSLINLANG/game-sound/examples/band.bas`:

```basic
DATA 38,3,"d..f..a...g.f..."
DATA 34,4,"d...f...d......."
```

Note 38 is a D. A third of 3 semitones makes the chord minor, and 4 makes it major. So these bars are D minor and B flat major. The bass, the chords and the organ all calculate their notes from the first two numbers. If you change one number, all three follow.

## Making room

Six loud synths together are far too loud. The service has a soft limit, so the result does not crackle, but the drums are squashed and the music sounds flat. In our first version of this program, the sound was at the limit in every bar.

There are two controls. The velocity sets how loud each instrument is beside the others. The chords have a velocity of 4 and the bass has 60. The second control is the volume of all the music:

From `ROSLINLANG/game-sound/examples/band.bas`:

```basic
SYS "Synth_Volume",110 TO volume%
```

256 is full. The user may have chosen the volume, so the program keeps the old value in `volume%` and restores it when it ends, or when Escape is pressed. [Mixing](../making/01-mixing.md) has more on limits and levels.

## The band in our games

!Galaxigans3D, !Hivebane3D, !Reefhawk3D, !Tidewind and !Tidewind3D play their music on these six engines. A game needs more than one sound from a synth, so the games do not use the music service. They have a small band compiled into them, with sixteen instruments. Each instrument is one of the engines with its own settings.

Their tunes are strings too. This is the bass from the music for the first waves of !Galaxigans3D:

From `apps/galaxigans3d/src/music.h`:

```cpp
"P:bass [ANALOG:ACID] level=40 echo=6 duck=35 gate=70 RES=78"
" CUT=44\nB:1.1...1.5.1...8.|1.1...1.5.7.8...\n"
```

`P:` names an instrument, its engine and its preset, and then come the settings that differ from the preset. `RES` and `CUT` are the names from the tables in this book. `B:` is a line of sixteen steps to a bar, as in `band.bas`. The digits are steps of the chord, so 1 is its lowest note, 5 is the fifth and 8 is the octave. The game's drums are written the same way:

From `apps/gamekit/band/kit.h`:

```cpp
#define KICK "P:kick [ANALOG:SUB BASS] note=33 beat level=92" \
    " CUT=110 DRV=30 ATK=0 DEC=72 SUS=0 REL=34 DROP=34 FALL=70"
```

This kick is a sine wave that starts 34 semitones too high and falls to its note in 70 milliseconds. `DROP` and `FALL` belong to the band and not to the engine. `beat` marks the drum that the other instruments give way to. `duck=35` in the bass makes it quieter by about a third at each stroke, so that the kick is heard.

The tunes for each game are in its `src/music.h`, and `docs/GAME-MUSIC.md` describes the notation.

## Things to try

- Change `step%` to 14 for a slower tune, or to 10 for a faster one.
- Give the melody to another synth. In `PROCsounds`, choose a preset for LOFI and use it in place of `phase%`. The kick will then need a new home.
- Write eight new bars. Only the DATA lines need to change.

## See also

- [Pick-ups and tunes](../sounds/07-pickups-and-tunes.md)
- [Mixing](../making/01-mixing.md)
