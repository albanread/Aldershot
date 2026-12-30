# The presenter and the display

## Introduction and Overview

This chapter describes the last part of a window's path to the screen: how wimpd composes a frame, how the frame reaches a display, and how the GPU presenter shows it. It also describes how a program can give a window a *GPU layer*, which is a set of buffers that the program renders itself and the presenter shows without copying. On a Raspberry Pi there is no presenter, and wimpd gives the program's buffers to the display hardware's own layers.

There are three parts:

- the *compose thread* (`wimpd/compose.cpp`), wimpd's second thread, which draws each frame from an unchanging *scene*, drawing only the region that changed;
- the *display back ends* (`wimpd/display*.cpp`), which are the destinations of a frame: a PNG picture, plain memory, a Linux DRM framebuffer, or a list of layers in shared memory for a presenter. The DRM and layers back ends also read input from Linux evdev devices;
- the *presenter*, `roslin-present` (`presenter/roslin-present.c`), a separate process that is the DRM master of the display card. It maps wimpd's layer list and the windows' surfaces, keeps one GLES texture for each, uploads only what changed, and shows each frame with a page flip.

No process waits for another. wimpd never blocks on the presenter, and it abandons the presenter after 250 ms without an acknowledgement. One process is DRM master of the display card, which is the presenter when there is one and otherwise wimpd.

A program does not talk to the display. It draws its windows into their surfaces (Volume 2), and the machinery of this chapter shows them on the panel. The parts of it that a program sees are the desktop's modes, Message_ModeChange, blanking and GPU layers.

## Technical details

### The frame cycle

```mermaid
flowchart TD
    Task[Task draws its surface]
    Wimp[Wimp thread builds a scene]
    Comp[Compose thread]
    Drm[DRM display]
    List[Layer list]
    Pres[roslin-present]
    Panel[The panel]
    Task -->|WD_REDRAW_DONE| Wimp
    Wimp --> Comp
    Comp -->|no presenter| Drm
    Comp -->|presenter| List
    List --> Pres
    Drm --> Panel
    Pres -->|page flip| Panel
```

*From a task's surface to the panel*

The compose thread repeats these steps:

1. It waits until the scene, a surface or the pointer has changed, or a picture is requested.
2. It waits until 16 ms have passed since the start of the last frame, so that there are at most about 60 frames a second. When the presenter says when it will take its next list (`take_at`), the least time is 4 ms instead, and the list is made just before that moment.
3. It asks the display whether it is ready for a frame.
4. If the scene changed, it asks the Wimp thread for a new scene, and waits at most 2 ms. Without an answer it draws from the last scene.
5. It composes the frame, drawing only the damaged region: the backdrop, the windows' furniture, the work areas from the surfaces, the menus, the drag and the pointer.
6. It gives the frame, or the pointer change alone, to the display.

A task's damage box is used only when it was made against the frame last shown. Otherwise the whole window counts as changed.

### Surfaces

A window's *surface* is shared memory with a 4096-byte header and two pixel buffers, each sized for the largest desktop among the modes. One buffer is shown while the task draws into the other. The surface's state word is exchanged by compare-and-swap. When a task finishes a redraw it marks its buffer pending, and wimpd takes it as the new front buffer when no reader is using the old one. A task that starts a redraw while its finished frame is still pending draws into that buffer again, because wimpd never showed it.

Because a surface holds the whole visible work area, moving a window or uncovering it needs no redraw from the task.

### The displays

wimpd's `--display` option selects the back end:

| Specification | Display |
|---|---|
| `drm`, `drm:/dev/dri/cardN` | wimpd drives a DRM framebuffer itself, and reads evdev input |
| `layers:evdev` | wimpd publishes a layer list for a presenter, and reads evdev input itself |
| `layers` | A layer list with no input (tests) |
| `mem` | Plain memory (tests) |

