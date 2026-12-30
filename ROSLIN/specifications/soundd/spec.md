# soundd and the music service: specification

soundd is the one process that opens the machine's sound output. It plays
WAV files, which it calls clips, and rings of frames in shared memory,
which it calls streams. It mixes them 10 ms at a time at 48 kHz, applies
the machine's level, keeps every peak below -1 dBFS, and writes the result
to CoreAudio, to an ALSA device, to `beatdropd` for an Apple Silicon Mac's
speakers, to a WAV file or to nothing. The music
service, `roslin-synth`, holds up to eight ABC and MIDI tunes and its live
engines (the chip, General MIDI and the six Felucca engines) on BOX's Synth core, and plays them into a ring of its own that
soundd mixes. This document states what each shall do, in EARS (section
3.1), one behaviour to a requirement, together with what the libriscos
clients must do on their side of the two sockets.

It sits under [K16, sound](../../ROSLINSPEC/key/K16-sound.md), which is the
design and states the requirements at a higher level (K16-Rnn).
docs/SOUND.md is the longer account of the music
service. Every requirement here refines one of K16's, and says which, or
covers a behaviour K16 describes without a requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| soundd: the socket, the requests, clips, streams, the mix, the master stage, the outputs, the choices file, a recording's monitor | `soundd/soundd.cpp`, `soundd/iec958.h`, `proto/soundmon.h` |
| the music service: its socket, its requests, the tune slots, the live engines, the SoundFont, renders, the state file, the ring thread | `synth/roslin-synth.c`, `synth/felucca.h` |
| the names of the music service's socket and of the run directory | `proto/rundir.h` |
| the soundd client's side of the soundd protocol | `libriscos/sound.cpp`, `libriscos/riscos_sound.h` |
| the music client's side of the music protocol: the request procedure, the start on demand, which calls may start the service | `ask()`, `connected()`, `start_service()`, `connect_once()` and the typed calls' choice of `start` in `libriscos/synth.c` |

Out of scope, each covered elsewhere or to have a specification of its own:

- the Synth SWIs, their registers and their mapping of errors (K16 5.8,
  K16-R32), the music star commands (K16 5.9), and the typed calls' own
  checks of file names (K16 5.7), all in `libriscos/synth.c`;
- the game pane's chips (`libriscos/gamepane_sound.c`, K16 5.10 and 8.11,
  K16-R33 to K16-R35) and the GamePane sound SWIs
  ([M07](../../ROSLINSPEC/minor/M07-gamepane.md));
- `soundctl` (`tools/soundctl.cpp`, K16 5.11 and 8.12);
- the start and restart of soundd, its environment and the volume keys,
  which are roslin-init's ([init/spec.md](../init/spec.md) 5.10, INIT-R162);
- RISC OS's own Sound SWIs, which are silent
  ([libriscos/spec/swi-system.md](../libriscos/spec/swi-system.md) 5.11,
  LY-R180);
- !Music's engine, which is a producer of a ring like any other
  ([M12](../../ROSLINSPEC/minor/M12-music.md));
- BOX's Synth core itself (scores, the chip and General MIDI engines, the
  player, `synth_soft()`), which is compiled unchanged;
- the build of these programs and the suites' place in `tests/suites.tab`
  (K16-R36, K16-R37, [K20](../../ROSLINSPEC/key/K20-build-test.md)).

## 2. Terms

K16 1 defines BOX, ABC, a Standard MIDI File, General MIDI, a SoundFont,
the chip engine, the General MIDI engine, a SWI, CoreAudio, ALSA, dBFS and
`AppleT2x6`. This document adds:

| term | meaning |
|---|---|
| a clip | a WAV file being played by soundd |
| a ring, a stream | an ASND ring in a shared buffer that soundd plays (K16 5.3) |
| a producer | the process that writes a ring's frames and its write count |
| `beatdropd` | the program that owns an Apple Silicon Mac's speakers and keeps them safe (docs/SPEAKERS.md) |
| a Felucca engine, a part | one of the service's engines 3 to 8; its part is its number less 3 |
| a chunk | 480 frames, 10 ms at 48 kHz |
| the pump | soundd's thread that opens the output, mixes and writes |
| the level | soundd's level, 0 to 100 |
| `level_max` | the highest effective level the open output allows, 70 or 100 |
| the effective level | the lesser of the level and `level_max` |
| choice mode | `$ROSLIN_SOUND` begins with `choice`: the user turns the output on and off |
| the chosen output | in choice mode, what `sound on` opens: the text after `choice:`, or `device` |
| a widened frame | an ALSA frame other than 16-bit stereo, to which the stereo mix is spread |
| lost | an output that takes no more sound and cannot be made to |
| the choices file | `$ROSLIN_HOME/Choices/Sound` |
| the service | the music service, `roslin-synth` |
| a slot, a handle | one of the service's eight places for a tune; the handle is its index plus 1 |
| the command tune | the tune that `cplay` (the star commands) started, held in `command_slot` |
| the last played | the tune that `play` was last obeyed for, held in `last_played` |
| to retire an engine | to take an engine away from a slot or a live use, fading it if it sounds |
| active | a slot playing and not finished, a live engine sounding, a pending note-off, or a dying engine |
| the lead | how far the service keeps its ring's write count ahead of soundd's read count |
| private | a directory that `lstat()` shows to be a directory, owned by the effective user, and not writable by group or others |
| the run directory | the user's private directory for sockets and state files (K16 7.2) |
| the soundd client | `sound.cpp` |
| the music client | the request procedure of `synth.c` |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is soundd, the music service, the soundd client or the music
client. An optional feature is a platform (Linux, macOS) or a setting of
the environment.

### 3.2 Numbers and traces

