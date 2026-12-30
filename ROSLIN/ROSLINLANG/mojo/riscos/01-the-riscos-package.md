# The riscos package

A Mojo program reaches RISC OS through the `riscos` package. It provides RISC OS's SWIs (the operating system's calls, short for software interrupts) and a library built on them for files, the system, graphics, sprites, fonts, desktop applications and more. This chapter describes the package as a whole: what is in it, how its calls reach ROSLIN, and the rules that come from a Mojo program being a 64-bit Linux process. The chapters that follow describe each module.

## What ROSLIN provides

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. RISC OS's calls are answered by ROSLIN's library `libriscos`, linked into each program, which talks to ROSLIN's window server and other services. A Mojo program is one such program. The riscos package's calls are passed to small C files of ROSLIN's (`apps/mojo/mojo_os.c` and `mojo_swis.c`), which answer each SWI with libriscos's typed calls.

The package is BOX's riscos package, unchanged, with two of its modules replaced by ROSLIN's own and two more added. These are replaced:

- `riscos.swi`, the call of any SWI, which on ROSLIN calls `rmj_swi` in `mojo_os.c` instead of BOX's SWI gate.
- `riscos.declaritive`, windows declared in JSON, which on ROSLIN calls Declaritive's C directly.

BOX is the RISC OS-like system on which the riscos package was first written, where a Mojo program is a 32-bit ARM program. ROSLIN keeps the package's names and meanings so that a program written for BOX builds on ROSLIN.

## The modules

