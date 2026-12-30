# The !Tcl application

Tcl on ROSLIN is the application `!Tcl`, in the system's `Apps` directory. An application directory is a directory whose name starts with `!`, which the Filer, RISC OS's file manager, shows as a single program. `!Tcl` contains ROSLIN's `tclsh`, `wish` (which is Tcl with Tk), the script libraries of Tcl 9.1 and Tk 9.1, and ROSLIN's Tcl packages. It provides four `*` commands, `*Tcl`, `*Tclsh`, `*Wish` and `*Workflow`, and three file types, Tcl, TkScript and Workflow.

## What is in !Tcl

| Item | What it is |
|---|---|
| `!Boot` | An Obey file the Filer runs when it first sees `!Tcl`. It sets `Tcl$Dir`, `*Tclsh`, `*Wish` and the run actions of Tcl and TkScript files, and loads the icons. |
| `!Run` | An Obey file run when you double-click `!Tcl`. It opens a task window with Tcl's prompt. |
| `!Sprites` | The application's icons, which are those of the Tcl and TkScript file types |
| `bin/tclsh` | ROSLIN's `tclsh`: Tcl 9.1, as a static 64-bit Linux program, with libriscos and the riscos package built in |
| `bin/wish` | ROSLIN's `wish`: the same Tcl with Tk 9.1 linked in. See [wish, the windowing shell](05-wish.md). |
| `lib/tcl9.1` | Tcl's script library, time zones, encodings and messages, together with ROSLIN's packages `roshell`, `wimp`, `declaritive`, `scene3d`, `gamepane`, `gamepad`, `rosapps` and `workflow` |
| `lib/tcl9` | Tcl's own modules: `msgcat`, `tcltest`, `http` and `platform` |
| `lib/tk9.1` | The scripts of Tk and ttk, the port's `roslin.tcl`, and Tk's widget demo in `demos` |

The names are given as Linux paths inside `!Tcl`. In RISC OS's form, `bin/tclsh` is `bin.tclsh` and `lib/tcl9.1` is `lib.tcl9/1`, because RISC OS shows a Linux `.` as `/`.

`tclsh` finds its library from its own location, so `!Tcl` can be moved anywhere. If the environment variable `TCL_LIBRARY` is set, it is used instead.

## Starting Tcl

| To | Do this |
|---|---|
| Get Tcl's prompt | Double-click `!Tcl`, or type `*Tcl` at any `*` prompt |
| Run a script | Double-click a Tcl file, or type `*Tcl` and the file's name |
| Type Tk commands in a console | Open `!Wish`, in the Languages folder of `Apps`, and click its icon on the icon bar |
| Run a Tk script | Double-click a TkScript file, or type `*Wish` and the file's name |
| Run a workflow | Type `*Workflow run` and the file's name, or open it in `!Workflows` |
| Draw in a pane | Drag a Tcl file onto `!GamePane` or `!GraphTask` |

The Filer must have seen `!Tcl` first, which it does when it shows the `Apps` directory. Until then, `*Tcl` reports `Tcl is not there: the Filer has not seen !Tcl (Tcl$Dir is not set)`.

## The commands

### *Tcl

```text
*Tcl [<script> [<arguments>]]
```

