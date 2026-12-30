# The presenter: specification

The presenter, `roslin-present`, shows wimpd's screen with the GPU. It is
a separate process, the DRM master of the display card. It maps the layer
list that wimpd publishes and the windows' surfaces, keeps one GLES
texture for the composed layer and one for each window, uploads only what
changed, draws the frame where it changed, and shows it with a page flip.
It shows programs' GPU layers from their own DMA-BUF buffers with no copy,
puts the pointer on the cursor plane where it can, darkens the panel when
wimpd says so, keeps the last frame while wimpd is away, and makes its
display again when the panel or the GPU is lost. This document states what
the presenter shall do, in EARS (section 3.1), one behaviour to a
requirement.

It sits under [K11, the presenter and the displays](../../ROSLINSPEC/key/K11-presenter-display.md),
which is the design and states the requirements at a higher level
(K11-Rnn). docs/PRESENTER.md and
docs/PRESENTER-MACHINES.md are the
longer account. Every requirement here refines one of K11's, and says
which, or covers a behaviour K11 describes without a requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the presenter: its command line, attaching to wimpd, the card, GBM and EGL, uploading, drawing, the page flip, the cursor plane, GPU layers, blanking, recovery, screenshots, the log | `presenter/roslin-present.c` |
| the screenshot's default name and how its file is opened | `presenter/shot.h` |
| when a list is taken, the glow of developer mode, what moves over the backdrop, and the floor under an Intel graphics processor's clock | `presenter/late.h`, `glow.h`, `snow.h`, `seasons.h`, `gpuclock.h` |
| a stand-in for the card, for a test on software GL | `presenter/present_soft.h` |
| the presenter's build | `tools/build-present.sh` |
| the presenter's reading of the wire: the layer list, a GPU layer's block, `WD_CTL_LAYERS`, the surface's layout | `proto/wimpd_layers.h`, `proto/wimpd_proto.h` (as the presenter uses them) |
| the sums of the colour depth, the night light and the magnifier, which wimpd has too | `proto/wimpd_depth.h`, `wimpd_night.h`, `wimpd_lens.h` |
| the trial beside BOX, run by hand | `presenter/trial/start.sh`, `stop.sh`, `bench.sh`, `game.sh`, `gpu.sh`; `build-layertrial.sh` and `layertrial.c`, a study's tool for the display hardware's own layers (docs/MAC-LAYERS.md) |

`tools/build-gl-presenters.sh` builds the GPU helper programs and
`glshot`, not the presenter. It shares only the presenter's sysroot and
compiler, and defines nothing of what the presenter is.

Out of scope:

- wimpd's side of the link: the presenter socket and its refusals,
  serving `WD_CTL_LAYERS`, publishing the list, pacing it against `ack`,
  giving a presenter up after 250 ms, and accepting GPU layers
  ([wimpd/spec.md](../wimpd/spec.md) WD-R10 to WD-R12, WD-R32, WD-R244,
  WD-R245, WD-R252, WD-R256, WD-R257; K11 5.2 to 5.4, 8.4, 8.5). This
  document starts where wimpd's ends: at the table, the descriptors and
  the wake that wimpd hands over.
- wimpd's compose thread and its display back ends, `drm` included
  ([wimpd/spec.md](../wimpd/spec.md) 5.18, 5.19).
- The GPU helper programs and their frame loop, `gfx/gpulayer`, and the
  ROSAPPS shell that relays their buffers (K11 5.10, 8.7 steps 1 to 3, 5,
  7 and 8).
- Starting, watching, restarting and falling back from the presenter, the
  Mesa root and the chroot, which are roslin-init's
  ([init/spec.md](../init/spec.md) INIT-R106 to INIT-R110).
- What the list holds, and so what is shown while the screen is locked:
  wimpd decides that (HLD-R30, [wimpd/spec.md](../wimpd/spec.md) 5.21).

## 2. Terms

K11 1, 5 and 7 define the layer list, the composed layer, a window layer,
a GPU layer, a GPU layer's block, the epoch, the surface, the front buffer
and the scale. This document adds:

| term | meaning |
|---|---|
| the table | wimpd's `struct wd_layers` in shared memory, as the presenter maps it |
| the table's length | the bytes of the table that wimpd's memory holds, never more than the structure's size |
| the blanking words | `blank` and `blanked`, near the table's end |
| a list | a copy of the table taken under its sequence count |
| the wake | the read end of wimpd's wake pipe (`WL_FD_WAKE`) |
| a GPU wake | the read end of a GPU layer's wake pipe |
| attached | holding a connection to wimpd and its table, composed layer and wake |
| the display | the open card, its connector, CRTC and mode, the GBM device and surface, the EGL display, context and surface, the shader program and the cursor plane's buffer |
| to rebuild | to take the display down and make it again |
| a desktop pixel, a panel pixel | a pixel of wimpd's screen, and a pixel of the panel's mode |
| a whole scale | a scale that is a whole number of panel pixels to a desktop pixel |
| dark, lit | the panel turned off by the presenter, or on |
| in flight | a page flip asked for whose event has not yet come |
| a pass | one turn of the main loop, from one `poll()` to the next |
| the damage | the one rectangle of desktop pixels that a frame must draw again |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the presenter (`roslin-present`), or the build script
`tools/build-present.sh` where a requirement names it.

### 3.2 Numbers and traces

