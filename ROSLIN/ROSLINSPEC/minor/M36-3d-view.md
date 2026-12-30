# M36 The 3D view

A control for Declaritive windows that a program draws into with OpenGL ES 3.0. Its pictures are double-buffered, reach the panel whole and evenly, and are drawn by a graphics processor where there is one. On top of it is a scene of ready-made shapes, for programs that would rather not use OpenGL.

This page is the design. The [Declaritive book](../../ROSLINLANG/declaritive/controls/13-3d-views.md) teaches the control, and `docs/VIEW3D.md` section 9 is the C programmer's guide.

## 1. Purpose

Any program with a Declaritive window, in any of our languages, can show 3D pictures and animation in it, with ordinary controls beside them. Its author writes one program, from one source, for both processors, and needs to know nothing of drivers, devices or displays.

| Path | Content |
|---|---|
| `declaritive/decl_3d.h`, `decl_3d.c` | The control: the engine started, frames, hiding, loss, the orbiting camera |
| `declaritive/decl_3d_gl.c`, `decl_3d_gl.h` | The `gl` functions, 246 of them, made into commands |
| `declaritive/decl_3d_scene.h`, `decl_3d_scene.c` | The scene |
| `declaritive/decl_3d_tree.c` | Rays, and the trees of boxes that answer them |
| `declaritive/decl_3d_trace.c`, `decl_3d_trace.glsl` | Traced pictures of a scene |
| `declaritive/decl_3d_show.c` | Labels, lines, edges, the grid, handles |
| `declaritive/decl_3d_file.c` | The scene file, names, movement |
| `declaritive/decl_3d_model.c`, `apps/model3d` | Models and pictures from files; `roslin-model`, their reader |
| `declaritive/decl_3d_words.c`, `libriscos/swix_view3d.c` | The scene in words, and the `View3D_` SWIs |
| `declaritive/decl_3d.hpp` | Both, for C++ |
| `apps/diorama` | `!Diorama`, in which scenes are made by hand: `docs/DIORAMA.md` |
| `apps/python3/scene3d.py`, `decl_python_3d.c` | The scene, for Python |
| `gfx/gl3d/gl3d_wire.h` | What the two sides say to each other |
| `gfx/gl3d/gl3d_engine.c`, `gl3d_pace.h`, `gl3d_layer.h`, `gl3d_less.h` | The engine, `roslin-3d`: its loop, its times, its buffers' way to the presenter, and when it draws less (section 4.6) |
| `gfx/gl3d/gl3d_exec.c` | The engine's reader of commands, with every check |
| `gfx/gl3d/plat_linux.c`, `plat_mac.c` | The driver's part: EGL and GBM; and the Mac's OpenGL, for the suites |
| `tools/gen-gl3d.py` | Makes both sides of most commands from one table |

Words used here:

- The **program** has a view in its window. A **view** is one `view3d` node, opened.
- The **engine** is the process that has the graphics device: one for each view.
- The **back picture** is the program's framebuffer 0. The **buffers**, three, are what the presenter shows.
- The **page** is the shared picture that wimpd shows for a surface when there are no buffers.
- A **batch** is a run of commands given to the engine at once.

## 2. Context

### 2.1 The problem

ROSLIN's programs are static and built on musl. The graphics drivers are Mesa's: shared libraries built on glibc, in the graphics root `/roslin/gl`. The one cannot link or load the other. Before this component each program that drew with the GPU was therefore a pair: an application, and a drawing program with fixed shaders of its own.

### 2.2 The choice

Four ways were weighed. `docs/VIEW3D.md` section 2 has them in full.

| | A. A drawing program for each application | **B. One engine for all, given the program's GL calls** | C. A driver loaded into the program | D. A scene and no GL |
|---|---|---|---|---|
| One program, any language | no | **yes** | C mostly | yes |
| Ordinary GL source works | yes | **yes** | yes | no |
| A driver's fault ends the program | no | **no** | yes | no |
| The device stays out of the program | no | **yes** | no | yes |
| New and large to build and keep | none | **an engine** | a Mesa for each machine | and one of the others |
| A call's cost | least | **a few writes to memory** | least | none |

