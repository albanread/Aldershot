# !Ferry, the two-bank filer: specification

!Ferry is a filer with two directories open side by side in one window,
which we call its two banks. One bank is active and the other is where
things go, so Copy and Move need no destination: they ferry the chosen
objects across. Beneath the banks are a command line that is always there
and a bar of the function keys, so that everything !Ferry does can be done
from the keyboard. It is a RISC OS program: an icon on the icon bar, menus
on MENU, the Filer's names, types, sprites and paths, Filer_Action for the
long operations, and files dragged to and from the Filer and any other
application.

The RISC OS Filer gives "two places at once" spatially: two viewers on
the screen and a drag between them, or a save box dragged to a viewer.
!Ferry gives the same thing to the keyboard, by keeping the two places in
one window and the second place implied. It does not replace the Filer;
the two work together, and a drag between them is the same drag as
between two Filer viewers.

This document states what !Ferry shall do, in EARS (section 3), one
behaviour to a requirement. Where the code does not keep a requirement
today, section 8 says so. We keep such a requirement, because it says what
we want.

## 1. Scope

| part | source |
|---|---|
| the program, `!Ferry.!RunImage` | `apps/ferry/ferry.cpp`; `apps/ferry/copyout.h`, copying out of an archive |
| its icon | `tools/mkappicons.py` (`ferry`, the vector icon the desktop prefers), `tools/mkferrysprites.py` (`apps/ferry/!Sprites,ff9`) |
| its suite, `ferrytest` | `tests/ferrytest.cpp`, a line of `tests/suites.tab` |

Out of scope: Filer_Action (`apps/filer_action`), which does the copies,
moves and deletes; the archive library (`libriscos/riscos_archive.h`);
the command line's commands (`libriscos/commands.cpp`); and the editors
that F4 starts (`!Edit`, `!NZap`, `!Nvim`).

## 2. Terms

| term | meaning |
|---|---|
| a bank | one of the window's two halves: a directory's objects, in rows, with its path above and a summary below |
| the active bank | the bank the keys act on; its path is drawn highlighted. The other bank is **the far bank** |
| the cursor | the one row of a bank that is marked as current; each bank has its own |
| the selection | the rows that are ticked. It is separate from the cursor: moving the cursor ticks nothing |
| the chosen objects | the selection, or, when nothing is selected, the object under the cursor |
| the line | the line beneath the banks. It is the command line, or, while !Ferry asks for something, a question with its answer being typed |
| the key bar | the ten buttons beneath the line, one for each of F1 to F10, showing what each does with no modifier, with Shift or with Ctrl held |
| a view | a bank's way of showing: Full info, Brief, Object info, Quick view |
| ^ | the row at the top of a bank that stands for the parent directory, as RISC OS writes it |
| RISC OS form | a name or path as the desktop shows it: `Notes/txt` for the Linux leaf `Notes.txt`, full paths as `ro_riscos_name()` gives them |
| the choices file | `<home>/Choices/Ferry`, where `<home>` is `$ROSLIN_HOME`, else `$HOME/.roslin` |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is !Ferry unless a requirement says otherwise.

### 3.2 Numbers and traces

A requirement is numbered `FY-Rnn`; a number is never reused for a
different requirement. The trace column names the idea of
section 4 it carries, as B1 to B8, or RO for a RISC OS convention.

### 3.3 Keys

Keys are named as RISC OS reports them to a task: F1 is &181, Shift adds
&10 and Ctrl &20, F10 is &1CA; Tab is &18A, Insert &1CD, Copy (End) &18B,
Home &1E, Page Up &19F, Page Down &19E, the cursor keys &18C to &18F.
`^X` is Ctrl with the letter X (character 1 to 26).

## 4. The ideas it carries, and what it does not copy

We took the lasting ideas of the two-panel file managers, and made our own
program of them. None of their screens, menus, names or key tables is
copied: the look is the desktop's own (the theme's window, the desktop
font, the Filer's sprites), the words are the RISC OS Filer's (Copy, Move,
Rename, New directory, Delete, Access, Set type, Count), and the keys
follow RISC OS where it has a convention (F1 Help, ^A Select all,
^Z Clear selection, SELECT, MENU and ADJUST).

