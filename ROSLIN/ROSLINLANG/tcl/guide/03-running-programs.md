# Running programs

A Tcl program is a script, which is a text file of Tcl commands. This chapter describes how to write one, how to run it in each of the places ROSLIN offers, how it receives arguments and reports its status, and how to make it into an application.

## Writing a script

A Tcl script can be written in any text editor. Save it with the file type Tcl, &A6D. In Linux terms, give it the suffix `,a6d` or the extension `.tcl`.

`!Code`, ROSLIN's programmer's editor, supports Tcl. It colours the script, checks its braces, brackets and quotes as you type and when you build, shows the synopsis of the command under the cursor with F1 and offers command names with Ctrl-Space. Its Run runs the file with `*Tcl`, in a task window, in `!GraphTask` or in `!GamePane`. It has no debugger for Tcl. Instead, Debug runs the script, and the line of any error it reports is listed as a problem, which F8 moves to.

## Running a script

| From | Do this | Output goes to |
|---|---|---|
| The Filer | Double-click the file | A new task window named `Tcl` |
| The Filer, a TkScript file | Double-click the file | Its windows, with no task window. See [wish](05-wish.md). |
| `!Wish`'s console | Drag the file onto the console or `!Wish`'s icon | The console |
| A `*` prompt, an Obey file, a Tk script | `*Wish file arg ...` | Its windows; `puts` where the command was typed |
| A `*` prompt or Tcl's prompt | `*Tcl file arg ...` | The same window |
| An Obey file | `Tcl file arg ...` or `Tclsh file arg ...` | Where the Obey file's output goes |
| `!Code` | Run | The place chosen for Run |
| `!GamePane` or `!GraphTask` | Drag the file onto the window | The pane. See [The game pane](../riscos/09-gamepane.md). |

The script may be named by its RISC OS name, such as `Home.Scripts.hello`, or by its Linux path. A RISC OS name is converted to a Linux path before Tcl starts, so inside the script [argv0](../library/15-global-variables.md#argv0) and [info script](../library/11-introspection.md#info-script) are Linux paths.

A script in a task window behaves like a program at a terminal: [puts](../library/07-channels.md#puts) writes to the window, and [gets stdin](../library/07-channels.md#gets) reads what is typed there.

This diagram shows the life of a script, from the command that starts it to its exit:

```mermaid
flowchart TD
    A["*Tcl file, or a double-click"] --> B["tclsh converts a RISC OS name to a Linux path"]
    B --> C["tclsh loads roshell, which loads riscos"]
    C --> D["The script runs, with argv set"]
    D --> E{"Did the script make a Wimp task?"}
    E -->|"no"| F["tclsh exits with the script's status"]
    E -->|"yes"| G["Tcl goes on serving the windows' events"]
    G --> H["The task ends, or exit is called"]
    H --> F
```

## Arguments

The words after the script's name are in the list [argv](../library/15-global-variables.md#argv), and their number is in [argc](../library/15-global-variables.md#argc).

```tcl
# Home.Scripts.greet
if {$argc == 0} {
    puts stderr "usage: greet name ..."
    exit 2
}
foreach name $argv { puts "Hello, $name" }
```

```text
*Tcl Home.Scripts.greet Ada "Grace Hopper"
Hello, Ada
Hello, Grace Hopper
```

## Exit status

A script ends with status 0 when it runs to its end, or with the status given to [exit](../library/10-processes.md#exit). An uncaught error prints its stack trace and ends the script with status 1.

`*Tcl` turns the status into an error, so that an Obey file that ran the script stops:

| Status | `*Tcl` reports |
|---|---|
| 0 | No error |
| 1 | `Tcl: the script failed` |
| Any other | `Tcl: the script ended with status N` |

The status is left in the system variable `Sys$ReturnCode`. It is available where the command line waits for the program, as in a task window, at Tcl's prompt, or in an Obey file run in one. The command line does not wait for a script started as a separate task from the Filer.

`*Tclsh` runs `tclsh` without this check.

## Escape

Escape ends a script run on its own, as it ends any program. At the prompt it ends only the command that is running. See [Escape](02-the-prompt.md#escape).

## Run targets

A run target is a place where a program runs and shows its output.

| Target | What the program can do | How |
|---|---|---|
| A task window | Print text and read lines | Double-click, `*Tcl`, or `!Code`'s Run |
| `!GraphTask` | Draw on an emulated RISC OS screen, with VDU codes | Drag onto `!GraphTask`, or choose it in `!Code` |
| `!GamePane` | Draw on a 640 by 360 canvas, and read keys | Drag onto `!GamePane`, or choose it in `!Code` |
| Its own windows | Windows, menus and an icon bar icon | The [declaritive package](../riscos/05-windows.md) |
| Tk's windows | Widgets, canvases, text, menus and dialogues, in the desktop's look | `wish`: a TkScript file, `*Wish` or `!Wish`. See [Tk on ROSLIN](../tk/01-tk-on-roslin.md). |

In `!GraphTask` and `!GamePane`, the environment variable `ROSLIN_TARGET` is set to `graphtask` or `gamepane`, and the [gamepane package](../riscos/09-gamepane.md) draws there.

## A program with windows

A Tk program runs in `wish`, not in `tclsh`, which has no Tk. It continues to serve its windows after its last line, and ends when its main window is destroyed or it calls `exit`. See [wish, the windowing shell](05-wish.md).

A script that uses the [declaritive package](../riscos/05-windows.md) becomes a Wimp task. After its last line, it continues to handle its windows' events until its task ends. Its background errors are printed, and also shown in an error box, because a program started from an application's `!Run` file has no window in which its output could be read.

## Making an application

A Tcl program can be made into an application directory, as `!Jotter` in the Samples is:

| File | Contents |
|---|---|
| `!MyApp.!Run` | An Obey file that runs the script with `Tclsh <Obey$Dir>.!RunImage` |
| `!MyApp.!RunImage` | The Tcl script, of type Tcl |
| `!MyApp.!Sprites` | The application's icons, if it has any |

The `!Run` file should check that `!Tcl` has been seen:

```text
| !MyApp: a Tcl program
If "<Tcl$Dir>" = "" Then Error !Tcl has not been seen: open the directory that holds it (Apps), then run !MyApp again
Tclsh <Obey$Dir>.!RunImage
```

Within the script, `[file dirname [info script]]` is the application's directory, as a Linux path. The declaritive package names the task after the application directory when the script is called `!RunImage`.

A Tk application is made the same way, with a `!RunImage` of type TkScript and `Wish <MyApp$Dir>.!RunImage -name MyApp` in its `!Run`. `!TkApp` in the Samples is a template. See [A Tk application](../tk/07-tkapp.md).

## Shared code

To share procedures between scripts:

- put them in a file and read it with [source](../library/06-files.md#source);
- or make a package and add its directory to [auto_path](../library/15-global-variables.md#auto_path), as described in [Writing a package](../language/08-packages.md#writing-a-package).

## See also

- [The !Tcl application](01-the-application.md)
- [The prompt](02-the-prompt.md)
- [wish, the windowing shell](05-wish.md)
- [Workflows](../riscos/08-workflows.md)
