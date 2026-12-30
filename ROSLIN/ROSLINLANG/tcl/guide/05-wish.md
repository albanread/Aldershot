# wish, the windowing shell

`wish` is Tcl with Tk, Tcl's window toolkit. A script run by `wish` can create buttons, fields, lists, text areas, canvases and menus with one line each, and bind scripts to events in them. On ROSLIN each Tk window is a desktop window, in the desktop's theme, with its menus on the Menu button and the desktop's own save box and error box. This chapter describes how to run `wish` and how a Tk program starts and ends. What Tk does on ROSLIN is described in the [Tk](../tk/01-tk-on-roslin.md) part of this manual.

## Where it is

`wish` is a separate program in `!Tcl`, beside `tclsh`, at `!Tcl.bin.wish`. Tk's scripts are in `!Tcl`'s `lib/tk9.1`, with Tk's widget demo in `lib/tk9.1/demos`.

| | `tclsh` | `wish` |
|---|---|---|
| Tk | Not available: `package require Tk` fails | Loaded before the script runs |
| The `riscos` package and Declaritive | Yes | Yes |
| ROSLIN's shell, `roshell` | Yes: `*` commands at the prompt | No: the prompt is Tk's own |
| A script's file type | Tcl, &A6D, run in a task window | TkScript, &A6B, run with no task window |
| After the script's last line | Ends, unless the script made Declaritive windows | Continues to serve the windows until `.` is destroyed |

The Filer must have seen `!Tcl` first, which it does when it shows the `Apps` directory. `!Tcl`'s `!Boot` then sets `*Wish` and the run action of TkScript files:

```text
Set Alias$Wish Run <Tcl$Dir>.bin.wish %%*0
Set Alias$@RunType_A6B Run <Tcl$Dir>.bin.wish %%0
```

## Running wish

| To | Do this |
|---|---|
| Type Tk commands and see them run | Open `!Wish` in the Languages folder of `Apps`, and click its icon on the icon bar |
| Run a Tk script | Double-click a TkScript file, or a file whose name ends in `.tk` |
| Run a Tk script from a command line or an Obey file | `*Wish script [arguments]` |
| Get wish's prompt in a task window | `*Wish` with no script |
| See what Tk can do | Choose Demos from `!Wish`'s icon menu, or double-click `WidgetDemo` in the Samples' `Examples.Tcl` |

### !Wish

`!Wish`, in the Languages folder of `Apps`, is the easiest way to start. It is a short Tk script run by `!Tcl`'s `wish`, so `!Tcl` must have been seen first, and `!Wish` tells you if it has not. When double-clicked, it places its icon on the icon bar.

| Do this | And |
|---|---|
| Double-click `!Wish` | Its icon appears on the icon bar |
| Click Select on the icon | The console opens, which is a window with a `%` prompt |
| Type a line and press Return | It runs immediately as Tcl, and its result, or its error in red, is shown below it |
| Press the up or down arrow | An earlier or later line is recalled |
| Drag a file onto the icon or the console | The file, a Tk script or any Tcl file, is run in the console, as `source` runs it |
| Press Menu on the icon | Its menu opens, with Info, Help, Demos and Quit |
| Close the console | It is hidden, and Select on the icon opens it again |

A line typed at the console runs in `!Wish`'s own `wish`, at the global level, so the main window, `.`, is yours to use. It stays hidden until something is placed in it. A window created at the prompt opens on the desktop immediately, and responds while the console waits for the next line:

```tcl
% button .b -text "Press me" -command {puts "Press me was clicked"}
.b
% pack .b
% wm title . "From the console"
```

What `puts` writes to the standard output or the standard error appears in the console, so the button's message is shown there when it is clicked. A line that is not a whole command, because a brace or a bracket is still open, continues on the next line, as at Tcl's prompt. An error in a binding or a timer's script is also written in the console, and is not shown in a box.

On the icon's menu, Info shows the versions of Tcl and Tk, Help opens the Tk manual, in StrongHelp, at its page on running Tk, and Demos opens Tk's widget demo in a separate `wish`. A file dropped on the icon or the console is run in `!Wish`'s `wish`, beside whatever was typed, so a program can be tried and then changed at the prompt.

`!Wish`'s `!RunImage` is itself a short Tk script, in four commented parts: the icon and its menu, made with [roslin::iconbar](../tk/04-windows-and-menus.md#an-icon-of-the-programs-own-rosliniconbar), the console, output and errors, and dropped files. It is worth reading as an example.

### The widget demo

Tk's own demonstration of its widgets is in `!Tcl`'s `lib/tk9.1/demos`. `WidgetDemo`, a TkScript in the Samples' `Examples.Tcl`, opens it with a double-click, as Demos on `!Wish`'s menu does. A click on a line of the demo opens that demo in its own window, with a button that shows its code. Every demo opens except the system tray's, because `tk systray` is not implemented. At `wish`'s prompt, the equivalent is:

