# Music and the synthesiser

Besides RISC OS's own sound system, which `SOUND` uses, a BASIC program on ROSLIN can use ROSLIN's music service. It plays tunes written in ABC notation and Standard MIDI Files, and single notes, on two engines: a chip synthesiser in the style of an 8-bit computer's sound chip, and a General MIDI synthesiser that plays a SoundFont. Single notes can also be played on six more synthesisers, the Felucca engines. BASIC reaches it through the `Synth_` SWIs and the music commands. This chapter describes both, and how the engine's sound reaches the speakers.

## How sound reaches the speakers

```mermaid
flowchart LR
    Prog["BASIC program"]
    Snd["SOUND: RISC OS sound modules in the engine"]
    Ring["The engine's sound ring"]
    Synth["Synth_ SWIs and music commands"]
    Music["ROSLIN's music service"]
    Soundd["soundd"]
    Dev["Sound device"]
    Prog --> Snd
    Snd --> Ring
    Ring --> Soundd
    Prog --> Synth
    Synth --> Music
    Music --> Soundd
    Soundd --> Dev
```

- `SOUND` and the other statements of [sound](../library/11-sound.md) play through RISC OS's sound modules inside the engine. The engine writes their output, 441 frames every 10 ms at 44100 Hz, into a ring of shared memory that ROSLIN's sound server, `soundd`, plays. When more than 200 ms of sound is queued, the engine skips the oldest, leaving 50 ms queued, so that sound stays close to what the program does.
- The `Synth_` SWIs and the music commands are sent to ROSLIN's music service, which mixes its own output into `soundd`.

Both paths play at the same time. `*Speaker Off` silences only the first.

## Music commands

### *PlayABC

```basic
*PlayABC <file> [-chip|-gm] [-loop]
```

Plays a tune written in ABC notation, a text format for music. `-chip` and `-gm` choose the engine. `-loop` plays the tune repeatedly.

```basic
*PlayABC <MyGame$Dir>.Theme -chip -loop
```