| Module | What it does | Chapter |
|---|---|---|
| `riscos.swi` | Any SWI by number or name; registers, buffers, words, strings; RISC OS errors as Mojo errors | [riscos.swi](02-swi.md) |
| `riscos.files` | Whole files, open files, directories, file types, by RISC OS names | [riscos.files](03-files.md) |
| `riscos.system` | `*` commands, system variables, the command line, the time, the keyboard, the hourglass | [riscos.system](04-system.md) |
| `riscos.vdu` | BBC BASIC's graphics: MODE, GCOL, MOVE, DRAW, CIRCLE, RECTANGLE, text, banks, the mouse | [riscos.vdu](05-vdu-graphics.md) |
| `riscos.sprites` | Sprite areas and files, plotting, scaling, drawing into a sprite | [Sprites and fonts](06-sprites-and-fonts.md) |
| `riscos.fonts` | Outline fonts: finding, painting, measuring | [Sprites and fonts](06-sprites-and-fonts.md#riscosfonts) |
| `riscos.desktop` | A Wimp application: windows, icons, menus, the icon bar, panes, loading and saving, the poll loop | [Desktop applications](07-desktop-applications.md) |
| `riscos.declaritive` | Windows described in JSON, laid out by Declaritive | [Declaritive](08-declaritive.md) |
| `riscos.gamepane` | The game pane: drawing on `!GamePane`'s canvas, its keys, pointer and sound | [The game pane](14-gamepane.md) |
| `riscos.gamepad` | Game controllers: sticks, triggers, buttons and vibration | [Game controllers](14-gamepane.md#game-controllers) |
| `riscos.workers` | Jobs run on the processor's other cores | [Workers, text and maths](10-workers-text-and-maths.md#workers) |
| `riscos.text` | Numbers as text: fixed places, RISC OS hexadecimal, padding | [Workers, text and maths](10-workers-text-and-maths.md#text) |
| `riscos.maths` | BBC BASIC's names for some mathematics: PI, power, radians | [Workers, text and maths](10-workers-text-and-maths.md#maths) |
| `riscos.os`, `riscos.wimp` and 43 more | One function for each SWI of a RISC OS module, generated from the PRM database, with hand-written layers in `os` and `wimp` | [The generated modules](11-generated-modules.md), [the wimp module](09-the-wimp-module.md) |
| `riscos.clib` | The C library, as functions | [The generated modules](11-generated-modules.md#riscosclib) |

A second package, `demos`, holds `demos.vdu`, three functions that write characters and numbers, and `demos.othello`, the rules of Othello. See [demos](11-generated-modules.md#demos).

`riscos.gamepane` and `riscos.gamepad` are the two that ROSLIN adds. A Mojo program run in ROSLIN's game pane (see [where a program runs](../guide/04-kinds-of-program.md#where-a-program-runs)) uses `riscos.gamepane` to draw there, and any program may read the controllers. See [The game pane](14-gamepane.md).

## Importing

The hand-written modules are imported by name:

```mojo
from riscos import files, system
from riscos.desktop import Desktop, WimpApp, Window
from riscos.swi import Regs, swi


def main() raises:
    print(system.read_var("Wimp$ScrapDir"))
```

The generated modules are imported the same way, `from riscos import os, wimp`, or through the package's `__init__.mojo`, which imports all 45 of them and `clib`.

BOX's package describes a rule for portable programs: application code should use the hand-written modules and `riscos.clib`, and not name SWIs or call the generated modules directly, so that it does not depend on one version of RISC OS. On ROSLIN the hand-written modules are also the safer choice for a second reason: their errors can be caught, while a generated binding's error ends the program. See [errors](#errors).

On ROSLIN's SDK the package is the source in `/roslin/sdk/roslin/mojo/riscos`, which the compiler finds through its settings. A program that imports it is linked with ROSLIN's libraries automatically. See [how a program is built](../guide/02-the-mojo-command.md#how-a-program-is-built).

## How a call reaches ROSLIN

```mermaid
flowchart TD
    prog["Mojo program"] --> hand["hand-written module: files, desktop, vdu ..."]
    prog --> gen["generated module: os, wimp, font ..."]
    hand --> swi["riscos.swi: swi, swi_x, call"]
    swi --> rmj["rmj_swi in mojo_os.c"]
    gen --> shim["C shim named after the SWI"]
    shim --> gate["rmj_gate"]
    gate --> rmj
    rmj --> own["mojo_os.c's own SWIs"]
    rmj --> lib["rmj_lib_swi in mojo_swis.c"]
    lib --> mods["RISC OS C libraries: ColourTrans, Font Manager, OS_SpriteOp, Territory, Draw, JPEG, Worker, PDriver, View3D"]
    lib --> typed["libriscos typed calls: Wimp, kernel, FileSwitch, MessageTrans"]
    typed --> wimpd["ROSLIN window server and services"]
```

1. A hand-written module builds a `Regs` and calls `riscos.swi.swi` or `swi_x`. These call `rmj_swi(number, registers)` in `mojo_os.c` with ten 64-bit registers.
2. A generated binding calls a C function named after its SWI, such as `OS_ReadMonotonicTime`. ROSLIN's shims (`out/gen/mojo/swis_roslin.c`, made by `apps/mojo/gen_shims.py`) put the arguments in ten registers and call `rmj_gate`, which calls `rmj_swi`.
3. `rmj_swi` clears the X bit (&20000) from the number and looks the SWI up in `mojo_os.c`'s own table: Declaritive_Find and Declaritive_Open, ROSApps_LinuxPath, OS_ReadModeVariable, the SWI name conversions, OS_ReadMonotonicTime, OS_ReadMemMapInfo, OS_ReadDynamicArea, Wimp_ReportError and TaskManager_EnumerateTasks.
4. Any other SWI is passed to `rmj_lib_swi` in `mojo_swis.c`. For most SWIs above &05 it first asks the RISC OS C libraries that are linked into the program, which registered their SWIs when the program started.
5. Otherwise, `mojo_swis.c`'s own table answers it through libriscos's typed calls: the Wimp, the hourglass, the kernel's output, input, command line, environment and variables, FileSwitch, the Font Manager's basic calls, MessageTrans and the Task Manager. The numbers &100 to &1FF are OS_WriteI.
6. A SWI that none of these recognises returns the error &1E6, `SWI &<number> is not known on ROSLIN`.

[SWIs on ROSLIN](12-swis-on-roslin.md) lists every SWI that a Mojo program can call, and how each behaves.

## Registers, words and addresses

On RISC OS a register is 32 bits. On ROSLIN a Mojo program is a 64-bit process, and these rules bridge the difference:

- **Registers are 64 bits.** A `Regs` holds ten `Int`s, so a whole pointer fits in one. Integers are sign-extended, as the program wrote them.
- **Words in blocks are 32 bits.** A RISC OS block, such as a window definition or a poll block, has 32-bit words, and the package reads and writes them as such: `Buffer.word`, `peek`, `poke`.
- **The program is 32-bit clean.** A Mojo program on the riscos package is linked so that its heap, its stack and its image are all below 2 GB, as RISC OS's own C programs are on ROSLIN. ROSLIN's `lowmem.c` provides the program's real `main`, which sets up a stack below 2 GB and then calls the program's `main`. Therefore any address in the program fits a block's 32-bit word, and an indirected icon's text or a template's data can point at the program's own memory.
- **Results are sign-extended.** After a SWI, a register holding a value from &80000000 to &FFFFFFFF is sign-extended, so -1 (the end of a directory, for example) reads as -1. No address is affected, because nothing is mapped between 2 GB and 4 GB. [`Regs.unsigned`](02-swi.md#regsunsigned) reads a register as unsigned.
- **Strings named in blocks are kept low.** Where RISC OS puts a pointer in a block's 32-bit word, as TaskManager_EnumerateTasks does for each task's name, `mojo_os.c` copies the string into a pool of 256 KB below 2 GB. The pool is reused from its start when it is full, so a program should copy such a string with `get_string` soon after the call.

The pointer types are 64 bits, as `Int` is. The generated bindings take `Int32` for registers that hold numbers, and pointers for registers that hold addresses.

## The program's output: console and desktop

A program that is not a Wimp task writes VDU output, the codes that BBC BASIC's graphics statements send, to its standard output unchanged. OS_WriteC, OS_Write0, OS_NewLine, OS_WriteN, OS_WriteI, OS_Plot and the colour SWIs are all written there. When the program is run by `!GraphTask`, those codes are drawn on its screen. See [riscos.vdu](05-vdu-graphics.md#where-vdu-output-goes).

A program becomes a Wimp task when it calls Wimp_Initialise, through [`desktop.Desktop`](07-desktop-applications.md#desktop), [`declaritive.App`](08-declaritive.md#app) or [`wimp.initialise`](09-the-wimp-module.md#initialise). From then on, VDU output is drawn into the window being redrawn, when there is one. During a redraw (between Wimp_RedrawWindow and the last Wimp_GetRectangle), VDU codes, OS_Plot, ColourTrans, Font_Paint and OS_SpriteOp plots draw into the window. This is how `desktop.WimpApp.redraw` draws with `riscos.vdu`.

`print` always writes to standard output, which a task window shows.

## Errors

| How the program calls | An error |
|---|---|
| A hand-written module, or `swi` and `call` | Is raised as a Mojo `Error` with the RISC OS text. The program can catch it |
| `swi_x` or `swi_fast` | Is returned as the error block's address. Nothing is raised |
| A generated binding | Ends the program. `rmj_gate` writes `<SWI>: <message> (error &<number>)` on standard error, shows the message in an error box titled `Error`, and exits with status 1 |

A generated binding behaves as a SWI without the X bit does on RISC OS. So does a generated binding for a SWI that ROSLIN does not provide: calling it ends the program with `SWI &<number> is not known on ROSLIN`.

## Choosing a module

| To do this | Use |
|---|---|
| Read or write a whole file by its RISC OS name | [`files.load_text`](03-files.md#load_text), [`files.save_text`](03-files.md#save_text) |
| Read a file a line at a time | [`files.File`](03-files.md#file) |
| List a directory with file types | [`files.read_dir`](03-files.md#read_dir) |
| Run a `*` command | [`system.cli`](04-system.md#cli) |
| Read a system variable | [`system.read_var`](04-system.md#read_var) |
| Time something in centiseconds | [`system.monotonic_time`](04-system.md#monotonic_time) |
| Draw as BBC BASIC does | [`riscos.vdu`](05-vdu-graphics.md) |
| Make a desktop application with windows the program draws | [`riscos.desktop`](07-desktop-applications.md) |
| Make a window of controls quickly | [`riscos.declaritive`](08-declaritive.md) |
| Call a SWI the package has no function for | [`swi.call`](02-swi.md#call) |
| Spread work over the processor's cores | [`riscos.workers`](10-workers-text-and-maths.md#workers) |

## See also

- [riscos.swi](02-swi.md)
- [SWIs on ROSLIN](12-swis-on-roslin.md)
- [Kinds of program](../guide/04-kinds-of-program.md)
