# What the game pane is

The game pane is a fixed picture of 640 by 360 pixels for games and other animated programs. Each pixel holds a colour number from 0 to 255, which a palette converts to a colour. Over and under that picture the pane has sprites, four scrolling tile layers, 8 by 8 text, a choice of twelve backdrop scenes and two emulated sound chips, one for music and one for effects. A program draws a frame, presents it and waits for the next, sixty times a second.

The game pane comes from BOX, ROSLIN's sister project. ROSLIN shows it in the application `!GamePane`, which runs any program that is dropped on it, and waits for one when it is started on its own. BOX's game Galaxigans, for which the pane was made, is the application `!Galaxigans`.

## The display

| Part | What it is |
|---|---|
| The index plane | 640 by 360 bytes, one colour number for each pixel |
| The global palette | 256 colours, one for each colour number |
| Line colours | A row of 16 colours for each of the 360 lines, used for colours 0 to 15. They allow the colours to change down the pane, for example for a sky that shades from top to bottom |
| Scenes | Twelve backdrops, numbered 0 to 11, drawn behind the picture. With the canvas over the scene, colour 0 is a hole through which the scene shows |
| Tile layers | Four layers of 8 by 8 tiles, each with a map of up to 128 by 64 cells, each scrolled independently |
| Sprites | Up to 8192 in a frame, from frames kept in a sprite atlas, with 32 colour schemes of 16 colours |
| Text | Up to 4096 characters in a frame, in the 8 by 8 font, each in its own colour, at a scale of up to 8 |

(0, 0) is the top left pixel. x increases to the right, up to 639, and y increases downwards, up to 359. Each colour number starts as the colour of the same number in RISC OS's standard 256-colour palette, so colour 0 is black and colour 255 is white.

`!GamePane` draws the picture in this order: black, the scene, the index plane, the tile layers from layer 3 down to layer 0, the sprites and the text. It draws on the graphics processor where the machine has one that it can use, and on the processor otherwise. The two produce the same picture.

## Running a program in the pane

| Way | What happens |
|---|---|
| Drag the program onto `!GamePane`'s icon or window | `!GamePane` runs it in its pane. A program already running there is ended first |
| `!Code`'s Run in GamePane | `!Code` builds the program if necessary and runs it in `!GamePane`, for [the languages it offers there](../guide/04-projects-in-code.md#where-run-runs) |
| `*Run <GamePane$Dir>.!RunImage FILE` | Runs `FILE` in a new `!GamePane` |
| An application made by `!Code`'s Build for | Its `!Run` runs its `!RunImage` in `!GamePane` |

`!GamePane` runs an executable file directly, and runs a source file under its language's runner, as `!GraphTask` does. The runners are listed in [What GraphTask is](../graphtask/01-what-graphtask-is.md#which-programs-graphtask-runs). `!GamePane` also runs BBC BASIC programs, with `!BASIC`'s engine, and Dylan programs, with `!Dylan`. A file it cannot run is refused with the error `NAME is not a program GamePane can run.`

The program is given these:

| Item | Value |
|---|---|
| `ROSLIN_TARGET` | `gamepane` |
| `ROSLIN_GAMEPANE` | The path of the canvas, a file of shared memory that the program draws in |
| Standard input | A pipe that carries the codes of the keys typed in the pane, from 1 to 255 |
| Standard output and standard error | A pipe that `!GamePane` reads. The last line of text is shown in the window's status strip |

The window takes the shape of the picture, and the picture is scaled to fill it. If the shapes differ, the picture keeps its own and has black borders. When the program ends, its last picture remains and the status strip shows `Finished`. A program that closes its pane with the close call ends with its window, quietly.

While the window is closed but `!GamePane` is still running, the program is paused in its wait for the next frame, using no processor time, and its sound is silent. When the window is opened again the program continues from the same frame.

## How a language reaches the pane

There are two ways.

| Way | Languages | What it provides |
|---|---|---|
| The GamePane SWIs, &C0281 to &C0296, or the typed C calls of `riscos_gamepane.h` | C, C++, BBC BASIC, Lua, Mojo, BCPL, Modula-2, Forth, Common Lisp, Dylan | Everything: the index plane, the palettes, scenes, sprites, tiles, text, input, the pointer and sound, as far as each library offers them |
| The escape stream: the calls written as text on standard output | Python, Tcl, Scheme, Smalltalk | Clearing, points, lines, rectangles, colours and text. No sprites, tiles, scenes, line colours, pointer or sound |

The escape stream is for languages whose programs call no SWIs. Each call consists of the bytes ESC `_`, the text `GP` and the call's name, its numbers separated by spaces, and the bytes ESC `\`. `!GamePane` finds the calls in the program's output and draws them. [The calls and their errors](05-the-calls-and-their-errors.md) lists both.

FasterBASIC draws on the pane with its own graphics statements, with its own picture size, initially 320 by 240 pixels. A BBC BASIC program loads the library `<GamePane$Dir>.Lib.GamePane`, whose procedures call the SWIs. Logo's turtle draws its picture on the pane. Beef, Oberon, Pascal, Erlang, Elixir and Gleam have no calls for it.

## The game pane in GraphTask

A program that uses the game pane also runs unchanged in `!GraphTask`. There the calls write VDU codes. The screen is MODE 28, 640 by 480 pixels in 256 colours, and the pane occupies its middle 360 rows, from row 60 to row 419. Clearing, points, lines, rectangles, colours for the whole pane, and text work. Scenes are ignored, line colours are ignored, the pointer is always off the pane, and the sprite and tile calls fail with the error &C0285, `GamePane's sprites and tiles are !GamePane's: drag the program onto it`.

A program finds out where it is running with `gamepane_where()` in C, or by reading `ROSLIN_TARGET`.

## See also

- [Drawing a frame](02-drawing-a-frame.md)
- [Sprites, tiles and scenes](03-sprites-tiles-and-scenes.md)
- [Input and sound](04-input-and-sound.md)
- [The calls and their errors](05-the-calls-and-their-errors.md)
