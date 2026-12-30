# 3D scenes

## Introduction and Overview

A window made by Declaritive can have a `view3d`, a part that shows things with depth. A *scene* is what is in it: shapes, light and a camera. The library draws a scene whenever it changes, with the graphics processor where there is one, and can also make a slower and finer picture of it by following light.

C programs use `declaritive/decl_3d_scene.h`, and Python programs the module `scene3d`. Programs in the other languages that call SWIs (Lua, Tcl, Lisp, BCPL, Modula-2, Forth, Beef, Mojo and FasterBASIC) use the `View3D_*` SWIs, which are a veneer over the same functions. Most programs need two of them: `View3D_Open` and `View3D_Do`. BBC BASIC's `SYS` does not reach these SWIs. A window that names a scene file shows it in any language, BBC BASIC included.

A program that draws with OpenGL ES itself uses `declaritive/decl_3d.h`, for which there are no SWIs. Both headers describe their calls, and the Declaritive book teaches them in its chapter *3D views*.

## Technical details

### Scenes and things

A scene has a number, from 1. So has each thing in it. A program's scenes are its own: no other task can name them. They are closed when the window is deleted or the program ends.

x runs to the right, y up and z towards the user. Lengths are in any unit. Colours are three numbers from 0 to 1, red, green and blue.

### Words

`View3D_Do` takes a string such as

```
ball 0.5 place 0 1 0 colour 0.8 0.2 0.1 name "red ball"
```

Words, numbers and texts are separated by spaces, commas, semicolons or new lines. The case of a word does not matter. A text that contains a space is given in double quotes, and `""` within it is one quote. `|` or `#` starts a remark, which ends with the line.

A word that makes a thing leaves it *in hand*, and the words that follow act on it. It is still in hand at the next call. `thing NAME` takes up another.

The Declaritive book's chapter *3D views* lists the usual words.

### Frames

A scene in which nothing changes is not drawn again. `animate 1` asks for a frame at each refresh of the screen. If bit 1 of `View3D_Open`'s flags is set, each frame is first an event of Declaritive's, of kind 17 and with the name `step`. Its value is the time in seconds at which the frame will be seen. Things that the program moves while it handles the event are in that frame.

### Files

| Type | Name | Contents |
|---|---|---|
| &A62 | Scene3D | A scene, as text |
| &A60 | Model3D | A model: glTF, OBJ or STL |

### `View3D_Open` (&C0500)

**On entry**

| Register | Contents |
|---|---|
| R0 | Flags. Bit 0: the scene is in no window, and R1 and R2 are ignored. Bit 1: each frame is an event |
| R1 | The handle of a window of Declaritive's |
| R2 | The id of its `view3d`, a string |

**On exit**

R0 is the scene's number.

**Use**

Opens the scene of a `view3d`. If the view has one already, because it names a scene file, that scene is returned. A scene in no window is for working things out by rays, and for files.

**Errors**

&C03A1 and those following it: the window has no such node, or it is not a `view3d`, or it has been opened in another way, or there is no room.

**ROSLIN**

As `decl_scene_open()`. A computer that cannot draw is no error. The view then shows a message.

### `View3D_Close` (&C0501)

**On entry**

R0 is the scene's number.

**Use**

Closes a scene. Its things are deleted, and nothing more is drawn in its view.

**Errors**

&C03A1 if there is no such scene.

**ROSLIN**

As `decl_scene_close()`.

### `View3D_Do` (&C0502)

**On entry**

| Register | Contents |
|---|---|
| R0 | The scene's number |
| R1 | The words, a string |

**On exit**

| Register | Contents |
|---|---|
| R0 | The answer, rounded to a whole number |
| R1 | The answer as a string, which stays as it is until the scene's next call |

**Use**

Makes, changes, asks about, loads and saves things, in words. The answer is that of the last word that has one: the number of the thing made, or what was asked for.

**Errors**

&C03B8 if a word is not known, or has too few numbers after it. The message names the word, and its line if there is more than one. The words before it have been carried out.

**ROSLIN**

As `decl_scene_words()`.

### `View3D_Mesh` (&C0503)

**On entry**

| Register | Contents |
|---|---|
| R0 | The scene's number |
| R1 | The thing that is to have this shape, or 0 for a new one |
| R2 | How many corners |
| R3 | Their positions, three numbers for each |
| R4 | The direction that the surface faces at each, three numbers, or 0 to have them worked out |
| R5 | The position of each on a picture, two numbers from 0 to 1, or 0 |
| R6 | How many triangles |
| R7 | The corners of each, three whole numbers, counting from 0, anticlockwise as seen from outside |

**On exit**

R0 is the thing, which is now in hand.

**Use**

Makes a shape from its corners.

**Errors**

&C03B1 if a triangle names a corner that is not there, or there are too many.

**ROSLIN**

As `decl_scene_mesh()`. The numbers at R3, R4 and R5 are 32-bit IEEE single-precision ones, and those at R7 are 32-bit integers. All are copied.

### `View3D_Picture` (&C0504)

**On entry**

| Register | Contents |
|---|---|
| R0 | The scene's number |
| R1 | The thing |
| R2 | What it is for: 0 over the thing, 1 bumps, high where it is light, 2 directions, as a normal map has them, 3 its finish |
| R3 | The picture's width in points |
| R4 | Its height |
| R5 | The points from the top left, four bytes each: red, green, blue and how solid it is |
| R6 | For 1 and 2, how high the bumps are, in thousandths of a unit |

**Use**

Puts a picture that is in memory on a thing. A width of 0 takes one away. For a picture in a file use the word `picture`.

**Errors**

&C03A1 if there is no such scene or thing.

**ROSLIN**

As `decl_scene_picture()`, `decl_scene_bumps()` and `decl_scene_finish_picture()`.