See also: [*PlayMIDI](#playmidi), [*MusicStop](#musicstop), [Synth_Load](#synth_load).

### *PlayMIDI

```basic
*PlayMIDI <file> [-chip|-gm] [-loop]
```

Plays a Standard MIDI File.

See also: [*PlayABC](#playabc), [*SoundFont](#soundfont), [Synth_Load](#synth_load).

### *MusicStop

```basic
*MusicStop
```

Stops every tune. The notes die away.

See also: [*MusicStatus](#musicstatus), [Synth_Stop](#synth_stop).

### *MusicStatus

```basic
*MusicStatus
```

Lists the tunes loaded and what each is doing.

See also: [*MusicStop](#musicstop), [Synth_Status](#synth_status).

### *MusicEngine

```basic
*MusicEngine [chip|gm]
```

Chooses the engine that ABC tunes play on, or prints the one in use.

See also: [Synth_Engine](#synth_engine).

### *SoundFont

```basic
*SoundFont [<file>]
```

Loads a SoundFont for the General MIDI engine, or prints the one in use.

See also: [Synth_SoundFont](#synth_soundfont), [*PlayMIDI](#playmidi).

### *MusicRender

```basic
*MusicRender <tune> <WAV file> [-chip|-gm]
```

Plays a tune into a WAV file instead of the speakers.

A file name in these commands may be a RISC OS name. The engine converts it to a Linux path before passing the command on. A command that fails raises error &C03C5, `Synth: that could not be done`, or the music service's own message.

See also: [Synth_Render](#synth_render).

## The Synth SWIs

The engine numbers are 0 for the default, 1 for the chip engine and 2 for General MIDI. `Synth_Note` and `Synth_Render` also accept 3 to 8, the six Felucca engines: 3 ANALOG, 4 LOFI, 5 TRIO, 6 WHEEL, 7 NOISE and 8 PHASE. [Meeting the six synths](../../game-sound/synths/01-meeting-them.md) introduces them, with programs to run.

### Synth_Load

```basic
SYS "Synth_Load", flags, name$ TO tune%
SYS "Synth_Load", flags, address, length TO tune%
```

Loads a tune and returns its handle. With bit 0 of `flags` set, R1 names a file. Otherwise R1 is the address of the tune in memory and R2 its length in bytes. Bit 1 set means the tune is a MIDI file. When it is clear, the tune's first bytes decide whether it is MIDI or ABC.

See also: [Synth_Play](#synth_play), [Synth_Free](#synth_free).

### Synth_Play

```basic
SYS "Synth_Play", tune%, flags, engine, tempo, volume
```

Plays a loaded tune. Bit 0 of `flags` loops it. `tempo` is a percentage of the tune's own, with 0 for 100. `volume` is from 1 to 127, and 0 means 127.

See also: [Synth_Load](#synth_load), [Synth_Stop](#synth_stop), [Synth_Pause](#synth_pause).

### Synth_Stop

```basic
SYS "Synth_Stop", tune%
```

Stops a tune, or with 0 every tune and every note played with `Synth_Note`.

See also: [Synth_Play](#synth_play), [*MusicStop](#musicstop).

### Synth_Pause

```basic
SYS "Synth_Pause", tune%, pause
```

Pauses a tune when `pause` is 1, and resumes it when it is 0.

See also: [Synth_Play](#synth_play), [Synth_Seek](#synth_seek).

### Synth_Seek

```basic
SYS "Synth_Seek", tune%, tick
```

Moves a tune to a position, in the tune's ticks.

See also: [Synth_Pause](#synth_pause), [Synth_Status](#synth_status).

### Synth_Status

```basic
SYS "Synth_Status", tune% TO flags%, tick%, last%, cs%, length%, engine%
```

Reads a tune's state: the flags (1 playing, 2 paused, 4 finished), its position in ticks, its last tick, its position and its length in centiseconds, and its engine.

See also: [Synth_Seek](#synth_seek), [*MusicStatus](#musicstatus).

### Synth_Free

```basic
SYS "Synth_Free", tune%
```

Removes a tune.

See also: [Synth_Load](#synth_load).

### Synth_Note

```basic
SYS "Synth_Note", channel, note, velocity, time, engine
```

Plays a single note immediately. `note` is a MIDI note number, in which 60 is middle C and 69 is the A above it. `velocity` is from 1 to 127, and 0 ends the note. `time` is the note's length in centiseconds, or 0 to hold it until it is ended.

```basic
SYS "Synth_Note", 0, 69, 110, 60       : REM A for 0.6 seconds
SYS "Synth_Note", 0, 69, 110, 60, 6    : REM the same on WHEEL
```

See also: [Synth_MIDI](#synth_midi), [SOUND](../library/11-sound.md#sound).

### Synth_MIDI

```basic
SYS "Synth_MIDI", address, length
```

Sends raw MIDI messages, held in memory, to the General MIDI engine.

See also: [Synth_Note](#synth_note).

### Synth_Chip

```basic
SYS "Synth_Chip", channel, setting, value
```

Changes a setting of one of the chip engine's channels.

See also: [Synth_Note](#synth_note), [Synth_Engine](#synth_engine).

### Synth_SoundFont

```basic
SYS "Synth_SoundFont", name$ TO presets%
```

Loads a SoundFont, which the General MIDI engine then uses. With 0 in R0, it loads nothing. It returns the number of presets in the SoundFont that is loaded, or 0 when none is loaded.

See also: [*SoundFont](#soundfont), [Synth_Engine](#synth_engine).

### Synth_Render

```basic
SYS "Synth_Render", tune%, wav$, engine TO frames%
```

Plays a tune into a WAV file, and returns the number of frames written. There are 48,000 frames to a second. With `engine` from 3 to 8, all the notes are played on that Felucca engine.

See also: [*MusicRender](#musicrender).

### Synth_Volume

```basic
SYS "Synth_Volume", level TO old%
```

Sets the music's own volume, from 0 to 256, where 256 is full. With -1, it only reads the volume. It returns the previous volume.

See also: [Synth_Play](#synth_play).

### Synth_Engine

```basic
SYS "Synth_Engine", engine TO old%
```

Chooses the default engine, 1 or 2, or with -1 only reads it. It returns the previous engine.

See also: [*MusicEngine](#musicengine), [Synth_SoundFont](#synth_soundfont).

### Synth_FEInfo

```basic
SYS "Synth_FEInfo" TO engines%
```

Returns the number of Felucca engines, which is 6.

See also: [Synth_FEPreset](#synth_fepreset).

### Synth_FEParam

```basic
SYS "Synth_FEParam", part, setting, value TO now%, min%, max%, default%
```

Changes a setting of a Felucca engine, and returns its value, its range and its default. `part` is the engine's number less 3, from 0 for ANALOG to 5 for PHASE. A negative `value` only reads the setting. Settings 0 to 7 are different in each engine. Settings 8 to 11 are the attack, decay, sustain and release, and 12 is ANALOG's kind of filter. The settings are shared by all programs.

See also: [Synth_FEPreset](#synth_fepreset), [the settings of each engine](../../game-sound/synths/02-analog-lofi-trio.md).

### Synth_FEPreset

```basic
SYS "Synth_FEPreset", part, preset TO presets%, old%
```

Chooses one of a Felucca engine's ready-made sounds, numbered from 0. With -1, it changes nothing. It returns the number of presets and the preset that was set before, or -1 if there was none.

```basic
SYS "Synth_FEPreset", 3, 1             : REM WHEEL, JAZZ PERC
SYS "Synth_Note", 0, 60, 100, 50, 6
```

See also: [Synth_FEParam](#synth_feparam), [Synth_Note](#synth_note).

## An example

This program plays a short tune from a string, without a file, and waits until it ends:

```basic
REM > Tune
tune$ = "X:1" + CHR$10 + "T:Scale" + CHR$10 + "L:1/8" + CHR$10 + "K:C" + CHR$10 + "CDEF GABc|" + CHR$10
DIM buf% 255
$buf% = tune$
SYS "Synth_Load", 0, buf%, LEN tune$ TO t%
SYS "Synth_Play", t%, 0, 1, 0, 0
REPEAT
  SYS "Synth_Status", t% TO flags%
  WAIT
UNTIL flags% AND 4
SYS "Synth_Free", t%
```

## See also

- [Sound](../library/11-sound.md), for BASIC's own sound statements.
- [Game sound synthesis](../../game-sound/synths/04-wind-and-bells.md), for wind, bells and a band played from BASIC.
- [Star commands](01-star-commands.md#music-commands), for the list of commands.
- [SWIs](02-swis.md), for calling SWIs.