**B is built, with D on top of it.** Browsers draw WebGL in the same way and for the same reasons. A remains right for the largest games.

### 2.3 What it stands on

| Component | Used for |
|---|---|
| [K13](../key/K13-declaritive.md) Declaritive | The window, its layout, its events, and the `surface` that a view is |
| [K14](../key/K14-rosapps.md) The engine link | The process, its socket and shared memory, and the page |
| [M16](M16-shared-libraries.md) | The graphics root, and the cell that the engine runs in |
| The GPU layer (`proto/wimpd_layers.h`, `WL_GPU`) | The buffers shown over the window by the presenter, with no copy |
| [M34](M34-game-controllers.md) | Controllers, which a program reads for itself once a frame |

```mermaid
flowchart LR
    subgraph P["The program, static"]
        A["its drawing code"] --> S["the scene"]
        A --> G["the gl functions"]
        S --> G
        D["Declaritive"] --> A
    end
    G -->|"commands, in shared memory"| E
    subgraph C["A cell"]
        E["roslin-3d"] --> M["the driver"]
    end
    M --> H["the graphics device"]
    E -->|"buffers"| R["the presenter"]
    E -.->|"or the page"| W["wimpd"]
    W -->|"what of it is seen"| R
```

## 3. The control

### 3.1 The node

`view3d` is translated to a `surface` before BOX's reader sees the spec. It takes a surface's keys and one of its own:

| Key | Meaning |
|---|---|
| `width`, `height` | Its size at first, in OS units |
| `grow` | 1: it takes the room that is left as the window is resized |
| `scene` | A scene file to show, with no code in the program. It may be set and read while the window is open |
| `samples` | Samples a pixel in the back picture, 0 to 8. 4 if it is not given; the engine uses the most that the driver can do up to that, and one when the main processor draws |

`decl_get` gives its `type`, which is `view3d`, and its `samples`. The pointer, the wheel and the keys come as a surface's events do.

### 3.2 Its states

```mermaid
stateDiagram-v2
    [*] --> Starting: decl_3d_open
    Starting --> Ready: ready
    Starting --> Starting: nogpu, tried again with the processor
    Starting --> Stopped: nogpu a second time, or no engine
    Ready --> Starting: the engine ended
    Ready --> Stopped: the fourth end within a minute
    Ready --> Stopped: the window was deleted
    Stopped --> [*]: decl_3d_close
```

1. `decl_3d_open` starts the engine, paints the window with `wimp_draw_due()` and returns. The view has a light grey ground and the words "Making the picture..." until its first picture. It fails only for a node that is not there, is not a `view3d`, or is open already. A computer that cannot draw is not a failure: the view says so, and the window works.
2. **Ready.** The engine's first answer says whether a graphics processor or the main one draws. The engine is told its size as soon as the window is open. When the engine has made pictures of that size, and the view has been painted, the program's `start` is called, and then frames begin. The surface is given the session when the first frame is done, and the words go.
3. **The engine ended.** It is started again, and `start` is called again, since everything made with GL has gone. Three such restarts are allowed in any 60 seconds.
4. **Stopped.** The surface shows words in the desktop's font: "This computer cannot draw 3D pictures." or "The 3D picture stopped, and could not be started again." The program is told by `stopped`, with a reason meant for a log.

### 3.3 The program's side of a frame

A program draws when it is asked to, from inside its own poll loop: `start` and `draw` are called by `decl_dispatch`. No thread is made in the program, and no signal is used. A program that opens the view with no functions has `DECL_EV_FRAME` events instead, named `start`, `draw` and `stopped`.

- `decl_3d_animate` asks for a frame at each refresh. `decl_3d_redraw` asks for one. However often it is called, one frame shows all of it.
- A program that does neither draws no frames, and then neither the program, the engine nor the GPU does anything.
- With several views the control takes one line from each in turn, so a busy one does not hold back the rest.

The frame's particulars:

