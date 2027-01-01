# Meeting the six synths

The other chapters build sounds from single waves. ROSLIN also has six complete synthesisers, ready to play. They are the Felucca engines, and they run inside the music service, which every program can use. A program asks for a note, and the service does the rest.

| Engine | Name | How it makes a sound |
|---|---|---|
| 3 | ANALOG | Two waves and some noise through a filter, as in the synthesisers of the 1970s |
| 4 | LOFI | One wave in coarse steps, as in the sound chips of games consoles |
| 5 | TRIO | Three waves that can change one another, then a filter |
| 6 | WHEEL | Nine sine waves, as in an electric organ |
| 7 | NOISE | Four kinds of noise through a filter |
| 8 | PHASE | A cosine wave read at an uneven speed, as in some digital synthesisers of the 1980s |

Engines 1 and 2 are the older ones. Engine 1 is a sound chip, and engine 2 plays General MIDI instruments from a SoundFont. Engine 0 means the one that the user has chosen.

![One note, the A of 220 Hz, on each of the six](../pictures/synths_six.png)

Every sound in the picture has the same pitch, and the frequencies at the right show why they sound different. The saw's harmonics become steadily weaker. The organ has nine strong ones and little else. The bell has almost nothing at 220 Hz itself, and a group around 1,100 Hz.

## The first note

In BBC BASIC one line plays a note:

```basic
SYS "Synth_Note",0,69,100,60,6
```

The numbers are:

| Number | Meaning |
|---|---|
| 0 | The channel. The six synths ignore it |
| 69 | The note. 60 is middle C, 69 is the A of 440 Hz, and each step is a semitone |
| 100 | The velocity, from 1 to 127, which is how hard the key is struck |
| 60 | The length in hundredths of a second |
| 6 | The engine, WHEEL |

A length of 0 holds the note. It then sounds until the program asks for the same note with a velocity of 0.

In C the call is `synth_note`, from `riscos_synth.h`, with the same five numbers in the same order:

```c
synth_note(0, 69, 100, 60, 6);
```

Each synth can play sixteen notes at once, so chords need no special care. A softer velocity is a quieter note. The loudest is about five times as strong as the softest, so velocity 1 is quiet and not silent.

## Presets

Each synth comes with some finished sounds, called presets. `Synth_FEPreset` chooses one:

```basic
SYS "Synth_FEPreset",3,2 :REM WHEEL, GOSPEL
```

This call takes the number of the *part* and not of the engine. The part is the engine's number less three, so ANALOG is part 0 and PHASE is part 5. The second number is the preset.

| Part | Synth | Presets, from 0 |
|---|---|---|
| 0 | ANALOG | SAW LEAD, SOFT PAD, SQR BASS, PWM STR, ACID, SINE KEY, RAVE, SUB BASS, PLUCK, BRASS, WIND, STRINGS |
| 1 | LOFI | PULSE LD, WAVE BASS, ARP 8BIT, WAVE LEAD, STEP LEAD |
| 2 | TRIO | FAT BASS, ARP LEAD, SYNC LEAD, RING BELL, CHIP CHOIR |
| 3 | WHEEL | FULL ORGAN, JAZZ PERC, GOSPEL, SOFT FLUTE, ROCK DRIVE |
| 4 | NOISE | WIND, RAIN, ARCADE, METAL |
| 5 | PHASE | BRASS, ORGAN, STRING, RESO, BELL, WIRE |

**The program [six-synths.bas](../examples/six-synths.bas) plays all 37**, and prints the name of each as it sounds. It takes about 45 seconds. In !Books, a click on that link runs it. This is its main loop:

From `ROSLINLANG/game-sound/examples/six-synths.bas`:

```basic
SYS "Synth_FEInfo" TO synths%
FOR part%=0 TO synths%-1
  READ synth$
  SYS "Synth_FEPreset",part%,-1 TO presets%
  PRINT synth$;", engine ";part%+3;", ";presets%;" presets"
  FOR preset%=0 TO presets%-1
    READ preset$
    PRINT "  ";preset%;" ";preset$
    SYS "Synth_FEPreset",part%,preset%
    PROCphrase(part%+3)
  NEXT
NEXT
```

`Synth_FEInfo` returns the number of synths. `Synth_FEPreset` with -1 changes nothing, and returns how many presets the part has.

## Settings

A preset is only a list of numbers, and each number can be changed. `Synth_FEParam` takes the part, the number of the setting and its new value:

```basic
SYS "Synth_FEParam",0,4,60 :REM ANALOG, CUT, 60
SYS "Synth_FEParam",0,4,-1 TO value%,least%,most%,usual%
```

The second line changes nothing, because its value is -1. It returns the setting's value, its range and its default.

Settings 0 to 7 are different in each synth, and the next two chapters list them. Settings 8 to 11 are the envelope, and are the same in all six:

| Number | Name | What it sets |
|---|---|---|
| 8 | ATK | The attack: how long the note takes to reach its full level |
| 9 | DEC | The decay: how fast it then falls |
| 10 | SUS | The level at which it stays while the note is held |
| 11 | REL | The release: how fast it falls after the note ends |

These are the four parts of the envelope that [Envelopes](../guide/03-envelopes.md) describes. ANALOG also has setting 12, which chooses the kind of filter. 0 is low pass, 1 is band pass and 2 is high pass.

The times are not in proportion to the numbers. The service squares the number first:

From `synth/felucca.c`:

```c
int64_t ms = 1 + (int64_t)k * k * scale_ms / (127 * 127);
```

`k` is the setting. `scale_ms` is 2,000 for the attack and the decay, and 4,000 for the release. Twice the number is therefore four times as long. This gives fine steps among the short times, where the ear notices a small change, and still reaches two seconds.

| Setting | Attack or decay | Release |
|---|---|---|
| 20 | 50 ms | 100 ms |
| 40 | 0.2 s | 0.4 s |
| 60 | 0.45 s | 0.9 s |
| 80 | 0.8 s | 1.6 s |
| 110 | 1.5 s | 3 s |
| 127 | 2 s | 4 s |

![The decay with DEC at 20, 40, 60, 80 and 110](../pictures/synths_decay.png)

The fall is a straight line. For a drum or a plucked string, set SUS to 0. The note then dies away by itself, however long it is held.

## The settings are shared

There is one set of six synths, and all programs share it. If a program changes ANALOG's filter, the change stays for the next program too, until the service stops. Two rules avoid trouble:

- **Choose a preset first.** It sets all twelve of the numbers above, so your program always starts from the same sound. ANALOG's setting 12 is not part of a preset, so set it too if you use it.
- **Use one sound to a synth.** If two instruments are both to be ANALOG, they will have the same settings. [A band of six](05-a-band.md) shows a way to get two drums from one sound.

## A tune in a file

`Synth_Load` reads a tune in ABC or MIDI, and `Synth_Play` plays it on the chip or on General MIDI. To hear a tune on one of the six synths, use `Synth_Render`, which writes it to a WAV file. [Wind and bells](04-wind-and-bells.md) has a complete example.

## See also

- [Music and the synthesiser](../../bbcbasic/riscos/06-music-and-synth.md), for all the `Synth_` calls in BASIC
- [ANALOG, LOFI and TRIO](02-analog-lofi-trio.md)
- [WHEEL, NOISE and PHASE](03-wheel-noise-phase.md)
