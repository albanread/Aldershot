# !NZap, Zap's editor on ROSAPPS: specification

!NZap is the RISC OS text editor Zap made again for ROSLIN. Its editing
behaves exactly as Zap 1.48's does on RISC OS 5.30: every command and
function does the same to the text, to what a view shows of it, to the
cursor, the selection and the marks, and to the files it loads and saves,
so that a Zap user's habits, key files and learnt macros carry over. Its
windows, menus and dialogues are ROSLIN's own and need not copy Zap's;
where this document describes Zap's look, that is the default to start
from, not a rule (section 3.3). It is built the way ROSLIN builds an application with an engine,
**two processes and one protocol**, as !Nvim is:

```
!NZap.!RunImage     the front end: a Wimp task with one Declaritive window
                    per view, each a surface bound to a slot of the
                    engine's page (K14 5.1), and every desktop protocol
!NZap.Engine        the editor: a static Rust program that holds every
                    buffer, runs every command and draws each view's cells
```

Nothing of Zap is linked into either. Zap is ARM assembler (66,000 lines in
its core) written around RISC OS's module, dynamic area and direct-screen
mechanisms; !NZap keeps what a user sees and does, and none of those
mechanisms. This document states what each part shall do, in EARS (section
3.1), one behaviour to a requirement.

It sits under [K14, ROSAPPS](../../../ROSLINSPEC/key/K14-rosapps.md), whose
engine link it uses and whose requirements (K14-Rnn) it refines, and beside
[M09, development tools](../../../ROSLINSPEC/minor/M09-dev-tools.md) and
[M10, RISC OS's applications](../../../ROSLINSPEC/minor/M10-riscos-apps.md),
which describe !Code, StrongED and !Edit. Where a requirement reproduces a
Zap behaviour, its trace names the place in Zap's manual or source that
defines it ("cmd 5.4" for section 5.4 of commands.md, which
names Zap's own files for each part; `Undo.s` for a file of Zap's source), so that the behaviour can be checked against Zap itself on the RPC
reference machine (section 7). commands.md is the command,
key and menu reference that this document's requirements point into.

Every requirement here says what we want; section 8
lists those the code does not keep.

## 1. Scope

| part | source |
|---|---|
| the front end: views, menus, dialogues, the minibuffer window, the desktop protocols | `apps/nzap/nzap.cpp` |
| the engine: buffers, views, cursors, undo, commands, keymaps, modes, search, the command language, the cell renderer | `apps/nzap/engine/` (a Cargo crate) |
| the configuration it reads: Keys, Menus, Types, Settings, FileIds, HelpData, the mode colour sets | `apps/nzap/config/`, staged into `!NZap.Config` |
| the fonts: ROSLIN's cell font, its sizes, and the anti-aliased font | `apps/nzap/engine/src/font.rs`, `options.rs` |
| the application directory, its `!Boot` and `!Run`, its icons | `apps/nzap/!Boot,feb`, `apps/nzap/!Run,feb`, `res/AppIcons` |
| the build rule | `apps/nzap/nzap.mk` |
| the tests | `tests/nzaptest.cpp`, `tests/nzap/` |

Out of scope, each covered elsewhere or to have a specification of its own:

- the engine link itself, its page buffer and its slots
  ([K14](../../../ROSLINSPEC/key/K14-rosapps.md) 5.1, 5.2, 8.2);
- Declaritive's windows and surfaces
  ([K13](../../../ROSLINSPEC/key/K13-declaritive.md));
- the task window's pseudo-terminal and the throwback broadcast, which are
  libriscos's ([M05](../../../ROSLINSPEC/minor/M05-taskwindow-throwback.md));
- the global clipboard and the Wimp's data transfer protocols, which are
  wimpd's and libriscos's ([K02](../../../ROSLINSPEC/key/K02-wimp-protocol.md));
- text drawing in UTF-8 on the desktop (the F19 work in `gfx/rofont`);
- running Zap itself under runarm32, which needs nothing here
  ([M14](../../../ROSLINSPEC/minor/M14-runarm32.md));
- Zap's binary-only extensions (ZapEmail, ZapHTML, ZapMan, ZapDS, ZapJRF,
  ZapInform): section 9.

## 2. Terms

