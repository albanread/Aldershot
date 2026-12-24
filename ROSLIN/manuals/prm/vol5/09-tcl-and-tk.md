# Tcl and Tk

## Introduction and Overview

Tcl is ROSLIN's shell language, as it is BOX's language for driving the box. `!Tcl` provides Tcl 9.1.0 as `tclsh`, with ROSLIN's packages, and Tk 9.1.0 as `wish`. Obey files are still used for `!Boot` and `!Run`.

ROSLIN's `tclsh` is three things at once:

- a shell, in which a `*` command is a word of Tcl and the prompt is a `*` prompt with Tcl in it;
- a scripting language for the desktop, through the `riscos`, `wimp`, `declaritive`, `gamepane`, `rosapps` and `workflow` packages;
- a Wimp task when a script asks to be one, with one event loop shared by Tcl's timers, its files, Declaritive's windows and Tk's.

Tk on ROSLIN is a port of Tk 9.1.0 to the Wimp, with no X server. Tk's generic code, ttk and scripts are compiled unchanged from the pinned tarball. A Tk program is one Wimp task, each of its toplevels is one Wimp window, and its menus and dialogues are the desktop's. The same Tk serves Tcl's `wish`, Python's `tkinter`, LuaJIT's `tk` module, Mojo's `tk` package and C.

The automation lines that the `rosapps` package uses are in the chapter *Automation*.

## Technical details

### A * command as a word

Tcl calls `unknown` for a word it does not know. ROSLIN's `unknown` applies these rules in order:

1. a word that begins with `*` is passed to the command line;
2. otherwise, if Tcl can load a command of that name (`auto_load`), it is Tcl's;
3. otherwise, if the word is a `*` command or an alias (`riscos::iscommand`), it is passed to the command line;
4. otherwise Tcl's own `unknown` is called.

The line passed to the command line is the command's words joined by spaces, with any word that contains a space or a quote enclosed in double quotes. Tcl's substitutions are done first, so `Copy $src $dst` works. The command is obeyed by `riscos::shell`, as a task window's `*` prompt obeys it: by `os_cli()` and, if the name is not a command, alias or file, as a Linux program of that name on `PATH`.

When Tcl is used interactively, step 3 also accepts a word that is a file `*Run` would find, or a program on `PATH`. In a script it does not, so a script writes `Run file`.

### Names that are both Tcl's and a * command's

Tcl's own command is the one written exactly as Tcl has it, in lower case. Any other spelling is the `*` command. A leading `*`, or `star`, always reaches the `*` command.

| Tcl's | The * command |
|---|---|
| `append`, `close`, `error`, `eval`, `exec` | `*Append`, `*Close`, `*Error`, `*Eval`, `*Exec` |
| `if`, `info`, `list`, `load`, `rename` | `*If`, `*Info`, `*List`, `*Load`, `*Rename` |
| `set`, `time`, `unset` | `*Set`, `*Time`, `*Unset` |

Therefore `set a 1` is Tcl's, and `Set a 1`, `SET a 1`, `*set a 1`, `* set a 1` and `star set a 1` are `*Set`. `roshell::clashes` gives the list on a running system.

### Output and errors

| Command | What it does |
|---|---|
| `star COMMAND ?WORD ...?` | Runs it and returns its output, with the last newline removed |
| `exec COMMAND ?WORD ...?` | The same, with `-keepnewline`, `>` and `>>` to a file; pipes and `&` are refused. Tcl's own command is `::tcl::unix_exec` |
| `riscos::star LINE` | One string, the output as it came |
| `* COMMAND ?WORD ...?` | Runs it and shows its output |
| `which WORD` | Who answers a word: `tcl`, `star`, `alias`, `file`, `program`, or nothing |

A `*` command's error is a Tcl error with `errorCode {RISCOS number message}`. The command line supplies an error's text but no number, so the number is `0xD6` when the text ends "not found" and `0xFE` otherwise. A SWI's error has its own number.

### The prompt

When Tcl is used interactively, the prompt is the current directory's RISC OS name, followed by ` % `.

- A line that begins with `*` is passed to the command line exactly as typed, and Tcl does not read it.
- In a typed line whose first word is a `*` command, a `$` immediately after a letter, a digit or `_` is RISC OS's, so `Set Alias$Up Dir ^` works as typed. `$name` at a word's start and `${name}` are Tcl's. A script is Tcl throughout, so it writes `Set Alias\$Up ...` or `{Alias$Up}`.
- The keys are those of the task window's line editor. The history is Tcl's: `history`, `!!`, `!7`, `^old^new`.
- Escape ends the command or loop that is running with the error "Escape" (`errorCode` `RISCOS 0x11 Escape`), including one waiting in `vwait` or `update`.
- `<Choices$Write>.Tcl.Startup` is read first, if it exists.
- `roshell::prompt` may be defined to change the prompt.