On a machine, roslin-init chooses `layers:evdev` when the GPU presenter is to be used (`roslin.present=on` on the kernel command line, on a disc boot with the presenter installed), and otherwise the DRM display. If the presenter exits within 8 s of its first start, wimpd draws on the card itself for the next desktop.

With a GPU presenter, wimpd still reads the keyboard and pointer itself. The presenter reads no input.

### Modes

A mode is a resolution of w by h display pixels at a whole-number scale, and the desktop is w / scale by h / scale. A desktop pixel is two OS units whatever the scale, so a scale of 2 on a 3072 by 1920 panel shows a desktop of 1536 by 960 pixels, 3072 by 1920 OS units.

| Display | Modes offered |
|---|---|
| Layers and memory | Widths of 800 to 5120 below the panel's width, each with the panel's shape, plus the panel itself; each at scale 1 and 2 when the desktop is at least 640 by 480 |
| DRM | The connector's modes, at most the preferred size and at least 640 by 480, at most 24; each at scale 1 and 2, plus the native mode |

The mode is chosen with !Display, which asks wimpd for it. On a change, wimpd closes menus, ends drags, sets the screen size and broadcasts Message_ModeChange (&400C1) to every task. A program that lays itself out by the screen's size reads it again at that point (Wimp_ReadSysInfo, OS_ReadModeVariable). roslin-init passes the display scale to programs as `ROSLIN_DRM_SCALE`, and `roslin.scale=N` (1 to 4) on the kernel command line selects it. The default is 2 above 2560 pixels wide, and otherwise 1.

### Blanking

wimpd's blanker darkens the screen after `ROSLIN_BLANK` minutes without input (`roslin.blank=MIN`, 0 to 600; 0 never). The DRM display sets the connector's DPMS. The layers display sets the list's `blank` word, and the presenter darkens the panel and turns its backlight off. While the panel is dark the presenter draws nothing, but it still accepts and acknowledges lists. A GPU layer that posts ten or more frames a second keeps the screen lit. wimpd writes the blank state to `$ROSLIN_BLANK_STATE` (`/run/roslin/blank`). `ros blank` and `ros unblank` at the control shell send wimpd `SIGUSR1` and `SIGUSR2`.

### The layer list

The layer list is `struct wd_layers` in `proto/wimpd_layers.h`. It is shared memory of a fixed size that wimpd creates once, when the display opens. The composed layer's pixels are a second shared memory object, created once for the largest desktop.

| Field | Writer | Meaning |
|---|---|---|
| `magic`, `version` | wimpd | `WL_MAGIC` (0x4C59524C) and `WL_VERSION` (2) |
| `seq` | wimpd | Odd while wimpd writes the list, even when it has finished |
| `frame` | wimpd | The number of lists published |
| `ack` | presenter | The frame of the last list whose pixels the presenter has read |
| `attached` | presenter | Non-zero while a presenter runs; wimpd clears it when it gives up |
| `epoch` | wimpd | Raised when wimpd gives up a presenter or changes mode |
| `width`, `height` | wimpd | The screen, in pixels |
| `full`, `ndamage`, `damage[]` | wimpd | The changed parts of the composed layer |
| `nlayers`, `layer[]` | wimpd | The layers, back to front |
| `nrects`, `rect[]` | wimpd | The rectangles the layers name |
| `pointer` | wimpd | The pointer, with its own sequence count |
| `blank` | wimpd | Non-zero when the panel is to be dark |
| `blanked` | presenter | 1 when the presenter has darkened the panel |
| `depth` | wimpd | The colour depth to show the screen in, a `WDEPTH_` value |
| `night` | wimpd | The night light's strength, 0 to 100 |
| `take_at` | presenter | When it will take its next list, in microseconds of the monotonic clock (the low 32 bits), or 0 if it does not say |
| `take_flags` | presenter | `WL_TAKE_POINTER` (1) when it passes the pointer on while a frame waits |
| `lens_at` | wimpd | The desktop pixel at the middle of the magnifier |
| `panel` | presenter | The panel's size in its own pixels, `width << 16 \| height`, or 0 if it has not said |
| `remote` | wimpd | 0, or in developer mode an odd number that changes with each remote request |