| term | meaning |
|---|---|
| Zap | the RISC OS editor, version 1.48 as Tank's 32-bit build has it (the reference), and its documentation |
| buffer | one file's text held by the engine, with its name, file type, flags, undo log and marks (Zap's file block) |
| view | one window onto one buffer; a buffer may have several (Zap's window block) |
| cell | one character position in a view: a character, a foreground and a background colour and a style |
| row | one line of cells across a view; a physical line |
| physical line | a row as shown, after wrapping |
| logical line | a line as the mode counts it: up to a line end in Text mode, a BASIC program line in BASIC mode |
| offset | a byte position from the start of a buffer; every position in the command language is an offset |
| mode | the code that decides how a buffer is shown and edited: Text, Byte, Code, BASIC, C and so on |
| base mode | the mode whose behaviour a mode takes for anything it does not define itself: Text |
| clone | a mode with its own name and options that shares another mode's code |
| mode word | one mode's options, kept per view, so that leaving a mode and coming back restores them |
| command | a named action, such as `SEARCHFORWARD` or `CHAR`, with a parameter of a declared kind |
| command string | commands joined by `:`, with their parameters, as Keys, Menus and the minibuffer give them |
| function | a command that returns a value, written `@NAME` in an expression |
| c-var | a per-mode configuration value, as a mode's TMF file gives it |
| key number | Zap's number for a key and its modifiers, 0 to &1FF, which tells apart combinations the Wimp merges |
| keymap | a table from key numbers to command strings; a view has a base keymap and a current one |
| caret | the editing cursor, in the view that has the input focus |
| point | where input goes in a view that does not have the caret, drawn as a hollow square |
| split cursor | Zap's copy cursor: with Copy editing, a second cursor moves while input stays, and Copy copies across |
| selection | the one selected region in the whole program, in at most one view |
| mark | a saved offset in a buffer, on that buffer's mark list |
| minibuffer | the one-line input window that opens below a view |
| learn | recording commands as they are run, to play back or bind to a key |
| universal argument | a repeat count given before a command |
| throwback | the DDEUtils protocol by which tools send errors to an editor, and the buffer that lists them |
| ZapFonts | Zap's bitmap fonts, 1 bit a pixel, in its own file format |
| the RPC machine | the RISC OS 5.30 reference machine (an RPCEmu slot, `RPCSLOT`), where Zap runs for comparison |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the engine, the front end, or !NZap for behaviour that
needs both. An optional feature is an option a user sets, or a mode.

### 3.2 Numbers and traces

A requirement is numbered `NZ-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K14 or HLD requirement it refines, or the place in Zap
that defines the behaviour it reproduces. `cmd n.n` is section n.n of
commands.md; a name ending `.s` is a file of Zap's core
source; `E-File`, `E-Entry` and the like are Zap's technical notes.

### 3.3 Behaviour and look

The requirements of sections 5.2, 5.5 to 5.13 and 5.15 (buffers, cursors,
editing, undo, commands, keys, the minibuffer's behaviour, search, modes,
throwback, configuration, learning) are about behaviour, and !NZap shall
keep them exactly: the oracle (section 7) runs each one in Zap itself and
compares the result byte for byte. The requirements of sections 5.3, 5.4
and 5.14 that name a window's tools, a title's layout, colours, fonts,
menus or dialogue boxes describe Zap's look as the default; !NZap may draw
these in ROSLIN's own way, as long as every command they lead to is there
and behaves as Zap's. What a view shows (which characters are in which
cells, the line numbers, the tab and control-character display, where the
cursor and selection are) is behaviour, and is compared with Zap's.

### 3.4 Zap's names

Command names, option letters, key names (`cS` for Ctrl-S, `sF1` for
Shift-F1, `csX` for Ctrl-Shift-X), menu texts and the formats of Zap's
configuration files are Zap's, unchanged, so that a reader can look them
up in Zap's manual and a user's files keep working.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R01 | each application is a process of its own: the engine is not linked into the front end |
| HLD-R02 | memory written by two processes only as the shared state lists: the slotted page buffer |
| HLD-R04 | a fault in one program ends that program alone: an engine that ends ends !NZap's documents, nothing else |
| HLD-R17 | the engine owns its documents and draws its pages; the front end owns every window, menu and box |
| K14-R01 to K14-R08 | the engine link's rules: a separate process, the page the only shared memory, `shown` after painting, no blocking reads, the write timeout, descriptors 0 to 4 |
| D-NZ1 | one engine serves every view, in a slotted session, because Zap's selection, cut buffer, marks, keymaps and learnt commands are one per program, not one per document; so !NZap has a front end of its own, as the Smalltalk front end does, and not the shared ROSAPPS shell, which runs one engine per document |
| D-NZ2 | the engine is Rust, as ROSAPPS engines and !Code's engine are |
| D-NZ3 | Zap's configuration formats are kept, so a `!ZapUser` from RISC OS can be read |

## 5. Requirements

### 5.1 Start and end

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R01 | U | The front end shall start one engine, in a slotted session, at its own start, and shall send it every view, file and key. | D-NZ1, K14-R01 |
| NZ-R02 | E | When the front end starts with no file, it shall put its icon on the icon bar and open no window. | cmd 1.9 |
| NZ-R03 | E | When the front end starts with a file, as a double-click or `*Run` asks, it shall load that file into a new buffer and open a view of it. | cmd 1.9 |
| NZ-R04 | X | If a second !NZap is started while one runs, then the second shall hand its file to the first by Message_DataOpen and exit. | Zap `!Run` (`Zap$Running`) |
| NZ-R05 | E | When the engine ends or crashes, the front end shall report how it ended with the last lines of its standard error, close every view, and stay on the icon bar ready to start a new engine. | K14-R05, HLD-R04 |
| NZ-R06 | E | When Message_PreQuit arrives while any buffer is modified, the front end shall object to the quit and ask, as Zap does, whether to discard the modified buffers. | K14-R19, cmd 1.9 |
| NZ-R07 | E | When the user chooses Quit from the icon bar menu, !NZap shall ask about each modified buffer as NZ-R06 does, then end the engine and itself. | cmd 1.9 |
| NZ-R08 | U | The engine shall read its configuration (section 5.13) once at its start, and again only when a command asks it to (`RELOADKEYS`). | cmd 5.1 |

### 5.2 Buffers and files

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R10 | U | The engine shall hold each buffer's text as bytes and give every position as a byte offset from its start. | Zap E-File |
| NZ-R11 | U | Any number of buffers shall be open at once, limited only by memory. | cmd 1.9 |
| NZ-R12 | E | When a file is loaded, the engine shall keep its name, its RISC OS file type and its date, and choose its mode by section 5.13's Types rules. | cmd 5.1, Types |
| NZ-R13 | E | When a file whose lines end in CR LF is loaded, the engine shall show it with LF line ends, set its DOS flag, and save it with CR LF again; and likewise LF CR for the Spool flag. | Zap E-Flags |
| NZ-R14 | U | Saving shall write the buffer to the file named, give it the buffer's file type in its Linux name, and clear the buffer's modified flag. | K14-R17, cmd 5.11 |
| NZ-R180 | E | When a file to be saved has another date than the buffer knows and holds other bytes than were loaded or last saved, the engine shall ask before it writes over it. A date that moved alone is not asked about: a shared disc (9p, SMB) gives a file its server's date a moment after it is written. | cmd 5.11 |
| NZ-R181 | X | If a file of BASIC's type is no program and cannot be made one (a line of more than 251 bytes tokenised, a line number over 65279, bytes that are not text), then the engine shall show it in Text or Byte mode, say why, and save its bytes as they are. | Zap ZapBASIC |
| NZ-R182 | U | A save shall replace the file only when all of the new one is on the disc, keeping its permissions, its owner, its RISC OS attributes and a symbolic link to it; where it cannot be replaced (another name for it, another owner, a directory that takes no new file) it is written in place, and put back if that fails. | cmd 5.11 |
| NZ-R183 | U | A BASIC program shall be saved as a program whatever mode its view is in, and a change that would make a line longer than 251 bytes or a line number over 65279 shall be refused with nothing changed. | Zap ZapBASIC |
| NZ-R15 | X | If a save cannot be written, then the engine shall leave the buffer modified and the front end shall show the reason in an error box. | cmd 5.11 |
| NZ-R184 | U | While a buffer is modified a copy of it shall be kept in `Choices:NZap.Recovery`, written after five seconds without a change and at least each minute, and removed when the buffer is saved or discarded. If the engine or the program stops, the copies shall be offered: at once if the front end is still there, else at the next start. | docs/UNSAVED.md |
| NZ-R16 | U | A buffer shall be modified when its length or checksum differs from what it was at its last load or save, so that undoing every change makes it unmodified again. | Zap E-File (`f_chksum`) |
| NZ-R17 | S | While a buffer is read-only, the engine shall refuse every command that would change it and say so in the minibuffer. | Zap E-Flags |
| NZ-R18 | E | When a file already in a buffer is loaded again, the engine shall open a new view of that buffer rather than a second buffer, unless the user holds Shift. | cmd 1.9 |
| NZ-R19 | U | A file of any size up to 1 GB shall load, and an edit at any place shall take time that does not grow with the file's size. | Zap E-File (the split buffer) |

### 5.3 Views and windows

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R20 | U | Each view shall be a Declaritive window whose work area is one surface bound to one slot of the engine's page. | K14 5.1, K13 |
| NZ-R21 | U | At most 16 views shall be open at once, the number of slots; a 17th shall be refused with a message in the minibuffer. | K14 (`ROSAPPS_SLOTS`), section 9 |
| NZ-R22 | U | A view's title shall be as Zap's: the file name, then ` *` when modified (` ?` when the checksum cannot tell), then in brackets the mode's name and its option letters, then ` n/m` when the buffer has m views. | cmd 6.1 |
| NZ-R23 | U | A view shall have Zap's tools: back, close, title, toggle size, the vertical and horizontal scroll bars and the size box, and no tool bar or status bar of its own. | the RPC machine's shots |
| NZ-R24 | U | A view's options (its mode, its mode words, line numbers, tabs, wrap, font, colours) shall be its own, and a new view shall start with its buffer's mode's defaults. | Zap E-Windows |
| NZ-R25 | E | When the user chooses New view, the engine shall open another view of the same buffer at the same place. | cmd 1.9 |
| NZ-R26 | E | When a view is resized and window wrap or auto width is on, the engine shall re-flow its rows to the new width. | cmd 5.10 |
| NZ-R27 | E | When the last view of a modified buffer is closed, !NZap shall ask whether to save, discard or cancel. | cmd 1.9 |
| NZ-R28 | U | The cursor shall be kept the configured number of columns and lines away from a view's edges when it moves (four columns and two lines by default), scrolling the view as needed. | Zap Settings &308-&30B |

### 5.4 The cell grid and its look

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R30 | U | The engine shall draw each view as a grid of equal cells, every character the same width, with no proportional text anywhere. | cmd 5.12, ZapRedraw |
| NZ-R31 | U | A cell's height shall be its font's glyph height plus the configured line spacing in eighths of a character. | Zap E-Windows (`w_linesp`) |
| NZ-R32 | U | The engine shall draw with a palette of logical colours per mode: 0 the background, 1 the background behind text, 2 the text, 3 and 4 the selection's background and text, 5 and 6 the cursor's background and text, 7 line numbers, 8 control characters, and 9 onwards the mode's own (keywords, strings, comments and the like). | cmd 5.12, ZapRedraw palettes |
| NZ-R33 | U | Zap's default colours shall be the default: a black background, white text, yellow line numbers and addresses, cyan for a binary mode's character column, and each syntax mode's own colours as Zap ships them. | the RPC machine's shots, Zap's `!ZapUser` defaults |
| NZ-R34 | U | A selection shall be drawn by giving its cells the selection colours, not by an overlay. | ZapRedraw |
| NZ-R35 | U | The caret shall be a block in the cursor colours over its cell; the point in any other view a hollow square; the split cursors and the point each the shape configured among block, square, underscore, bar and none. | Zap E-Cursors, Settings |
| NZ-R36 | O | Where the caret flashes, it shall flash with the configured on and off times. | Zap Settings &316, &317 |
| NZ-R37 | U | Control characters shall be drawn as the font's control glyphs in colour 8, in the configured style (Dec, Hex or Dom), and a tab as configured: as spaces, as an arrow and spaces, or as an arrow and dashes to the next stop. | cmd 5.9 |
| NZ-R38 | O | Where line numbers are on, the engine shall draw a margin of the configured width at the left of each row with the row's number, physical or logical, decimal or hexadecimal, with or without a colon, in colour 7. | cmd 5.9 |
| NZ-R39 | U | The engine shall draw with ROSLIN's cell fonts by default, at Zap's default cell of 8 by 16 pixels at 100%. | Zap ZapFonts, D-NZ3 |
| NZ-R40 | O | Where the user names a ZapFonts bitmap font, the engine shall read that file and draw with it, in any size Zap's font files hold. | ZapFonts `!ReadMe` |
| NZ-R41 | O | Where the user names an outline font, the engine shall draw it anti-aliased in the same cell grid, each glyph centred in its cell. | ZapRedraw (fast font) |
| NZ-R42 | U | Bold, italic, underline and strike-through shall be drawn as a mode asks, per cell. | ZapRedraw sub-styles |
| NZ-R43 | E | When an edit changes text, the engine shall redraw only the rows whose cells changed, and move the rest of the view's rows with one copy, and send `damage` for those boxes alone. | Zap `Update.s`, K14-R04 |
| NZ-R44 | U | The engine shall draw a view's page at the desktop's scale, so that a cell is the same size on the screen as on RISC OS at 100%. | K14 5.2 (`PPMM100`) |

### 5.5 Cursors, selection, marks and the clipboard

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R50 | U | There shall be one caret, one input position and one selection in the whole of !NZap; each view shall keep its own point. | Zap E-Cursors |
| NZ-R51 | E | When a view gains the input focus, the engine shall put the caret at that view's point. | Zap E-Cursors |
| NZ-R52 | U | SELECT shall place the caret, a drag with SELECT shall select, ADJUST shall extend the selection, a double click shall select a word and a triple click a line, as in Zap. | cmd 1.3 |
| NZ-R53 | O | Where Copy editing is on, the cursor keys with Shift (or the configured keys) shall split the cursor, move the copy cursor while input stays, and Copy shall copy the character under the copy cursor to the input position. | cmd 5.7 |
| NZ-R54 | U | The keyboard selection commands (`SELREGION`, `SELECTLINE`, `SELECTALL` and the rest in commands.md) shall act as Zap's. | cmd 5.6 |
| NZ-R55 | O | Where block edit is on, a selection shall be a rectangle of columns, and cut, copy, paste and typing shall act on the rectangle. | Zap E-Windows (`w_info`) |
| NZ-R56 | O | Where "selections vanish" is on, any edit outside the selection shall clear it. | cmd 5.6 |
| NZ-R57 | U | Each buffer shall keep a list of marks, and the mark commands shall push, pop, swap and jump to them as Zap's do. | cmd 1.8 |
| NZ-R58 | U | Cut and copy shall put the text on the desktop's clipboard (Message_ClaimEntity), and on the engine's own cut buffer; `LOCALPASTE` shall paste from the cut buffer alone. | cmd 5.6 |
| NZ-R59 | U | Successive kills shall be kept as yank regions, as Zap's Emacs-style commands expect. | Zap E-Zapcalls (`Zap_AddYankRegion`) |

### 5.6 Editing and undo

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R60 | U | Every change to a buffer shall go through one primitive that records undo, moves every cursor, point, mark and link after the change, and tells each view of the buffer what to redraw. | Zap `Zap_DoCommand` |
| NZ-R61 | U | A mode shall see every change before it is made and may alter it, as Text mode does for word wrap and BASIC mode for line numbers. | Zap `e_command` |
| NZ-R62 | U | Typing shall insert, or overwrite where overwrite is on; Delete, Backspace, Tab and Return shall act as the buffer's mode says. | cmd 1.3 |
| NZ-R63 | U | Undo shall be Zap's undo tree: `FASTUNDO` (F8, Home) shall undo by the shortest route back through the tree, `FULLUNDO` (sF5) shall step back along the whole tree, restoring undone branches, `REDO` (F9) shall redo, a run of typing shall be undone a character at a time, and a group of changes made by one command string, or between `STARTOP` and `STOPOP`, shall undo as one. | Zap `Undo.s`, cmd 1.2 |
| NZ-R64 | E | When the user types after undoing, the engine shall keep the undone changes as a branch of the tree, so that `FULLUNDO` can still reach them and `FASTUNDO` can step over them. | Zap `Undo.s` |
| NZ-R65 | O | Where undo is off for a buffer (`TOGGLEUNDO`), the engine shall keep no undo log for it and free the space the log took. | Zap E-Flags |
| NZ-R66 | O | Where auto-indent is on, Return shall indent the new line as the line above it. | cmd 5.10 |
| NZ-R67 | O | Where word wrap is on, typing past the wrap width shall move the word to a new line; where soft wrap is on, long lines shall be shown wrapped without changing the text; where window wrap is on, the wrap width shall be the view's width. | cmd 5.10 |
| NZ-R68 | U | The tab modes shall be Zap's three: Unix (to the next multiple of the tab width), !Edit (to below the next word of the line above), and column (to the next stop of the tab string). | cmd 5.9 |
| NZ-R69 | O | Where strip spaces is on, saving shall remove the spaces at the ends of lines. | cmd 5.10 |

### 5.7 Commands and the command language

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R70 | U | Every user action shall be a named command, and every core and extension command that Zap 1.48 has, as commands.md lists them, shall exist in !NZap with the same name, the same kind of parameter and the same effect. | cmd 1.0, `Commands.s` |
| NZ-R71 | U | A command's parameter shall be of one of Zap's kinds: none, a byte list, a word list, a string, or data; and the engine shall accept a parameter written as Zap writes it (decimal, `&` hexadecimal, `'c'`, a string in double quotes with doubled quotes, or a bracketed string). | cmd 1.0 |
| NZ-R72 | U | A command string shall run its commands in order, left to right, as one change for undo and one update of the views. | cmd 1.0, `Zap_StartOp` |
| NZ-R73 | U | Expressions `$(...)` and `#(...)`, functions `@NAME`, variables (`SET`, `UNSET` with wildcards, `LOCAL`, `@$name`, `@#name`) and `IF`, `ELSE`, `CASE`, `WHILE` and `REPEAT` shall work as in Zap's command language. | cmd 1.12 |
| NZ-R74 | E | When a typed command has a string parameter and none is given, the engine shall open the minibuffer with the command's prompt and run the command with what the user types. | Zap E-Command (flags) |
| NZ-R75 | U | A universal argument (`UNIVERSALARG`, `cU`) shall repeat the next command, or multiply its count, as that command's flags say. | cmd 1.12 |
| NZ-R76 | E | When the user types quickly, the engine shall pass the characters typed to one `CHAR` call, as Zap buffers them. | Zap `Execute.s` |
| NZ-R77 | X | If a command string names a command that does not exist, then the engine shall run none of it and say which name in the minibuffer. | cmd 1.0 |
| NZ-R78 | U | A command that a menu shows shall give that menu its tick, its shading and, where it has one, its text, from its own state, as Zap's flags provide. | Zap E-Command |

### 5.8 Keys and keymaps

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R80 | U | The front end shall turn each key press into Zap's key number, 0 to &1FF, telling apart Ctrl and Ctrl-Shift letters, Ctrl-digits, the keypad, the logo keys and Menu, and send the engine that number. | Zap E-Keycodes |
| NZ-R81 | U | The default keymap shall be Zap's, as commands.md lists it, and the Emacs keymaps that Zap ships shall be available. | Zap `Config.Keys` |
| NZ-R82 | U | Each view shall have a base and a current keymap; a prefix command (`KEYMAPN`) shall change the current keymap until the next key, as Emacs's Ctrl-X does. | cmd 2.1 |
| NZ-R83 | E | When a key has no binding in the current keymap, the front end shall pass it on with Wimp_ProcessKey, so the desktop's hot keys still work. | Zap E-Keycodes |
| NZ-R84 | U | A mode's Keys file shall add or replace bindings for views in that mode. | cmd 5.1 |
| NZ-R85 | E | When `HELPKEY` is run, the engine shall show in the minibuffer which command the next key runs, and not run it. | cmd 1.19 |

### 5.9 The minibuffer

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R90 | U | The minibuffer shall be a one-line window opened directly below its view, as wide as the view where auto width is on, with Zap's prompt and the text typed. | Zap `MiniBuff.s`, the RPC machine's shots |
| NZ-R91 | U | `COMMAND` (`cEscape` by default) shall open the minibuffer for a command string, and Return shall run it. | cmd 1.0 |
| NZ-R92 | U | The incremental searches (`cS`, `cR`) shall search again after each key, show the found text selected, and say `(fail)` with a beep when it is not found. | cmd 1.7 |
| NZ-R93 | U | Tab in the minibuffer shall complete a file name where the command takes one. | Zap E-Command |
| NZ-R94 | U | The minibuffer shall keep a history of what was typed, per kind of prompt, and the cursor keys shall step through it. | Zap LineEditor |
| NZ-R95 | E | When a command gives a warning, the engine shall show it in the minibuffer for a short time and then close it, without an error box. | Zap `Zap_Warning` |

### 5.10 Search and replace

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R100 | U | Search shall accept Zap's search syntax: its backslash commands, wildcards, character classes, case rules and the user's search macros, as commands.md describes it. | cmd 5.4 |
| NZ-R101 | U | The Search window shall offer what Zap's does: the text, the replacement, the direction, case sensitivity, raw or macro search, search to a buffer, and replace one or all. | cmd 6.3, Boxes |
| NZ-R102 | E | When the user searches to a buffer, the engine shall make a throwback buffer listing each match, which section 5.12 makes live. | cmd 1.7 |
| NZ-R103 | U | Replace all shall be one change for undo. | cmd 6.3 |
| NZ-R104 | U | The Goto box shall go to a line, physical or logical, or an offset, or an address in a binary mode. | Zap Boxes |

### 5.11 Modes

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R110 | U | A mode shall be a Rust implementation of Zap's mode entry points (line and offset mapping, cursor movement, typed characters, Return, Tab, Delete, the change hook, the row drawing, the line-number drawing, the interrogations, the start and end of the mode, and the language actions), and any entry it leaves out shall be the base mode's. | Zap E-Entry |
| NZ-R111 | U | !NZap shall have Zap's built-in modes: Text, Byte, HalfWord, Word, DoubleWord (with hex entry and big-endian display), ASCII, Code and Throwback. | cmd 4 |
| NZ-R112 | U | The binary modes shall show the offset, the bytes or words in hexadecimal in groups, and the characters, as Zap's Byte mode does, and typing shall overwrite in hexadecimal. | cmd 4.1, the RPC machine's shots |
| NZ-R113 | U | Code mode shall disassemble 32-bit ARM as Zap's does, and AArch64 as well, the CPU chosen from the file or the user. | cmd 4.1 |
| NZ-R114 | U | BASIC mode shall load a tokenised BBC BASIC file as text with its line numbers, save it tokenised, renumber, and keep GOTO and GOSUB line numbers right as Zap's BASIC mode does, using the tokeniser of ROSLIN's BBC BASIC. | Zap ZapBASIC, K15 |
| NZ-R115 | U | The syntax modes Zap ships (C, C++, Java, Pascal, Assembler, Asm, Ada, Perl, Python, Scheme, SQL, PostScript, TeX, Obey, MakeFile, Desc, CSV, Diff, HTML and the rest in commands.md) shall each colour its language with the colours and the rules of Zap's mode of that name, and the C family shall match brackets and indent as ZapMJE does. | Zap's mode modules |
| NZ-R116 | U | The syntax modes shall share one table-driven colouring engine, each mode a table of its rules. | architecture notes 5.2 |
| NZ-R117 | U | Taskwindow mode shall run a command in a pseudo-terminal through libriscos's task window, show its output in the buffer with Zap's VDU handling, and send what is typed to it. | Zap ZapTW, M05 |
| NZ-R118 | U | A mode shall be chosen by the Types rules (section 5.13), and the user shall be able to change a view's mode, load a mode, or make a clone of one from the Mode menu. | cmd 1.11 |
| NZ-R119 | E | When a view leaves a mode and later returns to it, the mode's options for that view shall be as they were. | Zap E-Windows (mode words) |

### 5.12 Throwback, tasks and other programs

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R120 | E | When DDEUtils throwback messages arrive, the engine shall make or extend a throwback buffer for them, one entry per error with its file, line and text. | M05, cmd 1.16 |
| NZ-R121 | E | When the user double-clicks an entry of a throwback buffer, or presses Return on it, the engine shall open the file at that line, still the right line after the file has been edited. | cmd 1.16 (links) |
| NZ-R122 | U | `LISTFNS` shall list the buffer's functions, as its mode finds them, in a throwback buffer. | Zap `e_listfns` |
| NZ-R123 | U | The language actions (Save and run, Compile, Run) shall run the mode's command for the buffer in a task window, with throwback, as Zap's modes and ROSLIN's SDK do. | Zap `e_compile`, M09 3.12 |
| NZ-R124 | E | When another program asks !NZap to edit its data by the External Edit protocol, the engine shall open it in a buffer and send it back each time it is saved. | Zap External Edit |
| NZ-R125 | U | A file dragged to a view shall be inserted at the pointer; a file dragged to the icon bar icon shall be loaded; a selection or a whole buffer dragged out by a save box shall be saved where it is dropped, by file or by RAM transfer. | cmd 1.9, K14 5.6 |
| NZ-R126 | E | When Message_HelpRequest arrives, the front end shall answer with the help text Zap gives for that menu entry, dialogue or command. | Zap HelpData |
| NZ-R127 | E | When the desktop is saved, the front end shall write its boot line, as Zap's Message_SaveDesktop does. | cmd 1.20 |

### 5.13 Configuration

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R130 | U | !NZap shall read Zap's configuration files in Zap's formats: Keys, Menus, Types (high, the modes', low), FileIds, Settings, HelpData, Messages, and each mode's Keys, Menus and TMF. | D-NZ3, cmd 5.1 |
| NZ-R131 | U | The defaults shall be the files !NZap ships in `!NZap.Config`, made from Zap's defaults, and the user's own shall be in `Choices:NZap`, the same files in the same formats. | cmd 5.1 |
| NZ-R132 | O | Where the user copies a `!ZapUser` from RISC OS into `Choices:NZap`, !NZap shall use its Keys, Menus, Types and Settings. | D-NZ3 |
| NZ-R133 | U | The engine shall merge the files of every mode with the user's and the defaults itself at its start, in the order Zap's CreateConf does, and keep no generated files. | Zap `RunScript`, CreateConf |
| NZ-R134 | U | A Types rule shall choose a mode by file type, or by file type and a search expression on the whole path, and its `+` shall say whether a double-click without Shift loads the file. | Zap Types |
| NZ-R135 | E | When the user changes an option from a menu, the engine shall apply it to the view at once; `SAVEOPTIONS` shall write the options as the defaults, in `Choices:NZap`, where Zap writes its binary `!Config`. | cmd 5.3 |
| NZ-R136 | X | If a configuration file has a line the engine does not understand, then the engine shall skip that line, go on, and say in the minibuffer of the first view which file and line it skipped. | cmd 5.1 |

### 5.14 Menus and dialogues

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R140 | U | The icon bar menu shall be Zap's: Info, Help, Options, Files, Create and Quit, with their submenus. | the RPC machine's shots, Zap `Menus` |
| NZ-R141 | U | The view's menu shall be Zap's: File, Selection, Mode, Edit, Display, Misc, then Learn, Search and Programming, with every submenu and entry the Menus file gives, each entry running its command string. | the RPC machine's shots, Zap `Menus` |
| NZ-R142 | U | The front end shall build every menu from the Menus files the engine reads, and ask the engine each entry's tick, shading and text when the menu opens. | Zap E-Menu, NZ-R78 |
| NZ-R143 | U | A key shortcut shown in a menu shall be the key that the current keymap binds to that entry's command. | Zap `Menus` (F3 on File) |
| NZ-R144 | U | The dialogues shall be Zap's (Info, Search, Replace, Goto, Save, Font, Colours and the mode option boxes), built as Declaritive windows with the same fields and in the same order. | Zap Boxes, Templates |
| NZ-R145 | U | Choosing a colour shall open the desktop's colour picker for that logical colour. | Zap ColourPicker |

### 5.15 Learning and printing

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R150 | U | `LEARN` (`cL`) shall start and stop recording the commands run, with their parameters, not the keys pressed. | cmd 5.5 |
| NZ-R151 | U | `EXECUTE` (F1 with the default keys) shall play the recording back, and the user shall be able to bind it to a key, where it becomes a command string in that keymap. | cmd 5.5 |
| NZ-R152 | U | Printing shall print the buffer through ROSLIN's printer driver, in its font and colours where the user asks, as Zap's quick and fancy print do. | cmd 1.15, K19 |

### 5.16 The engine's protocol

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R160 | U | The front end and the engine shall speak lines of text on descriptor 3, as section 6 lists them, and the pages of the views shall be the slots of descriptor 4. | K14 5.2 |
| NZ-R161 | U | The front end shall never block on the engine; the engine shall answer each key within one frame for any buffer under 1 MB. | K14-R06, HLD-R06 |
| NZ-R162 | U | The engine shall run as an ordinary user process with no network, and shall read and write only the files the user loads, saves or names. | HLD-R23 |
| NZ-R163 | X | If the engine sends a line the front end does not know, then the front end shall ignore it. | K14 5.3 |

### 5.17 Programs: check, compile, link and run

What a mode knows of its language's compiler comes from the crate
`roslin-build`, which !Code uses too
([M09 3.24](../../../ROSLINSPEC/minor/M09-dev-tools.md#324-the-shared-build-library)).
No compiler's name, arguments or report is known to !NZap itself.

| id | pat. | requirement | trace |
|---|---|---|---|
| NZ-R170 | E | When `COMPILE` is run in a mode whose language `roslin-build` can build, !NZap shall save the file if it is altered, and build it as !Code's Build does: the project's makefile where the file is in a project that has one, else the file alone, with the files of its folder it is linked with. | Zap COMPILE ("in C mode compiles the program") |
| NZ-R171 | E | When `CHECK` (Ctrl-2) is run, !NZap shall save the file if it is altered and have the compiler look for errors, and shall leave no program behind. | !Code's Build of a language that only checks |
| NZ-R172 | E | When `RUN` or `SAVEANDRUN` is run, !NZap shall save the file if it is altered, build it where its language is compiled to a program, and run it if the build succeeds. | Zap RUN, SAVEANDRUN |
| NZ-R173 | U | The output of a build and of a program run shall be shown in one buffer in Taskwindow mode, used again by the next; what is typed there goes to the program. | Zap 10.8 |
| NZ-R174 | E | When a build or run reports errors or warnings, !NZap shall list them in a Throwback buffer, grouped by file, with each one's line and message, and shall put the cursor at the first error's line and column. | Zap 10.7 |
| NZ-R175 | E | When `NEXTERROR` (Ctrl-1) or `LASTERROR` (Shift-Ctrl-1) is run, !NZap shall go to the next or previous one, loading its file if need be, and show its message in the minibuffer. A place shall stay with its line as the text above it changes. | decision: Zap has no command for it; its Keys file leaves Ctrl with the digits 1 to 9 free, so no habit is broken |
| NZ-R176 | E | When `STOPTASK` is run while a build or program runs, !NZap shall end it and the programs it started. | !Code's Stop |
| NZ-R177 | U | !NZap shall open and build a project of !Code's without writing anything in it that !Code's own Build would not write. | M09 3.24 |
| NZ-R178 | O | Where no build has been asked for, !NZap shall start no compiler, open no window and write no file for it. | "an editor first" |
| NZ-R179 | X | If a mode's language has no compiler here, or its compiler is not on the machine, then the command shall say so in the minibuffer and do nothing else. | NZ-R95 |

## 6. Interfaces

The lines between the front end and the engine, on top of the engine
link's own (K14 5.2). Fields are separated by one space. Every field is
escaped so that it holds no space: `\s` is a space, `\\` a backslash,
`\n`, `\r` and `\t` a newline, a carriage return and a tab, and `\e`
alone is an empty field. The first field, the line's name, is never
escaped. N is a view, the number of its slot (0 to 15); X Y are page
pixels of the view's slot, from its top left, y down, unless a line says
otherwise; paths are Linux paths; file types are three hexadecimal
digits. Lines marked * were added by the front end's work (27 November)
and are part of the protocol as much as the others.

| direction | line | meaning |
|---|---|---|
| to engine | `start APPDIR CHOICES` * | the front end's first line: the application's directory and `Choices:NZap` (made if not there; `\e` if the desktop has no Choices) |
| to engine | `view N W H` | view N (its slot) is W by H pixels: at its opening and whenever it is resized |
| to engine | `close N` | the user clicked view N's close icon; the window stays until the engine says `closewin N`, so that it can ask first (NZ-R27) |
| to engine | `focus N` or `focus -` | view N has the input focus, or none has (the caret in N's minibuffer is still N's) |
| to engine | `key N KEYNUM` | a key, as Zap's key number in decimal; only a key the view's keymap binds (`bound`), and every key typed in N's minibuffer that its field does not take |
| to engine | `press N X Y B` / `drag N X Y B` / `release N X Y B` / `dclick N X Y B` | the mouse in view N, at page pixels, B the modifiers as K14 5.3 (Shift 1, Ctrl 2, Alt 4, ADJUST 8), kept from the press for its drag and release |
| to engine | `scroll N X Y` | view N was scrolled so that document pixel X Y is at its top left (not sent for the engine's own `scrollto`) |
| to engine | `menu N PATH` / `menuopen N MENU MODS` | a menu entry was chosen / MENU was clicked over view N (`-` for the icon bar), whose menu is MENU (1 for a view, 0 for the icon bar) unless the engine chooses another from MODS (as K14 5.3), as Zap does for its menu-click modifiers. PATH is the route to the entry: `MENU.ITEM` for each level, joined by `,` (`1.0,20.3`), items counted from 0 |
| to engine | `iconbar B` * | a click on the icon bar icon: B is 4 for SELECT, 1 for ADJUST |
| to engine | `load PATH TYPE [N OFFSET [X Y]]` / `save N PATH` | load a file (into view N at OFFSET for a drop; OFFSET -1 and X Y: at that pixel of view N, where it was dropped) / save view N's buffer, or what its save box was opened for, to PATH, which has the save box's type as its `,xxx` suffix (or is the desktop's file for a transfer by memory) |
| to engine | `paste TEXT` / `pasteend` | the clipboard's text, in chunks of at most 4096 bytes |
| to engine | `mini N TEXT` / `miniend N` | what is typed in view N's minibuffer, its whole text after each change, and Return |
| to engine | `answer ID TEXT...` | the answer to a question: the text of the button chosen; or an event of dialogue ID: `click NODE VALUE`, `change NODE VALUE`, `submit NODE VALUE`, `menu NODE VALUE`, `save NODE VALUE`, `close`, or `error TEXT` if its JSON was refused |
| to engine | `taskout ID TEXT` / `taskend ID` / `throwback ...` | a task window's output and end; throwback, as K14 5.3: `throwback start`, `throwback processing PATH`, `throwback file PATH`, `throwback error LINE SEVERITY TEXT`, `throwback end` |
| to engine | `editrq ...` | an External Edit request |
| from engine | `open N TITLE W H X Y` / `title N TITLE` / `closewin N` | open, retitle or close view N's window: W H the visible area in pixels, X Y its top left on the screen in pixels from the screen's top left, or -1 -1 for the front end's place |
| from engine | `extent N W H` / `scrollto N X Y` / `caret N X Y H` | view N's document size in pixels, its scroll (document pixel X Y at the top left), and its caret (the front end gives view N the input focus if this program has it) |
| from engine | `minibuffer N PROMPT TEXT CURSOR` / `miniclose N` | show view N's minibuffer with this prompt, text and cursor (a byte index), or close it |
| from engine | `menu MENU TITLE ITEM...` / `tick MENU ITEM STATE` / `shade MENU ITEM STATE` / `menuready MENU` * | a menu's title and entries / an entry's tick or shading (STATE 0 or 1) / the state is sent, open MENU now (the answer to `menuopen`; without it the menu opens after 0.4 s). Each ITEM is one field: its text, then, separated by tabs, the key shown for it, its submenu (a MENU, `@ID` for dialogue ID as the submenu, or `-`), its flags (`t` ticked, `s` shaded, `d` a dotted line after it) and its interactive help; the parts after the text may be left out |
| from engine | `dialogue ID JSON` / `dialogue ID close` * / `question ID TITLE TEXT ACT...` | a Declaritive dialogue (made, or updated if ID is shown; opened unless the JSON says `"open":false`), or closed; or a question box with one button for each ACT |
| from engine | `clip TEXT` / `clipend` / `wantpaste` | put text on the clipboard, in chunks; ask for the clipboard |
| from engine | `savebox N TYPE LEAF` / `saved N PATH` * | open a save box for view N / the file PATH that a `save` asked for is written, and the box closes |
| from engine | `task ID CMD` / `taskin ID TEXT` / `throwback on` | start a task window, send it input (a newline is sent as Return); ask for throwback |
| from engine | `beep` / `error TEXT` / `note TEXT` | sound the beep, show an error box, or a note |
| from engine | `bound N HEX` * | the keys view N's current keymap binds, as 128 hexadecimal digits: digit i holds key numbers 4i to 4i+3, its value 1 for 4i. Until it is sent every key counts as bound; the front end passes any other on (NZ-R83) |
| from engine | `modified K VIEWS NAME` * | K buffers are modified, for Quit and PreQuit (NZ-R06); the views that show one, with commas between, and the first one's name |
| from engine | `work SERIAL VERSION NAME PATH TYPE WAS` * / `workgone SERIAL` * | a buffer is modified: its number, which no other buffer of the run has; another VERSION after each change; the name shown; its file, or `\e`; its type; and the sum of what the file had when it was read / it is modified no longer, or closed |
| from engine | `closeask V NAME` * | view V's file is modified and its window is to be closed: the front end asks the question of `docs/UNSAVED.md` |
| from engine | `quitask K` * | the command QUIT, with K buffers modified: as Quit |
| to engine | `savenext V` * | save view V's file, or with -1 the first modified one; one with no name has `savebox` |
| to engine | `closenow V` * | close view V without asking |
| to engine | `savecopy V PATH` * | write a copy for another program: the buffer is still modified |
| to engine | `keepcopy SERIAL PATH` * | write that buffer's text to PATH, for the copy in case of a fault; the buffer is still modified |
| to engine | `recover PATH TYPE FILE TITLE LEAF` * | open the text at PATH as a modified buffer of FILE (`\e`: it has none, and is called TITLE, with LEAF in its save box). The answer is `recovered SERIAL`, or `recovered 0 WHY` |
| from engine | `opentypes TYPE...` * | the file types a double-click (Message_DataOpen) loads, as the Types file's `+` says; &FFF until it is sent |
| from engine | `quit` * | end the front end (after the engine's Quit has asked about modified buffers, NZ-R07) |
| from engine | `message N TEXT` * | show a message in view N's minibuffer for a moment, without taking the input focus |
| from engine | `window N WHAT` * | bring view N's window to the front, send it to the back or change its size |
| from engine | `star`, `taskdo`, `url`, `print`, `set`, `linuxname`, `askmenu`, `savestop`, `selectionto` * | what only a Wimp task can do for the engine: run a * command, control a task, open an address, print, set a variable, give a name's Linux form, open a menu, end a save, hand the selection to where it was dropped |
| to engine | `clipgone`, `discs`, `minidrop`, `linuxname`, `selectionat` * | another program owns the clipboard; the discs' names, for RISC OS names; a file dropped on the minibuffer; the answers to `linuxname` and to a dragged selection |
| from engine | `damage X0 Y0 X1 Y1 N` | the link's own, per slot |

The files: `!NZap.Config` (the defaults, read only), `Choices:NZap` (the
user's), and the fonts in `!NZap.Fonts`.

## 7. Verification

Each behaviour requirement is checked against Zap itself. The **oracle**
runs a case, a starting file and a command string, in Zap 1.48 on the RPC
machine (`*ZapCommand` from an Obey file, the buffer saved afterwards, the
cursor and selection read back) and records the result as a golden file in
`tests/nzap/oracle/`. The same case run in !NZap's engine must give the
same bytes, the same cursor offset and the same selection. Each suite
below draws its cases from the oracle where it can.

| suite | what it checks |
|---|---|
| `nzap-engine` | the engine alone, by `cargo test`: the buffer, undo, the command language, keymaps, search, each mode's line mapping and colouring against fixtures |
| `nzaptest` | the whole program in a box: start, load, edit, every menu entry, the minibuffer, search, undo, views, save; pictures of each |
| `nzapreal` | the front end and the engine together, as shipped, used by keys, menus and drags: open, type, save, cut, paste, the Search, Replace and Goto boxes, a mode chosen, colours, help, fonts, options saved, a task window |
| `nzapreal-sdk`, `nzapreal-langs` | section 5.17: a makefile's project with two errors, then a program in each language built and run and one with an error checked, with the caret at the error |
| `nzap-oracle` | every oracle case: the file saved, the cursor and the selection after the command string, against Zap's golden result |
| `nzap-view` | what a view shows of the oracle's files, character by cell, line numbers, tabs and control characters, against Zap's (the text grid, not the colours or the window) |
| `nzap-keys` | every binding of the default and Emacs keymaps run in !NZap and in Zap, and the buffers compared |
| `nzap-config` | a real `!ZapUser` read and used |
| `nzap-modes` | each mode's sample file, its colours and its bracket and indent behaviour, against Zap |

`nzap-engine` and `nzap-oracle` are run on the build machine, by
`make nzap-engine-test` and `make nzap-oracle` (`apps/nzap/engine/engine.mk`).
The `nzaptest` and `nzapreal` suites are in `tests/suites.tab`. `nzap-view`,
`nzap-keys`, `nzap-config` and `nzap-modes` are not written yet.

The comparison files on the RPC machine are made with Zap 1.48 from Tank's
ZapComplete (a private input, never in git, section 9).

## 8. Where the code does not yet keep a requirement

### 8.1 Against Zap, for someone who uses Zap every day

This list was made on 22 December 2026 (rr22) by going through the
requirements against the code, and through Zap's manual (chapters 3 to 12)
a day's work at a time. It is in the order in which a Zap user would
notice. "State" is `done` with the way it is proved, or `open` with the
reason. Where ROSLIN's rules and Zap disagree, the decision is in the last
column.

The cause of the first nine is one: the engine and the front end were each
proved alone, the front end against a stand-in engine
(`tests/nzap/fakeengine.c`), and in several places they spoke different
lines. The suite `nzapreal` now runs the two together.

| id | what Zap does | what !NZap did | state and decision |
|---|---|---|---|
| D01 | A message (a prefix key such as `cX`, a count, "read only") is shown for a moment in the minibuffer, and the typing goes on | A note box opened for each, and took the input focus: `cU` and every two-key command were unusable | done (nzapreal: every command there is typed in the minibuffer) |
| D02 | F5 Goto, sF4 Replace, F4 and F7 Search open their boxes, with the options, `couNt`, the macros and the history | GOTO, REPLACE and MOVEBOX showed a note with the command's name; F4 and F7 asked in the minibuffer | done (nzapreal) |
| D03 | Replace asks at each match: Replace, Skip, Last, Undo, reDo, All, Front, In sel, Cancel | Only the command REPLACEALL | done (nzapreal: Replace? answered at each match) |
| D04 | Throwback from a compiler opens a throwback window; a double click, or Return, goes to the line | The engine never asked for throwback and read another form of the line than the front end sent | done (nzapreal-sdk and nzapreal-langs: a real compiler's error, and the caret at it) |
| D05 | cF12 opens a task window, which is typed in and has its own menu | The engine sent the command's name where the front end expects the task's number; nothing took the output. *Commands (`OSCLI`), pipes and filters were lost the same way | done (nzapreal: opened by Ctrl-F12 and typed in) |
| D06 | Names are RISC OS's: in the title, in the minibuffer for F2 and at Tab, in `@FILENAME` | Linux paths; a name typed as `Home.x` was not found | done (nzapreal, engine tests) |
| D07 | Triple, quadruple and quintuple clicks select a line, a paragraph and the file; a drag after them goes by the same unit; Ctrl keeps the cursor; Adjust in another window gives it the focus and leaves its cursor; Shift with Select inside the selection drags it out, to another window or program; Alt with a double click sends the word | Only Select, a drag, Adjust and a double click | done (nzapreal) |
| D08 | Paste (`cY`) takes the desktop's clipboard when another program owns it | The engine never asked for it | done (nzapreal) |
| D09 | To front, To back, Toggle size and Iconise act on the window | The front end did not know the line | done (nzapreal for Toggle size; the others have no test) |
| D10 | Save (cF3) of a file with no name opens the save box; loading a file that is loaded and altered asks Cancel, Edit, Overwrite or To front | An error note; a second copy or view with no question | done (nzapreal) |
| D11 | Set default options, then Save options, keeps the options for the next start; so do the icon bar's Options | SAVEOPTIONS did nothing | done (nzapreal) |
| D12 | The menus: File, Selection, Mode, Edit, Display, Misc in Zap's order with their submenus, the icon bar's Options, Files (each file with its windows) and Create; the keys shown beside the entries; Ctrl, Shift, Alt with Menu open the font, colour and mode menus | About half the entries; Info did nothing; only Alt | done (nzapreal for the view's menu, nzaptest for the icon bar's). Decision: entries for what ROSLIN has not got are left out, not shaded (8.3) |
| D13 | Word count, the selection's count, Info on the file, and Total in a box | A note with the command's name | done (nzapreal) |
| D14 | Dump to text (`scCopy`) opens a file of what the window shows | A note | done (nzapreal) |
| D15 | Print and sPrint print the file | A note | done: the desktop is asked to print. No suite prints |
| D16 | `c\` opens the help menu; help on a key, a command, a function, a variable and the mode | Only the kind of a command's parameter | done (nzapreal for the mode's help; the others have no test) |
| D17 | `~` directories keep the last versions of a file; a file changed on disc since it was loaded is asked about before it is written over | Written over | done (nzapreal, engine tests) |
| D18 | A bracket typed makes the cursor flick back to its pair; the C modes indent as one types; BASIC expands a keyword at its full stop | Not done | done (engine tests `brackets_flick`, `keywords_expand_as_typed`). Decision: in a language's mode a closing bracket with no pair does not beep, since it may be in a comment |
| D19 | COMPILE, RUN and the others in a programming mode save, compile and run, by the language's own compiler | "COMPILE is not available in this mode". Now section 5.17 | done on the Mac for the compilers that run there (nzapreal-sdk, nzapreal-langs); the others wait for a box |
| D20 | A dropped file with Shift inserts its name; Ctrl as a file is loaded uses the default mode; a file dropped on the minibuffer types its name there | The file's contents always; no Ctrl; nothing | done (nzapreal for Shift; Ctrl and the minibuffer have no test) |
| D21 | Get module, Read memory, Read disc, Get dynamic area | Notes. ROSLIN has no module area or shared memory to read, and a program may not read another's memory or a raw disc (HLD, the security rules) | left out, for the reason given |
| D22 | A choice of bitmap and anti-aliased fonts and their size | One cell font | done (nzapreal) |
| D23 | The colours of each mode can be changed | Fixed | done (nzapreal) |
| D24 | A second !NZap started with no file | Ended without a word (NZ-R04) | done (nzaptest): it says that NZap is running, as Zap does, and ends |
| D25 | External Edit and OLE edit another program's text | Not carried (NZ-R124) | left out: no program on ROSLIN offers its text to an editor that way, so there is nothing to carry it for |
| D26 | VFP and Advanced SIMD instructions in Code mode | Shown as undefined (NZ-R113) | open: ARM instructions of a kind that few of a Zap user's files hold. A decoder of our own is a piece of work by itself |
| D27 | Mode clones | Not done | done (nzapreal) |
| D28 | Up to 32 modes; ZapEmail, HTML, Inform and others' extensions | No source of their own (section 9) | left out: no source to say what they do, beyond their documentation |

Found while these were mended, and mended with them:

- A program in BASIC mode is changed by its text. Cutting part of a line,
  pasting another program's text, replacing, or changing case wrote among
  the tokens and left the line's length wrong, so that the program was
  damaged. Every such change is now made in the text shown, and the lines it
  touches are tokenised again (`basic_splice`; engine tests
  `basic_edits_keep_the_program_whole`, `basic_edits_at_random`,
  `basic_replace`). What is cut goes to the clipboard as text.
- A drag so quick that the pointer's last move came with the button's
  release selected short of where it ended, or nothing.
- A new BASIC file, which has no lines, could not be typed in. It is given a
  line 10 at the first key.

### 8.2 The engine and the front end, by requirement

The engine (`apps/nzap/engine`) has every mode of section 5.11. Where it
falls short of a requirement:

- **NZ-R40 (ZapFonts).** No ZapFonts file is read: the bitmap fonts
  offered are ROSLIN's own cell font in six sizes.
- **NZ-R113 (Code).** The disassembly is the RISC OS Debugger's, as Zap
  on RISC OS 5 shows it, for ARM, ARMv6/7 media, FPA and XScale; VFP and
  Advanced SIMD (the Debugger's C decoder) are not decoded. With "Comment
  free" turned off, of Zap's own comments (Mode4dis) only those for ADR
  are made (code, strings, pointers, numbers); the module and AIF header
  lines, error blocks, SWI and function names are not. ASSEMBLE takes the
  disassembler's syntax, not all of the BASIC assembler's.
- **NZ-R114 (BASIC).** Deleting goes a token at a time.
- **NZ-R115 (colouring).** Each mode's table is written from its
  language, not from each of Zap's mode modules, so a colour may differ
  from Zap's; ZapMJE's smart indenting (off by default in Zap) and the
  MJE_ commands other than MJE_COMMENTLINE and MJE_UNCOMMENTLINE are not
  done.

The front end (`apps/nzap/nzap.cpp`) does not keep these requirements:

| id | what is missing |
|---|---|
| NZ-R80 | the keypad's 6 to 9 are told apart only where wimpd reports them held, which its evdev map does not yet (internal keys 26, 27, 42 and 43) |
| NZ-R83 | a key typed after a prefix key (`KEYMAPN`) and before the engine's new `bound` map is checked against the old map, so a key that only the prefix map binds can be passed on when typed very fast |
| NZ-R94 | the minibuffer's history is the engine's, by its keys; the front end gives the field no history menu |
| NZ-R124 | External Edit (`editrq`) is not carried |
| NZ-R127 | Message_SaveDesktop is not answered: ROSLIN's desktop sends none, and a file handle of another task cannot be written here |
| NZ-R141 | a writable menu entry (Zap's `>` values such as Width) has no writable field: the engine gives it as a dialogue submenu (`@ID`) |

### 8.3 Zap's commands that are left out

Each says that it is not in NZap when it is run, and is in no menu.

| command | reason |
|---|---|
| GETMODULE, LOADMODULE, GETWORKSPACE, GETDYNAMICAREA, MZAPBOX | they read memory that a ROSLIN program has not got, or that is another's |
| DZAPBOX and the SECTOR, TRACK and CYLINDER commands | a program may not read or write a raw disc |
| MOVEBOX | the desktop moves windows |
| the ENCODING commands, MARGIN | a buffer is Latin-1 or UTF-8, chosen as it is loaded; the margin's width is its numbers' |
| MINIMENU, MODENMENU by command, SENDSEL, CLOSELIST, MULTICOMMAND | rare, and each has another way: the menus, a drag of the selection, closing the window, a command string |
| DS_*, TLDB*, and the EMAIL and LATEX extras | they belong to extensions with no source (section 9) |
| the flashing and confined cursor, the Buttons bar | off in Zap until asked for |

## 9. Known limitations

- **Sixteen views.** The engine link gives a slotted session 16 slots of
  16 MB, so !NZap has at most 16 views open (NZ-R21). A later link with
  more slots, or a minibuffer drawn into its view's slot, would lift it.
- **Zap's binary-only extensions** (ZapEmail, ZapHTML, ZapInform, ZapJRF,
  ZapMan, ZapDS, ZapDWExt, ZapBasAsm, ZapSAsm) have no source, so they are
  left out until each is specified from its documentation.
- **No ARM extension modules.** !NZap cannot load Zap's own extension
  modules: they are ARM code written to Zap's branch table. A mode or
  command set is added to !NZap in Rust.
- **Byte offsets.** As in Zap, positions are bytes; a UTF-8 buffer is shown
  a character to a cell, but commands that count bytes count bytes.
- **Zap itself is a private input.** Its licence lets it be copied freely
  unmodified, and asks to be told before it goes into a compilation, so
  Zap's files are kept in BOX's private store and used only on our
  machines for comparison. !NZap ships no Zap file; its defaults are made
  from Zap's documented behaviour, and it reads no ZapFonts file
  (section 8.2, NZ-R40).

## 10. Related documents

- commands.md: every command, key binding, menu and mode
  that this specification refers to.
- [K14, ROSAPPS](../../../ROSLINSPEC/key/K14-rosapps.md): the engine link and
  its slotted sessions.
- [K13, Declaritive](../../../ROSLINSPEC/key/K13-declaritive.md): the views'
  windows and the dialogues.
- [M05, task windows and throwback](../../../ROSLINSPEC/minor/M05-taskwindow-throwback.md).
- [M09, development tools](../../../ROSLINSPEC/minor/M09-dev-tools.md) and
  [M10, RISC OS's applications](../../../ROSLINSPEC/minor/M10-riscos-apps.md):
  ROSLIN's other editors.
- docs/NVIM.md: !Nvim, the other editor built as a
  viewer and an engine.
- Zap's manual and technical notes, in its distribution
  (`!Zap.Resources.UK.!Help` and `Docs.Technical`), and its source at
  github.com/jaylett/zap.
