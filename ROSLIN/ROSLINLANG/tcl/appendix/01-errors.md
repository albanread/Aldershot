# Error messages

This appendix lists the error messages that ROSLIN's Tcl and its packages produce, with their error codes, and the most common of Tcl's own. In the messages, `x` stands for a name or value from the command that failed. The error code is the list in `errorCode`, or `-errorcode` in the options dictionary. See [Errors](../language/09-errors.md) for how to catch them.

## Starting Tcl

| Message | Cause |
|---|---|
| `Tcl is not there: the Filer has not seen !Tcl (Tcl$Dir is not set)` | `*Tcl` or `*Workflow` was used before the Filer showed the directory that holds `!Tcl`. Open `Apps`, then try again. |
| `can't find package roshell (Tcl's scripts: dir; searched: list; the program: path)` | `tclsh` could not find ROSLIN's packages. `TCL_LIBRARY` may point somewhere else, or `!Tcl`'s `lib` directory may be incomplete. |
| `Tcl: the script failed` | The script ended with an error, or with `exit 1`. Tcl's own message comes first. |
| `Tcl: the script ended with status N` | The script ended with `exit N` |
| `Workflow: the workflow failed`, `Workflow: the workflow ended with status N` | The same, for `*Workflow` |
| `couldn't read file "x": no such file or directory` | The script named to `*Tcl` does not exist |

## The shell

| Message | Error code | Cause |
|---|---|---|
| The `*` command's own message | `RISCOS 0xD6 message` or `RISCOS 0xFE message` | A `*` command failed. The code is `0xD6` when the message ends with `not found`. |
| `Bad command` | `RISCOS 0xFE {Bad command}` | The command line failed without a message |
| `Escape` | `RISCOS 0x11 Escape` | Escape was pressed while a typed command ran |
| `wrong # args: should be "star command ?arg ...?"` | | `star` with no command |
| `wrong # args: should be "exec ?-option ...? command ?arg ...?"` | | `exec` with no command |
| `exec: unknown option "x"` | | An option that `exec` does not have |
| `exec runs * commands, which have no pipes between them (Tcl's own exec is ::tcl::unix_exec)` | | `exec` with `\|` |
| `exec does not run a * command in the background (Tcl's own exec is ::tcl::unix_exec)` | | `exec` with `&` |
| `exec: input from a file is not done (Tcl's own exec is ::tcl::unix_exec)` | | `exec` with `<` |
| `wrong # args: should be "roshell::escape 0\|1"` | | A bad call of `roshell::escape` |
| `wrong # args: should be "roshell::readline ?-events? prompt"` | | A bad call of `roshell::readline` |
| `invalid command name "x"` | `TCL LOOKUP COMMAND x` | The word is neither Tcl's nor the command line's |

## The riscos package

| Message | Error code | From |
|---|---|---|
| `no SWI is named "x"` | `RISCOS SWI x` | `riscos::swi`, `riscos::swinumber` |
| The SWI's message | `RISCOS number message` | `riscos::swi` |
| The SWI is not answered | `RISCOS 0x1E6 ...` | `riscos::swi` for a SWI that libriscos does not have |
| `no room for the SWI's strings` | | `riscos::swi` |
| `System variable 'x' not found` | `RISCOS 0x124 ...` | `riscos::var get` without a default |
| `a number variable's value must be an integer, not "x"` | | `riscos::var set -number` |
| `the value is too long` | | `riscos::var set -macro` |
| `"x" is not there` | `RISCOS 0xD6 {Not found}` | `riscos::file` |
| `Not a directory` | `RISCOS 0xD6 ...` | `riscos::file list` |
| `Bad file type` | `RISCOS 0xFE ...` | `riscos::file settype` |
| `a block is from 0 to 64 MB` | | `riscos::block new` |
| `no room for the block` | | `riscos::block new` |
| `no block named "x"` | | `riscos::block` |
| `offset N is outside the block (S bytes)` | | `riscos::block get`, `set` |
| `expected an integer, not "x"` | | `riscos::block set` |
| `the string does not fit in the block`, `the bytes do not fit in the block` | | `riscos::block set` |
| `&ADDR is not memory this program may read` | | `riscos::read` |
| `no scratch file for a command's output (path): reason` | | `riscos::star`, `star`, `exec` |
| `the output could not be taken` | | `riscos::star` |
| `TMPDIR is too long a name` | | `riscos::star` |
| `wrong # args: should be "riscos::..."` | | Any `riscos::` command called wrongly |

## The desktop control connection

| Message | Error code |
|---|---|
| `the desktop does not let a program drive it (wimpd was not started with --control)` | `WIMP nocontrol message` |
| `there is no desktop to drive (wimpd cannot be reached)` | `WIMP nodesktop message` |
| The window server's message | `WIMP failed message` |
| `riscos::ctl window HANDLE front\|close` | |

## The wimp package