Layer 0 is `WL_COMPOSED` (1), which is everything wimpd draws itself and is the size of the screen. A `WL_WINDOW` (2) layer shows a window's own pixels from one buffer of its surface, through the window's visible rectangles. A `WL_GPU` (3) layer shows a program's GPU buffers over part of its window. A `WL_BACKDROP` (4) layer, directly after layer 0, gives the parts of the screen in which the presenter draws what moves over the backdrop. A `WL_LENS` (5) layer, the last, is the magnifier's enlarged picture. A `WL_HOST` (6) layer is a page that the Mac draws over the picture when ROSLIN runs in its QEMU. The presenter draws nothing for it and passes its place on. A presenter passes over a kind it does not know. A rectangle is `{x0, y0, x1, y1}` in pixels, with y counting down and x1 and y1 outside it.

The pixel formats are `WL_FORMAT_BGRA8888_PREMUL` (1) and `WL_FORMAT_RGBA8888_PREMUL` (2), both premultiplied, with the top row first.

| Constant | Value | Meaning |
|---|---|---|
| `WL_MAX_LAYERS` | 256 | Layers in a list |
| `WL_MAX_RECTS` | 4096 | Rectangles in a list |
| `WL_MAX_DAMAGE` | 256 | Damage rectangles of the composed layer |
| `WL_LAYER_RECTS` | 16 | Rectangles for one window or GPU layer |
| `WL_POINTER_SIZE` | 64 | The pointer image's side, in pixels |
| `WL_GPU_BUFS` | 4 | Buffers of one GPU layer |
| `WL_GPU_MAX` | 8192 | A GPU buffer's width and height, in pixels |
| `WL_GPU_BLOCK` | 4096 | Bytes of a GPU layer's block |

wimpd publishes a list by making `seq` odd, writing the list, making `seq` even, and writing a byte to a wake pipe. A window layer's surface is held for reading until the list is acknowledged, so that the task keeps drawing into the other buffer. When a presenter has not acknowledged a list 250 ms after it was published, wimpd clears `attached`, raises `epoch` and continues.

### The presenter socket

`wimpd --presenter PATH` creates a second listening socket, `/run/roslin/wimp/present.sock` on a machine. It is created with mode 0600 and accepts only a peer of wimpd's own user. Four of wimpd's 256 client places are reserved for it, and it obeys only `WD_CTL_LAYERS`. Every other request on it, `WD_INITIALISE` included, is answered with `WE_NO_CONTROL`.

### The presenter

`roslin-present` is built for x86-64 or ARM64 glibc against the Mesa root it runs in (`tools/build-present.sh`), and links `libEGL`, `libGLESv2`, `libgbm` and `libdrm`. On a machine it is `/roslin/gl/usr/bin/roslin-present`, chrooted in the Mesa root `/roslin/gl`. It needs Mesa with GBM and GLES 3 for the card, and it refuses a software renderer.

It keeps one texture for wimpd's composed layer and one for each window. It uploads only what the list marks as changed, acknowledges the list, draws the composed layer and then each window's rectangles from its texture, and shows the frame with a page flip. A GPU layer's buffers are imported once as images and drawn with no copy.

While `remote` is not 0, the presenter draws a red glow at the panel's edges, which is brighter for a moment after each remote request (`presenter/glow.h`). It is on the panel alone, and no picture or recording has it.

```
roslin-present SOCKET [--log FILE] [--shot FILE] [--pid FILE] [--card N]
roslin-present --mode [--card N]
```

`--mode` prints the panel's mode as `WIDTH HEIGHT HZ` and exits, so that whoever starts wimpd can choose the desktop's size. `--card N` names the card; otherwise the first with a panel is used.

| Signal | Effect |
|---|---|
| `SIGUSR1` | The next frame is read back and written as a binary PPM of the panel, pointer included, to `--shot` or `/run/roslin/present-shot.ppm` |
| `SIGUSR2` | The display is made again |
| `SIGTERM`, `SIGINT` | Lights the panel, clears `attached`, drops DRM master and exits |

