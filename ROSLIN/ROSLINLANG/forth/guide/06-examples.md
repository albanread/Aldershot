# The examples

`!Forth.Examples` contains sixteen example programs, each a Forth file of type &A74. Read them in the Forth shell, by double-clicking them with Shift held down, to see how they work. Each starts with comments that describe what it shows and how to run it.

To open the directory, open `!Forth` with Shift held down and then `Examples`, or type `*Filer_OpenDir <Forth$Dir>.Examples` in a task window.

## Text programs

These run in a task window when you double-click them. In the Forth shell, drop one on it, or choose it from File's Examples, which starts the Forth again and opens it in the program pane for F5 to run.

| Example | What it shows |
|---|---|
| `Hello` | Printing with `."` and `.`, a counted loop, and a first SWI, `OS_Write0` |
| `SWIs` | SWIs by name and by number, `swi#` at run time, a buffer in data space for `OS_ReadVarVal`, the X form with `xsys` and the flags, and `32>s` |
| `Sieve` | The sieve of Eratosthenes for the primes below 1 000 000, timed with `OS_ReadMonotonicTime`; it finds 78498 primes |
| `Machine` | The date and time from `OS_Word` 14 and the Territory module, the OS version from `OS_Byte` 0, the memory from `OS_ReadMemMapInfo`, system variables, and the screen mode from `OS_ReadModeVariable` |
| `Files` | Writing a file in `<Wimp$ScrapDir>` with `create-file` and `write-line`, reading it back with `read-line`, reading its information with `OS_File` 17, setting its type with `OS_File` 18, and listing a directory with `OS_GBPB` 10 |
| `Defining` | `create` and `does>`: an array, a counter, units of length, a table of execution tokens, and constants that announce themselves |
| `RPN` | A small calculator with its own stack: an interpreter written in Forth that reads a line with `accept` and splits it into words |
| `Guess` | A number-guessing game that reads numbers with `accept` and `>number`, and a key with `key` |

`RPN` and `Guess` read the keyboard, so they need a task window or the shell, where you can type.

## Graphics programs

These draw with VDU codes, `OS_Plot` and `ColourTrans_SetGCOL`. Their comments tell you to run them from the command line, which is how they are run in BOX, ROSLIN's sister project. On ROSLIN, drag them onto `!GraphTask` instead. See [Graphics and the game pane](../riscos/05-graphics-and-the-game-pane.md).

| Example | What it shows |
|---|---|
| `Shapes` | Filled rectangles, discs, circles, a triangle and a fan of lines, with text placed at the graphics cursor by VDU 5 |
| `Bounce` | An animation of a ball in a box, with its position printed at a place on the screen by VDU 31 and in a colour set by VDU 17; a key stops it |
| `Hanoi` | The Towers of Hanoi, solved by a recursive word and drawn move by move; six discs take 63 moves |
| `Spiral` | A coloured spiral of lines, drawn with `OS_Plot` |

`Pane` is for the game pane. A ball bounces in it until a key is pressed. Drag it onto `!GamePane`. It uses the library file `GamePane`.

## Desktop programs

These open windows with the Declaritive module, through `!Forth.Library.Declaritive`. Each must run as its own Wimp task:

```text
*WimpTask Forth <Forth$Dir>.Examples.Greeter
```

| Example | What it shows |
|---|---|
| `Greeter` | A window with a field that is answered as you type, a clock that counts the seconds, and a Quit button |
| `Calc` | A calculator form: two fields, a button for each operation, and the answer |
| `ToDo` | A to-do list: a field and a button to add a job, a list box, buttons to remove one or all, and a clock |

See [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md).

## The library

`!Forth.Library` contains three files. `Declaritive` has the words for desktop windows, described in [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md#the-librarys-words). `GamePane` has the words for the game pane, described in [Graphics and the game pane](../riscos/05-graphics-and-the-game-pane.md#the-gamepane-library). `GamePad` has the words for [game controllers](../riscos/05-graphics-and-the-game-pane.md#game-controllers). A program loads one with:

```forth
include <Forth$Dir>.Library.Declaritive    \ needs !Forth: Library.Declaritive is a file of the application
\ prints nothing
```
