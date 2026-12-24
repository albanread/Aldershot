# Running a file

A Lisp file has the type LispText (&D22) where RISC OS gives it one, or a
name ending `.lisp` or `.lsp`. There are five ways to run one.

## At the REPL

```lisp
(load "examples/hello.lisp")   ; prints "Hello from a file"
```

The REPL's Lisp runs the file. Its output appears in the REPL, and a form that
fails opens the debugger.

## From !Lisp: Run in

For the current buffer, the Run in menu offers four places to run it. *The
REPL* (`Ctrl-R`) evaluates the buffer's forms in the REPL and shows what they
print. *A task window* starts the engine as a plain command (described below)
in a window named `LispRun`. *GraphTask* and *GamePane* are the two panes. If
the buffer has changed it is saved first, because it is the file that is run.

## As a command

`*Lisp` is the engine, ROSLIN's Lisp as a plain command. Its alias is set by
!Boot to `Engine-aarch64` or `Engine-x86_64` in !Lisp.

```
*Lisp                            the REPL, at its prompt *
*Lisp --load hello.lisp          runs the file and ends
*Lisp --eval '(+ 20 22)'         evaluates a form and prints its values: 42
*Lisp --check hello.lisp         compiles the file and runs nothing
```

`--load` and `--eval` end with the code 0, or 2 when the file cannot be read.
A form that fails prints `FAIL` and what it was, and ends the Lisp with the
code 1. The debugger is not entered, because nobody is at a prompt to answer
it. `--check` prints each note on a separate line as
`FILE:LINE:COL: kind: message`, where the kind is `error`, `warning` or
`note`. It ends with 0 when the file is sound, 1 when an error or a warning
was found, and 2 when the file cannot be read. `--set NAME=VALUE` sets a
variable in the Lisp's environment before it starts.

## In !GraphTask

A Lisp file dropped on the !GraphTask icon, or sent there by Run in, is run
by the engine, and the pane draws the VDU codes that the program writes. This
is a drawing in a separate file (`examples/squares.lisp`):

```common-lisp
(defun vdu-plot (code x y)
  "VDU 25: PLOT CODE at X, Y, each coordinate in two bytes."
  (riscos:vdu 25 code (logand x 255) (logand (ash x -8) 255) (logand y 255) (logand (ash y -8) 255)))

(defun rectangle (x0 y0 x1 y1 colour)
  "A rectangle filled with a logical COLOUR, from PLOT's triangles."
  (riscos:vdu 18 0 colour)                 ; the graphics colour
  (vdu-plot 4 x0 y0)                       ; a point to start from
  (vdu-plot 5 x1 y0)                       ; a line along the bottom
  (vdu-plot 85 x1 y1)                      ; half the rectangle
  (vdu-plot 85 x0 y1))                     ; and the other half

(riscos:vdu 22 27)                         ; MODE 27
(rectangle 200 100 400 200 1)              ; a red square, low on the left
(rectangle 600 600 800 700 2)              ; and a green one, high on the right
```

## In !GamePane

Dropping the file on !GamePane instead runs it with the game pane's canvas to
draw on, through the `gamepane` package. See
[the game pane](06-the-game-pane.md).

## From !Code

!Code's Lisp mode runs the current file with `Ctrl-F5` (the engine's `--load`,
with its output in the Output tab) and checks it with `F9` (`--check`, with
each note shown as a problem at its line). New project creates a Lisp program
from the `lisp` template as a starting point.
