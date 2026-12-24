# The mouse

`MOUSE` reads the position of the pointer and the state of the mouse buttons, in the same coordinates as BASIC's graphics. Its other forms set the pointer's shape, colour and limits. This chapter describes every form, and how the mouse behaves in a `!BASIC` window. A desktop program reads the mouse through the window manager instead, as [desktop programs](../riscos/04-wimp-programs.md) describes.

## Reading the mouse

### MOUSE

```basic
MOUSE x, y, buttons [, time]
```

`MOUSE` reads the pointer and stores its state in the variables.

| Variable | Receives |
|---|---|
| `x`, `y` | The pointer's position, in OS units from the graphics origin |
| `buttons` | The buttons held down, as the sum of the values below |
| `time` | The time of the reading, in centiseconds |

| Button | Value |
|---|---|
| SELECT, usually the left button | 4 |
| MENU, usually the middle button | 2 |
| ADJUST, usually the right button | 1 |

The variables must be numeric. BASIC creates them if they do not exist.

```basic
REPEAT
  MOUSE x, y, b
  IF b AND 4 THEN CIRCLE FILL x, y, 8
UNTIL b AND 1
```

This loop draws while SELECT is held and ends when ADJUST is pressed.

In a `!BASIC` window, the pointer's position is taken from the window, scaled to BASIC's screen, and is reported while the pointer is over the window. A click with SELECT reaches the program as button 4 and a click with ADJUST as button 1. The MENU button opens the window's own menu and does not reach the program. A press is never lost between two readings. If you release a button before the program has read it, the engine keeps it down until the program reads it, or until a short time has passed.

Errors: 50, `Bad MOUSE variable`, for a string variable.

See also: [INKEY](05-keyboard-input.md#inkey), [POINT TO](#point-to).

## Setting the pointer

The forms below set the pointer as RISC OS's own screen does. In a `!BASIC` window the desktop's pointer is not moved, hidden or confined by them. They change only the position, limits and appearance that BASIC's own system keeps, and the next movement of the real pointer sets the position again.

### MOUSE ON

```basic
MOUSE ON [shape]
```

`MOUSE ON` shows the pointer, in the shape numbered `shape`, from 1 to 4, or shape 1 when the number is omitted.

See also: [MOUSE OFF](#mouse-off).

### MOUSE OFF

```basic
MOUSE OFF
```

`MOUSE OFF` hides the pointer.

See also: [MOUSE ON](#mouse-on).

### MOUSE TO

```basic
MOUSE TO x, y
```

`MOUSE TO` moves the pointer and the mouse's position to (`x`, `y`), in OS units.

See also: [POINT TO](#point-to).

### POINT TO

```basic
POINT TO x, y
```

`POINT TO` moves the pointer to (`x`, `y`), without changing the mouse's own position.

See also: [MOUSE TO](#mouse-to).

### MOUSE STEP

```basic
MOUSE STEP x [, y]
```

`MOUSE STEP` sets how far the pointer moves for each movement of the mouse, across and up. With one number, it applies to both directions.

See also: [MOUSE](#mouse), [MOUSE RECTANGLE](#mouse-rectangle).

### MOUSE RECTANGLE

```basic
MOUSE RECTANGLE x, y, width, height
```

`MOUSE RECTANGLE` limits the pointer to the rectangle with bottom left corner (`x`, `y`) and the given width and height, in OS units.

See also: [MOUSE TO](#mouse-to), [MOUSE STEP](#mouse-step).

### MOUSE COLOUR

```basic
MOUSE COLOUR n, r, g, b
```

`MOUSE COLOUR` sets colour `n` of the pointer, from 1 to 3, to the red, green and blue amounts `r`, `g` and `b`, each from 0 to 255.

```basic
MOUSE COLOUR 1, 255, 255, 0
```

See also: [MOUSE ON](#mouse-on), [MOUSE OFF](#mouse-off).

## A drawing program

This program draws with the mouse in a `!BASIC` window. Hold SELECT to draw, and press ADJUST to clear the screen:

```basic
MODE 28
GCOL 255, 255, 255
drawing% = FALSE
REPEAT
  MOUSE x, y, b
  IF b AND 4 THEN
    IF drawing% THEN DRAW x, y ELSE MOVE x, y : drawing% = TRUE
  ELSE
    drawing% = FALSE
  ENDIF
  IF b AND 1 THEN CLG
  WAIT
UNTIL FALSE
```

`WAIT` waits for the next frame of the display, which stops the loop from using more processor time than it needs. Press Escape to stop the program.

## See also

- [Drawing](09-drawing.md), for the coordinates that `MOUSE` uses.
- [Keyboard input](05-keyboard-input.md#inkey), for reading keys held down while the mouse is used.
- [Desktop programs](../riscos/04-wimp-programs.md), for clicks in desktop windows.
