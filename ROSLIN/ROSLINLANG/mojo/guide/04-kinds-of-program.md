# Kinds of program

A Mojo program on ROSLIN is an ordinary 64-bit Linux process. What it does with its output and the desktop determines what kind of program it is, how it is linked, and where it should run. This chapter describes the kinds, where each runs, and how to make one into an application that the Filer can start.

## The kinds

```mermaid
flowchart TD
    start["A Mojo program"] --> q1{"imports riscos or demos?"}
    q1 -->|"no"| plain["Plain program: print, files, maths"]
    q1 -->|"yes"| q2{"calls Wimp_Initialise?"}
    q2 -->|"no"| q3{"draws with riscos.vdu?"}
    q3 -->|"no"| console["Command on the riscos package"]
    q3 -->|"yes"| vdu["VDU program: runs in GraphTask"]
    q2 -->|"yes"| wimp["Wimp task: windows on the desktop"]
    plain --> tw["Task window"]
    console --> tw
    vdu --> gt["GraphTask window"]
    wimp --> desk["The desktop"]
```

### Plain programs

A program that imports neither `riscos` nor `demos` uses only Mojo and its standard library. It prints with `print`, reads files by Linux paths, and computes. It is linked with the Mojo runtime alone, and is small. Run it in a task window, where its output appears.

```mojo
def collatz(start: Int) -> Int:
    var n = start
    var steps = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        steps += 1
    return steps


def main():
    for i in range(1, 11):
        print(i, "takes", collatz(i), "steps to reach 1")
```

### Commands on the riscos package

A program that imports the riscos package but creates no windows is a command, as RISC OS's own commands are. It can read and write files by RISC OS names, read system variables, run `*` commands and call SWIs. It is linked with ROSLIN's libraries. Run it by name in a task window.

```mojo
from riscos import files, system


def main() raises:
    var dir = system.read_var("Wimp$ScrapDir")
    var n = 0
    for e in files.read_dir(dir).entries():
        if e.object_type == files.IS_FILE:
            n += 1
    print(n, "files in", dir)
```

### VDU programs

A program that draws with [riscos.vdu](../riscos/05-vdu-graphics.md), as a BBC BASIC program does with `MODE`, `GCOL` and `CIRCLE`, but is not a Wimp task, writes its drawing to its standard output as VDU codes. `!GraphTask` draws them, and its window is the program's screen, in the mode the program chose. In a task window the codes are not drawn.

