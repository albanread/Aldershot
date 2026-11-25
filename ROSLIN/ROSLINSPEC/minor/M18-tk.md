# M18 Tk: the toolkit and its programs

Tk is the graphical toolkit of the Tcl language. ROSLIN carries Tk 9.1.0 with a port of its own, so that a Tk program is one Wimp [task](../glossary.md#t), each Tk toplevel is one Wimp window, and Tk's menus, dialogues, clipboard and look are the desktop's. The same Tk serves Tcl's `wish`, Python's `tkinter`, a `tk` module for LuaJIT and a `tk` package for Mojo, and four applications are built on it.

## 1. Purpose

This document specifies the port, the programs that link it, and the applications written in it. It covers these sources:

| Source | What it holds |
|---|---|
| `apps/tk/roslin/tkRoslinWindow.c` | Toplevels as Wimp windows, child windows as structures inside them, the store and its damage |
| `apps/tk/roslin/tkRoslinDraw.c`, `apps/tk/roslin/tkRoslinGfx.cpp`, `apps/tk/roslin/tkRoslinGfx.h` | Tk's X drawing calls onto the store. `tkRoslinGfx.cpp` is the only file that names Skia and the look, behind a C interface |
| `apps/tk/roslin/tkRoslinEvent.c` | Wimp events turned into X events, keys into keysyms, the notifier's part |
| `apps/tk/roslin/tkRoslinWm.c` | `wm`, the icon bar command `roslin::iconbar`, iconising |
| `apps/tk/roslin/tkRoslinMenu.c` | Tk menus as Wimp menus |
| `apps/tk/roslin/tkRoslinFont.c` | Tk fonts over the RISC OS outline fonts |
| `apps/tk/roslin/tkRoslinData.c` | The clipboard, the selection and drops |
| `apps/tk/roslin/tkRoslinLook.c`, `apps/tk/roslin/tkUnixDefault.h` | System colours, the classic widgets' defaults, the desktop's scroll bar and the ttk theme `roslin` |
| `apps/tk/roslin/tkRoslinStubs.c`, `apps/tk/roslin/tkUnixPort.h`, `apps/tk/roslin/tkRoslinInt.h` | The rest of Tk's platform layer |
| `apps/tk/roslin/tkRoslinSdk.c`, `apps/tk/roslin/roslin_tk.h` | `Roslin_TkInit()` and `Roslin_TkMain()` for a C program |
| `apps/tk/lib/roslin.tcl` | The Menu button's binding, the dialogues and `::tk::roslin` |
| `apps/tk/wishmain.c` | `wish` |
| `apps/tk/tkcore.c`, `apps/tk/tkcore.h` | The interpreter and callback core that the Lua and Mojo bindings share |
| `apps/lua/ltk.c`, `apps/lua/tk.lua` | LuaJIT's `tk` module |
| `apps/mojo/tk.mojo`, `apps/mojo/mojo_tk.c` | Mojo's `tk` package |
| `apps/python3/tkappinit.c` | `_tkinter`'s `Tcl_AppInit` |
| `apps/wish/`, `apps/weather/`, `apps/viewdata-app/`, `apps/pyapps/`, `apps/tcl/examples/!TkApp` | `!Wish`, `!Weather`, `!Viewdata`, `!IDLE`, `!Turtle` and `!TkApp` |
| `apps/tk/tk.mk`, `tools/get-tk.sh`, `tools/build-tk.sh`, `tools/mktkicon.py`, `tools/py-link-objs.py`, `apps/python3/pymain.c` | The build |

Tk's own generic code, ttk and scripts are compiled unchanged from the pinned tarball. Two functions of Tk's Unix files are renamed by `tools/build-tk.sh` in a copy under `out/gen`, so that the port's own are the ones Tk calls.

## 2. Context

Tk sits on the typed calls of [the Wimp client](../key/K03-libriscos-wimp.md), [the look](../key/K10-gfx-look.md) and the outline fonts, and on ROSLIN's Tcl, which is specified in [language runtimes](M08-languages.md).

```mermaid
flowchart TD
    Script["Tk script, tkinter, Lua or Mojo program"]
    Generic["Tk 9.1.0 generic code, ttk, scripts"]
    Port["The ROSLIN port: windows, wm, events, menus, fonts, data, look"]
    Gfx["tkRoslinGfx.cpp: the C interface to Skia and the look"]
    Tcl["ROSLIN's Tcl: the riscos package and the one loop"]
    Lib["libriscos typed calls"]
    Wimpd["wimpd"]
    Script --> Generic
    Generic --> Port
    Port --> Gfx
    Port --> Tcl
    Port --> Lib
    Gfx --> Lib
    Lib --> Wimpd
```

These terms are used throughout the document:

| Term | Meaning |
|---|---|
| Toplevel | A Tk window with no parent but the screen. Each is one Wimp window. |
| Child window | Any other Tk window (a button, a frame, a canvas). It is an offset, a size, a mapped flag and a clip region inside its toplevel. wimpd never hears of it. |
| Store | A raster surface in the task's memory, the size of a toplevel's client area, that Tk draws into whenever it likes. |
| TkScript | ROSLIN's file type &A6B, with the extension `.tk`: a Tcl script that uses Tk. |
| The one loop | Tcl's notifier, which waits in `Wimp_Poll`, so that Tcl's timers, files and Tk's events share one wait. |

## 3. Behaviour

### 3.1 Windows and drawing

- Every X drawing call on a window draws into its toplevel's store and adds to a damage region. At idle, and before the notifier waits, the damage is given to `wimp_force_redraw()`, as its rectangles when there are 16 or fewer and as their bounds otherwise.
- A redraw that wimpd asks for is answered at once from the store, with no call into Tk. A window that a script leaves without returning to the loop still shows its last picture whole.
- `XCopyArea` and `XGetImage` on a window read the store. Scrolling is Tk's own and moves pixels inside the store.
- A Tk pixel is a desktop pixel, 2 OS units. `tk scaling` is 1.25. Tk's y runs down from the top and is turned over at the boundary.
- A resize by the size icon is held to `wm minsize`, `maxsize`, `aspect` and `grid`, the store is made again, and Tk is sent ConfigureNotify. A toplevel has no Wimp scroll bars.
- Pixmaps are raster surfaces in the task's memory. A 1-bit pixmap is an 8-bit alpha surface.

### 3.2 Events

The port turns Wimp events into X events for Tk:

- Pointer movement, Enter and Leave, between and inside toplevels and their child windows, with the modifiers.
- Select, Menu and Adjust as buttons 1, 3 and 2. A press starts a point drag (`wimp_drag_box` type 7), so that the release and the pointer outside the window reach Tk, as Tk's implicit grab.
- The wheel as `<MouseWheel>` with a delta of 120 a notch to the widget under the pointer, `<Shift-MouseWheel>` for a sideways wheel, and a touchpad's lines as `<TouchpadScroll>`.
- Keys as keysyms carried in the keycode, so that Tk's bindings by keysym work.
- Focus, visibility, mapping and destruction. A child window's structure is dropped at its DestroyNotify.
- Message_ModeChange updates the screen's size. Message_WimpThemeChanged reloads the look, works out every scroll bar again, applies ttk's theme again, sends every window `<<ThemeChanged>>` and exposes every toplevel.

Every event queued alerts the notifier, so that a wait ends for an event that a filter claimed. A wait of 0 (`update`) is never lengthened by the pointer's null events.

### 3.3 Menus

A Tk menu is a Wimp menu, built from the Tk menus each time it opens:

- A command is an item, a cascade's menu its submenu, a checkbutton or radiobutton is ticked when on, a separator is a dotted line after the item before, and a disabled entry is shaded. An accelerator follows the label's text. The title is the menu's `-title` or the program's name, cut to 12 characters. Tear-off entries are dropped.
- `-postcommand` runs as each menu is built. A choice invokes the entry. A choice with Adjust builds the tree again with its new ticks and keeps it open.
- The Menu button over a widget that has a Button-3 binding of its own (on any tag but `all`) is the program's, and its `tk_popup` opens a Wimp menu. Otherwise the toplevel's `-menu` opens at the pointer. No menu bar is drawn.

### 3.4 Dialogues

| Tk call | What it is on ROSLIN |
|---|---|
| `tk_messageBox` | The Wimp's error box, with its category from the icon, OK and Cancel for `ok` and `okcancel`, and the other types as extra buttons |
| `tk_chooseColor` | The ColourPicker, at the pointer. It returns `#rrggbb`, or an empty string |
| `tk_getSaveFile` | A RISC OS save box drawn by Tk: the file's icon for its type, its name, Save and Cancel. The icon dragged to a directory's window gets the path by Message_DataSave and DataSaveAck. A drag to another application returns nothing |
| `tk_getOpenFile`, `tk_chooseDirectory` | A drop box, "Drag a file here", with the types asked for, a field, Open and Cancel. A file of the wrong type is refused with a line of text. `-initialdir` opens that directory in the Filer. Tk's own chooser is used when `::tk::roslin::fileDialog` is `chooser` |

The paths returned are Linux names with their type suffix. With `ROSLIN_TKTEST` set, the dialogues and the Menu binding stay Tk's own.

### 3.5 Fonts, the clipboard and drops

- Tk's fonts are the RISC OS outline fonts: families, weights, slants and sizes, metrics from `Font_ReadInfo`, and angled text. Each character's advance is a whole number of pixels.
- CLIPBOARD is the desktop's: Tk's selection is claimed with Message_ClaimEntity, and another task's Message_DataRequest is answered by RAMFetch and RAMTransmit or the scrap file. A paste from another task waits in the loop for at most 3 s. Text goes out as Latin-1, with `?` for what Latin-1 lacks, and comes in as Latin-1 unless it is valid UTF-8 with a character above 127. PRIMARY stays inside the process. Ctrl-X, Ctrl-C and Ctrl-V are `<<Cut>>`, `<<Copy>>` and `<<Paste>>`.
- `package require tkdnd` gives TkDND's drop side: `tkdnd::drop_target register W ?TYPES?` and `<<Drop:DND_Files>>` with `%D`, `%W`, `%T`, `%A`, `%X` and `%Y`. A file dropped by Message_DataLoad on a registered window is given to its binding. With no target, it goes to `::tk::roslin::OpenDocument PATH` when the program defines it.

### 3.6 The look

- The `system` colour names (`systemButtonFace`, `systemWindow`, `systemHighlight` and the rest) come from the Wimp's colours and the theme. A system colour's pixel says which colour it is, and the drawing layer turns it into the theme's colour at draw time, so a theme change needs only a redraw.
- The classic widgets' defaults are the system colours with `-highlightthickness` 0. Check and radio indicators are the look's option and radio icons. The scroll bar is the desktop's own, drawn by the look and hit-tested by it, as thick as the theme's bar.
- The ttk theme `roslin` is the desktop's theme. Its button, check, radio, entry, combobox, spinbox and scroll bar elements are Wimp icons drawn by the look. The other ttk widgets use ttk's default theme in the system colours. ttk's own themes stay.
- `roslin::look` returns the theme, whether it is painted, the bar's sizes and the system colours' values.

### 3.7 The icon bar

`roslin::iconbar ?-sprite NAME? ?-text TEXT? ?-command SCRIPT? ?-menu MENU? ?-drop SCRIPT?` puts the program's icon on the icon bar, and `roslin::iconbar delete` removes it. Select or Adjust runs `-command`. Menu opens `-menu` as a Wimp menu above the bar. A file dropped on the icon runs `-drop` with its path and type.

### 3.8 wish and TkScripts

- `!Tcl/bin/wish` is Tcl with Tk, and Tk's scripts are in `!Tcl/lib/tk9.1`. `tclsh` has no Tk.
- `!Tcl`'s `!Boot` and `!Run` set `Alias$Wish` and the run action of &A6B to `Run <Tcl$Dir>.bin.wish`. A TkScript double-clicked runs in wish with no task window. `*Wish SCRIPT` runs a script from a prompt or an Obey file.
- The task is named after the script's leaf. `-name NAME` after the script names it otherwise.
- A TkScript or a Tcl script run before `!Tcl` has been seen gives "TkScript files are run by !Tcl, and !Tcl has not been seen".
- In wish, Tcl's `exec` and `env` are Linux's. A Tk script uses `riscos::star` and `riscos::var` for `*` commands and system variables.

### 3.9 Tk for C, Python, Lua and Mojo

| Language | How it gets Tk |
|---|---|
| C | The SDK's `roslin/include/tk` and `roslin/lib` (`libtkroslin.a`, `libtk9.1.a`, `libtcl9.1.a`). `Roslin_TkInit(interp)` runs `Tcl_Init`, the riscos, roshost and declaritive packages, `Tk_Init` and `roslin.tcl`. `Roslin_TkMain(argc, argv, init)` finds the scripts beside the program or by `Tcl$Dir`, sets up the notifier and names the task after the program. `*CC` builds a source that includes `roslin_tk.h`, `tk.h` or `tcl.h` with the Tk headers and links it with `-Wl,-u,roslin_tk_sdk -ltkroslin -ltk9.1 -ltcl9.1` |
| Python | `!Python3/bin/python3` is linked again from cpython-box's objects with `_tkinter` added. Its `Tcl_AppInit` runs `Roslin_TkInit()`'s steps unless `tkinter.Tcl()` asked for Tcl alone. `tkinter`, `idlelib` and `turtledemo` are staged from the pinned CPython's library. The task is named after the script |
| LuaJIT | `!LuaJIT/luajit` on Linux preloads `tkcore` (`ltk.c`). `require "tk"` loads `tk.lua`, which wraps Tk's classic and ttk widgets, `tk.var`, `tk.bind`, `tk.after`, the dialogues and `tk.mainloop()`. A Tcl error is a Lua error, and a Lua error in a callback fails the Tcl command |
| Mojo | The SDK's `roslin/mojo/tk.mojo` over `mojo_tk.c`. `Tk()`, `tk.eval`, `tk.call`, widgets with keyword options, `tk.command(f, user)` for a `def (mut Event) raises` callback through one C-ABI trampoline. A program that imports `tk` is built as one on riscos and linked with Tk's libraries. On x86-64 the divide-by-zero trap that `libriscos/lowmem.c` unmasks is masked while Tk runs |

Each binding's interpreter is made once and set up by `Roslin_TkInit()`, with `argv` emptied first. A callback's Tcl command is owned by the first window its call names and is deleted at that window's DestroyNotify.

Tcl's and Tk's scripts are always `!Tcl`'s, found by `Tcl$Dir`, so `!Tcl` must have been seen before any of these runs.

### 3.10 The applications

| Application | Where | What it is |
|---|---|---|
| `!Wish` | `Apps` | A console for Tcl and Tk on the icon bar: a text widget with a `%` prompt, history on Up and Down, a line run when `info complete` says it is whole, `puts` and errors written in the console, files dropped on the icon or the console sourced. Its menu has Info, Help (the Tk manual in StrongHelp), Demos (Tk's widget demo) and Quit |
| `!Weather` | `Apps` | A TkScript that asks Open-Meteo by plain HTTP with Tcl's `http` package and its own JSON reader, and shows the place, now and 7 days, with a weather symbol on a canvas. Its choices are in `<Choices$Write>.Weather.Choices`. `Weather$Server` names another server |
| `!Viewdata` | `Apps` | A TkScript that calls a Viewdata board by telnet (this machine's `!Viewdata` service at 8023 by default, or a host and port typed) and draws its frames as teletext into a photo image of 640 by 480, each cell from the kernel's teletext font (`TTXFont` beside it) or a mosaic's bits, with double height, flash, hold and conceal. Keys typed in its screen, or its keypad's buttons, go to the board. Its choices are in `<Choices$Write>.Viewdata.Choices` |
| `!IDLE` | `Apps` | `*Python3 -m idlelib`: Python's IDLE |
| `!Turtle` | `Apps` | `*Python3 -m turtledemo`: Python's turtle demonstrations |
| `!TkApp`, `WidgetDemo` | Home's `Documents.Samples.Examples.Tcl` | A template application in Tk, and a TkScript that opens Tk's widget demo |

Each application's `!Run` refuses with a sentence when `!Tcl` (and for `!IDLE` and `!Turtle`, `!Python3`) has not been seen. None of them copies any of Tcl or Tk.

## 4. Requirements

- **M18-R01** A Tk program shall be one Wimp task, and each of its toplevels shall be one Wimp window.
- **M18-R02** A redraw that wimpd asks for shall be answered from the store, without running any Tk script.
- **M18-R03** Tk's generic code, ttk and scripts shall be compiled from the pinned 9.1.0 tarball without change; the build shall assert each rename it makes in its copy.
- **M18-R04** A Tk menu shall open as a Wimp menu, and no menu bar shall be drawn.
- **M18-R05** `tk_messageBox`, `tk_chooseColor`, `tk_getSaveFile`, `tk_getOpenFile` and `tk_chooseDirectory` shall use the desktop's boxes and protocols, except under `ROSLIN_TKTEST`.
- **M18-R06** Tk's CLIPBOARD selection shall be exchanged with other tasks by the desktop's clipboard protocol, and a paste shall wait at most 3 s.
- **M18-R07** A theme change shall reach every Tk window with no action by the program.
- **M18-R08** `tclsh` shall not contain Tk.
- **M18-R09** wish, tkinter, the LuaJIT module and the Mojo package shall each run `Roslin_TkInit()`'s set-up before the program's first Tk call.
- **M18-R10** A Lua or Mojo callback's error shall become the Tcl command's error, and no `longjmp` shall cross a Tcl frame.
- **M18-R11** On x86-64, Mojo's Tk package shall mask the divide-by-zero trap while Tk runs and restore the program's own mask while a callback runs.

## 5. Interfaces

### 5.1 Provided: commands and file types

| Interface | What it is |
|---|---|
| &A6B TkScript, `.tk` | A Tk script, run by `wish` |
| `*Wish SCRIPT [ARGS]` | Runs a script in wish |
| `wish` | `!Tcl/bin/wish` |
| `*CC` | Links Tk into a C program that includes its headers |
| `*Mojo` | Links Tk into a Mojo program that imports `tk` |

### 5.2 Provided: Tcl commands

| Command | What it does |
|---|---|
| `roslin::iconbar` | Section 3.7 |
| `roslin::look` | The theme and the system colours now |
| `::tk::roslin::OpenDocument PATH` | Called, if defined, with a file dropped on no target |
| `::tk::roslin::fileDialog` | `chooser` for Tk's own file dialogue |
| `tkdnd::drop_target register` | A drop target |

### 5.3 Provided: libraries

| Library | Contents |
|---|---|
| `libtkroslin.a` | The port, `tkcore`, `mojo_tk`, tclsh's ROSLIN packages and the notifier |
| `libtk9.1.a`, `libtcl9.1.a` | Tk and Tcl |
| `roslin_tk.h` | `Roslin_TkInit()`, `Roslin_TkMain()` |
| `tk.lua`, `tk.mojo` | The Lua and Mojo bindings |

### 5.4 Used

| From | What |
|---|---|
| [The Wimp client](../key/K03-libriscos-wimp.md) | Windows, redraws, menus, messages, drags, the caret |
| [The look](../key/K10-gfx-look.md) | Icons, furniture, the scroll bar, theme colours |
| [Graphics SWIs](../key/K07-swi-graphics.md) | The Font Manager |
| [Language runtimes](M08-languages.md) | ROSLIN's Tcl, its riscos package and the one loop; Python 3; LuaJIT |
| [Development tools](M09-dev-tools.md) | Mojo, `*CC`, the SDK |
| Skia | Drawing on the store |

## 6. Configuration and files

| Place | What it holds |
|---|---|
| `!Tcl/bin/wish` | wish |
| `!Tcl/lib/tk9.1` | Tk's scripts, `roslin.tcl`, the demos |
| `!Tcl/!Sprites` | TkScript's icons `file_a6b` and `small_a6b` |
| `!Python3/lib` | `tkinter`, `idlelib`, `turtledemo` |
| `!LuaJIT/lib/tk.lua` | The Lua module |
| `sdk/roslin/include/tk`, `sdk/roslin/lib`, `sdk/roslin/mojo/tk.mojo`, `sdk/examples/tkhello.c`, `tkhello.lua`, `tkhello.mojo` | Tk in the SDK |
| `Choices.Weather.Choices` | `!Weather`'s place and units |
| `Choices.Viewdata.Choices` | `!Viewdata`'s host and port |

| Variable | Meaning |
|---|---|
| `Tcl$Dir` | Where the scripts are found |
| `ROSLIN_TKTEST` | Keep Tk's own dialogues and Menu binding, for Tk's own suite |
| `Weather$Server` | `!Weather`'s server, for the tests |
| `Viewdata$Log` | A file `!Viewdata` writes what it drew to, for its test |

## 7. Errors and limits

| Limit | Value |
|---|---|
| A toplevel's store | 4 bytes a pixel of its client area |
| Damage given as rectangles | 16, else their bounds |
| A menu's title | 12 characters |
| A paste from another task | 3 s |

- Tcl's `http` package is present and TLS is not, so a Tk program reaches the network only by plain HTTP. tcllib is not shipped.
- A Tk error in an event goes to `bgerror`, which is Tk's own dialogue unless the program sets one.

## 8. Verification

| Suite | What it checks |
|---|---|
| `tk-smoke`, `tk-draw`, `tk-events`, `tk-wm`, `tk-text` | Drawing, pointer and key events, `wm` with five toplevels, fonts and text |
| `tk-wish` | A TkScript double-clicked in the Filer, and `*Wish` |
| `tk-menus`, `tk-clip`, `tk-look` | Menus on the Menu button, the clipboard between two wishes and another task, the look under several themes |
| `tk-demos`, `tk-app`, `tk-sdk` | Tk's widget demo, `!TkApp`, a C program and a Mojo program built against the SDK |
| `py-tkinter`, `lua-tk`, `mojo-tk` | The three bindings, driven by clicks and keys |
| `wish-app`, `weather-app`, `viewdata-app` | `!Wish`, `!Weather` and `!Viewdata` as a user runs them, `!Weather` against a test server, `!Viewdata` against a board run by hand, its drawing checked on a picture of the screen |
| `tk-suite`, `py-tktests` | Tk's and Python's own tests, run by hand, with their known failures listed |

## 9. Known limitations

- The drag source of TkDND, `<<Drop:DND_Text>>` and Message_DataOpen are not supported.
- The ttk notebook's tabs, the progress bar, the scale and the treeview's headings are drawn in ttk's default theme. A painted theme's window tile is not drawn behind frames.
- Options to Mojo's `tk` package are strings, and lists come back through `tk.split`.
- Tk does not draw at the display's own pixels at scale 2.

## 10. Related documents

- [The high-level design](../01-high-level-design.md)
- [The glossary](../glossary.md)
- [Language runtimes](M08-languages.md)
- [Development tools](M09-dev-tools.md)
- [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md)
- [Graphics: the look](../key/K10-gfx-look.md)
- [Help, StrongHelp and the manuals](M04-help.md), which carries the Tk manual