| | idea | in !Ferry |
|---|---|---|
| B1 | two panels, one the implicit target | the two banks; Tab changes the active one |
| B2 | a command line always there | the line, with keys to put in names and paths, and the output shown in the window |
| B3 | the function keys shown at all times | the key bar, with its Shift and Ctrl layers |
| B4 | selection apart from the cursor | Insert ticks and moves on; select by wildcard (RISC OS's `*` and `#`); invert |
| B5 | a built-in viewer, an editor swappable | the viewer (text, wrapped, hex); F4 gives the file to the editor the choices name, else to the desktop's text editor |
| B6 | archives and remote places as directories | an archive opens as a directory, through the archive library; a share is a directory already |
| B7 | panel modes | Full info, Brief, Object info and Quick view |
| B8 | customisation | a Tools menu, actions by file type, a hotlist, find by typing, compare and synchronise |

## 5. Requirements

### 5.1 The task, the icon bar and the window

| id | pat. | requirement | trace |
|---|---|---|---|
| FY-R01 | U | !Ferry shall be a Wimp task named `Ferry` with one icon on the right of the icon bar, the sprite `!ferry`. | RO |
| FY-R02 | E | When SELECT or ADJUST is clicked on the icon, !Ferry shall open its window, or bring it to the front with the caret if it is open. | RO |
| FY-R03 | E | When MENU is clicked on the icon, !Ferry shall open a menu titled `Ferry` with `Info`, a submenu saying what it is and its version, and `Quit`. | RO |
| FY-R04 | E | When `Quit` is chosen or Message_Quit comes, !Ferry shall close its windows, give up its icon and end. | RO |
| FY-R05 | U | The window shall have a title bar, a back icon, a close icon, a toggle size icon and an adjust size icon, and its title shall be `Ferry`. | RO |
| FY-R06 | U | The window shall be laid out, from the top: the two banks side by side, the output area when it is shown (5.5), the line, and the key bar; when the window is resized the banks shall take the height that is left. | B1, B2, B3 |
| FY-R07 | E | When the window is opened, !Ferry shall give it the caret (an invisible one: the line draws its own cursor), so that every key comes to !Ferry. | B2 |
| FY-R08 | E | When the close icon is clicked or F10 pressed, !Ferry shall close the window and keep running on the icon bar, with both banks where they were. | RO |
| FY-R09 | E | When !Ferry starts, the left bank shall show the directory the choices file last saved for it, else Home; the right bank likewise, else Home's Documents, else Home. | B1 |
| FY-R10 | E | When a bank's directory changes, !Ferry shall write both banks' directories to the choices file. | B1 |

### 5.2 The banks

| id | pat. | requirement | trace |
|---|---|---|---|
| FY-R20 | U | A bank shall show above its rows its directory's full path in RISC OS form, and below them how many objects it has, how many are selected and their total size. | B1, RO |
| FY-R21 | U | The active bank's path shall be drawn white on dark blue (Wimp colour 8); the far bank's black on light grey (Wimp colour 1). | B1 |
| FY-R22 | U | Each object shall be shown with its small sprite as the Filer chooses it (`ro_type_sprite`) and its name in RISC OS form. | RO |
| FY-R23 | U | A bank shall begin with a `^` row for the parent directory, except at the root of a disc. | RO |
| FY-R24 | U | The cursor row shall be drawn with a black box round it in the active bank, and with a dotted grey box in the far bank; a selected row shall be filled with light blue (Wimp colour 15). | B4 |
| FY-R25 | U | A bank shall sort by name, type, size or date, as chosen, names compared without regard to case and with numbers in order of value, and, unless the choice is turned off, directories and applications first. | RO |
| FY-R26 | U | A bank shall keep its cursor on the screen, scrolling its rows as the cursor moves. | B1 |
| FY-R27 | E | When a directory a bank shows changes on disc, or Filer_Action says it changed (Message_FilerChanged), !Ferry shall read it again, keeping the cursor on the same name and the selection on the names still there. | RO |
| FY-R28 | X | If a bank's directory has gone, then !Ferry shall show its nearest parent that is still there. | RO |
| FY-R29 | X | If a name is too wide for its column, then !Ferry shall cut it and end it with an ellipsis, so that no text runs into the next column. | RO |
| FY-R122 | U | A bank shall leave out a name that begins with a dot (`.ssh` and the like), as the Filer does. | RO |
| FY-R123 | U | A bank of the system's Apps shall leave out the folders in which the Filer shows its applications (a directory that has a `.folder`, beside a `.folders`): the applications are beside them, in the same bank. | docs/APPS.md |

### 5.3 Moving round

| id | pat. | requirement | trace |
|---|---|---|---|
| FY-R30 | E | When Tab is pressed, the far bank shall become the active bank. | B1 |
| FY-R31 | E | When Up, Down, Page Up, Page Down, Home or Copy is pressed, the cursor shall move one row, a bank's height of rows, or to the first or last row. | B1 |
| FY-R32 | E | When Return is pressed with the line empty, !Ferry shall open the object under the cursor: a directory or an archive (5.8) in the same bank, `^` its parent; an application or a file run as the Filer runs it (`ro_run`), unless the choices give an action for its type (FY-R92). | B1, RO |
| FY-R33 | E | When Return is pressed with Shift held on an application, !Ferry shall open it as a directory, as the Filer does. | RO |
| FY-R34 | E | When Delete or Backspace is pressed with the line empty, the bank shall show its parent, with the cursor on the directory it came from. | B1 |
| FY-R35 | E | When SELECT is clicked on a row, that bank shall become active and the cursor shall move to the row; a double click shall open it as Return does. | RO |
| FY-R36 | E | When ADJUST is clicked on a row, that row's selection shall be changed and the cursor moved to it. | RO, B4 |
| FY-R37 | E | When the pointer is over a bank and the wheel turns, that bank's rows shall scroll a line a notch's line (the window asks wimpd for extended scroll requests), leaving the cursor where it is unless it would leave the bank. | RO |
| FY-R38 | E | When ^F is pressed, the line shall ask `Find:`; each character typed shall move the cursor to the first name, from the top, that begins with what has been typed, without regard to case, and Return, Escape, Up, Down, Page Up, Page Down or Tab shall end the finding. | B8 |
| FY-R39 | E | When the choice "Same directory" is made (menu, or ^S), the far bank shall show the active bank's directory. | B1 |

### 5.4 Selection

| id | pat. | requirement | trace |
|---|---|---|---|
| FY-R40 | E | When Insert is pressed, the object under the cursor shall be selected, or no longer selected if it was, and the cursor shall move down one row. | B4 |
| FY-R41 | E | When `+` is typed with the line empty, the line shall ask `Select:` with `*` as its answer; Return shall select every object whose name in RISC OS form matches it, `*` matching any characters and `#` any one, without regard to case. | B4, RO |
| FY-R42 | E | When `-` is typed with the line empty, the line shall ask `Deselect:` likewise, and Return shall clear the selection of every object that matches. | B4 |
| FY-R43 | E | When ^A is pressed, every object of the active bank shall be selected; ^Z shall clear its selection; ^V shall invert it. | B4, RO |
| FY-R44 | U | The `^` row shall never be selected. | B4 |
| FY-R45 | U | The operations of 5.6 shall act on the chosen objects: the selection, or the object under the cursor when nothing is selected. | B4 |

### 5.5 The line and its output

| id | pat. | requirement | trace |
|---|---|---|---|
| FY-R50 | U | The line shall show `*` and the text typed, with a cursor; Left, Right, Home and Copy (with text there) shall move in the text, Delete and Backspace remove a character, and ^U clear it. | B2 |
| FY-R51 | E | When a character is typed that 5.3 and 5.4 do not take, it shall be added to the line at its cursor. | B2 |
| FY-R52 | E | When ^N is pressed, the leaf name of the object under the cursor, in RISC OS form, shall be put into the line at its cursor; ^P shall put its full path; ^T shall put the far bank's path. A name that holds a space shall be put in double quotes. | B2 |
| FY-R53 | E | When Return is pressed with text in the line, !Ferry shall run it as a command (`os_cli`) in the active bank's directory, in a process of its own, collect what it prints, empty the line, and keep the text in the line's history. | B2 |
| FY-R54 | U | A command shall not hold up the desktop: !Ferry shall go on polling while it runs, and the window's title and the line shall say `Running` and the command until it ends. | B2 |
| FY-R55 | E | When a command ends, if it printed anything or failed, !Ferry shall show the output area with what it printed, then any error, and its last lines in view; and it shall read both banks again. | B2 |
| FY-R56 | E | When ^O is pressed, the output area shall be shown, or hidden if it was shown. | B2 |
| FY-R57 | U | The output area shall show the last 2000 lines printed in the window, in Corpus, with the newest at the bottom, scrolled back and on by Ctrl-Page Up and Ctrl-Page Down (&1BF, &1BE). | B2 |
| FY-R58 | E | When Up or Down is pressed with Ctrl held (&1AF, &1AE), the line shall show the previous or next command of its history. | B2 |
| FY-R59 | E | When Escape is pressed, a question shall be abandoned, or else a command line emptied, or else the output area hidden. | B2 |

### 5.6 The operations

| id | pat. | requirement | trace |
|---|---|---|---|
| FY-R60 | E | When F5 (Copy) is pressed, !Ferry shall start a Filer_Action task to copy the chosen objects into the far bank's directory, as the Filer does (`apps/filer_action/fileraction.h`), with no question asked. | B1, RO |
| FY-R61 | E | When F6 (Move) is pressed, !Ferry shall start a Filer_Action task to move the chosen objects into the far bank's directory. | B1, RO |
| FY-R62 | X | If both banks show the same directory, then F5 and F6 shall do nothing but say so in the line. | B1 |
| FY-R63 | E | When Shift-F5 (Copy as) is pressed, the line shall ask `Copy as:` with the far bank's path and the name; Return shall copy the object under the cursor there under that name (Filer_Action's copy local). | RO |
| FY-R64 | E | When Shift-F6 (Rename) is pressed, the line shall ask `Rename to:` with the name in RISC OS form; Return shall rename the object in its directory, and the cursor shall follow it. | RO |
| FY-R65 | X | If a name typed for Rename, New directory or New file is empty, holds a `.` or a control character, or names an object that exists, then !Ferry shall say so in the line and change nothing. | RO |
| FY-R66 | E | When F7 (New directory) is pressed, the line shall ask `New directory:`; Return shall make the directory in the active bank and put the cursor on it. | RO |
| FY-R67 | E | When F8 (Delete) is pressed, the line shall ask `Delete N objects? (Y/N)` (or name the one object); Y shall start a Filer_Action task to delete them; any other key shall keep them. | RO |
| FY-R68 | E | When Shift-F4 (New file) is pressed, the line shall ask `New file:`; Return shall make an empty Text file (&FFF) of that name in the active bank, put the cursor on it and edit it (FY-R81). | B5 |
| FY-R69 | X | If Filer_Action cannot be started, then !Ferry shall say so in an error box and do nothing. | RO |
| FY-R121 | E | When the Filer_Action task of a Copy, Move, Delete or Synchronise ends (Message_TaskCloseDown), the line's note shall say it is done (`Copied 2 objects`, `Deleted 1 object`), unless something else has been said since. | RO |

