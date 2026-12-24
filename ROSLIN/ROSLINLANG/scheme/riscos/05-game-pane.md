# The game pane

The game pane is ROSLIN's fixed picture for games. It is 640 by 360 pixels, and each pixel holds a colour number from 0 to 255. `!GamePane` shows it in a window. `!GraphTask`, which draws a program's VDU output, can show the same calls. The `gamepane` module lets a Scheme program draw in either. Load it with `(load-module 'gamepane)`.

## How it works

A Scheme program that draws in the game pane does not run in the IDE. It runs in an engine started by `!GamePane` or `!GraphTask`, as a plain command that loads the program's file. To start it:

1. Save the program, as a file of type &ED1 or with a name ending `.ss` or `.scm`.
2. Choose Run in > GamePane or Run in > GraphTask in `!Scheme`, or drop the file on `!GamePane`'s or `!GraphTask`'s icon.

Each drawing call is written to the program's standard output as an escape sequence: the characters ESC `_`, then `GP`, the call's name and its numbers separated by spaces, then ESC `\`. For example `(gp-rect 10 20 30 40 11)` writes `ESC _GPRect 10 20 30 40 11 ESC \`. `!GamePane` draws these calls on its canvas, and `!GraphTask` turns them into VDU codes and draws them in its window. Ordinary output, from `display` and similar procedures, passes through as text.

The coordinates have (0, 0) at the top left of the pane, with x increasing to the right and y downwards. The colours start as RISC OS's 256-colour palette, as in screen mode 28, with 0 black and 255 white, until [`gp-colour`](#gp-colour) changes one. Text is drawn in the system font, 8 by 8 pixels a character, in the palette's colour nearest to the one requested.

In `!GamePane` nothing that is drawn appears until [`gp-present`](#gp-present) is called, so a program draws a whole frame, presents it, and waits for the next with [`gp-wait`](#gp-wait). In `!GraphTask` each call draws immediately.

The module offers drawing only. It has no procedures for sprites, tile layers, scenes, the sound chips or input. Under `!GraphTask`, keys typed in the window reach the program's standard input, where [`read-char`](../library/10-reading-and-writing.md#read-char) reads them.

```scheme
(load-module 'gamepane)
(gp-open)
(gp-colour 1 255 0 0)
(gp-colour 2 0 0 255)
(do ([frame 0 (+ frame 1)]) ((= frame 300))
  (gp-clear 0)
  (gp-rect (modulo (* frame 3) 640) 100 32 32 1)
  (gp-line 0 359 639 (- 359 frame) 2)
  (gp-text 8 8 (format "frame ~a" frame) 255 255 255 1)
  (gp-present)
  (gp-wait))
(gp-close)
```

## Opening and closing

### `gp-open`

```scheme
(gp-open)
(gp-open window surface)
```

`gp-open` attaches the program to the game pane it runs in, and clears the pane to 640 by 360 pixels with RISC OS's 256-colour palette. A program runs in a game pane when it was started with Run in > GamePane or GraphTask, or its file was dropped on `!GamePane`'s or `!GraphTask`'s icon. Any arguments are accepted and ignored.

Returns `#t`.

```scheme
(load-module 'gamepane)
(gp-open)
```

Errors: Outside a game pane it raises `Exception in gp-open: this program is not in a game pane: Run in GamePane or GraphTask, or drop it on !GamePane's or !GraphTask's icon`.

See also: [`gp-where`](#gp-where), [`gp-present`](#gp-present), [`gp-close`](#gp-close).

### `gp-close`

```scheme
(gp-close)
(gp-close window surface)
```

`gp-close` flushes any drawing not yet sent. The pane remains unchanged until the program ends.

Returns an unspecified value.

```scheme
(gp-close)
```

See also: [`gp-open`](#gp-open).

### `gp-where`

```scheme
(gp-where)
```

`gp-where` returns where the program is running: `gamepane` in `!GamePane`, `graphtask` in `!GraphTask`, or `none` anywhere else, such as the IDE. It reads the environment variable `ROSLIN_TARGET`, which the panes set.

Returns a symbol.

```scheme
(gp-where)                           ; => none in the IDE
```

See also: [`gp-open`](#gp-open), [`getenv`](../library/11-files-and-the-system.md#getenv).

## Frames

### `gp-present`

```scheme
(gp-present)
```

`gp-present` shows the frame drawn so far. In `!GamePane` nothing drawn appears until it is presented, whereas in `!GraphTask` drawing appears as it is done.

Returns an unspecified value.

```scheme
(gp-clear 0) (gp-rect 10 10 50 50 1) (gp-present)
```

See also: [`gp-wait`](#gp-wait).

### `gp-wait`

```scheme
(gp-wait)
```

`gp-wait` flushes the output and sleeps for one sixtieth of a second, 16666667 ns, so that a loop that draws a frame and waits runs at about 60 frames a second.

Returns an unspecified value.

```scheme
(let loop ([x 0])
  (when (< x 600)
    (gp-clear 0) (gp-rect x 150 40 40 10) (gp-present) (gp-wait)
    (loop (+ x 4))))
```

See also: [`gp-present`](#gp-present), [`sleep`](../library/13-time-and-dates.md#sleep).

## Drawing

### `gp-clear`

```scheme
(gp-clear colour)
```

`gp-clear` fills the whole pane with the colour number `colour`, 0 to 255.

Returns an unspecified value.

```scheme
(gp-clear 0)                         ; black
```

See also: [`gp-colour`](#gp-colour).

### `gp-pixel`

```scheme
(gp-pixel x y colour)
```

`gp-pixel` sets the pixel at (`x`, `y`) to the colour number `colour`. (0, 0) is the top left of the pane, and x increases to the right and y downwards.

Returns an unspecified value.

```scheme
(gp-pixel 320 180 255)               ; a white dot in the middle
```

See also: [`gp-rect`](#gp-rect), [`gp-line`](#gp-line).

### `gp-rect`

```scheme
(gp-rect x y width height colour)
```

`gp-rect` fills a rectangle whose top left is (`x`, `y`), `width` by `height` pixels, with the colour number `colour`.

Returns an unspecified value.

```scheme
(gp-rect 100 100 50 50 1)
```

See also: [`gp-pixel`](#gp-pixel), [`gp-clear`](#gp-clear).

### `gp-line`

```scheme
(gp-line x0 y0 x1 y1 colour)
```

`gp-line` draws a line from (`x0`, `y0`) to (`x1`, `y1`) in the colour number `colour`.

Returns an unspecified value.

```scheme
(gp-line 0 0 639 359 7)
```

See also: [`gp-pixel`](#gp-pixel).

### `gp-text`

```scheme
(gp-text x y string r g b scale)
```

`gp-text` writes `string` with its top left at (`x`, `y`) in the system font, 8 by 8 pixels a character times `scale`, from 1 to 8. The colour is the palette colour nearest to `r`, `g` and `b`. `string` may be any object, which is written as `display` would write it, with control characters omitted. At most 1024 characters are drawn. The text reaches the pane as UTF-8 bytes, each drawn as one glyph, so use ASCII characters only.

Returns an unspecified value.

```scheme
(gp-text 10 10 "SCORE 100" 255 255 0 2)
```

See also: [`gp-rect`](#gp-rect).

## Colours

### `gp-colour`

```scheme
(gp-colour colour r g b)
```

`gp-colour` changes colour number `colour`, 0 to 255, to the red, green and blue amounts `r`, `g` and `b`, each 0 to 255. Pixels already drawn in that colour change too, because a pixel holds a colour number.

Returns an unspecified value.

```scheme
(gp-colour 1 255 0 0)                ; colour 1 is red
(gp-clear 1)
```

See also: [`gp-rgb`](#gp-rgb), [`gp-clear`](#gp-clear).

### `gp-line-colour`

```scheme
(gp-line-colour y colour r g b)
```

`gp-line-colour` is accepted for compatibility with the Lisp library, and does nothing, because the Scheme library has one palette for every line.

Returns `#f`.

```scheme
(gp-line-colour 10 0 0 0 255)
```

See also: [`gp-colour`](#gp-colour).

### `gp-rgb`

```scheme
(gp-rgb r g b)
```

`gp-rgb` packs red, green and blue amounts into the number RISC OS uses for a colour, `&BBGGRR`, with blue in the high byte and red in the low byte.

Returns an exact integer.

```scheme
(gp-rgb 255 0 0)                     ; => 255
(gp-rgb 0 0 255)                     ; => 16711680
```

See also: [`gp-colour`](#gp-colour).

## Other calls

### `gp-scene`

```scheme
(gp-scene n)
```

`gp-scene` is accepted for compatibility, and does nothing, because scenes are not part of the stream the Scheme library writes.

Returns `#f`.

```scheme
(gp-scene 1)
```

See also: [`gp-open`](#gp-open).

### `gp-call`

```scheme
(gp-call name arg ...)
```

`gp-call` writes one call of the GP escape stream to the current output port: the characters ESC `_`, `GP`, `name`, each argument after a space as `display` writes it, then ESC and `\`. `!GamePane` reads these calls from the program's output and draws them on its canvas, and `!GraphTask` turns them into VDU drawing codes. The other `gp-` procedures are built on it.

Returns an unspecified value.

```scheme
(gp-call "Rect" 10 20 30 40 11)
```

See also: [`gp-rect`](#gp-rect).