A requirement is numbered `SND-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K16 or HLD requirement it refines, or "K16 n.n" for the
section that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R01 | each application is a process of its own: a tune outlives the program that started it |
| HLD-R02 | memory written by two processes only as the shared state lists: the ASND ring |
| HLD-R04 | a fault in one program ends that program alone: a ring cannot make soundd fault |
| HLD-R07 | a client that exceeds a limit has its connection closed, and every other goes on |
| HLD-R18 | only soundd opens a sound output device |

## 5. Requirements

### 5.1 soundd's start

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R01 | U | soundd shall ignore `SIGPIPE`. | K16 8.1 |
| SND-R02 | O | Where it runs on Linux, soundd shall set `PR_SET_NO_NEW_PRIVS` before it serves a client, and shall start no program. | K16 12 |
| SND-R03 | U | soundd shall listen on `$ROSLIN_SOUNDD` when it is set and not empty, and otherwise on `/tmp/roslin-soundd.sock`. | K16 5.1 |
| SND-R04 | U | soundd shall unlink the path, then bind and listen with a backlog of 16 under a umask of 077, so that the socket has mode 0600, and then restore its umask. | K16-R16 |
| SND-R04b | O | Where it runs as root and `$ROSLIN_DESKTOP_UID` names a user, soundd shall give its socket to that user, and read and write the choices file with that user's rights over files. | K16 12 |
| SND-R04a | O | Where `$ROSLIN_SOUNDD_FD` is set, soundd shall serve that descriptor, which is listening already, instead of SND-R04, and shall not remove its name at the end. | K16 5.1 |
| SND-R05 | X | If it cannot bind or listen, then soundd shall print `soundd: cannot listen on PATH` and exit with status 1. | K16 8.1 |
| SND-R06 | U | soundd shall take the output's name from `$ROSLIN_SOUND` when it is set and not empty, and otherwise `device`. | K16 8.1 |
| SND-R07 | U | soundd shall be in choice mode when the name begins with `choice`, and the chosen output shall be the text after `choice:`, or `device` when there is none. | K16 8.1 |
| SND-R08 | U | soundd shall set the level to 30 and read the choices file before it opens any output, so that the user's choice of sound on or off is known first. | K16 8.1 |
| SND-R08a | E | When in choice mode the choices file is used and there is none, soundd shall take the choice as on, keep the level at 30 and save the choices file, so that a new Home has sound at 30% and the output's start level does not replace it. | K16 8.1 |
| SND-R09 | U | soundd shall open its first output on the pump thread: in choice mode the chosen output when the choice is on and `none` when it is off, and otherwise the named output. | K16 8.1, K16 9 |
| SND-R10 | E | When the first open returns within 2000 ms, soundd shall set the level to that output's start level. | K16 8.1 |
| SND-R11 | X | If the first open has not returned within 2000 ms, then soundd shall set the level to 30, log `the output has not opened after 2 s` with the reason, and serve clients without the output. | K16-R12 |
| SND-R12 | E | When the wait for the first open has ended, soundd shall read the choices file again, so that a kept level and mute replace the start level. | K16 8.1 |
| SND-R13 | O | Where `$ROSLIN_SOUND_START_LEVEL` is set and not empty, soundd shall set the level to its value, clamped to 0 to 100, and save the choices file. | K16 8.1 |
| SND-R14 | U | Before it serves clients, soundd shall log the level (with `, muted` when muted), or that sound is off when the output is `none` or the user's choice is off, and then the socket's path. | K16 8.1 |
| SND-R15 | U | The start levels shall be 30 for `none`, 100 for a file, 100 for nothing after a file or device that could not be opened (30 where SND-R132 holds), 80 for CoreAudio, 80 for an ALSA device in 16-bit stereo, and 30 for an ALSA device with a widened frame and for `beatdropd`. | K16 8.1 |

### 5.2 soundd's socket and requests

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R20 | U | soundd shall read a client's requests as lines that end in a newline, and obey each whole line in the order received. | K16 5.1 |
| SND-R21 | E | When a read brings a descriptor with `SCM_RIGHTS`, soundd shall give it to the first whole line of that read only, and close it once that line is obeyed. | K16 5.1 |
| SND-R22 | X | If a descriptor arrives with a read that holds no whole line, then soundd shall close it. | K16 5.1 |
| SND-R23 | X | If a request is not one soundd knows, or is not valid, including `stream` with no descriptor, then soundd shall ignore it and send nothing. | K16 5.1 |
| SND-R24 | U | soundd shall reply only to `get`, `streams` and `sound`, each with one line. | K16 5.1 |
| SND-R25 | U | soundd shall serve at most 64 clients at once, and close at once any connection beyond them. | K16-R17 |
| SND-R26 | X | If a client's unended line exceeds 8192 bytes, then soundd shall forget the client's ring and close its connection. | K16-R17, HLD-R07 |
| SND-R27 | X | If a client does not read its replies, then soundd shall go on serving every other client. | HLD-R07 |
| SND-R28 | E | When a client closes its connection, or a read from it fails, soundd shall forget the client's ring and close the connection. | K16-R11 |
| SND-R29 | U | soundd shall not check its clients' credentials, and shall rely on the socket's mode. | K16 12 |
| SND-R30 | E | When `quit` arrives while the pump is inside an open, soundd shall unlink its socket and end at once with status 0. | K16 8.5 |
| SND-R31 | E | When `quit` arrives otherwise, soundd shall stop the pump, wait for it, close the output, so that a file output writes its last header, unlink its socket and exit with status 0. | K16 8.5 |
| SND-R31a | O | Where `$ROSLIN_SOUNDD_CONTROL_FD` is set, soundd shall take connections that come over that socket, four at once at most, obey `monitor` on each, once and with a descriptor, and close it for anything else. | K16-R42 |
| SND-R31b | U | soundd shall not obey `monitor` on a connection to its public socket. | K16-R42 |
| SND-R31c | S | While a connection has a monitor, soundd shall write each 10 ms of its mix to the monitor's ring, from before the level and the mute and bent by the soft knee, with the time at which it is heard, and shall use nothing that others write in the ring. | K16-R42 |
| SND-R32 | E | When `get` arrives, soundd shall reply `level N mute M out WHAT`. | K16 5.1 |
| SND-R33 | E | When `streams` arrives, soundd shall reply `streams N clips M held D`, then `; rate R queued Q read RD underruns U` for each ring, from the ring's header words. | K16 5.1 |
| SND-R34 | U | WHAT shall be `none`, `file`, `CoreAudio`, `the speakers, through beatdropd (period N)`, or `card C device D (DRIVER), N channels of S at 48 kHz`, with `1 channel` for one, S `16 bits`, `24 bits in 32`, `24 bits in IEC 958` or `32 bits`, and DRIVER `?` when `/proc/asound/cards` does not name it. | K16 5.1 |

### 5.3 Clips

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R40 | E | When `play PATH` arrives, soundd shall play as a clip, from its first frame, the WAV file whose descriptor came with the line, or the file at PATH when none came. | K16 5.1 |
| SND-R40a | U | soundd shall open a PATH that came without a descriptor with the rights of user 102 and no others, even when it is root. | K16 12 |
| SND-R41 | U | soundd shall take a clip only from a regular file of at most 64 MB, and the open of PATH shall not wait on a FIFO or a device. | K16-R07, K16 12 |
| SND-R42 | U | soundd shall take a RIFF WAVE file whose `fmt ` chunk gives format 1 and 16 bits a sample, and whose `data` chunk, after it, holds at least one frame. | K16-R07 |
| SND-R43 | U | soundd shall walk the chunks with each padded to an even length, and cut a chunk whose length runs past the end of the file to that end. | K16 5.2 |
| SND-R44 | U | soundd shall play a mono file's sample on both sides, and the first two channels of a file with more. | K16 5.2 |
| SND-R45 | U | soundd shall take a file at any positive rate. | K16 5.2 |
| SND-R46 | X | If a file cannot be played, then soundd shall log why, without its name, and play nothing. | K16 5.2, K16 10 |
| SND-R47 | U | soundd shall decode each file once and keep it in a cache by the file itself and when it was written, and shall read and decode without holding the mixer's lock. | K16 5.2, K16 9 |
| SND-R48 | E | When a file not in the cache is to be added and the cache holds 64, soundd shall clear the cache first. | K16 5.2 |
| SND-R49 | U | soundd shall play a copy of the cached clip, so that clearing the cache does not change a clip that plays. | K16 5.2 |
| SND-R50 | E | When a clip is to start while four play, soundd shall remove the oldest first. | K16-R06 |
| SND-R51 | E | When a clip's last frame has been mixed, soundd shall remove it. | K16 8.2 |

### 5.4 Streams

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R60 | E | When `stream OFFSET` arrives with a descriptor, soundd shall forget the client's ring, and then check the new one. | K16 5.3 |
| SND-R61 | O | Where it runs on Linux, soundd shall add `F_SEAL_SHRINK` to the descriptor, and refuse the stream with `a stream's buffer cannot be sealed against shrinking ... refused` unless `F_GET_SEALS` then reports that seal. | K16-R08, HLD-R04 |
| SND-R62 | X | If OFFSET is not a multiple of 64, the file is shorter than 64 bytes, or the 64-byte header does not lie inside the file, then soundd shall refuse the stream. | K16 5.3 |
| SND-R63 | U | soundd shall map the whole file shared, for reading and writing. | K16 5.3 |
| SND-R64 | X | If word 0 is not `0x444E5341`, word 1 is not 1, word 3 is not a non-zero power of two, or the frames that word 3 gives end beyond the file, then soundd shall unmap the file and refuse the stream. | K16 5.3 |
| SND-R65 | U | soundd shall record word 3 when the stream begins, never read it again, and mask the read count with that size less one. | K16-R09, HLD-R04 |
| SND-R66 | U | A client shall have at most one ring. | K16 5.3 |
| SND-R67 | E | When `unstream` arrives, soundd shall stop the client's ring and unmap its buffer. | K16-R11 |
| SND-R68 | U | soundd shall write no word of a ring's header but 5 (the read count), 6 (the output rate), 7 (the underruns) and 9 (the device delay), and none of its frames. | K16-R10, HLD-R02 |
| SND-R69 | U | For each chunk, soundd shall write 48000 into word 6 and the device delay into word 9. | K16 5.3 |
| SND-R70 | U | For each chunk, soundd shall read the rate from word 2, take 0 as 48000 and cap it at 768000. | K16 5.3 |
| SND-R71 | U | For each chunk, soundd shall read the gain from word 8, cap it at 256, and multiply the ring's frames by the gain divided by 256. | K16 5.3 |
| SND-R72 | E | When, at a frame of a chunk, the write count less the read count is 0 or exceeds the size, soundd shall add one to word 7, leave the rest of that chunk silent for that ring, and keep the ring. | K16 5.3 |
| SND-R73 | U | soundd shall never move a ring's read count past its write count. | K16 5.3 |
| SND-R74 | U | soundd shall read a ring's frames as interleaved 16-bit left and right samples from byte 64 of the header. | K16 5.3 |
| SND-R75 | O | Where it runs on macOS, soundd shall take any buffer that can be mapped. | K16 12 |