### Names and variables

Tcl's own file commands (`open`, `file`, `glob`, `cd`, `source`) take Linux names. `riscos::path NAME` returns a RISC OS name's Linux path, and `riscos::name PATH` does the reverse. `*` commands, `riscos::file` and the packages accept either form.

When `env(Name)` is read and Linux's environment does not have it, the system variable of that name is returned. `riscos::var` reads and sets system variables.

### Where ROSLIN's Tcl differs from BOX's

| | BOX | ROSLIN |
|---|---|---|
| Start-up file | `~/.tclshrc` | `<Choices$Write>.Tcl.Startup` |
| A script that fails | RISC OS error &62A | The error "Tcl: the script failed" (or "ended with status N") from `*Tcl`; the status is in `Sys$ReturnCode` |
| `exec`, `star` | `*` commands only | A Linux program on `PATH` too |
| Text | Latin-1 each way | UTF-8 each way |
| `riscos::swi` | Any SWI of the ROM | The SWIs libriscos answers; any other gives error &1E6 |
| Addresses in `riscos::swi`'s result | 32 bits | 64 bits where the register is a pointer |
| `riscos::modules` | The modules' titles | Empty |
| `rosapps::attach` and the rest | Through the module | Through the shell's automation socket |
| `wimp` | Always | Only with `--control`; no icons |
| `tcl_platform` | `box` is 1 | `roslin` is 1 |

### The one loop

One process is one task and has one wait. tclsh uses ROSLIN's notifier. When the process is not a task it waits in `poll()` on Tcl's file handlers and an alert pipe. When it is a task it waits in `wimp_poll_idle()`, with Tcl's next timer as the null event's time and each readable file handler and the alert pipe as a libriscos poll word. Declaritive's and Tk's events are received through libriscos's poll filters and placed on Tcl's event queue, so a binding runs outside Wimp_Poll and may itself call `update` or `vwait`.

A script that blocks without waiting in Tcl (`after 1000` with no script, `gets stdin`, a long loop) freezes every window in the meantime.

### Tk's windows and drawing

```mermaid
flowchart TD
    Script[Tk program]
    Generic[Tk generic code]
    Port[ROSLIN port]
    Store[Store per toplevel]
    Tcl[Tcl notifier]
    Lib[libriscos]
    Wimpd[wimpd]
    Script --> Generic
    Generic --> Port
    Port --> Store
    Port --> Tcl
    Port --> Lib
    Lib --> Wimpd
```

*Tk on ROSLIN*

A *toplevel* is a Tk window with no parent but the screen, and each is one Wimp window. Every other Tk window (a button, a frame, a canvas) is an offset, a size, a mapped flag and a clip region inside its toplevel, and is not known to wimpd.

Each toplevel has a *store*, a raster surface of 4 bytes per pixel in the task's memory, the size of its client area. Tk draws into the store at any time, adding to a damage region. At idle the damage is passed to `wimp_force_redraw()`, as its rectangles when there are 16 or fewer and as their bounds otherwise. A redraw that wimpd requests is answered immediately from the store, with no call into Tk, so a window shows its last complete picture while a script is busy.

A Tk pixel is a desktop pixel, 2 OS units, and `tk scaling` is 1.25. A toplevel has no Wimp scroll bars.

### Tk's events

| Wimp | Tk |
|---|---|
| SELECT, MENU, ADJUST | Buttons 1, 3 and 2; a press starts a point drag, so that the release reaches Tk |
| The wheel | `<MouseWheel>` with a delta of 120 a notch; `<Shift-MouseWheel>` sideways; a touchpad's lines as `<TouchpadScroll>` |
| Keys | Keysyms, so that bindings by keysym work |
| Message_ModeChange | The screen's size |
| Message_WimpThemeChanged | The look reloaded, ttk's theme applied again, `<<ThemeChanged>>` to every window |

### Menus

A Tk menu is a Wimp menu, built each time it opens. A command is an item, a cascade's menu is its submenu, a checkbutton or radiobutton is ticked when on, a separator is a dotted line, and a disabled entry is shaded. The title is the menu's `-title` or the program's name, truncated to 12 characters. Tear-off entries are omitted. No menu bar is drawn. Instead, MENU over a widget that has its own Button-3 binding opens that widget's `tk_popup`, and otherwise the toplevel's `-menu` opens at the pointer. Choosing with ADJUST keeps the menu open.

