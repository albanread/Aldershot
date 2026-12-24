# The *Oberon command

| | |
|---|---|
| `*Oberon First` | builds the program and runs it |
| `*Oberon -c First` | checks for mistakes only |
| `*Oberon build First -o Name` | builds the program `Name` |
| `*Oberon app First` | builds an application for both kinds of computer. See [Programs that stand alone](../riscos/01-programs-that-stand-alone.md) |

`*Oberon First` and `build` also accept these options:

| | |
|---|---|
| `-O` | takes longer, and produces faster code |
| `-target aarch64`, `-target x86_64` | builds for the other kind of computer |
| `-static` | builds a program that needs none of ROSLIN's libraries |

A module is given by its RISC OS file name (`HostFS::Home.$.Work.First`, or `First` from the directory that contains it), or by its Linux name. The file's type can be omitted.

Words after the module's name are passed to the program. For example, `*Oberon Jobs HostFS::Home.$.Week` runs the application `Jobs` with a file to open. The program reads them with `Kernel.Arg`.

A source file has the type Oberon (&A8A), and is named after the module it contains. On another computer its name ends in `.Mod`.

Double-click a source file to run it in a task window. Shift-double-click it to edit it.

A mistake is reported as `file:line:column: error: what it is`, and the command ends with the return code 1. `HALT(n)` in a program ends it with the return code n.