With no script, the command starts Tcl's prompt, which is ROSLIN's shell, in the window where it was typed. With a script, it runs the script, with the arguments in [argv](../library/15-global-variables.md#argv). The script may be named by its RISC OS name or its Linux path.

| Parameter | Meaning |
|---|---|
| `<script>` | The Tcl file to run |
| `<arguments>` | Words passed to the script |

The script's output appears where `*Tcl` was typed, which is a task window or an editor's task window. If a script fails, or ends with `exit` and a status other than 0, `*Tcl` fails after Tcl's own message, with the error `Tcl: the script failed` for status 1, or `Tcl: the script ended with status N` otherwise. An Obey file that ran the script therefore stops. The status is left in `Sys$ReturnCode`. See [Exit status](03-running-programs.md#exit-status).

`*Tcl` is a command of ROSLIN's command line, in the group Scripting. It runs `<Tcl$Dir>.bin.tclsh`. An alias `Alias$Tcl`, if one is set, takes precedence over it.

```text
*Tcl
*Tcl Home.Scripts.report 2026 November
```

Errors: `Tcl is not there: the Filer has not seen !Tcl (Tcl$Dir is not set)`.

See also: [*Tclsh](#tclsh), [The prompt](02-the-prompt.md).

### *Tclsh

```text
*Tclsh [<arguments>]
```

An alias set by `!Tcl`'s `!Boot` to `Run <Tcl$Dir>.bin.tclsh` with the arguments. It runs `tclsh` directly, without `*Tcl`'s check of the status. A Tcl application's `!Run` file usually starts its script this way:

```text
Tclsh <Obey$Dir>.!RunImage
```

### *Wish

```text
*Wish [<script> [<arguments>]]
```

An alias set by `!Tcl`'s `!Boot` to `Run <Tcl$Dir>.bin.wish` with the arguments. It runs a Tk script in `wish` or, with no script, starts `wish`'s own prompt. See [*Wish](05-wish.md#wish-1).

### *Workflow

```text
*Workflow run|test|record|describe <file> [<name>=<file>...] [-from <stage>] [-work <directory>]
```

Runs a workflow's stages in turn, with its inputs and outputs given as `name=file`. `test` runs its tests, `describe` prints what it takes, makes and does, and `record` records what is done in the ROSAPPS applications. It is Tcl running the workflow package. See [*Workflow](../riscos/08-workflows.md#workflow-1) for the details.

## File types

| Type | Name | Linux names | Double-click |
|---|---|---|---|
| &A6D | Tcl | `name,a6d` or `name.tcl` | Runs the script in a task window named `Tcl` |
| &A6B | TkScript | `name,a6b` or `name.tk` | Runs the script in `wish`, with no task window |
| &A6C | Workflow | `name,a6c` or `name.workflow` | Opens the workflow in `!Workflows` |

`!Tcl`'s `!Boot` sets the run action of Tcl files, `Alias$@RunType_A6D`, to `TaskWindow "<Tcl$Dir>.bin.tclsh %0" -name Tcl`, and that of TkScript files, `Alias$@RunType_A6B`, to `Run <Tcl$Dir>.bin.wish %0`. Holding Shift while double-clicking opens a file in a text editor instead.

## What !Boot and !Run do

`!Boot`:

```text
Set Tcl$Dir <Obey$Dir>
Set Alias$Tclsh Run <Tcl$Dir>.bin.tclsh %%*0
Set Alias$@RunType_A6D TaskWindow "<Tcl$Dir>.bin.tclsh %%0" -name Tcl
Set Alias$Wish Run <Tcl$Dir>.bin.wish %%*0
Set Alias$@RunType_A6B Run <Tcl$Dir>.bin.wish %%0
IconSprites <Tcl$Dir>.!Sprites
```

`!Run` sets the same variables, then opens a task window that runs `*Tclsh`, which starts the prompt, and closes the window when Tcl ends:

```text
TaskWindow "Tclsh %*0" -name Tcl -quit
```

## Tcl's own files

Tcl keeps its own files in `<Choices$Write>.Tcl`, which [roshell::home](../riscos/01-the-shell.md#roshellhome) returns as a Linux path:

| File | Purpose |
|---|---|
| `Startup` | Read when the prompt starts. See [The start-up file](02-the-prompt.md#the-start-up-file). |
| `Runs` | The work directories of workflow runs |

Tcl's home directory, which [file home](../library/06-files.md#file-home) returns, is the Linux home directory, as it is for every Linux program that Tcl runs.

## The examples

The Samples directory contains `Examples.Tcl.!Jotter`, a complete program with the desktop's own windows. Hold Shift and double-click it to see its `!RunImage`, a Tcl script. It is described in [Windows](../riscos/05-windows.md#an-example-program).

Beside it, `Examples.Tcl.!TkApp` is a Tk application that you can copy, whose `!RunImage` is a TkScript. It is described in [A Tk application](../tk/07-tkapp.md). `Examples.Tcl.WidgetDemo` is a TkScript that opens Tk's own widget demo, in `!Tcl`'s `lib/tk9.1/demos`. Demos on `!Wish`'s icon menu also opens it.

## See also

- [The prompt](02-the-prompt.md)
- [Running programs](03-running-programs.md)
- [A first session](04-tutorial.md)
- [wish, the windowing shell](05-wish.md)