### 5.5 The mix and the master stage

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R80 | U | soundd shall mix every clip and ring into one stereo bus at 48000 frames a second, a chunk at a time. | K16-R03 |
| SND-R81 | U | Each clip shall advance by its rate divided by 48000 at each frame of the bus, and give its nearest earlier frame. | K16 8.2 |
| SND-R82 | U | Each ring shall advance by its rate divided by 48000 at each frame of the bus, with the fraction carried from chunk to chunk, and give the frame at its read count. | K16 8.2 |
| SND-R83 | U | soundd shall sum in 32-bit integers and scale the sum by 1/32768 into floating point. | K16 8.2 |
| SND-R84 | U | The master stage's gain shall be 0 while muted, and otherwise the effective level cubed divided by 1000000. | K16-R04 |
| SND-R85 | U | The master stage shall replace a sample whose magnitude exceeds the knee, 0.75 of the ceiling of 0.8913, by the knee plus the room left times the hyperbolic tangent of its excess divided by that room, keeping its sign. | K16 8.2 |
| SND-R86 | U | soundd shall never write a sample whose magnitude exceeds 0.8913 of full scale. | K16-R05 |
| SND-R87 | U | soundd shall convert each sample to the output's sample, limited to its range: 16 bits, 24 bits in the low three bytes of a 32-bit word, or 32 bits. | K16 8.4 |
| SND-R88 | O | Where the output is CoreAudio, soundd shall mix, apply the master stage and convert on CoreAudio's callback thread, with three buffers of a chunk each, and the pump shall only sleep 100 ms at a time and handle changes of the user's choice. | K16 8.2 |

### 5.6 The level, the mute and the choices file

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R100 | E | When `level N` arrives, soundd shall set the level to N, clamped to 0 to 100, and save the choices file. | K16 5.1 |
| SND-R101 | E | When `louder` arrives, soundd shall add 5 to the level, round down to a multiple of 5, clamp to 0 to 100, unmute and save the choices file. | K16 5.1 |
| SND-R102 | E | When `quieter` arrives, soundd shall take 5 from the level, round down to a multiple of 5, clamp to 0 to 100 and save the choices file, leaving the mute as it was. | K16 5.1 |
| SND-R103 | E | When `mute V` arrives, soundd shall flip the mute for `toggle`, unmute for `0`, mute for any other V, and save the choices file. | K16 5.1 |
| SND-R104 | U | Muting shall keep the level. | K16 5.1 |
| SND-R105 | S | While in choice mode, soundd shall obey `sound on` and `sound off` by setting the user's choice and saving the choices file. | K16-R15 |
| SND-R106 | X | If `sound on` or `sound off` arrives outside choice mode, then soundd shall ignore it. | K16-R15 |
| SND-R107 | E | When `sound` arrives, soundd shall reply `sound on out WHAT` or `sound off out WHAT` in choice mode, and `sound fixed out WHAT` outside it. | K16 5.1 |
| SND-R108 | U | soundd shall read and write the choices file only when `$ROSLIN_HOME` is set and not empty and the output's name does not begin with `file:`. | K16-R14 |
| SND-R109 | U | soundd shall write `level N` and `mute M`, and `sound on` or `sound off` when in choice mode or when the choice is on. | K16 7.3 |
| SND-R110 | U | soundd shall write the choices file as `Sound.new` and rename it over `Sound`, making the `Choices` folder at mode 0755 when it is missing. | K16 7.3 |
| SND-R110a | O | Where `$ROSLIN_SOUND_CHOICES_FD` is set, soundd shall read and write that descriptor as the choices file, in one write of 64 bytes at its start, instead of SND-R110. | K16 7.3 |
| SND-R110b | X | If no level can be read where one is kept, then soundd shall take a level of at most 30. | K16 7.3 |
| SND-R111 | U | soundd shall read `level N` clamped to 0 to 100, `mute M` as muted when M is not 0, and `sound on` or `sound off` as the user's choice. | K16 7.3 |
| SND-R112 | U | `level_max` shall be 70 while an ALSA device of the `AppleT2x6` driver is open, and 100 otherwise. | K16-R20 |

### 5.7 The outputs

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R120 | U | The output `none` shall play nothing and keep time. | K16 8.3 |
| SND-R121 | U | The output `file:PATH` shall write 16-bit stereo at 48 kHz to a WAV file at PATH, with its header written at the start, again whenever another 24000 frames have been written, and when it closes. | K16 8.3 |
| SND-R122 | X | If the file cannot be opened for writing, then soundd shall log `PATH cannot be written: nothing is played` and play to nothing. | K16 10 |
| SND-R123 | E | When a write to a file output fails with `EPIPE`, soundd shall take the output as lost; another failure shall not make it lost. | K16 8.3 |
| SND-R124 | U | The outputs `none` and `file:` shall count the next due time in steps of 10 ms and sleep until it, and when more than 200 ms behind start again from the present time. | K16 8.3 |
| SND-R125 | O | Where it runs on macOS, soundd shall play to CoreAudio for any name other than `none` and `file:PATH`, in 16-bit stereo at 48 kHz, and shall never take it as lost. | K16 8.3 |
| SND-R126 | O | Where it runs on Linux and the name is `device:C,D`, soundd shall open only `/dev/snd/pcmC{C}D{D}p`. | K16 8.4 |
| SND-R127 | X | If that device will not play, then soundd shall log `card C device D will not play: nothing is played` and play to nothing. | K16 10 |
| SND-R128 | O | Where it runs on Linux and the name is any other than `none`, `file:PATH`, `device:C,D` and `speakers`, soundd shall, after the outputs of SND-R131, SND-R134 and SND-R136, try device 0 of cards 0 to 3, then devices 1 to 9 of cards 0 to 3, skipping the card that `/proc/asound/cards` names `Loopback`. | K16 8.4, K16-R21 |
| SND-R129 | X | If no device opens, then soundd shall log `no sound device here: nothing is played` and play to nothing. | K16 10 |
| SND-R130 | U | soundd shall be the only ROSLIN process that opens a sound output device. | K16-R01, HLD-R18 |
| SND-R131 | O | Where a sound card's driver is `vc4-hdmi` (a Raspberry Pi), soundd shall take every name but `none`, `file:PATH`, `device:C,D` and `speakers` as `hdmi`: the first such card whose `eld#0` has a `sad_count` above 0, and then the order of SND-R128. | RASPBERRY-PI 9 |
| SND-R132 | S | While no device is open on such a machine, soundd shall play to nothing, log `no monitor here takes sound: nothing is played until one does`, and look for a monitor every 5 s. | RASPBERRY-PI 9 |
| SND-R134 | O | Where the name is `hdmi` on another machine, soundd shall turn on the pin's `IEC958 Playback Switch` and play to the device of the first card whose `eld#0.N` says `monitor_present 1`; with none, it shall go on as for `device` and look for a monitor every 5 s. | K16 8.4 |
| SND-R135 | U | soundd shall not open a playback device of a card whose driver is `macaudio`. | K16-R43 |
| SND-R136 | O | Where a card's driver is `macaudio` and no headphones are in the jack, soundd shall play through `beatdropd` at `/run/beatdropd/audio.sock`, a whole period of floating point stereo at 48 kHz at a time, and go on as SND-R128 says when it does not answer. | K16-R43 |
| SND-R137 | X | If `beatdropd` closes the socket, or more than 8 packets are unanswered and no answer comes within 200 ms, then soundd shall take the output as lost. | K16 8.3 |
| SND-R138 | S | While soundd plays an Apple Silicon Mac's headphones or speakers, it shall read the jack twice a second and move to the other as the headphones go in or out. | K16-R44 |
| SND-R139 | O | Where the name is `speakers`, soundd shall play through `beatdropd` alone, and to nothing when it is not there. | K16 8.4 |
| SND-R133 | E | When the monitor of the `vc4-hdmi` card that plays has gone and another card's is there, soundd shall move to it within 5 s, unless the name is `device:C,D`. | RASPBERRY-PI 9 |

