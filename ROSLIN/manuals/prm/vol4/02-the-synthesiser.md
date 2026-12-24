# The synthesiser

## Introduction and Overview

The synthesiser plays tunes and notes: ABC tunes and Standard MIDI Files, on a chip engine or on General MIDI from a SoundFont. It is BOX's Synth module, compiled unchanged, with the same calls, SWIs (&C03C0 to &C03CD) and star commands.

On RISC OS the Synth is a module, so its tunes belong to the machine and not to a program. A tune started by `*PlayMIDI` continues after the command returns, and any program may stop it. ROSLIN has no module area, so the player is a separate service, `roslin-synth` (`synth/roslin-synth.c`). There is one process for a desktop, which holds eight tune slots, the live engines, the SoundFont and the volume. Its sound is sent to `soundd` as a stream, and `soundd` mixes it with everything else and applies the machine's level. A fault in a tune ends the music and nothing else.

A program uses the service through `libriscos/riscos_synth.h`, through the Synth SWIs, or through the star commands. The first call that needs the service starts it.

## Technical details

### Engines

| Engine | Number | What it is |
|---|---|---|
| Default | `SYNTH_ENGINE_DEFAULT` (0) | General MIDI for a MIDI file, otherwise the default engine (`synth_engine()`) |
| Chip | `SYNTH_ENGINE_CHIP` (1) | BOX's synthesiser of 32 voices, in the manner of the 6581 |
| General MIDI | `SYNTH_ENGINE_GM` (2) | The 128 General MIDI instruments from a SoundFont, through TinySoundFont |
| ANALOG, LOFI, TRIO, WHEEL, NOISE, PHASE | `SYNTH_ENGINE_FE` (3) to `SYNTH_ENGINE_FE_LAST` (8) | The six Felucca engines (below) |

The SoundFont is read when General MIDI is first wanted, from `$ROSLIN_SOUNDFONT`, else `$SYNTH_SF2`, else `$ROSLIN_RES/Synth/GeneralUser.sf2`. A machine's image carries GeneralUser GS there. With no SoundFont, the chip plays what General MIDI was asked for (BOX reports an error), and `synth_now()` shows this with `engine` 1 where `wanted` is 2, and `soundfont` 0.

### The Felucca engines

Engines 3 to 8 are the six engines of Felucca-Engines (MIT licence), played by ROSLIN's own host in the service. Notes and offline renders reach them if you give the engine's number to `synth_note()` or `synth_render()`, or to Synth_Note or Synth_Render. A tune played by `synth_play()` or Synth_Play with one of these numbers plays on the default engine, and the default engine (`synth_engine()`, Synth_Engine) can only be the chip or General MIDI.

