# 3D views

A `view3d` is a part of a window that shows things with depth, such as a model to rotate, a plan of a room, a game or a moving picture. The computer's graphics chip draws it. Sliders, buttons and lists can be placed beside it as in any window, and a change to one of them can change the picture immediately.

There are three ways to fill a view:

| Way | Languages | For |
|---|---|---|
| A **scene file**: the window names a file, and the view shows it | every language, with no code | a picture that somebody has made, or a part of one that the program changes |
| A **scene**: you describe the things, their positions and their colours, and the view draws them with light and shadows | every language | most programs. This chapter describes it |
| **OpenGL**: you draw every frame yourself | C, C++ | those who know it, or need what a scene cannot do |

The Toolbox has no equivalent, and neither has RISC OS 5's Declaritive.

## A first scene

```python program cube
import declaritive as ui
import scene3d

app = ui.App("Cube")
win = app.window(ui.view3d(id="view", width=720, height=600, grow=1), title="Cube", padding=0)

scene = scene3d.Scene(win, "view")
scene.sheet(90, 90, place=(0, -0.8, 0), colour=(0.14, 0.18, 0.20))
cube = scene.box(1, 1, 1, colour=(0.75, 0.12, 0.06), shine=0.7)
scene.orbit(turn=25, tilt=25, distance=4.5)


@scene.step
def step(frame):
    cube.turn(frame.time * 40)


scene.animate()
app.run()
```

![A cube in a 3D view](../pictures/cube.png)

1. The window has a `view3d` with an id. With `grow` it takes all the available space as the window is enlarged.
2. `Scene` opens the view, and things are added to it. This one has a sheet for the floor, and a cube.
3. `orbit` places the camera on a circle around the centre. A drag over the view rotates it, and the wheel brings it nearer.
4. The function marked `@scene.step` is called before each frame. It moves things to the positions they will have when that frame is seen.
5. `animate` draws frames continuously, at the screen's own rate.

**Move things by time and never by so much a frame.** One screen shows 60 frames a second and another 120. `frame.time` is in seconds, so 40 times its value is 40 degrees a second on both. `frame.step` is the time in seconds since the last frame, for adding to a position or an angle.

## Things

Each function that makes a thing returns it, so that it can be moved and changed later.

| Shape | Made with |
|---|---|
| `box(width, height, depth)` | a block |
| `ball(radius)` | a ball |
| `tube(foot, top, height)` | a cylinder, or a cone if its two radii differ |
| `ring(radius, thick)` | a ring, lying flat |
| `sheet(width, depth)` | a flat sheet, facing up |
| `lathe(points)` | a shape turned as on a lathe, from (radius, height) points going up, such as a cup, a knob or a chess piece |
| `rod(points, radius)` | a smoothed round rod through (x, y, z) points, such as a wire, a handle or a rope |
| `gear(radius, teeth, thick, hole)` | a wheel with teeth |
| `mesh(points, triangles)` | any shape at all, from its corners |
| `line(points, width)`, `dots(points, width)` | lines and points, whose width is in pixels however near they are |
| `group()` | nothing to see. It holds others, which move with it |

x runs to the right, y up and z towards you. Lengths are in any unit you choose. A shape is made around its own centre, except that a lathe's and a rod's points are where you specify.

| To change | Use |
|---|---|
| where it is | `place(x, y, z)` |
| which way it faces | `turn(degrees, x, y, z)`, about the axis x y z, which is vertical if you omit it. `spin` turns it further from its current angle |
| its size | `size(all)` or `size(x, y, z)` |
| its colour | `colour(r, g, b)`, each from 0 to 1 |
| what it is made of | `finish(shine, metal, glow)`: shine from 0 for chalk to 1 for glass, metal or not, and its own light |
| how clear it is | `clear(0)` for solid, to `clear(1)` for invisible |
| what is on it | `picture(width, height, rgba)`, four bytes a point. It is upright on each side of a box, and wrapped around other shapes |
| its surface | `bumps(file, height)` from a picture, high where it is light. `brushed()` for metal that has been brushed, `coat()` for varnish |
| a picture from a file | `picture_file(file)`: a PNG, a JPEG or a sprite |
| whether it is seen | `show(False)` |

All of these can also be given by name when the thing is made, as `place` and `colour` are in the first program.

