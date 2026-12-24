# Music

## Introduction and Overview

!Music is ROSLIN's music player. It has a control on the icon bar, a window and an engine that does the playing. It plays MP3, Ogg Vorbis, Opus, FLAC, WAV, AIFF, AAC and Apple Lossless, tracker modules, and ABC tunes and MIDI files through the music service.

The player is two programs. The *front end* (`apps/music/music.cpp`, `!RunImage`) is a Declaritive task that never decodes. The *engine* (`apps/music/engine`, `Engine-<cpu>` in `!Music`) is a separate process that holds the decoders, the queue and the sound. It opens no window, no Wimp connection and no sound device. A damaged file is therefore read by a process that holds nothing but the files named to it. The engine sets `no_new_privs`, starts nothing and reads files only.

The engine speaks lines on a socket, so any program, and roslin-init's media keys, can drive it. This chapter describes that protocol.

```mermaid
flowchart TD
    F[Front end]
    E[Engine]
    M[roslin-synth]
    S[soundd]
    K[Media keys]
    F -->|lines on a socket| E
    K -->|toggle, next| E
    E -->|ring| S
    E -->|tunes| M
    M -->|ring| S
```

*The parts of the player*

## Technical details

### Formats

A file is recognised by its first bytes. ABC alone has no signature, and is recognised by `.abc` or a first line `X:`.

| Format | Decoder |
|---|---|
| WAV, AIFF, AIFC | dr_wav |
| FLAC, and FLAC in Ogg | dr_flac |
| MP3, MP2, MP1 | dr_mp3 |
| Ogg Vorbis | stb_vorbis |
| Opus in Ogg | ROSLIN's own, in Rust |
| AAC-LC in M4A or MP4, and ADTS | ROSLIN's own, in Rust |
| Apple Lossless in M4A or MP4 | Apple's decoder, with checks added |
| MOD, S3M, XM, IT | libxmp-lite |
| ABC, Standard MIDI | the music service; the same Synth core in the engine when there is no service |

HE-AAC plays as its AAC-LC core. WMA, Musepack, WavPack and DSD are not played. No GPL code is used.

### Sound

The engine owns one ring of 16-bit stereo at 48 kHz (16384 frames), passed to `soundd` as a stream when play starts and withdrawn when it stops. It keeps about 100 ms queued. Each decoder produces stereo at the file's own rate, and a windowed-sinc filter converts it to 48 kHz. A file at 48 kHz passes through unchanged.

When a track ends the next is opened immediately and its frames follow in the same ring, so tracks join without a gap. Coders' lead-ins and padding are removed where the file gives their length. Pause, stop, skip and seek fade over 5 ms.

The player's volume (0 to 100) is applied by the engine to its own stream, and can only lower it. The machine's level belongs to `soundd`. ReplayGain's track gain is applied when the file has one, but never so far that the file's peak would exceed full scale.

Tunes are played by the music service. When a tune's turn comes the engine passes the file to the service with `synth_play_file()` and follows it with `synth_status()` ten times a second. With no service, the engine renders the tune itself. A tune that another program started is shown, and Pause, Play and Stop act on it when nothing of the player's own is playing. The engine learns of it from the service's state file.

### The queue and the library

The queue is a list of files with their tags, up to 20000. Adding a directory adds every music file under it in the order of their names, and adding an M3U playlist adds its files. Shuffle is an order of play made once. Repeat is off, the queue or one track. The Library is Home's `Music` directory (`$ROSLIN_HOME/Music`) by artist and album, read by the engine.

### The socket

The socket is `$ROSLIN_MUSIC`, or `roslin-music.sock` in the run directory (`$ROSLIN_RUN`, `/run/roslin` for root, else `${TMPDIR:-/tmp}/roslin-UID`). The run directory must be a directory that only its owner may write to.

A request is one line of UTF-8 ended by LF; a CR before the LF is removed. A path in a request is a Linux path with each control character and each `%` written as `%XX`, so that a name cannot end a line. Unknown and malformed requests are ignored, without a reply.

A subscriber is told when anything changes, and is sent the position and a sixteen-band spectrum about five times a second while music plays. When stopped or paused, the engine sends nothing.

The engine ends when told to `quit`, or when it has been stopped with no client for a minute.

### File types

`!Boot` claims these types, so that a double click plays the file:

| Type | Name | Kind |
|---|---|---|
| &1AD | AMPEG | MP3 and MP2 |
| &1A8 | Vorbis | Ogg Vorbis |
| &1CF | FLAC | FLAC |
| &FB1 | WAV | WAV |
| &FC2 | AIFF | AIFF |
| &FD4 | MIDI | Standard MIDI file |
| &CB6 | STModule | Protracker module |
| &1B0 | ScreamTk | Scream Tracker 3 module |
| &1AF | FstTk | FastTracker module |
| &1AE | ImpulsTk | Impulse Tracker module |
| &AA7 | M3UFile | M3U playlist |
| &A65 | Opus | Opus in Ogg |
| &A66 | M4A | AAC or Apple Lossless in MP4 |
| &A67 | ABC | ABC tune |