### 5.7 Viewing and editing

| id | pat. | requirement | trace |
|---|---|---|---|
| FY-R70 | E | When F3 (View) is pressed on a file, !Ferry shall open a viewer window on it, titled with its path in RISC OS form; on a directory F3 shall open it as Return does. | B5 |
| FY-R71 | U | A viewer shall show the file in one of three ways: Text (lines as they are, the window as wide as the longest), Wrapped (lines broken to the window's width), and Hex (offset, 16 bytes in hexadecimal, the same as characters), in Corpus. | B5 |
| FY-R72 | U | A viewer shall begin in Text, unless the file's first 4 KB hold a zero byte or a control character other than tab, line feed, carriage return and form feed, or the file is not Text, Obey, Command, Data with only printable bytes, or a type the desktop calls text, when it shall begin in Hex. | B5 |
| FY-R73 | E | When T, W or H is pressed in a viewer, or chosen from its menu, it shall change to Text, Wrapped or Hex. | B5 |
| FY-R74 | E | When Shift-F3 is pressed on a file, the viewer shall begin in Hex. | B5 |
| FY-R75 | E | When Escape, F3 or F10 is pressed in a viewer or its close icon clicked, the viewer shall close and the caret go back to the main window. | B5 |
| FY-R76 | U | A viewer shall read at most the first 16 MB of a file and say so in its title and on its last line when it shows only part. | B5 |
| FY-R77 | U | Up, Down, Page Up, Page Down, Home and Copy shall scroll a viewer. | B5 |
| FY-R80 | E | When F4 (Edit) is pressed on a file, and the choices name an editor command, !Ferry shall run that command with `%f` replaced by the file's full path in RISC OS form. | B5 |
| FY-R81 | E | When F4 is pressed on a file and the choices name no editor, !Ferry shall run the file as Text (`ro_run_as` with &FFF), so that the desktop's text editor (!Edit, !NZap, !Nvim, whichever claims Text) loads it. | B5 |

### 5.8 Archives and other places

| id | pat. | requirement | trace |
|---|---|---|---|
| FY-R85 | O | Where the archive library is linked (the boxes), Return on a file of a type it reads (`ro_archive_type`) shall open the archive as a directory in the bank, and its directories likewise. | B6 |
| FY-R86 | S | While a bank shows the inside of an archive, its path shall be the archive's path followed by the path inside it. | B6 |
| FY-R87 | E | When F5 is pressed in a bank that shows the inside of an archive, the chosen files and directories shall be copied out into the far bank's directory, with their types and dates, each directory with everything in it, however deep. A name in the archive that is not one plain leaf name shall not be used, so that nothing is written outside that directory, and nothing shall be written through a link. | B6 |
| FY-R130 | E | When a file copied out of an archive would replace one that is there, !Ferry shall ask, once for each Copy, whether to replace the files there already; if not, they shall be kept and the rest copied. | B6 |
| FY-R131 | X | If any object could not be copied out of an archive, or was not replaced, then the line shall say `Not all was copied` and how many, never that the copy is done, the rest shall still be copied, and the output area shall name each object left out and why. | B6 |
| FY-R132 | X | If an archive, or a directory in one, cannot be listed, or its list leaves out objects whose names cannot be used here, then the line shall say so when the bank opens it. | B6 |
| FY-R133 | X | If a file that is there already is locked, or cannot be written, then !Ferry shall not replace it with one copied out of an archive, whatever the answer to its question, and shall count it as left out (FY-R131). | B6 |
| FY-R88 | E | When F3 is pressed on a file inside an archive, the viewer shall show its bytes read from the archive. | B6 |
| FY-R89 | X | If Move, Rename, Delete, New directory or New file is asked of a bank that shows the inside of an archive, or a copy is made into one, then !Ferry shall say in the line that the archive is read here only, and change nothing. | B6 |

### 5.9 Views, choices and the rest of B8

| id | pat. | requirement | trace |
|---|---|---|---|
| FY-R90 | U | A bank's view shall be one of: Full info (a row each: sprite, name, type, size, date), Brief (sprite and name, in as many columns as fit), Object info (the far bank's object under the cursor: its name, path, type, size, date, access and the free space of its disc), and Quick view (the far bank's file under the cursor: its first lines, or its first bytes in hex, or for a directory how many objects it holds). | B7 |
| FY-R91 | E | When ^F3 or ^F4 is pressed, the active bank shall show Full info or Brief; ^F5 shall make the far bank show Object info, ^F6 Quick view, each pressed again giving the far bank back its Full info. | B7 |
| FY-R92 | O | Where the choices file has a line `type HHH COMMAND`, Return on an object of type &HHH shall run COMMAND with `%f` replaced by the object's path in RISC OS form, in place of running the object. | B8 |
| FY-R93 | E | When F2 is pressed or `Tools` chosen, !Ferry shall open the Tools menu, made of the choices file's `tool TITLE\|COMMAND` lines; choosing one shall run its command as the line does (FY-R53), with `%f` the object under the cursor, `%n` its leaf, `%d` the active bank's path and `%t` the far bank's. | B8 |
| FY-R94 | E | When Shift-F7 is pressed, the active bank's directory shall be added to the hotlist and the choices file; Shift-F2 or `Hotlist` shall open the hotlist as a menu, and a choice in it shall show that directory in the active bank. | B8 |
| FY-R95 | E | When Shift-F9 (Compare) is pressed, each bank's selection shall become the files that the other bank lacks by name or that are newer than the other bank's file of that name, directories by name only. | B8 |
| FY-R96 | E | When Shift-F10 (Synchronise) is pressed, !Ferry shall copy the active bank's selection, and nothing else, into the far bank, replacing older files, so that what the user deselected after Compare is not copied. If nothing is selected, it shall first select as FY-R95 does; but when the user has had these two directories compared, it shall copy nothing and say that nothing is selected. | B8 |
| FY-R97 | E | When ^F7, ^F8, ^F9 or ^F10 is pressed, the active bank shall be sorted by name, type, size or date. | RO |

### 5.10 The key bar and the menus

| id | pat. | requirement | trace |
|---|---|---|---|
| FY-R100 | U | The key bar shall show, for F1 to F10, the key's name and a word for what it does: Help, Tools, View, Edit, Copy, Move, New dir, Delete, Menu, Close. | B3 |
| FY-R101 | S | While Shift is held, the key bar shall show the Shift layer: Hotlist, Hex view, New file, Copy as, Rename, Hotlist add, Compare, Synchronise (on F2 to F10 as they are used); while Ctrl is held, the Ctrl layer: Full, Brief, Info, Quick, By name, By type, By size, By date (^F3 to ^F10). | B3 |
| FY-R102 | E | When SELECT is clicked on a key of the bar, !Ferry shall do what that key does in the layer shown. | B3 |
| FY-R103 | E | When F1 is pressed, the output area shall show the keys and what each does, by layer. | B3 |
| FY-R104 | E | When MENU is clicked in the window or F9 pressed, !Ferry shall open its menu, titled `Ferry`: `Display` (the views, the sorts, Directories first), `File 'name'` or `Selection` (View, Edit, Copy, Move, Copy as, Rename, Delete), `Select` (Select all, Clear selection, Invert, Select by name, Deselect by name), `New directory`, `New file`, `Tools`, `Hotlist`, `Compare`, `Synchronise`, `Same directory`, `Command output`, `Open parent`. | RO |
| FY-R105 | U | !Ferry shall answer Message_HelpRequest for the window with a sentence on the part under the pointer: the active or the far bank, the line, or a key of the bar by its name and words; and for its icon and its viewers. | RO |

### 5.11 Dragging and dropping

| id | pat. | requirement | trace |
|---|---|---|---|
| FY-R110 | E | When a drag with SELECT starts on a row, !Ferry shall drag the chosen objects; dropped on the far bank they shall be copied into its directory (moved with Shift held); dropped on another task's window or icon each shall be given to it by Message_DataLoad, as the Filer does. | RO |
| FY-R111 | E | When Message_DataLoad comes for the window (a drag from the Filer or another application), !Ferry shall copy the file into the directory of the bank it was dropped on, answer with Message_DataLoadAck, and read the bank again. | RO |
| FY-R112 | E | When Message_DataSave comes for the window, !Ferry shall answer with Message_DataSaveAck naming the file in the directory of the bank it was dropped on, as the Filer does, and read the bank again when Message_DataLoad follows. | RO |

### 5.12 For tests

| id | pat. | requirement | trace |
|---|---|---|---|
| FY-R120 | U | !Ferry shall answer the message FerryQuery (&53D50) with FerryReply (&53D51), both a list of texts each ended by a zero byte, so that a test can read what a user sees; the queries are in `ferry.cpp`'s first comment. | — |

## 6. Interfaces

The choices file, `<home>/Choices/Ferry`, one setting a line; a line that
is none of these is kept as it is and ignored:

    left PATH            the left bank's directory (Linux path), written by !Ferry
    right PATH           the right bank's, likewise
    editor COMMAND       F4's command; %f the file in RISC OS form
    type HHH COMMAND     Return's action for type &HHH
    tool TITLE|COMMAND   an entry of the Tools menu
    hot PATH             an entry of the hotlist
    dirsfirst 0|1        directories and applications first (1, the default)

Messages: Message_DataLoad, DataLoadAck, DataSave, DataSaveAck (RISC OS);
the Filer_Action messages of `apps/filer_action/fileraction.h`, and
Message_FilerChanged back from it; Message_HelpRequest and HelpReply;
FerryQuery and FerryReply (FY-R120).

A command (FY-R53) is run by !Ferry's own program, started again as
`!RunImage --cli DIR COMMAND`, which changes to DIR, obeys the command with
`os_cli` and prints its error, if any, on a line beginning `Error: `. It
is a process, not a task.

## 7. Verification

`ferrytest` (`tests/ferrytest.cpp`) starts a wimpd of its own and !Ferry
in it, and drives it as a user does: clicks on the icon bar, the rows and
the key bar, and keys typed, reading what !Ferry shows through FerryQuery
and pictures of the screen. It runs on the Mac and in both boxes. It
checks, by requirement:

| requirement | checked by |
|---|---|
| R01, R02, R03, R04 | the icon on the bar; a click opens the window with the caret; Quit from the icon's menu ends the task |
| R09, R10 | the banks start where the choices say; the choices are written when a bank moves |
| R20, R22, R23, R25 | the path, the summary, the `^` row, the order of names, directories first |
| R07, R08 | the caret in the window; F10 closes it and the task stays |
| R30, R31, R32, R34, R39 | Tab, the cursor keys, Return into a directory and Delete back out, the cursor on the directory left; ^S |
| R35, R36 | a click moves the cursor and makes the bank active; ADJUST selects |
| R37 | the wheel scrolls the bank under the pointer, the cursor kept in it |
| R38 | ^F finds by typing |
| R40 to R43 | Insert, `+` with a wildcard, `-`, ^A, ^Z, ^V |
| R50 to R53, R55, R56 | typing, ^N, ^T, a command run in the bank's directory with its output shown, ^O |
| R60 to R67 | F5 and F6 across, the same directory refused, Copy as to a path typed, Rename, a bad name and a name already there refused, F7, F8 with Y and with N |
| R70 to R73, R75 | F3's viewer in Text, Hex for a binary file, W and H, Escape |
| R85, R87 (boxes) | a Zip file opened as a directory, a file copied out of it, and a directory with directories inside it |
| R87, R130, R131, R133 | `copyout.h`, which does the copying, over an archive of the suite's own making, on the Mac too: directories inside directories, dates, bad names, a link in the way, an object that cannot be read, files there already, a locked file there already |
| R90, R91 | Brief, Object info and Quick view of the far bank's object |
| R94, R95 | the hotlist; Compare's selections |
| R96 | Synchronise after Compare with some objects deselected; again with nothing selected; and with no Compare |
| R100, R101, R102 | the key bar's words, with Shift held; a click on Copy's key |
| R104 | the menu opens on MENU |
| R111 | a file sent by Message_DataLoad is copied into the bank |

Not yet covered by the suite, though the code has them: Shift-Return on an
application (R33), the history
(R58), New file and Edit (R68, R80, R81: they start an editor), the Tools
menu and actions by type (R92, R93: commands run as the line's are,
which the suite checks), choosing from the hotlist (R94), the sorts (R97), the help (R105), a drag out of the window (R110)
and Message_DataSave (R112).

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| FY-R85 to FY-R89 | on the Mac the archive library is not linked (it needs memory below 2 GB), so an archive there is a file; the boxes have it. |
| FY-R96 | Synchronise copies with Filer_Action's Newer option, so a file the far bank has newer is left, as FY-R95 would; but a directory that both banks have is not looked inside. |
| FY-R101 | Alt is not a layer: RISC OS reports a function key with Shift and Ctrl only, and Alt with a letter makes an accented character, so the third layer is Ctrl's. |
| FY-R110 | a drag to another task gives it the objects one Message_DataLoad each, but a drag out of an archive is refused (the Filer copies to a scratch directory first). |
| B5 (an editor of our own) | there is no built-in editor: F4 gives the file to an external one; the viewer is built in. |
| B6 (remote hosts) | only what is mounted is reached: a share that `roslin-shares` has mounted is an ordinary directory. FTP, SFTP and the like are not browsed. |
| B7 (Tree) | there is no tree view. |

## 9. Known limitations

- Every name is shown in RISC OS form, so a Linux name with a `/` swapped
  to `.` is typed back in that form; a typed `.` is refused (FY-R65).
- A command runs in a process, not a task: a command that needs to be a
  Wimp task (one that opens a window itself) is started through
  `Wimp_StartTask` by `os_cli` as it would be from a task window.
- The banks read a directory whole; a directory of tens of thousands of
  objects takes a moment to read and sort.

## 10. Related documents

- apps/filer_action/fileraction.h: the Filer_Action messages.
- libriscos/riscos_os.h: types, names, running objects.
- libriscos/riscos_archive.h: archives as directories.
- docs/COMMANDS.md: the commands the line runs.