| Field | Value |
|---|---|
| `time` | Seconds that the view has been seen for, at the moment this frame will be on the panel |
| `step` | Seconds since the frame before. After a rest, or if it would be over a quarter of a second, it is one refresh, so that nothing leaps |
| `width`, `height`, `aspect` | The view's, in the page's pixels, as the pointer's places are |
| `dots_w`, `dots_h` | The picture's size: the same, or more on a dense panel after `decl_3d_dense` (docs/GPU-LAYER.md) |
| `number` | 1 for the first |
| `resized` | The size is not the last frame's |
| `slow` | The main processor draws: leave out what costs most |

## 4. Frames

### 4.1 With buffers

```mermaid
sequenceDiagram
    participant P as the program
    participant E as the engine
    participant R as the presenter
    P->>E: want
    E->>P: frame N, seen at T
    Note over P: moves things to T, and draws
    P->>E: go, the end of a frame
    Note over E: back picture to a free buffer, and waits for the GPU
    R->>E: frame N-1 is on the panel
    E->>R: frame N, in its buffer
    E->>P: frame N+1, seen at T + a refresh
```

1. What the program draws goes to the back picture, which has depth, a stencil and `samples`.
2. When the frame ends, the engine makes a plain picture of it in a buffer that is neither on the panel nor on its way there, and waits until the GPU has finished with it.
3. That buffer is posted when the frame before it is on the panel, and not sooner. The presenter shows the newest that has been posted, so one posted sooner would be passed over.
4. The next frame is asked for as soon as there is a buffer for it. A frame is thus drawn while the last one waits, and one that takes nearly a whole refresh to draw still keeps up. The price is that a change is seen two refreshes later and not one.

### 4.2 When it will be seen

The engine names the time at which each frame will be on the panel, reckoned from the refreshes it has seen. The program moves things to where they will be then.

- Until it has been measured a refresh is 16,667 µs. It is measured from the last 16 gaps between frames shown, as the gap that a quarter of them are shorter than: a frame that came late says nothing of the panel.
- Each frame's time is a refresh after the last one's, unless a refresh has been missed. A clock read a little early or late therefore does not show as a shake.

### 4.3 Without buffers

With no presenter to take buffers, or with one that does not show them, a finished frame is copied to the page.

- A posted frame that has not been shown within 100 ms is not being shown. The engine copies until the presenter says that it has shown the newest.
- A copy is made only when wimpd has read the last. If it has not within 500 ms, the copy is made in spite of that.
- Frames are then asked for by the clock, 60 a second at most.

### 4.4 Size and place

- When the surface's size changes, the pictures are made again with an element for each of the panel's pixels. The picture that was there is shown stretched until the program has drawn one of the new size. A frame of the old size that was being drawn is thrown away and asked for again.
- When the window moves, nothing is drawn: the presenter shows the same buffer elsewhere.
- A view is 8192 elements across and down at most.

### 4.5 When none of it can be seen

As a frame is about to be drawn, the control works out from the Wimp's mirror whether any of the view is on the screen: open, within its parents, and not wholly behind windows in front. If none is, it answers `skip` and `hidden`, and no more frames are asked for. The engine then sends `look` four times a second, so that the control is woken to see whether that has changed. At the first sight of the view a frame is asked for. Hidden time is not counted in `time`.

A window seen through a see-through window counts as hidden, unless it is seen past its edges.

### 4.6 On a slow graphics processor

If ten frames take more than 45 ms each on average, the engine draws less, a step at a time until they do not: one sample a pixel, then three quarters of the pixels each way, then a half. The program is told the new size, as after any change of size. When frames have taken less than 15 ms for a while, the engine goes back up a step.

- This is only for a picture that moves. 0.3 seconds after the last frame the picture is drawn once more, whole.
- A picture that is made over many frames, as a traced one is, is always whole.
- With a GPU layer only the samples go.
- Nothing is changed when the main processor draws, or where the density is fixed (section 5.2).

## 5. The link

