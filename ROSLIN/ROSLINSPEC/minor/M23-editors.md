# M23 Editors as engines: Nvim, NZap and Lem

ROSLIN carries three text editors that are each built in two processes: a front end that is a Wimp task, and an editor that runs as a child process and owns the text. !Nvim puts a desktop window round Neovim. !NZap is the RISC OS editor Zap made again, with a Rust engine. !Lem puts a desktop window round Lem, an editor written in Common Lisp. In each, the front end owns every window, menu and dialogue box, and the editor owns every buffer and command. No code of Neovim or Lem is linked into ROSLIN's programs.

## 1. Purpose

This document specifies the three editors: how each front end starts its editor, the protocol between them, what the user sees, what each keeps in its Choices, and how each ends. It covers these sources:

| Path | Lines | Content |
|---|---|---|
| `apps/nvim/nvimapp.cpp` | 2183 | !Nvim's front end: the window, the menus, the dialogues, the Choices, the main loop |
| `apps/nvim/engine.cpp`, `engine.h` | 296 | The Neovim child process and its MessagePack-RPC |
| `apps/nvim/msgpack.cpp`, `msgpack.h` | 369 | A MessagePack coder |
| `apps/nvim/grid.cpp`, `grid.h` | 334 | The grid of cells that Neovim's redraw events describe |
| `apps/nvim/ui.cpp`, `ui.h` | 379 | The tab line, command line, completion menu and messages, kept apart from the grid |
| `apps/nvim/keys.cpp`, `keys.h` | 212 | Wimp key codes to Neovim's key names |
| `apps/nvim/riscos.lua` | 235 | The setup the front end runs in Neovim before it attaches |
| `apps/nvim/pins.txt`, `apps/nvim/patches/` | | The engine's pinned source tarballs and two patches |
| `apps/nvim/nvim.mk`, `tools/build-nvim.sh`, `tools/nvim-notices.py`, `tools/nvim-tools.py` | | The build of the front end, the engine, its notices and its toolbar pictures |
| `apps/nzap/nzap.cpp` | 1766 | !NZap's front end |
| `apps/nzap/nzkeys.h` | 142 | Wimp key codes to Zap's key numbers |
| `apps/nzap/engine/` | about 27000 | !NZap's engine, a Rust crate: buffers, views, commands, keymaps, modes, search, spelling, the renderer |
| `apps/nzap/config/` | | The default Keys, Menus, Settings and Types files, compiled into the engine |
| `apps/nzap/spec.md`, `apps/nzap/commands.md` | 627, 1476 | !NZap's own requirements and its command reference |
| `apps/nzap/nzap.mk`, `apps/nzap/engine/engine.mk` | | The build of the front end and the engine |
| `apps/lem/lem.cpp` | 4526 | !Lem's front end, also !Lisp's |
| `apps/lem/json.hpp` | 323 | A JSON coder |
| `apps/lem/lisp/` | | ROSLIN's extension to Lem, loaded into the engine's image |
| `apps/lem/patches/` | | Three patches to Lem and its JSON-RPC library |
| `apps/lem/enchant_roslin.c` | 409 | ROSLIN's provider for enchant, the library through which Lem checks spelling |
| `apps/lem/which.c` | 78 | A `which` program, which Lem asks whether a program is on the path |
| `apps/lem/lem.mk`, `tools/lem-notices.py`, `tools/lem-tools.py` | | The build of !Lem, its notices and its toolbar pictures |

The engine launcher `apps/lisp/engine.c` and the face of !Lisp belong to [language runtimes](M08-languages.md). This document refers to them and does not repeat them.

The following terms are used throughout.