&A65, &A66 and &A67 are ROSLIN's own choices and are not allocated types. A file run while a player is running is passed to that player's engine. Otherwise the file's run alias starts !Music.

## The engine's lines

### `add`

**Syntax**

`add PATH`, `insert N PATH`

**Use**

Adds a file, a directory or a playlist at the end of the queue, or before item N.

### `remove`

**Syntax**

`remove N`, `move FROM TO`, `clear`

**Use**

Removes an item, moves one, or empties the queue and stops. Removing the item being played, while not stopped, stops playback.

### `play`

**Syntax**

`play [N]`

**Use**

Plays item N. With no N, resumes from a pause or plays from the current position.

### `pause`

**Syntax**

`pause`, `resume`, `toggle`, `stop`, `next`, `previous`

**Use**

The transport controls. roslin-init sends `toggle`, `next`, `previous` and `stop` for the machine's media keys.

### `seek`

**Syntax**

`seek SECONDS`

**Use**

Seeks within the item being played.

### `shuffle`

**Syntax**

`shuffle 0|1 [SEED]`, `repeat off|all|one`

**Use**

Turns shuffle off or on, with a seed for tests, and sets the repeat mode.

### `volume`

**Syntax**

`volume N`, `gain 0|1`

**Use**

Sets the player's volume, 0 to 100, and turns ReplayGain off or on.

### `synth`

**Syntax**

`synth auto|chip|gm`, `synth here|service`

**Use**

Selects the engine for tunes, and whether tunes are rendered in the engine or passed to the music service.

### `status`

**Syntax**

`status`

**Answer**

`state S index I count N pos P dur D shuffle B repeat R volume V gain B under U`, then, separated by tabs, TITLE, ARTIST, ALBUM, KIND and ELSEWHERE.

**Use**

S is `stopped`, `playing` or `paused`. I is the item being played, or while stopped the item at the current position, or -1. P and D are seconds to two decimal places, and D is -1 when the length is not known. ELSEWHERE is the title of a tune that another program is playing, preceded by `(paused) ` when it is paused, or empty.

### `queue`

**Syntax**

`queue`

**Answer**

`queue COUNT CURRENT`, then a line `item I SECONDS OK` and, separated by tabs, TITLE, ARTIST, ALBUM and PATH for each item, then `end`.

**Use**

OK is 0 for a file that was refused.

### `cover`

**Syntax**

`cover`

**Answer**

`cover W H PATH`, or `cover none`.

**Use**

The cover of the item being played, reduced to at most 160 pixels a side, as a file of W by H premultiplied &AARRGGBB pixels, top row first.

### `probe`

**Syntax**

`probe PATH`

**Answer**

`probe ok RATE CH FRAMES`, then, separated by tabs, KIND, TITLE, ARTIST, ALBUM, GAIN and WxH; or `probe bad` and a tab and the reason.

**Use**

Reports what a file is, without decoding all of it.

### `library`

**Syntax**

`library DIR`

**Answer**

A line `lib` and, separated by tabs, ARTIST, ALBUM, TITLE and PATH for each file whose tags can be read, then `libend N`.

### `save`

**Syntax**

`save PATH`

**Answer**

`saved`, or `error The playlist could not be saved there.` If the file cannot be opened, the error is sent only to the clients that subscribe.

**Use**

Writes the queue as an M3U playlist: `#EXTM3U`, then `#EXTINF:SECONDS,ARTIST - TITLE` and the path for each item.

### `subscribe`

**Syntax**

`subscribe`

**Answer**

A state line, then from time to time a state line, `changed` (the queue changed), `pos P D`, `meter L0 ... L15` (sixteen band levels, low to high, each 0 to 15), and `error TEXT`.

**Use**

Asks to be told of changes. The front end has no tick, because the engine's socket is one of its poll words.

### `quit`

**Syntax**

`quit`

**Use**

Ends the engine.

## Application notes

### Command lines

| Command | Use |
|---|---|
| `Engine` | Serves the socket |
| `Engine --probe FILE...` | Prints a probe line for each file and decodes it all |
| `Engine --decode FILE OUT.wav [SECONDS]` | Writes what would be played, from SECONDS in, as a 16-bit stereo 48 kHz WAV file of at most an hour |
| `music [--open] [FILE...]` | The front end |

### Variables

| Variable | Meaning |
|---|---|
| `ROSLIN_MUSIC` | The engine's socket, used as given |
| `ROSLIN_MUSIC_ENGINE` | The engine program the front end starts |
| `ROSLIN_HOME` | The Library is its `Music` directory |
| `Music$Dir` | The application directory, set by `!Boot` |

### The icon bar control

SELECT plays or pauses (with an empty queue it opens the window), ADJUST opens the window, and MENU has Play or Pause, Next, Previous, Stop, Up next, Player... and Quit. A file, directory or playlist dropped on the icon or the window is added to the queue, and plays if nothing was playing. The icon's sprite shows the state and how far the track has progressed, in twelfths, set with a one-frame `wimp_iconbar_animate()`.