`gfx/gl3d/gl3d_wire.h` is its specification, and this is version 1. The engine is a ROSAPPS engine: descriptor 3 is a socket of text lines, and 4 is the session's shared memory.

### 5.1 The memory

160 MB, of which only what is written to is ever real:

| From | Length | Content |
|---|---|---|
| 0 | 64 MB | The page: a 60-byte head, then its pixels |
| 64 MB | 1 MB | The answers: `done`, `reply_len`, and up to 512 KB of reply |
| 65 MB | 3 × 31 MB | Three segments of commands |

A view whose picture would not fit in the page is shown by buffers only.

### 5.2 The lines

| To the engine | Meaning |
|---|---|
| `hello VERSION SAMPLES` | The first line. An engine of another version answers `nogpu` |
| `page W H PPMM OFFSET` | The view's size, when it is first known and whenever it changes |
| `density N [fixed]` | The panel has N/1000 pixels to one of the page's, each way, and the program can draw a picture that much larger than its page. `fixed`: whatever a frame costs. Without this line N is 1000 |
| `go SEG LEN SEQ FLAGS` | Do the commands in a segment now. `SEQ` is one more than the last. Flag 1: they end a frame. Flag 2 with it: the frame was given as much work as there was time for, as a traced picture's is |
| `want` | The program would draw another frame |
| `skip` | The frame asked for will not be drawn |
| `hidden`, `visible` | Whether any of the view can be seen |
| `shown` | wimpd has read the page |
| `gpu on`, `gpu off WHY` | wimpd's answer about the buffers. `on` brings two descriptors, for posting and for hearing what was shown |
| `quit` | |

| To the program | Meaning |
|---|---|
| `ready KIND NAME` | `gpu` or `software`, and the driver's name for it |
| `nogpu WHY` | It cannot draw, and ends |
| `size W H PW PH` | The pictures have been made: the page is W by H, and the program's framebuffer 0 is PW by PH |
| `frame N US PERIOD` | Draw frame N now. It will be seen at `US`, in microseconds of the monotonic clock, and frames are `PERIOD` apart |
| `look` | See whether the view can be seen |
| `gpu ...`, `damage ...` | The engine link's own (K14) |

### 5.3 The commands

A command is two words, its number and its length in bytes, then its arguments, a word each, then its data. A command's length is a multiple of 8. Data over 24 MB, such as a large picture, is sent as several commands.

The program names its own GL objects, counting from 1 in each kind, up to 65,536. The engine keeps which of the driver's each one is. So `glGenBuffers` and the like need no answer.

The control fills one segment while the engine works through another. When a segment is full, or a frame ends, it is given over with `go`; when all three are in use, the program waits for the first.

### 5.4 Questions

Most calls ask nothing and return at once. One that asks (`glGetError`, `glGetUniformLocation`, `glReadPixels`, whether a shader compiled) sends what has been written so far and waits until `done` has reached its batch. `done` is a futex, so waiting costs nothing. The place of a uniform is asked for once and then remembered.

While it waits the program looks to see that the engine is still running. An engine that has ended, or has not answered within 30 seconds, is lost: the call returns nothing, those after it do nothing, and the engine is started again (section 3.2). The program is never left waiting for good.

## 6. What the engine trusts

Nothing. The program is the user's, and may be wrong or hostile; the driver is large, and was not written to be given nonsense.

1. **Copied first.** The program can still write to a segment while the engine reads it. Each command's head and arguments are copied out before they are checked, and the copies are what is used.
2. **Lengths.** A command's length must be what its number and arguments need. A picture's is reckoned from its size, format and type by one function that both sides share.
3. **Names, offsets and counts** are checked against what the engine knows it made. A draw from an attribute with no buffer is refused. A draw that would read past a buffer's end is left to the driver, which is asked for a context in which that is harmless; every driver we use has one. If one did not, the engine would say so in its log and draw without it, and the cell would be what is left.
4. **A batch that is not one** (a number that is not a command, a wrong length, a `SEQ` out of turn) ends the engine. **A command that is well formed but not allowed** is a GL error, as in any OpenGL, and drawing goes on.
5. **A reset.** The context is asked to say when the graphics processor has been reset. Then the engine ends with status 3, and the control starts another.