**A thing within another** moves wherever the other moves, and its position is measured from it. Put the hands of a clock within its face, and the clock can be moved as one. `wheel.within(car)` does this, or `within=car` when the wheel is made.

## Controls beside a view

```python program stool
import math

import declaritive as ui
import scene3d

app = ui.App("Stool")
win = app.window(
    ui.row(
        ui.view3d(id="view", width=640, height=640, grow=1),
        ui.stack(
            ui.text(text="Legs"),
            ui.slider(id="legs", event="shape", min=3, max=6, value=3, width=300),
            ui.text(text="Height"),
            ui.slider(id="height", event="shape", min=30, max=90, value=60, width=300),
            ui.text(text="Seat"),
            ui.slider(id="seat", event="shape", min=25, max=50, value=36, width=300),
            ui.text(id="said", text="Click a part of the stool", width=300),
            padding=16),
        grow=1),
    title="Stool")

scene = scene3d.Scene(win, "view")
scene.sheet(60, 60, colour=(0.13, 0.17, 0.16), shine=0.2)
orbit = scene.orbit(turn=20, tilt=18, distance=2.6, at=(0, 0.32, 0), degrees=32)
parts = {}                              # each thing, and what it is called


def shape(event=None):
    for thing in list(parts):
        thing.delete()
    parts.clear()
    legs, high, wide = int(win.number("legs")), win.number("height") / 100, win.number("seat") / 200
    seat = scene.lathe([(0, high - 0.035), (wide - 0.01, high - 0.035), (wide, high - 0.02), (wide, high - 0.005), (wide - 0.015, high), (0, high - 0.006)],
                       colour=(0.42, 0.17, 0.06), shine=0.6)
    parts[seat] = "The seat, %d cm across" % win.number("seat")
    for i in range(legs):
        a = 2 * math.pi * i / legs
        x, z = math.sin(a), math.cos(a)
        top, foot = wide * 0.6, wide * 1.05
        leg = scene.rod([(x * top, high - 0.03, z * top), (x * foot, 0, z * foot)], 0.016, colour=(0.50, 0.25, 0.10), shine=0.5)
        parts[leg] = "Leg %d of %d" % (i + 1, legs)


@app.on("pointer")
def pointer(event):
    if event.value.startswith("press"):
        win["said"] = parts.get(scene.at(event.x, event.y), "Click a part of the stool")


app.on("shape", shape)
shape()
app.run()
```

![A stool that sliders change](../pictures/stool.png)

This scene is never told to `animate`. It is drawn when something in it has changed, or the camera has moved, and while it is still it costs the computer nothing. Use `animate` only while something is moving by itself, and `animate(False)` when it stops.