| Message | Error code |
|---|---|
| `no open window's title holds "x"` | `WIMP nowindow x` |
| `no window's title held "x" within N ms` | `WIMP nowindow x` |
| `window w is not open` | `WIMP nowindow w` |
| `wimp::icons is not on ROSLIN: a window's icons are its task's own, and the desktop does not have them` | `WIMP unsupported wimp::icons` |
| The same for `wimp::icon`, `wimp::click -icon` and `wimp::click -text` | `WIMP unsupported what` |
| `no key is named "x"` | |
| `the menu has no item "x" (it has: ...)` | `WIMP nomenuitem x` |
| `the menu item "x" is shaded` | |
| `no menu is open at level N` | `WIMP nomenu N` |

## The declaritive package

| Message | Error code |
|---|---|
| `the declaritive package needs ROSLIN's tclsh (!Tcl), which has Declaritive built in` | |
| `not a task: declaritive::task first` | `DECLARITIVE notask` |
| `Declaritive could not start in this task` | |
| `a node must be a dict of properties: "x"` | `DECLARITIVE spec x` |
| `declaritive::window: unknown option x: should be -closed` | |
| `declaritive::open: unknown option x: should be -centre, -pointer or -menu` | |
| `declaritive::wait: w id prop is "value", not pattern` | `DECLARITIVE timeout w id prop` |
| `ID has no icon of its own` | |
| `wrong # args: should be "declaritive::bind window event ?script?"` | |
| `Declaritive: message`, in a background error | `RISCOS number message` |
| Declaritive's own messages, such as `no node ID in window WID` and `ID has no property P` | `RISCOS number message` |
| `To save, drag the icon to a directory display.` | Shown in an error box by a save box |

## The rosapps package and the ROSApps SWIs

| Message | Error code |
|---|---|
| `!app is not where it is looked for (rosapps::path, or <app$Dir>)` | `ROSAPPS app {not found}` |
| `no open document of app's` | `ROSAPPS app {not running}` |
| `app: message` | `ROSAPPS app message`: the engine replied `error message` |
| `app's engine ended` | `ROSAPPS app ended` |
| `app did not answer in N s (waiting for pattern)` | `ROSAPPS app timeout` |
| `rosapps::record start\|stop S` | |
| `ROSApps_Open: reason (path)` | `RISCOS 0x1E6 ...` |
| `ROSApps_Send: reason`, `ROSApps_Info: reason`, `ROSApps_Command: reason`, `ROSApps_Tap: reason`, `ROSApps_Record: reason` | `RISCOS 0x1E6 ...` |
| `ROSApps_LinuxPath: no buffer` | `RISCOS 0x1E6 ...` |
| `ROSApps: the document is not open any more` | `RISCOS 0x1E6 ...` |

## The workflow package

| Message | Error code |
|---|---|
| `check failed: expr`, or the check's own message | `WORKFLOW check` |
| A failed run's message, in a test | `WORKFLOW run` |
| `two stages are named "x"` | |
| `file defines no workflow` | |
| `Syntax: *Workflow run\|test\|record\|describe <file> [name=value ...] [-from <stage>] [-work <dir>]` | Printed, with status 2 |

## The gamepane package

| Message | Cause |
|---|---|
| `this program is not in a game pane: drag it onto !GamePane or !GraphTask` | `gamepane::attach` outside a pane |

## Common Tcl errors

| Message | Error code | Cause |
|---|---|---|
| `can't read "x": no such variable` | `TCL LOOKUP VARNAME x` | Reading an unset variable |
| `can't read "a(i)": no such element in array` | `TCL LOOKUP VARNAME a` | Reading a missing element |
| `wrong # args: should be "cmd args"` | `TCL WRONGARGS` | A command given the wrong number of arguments |
| `bad option "x": must be a, b, or c` | `TCL LOOKUP INDEX option x` | An unknown subcommand or option |
| `expected integer but got "x"` | `TCL VALUE NUMBER` | A value that should be an integer |
| `expected boolean value but got "x"` | `TCL VALUE NUMBER` | A condition that is not a boolean |
| `divide by zero` | `ARITH DIVZERO {divide by zero}` | Integer division or remainder by 0 |
| `missing close-brace` | | An unbalanced brace in a script |
| `missing "` | | An unbalanced quote |
| `extra characters after close-brace` | | A braced word followed by other characters |
| `unmatched open brace in list` | `TCL VALUE LIST BRACE` | A string that is not a valid list |
| `couldn't open "x": no such file or directory` | `POSIX ENOENT {no such file or directory}` | `open` of a missing file |
| `too many nested evaluations (infinite loop?)` | `TCL LIMIT STACK` | Recursion beyond the limit |
| `invoked "break" outside of a loop` | `TCL UNEXPECTED_RESULT_CODE 3` | `break` not in a loop |
| `can't find package x` | `TCL PACKAGE UNFOUND` | `package require` of an unknown package |
| `dynamic loading is not currently available on this system` | | `load` of a shared library |

## See also

- [Errors](../language/09-errors.md)
- [Names, files and variables](../riscos/03-names-files-variables.md#risc-os-errors)
