# Running programs

A Smalltalk program is a file of class definitions and statements, as the world's own files are. `*Smalltalk FILE`, or a double-click on the file, compiles it over the world and your changes, runs its statements, and sends its main class `start`. The program has its own task and engine, and ends when it has nothing left open.

## A first program

```smalltalk
"Hello -- prints to the Transcript.  *Smalltalk Hello one two"
Object subclass: Greeter [
    Greeter class >> greet: who [ ^'Hello, ' , who ]
]

Object subclass: Hello [
    Hello class >> start: args [
        Transcript showCr: (Greeter greet: 'ROSLIN').
        Transcript showCr: 'arguments: ' , args printString.
        Transcript showCr: '30 factorial = ' , 30 factorial printString
    ]
]
```

When it is saved as a file of type &A71, or with a name ending `.mst`, and run with `*Smalltalk Hello one two`, it opens a Transcript window showing:

```
Hello, ROSLIN
arguments: #('one' 'two')
30 factorial = 265252859812191058636308480000000
```

## What *Smalltalk does

1. The front end finds where the program runs, from the `-in` option or from `Run in:` in the file (see [where a program runs](#where-a-program-runs)). A program for a pane is handed to `!GamePane` or `!GraphTask`, and the front end's work is done.
2. For a Wimp program, the front end becomes the program's task, named after the file. For example, `Hello.mst`, `Hello/mst` and `Hello,a71` all become the task `Hello`, and `!Hello.!RunImage` becomes `Hello`. The task has no icon bar icon.
3. The engine starts, compiles the world and your changes, and reads the file.
4. It compiles the file and runs its top-level statements in order. A compile error ends the run with an error box.
5. It sends the main class `start:` with the arguments, or `start`.
6. It serves the program's windows until none is open, then ends.

```mermaid
flowchart TD
    A["*Smalltalk FILE, or a double-click"] --> B{"Where does it run?"}
    B -- "gamepane or graphtask" --> P["Handed to !GamePane or !GraphTask"]
    B -- "wimp" --> T["The front end becomes the program's task"]
    T --> E["The engine compiles the world and your changes"]
    E --> F["The file is compiled and its statements run"]
    F --> S["The main class is sent start: or start"]
    S --> L["Windows are served until none is open"]
    L --> X["The program ends"]
```

### The main class

The main class is the class named by `-class NAME`. Without that option, it is the last class in the file with a class method `start` or `start:`, found by a line of the form `Name class >> start [` or `Name class >> start: args [`, with spaces around `>>`. When the class understands `start:`, it is sent `start:` with an `Array` of the arguments as strings; otherwise it is sent `start`. A file with no such class only runs its statements.

### When the run ends

| Program | Ends |
|---|---|
| Opens no window and writes nothing | Immediately after `start` |
| Writes to the Transcript | When its Transcript window is closed |
| Opens its own windows | When the last of them is closed |
| Any | When it is quit from the Task Manager |
| Any | When an error reaches the top, and an error box shows the error and the method it came from |

## Where a program runs

A program runs in one of three places:

| Place | Its windows | Its Transcript |
|---|---|---|
| A Wimp application | Its own AppSpec windows, made with Declaritive (see [windows on ROSLIN](../riscos/02-windows.md)) | A Transcript window |
| A `!GraphTask` window | The GraphTask window, in which it draws with `GamePane` | The window's text |
| A `!GamePane` window | The game pane, in which it draws with `GamePane` | The pane's text |

The file states the place in a comment near its top, as `Run in: GamePane` or `Run in: GraphTask`. The words are found anywhere in the first 2000 characters, in upper or lower case. A file that does not say is a Wimp application. `*Smalltalk -in wimp`, `-in graphtask` and `-in gamepane` choose the place, whatever the file says, as do the three Run items on the menus of a Workspace and an App editor. A file dragged to `!GraphTask`'s or `!GamePane`'s icon runs there.

All three use your changes, whereas `-base` runs over the world as shipped. [GamePane and GraphTask](../riscos/03-gamepane-and-graphtask.md) describes programs in panes.

## The examples

`!Smalltalk.Examples` holds:

| Example | Shows |
|---|---|
| `Hello` | The Transcript, arguments and large integers |
| `Counter` | A window with a count and a button |
| `Tally` | A window with a count and two buttons |
| `Speed` | Three timed benchmarks: Fibonacci of 30, a sieve below 2,000,000 and 200,000 string keys |
| `Rosette` | Lines in a GraphTask window |
| `Bounce` | A ball and a bat in a game pane, moved with Z and X |

### The demonstrations

`!Smalltalk.Demos` holds short programs, and each starts a demonstration that the world contains. Run one from Demos on the icon bar menu, or double-click it. Escape ends one that runs in a game pane.

| Demonstration | Shows |
|---|---|
| `Attractor`, `Julia`, `Plasma` | Pictures calculated in Smalltalk and written straight to the pane's memory |
| `MandelZoom` | A dive into the Mandelbrot set, each frame sent with `blit:` |
| `Copper` | Colours that change from one line of the pane to the next |
| `TextPages` | Pages of text from the text plane |
| `Life` | Conway's Game of Life, changed with the pointer |
| `Breakout`, `Galaxigans`, `FreeCell` | Three games |
| `Controls` | AppSpec's controls in one window |
| `Clock` | The time and date in an AppSpec window |
| `PaneDemo`, `SpriteEditor`, `SoundEditor` | AppSpec windows with a pane: a grid, a sprite's frames and a sound's envelope |

The last four draw in their panes with `AppPixels`, which is not connected to panes in `!Smalltalk`, so their controls work but the panes stay empty (see [panes](../riscos/02-windows.md#panes)).

## Arguments and the program's file

`BoxRun arguments` answers the arguments as an `Array` of strings, and `BoxRun path` answers the program file's Linux path, at any time during the run. `Speed` writes its times to a file when it is given a Linux path as an argument:

```
*Smalltalk Speed /tmp/speed.txt
```