`scene.at(x, y)` returns the thing at a position in the view, or None. A click sends a `pointer` event, as on a [surface](08-canvases-and-surfaces.md#a-surface), whose value is `press X,Y`. A turn of the wheel also sends one, `wheel X,Y`, where Y is how far it turned.

## Light

A scene has light in it from the start. To change it:

| | |
|---|---|
| `light(direction, colour)` | the sun: the direction to it, and its colour. It casts shadows |
| `lamp(n, place, colour, reach)` | lamp 0, 1, 2 or 3, at a position, lighting what is within its reach. A reach of 0 turns it off |
| `sky(above, horizon)` | the light from all around. It also appears behind things, and reflected in shiny things |
| `mist(start, end)` | things fade into the horizon between those two distances |

A colour of light may be more than 1. A scene that looks washed out has too much light, so turn down the sky first.

## A traced picture

The view draws a scene quickly, and leaves out what would take too long: a mirror shows only the sky, and glass does not bend what is behind it. When nothing is moving there is time for all of it. One line asks for that:

```python program glass
import declaritive as ui
import scene3d

app = ui.App("Glass")
win = app.window(ui.view3d(id="view", width=720, height=540, grow=1), title="Glass", padding=0)

scene = scene3d.Scene(win, "view")
scene.sheet(30, 30, colour=(0.45, 0.30, 0.18), shine=0.3)
scene.box(5, 2.6, 0.1, place=(0, 1.3, -1.6), colour=(0.95, 0.95, 0.95), shine=1, metal=True)
scene.ball(0.6, place=(-0.7, 0.6, 0.4), colour=(1, 1, 1), shine=1, clear=0.98)
scene.ball(0.6, place=(0.8, 0.6, -0.3), colour=(0.95, 0.65, 0.25), shine=0.85, metal=True)
scene.tube(0.3, 0.3, 0.9, place=(-1.5, 0.45, -0.7), colour=(0.1, 0.35, 0.6), shine=0.4)
scene.soft(4)
scene.orbit(turn=15, tilt=16, distance=6, at=(0, 0.7, 0), degrees=36)
scene.trace(200)

app.run()
```

![A glass ball and a brass one in front of a mirror, traced](../pictures/glass.png)

Leave it alone, and the picture improves for a few seconds: the light is followed from each point of the picture, through the glass and off the mirror, again and again. The number is how many times for each point. Then it stops, and costs nothing more. Drag, and the quick picture is back at once until you stop.

| | |
|---|---|
| `trace(quality, bounces)` | 200 is good, and 1000 is smooth in dark corners. `trace(0)` turns it off. Light goes from thing to thing 8 times unless you say otherwise |
| `traced` | how many times so far, or -1 while the scene moves, or -2 if this computer cannot |
| `clear` and `bend` | what is clear and closed all round is solid glass. `bend(1.33)` is water, 1.5 glass, 2.4 diamond |
| `soft(degrees)` | how large the sun is. The real one is half a degree. A larger one has softer shadows |
| `lens(width, sharp_at)` | as a camera's: only what is at that distance is sharp |
| `finish(glow=5)` | a thing that glows lights the others |
| `photo(file, width, height, quality)` | a traced picture of any size in a file, a PNG, or a sprite if the name ends `/spr`. The program goes on meanwhile, and `photo_made` rises from 0 to 1, and is -1 when it is finished |

To put such a picture in a document, save it as a PNG and drag that to the document.

## Finding out by rays

A *ray* is a straight line from a position in a direction. The scene can tell what one meets first. That answers questions such as how high the ground is here, whether one player can see another, and how thick a wall is.

| | |
|---|---|
| `ray(start, direction)` | the first thing that is met, as an object with `thing`, `distance`, `place` and `normal`, the direction that its surface faces. None if nothing is met |
| `hit(x, y)` | the same, for a position in the view |
| `sees(start, end)` | whether nothing is between two places |
| `inside(centre, radius)` | the things near a place |

`thing.solid(False)` lets rays and the pointer through a thing. These need no window: `scene3d.Scene()` is a scene that nobody sees, for a program that only wants to work something out.

## Showing what is what

```python program parts
import declaritive as ui
import scene3d

app = ui.App("Parts")
win = app.window(
    ui.stack(
        ui.view3d(id="view", width=720, height=500, grow=1),
        ui.row(ui.text(text="Cut"), ui.slider(id="cut", event="cut", min=0, max=100, value=50, grow=1), padding=12)),
    title="Parts", padding=0)

scene = scene3d.Scene(win, "view")
scene.grid(0.5)
case = scene.lathe([(0, 0), (0.8, 0), (0.8, 1.2), (0.7, 1.2), (0.7, 0.1), (0, 0.1)], colour=(0.2, 0.4, 0.65), shine=0.5).edges()
wheel = scene.gear(0.55, 14, 0.25, 0.12, place=(0, 0.6, 0), colour=(0.8, 0.5, 0.15), shine=0.8, metal=True).cuts(False)
wheel.label("The wheel").turning(12)
scene.light((0.5, 0.8, 0.7))
scene.orbit(turn=30, tilt=28, distance=4.2, at=(0, 0.5, 0), degrees=36)


@app.on("cut")
def cut(event=None):
    scene.cut((0, 0, 0.8 - win.number("cut") / 62), (0, 0, 1))


cut()
scene.play()
app.run()
```

![A wheel in a case that is cut open](../pictures/parts.png)

| | |
|---|---|
| `label(text)` | words held to a thing, which stay the same size and upright |
| `edges(colour, width)` | lines along its sharp edges |
| `grid(step)`, `axes(length)` | squares at height 0, and the three directions |
| `cut(place, away)` | takes away everything beyond a flat surface at that place, on the side that `away` points to. What is solid is seen to be solid. `cut()` puts it back, and `cuts(False)` on a thing keeps it whole |
| `turning(seconds)`, `along(points, seconds)` | a thing turns, or goes along a smooth line, by itself while the scene is told to `play()`. No `step` is needed |
| `handles(move, turn, size)` | arrows, rings and knobs on a thing, that the user drags. The function marked `@scene.changed` is called as they do, with True when the button is let go |

## Files of scenes and models

`scene.save(file)` writes a scene to a file of type Scene3D, and `scene.load(file)` adds one to the scene. It is text, and can be read and changed by hand. Give a thing a name, `lamp.name("lamp")`, and after loading `scene.find("lamp")` is that thing. So the file has how things look and how they move of themselves, and the program has what happens when one is clicked.

A window can show such a file with no program at all, by the property `scene`:

```json
{ "type": "view3d", "id": "garden", "scene": "<Garden$Dir>.Pond", "width": 640, "height": 480 }
```

`scene.model(file)` reads a 3D model that another program has made, as one thing with its parts within it: glTF (`.gltf` and `.glb`), OBJ and STL. It stands still, even if the file has movement in it. A file that has been packed to save space, by Draco or meshopt, is refused with a message. `scene.save_model(file)` writes the scene as STL, for a 3D printer, or as OBJ if the name ends so.

## On other computers

- **With no graphics chip**, the computer's main processor draws instead, more slowly. `frame.slow` is then true, and a program can omit what matters least.
- **If the computer cannot draw 3D at all**, the view shows a message to say so, and the rest of the window still works. A program should therefore not put anything in the view that is available nowhere else.
- **While none of the view can be seen**, no frames are drawn and `step` is not called. `frame.time` does not count that time.

## In C and C++

The same scene is available in C as `decl_3d_scene.h`, and in C++ as `decl_3d.hpp`:

```cpp
#include "decl_3d.hpp"

riscos::decl::scene s(window, "view");
auto cube = s.box(1, 1, 1).colour(0.75, 0.12, 0.06).finish(0.7);
s.step([&](const decl_3d_frame &frame) { cube.turn(frame.time * 40, 0, 1, 0); });
s.animate();
```

To draw with OpenGL ES 3.0, use `decl_3d_open` from `decl_3d.h` and pass it two functions. One creates your buffers and shaders, and the other draws a frame. The calls are the standard ones, so what other books teach about OpenGL ES applies unchanged. A complete frame is shown when the function returns, and there are no buffers to swap.

On a panel that has more pixels than the desktop, such as a laptop's, `decl_3d_dense(view, 1)` asks for the picture to be drawn at the panel's own resolution, which is sharper. Framebuffer 0 is then `frame->dots_w` by `frame->dots_h` pixels, and this size can change while the program runs. Use it for `glViewport`, not `frame->width` and `frame->height`. A scene does this itself.

The view has a property for smooth edges:

| Property | Meaning |
|---|---|
| `samples` | how many points are sampled for each pixel to smooth edges, 0 to 8. It is 4 if you omit it |

The headers `decl_3d.h` and `decl_3d_scene.h`, in the SDK, describe the calls.

## A scene in words

Other languages describe a scene in words. In Lua:

```lua
local s = require("scene3d").open(win, "view")
s:add("sheet 30 30 colour 0.2 0.3 0.3")
s:add("box 1 1 1 place 0 0.5 0 colour 0.8 0.2 0.1 turning 9 0 1 0 name cube")
s:add("camera 2 2 4  0 0.5 0  40 play 1")
```

`win` is the window's handle, from Declaritive, and `"view"` the id of its `view3d`. Lua, Tcl and Lisp each have a module for this. BCPL, Modula-2, Forth, Beef, Mojo and FasterBASIC give the same words to the SWI `View3D_Do`, for a scene that `View3D_Open` has opened:

| Language | |
|---|---|
| Lua | `local s = require("scene3d").open(win, "view")`, then `s:add("ball 0.5 name sun")` and `s:ask("thing sun where")` |
| Tcl | `package require scene3d`, `set s [scene3d::open $win view]`, then `scene3d::do $s "ball 0.5"` and `scene3d::ask $s "where"` |
| Lisp | `(scene3d:open-scene win "view")`, then `(scene3d:tell s "ball" 0.5)` and `(scene3d:ask s "where")` |

A word that makes a thing holds on to it, and the words after it are about that thing, until another is made or taken up with `thing NAME`. A text with a space in it goes in double quotes. Numbers are separated by spaces or commas, and `|` starts a remark.

| To make | |
|---|---|
| shapes | `box W H D`, `ball R`, `tube FOOT TOP H`, `ring R THICK`, `sheet W D`, `gear R TEETH THICK HOLE` |
| from points | `lathe R H R H ...`, `rod R X Y Z ...`, `loop R X Y Z ...` (a rod whose ends meet), `line WIDTH X Y Z ...`, `dots WIDTH X Y Z ...` |
| others | `group`, `copy`, `model FILE` |

| About the thing | |
|---|---|
| where | `place X Y Z`, `turn DEGREES X Y Z`, `spin DEGREES X Y Z`, `size S` or `size X Y Z`, `within NAME` |
| looks | `colour R G B`, `finish SHINE METAL GLOW`, `clear C`, `bend B`, `coat C`, `brushed B`, `picture FILE`, `bumps FILE HEIGHT` |
| showing | `show 0`, `label TEXT`, `edges R G B WIDTH`, `cuts 0`, `shadow 0`, `solid 0`, `handles KINDS` (1 to move, 2 to turn, 4 to size, added together) |
| others | `name NAME`, `delete`, `turning SECONDS X Y Z`, `along SECONDS X Y Z ...` |

| The scene | |
|---|---|
| light | `light X Y Z R G B`, `soft DEGREES`, `lamp N X Y Z R G B REACH`, `sky R G B R G B`, `mist FROM TO` |
| camera | `camera X Y Z X Y Z DEGREES`: where it is, what it looks at, how wide. `lens WIDTH SHARP` |
| showing | `cut X Y Z X Y Z`, `grid STEP`, `axes LENGTH`, `play 1`, `animate 1`, `redraw` |
| tracing | `trace QUALITY`, `photo FILE WIDTH HEIGHT QUALITY` |
| files | `load FILE`, `save FILE`, `stl FILE`, `obj FILE`, `empty` |

| To ask | The answer |
|---|---|
| `at X Y`, `ray X Y Z DX DY DZ` | the number of the thing met, or 0. In words, also its distance and the place |
| `sees X Y Z X Y Z` | 1 if nothing is between the two places |
| `find NAME`, `where`, `bounds`, `about` | a thing's number, its place, its box, and all about it |
| `traced`, `made` | how far the traced picture is, and the photograph |

`View3D_Do` returns the answer in R0 as a whole number and in R1 as text. A word that it does not know is an error, which names the word.

To move things yourself, open the scene with 2 in place of 0. Each frame is then an event of kind 17, named `step`, whose value is the time in seconds. The chapter *3D scenes* of the Programmer's Reference Manual also describes the other SWIs, `View3D_Mesh` and `View3D_Picture`, for shapes and pictures in memory.

## The demonstrations

Ten programs with 3D views are on the desktop, ready to run. Open the folder Examples in Apps, or the tab Examples in `!Launch`, and start one. To read one's help in `!Launch`, click MENU over it and choose Help.

`!Code`'s Project menu, New from sample, makes a copy of any of their sources for you to change. Type `3d` in its Find field to see these alone:

| Sample | Language | What it is |
|---|---|---|
| Knots | Python | ropes tied by sliders |
| Cradle | Python | Newton's cradle, with the balls on wires and their movement calculated |
| Orrery | C++ | the planets, turned by brass wheels |
| Soldiers | C++ | clockwork toy soldiers on parade, as figures made of things within things |
| Teapot | C | the teapot that every 3D system draws, as a mesh in a scene |
| StillLife | C | glass, brass and a mirror on a table, traced. It can be saved at any size |
| ModelView | C++ | shows glTF, OBJ and STL files, cuts through them and saves them for a 3D printer |
| Gears | C | three wheels turning, the shortest program with its own OpenGL |
| Vase | C | a pot with a glaze, in OpenGL |
| Fells | C | hills and lakes to walk in, in OpenGL |

`!Glazier` has the 3D view among its Pictures. Give it a scene file in its properties, or leave that empty for your program to fill. In the window being made it is a plain box with a cube on it. Press Try it to see the scene.

## See also

- [Canvases and surfaces](08-canvases-and-surfaces.md), for flat drawings
- [The game pane](../../programming/gamepane/01-what-the-game-pane-is.md), for flat games