- The **front end** is the editor's `!RunImage`: a Wimp task built on [Declaritive](../key/K13-declaritive.md).
- The **engine** is the child process that holds the text. Each front end has exactly one.
- A **surface** is a Declaritive window part whose pixels the program draws itself.
- A **grid** is a rectangle of character cells, each with a highlight.
- A **slotted session** is a ROSAPPS engine link with 16 page slots, one for each view ([ROSAPPS](../key/K14-rosapps.md#51-the-engine-links-c-interface)).

## 2. Context

```mermaid
flowchart LR
    filer["Filer"] -->|"!Run"| nv["!Nvim front end"]
    filer -->|"!Run"| nz["!NZap front end"]
    filer -->|"!Run"| lm["!Lem front end"]
    nv -->|"stdin, stdout: MessagePack-RPC"| nve["Engine: Neovim --embed"]
    nz -->|"fd 3 lines, fd 4 page slots"| nze["Engine: Rust"]
    lm -->|"stdin, stdout: JSON-RPC"| lme["Engine-cpu: SBCL with lem.core"]
    nv --> decl["Declaritive"]
    nz --> decl
    lm --> decl
    decl --> wimpd["wimpd"]
```

The three editors differ in where the text is drawn. !Nvim and !Lem receive a description of the screen as cells and draw the cells on a surface themselves. !NZap's engine draws each view's pixels into a slot of a ROSAPPS page, and the front end shows the slot in the view's window.

| Editor | Engine | Link | Who draws the text |
|---|---|---|---|
| !Nvim | Neovim 0.12.6, a static musl program, `!Nvim.Engine` | MessagePack-RPC on the child's standard input and output | The front end, from Neovim's grid |
| !NZap | A static Rust program, `!NZap.Engine` | The ROSAPPS engine link, slotted: lines on descriptor 3, pages on descriptor 4 | The engine, into the view's slot |
| !Lem | SBCL with Lem's saved image `lem.core`, started by `!Lem.Engine-<cpu>` | JSON-RPC 2.0, each message framed by `Content-Length`, on the child's standard input and output | The front end, from Lem's views |

## 3. Behaviour

### 3.1 !Nvim: start

1. `!Run` sets `Nvim$Dir`, loads the icons and runs `!RunImage` with the command's arguments. `!Nvim` claims no file type. A file is edited by naming it, or by dropping it on the icon or the window.
2. The front end finds its directory from `Nvim$Dir`, or from `/proc/self/exe`. It joins the desktop with `decl_initialise()`, reads its Choices, finds its fonts and reads the Wimp's palette.
3. It creates the main window and nine dialogues (Info, Save as, Open, Find and Replace, Go to line, Choices, the question box, the messages window and the tab menu).
4. It starts the engine as `Engine --embed [-- FILE ...]` with `VIMRUNTIME` set to `!Nvim.Runtime`. Each file argument is turned into its Linux name.
5. The engine runs in a process group of its own, so that the programs it starts (`:!` commands and `:terminal` jobs) end with it. On Linux it is killed if the front end dies (`PR_SET_PDEATHSIG`).
6. The front end calls `nvim_get_api_info` to learn its channel. It then runs `riscos.lua` with `nvim_exec_lua`, passing the channel, and sets `background` to `dark` or `light` from the Choices.
7. It attaches as the UI with `nvim_ui_attach`, at 80 by 25 cells, with `ext_tabline`, `ext_cmdline`, `ext_popupmenu` and `ext_messages`. Neovim then leaves the tab line, the command line, the completion menu and the messages out of its grid and describes them in events instead.
8. It fetches Neovim's own menus and adds them to its menu tree.

`riscos.lua` runs before any `init.lua`. It makes the `+` and `*` registers the desktop's clipboard, through the requests `riscos_copy` and `riscos_paste` to the front end. It also defines the functions the front end calls for Find, Replace, the count of buffers not written, and similar.

### 3.2 !Nvim: the window

The window is a Declaritive window with a toolbar, a menu tree (File, Edit, View, Buffers, Neovim's own menus, Help) and one surface. The front end draws the surface from top to bottom as:

- the tab strip, 52 OS units high: a tab for each buffer, and one for each tab page when there is more than one;
- the grid, with a scroll bar 40 OS units wide at its right;
- the foot, 48 OS units high: the command line as a writable field, or the messages, and a status line with the mode, the file's type, the place and whether the buffer is changed.

The completion menu hangs over the grid as a menu. Long messages (`:ls`, `:messages`, a `:!` command's output) go to the messages window. Neovim's `:confirm` questions go to the question box.

A cell's colours come from Neovim's highlights. Neovim's `0xRRGGBB` becomes the Wimp's `&BBGGRR00`. With the colours choice `desktop`, each colour is the nearest of the desktop's sixteen.

### 3.3 !Nvim: input and output

- Keys typed on the surface become Neovim's key names (`keys.cpp`) and go with `nvim_input`. Every key is still Neovim's own: nothing the front end adds takes a key from it.
- Pointer clicks, drags and the wheel go with `nvim_input_mouse`.
- A resize of the surface changes the grid's size with `nvim_ui_try_resize`.
- Menu entries and dialogue buttons run Ex commands with `nvim_command`, or Lua with `nvim_exec_lua`.
- A paste goes with `nvim_paste`.
- Neovim's `redraw` notifications are applied to the grid and to the parts of `ui.h`. The screen is shown only at a `flush`, when it is whole.

The front end watches the engine's pipe with a poll word, so that it never waits for the engine.

### 3.4 !Nvim: end

- The window's close icon, the Quit entries and a buffer's close ask the question about work that is not saved (K03, section 8.11). Save has Neovim write each changed buffer (`riscos_save_next` in `riscos.lua`), and opens the save box for one with no name. `:confirm`, typed, keeps Neovim's own question.
- Message_PreQuit from another task, while any buffer has changes not written, is acknowledged, which stops the desktop's quit, and the front end then asks as for Quit.
- Message_Quit ends the program at once.
- The program ends when the engine ends. It then stops the engine: it waits up to 2 s for it to go, then sends TERM and then KILL to its whole process group.

### 3.5 !NZap: start

!NZap is Zap made again. Its own specification, `apps/nzap/spec.md`, states every behaviour it is to have, in requirements NZ-R01 to NZ-R184, and lists in its section 8 those that the code does not yet keep. This section describes the front end and the link as the code has them.

1. `!Run` sets `NZap$Dir`, loads the icons and runs `!RunImage` with its arguments.
2. The front end puts its icon on the icon bar. With a file argument, it opens the file.
3. When it first needs the engine, it opens a slotted ROSAPPS session on `!NZap.Engine`, or on `$NZAP_ENGINE` when that is set. The first line it sends is `start APPDIR CHOICES`, where `CHOICES` is the Linux name of `<Choices$Write>.NZap`, made if it is missing.
4. The engine reads its defaults, which are compiled into it from `apps/nzap/config/`. It then reads the user's `Keys`, `Settings` and `Menus` from the Choices directory, when they are there, over the defaults.

### 3.6 !NZap: views and lines

Each view is a Declaritive window whose body is one surface bound to one slot of the engine's page. At most 16 views are open at once (`ROSAPPS_SLOTS`). The surface's input is `none`, so Declaritive tells the engine nothing. The front end sends each view's own lines instead.

The lines are those of `apps/nzap/spec.md` section 6. Each field is escaped so that it holds no space: `\s` is a space, `\\` a backslash, `\n`, `\r` and `\t` the control characters, and `\e` alone an empty field. The main ones are:

| Direction | Lines |
|---|---|
| To the engine | `view N W H`, `close N`, `focus N`, `key N KEYNUM`, `press`, `drag`, `release` and `dclick N X Y B`, `scroll N X Y`, `menu N PATH`, `menuopen N MENU MODS`, `iconbar B`, `load PATH TYPE ...`, `save N PATH`, `paste TEXT`, `mini N TEXT`, `miniend N`, `answer ID ...`, `taskout`, `taskend`, `throwback ...` |
| From the engine | `open N TITLE W H X Y`, `title`, `closewin N`, `extent`, `scrollto`, `caret`, `minibuffer N PROMPT TEXT CURSOR`, `miniclose`, `menu`, `tick`, `shade`, `menuready`, `dialogue ID JSON`, `question ID TITLE TEXT ACT...`, `clip`, `wantpaste`, `savebox`, `saved`, `task`, `taskin`, `throwback on`, `beep`, `error`, `note`, `bound N HEX`, `modified K`, `opentypes TYPE...`, `quit` |

The front end handles them as follows.

- A key becomes Zap's key number (`nzkeys.h`). It goes to the engine only when the view's keymap binds it, as the engine's last `bound` line says. Any other key is passed on at once with Wimp_ProcessKey, so that the desktop's hot keys work.
- Menus are the engine's, built from Zap's Menus file. When MENU is clicked, the front end sends `menuopen` and opens the menu when the engine answers `menuready`, or after 0.4 s.
- The minibuffer is a one-line window under its view. Its field sends the whole text after each change (`mini`). Keys the field does not take go to the engine as key numbers.
- Dialogues are Declaritive windows that the engine gives as JSON.
- Message_DataOpen loads a file whose type is one of those the engine named in `opentypes`, which is &FFF until the engine says otherwise.
- Message_PreQuit is acknowledged while the engine reports modified buffers, and the front end asks.

### 3.7 !NZap: the engine

The engine is a static Rust program built with cargo, offline, for the host and for the two musl targets. It holds each buffer as bytes and gives positions as byte offsets. It has Zap's built-in modes: Text, the binary modes (Byte, HalfWord, Word, DoubleWord, ASCII), Code (a disassembler of 32-bit ARM and AArch64), BASIC (tokenised BBC BASIC as text), Taskwindow and Throwback, and table-driven colouring modes for many languages. Its cell font is the RISC OS system font from `apps/graphtask/vdufont.h`, made by `build.rs` into an 8 by 16 cell. The user can choose an anti-aliased font and its size instead (`options.rs`). No file of Zap's is read at build time.

ZapSpell's commands, and the check of each word as it is typed, use ROSLIN's one checker of spelling, `roslin-lang`, with the user's own words (`spell.rs`, `docs/LANGUAGE.md`).

The engine also has two command-line forms for testing: `--batch`, a headless runner for comparing its results with Zap's, and `--run FILE COMMANDS`, which runs one command string on a file and writes the result to standard output.

### 3.8 !NZap: programs

`COMPILE`, `CHECK`, `SAVEANDRUN` and `RUNIN` save the file and ask the crate `roslin-build` for a plan ([the shared build library](M09-dev-tools.md#324-the-shared-build-library)), which `!Code` uses too. The engine starts the plan's programs itself; its `*` commands run in a task window that the front end starts. All of it is shown in one buffer, Output, in Taskwindow mode. The problems the library reads in it go to a Throwback buffer, Errors, and the caret to the first one's line and column. `NEXTERROR` and `LASTERROR` go through them. A build asked for from Output or Errors is of the file that was built last. Nothing is started, opened or written until one of these commands is run.

### 3.9 !NZap: end

When the engine ends by itself, the front end closes every view, dialogue and question, ends any task windows the engine had started, and shows a note that says how the engine ended. The icon stays on the icon bar, and the engine is started again when it is next needed.

While a file has changes that are not saved, the engine writes a copy of it to `Choices:NZap.Recovery` when the front end asks: once nothing has changed for five seconds, and at least each minute. If only the engine stops, the front end offers the copies at once. If the program stops, they are offered at its next start. A save, Discard or a quit that has asked removes the copy (`docs/UNSAVED.md`, NZ-R184).

### 3.10 !Lem: start

1. `!Boot` sets `Lem$Dir`, loads the icons and sets `Alias$Lem` so that `*Lem` runs the engine as a plain command. `!Run` runs `!Boot` and then starts `!RunImage` as a Wimp task with its arguments.
2. The front end reads its Choices from `Choices:Lem.Choices`, creates its window and its boxes, and opens each file named on its command line.
3. It starts the engine `Engine-<machine>` from its own directory, where `<machine>` is `uname`'s machine name, as `Engine-<machine> --core <dir>/lem.core`. It removes `ROSLIN_START_TOKEN` from the child's environment, so that the child does not look like the task itself. If the engine is missing, it reports that the engine could not be started and ends with status 1.
4. Lem's home is `Choices/Lem/` in the user's Home. The front end writes Lem's `init.lisp` there at each start. It loads the engine's share of keeping copies (`apps/lem/lisp/keep.lisp`) and then the user's own `.lemrc` in Home, if there is one.
5. It sends Lem's `login` with the display's size in cells.

The engine launcher is `apps/lisp/engine.c`, the one launcher of SBCL for !Lem and !Lisp. With `-lang lisp`, the same front end is the face of !Lisp: the window is titled Lisp, Lem's home is `Choices/Lisp/` in the user's Home, its `init.lisp` is written there at each start, and the working directory is Home's `Lisp`. [Language runtimes](M08-languages.md) describes !Lisp.

### 3.11 !Lem: the window and the protocol

The window is a Declaritive window with a toolbar, a status bar and a surface. The front end draws on the surface the tab strip and Lem's views, in Corpus.Medium. Wimp key codes become Lem's key names, and a place on the surface becomes a cell.

The keys are Lem's own, Emacs's, in !Lem, and RISC OS's in !Lisp, until the user chooses the others in Choices. With Emacs's keys the front end takes no key, and Escape followed by a key is Meta. With RISC OS's keys a keymap of the extension's is searched before Lem's, and the front end takes F3, Ctrl-V, Ctrl-F, Ctrl-G, Ctrl-O and Ctrl-Shift-S. The menus and the toolbar's hints show the keys in force.

Where a window is split, the front end draws a line between the views, stronger beside the view with the caret. A line can be dragged. The views keep their shares of the display when its size changes.

The front end handles Lem's own notifications (`make-view`, `delete-view`, `change-view`, `resize-view`, `move-view`, `clear`, `clear-eol`, `clear-eob`, `put`, `modeline-put`, `move-cursor`, `update-foreground`, `update-background`, `update-cursor-shape`, `bulk`, `set-font`, `exit`, and the clipboard's `set-clipboard-text`). ROSLIN's extension, `apps/lem/lisp/window.lisp`, adds notifications whose names start `roslin/`: the tab list, the status line, errors, a request for a file name, files written, Find and Replace results, the selection, the buffers not saved, requests to confirm a close, to quit and to open the text's menu, and a numbered request for the clipboard's text.

In the other direction the front end invokes the extension's commands, among them `roslin/command` (a Lem command by name), `roslin/open`, `roslin/save`, `roslin/save-as`, `roslin/save-all`, `roslin/write-file`, `roslin/write-copy`, `roslin/insert-text`, `roslin/revert`, `roslin/wrap`, `roslin/keys`, `roslin/resize`, `roslin/line`, `roslin/clipboard`, `roslin/unsaved` and `roslin/quit`. A buffer with no file is saved through the window's save box.

### 3.12 !Lem: end

Quit asks the engine which buffers are not saved, and the front end asks the user the question about work that is not saved (K03, section 8.11). A file changed by another program as well as in its buffer is asked about in Lem's echo area before it is saved, with the window shown (`apps/lem/lisp/files.lisp`, docs/UNSAVED.md); a Cancel there stops the quit. Save has the engine write those with a file, and opens the save box for each of the others. Message_PreQuit is acknowledged at once if the tab strip shows a changed buffer, and the same follows. If the engine does not answer within 5 s, the question is dropped with an error and Lem stays. When the user agrees to quit, the engine is told to go. If it has not gone after 5 s it is sent TERM, and after 2 s more KILL. If the engine ends before it is asked to, the front end reports that the editor ended and ends too.

While a buffer that Quit would ask about is not saved, a copy of it is kept in `Choices:Lem.Recovery`, as !NZap keeps one of a file. The engine says which buffers are not saved (`roslin/keep`), writes the copy (`roslin/keep-copy`) and takes one back (`roslin/recover`). The copies are offered at the next start.

### 3.13 !Lem: spelling

Lem checks spelling through enchant. ROSLIN's provider, `enchant_roslin.so`, starts `langpipe`, a small program with `roslin-lang` in it, and asks it over a socket pair. So Lem and !Lisp check in the user's chosen English, with the words that the user has taught any other program.

## 4. Requirements

- **M23-R01** Each editor shall run its text editor as a child process, and shall link none of the editor's code into the front end.
- **M23-R02** Each front end shall watch its engine's output with a poll word, and shall not wait for the engine inside a Wimp event.
- **M23-R03** !Nvim shall attach to Neovim with `ext_tabline`, `ext_cmdline`, `ext_popupmenu` and `ext_messages`, and shall show the tab line, the command line, the completion menu and the messages as the desktop's own parts.
- **M23-R04** !Nvim shall run `riscos.lua` in the engine before it attaches as the UI.
- **M23-R05** !Nvim shall show a new screen only when a redraw batch ends with `flush`.
- **M23-R06** !Nvim shall start its engine in a process group of its own, and on Linux shall have it killed if the front end dies.
- **M23-R07** !Nvim shall acknowledge Message_PreQuit from another task while any buffer has changes not written, and shall then ask about them.
- **M23-R08** When !Nvim ends, it shall wait up to 2 s for the engine, then send TERM and then KILL to the engine's process group.
- **M23-R09** !NZap's front end shall open one slotted ROSAPPS session for all its views, and shall show at most 16 views.
- **M23-R10** !NZap's front end shall send a key to the engine only when the view's keymap binds it, and shall pass any other key on with Wimp_ProcessKey.
- **M23-R11** !NZap's engine shall read the user's Keys, Settings and Menus from `<Choices$Write>.NZap` over its compiled defaults at its start.
- **M23-R12** When !NZap's engine ends, the front end shall close every view and box, show how the engine ended, and keep its icon on the icon bar.
- **M23-R13** !Lem shall start its engine as `Engine-<machine> --core lem.core` from its own directory, without `ROSLIN_START_TOKEN` in the child's environment.
- **M23-R14** !Lem shall end with status 1, after an error box, when its engine cannot be started.
- **M23-R15** !Lem shall not end the engine on Quit while it has not learnt which buffers are not saved, and shall drop the question after 5 s without an answer.
- **M23-R16** The engine of !Nvim shall be built only from the tarballs `apps/nvim/pins.txt` names, each checked against its SHA-256, with no network.
- **M23-R17** !Lem shall start with Emacs's keys, and !Lisp with RISC OS's, unless the user has chosen otherwise.
- **M23-R18** While Emacs's keys are in force, !Lem shall pass every key it is given to Lem, and `C-x C-c` and `C-x k` shall not lose a change unasked.
- **M23-R19** Where a window is split, !Lem shall draw a line between the views that covers no letter of either.
- **M23-R20** !Lem shall read again a file that another program has changed, when its buffer has no changes not saved, keeping the point with its text, and shall say so in the echo area.
- **M23-R21** When a file was changed both by another program and in its buffer, !Lem shall ask in the echo area, before an edit and before any save, whether to keep the buffer's text, take the file's, keep both (the buffer's in a file beside it) or cancel; Return, Escape and C-g shall cancel, and a cancelled save shall stop a quit or a shutdown.
- **M23-R22** While !NZap or !Lem has text that is not saved, it shall keep a copy of it in its Recovery directory in Choices, and shall offer the copies after its engine or the program itself has stopped without a proper end.
- **M23-R23** !NZap and !Lem shall check spelling with `roslin-lang`, in the user's chosen English and with the user's own words.

These refine HLD-R01, HLD-R04, HLD-R06 and HLD-R17.

## 5. Interfaces

### 5.1 Provided: programs

| Program | Command | Installed as |
|---|---|---|
| !Nvim's front end | `nvimapp [--trace FILE] [--state DIR] [FILE ...]`, `nvimapp --selftest` | `Apps/!Nvim/!RunImage` |
| !Nvim's engine | `Engine --embed ...` (Neovim's own command line) | `Apps/!Nvim/Engine`, with `Runtime/` and `NOTICES` |
| !NZap's front end | `nzap [FILE]` | `Apps/!NZap/!RunImage` |
| !NZap's engine | `Engine` (the link), `Engine --batch ...`, `Engine --run FILE COMMANDS` | `Apps/!NZap/Engine` |
| !Lem's front end | `lem [FILE ...]`, `lem -lang lisp [FILE]`, `lem --dump FILE`, `lem --selftest` | `Apps/!Lem/!RunImage` |
| !Lem's engine | `Engine-<cpu> --core lem.core`, and `*Lem` for the engine as a plain command | `Apps/!Lem/Engine-<cpu>`, with `lem.core`, `lib/`, `NOTICES`, `Licence.html` |

`--trace FILE` makes !Nvim write its message and command-line events to FILE. `--state DIR` sets `XDG_STATE_HOME`, so that the engine keeps its swap files and ShaDa there. `--dump FILE`, or the variable `Lem$Dump`, makes !Lem write what the window and the engine say to each other to FILE.

### 5.2 Used

| From | What |
|---|---|
| [Declaritive](../key/K13-declaritive.md) | Windows, menus, dialogues, save boxes and surfaces |
| [libriscos, the Wimp](../key/K03-libriscos-wimp.md) | `wimp_poll_word()`, `wimp_redraw()`, `wimp_font_find()`, `wimp_read_palette()`, `wimp_send_message()` |
| [libriscos, the OS layer](../key/K04-libriscos-os.md) | `ro_host_path()`, `os_read_var()`, `os_cli()` |
| [ROSAPPS](../key/K14-rosapps.md) | !NZap: `rosapps_open()` with `ROSAPPS_SLOTTED`, `rosapps_send()`, `rosapps_poll()`, `rosapps_ended_well()`, `rosapps_end_report()`, `rosapps_linux_path()` |
| [TaskWindow and Throwback](M05-taskwindow-throwback.md) | !NZap's task windows and throwback |
| [The shared build library](M09-dev-tools.md#324-the-shared-build-library) | !NZap's engine: what compiler a file has, how it is run and how its report is read |
| [Language runtimes](M08-languages.md) | !Lem's engine launcher and SBCL, and !Lisp's face |
| [Build and test](../key/K20-build-test.md) | The Makefile fragments, cargo, `tools/appicons.py`, `tools/debug-split.sh` |

## 6. Configuration and files

| File | Program | Lines |
|---|---|---|
| `<Choices$Write>.Nvim.Choices` | !Nvim | `font Corpus\|Homerton\|Trinity`, `size N` (8 to 24), `colours dark\|light\|desktop`. Without `Choices$Write`, `$HOME/.config/roslin/Nvim/Choices` |
| `<Choices$Write>.NZap` | !NZap | Zap's `Keys`, `Settings` and `Menus` files, in Zap's formats, with or without a `,fff` suffix |
| `<Choices$Write>.Lem.Choices` | !Lem | `font N` (6 to 36), `colours dark\|light`, `keys emacs\|roslin\|default` (!Lem's), `lispkeys emacs\|roslin\|default` (!Lisp's), `files on\|off`, `props on\|off`, `theme roslin\|lem` |
| `Choices/Lem/` in Home | !Lem | Lem's home: `init.lisp`, written at each start. The user's own settings are `.lemrc` in Home |
| `Choices/NZap.Recovery/`, `Choices/Lem.Recovery/` in Home | !NZap, !Lem | The copies of work that is not saved, which only their owner can read |
| `Choices/Lisp/` in Home | !Lem with `-lang lisp` | Lem's home: `init.lisp`, written at each start, and the user's own `user.lisp` |

| Variable | Program | Meaning |
|---|---|---|
| `Nvim$Dir`, `NZap$Dir`, `Lem$Dir` | each | The application's directory |
| `NZAP_ENGINE` | !NZap | Another engine, for tests |
| `NZAP_DUMP` | !NZap | A Linux file to which each line to and from the engine is added |
| `Lem$Dump` | !Lem | As `--dump` |
| `ROSLIN_HOME` | !Lem with `-lang lisp` | The user's Home, else `HOME` |

The build:

- `apps/nvim/nvim.mk` builds the front end for the host and the two Linux targets, and builds the engine with `tools/build-nvim.sh`, which uses Neovim's own zig build with PUC Lua 5.1 in place of LuaJIT and without unibilium. Every input is a tarball in `caches/nvim`, checked against `pins.txt`.
- `apps/nzap/engine/engine.mk` builds the engine with `cargo build --offline --locked`. `apps/nzap/nzap.mk` builds the front end, the application directory and the suite's fake engine.
- `apps/lem/lem.mk` builds the front end and `lem-which`, and stages `!Lem` from the SBCL runtime and the `lem.core` image that the repository's layered build makes (`build/sbcl.sh` and `build/lem.sh`, in layer 3 of [the layered build](../key/K22-layered-build.md)). The images are pinned inputs, and the build stops when one is missing or was not made from the tree's own sources.
- !Nvim, !NZap and !Lem are among the programs linked against the shared `libroslin.so` ([shared libraries](M16-shared-libraries.md)).

## 7. Errors and limits

| Condition | Result |
|---|---|
| !Nvim's engine cannot be started | An error box, "Nvim cannot start its engine", and status 1 |
| `riscos.lua` fails | The error is written to standard error, and the front end attaches anyway |
| !NZap's engine cannot be started | A note box naming the engine; the icon stays |
| !NZap's engine ends | A note box saying how it ended; the views close; the icon stays |
| !Lem's engine is missing | An error box and status 1 |
| !Lem's engine ends before it is asked to | An error box saying that the editor ended, and the front end ends |

| Item | Limit |
|---|---|
| !NZap's views | 16, the slots of a slotted session |
| !NZap's menu wait | 0.4 s for `menuready` |
| !Nvim's engine stop | 2 s, then TERM, then KILL |
| !Lem's quit question | 5 s for the engine's answer |
| !Lem's engine stop | 5 s, then TERM, then 2 s, then KILL |

Each editor and its engine run as the desktop user with no special privileges. !Nvim's engine can run commands (`:!` and `:terminal`), as Neovim does anywhere, and they end with its process group.

## 8. Verification

| Suite | Program | Limits (host, box) | What it checks |
|---|---|---|---|
| `nzaptest` | `nzaptest` | 180 s, 300 s | !NZap's front end against a fake engine (`tests/nzap/fakeengine.c`): key numbers, the icon with no window, a second copy's hand-over, a view's picture from its slot, clicks and keys, an unbound key passed on, menus with ticks, New view, the minibuffer, a save box, a question, the clipboard, help, DataOpen, a modified view closed, the engine's end and a new engine, PreQuit |
| `nzapreal` | `nzapreal` | 180 s, 300 s | !NZap as shipped, front end and engine together, used by keys, menus and drags |
| `nzapreal-sdk`, `nzapreal-langs` | `nzapreal` | 180 s; 900 s and 1500 s | !NZap's check, compile, link and run: a project and three languages of the SDK's; thirteen languages with an application of their own. Each has a program run and an error gone to |
| `rosapps-nvim` | `rosappstest` | box only, 300 s | !Nvim: the grid drawn, keys edit the buffer, `:w` writes the file byte for byte, a resize, the clipboard both ways, a dropped file, the toolbar, menus, tab strip, command line, completion menu, scroll bar, messages, Find and Replace, the save box, and Quit leaving no engine |
| `rosapps-lem` | `rosappstest` | box only, 900 s | !Lem: a file opened in a tab, edits, the status bar, F3 saving, undo and redo, a dropped file in a second tab, tab keys, the quit question, and no process left; with no Choices, Emacs's keys pressed on the keyboard, and the lines between views |
| `lisp-lem` | `rosappstest` | box only, 900 s | !Lem's front end as !Lisp ([language runtimes](M08-languages.md)) |
| `lem-spell` | `rosappstest` | box only, 300 s | Lem's spelling: enchant's provider in !Lem and !Lisp, with an `en_GB` dictionary, the words found wrong, and a word learnt |
| `recover-nzap`, `recover-lem`, `recover-lisp` | `recovertest` | 200 s, 600 s | Each editor stopped by its process number with work that is not saved, and started again: the copies offered, opened, left for later and deleted |

`nvimapp --selftest` and `lem --selftest` test the coders, the grid and the key names on the host. `tests/lem-keys.sh` drives !Lem's extension in the Mac's own SBCL: every key of Lem's list, and the splits. `make nzap-engine-test` runs the engine's own cargo tests.

## 9. Known limitations

- !NZap does not yet keep every requirement of its own specification. Its section 8 lists them, among them External Edit and the VFP and SIMD instructions in Code mode, and the commands of Zap's that are left out.
- !NZap's engine's cargo tests are run by a make goal, not by a row of `tests/suites.tab`.
- !NZap has at most 16 views.
- !Nvim claims no file type.
- !Lem's image can be saved only on its own processor, so the layered build makes it for the builder's processor and needs the other processor's image to be made on a machine of that kind.
- The editors draw with their own cell fonts and colours. Each keeps its Choices in its own format.

## 10. Related documents

- [The high-level design](../01-high-level-design.md)
- [The glossary](../glossary.md)
- [Declaritive](../key/K13-declaritive.md)
- [ROSAPPS](../key/K14-rosapps.md)
- [Build and test](../key/K20-build-test.md)
- [TaskWindow and Throwback](M05-taskwindow-throwback.md)
- [Language runtimes](M08-languages.md)
- [Development tools](M09-dev-tools.md), for !Code
- [RISC OS's applications](M10-riscos-apps.md), for Edit and StrongED
- [Shared libraries](M16-shared-libraries.md)
- `apps/nzap/spec.md` and `apps/nzap/commands.md`, !NZap's own requirements and command reference