### 5.8 An ALSA device

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R140 | U | soundd shall drive ALSA through the kernel's PCM ioctls, opening a device with `O_WRONLY \| O_CLOEXEC`. | K16 8.4 |
| SND-R141 | S | While `$ROSLIN_SOUND_FRAME` is unset or empty, soundd shall first ask a device for 16-bit stereo at 48 kHz with 4 periods of 480 frames, and then with whatever periods it has. | K16 8.4 |
| SND-R142 | E | When the device refuses 16-bit stereo, or a frame is forced, soundd shall give the device a frame of its own. | K16 8.4 |
| SND-R143 | O | Where `$ROSLIN_SOUND_FRAME` is `CxB` or `CxBt2`, soundd shall ask for C channels of B bits, and refuse the device unless C is 1 to 8 and B is 16, 24 or 32. | K16 8.4 |
| SND-R144 | U | Without a forced frame, soundd shall prefer 16 bits, then 24 bits in a 32-bit word, then 32 bits, then IEC 958 subframes, take 2 channels when the device allows 2 and otherwise its least number, and refuse the device unless it allows 1 to 8 channels (2 for subframes) and 48 kHz. | K16 8.4 |
| SND-R145 | U | soundd shall give one channel the mean of left and right; for the six channels of the `AppleT2x6` driver, or a forced frame with `t2`, channels 0 to 2 the left and 3 to 5 the right; and otherwise even channels the left and odd channels the right. | K16 8.4 |
| SND-R146 | U | soundd shall set the start threshold to the lesser of the buffer and 1920 frames, and the stop threshold and the silence size to the boundary, so that an underrun never stops the device. | K16 8.4 |
| SND-R147 | U | soundd shall pace a device by its delay when its buffer exceeds 3840 frames. | K16 8.4 |
| SND-R148 | S | While a device is paced by its delay, soundd shall sleep after each write until the device holds at most 1920 frames, and 5 ms when the device reports no delay. | K16 8.3 |
| SND-R149 | U | A device shall start at level 30 with a widened frame and 80 otherwise. | K16 8.4 |
| SND-R150 | E | When a write has returned, soundd shall read the device's delay, and keep it as the device delay when it is above 0 and below 48000 frames, and 0 otherwise. | K16 8.4 |
| SND-R151 | E | When a write fails with `EINTR`, soundd shall write again. | K16 8.4 |
| SND-R152 | E | When a write fails with `EPIPE`, soundd shall prepare the device and write again. | K16 8.4 |
| SND-R153 | E | When a write fails with `ESTRPIPE`, soundd shall try to resume the device up to 100 times, 10 ms apart, while it reports `EAGAIN`, then prepare it and write again. | K16 8.4 |
| SND-R154 | X | If a fourth recovery is needed, the error is another, or a prepare fails, then soundd shall log `the device takes no sound` or `the device cannot be prepared again` with the reason and take the output as lost. | K16 8.4 |
| SND-R155 | O | Where `$ROSLIN_SOUND_BATCH` is N, soundd shall collect N chunks, clamped to 1 to 16, and write them together. | K16 8.4 |
| SND-R156 | E | When a device opens, soundd shall log its description, with `, widened from stereo` for a widened frame. | K16 8.4 |
| SND-R157 | U | In IEC 958 subframes soundd shall send 24-bit samples in bits 4 to 27; a preamble in bits 0 to 3 of 8 for the left of each 192nd frame, 2 for any other left and 4 for the right; even parity over bits 4 to 31; and the channel status 04 82 00 02 0B (hex), then zeros. | RASPBERRY-PI 9 |

### 5.9 The output's lifecycle

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R160 | U | Only the pump shall open outputs, and never while it holds the mixer's lock. | K16 9 |
| SND-R161 | S | While the pump is inside an open, soundd shall go on serving clients. | K16-R12 |
| SND-R162 | E | When the output is lost, soundd shall log `the output is lost (WHAT)` with the retry interval, close it, play to nothing at the clock's pace, and set the next retry 2 s ahead. | K16-R13 |
| SND-R163 | E | When a retry is due, soundd shall open the output again without messages, log `the output is back: WHAT` when it opens, and otherwise set the next retry 2 s ahead. | K16-R13 |
| SND-R164 | E | When, in choice mode, the user's choice differs from the output's state, soundd shall close the output, cancel any retry, open the chosen output or `none`, and log `sound turned on: WHAT` or `sound turned off: WHAT`. | K16 8.2 |
| SND-R165 | E | When the output is closed, soundd shall set the device delay to 0, `level_max` to 100 and WHAT to `none`. | K16 8.4 |
| SND-R166 | U | soundd's main thread shall delete the output only after the pump has ended. | K16 9 |
| SND-R167 | U | One mutex shall guard the clips, the rings, the cache and WHAT, with no other lock held with it; the level, `level_max`, the mute, the device delay and the user's choice shall be atomics. | K16 9 |

### 5.10 The music service: its socket and its start

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R180 | U | The service's socket shall be `$ROSLIN_SYNTH` when it is set and not empty; otherwise soundd's socket's path with `soundd.sock` at its end made `synth.sock`, or with `.synth` added, in that folder when it is private, and otherwise that name's last part in the run directory. | K16 5.5 |
| SND-R181 | U | The run directory shall be `$ROSLIN_RUN` when it is set and not empty; otherwise `/run/roslin` for root when it is private; otherwise `$TMPDIR/roslin-UID`, or `/tmp/roslin-UID` when `$TMPDIR` does not begin with `/`, made at mode 0700 when it is missing. | K16 7.2 |
| SND-R182 | X | If the chosen run directory is not private, then there shall be no run directory, no socket's name, and the service shall not start. | K16-R22 |
| SND-R183 | U | The service shall listen only in a private directory, however its socket's name was chosen. | K16-R22 |
| SND-R184 | X | If there is no socket's name, or the name does not fit a Unix socket address, then the service shall print why and exit with status 1. | K16 8.8 |
| SND-R185 | U | The service shall ignore `SIGPIPE`. | K16 8.8 |
| SND-R186 | E | When it starts and another service answers on its socket's name, the service shall exit with status 0. | K16-R23 |
| SND-R187 | U | Only one service shall listen on a socket's name, also when two start at the same moment. | K16-R23 |
| SND-R188 | U | The service shall unlink its socket's name, bind and listen with a backlog of 16 under a umask of 077, and make the socket close-on-exec. | K16 8.8 |
| SND-R189 | X | If it cannot listen, then the service shall print `roslin-synth: cannot listen on PATH` and exit with status 1. | K16 8.8 |
| SND-R190 | X | If the live chip engine or the ring cannot be made, then the service shall print `roslin-synth: no room for the chip and the ring`, unlink its socket and exit with status 1. | K16 8.8 |
| SND-R191 | E | When it listens, the service shall connect to soundd, write its state file, start the ring thread, and log its path and whether soundd is there. | K16 8.8 |

