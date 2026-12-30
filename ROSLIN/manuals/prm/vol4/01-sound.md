# Sound

## Introduction and Overview

ROSLIN's sound is played by one process, `soundd`, which alone opens the machine's sound output. Everything a program plays reaches `soundd`, which mixes it 10 ms at a time at 48 kHz, applies the machine's level, and writes the result to the output. A program never opens the sound device.

A program plays sound in one of three ways:

| Way | For | Interface |
|---|---|---|
| A clip | A WAV file, played once, mixed with whatever else plays | `sound_play()` |
| A stream | Sound the program generates itself, written into a ring in shared memory | `sound_stream()` |
| Music | ABC tunes, MIDI files and notes, played by the music service | `riscos_synth.h` (see the chapter *The synthesiser*) |

The bell (VDU 7) plays a clip. The music service, `roslin-synth`, and the game pane's sound chips are themselves streams to `soundd`.

The C interface is `libriscos/riscos_sound.h`. `soundd` is `soundd/soundd.cpp`; `soundctl` sends it a request from the shell.

```mermaid
flowchart TD
    P[Programs]
    M[roslin-synth]
    G[Game pane chips]
    S[soundd]
    O[(Sound output)]
    P -->|play, stream| S
    M -->|ring| S
    G -->|ring| S
    S -->|mix and level| O
```

*The sound path*

## Technical details

### The socket

`soundd` listens on a Unix stream socket. The path is `$ROSLIN_SOUNDD` if it is set and not empty, otherwise `/tmp/roslin-soundd.sock`. The socket has mode 0600. A client of libriscos checks that the listener's user is root or its own effective user before it sends anything.

A request is one line ended by a newline. A request that `soundd` does not recognise, or that is not valid, is ignored. Only `get`, `sound` and `streams` have replies.

| Request | Reply | Effect |
|---|---|---|
| `play PATH`, preferably with a descriptor | none | Plays the WAV file open on the descriptor as a clip. With no descriptor, `soundd` opens PATH itself, and can read only what its own user may read |
| `stream OFFSET`, with a descriptor | none | Plays the ring whose header is at byte OFFSET of the buffer |
| `unstream` | none | Stops this client's ring |
| `level N` | none | Sets the level, 0 to 100 |
| `louder` | none | Adds 5 to the level, rounded down to a multiple of 5, and unmutes |
| `quieter` | none | Subtracts 5 from the level, rounded down to a multiple of 5 |
| `mute toggle`, `mute 0`, `mute 1` | none | Changes the mute |
| `get` | `level N mute M out WHAT` | The level, the mute and the output |
| `sound on`, `sound off` | none | The choice of sound on or off, obeyed only in choice mode |
| `sound` | `sound on`, `off` or `fixed`, then `out WHAT` | `fixed` means the output is fixed by the system's settings |
| `streams` | `streams N clips M held D`, then each ring's figures | What is playing, for tests |
| `quit` | none | Ends `soundd` |

`WHAT` is `none`, `file`, `CoreAudio`, or an ALSA device described as `card C device D (DRIVER), N channels of BITS at 48 kHz`, where `BITS` is `16 bits`, `24 bits in 32`, `24 bits in IEC 958` or `32 bits`. On an Apple Silicon Mac it may also be `the speakers, through beatdropd (period N)`.

The level, the mute and the choice are kept in `$ROSLIN_HOME/Choices/Sound`, as the lines `level N`, `mute M` and `sound on` or `sound off`. The level kept persists across boots. A new Home starts with sound on, at level 30.

### Clips

A clip is a RIFF WAVE file: a regular file of at most 64 MB, PCM, 16 bits a sample, mono or stereo (a file with more channels plays its first two), at any rate. `soundd` decodes each file once and keeps it in a cache of 64 entries. A file is known by its device, its inode, its size and the time it was written, so a file that changes is decoded again. At most four clips play at once.

### Streams and the ASND ring

A stream is a ring of 16-bit stereo frames in a buffer shared between the program and `soundd`, with a 64-byte header of sixteen little-endian words. The frames, left then right, start at byte 64 of the header.

| Word | Name | Written by | Meaning |
|---|---|---|---|
| 0 | magic | producer | &444E5341, the bytes `ASND`; written last |
| 1 | version | producer | 1 |
| 2 | rate | producer | Frames a second; 0 means 48000; at most 768000 |
| 3 | size | producer | The ring's size in frames, a power of two |
| 4 | write count | producer | Frames written since the ring began |
| 5 | read count | `soundd` | Frames played since the ring began |
| 6 | output rate | `soundd` | 48000 |
| 7 | underruns | `soundd` | One more for each 10 ms in which the ring was empty |
| 8 | gain | producer | 256 is full, and higher values count as 256 |
| 9 | device delay | `soundd` | The frames the device holds and has not yet played |
| 10 to 15 | | | Not used |

```mermaid
sequenceDiagram
    participant P as Producer
    participant S as soundd
    P->>P: shared buffer, header, magic last
    P->>S: stream OFFSET with the descriptor
    S->>S: seal, check, map
    loop every 10 ms
        P->>P: write frames, word 4
        S->>S: read frames, word 5
    end
    P->>S: close the connection
```

*Streaming to soundd*

On Linux the buffer must be memory that can be sealed (`memfd_create()` with `MFD_ALLOW_SEALING`). `soundd` adds `F_SEAL_SHRINK`, and refuses the stream if the seal does not hold, so that the program cannot shorten the buffer under it. OFFSET must be a multiple of 64. `soundd` reads the size once and never again.

