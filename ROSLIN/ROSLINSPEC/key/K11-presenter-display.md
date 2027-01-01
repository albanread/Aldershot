# K11 The presenter and the displays

This component turns the screen that wimpd holds into pixels on a panel, and turns the machine's keyboard, mouse and touchpad into input for the [Wimp](../glossary.md#w), the RISC OS window manager that wimpd provides. Inside wimpd it is the compose thread and the display back ends. Outside wimpd it is `roslin-present`, a separate process that shows wimpd's screen with the GPU, and the shared frame loop of the programs that draw GPU layers of their own.

## 1. Purpose

The [high-level design](../01-high-level-design.md#72-how-a-window-reaches-the-screen) describes how a window reaches the screen. This document specifies the last part of that path: how a frame is composed from a scene, how it is handed to a display, and how a display shows it.

The component has three parts:

- The **compose thread** (`wimpd/compose.h`, `wimpd/compose.cpp`). It is wimpd's second thread. It draws each frame from an immutable [scene](../glossary.md#s), drawing only the region that changed.
- The **display back ends** (`wimpd/display.h` and `wimpd/display*.cpp`). A display is where a frame goes: a PNG picture, plain memory, a Linux DRM framebuffer, or a list of layers in shared memory for a presenter. The DRM and layers back ends also read input from Linux evdev devices.
- The **presenter** (`presenter/roslin-present.c`) and the **GPU layer frame loop** (`gfx/gpulayer/`). The presenter is the DRM master of the display card. It maps wimpd's layer list and the windows' surfaces, keeps one GLES texture for each, uploads only what changed, and shows each frame with a page flip. A GPU layer is a set of DMA-BUF buffers that a program renders itself and that the presenter shows with no copy.

The design rule is that nobody waits for anybody. wimpd never blocks on the presenter, and it gives the presenter up after 250 ms without an acknowledgement.

## 2. Scope and context

The component covers these sources:

| Source | What it holds |
|---|---|
| `wimpd/compose.h`, `wimpd/compose.cpp` | The scene's types, surface buffer exchange, the `Composer` that draws a frame, and the compose thread `Screen` |
| `wimpd/display.h`, `wimpd/display.cpp` | The `Display` interface, the `mem` and picture back ends, and the mode tables |
| `wimpd/display_drm.cpp` | The `drm` back end: a KMS dumb buffer |
| `wimpd/screen_layers.h`, `gfx/planes/planes.h` | Programs' GPU buffers shown on the display hardware's own layers, for the `drm` back end on a Raspberry Pi (`docs/SCREEN-LAYERS.md`) |
| `wimpd/display_evdev.cpp`, `wimpd/display_pad.h`, `wimpd/pad_input.h` | Input from evdev devices, and the touchpad rules |
| `wimpd/display_layers.cpp` | The `layers` back end: the layer list for a presenter |
| `wimpd/hourglass.h` | The Hourglass and percentage pictures drawn in place of the pointer |
| `wimpd/hostchan.h`, `wimpd/hostchan.cpp` | The memory shared with our QEMU, for a page that the Mac draws ([M29](../minor/M29-qemu-and-pi.md)) |
| `proto/wimpd_layers.h` | The wire format of the layer list and of a GPU layer's block |
| `proto/wimpd_lens.h`, `proto/wimpd_depth.h`, `proto/wimpd_night.h` | The sums of the magnifier, the colour depth and the night light, for wimpd and the presenter alike |
| `presenter/roslin-present.c`, `presenter/shot.h` | The GPU presenter process and its screenshot file |
| `presenter/late.h` | The late take: when a list is taken before a refresh |
| `presenter/gpuclock.h` | The floor under an Intel graphics processor's clock while a program draws |
| `presenter/glow.h`, `presenter/snow.h`, `presenter/seasons.h` | The red glow of developer mode, and what moves over the backdrop |
| `presenter/present_soft.h` | A stand-in for the card and the page flip, for a test on software GL |
| `gfx/gpulayer/gpulayer.h`, `gfx/gpulayer/gpulayer.c` | The frame loop shared by the GPU helper programs |
| `gfx/gpulayer/gpl_density.h` | How many of the panel's pixels a frame is drawn at, and how frames are paced (`docs/GPU-LAYER.md`) |
| `gfx/gpulayer/gpl_quick.h` | On a Raspberry Pi, a picture that the GPU draws and the processor can read quickly |
| `gfx/gpulayer/gpl_files.h` | The helpers' log and statistics files, and the sweep of stale ones |
| `gfx/gpulayer/gpl_soft.h` | The helper loop on Mesa's software GL, with a stand-in presenter that schedules frames as `roslin-present` does, for machines with no GPU |

The paths in `wimpd/wimpd.cpp` that own the screen, the presenter socket and the GPU layer requests also belong to this component. The rest of that file is specified by [wimpd](K01-wimpd.md).

```mermaid
flowchart LR
    Tasks["Tasks: draw surfaces"]
    Wimp["wimpd Wimp thread: builds scenes"]
    Comp["wimpd compose thread"]
    Disp["Display back end"]
    DRM["drm: KMS dumb buffer"]
    Lay["layers: layer list in shared memory"]
    Pres["roslin-present"]
    Helper["GPU helper program"]
    Panel["Panel"]
    Ev["evdev devices"]
    Tasks -- "surfaces" --> Comp
    Wimp -- "scene" --> Comp
    Comp --> Disp
    Disp --> DRM
    Disp --> Lay
    DRM --> Panel
    Lay --> Pres
    Tasks -- "surfaces" --> Pres
    Helper -- "DMA-BUF buffers" --> Pres
    Pres --> Panel
    Ev -- "keys, pointer, touch" --> Wimp
```

The user sees one of two arrangements. On a machine started with the presenter, wimpd uses the `layers:evdev` display and `roslin-present` shows the screen. Without it, wimpd uses the `drm` display, becomes the DRM master itself, and copies each frame into a dumb buffer on the processor. A Raspberry Pi has this arrangement, and there wimpd shows programs' GPU layers on the display hardware's own layers ([the display's own layers](#812-the-displays-own-layers)). The `mem` and picture back ends serve tests and pictures.

## 3. Responsibilities

The component is responsible for these tasks:

- Composing the screen on a thread of its own from an immutable scene, drawing only the damaged region (`wcomp::Composer::frame()`).
- Exchanging a window's two surface buffers safely between the task, the Wimp thread and the compose thread (`wcomp::Surface::take()`, `begin_read()`, `end_read()`).
- Making PNG pictures of the whole scene for `WD_CTL_SHOT`, with at most 16 waiting (`Screen::shot()`).
- Providing the `Display` interface and its back ends `mem`, picture, `drm` and `layers`.
- Reading evdev input for the `drm` and `layers:evdev` displays: absolute and relative pointers, wheels, keyboards and multi-touch touchpads.
- Offering display modes and changing mode between frames.
- Publishing the layer list: the composed layer and its damage, the window layers, the GPU layers and the pointer.
- Pacing publication against the presenter's acknowledgement, and giving the presenter up after 250 ms.
- Keeping a one-pixel rim of window pixels in the composed layer around every hole, so that a GPU that filters or rounds its samples still shows correct pixels.
- Showing GPU layers on the display's own layers where wimpd has a Raspberry Pi's display itself.
- Serving descriptors to a presenter over `WD_CTL_LAYERS` on a presenter socket of mode 0600.
- Accepting and checking programs' GPU layers (`WD_GPU_LAYER`, `WD_GPU_WAKE`), and making each layer's block and wake pipe.
- In `roslin-present`: becoming DRM master, scaling the desktop to the panel, uploading changed texels, drawing with buffer-age scissoring, page flipping, using the cursor plane, importing GPU layers, darkening the panel, recovering from loss of wimpd or of the display, and writing screenshots.
- In `gfx/gpulayer`: giving each GPU helper program an EGL context on a render node, three or four buffers, the shell's line protocol, frame posting and pacing, and readback when its frames are not shown.

## 4. Requirements

- **K11-R01** The compose thread shall draw a frame only from a scene that does not change after it is made (HLD-R10).
- **K11-R02** The Wimp thread shall never wait for the compose thread, and the compose thread shall wait at most 2 ms for a scene before it draws from the last one (HLD-R10).
- **K11-R03** The compose thread shall start a frame no sooner than 16000 µs after the start of the previous frame, or 4000 µs when a presenter says in `take_at` when it takes its next list.
- **K11-R04** When nothing in the scene, the surfaces or the pointer changes, the compose thread shall compose no frame.
- **K11-R05** An incrementally composed frame shall be identical, pixel for pixel, to the same scene composed whole.
- **K11-R06** wimpd shall read a surface buffer only while it is the front buffer, and shall exchange the buffers only when no reader holds the front one (HLD-R03, HLD-R05).
- **K11-R07** wimpd shall refuse a picture request when 16 pictures are already waiting.
- **K11-R08** While a presenter is attached, wimpd shall publish a new layer list only after the presenter has acknowledged the previous one, or after it has given the presenter up (HLD-R11).
- **K11-R09** wimpd shall give up a presenter that has not acknowledged a list within 250 ms of its publication or of the presenter's attachment, and shall then raise the epoch (HLD-R11).
- **K11-R10** wimpd shall never read a count or an index back from the layer table, which the presenter can write.
- **K11-R11** The composed layer together with the window layers' rectangles and the pointer shall equal wimpd's own picture of the same scene, pixel for pixel.
- **K11-R12** No two window or GPU layers' rectangles shall overlap, and of the desktop's own layers only the pointer shall be blended. The magnifier's layer lies over the others, and what moves over the backdrop is drawn through the composed layer's alpha.
- **K11-R13** The composed layer shall hold correct window pixels in a one-pixel rim inside every hole, at its sides and corners.
- **K11-R14** A window whose own visible region needs more than 16 rectangles, or that is not opaque, shall be composed by wimpd and not shown from its surface.
- **K11-R15** wimpd shall obey only `WD_CTL_LAYERS` on its presenter socket, and only from a peer with wimpd's effective user id or root's (HLD-R12).
- **K11-R16** The presenter socket shall be created with mode 0600 and shall never be open to other users, even for a moment.
- **K11-R17** wimpd shall accept a GPU layer only for a window that the requesting task owns, in one of the four accepted 32-bit formats, or as a film's `YU12` where the display has layers of its own, with checked sizes, stride, offset and box, and with buffers of at least the size the request states.
- **K11-R18** wimpd shall refuse a GPU layer with `WE_NO_GPU` when its display is neither a layers display nor a `drm` display that shows programs' pictures on layers of its own.
- **K11-R19** Only one process shall be DRM master of the display card: `roslin-present` when it runs, and otherwise wimpd's `drm` display (HLD-R19).
- **K11-R20** The presenter shall check the size of every mapping it uses, and every offset into it, before it reads from it.
- **K11-R21** The presenter shall upload to the GPU only the pixels that changed since the texture was last filled, unless the epoch changed, the list marks the whole composed layer changed, or the texture is new.
- **K11-R22** The presenter shall have at most one page flip in flight.
- **K11-R23** The presenter shall keep the last frame on the panel while wimpd is away, and shall attach again when wimpd returns.
- **K11-R24** The presenter shall rebuild its display when the panel's connector disconnects or its preferred size changes, when a flip is not answered within 1000 ms, or when a swap or flip fails.
- **K11-R25** The presenter shall refuse to run on a software renderer.
- **K11-R26** The presenter shall show a GPU layer's newest posted buffer, and shall report the frame shown in the layer's block and wake its futex.
- **K11-R27** A GPU helper shall never draw into a buffer that is posted, shown or queued.
- **K11-R28** A GPU helper whose frames have not been shown for 100 ms shall read its frames back into its page, at most one every 40 ms.
- **K11-R29** The presenter shall create its screenshot file only as a new regular file of mode 0600, and shall not follow a link or open a pipe in its place.
- **K11-R30** A touchpad tap shorter than 180 ms with travel less than a sixtieth of the pad's width shall press SELECT for one finger, MENU for two and ADJUST for three.

## 5. Interfaces provided

### 5.1 The layer list

The layer list is `struct wd_layers` in `proto/wimpd_layers.h`. It lives in a shared memory object of fixed size that wimpd makes once, when the display opens. The composed layer's pixels live in a second shared memory object, made once for the largest desktop among the modes. A presenter maps both.

| Field | Writer | Meaning |
|---|---|---|
| `magic`, `version` | wimpd | `WL_MAGIC` (`0x4C59524C`) and `WL_VERSION` (2) |
| `seq` | wimpd | Odd while wimpd writes the list, even when it has done |
| `frame` | wimpd | The number of lists published |
| `ack` | presenter | The frame of the last list whose pixels the presenter has read |
| `attached` | presenter, and wimpd when it gives up | Non-zero while a presenter runs |
| `epoch` | wimpd | Raised when wimpd gives up a presenter or changes mode |
| `format` | wimpd | The composed layer's and the pointer's format |
| `width`, `height` | wimpd | The screen, in pixels |
| `composed_stride` | wimpd | `width * 4` bytes |
| `surface_width`, `surface_height` | wimpd | The screen size, in pixels, for which every surface was made |
| `full` | wimpd | Non-zero when the whole composed layer is to be taken as changed |
| `ndamage`, `damage[256]` | wimpd | The changed rectangles of the composed layer |
| `nlayers`, `layer[256]` | wimpd | The layers, back to front |
| `nrects`, `rect[4096]` | wimpd | The rectangles that the layers name |
| `pointer` | wimpd | The pointer, with a sequence count of its own |
| `blank` | wimpd | Non-zero when the panel is to be dark |
| `blanked` | presenter | 1 when the presenter has darkened the panel, 0 when it is lit |
| `depth` | wimpd | The colour depth to show the screen in, a `WDEPTH_` number |
| `night` | wimpd | The night light's strength, 0 (off) to 100 |
| `take_at`, `take_flags` | presenter | When the presenter means to take its next list, and whether the pointer is passed on meanwhile (`WL_TAKE_POINTER`). See [pacing](#85-pacing-and-giving-up) |
| `lens_at` | wimpd | The desktop pixel at the middle of the magnifier's picture |
| `panel` | presenter | The panel's size, `width << 16 \| height`, or 0. wimpd's desktop follows it in our QEMU |
| `remote` | wimpd | 0 unless developer mode is on. Then odd, and changed when a remote control request has been obeyed, at most ten times a second |

While `remote` is not 0 the presenter draws a red glow along the panel's four edges (`presenter/glow.h`): faint while the word stands still, bright for 150 ms after it changes, and faint again after another 1.1 s. It draws it after the colour depth and the night tint and before the pointer. A table too short to hold the word has no glow.

A presenter accepts a table at least as long as the offset of `blank`. It uses `blank` and each field after it only when the table's memory holds that field, so that a table without the blanking words leaves the panel lit.

A rectangle (`wl_rect`) is `{x0, y0, x1, y1}` in pixels, with y counting down and with `x1` and `y1` outside the rectangle.

Each layer (`wl_layer`) has a kind:

| Kind | Value | What it shows |
|---|---|---|
| `WL_COMPOSED` | 1 | Layer 0: everything wimpd draws itself, the size of the screen |
| `WL_WINDOW` | 2 | A window's own pixels from one buffer of its surface |
| `WL_GPU` | 3 | A program's GPU buffers, over part of its window |
| `WL_BACKDROP` | 4 | What moves over the backdrop, such as snow or leaves (`docs/SEASONS.md`). It comes directly after layer 0, and its rectangles are where nothing covers the backdrop |
| `WL_LENS` | 5 | A part of the layers below it, enlarged. It is the last layer when there is one |
| `WL_HOST` | 6 | A page that the Mac draws over our QEMU's picture. The presenter draws nothing for it, and writes its place where QEMU reads it just before the flip |

The fields of a layer are these:

| Field | Meaning |
|---|---|
| `kind`, `format`, `id` | The kind, the pixel format, and the window's handle (below `1 << 24`) |
| `box` | Where the layer's pixel (0, 0) lies on the screen, and its extent |
| `rects`, `nrects` | The layer's part of the screen, as an index and a count into `rect[]` |
| `buf`, `w`, `h`, `stride` | A window layer's buffer (0 or 1) and its size and stride |
| `frame`, `base`, `damage` | The task's frame number for that buffer, the frame it changed from, and the box it changed |
| `nbufs`, `offset`, `modifier_hi`, `modifier_lo`, `gen` | A GPU layer's buffer count, offset, DRM modifier, and a generation that changes when the program gives new buffers |

For a window layer, screen pixel (x, y) is surface pixel (x − `box.x0`, y − `box.y0`) of buffer `buf`. For a GPU layer, `format` is a DRM fourcc, `w`, `h` and `stride` are each buffer's, and the buffer's rows run from the bottom up.

For a `WL_LENS` layer the presenter draws the layers below it once more, through a view that enlarges the desktop round the table's `lens_at`, cut to the layer's rectangles. `proto/wimpd_lens.h` has the sums, which wimpd's composer uses too. wimpd writes `lens_at` whenever the place moves, without a new list. The presenter draws a frame when it changes, or when something in the part shown does.

While the list has a `WL_BACKDROP` layer, the composed layer's alpha is a mask: 0 where the backdrop alone was drawn, 255 where something opaque lies over it. The presenter draws the moving things at (255 − alpha) / 255 of their strength, after the composed layer and before the windows, by a clock of its own of at most 30 frames a second. wimpd publishes nothing for these frames.

The formats are `WL_FORMAT_BGRA8888_PREMUL` (1) and `WL_FORMAT_RGBA8888_PREMUL` (2). Both carry premultiplied alpha, and every row runs top first. The composed layer and the pointer are always BGRA in memory. A window layer has the order of Skia's native 32-bit colour type: BGRA on Linux and RGBA in a wimpd built for the Mac host.

The pointer (`wl_pointer`) has `seq`, the image's top left `x` and `y`, the active point `hot_x` and `hot_y`, `shown`, a `shape` count that changes when the picture changes, and a 64 × 64 `image`.

The limits are fixed in the header:

| Constant | Value | Meaning |
|---|---|---|
| `WL_MAX_LAYERS` | 256 | Layers in a list |
| `WL_MAX_RECTS` | 4096 | Rectangles in a list |
| `WL_MAX_DAMAGE` | 256 | Damage rectangles of the composed layer |
| `WL_LAYER_RECTS` | 16 | Rectangles for one window or GPU layer |
| `WL_POINTER_SIZE` | 64 | Pointer image side, pixels |
| `WL_GPU_BUFS` | 4 | Buffers of one GPU layer |
| `WL_GPU_MAX` | 8192 | A GPU buffer's width and height, pixels |
| `WL_GPU_BLOCK` | 4096 | Bytes of a GPU layer's block |

### 5.2 `WD_CTL_LAYERS`

A presenter asks for each descriptor it needs with `WD_CTL_LAYERS`, whose payload is a `wd_handle`. The reply carries one descriptor by `SCM_RIGHTS`, or the error `WE_BAD_HANDLE` when there is none.

| Handle | Descriptor |
|---|---|
| `WL_FD_TABLE` (0) | The layer table's shared memory |
| `WL_FD_COMPOSED` (1) | The composed layer's shared memory |
| `WL_FD_WAKE` (2) | The read end of wimpd's wake pipe |
| `WL_FD_CAPTURE` to `WL_FD_CAPTURE_DONE` (16 to 18) | A picture's request page, its pixels' memory and the write end of the pipe that says it is done |
| `WL_FD_STREAM` (19) | A recording's memory |
| `WL_FD_HOST` (20) | The memory shared with our QEMU, for the places of `WL_HOST` layers |
| A window's handle | That window's surface |
| `WL_FD_GPU(id, 0)` | A GPU layer's block |
| `WL_FD_GPU(id, 1)` | The read end of a GPU layer's wake pipe |
| `WL_FD_GPU(id, 2 + n)` | Buffer n of a GPU layer |

`WL_FD_GPU(id, k)` is `0x40000000 | (k << 24) | id`. wimpd obeys `WD_CTL_LAYERS` on the presenter socket without `--control`. On the ordinary task socket it obeys it only with `--control`, as for every other control request ([wimpd](K01-wimpd.md)).

### 5.3 The presenter socket

`wimpd --presenter PATH` makes a second listening Unix stream socket. On a machine the path is `/run/roslin/wimp/present.sock`. Its properties are these:

- It is created under umask 0177 and then given mode 0600, with a listen backlog of 4.
- It accepts only a peer whose user id is wimpd's effective user id or root's: the presenter is root, and wimpd may be the desktop's user. wimpd closes any other connection at once and counts it as refused.
- Four of wimpd's 256 client places (`PRESENTER_PLACES`) are kept for it, so that tasks cannot fill them.
- It obeys `WD_CTL_LAYERS` only. Every other request, `WD_INITIALISE` included, has the reply `WE_NO_CONTROL`.

### 5.4 GPU layer requests

A task gives a window a GPU layer with `WD_GPU_LAYER` (54). The request is a `wd_gpu_layer` and up to four DMA-BUF descriptors.

| Field | Meaning |
|---|---|
| `handle` | The window, which the task must own |
| `box` | Where the buffers are shown, in [OS units](../glossary.md#o) in work-area coordinates |
| `flags` | `WG_PINNED` (1): the box is measured from the visible area's top left and does not scroll. `WG_HOST` (2), with no buffers: a page that the Mac draws in our QEMU, whose number is in `modifier_lo` |
| `nbufs` | The number of buffers, 0 to 4. Zero without `WG_HOST` removes the layer |
| `w`, `h`, `format`, `stride`, `offset` | Each buffer's size, DRM fourcc, stride and offset |
| `modifier_hi`, `modifier_lo` | The DRM format modifier |

The reply carries the descriptor of the layer's block. `WD_GPU_WAKE` (55) returns the write end of the layer's wake pipe. The errors are `WE_BAD_REQUEST`, `WE_BAD_HANDLE`, `WE_NOT_OWNER`, `WE_NO_GPU` and `WE_NO_ROOM`. Programs make the request through `wimp_gpu_layer()` in [the Wimp client](K03-libriscos-wimp.md). The format `YU12`, a film's own Y, Cb and Cr with the top row first, is accepted only where the display has layers of its own.

### 5.5 A GPU layer's block

The block (`wl_gpu_block`) is 4096 bytes of shared memory between a rendering program and the presenter.

| Word | Writer | Meaning |
|---|---|---|
| `magic` | wimpd, once | `WL_GPU_MAGIC` (`0x55504C47`) |
| `posted` | the program | `(frame << 4) \| buffer` of the newest frame |
| `shown` | the presenter | The frame last put on the panel, in the same form. It is a futex |
| `flips` | the presenter | The count of frames on the panel with this layer in them |

`WL_GPU_FRAME(v)` is `v >> 4` and `WL_GPU_BUF(v)` is `v & 15`. One store carries both the frame and the buffer.

### 5.6 The `Display` interface

`Display` (`wimpd/display.h`) is the C++ interface between the compose thread and a back end.

| Member | Purpose |
|---|---|
| `w`, `h` | The desktop size in pixels |
| `modes`, `mode`, `panel_w`, `panel_h` | The modes offered, the current mode and the panel size |
| `set_mode()` | Changes mode between frames |
| `input_size()` | Tells the input reader the new desktop size |
| `frame_memory()` | Gives memory to compose into, or null for the composer's own |
| `direct()` | True when windows' pixels and the pointer are shown by someone else |
| `ready()` | False while the back end cannot take a frame |
| `compose_at()`, `pace()`, `watch()` | When to begin the next frame, the least time between frames, and a call about every millisecond while a frame waits |
| `show()` | Shows a composed frame |
| `pointer()` | Shows a pointer change alone |
| `input_fds()`, `read_input()`, `rescan()` | The input descriptors and their reading |
| `layers_fd()` | A layer list descriptor, or −1 |
| `planes()`, `plane_frames()`, `plane_lit()` | True when programs' pictures are shown on the display's own layers, how many frames those have shown, and whether a given one is seen |
| `host_pages()` | True when a page can be drawn by the Mac outside our QEMU |
| `panel_told()` | The panel's size as the presenter gave it, or 0 |
| `set_depth()`, `set_night()`, `set_remote()` | The colour depth, the night light and the glow of developer mode |
| `capture()` and the calls beside it | A picture or a recording of the screen ([M30](../minor/M30-capture.md)) |
| `blank()` | Darkens or lights the panel. It returns 0 when it cannot, 1 when it set DPMS, and 2 when it asked the presenter |

`show()` and `pointer()` receive a `DisplayFrame`:

| Field | Meaning |
|---|---|
| `pixels` | The composed screen, 32 bits a pixel, BGRA in memory |
| `rects`, `nrects` | The parts that changed since the last frame shown |
| `scene`, `cursor` | The scene and the pointer, for a back end that takes layers |
| `fronts` | Each layer's front buffer, held until `show()` returns |
| `direct` | For each window, the part of the screen that is its own pixels and was not composed (its hole) |
| `seen` | For each window with a GPU layer, the part of its work area that nothing lies in front of |
| `pointer`, `hot_x`, `hot_y` | The pointer's picture and its active point |

The functions that make displays and modes are these:

| Function | Purpose |
|---|---|
| `open_display(spec, err, w, h, pw, ph)` | Opens a display from a specification: `drm`, `drm:/dev/dri/cardN`, `mem`, `layers` or `layers:evdev`. `w` and `h` are the desktop and `pw` and `ph` the panel |
| `open_drm_display()`, `open_layers_display()` | Open the `drm` and layers back ends directly |
| `open_picture(path, ok)` | Opens a picture display that writes the whole scene as a PNG file |
| `open_evdev(w, h)` | Opens the evdev reader (`EvdevInput`) for a pointer range of `w × h`, or returns null where there is no evdev |
| `looks_like_modes(pw, ph, scale0)` | The modes for a panel whose hardware mode never changes ([modes](#76-modes)) |
| `largest_desktop()` | The largest desktop among the modes, for which surfaces and the composed layer are made |
| `mode_for(modes, w, h, scale)` | The mode whose desktop is `w × h`, preferring `scale`. It makes one and adds it to the front of the list when there is none |

### 5.7 `InputSink`

The input readers report to an `InputSink`, which wimpd implements:

| Call | Meaning |
|---|---|
| `pointer_px(x, y)` | The pointer, in pixels from the top left |
| `buttons(b)` | The buttons held: 4 SELECT, 2 MENU, 1 ADJUST. These are RISC OS's names for the left, middle and right mouse buttons |
| `key(code)` | A RISC OS key code |
| `modifiers(m)` | 1 Shift, 2 Ctrl, 4 Alt |
| `hold(key, down)` | An internal key number pressed or released. The internal key number is the one RISC OS's `INKEY(-n)` tests as n − 1 |
| `scroll(dx, dy)` | A scroll in [OS units](../glossary.md#o), with `dy` positive towards the top of the window's [work area](../glossary.md#w) |

### 5.8 `wcomp::Screen`

The Wimp thread drives the compose thread through `Screen` (`wimpd/compose.h`):

| Call | Purpose |
|---|---|
| `changed()` | The scene has changed |
| `presented()` | A surface has a new frame |
| `cursor()` | The pointer has changed |
| `give()` | Hands over a scene, or null when nothing changed |
| `shot()` | Queues a picture. It returns false when 16 are waiting |
| `set_mode()`, `mode_failed()` | Asks for a mode change, and learns of its failure |
| `notify_fd()`, `notified()` | The pipe that wakes the Wimp thread, and what it was woken for |

### 5.9 The presenter's command line and signals

`roslin-present SOCKET [--log FILE] [--shot FILE] [--pid FILE] [--card N]` attaches to wimpd's presenter socket and shows its screen. `roslin-present --mode [--card N]` prints `WIDTH HEIGHT HZ` of the panel and ends, with a socket or without. Any argument that does not begin with `-` is the socket, and the last one counts. An unknown option is ignored.

| Exit status | When |
|---|---|
| 0 | On SIGTERM or SIGINT, or when `poll()` fails with an error other than `EINTR` |
| 1 | No display after about 5 s at start, a software renderer, a shader that fails to compile or link, a refusal of `drmModeAddFB2()`, or `--mode` with no card that has a panel |
| 2 | Wrong usage: no socket path and no `--mode` |

| Signal | Effect |
|---|---|
| SIGUSR1 | Reads back the next frame and writes a binary PPM (P6) of the panel, pointer included, to `--shot` or `/run/roslin/present-shot.ppm` |
| SIGUSR2 | Rebuilds the display |
| SIGTERM, SIGINT | Lights the panel if it is dark, clears `attached`, hides the cursor, drops DRM master, removes the pid file, puts a graphics clock it held back, and ends |
| SIGPIPE | Ignored |

The presenter writes a timing line to its log once a second while it shows frames. The line gives the frames and lists, the upload time a list and the longest, the megapixels uploaded, the draw, swap and flip time a frame, the GPU layer frames, how many of them had nothing under them drawn, and the share of the panel drawn. A message identical to the last is not repeated.

### 5.10 The GPU helper library

`gfx/gpulayer/gpulayer.h` is the API of the GPU helper programs, which [ROSAPPS](K14-rosapps.md) starts in the [Mesa root](../glossary.md#m): `roslin-tower-gl`, `roslin-scene-gl`, `roslin-tiles-gl`, `roslin-film-gl`, `roslin-glass-gl` (`!Terminal`'s old screens) and one for each of the 3D games. `tools/build-gl-presenters.sh` lists them all.

| Function | Purpose |
|---|---|
| `gpl_start(name, why, len)` | Sets up EGL, the files and the shared page. It fails with a reason |
| `gpl_buffer(&len)` | The engine's shared buffer on descriptor 4 |
| `gpl_run(draw, note)` | Runs the frame loop until `quit` |
| `gpl_dense(most)`, `gpl_dense_late()`, `gpl_dense_own()` | Let frames be drawn at the panel's pixels, and say who lowers that when they take too long |
| `gpl_early()`, `gpl_steady()` | Let the next frame be prepared while this one is drawn, and on a Raspberry Pi show one at every second refresh |
| `gpl_cost(&w)`, `gpl_took()`, `gpl_late_ms()` | What the last frame cost, and what a late one is |
| `gpl_film(f)` | Gives frames as a film's own Y, Cb and Cr, on a Raspberry Pi |
| `gpl_log(fmt, ...)` | Writes to the program's log |
| `gpl_say(line)` | Sends a line to the shell |

A `gpl_draw_fn(args, w, h)` draws into the bound framebuffer, with rows bottom up, and returns 1 when it drew.

The helper and its shell exchange text lines on descriptor 3:

| Direction | Line | Meaning |
|---|---|---|
| shell to helper | `page W H`, `page W H X Y PW` | The page size, or a part of a wider page |
| shell to helper | `density N`, `density N fixed` | The panel has N/1000 pixels to one of the page's, each way |
| shell to helper | `gpu on` | The GPU layer is accepted. The block and wake descriptors come with it |
| shell to helper | `gpu off WHY` | No GPU layer. The helper reads every frame back |
| shell to helper | `draw ARGS`, `check`, `quit` | Draw a frame, compare with the [twin](../glossary.md#t), end |
| helper to shell | `ready RENDERER`, `nogpu WHY` | Start-up succeeded or failed |
| helper to shell | `gpu N W H FOURCC STRIDE OFFSET MODHI MODLO` | N DMA-BUF descriptors follow. `gpu 0` means none could be made |
| helper to shell | `drawn` | A frame was read back into the page, to be shown |
| helper to shell | `redrawn` | The last frame was read back again, as the buffers are made another size. The engine is told nothing |
| helper to shell | `posted` | A frame is on the panel, was passed over for a newer one, or there was nothing to draw. The engine may then make its next frame |
| helper to shell | `checked NOTE ARGS` | A checked frame was read back. NOTE says what it was drawn from, or `-` |

Descriptor 4 is the engine's buffer. The page's RGBA pixels start at byte 60.

Each helper writes `/tmp/NAME.PID.log` and `/tmp/NAME.PID.stat` inside the Mesa root. The stat line is rewritten once a second with frames a second, frames asked for, shown, read back and passed over, milliseconds a frame, the size, the render node, and the GPU layer's state.

### 5.11 The frame self-check

`wimpd --check-frames` compares each incrementally composed frame with the scene composed whole. The first failure writes `frame-composed.png` and `frame-whole.png` into `$ROSLIN_CHECK_DIR`. The counts appear in wimpd's statistics as `checked` and `check_fail`.

## 6. Interfaces required

| From | What |
|---|---|
| [wimpd](K01-wimpd.md) | The scene snapshot (`Server::snapshot()`), the window stack, menus, caret, drags and pointer state, the main poll loop, the blanker (`wimpd/blanker.h`) and `WD_MODE` |
| [the Wimp protocol](K02-wimp-protocol.md) | The wire helpers in `proto/wire.h` (`shm_make()`, `shm_map()`, `pipe_cloexec()`, `now_us()`), packet framing, the `wd_surface` layout and its exchange protocol |
| [the Wimp client](K03-libriscos-wimp.md) | The task side that draws surfaces and marks them pending, and `wimp_gpu_layer()` |
| [the look](K10-gfx-look.md) | `rolook::Look` for furniture, caret, fills and outlines, and `rosprite` for backdrop tiles, the Wimp's pointer sprites and the pool |
| [roslin-init](K12-init.md) | The choice of card and panel mode, `ROSLIN_DRM_SCALE`, wimpd's display arguments, the Mesa root, and starting and watching the presenter |
| [ROSAPPS](K14-rosapps.md) | Starting the GPU helpers, passing their buffers to wimpd and relaying `gpu on` |
| [build and test](K20-build-test.md) | The library sources in the `Makefile`, `tools/build-present.sh`, `tools/build-gl-presenters.sh` and the suites |
| Skia | `SkRegion`, `SkIRect`, `SkBitmap`, `SkCanvas`, `SkImage`, `SkPixmap` and `SkPngEncoder` |
| Linux | DRM and KMS ioctls, evdev, inotify, timerfd, futex, memfd shared memory, `SCM_RIGHTS`, `/sys/class/backlight` and `/sys/class/drm` |
| Mesa and libdrm in the Mesa root | libgbm, libEGL with `EGL_EXT_buffer_age`, `EGL_EXT_image_dma_buf_import` and `EGL_KHR_surfaceless_context`, GLES 3, `xf86drm` and `xf86drmMode`, glibc 2.38 or later |

## 7. Data structures

### 7.1 The surface

A surface is a window's shared memory ([the Wimp protocol](K02-wimp-protocol.md#7-data-structures)). It has a 4096-byte header (`WD_SURF_HEADER`) and two pixel buffers.

| Field | Meaning |
|---|---|
| `state` | Bit 0 is the front buffer. `WD_SURF_PENDING` (2) means the other buffer holds a finished frame |
| `buf[2]` | Each buffer's `w`, `h`, `frame` and `stride` |
| `shown` | The frame wimpd last read |
| `damage[2]` | Each buffer's `base` frame and changed `box` |

`wd_surface_size(sw, sh)` is `4096 + 2 * (sw/2) * (sh/2) * 4` bytes, with `sw` and `sh` in OS units. Buffer b starts at `4096 + b * (sw/2) * (sh/2) * 4`. Surfaces are made for the largest mode. The table's `surface_width` and `surface_height` give that size in pixels, and a presenter doubles them to get OS units.

The **front buffer** is the one wimpd reads. The task draws into the other. `frame` is the task's redraw count for a buffer, `base` is the frame it changed from, and `damage` is the box it changed, in surface pixels.

### 7.2 The scene and its layers

A scene (`wcomp::Scene`) describes the screen's layers back to front. The Wimp thread builds it and never changes it afterwards. It is passed as a `shared_ptr`. Each `wcomp::Layer` carries a window's look (its visible area `vis` and scroll offsets `scx`, `scy`), its surface, and its GPU layer if it has one. A `wcomp::GpuLayer` holds the request (`def`), its generation, its buffer descriptors, its block descriptor and its wake pipe.

### 7.3 The composer's regions

For a direct display the composer works out these regions on each frame:

| Region | Meaning |
|---|---|
| `direct_[j]` | Window j's own visible pixels, minus everything in front and minus the Wimp caret. This is a **hole**: wimpd does not compose it |
| `seen_work_[j]` | Window j's visible work area, minus the outlines (not the shadows) of windows in front. A GPU layer is shown within it |
| `holes_` | The union of all holes |
| rim | The hole pixels that touch a composed pixel at a side or a corner |

A window qualifies for a hole only when it is opaque and its task has drawn a frame. A window whose work-area colour is 255 (the area is not cleared) is never opaque. A hole covers the work area only as far as the task's frame reaches. Each hole, and each GPU layer's region, has at most `WL_LAYER_RECTS` (16) rectangles, and all of them together at most `WL_MAX_RECTS`. A hole that would need more is left empty and composed, and a GPU layer region that would need more is not shown. When the listed layers would exceed `WL_MAX_LAYERS`, the composer makes no holes and composes everything.

### 7.4 Coordinates

RISC OS coordinates are [OS units](../glossary.md#o), with y counting up and two units to a pixel. The composer converts a box to pixels with `px_rect()`, which rounds outwards:

`px_rect(b, sh) = (b.x0 >> 1, (sh − b.y1) >> 1, (b.x1 + 1) >> 1, (sh − b.y0 + 1) >> 1)`

A window layer's box starts at `(vis.x0 / 2, (sh − vis.y1) / 2)`. The pointer's image starts at `(cursor.x / 2 − hot_x, (sh − 2 − cursor.y) / 2 − hot_y)`.

### 7.5 The pointer picture

The composer makes the pointer picture as a 64 × 64 BGRA bitmap (`MAX_POINTER`). For a palette-less 2-bit pointer sprite, colours 1 to 3 are `0xFFFF0000`, `0x99000000` and `0x0000FF00` in RISC OS's `&BBGGRR00` form. The Hourglass and its percentage come from `wimpd/hourglass.h`: six frames (0 to 5) of 24 × 20 pixels with the active point at (12, 10), and a 24 × 9 percentage (0 to 99) at row 21. The shape cache is cleared when it reaches 64 entries.

### 7.6 Modes

A `DisplayMode` is a resolution of `w × h` display pixels at a whole-number scale. The desktop is `w / scale × h / scale`.

- The layers and `mem` displays offer `looks_like_modes()`: the widths 800, 1024, 1152, 1280, 1366, 1440, 1600, 1680, 1920, 2048, 2304, 2560, 2880, 3072, 3200, 3840, 4096 and 5120 that are below the panel's width, each with the panel's aspect, its height rounded and made even and kept when at least 480, plus the panel itself. Each is offered at scale 1 and 2 when the desktop is at least 640 × 480.
- The `drm` display offers the connector's modes: at most the preferred size, at least 640 × 480, one for each resolution (the preferred one, else the highest refresh), at most 24, sorted by area. Each is offered at scale 1 and 2 when the desktop is at least 640 × 480, plus the native mode at its first scale. When the native mode would only double the desktop's pixels and the connector has a mode of the desktop's own size that is quicker, that mode is used, for the same picture with less copying. `DrmDisplay::set_mode()` accepts scales 1 to 4.
- The layers display's native mode is the panel at a first scale of the panel's width divided by the desktop's, rounded. The `mem` display's is its size at scale 1.
- Without a display, wimpd makes up modes from a panel at least 1920 pixels wide with the desktop's shape.

### 7.7 The presenter's tables

| Table | Size | Contents |
|---|---|---|
| `g_win` | 256 | For each window: its id (0 means free), mapping, size, texture, texture size, frame and a seen mark |
| `g_gpu` | 16 (`MAX_GPU`) | For each GPU layer: id, generation, block, wake, buffer count, size, EGL images and textures, the frame drawn and the frame in flight |

### 7.8 Statistics

The compose thread keeps `wcomp::Stats`, reported by `WD_CTL_STATS`: `swaps`, `composes`, `compose_us`, `frames`, `frame_us`, `frame_us_max` (reset on read), `frame_px`, `checked`, `check_fail`, `cpu_us` (the compose thread's own processor time) and `scenes`.

## 8. Behaviour

### 8.1 The compose thread's frame cycle

`Screen::run()` repeats these steps:

1. It waits on its condition variable until it is told to quit, a picture is queued, or a display exists and the scene, a surface or the pointer has changed.
2. It serves a queued picture first. It composes the whole scene into a bitmap, writes the PNG through a picture display, records the result and wakes the Wimp thread.
3. It waits until the display's `pace()` has passed since the start of the last frame: 16000 µs, or 4000 µs when a presenter says when it takes its lists.
4. It calls `display->ready()` with its lock released. If the display is not ready, it waits 500 µs and starts again.
5. If a mode change is due, it calls `display->set_mode()`. On failure it records the failure and wakes the Wimp thread.
6. If the scene changed, it asks the Wimp thread for a scene through the notify pipe and waits at most 2 ms. Without an answer it draws from the last scene and asks again at the next frame.
7. It takes the scene and the pointer, and calls `Composer::frame()` only if the scene is the display's size.
8. If an icon animation is still running, it marks a surface change so that another frame follows.

```mermaid
sequenceDiagram
    participant W as Wimp thread
    participant C as Compose thread
    participant D as Display
    W->>C: changed()
    C->>C: wait for 16 ms since the last frame
    C->>D: ready()
    D-->>C: true
    C->>W: wake on the notify pipe
    W->>C: give(snapshot) or give(null)
    C->>C: Composer::frame()
    C->>D: show(frame) or pointer(frame)
```

On the Wimp thread, a dirty scene leads to `screen->changed()`. When the notify pipe is readable, the Wimp thread checks for a failed mode change and returns to the mode the display kept. It then calls `screen->notified()` and, if a scene is wanted, gives a fresh snapshot or null. It sends the replies to finished picture requests. On `WD_REDRAW_DONE` it calls `Surface::take()` and `screen->presented()`. A pointer change calls `screen->cursor()`.

### 8.2 Composing a frame

`Composer::frame()` takes these steps:

1. `play()` works out which animated icons show a frame other than their look's own.
2. `sync_look()` reloads the theme after a theme change, adds new icon sprites and tasks' sprite areas to the pool, rereads the backdrop tile when it changes, and reads the Wimp's pointer sprites once. A global change forces the whole screen.
3. The frame buffer is made the screen's size, in the display's `frame_memory()` when it gives some.
4. A change of screen size, backdrop colour or layout, or of the pointer flag forces the whole screen.
5. `hold()` calls `begin_read()` on every layer's surface, so that the front buffers stay fixed for the frame.
6. `damage()` works out the changed region. It matches layer ids between the old and new scenes, and adds the old and new bounds of changed layers. It adds a task's damage box only when the box's base equals the frame last shown, and otherwise the whole window. It adds pool sprite changes, animated icons, the drag, the caret, and the pointer when it is drawn in the frame.
7. For a direct display, it works out the holes, the GPU layer regions and the rim ([the composer's regions](#73-the-composers-regions)). If the holes or the GPU layers changed, what stopped being a hole is added to the damage. The holes are then taken out of the damage, except for the rim pixels that are due.
8. If anything changed, it paints the damage: the backdrop colour and tile, the layers back to front, the drag, and the pointer unless the display is direct. It then copies the rim pixels from each window's front buffer. It collects the changed rectangles, collapsed to one bounding box when there are more than 64. With `--check-frames` it compares the frame with a whole repaint. It calls `display->show()`.
9. Otherwise, if the display is direct and only the pointer changed, it calls `display->pointer()`.
10. `release()` calls `end_read()` on the surfaces.

### 8.3 The surface exchange

`wcomp::Surface` exchanges the two buffers by compare-and-swap on the state word, under a mutex of the surface's own that is held only for the exchange.

1. `swap_locked()` exchanges while `WD_SURF_PENDING` is set: it sets the state to the other front buffer with pending cleared, and counts the exchange.
2. `take()` runs on the Wimp thread on `WD_REDRAW_DONE`. It exchanges only when there are no readers.
3. `begin_read()` exchanges if there are no readers, then counts one more reader. It reads the front buffer's `frame`, `w`, `h` and `stride` once, and checks them: `frame` is not 0, `w` and `h` are positive, `stride * h` fits one buffer, and `w * 4` is at most `stride`. It writes `shown` and reads the buffer's damage, clipped to `w × h`.
4. `end_read()` counts one reader fewer. At zero it takes in any frame finished meanwhile.

```mermaid
stateDiagram-v2
    [*] --> Front0
    Front0 --> Front0Pending : task finishes buffer 1
    Front0Pending --> Front1 : exchange with no readers
    Front1 --> Front1Pending : task finishes buffer 0
    Front1Pending --> Front0 : exchange with no readers
    Front0Pending --> Front0 : task takes buffer 1 back to redraw
    Front1Pending --> Front1 : task takes buffer 0 back to redraw
```

A task that starts a redraw while its finished frame is still pending clears `WD_SURF_PENDING` and draws into that buffer again, because wimpd never showed it. The compare-and-swap in `swap_locked()` then fails, and wimpd keeps the front buffer it has.

### 8.4 Publishing a layer list

`LayersDisplay::show()` publishes a list:

1. It adds the frame's rectangles to the damage not yet acknowledged. A region of more than 256 parts marks the whole layer changed.
2. It makes `seq` odd, then writes the size, the stride and `full`.
3. It writes the damage rectangles unless the whole layer changed.
4. It writes layer 0, the composed layer, with the box `0, 0, w, h`.
5. For each scene layer with a usable front buffer it writes a window layer, with the window's hole as its rectangles. It calls `begin_read()` on the surface again and holds it until the list is acknowledged, so the task keeps drawing into the other buffer.
6. After each window that has a GPU layer, it writes the GPU layer when the layer's box meets the window's `seen_work_` region ([GPU layers end to end](#87-gpu-layers-end-to-end)). It does so even when the window itself has no usable front buffer.
7. It writes the counts from its own locals, writes the pointer, sets `frame` to its own count, makes `seq` even, records the time and writes a byte to the wake pipe.

A pointer change alone is written by `write_pointer()` under the pointer's own sequence count, and wakes the presenter.

### 8.5 Pacing and giving up

`LayersDisplay::ready()` decides whether the next list may be published:

1. With nothing held and nothing published, it returns true.
2. It reads `attached`. When a presenter newly attaches, its 250 ms start from that moment.
3. If a presenter is attached and `ack` differs from the last frame, it returns false until 250000 µs have passed since the later of the publication and the attachment. It then clears `attached`, raises `epoch` and marks the whole composed layer changed.
4. If `ack` equals the last frame, it clears the collected damage.
5. It releases the held surfaces and GPU layers and returns true.

`compose_at()` then says when to begin the list. A presenter that knows its panel's refresh stores in `take_at` when it will take the next one, as the low 32 bits of the clock in microseconds. wimpd begins before that by the longest time a list has lately taken to make and 1 ms, 2 to 6 ms in all. A time that is past, or more than 50 ms off, means at once. A `take_at` of 0 leaves wimpd to learn the presenter's rhythm from its takes.

```mermaid
stateDiagram-v2
    [*] --> NotAttached
    NotAttached --> Attached : presenter sets attached
    Attached --> AckPending : list published
    AckPending --> Attached : ack equals frame
    AckPending --> NotAttached : 250 ms without ack#58; epoch plus 1
```

### 8.6 The presenter

#### Start-up

1. It parses its arguments and installs its signal handlers. With `--mode` it opens the card, prints the mode and ends.
2. It writes its pid file.
3. It attaches to wimpd, retrying every 250 ms for as long as it takes. It connects to the socket and asks for the table, the composed layer and the wake. It maps the table read and write, and refuses a table whose memory is shorter than the offset of `blank`. It checks the magic, the version, a positive size and `composed_stride == width * 4`. It maps the composed layer read-only only if its size is at least `width * height * 4`. It makes the wake non-blocking and sets `attached` to 1.
4. It makes the display, trying every 250 ms for about 5 s (21 tries), and otherwise ends with status 1:
   - When `/dev/dri` has neither `card0` nor `card1`, nor BOX's `.rosgd-present`, it mounts a tmpfs on `/dev/dri` once (`nosuid`, mode 0755) and makes the device nodes `card0` to `card7` and `renderD128` to `renderD135` in it, with mode 0600, from the numbers in `/sys/class/drm`.
   - It opens the first of `card0` to `card7` (only card N with `--card N`) that has a connector listing modes and a CRTC that one of the connector's encoders can use. A connected connector is preferred, and otherwise the first connector that lists modes is used, because a sleeping panel still lists its modes. It takes the connector's preferred mode, else the largest; if that runs at under 50 Hz, it takes the largest mode of 50 Hz or more that goes into it a whole number of times each way (a 4K panel the link carries at 30 Hz is driven at 1920 x 1080 at 60 Hz, which halves a change's time to the panel and lets the pointer fit the cursor plane).
   - It becomes DRM master. If another process is master, the try fails.
   - It sets up GBM, EGL and a GLES 3 context, with a GBM surface the panel's size for scan-out and rendering. It ends if the renderer is `llvmpipe` or `softpipe`.
   - It builds one shader program and a unit quad.
5. It uses the buffer age when EGL offers `EGL_EXT_buffer_age` and `ROSLIN_PRESENT_WHOLE` is not set.
6. It works out the **scale**, the panel pixels to a desktop pixel along a side: the smaller of `panel_w / dw` and `panel_h / dh`, rounded down to a whole number when it is less than 0.02 above it. A whole scale gives exact squares with nearest sampling. Any other scale uses linear filtering. The desktop is centred on the panel.
7. It uses the hardware cursor plane when the scale is whole and `64 * scale` fits the card's cursor size. The plane's buffer has the size that the card gives for its cursor, because some displays show no other size. If the plane refuses the picture, the pointer is drawn in the frame from then on.

#### The main loop

```mermaid
flowchart TD
    A["poll: wake, card, GPU wakes"] --> B{"wimpd gone?"}
    B -- yes --> C["light panel, detach, keep last frame"]
    B -- no --> D["drain wakes, apply blanking"]
    D --> E["take pointer, move cursor plane"]
    E --> F{"flip in flight?"}
    F -- yes --> A
    F -- no --> G{"new list?"}
    G -- yes --> H["take_list, upload_list, ack"]
    G -- no --> I{"anything to draw?"}
    H --> I
    I -- yes --> J["draw, swap, page flip"]
    I -- no --> A
    J --> A
    C --> A
```

Each pass of the loop does this:

1. Without wimpd, it tries to attach every 250 ms. A new desktop size marks the display for a rebuild.
2. It rebuilds the display when marked, or once a second while it has wimpd and no display. Every 2 s, when no flip is in flight, and at once after a uevent with `HOTPLUG=1`, it checks that the connector is still connected with the same preferred size. After each rebuild it writes the panel's size in the layers table's `panel` word, for wimpd in our QEMU ([M29](../minor/M29-qemu-and-pi.md)). A flip not answered in 1000 ms also means a rebuild.
3. It polls the wake, the card, the kernel's uevents and up to 16 GPU wakes, for 250 ms, or 100 ms without wimpd or a display. The sleep is shorter when a frame of the moving backdrop, of the glow, of a recording or one held back is due.
4. A readable card delivers the flip event. The handler releases the old buffer and reports GPU frames shown.
5. A hang-up on the wake means wimpd has gone. It lights the panel if dark, logs that the last frame stays, and detaches.
6. It drains the wake and the GPU wakes. When no flip is in flight, it applies a change of `blank` ([blanking](#89-blanking)). Lighting the panel marks the whole desktop for the next frame.
7. It takes the magnifier's place, and the pointer under its sequence count, with up to 2000 tries. Unless the panel is dark, it moves the cursor plane at once. A pointer not on the plane needs a frame, and so does a screenshot asked for by SIGUSR1.
8. With a flip in flight it goes round again. It also goes round again while the next refresh is still some way off (the late take, `presenter/late.h`): the list is taken 5 to 6 ms before a refresh, or earlier on a GPU that was found to need it, so that what is shown is as new as it can be. The sleep of step 3 ends then. Nothing is held back after a rest, or while a program draws frames of its own.
9. If wimpd cleared `attached`, it sets it again and forgets the epoch, so that a full upload follows.
10. If the table's frame differs from the last one taken, it takes the list with `take_list()`: a sequence-counted copy of the table, with up to 2000 tries 50 µs apart, accepted with 1 to 256 layers. A list of another size makes it detach and attach again. Otherwise it uploads the list and acknowledges it.
11. It retries windows whose surfaces it could not map, for up to 40 passes.
12. Unless the panel is dark or nothing changed, it draws, writes a screenshot after SIGUSR1, swaps, and flips. The first frame after the display is made is always drawn. It is put on with `drmModeSetCrtc()`, which brings no event, so the presenter reports its GPU frames shown at once. Later frames use `drmModePageFlip()` with an event.
13. A failed `eglSwapBuffers()`, a `GL_OUT_OF_MEMORY` error or a failed flip marks the display for a rebuild.

#### Uploading a list

`upload_list()` takes these steps:

1. It hashes the layers and rectangles with 64-bit FNV-1a. On a first upload, a changed epoch, `full`, or a changed hash the damage is the whole desktop. Otherwise it is the union of the list's damage.
2. It uploads the composed layer whole or by its damage rectangles, keeping only rectangles inside the layer, with its own stride.
3. For each window layer with rectangles, a buffer of 0 or 1, and a stride and height that fit one buffer, it maps the window's surface if it has not, and checks the buffer's end against the mapping. It remakes the texture on a size change. When the frame changed, it adds the rectangles to the damage. It uploads only the damage box when the texture holds the frame named as the base, and the whole buffer otherwise.
4. For each GPU layer with rectangles it imports the buffers, once for each generation.
5. It calls `glFlush()` and then stores `ack` with release order.
6. It drops windows and GPU layers that the list does not name.

#### Drawing

1. It adds to the damage the rectangles of GPU layers whose posted word differs from the one drawn, and the pointer's old and new boxes when it is drawn in the frame and moved or changed.
2. It works out the scissor. The buffer age says how many earlier frames' damage to add, from a history of 4. An unknown age or one above 4 draws the whole panel. The scissor is the union in panel pixels with a 2-pixel margin. With no damage it draws one pixel.
3. If the whole scissor lies inside one rectangle of a GPU layer that has posted a frame, it draws nothing under that layer.
4. Otherwise it clears to black, draws the composed texture over the desktop without blending, and draws each window's rectangles from its texture.
5. It draws each GPU layer from its newest posted buffer. A buffer index out of range draws the last valid one. It samples linearly when the scale is not whole or the box differs from the buffer's size, and flips the rows.
6. For any colour depth but 16 million, and for the night light, the frame is drawn into a texture of the panel's size, and a last pass draws it on the panel.
7. It blends the pointer, if it is drawn in the frame, with `GL_ONE, GL_ONE_MINUS_SRC_ALPHA`.

#### The graphics processor's clock

An Intel graphics processor lowers its clock when a frame leaves it time to spare, and the next heavy frame is then late. While programs' own frames come at 40 a second or more, the presenter holds the least clock (`gt_min_freq_mhz`) at 92 hundredths of the greatest, in steps of 50 MHz. It lets go when fewer than 25 come in a second, on battery, or when the heat guard's reading is over 85 °C, missing or more than 10 s old. After heat it waits for 75 °C. The machine's own value is written in `/run/roslin/gpu-clock` before the floor is set, so that the next presenter can put it back if this one is killed. A graphics processor with no such file is left alone.

#### Pictures and recordings

A picture and a recording's frame are drawn by the same code as the panel's, into a texture of the size asked for. They have the GPU layers in them, and no pointer unless it was asked for. The presenter begins only from the list the request names, or a later one, so that a frame from before a window closed is never given.

A picture is read back at once. A recording's frame is read into a pixel buffer, and its bytes are copied to the recording's memory at a later turn, when a fence says that the GPU has finished. Nothing waits for the GPU. When wimpd clears `stream_on`, frames that are still on their way are dropped.

#### Its lifecycle

```mermaid
stateDiagram-v2
    [*] --> Waiting
    Waiting --> Attached : attach succeeds
    Attached --> Running : display up
    Attached --> [*] : no display in 5 s#58; status 1
    Running --> Detached : wimpd gone
    Detached --> Running : attach again
    Running --> Rebuilding : panel changed, flip lost, swap failed, SIGUSR2
    Rebuilding --> Running : display up, tried once a second
    Running --> Dark : blank set
    Dark --> Running : blank cleared
    Running --> [*] : SIGTERM
```

`display_down()` forgets all textures and GPU imports but keeps the window mappings. Closing the card frees the cursor buffer and gives up DRM master.

### 8.7 GPU layers end to end

```mermaid
sequenceDiagram
    participant H as GPU helper
    participant S as ROSAPPS shell
    participant W as wimpd
    participant P as Presenter
    H->>S: gpu N W H FOURCC ... with DMA-BUFs
    S->>W: WD_GPU_LAYER
    W-->>S: block descriptor
    S->>W: WD_GPU_WAKE
    S->>H: gpu on, with block and wake
    W->>P: list with a WL_GPU layer
    P->>W: WD_CTL_LAYERS for block, wake, buffers
    H->>H: draw, glFinish, store posted
    H->>P: byte on the wake
    P->>P: draw newest posted buffer, page flip
    P->>H: store shown, futex wake
```

1. On a `page` line of a new size, the helper makes three GBM `ABGR8888` buffers in the driver's own layout, or four when its frames may be prepared early. They are the page's size, or larger when the panel has more pixels than the desktop and the helper has called `gpl_dense()`. On a Raspberry Pi they are from the kernel's heap of memory in one piece, which its display needs. It makes them linear instead when the driver's buffer fails or has more than one plane, or when `ROSLIN_GP_LINEAR` is set. All of them must have the same stride, offset and modifier. It imports them as EGL images, textures and framebuffers, and sends the `gpu` line with the DMA-BUFs to its shell. A `page` line of the same size drops the layer and sends the `gpu` line again.
2. The shell gives them to wimpd with `WD_GPU_LAYER`. wimpd checks the request ([security](#12-security)), makes the block with its magic and the wake pipe, raises its generation count and publishes.
3. The shell sends `gpu on` with the block and wake. The helper maps the block, checks the magic and starts a watcher thread. The watcher waits on `shown` as a futex with a 50 ms limit and writes a byte on a pipe each time `shown` changes, so that the helper's one `poll()` sees both the shell's lines and frames shown.
4. The presenter sees the GPU layer and asks for its block, its wake and each buffer. It checks the block's size and magic, and imports each buffer with `eglCreateImageKHR(EGL_LINUX_DMA_BUF_EXT)`, with its modifier unless that is `0x00FFFFFFFFFFFFFF` (`DRM_FORMAT_MOD_INVALID`). It shows no GPU layer when EGL lacks `EGL_EXT_image_dma_buf_import`.
5. The helper draws into `next_buffer()`, which is neither the posted buffer, nor the shown one, nor one queued. It calls `glFinish()`, or, for a frame prepared early, waits for that frame's fence. Then it stores `posted` as `(frame << 4) | buffer` with a 28-bit frame number that is never 0, wakes the futex and writes a byte to the wake.
6. On the flip event, the presenter stores `shown`, counts the flip and wakes the futex.
7. The helper drops queued frames up to the one shown, says `posted` for each that waited, and counts those passed over.
8. When the oldest queued frame has not been shown for 100 ms, the helper is **stalled**. It reads frames back into the page, at most one every 40 ms, and says `drawn`. While stalled it draws one frame at a time and waits up to 16 ms for each to be shown. When frames are shown again it logs that. Without a GPU layer (`gpu off`), it reads every frame back.
9. A request with no buffers, or the window's deletion, removes the layer. A new generation makes the presenter drop the old import and import again.

wimpd places a GPU layer at the request's box offset by the visible area's origin, less the scroll offsets unless `WG_PINNED` is set. The box is clamped to ±2^20 pixels and converted to pixels. Its rectangles are the window's `seen_work_` region within the box. The region does not depend on whether the window is opaque.

The presenter's part in this section is played by wimpd itself where the display has layers of its own ([the display's own layers](#812-the-displays-own-layers)).

### 8.8 Mode changes

1. `WD_MODE` with `WM_SET` ([wimpd](K01-wimpd.md)) checks that the mode is listed and fits the surfaces. It closes menus, ends drags, sets the screen size, calls `display->input_size()` and `screen->set_mode()`, and broadcasts the [message](../glossary.md#m) Message_ModeChange (`0x400C1`) to every task.
2. The compose thread calls `display->set_mode()` between frames. The `drm` display makes a new dumb buffer and sets the CRTC. The layers display checks that the mode fits the memory made, raises the epoch and marks the composed layer changed. The `mem` display allocates again.
3. Scenes of the old size are not shown.
4. The presenter sees a list of a different size. It detaches, attaches again with the composed layer mapped at the new size, and rebuilds the display for the new scale.

### 8.9 Blanking

1. wimpd's blanker decides when the screen goes dark, and the Wimp thread calls `display->blank()`.
2. The `drm` display sets the connector's DPMS property (3 off, 0 on). When lighting, it sends a `DIRTYFB` with no clips. It returns 1, or 0 when there is no DPMS property.
3. The layers display stores `blank` and wakes the presenter. It returns 2.
4. The presenter, between flips, sets DPMS and writes `bl_power` (0 on, 4 off) for every entry of `/sys/class/backlight` except those named `appletb*`. It stores `blanked`. While dark it draws nothing but still takes and acknowledges lists. Before its first frame it touches only the backlight when lighting.
5. The presenter lights the panel when wimpd goes and when it ends.
6. A presenter that starts while the panel is to be dark turns the output off with `drmModeSetCrtc()` and no framebuffer, so that the kernel's console does not keep the panel through the blank.
7. While the panel is dark the presenter does not look for a panel that has gone, since a monitor asleep on DisplayPort may report itself disconnected. It looks again 2 s after the panel is lit.

wimpd reads a GPU layer's `posted` word with `pread()` for the blanker. Ten or more frames in a second keep the screen lit.

### 8.10 Evdev input

1. `scan()` opens every `/dev/input/event*` that is not open already, without blocking. A device whose node is unchanged (the same `st_rdev` and `st_ino`) stays open, so that nothing it has sent is lost. A device is an absolute pointer if it has `EV_ABS` and `BTN_LEFT` or `BTN_TOUCH` and its name lacks `Touch Bar`. It is a relative pointer if it has `EV_REL`, and a keyboard if it has `EV_KEY` and one of `KEY_A`, `KEY_F1` or `KEY_ENTER`. An absolute pointer is a touchpad if it has `ABS_MT_POSITION_X` and `ABS_MT_SLOT`, `INPUT_PROP_POINTER` or `BTN_TOOL_FINGER`, and a valid range. A device that is none of these is closed.
2. An inotify event on `/dev/input` arms a 100 ms settle timer, after which the devices are scanned again. A device that has gone, found by the scan or by a read that fails, is closed, and the keys and buttons it held are reported as let go.
3. Absolute positions are scaled to the desktop. Relative moves are clamped to it. The pointer starts at (0, 0) and is reported at `SYN_REPORT` or before a button change.
4. `BTN_LEFT`, `BTN_MIDDLE` and `BTN_RIGHT` become 4, 2 and 1. A wheel notch is 96 OS units: `REL_WHEEL` scrolls up and down and `REL_HWHEEL` left and right.
5. A key press or release, but not a repeat, reports `hold()` with RISC OS's internal key number. Shift, Ctrl and Alt update the modifiers.
6. Special keys give RISC OS codes: F1 to F9 `&181` to `&189`, F10 to F12 `&1CA` to `&1CC`, Copy (End) `&18B`, Tab `&18A`, the arrows `&18C` to `&18F`, Page Down `&19E`, Page Up `&19F` and Insert `&1CD`. Shift adds `&10` and Ctrl adds `&20`.
7. Keys are passed on as Linux codes, and `wimpd/keyboard.h` makes them into characters by the layout in use. Ctrl with a letter gives a control code. Delete is `&7F`, Home `&1E`, Backspace 8, Enter 13 and Escape 27.
8. `SYN_DROPPED` is counted and logged. When the rest of the device's events are read, wimpd asks the kernel for its keys, its absolute position and a touchpad's fingers, and reports what differs from what it was told.

### 8.11 Touchpad rules

`struct Pad` (`wimpd/display_pad.h`) applies the touchpad rules to multi-touch protocol B events, with up to 16 slots. One finger moves the pointer with a gain of `1.5 * screen_w / range_x`, raised up to twice that at speed. Two fingers scroll by their midpoint, with the same gain, unless the pad is pressed. The work area follows the fingers. Pressing the pad down gives SELECT, MENU or ADJUST for one, two or three fingers on it, and holds the button until the pad is released, so a press can drag. A tap presses a button for a moment (K11-R30). A physical press while a tap holds the same button takes the button over with no release. At most 4 button changes are queued for one event. A timerfd armed to the soonest deadline drives the timeouts.

```mermaid
stateDiagram-v2
    [*] --> T_IDLE
    T_IDLE --> T_TAPPED : one-finger tap#58; SELECT pressed
    T_TAPPED --> T_DOWN2 : finger down within 250 ms
    T_TAPPED --> T_IDLE : 250 ms pass#58; SELECT released
    T_DOWN2 --> T_DRAG : finger moves
    T_DOWN2 --> T_TAPPED : quick lift#58; double click
    T_DOWN2 --> T_LIFTED : slow lift
    T_DRAG --> T_LIFTED : finger lifts
    T_DRAG --> T_IDLE : quick tap ends the drag
    T_LIFTED --> T_DRAG : finger down within 300 ms
    T_LIFTED --> T_IDLE : 300 ms pass#58; SELECT released
```

A one-finger tap holds SELECT until the 250 ms deadline, so that a tap and a half becomes a drag. A tap with two or three fingers presses and releases its button at once. Two fingers on the pad cancel any tap state.

### 8.12 The display's own layers

The display hardware of a Raspberry Pi puts the screen together from layers as it sends it out. The `drm` display uses them for programs' GPU layers (`wimpd/screen_layers.h`, `docs/SCREEN-LAYERS.md`), so that no frame is copied.

1. It looks for the layers when the display opens, if the kernel's driver is `vc4`. `ROSLIN_DRM_PLANES=0` turns this off, and `=1` tries it on another machine.
2. With each frame the compose thread says where every GPU layer lies and which parts of it have nothing in front. The desktop is composed whole underneath.
3. A thread of `ScreenLayers` waits for a program's wake and puts the newest frame posted on its layer. When the display says that it is on the panel, the thread stores it in the block's `shown`, as a presenter does.
4. Each uncovered part of a picture is one layer, at most 8 for a picture and 16 pictures in all. Every new set is tried with `TEST_ONLY` before it is shown.
5. The pointer is composed with the desktop. While a program's layer is lit, the pointer is also a layer of its own above it.
6. A picture that the hardware refuses is not shown and `shown` does not move, so the program reads its frames back into its page.
7. No layer is used while a colour depth, the night light, the magnifier or a recording is on.

## 9. Concurrency and resources

wimpd has two threads that this component touches, and a third on a display with layers of its own ([8.12](#812-the-displays-own-layers)):

- The **Wimp thread** runs the main poll loop. It reads the input descriptors, serves the presenter socket and calls `Display::blank()` and `input_size()`.
- The **compose thread** runs `Screen::run()`. It calls `ready()`, `direct()`, `show()`, `pointer()`, `set_mode()` and `frame_memory()`.

The threads share only `Screen`'s fields, under one lock held for a few assignments. The handshake flags are `changed_`, `presented_`, `want_`, `given_`, `mode_due_` and `mode_failed_`. The Wimp thread never waits for the compose thread, and the compose thread waits at most 2 ms for a scene. A display's mode list is filled before the compose thread starts and never changed. `DrmDisplay::blank()` runs on the Wimp thread and reads the framebuffer id from an atomic. `LayersDisplay::blank()` stores an atomic word.

Surface exchanges happen under each surface's own mutex, held only for a compare-and-swap. Pixels are read with no lock. Both threads may exchange buffers.

The layer table uses a seqlock with acquire and release atomics. The pointer has its own sequence count, so that a pointer move needs no new list. The presenter's acknowledgement guards the pixels that the list names.

The presenter draws on one thread. A second, small one reads the frames counted and holds the graphics clock, four times a second. One poll loop serves the wake, the DRM descriptor and up to 16 GPU wakes, with page-flip events as its pacing. A GPU helper has its main loop and a watcher thread. The helper and the presenter share only the block's words and futex wakes.

```mermaid
flowchart LR
    WT["Wimp thread"]
    CT["Compose thread"]
    TB["Layer table: seqlock and ack"]
    PR["Presenter"]
    BL["GPU block: posted and shown"]
    GH["GPU helper"]
    WT -- "Screen lock, notify pipe" --- CT
    CT -- "writes" --> TB
    PR -- "reads, writes ack" --> TB
    GH -- "writes posted" --> BL
    PR -- "writes shown" --> BL
```

## 10. Errors and failure

### 10.1 In wimpd

- An unknown display specification, or one that fails to open, prints `wimpd: display SPEC: ERR` and ends wimpd with status 1. `open_display()` reports `unknown display SPEC`, and `SPEC: no size` for a `mem` or layers display given no desktop size.
- The `drm` display's errors are `PATH:` followed by the error's text when the card cannot be opened, `no mode setting on PATH`, `GETRESOURCES`, `no connected output`, `CREATE_DUMB`, `ADDFB`, `MAP_DUMB`, `SETCRTC:` followed by the error's text, and `not one of the display's modes`. On a failed mode change it keeps the old buffer and mode. On a system other than Linux it reports `no display on this system`.
- The layers display's errors are `layers: no shared memory` and `layers: a mode larger than the memory made`. The `mem` display's is `mem: no memory`.
- A mode the display refuses is logged as `wimpd: the mode WxH at S: ERR`, and wimpd returns to the mode the display kept.
- A failed compose thread pipe ends wimpd.
- A DPMS failure is logged and `blank()` returns 0.

The request errors are these:

| Error | When |
|---|---|
| `WE_NO_CONTROL` | Any request but `WD_CTL_LAYERS` on the presenter socket, or a control request on the task socket without `--control` |
| `WE_BAD_HANDLE` | No such descriptor for `WD_CTL_LAYERS`, no such window or a handle at or above `1 << 24` for `WD_GPU_LAYER`, or a window with no GPU layer for `WD_GPU_WAKE` |
| `WE_BAD_REQUEST` | A GPU layer request that is short, names more than 4 buffers, carries fewer descriptors than it names, or fails its checks |
| `WE_NOT_OWNER` | `WD_GPU_LAYER` or `WD_GPU_WAKE` for a window the task does not own |
| `WE_NO_GPU` | A GPU layer with neither a layers display nor a display with layers of its own, a film's `YU12` without the second, or `WG_HOST` with no host to draw it |
| `WE_NO_ROOM` | No memory or pipe for a GPU layer, or 16 pictures waiting |
| `WE_BAD_PATH` | A picture that could not be written |

### 10.2 In the presenter

The presenter logs and retries rather than ending. It ends only for wrong usage (status 2), no display within 5 s at start, a software renderer, or a shader that fails (status 1). A refusal of `drmModeAddFB2()` ends it.

- A window whose surface cannot be had is counted, logged on the first failure and every 1024th, retried for up to 40 passes, and drawn when got.
- A GPU import failure is logged with the EGL error, format, size, stride and modifier. The layer is not shown, and the window's own pixels show instead.
- A posted buffer index out of range draws the last valid frame.
- A failed swap, a `GL_OUT_OF_MEMORY` error, a failed flip, an unanswered flip, a changed panel or SIGUSR2 takes the display down and makes it again, once a second until that works. Every texture is then filled again from wimpd's memory.

### 10.3 In roslin-init and the helpers

roslin-init falls back to the `drm` display when the presenter ends within 8 s of its first start, and otherwise restarts it while fewer than 6 starts have been made ([roslin-init](K12-init.md)).

A GPU helper reports `nogpu WHY` when `gpl_start()` fails and `gpu 0` when it cannot make buffers. `gpu off WHY` makes it read every frame back.

## 11. Configuration

| Setting | Effect |
|---|---|
| `wimpd --display SPEC` | `drm`, `drm:/dev/dri/cardN`, `mem`, `layers` or `layers:evdev`. The default card is `/dev/dri/card0` |
| `wimpd --size WxH` | The desktop in pixels, 64 to 16384 a side |
| `wimpd --panel WxH` | The presenter's panel in pixels, 64 to 16384 a side. Without it, a layers display takes the desktop times `ROSLIN_DRM_SCALE`, clamped to 1 to 4 |
| `wimpd --presenter SOCKET` | The presenter socket |
| `wimpd --check-frames`, `ROSLIN_CHECK_DIR` | The frame self-check and where its pictures go |
| `ROSLIN_DRM_SCALE` | The `drm` display's first scale, accepted from 2 to 4 when the desktop stays at least 640 wide. A layers display without `--panel` also uses it, as above. roslin-init sets it from `roslin.scale` |
| `ROSLIN_KEY_TRACE`, `/tmp/roslin-pad-trace` | Trace key events, and touchpad button changes, to standard error |
| `roslin.present=on`, `roslin.scale=N` | Kernel command line words that roslin-init reads ([roslin-init](K12-init.md)) |
| `roslin-present` options | `--log`, `--shot`, `--pid`, `--card` and `--mode` ([the presenter's command line](#59-the-presenters-command-line-and-signals)) |
| `ROSLIN_PRESENT_WHOLE` | The presenter draws every frame whole |
| `ROSLIN_PRESENT_TIMER` | 0 or 1: the graphics processor's timer for the timing line off or on. It is off on a Raspberry Pi unless asked for |
| `ROSLIN_DRM_PLANES` | 0 or 1: the display's own layers off or on, whatever the display ([8.12](#812-the-displays-own-layers)) |
| `ROSLIN_FOLLOW_PANEL` | The desktop follows the panel's size as the presenter gives it: our QEMU's window |
| `ROSLIN_GL_QUICK`, `ROSLIN_GPL_CHAIN`, `ROSLIN_FILM_PLANES` | 0 turns off, on a Raspberry Pi, the picture that is quick to read, frames prepared early, and films shown as their own layer |
| `ROSLIN_RENDER_NODE` | The render node for GPU helpers |
| `ROSLIN_GP_LINEAR` | GPU helpers make linear buffers |
| `MESA_SHADER_CACHE_DIR` | Set to `/tmp/roslin-mesa-cache` by GPU helpers unless already set |
| `ROSLIN_SOFT_PANEL`, `ROSLIN_SOFT_STAT` | For the presenter's own software build (`presenter/present_soft.h`) |
| `/tmp/roslin-gl-soft-present` | For the software build: `hz` (10 to 500, default 60), `lists` (0 to 1000 a second, default 30) and `compose` (0 to 50 ms, default 1.5) |

Without `ROSLIN_RENDER_NODE`, a GPU helper takes the render node of the card with a connected panel or monitor connector, and otherwise `/dev/dri/renderD128`.

`tools/build-present.sh` builds `roslin-present` with zig 0.15 against the headers and libraries of the root it runs in (glibc and Mesa), for x86-64 (the Intel Macs) or, with `ARCH=aarch64`, for arm64 (the Apple Silicon Macs). It links libEGL, libGLESv2, libgbm and libdrm. `tools/build-gl-presenters.sh` builds the GPU helpers and `glshot`.

## 12. Security

- The presenter socket is made closed to other users and accepts only wimpd's own user and root. It obeys only `WD_CTL_LAYERS`. A machine's wimpd therefore needs no `--control`, which would let any program move the pointer, press keys and take pictures (HLD-R12).
- wimpd never reads a count back from the table, because the presenter can write the table and a count would be used as an index.
- wimpd trusts nothing in a GPU block beyond the magic it set. It never maps the block again, and reads `posted` only with `pread()`.
- `WD_GPU_LAYER` checks ownership and a handle below `1 << 24`. It accepts only the formats `XR24` (`0x34325258`), `AR24` (`0x34325241`), `XB24` (`0x34324258`) and `AB24` (`0x34324241`), and `YU12` (`0x32315559`) where the display has layers of its own, and no flag but `WG_PINNED` (`WG_HOST` comes with no buffers). The width and height must be 1 to 8192, the stride at least `w * 4` and at most 65536, the offset at most 1 MiB, and the box not empty (`x0 < x1`, `y0 < y1`) and within wimpd's coordinate limit of ±2^28 OS units. Each descriptor must not be a directory, socket, FIFO, character or block device, and must be at least `offset + stride * h` bytes long.
- Descriptors that wimpd keeps are close-on-exec. The wake pipes are close-on-exec, so that programs wimpd starts cannot drain them.
- The presenter guards against `SIGBUS` by checking the size of every mapping (table, composed layer, surfaces, block) before use. It checks every buffer offset against its mapping, uses its own stride rather than the list's, and clamps damage to the layer.
- roslin-init runs the presenter in its own session, chrooted in the Mesa root (`/roslin/gl`) with `PR_SET_NO_NEW_PRIVS`, and with standard input, output and error on `/dev/null`. Its log and pid file are in `/run/roslin`, which is root's and has mode 0711, so other users can pass through it but cannot list it or make files in it.
- `present_shot_open()` (`presenter/shot.h`) unlinks whatever has the screenshot's name and creates it with `O_EXCL | O_NOFOLLOW` and mode 0600.
- The presenter maps the table for writing only to store `ack`, `attached`, `blanked`, `take_at`, `take_flags` and `panel`.
- GPU helpers keep files named by their process id and remove them when they end. At start a helper sweeps the files of its name that belong to no living process, and the unnumbered `NAME.log` and `NAME.stat`.

### 12.1 Planned: the presenter as a user of its own

**Not built.** This is the design only. A fault here is a black screen, so nothing is written until the design is agreed.

Today the presenter is root with every capability. It handles buffers that come from programs, so a fault in it, in Mesa or in GBM is a fault in a root program. It needs root for five things:

| What | Why it needs root today | In the design |
|---|---|---|
| The card, `/dev/dri/cardN` | root's, 0600 | roslin-init opens it and hands the descriptor over |
| Being the DRM master | `drmSetMaster()` asks for `CAP_SYS_ADMIN`, unless the same process opened the card and has been its master | The kernel makes whoever opens a card that has no master its master. roslin-init's open does that, and the master goes with the descriptor. The presenter then must not call `drmSetMaster()` or `drmDropMaster()`, which would be refused: it asks `drmIsMaster()`, and gives the display up by closing the card |
| The panel's light, `/sys/class/backlight/*/bl_power` | root's files | roslin-init gives those files alone to the presenter's user |
| The chroot into `/roslin/gl` | `CAP_SYS_CHROOT` | roslin-init's child does it before it drops its privileges |
| Its log and pid file in `/run/roslin` | root's folder | roslin-init opens the log and hands it over. It knows the process number already |

**The user.** The presenter runs as user screen (101), group screen, with supplementary group render (112), no capabilities and `no_new_privs`. No other program is in group screen. wimpd's presenter socket lets in user 101 as well as root and wimpd's own user, and its folder lets that user pass through.

**The card again.** The presenter closes and opens the card when the panel or the GPU is lost (8.6). So it needs a card more than once, and has a socket to roslin-init for it, as wimpd has for its devices (`init/desktop.c`, the porter). roslin-init opens only the card it chose at the start, keeps no copy, and answers only while the last one it gave has been closed. A copy kept by roslin-init would keep the master too, and nothing else could then take the display.

**When the first start fails.** A presenter that ends is noticed today; one that runs and shows nothing is not. So the presenter tells roslin-init, on the same socket, when its first page flip has completed. roslin-init then goes down these steps:

1. The presenter as user screen. If it ends, or has not said that a frame was shown within 8 seconds, roslin-init kills it and waits for it to be gone.
2. The presenter as root, as it is today, with the same 8 seconds.
3. wimpd on the processor's display, as it is today.

Each step is written to the console and to `present.log` with its reason. The step that worked is kept in memory only, so each boot tries step 1 again. `roslin.present.user=root` on the command line starts at step 2. The longest dark time is 16 seconds, against 8 today.

A frame that was shown is what the kernel says, not what a person sees: a panel that is lit wrongly still passes. That is why step 1 is the default on a machine only after someone has looked at its screen.

**What must be proved before it is the default.** QEMU shows only the path through the code, since its display has no real GPU behind it.

- In QEMU with virtio-gpu: step 1 shows the desktop; a presenter made to end at once, and one made to show nothing, go to step 2 and then to step 3; the card is opened again after it is lost.
- On each kind of GPU we have (i915 on the Mac mini, amdgpu on an AMD Mac): the desktop at its full rate, the pointer plane, a game's and !Browser's GPU layers, the screen dark and lit again, the lid shut and opened, a monitor taken out and put back, and ending and starting the desktop ten times.
- The control shell reachable throughout, so that a black screen can be put right.

**What it does not give.** The presenter sees every pixel of the screen and can show what it likes there, whoever it runs as. The change means that a fault in it is no longer root.

**Open questions.** Whether step 2 should exist for good, or go once every machine has passed. Whether a dark screen of up to 16 seconds at a failed start is acceptable.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Layers, rectangles and damage rectangles in a list | 256, 4096 and 256 |
| Rectangles for one window or GPU layer | 16 |
| Pointer | 64 × 64 pixels |
| GPU buffers | 4 a layer, each at most 8192 × 8192 |
| GPU layers the presenter shows at once | 16 |
| Windows the presenter maps | 256 |
| Acknowledgement limit | 250 ms |
| Minimum time between frames | 16000 µs, about 60 frames a second; 4000 µs when the presenter says when it takes its lists |
| Layers of the display's own | 32 of one output, 16 pictures, 8 parts of a picture |
| Wait for a scene | 2 ms |
| Readiness retry | 500 µs |
| Pictures waiting | 16 |
| Frame rectangles before they collapse to one box | 64 |
| Pool and tile size | 32M pixels each, a tile file 64 MiB |
| `drm` resolutions | 24, at least 640 × 480, offered at scales 1 and 2, with the native mode at a first scale of up to 4 |
| `DIRTYFB` clips | 64 |
| Hot-plug settle time | 100 ms |
| Touchpad times | 180 ms tap, 250 ms tap-and-drag, 300 ms drag grace |
| Presenter attach retry | 250 ms |
| Presenter start-up wait | 5 s |
| Presenter rebuild, panel check, flip limit | once a second, every 2 s, 1 s |
| List copy tries | 2000, 50 µs apart |
| Missing surface retries | 40 passes |
| Buffer age history, scissor margin | 4 frames, 2 pixels |
| GPU helper buffers, stall time, readback rate | 3 or 4, 100 ms, at most 25 a second |
| GPU frame numbers | 28 bits |
| Presenter restarts by roslin-init | at most 5 |

The `drm` display copies on the processor. At a scale above 1 it expands each changed row in ordinary memory and only writes to video memory, because reading video memory is very slow on real cards.

The presenter's costs on an Intel UHD 630 driving a 4K panel at 60 Hz are these. An upload costs about 0.6 ms a megapixel, which is 5 ms for a whole 4K window. Drawing and swapping take 0.1 to 0.4 ms a frame.

## 14. Verification

| Test | Suite | Requirements |
|---|---|---|
| `tests/layertest.cpp` acts as a task and a presenter. It reads the list under the seqlock and compares the composed layer, window rectangles and pointer with wimpd's PNG, pixel for pixel. It checks the rim, wide theme shadows, the caret in layers, pointer shapes and the Hourglass, animated icons, GPU layer refusals, placement, block and buffer hand-out, the posted and shown round trip, removal and new generations, mode changes, the 250 ms give-up, a presenter that corrupts the damage count, and the socket refusals and mode | `layertest` | K11-R06, K11-R08 to K11-R18, K11-R26 |
| `tests/composebench.cpp` measures composing in idle, pointer, drag, full-screen, page and one-of-ten scenarios, with `--check-frames` | `composebench`, and manual `compose-1080`, `compose-1440`, `compose-4k`, `compose-proof` | K11-R01 to K11-R05 |
| `tests/padrules.cpp` applies the touchpad rules to made-up events | `padrules` | K11-R30 |
| `tests/padtest.c` makes a uinput touchpad that appears late, on a display scaled by 2, in a booted image | run by `tests/run-image.sh` | K11-R30, [evdev input](#810-evdev-input) |
| `tests/surftest.cpp` redraws windows slowly in bands while another task takes pictures, so that a half-drawn buffer would show | `surftest` | K11-R06 |
| `tests/displaytest.cpp` changes the mode through `WD_MODE` and through the Display Manager, and checks Message_ModeChange and wimpd's picture at each size | `displaytest` | [mode changes](#88-mode-changes) |
| `tests/disptest.cpp` runs wimpd on the `drm` display of a virtual machine booted by `tests/run-vm.sh`, clicks and types through QEMU's tablet and keyboard, and changes mode with a new dumb buffer | run by `tests/run-vm.sh` | K11-R19, [mode changes](#88-mode-changes) |
| `tests/vmkeys.py` types into RISC OS applications through the virtio keyboard, so that keys arrive through evdev | run by `tests/run-vmkeys.sh` | [evdev input](#810-evdev-input) |
| `tests/blanktest.cpp` checks the blanker rule that drives `Display::blank()` | `blanktest` | [blanking](#89-blanking) |
| `tests/filmglsoft.c` runs the GPU helper loop on software GL with a stand-in presenter that schedules as `roslin-present` does. At least 57 frames a second must reach its panel | `rosapps-movies-gl` | K11-R27, K11-R28 |
| `tests/tilesglsoft.c` compares the tiles shaders with the twin, in a loop of its own | `rosapps-metropole-gl` | none |
| `tests/snowtest.cpp` and `tests/snowglsoft.c` try the moving backdrop's clock and pieces on made-up times, and run it on software GL | `snowtest` | [the presenter](#86-the-presenter) |
| `tests/gplfilestest.c` checks the helpers' log and stat files and their sweep | `gplfilestest` | [security](#12-security) |
| `tests/latetest.c` plays the late take through on made-up times: how old a frame is when it is shown, that no refresh is missed, slow GPUs, 30 and 120 Hz panels | `latetest` | [the presenter's loop](#86-the-presenter) |
| `tests/gpuclocktest.c` checks the floor under an Intel graphics processor's clock on made-up times and a made-up `/sys` | `gpuclocktest` | [the presenter](#86-the-presenter) |
| `tests/screenlayertest.cpp`, `tests/planestest.c` run the display's own layers on made-up displays | `screenlayertest`, `planestest` | [the display's own layers](#812-the-displays-own-layers) |
| `tests/smalltest.c` checks that `present_shot_open()` neither follows a planted link nor waits on a pipe, and writes a regular file of mode 0600 | `smalltest` | K11-R29 |
| `tests/glshot.c` runs the GPU helpers on a buffer in a file with no desktop | built by `tools/build-gl-presenters.sh` | none |

`layertest` and `composebench` are also built with the thread sanitizer. The scripts in `presenter/trial/` run wimpd and the presenter beside BOX on a machine by hand. They measure GPU load from `drm-engine-render` and compare the presenter's PPM with wimpd's PNG. The requirements K11-R20 to K11-R25 are covered by these hand measurements only. No automated suite checks K11-R07. The suites are named in `tests/suites.tab` ([build and test](K20-build-test.md)).

## 15. Known limitations

- The presenter drives one panel: the connector chosen at start, in its preferred mode. It has no second output, no rotation and no HDR. It uses legacy KMS calls and no atomic mode setting. (The display's own layers of [8.12](#812-the-displays-own-layers) are set atomically.)
- Its use of the card, GBM, EGL and the page flip follows the presenter of [BOX](../glossary.md#b), which targets Mesa's `iris` driver on Intel UHD 630.
- Windows' pixels are always shared memory uploaded with `glTexSubImage2D()`. Only GPU layers are shown with no copy, by the presenter or by the display's own layers.
- A window whose visible region needs more than 16 rectangles is composed by wimpd. A GPU layer that needs more than 16 is not shown, and its program falls back to readback at most 25 times a second, which costs the shell and wimpd a page copy each.
- More than 256 listed layers make wimpd compose everything. The presenter ignores GPU layers beyond 16.
- The presenter's damage is one bounding rectangle a frame, joined over up to 4 buffer ages.
- The cursor plane is used only at whole-number scales where `64 * scale` fits the hardware cursor. Otherwise every pointer move costs a frame.
- The presenter reads no input. With `--display layers` alone, without `:evdev`, there is no input at all. That arrangement serves tests.
- The `drm` display copies on the processor and scales by whole numbers only.
- The automated suites check the GPU helpers' pacing only against the software stand-in presenter (`gfx/gpulayer/gpl_soft.h`), not against `roslin-present` on hardware.
- No automated suite covers long running or the presenter's recovery paths.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), in particular [how a window reaches the screen](../01-high-level-design.md#72-how-a-window-reaches-the-screen) and [the shared state](../01-high-level-design.md#8-the-shared-state)
- [The glossary](../glossary.md)
- [wimpd, the window server](K01-wimpd.md): scenes, the blanker, modes and control requests
- [The Wimp protocol](K02-wimp-protocol.md#7-data-structures): surfaces and the wire helpers
- [The Wimp client](K03-libriscos-wimp.md): drawing surfaces and `wimp_gpu_layer()`
- [The look](K10-gfx-look.md): themes, sprites and the drawing of furniture
- [roslin-init and the machine](K12-init.md): starting and watching the presenter
- [ROSAPPS](K14-rosapps.md): the shell that relays GPU layers
- [Build, packaging and test](K20-build-test.md): the build scripts and the suites
- [Appearance and Display](../minor/M02-appearance-display.md): the Display Manager that changes mode
- [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md): the Hourglass drawn in place of the pointer
- [The game pane](../minor/M07-gamepane.md)
- [Games and scene presenters](../minor/M15-games-scenes.md): the GPU helper programs and their twins
- [Web and documents](../minor/M11-web-documents.md)