### Dialogues

| Tk call | On ROSLIN |
|---|---|
| `tk_messageBox` | The Wimp's error box, with OK and Cancel and the other types as extra buttons |
| `tk_chooseColor` | The ColourPicker, at the pointer; it returns `#rrggbb`, or an empty string |
| `tk_getSaveFile` | A RISC OS save box: the file's icon, its name, Save and Cancel; dragging the icon to a directory's window gives the path |
| `tk_getOpenFile`, `tk_chooseDirectory` | A drop box, "Drag a file here", with a field, Open and Cancel |

The paths returned are Linux names with their type suffix. When `ROSLIN_TKTEST` is set, the dialogues and the Menu binding remain Tk's own.

### Fonts, the clipboard and drops

Tk's fonts are the RISC OS outline fonts, with metrics from `Font_ReadInfo`. CLIPBOARD is the desktop's clipboard. Tk's selection is claimed with Message_ClaimEntity, and a paste from another task waits in the loop for at most 3 s. Text is sent as Latin-1, with `?` for characters that Latin-1 lacks. PRIMARY stays inside the process. Ctrl-X, Ctrl-C and Ctrl-V are `<<Cut>>`, `<<Copy>>` and `<<Paste>>`.

`package require tkdnd` provides TkDND's drop side: `tkdnd::drop_target register W ?TYPES?` and `<<Drop:DND_Files>>` with `%D`, `%W`, `%T`, `%A`, `%X` and `%Y`. A file dropped outside any target is passed to `::tk::roslin::OpenDocument PATH` when the program defines it.

### The look

The `system` colour names (`systemButtonFace`, `systemWindow`, `systemHighlight` and the rest) come from the Wimp's colours and the theme, resolved at draw time, so a theme change needs only a redraw. The classic widgets' scroll bar is the desktop's own. The ttk theme `roslin` is the desktop's theme: its button, check, radio, entry, combobox, spinbox and scroll bar elements are Wimp icons drawn by the look.

## The Tcl packages

| Package | Commands |
|---|---|
| `riscos` 1.0 | `swi`, `swinumber`, `swiname`, `star`, `oscli`, `shell`, `var`, `file`, `block`, `read`, `modules`, `tasks`, `path`, `name`, `gstrans`, `commands`, `iscommand`, `putenv`, `ctl` |
| `roshell` 1.0 | `::unknown`, `::exec`, `star`, `*`, `which`, `roshell::clashes`, `roshell::home`, `apps`, `prompt`, `main` and the prompt's parts |
| `wimp` 1.0 | `windows`, `find`, `state`, `click`, `point`, `drag`, `key`, `type`, `menu`, `choose`, `close`, `front`, `picture`, `settle` |
| `declaritive` 1.1 | `task`, `window`, `load`, `json`, `validate`, `bind`, `open`, `front`, `close`, `delete`, `get`, `number`, `set`, `saved`, `update`, `patch`, `box`, `report`, `windows`, `nodes`, `press`, `wait`, `run`, `quit`, `event`, `swi` |
| `gamepane` 1.1 | `attach`, `begin`, `finish`, `present`, `wait`, `scene`, `clear`, `plot`, `rect`, `line`, `colour`, `linecolour`, `text`, `key`, `getkey`, `pointer`, `rgb` |
| `rosapps` 1.0, `workflow` 1.0 | BOX's packages |

### riscos

- `riscos::swi NAME|NUMBER ?ARG...?` takes at most 10 arguments, each an integer, a block name from `riscos::block new`, or a string passed as a pointer to a copy. It clears the X bit, turns a SWI error into a Tcl error with `errorCode {RISCOS 0xNN text}`, and otherwise returns R0 to R9. A register of kind `'i'` is returned as an unsigned 32-bit value, and any other is returned whole.
- `riscos::var get|set|unset|exists|names` takes `-string`, `-number`, `-expand` and `-macro`.
- `riscos::file info|type|settype|list` reports a file's kind, type, load and exec addresses and attributes. The load and exec addresses are derived from the type and the date, as on RISC OS.
- `riscos::block new|free|address|size|get|set` keeps blocks named `blockN`, of up to 64 MB.
- `riscos::read ADDR word|byte|string|bytes ?LEN?` checks that every page is mapped before it reads.
- `riscos::tasks` returns a dict for each task, with `handle`, `name` and `memory`.
- `riscos::ctl windows|menus|pointer X Y BUTTONS|key CODE|modifiers MODS|scroll DX DY|shot FILE|window HANDLE front|close` drives wimpd's control connection.