### 5.11 The music service's requests

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R200 | U | A request shall be one line; `load`, `cplay` and `midi` shall carry LEN bytes after their line. | K16 5.5 |
| SND-R201 | X | If a request's LEN is negative or over 64 MB, then the service shall close the client's connection. | K16 5.5 |
| SND-R202 | U | The service shall obey a request only when its line and all its bytes have arrived. | K16 8.8 |
| SND-R203 | U | Each answer shall be one line, at most 4096 bytes with its newline: `ok` followed by any values, or `error HEX message` with a RISC OS error number in hexadecimal. | K16 5.5, K16 13 |
| SND-R204 | X | If a request is not one the service knows, then it shall answer `error C03C5 Synth: a request that is not known`. | K16 5.5 |
| SND-R205 | U | The service shall serve at most 64 clients at once, and close at once any connection beyond them. | K16 8.8 |
| SND-R206 | U | The service shall read each client into a buffer that starts at 128 KB and doubles whenever less than 64 KB of it is free. | K16 8.8 |
| SND-R207 | X | If a client's unended line exceeds 4096 bytes, or its buffer cannot grow, then the service shall close its connection. | K16 8.8 |
| SND-R208 | X | If a request's line is longer than 2047 bytes, then the service shall refuse it, and not obey the line cut short. | K16 5.5 |
| SND-R209 | U | The service shall answer every request on one thread, each client's in the order they arrived. | K16 9 |
| SND-R210 | U | The service shall make each client's connection close-on-exec, and shall send no answer that can raise `SIGPIPE`. | K16 8.8 |
| SND-R211 | X | If a client does not read its answers, then the service shall go on serving every other client. | HLD-R07 |
| SND-R212 | U | The service shall not check its clients' credentials, and shall rely on its socket's mode 0600 in a private directory. | K16 12 |

### 5.12 Tunes

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R220 | U | The service shall hold at most eight tunes, and a tune's handle shall be its slot's index plus 1, from 1 to 8. | K16-R26 |
| SND-R221 | E | When `load FLAGS LEN NAME` arrives, the service shall read the bytes as a Standard MIDI File when bit 1 of FLAGS is set and as ABC otherwise, put the tune in the first free slot, and answer `ok H`. | K16 5.5 |
| SND-R222 | X | If the bytes cannot be read as a tune, then the service shall answer error `&C03C1` with the reader's reason. | K16 8.10 |
| SND-R223 | X | If eight tunes are loaded, and none is the command tune that `cplay` is to replace, then the service shall answer error `&C03C4`. | K16 8.10 |
| SND-R224 | E | When it loads a tune, the service shall take its title from the first `T:` line at the start of a line of an ABC tune, or from the first track-name event of a MIDI file's first track before any note-on, skipping a 20-byte RIFF wrapper. | K16 7.4 |
| SND-R225 | E | When a tune gives no title, the service shall take it from NAME: for a name with a `/`, its leaf without its `,xxx` suffix or, failing that, its extension; otherwise the part after the last `.` or `:`. | K16 7.4 |
| SND-R226 | U | The service shall make each control character, `\|` and the delete character in a title a space, remove leading and trailing spaces, and keep at most 127 bytes. | K16 7.4 |
| SND-R227 | E | When `play H FLAGS ENGINE TEMPO VOLUME` arrives, the wanted engine shall be ENGINE when it is 1 or 2, otherwise General MIDI for a MIDI file, and otherwise the default engine. | K16 8.10 |
| SND-R228 | E | When General MIDI is wanted and no SoundFont can be loaded, the service shall play the tune on the chip and report no error. | K16-R28 |
| SND-R229 | E | When the tune has no engine or one of another kind, the service shall make an engine of the kind it plays on and retire the old one. | K16 8.10 |
| SND-R230 | X | If the engine cannot be made, then the service shall answer error `&C03C3`. | K16 8.10 |
| SND-R231 | U | `play` shall set the tempo to TEMPO divided by 100, or 1.0 when TEMPO is 0 or less; the gain to VOLUME, capped at 127, divided by 127, or 1.0 when VOLUME is 0 or less; loop when bit 0 of FLAGS is set; and make the tune the last played. | K16 8.10 |
| SND-R232 | E | When `stop H` arrives, the service shall stop the tune's player and release its engine's notes, which die away on their envelopes. | K16 8.10 |
| SND-R233 | E | When `stop 0` arrives, the service shall stop every tune, release every live engine's notes and cancel every pending note-off. | K16 5.5 |
| SND-R234 | E | When `pause H P` arrives, the service shall pause the tune and release its engine's notes when P is not 0, and resume it when P is 0. | K16 8.10 |
| SND-R235 | E | When `seek H TICK` arrives for a tune that has been played, the service shall move it to TICK. | K16 5.5 |
| SND-R236 | X | If `seek` names a tune that has no engine yet, then the service shall answer error `&C03C0`, saying the tune has not been played yet. | K16 8.10 |
| SND-R237 | E | When `status H` arrives, the service shall answer `ok FLAGS TICK END CS LENGTHCS ENGINE`, with FLAGS bit 0 playing, bit 1 paused and bit 2 finished, CS and LENGTHCS in centiseconds at the tune's tempo, and ENGINE 0 when the tune has no engine. | K16 5.5 |
| SND-R238 | X | If `play`, `stop`, `pause`, `seek`, `status`, `free` or `render` names no loaded tune, then the service shall answer error `&C03C0`. | K16 8.10 |
| SND-R239 | E | When `free H` arrives, the service shall retire the tune's engine, clear the command tune and the last played when they name it, and free its score. | K16 8.10 |
| SND-R240 | E | When `cplay MIDI ENGINE LOOP LEN NAME` arrives, the service shall load the new tune, in the command tune's place when no slot is free, play it (on General MIDI for a MIDI tune with ENGINE 0), free the tune that was the command tune, make the new one the command tune and answer `ok H`. | K16 5.5 |
| SND-R241 | X | If `cplay`'s play fails, then the service shall free the slot and answer the error. | K16 8.10 |
| SND-R242 | U | A tune shall keep playing after the program that started it has ended. | K16-R25, HLD-R01 |
| SND-R243 | E | When an engine that sounds is retired and a place among the eight dying engines is free, the service shall release its notes and fade it to nothing linearly over 960 frames before destroying it; otherwise it shall destroy it at once. | K16-R27 |
| SND-R244 | E | When a tune's player has finished its score, the service shall mark it not playing. | K16 8.10 |

### 5.13 The live engines, MIDI and the SoundFont

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R250 | E | When `note CHAN NOTE VEL CS ENGINE` arrives, the service shall mask CHAN with 15 and NOTE with 127, cap VEL at 127, and play a note-off for a VEL of 0 or less. | K16 8.10 |
| SND-R251 | E | When a note has a positive CS, the service shall queue its note-off after CS centiseconds in the first free of 64 places, and queue none when all are in use. | K16 8.10 |
| SND-R252 | U | The live engine shall be ENGINE when it is 1 to 8 and otherwise the default; a Felucca engine shall be made on first use; the live General MIDI engine shall be made on first use, and the chip shall stand for it while no SoundFont can be loaded. | K16 7.4, K16-R28 |
| SND-R253 | E | When `midi LEN` arrives, the service shall play the bytes on the live General MIDI engine: note-off, note-on (velocity 0 a note-off), controller, program change and 14-bit pitch bend, with running status kept from one request to the next, and polyphonic and channel pressure read and ignored. | K16 8.10 |
| SND-R254 | U | In `midi`'s bytes, the service shall pass over every system message with its data bytes, and a SysEx up to `&F7`. | K16 8.10 |
| SND-R255 | E | When `chip CHAN WHAT VALUE` arrives, the service shall set register WHAT of the live chip engine's channel CHAN masked with 15 to VALUE. | K16 5.5 |
| SND-R256 | E | When `soundfont PATH` arrives, the service shall read the SoundFont at PATH, a regular file of at most 512 MB, and answer `ok PRESETS`. | K16 5.5 |
| SND-R257 | X | If the SoundFont cannot be read or is not valid, then the service shall answer error `&C03C2` and keep the one it had. | K16 10 |
| SND-R258 | E | When `soundfont` arrives with no path, the service shall answer `ok PRESETS` for the loaded SoundFont, 0 when none is. | K16 5.5 |
| SND-R259 | E | When `font` arrives, the service shall load the usual SoundFont if none is loaded and answer `ok PRESETS`, or error `&C03C2` when there is none to load. | K16 5.5 |
| SND-R260 | U | The usual SoundFont shall be the first readable of `$ROSLIN_SOUNDFONT`, `$SYNTH_SF2` and `$ROSLIN_RES/Synth/GeneralUser.sf2`. | K16 8.10 |
| SND-R261 | E | When a new SoundFont is loaded, the service shall destroy at once, outside its lock, every General MIDI engine made from the old one, the live and the dying ones too, and stop the tunes that played on them. | K16 8.10, K16-R27 |
| SND-R262 | X | If a SoundFont's path or a render's path names a FIFO or a device, then the service shall refuse it without waiting in its open. | K16 12 |
| SND-R263 | E | When `volume N` arrives, the service shall set the master volume to N, capped at 1024, when N is 0 or more, and answer `ok WAS`. | K16 5.5 |
| SND-R264 | E | When `engine N` arrives, the service shall make N the default engine when it is 1 or 2, and answer `ok WAS`. | K16 5.5 |
| SND-R265 | U | The master volume shall start at 256 and the default engine at the chip. | K16 7.4 |
| SND-R266 | E | When `feinfo`, `feparams PART`, `feget PART INDEX`, `fepresets PART` or `festate PART` arrives, the service shall answer `ok` with the Felucca engines' names, a part's parameters, a parameter's value, a part's presets or the preset that is set. | K16 5.5 |
| SND-R267 | E | When `feset PART INDEX VALUE` or `fepreset PART PRESET` arrives, the service shall set the parameter or the preset for as long as it runs, and answer `ok`, with the preset before for `fepreset`. | K16-R38 to K16-R40 |
| SND-R268 | X | If a Felucca request names a part other than 0 to 5, or an index other than 0 to 12, then the service shall answer error `&C03C5`. | K16-R39 |