A ring is empty when the write count less the read count is 0 or more than the size. `soundd` then counts an underrun and plays silence for that ring for 10 ms, but the ring is kept. A client has one ring, and a new `stream` replaces the old one. The ring plays until `unstream`, or until the client's connection closes.

A producer keeps the ring ahead of the read count by more than it may be held off the processor. The music service keeps 60 ms ahead, and adds 20 ms for each underrun up to 200 ms.

### Mixing and the level

Every 10 ms `soundd` mixes 480 frames, with each clip at its rate and each ring scaled by its gain. It then applies the master stage: 0 when muted, otherwise the level cubed divided by 1000000 (a level of 30 is about -31 dB, 50 about -18 dB). A sample above three quarters of the ceiling is bent towards the ceiling, 0.8913 of full scale (29205 in 16 bits), so that several loud sources together never clip.

### The output

`$ROSLIN_SOUND` chooses the output:

| Value | Output |
|---|---|
| `none` | Nothing; `soundd` keeps time by the clock |
| `file:PATH` | A 16-bit stereo WAV file at 48 kHz |
| `device` | The first ALSA device that opens (Linux), or CoreAudio (macOS). On a Raspberry Pi, as `hdmi` |
| `device:C,D` | ALSA card C, device D |
| `hdmi` | The sound of a monitor on HDMI or DisplayPort; with none, as `device`, and `soundd` looks for the monitor every 5 s. A Raspberry Pi has a card for each HDMI socket, and the first whose monitor takes sound is used. When that monitor goes, `soundd` moves to another that takes sound |
| `speakers` | An Apple Silicon Mac's speakers, and nothing else |
| `choice`, `choice:OUT` | The output, turned on and off by `sound on` and `sound off` |

roslin-init sets it from the kernel command line's `roslin.sound`, which is `choice` by default. `soundd` drives ALSA through the kernel's PCM calls. If the output is lost, it plays to nothing and tries again every 2 s. An Apple Silicon Mac's speakers are played through `beatdropd`, the program that protects them, and its headphones through ALSA. On the six speakers of an Intel Mac with a T2 chip the level is held at 70 of 100.

## The calls

### `sound_play()`

**Prototype**

```
int sound_play(const char *path);
```

**On entry**

`path` is a WAV file: 16-bit PCM, any rate, mono or stereo.

**On exit**

0 once the request is sent, or -1.

**Use**

Plays the file now, mixed with whatever else is playing. The process keeps one connection for its clips. A name that is empty or contains a control character is refused.

**Related calls**

`sound_beep()`

### `sound_stream()`

**Prototype**

```
int sound_stream(int fd, size_t offset);
void sound_unstream(int handle);
```

**On entry**

`fd` is the shared buffer, and `offset` is the position of the ring's header in it.

**On exit**

`sound_stream()` returns a handle, or -1.

**Use**

Plays the ring until `sound_unstream()`. Each stream has its own connection, which is the handle, and closing it ends the stream.

### `sound_ask()`

**Prototype**

```
int sound_ask(const char *line, char *answer, size_t size);
```

**On entry**

`line` is a request ("level 40", "sound on"). `answer` is a buffer for the reply, or NULL.

**On exit**

0, or -1 if there is no `soundd` or no reply in half a second. With `answer`, its one-line reply, without the newline: "get" replies `level N mute M out WHAT` and "sound" replies `sound on|off|fixed out WHAT`.

**Use**

Sends `soundd` a request, for a program that shows or sets the level.

### `sound_beep()`

**Prototype**

```
int sound_beep(void);
```

**On exit**

0, or -1 (also when `$ROSLIN_RES` is not set).

**Use**

Sounds the bell by playing `$ROSLIN_RES/Sounds/Beep.wav`. VDU 7 and the task window's bell call it.

## Application notes

### soundctl

```
soundctl get | sound | sound on | sound off | streams | level N | louder | quieter | mute 1|0|toggle | play PATH
```

`soundctl` sends `soundd` one request from the shell and prints any reply, waiting up to 2 s. It exits with 0 on success, 1 on failure and 2 for wrong usage. On Linux, `soundctl listen C,D CxB SECONDS FILE` records from a capture device into a WAV file, for tests.

### Variables

| Variable | Meaning |
|---|---|
| `ROSLIN_SOUNDD` | `soundd`'s socket; `/tmp/roslin-soundd.sock` by default |
| `ROSLIN_SOUND` | The output (see *The output*) |
| `ROSLIN_SOUND_START_LEVEL` | A level that replaces the kept one (the tests use it); the kept level persists across boots, and a new Home starts on at 30% |
| `ROSLIN_SOUND_FRAME` | Forces an ALSA frame of C channels of B bits: `CxB`, or `CxBt2` for the order of channels of a Mac with a T2 chip |
| `ROSLIN_RES` | The directory that contains the bell's `Sounds/Beep.wav` |

### Limits

| What | Limit |
|---|---|
| Mixing | 48000 Hz stereo, 480 frames (10 ms) at a time |
| Clips at once | 4 |
| WAV file | 64 MB |
| Clients | 64 |
| A request line | 8192 bytes |

### Traps

- With no `soundd` running, the calls return -1 and nothing is played. A program should carry on.
- Write the ring's magic last, after the rest of the header.
- A ring left empty is not removed, so its owner must `unstream` or close.