`view3dfuzz` gives the reader nonsense for as long as it is told, with the address and undefined sanitizers on.

## 7. The cell

The engine runs in a cell of M16's kind, which has:

| | |
|---|---|
| **Files** | The graphics root, read only, with `/run`, `/host`, `/home` and `/root` covered by empty folders |
| **To write in** | 256 MB of `/tmp` of its own, gone when it ends. And `/run/shaders`, which is Home's `.cache/roslin-3d`: the shaders that the driver has made, kept for the next start, 64 MB at the most. It is not given when the processor draws |
| **Devices** | The render node of the GPU that has the connected screen, and on a Raspberry Pi `/dev/dma_heap/linux,cma`, for memory that the processor can read quickly. No device if the processor draws |
| **To talk to** | The program, by its two descriptors. No network, and no other process is seen |

**Which GPU.** On a machine with two, a frame drawn on one and shown by the other would have to be copied. The control looks for the card with a connected screen and gives the engine that one's render node.

**With no GPU.** Mesa's software driver draws, if the graphics root has one, as the Intel machines' has. If the GPU's driver will not start, that is tried before the view gives up.

The program gains nothing that it had not. It opens no device, and what it can make the engine do is draw.

## 8. The scene

`decl_3d_scene.h` draws things that a program describes. It is made of the `gl` functions in section 5 and has no privileges of its own. It runs in the program, so the engine knows nothing of it.

- A **thing** has a shape, a place, a way it is turned, a size, and looks: a colour, a shine, metal or not, a glow, how clear it is, and a picture. It is known by a number, and one that is not in use does nothing.
- **Shapes** are `box`, `ball`, `tube`, `ring`, `sheet`, `gear`, `lathe` (a profile turned), `rod` (along points) and `mesh` (any), of 4,000,000 corners at most. A copy shares its original's shape. A picture is upright on each side of a box, and wrapped round the rest.
- A thing **within** another goes with it, to any depth, and cannot be made to be within itself.
- **Light** is one sun, which casts shadows, four lamps, which do not, the sky and the horizon, which also show in what shines, and mist.
- **Under the pointer.** `decl_scene_at` works out the nearest thing at a point of the picture, in the program, with no question to the engine.

A frame is drawn as follows. The sun's shadows are drawn into a map of 2048 elements a side, or 1024 on a Raspberry Pi's graphics processor, or 1024 with no softening when the main processor draws. Then come solid things, and then clear ones, the farthest first. A thing more than three tenths clear casts no shadow.

The scene keeps the shapes and pictures itself. If the engine is lost it makes everything again, and a program that uses only the scene never knows.

A change made from outside `step` asks for a frame. What `step` changes is in the frame that it was called for, and asks for no other.

### 8.1 Rays

Each shape has a tree of boxes over its triangles, made when a ray first wants it, and the scene one over its things, made again after they have moved. The program's own processor answers, with no question to the engine and no frame. A ray at a corner or an edge that triangles share meets one of them: the boxes are a millionth larger than what is in them, and the test of a triangle has as much to spare.

### 8.2 Traced pictures

The same scene, drawn by following light: reflections, glass that bends what is behind it, soft shadows, light from surfaces, a lens. It is made with ordinary OpenGL ES 3.0 shaders, the trees being in textures, so it runs on every graphics processor that the engine does.