### 5.14 Renders

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R270 | E | When `render H ENGINE PATH` arrives, the service shall render the tune with a fresh engine, the Felucca engine ENGINE when it is 3 to 8 and otherwise chosen as for `play`, and a fresh player, into a WAV file at PATH: a 44-byte header, then blocks of 1024 frames through `synth_soft()` until the tune finishes or 600 s have been written, then the header again; and answer `ok FRAMES 48000`. | K16 8.10 |
| SND-R271 | X | If the file cannot be opened or written in full, then the service shall answer error `&C03C1`. | K16 8.10 |
| SND-R272 | X | If the engine cannot be made, then the service shall answer error `&C03C3`. | K16 8.10 |
| SND-R273 | U | A render shall leave the slot's own player and engine as they were. | K16 8.10 |

### 5.15 The state file, `now` and `list`

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R280 | U | The service's state file shall be at its socket's path with `.state` added, and hold one line, `SERIAL HANDLE FLAGS TITLE`. | K16 5.6 |
| SND-R281 | U | HANDLE shall be the command tune while its slot is in use, otherwise the last played, otherwise 0, and FLAGS shall be those `now` reports for it. | K16 5.6 |
| SND-R282 | U | The service shall write the state file only when the handle, the flags, the title or the presence of a SoundFont changes, with SERIAL one more each time. | K16 5.6 |
| SND-R283 | U | The service shall write the state file by unlinking `STATE.new`, making it with `O_EXCL \| O_NOFOLLOW \| O_CLOEXEC` at mode 0600, and renaming it over the state file. | K16-R29 |
| SND-R284 | U | The service shall look at its state before and after each round of its main loop, which wakes at least every 250 ms. | K16 8.8 |
| SND-R285 | E | When the service ends, by `quit`, by soundd's absence or by `SIGTERM`, it shall remove its state file and its socket. | K16 5.6 |
| SND-R286 | E | When `now` arrives, the service shall answer `ok H FLAGS CS LENGTHCS ENGINE WANTED FONT TITLE` for the tune of SND-R281, with FLAGS bit 3 for looping and FONT 1 when a SoundFont is loaded. | K16 5.5 |
| SND-R287 | E | When `now` arrives and there is no tune to show, the service shall answer `ok 0 0 0 0 0 0 FONT ` with its last space. | K16 5.5 |
| SND-R288 | E | When `list` arrives, the service shall answer `ok` and its lines joined by `\|`: for each loaded tune `N  STATUS ENGINE S.CC of S.CC s  E events  TITLE`, STATUS `loaded`, `paused`, `playing` or `stopped`, and ENGINE `chip`, `gm` or empty. | K16 5.5 |
| SND-R289 | E | When `list` arrives, the service shall end with a line of the default engine, the volume out of 256, whether a SoundFont is loaded, not loaded or not installed, its presets and the rate of 48000 Hz, after `Nothing is loaded.` when no tune is, and before a line saying General MIDI is played by the chip when none is installed. | K16 5.5 |
| SND-R290 | E | When `quit` arrives, the service shall answer `ok` and end. | K16 5.5 |

### 5.16 The music service's ring and lifetime

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R300 | U | The service's ring shall be a memfd `roslin-synth-ring` made close-on-exec with sealing allowed on Linux, or on macOS a `shm_open()` object `/rsynth-PID` made with `O_EXCL` at mode 0600 and unlinked at once, of 16384 frames. | K16 7.5 |
| SND-R301 | U | The service shall set the ring's version to 1, rate to 48000, size to 16384, gain to 256 and write count to 2880, and write the magic last. | K16 7.5 |
| SND-R302 | U | The service shall write no word of its ring's header but 0 to 4 and 8. | K16 9, HLD-R02 |
| SND-R303 | U | The service shall send its ring only to a soundd whose user is root or its own effective user. | K16 12 |
| SND-R304 | U | Every 200 ms the ring thread shall look at its connection to soundd, and take a read that gives 0 bytes, or a hard error, as soundd gone. | K16 8.9 |
| SND-R305 | S | While soundd is absent, the ring thread shall try to connect at the first look at least 500 ms after its last try. | K16 8.9 |
| SND-R306 | X | If a try fails when soundd has been absent for more than 5 s, then the service shall end. | K16-R31 |
| SND-R307 | E | When soundd has been absent for more than 1 s and nothing is active, the service shall end. | K16-R31 |
| SND-R308 | E | When nothing has been active for more than 1 s while soundd has the ring, the service shall send `unstream`. | K16 8.9 |
| SND-R309 | S | While soundd does not have the ring and nothing is active, the ring thread shall render nothing and sleep 5 ms at a time. | K16 8.9 |
| SND-R310 | E | When something is active and soundd is connected without the ring, the service shall send `stream 0` with the ring, and take a failed send as soundd gone. | K16 8.9 |
| SND-R311 | S | While soundd has the ring, the ring thread shall render a chunk whenever the write count is less than the lead ahead of the read count, and otherwise sleep 2 ms. | K16 8.9 |
| SND-R312 | E | When the ring's underrun count has changed, the service shall raise the lead by 960 frames, up to 9600. | K16-R30 |
| SND-R313 | E | When 2 s have passed without an underrun, the service shall lower the lead by 480 frames each second, down to 2880. | K16-R30 |
| SND-R314 | S | While soundd is absent, the ring thread shall render a chunk each 10 ms by the clock and discard it, and start again from the present time when more than 200 ms behind. | K16 8.9 |
| SND-R315 | U | To render a chunk, the service shall, under its lock, render each playing slot, count down the note-offs, render the live engines and each dying engine at a gain that falls linearly to 0 over 960 frames, multiply the sum by the master volume divided by 256, and pass it through `synth_soft()` into 16 bits. | K16 8.9 |
| SND-R316 | U | The service shall make engines outside its lock and put them in place under it. | K16 9 |
| SND-R317 | E | When the service ends, it shall wait for the ring thread to end. | K16 8.8 |
| SND-R318 | U | A note asked of the service shall reach soundd's mix within the lead plus one chunk. | K16 13 |

### 5.17 The clients' side

