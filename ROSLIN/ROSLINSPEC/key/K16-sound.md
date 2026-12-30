# K16 Sound: soundd, the synthesiser and sound for programs

This component is ROSLIN's sound system. It consists of three programs and three client layers in libriscos. [soundd](../glossary.md#s) is the only process that opens the machine's sound output, and it mixes everything that programs play. `roslin-synth`, the [music service](../glossary.md#m), plays ABC and MIDI tunes on BOX's Synth core and hands its sound to soundd. The game pane's two sound chips run inside the program that uses them and also hand their sound to soundd. `soundctl` is a command-line client of soundd.

## 1. Purpose

This document specifies how ROSLIN plays sound. It describes the sound service soundd, its socket protocol, its mixer, its master stage and its outputs. It describes the music service `roslin-synth`, its request protocol, its tune slots and its live engines. It describes the libriscos interfaces through which programs play sound: the C calls, the Synth SWIs, the music star commands and the game pane's chips. It also describes the shell tool `soundctl`.

The reader is assumed to know Linux and C. Terms that come from RISC OS are explained where they first appear or are linked to the [glossary](../glossary.md).

These terms are used throughout the document:

- [BOX](../glossary.md#b) is a sister project that runs RISC OS, translated to C, as one Linux process. ROSLIN compiles several of its sound sources unchanged, including the game pane's sound chips and the Synth core.
- ABC is a plain-text notation for tunes. A Standard MIDI File is the usual binary file format for MIDI, the protocol of note-on, note-off and controller messages that electronic instruments exchange.
- General MIDI is the standard set of 128 instruments for MIDI. A SoundFont is a file of sampled instruments in the SF2 format, and TinySoundFont is a single-header C library that plays one.
- The chip engine is a software model of a simple sound chip, played through registers. The General MIDI engine plays a SoundFont.
- A [SWI](../glossary.md#s) is RISC OS's system call. A star command is a command typed at the RISC OS command line, whose name is written with a leading `*`.
- CoreAudio is macOS's audio system. ALSA is the Linux kernel's sound driver interface. dBFS is decibels relative to full scale, so -1 dBFS is a peak just below the largest sample value.
- `AppleT2x6` is the ALSA driver of the six built-in speakers of Intel Macs with Apple's T2 chip.

## 2. Scope and context

The component has these parts:

- **soundd** (`soundd/soundd.cpp`). It owns the output. It plays WAV files, which it calls clips, and shared-memory rings, which it calls streams. It mixes them 10 ms at a time at 48 kHz and writes the result to CoreAudio on macOS, to an ALSA device on Linux, to the speaker-safety daemon `beatdropd` on an Apple Silicon Mac, to a WAV file, or to nothing.
- **The music service** (`synth/roslin-synth.c`). It compiles BOX's Synth core unchanged: scores from ABC and Standard MIDI Files, a chip engine, a General MIDI engine that plays a SoundFont through TinySoundFont, and a player. It adds the six Felucca engines (`synth/felucca.c`). It holds up to eight tunes, a live chip, a live General MIDI engine and one live engine for each Felucca part. It renders into its own ring, which soundd mixes.
- **The soundd client** (`libriscos/riscos_sound.h`, `libriscos/sound.cpp`). Programs call `sound_play()`, `sound_stream()`, `sound_unstream()`, `sound_ask()` and `sound_beep()`.
- **The music client** (`libriscos/riscos_synth.h`, `libriscos/synth.c`). It provides the typed `synth_*` calls, the Synth SWIs `&C03C0` to `&C03D0`, and the seven music star commands. It starts the music service on demand.
- **The game pane's chips** (`libriscos/gamepane_sound.h`, `libriscos/gamepane_sound.c`). They run BOX's game-pane sound code inside the calling program for the SWIs GamePane_Tune, GamePane_Music and GamePane_Effect.
- **soundctl** (`tools/soundctl.cpp`). It sends soundd one request from the shell. On Linux it can also record an ALSA capture device to a WAV file for tests.

The game pane itself, its window and its SWI table belong to [the game pane](../minor/M07-gamepane.md). !Music, which decodes audio files and streams them to soundd through its own engine, belongs to [music](../minor/M12-music.md). The user's controls for the level belong to [Appearance and Display](../minor/M02-appearance-display.md) and to [the desktop gadgets](../minor/M13-gadgets.md).

```mermaid
flowchart TD
    Init["roslin-init"]
    Keys["Volume keys, init/machine.c"]
    Prefs["Appearance and Battery"]
    Prog["A program, linked with libriscos"]
    SoundC["soundd client, sound.cpp"]
    SynthC["music client, synth.c"]
    Gps["game pane chips, gamepane_sound.c"]
    Synth["roslin-synth"]
    Soundd["soundd"]
    Ctl["soundctl"]
    Out["CoreAudio, ALSA device, beatdropd, WAV file or nothing"]
    Init -- "starts and restarts" --> Soundd
    Keys -- "louder, quieter, mute" --> Soundd
    Prefs -- "level, mute, sound on or off" --> Soundd
    Prog --> SoundC
    Prog --> SynthC
    Prog --> Gps
    SoundC -- "play, stream" --> Soundd
    Gps -- "ASND ring" --> Soundd
    SynthC -- "requests and tunes" --> Synth
    Synth -- "ASND ring" --> Soundd
    Ctl -- "one request" --> Soundd
    Soundd --> Out
```

## 3. Responsibilities

The component is responsible for these things:

- Owning the machine's single sound output, so that no other ROSLIN program opens a sound device.
- Mixing up to four clips and any number of rings into one 48 kHz stereo bus every 10 ms.
- Applying the machine's level and mute, and keeping every peak below -1 dBFS.
- Choosing, opening, pacing and recovering the output, and playing to nothing while the output is lost.
- Keeping the level, the mute and the user's choice of sound on or off in `$ROSLIN_HOME/Choices/Sound`.
- Serving a line protocol on a Unix stream socket, including the passing of shared buffers as descriptors.
- Holding music tunes in a long-lived service, so that a tune outlives the program that started it.
- Giving programs the C calls, the Synth SWIs and the music star commands.
- Running the game pane's music and effects chips inside the program, silent while the pane's window is closed.
- Giving the shell and the tests a client of soundd and a way to capture what a device received.

## 4. Requirements

The requirements trace to the [high-level design requirements](../01-high-level-design.md#3-design-requirements) where one applies.

| Id | Requirement | Traces to |
|----|-------------|-----------|
| K16-R01 | soundd shall be the only ROSLIN process that opens a sound output device. | HLD-R18 |
| K16-R02 | The music service and the game pane's chips shall play only through rings that soundd mixes. | HLD-R18 |
| K16-R03 | soundd shall mix all clips and streams into one stereo bus at 48000 frames a second, in chunks of 480 frames. | - |
| K16-R04 | soundd shall apply a gain equal to the cube of the effective level, where the effective level is the lesser of the level and the output's highest allowed level. | - |
| K16-R05 | soundd shall never write a sample whose magnitude exceeds 0.8913 of full scale. | - |
| K16-R06 | soundd shall play at most four clips at once, and a fifth clip shall replace the oldest. | - |
| K16-R07 | soundd shall accept a WAV file only if it is a regular file of at most 64 MB in 16-bit PCM. | - |
| K16-R08 | On Linux, soundd shall refuse a stream whose buffer cannot be sealed against shrinking. | HLD-R04 |
| K16-R09 | soundd shall read a ring only within the size that it validated when the stream began. | HLD-R04 |
| K16-R10 | soundd shall write only the read count, the output rate, the underrun count and the device delay of a ring's header. | HLD-R02 |
| K16-R11 | soundd shall stop playing a client's ring when that client sends `unstream`, sends a new `stream`, or closes its connection. | HLD-R04 |
| K16-R12 | soundd shall serve clients within 2000 ms of starting, even when the first open of its output does not return. | - |
| K16-R13 | soundd shall play to nothing when its output is lost and shall try to open it again every 2 s. A first open that gives nothing, or a `sound on` whose open fails, shall play to nothing and is not tried again. | - |
| K16-R14 | soundd shall keep the level and the mute in `$ROSLIN_HOME/Choices/Sound` when `$ROSLIN_HOME` is set and its output is not a file. | - |
| K16-R15 | soundd shall obey `sound on` and `sound off` only when `$ROSLIN_SOUND` begins with `choice`. | - |
| K16-R16 | soundd shall create its socket with mode 0600. | - |
| K16-R17 | soundd shall accept at most 64 clients and shall drop a client whose unterminated line exceeds 8192 bytes. | HLD-R07 |
| K16-R18 | The libriscos clients shall refuse a listener whose user is neither root nor the client's effective user. soundd's client shall also accept a listener that is seen as the overflow user, if the socket file is the client's own and lies in a directory that is sticky or that no other user may write. | - |
| K16-R19 | `sound_play()` shall refuse a name that contains a character below space. | - |
| K16-R20 | On an ALSA device, soundd shall cap the effective level at 70 when the card's driver is `AppleT2x6`. | - |
| K16-R21 | soundd shall never play to the ALSA loopback card unless it is named with `device:C,D`. | - |
| K16-R22 | The music service shall listen only in a directory that is owned by its user, is not a link, and is not writable by group or others. | - |
| K16-R23 | Only one music service shall listen on a given socket name. | - |
| K16-R24 | The music client shall start the music service only for calls that change state, and never for calls that only read it. | - |
| K16-R25 | A tune held by the music service shall keep playing after the program that started it has ended. | HLD-R01 |
| K16-R26 | The music service shall hold at most eight tunes, and handles shall be the numbers 1 to 8. | - |
| K16-R27 | An engine taken away while it sounds shall be faded out over 960 frames before it is destroyed, except when its SoundFont is replaced. | - |
| K16-R28 | When no SoundFont can be found, the music service shall play General MIDI tunes and notes on the chip engine. | - |
| K16-R29 | The music service shall write its state file only through a new file created with `O_EXCL` and `O_NOFOLLOW` at mode 0600 and renamed into place. | - |
| K16-R30 | The music service shall raise its ring's lead by 960 frames after each underrun that soundd reports, up to 9600 frames, and lower it by 480 frames a second after 2 s without one, down to 2880 frames. | - |
| K16-R31 | The music service shall end when soundd has been absent for more than 1 s and nothing is active, or when soundd has been absent for more than 5 s. | - |
| K16-R32 | A Synth SWI that needs the music service and cannot reach it shall report error `&C03C3`, except Synth_Status, which shall report `&C03C0`. | HLD-R14 |
| K16-R33 | The game pane's chips shall stand still and be silent while the pane's window is closed, and shall continue from the same place when it opens. | - |
| K16-R34 | The game pane's sound shall fade over 480 frames whenever it starts or stops. | - |
| K16-R35 | The game pane's ring shall be taken from soundd after 100 chunks of silence. | - |
| K16-R36 | soundd, `soundctl` and the music service shall build as static musl programs for `aarch64` and `x86_64` Linux and also for the Mac host. | HLD-R27 |
| K16-R37 | The suites that test this component shall be named in `tests/suites.tab` and shall make no audible sound. | HLD-R28 |
| K16-R38 | roslin-synth shall provide the Felucca engines as numbers 3 to 8, playable by Synth_Note and renderable by Synth_Render like the chip and General MIDI, each with eight parameters of its own, the envelope's four and its filter type where it has one, and its presets, kept per part for the service's life. | |
| K16-R39 | Synth_FEParam shall set a parameter when its R2 is zero or more and read it otherwise, giving the value, its minimum, maximum and default, and a parameter set by hand shall clear the part's preset. | |
| K16-R40 | Synth_FEPreset shall set a preset when its R1 is zero or more and read the part's state otherwise, giving the preset count and the one before. | |
| K16-R41 | The Felucca engines shall render deterministically: the same tune, part, preset and parameters give the same samples every time (checked as bytes, with nothing audible). | |
| K16-R42 | soundd shall give what it plays only on a connection that roslin-init sent it over their own socket, and to no client of its public socket. | HLD-R33 |
| K16-R43 | soundd shall never open the sound card of an Apple Silicon Mac's speakers (the driver `macaudio`), and shall play them only through `beatdropd`. | - |
| K16-R44 | On an Apple Silicon Mac, soundd shall move its sound between the headphones and the speakers as the headphones go in and out. | - |
| K16-R45 | On a Raspberry Pi, soundd shall play to the HDMI socket whose monitor takes sound, in IEC 958 subframes, and shall look every 5 s whether that monitor has gone and another is there. | - |

## 5. Interfaces provided

### 5.1 The soundd socket

soundd listens on a Unix stream socket. The path is `$ROSLIN_SOUNDD` when it is set and not empty, and otherwise `/tmp/roslin-soundd.sock`. soundd unlinks the path, then binds and listens with a backlog of 16 under a umask of 077, so the socket has mode 0600. With `$ROSLIN_SOUNDD_FD` set it makes none: that descriptor is the socket, already listening, which roslin-init made and keeps. The kernel names the caller of `listen()`, root, as the listener, so clients that accept only root or themselves still do.

A request is one line that ends in a newline. soundd reads with `recvmsg()`, and a descriptor that arrives with `SCM_RIGHTS` goes with the first line of that read only. soundd closes any descriptor that no request used. soundd ignores a request that it does not know or that is not valid, including a `stream` request that arrives without a descriptor. Only `get`, `streams` and `sound` have replies.

| Request | Reply | Effect |
|---------|-------|--------|
| `play PATH` | none | Plays a WAV file as a clip: the file whose descriptor comes with the request, or without one the file at `PATH`. |
| `stream OFFSET`, with a descriptor | none | Plays the ASND ring whose header is at byte `OFFSET` of the buffer. |
| `unstream` | none | Stops this client's ring and unmaps its buffer. |
| `level N` | none | Sets the level to `N`, clamped to 0 to 100. |
| `louder` | none | Adds 5 to the level, rounds down to a multiple of 5, clamps, and unmutes. |
| `quieter` | none | Takes 5 from the level, rounds down to a multiple of 5, and clamps. |
| `mute toggle`, `mute 0`, `mute 1` | none | `toggle` flips the mute, `0` unmutes, and any other value mutes. |
| `get` | `level N mute M out WHAT` | Reports the level, the mute and the output. |
| `sound on`, `sound off` | none | Sets the user's choice. It is obeyed only in choice mode. |
| `sound` | `sound on\|off\|fixed out WHAT` | `fixed` means that the output is not chosen by the user. |
| `streams` | `streams N clips M held D`, then `; rate R queued Q read RD underruns U` for each ring | Reports what is playing. It is used by tests. |
| `quit` | none | Ends soundd. |
| `monitor` | none | With a descriptor of a ring (`proto/soundmon.h`). soundd writes its mix there, 10 ms at a time, from before the level and the mute, until the connection closes. Obeyed only on a connection that came over `ROSLIN_SOUNDD_CONTROL_FD`, which obeys nothing else, and is closed if the ring is no good. |

`level`, `louder`, `quieter` and `mute` save the choices file at once. `sound on` and `sound off` save it when they are obeyed.

`WHAT` is `none`, `file`, `CoreAudio`, or a description of an ALSA device in the form `card C device D (DRIVER), N channels of 16 bits at 48 kHz`. `DRIVER` is `?` when `/proc/asound/cards` does not name it. A device with one channel says `1 channel`. The sample part is `16 bits`, `24 bits in 32`, `32 bits` or `24 bits in IEC 958`. An Apple Silicon Mac's speakers are `the speakers, through beatdropd (period N)`.

### 5.2 Clips

`play PATH` reads a RIFF WAVE file. The file must be a regular file of at most 64 MB. Its format must be 1 (PCM) with 16 bits a sample. A mono file plays its sample on both sides. A file with more than two channels plays its first two. The rate may be any from 1 to 2147483647.

soundd caches each decoded file by its device, its inode, its size and its time of change, so a file that has changed is read again. It clears the cache when the cache holds 64 entries and a new file is to be added. It plays a copy of the cached clip, so clearing the cache does not affect clips that are playing. A file that cannot be played gives a line on standard error and no reply.

### 5.3 The ASND ring

An [ASND ring](../glossary.md#a) is a ring of 16-bit stereo frames in a shared buffer, with a 64-byte header of sixteen little-endian 32-bit words. Frames are interleaved left and right and start at byte 64 of the header.

| Word | Name | Written by | Meaning |
|------|------|------------|---------|
| 0 | magic | producer | `0x444E5341`, the bytes `ASND`. The producer writes it last. |
| 1 | version | producer | 1. |
| 2 | rate | producer | Frames a second. 0 means 48000. soundd caps it at 768000. |
| 3 | size | producer | The ring's size in frames. It must be a non-zero power of two. |
| 4 | write count | producer | Frames written since the ring began. |
| 5 | read count | soundd | Frames consumed since the ring began. |
| 6 | output rate | soundd | 48000. |
| 7 | underruns | soundd | One more each 10 ms chunk in which soundd finds the ring empty. |
| 8 | gain | producer | 256 is full. soundd caps higher values at 256. |
| 9 | device delay | soundd | The frames that the device holds and has not yet played. |
| 10 to 15 | - | - | Unused. |

soundd validates a stream in this order:

1. On Linux it adds `F_SEAL_SHRINK` to the descriptor and refuses the stream if `F_GET_SEALS` does not then report that seal.
2. It requires that `OFFSET` is a multiple of 64 and that the 64-byte header lies inside the file.
3. It maps the whole file shared, for reading and writing.
4. It requires that word 0 is the magic, word 1 is 1, word 3 is a non-zero power of two, and the frames that word 3 gives end within the file.
5. It records the size from word 3 and never reads that word again.

A client has one ring at a time. A new `stream` request drops the client's previous ring before it checks the new one, so a stream that is refused leaves the client with none. The ring plays until `unstream` or until the client's connection closes.

soundd treats the ring as empty when the write count minus the read count is 0 or exceeds the size. It then adds one to the underrun count and leaves the rest of that 10 ms chunk silent for this ring. It does not remove the ring.

### 5.4 The soundd client in libriscos

`libriscos/riscos_sound.h` declares these calls.

| Call | Behaviour |
|------|-----------|
| `int sound_play(const char *path)` | Opens the file and sends `play PATH` with its descriptor, on one connection that the process keeps. It refuses an empty name and a name with a character below space. If the send fails, it reconnects and tries once more. It returns 0 when the request is sent, and otherwise -1. |
| `int sound_stream(int fd, size_t offset)` | Opens a new connection, sends `stream OFFSET` with `fd`, and returns the connection as the handle, or -1. |
| `void sound_unstream(int handle)` | Closes the handle, which ends the stream. |
| `int sound_ask(const char *line, char *answer, size_t size)` | Opens a new connection and sends `line`. With an answer buffer, it waits for one reply line, polling 500 ms at a time, and strips the newline. It returns 0, or -1 when there is no soundd or no reply. |
| `int sound_beep(void)` | Plays `$ROSLIN_RES/Sounds/Beep.wav` through `sound_play()`. It returns -1 when `$ROSLIN_RES` is not set. |

Every connection is close-on-exec. After connecting, the client reads the listener's user with `SO_PEERCRED` on Linux or `getpeereid()` on macOS. It closes the connection unless that user is root or the client's effective user. A program that runs in a user namespace of its own, as [the game pane's](../minor/M07-gamepane.md) do, sees root as the overflow user. It accepts such a listener only when the socket file is its own user's and lies in a directory that is sticky or that no other user may write. With no soundd, nothing is played and the calls return -1.

### 5.5 The music service socket

The music service listens on a Unix stream socket at the path that `rl_synth_path()` in `proto/rundir.h` gives. The path is chosen in this order:

1. `$ROSLIN_SYNTH`, when it is set and not empty.
2. Otherwise a name made from soundd's socket path. A path ending in `soundd.sock` ends in `synth.sock` instead. Any other path has `.synth` added.
3. If the directory that holds that name is private to the user, the name is used there. A private directory is one that `lstat()` shows to be a directory, owned by the effective user, and not writable by group or others.
4. Otherwise the last part of the name is used in the user's [run directory](#72-the-run-directory).

The machine's soundd socket `/tmp/roslin-soundd.sock` therefore gives `roslin-synth.sock` in the run directory, because `/tmp` is never private. For root that is `/run/roslin/roslin-synth.sock`.

A request is a line. The requests `load`, `cplay` and `midi` carry `LEN` bytes after the line, at most 64 MB. A `LEN` that is negative or over 64 MB makes the service drop the connection. The service reads at most 2047 bytes of a request line and leaves out the rest of a longer one. Each answer is one line: `ok` followed by any values, or `error HEX message`, where `HEX` is a RISC OS error number in hexadecimal.

| Request | Answer | Effect |
|---------|--------|--------|
| `load FLAGS LEN NAME` | `ok H` | Loads a tune into a free slot. Bit 1 of `FLAGS` marks a MIDI file. |
| `cplay MIDI ENGINE LOOP LEN NAME` | `ok H` | Loads and plays a tune, then frees the previous command tune. |
| `play H FLAGS ENGINE TEMPO VOLUME` | `ok` | Plays a loaded tune. Bit 0 of `FLAGS` loops it. |
| `stop H` | `ok` | Stops a tune. `stop 0` stops every tune, the live chip and the live General MIDI engine, and cancels every pending note-off. |
| `pause H P` | `ok` | Pauses the tune when `P` is not 0, and resumes it otherwise. |
| `seek H TICK` | `ok` | Moves a tune that has been played to `TICK`. |
| `status H` | `ok FLAGS TICK END CS LENGTHCS ENGINE` | Reports a tune's state, position and length. |
| `free H` | `ok` | Frees a slot. |
| `note CHAN NOTE VEL CS ENGINE` | `ok` | Plays a live note, on a Felucca engine when `ENGINE` is 3 to 8. |
| `midi LEN` | `ok` | Sends MIDI channel messages to the live General MIDI engine. |
| `chip CHAN WHAT VALUE` | `ok` | Sets a register of the live chip engine. |
| `soundfont [PATH]` | `ok PRESETS` | Loads a SoundFont, or reports the presets of the loaded one. |
| `font` | `ok PRESETS` | Loads the usual SoundFont if none is loaded. |
| `render H ENGINE PATH` | `ok FRAMES 48000` | Renders a tune to a WAV file. |
| `feinfo` | `ok 6 NAMES` | The Felucca engines' count and names. |
| `feparams PART` | `ok LABEL:MIN:MAX:DEFAULT:UNIT,...` | The parameters that a part has. |
| `feget PART INDEX` | `ok VALUE` | Reads a parameter. |
| `feset PART INDEX VALUE` | `ok` | Sets a parameter. |
| `fepresets PART` | `ok N NAMES` | A part's presets, their names divided by `;`. |
| `fepreset PART PRESET` | `ok WAS` | Sets a preset and answers the one before. |
| `festate PART` | `ok PRESET` | Reads the preset that is set, or -1. |
| `volume N` | `ok WAS` | Sets the master music volume. A negative value only reads it. |
| `engine N` | `ok WAS` | Sets the default engine to 1 or 2. Any other value only reads it. |
| `now` | `ok H FLAGS CS LENGTHCS ENGINE WANTED FONT TITLE` | Reports the tune that a player shows. |
| `list` | `ok LINES` | Reports the lines of `*MusicStatus`, joined by `\|`. |
| `quit` | `ok` | Ends the service. |

Any other request gets `error C03C5`.

In `status` and `now`, `FLAGS` has bit 0 for playing, bit 1 for paused and bit 2 for finished. `now` adds bit 3 for looping. `CS` and `LENGTHCS` are centiseconds at the tune's tempo. `ENGINE` is 0 when the tune has no engine yet. `WANTED` is the engine that was asked for. `FONT` is 1 when a SoundFont is loaded. The tune that `now` shows is the command tune while its slot is in use, and otherwise the tune last played. With no tune to show, `now` answers `ok 0 0 0 0 0 0 FONT` followed by a space.

The `list` answer has one line for each loaded tune in the form `N  STATUS ENGINE S.CC of S.CC s  E events  TITLE`. `STATUS` is `loaded`, `paused`, `playing` or `stopped`. `ENGINE` is `chip`, `gm`, or empty for a tune that has not been played. With no tune loaded, the first line is `Nothing is loaded.`. A last line gives the default engine, the volume out of 256, whether a SoundFont is loaded, not loaded or not installed, its presets, and the rate of 48000 Hz. When no SoundFont can be found, a further line says that General MIDI is played by the chip.

### 5.6 The state file

The music service keeps a state file beside its socket, at the socket's path with `.state` added. The file holds one line, `SERIAL HANDLE FLAGS TITLE`. `HANDLE` is the tune that `now` reports, or 0. `FLAGS` are the flags that `now` reports. `SERIAL` grows by one each time the file is written. The service writes the file only when the handle, the flags, the title or the presence of a SoundFont changes, so the position alone never rewrites it. The file does not exist while the service is not running. A player can watch the file with `stat()` instead of asking the service. `synth_state_path()` gives the file's path, and gives an empty string when there is no run directory.

### 5.7 The music client in libriscos

`libriscos/riscos_synth.h` declares the typed calls. Each returns 0, a RISC OS error number, or -1 when there is no service. `synth_error()` gives the text of the last error.

| Call | Request |
|------|---------|
| `synth_load_file(name, midi, &handle)` | Reads the file, then `load`. |
| `synth_load_memory(data, n, midi, title, &handle)` | `load` with the bytes given. |
| `synth_play_file(name, midi, engine, loop, &handle)` | Reads the file, then `cplay`. |
| `synth_play(handle, loop, engine, tempo, volume)` | `play`. |
| `synth_stop(handle)` | `stop`. With handle 0 and no service it returns 0. |
| `synth_pause(handle, paused)`, `synth_seek(handle, tick)`, `synth_free(handle)` | `pause`, `seek`, `free`. |
| `synth_status(handle, &tune)` | `status`. With no service it returns `&C03C0`. |
| `synth_note(chan, note, velocity, cs, engine)` | `note`. |
| `synth_midi(bytes, n)` | `midi`. |
| `synth_chip_set(chan, what, value)` | `chip`. |
| `synth_soundfont(name, &presets)` | `soundfont`. With no name and no service it returns 0 presets. |
| `synth_render(handle, wav, engine, &frames)` | `render`. |
| `synth_volume(volume, &was)`, `synth_engine(engine, &was)` | `volume`, `engine`. A read with no service gives 256 and 1. |
| `synth_fe_engine_count()`, `synth_fe_engine_name(part)` | `feinfo`. |
| `synth_fe_params(part, index, &param)` | `feparams`. |
| `synth_fe_param_get(part, index)`, `synth_fe_param_set(part, index, value)` | `feget`, `feset`. |
| `synth_fe_preset_count(part)`, `synth_fe_preset_name(part, preset)` | `fepresets`. |
| `synth_fe_preset(part, preset, &was)` | `fepreset`, or `festate` when `preset` is negative. |
| `synth_now(&playing)` | `now`. With no service it gives handle 0 and returns 0. |
| `synth_service_path()`, `synth_state_path()` | The socket's and the state file's paths. |
| `synth_command(cmd, argc, argv, err, n)` | Runs a music star command. |

The engine values are `SYNTH_ENGINE_DEFAULT` 0, `SYNTH_ENGINE_CHIP` 1, `SYNTH_ENGINE_GM` 2 and, for the Felucca engines, `SYNTH_ENGINE_FE` 3 to `SYNTH_ENGINE_FE_LAST` 8. The flag values are `PLAYING` 1, `PAUSED` 2, `FINISHED` 4 and `LOOPING` 8.

`synth_load_file()`, `synth_play_file()` and `synth_soundfont()` turn a RISC OS name into a host path with `ro_file_path()` and use the name as it is when that fails. `synth_render()` uses `ro_host_path()` in the same way. The client reads a tune's file itself and sends the bytes, with the host path as the tune's name. The client replaces each control character in a name with a space, because a request is one line.

The client reports these errors itself:

- An empty file name gives `&C03C1`.
- A file that is not found, or is not a regular file, gives `&D6` with the text `File 'NAME' not found`.
- A file over 64 MB gives `&C03C3`.
- A file that cannot be read in full gives `&C03C1`.
- `synth_render()` with no WAV file name gives `&C03C5`.
- A request line over 2046 characters, or one that still holds a control character, gives `&C03C5`.

### 5.8 The Synth SWIs

A [SWI](../glossary.md#s) is RISC OS's system call. ROSLIN answers these in the calling process through the dispatch table of [the SWI layer](K05-swi-layer.md#5-interfaces-provided). The handlers are the `syn_swi_*` functions in `libriscos/synth.c`.

| SWI | Number | Entry | Exit |
|-----|--------|-------|------|
| Synth_Load | `&C03C0` | R0 flags: bit 0 means R1 is a file name, otherwise R1 points to the tune and R2 is its length. Bit 1 marks MIDI. A null R1 for a tune in memory gives `&C03C1`. | R0 handle |
| Synth_Play | `&C03C1` | R0 handle, R1 bit 0 loop, R2 engine, R3 tempo in per cent, R4 volume 0 to 127 | - |
| Synth_Stop | `&C03C2` | R0 handle, or 0 for everything | - |
| Synth_Pause | `&C03C3` | R0 handle, R1 non-zero to pause | - |
| Synth_Seek | `&C03C4` | R0 handle, R1 tick | - |
| Synth_Status | `&C03C5` | R0 handle | R0 flags, R1 tick, R2 end, R3 centiseconds, R4 length in centiseconds, R5 engine |
| Synth_Free | `&C03C6` | R0 handle | - |
| Synth_Note | `&C03C7` | R0 channel, R1 note, R2 velocity, R3 centiseconds, R4 engine | - |
| Synth_MIDI | `&C03C8` | R0 pointer, R1 length. A null pointer or a zero length does nothing. | - |
| Synth_Chip | `&C03C9` | R0 channel, R1 register, R2 value | - |
| Synth_SoundFont | `&C03CA` | R0 file name, or 0 | R0 presets |
| Synth_Render | `&C03CB` | R0 handle, R1 WAV file name, R2 engine | R0 frames |
| Synth_Volume | `&C03CC` | R0 volume, or a negative value to read | R0 previous volume |
| Synth_Engine | `&C03CD` | R0 1 or 2, any other value reads | R0 previous engine |
| Synth_FEInfo | `&C03CE` | - | R0 the count of Felucca engines (6) |
| Synth_FEParam | `&C03CF` | R0 part 0 to 5, R1 parameter 0 to 12, R2 a value to set, or negative to read | R0 the value, R1 minimum, R2 maximum, R3 default |
| Synth_FEPreset | `&C03D0` | R0 part, R1 a preset to set, or negative to read | R0 the preset count, R1 the one before |

The Felucca engines (T7) are engine numbers 3 to 8 for Synth_Note's and Synth_Render's R4/R2: ANALOG, LOFI, TRIO, WHEEL, NOISE and PHASE, the six of the MIT-licensed Felucca-Engines (synth/vendor/felucca, pinned in synth/vendor/PINS), played by a clean-room host in the service (synth/felucca.c). Each is one part of eight parameters of its own (0 to 7), the amplitude envelope's attack, decay, sustain and release (8 to 11) and, where it has one, the filter type (12), all whole numbers in the range the parameter says, and each has its presets: Synth_FEParam sets and reads one parameter, Synth_FEPreset a preset. A parameter set by hand clears the part's preset, as a knob turned does. The engines are fixed-point and deterministic: the same tune, part and parameters always render the same bytes.

A string from a register ends at any control character, as RISC OS strings do. A handler returns the service's error number with its text. An absent service is reported as `&C03C3`, except by Synth_Status, which reports `&C03C0` because no service means no tunes. The calls that only read, such as Synth_Stop with R0 = 0, Synth_SoundFont with R0 = 0, and the reads of Synth_Volume and Synth_Engine, succeed with no service and return the service's starting values: 0 presets, volume 256 and engine 1.

### 5.9 The music star commands

A star command is a RISC OS command-line command. The command table in `libriscos/commands.cpp` sends these to `oscmd_synth()` in `libriscos/os.cpp`, which lower-cases the name and calls `synth_command()`. The [OS layer](K04-libriscos-os.md) describes the command line.

| Command | Behaviour |
|---------|-----------|
| `*PlayABC <file> [-chip\|-gm] [-loop]` | Plays an ABC tune with `cplay`. The previous command tune gives way, unless the new one cannot be read. |
| `*PlayMIDI <file> [-chip\|-gm] [-loop]` | Plays a MIDI file in the same way. |
| `*MusicStop` | Stops every tune with `stop 0`. It never fails. |
| `*MusicStatus` | Prints the `list` answer, one line for each `\|`. With no service it prints `Nothing is loaded.` and a line saying that the service starts with the first tune. |
| `*MusicEngine [chip\|gm]` | Sets or reads the default engine and prints `ABC tunes play on the chip` or `ABC tunes play on General MIDI`. |
| `*SoundFont [<file>]` | Loads a SoundFont, or with no argument loads the usual one, and prints `SoundFont loaded: N presets`. |
| `*MusicRender <tune> <WAV file> [-chip\|-gm]` | Loads the tune, renders it, frees it, and prints `N frames (S.CC s) at 48000 Hz written`. |

A command that fails returns 1 with its message, which the command line reports as an error. A command with the wrong arguments gives its syntax line.

### 5.10 The game pane's chips

`libriscos/gamepane_sound.h` is internal to libriscos. `libriscos/gamepane.c` uses it to serve the game pane's sound SWIs.

| Call | Behaviour |
|------|-----------|
| `gps_tune(abc)` | Loads an ABC tune into the music chip. It returns the tune's number, or -1 with the reason in `gps_why()`. |
| `gps_tunes()` | Returns the number of tunes loaded. |
| `gps_music(tune, looping)` | Plays a tune. A negative tune stops the music. |
| `gps_no_music()` | Stops the music. |
| `gps_effect(effect, param)` | Plays an effect on the effects chip. |
| `gps_mute(on)` | Mutes or unmutes the chips. They keep running, unheard. |
| `gps_closed_by(fn)` | Gives the function that says whether the pane's window is closed. |
| `gps_end()` | Fades out, leaves soundd and ends the ring's thread. It is registered with `atexit()`. |
| `gps_why()` | Returns the reason for the last failure. |

The file also provides `ros_audio_bus_rate()`, which returns 48000, and `ros_audio_add_float()` and `ros_audio_remove_float()`, which BOX's game-pane sound code expects of its platform.

The SWIs that `gamepane.c` serves over these calls are these.

| SWI | Number | Entry | Errors |
|-----|--------|-------|--------|
| GamePane_Tune | `&C0292` | R0 points to the tune in ABC, which ends at the first control character other than newline or tab, or after 65536 bytes. Exit: R0 the tune's number. | `&C028A` when the tune is not ABC or the 64-tune cache is full |
| GamePane_Music | `&C0293` | R0 tune, R1 bit 0 loop. R0 = -2 mutes when bit 0 of R1 is set and unmutes when it is clear. Any other negative R0 stops the music. | `&C028B` for an unknown tune, `&C0289` for other failures |
| GamePane_Effect | `&C0294` | R0 effect: 0 shot, 1 explosion, 2 dive, 3 pick-up, 4 the player's end. R1 a parameter. | `&C028C` when R0, taken as unsigned, is 5 or more, `&C0289` for other failures |

`gamepane.c` caches tunes by a 64-bit FNV-1a hash and their length, for up to 64 tunes, so the same text loaded twice gives the same number. The [game pane specification](../minor/M07-gamepane.md) describes the pane.

### 5.11 soundctl

`soundctl` sends one request to soundd and prints any reply. Its sub-commands are `get`, `sound`, `sound on`, `sound off`, `streams`, `level N`, `louder`, `quieter`, `mute 1|0|toggle` and `play PATH`. It waits up to 2 s for a reply and prints what one read returns. When it cannot connect, it prints `soundctl: soundd is not at PATH`. It exits with 0 on success, 1 on failure and 2 for wrong usage, after printing its usage line. It does not check the listener's user.

On Linux, `soundctl listen C,D CxB SECONDS FILE` records `SECONDS` seconds from the capture device `/dev/snd/pcmC{C}D{D}c`, with `C` channels of `B` bits at 48 kHz, into a WAV file. The frame must have 1 to 8 channels of 16, 24 or 32 bits. The [behaviour section](#812-capturing-from-a-device) describes it.

## 6. Interfaces required

| From | What is used |
|------|--------------|
| [roslin-init](K12-init.md) | It starts soundd from `$home/bin/soundd` as a kept service, as user 102 with no capability, and hands it its socket, its choices file and a porter that opens the sound devices. On an Apple Silicon Mac it starts `beatdropd` first, as user 106. It restarts soundd when it ends: at once up to five times in a minute, then once a minute. It sets `ROSLIN_SOUNDD=/tmp/roslin-soundd.sock`, sets `ROSLIN_SOUND` from the kernel command line's `roslin.sound` with the default `choice`. It does not set `ROSLIN_SOUND_START_LEVEL`, so the kept level holds across boots. It creates `/run/roslin`, root's run directory, at mode 0700, and `init/priv.c` later sets it to mode 0711, which still counts as private. `init/machine.c` sends `louder`, `quieter` and `mute toggle` for the volume keys on a connection of its own and does not read a reply. |
| [The OS layer](K04-libriscos-os.md) | `ro_file_path()` and `ro_host_path()` turn RISC OS names into host paths. The command table and `os_cli()` run the star commands. |
| [The SWI layer](K05-swi-layer.md) | The SWI dispatch table in `libriscos/swix.c`, `swix_fail()`, `_kernel_oserror`, the `reg` type, and the prototypes in `swix_internal.h`. |
| [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md) | `libriscos/swix_vdu.cpp` calls `sound_beep()` for VDU 7, the bell. The terminal of !TaskWindow, in `apps/taskwindow/taskwindow.cpp`, also rings its bell with `sound_beep()`. |
| [BBC BASIC](K15-bbc-basic.md) | `apps/basic/swi_bridge.c` registers a Synth module whose SWIs reach the `syn_swi_*` handlers. Its star commands turn file names into Linux paths and pass the line to `os_cli()`, and a failure gives error `&C03C5`. |
| `beatdropd` (`tools/beatdropd`) | The audio socket `/run/beatdropd/audio.sock`, through which soundd plays an Apple Silicon Mac's speakers. |
| [ROSAPPS](K14-rosapps.md) | The shell relays an engine's `sound PATH` line to `sound_play()` and its `audio OFFSET` line to `sound_stream()` of the engine's buffer. |
| BOX | Sources compiled unchanged: the game pane's `sound.c`, `chip.c` and `abc.c`, the platform's `audio_mix.c`, and the Synth module's `score.c`, `abc.c`, `smf.c`, `chip.c`, `gm.c`, `player.c`, `wav.c`, `synth.h` and the vendored `tsf.h`. |
| [Build, packaging and test](K20-build-test.md) | The Makefile rules for `soundd`, `soundctl`, `roslin-synth`, `synthrender` and the game pane's sound objects. `tests/run-host.sh` gives each suite its own soundd. `tools/build-image.sh` installs the programs and the SoundFont. |
| [The game pane](../minor/M07-gamepane.md) | `libriscos/gamepane.c` calls the `gps_*` functions, gives the pane-closed predicate, and calls `gps_end()` when the pane closes. |
| [Appearance and Display](../minor/M02-appearance-display.md) | !Appearance's Sound section sends `get`, `sound`, `sound on`, `sound off` and `level N`, and calls `sound_beep()`. |
| [The desktop gadgets](../minor/M13-gadgets.md) | !Battery's slider, Mute box and menu send `get`, `level N`, `louder`, `quieter` and `mute toggle`. |
| Linux | Unix sockets with `SCM_RIGHTS` and `SO_PEERCRED`, `memfd_create()` with `MFD_ALLOW_SEALING`, `F_ADD_SEALS` and `F_GET_SEALS`, shared `mmap()`, `prctl(PR_SET_NO_NEW_PRIVS)`, the ALSA PCM ioctls of `sound/asound.h`, `/proc/asound/cards`, the `eld#` files of each card, `/dev/snd/pcmC*D*p` and `c`, and `/dev/snd/controlC*`. |
| macOS | AudioToolbox's audio queue, `getpeereid()`, `SO_NOSIGPIPE` and `shm_open()`. |

## 7. Data structures

### 7.1 soundd's state

| Name | Type | Meaning |
|------|------|---------|
| `clips` | vector of `Clip` | The clips playing, at most four. |
| `streams` | vector of `Stream` | The rings playing, one for each client that has one. |
| `cache` | map from a file's identity to `Clip` | Decoded WAV files, at most 64. |
| `monitors` | vector of `Monitor` | The recordings that the mix is written to. |
| `level` | atomic int | The level, 0 to 100. |
| `level_max` | atomic int | The highest effective level that the output allows: 70 or 100. |
| `muted` | atomic bool | The mute. |
| `sound_on` | atomic bool | The user's choice of sound on or off. |
| `out_delay` | atomic uint32 | The frames that the device holds, copied to word 9 of each ring. |
| `out_until` | atomic uint64 | When the device will have played all it holds, for the monitors' times. |
| `out_what` | string | What `get` reports as the output. |
| `by_choice` | bool | `$ROSLIN_SOUND` begins with `choice`. |

A `Clip` holds its samples as stereo frames at the file's rate, the file's rate, and the position of the next frame as a fraction of a file frame. A `Stream` holds the client's socket, which identifies it, the mapping and its length, a pointer to the header, a pointer to the frames, the size checked at the start, and the fractional part of a ring frame played so far.

### 7.2 The run directory

The run directory is the user's private folder for sockets and state files. `rl_run_dir()` in `proto/rundir.h` chooses the first of these that applies:

1. `$ROSLIN_RUN`.
2. `/run/roslin`, for root, when it is private.
3. `${TMPDIR:-/tmp}/roslin-UID`, which it creates at mode 0700 if it does not exist.

The chosen folder must be private as [the music service socket](#55-the-music-service-socket) defines it. If it is not, there is no run directory, the service does not start, and its clients reach nothing.

### 7.3 The choices file

`$ROSLIN_HOME/Choices/Sound` holds the lines `level N` and `mute M`. It also holds `sound on` or `sound off` in choice mode, and it keeps `sound on` in other modes once it has been set. soundd writes the file as `Sound.new` and renames it over `Sound`, and creates the `Choices` folder at mode 0755 if it is missing. soundd neither reads nor writes the file when the output is a file or when `$ROSLIN_HOME` is not set. With `$ROSLIN_SOUND_CHOICES_FD` set that descriptor is the file, open. soundd then writes it in place, always 64 bytes in one write, and does not see a file that replaces it until soundd starts again. An empty file counts as none. Where no level can be read, the level is at most 30.

### 7.4 The music service's state

| Name | Meaning |
|------|---------|
| `slots[8]` | The tune slots. A handle is the slot's index plus 1. |
| `bank` | The loaded SoundFont, or none. |
| `live_chip`, `live_gm`, `live_fe[6]` | The live engines for notes, MIDI messages and chip registers. All but `live_chip` are made on first use. |
| `offs[64]` | Timed note-offs for live notes, each with its engine, channel, note and frames left. |
| `dying[8]` | Engines being faded out, each with its frames left. |
| `master` | The master music volume, where 256 is full. It starts at 256. |
| `default_engine` | The engine for ABC tunes. It starts as the chip. |
| `command_slot` | The tune that `*PlayABC` or `*PlayMIDI` started, or 0. |
| `last_played` | The tune last played, or 0. |
| `lead` | How far the ring's write count is kept ahead of soundd's read count, 2880 to 9600 frames. |

A slot holds its score, its engine, the kind of engine it plays on, the engine that was asked for, its player and its title of up to 128 bytes. The title is the first `T:` line of an ABC tune. For a MIDI file it is the first track-name event of the first track before any note-on, and a 20-byte RIFF wrapper is skipped. Otherwise it is taken from the tune's name. For a Linux path it is the leaf without its `,xxx` type suffix or, failing that, its extension. For a RISC OS name it is the part after the last `.` or `:`. Control characters, `|` and the delete character become spaces, and leading and trailing spaces are removed.

`struct synth_tune` in `riscos_synth.h` holds `flags`, `tick`, `end`, `cs`, `length_cs` and `engine`. `struct synth_playing` holds `handle`, `flags`, `cs`, `length_cs`, `engine`, `wanted`, `soundfont` and `title[128]`.

### 7.5 The rings that the component makes

| Producer | Buffer | Frames | Initial write count |
|----------|--------|--------|---------------------|
| The music service | memfd `roslin-synth-ring` on Linux, an unlinked `shm_open()` object `/rsynth-PID` on macOS | 16384 | 2880 (60 ms of silence) |
| The game pane's chips | memfd `roslin-gamepane-ring` on Linux, an unlinked `shm_open()` object `/rgps-PID` on macOS | 16384 | 1440 (30 ms of silence) |

Both set the rate to 48000 and the gain to 256, and write the magic last.

## 8. Behaviour

### 8.1 soundd's start

1. soundd ignores `SIGPIPE`. On Linux it sets `PR_SET_NO_NEW_PRIVS`.
2. It takes the socket that `$ROSLIN_SOUNDD_FD` gives, or creates one. If it cannot listen, it prints `soundd: cannot listen on PATH` and exits with status 1.
3. It takes the output's name from `$ROSLIN_SOUND`, or `device` when it is not set. It uses the choices file when `$ROSLIN_HOME` is set and the name does not begin with `file:`. Choice mode applies when the name begins with `choice`. The chosen output is the text after `choice:`, or `device`.
4. It sets the level to 30 and reads the choices file, so that the user's choice of sound on or off is known before any device is opened. In choice mode a Home with no choices file yet is a new one: the choice becomes on, the level stays 30, and both are saved.
5. It starts the pump thread. The pump opens the first output: the chosen output or `none` in choice mode, and otherwise the named output.
6. The main thread waits up to 2000 ms for that open. If the open has returned, the level becomes the output's start level. Otherwise the level becomes 30 and soundd logs that clients are served without the output.
7. It reads the choices file again, so that a kept level replaces the start level.
8. If `$ROSLIN_SOUND_START_LEVEL` is set and not empty, that level replaces the kept one and is saved.
9. It logs the level or that sound is off, logs the socket path, and serves clients.

The start levels are these.

| Output | Start level |
|--------|-------------|
| `none` | 30 |
| `file:PATH` | 100 |
| Nothing, after a file or device that could not be opened | 100 |
| CoreAudio | 80 |
| ALSA device in 16-bit stereo | 80 |
| ALSA device with a frame of its own | 30 |
| `beatdropd` | 30 |
| A Raspberry Pi with no monitor that takes sound | 30 |
| First open not returned within 2000 ms | 30 |

### 8.2 The pump

```mermaid
flowchart TD
    Start["Start of a 10 ms cycle"]
    Choice["Choice changed?"]
    Reopen["Close, then open the chosen output or none"]
    Lost["Output lost?"]
    Close["Close to nothing, retry in 2 s"]
    Retry["Retry due? Open quietly"]
    Mix["mix: clips and rings"]
    Master["master: level, mute, knee"]
    Write["write 480 frames, which sets the pace"]
    Start --> Choice
    Choice -- "yes" --> Reopen --> Lost
    Choice -- "no" --> Lost
    Lost -- "yes" --> Close --> Mix
    Lost -- "no" --> Retry --> Mix
    Mix --> Master --> Write --> Start
```

Each cycle of the pump does these steps:

1. In choice mode, if the user's choice differs from the output's state, it closes the output and opens the chosen output or `none`.
2. If the output is lost, it logs that, closes the output, and plays to nothing. It sets the next retry 2 s ahead. Otherwise, when a retry is due, it opens the output again without messages. On success it logs that the output is back. On failure it sets the next retry 2 s ahead.
3. On Linux it looks every 5 s for a monitor that takes sound, when `hdmi` was asked for or the machine is a Raspberry Pi, and moves to it. On an Apple Silicon Mac it reads the headphone jack twice a second and moves between the headphones and the speakers.
4. It mixes 480 frames. Each clip advances by its rate divided by 48000 and contributes the nearest earlier frame. Clips that have ended are removed. Each ring contributes from its read count, multiplied by its gain divided by 256. soundd writes 48000 into word 6 and the device delay into word 9. The sum is held in 32-bit integers and scaled by 1/32768 into floating point. The mix then goes to each recording that asked for it with `monitor`.
5. It applies the master stage. The gain is 0 when muted, and otherwise the effective level cubed divided by 1000000. A level of 30 gives 0.027, about -31 dB, and a level of 50 gives about -18 dB. A sample whose magnitude exceeds the knee, which is 0.75 of the ceiling of 0.8913, is replaced by the knee plus the remaining room times the hyperbolic tangent of its excess divided by that room. The result never passes 0.8913, which is 29206 of 32768 in 16 bits.
6. It writes the 480 frames to the output, which blocks for about 10 ms and so sets the pace.

On macOS the audio queue's callback mixes, applies the master stage and converts to 16 bits on CoreAudio's own thread. The pump's write then only sleeps for 100 ms, and the pump still handles choice changes.

### 8.3 The outputs

| Output | Pacing | Lost when |
|--------|--------|-----------|
| `none` | Sleeps until the next 10 ms is due. | Never. |
| `file:PATH` | As `none`. It writes 16-bit stereo at 48 kHz and rewrites the WAV header every 24000 frames and when it closes. | A write fails with `EPIPE`. |
| CoreAudio | Three audio-queue buffers of 480 frames, filled by the callback. | Never. |
| ALSA | Blocks in the write ioctl. With `by_delay`, it also sleeps until the device holds at most 1920 frames, or sleeps 5 ms when the device reports no delay. | A write fails and recovery fails. |
| `beatdropd` | Sends whole periods and sleeps until the next 10 ms is due. | The socket closes, or no answer comes for 200 ms. |

The clock-paced outputs count the next due time in steps of 10 ms. When they fall more than 200 ms behind, they start again from the present time instead of hurrying.

### 8.4 Opening an ALSA device

soundd drives ALSA through the kernel's PCM ioctls, not through the ALSA library.

1. `device:C,D` opens only `/dev/snd/pcmC{C}D{D}p`. If that fails, soundd plays to nothing and says so.
2. `device` tries device 0 of cards 0 to 3, then devices 1 to 9 of cards 0 to 3. It skips the first card whose identifier in `/proc/asound/cards` is `Loopback`, and none when that file cannot be read.
3. Each attempt refuses a card whose driver is `macaudio`, then opens the device with `O_WRONLY | O_CLOEXEC`. The open goes through roslin-init's porter when `$ROSLIN_PORTER_FD` is set. Unless `$ROSLIN_SOUND_FRAME` is set, it asks for 16-bit stereo at 48 kHz with 4 periods of 480 frames, then with whatever periods the device has.
4. Otherwise it gives the device a frame of its own. With `$ROSLIN_SOUND_FRAME=CxB`, it asks for `C` channels of `B` bits, where `C` is 1 to 8 and `B` is 16, 24 or 32. Without it, it refines the parameters and prefers 16 bits, then 24 bits in a 32-bit word, then 32 bits, then IEC 958 subframes, which are all that a Raspberry Pi's HDMI takes (`soundd/iec958.h`). It takes 2 channels if the device allows 2, and otherwise the device's least number. It requires that 48 kHz is allowed.
5. It maps the stereo mix to the channels. One channel plays the mean of left and right. For the six speakers of the `AppleT2x6` driver, or a forced frame with `t2`, channels 0 to 2 play the left and 3 to 5 the right. Otherwise even channels play the left and odd channels the right.
6. It sets the software parameters. The start threshold is the lesser of the buffer and 1920 frames. The stop threshold and the silence size equal the boundary, so an underrun never stops the device. It sets `by_delay` when the buffer exceeds 3840 frames.
7. It sets the start level to 30 for a frame of the device's own and 80 otherwise. It sets `level_max` to 70 for the `AppleT2x6` driver and 100 otherwise.

A write recovers from failures in this way:

- `EINTR` writes again.
- `EPIPE` prepares the device again and writes again.
- `ESTRPIPE` tries to resume the device up to 100 times, 10 ms apart, while it reports `EAGAIN`, then prepares it again.
- After more than three failed tries, or any other error, the output is lost.
- A prepare that fails also makes the output lost.

After each write soundd reads the device's delay. It records the delay in `out_delay` when it is greater than 0 and less than 48000 frames, and records 0 otherwise. When the output is closed, `out_delay` becomes 0 and `level_max` becomes 100.

`$ROSLIN_SOUND_BATCH=N`, from 1 to 16, collects `N` chunks and writes them together.

Before the scan of step 2, `device` and `hdmi` look for these outputs:

- **A monitor.** With `hdmi`, or on a machine that has a card whose driver is `vc4-hdmi` (a Raspberry Pi), soundd looks for a monitor. On a Raspberry Pi each HDMI socket is a card, and the first whose ELD lists a kind of sound plays. On other machines it is the first device whose ELD says `monitor_present 1`, and soundd turns on that pin's `IEC958 Playback Switch`. Without a monitor the scan goes on, and the pump looks again every 5 s.
- **An Apple Silicon Mac's speakers.** With a card whose driver is `macaudio` and no headphones in the jack, soundd connects to `beatdropd`, which starts with its version, its rate and its period. soundd sends one period of floating-point stereo in each packet, with at most 8 packets unanswered. `beatdropd` keeps the speakers' coils from harm. If it is not there, the scan goes on, and the headphones play. The speakers of the Apple Silicon Macs describes it.

`speakers` names `beatdropd` alone, and nothing else is tried.

### 8.5 The output's lifecycle

```mermaid
stateDiagram-v2
    [*] --> Opening
    Opening --> Playing : open returns
    Opening --> Silent : open gives nothing
    Silent --> Playing : sound on, open succeeds
    Opening --> Serving : 2000 ms pass
    Serving --> Playing : open returns
    Playing --> Lost : write fails
    Lost --> Nothing : closed
    Nothing --> Playing : retry succeeds
    Nothing --> Nothing : retry fails, 2 s
    Playing --> Off : sound off
    Off --> Playing : sound on
    Playing --> [*] : quit
```

In the `Serving` state soundd answers clients and mixes nothing, because the pump is still inside the open. A `quit` received while the pump is inside an open unlinks the socket and calls `_exit(0)` at once. Otherwise `quit` stops the pump, joins it, deletes the output so that a file output writes its final header, unlinks the socket and exits with status 0.

### 8.6 Playing a clip and streaming a ring

`sound_play()` keeps one connection and sends `play PATH` on it. soundd reads and decodes the file whose descriptor came with the request, without holding its lock, then adds the clip under the lock.

```mermaid
sequenceDiagram
    participant P as Producer
    participant L as sound.cpp
    participant S as soundd
    P->>P: memfd with sealing, header, magic last
    P->>L: sound_stream(fd, offset)
    L->>S: connect and check the peer's user
    L->>S: "stream OFFSET" with the fd
    S->>S: seal, validate, map, add the Stream
    loop every 10 ms
        P->>P: write frames, advance word 4
        S->>S: read frames, advance word 5
        S->>P: words 6, 7 and 9
    end
    P->>L: sound_unstream(handle)
    L->>S: close the connection
    S->>S: forget the Stream and unmap
```

### 8.7 Starting the music service on demand

```mermaid
sequenceDiagram
    participant P as Program
    participant C as synth.c
    participant M as roslin-synth
    participant S as soundd
    P->>C: synth_play_file
    C->>M: connect
    M-->>C: refused, nothing listening
    C->>C: fork twice, setsid, exec roslin-synth
    M->>M: probe, bind, make ring
    M->>S: connect
    C->>M: connect, retried every 20 ms
    C->>M: "cplay" line and the tune's bytes
    M-->>C: ok H
    M->>S: "stream 0" with the ring
```

The client's request procedure, `ask()`, does these steps:

1. It formats the line. A line over 2046 characters or with a control character fails with `&C03C5`.
2. It takes the process-wide mutex and connects if it has no connection, checking the listener's user.
3. If the connection fails and the call may start the service, it finds the program. That is `$ROSLIN_SYNTH_BIN` when it is set, which must be executable, and otherwise `roslin-synth` on `PATH`. With no program found, the call fails as if there were no service.
4. It forks. The child forks again and exits. The grandchild calls `setsid()`, closes descriptors 0 to 1023, opens `/dev/null` as descriptors 0 and 1, opens `$ROSLIN_SYNTH_LOG` or `/dev/null` as descriptor 2, and executes the program. The parent reaps the child.
5. It tries to connect every 20 ms, up to 150 times.
6. It sends the line and any bytes, then waits up to 60 s for each read of the one-line answer.
7. If the exchange fails, it closes the connection, reconnects and tries once more.
8. `ok` returns 0 with the rest of the line. `error HEX message` returns the number and keeps the message for `synth_error()`. Anything else, or no answer, returns -1.

The calls that only read pass no permission to start: `synth_now()`, `synth_status()`, `synth_soundfont()` without a name, `synth_volume()` and `synth_engine()` with a read value, `*MusicStatus`, and `synth_stop(0)`.

### 8.8 The music service's lifetime

```mermaid
stateDiagram-v2
    [*] --> Probing : started
    Probing --> [*] : another is listening
    Probing --> Running : bound
    Running --> Orphaned : soundd has gone
    Orphaned --> Running : reconnected
    Orphaned --> [*] : gone over 1 s, nothing active
    Orphaned --> [*] : gone over 5 s
    Running --> [*] : quit
```

1. The service ignores `SIGPIPE`. It exits with status 1 if there is no socket path or the path is too long for a Unix socket address.
2. It connects to the path as a probe. If a service already listens there, it exits with status 0.
3. It unlinks the path, binds and listens with a backlog of 16 under a umask of 077, and sets close-on-exec.
4. It makes the live chip engine at 48000 Hz and its ring. If either cannot be made, it prints `roslin-synth: no room for the chip and the ring`, unlinks the socket and exits with status 1.
5. It connects to soundd, writes the state file and starts the ring thread.
6. The main loop polls with a timeout of 250 ms, accepts up to 64 clients, reads each client into a buffer that starts at 128 KB and doubles while less than 64 KB is free, and answers each whole request. It drops a client that has sent more than 4096 bytes with no newline, whose `LEN` is not valid, or whose buffer cannot grow. It writes the state file before and after each round, and the file changes only when its contents would differ.
7. When it ends, it joins the ring thread and unlinks the state file and the socket.

### 8.9 The music service's ring thread

1. Every 200 ms it checks soundd. A non-blocking read that returns 0, or a hard error, means that soundd has gone. While soundd is absent, it tries to connect at the first check that falls at least 500 ms after the last attempt. If that attempt fails and soundd has been absent for more than 5 s, the thread ends the service.
2. It decides whether anything is active: a slot that is playing and not finished, a live engine that sounds, a pending note-off, or a dying engine. When soundd has been absent for more than 1 s and nothing is active, the thread ends the service.
3. When nothing is active for more than 1 s while soundd has the ring, it sends `unstream`. While soundd does not have the ring and nothing is active, it sleeps 5 ms at a time.
4. When something is active and soundd is connected but does not have the ring, it sends `stream 0` with the ring. The ring still holds the silence that it was left with, so soundd does not find it empty.
5. While soundd has the ring, it raises the lead once for each change it sees in the underrun count, and sleeps 2 ms whenever the write count is at least the lead ahead of the read count.
6. While soundd is absent, it renders at the clock's pace and discards the result, so that tunes keep their time. It starts again from the present time when it falls more than 200 ms behind.
7. To render a chunk, it holds the lock and renders the slots' players, counts down the live note-offs, renders the live engines, and renders each dying engine with a gain that falls linearly to 0 over 960 frames. It multiplies the sum by the master volume divided by 256 and passes it through `synth_soft()` into 16 bits.

### 8.10 A tune's lifecycle

```mermaid
stateDiagram-v2
    [*] --> Loaded : load
    Loaded --> Playing : play
    Playing --> Paused : pause 1
    Paused --> Playing : pause 0
    Playing --> Stopped : stop
    Playing --> Finished : end of score
    Stopped --> Playing : play
    Finished --> Playing : play
    Loaded --> [*] : free
    Playing --> [*] : free
    Stopped --> [*] : free
    Finished --> [*] : free
```

- **Load.** The service parses the bytes as a Standard MIDI File or as ABC. A parse failure gives `&C03C1` with the parser's reason. With no free slot it gives `&C03C4`.
- **Play.** The wanted engine is the engine asked for when that is 1 or 2, otherwise General MIDI for a MIDI file, otherwise the default engine. When General MIDI is wanted and no SoundFont can be loaded, the chip plays. The service makes a new engine when the kind changes and retires the old one. The tempo is `TEMPO` divided by 100, and 0 means 1.0. The gain is `VOLUME` divided by 127, capped at 127, and 0 means 1.0.
- **cplay.** The service loads the new tune, plays it, and then frees the previous command tune. A tune that cannot be read leaves the previous one playing. With all eight slots in use, the new tune takes the previous one's slot. A MIDI tune with engine 0 plays on General MIDI. If the play fails, the new slot is freed.
- **Stop.** The player stops and the engine releases its notes, which die away on their envelopes.
- **Pause.** Pausing also releases the engine's notes.
- **Seek.** A tune that has no engine gives `&C03C0` with the text that the tune has not been played yet.
- **Unknown handle.** `play`, `stop`, `pause`, `seek`, `status`, `free` and `render` give `&C03C0` for a handle that does not name a loaded tune.
- **Free.** The service retires the engine, clears `command_slot` and `last_played` when they name the slot, and frees the score.

To retire an engine that sounds, the service releases its notes and moves it to a free place in `dying`. If no place is free, or the engine is silent, it destroys the engine at once.

The usual SoundFont is the first readable file of `$ROSLIN_SOUNDFONT`, `$SYNTH_SF2` and `$ROSLIN_RES/Synth/GeneralUser.sf2`. The service reads a SoundFont of at most 512 MB. When it loads a new SoundFont, it destroys every General MIDI engine made from the old one at once, including dying ones, and the General MIDI slots stop.

A live note masks the channel with 15 and the note with 127 and caps the velocity at 127. A velocity of 0 or less is a note-off. A positive `CS` queues a note-off after `CS` centiseconds in the first free place of `offs`, and no note-off is queued when all 64 places are in use. The `midi` request skips system messages, including SysEx up to `&F7`, keeps running status from one request to the next, and handles note-off, note-on, controller, program change and 14-bit pitch bend. A note-on with velocity 0 is a note-off. Polyphonic and channel pressure are read and ignored.

`render` makes a fresh engine, which may be a Felucca engine, and a player, writes a 44-byte WAV header, and renders blocks of 1024 frames through `synth_soft()` until the tune finishes or 600 s of audio have been written. `FRAMES` is therefore a multiple of 1024. It then rewrites the header and answers `ok FRAMES 48000`. A file that cannot be opened or written in full gives `&C03C1`, and an engine that cannot be made gives `&C03C3`.

### 8.11 The game pane's chips

```mermaid
stateDiagram-v2
    [*] --> Dozing : first call
    Dozing --> Attached : woken, window open
    Attached --> Fading : window closed or ending
    Fading --> Dozing : level 0, held if it sounded
    Attached --> Dozing : 100 silent chunks
    Dozing --> Attached : held and window open
    Fading --> [*] : ending
```

1. The first call of `gps_tune()`, `gps_music()` or `gps_effect()` starts the chips with BOX's `sound_start()` and registers `gps_end()` with `atexit()`. It makes the ring if there is none. Without a ring the chips run unheard and nothing fails. It starts the ring thread. Each call then wakes the thread.
2. While soundd does not have the ring, the thread dozes 100 ms at a time if the pane is quiet or nothing has woken it. Otherwise it sets the read count to the write count, queues 30 ms of silence, and calls `sound_stream()`. With no soundd it prints one line and dozes for 1 s.
3. While soundd has the ring, the thread sleeps 4 ms whenever the ring is 1440 frames ahead. Otherwise it pulls 480 frames from the chips. When the pane is quiet and the fade has reached 0, it does not run the chips, so a tune stops where it was.
4. It writes each chunk with a fade level that moves by one step for each frame, between 0 and 480, towards 0 when quiet and towards 480 otherwise.
5. When the pane is quiet and the fade reaches 0, the thread remembers whether it was sounding and takes the ring from soundd. When the window opens again, that memory makes the thread attach again.
6. After 100 silent chunks with nothing new to play, the thread takes the ring from soundd.
7. To take the ring away, the thread waits up to 16 times 5 ms for the queued frames to play, then calls `sound_unstream()`.
8. `gps_end()` tells the thread to end. The thread fades out and exits, and `gps_end()` joins it and stops the music.

### 8.12 Capturing from a device

`soundctl listen` does these steps on Linux:

1. It opens `/dev/snd/pcmC{C}D{D}c` with `O_RDONLY | O_NONBLOCK`.
2. It sets interleaved access, the format for the bits asked, the channels and 48000 Hz, then prepares and starts the device.
3. It reads chunks of 480 frames. On `EPIPE` it prepares and starts the device again. On `EAGAIN` it sleeps 5 ms.
4. It writes a WAV file with the captured frames and prints the number of frames, channels and bits.

## 9. Concurrency and resources

soundd has two threads. The main thread serves clients and the pump mixes and writes. On macOS, CoreAudio's callback thread also mixes.

- One mutex, `mu`, guards `clips`, `streams`, `cache` and `out_what`. No other lock is held with it.
- `level`, `level_max`, `muted`, `out_delay` and `sound_on` are atomics.
- The pump owns the output object. The main thread reads it once under a separate mutex after the first open, and deletes it only after joining the pump.
- Only the pump opens outputs, and never while it holds `mu`. A device open that never returns therefore does not block clients.
- The main thread decodes WAV files without `mu` and is the only thread that adds to the cache.
- A ring has one writer of each word. The producer writes words 0 to 4 and 8, and soundd writes words 5, 6, 7 and 9. Both sides treat the header as volatile. This follows [the shared state](../01-high-level-design.md#8-the-shared-state).

The music service has two threads: the main thread, which answers every request, and the ring thread. One mutex, `lock`, guards the slots, the SoundFont, the live engines, the note-offs and the dying engines. Engines are made outside the lock and put in place under it. Engines from an old SoundFont are destroyed outside the lock. Because one thread answers all requests, a render uses its slot's score without the lock. A long render blocks every other request until it ends.

The music client serialises all of a process's requests over one connection with a mutex. `sound_play()` keeps its shared connection without a lock, so it is not safe to call from two threads at once.

The game pane's sound has one ring thread, with a mutex and a condition variable for waking it. The running and ending flags and the ring's header are volatile.

## 10. Errors and failure

soundd never replies with an error. It ignores requests that are not valid and logs failures on standard error with the prefix `soundd:`. The messages include these:

- `cannot listen on PATH`
- `a sound is not a 16-bit PCM WAV file of at most 64 MB`
- `a sound could not be opened: ERROR`
- `PATH cannot be written: nothing is played`, for a `file:` output
- `a stream's buffer cannot be sealed against shrinking`, followed by the reason and `refused`
- `the device takes no sound (ERROR)`
- `the device cannot be prepared again (ERROR)`
- `sound turned on: WHAT` and `sound turned off: WHAT`, in choice mode
- `the output is lost (WHAT)`, followed by the retry interval
- `the output is back: WHAT`
- `no sound device here: nothing is played`
- `no monitor here takes sound: nothing is played until one does`, on a Raspberry Pi
- `the monitor takes sound now: WHAT`
- `the headphones are in: WHAT` and `the headphones are out: WHAT`
- `beatdropd stopped taking sound`
- `card C device D will not play: nothing is played`
- `the output has not opened after 2 s`, followed by the reason

soundd drops a client that disconnects or sends more than 8192 bytes without a newline, and forgets that client's ring. A client that a producer kills has its connection closed by the kernel, so soundd forgets its ring in the same way.

The music service answers `error HEX message` with these numbers.

| Number | Meaning |
|--------|---------|
| `&C03C0` | Not a tune's handle, or the tune has not been played yet. |
| `&C03C1` | The tune could not be parsed, or a WAV file could not be opened or written in full. |
| `&C03C2` | The SoundFont cannot be read, is not valid, or none is installed. |
| `&C03C3` | Not enough memory for an engine. |
| `&C03C4` | Eight tunes are loaded already. |
| `&C03C5` | A request that is not known. |

When no SoundFont can be found, `play` and `note` use the chip and report no error.

The music client adds `&D6` for a file that is not found, `&C03C1` and `&C03C3` for files that cannot be read or are too large, `&C03C5` for request lines that are too long, and -1 for an absent service. The SWIs report -1 as `&C03C3`, except Synth_Status, which reports `&C03C0`. An answer that is neither `ok` nor `error` is also -1. The star commands return 1 with the error's text. The client's message for an absent service says that the music service cannot be reached, or that it is not running for a call that may not start it.

The game pane's sound reports reasons through `gps_why()`, and its SWIs raise `&C0289`, `&C028A`, `&C028B` and `&C028C`. A pane with no soundd stays silent and prints `gamepane: soundd cannot be reached: the pane's sound is not heard` once.

`soundctl` prints its errors on standard error and exits with 1, or with 2 for wrong usage.

## 11. Configuration

| Variable | Read by | Meaning |
|----------|---------|---------|
| `ROSLIN_SOUNDD` | soundd and every client | soundd's socket path. The default is `/tmp/roslin-soundd.sock`. |
| `ROSLIN_SOUND` | soundd | The output: `none`, `file:PATH`, `device`, `device:C,D`, `hdmi`, `speakers`, `choice` or `choice:OUT`. Any other name is taken as `device`, and on macOS `device:C,D` is CoreAudio. soundd's default is `device`. roslin-init passes `roslin.sound`, whose default is `choice`. |
| `ROSLIN_HOME` | soundd | Locates `Choices/Sound`. |
| `ROSLIN_SOUNDD_FD`, `ROSLIN_SOUND_CHOICES_FD`, `ROSLIN_SOUNDD_CONTROL_FD`, `ROSLIN_PORTER_FD` | soundd | Descriptors from roslin-init: the listening socket, the choices file, the socket that `monitor` connections come over, and the porter that opens devices. |
| `ROSLIN_DESKTOP_UID` | soundd as root | The desktop's user, who is given the socket and as whom the choices file is read and written. |
| `ROSLIN_SOUND_START_LEVEL` | soundd | A level that replaces the kept level and is saved. The tests use it; roslin-init does not set it. |
| `ROSLIN_SOUND_FRAME` | soundd on Linux | Forces the device frame: `CxB` or `CxBt2`. |
| `ROSLIN_SOUND_BATCH` | soundd on Linux | Writes 1 to 16 chunks together. |
| `ROSLIN_RES` | `sound_beep()`, the music service | `Sounds/Beep.wav` for the bell and `Synth/GeneralUser.sf2` for the SoundFont. |
| `ROSLIN_SYNTH` | the music service and its client | The music service's socket path. |
| `ROSLIN_RUN`, `TMPDIR` | the music service and its client | The run directory. |
| `ROSLIN_SYNTH_BIN` | the music client | The service program. Otherwise `roslin-synth` on `PATH`. |
| `ROSLIN_SYNTH_LOG` | the music client | The service's standard error. The default is `/dev/null`. |
| `ROSLIN_SOUNDFONT`, `SYNTH_SF2` | the music service | The SoundFont search order before `$ROSLIN_RES/Synth/GeneralUser.sf2`. |

The kernel command line's `roslin.sound=OUT` sets `ROSLIN_SOUND` through [roslin-init](K12-init.md).

## 12. Security

- soundd's socket has mode 0600, so only its owner may connect. soundd does not check the credentials of its clients.
- The libriscos clients check that the listener's user is root or their own effective user, because the default socket is in `/tmp` and they send descriptors and tunes. `soundctl`, `init/machine.c` and !Battery do not make this check.
- On a machine soundd is user 102 with no capability. It is root only with `roslin.soundd=root` or `roslin.priv=off` on the kernel's command line, or when its output is a file.
- roslin-init's porter opens for soundd only playback devices and controls, never a capture device and nothing of the `macaudio` card. The speakers' amplifiers have no protection of their own, so only `beatdropd` has them.
- soundd sets `PR_SET_NO_NEW_PRIVS` on Linux and starts no program.
- `play PATH` plays the file whose descriptor comes with the line. libriscos and `soundctl` send one. Without one soundd opens PATH itself, as user 102 even when it is root, so it plays only what anybody may read. It accepts only regular files of at most 64 MB, so devices and FIFOs are refused, and opens without waiting.
- On Linux soundd requires `F_SEAL_SHRINK` on a stream's buffer, so a client cannot shorten the buffer and make soundd fault with `SIGBUS`. macOS has no seals and accepts any buffer that can be mapped.
- soundd validates the ring's size once and masks the read count with the size minus one, so a hostile header cannot make it read outside the mapping. It clamps the gain and the rate.
- `sound_play()` refuses control characters, so one name cannot carry a second request.
- The music service's socket and state file live only in a private directory. A run directory that is a link or is writable by group or others is refused.
- The music service writes its state file through a new file that it first unlinks and then creates with `O_EXCL | O_NOFOLLOW` at mode 0600, so a planted link is never written through.
- The music service does not check its clients' credentials. It relies on the 0600 socket in a private directory.
- Programs read tune files themselves and send the bytes. The service opens only SoundFont paths and the render output paths that clients name.
- The music service starts detached in its own session, with its standard input and output on `/dev/null` and no inherited descriptors.
- On ALSA, `level_max` of 70 protects the amplifiers of the `AppleT2x6` speakers, and the level the user keeps holds across boots (a new Home starts on at 30).

## 13. Limits and performance

| Item | Limit |
|------|-------|
| Mixing rate and chunk | 48000 Hz stereo, 480 frames (10 ms) |
| Clips at once | 4 |
| WAV cache | 64 files |
| WAV file size | 64 MB |
| soundd clients | 64, and 4 `monitor` connections |
| soundd request line | 8192 bytes |
| Ring rate | 768000 at most |
| Ring gain | 256 at most |
| Device frame | 1 to 8 channels of 16, 24-in-32 or 32 bits |
| ALSA scan | cards 0 to 3, devices 0 to 9 |
| First open wait | 2000 ms |
| Lost output retry | every 2 s |
| Look for a monitor, for the headphone jack | every 5 s, twice a second |
| `beatdropd` | period 16 to 2048 frames, 8 packets unanswered |
| ALSA hold with `by_delay` | about 1920 frames (40 ms) for a buffer over 3840 frames (80 ms) |
| ALSA recovery | 3 tries, with up to 100 resume attempts 10 ms apart |
| `sound_ask()` reply wait | 500 ms |
| `soundctl` reply wait | 2 s |
| Music slots | 8 |
| Timed live note-offs | 64 |
| Dying engines | 8, faded over 960 frames (20 ms) |
| Music ring | 16384 frames (about 341 ms) |
| Music lead | 2880 to 9600 frames (60 to 200 ms) |
| Music request payload | 64 MB |
| Music request line | 4096 bytes unterminated before the service drops the client, 2047 bytes read, 2046 characters from the client |
| Music clients | 64 |
| SoundFont size | 512 MB |
| Render length | 600 s (28800000 frames) |
| Music client wait | 60 s for each read, 3 s for the service to start |
| Music answer | 4096 bytes |
| Music volume | 0 to 1024 accepted by the service, where 256 is full |
| Tune volume | 1 to 127, where 0 or less means full and more than 127 is taken as 127 |
| Game pane ring | 16384 frames, lead 1440 frames (30 ms), fade 480 frames (10 ms) |
| Game pane idle detach | 100 silent chunks (1 s) |
| Game pane drain | up to 80 ms |
| Game pane tunes and effects | 64 cached tunes, 5 effects |

A note asked of the music service reaches soundd's mix within the lead plus one chunk. The suite `synthtest` requires a note's latency to be at most 80 ms.

## 14. Verification

The suites run under `tests/run-host.sh` and the box runners of [the build and test system](K20-build-test.md#14-verification). `tests/run-host.sh` gives each suite its own soundd with `ROSLIN_SOUND=file:$out/sound.wav`, `ROSLIN_SOUNDD=$out/soundd.sock` and `ROSLIN_SYNTH_BIN` set to the built `roslin-synth`. The tests measure what soundd writes to the file, so no test makes an audible sound (K16-R37).

| Suite | Limits (host, box) | What it checks | Requirements |
|-------|--------------------|----------------|--------------|
| `soundtest` (`tests/soundtest.cpp`) | 60 s, 120 s | Level 100 leaves a tone unchanged. Level 30 makes a half-scale tone peak at 442 and a quarter-scale tone at 221. Mute gives silence. `louder` from 32 gives 35 and unmutes. `quieter` stops at 0. A full-scale tone stays at or below 29206. `/dev/zero` is refused. A name with a newline is not sent. Streams from a plain file or an unsealable memfd are refused on Linux, and the seal is applied. A file output whose reader has gone becomes `out none` and comes back. A first open that never returns leaves clients served at level 30, and `quit` still works. Choices persist. Choice mode turns on and off, and `sound` reports `fixed` outside it. The level is kept across a boot's soundd, and a new Home starts on at 30. soundd handed its socket and its choices file runs as user 102 and plays a file that only the client can open. | K16-R03 to R05, R07 to R09, R12 to R15, R19 |
| `iec958test` (`tests/iec958test.cpp`) | 30 s, 60 s | The IEC 958 subframes read back as a receiver reads them: every sample, the parity, the marks and the channel status. An ELD with and without kinds of sound. | K16-R45 |
| `rosapps-soundns` (`tests/rosappstest.cpp`) | box only, 120 s | A program in a user namespace of its own reaches a soundd held by root. | K16-R18 |
| `synthtest` (`tests/synthtest.cpp`) | 150 s, 300 s | The socket and state file lie in a private directory, and a world-writable or linked run directory is refused. A link planted at the state file is not written through. Read-only calls do not start the service, and `*PlayABC` does. A scale's notes have the right pitches, with timings within 40 ms. The position follows the clock within 80 ms. `*MusicRender` gives the same notes as BOX's `synthrender`, within 25 ms, when `synthrender` is built. A MIDI tune falls back to the chip with no SoundFont. The Synth SWIs and their errors behave as specified. A tune outlives its program. Starts, stops, frees and replacements make no click. Note latency is at most 80 ms. Stopping soundd and the service for 40 ms each leaves no hole. GamePane music and effects arrive within 80 ms, with their errors. The mixed peak is at most 29206. Closing the pane fades the sound. A SoundFont loads with more than 100 presets. The six Felucca engines have their names, parameters and presets, and render the same bytes twice. A star command's tune that cannot be read leaves the one that plays. The service ends after soundd quits. | K16-R02, R05, R22 to R35, R38 to R41 |
| `musictest` (`tests/musictest.cpp`) | 300 s, 400 s | !Music's engine streams to a soundd that writes a file. | K16-R02, R11 |
| `batterytest` (`tests/batterytest.cpp`) | 120 s, not run on the box | !Battery's level slider changes soundd's level. | K16-R14 |

The ROSAPPS suites that use rings, such as `ports-browser`, also stream to soundd. The suites are named in `tests/suites.tab` (K16-R37). soundd is also built with ThreadSanitizer through the Makefile's `TSAN_PROGS`.

K16-R01 and K16-R36 are verified by the build and by inspection. Only `soundd/soundd.cpp` opens an ALSA playback device or a CoreAudio output, and `tools/soundctl.cpp` opens only a capture device. The Makefile builds soundd, `soundctl` and `roslin-synth` for each target.

## 15. Known limitations

- soundd resamples clips and rings by taking the nearest earlier frame, without interpolation.
- `play` accepts only 16-bit PCM WAV files, and a fifth clip silently replaces the oldest.
- soundd replies only to `get`, `streams` and `sound`, so a client cannot see that a `play` or a `stream` failed.
- soundd does not check its clients' credentials and relies on the socket's mode. `play` with a name alone opens any file that anybody may read.
- macOS has no buffer seals, so a client can still shorten a mapped ring there.
- The ALSA scan covers only cards 0 to 3.
- A long render blocks every other request to the music service, because one thread answers them all.
- With no SoundFont, General MIDI is played by the chip, where BOX gives an error.
- `*MusicStop` does not stop the game pane's music, which runs in another process.
- Synth_Render always writes 48 kHz.
- `*MusicStatus`, `*MusicEngine`, `*SoundFont` and `*MusicRender` print with `printf()` to the process's standard output, not through the VDU.
- `stop 0`, and so `*MusicStop` and Synth_Stop with R0 = 0, does not release a note that sounds on a Felucca engine.
- The service sends no answer to a `fe` request whose part or parameter does not exist, so a client waits out its 60 s.
- Loading a new SoundFont cuts the General MIDI engines without a fade.
- `sound_play()` is not safe to call from two threads at once.
- A program in a [cell](../glossary.md#c) that has no access to the socket file cannot reach or start the music service.

## 16. Related documents

- [High-level design](../01-high-level-design.md), especially [the design requirements](../01-high-level-design.md#3-design-requirements) and [the shared state](../01-high-level-design.md#8-the-shared-state)
- [Glossary](../glossary.md)
- [roslin-init and the machine](K12-init.md), which starts soundd and handles the volume keys
- [libriscos: the Wimp client library](K03-libriscos-wimp.md)
- [libriscos: the OS layer](K04-libriscos-os.md), which runs the star commands and maps file names
- [The SWI layer](K05-swi-layer.md), which dispatches the Synth and GamePane SWIs
- [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md), which rings the bell
- [ROSAPPS: the application shell and engines](K14-rosapps.md), whose engines play sounds and stream audio
- [BBC BASIC](K15-bbc-basic.md)
- [Build, packaging and test system](K20-build-test.md)
- [Appearance and Display](../minor/M02-appearance-display.md)
- [The game pane](../minor/M07-gamepane.md)
- [Music](../minor/M12-music.md)
- [Desktop gadgets](../minor/M13-gadgets.md)
- [Games and scene presenters](../minor/M15-games-scenes.md)
- The speakers of the Apple Silicon Macs
- Raspberry Pi, whose section 9 is about its sound