| Exit status | When |
|---|---|
| 0 | On `SIGTERM` or `SIGINT` |
| 1 | No display after about 5 s, a software renderer, a shader that fails, a framebuffer refused, or `--mode` with no panel |
| 2 | Wrong usage |

### GPU layers

A program that renders with the GPU itself (a game, a film, a 3D scene) can give a window a GPU layer: up to four DMA-BUF buffers that the presenter shows over a part of the window's work area, scaled to fit, with no copy through wimpd. The program renders a frame into a buffer, posts it in the layer's *block*, and the presenter shows it at its next flip.

```mermaid
sequenceDiagram
    participant P as Program
    participant W as wimpd
    participant G as roslin-present
    P->>W: WD_GPU_LAYER with DMA-BUFs
    W-->>P: the layer's block
    P->>P: render into a buffer
    P->>G: posted word, wake byte
    G->>G: draw at the next flip
    G-->>P: shown word, futex wake
```

*A GPU layer's frame*

The block (`struct wl_gpu_block`) is 4096 bytes of shared memory between the program and the presenter:

| Word | Writer | Meaning |
|---|---|---|
| `magic` | wimpd, once | `WL_GPU_MAGIC` (0x55504C47) |
| `posted` | the program | `(frame << 4) \| buffer` of the newest frame |
| `shown` | the presenter | The frame last shown on the panel, in the same form. It is a futex |
| `flips` | the presenter | The count of frames on the panel with this layer in them |

`WL_GPU_FRAME(v)` is `v >> 4` and `WL_GPU_BUF(v)` is `v & 15`, so that one store carries both. The program waits on `shown` as a futex, with a time limit, before it reuses a buffer. A GPU layer is shown only where nothing lies in front of it in the window's work area, and elsewhere the window's own pixels are shown.

On a Raspberry Pi, where wimpd has the display itself, the same request puts the buffers on the display hardware's layers (`wimpd/screen_layers.h`). wimpd composes the desktop as usual, and the display puts each uncovered part of the program's picture over it, up to 8 parts, with the pointer on a layer above. wimpd writes `shown` when the display says that the frame is on the panel. A set of layers that the hardware refuses is not shown, so `shown` does not change, and the program draws into its window instead. `ROSLIN_DRM_PLANES=0` in wimpd's environment turns the hardware's layers off, and 1 tries them on a display that is not a Raspberry Pi's.

With any other display, `wimp_gpu_layer()` returns `WE_NO_GPU`, and the program draws into its window as usual.

### Input

The evdev reader opens every `/dev/input/event*` and watches the directory for devices that are added and removed. Pointer buttons become 4 SELECT, 2 MENU and 1 ADJUST. A wheel notch is 96 OS units. Keys are reported as RISC OS's internal key numbers (held keys) and as RISC OS key codes, from the UK keyboard map. Special keys give RISC OS's codes: F1 to F9 &181 to &189, F10 to F12 &1CA to &1CC, Copy (End) &18B, Tab &18A, the arrows &18C to &18F, Page Down &19E, Page Up &19F and Insert &1CD. Shift adds &10 and Ctrl adds &20. Delete is &7F, Home &1E, Backspace 8, Enter 13 and Escape 27.

## The calls

### `wimp_gpu_layer()`

**Prototype**

```
int wimp_gpu_layer(const struct wd_gpu_layer *l, const int *fds, int *block, int *wake);
```

**On entry**

*l* describes the layer (below). *fds* holds `l->nbufs` DMA-BUF descriptors, which remain the caller's.

**On exit**

Returns 0 with `*block` a descriptor for the layer's block (to be mapped for writing, `WL_GPU_BLOCK` bytes) and `*wake` the write end of its wake pipe. The caller closes both. Returns `WE_NO_GPU` if the display can show no GPU layer, or `WE_BAD_REQUEST`, `WE_BAD_HANDLE`, `WE_NOT_OWNER` or `WE_NO_ROOM`.