| id | pat. | requirement | trace |
|---|---|---|---|
| SND-R330 | U | The soundd client and the music client shall make every connection close-on-exec, read the listener's user with `SO_PEERCRED` or `getpeereid()` after connecting, and close the connection unless that user is root or the client's effective user. The soundd client also accepts the overflow user (`/proc/sys/kernel/overflowuid`), which is how root outside is seen from a user namespace of the client's own (!GamePane's programs, `apps/browser/hop.c`), but only when the socket file is a socket owned by the client's effective user, in a directory that is sticky or that no group or other user may write. | K16-R18 |
| SND-R331 | U | The soundd client shall connect to `$ROSLIN_SOUNDD` when it is set and not empty, and otherwise to `/tmp/roslin-soundd.sock`. | K16 5.4 |
| SND-R332 | X | If `sound_play()` is given an empty name or one with a character below space, then it shall send nothing and return -1. | K16-R19 |
| SND-R333 | U | `sound_play()` shall send `play PATH` with the file open on one connection that the process keeps, and when the send fails reconnect and send once more. | K16 5.4 |
| SND-R334 | E | When `sound_stream()` is called, it shall open a new connection, send `stream OFFSET` with the descriptor in the same message, and return the connection as the handle. | K16 5.4 |
| SND-R335 | E | When `sound_unstream()` is called, it shall close the handle, which ends the stream. | K16 5.4 |
| SND-R336 | E | When `sound_ask()` is called with an answer buffer, it shall wait for one reply line, up to 500 ms for each part of it, and give it without its newline. | K16 5.4 |
| SND-R337 | E | When `sound_beep()` is called, it shall play `$ROSLIN_RES/Sounds/Beep.wav`, or return -1 when `$ROSLIN_RES` is not set. | K16 5.4 |
| SND-R338 | X | If a music request's line would be over 2046 characters or holds a control character, then the music client shall send nothing and fail with `&C03C5`. | K16 5.7 |
| SND-R339 | U | The music client shall make each control character in a name a space before it puts the name in a request. | K16 5.7 |
| SND-R340 | U | The music client shall send all of a process's requests on one connection, one at a time under a mutex. | K16 9 |
| SND-R341 | E | When the music client cannot connect and the call may start the service, it shall run `$ROSLIN_SYNTH_BIN`, which must be executable, or `roslin-synth` on `PATH`, forked twice, in a session of its own, with descriptors 0 to 1023 closed, `/dev/null` as 0 and 1 and `$ROSLIN_SYNTH_LOG` or `/dev/null` as 2. | K16 8.7 |
| SND-R342 | E | When it has started the service, the music client shall try to connect every 20 ms, up to 150 times. | K16 8.7 |
| SND-R343 | U | The music client shall wait up to 60 s for each read of an answer, and when the exchange fails close the connection, reconnect and try once more. | K16 8.7 |
| SND-R344 | U | The music client shall return 0 for `ok`, the number and keep the message for `error HEX message`, and -1 for no answer or one it does not understand. | K16 8.7 |
| SND-R345 | U | The music client shall start the service only for a call that changes its state, never for `synth_now()`, `synth_status()`, `synth_soundfont()` with no name, a read of the volume or the engine, `*MusicStatus` or `synth_stop(0)`. | K16-R24 |
| SND-R346 | U | The music client shall read a tune's file itself and send its bytes, so that the service opens no tune by a program's name. | K16 12 |

## 6. Interfaces

K16 gives each in full; this document does not repeat them.

| interface | where |
|---|---|
| soundd's socket and requests | K16 5.1 |
| clips | K16 5.2 |
| the ASND ring | K16 5.3 |
| the soundd client's calls | K16 5.4 |
| the music service's socket and requests | K16 5.5 |
| the state file | K16 5.6 |
| the music client's calls | K16 5.7 |
| soundd's state, the run directory, the choices file, the service's state, the rings made | K16 7 |
| configuration | K16 11 |
| limits | K16 13 |
| the start of soundd and the volume keys | [init/spec.md](../init/spec.md) 5.10 |

## 7. Verification

The suites are rows of `tests/suites.tab`. `tests/run-host.sh` gives each
suite its own soundd that writes to a file (K16 14), so no suite makes an
audible sound.

| suite | requirements |
|---|---|
| `iec958test` (`tests/iec958test.cpp`) | SND-R157, and the monitor's list of SND-R131 |
| `soundtest` (`tests/soundtest.cpp`) | SND-R10, SND-R11, SND-R13, SND-R14, SND-R15 (none, file), SND-R30, SND-R41 (`/dev/zero`), SND-R61, SND-R65, SND-R75, SND-R84, SND-R85, SND-R86, SND-R100 to SND-R104, SND-R105 to SND-R111, SND-R121, SND-R123, SND-R124, SND-R161 to SND-R164, SND-R332 |
| `synthtest` (`tests/synthtest.cpp`) | SND-R180 to SND-R182, SND-R186, SND-R191, SND-R221, SND-R222, SND-R224, SND-R227, SND-R228, SND-R231 to SND-R233, SND-R237, SND-R238, SND-R240, SND-R242, SND-R243, SND-R252, SND-R253, SND-R256, SND-R257, SND-R263, SND-R264, SND-R270, SND-R280 to SND-R283, SND-R286, SND-R288, SND-R289, SND-R307, SND-R311 to SND-R315, SND-R318, SND-R86, SND-R341, SND-R345 (`synth_now()`, `*MusicStatus`) |
| `musictest` (`tests/musictest.cpp`) | SND-R60, SND-R63, SND-R64, SND-R67, SND-R72, SND-R334, SND-R335, through !Music's engine |
| `capturetest` (`tests/capturetest.cpp`) | the layout of `proto/soundmon.h`, with sound of its own in soundd's place |
| `batterytest` (`tests/batterytest.cpp`) | SND-R100, SND-R103, through !Battery |
| `ports-browser` (`tests/rosappstest_browser_sound.inc`) | SND-R60 to SND-R72, through the browser's sink |
| the build and inspection | SND-R130 |

Tests we want:

- `play` of a FIFO with no writer, and soundd still answering `get`
  (SND-R41);
- a client that sends `get` many times and never reads, and another client
  still served, for soundd and for the service (SND-R27, SND-R211);
- a ring at 96000 Hz whose write count is one frame ahead, and its read
  count after the chunk (SND-R73);
- two services started at the same moment on one name (SND-R187);
- `SIGTERM` to the service, and the state file and socket after it
  (SND-R285);
- a request line of 3000 bytes to the service (SND-R208);
- `midi` with a song position message between notes (SND-R254);
- the service with a soundd of another user at its socket (SND-R303);
- `$ROSLIN_SYNTH` naming a socket in a folder others may write
  (SND-R183);
- `synth_engine(0)` with no service (SND-R345);
- the 65th client of soundd and of the service, an unended line of 8193
  and 4097 bytes, and a LEN of -1 (SND-R25, SND-R26, SND-R201, SND-R205,
  SND-R207);
- a fifth clip, and a 65th file into the cache (SND-R48, SND-R50);
- the ALSA recoveries, on the loopback card (SND-R151 to SND-R154), the
  loopback card skipped by `device` (SND-R128), and `$ROSLIN_SOUND_BATCH`
  (SND-R155);
- a `stream` refused after a good one, and whether the good one still
  plays (SND-R60).

## 8. Where the code does not yet keep a requirement

Each entry was checked by reading the code at the lines given.

