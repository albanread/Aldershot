# The riscos module

The `riscos` module wraps common RISC OS calls as BCPL routines. It is a library module, so a program calls `riscos_time()` or any other of its routines, and the compiler links the module in. Each routine makes one SWI call, or a few VDU codes, through [`SYS`](01-swi-calls.md#sys). A SWI error therefore stops the program, except in `riscos_cli` and `riscos_getenv`, which use the X form.

| Routine | Does |
|---|---|
| [`riscos_write0(s)`](#riscos_write0) | Writes a string through `OS_Write0` |
| [`riscos_vdu(c)`](#riscos_vdu) | Sends one VDU code |
| [`riscos_newline()`](#riscos_newline) | Writes a new line through `OS_NewLine` |
| [`riscos_time()`](#riscos_time) | Returns the monotonic time in centiseconds |
| [`riscos_cli(s)`](#riscos_cli) | Runs a `*` command |
| [`riscos_inkey(t)`](#riscos_inkey) | Waits for a key, or tests whether one is held |
| [`riscos_mode(m)`](#riscos_mode) | Selects a screen mode |
| [`riscos_cls()`](#riscos_cls) | Clears the text window |
| [`riscos_tab(x, y)`](#riscos_tab) | Moves the text cursor |
| [`riscos_colour(c)`](#riscos_colour) | Sets the text colour |
| [`riscos_plot(k, x, y)`](#riscos_plot) | Draws with `OS_Plot` |
| [`riscos_getenv(name)`](#riscos_getenv) | Reads a system variable |

The routines that send VDU codes, such as `riscos_mode` and `riscos_plot`, draw graphics when the program runs in GraphTask. In a task window, the codes appear as bytes in the text. See [graphics and sound](06-graphics-and-sound.md).

#### riscos_write0

```bcpl
riscos_write0(s)
```

Writes the string `s` with `OS_Write0` (&02). The text is sent to RISC OS's output, not to the program's selected stream, so it is not written to a file selected with `SELECTOUTPUT`.

#### riscos_vdu

```bcpl
riscos_vdu(c)
```

Sends the byte `c` to the VDU with `OS_WriteC` (&00). VDU codes from 0 to 31 are control codes. For example, 12 clears the text window and 31 moves the text cursor.

```bcpl
riscos_vdu(17); riscos_vdu(1)      // VDU 17,1: text colour 1
```

#### riscos_newline

```bcpl
riscos_newline()
```

Writes a new line with `OS_NewLine` (&03).

#### riscos_time

```bcpl
t := riscos_time()
```

Returns the value of `OS_ReadMonotonicTime` (&42), which is the time since the system started, in centiseconds. Differences between two readings measure elapsed time.

```bcpl
LET start = riscos_time()
work()
WRITEF("%d cs*N", riscos_time() - start)
```

#### riscos_cli

```bcpl
e := riscos_cli(command)
```

Runs the `*` command `command` with `XOS_CLI` (&05). Returns 0 when the command succeeded, or the address of the error block when it failed. Read the error with [`ERRTEXT`](01-swi-calls.md#errtext).

```bcpl
LET e = riscos_cli("Set MyProg$State running")
UNLESS e = 0 DO WRITES(ERRTEXT(e))
```

#### riscos_inkey

```bcpl
k := riscos_inkey(t)
held := riscos_inkey(-n)
```

Calls `OS_Byte` 129 (&06).

| Argument | Result |
|---|---|
| `t` from 0 to 32767 | Waits up to `t` centiseconds for a key. Returns the key's code, or -1 if none was pressed in time. |
| A negative INKEY number | Returns `TRUE` if that key is held down now, otherwise `FALSE`. For example -99 is Space and -113 is Escape. |

#### riscos_mode

```bcpl
riscos_mode(m)
```

Selects screen mode `m` by sending VDU 22,`m`. In GraphTask, mode 28 is a 640 by 480 screen with 256 colours.

#### riscos_cls

```bcpl
riscos_cls()
```

Clears the text window by sending VDU 12.

#### riscos_tab

```bcpl
riscos_tab(x, y)
```

Moves the text cursor to column `x` and row `y` by sending VDU 31,`x`,`y`. Column 0 is at the left and row 0 at the top.

#### riscos_colour

```bcpl
riscos_colour(c)
```

Sets the text colour to `c` by sending VDU 17,`c`. A value of 128 or more sets the background colour, `c - 128`.

#### riscos_plot

```bcpl
riscos_plot(k, x, y)
```

Calls `OS_Plot` (&45) with plot code `k` at the point (`x`, `y`) in [OS units](../glossary.md#o). In RISC OS, OS units count from the bottom left of the screen, upwards. Common plot codes are 4 to move, 5 to draw a line to the point, 69 to plot a single point, 85 to fill a triangle with the two previous points, and 101 to fill a rectangle from the previous point.

```bcpl
riscos_mode(28)
riscos_plot(4, 100, 100)           // move
riscos_plot(5, 600, 400)           // draw a line
```

#### riscos_getenv

```bcpl
s := riscos_getenv(name)
```

Returns the value of the system variable `name` as a string, or an empty string if it is not set. It reads at most 255 characters with `XOS_ReadVarVal` (&23), and expands the value as RISC OS does for a variable read as a string.

```bcpl
WRITES(riscos_getenv("Wimp$ScrapDir")); NEWLINE()
```

## The module's source

The module is the file `riscos.bcl` in `<BCPL$Dir>.lib`. Each routine is a few lines of BCPL, and reading it is a good way to learn how to call SWIs. For example, `riscos_time` is:

```bcpl
LET time() = VALOF $( LET r = VEC 9
    SYS(#X42, r)
    RESULTIS r!0
$)
```

Inside the module the routine is called `time`. The compiler renames it `riscos_time` when it links the module.

## See also

- [SWI calls](01-swi-calls.md)
- [Graphics and sound](06-graphics-and-sound.md)
- [Files and names](03-files-and-names.md)