### wimp

The `wimp` package moves the pointer and presses keys through wimpd's control connection, which wimpd obeys only when started with `--control` (by the kernel command line or a test's rig). On any other desktop every command gives a Tcl error with `errorCode {WIMP nocontrol ...}`. A window's icons are in its task's own process, so `wimp::icons`, `wimp::icon` and `wimp::click -icon/-text` are errors (`WIMP unsupported`). A click by position (`-at`) works for any window. `wimp::key` takes the Wimp's key code, and `wimp::picture` gives a PNG of the screen.

### declaritive

A Tcl script, or a line typed at the prompt, creates Declaritive windows, declared as a Tcl dict or in Declaritive's JSON.

| Command | What it does |
|---|---|
| `declaritive::task ?NAME?` | Makes the script a Wimp task, once; `window` does it if it has not been done |
| `declaritive::window SPEC ?-closed?` | A window, from a dict or JSON; returns its handle |
| `declaritive::load FILE ?-closed?` | A window from a JSON file |
| `declaritive::json SPEC`, `validate SPEC` | The JSON given to Declaritive; "" or what is wrong in it |
| `declaritive::bind W EVENT ?SCRIPT?` | A script run on an event; `W` or `EVENT` may be `*` |
| `declaritive::event ?KEY?` | In a bound script, the event as a dict of `window id name node value kind number x y` |
| `declaritive::open W ?-centre? ?-pointer? ?-menu?` | Opens a window |
| `declaritive::close W`, `front W`, `delete W` | |
| `declaritive::get W ID ?PROP?`, `number W ID ?PROP?` | A node's property, as text or a number |
| `declaritive::set W ID PROP VALUE` | Sets a node's property; ID "" is the window |
| `declaritive::patch W CHANGES`, `update W SPEC` | Several properties; the window made again |
| `declaritive::press W ID ?VALUE?` | What a click would do; the bindings run before it returns |
| `declaritive::wait W ID PROP PATTERN ?MS?` | Waits, with the windows still answering, until the property matches |
| `declaritive::saved W PATH` | A save box's file is written |
| `declaritive::run`, `quit` | The events until the task ends; ends the task |

In a bound script `%W` is the window's handle, `%w` its id, `%i` the node's id, `%n` the event's name, `%v` the value, `%k` the kind, `%N` the number, `%x %y` the position, and `%%` a `%`. A Declaritive error is a Tcl error with `errorCode {RISCOS number message}`.

## The commands

### `*Tcl`

**Syntax**

```
*Tcl [script [args]]
*Tclsh [script [args]]
```

**Use**

`*Tcl` runs `Run <Tcl$Dir>.bin.tclsh ...` and checks `Sys$ReturnCode`, so that an Obey file stops when a script fails. `*Tclsh` runs `tclsh` directly. With no script, Tcl's prompt appears. A script may be named by its RISC OS name or its Linux path. A Tcl file (&A6D) that is double-clicked runs in a task window.

### `*Wish`

**Syntax**

```
*Wish SCRIPT [ARGS]
```

**Use**

Runs a script in `wish`, which is Tcl with Tk. `tclsh` has no Tk. A TkScript (&A6B, `.tk`) that is double-clicked runs in `wish` with no task window. The task is named after the script's leaf, or by `-name NAME` after the script. A TkScript run before `!Tcl` has been seen gives "TkScript files are run by !Tcl, and !Tcl has not been seen".

### `*Workflow`

**Syntax**

```
*Workflow run|test|record|describe <file> ...
```

**Use**

Runs `tclsh` with BOX's `workflow1.0/main.tcl`. At least two words are needed. `!Workflows`' engine runs it in a task window. Runs are kept in `<Choices$Write>.Tcl.Runs`.

## Tk for other languages

| Language | How it gets Tk |
|---|---|
| C | The SDK's `roslin/include/tk` and `roslin/lib` (`libtkroslin.a`, `libtk9.1.a`, `libtcl9.1.a`). A source that includes `roslin_tk.h`, `tk.h` or `tcl.h` is linked with `-Wl,-u,roslin_tk_sdk -ltkroslin -ltk9.1 -ltcl9.1` |
| Python | `!Python3/bin/python3` is linked with `_tkinter`; `tkinter`, `idlelib` and `turtledemo` are in its library |
| LuaJIT | `require "tk"` loads `tk.lua`: Tk's classic and ttk widgets, `tk.var`, `tk.bind`, `tk.after`, the dialogues and `tk.mainloop()`. A Tcl error is a Lua error |
| Mojo | `tk.mojo`: `Tk()`, `tk.eval`, `tk.call`, widgets with keyword options, and `tk.command(f, user)` for a callback. A program that imports `tk` is linked with Tk's libraries |

