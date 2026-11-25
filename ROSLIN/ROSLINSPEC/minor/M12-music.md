# M12 Music

`!Music` is ROSLIN's music player. It is two programs. The front end is a small [Declaritive](../glossary.md#d) [task](../glossary.md#t) that shows a control on the [icon bar](../glossary.md#i) and a player window. The engine is a headless process that reads music files, decodes them, keeps the play queue and streams the sound to [soundd](../glossary.md#s). The two talk in lines of text over a Unix-domain socket, which any other program of the same user may also use.

## 1. Purpose

This document specifies the front end, the engine, the line protocol between them, the decoders the engine holds, the application directory and the two tools that maintain the vendored code and the sprites. It covers these sources:

| Source | What it holds |
|---|---|
| `apps/music/music.cpp` | The front end: the icon-bar control, the window description, the painters, the queue surface, the engine client and the hand-off to a running engine |
| `apps/music/engine/engine.cpp` | The engine: the socket server, the requests, the queue and the order of play, the pump thread, the sound ring, fades, gapless joins, tunes, the meter and covers, and the `--probe` and `--decode` modes |
| `apps/music/engine/decode.h`, `apps/music/engine/decode.cpp` | The decoder interface, the format sniffer, the decoders, the resampler, the tag readers and cover downscaling |
| `apps/music/engine/alac.cpp` | A C interface round Apple's Apple Lossless (ALAC) decoder, with checks on its input |
| `apps/music/engine/vendor.c`, `apps/music/engine/vorbis.c` | The compilation units of the vendored single-file decoders |
| `apps/music/codecs/src/lib.rs`, `apps/music/codecs/Cargo.toml` | The Rust library `roslin-music-codecs`: Opus, AAC and Apple Lossless in MP4 |
| `apps/music/music.mk` | The build rules for the engine, the Rust library and the application directory |
| `apps/music/Boot,feb`, `apps/music/Run,feb` | The application's `!Boot` and `!Run` [Obey files](../glossary.md#o) |
| `apps/music/!Sprites,ff9`, `apps/music/Types,ff9` | The application's sprites and the file-type icons |
| `apps/music/vendor/` | The vendored third-party decoders, their `PINS` file and `alac/ROSLIN.patch` |
| `tools/music-vendor.sh` | The check of the vendored files against their pins |
| `tools/mkmusicsprites.py` | The generator of `!Sprites,ff9` |