**Use**

Gives the window a GPU layer, or removes it when `l->nbufs` is 0. Giving a layer again replaces the previous one, and its block. The call is declared in `libriscos/riscos_wimp.h` and makes the request `WD_GPU_LAYER`.

**Related calls**

`gpl_start()`

### `wd_gpu_layer`

**Definition**

```
#define WG_PINNED 1u
struct wd_gpu_layer {
    int32_t handle;
    struct wd_box box;
    uint32_t flags, nbufs;
    int32_t w, h;
    uint32_t format, stride, offset;
    uint32_t modifier_hi, modifier_lo;
};
```

**Fields**

| Field | Meaning |
|---|---|
| `handle` | The window, which the task must own |
| `box` | Where the buffers are shown, in OS units in work-area coordinates |
| `flags` | `WG_PINNED`: the box is measured from the visible area's top left, as if the window were never scrolled. `WG_HOST` (2), with no buffers: a page that the Mac draws when ROSLIN runs in its QEMU, whose number is in `modifier_lo` |
| `nbufs` | The number of buffers, 1 to `WL_GPU_BUFS`; 0 removes the layer, unless `flags` has `WG_HOST` |
| `w`, `h` | Each buffer's size in pixels, 1 to `WL_GPU_MAX` |
| `format` | A DRM fourcc of 32 bits a pixel: XR24, AR24, XB24 or AB24. Where the display hardware shows the layer, also `WG_YU12`, a film's own picture: the rows of Y, then Cb and Cr at half the size each way |
| `stride`, `offset` | Bytes a row, and where the first row starts |
| `modifier_hi`, `modifier_lo` | The DRM format modifier |

### `WD_GPU_LAYER` (54)

**Request**

A `wd_gpu_layer`, with `nbufs` DMA-BUF descriptors passed by `SCM_RIGHTS`.

**Reply**

A descriptor for the layer's block, or an error.

**Use**

Made by `wimp_gpu_layer()`.

**Related requests**

WD_GPU_WAKE

### `WD_GPU_WAKE` (55)

**Request**

A `wd_handle` for a window with a GPU layer.

**Reply**

A descriptor for the write end of the layer's wake pipe.

**Use**

The program writes a byte to it after posting a frame, so that the presenter looks at the block.

### `WD_CTL_LAYERS` (107)

**Request**

A `wd_handle` naming the descriptor wanted.

**Reply**

One descriptor by `SCM_RIGHTS`, or `WE_BAD_HANDLE` when there is none.

**Use**

A presenter uses this request to obtain the descriptors it maps:

| Handle | Descriptor |
|---|---|
| `WL_FD_TABLE` (0) | The layer list's shared memory |
| `WL_FD_COMPOSED` (1) | The composed layer's shared memory |
| `WL_FD_WAKE` (2) | The read end of wimpd's wake pipe |
| `WL_FD_CAPTURE` to `WL_FD_STREAM` (16 to 19) | The memory and the pipe for the pictures and recordings of the screen that wimpd asks the presenter to make |
| `WL_FD_HOST` (20) | The memory shared with QEMU, for the places of `WL_HOST` layers |
| A window's handle | That window's surface |
| `WL_FD_GPU(id, 0)` | A GPU layer's block |
| `WL_FD_GPU(id, 1)` | The read end of a GPU layer's wake pipe |
| `WL_FD_GPU(id, 2 + n)` | Buffer n of a GPU layer |

`WL_FD_GPU(id, k)` is `0x40000000 | (k << 24) | id`. wimpd obeys this request on the presenter socket without `--control`, but on the ordinary socket only with `--control`, as for every control request.

### The GPU helper library