A requirement is numbered `PRS-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K11 or HLD requirement it refines, or "K11 n.n" for the
section that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R03 | shared state has a guard of its own: the table's and the pointer's sequence counts, the acknowledgement |
| HLD-R04 | a fault ends one program: the presenter checks every mapping's size, so a short one cannot end it by SIGBUS |
| HLD-R05, HLD-R11 | wimpd never waits for the presenter: the presenter acknowledges each list as soon as its pixels are read |
| HLD-R12 | the presenter needs no `--control`: it asks only for `WD_CTL_LAYERS` |
| HLD-R19 | one DRM master: the presenter while it runs |
| HLD-R27 | every program static and for both architectures: the presenter is the stated exception, linked with glibc against the Mesa root |

## 5. Requirements

### 5.1 The command line and the start

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R01 | U | The presenter shall take `SOCKET [--log FILE] [--shot FILE] [--pid FILE] [--card N]`, or `--mode [--card N]`, with the arguments in any order. | K11 5.9 |
| PRS-R02 | U | The presenter shall take an argument that does not begin with `-` as the socket's path, the last such argument winning, and shall ignore an option it does not know or one that lacks its value. | K11 5.9 |
| PRS-R03 | X | If neither a socket's path nor `--mode` is given, then the presenter shall print its usage to standard error and exit with status 2. | K11 5.9 |
| PRS-R04 | O | Where `--mode` is given, the presenter shall find the card and mode as for showing (PRS-R55 to PRS-R59), print `WIDTH HEIGHT HZ` and a newline on standard output, and exit with 0, without attaching to wimpd or becoming DRM master. | K11 5.9 |
| PRS-R05 | X | If `--mode` finds no card with a panel, then the presenter shall say `no card with a panel` and exit with status 1. | K11 5.9 |
| PRS-R06 | O | Where `--card N` is given, the presenter shall try card N alone. | K11 8.6 |
| PRS-R07 | O | Where `--pid FILE` is given, the presenter shall write its process id and a newline to FILE before it attaches to wimpd. | K11 8.6 |
| PRS-R08 | U | The presenter shall catch SIGTERM, SIGINT, SIGUSR1 and SIGUSR2, and ignore SIGPIPE, before it touches wimpd or the card. | K11 5.9 |
| PRS-R09 | U | The presenter shall attach to wimpd before it opens the card, so that it never takes the display while it has nothing to show. | K11 8.6 |
| PRS-R10 | E | When it has attached at its start, the presenter shall try to make the display up to 21 times, 250 ms apart. | K11 8.6 |
| PRS-R11 | X | If no try at its start makes the display, then the presenter shall say `no display to be had` and exit with status 1. | K11 5.9 |
| PRS-R12 | E | When SIGTERM or SIGINT comes while it waits for wimpd or the display at its start, the presenter shall stop waiting and end as PRS-R261 says. | K11 5.9 |

### 5.2 Messages and the log

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R20 | U | The presenter shall write each message to standard error after `roslin-present: `, and to the `--log` file when one is open, flushing the file after each line. | K11 5.9 |
| PRS-R21 | O | Where `--log FILE` is given, the presenter shall open FILE for appending, and shall run without a log if it cannot. | K11 5.9 |
| PRS-R22 | U | The presenter shall not write a message identical to the one before it, so that a state that lasts does not fill the log. | K11 5.9 |
| PRS-R23 | U | The presenter shall cut a message to 511 bytes. | K11 5.9 |
| PRS-R24 | E | When it has shown a frame and a second or more has passed since the last timing line, the presenter shall write a timing line and start its sums again; after a minute, and not a second, while every frame was drawn for the moving backdrop alone. | K11 5.9 |
| PRS-R25 | U | A timing line shall give the frames and lists in the time, the upload time a list and the longest, the megapixels uploaded, the draw, swap and flip time a frame, the GPU layers' new frames shown, those of them drawn with nothing under them, the share of the panel drawn, the frames of the moving backdrop, and the GPU's own times where it gives them (PRS-R296). A line before it shall give the frames held back by the late take, those that missed their refresh, and the lead, when any were held back. | K11 5.9 |

### 5.3 Attaching to wimpd

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R30 | U | The presenter shall connect to the socket's path as a Unix stream socket, close-on-exec, and ask wimpd for `WL_FD_TABLE`, `WL_FD_COMPOSED` and `WL_FD_WAKE`, and then for the recorder's page and pipe (`WL_FD_CAPTURE`, `WL_FD_CAPTURE_DONE`) and the memory shared with our QEMU (`WL_FD_HOST`), without which it goes on. | K11 8.6 |
| PRS-R31 | U | The presenter shall map the table read-write at the size of `struct wd_layers`, and take as the table's length the smaller of that size and the size `fstat` gives the memory. | K11 5.1 |
| PRS-R32 | X | If the table's length is less than the offset of `blank`, then the presenter shall refuse the table. | K11 5.1 |
| PRS-R33 | X | If the table's `magic` is not `WL_MAGIC`, its `version` is not `WL_VERSION` (2), its width or height is not positive, or its `composed_stride` is not `width * 4`, then the presenter shall refuse it. | K11-R20 |
| PRS-R34 | U | The presenter shall map the composed layer read-only, `width * height * 4` bytes, and only when `fstat` gives its memory at least that size. | K11-R20 |
| PRS-R35 | X | If the table, the composed layer or the wake cannot be had, mapped or accepted, then the presenter shall give up all of them and the connection, and say that wimpd gives no layers unless the try is a quiet one. | K11 8.6 |
| PRS-R36 | E | When it has attached, the presenter shall make the wake non-blocking, store 1 in `attached` with release order, and say the desktop's size, adding that there is no blanking when the table's length lacks the blanking words, or no colour depth when it lacks `depth` alone. | K11 8.6 |
| PRS-R37 | U | The presenter shall take the desktop's size from the table as it attaches, and keep it until it detaches. | K11 8.6 |
| PRS-R38 | S | While it has no wimpd, the presenter shall try to attach every 250 ms, for as long as it takes. | K11-R23 |
| PRS-R39 | U | At its start the presenter shall report the first failed try and then `waiting for wimpd at PATH` once; every later try shall be quiet. | K11 8.6 |
| PRS-R40 | E | When it detaches, the presenter shall drop every window's texture and mapping and every GPU layer, unmap the table and the composed layer, close the wake and the socket, and forget the last list and epoch, so that the next list is uploaded whole. | K11 8.6 |

### 5.4 Asking wimpd for a descriptor

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R45 | U | The presenter shall ask for a descriptor with a `WD_CTL_LAYERS` request whose payload is a `wd_handle` and whose sequence number is one more than its last request's. | K11 5.2 |
| PRS-R46 | U | The presenter shall read packets until the reply of type `WD_CTL_LAYERS \| WD_REPLY` with that sequence number, reading every other packet whole and passing over it. | K11 5.2 |
| PRS-R47 | U | The presenter shall keep the first descriptor that comes with the reply's bytes, and close every other descriptor that comes. | K11 12 |
| PRS-R48 | X | If the reply carries an error, then the presenter shall close any descriptor that came with it and take none. | K11 5.2 |
| PRS-R49 | X | If the socket closes or fails during a request, then the presenter shall take no descriptor. | K11 10.2 |
| PRS-R50 | X | If wimpd has not answered a request within 1 s, then the presenter shall take no descriptor and treat wimpd as gone, so that a wimpd that has stopped can hold the presenter neither from SIGTERM nor from its GPU layers. | K11 1 |

### 5.5 The card and the display

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R55 | E | When neither `/dev/dri/card0` nor `/dev/dri/card1` exists, the presenter shall make `/dev/dri`, and, unless `.roslin-present` or BOX's `.rosgd-present` is in it, mount a tmpfs there with `nosuid` and mode 0755 and make `.roslin-present` in it, so that it mounts once. | K11 8.6 |
| PRS-R56 | E | When it has made `/dev/dri` so, the presenter shall make each of `card0` to `card7` and `renderD128` to `renderD135` that `/sys/class/drm` lists as a character device of mode 0600 with the numbers there, and say why when one cannot be made and does not exist. | K11 8.6 |
| PRS-R57 | U | The presenter shall open `card0` to `card7` in order, read-write and close-on-exec, and use the first that has a connector listing modes and a CRTC that one of that connector's encoders can use. | K11 8.6 |
| PRS-R58 | U | Within a card, the presenter shall use the first connected connector that lists modes, and only when none is connected the first that lists modes, since a sleeping panel still lists its modes. | K11 8.6 |
| PRS-R59 | U | The presenter shall use the connector's preferred mode, else its mode of largest area, and the first CRTC in the card's order that one of the connector's encoders can use. | K11 8.6 |
| PRS-R59a | X | If that mode's refresh is under 50 Hz, then the presenter shall use instead the connector's largest mode of 50 Hz or more whose width and height go into that mode's a whole and equal number of times, of two such modes of one size the one of the higher refresh, if there is one (`panel_mode()`: 1920 x 1080 at 60 Hz for a 3840 x 2160 panel the link carries at 30 Hz at most, as the 2013 Mac Pro's). | K11 8.6 |
| PRS-R60 | U | The presenter shall say the card, whether the connector is connected, and the mode's size and refresh rate. | K11 5.9 |
| PRS-R61 | U | The presenter shall become the card's DRM master before it makes anything on it. | K11-R19, HLD-R19 |
| PRS-R62 | X | If it cannot become DRM master, then the presenter shall say that the display has another master and count the try as failed. | K11-R19 |
| PRS-R63 | U | The presenter shall make a GBM device on the card, an EGL display on it (Mesa's GBM platform, else the KHR one), a GLES 3 context on a config of 8-bit red, green and blue and no alpha, one whose visual is XRGB8888 where there is one, and a GBM surface of the mode's size for scan-out and rendering, in the config's visual format or XRGB8888 when the config gives none. | K11 8.6 |
| PRS-R64 | X | If the renderer's name holds `llvmpipe` or `softpipe`, then the presenter shall say that software GL is not a presenter and exit with status 1. | K11-R25 |
| PRS-R65 | X | If any other step of making the display fails, then the presenter shall say which, take down what it made, and count the try as failed. | K11 10.2 |
| PRS-R66 | X | If a shader of the frame's program or of the depth's pass does not compile, or the program does not link, then the presenter shall say the compiler's log or the failure and exit with status 1. The glow, the magnifier and the moving backdrop are not drawn when theirs is refused. | K11 5.9 |
| PRS-R67 | U | The presenter shall draw with one program that maps a rectangle of a texture onto a rectangle of the panel, computes in `highp`, swaps blue and red when asked and ignores alpha when asked. | K11 8.6 |
| PRS-R68 | U | The presenter shall make each texture RGBA8, clamped at its edges. | K11 8.6 |
| PRS-R69 | U | The presenter shall use the buffer's age when EGL's extensions name `EGL_EXT_buffer_age` and `ROSLIN_PRESENT_WHOLE` is not set, and say which way it draws. | K11 8.6 |

### 5.6 The scale

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R75 | U | The presenter shall take the scale as the smaller of the panel's width over the desktop's and the panel's height over the desktop's. | K11 8.6 |
| PRS-R76 | U | The presenter shall round the scale down to a whole number when it is at least 1 and less than 0.02 above one. | K11 8.6 |
| PRS-R77 | S | While the scale is whole, the presenter shall sample the composed layer, the windows and the pointer at the nearest texel; otherwise it shall sample them linearly. | K11 8.6 |
| PRS-R78 | U | The presenter shall centre the desktop on the panel. | K11 8.6 |
| PRS-R79 | U | The presenter shall say the desktop's size, the panel's, the scale, and whether it is exact or filtered. | K11 5.9 |

### 5.7 Taking a list

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R85 | E | When the table's `frame` differs from that of the last list taken, or no list has been uploaded since it attached or made the display, the presenter shall take the list. | K11 8.6 |
| PRS-R86 | U | The presenter shall copy the table's length into a list of its own only after reading an even `seq`, and keep the copy only when `seq` is the same after it. | K11 9, HLD-R03 |
| PRS-R87 | U | The presenter shall try a copy at most 2000 times, waiting 50 µs after each try that finds `seq` odd. | K11 8.6 |
| PRS-R88 | X | If no good copy is had, or the copy names fewer than 1 or more than 256 layers, then the presenter shall neither upload nor acknowledge it, and shall try again at the next pass. | K11 8.6 |
| PRS-R89 | E | When a list's size is not the desktop's, the presenter shall say the new size, detach, and try to attach at the next pass. | K11 8.8 |
| PRS-R90 | E | When it attaches again to a desktop of another size than before, the presenter shall rebuild the display for the new scale. | K11 8.8 |
| PRS-R91 | E | When it finds that wimpd has cleared `attached`, the presenter shall store 1 there again and upload the next list whole. | K11 8.6 |
| PRS-R92 | U | The presenter shall acknowledge each list it uploads by storing the list's `frame` in `ack` with release order, after the last call that reads the list's pixels and a `glFlush()`. | K11 8.6, HLD-R05 |
| PRS-R93 | U | The presenter shall acknowledge a list before it draws, so that wimpd's next frame waits for no drawing of the presenter's. | K11 1, HLD-R11 |
| PRS-R94 | U | The presenter shall read the composed layer's or a window's pixels only for a list that it has not yet acknowledged. | K11-R06, K11 8.4 |
| PRS-R95 | S | While the late take is on, a frame was shown at the panel's last refresh, no program's GPU layer has had a new frame drawn within 100 ms, the refresh is 12 ms or longer, and no screenshot, first frame or dark panel is in hand, the presenter shall not take a list or draw before the next refresh less its lead (`presenter/late.h`). | K11 8.6 |
| PRS-R96 | E | When a frame whose work began within 1.5 ms of the end of such a wait is shown more than half a refresh after the one it was meant for, the presenter shall lengthen the lead by half, to at most the refresh less 1 ms, double the number of frames in time after which it shortens it (300 at first, 19200 at most), and say so. | K11 8.6 |
| PRS-R97 | E | When that number of held frames has been shown in time, the presenter shall shorten the lead by 1 ms, to at least 5 ms. The lead at the start is 6 ms. | K11 8.6 |
| PRS-R98 | E | When it is about to take a list, and when a frame has been shown, the presenter shall store in `take_at`, if the table holds it, when it will next take one, or 0 if it cannot say. | K11 8.6 |
| PRS-R99 | U | The presenter shall read its switch once a second from `/run/roslin/user/take`, else `/run/roslin/take`, following no link: `early` turns the late take off, `pointer` sets `WL_TAKE_POINTER` beside it, and no file or any other word leaves it on. | K11 8.6 |

### 5.8 Uploading

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R100 | E | When a list is the first uploaded since it attached or made the display, or its epoch differs from that of the last list uploaded, the presenter shall upload the composed layer and every window whole. | K11-R21 |
| PRS-R101 | E | When a list's `full` is set, the presenter shall upload the composed layer whole. | K11-R21 |
| PRS-R102 | U | Otherwise the presenter shall upload, of the composed layer, each of the list's first 256 damage rectangles that lies wholly inside the layer, and nothing else of it. | K11-R21 |
| PRS-R103 | U | The presenter shall read the composed layer with the stride `width * 4` it attached with, never the list's. | K11 12 |
| PRS-R104 | U | The presenter shall hash each list's layer count and, for each layer after the first, its kind, id, box, generation, rectangle count and rectangles, with 64-bit FNV-1a. | K11 8.6 |
| PRS-R105 | E | When a list is uploaded whole, its `full` is set, or its hash differs from the last list's, the presenter shall make the frame's damage the whole desktop; otherwise it shall add the list's damage rectangles. | K11 8.6 |
| PRS-R106 | U | The presenter shall show a window from its surface only when its layer has rectangles, a buffer of 0 or 1, a positive width and height, a `stride * h` no more than one buffer of the list's surface size, and `w * 4` no more than its stride. | K11 8.6, K11-R20 |
| PRS-R107 | E | When a list names a window it holds no entry for, the presenter shall ask wimpd for its surface, check with `fstat` that the memory holds `wd_surface_size()` of the table's surface size, map that read-only and keep it in a free entry. | K11-R20 |
| PRS-R108 | U | The presenter shall hold at most 256 windows' entries. | K11 13 |
| PRS-R109 | X | If a window's buffer, placed by the list's surface size, would end past its mapping, then the presenter shall read none of it. | K11-R20 |
| PRS-R110 | E | When a window's size differs from its texture's, the presenter shall make a new texture of the window's size. | K11 8.6 |
| PRS-R111 | E | When a window's frame differs from the one its texture holds, the presenter shall upload the window's damage box, clipped to the window, if the texture holds the frame named as the base, and otherwise the whole buffer. | K11-R21 |
| PRS-R112 | S | While a window's frame is the one its texture holds, the presenter shall upload none of it, unless the list is uploaded whole. | K11-R21 |
| PRS-R113 | E | When it uploads a window, the presenter shall add the window's screen rectangles to the frame's damage. | K11 8.6 |
| PRS-R114 | E | When it has acknowledged a list, the presenter shall drop each window and GPU layer it holds that the list does not name. | K11 8.6 |
| PRS-R115 | U | The presenter shall read a row of a buffer as `stride / 4` pixels long and upload with an unpack alignment of 4. | K11 8.6 |

### 5.9 Windows not had

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R120 | X | If a window's surface cannot be had, then the presenter shall count it, say so on the first failure and every 1024th, and leave the window undrawn. | K11 10.2 |
| PRS-R121 | S | While windows of the last list have no surface, the presenter shall ask for them again at each pass, for at most 40 passes after that list. | K11 8.6 |
| PRS-R122 | E | When it gets a window so, the presenter shall upload it whole, add its rectangles to the damage and draw a frame. | K11 10.2 |
| PRS-R123 | E | When every window not had at a list has been got, the presenter shall say so. | K11 10.2 |

### 5.10 GPU layers

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R130 | U | The presenter shall show at most 16 GPU layers at once, and pass over a GPU layer when it holds 16. | K11 13 |
| PRS-R131 | X | If a GPU layer has no rectangles, or names fewer than 1 or more than 4 buffers, or a width or height outside 1 to 8192, then the presenter shall not import it. | K11-R20 |
| PRS-R132 | X | If EGL lacks `eglCreateImageKHR`, `glEGLImageTargetTexture2DOES` or `EGL_EXT_image_dma_buf_import`, then the presenter shall say that GPU layers are not shown and show none. | K11 8.7 |
| PRS-R133 | E | When a list names a GPU layer that is new, or of another generation than the one imported, the presenter shall drop any old import and ask wimpd for the layer's block, its wake and each of its buffers. | K11 8.7 |
| PRS-R134 | U | The presenter shall map a block read-write, 4096 bytes, only when `fstat` gives its memory at least that size. | K11-R20 |
| PRS-R135 | X | If the block cannot be had or mapped, its `magic` is not `WL_GPU_MAGIC`, or there is no wake, then the presenter shall say that wimpd gives no block or wake and not show the layer. | K11 8.7 |
| PRS-R136 | U | The presenter shall import each buffer as an EGL image of `EGL_LINUX_DMA_BUF_EXT` with the layer's size, fourcc, offset and stride, and with its modifier unless that is `DRM_FORMAT_MOD_INVALID`, bind it to a texture clamped at its edges, and close the buffer's descriptor. | K11 8.7 |
| PRS-R137 | X | If wimpd gives no descriptor for a buffer, or EGL refuses one, then the presenter shall say the EGL error, format, size, stride and modifier, drop the layer and leave the window's own pixels to show. | K11 10.2 |
| PRS-R138 | E | When it has imported a layer, the presenter shall say its window, buffers, size, format and modifier. | K11 10.2 |
| PRS-R139 | U | The presenter shall make each GPU wake non-blocking, wait on it in its `poll()`, and drain it at each pass, taking what is new from the `posted` word alone. | K11 8.6 |
| PRS-R140 | E | When a GPU layer's `posted` word, read with acquire order, differs from the one last drawn and names a frame, the presenter shall draw a frame and add the layer's rectangles to its damage. | K11 8.7 |
| PRS-R141 | U | The presenter shall draw each GPU layer after the windows, from the buffer its newest `posted` word names, scaled from the buffer onto the layer's box, its rows taken from the bottom up, and its alpha ignored. | K11-R26 |
| PRS-R142 | S | While a GPU layer has posted no frame (frame number 0), the presenter shall not draw it, so that the window's own pixels show. | K11 8.7 |
| PRS-R143 | X | If the posted buffer number is not below the layer's buffer count, then the presenter shall draw the frame it last drew of that layer, and none when it has drawn none. | K11 10.2 |
| PRS-R144 | U | The presenter shall sample a GPU layer linearly when the scale is not whole, the box's size differs from the buffer's or the magnifier is enlarging it, and at the nearest texel otherwise. | K11 8.6 |
| PRS-R145 | E | When a frame with GPU layers in it is on the panel, by its flip's event or by the first frame's mode set, the presenter shall store each such layer's drawn `posted` word in its `shown` with release order, add 1 to its `flips`, and wake every waiter on `shown`'s futex. | K11-R26 |
| PRS-R146 | U | The presenter shall write only `shown` and `flips` in a block. | K11 12 |
| PRS-R147 | E | When the whole of what a frame must draw lies inside one rectangle of a GPU layer that has posted a frame, the presenter shall draw nothing under the GPU layers in that frame, unless the glow is shown and the frame goes through no last pass (PRS-R291). | K11 8.6 |
| PRS-R148 | U | The presenter shall pass over what lies under a GPU layer only when that layer will be drawn in the frame. | K11 8.6 |
| PRS-R306 | S | While at least 40 frames with a program's new frame in them were shown in the last second, and until fewer than 25 were, the presenter shall hold `gt_min_freq_mhz` of the panel's card at 92 hundredths of `gt_max_freq_mhz`, rounded down to 50 MHz, if that is more than its own value (`presenter/gpuclock.h`). | docs/GPU-LAYER.md 6 |
| PRS-R307 | X | If the machine is on its battery, or the heat guard's reading is over 85 C, is missing or is more than 10 seconds old, then the presenter shall hold no such floor; after a reading over 85 C, not until one of 75 C or less. | docs/GPU-LAYER.md 6 |
| PRS-R308 | E | When it stops holding the floor, leaves the card or ends, the presenter shall put back the value that was there before, unless another has been set since. | docs/GPU-LAYER.md 6 |
| PRS-R309 | E | When it starts and finds `/run/roslin/gpu-clock`, which it writes before it sets a floor, the presenter shall put back the value that the note gives, unless another has been set since, and remove the note. | docs/GPU-LAYER.md 6 |
| PRS-R310 | X | If the panel's card has no `gt_min_freq_mhz` that it may write, then the presenter shall set no clock. | docs/GPU-LAYER.md 6 |
| PRS-R311 | U | The presenter shall read and write the files of PRS-R306 to PRS-R310 on a thread that no frame waits for. | docs/GPU-LAYER.md 6 |

### 5.11 The pointer and the cursor plane

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R155 | U | The presenter shall copy the pointer from the table only after reading an even `pointer.seq`, and keep the copy only when it is the same after, trying at most 2000 times. | K11 8.6, HLD-R03 |
| PRS-R156 | E | When it makes the display, the presenter shall put the pointer on the cursor plane only when the scale is whole and 64 times it fits the card's cursor width and height (64 by 64 when the card does not say), and say where the pointer is drawn. | K11 8.6 |
| PRS-R157 | U | The presenter shall make the plane's buffer a square dumb buffer of 32 bits a pixel, its side the smaller of the card's cursor width and height. | K11 8.6 |
| PRS-R158 | X | If the dumb buffer cannot be made or mapped, then the presenter shall draw the pointer in the frame. | K11 8.6 |
| PRS-R159 | E | When the pointer's shape count changes, or the pointer is shown after being hidden, the presenter shall copy its picture into the plane's buffer with each pixel made a square whose side is the scale and seen through the night light, and the rest transparent. | K11 8.6 |
| PRS-R160 | X | If the plane refuses the picture, then the presenter shall say so and draw the pointer in the frame until it next makes the display. | K11 8.6 |
| PRS-R161 | U | The presenter shall place the plane at the picture's top left times the scale plus the desktop's offset on the panel, and move it only when that place changes. | K11 8.6 |
| PRS-R162 | E | When wimpd hides the pointer, the presenter shall hide the plane. | K11 8.6 |
| PRS-R163 | S | While the panel is lit, the presenter shall move the plane in the same pass as it reads the pointer, whether or not a frame is drawn or in flight. | K11 8.6 |
| PRS-R164 | S | While the panel is dark, the presenter shall not move the plane. | K11 8.6 |
| PRS-R165 | E | When the pointer has moved, changed or been shown or hidden, and the plane does not hold it, the presenter shall draw a frame. | K11 8.6 |
| PRS-R166 | U | When it draws the pointer in the frame, the presenter shall draw it last, blended with `GL_ONE, GL_ONE_MINUS_SRC_ALPHA`, from a texture filled again when its shape count changes. | K11 8.6, K11-R12 |
| PRS-R167 | U | The presenter shall add to the damage the pointer's old and new boxes when it is drawn in the frame and has moved or changed, and its old box when it leaves the frame. | K11 8.6 |

### 5.12 Damage and drawing

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R175 | U | The presenter shall keep a frame's damage as the one rectangle of desktop pixels that holds every rectangle added to it. | K11 15 |
| PRS-R176 | U | The presenter shall draw a frame's damage joined with the damage of the frames drawn since the buffer was last drawn, by its age, from a history of 4 frames. | K11 8.6 |
| PRS-R177 | X | If buffer age is not in use, or the age is unknown, 0 or more than 4, then the presenter shall draw the whole panel. | K11 8.6 |
| PRS-R178 | U | The presenter shall scissor a frame to its damage in panel pixels, with a margin of 2 pixels, within the panel. | K11 8.6 |
| PRS-R179 | E | When a frame has no damage, the presenter shall draw one pixel, which comes out as before. | K11 8.6 |
| PRS-R180 | U | Unless it passes over what lies under the GPU layers, the presenter shall clear to black, draw the composed layer over the desktop, and then each window's rectangles in the list's order, each unblended and opaque. | K11-R12 |
| PRS-R181 | U | The presenter shall draw a window's screen pixel (x, y) from its texel (x − `box.x0`, y − `box.y0`). | K11 5.1 |
| PRS-R182 | U | The presenter shall swap blue and red for the composed layer, the pointer and a window of `WL_FORMAT_BGRA8888_PREMUL`, and for no other. | K11 5.1 |
| PRS-R183 | E | When it has made the display, or has lit the panel, the presenter shall draw the whole desktop in the next frame. | K11 8.6, 8.9 |
| PRS-R184 | S | While no list has been uploaded since it attached or made the display, the presenter shall draw no frame. | K11 8.6 |
| PRS-R185 | U | The presenter shall draw a frame only when something it shows has changed, a screenshot is asked for, or the frame is the display's first. The pointer, the magnifier's place, the glow's strength and the moving backdrop's next step are among the things that change with no list. | K11 8.6 |
| PRS-R186 | U | The frame the presenter draws shall equal wimpd's own picture of the same scene, pixel for pixel, at a scale of 1, but for the glow of PRS-R303 and what moves over the backdrop. | K11-R11 |
| PRS-R303 | S | While the table's `remote` word is not 0, the presenter shall draw a red glow along the panel's four edges, over everything but the pointer. | K11 5.1 |
| PRS-R304 | E | When `remote` changes from one value that is not 0 to another, the presenter shall draw the glow at its brightest, and let it fade to its still strength. | K11 5.1 |
| PRS-R305 | S | While the glow is still and nothing else changes, the presenter shall draw no frame. | K11 5.1 |

### 5.13 Showing a frame

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R190 | U | The presenter shall show each frame by `eglSwapBuffers()`, then lock the GBM surface's front buffer and give it a DRM framebuffer. | K11 8.6 |
| PRS-R191 | U | The presenter shall make a buffer's framebuffer once and keep it with the buffer, with the buffer's modifier when it has one and a single plane, and without one otherwise. | K11 8.6 |
| PRS-R192 | X | If the kernel refuses the framebuffer without a modifier, then the presenter shall say so and exit with status 1. | K11 5.9 |
| PRS-R193 | E | When it shows the first frame after making the display, the presenter shall set the CRTC with that frame's buffer, the connector and the mode, and count the frame on the panel at once. | K11 8.6 |
| PRS-R194 | U | The presenter shall show every later frame by a page flip that asks for an event. | K11 8.6 |
| PRS-R195 | S | While a flip is in flight, the presenter shall draw no frame. | K11-R22 |
| PRS-R196 | E | When the card is readable, the presenter shall handle its events; at a flip's event it shall give back to GBM the buffer that was on the panel and report the GPU layers' frames shown, but on virtio-gpu as PRS-R312 says. | K11 8.6 |
| PRS-R312 | O | Where the card is virtio-gpu and EGL has `EGL_ANDROID_native_fence_sync`, the presenter shall make a fence at a flip's event and count the flip as done only when the fence is signalled, since that card's event comes at once and our QEMU signals the fence when the Mac has shown the frame. | docs/QEMU-METAL.md |
| PRS-R197 | X | If `eglSwapBuffers()` fails, GL reports `GL_OUT_OF_MEMORY`, or the flip or mode set is refused, then the presenter shall say so and rebuild the display. | K11-R24 |

### 5.14 The main loop

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R200 | U | The presenter shall run on one thread, beside the clock's own thread (PRS-R311), and wait in one `ppoll()` (the `poll()` of this document) on the wake, the card, its GPU layers' wakes, the fence of PRS-R312 and the kernel's uevents. | K11 9 |
| PRS-R201 | U | The presenter's `poll()` shall wait at most 250 ms while it has wimpd and a display, and at most 100 ms otherwise; and no longer than until the next frame of a recording, the moving backdrop, the glow or one held back is due. | K11 8.6 |
| PRS-R202 | X | If `poll()` fails with an error other than `EINTR`, then the presenter shall leave its loop and end as on SIGTERM, with status 0. | K11 5.9 |
| PRS-R203 | E | When `poll()` returns while it has wimpd and a display, the presenter shall drain the wake and every GPU wake before it does anything else in the pass. | K11 8.6 |
| PRS-R204 | S | While it has wimpd and no display, the presenter shall drain the wake, so that its `poll()` waits as long as PRS-R201 says. | K11 8.6 |
| PRS-R205 | U | In each pass the presenter shall read the pointer and move the plane before it looks whether a flip is in flight, and take a list only when none is. | K11 8.6 |

### 5.15 Blanking

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R210 | S | While the table's length holds the blanking words and `blank` is non-zero, the presenter shall keep the panel dark; otherwise it shall keep it lit. | K11 8.9, K11 5.1 |
| PRS-R211 | U | The presenter shall darken or light the panel only while no flip is in flight. | K11 8.9 |
| PRS-R212 | E | When it darkens the panel, the presenter shall set the connector's DPMS property to off (3) and turn off each backlight. | K11 8.9 |
| PRS-R213 | E | When it lights the panel, the presenter shall set the connector's DPMS property to on (0), unless the display has shown no frame yet, and turn on each backlight. | K11 8.9 |
| PRS-R214 | U | The presenter shall turn a backlight on or off by writing 0 or 4 to its `bl_power`, for each entry of `/sys/class/backlight` whose name does not hold `appletb`, only when the file does not already say so, and leave its brightness alone. | K11 8.9 |
| PRS-R215 | X | If the connector has no DPMS property, or setting it fails, then the presenter shall say so and still turn the backlights. | K11 8.9 |
| PRS-R216 | E | When it has darkened or lit the panel, the presenter shall store 1 or 0 in `blanked` with release order, when the table's length holds the blanking words. | K11 5.1 |
| PRS-R217 | U | The presenter shall say when it darkens the panel and when it lights a dark one, but not at the first lighting of a panel that was never dark. | K11 5.9 |
| PRS-R218 | S | While the panel is dark, the presenter shall draw no frame, and still take, upload and acknowledge every list. | K11 8.9, HLD-R11 |
| PRS-R219 | S | While the panel is dark, the presenter shall not look whether the panel has gone. | K11 8.9 |
| PRS-R220 | E | When it lights the panel, the presenter shall draw the whole desktop at the next frame and look at the panel again 2 s later. | K11 8.9 |
| PRS-R221 | E | When it makes the display while `blank` is set, the presenter shall turn the output off by setting the CRTC with no framebuffer, so that the kernel's console does not keep the panel through the blank. | K11 8.9 |
| PRS-R222 | E | When wimpd goes while the panel is dark, the presenter shall light it before it detaches. | K11 8.9 |

### 5.16 Losing wimpd

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R230 | E | When the wake reports a hang-up or an error, the presenter shall take wimpd as gone, say that the last frame stays until wimpd is back, and detach. | K11 8.6 |
| PRS-R231 | S | While it has no wimpd, the presenter shall keep its display, its DRM mastership and the last frame on the panel. | K11-R23 |
| PRS-R232 | E | When it attaches to a new wimpd of the same size, the presenter shall keep its display and upload the first list whole. | K11-R23 |
| PRS-R233 | S | While it has no wimpd and no display, the presenter shall not make one. | K11 8.6 |

### 5.17 Losing the display

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R240 | S | While it has a display, no flip is in flight and the panel is not dark, the presenter shall look every 2 s whether its connector is disconnected or the mode of PRS-R59 and PRS-R59a has another size. | K11-R24 |
| PRS-R313 | E | When the kernel sends a uevent with `HOTPLUG=1`, the presenter shall read the connector afresh and look as PRS-R240 says as soon as no flip is in flight, without waiting for the 2 s. | K11 8.6 |
| PRS-R314 | E | When it has attached and made the display, the presenter shall store the panel's width and height in `panel`, when the table's length holds it. | K11 5.1 |
| PRS-R241 | E | When the connector cannot be read, is disconnected or has a mode of another size, the presenter shall say that the panel has changed and rebuild the display. | K11-R24 |
| PRS-R242 | X | If a flip's event has not come within 1000 ms, then the presenter shall say that the flip was not answered and rebuild the display. | K11-R24 |
| PRS-R243 | E | When SIGUSR2 comes, the presenter shall say that the display is made again and rebuild it. | K11 5.9 |
| PRS-R244 | E | When it takes the display down, the presenter shall forget every texture and GPU import and the last list, but keep the windows' mappings. | K11 8.6 |
| PRS-R245 | E | When it takes the display down, the presenter shall free every resource of the card, the cursor plane's mapping included, so that closing the card gives up DRM mastership. | K11-R19, HLD-R19 |
| PRS-R246 | S | While it has wimpd and no display, the presenter shall try to make it once a second. | K11-R24 |
| PRS-R247 | E | When it has made the display again, the presenter shall fill every texture again from wimpd's memory, from the next list. | K11 10.2 |

### 5.18 Screenshots

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R250 | E | When SIGUSR1 comes, the presenter shall draw a frame with the pointer in it, read the panel's pixels back before the swap, and write them as a binary PPM (P6) of the panel's size, top row first. | K11 5.9 |
| PRS-R251 | U | The presenter shall write the screenshot to the `--shot` file, or to `/run/roslin/present-shot.ppm`, in root's folder, when none is given. | K11-R29 |
| PRS-R252 | U | The presenter shall open the screenshot's file by removing whatever has its name and then creating it with `O_EXCL`, `O_NOFOLLOW` and `O_CLOEXEC`, mode 0600. | K11-R29 |
| PRS-R253 | X | If the file cannot be made or memory cannot be had, then the presenter shall say that it cannot write the picture and write nothing. | K11 10.2 |
| PRS-R254 | X | If writing or closing the file fails, then the presenter shall say so and remove the file. | K11 10.2 |
| PRS-R255 | E | When the screenshot is written, the presenter shall say its path and size. | K11 5.9 |
| PRS-R256 | S | While the panel is dark or a flip is in flight, the presenter shall keep a screenshot asked for until it next draws a frame. | K11 5.9 |
| PRS-R257 | E | When a screenshot's frame drew the pointer while the cursor plane holds it, the presenter shall draw the next frame without it, so that the panel shows one pointer. | K11 8.6 |

### 5.19 Signals and ending

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R260 | U | The presenter's signal handlers shall only set a flag, and the main loop shall act on it. | K11 9 |
| PRS-R261 | E | When SIGTERM or SIGINT comes, the presenter shall leave its loop, light the panel if it is dark, store 0 in `attached`, say that it is ending, hide the cursor plane, give up DRM mastership, remove its pid file and exit with status 0. | K11 5.9 |
| PRS-R262 | E | When it ends with status 1, the presenter shall remove its pid file. | K11 5.9 |

### 5.20 What it trusts

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R270 | U | The presenter shall check with `fstat` the size of each memory wimpd gives it before it maps it, and never read past the size it checked. | K11-R20, HLD-R04 |
| PRS-R271 | U | The presenter shall bound every index it takes from a list by the table's arrays: 256 layers, 4096 rectangles and 256 damage rectangles, whatever counts the list holds. | K11-R20 |
| PRS-R272 | U | The presenter shall clip a window's damage box to the window before it uploads. | K11 12 |
| PRS-R273 | U | The presenter shall write only `ack`, `attached`, `blanked`, `take_at`, `take_flags` and `panel` in the table. | K11 12 |
| PRS-R274 | U | The presenter shall read `blank` and write `blanked` only when the table's length holds them, so that an older wimpd's table leaves the panel lit. | K11 5.1 |
| PRS-R276 | U | The presenter shall read `depth` only when the table's length holds it, and take any value that is not a `WDEPTH_` value (`proto/wimpd_depth.h`) as 16 million colours. | docs/DEPTH.md |
| PRS-R275 | U | The presenter shall ask wimpd only for `WD_CTL_LAYERS`. | K11-R15, HLD-R12 |

### 5.21 The build

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R280 | U | `tools/build-present.sh` shall build `presenter/roslin-present.c` with zig 0.15 for `$ARCH-linux-gnu`, `ARCH` being `x86_64` (the default) or `aarch64`, at glibc 2.38 (or `$GLIBC`), `-O2 -Wall`, against the headers and libraries that `tools/gl-sysroot.sh` finds, to `out/$ARCH/roslin-present` or the path given. | K11 11 |
| PRS-R281 | U | `tools/build-present.sh` shall link the presenter with `libEGL`, `libGLESv2`, `libgbm`, `libdrm` and `libm`, and with nothing of ROSLIN's but the headers of `proto/` and `presenter/`. | K11 11 |
| PRS-R282 | U | `tools/build-present.sh` shall link through `tools/zigwrap`, so that the presenter has a build ID and its debugging data split off. | K20 |
| PRS-R283 | X | If there is no zig at `$ZIG`, or no `libgbm.so` in the sysroot, then `tools/build-present.sh` shall say so and exit with status 1. | K11 11 |

### 5.22 The colour depth (docs/DEPTH.md)

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R290 | S | While the table's `depth` is 16 million colours and the night light is off, the presenter shall draw each frame straight onto the panel, with no texture for the frame and no further pass. | docs/DEPTH.md |
| PRS-R291 | S | While `depth` is another depth or the night light is on, the presenter shall draw each frame into a texture of the panel's size, through the frame's scissor, and then draw that part of the texture onto the panel through the depth's pass, which gives each pixel the colour `wd_depth_pixel` (`proto/wimpd_depth.h`) gives it: the Wimp's 16 colours, RISC OS's 256, 5:6:5, or 16 or 256 greys. | docs/DEPTH.md |
| PRS-R292 | U | In 16 colours and 16 greys, the presenter shall leave a pixel that is one of the palette's colours as it is, and dither any other by a 4 x 4 Bayer threshold in panel pixels. | docs/DEPTH.md |
| PRS-R293 | U | The presenter shall draw the pointer after the depth's pass, in its own colours seen through the night light. | docs/DEPTH.md |
| PRS-R294 | E | When a list's `depth` differs from the one in use, the presenter shall take it, say so in the log, and draw the whole frame again. | docs/DEPTH.md |
| PRS-R295 | X | If the frame's texture cannot be made, then the presenter shall say so and show the frame in 16 million colours. | docs/DEPTH.md |
| PRS-R296 | O | Where the driver has `GL_EXT_disjoint_timer_query` and `ROSLIN_PRESENT_TIMER` is not `0` (on the Raspberry Pi's V3D, only where it is `1`: a query there makes the GPU draw each frame twice), the presenter shall add to its line of timings the GPU's own time a frame for drawing and for the depth's pass, from queries it reads only when their results are ready. | docs/DEPTH.md |
| PRS-R297 | S | While the list has a `WL_BACKDROP` layer whose id it knows (`WMOV_SNOW` to `WMOV_FIREFLIES`) with rectangles and the panel is lit, the presenter shall draw what the id names, snow, leaves, petals, seeds or fireflies, in those rectangles, after the composed layer and before the windows, at 1 less the composed layer's alpha of its strength. | docs/SEASONS.md |
| PRS-R298 | S | While anything is drawn moving over the backdrop (the snow, here and below), the presenter shall draw a frame for it at most 30 times a second, each with every rectangle of the backdrop in its damage, and shall draw any other frame with the snow as it was in the last of them. | docs/SEASONS.md |
| PRS-R299 | S | While the backdrop has no rectangles, the list has no such layer, or the panel is dark, the presenter shall draw no frame for the snow. | docs/SEASONS.md |
| PRS-R300 | X | If a moving backdrop's shader does not compile or link, then the presenter shall say so and show the still backdrop. | docs/SEASONS.md |
| PRS-R301 | S | While the list ends with a `WL_LENS` layer and `lens_at` names a place, the presenter shall draw the layers below it again in its rectangles, enlarged round that place, with each pixel a square or smooth as its flags say. | docs/CLOSEUP.md |
| PRS-R302 | S | While neither `lens_at` nor anything in the part shown changes, the presenter shall draw no frame for the lens. | docs/CLOSEUP.md |
| PRS-R315 | S | While the table's `night` is 1 to 100, the presenter shall multiply each pixel's red, green and blue in its last pass by `wd_night_gun()` (`proto/wimpd_night.h`), after the colour depth. Any other value, or a table too short for the word, is no night light. | docs/NIGHT.md |
| PRS-R316 | E | When a list's `night` differs from the one in use, the presenter shall take it, say so in the log, make the cursor plane's picture again and draw the whole frame again. | docs/NIGHT.md |

### 5.23 Pictures and recordings (docs/CAPTURE.md)

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R320 | E | When the recorder's page has a request that it has not answered, and it has taken the list numbered `after` or a later one with every window of it had, the presenter shall draw the box asked for at the size asked for, from the textures that the panel's frames are drawn from, and write it into the memory of `WL_FD_CAPTURE_PIX` as opaque B G R A, top row first. | docs/CAPTURE.md 4.1 |
| PRS-R321 | U | A picture and a recording shall have the GPU layers, the moving backdrop and the colour depth in them, the pointer only when the flags ask for it, and neither the night light nor the glow. A picture has the magnifier's enlargement unless the flags refuse it; a recording always has it. | docs/CAPTURE.md, docs/NIGHT.md |
| PRS-R322 | E | When it has answered a request, the presenter shall store `request << 1` in `done`, plus 1 if the picture was made, and write a byte to the pipe of `WL_FD_CAPTURE_DONE`. | docs/CAPTURE.md 4.1 |
| PRS-R323 | X | If the box is empty or goes outside the desktop, the size is less than 1 or more than GL's largest texture, or the memory given is too short, then the presenter shall make no picture. | docs/CAPTURE.md 4.1 |
| PRS-R324 | S | While the page names a recording, `stream_on` is set and a list numbered `stream_after` or later has been taken, the presenter shall draw again, at the recording's size, the one rectangle that holds all that changed since the recording's last frame, and give those pixels in the next slot with their box and time. | docs/CAPTURE.md 4.2 |
| PRS-R325 | U | The presenter shall begin a recording's frame no sooner than `stream_min_us` after the last, less 3 ms where that is more than 12 ms. | docs/CAPTURE.md 4.2 |
| PRS-R326 | U | The presenter shall read a recording's frame into a pixel buffer and copy it to its slot at a later pass, when a fence says that the GPU has finished, with at most two such reads on their way, and never wait for the GPU. | docs/CAPTURE.md 5 |
| PRS-R327 | X | If the next slot is still full, then the presenter shall count it in `late` and keep the change for a later frame. | docs/CAPTURE.md 4.2 |

### 5.24 Pages that the Mac draws (our QEMU)

| id | pat. | requirement | trace |
|---|---|---|---|
| PRS-R330 | O | Where wimpd gives a descriptor for `WL_FD_HOST` that is `/dev/rosgd-shm` itself, the presenter shall map the one block of it that holds the pages' places. It shall take no other file for it. | K11 5.1 |
| PRS-R331 | E | When it shows a frame, the presenter shall first write the place, in panel pixels, of each `WL_HOST` layer of the list, 16 at most, in that block, with `frame` odd while they change, and draw nothing for them. | K11 5.1 |
| PRS-R332 | E | When it detaches or ends, the presenter shall write in the block that there are no pages. | K11 5.1 |

## 6. Interfaces

K11 holds them; this document does not repeat them.

| interface | where |
|---|---|
| the layer list, its fields, writers and limits | K11 5.1; `proto/wimpd_layers.h` |
| `WD_CTL_LAYERS` and its handles | K11 5.2 |
| a GPU layer's block | K11 5.5 |
| the surface's layout, `wd_surface_size()` and `wd_surface_buffer()` | K11 7.1; `proto/wimpd_proto.h` |
| the command line, exit statuses, signals and the timing line | K11 5.9 |
| the presenter's tables | K11 7.7 |
| `ROSLIN_PRESENT_WHOLE` and the `roslin-present` options | K11 11 |
| the screenshot's name and opening | `presenter/shot.h` |

## 7. Verification

The suites are rows of `tests/suites.tab` (HLD-R28, K11 14). None of them
runs the presenter on a card.

| test | requirements |
|---|---|
| `smalltest` (`tests/smalltest.c`) | PRS-R251, PRS-R252 |
| `gpuclocktest` (`tests/gpuclocktest.c`), on made-up files | PRS-R306 to PRS-R310 |
| `latetest` (`tests/latetest.c`), on made-up times | PRS-R95 to PRS-R98 |
| `remotetest`, the glow on made-up times | PRS-R303 to PRS-R305 |
| `snowtest`, in a box | PRS-R176, PRS-R178, PRS-R218, PRS-R297 to PRS-R299 |
| `closeuptest`, in a box | PRS-R301, PRS-R302 |
| `capturetest`, in a box | PRS-R320 to PRS-R325 |
| `tests/run-image.sh` (a booted image in QEMU, where there is no GPU: roslin-init starts the presenter and it ends in its first seconds) | PRS-R11 or PRS-R64, as the machine gives |
| `presenter/trial/game.sh`, by hand beside BOX: the presenter's PPM against wimpd's PNG of a still screen | PRS-R180 to PRS-R182, PRS-R186, PRS-R250 |
| `presenter/trial/bench.sh` and `gpu.sh`, by hand: the GPU's busy time and the timing lines | PRS-R24, PRS-R25, PRS-R141, PRS-R145, PRS-R147, PRS-R176 |

`snowtest`, `closeuptest` and `capturetest` run `roslin-present.c` itself in a box, built with
`-DPRESENT_SOFT` on Mesa's software GL with a stand-in display
(`presenter/present_soft.h`): its uploads, its drawing, its main loop and its
blanking, but not the card, GBM, the page flip or the cursor plane
(docs/SEASONS.md). Every eighth frame is drawn a second time, whole, and
the two must be the same.

`layertest` acts as a presenter of its own and checks wimpd's side of the
list; it runs none of `roslin-present.c`. The GPU helpers' suites
(`rosapps-movies-gl`, `rosapps-metropole-gl`) use the stand-in presenter
of `gfx/gpulayer/gpl_soft.h`, not this one.

Tests we want:

- `roslin-present` against a wimpd on a card of the kernel's `vkms`, for the
  card, the page flip and the cursor plane that `snowtest`'s stand-in has not;
- a table that is short, of the wrong version, or of a stride that is not
  `width * 4`, and a composed layer, surface or block shorter than it
  should be (PRS-R32 to PRS-R34, PRS-R107, PRS-R134, PRS-R270);
- a list whose counts and indices are out of range (PRS-R88, PRS-R271);
- a wimpd that stops answering a `WD_CTL_LAYERS` request, then SIGTERM
  (PRS-R50, PRS-R261);
- the display rebuilt with the pointer on the cursor plane, by SIGUSR2,
  and the display made again (PRS-R245);
- the panel unplugged and plugged in again, and the processor time while
  it is away (PRS-R204, PRS-R241, PRS-R246);
- `blank` set and cleared, with DPMS and `bl_power` read back, and a
  start while `blank` is set (PRS-R212 to PRS-R221);
- wimpd killed and started again at the same size and at another
  (PRS-R230 to PRS-R232, PRS-R90);
- a screenshot with the pointer on the cursor plane, and the frame after
  it (PRS-R250, PRS-R257);
- a GPU layer that posts a buffer number out of range before any good
  frame (PRS-R143, PRS-R148).

## 8. Where the code does not yet keep a requirement

Worst first.

| requirement | what the code does |
|---|---|
| PRS-R50 | `layers_fd()` writes its request and reads the reply on a blocking socket with no time limit (`roslin-present.c`:644, 650 to 655; the socket at 2725 has neither `O_NONBLOCK` nor `SO_RCVTIMEO`), and `read_all()` repeats `recvmsg()` on `EINTR` (`roslin-present.c`:623, 624). The handlers are set with `signal()` (`roslin-present.c`:2968 to 2971), which in glibc restarts the call. A wimpd that accepts but does not answer (its Wimp thread held, as by WD-R200) holds the presenter inside `wimpd_attach()`, `win_of()` or `gpu_of()` without limit: it shows no GPU frame, moves no pointer, and does not end on SIGTERM. Confirmed in the code. Medium. |
| PRS-R204 | When it has wimpd but no display, the main loop `continue`s (`roslin-present.c`:3095) before it drains the wake (`roslin-present.c`:3097). A byte left in the wake makes every later `poll()` (`roslin-present.c`:3081) return at once, and wimpd writes one for each list it publishes, so the loop turns without waiting until the display is made again: a processor's worth of work for as long as a panel is unplugged. Confirmed in the code; the processor time needs a run to confirm. Medium to low. |
| PRS-R94 | Two paths read pixels of a list already acknowledged, whose buffers wimpd no longer holds (it releases them at its next `ready()` once `ack` is seen, `wimpd/display_layers.cpp`:111 to 115). `retry_missing()` uploads a window not had at the list (`roslin-present.c`:1643) after `upload_list()` has stored `ack` (`roslin-present.c`:1603). And `display_down()` sets `g_have` to 0 and `g_last` to ~0 (`roslin-present.c`:2795), so after a rebuild the same list is taken again and uploaded whole (`roslin-present.c`:3140 to 3173). A task that draws into the old front buffer meanwhile leaves a torn window in the texture, and the next list, whose base is the frame the texture claims, uploads only its damage, so the tear stays until those pixels change. The paths are confirmed in the code; a visible tear needs a run to confirm. Low. |
| PRS-R257 | A screenshot draws the pointer into the frame even when the plane holds it (`draw(!on_plane \|\| g_shot)`, `roslin-present.c`:3196). The next frame would take it out (`dmg_frame()`, `roslin-present.c`:1689 to 1695), but `need` is cleared (`roslin-present.c`:3213) and a pointer on the plane asks for no frame (`roslin-present.c`:3116, 3117), so the pointer's picture stays on the panel where it was, beside the moving one, until something else is drawn. Confirmed in the code; needs a run to confirm on a panel. Low: it follows SIGUSR1 only. |
| PRS-R148 | `draw()` passes over what lies under a GPU layer when the layer's `posted` word names any frame (`roslin-present.c`:2161), but then draws nothing of the layer when the buffer number is out of range and no good frame has been drawn (`roslin-present.c`:1872, 1873). That part of the frame keeps whatever the buffer held. Confirmed in the code. Low: it needs a helper that posts a bad buffer number first. |
| PRS-R90 | `wimpd_attach()` sets `g_dw` and `g_dh` from the table (`roslin-present.c`:2745) before it checks the composed layer and the wake, and a failed attach does not put them back (`roslin-present.c`:2756 to 2760). The main loop compares the new size with the one before each try (`roslin-present.c`:3017 to 3020), so if a try at a new wimpd of another size fails after reading its table and a later try succeeds, the display is not made again, and the composed texture keeps the old size. Confirmed in the code; whether wimpd can give the table without the composed layer needs a run to confirm. Low. |
| PRS-R245 | `cursor_setup()` maps the cursor plane's dumb buffer from the card's descriptor (`roslin-present.c`:559), and nothing unmaps it: `display_down()` clears `C` (`roslin-present.c`:2820). It gives up DRM mastership itself (`roslin-present.c`:2815) before it closes the card, so another try can become master, but each display made with the pointer on the plane leaves its mapping, and with it the card's open file, until the presenter ends. Confirmed in the code. Low. |
| PRS-R262 | The pid file is removed only at the end of `main()` (`roslin-present.c`:3241). The exits with status 1 (`roslin-present.c`:2995, 381, 693, 791, 973, and `die()` at 166 from 403) leave it naming a process that has gone, and leave `attached` set until wimpd's 250 ms pass. Confirmed in the code. Low. |

### 8.1 A comment that is out of date

The header comment of `roslin-present.c` names `docs/DESIGN.md` 6.3 and
6.4. K11 is the design.

## 9. Known limitations

K11 15 lists them. Those that bear on these requirements:

- One panel: the connector chosen when the display is made, in its
  preferred mode. No second output, no rotation, no HDR, and legacy KMS
  calls with no atomic mode setting (PRS-R57 to PRS-R59, PRS-R194).
- It is linked with glibc, and runs only in the Mesa root (HLD-R27;
  PRS-R280).
- Windows' pixels are uploaded with `glTexSubImage2D()`; only GPU layers
  are shown with no copy (PRS-R111, PRS-R136).
- A frame's damage is one bounding rectangle, joined over up to 4 buffer
  ages (PRS-R175, PRS-R176).
- The cursor plane is used only at a whole scale that fits the hardware
  cursor; otherwise every pointer move costs a frame (PRS-R156).
- The presenter reads no input; wimpd reads evdev itself.
- At most 16 GPU layers and 256 windows are shown from their own pixels
  (PRS-R108, PRS-R130).
- A GPU layer whose import fails is tried again at every list, each time
  with a request to wimpd for its block, wake and buffers (PRS-R133).
- A GPU layer that keeps posting a buffer number out of range makes a
  frame at every pass, each drawing its last good frame again (PRS-R140,
  PRS-R143).
- A change of the desktop's mode makes the presenter detach, attach and
  rebuild its display, so the CRTC is set again though the panel's mode
  is the same (PRS-R89, PRS-R90).
- The pid and log files are opened by plain `fopen()`; they rely on
  `/run/roslin` being root's (K11 12, init's).
- Descriptors received from wimpd are not close-on-exec; the presenter
  never runs another program.
- No automated suite runs the presenter's use of the card or its
  recovery paths (section 7).

## 10. Related documents

- [K11](../../ROSLINSPEC/key/K11-presenter-display.md): the presenter's and the displays' design.
- docs/PRESENTER.md: the presenter, how to build and run it.
- docs/PRESENTER-MACHINES.md: the presenter on the real machines.
- docs/POWER.md: blanking.
- [wimpd/spec.md](../wimpd/spec.md): wimpd's side of the list, the presenter socket and GPU layers.
- [init/spec.md](../init/spec.md): roslin-init, which starts and watches the presenter.
- [K02](../../ROSLINSPEC/key/K02-wimp-protocol.md): the surface and the wire helpers.
- [K12](../../ROSLINSPEC/key/K12-init.md): roslin-init's design.
- [K20](../../ROSLINSPEC/key/K20-build-test.md): the build and the suites.
