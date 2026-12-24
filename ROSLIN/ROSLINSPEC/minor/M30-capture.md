# M30 !Capture: pictures and recordings of the screen

!Capture takes pictures of the screen, of one window or of an area, and records them as films. It is the one program that can: wimpd starts it and gives it a socket of its own for that. This chapter specifies the application, its engine and its files. [wimpd](../key/K01-wimpd.md#8193-pictures-of-the-screen) specifies who may ask and what is refused, and `docs/CAPTURE.md` gives the reasons.

## 1. Purpose

The sources are:

| Path | Content |
|---|---|
| `apps/capture/capture.cpp` | The application |
| `apps/capture/picfile.h` | A picture as PNG, sprite or JPEG |
| `apps/capture/film.h` | The engine: frames to a film |
| `apps/capture/vp8enc.h`, `vp8tab.h` | The VP8 encoder and its tables, from RFC 6386 |
| `apps/capture/sound.h`, `sound.cpp` | The sound's encoder: libopus, built by `tools/build-opus.sh` from its release's source |
| `apps/capture/webm.h` | The film's file: written, read back, mended and trimmed |
| `wimpd/capture.h` | wimpd's rules: the hot keys, the cut, the choice and the sign's corner |

- The **recorder** is !Capture's program as wimpd starts it, with the socket.
- The **engine** is the same program run with `--engine`, by the recorder.
- A **cluster** is a part of a film that can be played without what is before it.

## 2. Context

Run by the Filer, the program sends `WD_CAPTURE_START` and ends. wimpd starts the recorder, or asks the one that is running to show its window. roslin-init names the recorder's file in `ROSLIN_CAPTURE_BIN`. `roslin.capture=off` on the kernel's command line leaves it out, and then nothing can be captured.

```mermaid
flowchart LR
    F["!Capture, run by the Filer"] -->|WD_CAPTURE_START| W[wimpd]
    W -->|"starts, with a socket"| R[the recorder]
    R -->|"WD_CAP_ requests"| W
    R -->|"starts"| E[the engine]
    W -->|"frames, in shared memory"| E
    P[the presenter] -->|"frames, in shared memory"| E
    S[soundd] -->|"sound, in shared memory"| E
    E --> D["Documents.Captures"]
```

## 3. Behaviour

1. A picture opens in a window, which has Save and Copy. Nothing is written unless the user saves it or has chosen "Save at once". At most twelve are open.
2. The recorder takes a picture for a click, a menu choice or a hot key. It throws away `DECL_MSG_SCRIPT`, by which a task can press another's buttons, and has no command line.
3. A recording is written to `Home.Documents.Captures` as it is made. The icon shows the time. SELECT stops it and ADJUST pauses it.
4. The engine has the frames' memory, the film and a socket to the recorder. It sets a system call filter on itself, under which anything but their use ends it. It takes every frame that waits, and encodes what they come to as one.
5. The film is VP8 in WebM, file type &A63. A cluster begins with a key frame, is at most about five seconds long, and is written whole.
6. The film is finished when the recording is stopped, its window is closed, the screen's mode changes, the recorder has gone, under 64 MB of the disc is free, or a write fails. Time while it is paused, or while wimpd holds the frames back, is not in it.
7. If the engine is killed, the recorder mends the film and shows it. When the recorder starts, it mends each film in Captures that was made by it and not finished, unless an engine has it locked.
8. Trim copies clusters to another file, and encodes nothing again. The copy begins at a cluster that has a picture.
9. If the choice "What the machine plays too" is on, which it is at first, the recorder sends `WD_CAP_SOUND` once wimpd records, and gives the engine the memory it gets. The film then has a track of Opus, stereo at 48 kHz, in packets of 20 ms that follow one another from its start to its end.
10. The sound is soundd's mix before the level and the mute. The engine keeps it within 10 ms of where it was heard, whatever the sound device's clock does. What is played while the recording is paused or waits is not in the film.
11. With no sound to be had, the film is made without it. If soundd ends, the rest of the film is silent. The film's window says which.

## 4. Requirements

| ID | Requirement | From |
|---|---|---|
| M30-R01 | !Capture shall take no picture and start no recording for anything another task sends. | HLD-R33 |
| M30-R02 | Its program's file shall be executable and not readable by the desktop's user. | HLD-R33 |
| M30-R03 | The encoder shall be a process that can open no file and no socket and start no program. | HLD-R33 |
| M30-R07 | A picture that was not saved shall be asked about when its window is closed, unless it was copied, and at Quit and the desktop's shutdown. | K03-R30 |
| M30-R04 | A film that is cut off anywhere after its first cluster shall play, and shall be mended. | `docs/CAPTURE.md` 6 |
| M30-R05 | A film's frames shall decode to what the encoder made, in any decoder that keeps to RFC 6386. | `docs/CAPTURE.md` 6 |
| M30-R06 | A film with sound shall have it from its start to its end, in step with the picture, whatever happens to soundd. | `docs/CAPTURE.md` 6.4 |

## 5. Files

| File | Content |
|---|---|
| `Home.Choices.Capture` | Lines of "name value": `take`, `delay`, `pointer`, `furniture`, `size`, `format`, `quality`, `atonce`, `frames`, `sound` |
| `Home.Documents.Captures` | Recordings, and pictures saved at once, as `Screen-2026-12-06-211503`, `Window-` or `Area-` |

## 6. Verification

`capturetest` has the rules, the files, the encoder, the engine on frames and sound made by the test, the sound on clocks that run fast and slow, a soundd that plays to nothing, wimpd with the test as its recorder and as its presenter, and !Capture driven by clicks and keys. The decoder's test `screen.rs` (`engines/filmcraft/crates/vp8/tests`) decodes the encoder's film. `desktest` has the attempts of another program of the same user on an image.

## 7. Known limitations

- A microphone is not recorded. A desktop or a soundd that is root has no sound to record.
- A film's colours are 4:2:0, so coloured text one pixel wide is softened.
- A recorded window that another lies over is recorded with the other over it. A picture of one is whole.
- In QEMU on a Mac, a page that the Mac draws is blank.

## 8. Related documents

- `docs/CAPTURE.md`, the design
- [wimpd](../key/K01-wimpd.md), [the Wimp protocol](../key/K02-wimp-protocol.md), [the presenter](../key/K11-presenter-display.md)
- [Security](../02-security.md)