Tcl's and Tk's scripts are always `!Tcl`'s, found by `Tcl$Dir`, so `!Tcl` must have been seen before any of these runs.

### `Roslin_TkInit()`

**Prototype**

```
int Roslin_TkInit(Tcl_Interp *interp);
```

**Use**

Sets up an interpreter for Tk on ROSLIN by running `Tcl_Init`, the `riscos`, `roshost` and `declaritive` packages, `Tk_Init` and `roslin.tcl`. Each binding calls it, with `argv` emptied first, before the program's first Tk call.

**Related calls**

`Roslin_TkMain()`

### `Roslin_TkMain()`

**Prototype**

```
void Roslin_TkMain(int argc, char **argv, Tcl_AppInitProc *init);
```

**Use**

For a C program, this is `Tk_Main` preceded by what ROSLIN needs. It finds Tcl's and Tk's scripts by `Tcl$Dir`, or in a `lib` directory beside the program's `bin` directory, installs Tcl's notifier over the Wimp's poll, and names the task after the program. When `init` is NULL it runs `Roslin_TkInit()` alone, and the program is a wish, with a script named on its command line or else a prompt. It does not return.

**Example**

```
#include <roslin_tk.h>

static int init(Tcl_Interp *interp)
{
    if (Roslin_TkInit(interp) != TCL_OK) return TCL_ERROR;
    return Tcl_EvalEx(interp, "button .b -text Hello -command exit; pack .b", -1, 0);
}

int main(int argc, char **argv)
{
    Roslin_TkMain(argc, argv, init);
    return 0;
}
```

**Related calls**

`Roslin_TkInit()`

### ROSLIN's own Tk commands

| Command | What it does |
|---|---|
| `roslin::iconbar ?-sprite NAME? ?-text TEXT? ?-command SCRIPT? ?-menu MENU? ?-drop SCRIPT?` | Puts the program's icon on the right of the icon bar, with its sprite from the Wimp's pool. SELECT or ADJUST runs `-command`, MENU opens `-menu`, and a dropped file runs `-drop` with its path and its type (three hexadecimal digits) appended. `roslin::iconbar delete` removes it |
| `roslin::look` | The theme, whether it is painted, the bar's sizes and the system colours' values |
| `::tk::roslin::OpenDocument PATH` | Called, if defined, with a file dropped outside any target |
| `::tk::roslin::fileDialog` | Set to `chooser` for Tk's own file dialogue |

## Application notes

### A window from Tcl with Declaritive

```
package require declaritive
declaritive::task Hello
set w [declaritive::window {
    type window id hello title Hello
    children {
        {type text id msg text "Press the button"}
        {type button id greet text Greet}
    }
}]
declaritive::bind $w greet {declaritive::set %W msg text "Hello there"}
```

Run as a script, it ends in the event loop and continues until Quit. When it is typed at the prompt, the window responds while the prompt waits.

### A window from Tk

```
button .b -text Greet -command {.b configure -text "Hello there"}
pack .b
roslin::iconbar -text Hello -command {wm deiconify .}
```

Saved as a TkScript (&A6B) and double-clicked, it runs in `wish`.

### Applications written in Tk

| Application | What it is |
|---|---|
| `!Wish` | A console for Tcl and Tk on the icon bar |
| `!Weather` | A TkScript that shows the weather from Open-Meteo, by plain HTTP |
| `!IDLE` | Python's IDLE |
| `!Turtle` | Python's turtle demonstrations |
| `!TkApp` | A template application in Tk, in the Samples |

### Limits

- Tcl's `http` package is present but TLS is not, so a Tk program reaches the network only by plain HTTP.
- TkDND's drag source, `<<Drop:DND_Text>>` and Message_DataOpen are not supported.
- The ttk notebook's tabs, the progress bar, the scale and the treeview's headings are drawn in ttk's default theme.
- A Tk error in an event is passed to `bgerror`, which is Tk's own dialogue unless the program sets one.

See also: `docs/TCL.md`; `docs/TK.md`; M08 and M18 of ROSLINSPEC; the chapter *Automation*.
