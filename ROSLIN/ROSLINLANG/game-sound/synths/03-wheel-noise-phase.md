# WHEEL, NOISE and PHASE

## WHEEL: an organ from sine waves

WHEEL works the other way round from ANALOG. It does not start with a rich wave and remove what is not wanted. It starts with nothing, and adds sine waves. This is additive synthesis, and an electric organ with drawbars did it with spinning metal wheels.

There are nine sine waves, at 0.5, 1.5, 1, 2, 3, 4, 5, 6 and 8 times the note. On an organ each has a bar that the player pulls out, from 0 to 8 steps. WHEEL has sixteen settings of the nine bars, and REG chooses one:

From `synth/vendor/felucca/eng_wheel.c`:

```c
"008000000", /* FLUTE  one soft flute */
"008400000", /* MELLO  flute and octave */
"800800000", /* HOLLW  sub and octave, hollow */
...
"008765432", /* REED   a falling slope, brassy */
```

Each digit is one bar. A step is about 3 dB, so a bar at 6 is half as strong as one at 8.

![The nine sine waves of FLUTE, REED and FULL](../pictures/synths_bars.png)

| Number | Name | Range | What it sets |
|---|---|---|---|
| 0 | REG | 0 to 15 | The bars: FLUTE, MELLO, HOLLW, SMOOT, 3BAR, BLUES, GOSPL, ROCK, TOPS, CLARI, REED, STRNG, CHAPL, BRITE, BASS, FULL |
| 1 | SUB | -8 to 8 | Moves the two lowest bars |
| 2 | BODY | -8 to 8 | Moves the next two |
| 3 | TOP | -8 to 8 | Moves the five highest |
| 4 | PERC | 0 to 6 | A short ping at the start: OFF, 2ND, 3RD, 2SOFT, 3SOFT, 2SLOW, 3SLOW |
| 5 | CLICK | 0 to 127 | The click of the key |
| 6 | DRV | 0 to 127 | Drive, as in ANALOG |
| 7 | ROTR | 0 to 2 | A turning loudspeaker: OFF, SLOW, FAST |

`Synth_FEParam` reads a negative value as a question, so in BASIC the bars can be moved up but not down. From C, `synth_fe_param_set` can do both.

An organ note does not die away while it is held, so the presets keep SUS at 127. PERC plays only on a note that starts when no other is held.

ROTR changes speed gradually, as a heavy horn would. Change it from 1 to 2 while a chord is held, and you hear it gather speed.

## NOISE: wind, rain and metal

NOISE has four sources, and one filter after them.

| Number | Name | Range | What it sets |
|---|---|---|---|
| 0 | MODE | 0 to 3 | The source: ANLG, DUST, LFSR, META |
| 1 | COLR | 0 to 127 | From white noise at 0, through pink, to brown at 127 |
| 2 | FREQ | 0 to 127 | Where the filter is |
| 3 | RES | 0 to 127 | From a low pass at 0 to a narrow band pass at 127 |
| 4 | TRK | 0 to 127 | How far the filter follows the note |
| 5 | DENS | 0 to 127 | How many crackles. In LFSR and META, the length of the pattern |
| 6 | DRFT | 0 to 127 | How far the filter wanders by itself |
| 7 | CRSH | 0 to 127 | Coarser steps. In LFSR and META, the speed above the note, in semitones |

![NOISE's four sources, with the filter open](../pictures/synths_noise.png)

- **ANLG** is a new random number for each sample, as in most of our games.
- **DUST** is silence with single clicks at random moments. Through the filter they become drops of rain.
- **LFSR** is the noise of a sound chip. A shift register produces a long string of ones and zeros that looks random. The note sets how fast it runs, so this noise can be played as a tune.
- **META** plays a short string of ones and zeros again and again. Because it repeats, it has a pitch, and its many strong harmonics sound like struck metal. The cymbal in our band is made from it.

TRK decides whether the note matters to the filter. At 0, every note is the same noise. At 127, the filter moves a semitone for each semitone of the note. [A band of six](05-a-band.md) uses this to get a snare and a hi-hat from one sound.

## PHASE: a wave read unevenly

PHASE has only a cosine wave in its table. A steady reader would go through the table at one speed, and a cosine would come out. PHASE hurries through one part of the cycle and lingers in the other, and the wave bends. This is called phase distortion.

![PHASE's saw with DCW at 0, 40, 80 and 127](../pictures/synths_dcw.png)

DCW is the amount of the bend. At 0 the wave is smooth and has hardly any harmonics. At 127 it is nearly a saw. In the synth this is a matter of a few lines, because only the place in the table changes:

From `synth/vendor/felucca/eng_phase.c`:

```c
case 0:                                                  /* SAW */
    pd = ph < x ? (ph * b->k0) >> 16
                : 32768u + (((ph - x) * b->k1) >> 16);
    break;
```

`ph` is how far the note is through its cycle, from 0 to 65,535. `x` is where the bend is. Before it, the first half of the cosine is read, and after it the second half. `pd` is the place in the table.

So DCW does the work of a filter, with no filter. It makes a sound brighter or duller, and it can do so during one note.

| Number | Name | Range | What it sets |
|---|---|---|---|
| 0 | WAVE | 0 to 7 | The shape of the bend: SAW, SQR, PLS, DSIN, SPLS, RSAW, RTRI, RTRP |
| 1 | WAVE2 | 0 to 8 | A second shape for every other cycle, or 0 for none |
| 2 | DCW | 0 to 127 | How far the wave is bent |
| 3 | ENV | 0 to 127 | How far the envelope moves DCW |
| 4 | DTN | 0 to 127 | A second line, tuned apart from the first |
| 5 | LINE | 0 to 1 | MIX adds the second line, and RING multiplies by it |
| 6 | SUB | 0 to 127 | A sine wave an octave below |
| 7 | FOLD | 0 to 127 | Folds the tops of the wave back down |

ENV is the reason that BRASS sounds like brass. A trumpet is brightest at its loudest moment, and with ENV at 90 the wave is bent most just then.

The last three shapes, RSAW, RTRI and RTRP, imitate a filter with strong resonance. DCW then moves a group of harmonics up and down. BELL is RTRI, and the group of lines around 1,100 Hz in [the first picture](01-meeting-them.md) comes from it.

WAVE2 has a surprising effect. If every other cycle is different, the pattern repeats only after two cycles, so a tone appears an octave below. WIRE uses this for its growl.

## See also

- [Wind and bells](04-wind-and-bells.md)
