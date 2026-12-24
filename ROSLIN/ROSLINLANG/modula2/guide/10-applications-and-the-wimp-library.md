# Applications and the Wimp library

A program can be run (F5, `*Modula2 Prog`), in which case it is compiled in
memory and run immediately. It can also be built, which means
it is compiled ahead of time and linked as a separate Linux program that
does not need !Modula2 to run. Building needs the SDK (`System:sdk`).

## Building a program

```
*Modula2 -build [-o <program>] [-g] [-O0..3] <file>
*Modula2 -app <!App> [-target wimp|taskwindow|graphtask|gamepane] [<file>]
```

`-build` writes the program beside the source, named after it, with the
type &FE6. `Table,a7b` produces `Table,fe6`, unless `-o` names it.
`-g` adds debug information, for a debugger. Use it with `-O0`.

`-app` creates an application directory, or brings it up to date:

| File | What it is |
|---|---|
| `!Boot`, `!Run` | set `<App>$Dir` and its sprites, and `!Run` starts the program for this processor as the target specifies |
| `!Sprites`, `!Help` | created the first time, and kept if you replace them |
| `!Build` | builds the application again, here, from its `Source` |
| `!RunImage-aarch64`, `!RunImage-x86_64` | the program, for each processor it has been built on |
| `Source` | the program's own modules |
| `Layout` | the windows drawn in !Glazier, if the program has any beside it |

The name is `!` followed by one to nine letters, digits or `_`. With no
file, `-app` builds again from `Source`, as `!Build` does. With no
`-target`, the program's imports decide the target. A program that imports
`Declaritive` or `Wimp` is a Wimp task, one that imports `GamePane` runs in
!GamePane, and any other runs in a task window.

## One application, two processors

A program is built for the processor of the computer that builds it.
`!Run` starts `!RunImage-<Sys$CPU>`, where the system variable `Sys$CPU` is
`aarch64` or `x86_64`. If you copy an application built on an Arm machine
to an Intel one and run its `!Build` there, it then contains both programs
and runs on both. On a processor for which it has no program, `!Run`
reports this.

A built program behaves as a run one does, with the same output, input,
files by RISC OS names and SWIs. An unhandled exception is reported with
its module and line and, for an application started from the desktop, in
an error box titled with the application's name.

## In the small IDE

Run > Build application (Ctrl-F6) builds the program module, or from
another module the program F5 last ran, as `!Name` beside it. Its errors
appear in the output pane and lead to their lines, as a run's
do, and the directory is then opened. Run in decides how the application
starts: GraphTask, GamePane or a Wimp task.

## Declaritive from Modula-2

ROSLIN's `Declaritive` module provides what ROSLIN's Declaritive adds: models
(`ModelSet`, `ModelGet`, and the event `Model` when one changes), the
event's flags (`Linked`, `Part`), the last event's whole value (`Value`),
and a `Get` that returns a whole text, including newlines. Three modules
operate the rich controls by name: `DeclText` (styled text), `DeclDraw` (a
drawing of shapes) and `DeclTree` (a tree of rows). `DeclJson` builds a
spec's JSON a piece at a time. `Examples.Controls` uses them.

## The Wimp library

`Wimp` is an object-oriented interface to the desktop, written with
Modula-2's classes. A program creates an `Application`, builds a `Window`
with its methods (columns, rows, forms and toolbars of buttons, fields,
sliders, choices, rich text, drawings and trees), and OVERRIDEs the window's
`OnClick`, `OnChange`, `OnMenu`, `OnClose`, `OnSave`, `OnDrop` and the
rest for its events. Its manual is `!Modula2.Docs.Wimp`.

Two of !Modula2's examples use all of it. `Notes` is a notebook of styled
text with a toolbar, a word count, Lock and Save, and `Planner` is a room
planner whose drawing of furniture and tree of pieces keep in step. Open
either in the IDE and press Ctrl-F6 to build it as an application.

A window can also be drawn in `!Glazier` and loaded, with a class that has a
variable for each control and a procedure for each event. [!ModulaIDE](11-modulaide.md#an-application-with-a-window)
makes one step by step, and three of its samples are written this way.