A VDU program should therefore be run in GraphTask: with Run set to GraphTask in [!Code](03-code-ide.md#where-run-runs), with StrongED's Compile and run in GraphTask, or with `*Run <GraphTask$Dir> <program>`. Keys typed in GraphTask's window are sent to the program's standard input, where [`system.inkey`](../riscos/04-system.md#inkey) and [`system.get_key`](../riscos/04-system.md#get_key) read them.

### Wimp tasks

A program that calls Wimp_Initialise is a Wimp task. It has windows on the desktop, an entry in the Task Manager, and possibly an icon on the icon bar. It runs a poll loop, which waits for the desktop to tell it what happened. Three modules can create one, listed from the most help to the least:

| Module | The program |
|---|---|
| [riscos.declaritive](../riscos/08-declaritive.md) | Describes its windows in JSON, and handles the events Declaritive sends it |
| [riscos.desktop](../riscos/07-desktop-applications.md) | Is a struct with handlers for redraws, clicks, keys, menus and files, and draws its own windows |
| [riscos.wimp](../riscos/09-the-wimp-module.md) | Calls the Wimp's SWIs itself, and writes its own poll loop |

Run a Wimp task by its name, by double-clicking it, or as an application. Its windows open on the desktop, and it does not need a task window. Output from `print` is sent to the place it was started from, which is the task window or !Code's Output tab, if any.

## Where a program runs

| Place | Suits | Started by |
|---|---|---|
| A task window | Plain programs and commands, which print | `*Run <program>`, or its name; !Code's Run in the task window |
| GraphTask | VDU programs | `*Run <GraphTask$Dir> <program>`; !Code's Run in GraphTask; StrongED's Compile and run in GraphTask |
| The game pane | Programs written for ROSLIN's game pane | Dragging the program onto `!GamePane`; !Code's Run in the game pane |
| The desktop | Wimp tasks | Its name, `*WimpTask`, a double-click, or its application's `!Run`; !Code's Run on the desktop |

The game pane is a 640 by 360 picture with tile layers, sprites, text and sound chips, in `!GamePane`'s window. A Mojo program draws there with the riscos package's `gamepane` module, which provides the GamePane SWIs as the methods of a `GamePane`:

```mojo
from riscos.gamepane import GamePane, KEY_LEFT, KEY_RIGHT

def main() raises:
    var gp = GamePane()             # the pane it runs in, or an error
    gp.colour(1, 255, 0, 0)         # colour number 1 is red
    var x = 300
    while True:
        var k = gp.key()            # the next key typed in the pane, or 0
        if k == ord("q"):
            return
        if k == KEY_LEFT:
            x -= 8
        elif k == KEY_RIGHT:
            x += 8
        gp.begin()
        gp.clear(0)                 # 0 is black
        gp.rect(x, 150, 40, 40, 1)
        gp.present()
        gp.wait()                   # the next sixtieth of a second
```

`GamePane()` raises `not in a game pane` when the program is run anywhere else. In GraphTask the canvas calls (clear, plot, rect, line, colour, text) draw with VDU codes on GraphTask's screen, but sprites, tiles and scenes are available only in `!GamePane`. !Code's mojo-gamepane template is a program of this kind, and mojo-graphtask is one that draws with `riscos.vdu`.

## Making an application

A RISC OS application is a directory whose name starts with `!`. The Filer shows it with its own icon, and double-clicking it runs its `!Run` file. A Mojo program becomes one of these with !Code's Build for (Ctrl-F6 for the desktop, Shift-F6 for GraphTask or the game pane). See [Build for](03-code-ide.md#build-for).

An application made by hand has at least these files:

| File | Contents |
|---|---|
| `!RunImage` | The program, as `*Mojo` made it |
| `!Run` | An Obey file: sets `Name$Dir`, loads the sprites, and runs the program |
| `!Sprites` | The application's icon, as a sprite called `!name` (and `sm!name` for the small one) |
| `!Boot` | Optional: what the Filer does when it first sees the application, usually setting `Name$Dir` and loading the sprites |

A `!Run` for a Wimp task:

```
Set Viewer$Dir <Obey$Dir>
IconSprites <Viewer$Dir>.!Sprites
Run <Viewer$Dir>.!RunImage %*0
```

A `!Run` for a VDU program, which gives `!GraphTask` the program by its Linux path:

```
IconSprites <Obey$Dir>.!Sprites
Run <GraphTask$Dir> <Obey$Dir>/!RunImage %*0
```

Inside the program, `<Obey$Dir>` or `<Viewer$Dir>` names the application's directory, so the program can find its own files as `<Viewer$Dir>.Templates` or `<Obey$Dir>.Sprites`.

ROSLIN's own build makes its Mojo applications this way (`apps/mojo/mojo.mk`): `!SysInfo` from a directory with `main.mojo`, and `!Window`, `!Shapes`, `!Mandel`, `!Workers`, `!MojoControls` and `!MojoLinks` from single files. `!Shapes` is a VDU program, so its `!Run` runs it in GraphTask.

## Programs and memory

A program on the riscos package is linked 32-bit clean, as RISC OS's own C programs are on ROSLIN. Its image, heap and stack are all below 2 GB, so each of its addresses fits in a RISC OS block's 32-bit word. Otherwise its memory is that of an ordinary Linux process, which grows as the program needs it and is not a fixed slot. The Task Manager shows it like any other task.

A program that is not on the riscos package is an ordinary 64-bit Linux program, with addresses anywhere.

## See also

- [The *Mojo command](02-the-mojo-command.md)
- [!Code](03-code-ide.md)
- [The riscos package](../riscos/01-the-riscos-package.md)