1. While anything moves the scene is drawn as in this section's beginning. After 0.15 seconds of rest a **shot** is taken: the scene as it is at that moment, its things, materials and lights, sharing shapes and pictures with the last shot where they are the same.
2. Each frame adds rays to a texture of sums, and the picture so far is shown over the drawn one. At the quality asked for it stops, and no more frames are asked for.
3. **The desktop is not kept waiting.** A pass is cut into cells of 32 by 32 points. Each piece is timed, and the next is as large as fits 8 ms (50 ms where the main processor draws). The middle one of the last seven times is used, since other programs have the graphics processor too.
4. Lights are found in two ways, by looking for one from a surface and by a ray that happens to meet one, and each is weighed by how likely the other was (Veach's rule).
5. A photograph is a shot of its own, made in pieces of 512 points and read back, up to 16384 each way.

A shape with no open edge is solid, and bends light by its `bend`. One with an open edge is a thin sheet.

### 8.3 The scene file

Type &A62, Scene3D: JSON, one object, `"scene": 1`. `docs/VIEW3D.md` section 11.5 describes it. It holds how a scene looks and how it moves of itself. What happens when something is clicked is the program's, which finds things by name.

### 8.4 Models from files

glTF 2.0, OBJ and STL, type &A60, Model3D. A model is a stranger's file. It is read by `roslin-model`, a Rust program with no unsafe reader in it, in a cell with no files and no network, which is given the bytes and answers with shapes, materials and pictures. The control checks each number of the answer, and gives the reader only files that are in the model's own folder or in one within that.

## 9. Interfaces

### 9.1 C

`decl_3d.h` has the view, `decl_3d_scene.h` the scene.

| Function | |
|---|---|
| `decl_3d_open`, `decl_3d_close` | A view, opened with `start`, `draw` and `stopped`, or with none for events |
| `decl_3d_animate`, `decl_3d_redraw` | When frames are wanted |
| `decl_3d_dense` | The picture may have the panel's own pixels |
| `decl_3d_use` | The `gl` functions are for this view, outside `draw` too |
| `decl_3d_show` | Ends the frame of a `draw` event |
| `decl_3d_last`, `decl_3d_name` | The last frame's particulars, and what draws |
| `decl_3d_program` | Two shaders made into a program, their mistakes shown with lines numbered |
| `decl_3d_orbit_event`, `decl_3d_orbit_matrix`, `decl_3d_lens`, `decl_3d_times` | A camera that goes round something, and the matrices for it |
| `decl_scene_...` | The scene: its functions, which take only numbers, text and blocks of numbers |

Errors have numbers from `0xC03A0`: no id, not a `view3d`, open already, no room.

### 9.2 OpenGL

`GLES3/gl3.h` is Khronos's own header, so ordinary source compiles. Not here: vertices taken straight from the program's memory, pixel buffers, saved programs, and a few questions whose answers the program knows. Each is a GL error if it is asked for. `docs/VIEW3D.md` section 9.8 lists them.

### 9.3 Other languages

- **C++**: `riscos::decl::view3d`, and `scene` and `thing`, whose functions can be written one after another.
- **Python**: `scene3d`, with the scene and not the `gl` functions. A mistake in a step is shown once, in a box, and that step is called no more.
- **Every other language** has the scene in words, by the SWIs `View3D_Open`, `_Close`, `_Do`, `_Mesh` and `_Picture` (&C0500 to &C0504). Lua, Tcl and Lisp have a module over them. `docs/VIEW3D.md` section 12 lists the words.

### 9.4 Switches, for whoever looks after it

| | |
|---|---|
| `ROSLIN_3D_STATS=FILE` | A line a second: frames, posted, copied, milliseconds of GL a frame, the size, the layer |
| `ROSLIN_GPU_OFF`, `/tmp/roslin-gpu-off`, `ROSLIN_3D_SOFT` | The main processor draws |
| `ROSLIN_3D_ENGINE` | Another engine in place of `/roslin/lib/roslin-3d` |
| `ROSLIN_GL_ROOT`, `/tmp/roslin-gl-soft.3D` | Another graphics root |
| `ROSLIN_RENDER_NODE` | Another render node |
| `ROSLIN_GL_QUICK=0` | A Raspberry Pi's pictures are read back in the ordinary way, without its `linux,cma` memory |

## 10. Requirements

| ID | Requirement | From | Shown by |
|---|---|---|---|
| M36-R01 | A program with a 3D view shall open no graphics device and load no driver. | HLD-R04, R27 | The design: it has neither |
| M36-R02 | The engine shall reach no file of the user's, no network and no other process. | HLD-R23 | The cell's flags (section 7), and `svc-cell` for the cell itself |
| M36-R03 | No bytes from a program shall make the engine read or write outside its own memory. | HLD-R23 | `view3dfuzz` |
| M36-R04 | A frame shall be seen whole: never parts of two, nor one that is being drawn. | HLD-R10 | `view3dtest`, whole |
| M36-R05 | A program shall be told when each frame will be seen. | HLD-R10 | `view3dtest`, the rules of its times |
| M36-R06 | A view that cannot be seen shall be asked for no frames. | HLD-R06 | `view3dtest`, hidden |
| M36-R07 | A view with nothing to show shall say why in the user's words, never be blank. | HLD-R04 | `view3dtest`, lost and none |
| M36-R08 | The end of an engine shall not end its program. | HLD-R04 | `view3dtest`, lost |
| M36-R09 | The picture shall have an element for each of the screen's pixels at every size, but while it moves on a graphics processor that is too slow for that (section 4.6). | HLD-R08 | `view3dtest`, pixels and sizes |
| M36-R10 | The same program shall run with a graphics processor and without one, where the graphics root can draw in software. | HLD-R27 | The Mac has one and the boxes have none |
| M36-R11 | A traced picture shall never hold a frame of the desktop for longer than its share: 8 ms where a graphics processor draws. | HLD-R10 | The design (section 8.2), and `ROSLIN_3D_STATS` on a machine |
| M36-R12 | A model or a picture from a file shall be read only in a cell with no files and no network, and nothing in the answer be used unchecked. | HLD-R23 | `scene3dtest`, models |
| M36-R13 | Every language that reaches Declaritive shall be able to make a scene. | HLD-R04 | `scene3dtest`, words |
| M36-R14 | The rows of a picture shall be the right way up by the layer and by the page. | HLD-R08 | `view3dtest`, layered |
| M36-R15 | A view shall have its ground and words on the screen before its program makes anything. | HLD-R04 | `view3dtest`, waiting |

## 11. Tests

| Suite | Where | What it does |
|---|---|---|
| `view3dtest` | The Mac and the boxes | Reads the screen's pixels: what was drawn against what is seen, resizing, hiding, loss, no engine, events, the scene, three views at once, and the rules of `gl3d_pace.h` against a made-up presenter |
| `gl3dlesstest` | The Mac and the boxes | When the engine draws less (section 4.6), against made-up graphics processors |
| `scene3dtest` | The Mac and the boxes | Rays, traced pictures, photographs, models with damaged ones, what is shown over a scene, scene files, movement, and the scene in words |
| `view3d-python` | The boxes | `tests/view3dpython.py`, then the samples Knots and Cradle |
| `demos3d` | The boxes, and eight of them on the Mac | The ten demonstrations of Apps' folder Examples (`apps/demos3d`, built from the samples), double-clicked in the Filer: icon, a picture that moves, quit |
| `samples-c`, `samples-cpp` | The boxes | Vase, Fells, Teapot, Gears, StillLife, Orrery, Soldiers and ModelView, built with the SDK, run, and seen to move or turn |
| `declaritive-book` | The boxes, and `tests/declaritive-book.sh` on the Mac | The book's 3D examples |
| `view3dfuzz` | The Mac, by hand | R03 |
| `dioramatest` | The Mac and the boxes | `!Diorama`, the maker of scenes (`docs/DIORAMA.md`), worked by the pointer and the keys |

**What only a machine shows.** No suite can prove these, and each is walked on the machines before a release:

1. The buffers taken by the presenter with no copy, one each refresh.
2. The two GPUs of a MacBook Pro 16: the one that has the screen draws.
3. A real reset of a graphics processor.
4. Sleep and wake with a view open.
5. How long a traced picture takes, how smooth the desktop is meanwhile, and how warm the machine becomes.

## 12. Not in this version

- Movement that a model file has in it, and files packed with Draco or meshopt.
- Controls drawn on top of the picture; 3D in !GraphTask and !GamePane.
- Compute shaders and Vulkan.
- RISC OS 5, which has no such engine.
