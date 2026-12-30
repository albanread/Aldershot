# Differences

ROSLIN's Tcl is Tcl 9.1.0 as the Tcl Core Team released it, built as a static Linux program, with ROSLIN's own main program, notifier and packages. This appendix lists where it behaves differently from a standard `tclsh` on Linux, and from the Tcl of BOX, ROSLIN's sister project, whose scripts it is meant to run. Its last section lists where ROSLIN's Tk, in `wish`, differs from Tk 9.1 on X11, the Tk of Linux and other Unix systems.

## From a standard tclsh

| Area | Standard tclsh | ROSLIN's tclsh |
|---|---|---|
| Packages at start-up | None | `riscos` and `roshell` are loaded, for a script and for the prompt |
| `exec` | Runs Linux pipelines | Runs a `*` command or a Linux program on `PATH`, as BOX's does. Tcl's own is [::tcl::unix_exec](../library/10-processes.md#tclunix_exec). See [exec](../riscos/01-the-shell.md#exec). |
| `unknown` | Auto-loads, then at the prompt runs programs and expands abbreviations | Tries a `*` command or an alias first; at the prompt also a file or a program. Tcl's own is kept as `::tcl::unknown_tcl`. See [Unknown words](../riscos/01-the-shell.md#unknown-words). |
| `auto_noexec` | Not set | Set to 1 |
| `env` | The Linux environment | The Linux environment, falling back to RISC OS system variables for reading |
| The prompt | `% `, read with `gets` | The current directory's RISC OS name and ` % `, read with the task window's line editor, with `*` lines passed to the command line. See [The prompt](../guide/02-the-prompt.md). |
| The start-up file | `~/.tclshrc`, named by `tcl_rcFileName` | `<Choices$Write>.Tcl.Startup` |
| Escape, or Ctrl-C | Ends `tclsh` | At the prompt, ends the running command with the error `Escape`; in a script, ends the script |
| The notifier | `select()` | `poll()`, or the Wimp's poll while the program is a task with windows. See [The one loop](../riscos/10-the-event-loop.md). |
| The main loop after a script | Ends the program | Continues while a Declaritive task exists, as Tk's `wish` does |
| A script's name | A path | A path or a RISC OS name |
| `load` | Loads shared libraries | Fails: the program is static. See [load](../library/12-interpreters.md#load). |
| The Thread package | Usually available | Not included |
| `tcl_platform(roslin)` | Not set | 1 |
| The library | Usually in `/usr/lib/tcl9.1`, or a zip archive attached to the program | Ordinary files in `!Tcl`'s `lib/tcl9.1`, found from the program's own location |
| The `cookiejar` package | Needs `sqlite3` | Fails to load: no `sqlite3` package is included |
| `http` with `https` | Needs a TLS package | No TLS package is included |

Everything else in the language and the library, including TclOO, coroutines, `zipfs`, `zlib` and `clock`, is Tcl's own and works as in any Tcl 9.1.

## From BOX's Tcl

| Area | BOX | ROSLIN |
|---|---|---|
| The shell: `unknown`, `star`, `which`, `*`, the prompt | None | ROSLIN's own. See [The shell](../riscos/01-the-shell.md). |
| `file home` and `~` | `<Choices$Write>.Tcl` | The Linux home, which the programs Tcl runs also use. Tcl's own files are in [roshell::home](../riscos/01-the-shell.md#roshellhome). |
| The start-up file | `.tclshrc` in that home | `<Choices$Write>.Tcl.Startup` |
| A script that fails | RISC OS error &62A | `Tcl: the script failed`, or `ended with status N`, from `*Tcl`. The status is in `Sys$ReturnCode`. |
| `exec` and `star` | `*` commands only | A Linux program on `PATH` too, when the name is not a `*` command. `::tcl::unix_exec` works. |
| A `*` command's error number | The error's own | `0xD6` when the message ends `not found`, otherwise `0xFE` |
| Text | Latin-1 each way | UTF-8 each way |
| Addresses in `riscos::swi`'s result | 32 bits | 64 bits where the register holds an address; other registers as unsigned 32-bit numbers |
| `riscos::swi` | Any SWI of the ROM | The SWIs that libriscos answers; another is error &1E6 |
| `riscos::modules` | The modules' titles | An empty list |
| `riscos::var set -number` | A number variable | Its decimal digits, as a string |
| `riscos::file info` | The load and execution addresses as filed | Made from the file's type and date |
| `riscos::star`'s scratch file | In `<Wimp$ScrapDir>` | An unlinked file in `$TMPDIR` |
| `rosapps::attach` and the other commands for open documents | Through the ROSApps module | Through each application's own socket; the commands are the same |
| `wimp` | Wimp_Extend and the Input module, always | The window server's control connection, only with `--control`; no icons; `outline` is the visible area; `task` has `_` for a space; `menu` is 0; `picture` is a PNG of the screen; keys by the Wimp's codes |
| A workflow double-clicked | Runs | Opens in `!Workflows` |
| `tcl_platform(box)` | 1 | Not set; `tcl_platform(roslin)` is 1 |
| The `agent` package | Present | Not included |
| `declaritive` | Reads, sets and presses any program's windows, through Declaritive's SWIs | Makes and drives the script's own windows, in the process. BOX's names `windows`, `nodes`, `get`, `set`, `press`, `wait` and `swi` are kept, for the script's own windows. Another program's windows are reached with the `wimp` package. |
| `gamepane` | Version 1.0, through SWIs | Version 1.1, through standard output; no sprites, tiles, scenes or sound; no pointer |
| Added by ROSLIN | | `riscos::path`, `name`, `gstrans`, `commands`, `iscommand`, `shell`, `putenv` and `ctl`; the `roshell` package; `star`, `which` and `*` |

## From Tk on X11

ROSLIN's Tk is Tk 9.1.0, with its C and scripts unchanged, over a port to the desktop. `tk windowingsystem` returns `x11`, so Tk's scripts take their X11 branches, and the port's `roslin.tcl` changes what differs. A Tk program written for X11 runs here, and these are the places where it will see a difference.

### Not done

| Command or option | What a program sees |
|---|---|
| `tk print` | An error. ROSLIN has no `lpr`, which Tk's X11 printing uses, so ROSLIN's programs print through its printer drivers. `canvas postscript` works and writes a file. |
| `tk systray` | An error, as is Tk's widget demo of it. The icon bar is reached through `wm iconify`, or the port's own [roslin::iconbar](../tk/04-windows-and-menus.md#an-icon-of-the-programs-own-rosliniconbar). |
| `tk sysnotify` | An error: the desktop has no notifications |
| `toplevel -use`, `frame -container` | Embedding a window in another window, of this program or another, is not supported. `winfo id` is not an X window id. |
| `wm manage`, `wm forget` | Not supported: a frame cannot become a toplevel, nor a toplevel a frame |
| `send`, and `winfo interps` beyond the program itself | `send` is omitted |
| A drag out of Tk | `tkdnd::drag_source` is an error; only drops into Tk are supported |
| The mouse's wheel | Not sent to Tk |

### Done differently

| Area | Tk on X11 | Tk on ROSLIN |
|---|---|---|
| Windows | Decorated by the X window manager | Windows of the desktop, with the theme's furniture. See [Windows and menus](../tk/04-windows-and-menus.md). |
| `wm iconify` | The window manager's minimise | The window closes and an icon is placed on the icon bar |
| `wm attributes` | `-alpha`, `-fullscreen`, `-topmost`, `-type`, `-zoomed` | Only `-topmost` has an effect, within the program; the others are stored and returned |
| `wm` subcommands for X, such as `aspect`, `group`, `colormapwindows` | Passed to the window manager | Stored and returned; no effect |
| Menus | A menu bar across the toplevel; tear-offs; Alt-letter traversal | Wimp menus on the Menu button; no bar, no tear-offs, no keys. See [Menus](../tk/04-windows-and-menus.md#menus). |
| Mouse button 2 | The middle button: pastes `PRIMARY`, drags to scroll | Adjust, with RISC OS's meaning. See [The mouse buttons](../tk/03-events.md#the-mouse-buttons). |
| Mouse button 3 | The right button | Menu: a widget's own `<Button-3>` binding, else the window's menu |
| `<KeyRelease>` | When the key is released | Immediately after `<KeyPress>` |
| A modifier key pressed alone | An event | None |
| Typing | Any layout, input methods | The desktop's keyboard, Latin-1; no dead keys or input methods |
| Selections | `PRIMARY` and `CLIPBOARD` between programs | `CLIPBOARD` is the desktop's, text only; `PRIMARY` stays in the program |
| Clipboard text | UTF-8 | Sent as Latin-1; accepted as UTF-8 or Latin-1 |
| `tk_messageBox`, `tk_chooseColor` | Tk's own dialogues | The desktop's error box and colour picker |
| `tk_getSaveFile` | Tk's file chooser | A save box: drag the icon to a directory |
| `tk_getOpenFile`, `tk_chooseDirectory` | Tk's file chooser | A drop box: drag a file to it. Tk's chooser is used when `::tk::roslin::fileDialog` is `chooser`. |
| Fonts | X's or fontconfig's | RISC OS's outline fonts, with DejaVu for characters they lack, and a box for a character that is in neither; no shaping or right-to-left text |
| ttk's theme | `default` | `roslin`, the desktop's controls |
| Classic widgets' colours | Tk's greys | The theme's system colours |
| Scroll bars | Tk's own, `-width` wide | The desktop's, as thick as the theme's |
| The focus ring | `-highlightthickness` 1 or 2 | 0: the caret shows the focus |
| Cursors | X's cursor font | The desktop's pointers where one fits, else the default |
| Binary extensions | Loaded with `load` | Cannot be loaded; built into one's own `wish` with the SDK |
| File paths from dialogues | Linux paths | Linux paths, with the file type after a comma, such as `Notes,fff` |

Tk's own test suite is run on ROSLIN. Of the 12,159 tests it counts, 10,818 pass and 976 are skipped, on Arm, and most of the rest fail for the reasons above. ROSLIN's source lists each failure, with its reason where it is known, in `tests/tk-known-failures.txt`.

## See also

- [Tk on ROSLIN](../tk/01-tk-on-roslin.md)
- [Limits](02-limits.md)
- [The shell](../riscos/01-the-shell.md)
