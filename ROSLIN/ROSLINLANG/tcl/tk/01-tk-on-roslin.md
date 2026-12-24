# Tk on ROSLIN

Tk is Tcl's window toolkit. A Tk program creates widgets, which are the parts of a window such as buttons, fields, lists and canvases, places them with a geometry manager, and binds scripts to their events. ROSLIN includes Tk 9.1.0, the Tcl Core Team's release, with its C and its scripts unchanged, over ROSLIN's own port, which runs Tk on the RISC OS desktop. The port uses the Wimp, the desktop's window manager, and Skia, which draws it. There is no X server underneath.

This part of the manual is a guide to Tk as it behaves on ROSLIN. It does not repeat Tk's own reference, because each Tk command is described in Tk's manual pages, at www.tcl-lang.org. ROSLIN's Tk manual, in `!Manuals` under Tk, covers the same ground as this part in short pages, and adds Tk in C and Python's tkinter.

## What the port gives

| Tk | On ROSLIN |
|---|---|
| A toplevel window, `.` among them | A window of the desktop, with the theme's title bar and furniture |
| The widgets | Drawn by Tk, in the theme's colours. ttk's widgets use the theme `roslin` and appear as the desktop's own controls |
| Mouse buttons 1, 2 and 3 | Select, Adjust and Menu |
| A toplevel's menu | A Wimp menu on the Menu button. There is no menu bar |
| `wm iconify` | An icon on the icon bar |
| `roslin::iconbar`, the port's own | An icon bar icon for as long as the program wants, with a menu and drops |
| `tk_messageBox`, `tk_chooseColor` | The desktop's error box and colour picker |
| `tk_getSaveFile` | A RISC OS save box, from which the file's icon is dragged to a directory |
| `tk_getOpenFile`, `tk_chooseDirectory` | A drop box, to which a file is dragged from the Filer |
| The clipboard | The desktop's |
| Fonts | RISC OS's outline fonts |
| A file dragged from the Filer | Passed to a window that asks for drops, through the `tkdnd` package |

`tk windowingsystem` returns `x11`, so Tk's own scripts take their X11 branches. The port's script, `roslin.tcl`, which Tk reads after its own, changes what differs. A program that tests `tk windowingsystem` sees `x11`, and `tcl_platform(roslin)` is 1.

## Where Tk is

Tk is in `wish`, not in `tclsh`. See [wish, the windowing shell](../guide/05-wish.md) for how to run it.

| Item | What it is |
|---|---|
| `!Tcl.bin.wish` | Tcl 9.1 with Tk 9.1 linked in, the `riscos` package and Declaritive |
| `lib/tk9.1` | Tk's scripts, ttk's, Tk's images and messages, and the port's `roslin.tcl` |
| `lib/tk9.1/demos` | Tk's widget demo and its programs |
| TkScript, &A6B, or a name ending `.tk` | A Tk script, run by `wish` with no task window |

`package require Tk` returns `9.1.0`, and ttk, Tk's themed widgets, comes with it. ROSLIN adds the package `tkdnd`, for files dropped on a window. Binary extensions, such as Img or TkTable, cannot be loaded, because ROSLIN's programs are static. However, PNG, GIF, PPM and SVG images are supported by Tk itself.

## Tk and Declaritive

A Tcl program has two ways to create windows on ROSLIN:

| | Tk | [Declaritive](../riscos/05-windows.md) |
|---|---|---|
| A window is | Widgets made one by one, placed by a geometry manager | A spec, a dict, made into Wimp icons |
| Drawn by | Tk, in the theme's colours | The Wimp's icons, as in other desktop programs |
| Runs in | `wish` | `tclsh` or `wish` |
| Good for | Programs written for Tk elsewhere; canvases, text editors, lists | Dialogue boxes that look exactly like the desktop's |

Both can be used in one `wish`. A Declaritive window opened by a Tk script works beside its Tk windows, from the same event loop.

## In this part

- [Widgets and geometry managers](02-widgets.md): the widgets, ttk, `pack`, `grid` and `place`.
- [Events and bindings](03-events.md): `bind`, the mouse buttons, the keys, the focus and the event loop.
- [Windows and menus](04-windows-and-menus.md): `wm`, the icon bar and the Menu button.
- [Dialogues, the clipboard and drag and drop](05-dialogues.md): message boxes, the save box, the drop box and `tkdnd`.
- [Fonts and the look](06-fonts-and-look.md): outline fonts, the theme `roslin` and the system colours.
- [A Tk application](07-tkapp.md): `!TkApp`, the template in the Samples.

## Tk outside wish

The same Tk is used by two other kinds of program, which ROSLIN's Tk manual in `!Manuals` describes:

- **C.** ROSLIN's SDK has Tcl's and Tk's headers and libraries. A C program that includes `roslin_tk.h` and calls `Roslin_TkMain` is itself a `wish`, built by `*CC` with nothing added to the line.
- **Python.** `!Python3`'s tkinter is this Tk, with the same look, menus, dialogues and clipboard. `!Tcl` must have been seen, since tkinter uses `!Tcl`'s scripts.

## What is not done

Some parts of Tk are not implemented on ROSLIN: `tk print`, `tk systray` and `tk sysnotify`, embedding with `-use` and `-container`, `wm manage` and `wm forget`, and `send`. Menus have no bar and no tear-offs, and `PRIMARY`, X's selection, stays inside the program. [Differences](../appendix/03-differences.md#from-tk-on-x11) lists each difference, and [Limits](../appendix/02-limits.md#tk) the fixed sizes and times.

Tk's own test suite is run on ROSLIN. Of its 12,159 tests, 10,817 pass and 976 are skipped, on Arm. ROSLIN's source lists each test that fails, with its reason where it is known, in `tests/tk-known-failures.txt`. Most are the differences above.

## See also

- [wish, the windowing shell](../guide/05-wish.md)
- [Windows](../riscos/05-windows.md), the declaritive package
- [The one loop](../riscos/10-the-event-loop.md)
