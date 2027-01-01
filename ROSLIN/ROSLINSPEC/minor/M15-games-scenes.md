# M15 Games and scene presenters: Tidewind, scenes, tiles, the tower and film

This component lets BOX's games and its block-drawn applications run on ROSLIN. It has three parts. Tidewind is BOX's platform game in C, built as a Linux program that plays inside [the game pane](M07-gamepane.md). The games stage copies BOX's nine BBC BASIC games, mends them and tokenises them for `!BASIC`. The scene presenters turn the blocks that three [ROSAPPS](../key/K14-rosapps.md) engines write into pixels for the shell: !Tower's tower, !Metropole's tile map and !Antiquity's 3D scene, with a fourth GPU presenter for !Movies' films.

## 1. Purpose

Some of BOX's applications do not draw their own pictures. Their engine writes a description of the picture, called a block, into shared memory, and BOX's GPU presenter draws it with shaders. ROSLIN has no such presenter inside the shell, so this component draws those blocks. It also builds the games that BOX ships, so that they run on ROSLIN without changes to their game logic.

The component has these parts:

- `apps/tidewind/`: the Tidewind application directory and its launcher, `tw_roslin.c`.
- `tools/games-stage.py`: the staging of BOX's BASIC games.
- `gfx/tower/`: !Tower's processor twin, a Rust static library.
- `gfx/tiles/`: !Metropole's processor twin, a C++ library.
- `gfx/scene/`: `roslin-scene`, !Antiquity's processor twin, a separate program under the GPL (GNU General Public Licence), with the test programs `scene-probe` and `scene-fixture`.
- `gfx/tower-gl/`, `gfx/scene-gl/`, `gfx/tiles-gl/` and `gfx/film-gl/`: the four GPU helpers.
- `tools/box-gl.py` and `tools/build-gl-presenters.sh`: the tools that make and build the GPU helpers. The second also builds !Terminal's, the 3D games' and `roslin-3d`, which are not part of this component.

