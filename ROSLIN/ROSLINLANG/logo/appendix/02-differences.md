# Differences

## From UCBLogo

A program that keeps to the language should run here and print the same output. These are the differences:

- `savepict` writes a Draw file, not UCBLogo's own format.
- A character is any Unicode character.
- Recursion that is too deep is an error, which can be caught, and does not use all the computer's memory.
- A picture is kept as lines and not as points, so it is sharp at any size.

## What is added

- Several turtles: `hatch`, `forget`, `turtles`, `tell`, `ask`, `who`, and `setturtle` and `turtle`.
- Shapes: `setshape`, `setsh`, `shape` and `stamp`.
- `tone`, `sound`, `play` and `playingp`.
- `savesprite`, `setscreensize`, `screensize` and `timemilli`.
- Windows on ROSLIN's desktop: `desktop`, `loadwindow`, `makewindow`, `openwindow`, `closewindow`, `control`, `setcontrol`, `property`, `setproperty`, `when`, `eventloop`, `stay`, `stopevents`, `event`, `nextevent`, `report`, `programdir` and `use` (Windows and applications).
- British spellings of the colour words.

If you define a procedure with one of these names, your procedure is used, so a program written for UCBLogo with a procedure called `ask` still works.

## What is not there

These UCBLogo features are missing:

- the mouse: `mousepos`, `clickpos`, `buttonp` and `button`;
- `help`, and `shell`;
- `loadpict`, `setscrunch`, `setpenpattern` and the pen patterns;
- `transfer`, `nodes` and `gc`.

There is no way yet from Logo to RISC OS's commands and SWIs. A Logo program can have its own windows, which it makes with `desktop`, `loadwindow` and `makewindow`.

## From the Acorn Logos

Acornsoft's and Logotron's Logos for the BBC Micro and the Archimedes each differed slightly. The turtle's words are the same, and so are `hatch`, `tell` and `ask`. Look out for these:

- `make "x 5` is the only way to give a variable a value.
- `to` does not replace a procedure. Erase it first, or use the editor.
- `print` does not show a list's outer brackets, and `show` does.