`gfx/gpulayer/gpulayer.h` is the frame loop of the GPU helper programs, which the ROSAPPS shell starts in the Mesa root to render a document's page with the GPU (`roslin-tower-gl`, `roslin-scene-gl`, `roslin-tiles-gl`, `roslin-film-gl` and `roslin-glass-gl`) and of the 3D games' own. The helper talks to its shell in lines on descriptor 3, and descriptor 4 is the engine's shared buffer, whose page of RGBA pixels starts at byte 60.

### `gpl_start()`

**Prototype**

```
int gpl_start(const char *name, char *why, size_t why_len);
```

**On exit**

Returns non-zero, or 0 with the reason in *why*.

**Use**

Brings EGL up on the render node and maps the engine's buffer.

### `gpl_run()`

**Prototype**

```
typedef int (*gpl_draw_fn)(const char *args, int w, int h);
typedef const char *(*gpl_note_fn)(void);
int gpl_run(gpl_draw_fn draw, gpl_note_fn note);
```

**Use**

Serves the shell's lines until `quit` or until the shell goes away. *draw* draws a frame into the bound framebuffer, *w* by *h*, rows bottom up as GL has them. *w* and *h* are the page's size, or larger once the helper has called `gpl_dense()`. *args* is the `draw` line's ARGS. It returns 1 if it drew, or 0 if there is nothing to draw yet. *note* returns what a checked frame was drawn from, as one word or NULL.

### `gpl_dense()`

**Prototype**

```
void gpl_dense(double most);
void gpl_page(int *w, int *h);
```

**Use**

`gpl_dense()` says that the helper can draw at up to *most* pixels to one of the page's, each way: 1, as at the start, for the page's size alone, or `GPL_DENSE_ANY` for as many as the panel has. It is called after `gpl_start()`, and again at any time. Frames that take too long are made smaller again. `gpl_page()` gives the page's size, or its part's, in the page's own pixels, in which places in the engine's buffer are given.

### `gpl_buffer()`

**Prototype**

```
uint8_t *gpl_buffer(size_t *len);
void gpl_log(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
void gpl_say(const char *line);
```

**Use**

`gpl_buffer()` returns the engine's buffer and its length. `gpl_log()` writes to the helper's log, `/tmp/NAME.PID.log` inside the Mesa root. `gpl_say()` sends a line to the shell.

### `page`

**Syntax**

`page W H` or `page W H X Y PW`, from the shell.

**Use**

The page's size, or a part of a wider page.

### `density`

**Syntax**

`density N` or `density N fixed`, from the shell.

**Use**

The panel has N/1000 pixels to one of the page's, each way. With `fixed`, the helper draws at that density whatever a frame costs.

### `gpu`

**Syntax**

`gpu on`, or `gpu off WHY`, from the shell; `gpu N W H FOURCC STRIDE OFFSET MODHI MODLO`, from the helper.

**Use**

The helper offers N DMA-BUF descriptors, which follow the line (`gpu 0` if none could be made). The shell answers `gpu on`, with the block and wake descriptors, when the GPU layer is accepted, or `gpu off WHY`, and the helper then reads every frame back.

### `draw`

**Syntax**

`draw ARGS`, `check` or `quit`, from the shell.

**Answer**

`drawn` when a frame was read back into the page to be shown; `posted` when a frame is on the panel, was passed over for a newer one, or there was nothing to draw; `checked NOTE ARGS` after `check`.

**Use**

The engine may make its next frame after `posted`. At start-up the helper sends `ready RENDERER`, or `nogpu WHY`.

## Application notes

### Laying out for the screen

A program reads the screen's size when it starts and again on Message_ModeChange. The desktop is the panel divided by the scale, in desktop pixels of 2 OS units each, so a program that works in OS units needs nothing more to look right at any scale. A vector icon (chapter *Sprites, fonts and the look*) stays sharp at every scale, whereas a sprite is drawn at its own pixel size.

### A picture of the screen

A test takes a picture of the screen through wimpd's control connection (Volume 1, *Building and testing*), which composes the whole scene to a PNG whatever the display. `SIGUSR1` to the presenter gives the panel's own pixels, as shown, at the panel's resolution.