Each engine is one *part*, numbered 0 to 5 in the calls of this section (the engine's number less 3), in the order ANALOG, LOFI, TRIO, WHEEL, NOISE, PHASE. A part has thirteen parameters, each a whole number with a minimum, a maximum and a default, and a label the engine gives it:

| Index | Parameter |
|---|---|
| 0 to 7 | The engine's own eight; the engine decides what each does, and its label describes it |
| 8 to 11 | The amplitude envelope's attack, decay, sustain and release |
| 12 | The filter's type, for an engine that has a filter |

A value outside the range is limited to it. Each part also has presets, numbered from 0, each a set of all its parameters with a name. Loading a preset sets every parameter. Setting a parameter by hand clears the part's preset, as turning a knob does, so the part then has no preset (-1). In a MIDI file rendered on a Felucca engine, a program change chooses a preset, controller 1 opens the filter, controller 74 sets the shape, and the pitch wheel bends by two semitones.

The parameters and presets belong to the service and are kept while it runs, and they are the same for every task. The engines are fixed-point and produce the same samples every time, so the same tune, part, preset and parameters render the same bytes.

### Handles

A tune is loaded into one of eight slots, and its handle (1 to 8) belongs to the service, so one task may stop, pause, move or free a tune that another loaded. The star commands play one tune at a time, the *command tune*, and a new one replaces the old when it has loaded: if it does not load, the old one plays on. By handle, up to eight tunes play together, mixed.

### Starting and ending the service

```mermaid
sequenceDiagram
    participant P as Program
    participant M as roslin-synth
    participant S as soundd
    P->>M: connect, refused
    P->>P: start roslin-synth
    M->>S: connect
    P->>M: cplay and the tune
    M-->>P: ok H
    M->>S: stream with the ring
```

*The service started on demand*

The first call that needs the service finds nothing listening and starts it from `$ROSLIN_SYNTH_BIN`, else from `roslin-synth` on `PATH`. It runs in its own session with none of the program's descriptors, so it outlives the program. Two programs that start it at the same time produce one service, because the second finds the first listening and exits. Calls that only ask (`synth_now()`, `synth_status()`, reading the volume or the engine, `*MusicStatus`, and `synth_stop(0)`) never start it.

The service ends with `soundd`. When `soundd` has been absent for more than a second and nothing is playing, it ends immediately; with a tune playing, it ends after five seconds without `soundd`. Meanwhile it keeps time by the clock.

### The socket and the state file

The service's socket is `$ROSLIN_SYNTH`. Otherwise it is `soundd`'s socket's name with `soundd.sock` changed to `synth.sock`, in the same directory if no other user may write to that directory, or else that name in the run directory. The run directory is `$ROSLIN_RUN`, or `/run/roslin` for root, or `${TMPDIR:-/tmp}/roslin-UID`, created with mode 0700. A directory that is a link, or that others may write to, is refused. On a machine the socket is `/run/roslin/roslin-synth.sock`.

Beside the socket is the state file, named as the socket with `.state` added, which contains one line:

```
SERIAL HANDLE FLAGS TITLE
```

The service rewrites it, by a rename, whenever what `synth_now()` reports changes other than the position: a tune loaded, played, paused, stopped, ended or freed, or a SoundFont loaded. SERIAL increases by one each time. No file means no service, so nothing is playing. A player can `stat()` the file each second and call `synth_now()` only while a tune plays.

### Timing

The engines render at `soundd`'s rate, 48 kHz, 10 ms at a time, and keep the ring 60 ms ahead of what `soundd` has read. A requested note reaches `soundd`'s mix 50 to 70 ms later, and the device adds the delay of the frames it holds. Notes begin on their envelopes. A stopped or paused tune's notes are released and die away, and an engine that is replaced while it sounds is faded over 20 ms.

### Errors

Each call returns 0, or BOX's error number from &C03C0, with the text in `synth_error()`, or -1 when the service cannot be reached.

| Number | Cause |
|---|---|
| &C03C0 | A handle that does not name a loaded tune; a seek in a tune not yet played |
| &C03C1 | A tune that cannot be read; a WAV file that cannot be written |
| &C03C2 | A SoundFont that cannot be found |
| &C03C3 | An engine that cannot be created |
| &C03C4 | No free slot |
| &C03C5 | A request that is not known or not valid |

## The calls

### `synth_tune`

**Definition**

```
struct synth_tune {
    unsigned flags;                     /* SYNTH_PLAYING, _PAUSED, _FINISHED */
    unsigned tick, end;                 /* its position and its last tick */
    unsigned cs, length_cs;             /* the same in centiseconds, at the tempo it is played at */
    int engine;                         /* the engine it plays on; 0 if not played yet */
};
enum { SYNTH_PLAYING = 1, SYNTH_PAUSED = 2, SYNTH_FINISHED = 4, SYNTH_LOOPING = 8 };
```

**Use**

The structure that `synth_status()` (Synth_Status) fills in.

### `synth_playing`

**Definition**

```
struct synth_playing {
    int handle;
    unsigned flags;                     /* SYNTH_PLAYING, _PAUSED, _FINISHED, _LOOPING */
    unsigned cs, length_cs;
    int engine, wanted;                 /* the engine playing it; the engine asked for */
    int soundfont;                      /* 1: a SoundFont is loaded */
    char title[128];                    /* an ABC tune's T: field, a MIDI file's track name, else the file's name */
};
```

**Use**

The information a music player shows: the command tune while its slot is in use, otherwise the tune played last. `handle` is 0 if nothing is loaded.

### `synth_load_file()`

**Prototype**

```
int synth_load_file(const char *name, int midi, int *handle);
int synth_load_memory(const void *data, size_t n, int midi, const char *title, int *handle);
```

**On entry**

`name` is a RISC OS or a Linux name. A non-zero `midi` means the tune is a MIDI file; otherwise its first bytes decide.

**Use**

Loads a tune into a free slot. The program reads the file itself and sends the bytes, so the service opens nothing the program names. Synth_Load.

### `synth_play()`

**Prototype**

```
int synth_play(int handle, int loop, int engine, int tempo, int volume);
```

**On entry**

`tempo` is a percentage (0 means 100); `volume` is 1 to 127 (0 means 127).

**Use**

Plays a loaded tune. Synth_Play.

### `synth_stop()`

**Prototype**

```
int synth_stop(int handle);
int synth_pause(int handle, int paused);
int synth_seek(int handle, unsigned tick);
int synth_free(int handle);
```

**Use**

Stop a tune (handle 0 stops every tune and the live notes, which die away), pause or resume it, move it to a tick, or free its slot. Synth_Stop, Synth_Pause, Synth_Seek and Synth_Free.

### `synth_status()`

**Prototype**

```
int synth_status(int handle, struct synth_tune *st);
```

**Use**

Reads a tune's state, position and length, and never starts the service. Synth_Status.

### `synth_note()`

**Prototype**

```
int synth_note(int chan, int note, int velocity, int cs, int engine);
```

**On entry**

`chan` is 0 to 15, `note` is 0 to 127 and `velocity` is up to 127, where 0 ends the note. `cs` is its length in centiseconds; 0 means until it is ended.

**Use**

Plays a note now. Synth_Note.

### `synth_fe_engine_count()`

**Prototype**

```
int synth_fe_engine_count(void);
const char *synth_fe_engine_name(int part);
```

**On exit**

`synth_fe_engine_count()` returns 6, or 0 when the service is not running. `synth_fe_engine_name()` returns the part's name, `"ANALOG"` to `"PHASE"`, or 0 for a part outside 0 to 5 or when there is no service. The name is in a static buffer.

**Use**

Lists the Felucca engines. Synth_FEInfo.

### `synth_fe_param`

**Definition**

```
enum { SYNTH_ENGINE_FE = 3, SYNTH_ENGINE_FE_LAST = 8 };
struct synth_fe_param {
    char label[16];
    int min, max, def;
};
```

**Fields**

| Field | Meaning |
|---|---|
| `label` | The parameter's name, as the engine gives it |
| `min`, `max` | Its range |
| `def` | Its default |

### `synth_fe_params()`

**Prototype**

```
int synth_fe_params(int part, int index, struct synth_fe_param *out);
int synth_fe_param_get(int part, int index);
int synth_fe_param_set(int part, int index, int value);
```

**On entry**

*part* is 0 to 5, *index* is 0 to 12 and *value* is the value to set.

**On exit**

`synth_fe_params()` returns 1 with the parameter's label and range in *out*, or 0 when the part has no such parameter. `synth_fe_param_get()` returns the value, or -1 when it cannot be read. `synth_fe_param_set()` returns 0 or the service's error number.

**Use**

Reads and sets a Felucca engine's parameters. Setting one clears the part's preset. Synth_FEParam.

### `synth_fe_preset()`

**Prototype**

```
int synth_fe_preset_count(int part);
const char *synth_fe_preset_name(int part, int preset);
int synth_fe_preset(int part, int preset, int *was);
```

**On entry**

*part* is 0 to 5. For `synth_fe_preset()`, *preset* is the preset to load, or a negative number to read only.

**On exit**

`synth_fe_preset_count()` returns the number of the part's presets, or -1 with no service. `synth_fe_preset_name()` returns a preset's name in a static buffer, or 0 for none. `synth_fe_preset()` returns 0 or the service's error number, and sets *was*, if not null, to the part's preset before the call (-1 when it had none).

**Use**

Loads a preset into a Felucca engine, or reads which one it has. Synth_FEPreset.

### `synth_midi()`

**Prototype**

```
int synth_midi(const void *bytes, size_t n);
```

**Use**

Sends MIDI messages to the live General MIDI engine: note off and on, controllers, program changes and pitch bend. Running status carries from one call to the next. System messages are skipped. Synth_MIDI.

### `synth_chip_set()`

**Prototype**

```
int synth_chip_set(int chan, int what, int value);
```

**Use**

Sets the live chip's instrument. Synth_Chip.

### `synth_soundfont()`

**Prototype**

```
int synth_soundfont(const char *name, int *presets);
```

**On exit**

`*presets` receives the number of presets in the loaded SoundFont (0 if none is loaded).

**Use**

Loads a SoundFont, which is used from then on. With `name` NULL nothing is loaded. A SoundFont may be 512 MB. Synth_SoundFont.

### `synth_render()`

**Prototype**

```
int synth_render(int handle, const char *wav, int engine, unsigned *frames);
```

**Use**

Writes the tune to a WAV file (16-bit stereo at 48 kHz) without playing it, up to 600 s. `*frames` receives its length. Synth_Render.

### `synth_volume()`

**Prototype**

```
int synth_volume(int volume, int *was);
int synth_engine(int engine, int *was);
```

**Use**

Set the music's own volume, 0 to 256 (256 is full), which is applied before `soundd`'s level, and the default engine. A value of -1 only reads. Synth_Volume and Synth_Engine.

### `synth_play_file()`

**Prototype**

```
int synth_play_file(const char *name, int midi, int engine, int loop, int *handle);
```

**Use**

Loads and plays the command tune, replacing the one played this way before, as `*PlayABC` and `*PlayMIDI` do.

### `synth_now()`

**Prototype**

```
int synth_now(struct synth_playing *p);
```

**On exit**

0. With no service running, `p->handle` is 0.

**Use**

Reports what is playing. It never starts the service.

### `synth_error()`

**Prototype**

```
const char *synth_error(void);
```

**On exit**

The text of the last error.

### `synth_service_path()`

**Prototype**

```
void synth_service_path(char *out, size_t n);
void synth_state_path(char *out, size_t n);
```

**Use**

Return the service's socket, which exists while the service runs, and its state file. Both are empty when there is no private run directory.

### `synth_command()`

**Prototype**

```
int synth_command(const char *cmd, int argc, const char *const *argv, char *err, size_t n);
```

**On exit**

-1 if `cmd` is not one of the music commands, 0 if it succeeded, or 1 with the error's text in `err`.

**Use**

Runs a star command for the command line. `cmd` is the command in lower case and `argv` its arguments.

## The SWIs

### `Synth_Load` (&C03C0)

**On entry**

| R0 | Flags: bit 0 R1 is a file's name, else the tune in memory; bit 1 a MIDI file |
|---|---|
| R1 | The file's name, or the tune |
| R2 | The tune's length in bytes |

**On exit**

| R0 | The handle |
|---|---|

**ROSLIN**

The SWIs are BOX's, by number and register, answered by `libriscos/synth.c` for C, Mojo, the languages and BBC BASIC.

### `Synth_Play` (&C03C1)

**On entry**

| R0 | The handle |
|---|---|
| R1 | Flags: bit 0 loop |
| R2 | The engine |
| R3 | The tempo as a percentage (0: 100) |
| R4 | The volume, 0 to 127 (0: 127) |

### `Synth_Stop` (&C03C2)

**On entry**

| R0 | The handle, or 0 for every tune and the live notes |
|---|---|

### `Synth_Pause` (&C03C3)

**On entry**

| R0 | The handle |
|---|---|
| R1 | 1 to pause, 0 to resume |

### `Synth_Seek` (&C03C4)

**On entry**

| R0 | The handle |
|---|---|
| R1 | The tick |

### `Synth_Status` (&C03C5)

**On entry**

| R0 | The handle |
|---|---|

**On exit**

| R0 | Flags: 1 playing, 2 paused, 4 finished |
|---|---|
| R1 | The tick |
| R2 | The last tick |
| R3 | The position in centiseconds |
| R4 | The length in centiseconds |
| R5 | The engine |

### `Synth_Free` (&C03C6)

**On entry**

| R0 | The handle |
|---|---|

### `Synth_Note` (&C03C7)

**On entry**

| R0 | The channel |
|---|---|
| R1 | The note |
| R2 | The velocity; 0 ends the note |
| R3 | The length in centiseconds; 0 until ended |
| R4 | The engine |

### `Synth_MIDI` (&C03C8)

**On entry**

| R0 | A pointer to MIDI messages |
|---|---|
| R1 | Their length |

### `Synth_Chip` (&C03C9)

**On entry**

| R0 | The channel |
|---|---|
| R1 | The setting |
| R2 | The value |

### `Synth_SoundFont` (&C03CA)

**On entry**

| R0 | A pointer to a file's name, or 0 |
|---|---|

**On exit**

| R0 | The presets of the SoundFont loaded |
|---|---|

### `Synth_Render` (&C03CB)

**On entry**

| R0 | The handle |
|---|---|
| R1 | A pointer to a WAV file's name |
| R2 | The engine |

**On exit**

| R0 | The frames written |
|---|---|

**ROSLIN**

Writes at 48 kHz, whereas BOX writes at the system's rate.

### `Synth_Volume` (&C03CC)

**On entry**

| R0 | 0 to 256, or -1 to read |
|---|---|

**On exit**

| R0 | What it was |
|---|---|

### `Synth_Engine` (&C03CD)

**On entry**

| R0 | 1 or 2, or -1 to read |
|---|---|

**On exit**

| R0 | What it was |
|---|---|

### `Synth_FEInfo` (&C03CE)

**On exit**

| R0 | The number of Felucca engines: 6, or 0 with no service |
|---|---|

**Use**

The SWI for `synth_fe_engine_count()`. It is ROSLIN's own, and BOX's Synth block has no such SWI.

### `Synth_FEParam` (&C03CF)

**On entry**

| R0 | The part, 0 to 5 |
|---|---|
| R1 | The parameter, 0 to 12 |
| R2 | A value to set, or a negative number to read |

**On exit**

| R0 | The value |
|---|---|
| R1 | Its minimum |
| R2 | Its maximum |
| R3 | Its default |

**Use**

Sets a parameter when R2 is zero or more, which clears the part's preset, and reads it in either case. A parameter the part does not have returns the error "Synth: no such parameter". ROSLIN's own.

### `Synth_FEPreset` (&C03D0)

**On entry**

| R0 | The part, 0 to 5 |
|---|---|
| R1 | A preset to load, or a negative number to read |

**On exit**

| R0 | The number of the part's presets |
|---|---|
| R1 | The preset it had before, or -1 for none |

**Use**

Loads a preset, or reads the part's state. ROSLIN's own.

## The commands

### `*PlayABC`

**Syntax**

`*PlayABC <file> [-chip|-gm] [-loop]`

**Use**

Plays an ABC tune as the command tune. RISC OS has allocated no file type for ABC, so an ABC tune can be played with this command. !Music gives ABC files a type of ROSLIN's own, &A67.

### `*PlayMIDI`

**Syntax**

`*PlayMIDI <file> [-chip|-gm] [-loop]`

**Use**

Plays a MIDI file as the command tune. A MIDI file (&FD4) that no application has claimed runs `PlayMIDI %*0`.

### `*MusicStop`

**Syntax**

`*MusicStop`

**Use**

Stops every tune of the service. It never fails. It does not stop a game pane's music, which plays in another program.

### `*MusicStatus`

**Syntax**

`*MusicStatus`

**Use**

Lists each loaded tune, then the default engine, the volume, the SoundFont and the rate. With no service it prints "Nothing is loaded."

### `*MusicEngine`

**Syntax**

`*MusicEngine [chip|gm]`

**Use**

Sets or reads the default engine.

### `*SoundFont`

**Syntax**

`*SoundFont [<file>]`

**Use**

Loads a SoundFont, or with no argument the usual one, and prints how many presets it has.

### `*MusicRender`

**Syntax**

`*MusicRender <tune> <WAV file> [-chip|-gm]`

**Use**

Loads the tune, writes it to a WAV file, frees it, and prints the frames written.

## The service protocol

A request is a line. `load`, `cplay` and `midi` carry LEN bytes after the line, at most 64 MB. Each answer is one line: `ok` followed by any values, or `error HEX message`, where HEX is the error number in hexadecimal. A program uses the calls above, and the lines are given for tools.

### `load`

**Syntax**

`load FLAGS LEN NAME`, then LEN bytes

**Answer**

`ok H`

**Use**

Loads a tune into a free slot. FLAGS bit 1 marks a MIDI file.

### `cplay`

**Syntax**

`cplay MIDI ENGINE LOOP LEN NAME`, then LEN bytes

**Answer**

`ok H`

**Use**

Loads and plays this tune as the command tune, then frees the one before it. When every slot is full, the one before it is freed first.

### `play`

**Syntax**

`play H FLAGS ENGINE TEMPO VOLUME`

**Answer**

`ok`

### `stop`

**Syntax**

`stop H`, `pause H P`, `seek H TICK`, `free H`

**Answer**

`ok`

### `status`

**Syntax**

`status H`

**Answer**

`ok FLAGS TICK END CS LENGTHCS ENGINE`

### `note`

**Syntax**

`note CHAN NOTE VEL CS ENGINE`, `midi LEN` and LEN bytes, `chip CHAN WHAT VALUE`

**Answer**

`ok`

### `soundfont`

**Syntax**

`soundfont [PATH]`, `font`

**Answer**

`ok PRESETS`

**Use**

`font` loads the usual SoundFont if none is loaded.

### `render`

**Syntax**

`render H ENGINE PATH`

**Answer**

`ok FRAMES 48000`

### `volume`

**Syntax**

`volume N`, `engine N`

**Answer**

`ok WAS`

### `now`

**Syntax**

`now`

**Answer**

`ok H FLAGS CS LENGTHCS ENGINE WANTED FONT TITLE`

**Use**

FLAGS has bit 3 for looping as well as the others.

### `list`

**Syntax**

`list`

**Answer**

`ok LINES`: the lines of `*MusicStatus`, joined by `|`.

### `quit`

**Syntax**

`quit`

**Answer**

`ok`

**Use**

Ends the service.

## Application notes

### A note from BBC BASIC

```
SYS "Synth_Note",0,69,110,60
```

plays A above middle C on channel 0, velocity 110, for 60 cs, on the default engine.

### Variables

| Variable | Meaning |
|---|---|
| `ROSLIN_SYNTH` | The service's socket |
| `ROSLIN_SYNTH_BIN` | The service program; `roslin-synth` on `PATH` if unset |
| `ROSLIN_SYNTH_LOG` | The service's standard error; `/dev/null` by default |
| `ROSLIN_SOUNDFONT`, `SYNTH_SF2` | SoundFonts tried before `$ROSLIN_RES/Synth/GeneralUser.sf2` |
| `ROSLIN_RUN`, `TMPDIR` | The run directory |

### The game pane's chips

GamePane_Tune (&C0292), GamePane_Music (&C0293) and GamePane_Effect (&C0294) play on two of BOX's chips, which run in the program that owns the pane, with music on one and the five effects (0 shot, 1 explosion, 2 dive, 3 pick-up, 4 the player's end) on the other. The sound belongs to the pane and ends with it, and while the pane's window is closed the chips are halted. `*MusicStop` does not reach them.