```tcl
source [file join $tk_library demos widget]
```

### A TkScript file

A Tk script saved with the file type TkScript, &A6B, runs in `wish` when it is double-clicked. If the Filer has not yet seen `!Tcl`, the double-click reports this: `TkScript files are run by !Tcl, and !Tcl has not been seen`. A file with no type whose name ends in `.tk` is treated in the same way. The script runs as a separate desktop task with no task window, so all that it shows is its windows. The task is named after the file, without its type or extension, so `Hello,a6b` is the task `Hello`.

A Tcl file, &A6D, is still run by `tclsh` in a task window, and has no Tk. To run a `.tcl` script that uses Tk, give it the type TkScript, or run it with `*Wish`.

### *Wish

```text
*Wish [<script> [<arguments>] [-name <name>]]
```

With a script, the command runs it in `wish`. The script may be named by its RISC OS name or its Linux path, and the words after it are in [argv](../library/15-global-variables.md#argv). Tk's own options, such as `-name` and `-geometry`, follow the script's name. `-name` names the task, in place of the file's name:

```text
*Wish Home.Scripts.clock
*Wish <MyApp$Dir>.!RunImage -name MyApp
```

What the script prints with `puts` appears where `*Wish` was typed. When the script is run from an Obey file or by a double-click, that output cannot be read anywhere, so a Tk program shows its messages in its windows.

With no script, at a task window's prompt, `*Wish` starts `wish`'s own prompt, `% `, and opens its main window, `.`, beside it. The window responds while the prompt waits for a line. This prompt is Tk's, not ROSLIN's shell, so it has no `*` commands and none of [the prompt](02-the-prompt.md)'s line editing. `!Wish` provides a better one.

`*Wish` is an alias that `!Tcl`'s `!Boot` sets. It runs `wish` directly, and does not turn the script's exit status into an error as `*Tcl` does.

## A first Tk program

Save this with the file type TkScript, and double-click it:

```tcl
package require Tk
wm title . "Greeter"
ttk::label .prompt -text "Your name:"
ttk::entry .name -width 20
ttk::button .go -text "Greet" -default active -command greet
ttk::label .answer -text ""
grid .prompt .name -padx 6 -pady 6
grid .go -columnspan 2 -pady 4
grid .answer -columnspan 2 -pady 6
bind .name <Return> greet
focus .name

proc greet {} {
    set who [string trim [.name get]]
    if {$who eq ""} { set who "stranger" }
    .answer configure -text "Hello, $who"
}
```

A window opens with a field and a button. Type a name and press Return, or click Greet, and the line below changes. The field is the desktop's writable field and the button its default action button, drawn in the desktop's theme, because `ttk`'s widgets use the theme `roslin`. `package require Tk` is not needed in `wish`, where Tk is already loaded, but it does no harm and shows what the script needs.

The same lines typed one at a time into `!Wish`'s console build the same window step by step.

## How a Tk program ends

The script's last line is not its end. After it, `wish` continues to serve the program's windows, handling their redraws, clicks, keys, timers and bound scripts. The program ends when:

- its main window, `.`, is destroyed, by `destroy .` or by its close icon when `wm protocol . WM_DELETE_WINDOW` is not set;
- a script calls [exit](../library/10-processes.md#exit);
- the desktop asks it to quit, as the Task Manager's Quit does.

Closing a window other than `.` destroys only that window. To ask before closing, set the main window's protocol:

```tcl
wm protocol . WM_DELETE_WINDOW {
    if {[tk_messageBox -type okcancel -icon question -message "Quit Greeter?"] eq "ok"} {
        exit
    }
}
```

An error in a bound script, which has no caller to catch it, is a [background error](../language/09-errors.md#background-errors). Tk shows it in a separate window, with a button that shows the stack trace, and the program continues.

A program that is busy, in a long loop or a blocking read, does not respond to its windows until it returns, as in any Tk. Long work is split with [after](../language/12-events.md#after), or helped with `update`.

## Making a Tk application

A Tk program can be an application directory, with its own icon, as `!TkApp` in the Samples is. Its `!Run` runs the script with `*Wish`:

```text
If "<Tcl$Dir>" = "" Then Error !Tcl has not been seen: open the directory that holds it (Apps), then run !MyApp again
Set MyApp$Dir <Obey$Dir>
IconSprites <MyApp$Dir>.!Sprites
Wish <MyApp$Dir>.!RunImage -name MyApp
```

[A Tk application](../tk/07-tkapp.md) explains `!TkApp` line by line.

## See also

- [Tk on ROSLIN](../tk/01-tk-on-roslin.md)
- [Running programs](03-running-programs.md)
- [The !Tcl application](01-the-application.md)
