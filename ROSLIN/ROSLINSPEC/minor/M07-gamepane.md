# M07 The game pane

The game pane is a fixed 640 x 360 picture for games, in which each pixel is a colour number. It has a palette for each scan line, four scrolling tile layers, sprites, 8 x 8 text, a choice of twelve backdrop scenes and two emulated sound chips. ROSLIN provides it in three parts. The first is the `!GamePane` application, which runs programs in its pane. `!Galaxigans`, [BOX](../glossary.md#b)'s game, is a second application over the same engines. The second part is a child engine that runs the programs. The third is a program-side interface in libriscos, offered as typed C calls and as BOX's `GamePane_*` [SWIs](../glossary.md#s). See [game pane](../glossary.md#g).

## 1. Purpose

This document specifies how ROSLIN shows the game pane, how a program draws into it, how input reaches the program, and how the program's sound reaches the speakers. It covers these sources:

- `apps/gamepane/`, the application, its two engines, the shared layouts and the renderers.
- `libriscos/riscos_gamepane.h`, the public typed interface.
- `libriscos/gamepane.c`, the typed calls and the SWI handlers.
- `libriscos/gamepane_sound.c`, `libriscos/gamepane_sound.h` and `libriscos/gamepane_sound_names.h`, the sound chips that run inside a program.

The language bindings over the interface (Lua, Python 3, Tcl, Lisp, Scheme, Smalltalk, BCPL, Modula-2 and Dylan) belong to the [language runtimes](M08-languages.md). The reader is assumed to know Linux and C. RISC OS terms are explained where they first appear, or linked to the [glossary](../glossary.md).

The following terms are used throughout.

| Term | Meaning |
|---|---|
| Block | The pane's whole state in memory, `struct gpb` in `apps/gamepane/gpblock.h`. Its layout is byte-for-byte that of BOX's `ros_gamepane`. Its magic is `0x4E415047` ("GPAN"). This is a different use of the word from a RISC OS [block](../glossary.md#b). |
| Canvas | The shared-memory file that `!GamePane` gives to a program it runs, `struct gp_canvas` in `apps/gamepane/gpcanvas.h`. It holds a language's own screen, the block, a key ring, the pointer and a pause flag. Its magic is `0x32435047` ("GPC2"). |
| Copper | The palette for each scan line: one row of 16 colours for each of the 360 lines, used for colours 0 to 15. |
| Scheme | One of 32 sprite palettes of 16 colours. |
| Atlas | A 512 x 512 sheet that holds the sprite frames, one byte a pixel, each pixel a colour from 0 to 15. |
| Scene | One of BOX's twelve backdrops, numbered 0 to 11, drawn by evaluating BOX's cosmos shader for each pixel. |
| Engine | `Engine-<cpu>`, the Galaxigans game built as a [ROSAPPS engine](../glossary.md#e). |
| Child engine | `Child-<cpu>`, built from `apps/gamepane/gpchild.c`, the engine that runs a user's program in the pane. |
| GPU pair | `Engine-<cpu>-gl` and `Child-<cpu>-gl`, the same two engines drawing with GLES inside the [Mesa root](../glossary.md#m). |
| Build stamp | Sixteen hexadecimal digits of the SHA-256 of the shared sources, made by `tools/gp-stamp.sh`. A GPU program carries the string `ROSLIN-GP-GL <stamp>`. |
| Run target | Where a program runs, chosen by `$ROSLIN_TARGET`: `gamepane` for `!GamePane` or `graphtask` for [GraphTask](M06-graphtask.md). |
| Escape stream | A text form of the calls, `ESC _ GP<Name> args ESC \`, for languages that cannot call SWIs. |
| Galaxigans | BOX's space shooter, compiled unchanged into the engine. |
| Tidewind | Another BOX game, which runs in the pane as a program and is used by the tests. |
| `&` numbers | RISC OS writes hexadecimal numbers with a leading `&`, so &E1F is 0xE1F. File types, SWI numbers and error numbers are given this way. See [file type](../glossary.md#f). |
| R0 to R7 | The registers through which a SWI takes its arguments and returns its results. See [the SWI layer](../key/K05-swi-layer.md). |
| INKEY number | A negative number that BBC BASIC's `INKEY` uses to ask whether one key is held. Each key has an internal key number, and its INKEY number is minus that number minus 1. |
| VDU codes | RISC OS's text and graphics output stream. See [VDU](../glossary.md#v). MODE 28 is a 640 x 480 screen mode of 256 colours. |
| ABC | A plain-text music notation in which each note is a letter. |
| Inspector | The status strip of a ROSAPPS window, set by the engine's `inspect` lines. |

## 2. Context

`!GamePane` is a [ROSAPPS](../key/K14-rosapps.md) application. Its `!RunImage` is the shared [shell](../glossary.md#s), `apps/rosapp`, which owns the window. The shell starts an engine process and talks to it in text lines on descriptor 3. The engine draws its [page](../glossary.md#p) into a buffer that the shell maps on descriptor 4, as [HLD-R17](../01-high-level-design.md#3-design-requirements) requires.

A program that the user drops on `!GamePane` runs as a child process of the child engine. It draws into the canvas through libriscos. Its sound chips run in its own process and stream to [soundd](../key/K16-sound.md) through an [ASND ring](../glossary.md#a), so that only soundd opens the sound device, as [HLD-R18](../01-high-level-design.md#3-design-requirements) requires.

```mermaid
flowchart LR
    filer["Filer"] -->|"runs, drops files"| shell["Shell (rosapp)"]
    shell <-->|"lines on fd 3, page on fd 4"| eng["Engine-cpu (Galaxigans)"]
    shell <-->|"lines on fd 3, page on fd 4"| child["Child-cpu (gpchild)"]
    eng -->|"exec on open"| child
    child -->|"exec on new"| eng
    child -->|"posix_spawn"| prog["User's program"]
    prog <-->|"canvas /tmp/gamepane-pid"| child
    prog -->|"ASND ring"| soundd["soundd"]
    eng -->|"ASND ring in the page buffer"| soundd
    prog -->|"links"| lib["libriscos gamepane.c"]
    shell -->|"page and GPU layer"| wimpd["wimpd and presenter"]
```

The engine and the child engine are the same process at different times. Each changes into the other by `exec`, so the shell sees one engine whose pid does not change.

The pane relates to the rest of ROSLIN as follows:

- The [shell](../key/K14-rosapps.md) shows the page, passes keys and pointer events, and reports when the window is hidden or shown.
- [wimpd](../key/K01-wimpd.md) and [the presenter](../key/K11-presenter-display.md) show the GPU engine's buffers as a GPU layer when the GPU pair is used.
- [roslin-init](../key/K12-init.md) prepares the Mesa root at `/roslin/gl`, with `/dev`, `/proc`, `/sys` and `/tmp` bound into it.
- The [SWI layer](../key/K05-swi-layer.md) dispatches `GamePane_*` SWIs to the handlers in `libriscos/gamepane.c`.
- [GraphTask](M06-graphtask.md) is the other run target. Under it the same calls become VDU codes.
- The [language runtimes](M08-languages.md) supply the runners that the child engine starts for a source file.
- The [development tools](M09-dev-tools.md) build bundles of type &E1F that run in the pane.

## 3. Behaviour

### 3.1 Starting !GamePane bare

When the user runs `!GamePane` without a file, it waits for a program. Galaxigans is played by `!Galaxigans`, an application of its own with the same engines and children. The engine notes the application it was started from in `ROSLIN_GP_APP` (`apps/gamepane/gpapp.h`) before the GPU hop. In `!GamePane` it waits, after its first lines, for the shell's `open` or `new`: `open` runs the child with the program; `new` runs the child with none, which shows a card that says how to give it one, and the inspector says `Waiting`. The steps below are those of `!Galaxigans`, and of `!GamePane` up to the wait.

1. The [Filer](../glossary.md#f) runs `!Run`, an Obey script of commands. It sets the variable `GamePane$Dir` to the application's directory, loads the icons in `!Sprites`, asks for at least 4000 KB of memory with `WimpSlot -min 4000K`, and runs `!RunImage`.
2. The shell reads `AppConfig`. Its `start new` line makes the shell start `Engine-<cpu>` with a new document.
3. Galaxigans calls `window_open()` for a 1280 x 720 window. On Linux, `apps/gamepane/window.c` first tries the GPU hop (section 3.2).
4. On the processor, `window.c` maps descriptor 4, loads the stub GL table from `apps/gamepane/cpu.c`, and says `hello GamePane 1 (ROSLIN's processor)`, then `doc`, `title` and `inspect Playing| | | `.
5. When the shell says `page W H K OFF`, the engine makes its screen the size of the page.
6. For each frame, BOX's renderer draws the index plane, the sprites, the text and the scene into framebuffer 0. `cpu.c` gives framebuffer 0 to the processor screen `cpu_screen`. `window_swap()` copies the screen into the page, says `damage 0 0 W H`, and waits for `shown` before it draws into the page again.
7. Between frames, the engine reads shell lines for up to 16 ms.
8. While the shell reports the window as `hidden`, the game waits in `window_poll()`, reading shell lines 500 ms at a time, until `visible` or `quit` arrives.

The processor implementations in `cpu.c` and `apps/gamepane/cosmos.cpp` follow BOX's shaders pixel for pixel. `cosmos.cpp` evaluates the cosmos shader for each pixel. Its code is generated by `tools/glsl2cpp.py` from BOX's GLSL source, and `apps/gamepane/glsl.h` supplies the GLSL types and functions in C++ with 32-bit floats.

Keys arrive as `key CODE` lines. `window.c` maps the RISC OS codes 27 (Escape), 32 (Space), 13 (Return), `p`, `P` and the arrows &18C to &18F to Linux evdev key numbers. The engine says `keys`, and a key counts as held while the shell's `held` lines say it is; a press also counts once more, until `window_key` has read it, so a tap between two frames is seen (`apps/gamepane/gpkeys.h`). Only until the first `held` line does a key count as held for 160 ms after each press. Escape ends the game, and the engine exits cleanly with no error box.

Galaxigans' sound comes from BOX's `sound.c`, built with `SOUND_ON_PUMP`. It calls the audio bus in `apps/gamepane/pump.c`. When the page buffer is large enough, `pump.c` starts a thread. The thread writes an ASND ring header 64 MiB into the buffer and says `audio 67108864`, so that the shell hands the ring to soundd. It then writes 16-bit stereo frames at 48 kHz in chunks of 480 frames, and keeps at most 4800 frames (100 ms) ahead of soundd's read position.

### 3.2 The GPU hop

On Linux, the processor engine hands itself to the GPU engine when the machine can run it.

```mermaid
stateDiagram-v2
    [*] --> CPU : Engine-cpu starts
    CPU --> Check : ROSLIN_GP_CPU unset
    Check --> CPU : no -gl file, no root, no render node, wrong stamp or exec fails
    Check --> GPU : chroot to Mesa root, fexecve Engine-cpu-gl
    GPU --> CPU : EGL fails, so fexecve the kept CPU engine
    GPU --> Child : open
    CPU --> Child : open
    Child --> CPU : new or sample
    Child --> [*] : quit
    CPU --> [*] : quit or Escape
    GPU --> [*] : quit or Escape
```

1. If `$ROSLIN_GP_CPU` is set, the engine stays on the processor.
2. `gpu_hop()` in `window.c` looks for the program `/proc/self/exe` with `-gl` appended, the Mesa root (`$ROSLIN_GL_ROOT`, or `/roslin/gl`) with a `usr/lib` directory, and one of the render nodes `dev/dri/renderD128` to `renderD135` inside the root.
3. `same_build()` maps the GPU program and looks for `ROSLIN-GP-GL <stamp>` with the engine's own stamp. If the stamp differs, the engine prints `gamepane: ... is not of this build ...: the processor draws` and stays on the processor.
4. The engine opens the GPU program, itself, `Child-<cpu>`, `Child-<cpu>-gl` when it is executable and has the same stamp, and `/`. It names its own descriptor in `$ROSLIN_GP_CPU_FD`. It names `Child-<cpu>-gl` (or else `Child-<cpu>`) in `$ROSLIN_GP_CHILD_FD`, `Child-<cpu>` in `$ROSLIN_GP_CHILD_CPU_FD` and `/` in `$ROSLIN_GP_ROOT_FD`.
5. It enters the root with `rl_own_chroot()` (`proto/own_chroot.h`), which is `chroot()`, in a user namespace of its own when the engine does not run as root. It then calls `chdir("/")` and `fexecve()` on the GPU program. If any of these fails, it unsets `$ROSLIN_GP_CPU_FD` and carries on drawing by the processor. If it entered the root, the engine stays inside the Mesa root, and a later `open` runs the child kept in `$ROSLIN_GP_CHILD_CPU_FD`.
6. The GPU engine brings up EGL in `egl_up()` in `apps/gamepane/window_gl.c`. It uses `$ROSLIN_RENDER_NODE`, or else the render node of the DRM card (cards 0 to 7) that has a connected eDP, HDMI, DisplayPort or LVDS connector, or else `renderD128`. It needs GBM, EGL's surfaceless context and DMA-BUF import extensions, a GLES 3 context, and the functions `eglCreateImageKHR` and `glEGLImageTargetTexture2DOES`. It sets `MESA_SHADER_CACHE_DIR` to `/tmp/roslin-mesa-cache` when it is unset. It refuses the software renderers llvmpipe and softpipe.
7. If EGL cannot be brought up, `to_the_processor()` sets `$ROSLIN_GP_CPU=1` and runs the kept processor engine with `fexecve()`. This happens before the engine has said anything to the shell.

### 3.3 The GPU engine's frames

The GPU engine draws into buffers that the presenter shows directly, as a [GPU layer](../key/K11-presenter-display.md).

1. On `page W H K OFF`, with W and H at most 8192, `buffers_make()` makes three buffers of format ABGR8888 (`0x34324241`). They have the page's size, or more on a panel denser than the desktop: the engine says `dense GamePane` at its start, and the library answers `density N`, the panel's pixels to one of the desktop's in thousandths. The engine lowers the density when its frames take too long, as the GPU layer describes. On a Raspberry Pi the buffers come from the heap of memory in one piece, which the display can show. Elsewhere they are GBM buffers. For those it tries a non-linear layout first and a linear one if the buffer has several planes or `$ROSLIN_GP_LINEAR` is set. All three buffers must share stride, offset and modifier. Each gets an EGL image, a texture and a framebuffer. If any step fails, the engine logs the failure and frees the buffers. A later `page` line of the same size does not make new buffers. Instead the engine drops the layer and asks for it again.
2. The engine says `gpu 3 W H 0x34324241 STRIDE OFFSET MODHI MODLO` and passes the three DMA-BUF descriptors with `SCM_RIGHTS`.
3. The shell answers `gpu on` with two descriptors: the layer's 4096-byte block, whose magic is "GLPU", and a wake descriptor. The engine accepts the block only if its magic matches. Or the shell answers `gpu off WHY`, and the engine reads each frame back into the page, says `damage` and waits for `shown`, as the processor engine does. It reads with `glReadPixels()`, or on a Raspberry Pi by copying from the heap, which is quicker (`gfx/gpulayer/gpl_quick.h`). When both answers come, the last one counts.
4. A call to bind framebuffer 0 binds the current buffer instead.
5. At each swap the engine calls `glFinish()`. With the layer on, it advances its frame number (masked to `0x0FFFFFFF`, never 0), writes `posted` as `(frame << 4) | buffer`, wakes the futex and writes `f` to the wake descriptor.
6. It waits up to 100 ms for `shown` to reach the frame. If no frame is shown in that time, the engine marks itself stalled, logs it, reads each frame back into the page as well, and waits only 16 ms.
7. The next buffer drawn is one that is neither posted nor shown.
8. Once a second the engine writes its frame, shown and read-back rates to `/tmp/roslin-gamepane.stat`.

### 3.4 Running a program in the pane

When the user opens or drops a file on `!GamePane`, the shell sends `open PATH`. The engine becomes the child engine, which runs the file.

```mermaid
sequenceDiagram
    participant S as Shell
    participant C as Child engine
    participant P as Program
    S->>C: open PATH
    C->>C: make canvas /tmp/gamepane-pid
    C->>P: posix_spawn with ROSLIN_TARGET and ROSLIN_GAMEPANE
    P->>P: attach: map canvas, check GPC2
    loop each frame
        P->>P: begin, draw calls, present
        C->>C: seq changed: render block, scale into page
        C->>S: damage 0 0 W H
        S->>C: shown
        P->>P: wait to the next 1/60 s
    end
    S->>C: key, pointer, press, release
    C->>P: key ring, pointer in canvas
    P-->>C: end of output
    C->>S: inspect Finished
```

1. `window.c` replaces itself with `Child-<cpu>`, from the same directory, with the arguments `-page W H 4 OFF PATH`. Any `|` and what follows it are cut from the path, and the path is kept to 1023 bytes. When `$ROSLIN_GP_CHILD_CPU_FD` is set, it runs that kept descriptor with `fexecve()` instead, because the engine may be inside the Mesa root. The GPU engine instead drops its layer, says `gpu 0` and runs `$ROSLIN_GP_CHILD_FD` with `fexecve()`.
2. The child engine maps descriptor 4. The GPU child first tries its GPU main loop. A child inside the Mesa root returns to the real root with `fchdir()` on the kept root descriptor and `chroot(".")`, because the program and its language live there.
3. `make_canvas()` creates the canvas file (section 6.2). The processor child says `hello GamePane 1 (a program of its own)`, `doc 1 18079 13559 18079 13559`, `title GamePane`, `focus` and `keys`. The `focus` and `keys` lines ask the shell to send `focus` and `held` lines. The GPU child says `hello GamePane 1 (ROSLIN's GPU)`, its `doc` line and `inspect Playing| | | ` when its window opens, then `title GamePane` and `keys`.
4. `open_path()` sets the title to the file's leaf name without its `,xxx` type suffix. It ends any program already running with `SIGTERM` and then `finish_child()`.
5. An executable file of no type, or of type &E1F, &FE6 or &FF8, runs directly. Any other file runs under the runner for its file type, found by `runner_of()` in `apps/langs/runner.h` beside the engine. Otherwise the child says `error NAME is not a program GamePane can run.`.
6. The child clears the canvas: the language screen is cleared and set to 320 x 240, the key ring is emptied, and `block_on` and `closed` are cleared. The escape-stream parser is reset.
7. It sets `ROSLIN_TARGET=gamepane` and `ROSLIN_GAMEPANE` to the canvas path, and starts the program with `posix_spawn()`. The program's standard input is a pipe, and its standard output and standard error share another pipe. Descriptors 3 and 4 are closed in the program. The engine's end of the input pipe is non-blocking.
8. The inspector shows `Running`.

The child engine then loops:

1. It polls descriptor 3 and the program's output, for 33 ms at a time, or 500 ms while the window is hidden. While hidden it does not read the program's output.
2. Program output passes through the escape-stream parser (section 3.8). The calls in it are applied to the canvas. The remaining text, with control characters and any `|` removed, is kept as the last line, at most 199 characters. When a line ends, it is shown as `inspect Running| | |LINE`.
3. At most every 30 ms, if the canvas's `seq` has changed, the child draws. With `block_on` set, it copies the block under its seqlock and renders it with `gpb_render()` and the scenes. While the program's output is still open, the child does not draw a block whose seqlock is odd or whose copy is torn. Without `block_on`, it maps the language screen's pixels through the canvas palette.
4. It scales the picture into the page by nearest pixel, keeping the aspect ratio, centred, with black borders. It says `damage 0 0 W H` and waits for `shown`.

The GPU child runs a different loop. Until the program sets `block_on`, it draws by the processor as above, into the page. Once the program has a block, it makes its GBM buffers and asks for the GPU layer (section 3.3). It then draws each new even frame of the block with `gpb_gl_draw()` and `gpb_gl_show()`, and posts it with `window_swap()`. It polls the program's output for 4 ms at a time while drawing on the GPU and 16 ms otherwise. While the window is hidden it sleeps 50 ms at a time and does not read the output.

When the program's output ends:

- If the program closed its pane with `GamePane_Close`, the child unlinks the canvas and ends, so the window closes quietly.
- Otherwise `finish_child()` closes the pipes and waits for the program, polling every 10 ms. After 1 s it sends `SIGTERM`, and after 2 s `SIGKILL`. The last picture stays shown and the inspector shows `Finished`.

On `new` or `sample`, the child ends the program. In `!GamePane` it then shows the waiting card. Elsewhere (`!Galaxigans`) it unlinks the canvas and replaces itself with `Engine-<cpu>` from the same directory, using `execve()`, so the pane plays Galaxigans again. The GPU child also runs the processor engine, which may then hop to the GPU again. On `quit`, it ends the program, unlinks the canvas and exits.

### 3.5 Input

The child engine passes the shell's input to the program through the canvas.

| Shell line | Effect |
|---|---|
| `pointer X Y`, `press X Y M`, `dclick X Y M`, `drag X Y M` | The page pixel is mapped to a pane pixel with the same fit as the drawing. `mouse_x` and `mouse_y` are -1 off the picture. `mouse_b` is 1 if bit 3 of M (Adjust) is set, else 4 (Select). |
| `release X Y M` | The pointer is mapped as above, and `mouse_b` becomes 0. |
| `key CODE` | A code above 0 goes into `keys[key_w % 64]` and `key_w` is incremented. Codes 1 to 255 are also written to the program's standard input. When that pipe is full, the key is dropped. |
| `held h0 h1 h2 h3` | The four hexadecimal words become `keys_held`, a bitmap of RISC OS internal key numbers, and `held_known` is set. |
| `focus 0\|1` | The canvas's `focus` becomes 1 when the window has the caret and 2 when it has not. |

In the program, `gamepane_input()` drains the key ring (or, under GraphTask, standard input without blocking). It folds A to Z to lower case, notes when each code was last seen, and queues up to 64 codes. In `!GamePane` it returns the pointer and buttons from the canvas, with the buttons masked to 3 bits. A pointer at pane pixel (0, 0) with no button held reads as off the pane, -1, -1. Under GraphTask the pointer is always -1, -1 and the buttons are 0.

For an INKEY number from -1 to -128, `held` comes from bit `-inkey - 1` of `keys_held` when the program runs in `!GamePane` and `held_known` is set. Under GraphTask it comes from the same bit of the engine's `struct gt_keys` (`apps/gamepane/gpcanvas.h`) once its `known` is set: GraphTask's engine says `keys`, makes the file `/tmp/graphtask-keys-<pid>` (as the canvas is made, mode 0600), names it in `$ROSLIN_GRAPHTASK_KEYS` for the programs it runs, writes each `held` line into it and removes it when it ends; `gamepane_attach()` maps it read-only and checks its magic. Otherwise `gpd_inkey_code()` in `apps/gamepane/gpdraw.h` maps the INKEY number to a key code, and the key counts as held if it was typed in the last 250 ms. The map covers the arrows (-26, -122, -42, -58), Space (-99), Return (-74), Escape (-113) and the 26 letters at their BBC internal numbers. With an INKEY number of 1, `key` is the next queued key, or 0. Its `focus` is always 1. `gamepane_focus()` gives the window's own answer, from the canvas or from `struct gt_keys`: 1, 0, or -1 when it is not known. [Game controllers](M34-game-controllers.md) use it.

### 3.6 A program's frame

A program draws each frame in four steps.

1. `gamepane_attach()` reads `$ROSLIN_TARGET`. For `gamepane`, it opens `$ROSLIN_GAMEPANE` for reading and writing, rejects it if it is smaller than `struct gp_canvas`, maps it shared and checks the magic. `gpd_attach()` then resets the block: 640 x 360, the default palette in the global palette and every copper row, no scene, the 8 x 8 font from `vdu_hard_font`, and `block_on` set. It also sets the canvas's `w` and `h` to 640 x 360 and its `pal` to the default palette. For `graphtask`, `gamepane_attach()` sends the MODE 28 codes (section 3.9) instead. It advances `art_frame` to `(old & 0xFFF00000) + 0x100000` and presents an empty frame.
2. `gamepane_begin()` makes the block's seqlock odd and empties the sprite and glyph lists.
3. The drawing calls write the index plane, the palettes, the sprite and glyph lists and the tile maps.
4. `gamepane_present()` makes the seqlock even and increments the canvas's `seq`.

`gamepane_wait()` then paces the program to 60 frames a second:

1. Under GraphTask it flushes standard output.
2. While the canvas's `paused` word is set, it sleeps on that word as a futex, 1 s at a time. Each second it checks that the engine's process still exists. If the engine has gone, it prints `The game pane has gone` on standard error and exits with status 1.
3. It sleeps until the next deadline, 16,666,667 ns after the last. If the program is more than 6 frames behind, the deadline is reset to the present.

When the window is closed but the application is not quit (`close_hides 1`), the shell says `hidden`. The child engine sets `paused`, so the program stops in its wait and uses no processor time. On `visible` the engine clears `paused` and wakes all waiters, and the program carries on from the same frame.

### 3.7 Rendering the block

`gpb_render()` in `apps/gamepane/gpblock.h` is the reference renderer. It draws, in order:

1. Black over the whole pane.
2. The scene, if the scene number is below 12 and a scene function is given. Seconds that are not a number, or are huge, are taken as 0.
3. The index plane. Colours 0 to 15 use the copper row of their line. With the `GPB_CANVAS_OVER` flag, colour 0 is a hole through which the scene shows.
4. The tile layers, from layer 3 down to layer 0. A layer is drawn only when it is on and its map size lies within 128 x 64 cells. The first non-zero texel wins, and colours 0 to 15 again use the copper row of their line. Scrolling wraps at the map size in pixels. A map cell holds the tile number plus 1.
5. The sprites, in list order. Alpha below 1 blends, and 1 or more is opaque.
6. The glyphs, each in its own colour, at a scale of up to 16.

A pixel is covered by a shape when its centre lies inside it, as in GL. `apps/gamepane/gpblock_gl.h` is the GPU twin over BOX's GL table, with BOX's presenter shaders, in GLSL 300 es or 410. Its output agrees with `gpb_render()` to within 1/255 in each channel, as `gpb_compare()` measures. `apps/gamepane/gpcosmos.cpp` supplies `gpb_cosmos()`, the scenes for `gpb_render()`.

### 3.8 The escape stream

A language without SWIs sends the calls as text on its standard output. Each call is `ESC _ GP<Name>`, then numbers separated by spaces, then `ESC \`. The numbers are read with `strtol()` in base 0, so C's hexadecimal form, such as `0xFF`, is accepted.

| Name | Arguments |
|---|---|
| `Attach` | none |
| `Begin` | none |
| `Present` | none |
| `Clear` | colour |
| `Plot` | x y colour |
| `Rect` | x y w h colour |
| `Line` | x0 y0 x1 y1 colour |
| `Colour` | i bbggrr, then optionally line and last |
| `Text` | x y bbggrr scale string |

A call is kept in a buffer of 2048 bytes, so anything after its first 2047 bytes is lost. An ESC that is not followed by `_` is dropped, and the character after it passes through as text. A sequence `ESC _ ... ESC \` whose name does not start with `GP`, or names no known call, is consumed and has no effect. `gpd_stream_take()` and `gpd_call()` in `gpdraw.h` apply the calls to the canvas. `gpv_call()` in `apps/gamepane/gpvdu.h` turns them into VDU codes, and [GraphTask](M06-graphtask.md) uses it for the streams of Scheme and Smalltalk. The child engine applies the parser to every program's output.

### 3.9 The GraphTask target

With `ROSLIN_TARGET=graphtask`, the calls write VDU codes on standard output instead of drawing into a canvas. `gpv_attach()` sends `VDU 22,28`, which selects MODE 28. The pane occupies screen rows 60 to 419.

- A rectangle is clipped to 640 x 360. Its colour is set with `VDU 19` when that palette entry has changed, then `VDU 18,0,c` and `VDU 23,17,2,tint`. It is drawn with `PLOT 4` then `PLOT 101` at RISC OS graphics coordinates `(x * 2, (419 - y) * 2)`.
- A point is `PLOT 69`, and a line is `PLOT 4` then `PLOT 5`.
- Text uses the nearest palette colour. Above scale 1 it sets the character size with `VDU 23,17,7,6`, then draws with `VDU 5`, and restores the size afterwards.
- A colour call takes effect only for a negative line number. Per-line colours are ignored.
- The sprite, sprite-file and tile SWIs fail with error &C0285. A scene call is ignored.

### 3.10 Sound in a program

A program's two sound chips run in its own process. One plays ABC tunes, and the other plays the five effects, so that an effect never interrupts the tune.

```mermaid
stateDiagram-v2
    [*] --> Dozing : first tune, music or effect
    Dozing --> Streaming : a call, or sound held at closing, and soundd reached
    Streaming --> Fading : the pane's window closed
    Fading --> Dozing : faded fully down, ring detached
    Streaming --> Dozing : 100 silent chunks, ring detached
    Streaming --> Ending : gamepane_close or exit
    Ending --> [*] : faded down, ring detached
```

1. `gamepane_tune()` accepts ABC text of up to 65,536 printable characters, newlines and tabs. Text already given returns its earlier number, matched by a 64-bit FNV-1a hash and the length. A 65th tune returns -2.
2. On first use, `gamepane_sound.c` allocates the chips, starts them and registers its end, `gps_end()`, with `atexit()`.
3. It makes a ring with `memfd_create()` named `roslin-gamepane-ring`, of 64 + 16384 x 4 bytes. The header gives 48,000 frames a second and 16,384 frames, and the write position starts 1440 frames (30 ms) ahead of the read position. The magic `0x444E5341` is written last. Each sound call then wakes the pump thread.
4. When woken with something to play, the pump thread empties the ring, writes 30 ms of silence and calls `sound_stream()`. If soundd cannot be reached, it prints `gamepane: soundd cannot be reached: the pane's sound is not heard` once and sleeps for 1 s. It tries again at the next sound call.
5. The thread keeps the ring at most 1440 frames ahead of soundd. It writes chunks of 480 frames, and fades the sound up and down over 480 frames. Once fully faded down, the chips are not run, so a tune resumes where it stopped.
6. After 100 silent chunks (1 s) with no new call, or when the pane's window is closed and the sound has faded, the thread waits up to 80 ms for the ring to drain and calls `sound_unstream()`. It then dozes 100 ms at a time until a call wakes it. If sound was playing when the window closed, streaming resumes when the window opens.
7. `gamepane_close()` and the end of the program fade the sound out, join the thread and stop the music. `gamepane_close()` also sets the canvas's `closed` word, so the window closes when the program ends.

### 3.11 Loading sprite files

`GamePane_LoadSprites` turns a RISC OS sprite file into atlas frames.

1. `OS_File 17` must report an object of type 1 (a file) of at least 12 bytes. The file is read through `OS_Find &4F` and `OS_GBPB 3`, exactly the length found.
2. Each sprite has a 44-byte header. Its mode word gives the bits per pixel, from the table of old modes below 64 or from bits 27 to 31 of a new-format mode word. Only 4 and 8 bits per pixel are accepted.
3. Every field is bounded: a width of at most 4095 words, a height of at most 65,535 rows, first and last bits of at most 31, and offsets of at least 44. Every sum of offsets is checked in 64 bits against the file's length.
4. Colours come from the sprite's palette if it has one, or else from the Wimp's 16 colours (4 bits per pixel) or the 256-colour default. A pixel value past the end of a short palette also takes the default colour. All the sprites in the file together may use at most 15 distinct colours, which are numbered 1 to 15. Where the mask is 0 the pixel is 0, which is transparent.
5. Each sprite becomes a frame in the scheme given in R2 (R2 AND 31), and the scheme's colours 1 to 15 are then set. R0 returns the first frame and R1 the count. If the atlas fills, the call fails with &C0287.

## 4. Requirements

- **M07-R01** `!GamePane` started without a file shall wait for a program, showing that it waits and saying `Waiting` in its inspector; `!Galaxigans` started shall run `Engine-<cpu>` and play Galaxigans.
- **M07-R02** The processor engine shall draw the index plane, sprites, text and scenes to match BOX's shaders pixel for pixel.
- **M07-R03** The processor engine shall run the GPU engine only when the Mesa root, a render node and a GPU engine carrying the same build stamp all exist.
- **M07-R04** The GPU engine shall return to the processor engine, before it says anything to the shell, when EGL, GBM, the required extensions or a hardware GLES 3 context are missing.
- **M07-R05** The GPU engine shall read its frames back into the page when the shell refuses the GPU layer or no frame has been shown for 100 ms.
- **M07-R06** An `open` line shall make the engine run the opened file in the pane through the child engine.
- **M07-R07** The child engine shall run a file directly only when it is executable and has no type or type &E1F, &FE6 or &FF8.
- **M07-R08** The child engine shall run any other file under the runner for its file type, and shall report an error when there is none.
- **M07-R09** The child engine shall create the canvas with mode 0600, `O_EXCL` and `O_NOFOLLOW`, and shall unlink it on `new`, `sample`, `quit` and when a program that closed its pane ends.
- **M07-R10** The child engine shall run at most one program at a time, ending the previous one before it starts another.
- **M07-R11** The child engine shall end a program that does not exit within 1 s of its pipes closing with `SIGTERM`, and with `SIGKILL` after 2 s.
- **M07-R12** The child engine shall never block writing to a program's standard input.
- **M07-R13** The child engine shall scale the pane into the page by nearest pixel with its aspect ratio kept.
- **M07-R14** The child engine shall map the pointer to pane pixels with the same fit it draws with, and shall report -1, -1 off the picture.
- **M07-R15** `gamepane_attach()` shall return `GAMEPANE_NONE` when the canvas is missing, shorter than `struct gp_canvas` or has the wrong magic.
- **M07-R16** A program shall write the block only between `gamepane_begin()` and `gamepane_present()`, with the seqlock odd.
- **M07-R17** `gamepane_wait()` shall keep a program to one frame every 16,666,667 ns.
- **M07-R18** While the pane's window is hidden, the program shall wait in `gamepane_wait()` and the engine shall neither draw nor read the program's output.
- **M07-R19** A paused program shall exit with status 1 within about 1 s of its engine's process ending.
- **M07-R20** `gpb_render()` shall clamp every value it reads from the block so that no block can make it read outside the block.
- **M07-R21** The GPU renderer of the block shall agree with `gpb_render()` to within 1/255 in each channel.
- **M07-R22** Under GraphTask, the canvas calls shall write MODE 28 VDU codes, and the sprite, sprite-file and tile SWIs shall fail with error &C0285.
- **M07-R23** A program's sound shall reach the speakers only through soundd.
- **M07-R24** No sound from a program shall be heard while its pane's window is closed.
- **M07-R25** `GamePane_LoadSprites` shall reject a sprite file whose offsets exceed its length, whose depth is not 4 or 8 bits per pixel, or which uses more than 15 colours.
- **M07-R26** The GPU engine shall show its frames as a presenter layer from three DMA-BUFs that share one stride, offset and modifier.
- **M07-R27** Galaxigans' engine, on the processor and on the GPU, shall report a key as held while the shell's `held` lines say it is held, and a key pressed as held at least once after the press.
- **M07-R28** Under GraphTask, `GamePane_Input` shall answer INKEY(-1) to INKEY(-128) from the keys held that the shell gave GraphTask's engine, while that engine gives them.

## 5. Interfaces

### 5.1 Provided: the typed calls

`libriscos/riscos_gamepane.h` declares these calls. Colour values are `&BBGGRR`. A program has one pane.

| Call | Purpose |
|---|---|
| `gamepane_attach()`, `gamepane_where()` | Attach to the pane and return `GAMEPANE_CANVAS`, `GAMEPANE_GRAPHTASK` or `GAMEPANE_NONE` |
| `gamepane_begin()`, `gamepane_present()`, `gamepane_wait()` | Frame a picture and pace to 60 frames a second |
| `gamepane_clear()`, `gamepane_plot()`, `gamepane_rect()`, `gamepane_line()` | Draw colour numbers into the index plane |
| `gamepane_colour()`, `gamepane_colour_lines()` | Set a palette entry for the pane or for a range of lines |
| `gamepane_text()` | Draw a string at scale 1 to 8 and return the x after it |
| `gamepane_scene()` | Choose a backdrop scene (-1 for none), optionally with the canvas over it |
| `gamepane_define_sprite()`, `gamepane_sprite_colour()`, `gamepane_sprite()` | Define frames in the atlas, colour schemes, and add a sprite to the frame |
| `gamepane_define_tile()`, `gamepane_map()`, `gamepane_cells()`, `gamepane_row()`, `gamepane_scroll()`, `gamepane_layer()` | Define tiles and fill, scroll and switch the four layers |
| `gamepane_close()` | Close the pane, so the window closes when the program ends |
| `gamepane_tune()`, `gamepane_music()`, `gamepane_effect()`, `gamepane_sound_off()` | Give and play tunes, play effects and mute the chips |
| `gamepane_input()` | Read the pointer, buttons, a held key and the next typed key |
| `gamepane_focus()` | Return 1 if the program's window has the input focus, 0 if not, or -1 if that is not known |

`gamepane_colour()` takes a line of -1 for the whole pane, or one line of the pane for colours 0 to 15. `gamepane_define_sprite()` takes the row stride of its pixels in bytes and returns the frame number. `gamepane_tune()` returns the tune's number, -1 when the player cannot read the text, or -2 when there are 64 tunes already. `gamepane_music()` returns 0, or -1 when there is no such tune.

`gamepane_sprite()` takes flags in which bits 0 to 4 are a scheme, bit 5 selects that scheme instead of the frame's own, bit 6 flips in x, bit 7 flips in y, and bits 8 and 9 are the scale minus 1. Alpha runs from 1 to 255, and 0 means opaque. A full sprite list drops the sprite and returns 0. `gamepane_map()` clamps the map to 1 to 128 cells wide and 1 to 64 high, clears it, resets its scroll and turns the layer on.

The effects are 0 a shot, 1 an explosion, 2 a dive, 3 a pick-up and 4 the player's end. In `struct gamepane_input`, `buttons` is 4 for Select, 2 for Menu and 1 for Adjust.

### 5.2 Provided: the SWIs

The SWIs are a [veneer](../glossary.md#v) over the typed calls, listed in the table in `libriscos/swix.c`. The drawing SWIs take the pane's handle in R0 and accept any value. The sound SWIs take no handle.

| Number | Name | Registers |
|---|---|---|
| &C0281 | `GamePane_Present` | R0 handle |
| &C0282 | `GamePane_Close` | R0 handle |
| &C0284 | `GamePane_Begin` | Out: R0 the block's address |
| &C0285 | `GamePane_Attach` | Out: R0 1, R1 the block's address or 0 |
| &C0286 | `GamePane_Clear` | R1 colour |
| &C0287 | `GamePane_Plot` | R1 x, R2 y, R3 colour |
| &C0288 | `GamePane_Rect` | R1 x, R2 y, R3 w, R4 h, R5 colour |
| &C0289 | `GamePane_Line` | R1 x0, R2 y0, R3 x1, R4 y1, R5 colour |
| &C028A | `GamePane_Colour` | R1 colour, R2 &BBGGRR, R3 line, R4 last line |
| &C028B | `GamePane_Scene` | R1 scene, R2 bit 0 canvas over |
| &C028C | `GamePane_DefineSprite` | R1 width, R2 height, R3 the pixels (one byte each), R4 scheme. Out: R0 frame |
| &C028D | `GamePane_LoadSprites` | R1 file name, R2 scheme. Out: R0 first frame, R1 count |
| &C028E | `GamePane_SpriteColour` | R1 scheme, R2 colour, R3 &BBGGRR |
| &C028F | `GamePane_Sprite` | R1 x, R2 y, R3 frame, R4 flags, R5 alpha |
| &C0290 | `GamePane_Text` | R1 x, R2 y, R3 string, R4 &BBGGRR, R5 scale (R5 AND 15). Out: R0 the x after the text |
| &C0291 | `GamePane_Input` | R1 INKEY number. Out: R0 x, R1 y, R2 buttons, R3 held, R4 focus, R5 key |
| &C0292 | `GamePane_Tune` | R0 ABC text. Out: R0 tune |
| &C0293 | `GamePane_Music` | R0 tune, R1 bit 0 set to loop. R0 -2 mutes the chips (R1 1) or unmutes them (R1 0). Any other negative R0 stops the music |
| &C0294 | `GamePane_Effect` | R0 effect, R1 parameter |
| &C0295 | `GamePane_Tiles` | R1 reason 0 to 6 (section 5.3) |
| &C0296 | `GamePane_Wait` | R0 handle |

`GamePane_Open` (&C0280) and `GamePane_Drawn` (&C0283) are named in `libriscos/swix_names.c` but have no handler. `GamePane_Close` does not check that the program is attached. Every other drawing SWI fails with &C0284 when it is not.

### 5.3 GamePane_Tiles reasons

R1 is the reason. In every reason except 0, R2 is the layer, from 0 to 3. The reason is checked before the layer.

| Reason | Action |
|---|---|
| 0 | Define a tile from the 64 pixels at R2. Out: R0 the tile number |
| 1 | Set a layer's map size: R3 width and R4 height in cells |
| 2 | Set the cell at R3, R4 to tile R5 (-1 for none), only within 128 x 64 |
| 3 | Fill the rectangle R3, R4, R5 wide, R6 high with tile R7 |
| 4 | Scroll a layer to R3, R4 |
| 5 | Turn a layer on (R3 not 0) or off |
| 6 | Set row R3 from R5 32-bit tile numbers at R4, at most 128 |

A tile number that has not been defined clears the cell.

### 5.4 Provided: the shared layouts

The canvas, `struct gp_canvas`, is laid out in plain C for two 64-bit Linux programs on the same machine.

| Field | Meaning |
|---|---|
| `magic`, `size` | `0x32435047` and the structure's size |
| `seq` | Frames done, incremented by the program |
| `w`, `h` | The language screen's size, at most 640 x 480 |
| `pal[256]` | The language screen's palette, `0x00RRGGBB` |
| `key_w`, `key_r`, `keys[64]` | The key ring, written by the engine and read by the program |
| `mouse_x`, `mouse_y`, `mouse_b` | The pointer and buttons |
| `keys_held[4]` | A bitmap of the internal key numbers held |
| `block_on` | Set when the block is the picture |
| `held_known` | Set when `keys_held` is valid |
| `closed` | Set by `gamepane_close()` |
| `paused` | The futex word set while the window is hidden |
| `engine` | The engine's process id |
| `focus` | The engine's word: 1 the window has the input focus, 2 it has not, 0 not yet told |
| `reserved[3]` | Unused words |
| `px[640 * 480]` | The language screen, one colour number a pixel |
| `block` | The block, `struct gpb` |

The block, `struct gpb`, starts with a 64-byte head: magic, version 1, the seqlock word `frame`, flags, scene, seconds, the sprite and glyph counts, `art_frame` and seven reserved words. Then follow the index plane, the palettes, the lists, the sheets, the layers, the maps and the tiles. Its size is 1,018,560 bytes. When BOX's `rosgd/gamepane.h` is present, static assertions check the layout against it.

| Part | Size |
|---|---|
| `idx` | 640 x 360 bytes |
| `pal_global` | 256 colours, B G R A bytes |
| `pal_line` | 360 rows of 16 colours |
| `sprite` | 8192 records of 32 bytes: x, y, atlas x and y, w, h, slot and alpha as floats |
| `glyph` | 4096 records of 32 bytes: x, y, cell x and y, red, green, blue and scale as floats |
| `atlas` | 512 x 512 bytes, colours 0 to 15 |
| `spal` | 32 schemes of 16 colours, B G R A |
| `font` | 128 x 64 pixels |
| `layer[4]` | 32 bytes each: scroll x and y, map width and height, on |
| `map` | 4 x 64 x 128 16-bit cells |
| `tiles` | 256 x 128 pixels, 512 tiles of 8 x 8 |

`art_frame` changes whenever the atlas, the schemes, the font or the tiles change, so a renderer knows to upload them again.

### 5.5 Provided: the engine's lines

The engines speak the [ROSAPPS line protocol](../key/K14-rosapps.md) on descriptor 3.

| Direction | Lines |
|---|---|
| Engine to shell | `hello GamePane 1 (...)`, `doc 1 W H W H` (in 1/100 mm), `title X`, `inspect State\| \| \|text`, `damage 0 0 W H`, `keys`, `focus`, `dense GamePane`, `error MSG`, `audio 67108864`, `gpu N W H FOURCC STRIDE OFFSET MODHI MODLO` with descriptors, `gpu 0` |
| Shell to engine | `page W H K OFFSET`, `shown`, `key CODE [MODS]`, `held h0 h1 h2 h3`, `focus 0\|1`, `density N`, `pointer X Y`, `press`, `dclick`, `drag` and `release X Y M`, `hidden`, `visible`, `open PATH`, `new`, `sample`, `quit`, `gpu on` with two descriptors, `gpu off WHY` |

### 5.6 Provided: header interfaces for other components

- `gpb_render()` and `gpb_compare()` in `apps/gamepane/gpblock.h`, and `gpb_gl_setup()`, `gpb_gl_draw()`, `gpb_gl_read()` and `gpb_gl_show()` in `apps/gamepane/gpblock_gl.h`. The child engines and the tests `tests/gpbgl.c` and `tests/rosappstest_tidewind.inc` use them.
- `apps/gamepane/gpcanvas.h` and `apps/gamepane/gpblock.h`, which the [development tools](M09-dev-tools.md) install in the SDK for programs.
- The `gpd_*` drawing calls and the escape-stream parser in `apps/gamepane/gpdraw.h`.
- The `gpv_*` VDU translation in `apps/gamepane/gpvdu.h`, which `apps/graphtask/vduengine.cpp` also uses.

### 5.7 Used

| From | What |
|---|---|
| [ROSAPPS](../key/K14-rosapps.md) | The shell, the line protocol, the page buffer, `AppConfig`, the inspector |
| [The SWI layer](../key/K05-swi-layer.md) | SWI dispatch, `swix_fail()`, `_swix()` for `OS_File`, `OS_Find` and `OS_GBPB`, and the 32-bit-clean rule of `libriscos/lowmem.c` for the tile reasons that take addresses |
| [Sound](../key/K16-sound.md) | soundd, `sound_stream()` and `sound_unstream()` in `riscos_sound.h` |
| [The presenter](../key/K11-presenter-display.md) | The GPU layer and its block, `struct wl_gpu_block` in `proto/wimpd_layers.h` |
| [wimpd](../key/K01-wimpd.md) | Receiving the DMA-BUFs and making the layer |
| [roslin-init](../key/K12-init.md) | The Mesa root and its render nodes |
| [GraphTask](M06-graphtask.md) | The other run target, and the font `vdu_hard_font` in `apps/graphtask/vdufont.h` |
| [Language runtimes](M08-languages.md) | The runners that `apps/langs/runner.h` finds, and the language bindings |
| [Development tools](M09-dev-tools.md) | "Run in GamePane" and bundles of type &E1F |
| [Build and test](../key/K20-build-test.md) | The Makefile rules and the test suites |
| BOX | `galaxigans.c`, the G0, G3 and G5 layer headers (and their sources in the GPU engine), the cosmos shader, the GL table, `window.h`, `sound.c`, `chip.c`, `abc.c` and `audio_mix.c`, compiled unchanged |
| Linux | `mmap()`, futexes, `memfd_create()`, `posix_spawn()`, pipes, `poll()`, `chroot()`, `fexecve()`, `SCM_RIGHTS`, GBM, EGL and GLES 3 |

## 6. Configuration and files

### 6.1 The application

`apps/gamepane/AppConfig` configures the shell:

| Key | Value | Effect |
|---|---|---|
| `name` | `GamePane` | The application's name |
| `types` | &E1F, &FE6, &A75, &A76, &A7B, &A73, &A6D, &18C, &A74, &ED1, &D22, &A72, &FFB, &FD1 | The file types it runs |
| `imports` | &A71, &A88 | Further types it accepts |
| `start` | `new` | A bare start makes a new document, which waits for a program (`!Galaxigans`'s plays Galaxigans) |
| `window` | `plain` | A plain window with no tools |
| `close_hides` | `1` | Closing the window hides it and pauses the program |
| `run_quits` | `1` | Started for one program, the application quits when that window closes |
| `save_type` | `0x0` | Nothing is saved |

The application directory holds `!Boot`, `!Run`, `!RunImage` (the shell), `Engine-<cpu>`, `Child-<cpu>`, the optional `Engine-<cpu>-gl` and `Child-<cpu>-gl`, `AppConfig`, `!Sprites` (when BOX's build provides it) and `!SpritesV`. On the Mac host the suffix is `macos`.

### 6.2 Files

| File | Use |
|---|---|
| `/tmp/gamepane-<pid>` | The canvas, named by the engine's process id. It is about 1.33 MB |
| `/tmp/roslin-gamepane.log` | The GPU engine's and GPU child's log |
| `/tmp/roslin-gamepane.stat` | The GPU engine's rates for the last second |
| `/tmp/roslin-gamepane-check.txt` | The GPU against processor check, every 120th frame |
| `/tmp/roslin-gp-check` | When it exists, turns on that check |
| `/tmp/roslin-mesa-cache` | The default Mesa shader cache |

### 6.3 Environment variables

| Variable | Use |
|---|---|
| `ROSLIN_TARGET` | The run target, `gamepane` or `graphtask` |
| `ROSLIN_GAMEPANE` | The canvas's path |
| `ROSLIN_GRAPHTASK_KEYS` | Under GraphTask, the file of the keys held (`struct gt_keys`) |
| `ROSLIN_GP_CPU` | Keeps the engine on the processor |
| `ROSLIN_GP_CPU_FD`, `ROSLIN_GP_CHILD_FD`, `ROSLIN_GP_CHILD_CPU_FD`, `ROSLIN_GP_ROOT_FD` | Descriptors kept across the hop into the Mesa root |
| `ROSLIN_GL_ROOT` | The Mesa root, by default `/roslin/gl` |
| `ROSLIN_RENDER_NODE` | The DRM render node to use |
| `ROSLIN_GP_LINEAR` | Forces linear GBM buffers |
| `ROSLIN_GP_CHECK` | Turns on the GPU against processor check |
| `MESA_SHADER_CACHE_DIR` | The shader cache, set to `/tmp/roslin-mesa-cache` when unset |
| `ROSLIN_RUNNER_<TYPE>` | Overrides the runner for a three-digit file type |

### 6.4 Build

The Makefile builds `Engine-<cpu>` from BOX's `galaxigans.c` with `cpu.c`, `window.c`, `pump.c`, `cosmos.cpp` and BOX's sound sources, with `-DSOUND_ON_PUMP` and the build stamp. It builds `Child-<cpu>` from `gpchild.c` and `gpcosmos.cpp`. `tools/build-gp-engine.sh` builds the GPU pair, for x86_64 or for aarch64 (`ARCH`), against the Mesa root's sysroot. libriscos's archive includes the sound chips, compiled with `-include gamepane_sound_names.h`, which renames BOX's symbols with an `rlgp_` prefix so that a program can also link BOX's own sound sources.

## 7. Errors and limits

### 7.1 Errors

The SWI errors reuse numbers from the SWI range.

| Number | Message or cause |
|---|---|
| &C0284 | `this program is not in a game pane: drag it onto !GamePane or !GraphTask` |
| &C0285 | `GamePane's sprites and tiles are !GamePane's: drag the program onto it`, under GraphTask. Also a sprite or tile without pixels or size |
| &C0286 | `no room in the game pane's sprite atlas`, from `GamePane_DefineSprite` |
| &C0287 | A sprite file that is not there, cannot be read, is damaged, has the wrong depth or too many colours, or for which there is no memory or no room in the atlas |
| &C0288 | `there is no sprite frame of that number` |
| &C0289 | The sound chips failed |
| &C028A | `the game pane has room for 64 tunes`, or a tune that is not ABC |
| &C028B | `there is no tune of that number` |
| &C028C | `there is no sound effect of that number` |
| &C028D | `a game pane has tile layers 0 to 3` |
| &C028E | `a game pane has room for 512 tiles` |
| &C028F | `GamePane_Tiles has no reason N` |

Other failures are handled as follows:

- When a program is not attached, every typed drawing call does nothing, and `gamepane_input()` returns the pointer as -1, -1. The sound calls work without a pane.
- When soundd cannot be reached, the chips run unheard and the pump tries again at the next sound call. When no ring can be made, the chips run silently and nothing fails.
- The child engine reports `error The program could not be started.` when it cannot make pipes, and `error NAME could not be started.` when the spawn fails. It exits with status 1 if it cannot make the canvas.
- `window.c` prints `gamepane: the child that runs P will not start: ...` if the child engine cannot be run.
- When the GPU engine cannot make its buffers, it logs the failure, frees them and reads frames back.
- When the GPU child cannot set up its shaders, it logs the failure and draws by the processor.

### 7.2 Limits

| Item | Limit |
|---|---|
| Pane | 640 x 360 pixels, fixed |
| Language screen | 320 x 240 by default, at most 640 x 480 |
| Sprites in a frame | 8192 |
| Glyphs in a frame | 4096 |
| Sprite frames in a program | 1024 |
| Atlas | 512 x 512 pixels of colours 0 to 15, filled shelf by shelf |
| Schemes | 32 of 16 colours |
| Tiles | 512 of 8 x 8 |
| Tile layers | 4, each with a map of at most 128 x 64 cells |
| Scenes | 12 |
| Tunes in a program | 64 |
| ABC text | 65,536 characters |
| Text string | 1024 characters, ended by any control character, scale 1 to 8. The SWIs draw characters 33 to 127 as glyphs |
| Line | 4096 steps |
| Sprite files | 4 or 8 bits per pixel, at most 15 colours |
| Key ring and key queue | 64 keys each |
| Engine line buffer | 8192 bytes, and a longer line is dropped |
| Escape-stream call | 2047 bytes kept |
| Path in an `open` line | 1023 bytes |
| Page | 8192 x 8192 pixels in the child engines and the GPU engine |
| GPU buffers | 3 |
| Descriptors received with a line | 4 |
| Frame rate | 60 a second |

### 7.3 Timings

| Item | Time |
|---|---|
| Frame | 16,666,667 ns |
| Paused wait | 1 s futex timeout |
| Child engine's redraw interval | at least 30 ms |
| Child engine's poll | 33 ms, or 500 ms while hidden |
| GPU child's poll | 4 ms while drawing on the GPU, else 16 ms, and 50 ms sleeps while hidden |
| Program shutdown | `SIGTERM` after 1 s, `SIGKILL` after 2 s |
| Key held in the Galaxigans engine, until the first `held` line | 160 ms after a press |
| Key guessed held in a program | 250 ms after it was typed |
| GPU engine's wait for a frame to be shown | 100 ms, or 16 ms while stalled |
| Seqlock copy | 20 tries, 200 µs apart |
| Program sound | 48 kHz, chunks of 480 frames, a lead of 1440 frames, a ring of 16,384 frames |
| Galaxigans sound | a ring of 65,536 frames, at most 4800 frames ahead, 5 ms sleeps |

### 7.4 Concurrency and safety

The program and the engine share the canvas without locks.

- The block is guarded by its seqlock, with release and acquire fences. The reader `gpb_copy()` tries 20 times and then takes a torn copy.
- The language screen, `px`, has one writer, the program, and one reader, the child engine, which copies it from its top row down when `seq` has moved. The program bumps `seq` when a frame is done, with a release once the picture is whole, and the child takes `seq` with an acquire as its copy begins, as the two run on different cores: a frame the program finishes during the copy is drawn at the child's next turn. As the copy may begin at any moment, the program's side puts whole pictures there. `FasterBASIC`'s host makes its picture, sprites included, in memory of its own and copies it in whole (`apps/langs/lh_gamepane.c`, `present()`).
- The key ring has one writer, the engine, and one reader, the program.
- Pausing uses an atomic store on `paused` and a futex wake of all waiters. A missed wake costs at most 1 s.
- The engine and the child engine are single-threaded loops around `poll()`. The one other thread is the Galaxigans engine's sound thread in `pump.c`.
- The program's sound thread uses a mutex and a condition variable. The ring has one writer, and soundd advances the read position.

The canvas is created after any old file is unlinked, with `O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC` and mode 0600, so a planted symbolic link is never followed. The program checks the file's size before mapping it. `gpb_render()` clamps sprite sizes to 0 to 512, positions to ±8192, atlas coordinates to the sheet, and ignores cells above 512. Descriptors received with `SCM_RIGHTS` are made close-on-exec, and any beyond four are closed. The GPU hop needs the privilege to call `chroot()`, or a kernel that gives the engine a user namespace of its own.

## 8. Verification

The suites are named in `tests/suites.tab` and described in [build and test](../key/K20-build-test.md).

| Suite | What it checks |
|---|---|
| `rosapps-gamepane` | `!GamePane` started alone waits: its inspector says Waiting, its card is drawn, and Galaxigans is not played. `!Galaxigans` starts with the title Galaxigans. The picture has at least 16 colours, none covering 90%, and changes within 1.5 s. Space starts the tune in soundd's output. Escape closes the window with no error box. Message_Quit, the Wimp message that asks every task to quit, ends the task and the engine. A program run with `run_quits` ends the application when its window closes, and a bare start does not |
| `rosapps-keylag` | By the box's clock, a key held 700 ms and typed once: Galaxigans' engine sees Left within 50 ms of the press, all the while it is held, and lets it go within 90 ms of the release, and the same check catches the engine's old 160 ms guess. BASIC on `!GamePane` (GamePane_Input), BASIC in `!BASIC`'s window (INKEY(-26); INKEY(0) with *FX 4,1, the left arrow as 136, typed keys within 80 ms) and Lua on `!GraphTask` (GamePane_Input from `struct gt_keys`) see it within 80 ms, held throughout, let go within 120 ms. Samples' Breakout, double-clicked, moves its bat within 150 ms of the press, all the while Left is held, and stops within 150 ms of the release (M07-R27, M07-R28) |
| `gpbgl` | Synthetic blocks covering every pass, and a recorded Tidewind frame, drawn on the GPU agree with `gpb_render()` to within 1/255. The GPU page fit equals the child engine's |
| `rosapps-gpchild` | Its `gpchild` part: a Lua script dropped on `!GamePane` shows its scene. The window matches `gpb_render()` in at least 90% of pixels. The pointer reads within 1 pixel, Select reads 4, release 0, and -1, -1 off the window. Closing the window pauses the program and reopening resumes it. The tune is heard only while the window is open. Its `gphop` part: a stand-in GPU engine with the right stamp hops into a prepared root and runs the processor engine there, and a dropped script still runs. A copy with a wrong stamp is not run. This part is skipped unless the test runs as root |
| `ports-tidewind` | Tidewind runs in `!GamePane` at 60 frames a second, and its paused frame matches `gpb_render()` to within 1/255 |
| `ports-lua`, `ports-python`, `ports-tcl`, `fasterbasic-gfx`, `ports-fasterbasic`, `rosapps-codesdk` | Scripts and bundles dropped on `!GraphTask` and `!GamePane` draw the expected pixels |

`tests/gpengine.c` runs the GPU engine by hand on a real machine without wimpd. It passes when the engine says it is on the GPU, more than 10 frames come back and the page is not one colour.

`tests/pane-sprites-check.sh` builds `tests/panespritetest.c` on the Mac and runs it under a time limit and a memory limit. Two threads share one canvas: one calls `FasterBASIC`'s host `present()` again and again, and one copies the canvas as the child engine's `draw()` does, for a picture of 320 by 240 and again after `SCREEN 640, 480`. It passes when no copy read the field at a sprite's point.

## 9. Known limitations

- A program has one pane, with handle 1, and `!GamePane` runs one program at a time.
- Under GraphTask only the canvas calls work, scenes are ignored, and colours cannot be set per line.
- The escape stream carries only `Attach`, `Begin`, `Present`, `Clear`, `Plot`, `Rect`, `Line`, `Colour` and `Text`. Its text is drawn into the index plane in the nearest palette colour, not as glyphs.
- `GamePane_Open` and `GamePane_Drawn` have no handler.
- The error numbers lie in the SWI range rather than in an error block of their own.
- `GamePane_Input` always returns 1 as its focus, and the child engine never reports the Menu button.
- Without the shell's `held` lines, whether a key is held is a guess from recent presses.
- The GPU pair needs a build that has the Mesa sysroot. Without it the processor draws.
- On the Mac host the pause sleeps 50 ms at a time instead of waiting on a futex, and the engine makes no GPU hop.
- Galaxigans has sound only when its page buffer holds at least 64 MiB + 64 bytes + 256 KiB.
- Keys written to a program's standard input are dropped when the program does not read them and the pipe is full.
- A pointer at pane pixel (0, 0) with no button held reads as off the pane.

## 10. Related documents

- [The high-level design](../01-high-level-design.md), and its [shared state](../01-high-level-design.md#8-the-shared-state) and [kinds of program](../01-high-level-design.md#12-the-kinds-of-program).
- [ROSAPPS: the application shell and engines](../key/K14-rosapps.md).
- [The SWI layer and the 32-bit-clean process](../key/K05-swi-layer.md).
- [Sound](../key/K16-sound.md).
- [The presenter and the displays](../key/K11-presenter-display.md).
- [wimpd](../key/K01-wimpd.md) and [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md).
- [roslin-init and the machine](../key/K12-init.md).
- [Build, packaging and test system](../key/K20-build-test.md).
- [GraphTask](M06-graphtask.md).
- [Language runtimes](M08-languages.md).
- [Development tools](M09-dev-tools.md).
- [Games and scene presenters](M15-games-scenes.md).
- [The glossary](../glossary.md).