| requirement | what the code does |
|---|---|
| SND-R73 | In `mix()` the ring's emptiness is checked once for each frame of the bus (`soundd.cpp`:310-313), but the read count then moves by the whole of `s.frac` (`soundd.cpp`:316-320). At a rate above 48000 it moves by 2 or more, so with one frame queued the read count passes the write count, every later frame is taken as an underrun, and the read count stays where it is until the producer has written past it. A producer that measures its room as the write count less the read count sees a full ring. The browser's sink accepts up to 96000 Hz (`apps/browser/engine/roslinsink.c`:66) and treats that as full (`roslinsink.c`:189), so a 96 kHz page would stall and then go deaf. Low to medium. Confirmed in the code; the browser's stall needs a run to confirm. |
| SND-R187 | The service probes its name, then unlinks it and binds (`roslin-synth.c`:1272-1282). Two services started together both find no one listening; the second's `unlink()` takes the name from the first, which goes on listening on a socket no one can reach. A client that connected to the first in that moment has its tune played there, where `*MusicStop` cannot reach it, and the first does not end while soundd is there, because it ends only when soundd is absent (`roslin-synth.c`:360-368). A looping tune then plays until the process is killed. Low to medium: it needs two programs to start the service within a few milliseconds. Confirmed in the code; the timing needs a run to confirm. |
| SND-R27, SND-R211 | soundd's client sockets are blocking (`soundd.cpp`:1627) and its replies are plain `write()`s on the main thread (`soundd.cpp`:1379, 1390, 1400). A client that sends `get` lines and never reads fills its socket's buffer, and soundd then blocks in `write()`, serving no one else. The service's answers are likewise blocking `send()`s (`roslin-synth.c`:905) from its one thread. Low: the sockets are the user's own. Confirmed in the code. |
| SND-R303 | `soundd_connect()` (`roslin-synth.c`:186-205) connects to soundd's path, by default in `/tmp`, without reading the listener's user, and the ring thread then sends its ring's descriptor there (`roslin-synth.c`:388). Another user who holds `/tmp/roslin-soundd.sock` while soundd is not running gets the service's ring, which it may read and whose header it may write. The libriscos clients check (SND-R330); the service does not. Low. Confirmed in the code. |
| SND-R183 | `rl_synth_path()` gives `$ROSLIN_SYNTH` as it is (`proto/rundir.h`:100-106), with no check that its folder is private, and the service binds there and writes its state file beside it (`roslin-synth.c`:1296). Low: the variable is set by whoever starts the desktop or a test. Confirmed in the code. |
| SND-R285 | The service sets a handler for `SIGPIPE` alone (`roslin-synth.c`:1255), and removes its state file and socket only at the end of `main()` (`roslin-synth.c`:1389-1390). roslin-init sends `SIGTERM` to every process when wimpd dies (INIT-R144), so the state file is left, and a player that watches it shows the last tune as playing until the service starts again. Low. Confirmed in the code. |
| SND-R262 | `slurp()` opens a SoundFont's path with `fopen()` before it checks for a regular file (`roslin-synth.c`:545-549), and `render_wav()` opens its path with `fopen(path, "wb")` (`roslin-synth.c`:815). A FIFO with no other end blocks the service's one thread, and every client waits 60 s and fails. Low: the path is the client's own. Confirmed in the code; the hang needs a run to confirm. |
| SND-R208 | The service copies a request's line into 2048 bytes with `snprintf()` (`roslin-synth.c`:1357-1358) and obeys what is left; a line whose newline has arrived is taken whatever its length, since the 4096-byte limit applies only while no newline has come (`roslin-synth.c`:1332-1337). `render H E PATH` or `soundfont PATH` with a long path writes or reads a file of the shortened name, which may be another's. Low: the music client sends at most 2046 characters (SND-R338). Confirmed in the code. |
| SND-R254 | `midi_bytes()` steps over a byte of `&F0` or more alone, and a SysEx to its end (`roslin-synth.c`:861-867), but not the data bytes of `&F1`, `&F2` and `&F3`, and it does not clear the running status. The two bytes after a song position (`&F2`) are played as a message of the last status, a stray note or controller. Low. Confirmed in the code. |
| SND-R345 | `get_set()` starts the service whenever the value is 0 or more (`synth.c`:389), so `synth_engine(0)` or `synth_engine(3)`, which only read (K16 5.5), start it; with no program found they fail with -1 instead of giving the starting value. The SWI and `*MusicEngine` pass -1 for a read (`synth.c`:643, 740), so only a direct C call is affected. Low. Confirmed in the code. |
| SND-R252, SND-R228 | `need_bank()` keeps no record of a failure (`roslin-synth.c`:634-643), so while the usual SoundFont exists but cannot be loaded every `play` and every General MIDI `note` or `midi` reads the whole file again (`roslin-synth.c`:699, 788), up to 512 MB, on the service's one thread. Low. Confirmed in the code; the cost needs a run to confirm. |
| SND-R31 | The pump looks at `stop` only at the top of its loop (`soundd.cpp`:1518), and `quit` reads `opening` once (`soundd.cpp`:1687). A `quit` between the pump's look and a retry's open (`soundd.cpp`:1533-1534) waits in `pump.join()` for that open, which on a device that does not answer never returns. Low. Confirmed in the code; the window needs a run to confirm. |
| SND-R233 | `stop_all()` releases the live chip's and the live General MIDI engine's notes and sets every pending note-off's count to 0 (`roslin-synth.c`:728-741), but does not release the Felucca engines' notes. A note that `note` started on one with a length then has no note-off, and sounds until its own envelope ends or for good. Low to medium. Confirmed in the code; what is heard needs a run to confirm. |
| SND-R268 | The six Felucca requests that name a part put the error in `e` with `fail()` and send no answer (`roslin-synth.c`:1093-1141), so a client that asks for a part or an index that is not there waits 60 s, and then asks once more (SND-R343). `synth_fe_param_get()`, `synth_fe_param_set()` and `synth_fe_preset()` check neither (`synth.c`:463-518), so Synth_FEPreset and a setting Synth_FEParam with a bad part hold their program so long. Medium. Confirmed in the code; the wait needs a run to confirm. |

## 9. Known limitations

K16 15 lists them. Those that bear on these requirements:

- soundd resamples by the nearest earlier frame, without interpolation
  (SND-R81, SND-R82).
- soundd replies only to `get`, `streams` and `sound`, so a client cannot
  see that a `play` or a `stream` failed (SND-R23).
- soundd relies on its socket's mode alone (SND-R29). A soundd that is not
  root opens a file that `play` only names with its own user's rights.
- macOS has no seals, so a client can still shorten a mapped ring there
  (SND-R75).
- soundd unlinks its path before it binds (SND-R04), so a second soundd
  takes the name from a running one. Another user who holds the default
  path in `/tmp` keeps soundd from listening at all.
- A socket's path longer than a Unix socket address is cut short by
  soundd and its clients alike, so they meet at the shortened name.
- A device that appears after soundd has started, such as a USB device
  plugged in later, is not opened until soundd starts again (K16-R13).
  A monitor (SND-R132, SND-R134) and an Apple Silicon Mac's headphones
  (SND-R138) are.
- `SIGTERM` ends soundd without its last WAV header; the header is at most
  half a second behind (SND-R121).
- A file output's header holds 32-bit sizes, which overflow after about
  six hours.
- A long render blocks every other request to the service, because one
  thread answers them all (SND-R209), and a client waiting more than 60 s
  sends its request a second time (SND-R343), so a `load` may then take
  two slots.
- With no SoundFont, General MIDI is played by the chip, where BOX gives
  an error (SND-R228).
- Loading a new SoundFont cuts the General MIDI engines without a fade
  (SND-R261).
- The master volume and the default engine are read by the ring thread
  without the lock.
- `sound_play()` is not safe to call from two threads at once (SND-R333).

## 10. Related documents

- [K16](../../ROSLINSPEC/key/K16-sound.md): the design.
- docs/SOUND.md: the music service and the game pane's chips.
- [High-level design](../../ROSLINSPEC/01-high-level-design.md): HLD-R18 and the shared state.
- [init/spec.md](../init/spec.md): roslin-init, which starts soundd and sends the volume keys.
- [libriscos/spec/swi-system.md](../libriscos/spec/swi-system.md): RISC OS's silent Sound SWIs.
- [M12, music](../../ROSLINSPEC/minor/M12-music.md): !Music, a producer of a ring and a client of the service.
- [M07, the game pane](../../ROSLINSPEC/minor/M07-gamepane.md): the pane, whose chips stream to soundd.
- [M02, Appearance and Display](../../ROSLINSPEC/minor/M02-appearance-display.md) and [M13, the desktop gadgets](../../ROSLINSPEC/minor/M13-gadgets.md): the user's controls of the level.
- [K20](../../ROSLINSPEC/key/K20-build-test.md): the build and the suites.
