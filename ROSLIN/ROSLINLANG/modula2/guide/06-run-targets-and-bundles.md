# Run targets and bundles

A [run target](../glossary.md#r) is the place where a program shows its output. ROSLIN has four: a plain command, GraphTask, the game pane and the desktop. A [bundle](../glossary.md#b) packages a program for one of them as a single executable file. This chapter describes both.

## The run targets

| Target | Where the output goes | Use it for |
|---|---|---|
| Command | A task window, or the IDE's output pane | Text programs |
| GraphTask | A window of `!GraphTask`, which draws the program's output as VDU codes | Programs that draw with VDU codes or `OS_Plot`, and `GamePane` programs |
| Game pane | `!GamePane`'s 640 by 360 canvas | Games and animations written with the `GamePane` module |
| Wimp task | The program's own desktop windows | Programs that use the `Declaritive` module or Wimp SWIs |

A Modula-2 program does not need to know which target it is in. The difference lies in which modules and SWIs it uses:

- A text program writes with `STextIO` and the other text modules. It runs anywhere, and its text appears in the task window, the output pane or the GraphTask window.
- A VDU program writes VDU codes with `OS_WriteC` and draws with `OS_Plot`. Run it in GraphTask, which gives it a screen. [VDU graphics](../riscos/05-vdu-graphics.md) describes this.
- A game pane program calls `GamePane.Attach` and draws with the `GamePane` module. Run it in `!GamePane`, or in `!GraphTask`, which draws the same calls with VDU codes. [The game pane](../riscos/04-gamepane.md) describes it.
- A desktop program calls `Declaritive.Init` and becomes a Wimp task with its own windows. [Declaritive windows](../riscos/03-declaritive.md) describes it.

## Running in GraphTask or the game pane

There are three ways to run a program in `!GraphTask` or `!GamePane`:

1. In the IDE, set Run in to GraphTask or GamePane (F7) and press F5. The IDE compiles the program first, and starts the application if there are no errors.
2. Drag the program's file onto the `!GraphTask` or `!GamePane` icon or window.
3. Drag a bundle onto the icon or window.

For a source file of type &A7B, the application finds `!Modula2` beside itself and runs `!Modula2.bin.modula2` on the file, with the environment variable `ROSLIN_TARGET` set to `graphtask` or `gamepane`. The environment variable `ROSLIN_RUNNER_A7B` names another program to use instead, if it is set.

A program that calls `GamePane.Attach` outside the two applications and the Task window gets the message `GamePane: this program is not in a game pane: drag it onto !GamePane or !GraphTask`, and `Attach` returns 0.

## Bundles

A bundle is one executable file of type &FE6 that contains:

1. A copy of `bin/modula2`.
2. The program's source text.
3. Every file of the standard library, from `!Modula2.lib`, and the program's own modules, from its directory and the `def` and `mod` directories beside it.
4. A trailer of 94 bytes that names the source's leaf name, the target and the lengths of the source and the library.

The IDE's Build for command writes bundles. [The Modula-2 IDE](04-the-ide.md#build-for) describes how they are named.

When a bundle runs, `bin/modula2` finds the trailer at the end of its own file. It then performs these steps:

1. It creates a directory `/tmp/roslin-run-XXXXXX`.
2. It writes the source there under the leaf name, because the compiler names the program after its file. A leaf that is empty or contains `/` becomes `Program`.
3. It writes the library into a `lib` directory beside the source, and uses that library instead of the one in `!Modula2`.
4. It compiles and runs the source with the bundle's arguments.
5. When it ends, it removes the directory.

If the bundle cannot be unpacked, the program runs as `bin/modula2` would without a bundle, and needs a file name.

[Building a program](10-applications-and-the-wimp-library.md#building-a-program) makes a small program or application of machine code instead, which starts at once.

A bundle does not need `!Modula2` to be installed. It carries its own compiler and library, so it is large. `bin/modula2` alone is about 51 MB on `aarch64` and 58 MB on `x86_64`, and the library adds about 1 MB. Because it compiles its source each time it starts, it starts as slowly as `*Modula2` does.

### Running a bundle

| Bundle | How to run it |
|---|---|
| Command | Double-click it, or run it from a task window. Its output appears there. |
| GraphTask | Drag it onto `!GraphTask`. |
| GamePane | Drag it onto `!GamePane` or `!GraphTask`. |
| Wimp task | Double-click it. It becomes a desktop task with its own windows. |

The target that a bundle was built for is recorded in its trailer. A bundle that a pane runs is told its target by the pane in the environment, which takes precedence over the trailer.

## See also

- [The Modula-2 IDE](04-the-ide.md)
- [The game pane](../riscos/04-gamepane.md)
- [VDU graphics](../riscos/05-vdu-graphics.md)
- [Declaritive windows](../riscos/03-declaritive.md)
