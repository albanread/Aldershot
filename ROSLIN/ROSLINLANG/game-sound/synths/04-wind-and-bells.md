# Wind and bells

This chapter has two short programs. The first changes a synth's setting while a note sounds. The second writes tunes to files, and shows why one bell is in tune and another is not.

## Twenty seconds of wind

[Wind and water](../sounds/05-wind-and-water.md) makes wind from noise, a filter and two slow sine waves. NOISE already has the noise and the filter, so the program needs only the slow waves. It is [wind.bas](../examples/wind.bas).

From `ROSLINLANG/game-sound/examples/wind.bas`:

```basic
noise%=4:freq%=2:res%=3
SYS "Synth_FEPreset",noise%,0
SYS "Synth_FEParam",noise%,res%,85

REM a length of 0 holds the note until it is ended
SYS "Synth_Note",0,60,100,0,noise%+3
```

Preset 0 is WIND. RES is a little lower than in the preset, because a narrower filter whistles more. The note is held, and the program then changes the filter fifty times a second:

From `ROSLINLANG/game-sound/examples/wind.bas`:

```basic
start%=TIME
REPEAT
  t=(TIME-start%)/100
  gust=0.6*SIN(t*0.9)+0.4*SIN(t*2.3)
  SYS "Synth_FEParam",noise%,freq%,74+16*gust
  WAIT:WAIT
UNTIL t>=20

SYS "Synth_Note",0,60,0,0,noise%+3
```

`gust` is the sum of two sine waves, as in !Lamplighter. One repeats every 7 seconds and the other every 2.7 seconds. `74+16*gust` moves the filter up and down by as much as 16 of its steps, and the wind rises and falls.

The last line ends the note. **A held note goes on when its program stops**, so the program also has this at the top:

From `ROSLINLANG/game-sound/examples/wind.bas`:

```basic
ON ERROR SYS "Synth_Stop",0:REPORT:PRINT:END
```

Escape is an error in BASIC. `Synth_Stop` with 0 ends every note and every tune, and the wind dies away.

Here are three changes to try:

- `SYS "Synth_FEPreset",noise%,1` is RAIN. Change DENS, number 5, instead of FREQ, for a shower that comes and goes.
- With RES at 120, the wind howls round a chimney.
- With a note for each of two gulls, from ANALOG's SINE KEY, it is the seaside.

## A bell, three ways

[FM and ring modulation](../guide/06-fm-and-ring.md) says that ring modulation gives the sum and the difference of two frequencies. RING BELL, TRIO's preset 3, does this with the note and a second wave some semitones above it. INT3 is that interval, and it decides whether the bell is in tune.

Take the A of 440 Hz.

- In the preset, INT3 is 18 semitones, and the second wave is at 1,245 Hz. The difference is 805 Hz and the sum is 1,685 Hz. Neither is a multiple of 440. The ear hears metal, and finds it hard to say which note was played.
- With INT3 at 12, an octave, the second wave is at 880 Hz. The difference is 440 Hz and the sum is 1,320 Hz, which are one and three times the note. The bell is in tune.

![The frequencies of RING BELL with INT3 at 18 and at 12](../pictures/synths_ring.png)

Neither is better. For a warning, or for one stroke of a gong, use 18. For a melody, use 12. We met this when we wrote the music for our games. The first bells were a preset like this one, and the tunes sounded out of tune until we changed the interval.

The program [bells.bas](../examples/bells.bas) writes the same five notes to three files, with INT3 at 18, 12 and 19. It makes no sound itself. First it puts a tune in memory, written in ABC:

From `ROSLINLANG/game-sound/examples/bells.bas`:

```basic
trio%=2:int3%=2
nl$=CHR$10
abc$="X:1"+nl$+"T:Bells"+nl$+"L:1/4"+nl$+"Q:1/4=100"+nl$+"K:Am"+nl$
abc$+="A c e a|e4|"+nl$
DIM tune% 255
$tune%=abc$
SYS "Synth_Load",0,tune%,LEN abc$ TO bells%
```

`Synth_Load` returns a number for the tune, called its handle. The loop then sets the bell and writes a file, three times:

From `ROSLINLANG/game-sound/examples/bells.bas`:

```basic
SYS "Synth_FEPreset",trio%,3
FOR i%=1 TO 3
  READ semitones%
  SYS "Synth_FEParam",trio%,int3%,semitones%
  file$="HostFS::Home.$.Documents.Bells"+STR$ semitones%+"/wav"
  SYS "Synth_Render",bells%,file$,trio%+3 TO frames%
  PRINT file$;", ";frames%/48000;" seconds"
NEXT
SYS "Synth_Free",bells%
```

`Synth_Render` takes the tune, the file's name and the engine. It returns the number of samples, and there are 48,000 to a second. It works faster than the tune would play, and the same tune with the same settings always gives the same file.

Open Documents and double-click `Bells18`, `Bells12` and `Bells19` to hear them. In the last, 19 semitones is an octave and a fifth. The second wave is then almost exactly three times the note, so the bell is in tune but brighter.

A file like this is also a way to use the synths in a game. Make the sound once, keep the file, and play it whenever it is needed.

## See also

- [Things that are struck](../guide/05-modes.md), for bells made from fading sine waves
- [A band of six](05-a-band.md)