Terms that come from RISC OS and from BOX are defined in the [glossary](../glossary.md). [BOX](../glossary.md#b) is the 64-bit RISC OS system whose applications ROSLIN runs. A name that begins with `!`, such as `!Tower`, is an [application directory](../glossary.md#a). A suffix such as `,fe6` gives a file's [file type](../glossary.md#f) in hexadecimal, written &FE6 in RISC OS notation. An [engine](../glossary.md#e) is the program that does an application's work, and the [shell](../glossary.md#s) is the ROSAPPS program that gives it windows. A sequence count that is odd while a block is being written, and even once it is whole, is a [seqlock](../glossary.md#s).

A twin is a processor re-implementation of one of BOX's GPU shaders for one kind of block. It draws the same pixels as the shader. Every twin is both the fallback, used whenever no GPU helper runs, and the pixel reference that a GPU helper's frame is compared against.

A GPU helper is a separate glibc program built on the GPU helper library, `gfx/gpulayer` (see [the GPU helper library](../key/K11-presenter-display.md#510-the-gpu-helper-library)). It runs under chroot in the [Mesa root](../glossary.md#m) and draws into buffers that the presenter shows as a [GPU layer](../glossary.md#g).

The file `gfx/scenes/widgets.json` is not part of this component. It is a [Declaritive](../key/K13-declaritive.md) window holding every control, used for screenshots of [the look](../key/K10-gfx-look.md).

## 2. Context

The ROSAPPS shell, `apps/rosapp/rosapp.cpp`, is the only caller of the twins and the only starter of the GPU helpers. It links the tower and tile twins into itself and runs the scene twin as a child process. The engine writes its block into the engine buffer, the shared memory described in [the page buffer](../key/K14-rosapps.md#71-the-page-buffer), and tells the shell in a text line. The shell then draws the page's pixels with a twin, or asks a GPU helper to draw the frame into a GPU layer.

Tidewind is started by the filer like any application, and runs on the canvas that `!GamePane` gives it. The BASIC games are files that [BBC BASIC](../key/K15-bbc-basic.md) runs.

```mermaid
flowchart LR
    Engine["ROSAPPS engine"] -- "block in the buffer" --> Shell["Shell apps/rosapp"]
    Shell --> Tower["gfx/tower twin"]
    Shell --> Tiles["gfx/tiles twin"]
    Shell -- "pipes and fd 3" --> Scene["roslin-scene"]
    Shell -- "socket fd 3, buffer fd 4" --> GL["GPU helpers *-gl"]
    GL -- "DMA-BUF frames" --> Present["Presenter"]
    Shell -- "page pixels" --> Wimpd["wimpd"]
    Filer["Filer"] --> TW["!Tidewind"]
    TW -- "posix_spawn" --> GP["!GamePane"]
    GP -- "ROSLIN_TARGET=gamepane" --> TW
    Stage["tools/games-stage.py"] --> Games["out/games"]
    Games --> Basic["!BASIC"]
```

The kinds of block, and who draws each, are these.

| Application | Block | Processor twin | GPU helper | Installed as |
|---|---|---|---|---|
| !Tower | `struct ros_tower` (live) and `ros_tower_art` | `gfx/tower`, linked into the shell | `roslin-tower-gl` | `!Tower/Tower-gl` |
| !Metropole | `struct ros_tiles` | `gfx/tiles`, linked into the shell | `roslin-tiles-gl` | `!Metropole/Tiles-gl` |
| !Antiquity | `ros_scene3d` (live) and up to 8 asset pages | `roslin-scene`, a child process | `roslin-scene-gl` | `!Antiquity/Scene-gl` |
| !Movies | the FILM block | the engine draws the frame itself | `roslin-film-gl` | `!Movies/Film-gl` |

The film helper also goes into `!Reel` as `!Reel/Film-gl` (`docs/PLAYER.md`).

## 3. Behaviour

### 3.1 Tidewind started from the filer

`!GamePane` runs a program with no arguments, so Tidewind carries its arguments through the environment variable `TIDEWIND_ARGS`. The program `Tidewind,fe6` has file type &FE6, which `!GamePane` claims. It has two modes, chosen by `ROSLIN_TARGET`.

```mermaid
stateDiagram-v2
    [*] --> Launcher : ROSLIN_TARGET is not gamepane
    [*] --> Game : ROSLIN_TARGET=gamepane
    Launcher --> Spawned : !GamePane found and spawned
    Launcher --> Failed : no !GamePane
    Spawned --> [*] : exit 0
    Failed --> [*] : exit 1
    Game --> [*] : tw_main returns
```

1. The user double-clicks `!Tidewind`. Its `!Run,feb` sets `Tidewind$Dir`, runs `IconSprites <Tidewind$Dir>.!Sprites` and runs `<Tidewind$Dir>.Tidewind %*0`.
2. `libriscos/lowmem.c`'s `main()` runs `ro_main()` on a thread whose stack lies below 2 GB, and its allocator keeps the heap below 2 GB too (see [the SWI layer](../key/K05-swi-layer.md)).
3. `ro_main()` reads `/proc/self/exe`. It reads the system variable `GamePane$Dir` with `OS_ReadVarVal` (R4=3, expanded), converts the value with `ro_host_path()` and checks that `<dir>/!RunImage` is executable.
4. If that fails, it removes two components from its own path and tries `<parent>/!GamePane/!RunImage`.
5. If neither exists, it prints "Tidewind is played in !GamePane, and there is no !GamePane to be found" and returns 1.
6. It unsets `ROSLIN_START_TOKEN` and `ROSLIN_TASKWINDOW`. It joins its arguments with spaces into `TIDEWIND_ARGS`, or unsets that variable when there are none. The joined text is held in 512 bytes, and an argument that does not fit is left out.
7. It starts `!GamePane` with `posix_spawn()` and the argument vector {`!GamePane`'s `!RunImage`, its own path}, and returns 0. If the spawn fails, it prints "!GamePane could not be started" and returns 1.
8. `!GamePane` runs `Tidewind,fe6` with `ROSLIN_TARGET=gamepane`. If the program has no arguments and `TIDEWIND_ARGS` is set, `ro_main()` splits the variable at spaces into at most 30 words, unsets it and calls `tw_main()` with its own program name followed by those words. Otherwise it calls `tw_main()` with its own arguments.

`tw_main()` is BOX's `main()`, renamed at compile time. The game draws through the `GamePane_*` SWIs that `libriscos/gamepane.c` provides over the canvas (see [the game pane](M07-gamepane.md)). Its effects go through `GamePane_Effect`, which `libriscos/gamepane_sound.c` plays on an emulated sound chip through soundd (see [the game pane's chips](../key/K16-sound.md#510-the-game-panes-chips)). Its tunes are played by the band (`apps/gamekit/band`) in the arrangements of `apps/tidewind/music.h`: `apps/tidewind/tw_band.h` is put in front of `tidewind.c`, and gives its calls for music to `tw_band.cpp`. That also reads the M key and `Choices:Games.Music`. The hall of fame is read from `Choices:Tidewind.Hall` and written to `<Choices$Write>.Tidewind.Hall`.

### 3.2 Staging the BASIC games

The make target `out/games/.staged` runs `python3 -I tools/games-stage.py` with BOX's games directory, RISC OS's BASIC sources, `basictok.py` and the output directory.

1. The script removes and recreates the output directory.
2. For each directory whose name starts with `!`, it copies every file except `NOTES.md` and `!RunImage,fd1`. It reads `!RunImage,fd1` as Latin-1 text.
3. If the game has a `Sprites,ff9` file, `mend_sprites()` converts each old-format 1-bit mask into an 8-bit mask. In the old mask a set bit means transparent. In the new mask &FF means solid. The function asserts the file's shape before it changes it.
4. `room_for()` raises `DIM spr%`, `spr%!0` and `sprsize%` so that the sprite area holds the file plus 4 bytes, rounded up to 4096 bytes.
5. `vdu_size()` rewrites each `VDU 23,17,7` command into the form RISC OS 5 reads. When the flag value is 6 it halves the sizes, which turns OS units into pixels.
6. The script applies the per-game mends in its `MENDS` table and asserts that each one applies.
7. It writes the program with LF line ends and runs `basictok.py` to make `!RunImage,ffb`. It asserts that each tokenised file is larger than 1000 bytes.
8. It asserts that at least 9 games were staged.

A mend is an asserted source fix made at staging time. The mends are these.

| Game | Mend |
|---|---|
| !Mine | Line 380 gets ` TO ,, pl% : path%?pl% = 13` appended. Lines 730 and 740 exchange mouse button masks 1 and 4. |
| !Simon | Line 1590's `buf%?len% = 0` becomes `= 13`. The second line numbered 1540, which is empty, becomes line 1545. |
| !Invaders | `LINEY%` becomes `ZLINEY%` and `TOPY%` becomes `ZTOPY%`. |
| !Artillery | `FNwind$` becomes `FNwind`. |

The nine games are !Artillery, !Invaders, !Lander, !Mine, !Pong, !Reversi, !Simon, !Snake and !Sokoban. Each keeps BOX's `!Run` unchanged. The build copies `out/games` to `out/<target>/games` for each target.

### 3.3 A tower frame

The shell binds a page as [binding a page](../key/K14-rosapps.md#82-binding-a-page) describes. For an `AppConfig` with `tiles` and `tower` and without `scene3d`, it marks the page as drawn by the shell, gives clicks in the whole tower's pixels, and sends the engine `tower 16777216 20971520`. The shell does not choose a presenter at all for an `AppConfig` without `tiles`.

```mermaid
sequenceDiagram
    participant E as Engine
    participant S as Shell
    participant G as Tower-gl
    participant T as Tower twin
    S->>E: tower LIVE ART
    E->>S: tower
    S->>S: bump frame count at LIVE+8
    S->>G: draw ZOOM X Y SECS
    alt helper usable
        G->>S: posted
    else no helper
        S->>T: roslin_tower_render()
        T->>S: 0 drawn
    end
    S->>E: shown
```

1. The engine writes its live and art blocks and says `tower`. The shell calls `draw_tower()`.
2. The zoom is the document's width in pixels at the window's scale (the window's extent) divided by 1500, because the tower is 375 cells of 4 units. The time is the local minutes times 60 plus the seconds. The GPU helper also gets the fraction of the second from the real-time clock. The view origin is clamped at 0.
3. The shell adds 2 to a count of its own and stores it atomically at byte 8 of the live block. The engine leaves that frame count at 0, so the shell supplies it.
4. The shell tries the GPU helper with `gl_frame()` and the line `draw ZOOM X Y SECS`. If that succeeds, the frame is the helper's.
5. Otherwise it calls `roslin_tower_render()` into the page's pixels. On 0 it calls `rosapps_drawn()` for the whole page. On 1 it keeps the last picture. Any other result is logged once as "the tower could not be drawn (N)".
6. The twin returns 2 for a null pointer or an empty target. It checks that the live block and the art block's head fit the buffer. It returns 1 if the live block's frame count is odd, or if the count differs when it reads the block a second time. It checks that the size in the art block's head is at least the head's size and that the whole art block fits the buffer.
7. It rebuilds its textures when the art's generation or size changes, or when the 25-word live key changes. The key is the 8 `gen` words, the 16 `room_gen` words and the flags.
8. It renders the whole tower at the zoom, clipped to the target rectangle and to the tower's edge, and copies the rows into the page at its stride. An empty clip returns 0 with nothing drawn.
9. The engine is told `shown`. After `rosapps_drawn()`, the ROSAPPS library says `shown` when the window's redraw of that damage is done. With a GPU helper, the shell says `shown` itself when the helper says `posted`. A frame that the twin keeps back with result 1 gets no `shown`.

### 3.4 A tile map frame

A tile map is !Metropole's city: a grid of tile numbers, a list of sprites, an overlay and the pictures they are cut from. For an `AppConfig` with `tiles` and with neither `tower` nor `scene3d`, the shell marks the page as drawn by the shell, gives clicks in the whole map's pixels, and sends the engine `tiles 33554432`. The engine writes the block, says `tiles`, and writes nothing more until it is told `shown`.

1. The shell calls `tiles_taken()`, which calls `roslin_tiles_take()` for the document. While a GPU check runs, the shell defers this step.
2. `roslin_tiles_take()` checks the magic `0x53454C54` ("TLES") and version 4. It checks the geometry: the map is 1 to 128 squares on each side, the tile edge is at least 4 pixels, the atlas's columns fit its width, the atlas is at most 1024 x 4096 pixels, and the buffer holds the whole atlas.
3. If the art number, the atlas size or the tile size changed, it copies the 1024 class words, the 2048 x 1024 sprite sheet and the atlas with its material bytes. It builds the levels and marks everything for redraw.
4. It marks the squares that changed and their neighbours. A change to the overlay, the quality, the daylight, the back colour or the geometry marks everything. It marks the old and new rectangles of each sprite and of the outline.
5. If the GPU helper may run, meaning it has not failed and `Tiles-gl` is an executable in the application directory, `tiles_copy()` copies the block to the shell's own copy at 64 MB. The count at byte 8 of the copy is odd while the copy is made and even afterwards. The atlas is copied only when the art changes.
6. `draw_tiles()` sends `draw EXTW EXTH X Y SECS` to the helper if one is usable and something changed. Otherwise it calls `roslin_tiles_draw()`.
7. The shell tells the engine `shown`.

A level is the atlas at half size. Each texel of a level is the rounded mean of a 2 x 2 box. Its material is the commonest of the four, or water if two or more are water, with the lamp bit ORed in. Levels are made by halving while the tile edge is even, half of it is at least 4, and the atlas's width and height are both even.

`roslin_tiles_draw()` works as follows.

1. It picks the largest level that is not shrunk past half its size.
2. It turns the marked squares into pixel rectangles. A full redraw uses strips of 16 rows.
3. It renders each pixel with the emulation of BOX's `tlsh`, `tlsh_hd` and `spsh` shaders, in single-precision floating point. A pixel outside the map gets the back colour with alpha 255. The sprites are laid over the map.
4. It uses as many threads as the smallest of the hardware's concurrency, 8, the number of jobs, and the number of pixels divided by 20000 plus 1.
5. It returns the rectangle it wrote.

The quality, in byte 52 of the block, chooses the drawing mode. Quality 0 shows the art as it is, with nearest-texel lookup. Quality 1 smooths it. Quality 2 or more smooths it, shades it from slopes and lamps, and moves the water. The View menu offers Classic, Smooth, Enhanced, HD and Night.

Moving water is drawn again as time passes. In the shell's poll loop, when the map has no GPU layer and either a GPU helper is running or the last twin draw had moving water in view, the shell redraws with `water` set at most once every 200 ms or 6 times the last water draw's time, whichever is longer. With a GPU layer, the shell redraws the water each time the helper says `posted`.

### 3.5 An Antiquity scene frame

For an `AppConfig` with `scene3d` and `tiles`, the shell marks the page as drawn by the shell and sends the engine `scene3d 16777216 29360128 3`. The engine writes the live block and its asset pages, page i at the pages offset plus i times 16 MB, and says `scene3d`.

```mermaid
sequenceDiagram
    participant S as Shell
    participant R as roslin-scene
    S->>R: spawn Scene-ARCH SIZE, buffer on fd 3
    S->>R: draw W H LIVE PAGES 60
    R->>R: parse Scene3d, check sizes
    alt frame count odd
        R->>S: busy
    else frame whole
        R->>R: Twin draw, then draw_hud
        R->>S: drawn
    end
    S->>S: rosapps_drawn()
```

1. `draw_scene()` tries the GPU helper with the line `draw`. Failing that it calls `scene_cpu()`.
2. `scene_cpu()` starts `Scene-macos`, `Scene-aarch64` or `Scene-x86_64` from the application directory once, with pipes on descriptors 0 and 1 and the buffer on descriptor 3. It ignores `SIGPIPE` and sets close-on-exec on its own ends.
3. It writes `draw W H 16777216 29360128 60` and reads one line in reply. The 60 is the byte offset of the page's pixels.
4. `roslin-scene` checks that the output frame fits the buffer and that the live offset is below the pages offset, which is within the buffer. It parses the scene from the bytes between the two offsets. It answers `busy` if the frame count is odd. It does not read the count a second time.
5. It reloads its assets when the epoch or any page's generation changes. It uses at most 8 pages, takes each page's size as at most 16 MB, and answers an error if a page does not fit the buffer. It draws the scene with Antiquity's `Twin`, draws the heads-up display with `draw_hud()`, and copies the RGBA pixels to the output offset.
6. On `drawn` the shell calls `rosapps_drawn()` for the whole page. Replies other than `drawn` and `busy` are logged once as "the scene could not be drawn: REPLY".

### 3.6 A GPU helper's life

The shell's `gl_start()`, `gl_frame()` and `gl_line()` run each helper. The start, the pipe to the helper and its end are libriscos's: `rosapps_gl_start()`, `rosapps_gl_say()` and `rosapps_gl_stop()` in `libriscos/rosapps.cpp`, which other programs use too. [GPU layers end to end](../key/K11-presenter-display.md#87-gpu-layers-end-to-end) describes the layer itself.

```mermaid
stateDiagram-v2
    [*] --> NotTried : state 0
    NotTried --> Started : fork and fexecve, state 1
    NotTried --> Stopped : refused
    Started --> Ready : ready RENDERER, state 2
    Started --> Stopped : nogpu or EOF
    Ready --> Layer : gpu lines and gpu on
    Layer --> Ready : page size changes
    Ready --> Stopped : nogpu, EOF or error
    Layer --> Stopped : nogpu, EOF or error
    Stopped --> [*] : state -1, never retried
```

1. `gl_start()` runs once per document. It is refused if `ROSLIN_GPU_OFF` is set or if `/tmp/roslin-gpu-off` is a regular file owned by the user.
2. The root is `$ROSLIN_GL_ROOT` or `/roslin/gl`. For software GL tests it is the path held in `/tmp/roslin-gl-soft` or `/tmp/roslin-gl-soft.<App>`. The root must hold `usr/lib` and, except for software GL, a render node `/dev/dri/renderD128` to `renderD135`. The helper program must be an executable in the application directory, and the document must have an engine buffer descriptor.
3. The shell makes a socket pair and forks. In the child the socket becomes descriptor 3, the buffer descriptor 4 and the program file descriptor 5, close-on-exec. Descriptors 6 to 1023 are closed and signals are unmasked. The child changes its root with `rl_own_chroot()` (`proto/own_chroot.h`), in a user namespace of its own when the task is not root, and calls `chdir("/")` and `fexecve()` on descriptor 5.
4. The helper maps the buffer on descriptor 4 and brings up EGL on a render node. The node is `$ROSLIN_RENDER_NODE` if that is set. Otherwise it is the render node of the first card with a connected display, or `/dev/dri/renderD128` if none is found. The helper says `ready RENDERER`, or says `nogpu WHY` and exits 1. The film helper also says `nogpu` if its shader does not compile.
5. When the page size changes, or the layer has gone, the shell sends `page W H`. Before the first page, and whenever the desktop's size or the panel's changes, `density N` says how many of the panel's pixels there are to one of the desktop's, in thousandths. On a denser panel the helper may draw more pixels than the page has (`docs/GPU-LAYER.md`). The helper makes three GBM buffers and answers `gpu N W H FOURCC STRIDE OFFSET MODHI MODLO` with their DMA-BUF descriptors, or `gpu 0` if it cannot make them. The shell offers them to wimpd with `rosapps_gpu()`, or `rosapps_gpu_part()` for a film. It answers `gpu on` with the layer's block and wake descriptors, or `gpu off refused N`.
6. The shell sends `draw ARGS`. The helper acts only on the newest one. It answers `drawn` if it read the frame back into the page, or `posted` if the frame reached the panel or was passed over for a newer one. It also says `posted` when there is nothing to draw, so that the engine is not held up.
7. On `nogpu`, or the end of the socket or a read error, `gl_stop()` sends `quit`, closes the socket, removes the layer, waits up to 50 times 10 ms and then sends `SIGKILL`. The state becomes -1. The shell logs "rosapp: !App is drawn by the processor: WHY" and redraws with the twin. For a film it sends the engine `film cpu`.

The meaning of `posted` depends on the kind. For the tower and the scene the shell tells the engine `shown`. For a tile map it redraws the water, since the engine was told `shown` when its block was copied. For a film it sends `film shown`.

### 3.7 Comparing the GPU with the twin

The check compares one GPU frame with the twin's frame for the same block.

1. The user creates `/tmp/roslin-gl-check` or `/tmp/roslin-gl-check.<App>` as a regular file of their own.
2. At the next `gl_frame()` the shell removes the file, sends `check` together with the frame's `draw` line and records the time.
3. The helper reads its next frame back and says `checked NOTE ARGS`. The note names the block's frame.
4. The shell draws the same frame with the twin.
   - `tower_checked()` copies the whole buffer while the live block's count is even and unchanged, trying up to 20 times. It requires that frame to equal the note. When it does not, it sends `check` again, at most 20 times in the life of the shell. It compares only the tower's area.
   - `tiles_checked()` requires the note to equal the shell's copy count. It calls `roslin_tiles_again()` and draws the whole view. While a check runs, the shell asks for no other frame and takes no block. It gives up after 3000 ms and then takes any block that was deferred.
   - `scene_checked()` requires the live block's frame to equal the note, and asks again in the same way as the tower. It then compares with `roslin-scene`'s frame.
   - `film_gl_checked()` has the engine draw frame N, with `film check N` and `film checked N`.
5. `gl_compare()` takes each pixel's difference as the largest of its red, green and blue differences. It appends a line to `<stem>.txt`, and writes the same line to standard error, with the number of pixels that differ, the numbers that differ by more than 2/255 and 8/255, and the largest and mean differences. It writes `<stem>-gpu.ppm` and `<stem>-cpu.ppm`.

### 3.8 A film frame

[Films](../key/K14-rosapps.md#816-films) describes !Movies' engine side.

1. `film_try()` starts `Film-gl` once per document, if the application directory holds it as an executable. On `ready` the shell tells the engine `film gpu`.
2. The engine says `film OFFSET N X0 Y0 X1 Y1`. If no ready film helper runs, the shell answers `film cpu`. If the box is not inside the page, it answers `film shown`. Otherwise it sends `page W H X Y PW` for the viewer's box if it changed, and then `draw OFFSET N`.
3. `fgl_draw()` refuses an offset that is not a multiple of 4 or that leaves less than 64 bytes. It makes up to 8 tries. If the count in word 2 is odd it sleeps 250 µs. Otherwise it checks the header and the plane offsets against the room left in the buffer, uploads the Y, Cb and Cr planes as `GL_R8` textures, and accepts the frame only if word 2 is unchanged after the upload. The textures are remade only when the size changes.
4. It draws one quad over the whole layer. Each output pixel is the rounded mean of the source pixels it covers. Output column i covers source columns from i x src / dst up to the larger of (i + 1) x src / dst and that start plus 1, clipped to the source. Rows work the same way, and the rows are flipped. The Cb and Cr samples are averaged in the same way over the half-size planes.
5. It converts the colour with integers, as the engine's `rgb.rs` does, for BT.709 limited range. With C = 298(Y - 16), D = Cb - 128 and E = Cr - 128, red is (C + 459E + 128) >> 8, green is (C - 55D - 136E + 128) >> 8 and blue is (C + 541D + 128) >> 8. Each is clamped to 0 to 255.
6. On `posted` or `drawn` the shell sends the engine `film shown`. If the engine says `film failed`, the shell stops the helper. On `film off` the shell removes the layer.

## 4. Requirements

- **M15-R01** `Tidewind,fe6` shall run the game when `ROSLIN_TARGET` is `gamepane`, and shall otherwise start `!GamePane` with its own path as the program and exit.
- **M15-R02** Tidewind shall pass its command-line arguments to the copy that `!GamePane` runs through `TIDEWIND_ARGS`.
- **M15-R03** Tidewind shall unset `ROSLIN_START_TOKEN` and `ROSLIN_TASKWINDOW` before it starts `!GamePane`.
- **M15-R04** Tidewind shall return 1 with a message on standard error when no `!GamePane` can be found or started.
- **M15-R05** Tidewind shall be built from BOX's 21 C files unchanged, with `main` renamed `tw_main`, as a static 32-bit-clean program for `aarch64` and `x86_64`.
- **M15-R06** The games stage shall stop with an error when any mend does not apply, when a sprite file has an unexpected shape, when a tokenised file is 1000 bytes or smaller, or when fewer than 9 games are staged.
- **M15-R07** The games stage shall make each staged sprite area large enough for its sprite file plus 4 bytes, rounded up to 4096 bytes.
- **M15-R08** Every twin and every GPU helper shall check every size and offset in an engine-written block against the buffer before it reads the bytes they name.
- **M15-R09** The tile twin shall clamp the sprite count to 256 and the tile count to 1024, and shall draw tile numbers at or above the tile count as tile 0.
- **M15-R10** The scene presenters shall use at most 8 asset pages.
- **M15-R11** The tower twin and the film helper shall not draw a frame whose sequence count is odd or changes while the frame is read.
- **M15-R12** `roslin_tower_render()` shall return 1 for a frame that is being written, so that the shell keeps the last picture.
- **M15-R13** `roslin_tiles_draw()` shall draw only the squares that changed since the last draw unless the view, the output or the block's look changed.
- **M15-R14** The tile twin shall draw from the largest level of the atlas that is not shrunk past half its size.
- **M15-R15** The tile twin shall use no more than 8 threads in one draw.
- **M15-R16** The shell shall redraw a tile map's moving water no more often than every 200 ms or 6 times the last water draw's time, whichever is longer.
- **M15-R17** The shell shall copy a tile map block before it tells the engine `shown`.
- **M15-R18** `roslin-scene` shall run as a separate process that receives the engine buffer only as a descriptor, so that no MIT program links GPL code.
- **M15-R19** The shell shall start a GPU helper at most once per document and shall not start it again after it fails or stops.
- **M15-R20** The shell shall start no GPU helper when `ROSLIN_GPU_OFF` is set or `/tmp/roslin-gpu-off` is a regular file owned by the user.
- **M15-R21** A GPU helper shall run under chroot in the Mesa root, started by `fexecve()` on descriptor 5, with no descriptors above 4 open once it runs.
- **M15-R22** When a GPU helper fails or stops, the shell shall draw the next frame with the twin.
- **M15-R23** The film helper's pixels shall equal the engine's `rgb.rs` pixels byte for byte.
- **M15-R24** The shell shall treat a `/tmp` debug switch only when it is a regular file owned by the current user, and shall write check output with `O_NOFOLLOW` and mode 0600.
- **M15-R25** `tools/box-gl.py` shall stop the build when any marker or substitution in BOX's presenter source is not found the expected number of times.
- **M15-R26** `roslin-scene` shall answer `busy`, and draw nothing, when the live block's frame count is odd.

## 5. Interfaces

### 5.1 Provided

The processor twins provide these C functions.

| Function | Returns |
|---|---|
| `roslin_tower_render(buf, len, live, art, zoom, x, y, w, h, secs, out, stride)` | 0 when it drew the frame or the clip is empty. 1 when the frame is being written. 2 for a null pointer, an empty target, or a block that is not whole or not a tower. 3 when the twin failed or its cache lock is poisoned. |
| `roslin_tiles_take(key, buf, len, at)` | 0 when it took the block. 2 when the block is not whole and valid. |
| `roslin_tiles_draw(key, ext_w, ext_h, vx, vy, pw, ph, secs, water, out, stride, box)` | 0 when it drew. 1 when there was nothing to draw. 2 when there is no block or the arguments are bad. |
| `roslin_tiles_moving(key)` | 1 if the last draw had moving water in view, otherwise 0 |
| `roslin_tiles_water(key, ext_w, ext_h, vx, vy, pw, ph)` | 1 if that view has moving water |
| `roslin_tiles_again(key)` | Nothing. The next draw draws everything in view. |
| `roslin_tiles_info(key, info)` | 0, or 2 when there is no block. `info` receives the tile edge, quality, daylight, overlay flag, sprite count and art number. |
| `roslin_tiles_forget(key)` | Nothing. It frees the state for `key`. |

`roslin_tower_render()` is in `gfx/tower/src/lib.rs`. The tile functions are declared in `gfx/tiles/tiles.h`. The `box` argument of `roslin_tiles_draw()` receives the pixels written as x0, y0, x1, y1, with the far edges exclusive.

`roslin-scene SIZE` reads one line at a time on standard input and writes one line in reply.

| Request | Replies |
|---|---|
| `draw W H LIVE PAGES OUT` | `drawn`, `busy`, `error what?`, `error the frame does not fit the buffer`, `error no scene yet` or `error a page does not fit the buffer` |

The GPU helpers speak the GPU helper library's protocol. Their command lines and draw lines are these.

| Program | Arguments | Draw line | Note in `checked` |
|---|---|---|---|
| `roslin-tower-gl` | `LIVE ART` | `draw ZOOM X Y SECS` | the live block's frame |
| `roslin-scene-gl` | `LIVE PAGES` | `draw` | the scene's frame |
| `roslin-tiles-gl` | `AT` | `draw EXTW EXTH X Y SECS` | the copy's frame |
| `roslin-film-gl` | none | `draw OFFSET N` | the frame number, or `-` before the first |

The shell sends the helpers `page W H [X Y PW]`, `gpu on` or `gpu off WHY`, `density N [fixed]`, `draw ARGS`, `check` and `quit`. The helpers send `ready RENDERER`, `nogpu WHY`, `gpu N W H FOURCC STRIDE OFFSET MODHI MODLO`, `drawn`, `redrawn`, `posted` and `checked NOTE ARGS`. `redrawn` says that the last frame was read back again because the buffers changed.

The FILM block is a run of little-endian 32-bit words.

| Word | Meaning |
|---|---|
| 0 | Magic `0x4D4C4946` ("FILM") |
| 1 | Version, 1 |
| 2 | Sequence count, odd while the engine writes |
| 3 | Frame number |
| 4, 5 | Luma width and height, even, 2 to 8192 |
| 6, 7, 8 | Byte offsets of the Y, Cb and Cr planes from the block's start, each at least 64 |

Cb and Cr are half the luma's width and height. The block's offset is a multiple of 4.

The component also provides:

- `scene-probe`, a ROSAPPS engine for the test application !Scenery. It says `hello SceneProbe 1` and `doc 1 21000 29700 21000 29700`. On `scene3d LIVE PAGES ...` it writes the test scene and answers `scene3d`, or `error the buffer is too small for the scene`. It refuses `page` with an error line and ends on `quit`.
- `scene-fixture FILE`, which writes a 160 MB file with the test scene at 16 MB and frame 2, so that `roslin-scene` can be run alone as `roslin-scene SIZE 3<FILE`.
- `!Tidewind`, an application directory, and `out/<target>/games`, the nine staged games.
- `tools/box-gl.py PART OUT`, which cuts the `tower`, `scene` or `tiles` part of BOX's `rosgd-present.c` into `out/gen/box_<part>_gl.inc`.

### 5.2 Used

| From | What |
|---|---|
| [ROSAPPS](../key/K14-rosapps.md) | The shell, its engine buffer, the page pixels at byte 60, `rosapps_drawn()`, `rosapps_gpu()`, `rosapps_gpu_part()`, `rosapps_send()` and the engine lines `tower`, `tiles`, `scene3d`, `shown` and `film` |
| [The presenter and the displays](../key/K11-presenter-display.md) | `gfx/gpulayer` (`gpl_start()`, `gpl_buffer()`, `gpl_run()`, `gpl_log()`, `gpl_say()`), GBM buffers and the GPU layers |
| [wimpd](../key/K01-wimpd.md) | GPU layers for the page, and `Choices$Write` for Tidewind's hall of fame |
| [The game pane](M07-gamepane.md) | `!GamePane`, its canvas and BOX's game pane library |
| [The Wimp client](../key/K03-libriscos-wimp.md) | The `GamePane_*` SWIs in `libriscos/gamepane.c` |
| [The OS layer](../key/K04-libriscos-os.md) | `ro_host_path()` |
| [The SWI layer](../key/K05-swi-layer.md) | `libriscos/lowmem.c` and `_swix(OS_ReadVarVal, ...)` |
| [BBC BASIC](../key/K15-bbc-basic.md) | `!BASIC`, which runs the staged games |
| [Sound](../key/K16-sound.md) | soundd, which plays Tidewind's tunes and effects from `libriscos/gamepane_sound.c` |
| [roslin-init](../key/K12-init.md) | The Mesa root `/roslin/gl` with its render nodes |
| [Build and test](../key/K20-build-test.md) | The Makefile, `tools/build-image.sh`, `tests/suites.tab` and `rosappstest` |
| BOX | `rosgd-present.c`, the `rosgd` headers, the `tower-surface` crate, Tidewind's sources and the BASIC games |
| Antiquity | The `antiq-scene` crate: `Scene3d`, `Twin`, `TwinAssets` and `draw_hud()` |
| Linux and Mesa | EGL, GLES 3.0, GBM, DMA-BUF, `SCM_RIGHTS`, `chroot()`, `fexecve()`, `posix_spawn()` and shared `mmap()` |

## 6. Configuration and files

### 6.1 Environment, variables and switches

| Name | Effect |
|---|---|
| `ROSLIN_TARGET=gamepane` | Tidewind runs the game |
| `TIDEWIND_ARGS` | Tidewind's arguments, such as `-front`, `-first N`, `-lives N` and `-score N` |
| `GamePane$Dir` | The system variable that names `!GamePane`'s directory |
| `ROSLIN_GPU_OFF` | No GPU helper is started |
| `/tmp/roslin-gpu-off` | The same, when it is the user's own regular file |
| `ROSLIN_GL_ROOT` | The Mesa root, in place of `/roslin/gl` |
| `ROSLIN_RENDER_NODE` | The render node a GPU helper opens, in place of the one it finds |
| `/tmp/roslin-gl-soft[.<App>]` | Holds the path of a Mesa root for software GL. No render node is needed. |
| `/tmp/roslin-gl-check[.<App>]` | Makes one comparison of a GPU frame with the twin |
| `ROSLIN_BOX_PRESENT` | The path of BOX's `rosgd-present.c` for `tools/box-gl.py` |

The `AppConfig` flags `tiles`, `tower`, `scene3d` and `viewport` choose which presenter the shell uses (see [the `AppConfig` file](../key/K14-rosapps.md#54-the-appconfig-file)).

### 6.2 Engine buffer offsets

The shell places each block at a fixed offset in the engine buffer (`apps/rosapp/rosapp.cpp`).

| Constant | Offset | Holds |
|---|---|---|
| `ROSAPPS_PIXELS` | 60 bytes | The page's pixels |
| `TOWER_LIVE` | 16 MB | The tower's live block |
| `TOWER_ART` | 20 MB | The tower's art block |
| `TILES_AT` | 32 MB | The tile map block |
| `TILES_GL` | 64 MB | The shell's copy of the tile map, for the GPU helper |
| `S3_LIVE` | 16 MB | The scene's live block |
| `S3_PAGES` | 28 MB | The scene's first asset page. Page i is 16 MB further on. |

### 6.3 The tile map block

The block is BOX's `ROS_SURF_TILES`. After a 64-byte header come a 128 x 128 map of 16-bit tile numbers, 256 sprite records of 16 bytes, a 128 x 128 overlay of 32-bit colours, 1024 class words, a 2048 x 1024 RGBA sprite sheet, and the atlas. The atlas has its RGBA pixels followed by one material byte a pixel, and begins at byte 8495168.

| Header byte | Field |
|---|---|
| 0 | Magic `0x53454C54` |
| 4 | Version, 4 |
| 8 | Frame count, in the shell's copy |
| 12 | Art number |
| 16, 18 | Map width and height |
| 20, 22 | Tile edge and atlas columns |
| 24, 28 | Tile count and sprite count |
| 32 | Outline, four 16-bit square numbers |
| 40 | Outline colour |
| 44 | Back colour, RGBA |
| 48, 50 | Atlas width and height |
| 52 | Quality |
| 53 | Daylight |
| 55 | Overlay flag |

### 6.4 Installed files

`tools/build-gl-presenters.sh` builds the helpers with zig against a Mesa sysroot, for the glibc of `ARCH`, which is `x86_64` (the default) or `aarch64`, into `out/$ARCH`. When a helper has been built and its application is in the image, `tools/build-image.sh` copies it into the application as `!Tower/Tower-gl`, `!Antiquity/Scene-gl`, `!Metropole/Tiles-gl`, `!Movies/Film-gl` and `!Reel/Film-gl`. The `engines` make target copies `roslin-scene` into `out/<target>/!Antiquity/Scene-<target>`, or `Scene-macos` on the Mac host. Each helper writes a log and a statistics file, `/tmp/NAME.PID.log` and `/tmp/NAME.PID.stat`, inside the Mesa root.

## 7. Errors and limits

### 7.1 Errors

- The shell logs each kind of twin failure once per document, and keeps the last picture when a frame is being written.
- A tile block that `roslin_tiles_take()` refuses is logged once as "the tile map's block could not be taken (N)". The engine is told `shown` all the same.
- `roslin-scene` exits 2 if it has no size argument and 1 if it cannot map the buffer.
- `scene_cpu()` reports "!App's presenter could not be started (PROGRAM)." when it cannot start `roslin-scene`, and treats a presenter that does not answer as an error.
- A GPU helper exits 2 with a usage line when its arguments are wrong. It says `nogpu WHY` and exits 1 when EGL fails. Its draw function draws nothing for a bad draw line or an invalid block, and the helper then says `posted`.
- `tools/box-gl.py` exits with a message, such as "box-gl: the tile map's ... is not where it was (n of m)", when BOX's source does not match.
- `tools/games-stage.py` raises an assertion error for a mend that does not apply. A failure of `basictok.py` stops the stage.

### 7.2 Limits

| Item | Limit |
|---|---|
| Tile map | 128 x 128 squares |
| Sprites | 256 |
| Classes | 1024 |
| Sprite sheet | 2048 x 1024 pixels |
| Atlas | 1024 x 4096 pixels |
| Tile edge | At least 4 pixels. Levels halve down to 4 pixels. |
| GPU tile levels | 8 |
| Tile drawing threads | 8 |
| Full redraw strip | 16 rows |
| `roslin-tiles-gl` map size | 32767 pixels on each side |
| Scene asset pages | 8, of 16 MB each |
| `scene-fixture` file | 160 MB |
| Film plane | 8192 x 8192 pixels, even sizes |
| Film header | at least 64 bytes |
| Film read tries | 8, with 250 µs sleeps |
| GPU check | 3000 ms. The tower and scene checks ask again at most 20 times. |
| Helper stop | 50 waits of 10 ms, then `SIGKILL` |
| Render nodes probed | `renderD128` to `renderD135` |
| `TIDEWIND_ARGS` | 512 bytes and 30 words |
| Staged sprite area | rounded up to 4096 bytes |

## 8. Verification

The suites are named in `tests/suites.tab` and run by `rosappstest`, as [build and test](../key/K20-build-test.md#14-verification) describes.

| Suite | What it checks |
|---|---|
| `ports-tidewind` | Plays Tidewind from the filer, reads the canvas `/tmp/gamepane-<pid>`, holds Right and measures the hero's movement, times the frames at 60 a second, compares a paused frame with the game pane's processor renderer to 1/255, checks the hall of fame in Choices, and leaves and quits with Escape |
| `ports-games` | Probes the keyboard and mouse, then double-clicks each BASIC game with checks for that game |
| `rosapps-metropole` | Every quality in !Metropole's View menu at 400% |
| `rosapps-metropole-gl` | The tile GPU drawing on software GL against the twin: Classic exactly, the other qualities within 64/255 with no more than 0.02% of pixels off by more than 2 |
| `rosapps-movies-gl` | The film GPU frame equals the engine's byte for byte, and a 60 frames-a-second film reaches the stand-in presenter's panel at least 57 times a second |
| `rosapps-scenery` | !Scenery, built from the shell, `scene-probe` and `roslin-scene`, shows at least 8 colours with the commonest under 60%, and ends on Message_Quit |
| `rosapps-apps3` | Starts six ROSAPPS applications, among them !Metropole, !Tower and !Antiquity |
| `gplfilestest` | The helpers' log and statistics files |
| `gpldensitytest` | How many pixels a helper draws to one of the page's on a dense panel |

`tests/tilesglsoft.c` runs `gfx/tiles-gl/tiles_gl.h` on Mesa's software GL with surfaceless EGL. `tests/filmglsoft.c` builds the film helper with `-DGPL_SOFT`, which uses a stand-in presenter. To run `roslin-scene` by hand, make a file with `scene-fixture` and give it `draw W H LIVE PAGES OUT` on standard input.

## 9. Known limitations

- The GPU helpers need the Mesa root and a render node. A machine without them, and the Mac host, draw with the twins.
- The GPU code depends on the exact text and section markers of BOX's `rosgd-present.c`. A change there stops the build until `tools/box-gl.py` is updated.
- The tower check compares only the tower's area. Past the tower's edge the GPU draws the back colour and the twin draws nothing.
- The smoothed and shaded tile qualities match the twin within a tolerance, because floating point differs between the processor and the GPU. Only Classic matches exactly.
- The scene's processor presenter is synchronous. The shell waits while it reads `roslin-scene`'s reply.
- The tile twin does not cap its levels at 8 as `tiles_gl.h` does. Because the atlas is at most 1024 pixels wide, the two differ only for a tile edge of 1024 pixels, which makes 9 levels in the twin.
- `roslin-scene` reads the frame count only once, so it can draw a frame that the engine begins to write during the read.
- The gate measures the film helper's pacing against the software stand-in presenter, not against a real GPU.
- A BASIC game whose BOX source changes the mended text fails to stage until its mend is updated.
- The tile state for a document stays in memory until `roslin_tiles_forget()` is called. The shell calls it when the document closes.

## 10. Related documents

- [High-level design](../01-high-level-design.md), especially [the kinds of program](../01-high-level-design.md#12-the-kinds-of-program)
- [Glossary](../glossary.md)
- [ROSAPPS: the application shell and engines](../key/K14-rosapps.md), especially [towers, tile maps and scenes](../key/K14-rosapps.md#815-towers-tile-maps-and-scenes) and [films](../key/K14-rosapps.md#816-films)
- [The presenter and the displays](../key/K11-presenter-display.md), especially [the GPU helper library](../key/K11-presenter-display.md#510-the-gpu-helper-library)
- [The game pane](M07-gamepane.md)
- [wimpd, the window server](../key/K01-wimpd.md)
- [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md)
- [The SWI layer and the 32-bit-clean process](../key/K05-swi-layer.md)
- [BBC BASIC](../key/K15-bbc-basic.md)
- [Sound](../key/K16-sound.md), especially [the game pane's chips](../key/K16-sound.md#510-the-game-panes-chips)
- [roslin-init and the machine](../key/K12-init.md)
- [Build, packaging and test system](../key/K20-build-test.md)
- [Graphics: the look, themes, sprites, fonts and vector icons](../key/K10-gfx-look.md)
- [Declaritive: declared windows](../key/K13-declaritive.md)
- [Music](M12-music.md)