The engine is not a ROSAPPS [engine](../glossary.md#e). It draws nothing and has no shell. In this document, "engine" always means `!Music`'s engine.

## 2. Context

The front end runs in the desktop like any other Declaritive program. The engine runs in a session of its own, so that it outlives the front end. It never opens a sound device. It writes a shared [ASND ring](../glossary.md#a), and soundd plays that ring. This follows the rule in [the high-level design](../01-high-level-design.md#34-devices-and-services) that only soundd opens a sound output device. ABC and MIDI tunes go to the [music service](../glossary.md#m), `roslin-synth`, when it runs.

```mermaid
flowchart LR
    Filer["Filer"]
    Front["!Music front end"]
    Wimpd["wimpd"]
    Engine["!Music engine"]
    Init["roslin-init media keys"]
    Other["other programs of the user"]
    Files["music files and playlists"]
    Ring["ASND ring"]
    Soundd["soundd"]
    Synth["roslin-synth"]
    Filer -- "run alias" --> Front
    Front -- "Declaritive" --> Wimpd
    Front -- "line protocol" --> Engine
    Init -- "toggle, next, previous, stop" --> Engine
    Other -- "line protocol" --> Engine
    Engine -- "read-only mmap" --> Files
    Engine -- "writes" --> Ring
    Ring --> Soundd
    Engine -- "tunes" --> Synth
    Synth --> Soundd
```

The parts it depends on are specified elsewhere:

- [Sound](../key/K16-sound.md) specifies soundd, the stream interface and the music service.
- [Declaritive](../key/K13-declaritive.md) specifies the window description, the events and the painters.
- [The Wimp client](../key/K03-libriscos-wimp.md) specifies the poll word and the drawing calls the painters use.
- [The OS layer](../key/K04-libriscos-os.md) specifies file types, Obey files and run aliases.
- [roslin-init](../key/K12-init.md) specifies the run directory and the media keys.
- [The Filer](../key/K18-filer.md) runs a file of a claimed type and delivers drags.
- [Build and test](../key/K20-build-test.md) specifies the make rules and the suites.

## 3. Behaviour

### 3.1 The two programs

The front end never decodes. It shows the engine's state and sends the user's actions as requests. The engine owns the queue, the decoders and the sound. Closing the window does not stop playback. Choosing Quit from the menu ends both programs.

Only one engine serves a socket path. An engine that starts and can connect to an existing one ends at once with exit status 0.

### 3.2 Front-end start-up

1. The front end ignores `SIGPIPE` and sets `SIGCHLD` to `SIG_IGN`, so that an engine that ends is never left as a zombie. The application directory is the directory of `argv[0]`. The arguments are `--open` and a list of files.
2. `connect_engine()` connects to the socket path. It reads the peer's user id with `SO_PEERCRED`, or with `getpeereid()` on macOS, and closes the connection unless the id equals `geteuid()`. The check comes before any file name is sent.
3. If an engine answers and files were given, the front end sends `status` and waits up to 1000 ms for the reply. It takes the queue's count from the reply, sends `add` for each file and then `play` with that old count, so that the first new file plays. It sleeps 100 ms and ends with status 0.
4. If an engine answers and no files were given, the front end ends at once with status 0.
5. Otherwise it calls `decl_initialise()` with the task name `Music`, loads `!Sprites` into the sprite [pool](../glossary.md#p) with `ro_icon_sprites()`, and calls `start_engine()`.
6. `start_engine()` forks. The child calls `setsid()`, points its standard input and output at `/dev/null`, and runs `$ROSLIN_MUSIC_ENGINE`, or else `Engine-macos`, `Engine-aarch64` or `Engine-x86_64` in the application directory. The parent tries to connect up to 60 times, 50 ms apart. If every try fails, it reports "The music engine could not be started." and ends with status 1.
7. It reads the theme's colours, registers the painters `cover`, `meter` and `glyph`, creates the player window from its JSON description, and creates a save-as box of file type &AA7 whose default name is `Playlist`.
8. It watches the engine socket with `wimp_poll_word()`. When the socket is readable, the callback appends what arrives to an input buffer and sets the [poll word](../glossary.md#p) when a whole line is there. At the end of the stream it appends a line `gone`.
9. It sends `subscribe` and `queue`, then `add` for each file and `play 0` if there were files. It opens the window if `--open` was given, and enters its `decl_poll()` loop.

```mermaid
sequenceDiagram
    participant F as Front end
    participant E as Engine
    participant W as wimpd
    F->>E: connect
    alt engine running, files given
        F->>E: status
        E-->>F: state ... count N ...
        F->>E: add PATH for each file
        F->>E: play N
        Note over F: ends
    else no engine
        F->>W: decl_initialise
        F->>E: fork, setsid, exec
        F->>E: connect, up to 60 tries
        F->>E: subscribe, queue
        E-->>F: state, queue lines
        loop while running
            E-->>F: state, pos, meter, changed, error
            F->>E: requests from the user's actions
        end
        F->>E: quit
    end
```

### 3.3 Front-end events

After each `decl_poll()`, if the poll word is set, the front end splits its input buffer into lines and handles each one.

| Line from the engine | What the front end does |
|---|---|
| `state ...` | Updates the icon sprite and its help text, the menu's toggle entry and, when the window is open, the title, artist, album, status text, play or pause glyph, and the shuffle, repeat, volume and ReplayGain controls. It asks for the cover when the item changes, and refreshes the Up next menu and the queue when the track changes. It clears the meter when the state is stopped. |
| `pos P D` | Updates the time texts and the seek slider, in tenths of a second. The slider is left alone while the user drags it. |
| `meter ...` | Passes the 16 values to the meter painter. |
| `changed` | Sends `queue`. |
| `queue`, `item`, `end` | Builds the incoming list and then replaces the shown queue with it. |
| `cover W H PATH`, `cover none` | Reads W x H x 4 bytes from PATH and repaints the cover. A cover wider or taller than 200 pixels is ignored. `cover none` clears the cover, and the cover painter then draws a quaver. |
| `lib`, `libend` | Builds the Library tree. |
| `error TEXT` | Reports TEXT with `wimp_report_error()`. |
| `gone` | Reports "The music engine has stopped.", stops watching the socket, closes it and shows an empty player. It does not reconnect. |

The user's actions become requests:

- A SELECT click on the icon-bar control sends `toggle`. An ADJUST click, or any click while the queue is empty and nothing plays elsewhere, opens the window.
- The icon-bar menu's Play/Pause, Next, Previous and Stop entries send `toggle`, `next`, `previous` and `stop`. Its Player entry opens the window. Its Up next submenu lists the next five rows of the queue after the current one, and an entry there sends `play` for that row.
- The window menu's Clear queue entry sends `clear`. Its Even levels entry, which is the ReplayGain setting, sends `gain` with the opposite of the current setting. The three entries of its Tunes play on submenu send `synth auto`, `synth chip` or `synth gm`.
- The window's transport buttons send `toggle`, `previous`, `next` and `stop`. The seek slider sends `seek` with its value divided by 10. The volume, shuffle and repeat controls send their values.
- A file, directory or playlist dropped on the window or on the icon-bar control is refused with an error if its name holds a control character. Otherwise the front end sends `add`, and also `play` with the old count if the player was stopped. Only a dropped file counts. Data saved straight from another task is ignored.
- A drop on the save-as box sends `save PATH`, waits 100 ms and marks the box as saved.
- Quit, from the menu or from the Wimp, sends `quit` to the engine and ends the front end. After more than 20 `decl_poll()` errors in a row the front end also leaves its loop, and it then sends `quit` too.

The Library tab lists the music under `$ROSLIN_HOME/Music`, or under `./Music` when `ROSLIN_HOME` is not set. It asks the engine with `library` the first time the tab is shown, and again on Look again. The front end sorts the rows by artist, album and path, without regard to case. It shows them as a tree of artists, each artist's albums, and the tracks under them. A track with no album sits directly under its artist. Choosing a track adds that file, and Queue all adds every track.

### 3.4 The queue surface

The Queue tab is a [surface](../glossary.md#s) that the front end draws with Declaritive's drawing commands. Each row is 44 [OS units](../glossary.md#o) high and shows the item's number, or a disc for the item playing, its title, its artist and its length, or "refused" for a file that cannot be played. The scroll bar is 36 units wide.

1. A press on the scroll bar scrolls to that place.
2. A second SELECT press on the same row within 50 centiseconds sends `play` for that row.
3. Any other press picks the row and may start a drag. While dragging within half a row of the top or bottom edge, the list scrolls one row, and the drop point is shown as a line 4 units high.
4. On release, if the drop point differs from the row, the front end sends `move FROM TO`.

The keys act on the picked row. Return plays it, Delete or Copy removes it, the up and down arrows move the pick, Page Up and Page Down move it a page, and Space sends `toggle`. A MENU click on a row picks it and opens the window's menu, whose Play and Remove entries act on that row.

### 3.5 Engine start-up and main loop

1. The engine ignores `SIGPIPE` and, on Linux, sets `PR_SET_NO_NEW_PRIVS`. The `--probe` and `--decode` modes run and end here.
2. It finds the socket path. When `ROSLIN_MUSIC` is not set and the user has no private run directory, it reports this on standard error and ends with status 1. If a connect to the path succeeds, another engine is running, and it ends with status 0.
3. It unlinks the path, binds it under umask 077, listens with a backlog of 8, and makes a wake pipe and the ring.
4. It starts the pump thread, described in [the pump](#36-the-pump-and-the-ring).
5. Its main thread polls the listener, the wake pipe and every client. It accepts at most 16 clients and closes any more at once. It reads up to 4096 bytes at a time and handles each complete line with `request()`.
6. After each pass it sends every subscriber the queued error lines, then `changed` if the queue changed, a state line if anything changed, and a `pos` and a `meter` line when playing and at least 190 ms have passed since the last.
7. It ends on `quit`, when `poll()` fails with an error other than `EINTR`, or when it has not been playing and has had no client for more than 60 s. On the way out it joins the pump, stops any tune of its own, stops its stream, and unlinks the cover file and the socket.

All requests and the pump step run under one mutex. A request is handled in full before the pump can run again.

The poll timeout is 200 ms while playing with a subscriber, 1000 ms with a subscriber otherwise, 5000 ms with no clients, and unbounded with clients but no subscriber.

### 3.6 The pump and the ring

The ring is a block of shared memory of 64 + 16384 x 4 bytes, made with `memfd_create()` under the name `roslin-music`. On macOS it is made with `shm_open()` and unlinked at once. Its header follows the [ASND ring](../key/K16-sound.md#53-the-asnd-ring) layout: the engine writes the magic, version 1, rate 48000, size 16384 frames and gain 256. The engine is the only writer and advances the write count in word 4. soundd is the only reader and advances the read count in word 5 and the underrun count in word 7. No lock guards the ring.

The pump thread runs `pump_step()` every 5 ms while playing and every 50 ms otherwise. Each step does this:

1. With a tune playing through the music service, every 20th step that is not paused reads the tune's status and position. When the tune has finished, or the service does not report it as playing or paused, the step moves to the next item or stops. Nothing else is done in that step.
2. It works out the heard item and position: the frames written minus the frames still queued, mapped through the segment list (see the table below).
3. While paused, the step ends here. Otherwise, if a fade has reached silence and an action is pending, it carries the action out: pause, stop, switch to another item or seek.
4. It adds new underruns to the `under` count, but only while there was more to play.
5. If a tune is waiting and the ring has drained, it starts the tune. If the queue is ending and the ring has drained, it stops.
6. It fills the ring until 4800 frames (100 ms) are queued. `make_more()` decodes blocks of 4096 frames, resamples them to 48 kHz and multiplies them by the track's gain. Each sample is then multiplied by the volume factor and the fade, clamped to 16 bits and written. The last 1024 frames, as mono, are kept for the meter.

| Term | Meaning |
|---|---|
| segment | A record of the frame, counted over all frames the engine has made, at which an item's sound starts, with the item's index and the item's position in seconds at that frame |
| heard item | The item actually audible. It lags the item being decoded by the sound still queued in the ring and the sound made but not yet written to it |
| fade | A linear ramp of 240 frames (5 ms) towards 0 or 1, used for pause, stop, switch and seek |
| order | The order of play: the queue's order, or a permutation of it when shuffle is on |
| under | The number of times the ring ran dry while there was more to play |

The volume factor is volume x volume / 10000, where the volume runs from 0 to 100. The track's gain is 10 raised to the ReplayGain in dB divided by 20, limited to 1 divided by the track's peak, or to 1 when the file gives no peak.

### 3.7 Playing a track

`begin_play()` ignores an index outside the queue. It starts the stream with `sound_stream()`. If soundd does not accept it, the engine reports "The sound service is not running: nothing can be played." It moves the place in the order to the item and stops any tune of its own. If something is already playing, the engine fades out first and then switches. Otherwise it opens the item at once and fades in from silence.

`open_item()` opens a decoder for the item, or, for a tune that goes to the music service, marks the tune as waiting. A file that cannot be opened is marked refused and "TITLE: WHY" is reported. `open_from()` then tries the next item in the order, up to one pass through the queue. On success the engine seeks if a start position is given, sets up the resampler again only when the rate changes, works out the track's gain and records a new segment. A switch or a seek fades the sound back in after the new item opens. A gapless join does not fade.

```mermaid
stateDiagram-v2
    [*] --> Stopped
    Stopped --> Playing : play, toggle, resume
    Playing --> Fading : pause, stop, switch, seek
    Fading --> Paused : pause done
    Fading --> Stopped : stop done
    Fading --> Playing : switch or seek done
    Paused --> Playing : play, resume, toggle, seek, next, previous
    Playing --> Stopped : queue ends, remove, clear
    Paused --> Stopped : stop, remove, clear
```

### 3.8 Gapless joins

When a decoder reaches its end, `make_more()` chooses the next item without waiting for the ring to drain.

1. With repeat one, the same item is chosen again. Otherwise the next place in the order is chosen. At the end of the order with repeat all, the order is reshuffled if shuffle is on and play wraps to the start. Otherwise there is no next item.
2. With no next item, the resampler's tail is flushed and the queue is marked as ending.
3. If the next item is a tune for the music service, the tail is flushed and the tune starts when the ring has drained.
4. If the next item has the same rate, the resampler carries on across the join and no sample is lost.
5. If the rate differs, the old resampler's tail is flushed at the old gain, and the new segment starts after it.

A next item that is refused is skipped, and the item after it is tried, up to one pass through the queue.

The Opus decoder drops the stream's pre-skip, and the AAC decoder for MP4 drops the encoder delay that the first edit records and ends at the length the edit list gives. A track's first and last samples are then its own. A decoder that fails partway makes the engine report "TITLE: the file is damaged part of the way through", and the join proceeds as at an end.

### 3.9 Tunes

A tune is an ABC or Standard MIDI file. By default the engine gives it to the music service:

1. `start_tune()` calls `synth_play_file()` with the chosen synthesiser: the default, the chip or General MIDI.
2. It saves the service's volume and sets it to volume x volume x 256 / 10000.
3. The kind is reported as "tune (General MIDI)" or "tune (chip)", from `synth_now()`.
4. Pause, seek and volume are passed to the service. Seeking moves to the same fraction of the tune's ticks.
5. When the tune ends, the service's volume is put back.

If the service cannot play the tune, or `synth here` is set, the engine renders the tune itself through BOX's Synth core at 48 kHz, and the tune is joined to its neighbours like any other track. The rendered length is the score's length plus 2 s for the last notes to die away. The engine renders with General MIDI when the choice is `gm`, or when it is `auto` and the tune is a MIDI file, and otherwise with the chip. General MIDI rendering uses the SoundFont `$SYNTH_SF2` when that is set, or else `$ROSLIN_RES/Synth/GeneralUser.sf2`. When the SoundFont cannot be read, the chip is used. The kind is then reported as "ABC (chip)", "MIDI (General MIDI)" and so on.

While a subscriber is connected, `look_elsewhere()` checks the service's state file on every pass of the main loop. It calls `synth_now()` only when the file's inode or modification time changes. It ignores the engine's own tune. If the service is playing a tune that another program started, the state line's last field names it, and the front end shows it as "Elsewhere, through the synthesiser". While the engine's own state is stopped, pause, resume, toggle and stop act on that tune.

### 3.10 Next, previous, seek and shuffle

- `next` moves to the next place in the order, ignoring repeat one, and wraps to the start at the end.
- `previous` goes back to the start of the track if more than 3 s of it have played. Otherwise it moves to the previous place, wrapping to the last with repeat all.
- While stopped, `next` and `previous` only move the place. Otherwise they play the target, and a pause becomes play.
- `seek SECONDS` is ignored while stopped, when the value is not finite, or while a tune waits to start. It seeks within the heard item, fades, and turns a pause into play. A tune through the music service is sought by the service instead.
- `shuffle 1 [SEED]` makes a new order with the current item first. The generator is an mt19937 seeded with 12345 when the engine starts. When SEED is given, the generator is seeded with SEED first. `shuffle 0` puts the order back to the queue's order.

### 3.11 Adding files

1. The path in the request is decoded from its `%XX` escapes. A bad escape, or a byte below 0x20 or equal to 0x7F, gives the error "That file's name holds a character that cannot be used."
2. A directory is walked. Names are sorted without regard to case. Names that start with a dot or hold a control character are skipped, and links to directories are not followed. Only regular files, or links to regular files, with a music name are taken. A music name ends in `.mp3`, `.mp2`, `.ogg`, `.oga`, `.opus`, `.flac`, `.wav`, `.aif`, `.aiff`, `.aifc`, `.m4a`, `.mp4`, `.aac`, `.mod`, `.s3m`, `.xm`, `.it`, `.mid`, `.midi` or `.abc`, or carries one of the music types &1AD, &1A8, &1CF, &FB1, &FC2, &FD4, &CB6, &1B0, &1AF or &1AE as a `,xxx` suffix. The walk goes at most 12 levels below the directory, stops descending once more than 20000 files are found, and looks at no more than 200000 entries.
3. A playlist (a name ending in `.m3u`, `.m3u8` or `,aa7`) is read line by line, up to 4095 bytes a line. Trailing spaces and line ends are removed, lines starting with `#` are skipped, a UTF-8 byte-order mark is stripped, and relative names are resolved against the playlist's directory. Each line is expanded as an add would be, so a line may name a directory. A playlist inside a playlist is followed, but no deeper. Each line counts towards the 200000 entries.
4. Any other regular file whose name holds no control character is taken as it is, whatever its name. If nothing is found, the error is "LEAF: no music was found there", where LEAF is the leaf name without its type suffix or extension.
5. Each file's tags are read. The title falls back to a title the format itself carries, such as a module's name, and then to the leaf name without its `,xxx` suffix or an extension of up to four characters.
6. With 50 files or fewer, each is opened to learn its length. A single file that is refused fails the add with "TITLE: WHY". Among several, a refused file is left out without a report. With more than 50 files, lengths are learnt as each is played.
7. The items are inserted at the end, or before item N for `insert`, where N is clamped to the queue's range. The queue holds at most 20000 items, and files beyond that are dropped. The order of play is then rebuilt with the current item at the current place.

### 3.12 Covers and the meter

`cover` reads the tags of the heard item, or of the item at the current place when nothing is heard. It takes the first embedded picture: an ID3v2 `APIC` or `PIC` frame, a FLAC `PICTURE` block, a Vorbis comment `METADATA_BLOCK_PICTURE`, or an MP4 `covr` item of JPEG or PNG type. It decodes it with stb_image, which is built for JPEG and PNG only. It box-filters the picture down by a whole factor so that neither side exceeds 160 pixels. It writes the result as premultiplied `0xAARRGGBB` pixels, top row first, to a file made with `mkstemp()` in `${TMPDIR:-/tmp}`, and replies `cover W H PATH`. With no picture it replies `cover none`. The engine makes the file once for each item. When a cover is asked for another item, the old file is unlinked first. The file is also removed when the engine ends.

The meter takes the last 1024 frames, applies a Hann window and a radix-2 FFT, and finds the peak power in each of 16 bands spaced logarithmically from 50 Hz to 16 kHz. Each band's value is its level in dB against a full-scale tone, plus 60, divided by 4, rounded and clamped to 0 to 15.

### 3.13 Media keys and double-clicks

roslin-init watches the keyboard for the Play/Pause, Next, Previous and Stop media keys (`KEY_PLAYPAUSE`, `KEY_NEXTSONG`, `KEY_PREVIOUSSONG` and `KEY_STOPCD`). On each press, but not on auto-repeat, `music_ask()` in `init/machine.c` connects to the socket that `rl_music_path()` names and writes `toggle`, `next`, `previous` or `stop`. It logs the key, and notes when no player is running.

A double-click on a music file makes the Filer run that type's run alias. The alias runs `!Music.!Run` with the file, which runs `!Boot` and then `!RunImage` with the file. If an engine is running, the file is handed to it and played, as in [step 3 of start-up](#32-front-end-start-up). Otherwise the front end and the engine start and play it.

## 4. Requirements

- **M12-R01** The engine shall never open a sound device, and shall send all of its sound to soundd through one ASND ring.
- **M12-R02** The front end shall send no request to an engine whose socket peer has a user id other than its own effective user id.
- **M12-R03** The engine shall bind its socket under umask 077 and, when `ROSLIN_MUSIC` is not set, shall bind it in a run directory private to the user and shall not start when there is none.
- **M12-R04** An engine that finds another engine answering on its socket path shall end with exit status 0.
- **M12-R05** The engine shall accept at most 16 clients at once and shall close any connection beyond that number at once.
- **M12-R06** The engine shall drop a client whose unterminated input exceeds 8192 bytes.
- **M12-R07** The engine shall refuse any path that decodes to a byte below 0x20 or equal to 0x7F.
- **M12-R08** The front end shall escape each control character and each `%` in a path as `%XX` before it sends the path.
- **M12-R09** Titles, artists, albums, paths and error texts in reply lines shall have their tabs and line ends replaced by spaces.
- **M12-R10** The pump shall keep 4800 frames (100 ms) of sound queued in the ring while playing.
- **M12-R11** Pause, stop, a switch of track and a seek shall fade the sound linearly over 240 frames (5 ms).
- **M12-R12** Two consecutive tracks of the same rate shall be joined with no lost or inserted sample.
- **M12-R13** The engine shall resample every track to 48 kHz with a windowed-sinc filter, and shall pass a 48 kHz track through unchanged.
- **M12-R14** The engine shall apply a track's ReplayGain, limited by its peak, while the gain setting is on.
- **M12-R15** The engine shall report each file it refuses at play time, and each file that fails partway, to its subscribers as an `error` line, and shall go on with the next item.
- **M12-R16** The engine shall map every music file read-only and shall refuse files that are not regular, smaller than 4 bytes or larger than 2047 MiB.
- **M12-R17** A panic in the Rust codecs while opening, reading or seeking shall become a refusal, a read error or a failed seek, and shall not end the engine.
- **M12-R18** A directory walk shall go at most 12 levels below its directory, shall not follow links to directories, shall stop descending once more than 20000 files are found, and shall look at no more than 200000 entries.
- **M12-R19** The engine shall give ABC and MIDI tunes to the music service when it is available, and shall render them itself otherwise.
- **M12-R20** While a subscriber is connected, the engine shall report and let its clients control a tune that another program plays through the music service.
- **M12-R21** The engine shall send subscribers a state line whenever its state changes, and `pos` and `meter` lines about every 190 ms while playing.
- **M12-R22** The front end shall learn of the engine's changes from subscribed lines on the socket, without sending periodic status requests.
- **M12-R23** Running `!Music` with files while an engine is running shall add the files to that engine's queue and play the first of them.
- **M12-R24** Closing the player window shall not stop playback.
- **M12-R25** The engine shall end when it has not been playing and has had no client for more than 60 s.
- **M12-R26** The engine shall make its cover file with `mkstemp()`, and shall unlink it when it makes a cover for another item and when the engine ends.
- **M12-R27** `!Boot` shall claim the 14 music file types and set a run alias for each, so that a double-click on such a file plays it.
- **M12-R28** `tools/music-vendor.sh` shall exit with status 1 when any fetched or tree copy of a vendored file differs from the SHA-256 sum in `PINS`.

## 5. Interfaces

### 5.1 Provided: the engine socket

The socket path is given by `rl_music_path()` in `proto/rundir.h`. It is `$ROSLIN_MUSIC` when that is set, and otherwise `roslin-music.sock` in the user's run directory. The run directory is `$ROSLIN_RUN`, or `/run/roslin` for root, or `${TMPDIR:-/tmp}/roslin-UID` with mode 0700. It must be a directory, not a link, owned by the user and not writable by group or others. `$ROSLIN_MUSIC` is used as it is given, without these checks. [roslin-init](../key/K12-init.md) and [the run directory](../key/K16-sound.md#72-the-run-directory) describe the run directory.

Each request is one line of UTF-8 ended by LF. A CR before the LF is removed. The request's name runs to the first space, and the rest of the line is its argument. A path in a request is a Linux path, written with each control character and each `%` as `%XX`, where XX is two hexadecimal digits. Unknown and malformed requests, such as an index out of range or a move to the same place, are ignored without a reply.

| Request | Effect | Reply |
|---|---|---|
| `add PATH` | Adds a file, a directory or a playlist at the end of the queue | none |
| `insert N PATH` | Adds before item N, with N clamped to the queue's range | none |
| `remove N` | Removes item N. Removing the item being heard or decoded, while not stopped, stops playback | none |
| `move FROM TO` | Moves an item | none |
| `clear` | Empties the queue and stops | none |
| `play [N]` | Plays item N. With no N, it resumes a pause or plays the current place | none |
| `pause`, `resume`, `toggle`, `stop` | Transport | none |
| `next`, `previous` | Moves in the order | none |
| `seek SECONDS` | Seeks within the heard item | none |
| `shuffle 0\|1 [SEED]` | Turns shuffle off or on | none |
| `repeat off\|all\|one` | Sets the repeat mode | none |
| `volume N` | Sets the volume, 0 to 100 | none |
| `gain 0\|1` | Turns ReplayGain off or on | none |
| `synth auto\|chip\|gm` | Chooses the synthesiser for tunes | none |
| `synth here\|service` | Renders tunes in the engine, or gives them to the music service | none |
| `status` | Asks for the state | a state line |
| `queue` | Asks for the queue | `queue COUNT CURRENT`, an `item` line for each item, `end` |
| `cover` | Asks for the cover of the heard item | `cover W H PATH` or `cover none` |
| `probe PATH` | Asks what a file is, without decoding all of it | `probe ok ...` or `probe bad<TAB>WHY` |
| `library DIR` | Walks DIR as an add would and reads each file's tags | a `lib` line for each file whose tags can be read, then `libend N`, where N is the number of files found |
| `save PATH` | Writes the queue as an M3U playlist | `saved`, or `error The playlist could not be saved there.` when the file cannot be closed. When the file cannot be opened, the error goes to the subscribers instead and this client gets no reply |
| `subscribe` | Asks to be told of changes | a state line |
| `quit` | Ends the engine | none |

The replies and events have these forms, in which `<TAB>` is a tab character:

| Line | Fields |
|---|---|
| `state S index I count N pos P dur D shuffle B repeat R volume V gain B under U` | Then `<TAB>TITLE<TAB>ARTIST<TAB>ALBUM<TAB>KIND<TAB>ELSEWHERE`. S is `stopped`, `playing` or `paused`. I is the heard item, or while stopped the item at the current place, or -1. P and D are seconds to two places, and D is -1 when the length is not known. KIND is empty unless I is the item being played. ELSEWHERE is empty, or the title of a tune another program plays, preceded by `(paused) ` when it is paused. |
| `queue COUNT CURRENT` | CURRENT is the heard item, or -1 while stopped |
| `item I SECONDS OK<TAB>TITLE<TAB>ARTIST<TAB>ALBUM<TAB>PATH` | SECONDS is -1 when the length is not known. OK is 0 for a refused file |
| `probe ok RATE CH FRAMES<TAB>KIND<TAB>TITLE<TAB>ARTIST<TAB>ALBUM<TAB>GAIN<TAB>WxH` | RATE and CH are the file's own. FRAMES is -1 when the length is not known. GAIN is the ReplayGain in dB to two places, or empty. WxH is the cover's size after downscaling, or empty |
| `probe bad<TAB>WHY` | The decoder's reason, or "the name holds a character that cannot be used" |
| `lib<TAB>ARTIST<TAB>ALBUM<TAB>TITLE<TAB>PATH` | One music file |
| `changed` | The queue changed (subscribers only) |
| `pos P D` | The heard position and length (subscribers only) |
| `meter L0 ... L15` | Sixteen band levels, low to high, each 0 to 15 (subscribers only) |
| `error TEXT` | An error (subscribers only) |

### 5.2 Provided: command lines

| Command | Behaviour | Exit status |
|---|---|---|
| `Engine` | Serves the socket | 0, or 1 when it cannot start |
| `Engine --probe FILE...` | Prints a probe line for each file. For a file that opens, it decodes it all, stopping after 3 hours of sound, and then prints `decoded N`, where N is in frames at the file's rate | 0 |
| `Engine --decode FILE OUT.wav [SECONDS]` | Writes what would be played, from SECONDS in, as a 16-bit stereo 48 kHz WAV file of at most 1 hour. It applies no ReplayGain and no volume | 1 if the file cannot be opened, the seek fails or OUT.wav cannot be made, 2 if the file is damaged partway, otherwise 0 |
| `music [--open] [FILE...]` | The front end, as described in [start-up](#32-front-end-start-up) | 0, or 1 when the engine cannot be started |

### 5.3 Provided: the application directory and file types

`!Music` holds `!Boot`, `!Run`, `!RunImage` (the front end), `!Sprites`, `Types` and one engine binary, `Engine-macos`, `Engine-aarch64` or `Engine-x86_64`. `!Boot` sets `Music$Dir`, loads `!Sprites` and `Types` with `IconSprites`, names the file types with `File$Type_XXX` and sets `Alias$@RunType_XXX` to `Run <Music$Dir>.!Run %%*0` for each of them. `!Run` runs `!Boot` and then `!RunImage` with its arguments.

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

The types &A65, &A66 and &A67 are ROSLIN's own choices. [The OS layer](../key/K04-libriscos-os.md) maps the matching file extensions to all of these types in `libriscos/os.cpp`.

### 5.4 Provided: files the engine writes

| File | Format |
|---|---|
| Cover pixels | `${TMPDIR:-/tmp}/roslin-music-cover-XXXXXX`: W x H x 4 bytes of premultiplied `0xAARRGGBB` pixels, top row first |
| Saved playlist | M3U: a line `#EXTM3U`, then for each item `#EXTINF:SECONDS,ARTIST - TITLE` followed by the item's path as the queue holds it. SECONDS is rounded to a whole number, or is -1 when the length is unknown. With no artist the title stands alone |

### 5.5 Internal: the decoder interface

Every decoder implements one `Decoder` interface in `apps/music/engine/decode.h`. It gives the kind, the rate, the channel count, the length in frames (-1 when not known) and a title, and it reads and seeks in frames of stereo float at the file's own rate. `read()` returns the frames read, 0 at the end and -1 when the file is damaged. Each decoder reads from a `FileMap`, the whole file mapped read-only with `mmap()`. `open_decoder()` chooses the decoder from the file's first bytes, after skipping an ID3v2 header, in this order:

| First bytes | Decoder | Kind reported |
|---|---|---|
| `RIFF`, `RF64` or `RIFX` with `WAVE` | dr_wav | WAV |
| `FORM` with `AIFF` or `AIFC` | dr_wav | AIFF |
| `fLaC` | dr_flac | FLAC |
| `OggS` with a Vorbis, Opus or FLAC first packet | stb_vorbis, Rust, dr_flac | Ogg Vorbis, Opus, FLAC |
| `OggS` with any other first packet | none | refused |
| `ftyp` at byte 4 | Rust | AAC or Apple Lossless |
| `MThd` | tune | MIDI (...) |
| 0xFF and an ADTS header | Rust | AAC |
| 0xFF and an MPEG audio header | dr_mp3 | MP3, for MP2 files too |
| `.abc` extension, or a first line `X:` after blank lines and `%` comments | tune | ABC (...) |
| a tracker module that libxmp-lite recognises | libxmp-lite | the module's type, such as Protracker, or "Module" |
| `.mp3` or `.mp2` extension | dr_mp3 | MP3 |

Anything else is refused with "this is not a kind of music file that is played". A decoder must report a rate from 2000 to 768000 and at least one channel. Mono is doubled to stereo. Of more than two channels, the dr_libs decoders play the first two. The Rust decoders play the left and the right, which for AAC and Apple Lossless with three or more channels are the second and third. Nothing is downmixed.

Modules are mixed at 48 kHz with spline interpolation, are played once without looping, and end at the module's own length.

The resampler in `decode.cpp` is a windowed-sinc filter of 32 taps and 256 phases under a Blackman-Harris window. Its cut-off is 0.94 of the lower of the two Nyquist frequencies. At equal rates it copies the frames unchanged.

The Rust library offers five C calls: `rmc_open()`, `rmc_info()`, `rmc_read()`, `rmc_seek()` and `rmc_close()`. `rmc_open()`, `rmc_read()` and `rmc_seek()` catch a panic, which becomes a refusal ("the file is damaged (its reader stopped)"), a read error or a failed seek. `rmc_open()` takes a copy of the file's bytes. `rmc_read()` gives one or two interleaved channels. `apps/music/engine/alac.cpp` offers `rmalac_new()`, `rmalac_decode()` and `rmalac_free()` for the Rust library to call. `rmalac_new()` refuses a configuration outside these limits: a frame of 64 to 65536 samples, a depth of 16, 20, 24 or 32 bits, 1 to 8 channels and a rate of 1000 to 768000. `rmalac_decode()` refuses an access unit shorter than 4 bytes or longer than the frame's samples at 5 bytes each plus 4096 bytes. It copies each access unit into a buffer followed by zero bytes, because Apple's decoder does not check for the end of its input.

The tag readers read ID3v2 versions 2.2 to 2.4 and ID3v1, Vorbis comments in FLAC, Ogg Vorbis and Opus, MP4 `ilst`, RIFF INFO, the AIFF NAME and AUTH chunks, an ID3 chunk inside RIFF or AIFF, a MIDI file's first track name, and ABC `T:` and `C:` fields. Text that should be UTF-8 and is not valid UTF-8 is read as Latin-1. Control characters become spaces, the ends are trimmed, and each field is cut to 300 bytes on a character boundary. The ReplayGain comes from `REPLAYGAIN_TRACK_GAIN` and `REPLAYGAIN_TRACK_PEAK`, or from an Opus `R128_TRACK_GAIN`, which is converted by adding 5 dB.

### 5.6 Used

| Interface | From | Used for |
|---|---|---|
| `sound_stream()`, `sound_unstream()`, the ASND ring | [Sound](../key/K16-sound.md) | Playing the ring |
| `synth_play_file()`, `synth_status()`, `synth_pause()`, `synth_stop()`, `synth_seek()`, `synth_volume()`, `synth_now()`, `synth_state_path()` | [Sound](../key/K16-sound.md) | Tunes through the music service |
| `decl_initialise()`, `decl_create()`, `decl_set()`, `decl_open()`, `decl_poll()`, `decl_closedown()`, `decl_register_painter()`, `ds_dragging()`, the surface commands, the tree widget | [Declaritive](../key/K13-declaritive.md) | The front end's window, save box and queue |
| `wimp_poll_word()`, `wimp_iconbar_animate()`, `wimp_read_palette()`, the paint calls, `wimp_text_width()`, `wimp_report_error()` | [The Wimp client](../key/K03-libriscos-wimp.md) | Watching the socket, the icon-bar sprite, painting and errors |
| `ro_icon_sprites()` | [The OS layer](../key/K04-libriscos-os.md) | Loading `!Sprites` |
| Palette entries 1 (background) and 7 (text) | [The look](../key/K10-gfx-look.md) | Choosing dark or light painting |
| `rl_music_path()` in `proto/rundir.h`, which uses `rl_run_dir()` | [roslin-init](../key/K12-init.md) | The socket path |
| BOX's Synth core (`modules/synth`) | BOX | Rendering tunes in the engine |
| `filmcraft-aac`, `filmcraft-opus`, `filmcraft-ogg`, `filmcraft-isobmff` | The engines repository | The Rust codecs |
| dr_wav 0.14.6, dr_flac 0.13.4, dr_mp3 0.7.4, stb_vorbis 1.22, stb_image 2.30, libxmp-lite 4.7.0, Apple ALAC | Vendored in `apps/music/vendor` | The other decoders and cover decoding |
| `memfd_create()`, `mmap()`, Unix sockets, `SO_PEERCRED`, `prctl()`, `poll()`, threads | Linux | The ring, files, the socket and the pump |

## 6. Configuration and files

| Setting | Read by | Meaning |
|---|---|---|
| `ROSLIN_MUSIC` | both | The full path of the engine socket |
| `ROSLIN_RUN` | both | The run directory |
| `ROSLIN_MUSIC_ENGINE` | front end | The engine program to start |
| `ROSLIN_HOME` | front end | The Library lists `$ROSLIN_HOME/Music`, or `./Music` when it is not set |
| `TMPDIR` | both | Where the engine makes the cover file, with `/tmp` as the default. It also places the run directory when `ROSLIN_RUN` is not set |
| `SYNTH_SF2` | engine | The SoundFont for General MIDI rendered in the engine. When it is set, `ROSLIN_RES` is not consulted |
| `ROSLIN_RES` | engine | The resources root, holding `Synth/GeneralUser.sf2` |
| `Music$Dir` | `!Run` | The application directory, set by `!Boot` |
| `File$Type_XXX`, `Alias$@RunType_XXX` | the Filer | The types' names and run aliases, set by `!Boot` |
| `BOX_ROSGD` | `tools/mkmusicsprites.py` | The BOX tree that holds the sprite writer |

The engine keeps its settings only while it runs. They start as volume 100, gain on, shuffle off with seed 12345, repeat off, synthesiser `auto` and tunes given to the service.

The build is in `apps/music/music.mk`. The engine is built for the host with `$(HOSTCC)` and `$(HOSTCXX)`, which default to clang, and for each box target, `aarch64` and `x86_64`, with `zig cc` and `zig c++` as a static musl program. It is linked with the Rust library that `cargo build --locked --release` makes for that target, with BOX's Synth core compiled from `modules/synth`, and with the vendored decoders. Apple's `ALACDecoder.cpp` is compiled on its own as gnu++14 with warnings off. The engine binary is copied in as `Engine-NAME.new` and then renamed, so that a running copy is never overwritten in place. [Build and test](../key/K20-build-test.md) describes the general rules.

`tools/mkmusicsprites.py OUT` writes a sprite file to OUT, and `apps/music/!Sprites,ff9` in the tree is its output. The sprites are 32 bits a pixel with a 1-bit mask. They are the application sprites `!music` (34 x 34 pixels) and `sm!music` (17 x 17 pixels), the stopped control `mus_s`, and the control while playing, `mus_p0` to `mus_p12`, and while paused, `mus_h0` to `mus_h12`, each 34 x 34 pixels. The number is the progress in twelfths, drawn as a line along the foot of the icon. The tool uses BOX's sprite writer, `ports/rospdf/tools/mksprites.py`, under `$BOX_ROSGD`, or under `../A7232ToolChain/rosgd` beside the repository when that is not set.

The front end chooses the sprite as the position x 12 / length + 0.5, clamped to 0 to 12, and sets it with a one-frame `wimp_iconbar_animate()`. A tune that another program plays through the music service shows as `mus_p0`, or `mus_h0` when it is paused.

`tools/music-vendor.sh [SCRATCH]` fetches each vendored library again with `curl` into SCRATCH, or into a new `mktemp -d` directory. It takes ALAC, dr_libs and stb at their pinned commits and libxmp-lite 4.7.0 as its release archive, whose own SHA-256 sum it checks first. It applies `alac/ROSLIN.patch` to the fetched ALAC files. It then compares the SHA-256 sum of both the fetched file and the tree's file with the sum in `apps/music/vendor/PINS`, and names each file that differs on standard error. It changes nothing in the tree. It ends with status 1 on any difference, and with a non-zero status when a fetch fails.

## 7. Errors and limits

### 7.1 Errors

The engine sends errors to its subscribers as `error TEXT` lines. The front end shows each one with `wimp_report_error()`.

| Text | Cause |
|---|---|
| That file's name holds a character that cannot be used. | A path with a bad escape or a control character |
| LEAF: no music was found there | An add that found no file |
| TITLE: WHY | A single refused add, or an item refused at play time, which is then shown as refused |
| TITLE: the file is damaged part of the way through | A decoder failed after it started |
| The sound service is not running: nothing can be played. | soundd did not accept the stream |
| The playlist could not be saved there. | `save` could not open the file. A failure to close it is sent to the asking client alone |

The reasons a decoder gives include "the file cannot be read", "the file is empty", "the file is too large (2 GB at most)", "the WAV or AIFF file is damaged, or of a kind that is not played", "the FLAC file is damaged", "the MP3 file is damaged", "the Ogg Vorbis file is damaged", "the module is damaged, or of a kind that is not played", "the module cannot be played", "the tune cannot be read", "the synthesiser cannot start" and "the file's rate or channels make no sense". Most reasons from the Rust codecs start with "Ogg:", "Opus:", "MP4:", "AAC:" or "Apple Lossless:". Others are "no Opus stream in this Ogg file", "the decoder gave fewer channels than the file says" and "the file is damaged (its reader stopped)".

The engine reports start-up failures on standard error. The front end reports "The music engine could not be started." and "The music engine has stopped.".

### 7.2 Limits

| Limit | Value |
|---|---|
| Ring size | 16384 frames (341 ms) |
| Sound kept queued | 4800 frames (100 ms) |
| Fade | 240 frames (5 ms) |
| Pump period | 5 ms playing, 50 ms otherwise |
| Service tune status | every 100 ms |
| `pos` and `meter` lines | about every 190 ms |
| Idle end | 60 s |
| Clients | 16, listen backlog 8 |
| Read size, unterminated line | 4096 bytes, 8192 bytes |
| Wait on a full socket during a send | 200 ms at a time. When a wait ends without room, the line is lost, and the socket is shut if part of the line was sent |
| Queue | 20000 items |
| Directory walk | 12 levels, 20000 files, 200000 entries |
| Playlist line | 4095 bytes. A longer line is read as several |
| Lengths read at add time | 50 files or fewer |
| File size | 4 bytes to 2047 MiB |
| Rate | 2000 to 768000 Hz |
| Tag field | 300 bytes |
| Cover data, cover image | 16 bytes to 64 MiB, 64M pixels |
| Cover after downscaling | 160 pixels a side. The front end accepts at most 200 |
| `--probe`, `--decode` | 3 hours, 1 hour |
| Engine start wait | 60 tries, 50 ms apart (3 s) |
| Hand-off status wait | 1000 ms |
| Double-click on a row | 50 cs |

## 8. Verification

The suite `musictest` (`tests/musictest.cpp`) checks this component. `tests/suites.tab` names it with a limit of 300 s on the host and 400 s in a box. It sets `SYNTH_SF2` to a missing file, so that tunes render on the chip. `tools/mkmusictest.py` makes the test files kept in `tests/data/music`, and the suite writes its WAV and AIFF files itself.

| Part | What it checks |
|---|---|
| Files | Each of 19 test files, one for each format and variant, is probed for its kind, rate, channels and tags and decoded for its pitch and length. Each is decoded from 0.75 s in. A 24-bit Apple Lossless file decoded after the seek matches the whole file frame for frame. Truncated copies and 40 damaged copies of each file are refused or played without a crash. A wide cover gives 160 x 1. A file that is not music is refused |
| Names | The socket is in `$ROSLIN_RUN` when `$ROSLIN_MUSIC` is unset. The engine does not start without a private run directory |
| Live | The queue is played to a soundd that writes a file: each track at its place and pitch, no quiet run of 48 frames or more at each join, no underruns, pause and resume, seek within 60 ms, ReplayGain and volume levels, move, remove, save, playlists, directories, shuffle and repeat, a playlist naming `/sys` answered promptly, control of a tune elsewhere, and quit |
| Front | A private wimpd: the icon's colours in each state, SELECT and ADJUST, the menus, the window's fields and tags, the slider seek, the Library tree, a drop on the window, playback with the window closed, Stop, Quit ending both programs, and files run the way the Filer runs them with no player running |

`tools/music-vendor.sh` is a manual check of the vendored files and is not a suite.

## 9. Known limitations

- The AAC decoder is an AAC-LC decoder. WMA, Musepack, WavPack and DSD are not played.
- MP2 and bare ADTS AAC do not record their encoder lead-in, so their first few milliseconds are kept and the join is not gapless.
- A tune through the music service is joined to its neighbours by the clock, not to the frame, so a gap of a few milliseconds is possible.
- Of more than two channels, only two are played, with no downmix.
- Only the first sound track of an MP4 file and the first Opus stream of an Ogg file are played.
- Running `!Music` with no files while an engine is running ends at once without showing a front end.
- The front end does not reconnect when the engine ends.
- With more than 50 files in one add, lengths are unknown until each file plays.
- Seeking within a tune through the service moves by a fraction of its ticks, not by exact time.
- The Up next menu follows the queue's order, not the shuffled order.
- The cover is painted at 2 units to a pixel, so a 160-pixel cover is wider than the 276-unit cover box and overflows it.
- A paused engine with no clients ends after 60 s, as a stopped one does.
- The engine applies no seals to its ring's memory itself.
- A directory walk holds the engine's lock, so a large add briefly holds up the pump, within the walk's limits.
- The `gain` and `synth` requests send no reply.

## 10. Related documents

- [The high-level design](../01-high-level-design.md), in particular [devices and services](../01-high-level-design.md#34-devices-and-services) and [the shared state](../01-high-level-design.md#8-the-shared-state)
- [The glossary](../glossary.md)
- [Sound: soundd, the synthesiser and sound for programs](../key/K16-sound.md)
- [Declaritive: declared windows](../key/K13-declaritive.md)
- [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md)
- [libriscos: the OS layer](../key/K04-libriscos-os.md)
- [roslin-init and the machine](../key/K12-init.md)
- [The Filer and Filer_Action](../key/K18-filer.md)
- [Graphics: the look, themes, sprites, fonts and vector icons](../key/K10-gfx-look.md)
- [ROSAPPS: the application shell and engines](../key/K14-rosapps.md)
- [Build, packaging and test system](../key/K20-build-test.md)
- [The game pane](M07-gamepane.md), which shares the music service's chips
- [Web and documents](M11-web-documents.md)
- [Games and scene presenters](M15-games-scenes.md)
