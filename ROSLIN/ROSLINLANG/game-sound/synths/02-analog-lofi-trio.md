# ANALOG, LOFI and TRIO

These three start with the plain waves of [Waves and noise](../guide/02-waves-and-noise.md), and differ in what they do to them.

## ANALOG: waves through a filter

ANALOG has two waves, a little noise and a filter. A saw or a square wave is rich in harmonics, and the filter removes the ones that are not wanted. This is called subtractive synthesis.

| Number | Name | Range | What it sets |
|---|---|---|---|
| 0 | WAVE | 0 to 6 | SAW, SQR, TRI, SIN, PWM, SYNC, SUB |
| 1 | DTN | 0 to 127 | How far apart the two waves are tuned |
| 2 | MIX | 0 to 127 | How much of the second wave there is |
| 3 | NOIS | 0 to 127 | How much noise |
| 4 | CUT | 0 to 127 | Where the filter starts to cut |
| 5 | RES | 0 to 127 | Resonance: how much it favours that place |
| 6 | DRV | 0 to 127 | Drive: how hard the sound is pushed into a soft limit |
| 7 | KTR | 0 to 127 | How far the filter follows the note |

CUT matters most. The picture shows one saw wave at four values of it. At 127 nearly everything passes, and at 30 little is left above the note itself.

![One saw through ANALOG's filter, with CUT at 127, 90, 60 and 30](../pictures/synths_cut.png)

RES raises the frequencies near the cut. The preset ACID has RES at 100, and the filter almost whistles.

DTN makes a sound wide. Two saws of nearly the same pitch drift in and out of step, and the note seems to come from several players. SOFT PAD, RAVE and STRINGS all use it.

Try a sound of your own from one that is close to it. This makes a short, dark, plucked bass from PLUCK:

```basic
SYS "Synth_FEPreset",0,8     :REM ANALOG, PLUCK
SYS "Synth_FEParam",0,4,20   :REM CUT
SYS "Synth_FEParam",0,5,70   :REM RES
SYS "Synth_FEParam",0,9,60   :REM DEC
SYS "Synth_Note",0,33,110,50,3
```

## LOFI: the sound of few numbers

LOFI does on purpose what the other synths avoid. It uses very few steps of loudness, so that the wave has corners that were not in it.

| Number | Name | Range | What it sets |
|---|---|---|---|
| 0 | CHIP | 0 to 4 | How coarse: 4BIT, 4B/2, 8BIT, 1BIT, STEP |
| 1 | WAVE | 0 to 4 | PLS, TRI, SAW, NOIS, WRAM |
| 2 | DUTY | 0 to 127 | The width of the pulse, or which stored wave |
| 3 | CRSH | 0 to 127 | How much coarser still |
| 4 | SWP | 0 to 127 | How fast the note slides down |
| 5 | VIB | 0 to 127 | Vibrato |
| 6 | ARP | 0 to 3 | OFF, OCT, MAJ, MIN: a chord played as fast single notes |
| 7 | TONE | 0 to 127 | How bright |

With WAVE at 4, WRAM, it plays a stored wave of 32 numbers, each from 0 to 15. There are sixteen of these waves, and DUTY divided by 8 chooses one.

ARP is a trick from the old chips. They had three voices at most, and a chord would have used them all. Three notes in quick turn on one voice sound like a shimmering chord.

SWP is the falling pitch of [Sliding pitch and filters](../guide/04-pitch-and-filters.md). It turns LOFI into a small laser, or, on a low note, into a drum:

```basic
SYS "Synth_FEPreset",1,0      :REM LOFI, PULSE LD
SYS "Synth_FEParam",1,4,120   :REM SWP
SYS "Synth_FEParam",1,9,45    :REM DEC
SYS "Synth_FEParam",1,10,0    :REM SUS
SYS "Synth_Note",0,96,110,30,4
```

## TRIO: waves that change one another

TRIO has three waves, and can do two things that [FM and ring modulation](../guide/06-fm-and-ring.md) explains, hard sync and ring modulation.

| Number | Name | Range | What it sets |
|---|---|---|---|
| 0 | WAVE | 0 to 15 | Which set of three waves, in the list below |
| 1 | INT2 | -24 to 24 | The second wave's interval from the note, in semitones |
| 2 | INT3 | -24 to 24 | The third wave's interval |
| 3 | DTN | 0 to 50 | How far apart they are tuned |
| 4 | MODE | 0 to 3 | The filter: LP low pass, BP band pass, HP high pass, NOT notch |
| 5 | CUT | 0 to 127 | Where the filter cuts |
| 6 | RES | 0 to 127 | Resonance |
| 7 | PW | 0 to 127 | The width of the pulses |

The sets of waves, from 0, are SAW3, PLS3, PPT, SST, TRI3, S&T, P&S, P+N, NOIS, SYNC, SYNCP, SYNC3, RING, RING3, R+S and R+SP. `Synth_FEParam` reads a negative value as a question, so in BASIC the two intervals can be set from 0 up. A preset is the way to an interval below the note. FAT BASS, for example, has its third wave an octave down. From C, `synth_fe_param_set` takes negative values too.

### Hard sync

In a sync set, the second wave starts its cycle again whenever the first one does. It cannot keep its own pitch, because it is cut short each time. What it has instead is a different shape, and so a different set of harmonics. The pitch that you hear is always the first wave's.

![Hard sync with the second wave 0, 7 and 19 semitones up](../pictures/synths_sync.png)

In all three rows the pattern repeats after 9.1 milliseconds, which is 110 Hz. As INT2 grows, more teeth fit into that time, and the strongest harmonics move up. If a program raises INT2 step by step while a note is held, the note seems to scream without rising:

```basic
SYS "Synth_FEPreset",2,2       :REM TRIO, SYNC LEAD
SYS "Synth_Note",0,45,100,0,5  :REM held
FOR up%=0 TO 24
  SYS "Synth_FEParam",2,1,up%  :REM INT2
  T%=TIME:REPEAT WAIT:UNTIL TIME>=T%+6
NEXT
SYS "Synth_Note",0,45,0,0,5    :REM and ended
```

### Ring modulation

In a ring set, the third wave turns the first one over, again and again. The result holds the sums and differences of their frequencies. RING BELL uses this, and [Wind and bells](04-wind-and-bells.md) takes it apart.

## See also

- [WHEEL, NOISE and PHASE](03-wheel-noise-phase.md)
