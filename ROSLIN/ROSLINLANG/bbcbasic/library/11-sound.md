# Sound

BBC BASIC plays sound through RISC OS's sound system, which has up to eight channels. Each channel plays a note with a voice, which is the instrument that makes its sound. This chapter describes the sound statements `SOUND`, `VOICES`, `VOICE`, `STEREO`, `ENVELOPE`, `TEMPO` and `BEATS`, and the functions `TEMPO`, `BEATS` and `BEAT`. Playing tunes from ABC and MIDI files, and the synthesiser of ROSLIN's music service, are described in [music and the synthesiser](../riscos/06-music-and-synth.md).

On ROSLIN, the engine generates the sound itself, with RISC OS's own sound modules, and passes it to ROSLIN's sound server, `soundd`, which plays it on the machine's sound device. The sound is 16-bit stereo at 44100 Hz. `*Speaker Off` silences it and `*Speaker On` turns it on again.

## Playing notes

### SOUND

```basic
SOUND channel, amplitude, pitch, duration [, beat]
SOUND ON
SOUND OFF
```

`SOUND` plays a note on a channel.

| Parameter | Meaning |
|---|---|
| `channel` | The channel, from 1 to the number of channels set by `VOICES` |
| `amplitude` | The loudness: -15 (loudest) to -1, or 0 for silence. Alternatively &101 to &17F, a logarithmic scale where &17F is loudest. |
| `pitch` | The note: from 0 to 255, in quarter semitones, with 53 as middle C and 48 steps to the octave. Alternatively &100 to &7FFF, a finer scale of 4096 steps to the octave. |
| `duration` | How long the note lasts, in twentieths of a second, from 1 to 254. 255 makes the note last until another sound replaces it. |
| `beat` | With a fifth parameter, the note is scheduled for that many beats from the start of the current bar, as `TEMPO` and `BEATS` measure them |

An amplitude from 1 to 255, which on the BBC Micro chose an envelope, plays nothing.

`SOUND OFF` turns all sound off, and `SOUND ON` turns it on again.

```basic
SOUND 1, -15, 53, 20          : REM middle C for one second
SOUND 1, -10, 53 + 16, 10     : REM a major third higher, half a second
FOR p% = 53 TO 101 STEP 4
  SOUND 1, -12, p%, 2         : REM a rising scale of semitones
NEXT
```

See also: [VOICES](#voices), [VOICE](#voice), [TEMPO](#tempo).

### VOICES

```basic
VOICES channels
```

`VOICES` sets the number of sound channels: 1, 2, 4 or 8. More channels let more notes sound at once.

```basic
VOICES 4
```

See also: [SOUND](#sound).

### VOICE

```basic
VOICE channel, name
```

`VOICE` attaches the voice with the given name to a channel. The voices that ROSLIN's sound system provides are:

| Number | Name |
|---|---|
| 1 | `WaveSynth-Beep` |
| 2 | `StringLib-Soft` |
| 3 | `StringLib-Pluck` |
| 4 | `StringLib-Steel` |
| 5 | `StringLib-Hard` |
| 6 | `Percussion-Soft` |
| 7 | `Percussion-Medium` |
| 8 | `Percussion-Snare` |
| 9 | `Percussion-Noise` |

`*Voices` lists them, with the voice attached to each channel. `*ChannelVoice channel voice` attaches a voice by number or name.

```basic
VOICES 2
VOICE 1, "StringLib-Pluck"
VOICE 2, "Percussion-Snare"
SOUND 1, -15, 89, 10 : SOUND 2, -15, 0, 2
```

Errors: 6, `Type mismatch: string needed`, when the name is a number.

See also: [VOICES](#voices).

### STEREO

```basic
STEREO channel, position
```

`STEREO` places a channel in the stereo image. `position` runs from -127, fully left, through 0, the centre, to 127, fully right.

```basic
STEREO 1, -100 : STEREO 2, 100
```

See also: [VOICES](#voices), [VOICE](#voice), [SOUND](#sound).

### ENVELOPE

```basic
ENVELOPE n, t, pi1, pi2, pi3, pn1, pn2, pn3, aa, ad, as, ar, ala, ald
```

`ENVELOPE` takes the fourteen values that defined a pitch and amplitude envelope on the BBC Micro, and passes them to the operating system as `OS_Word 8`. RISC OS's sound system keeps no envelopes, so `ENVELOPE` has no audible effect. It is kept so that old programs run.

See also: [SOUND](#sound).

## Timing

RISC OS's sound scheduler keeps a beat counter, which counts through a bar, and a tempo, which sets how fast it counts. `SOUND` with a fifth parameter schedules a note on a beat, so that a program can play music in time without waiting itself.

### TEMPO

```basic
TEMPO rate
TEMPO
```

The statement `TEMPO` sets the rate at which beats are counted, as a fixed-point number with 12 bits after the point. &1000 (4096), the starting value, is one beat each centisecond. `TEMPO &800` counts at half that speed.

As a function, `TEMPO` returns the current rate.

```basic
PRINT TEMPO                   : REM prints 4096
```

See also: [BEATS](#beats), [BEAT](#beat).

### BEATS

```basic
BEATS count
BEATS
```

The statement `BEATS` sets the number of beats in a bar. As a function, `BEATS` returns the number of beats in a bar. It is 0 until a program sets it.

```basic
BEATS 400                     : REM a bar of 400 beats: 4 seconds at the starting tempo
```

See also: [BEAT](#beat), [TEMPO](#tempo).

### BEAT

```basic
BEAT
```

`BEAT` returns the current beat within the bar.

```basic
BEATS 100
SOUND 1, -15, 53, 5, 0        : REM on beat 0 of the bar
SOUND 1, -15, 69, 5, 50       : REM half a bar later
PRINT BEAT
```

See also: [BEATS](#beats), [SOUND](#sound).

## Sound commands

The sound modules provide these `*` commands:

| Command | What it does |
|---|---|
| `*Voices` | Lists the voices and the voice attached to each channel |
| `*ChannelVoice channel voice` | Attaches a voice to a channel |
| `*Volume n` | Sets the overall volume, from 1 to 127 |
| `*Sound channel amplitude pitch duration` | Plays a note, as `SOUND` does |
| `*Speaker On` or `*Speaker Off` | Turns the sound output on or off |
| `*Stereo channel position` | Sets a channel's stereo position |
| `*Tempo rate` | Sets the tempo |
| `*Quiet` | Silences every channel at once, leaving the queued notes |

## See also

- [Music and the synthesiser](../riscos/06-music-and-synth.md), for ABC and MIDI tunes and the synthesiser's SWIs.
- [Star commands](../riscos/01-star-commands.md), for every command.
- [The sound path](../riscos/06-music-and-synth.md#how-sound-reaches-the-speakers), for how the engine's sound reaches the speakers.
