# M04 Help, StrongHelp and the manuals

This component gives the desktop its help. It has three parts. `!Help` is a Wimp [task](../glossary.md#t) that shows help on whatever the pointer is over, by RISC OS's interactive help protocol. `!StrongHlp` is a viewer for StrongHelp manuals, which are hypertext files of [file type](../glossary.md#f) &3D6. It is built from [BOX](../glossary.md#b)'s StrongHelp, which is written in C. `!Manuals` is an [application directory](../glossary.md#a) of manuals that a build tool, `tools/mkmanuals.py`, makes from ROSLIN's own tables and pages, from BOX's manuals and from RISC OS 5.30's own manuals. A second tool, `tools/mkapphelp.py`, corrects the manuals that `!StrongED` and `!StrongHlp` hold themselves.

## 1. Purpose

The component answers two questions that a user of the desktop asks.

- "What is this?" `!Help` asks the owner of the window, icon or menu under the pointer for a short text, and shows it.
- "What does this word mean?" StrongHelp finds a page about a word, such as a `*` command, a [SWI](../glossary.md#s) or a BBC BASIC keyword, in the installed manuals. StrongED is a RISC OS text editor that ROSLIN carries. Its F1 key asks StrongHelp for the word at the [caret](../glossary.md#c).

The manuals describe ROSLIN as it is built. The `*` commands manual is made from the command table that libriscos uses, and the SWIs manual from libriscos's SWI tables. The BASIC keywords manual is checked against BBC BASIC's keyword table, which `basictab.h` holds. The build stops when a manual names a command that ROSLIN lacks, or when one of ROSLIN's own pages has a dead link.

The sources are:

- `apps/help/help.cpp` and `apps/help/!Sprites,ff9`: the `!Help` task.
- `apps/stronghelp/`: ROSLIN's `!Run` and `!Boot` for `!StrongHlp`, and `roslin_args.c`.
- `tools/stronghelp-stage.py`: the staging of BOX's StrongHelp C sources.
- `apps/manuals/`: `!Manuals`' `!Boot` and `!Run`, the BASIC keyword texts, the corrections to BOX's manuals, ROSLIN's own pages, and the corrections to the applications' own manuals (`apphelp.py` and `apppages/`).
- `tools/mkmanuals.py`: the manual maker.
- `tools/mkapphelp.py`: the corrector of the applications' own manuals.
- `tools/stronged-modes.py`: the edits to StrongED's help paths.

## 2. Context

`!Help` is an ordinary task. It uses [Declaritive](../key/K13-declaritive.md) for its window and [libriscos's Wimp client](../key/K03-libriscos-wimp.md) for the pointer and the messages. [wimpd](../key/K01-wimpd.md) routes each request to the task that owns the window and returns it to `!Help` if nobody answers. Any task can answer. Declaritive answers for every program that declares `help` texts, among them [Appearance](M02-appearance-display.md). The [Filer](../key/K18-filer.md), the [Task Manager](M01-desktop-tasks.md), the [icon bar gadgets](M13-gadgets.md) (through `apps/barkit/barkit.h`) and StrongHelp answer for themselves.

StrongHelp is a RISC OS C program. It runs in a [32-bit-clean process](../glossary.md#t), as [HLD-R15](../01-high-level-design.md#33-programs) requires, and calls SWIs through the [register layer](../key/K05-swi-layer.md). StrongED, one of [RISC OS's applications](M10-riscos-apps.md), sends it words to look up.

```mermaid
flowchart LR
    Pointer["Pointer position"] --> Help["!Help task"]
    Help -- "HelpRequest &502" --> Wimpd["wimpd"]
    Wimpd -- "routed to owner" --> Owner["Owning task"]
    Owner -- "HelpReply &503" --> Help
    Help --> Decl["Declaritive window"]
    StrongED["StrongED F1"] -- "Help_Word &43B00" --> SH["!StrongHlp"]
    Filer["Filer double-click"] -- "Alias run type &3D6" --> SH
    SH -- "scans Helpdata$Dir" --> Manuals["!Manuals Root"]
    Make["tools/mkmanuals.py"] --> Manuals
```

At build time, `tools/mkmanuals.py` reads several sources.

```mermaid
flowchart TD
    Cmds["commands.tab from Commands -table"] --> MK["tools/mkmanuals.py"]
    Swis["libriscos SWI tables"] --> MK
    Keys["apps/manuals/basic-keywords.tab"] --> MK
    Tab["basictab.h from out/gen/stronged"] --> MK
    Own["apps/manuals/pages"] --> MK
    Box["BOX docs/manuals, read only"] --> MK
    Staged["apps/manuals/staged.py"] --> MK
    Ros["RISC OS 5.30 manuals, read only"] --> MK
    MK --> Root["out/gen/manuals/Root"]
    MK --> Reports["manuals.tab, links.txt, riscos-links.txt"]
    Root --> App["!Manuals/Root in sys/Apps"]
```

## 3. Behaviour

### 3.1 Terms

- **Interactive help.** RISC OS's protocol by which `!Help` sends Message_HelpRequest (&502) to the owner of what is under the pointer, and the owner answers with Message_HelpReply (&503) carrying a text.
- **Recorded message.** A message sent with reason 18. If no task answers it, wimpd returns it to the sender as reason 19 (`WR_MESSAGE_ACK`), which is called a bounce. See the [glossary](../glossary.md) and [the Wimp protocol](../key/K02-wimp-protocol.md).
- **Furniture.** The parts of a window's frame. `Wimp_GetPointerInfo` reports them as negative icon numbers, from -2 (the back icon) to -14 (the iconise icon).
- **StrongHelp manual.** A file of type &3D6 (`StrHelp`) that holds a tree of pages in StrongHelp's markup. Its format is in [section 6.4](#64-the-manual-file-format).
- **Redirection.** An empty manual entry named `word>Page`, which sends a lookup of `word` to `Page`.
- **HelpPath.** A StrongED mode's comma-separated list of manual names that F1 searches in order. A trailing comma means "then every other manual".
- **Staged manual.** One of BOX's manuals that ROSLIN carries, with the corrections that `apps/manuals/staged.py` lists.

### 3.2 !Help starting

1. `main()` calls `decl_initialise()` with the task name `Help`.
2. It loads its sprites from `!Sprites,ff9` in the directory of `argv[0]` with `wimp_icon_sprites()`.
3. It calls `decl_create()` with the specification that `spec()` returns. The window `help`, titled `Help`, is not resizable. Its specification asks Declaritive for a tick, which is a timed event that Declaritive makes from [null events](../glossary.md#n), 10 times a second. The window holds one text area, `text`, of 5 rows and 760 [OS units](../glossary.md#o). The [icon bar](../glossary.md#i) icon uses the [sprite](../glossary.md#s) `!help` and has a menu of Suspend and Quit. A click of SELECT, the left mouse button, on the icon opens the window. The menu opens on MENU, the middle button. Every part carries its own `help` text, which Declaritive answers with.
4. The window opens at once, unless the first argument is `--closed`.
5. The main loop calls `wimp_poll()` when null events are masked or no idle time is set, and `wimp_poll_idle()` otherwise. The mask and the idle time come from the last `decl_dispatch()` result.

The loop polls the Wimp itself, rather than through `decl_poll()`, so that it sees the help messages before Declaritive does. `!Help` handles three kinds of event itself and does not pass them to `decl_dispatch()`:

- a HelpReply whose `your_ref` matches the outstanding reference;
- a HelpEnable;
- a bounced HelpRequest.

Every other event, including a HelpReply that does not match, is passed on.

### 3.3 Looking at the pointer

On every Declaritive tick, `look()` runs.

1. If `!Help` is suspended, it does nothing.
2. It reads the pointer with `wimp_get_pointer_info()`. If that fails, it does nothing.
3. If the pointer block is byte for byte the same as at the last look, it does nothing. A change of position, window, icon or buttons counts as a change.
4. It records the block and clears the outstanding reference and the icon's owner.
5. If the pointer is over a window's furniture (a window handle above 0 that is not a menu, and an icon from -2 to -14), it shows `!Help`'s own text for that part and stops.
6. If the pointer is over the desktop's background (window -1), it clears the text and stops.
7. Otherwise it builds a HelpRequest of 40 bytes: the 20-byte header and five words, the pointer's x and y, the buttons, the window handle and the icon handle. Over the icon bar (window -2) it finds the icon's task in the [mirror](../glossary.md)'s icon bar table and keeps it as the owner.
8. It sends the request as a recorded message with `wimp_send_message_to_window()`. For the icon bar, that function looks up the icon's task in the mirror itself and sends the message to that task. It fails when no task owns the icon. If the send fails, `!Help` clears the text. Otherwise it keeps the message's `my_ref` as the outstanding reference.

An open menu is reported by the Wimp as a window with a menu handle (`WD_MENU_HANDLE`, `0x7E000000` and the next 7 values), and an entry as an icon. wimpd delivers a request for a menu to the menu's owner. When a request about one of a task's windows arrives with icon -1, the receiving task's libriscos fills in the number of the icon under the pointer before the task sees the message, because `!Help` cannot know another task's icons. See [the Wimp client](../key/K03-libriscos-wimp.md).

```mermaid
sequenceDiagram
    participant H as !Help
    participant W as wimpd
    participant T as Owning task
    H->>W: HelpRequest &502, recorded
    W->>T: HelpRequest
    alt The task replies
        T->>W: HelpReply &503, your_ref = my_ref
        W->>H: HelpReply
        H->>H: expand() and show()
    else Nobody replies
        W->>H: bounce, reason 19
        H->>H: unanswered()
    end
```

### 3.4 Replies and bounces

- A HelpReply is shown only when its `your_ref` equals the outstanding reference. A reply to an older request is not shown, and goes on to `decl_dispatch()`. The text is read up to the first zero byte or the end of the message data, whichever comes first. It is expanded as [section 3.5](#35-expanding-a-help-text) describes and then shown.
- A bounced HelpRequest whose `my_ref` equals the outstanding reference calls `unanswered()`. If the request was about an icon bar icon and `taskmanager_task_name_from_handle()` gives the owner's name, the text is "This is the *name* icon.", for example "This is the Filer icon.". Otherwise the text is cleared.
- `show()` changes the text area, through `decl_set()`, only when the text differs from what is shown.

Only one request is outstanding at a time. Each new look clears the reference, so a reply that arrives after the pointer has moved is not shown.

### 3.5 Expanding a help text

`expand()` treats the text in two passes.

The first pass, `gstrans()`, does the part of RISC OS's [GSTrans](../glossary.md#g) string translation that help texts use.

| Input | Result |
|---|---|
| `\|X`, with X from `@` to character 126 | The control character X AND 31, so `\|M` is a new line |
| `\|\|` | A bar |
| `\|"` | A double quote |
| `\|?` | Character 127 |
| `\|!` | Sets the top bit of the next character |
| `\|` followed by any other character | That character |
| `<n>`, where n is a number in C notation | The character with that code |
| `<Var>` | The value of the [system variable](../glossary.md#s) `Var`, read with `os_read_var()` into 256 bytes. An unset variable gives nothing. |
| `<` with no `>` after it, or with a space before the `>` | A literal `<` |

A carriage return or a line feed becomes a newline. Every other control character is dropped.

The second pass replaces `!Help`'s tokens.

| Token | Text |
|---|---|
| `\S` | "Click SELECT to " |
| `\A` | "Click ADJUST to " |
| `\R` | "Move the pointer right to " |
| `\T` | "This is the " |
| `\G` | "This option is greyed out because " |
| `\W` | "This window is " |
| `\D` | "Drag SELECT to " |
| `\d` | "Drag ADJUST to " |
| `\w` | "window" |
| `\s` | "SELECT" |
| `\a` | "ADJUST" |
| `\\` | A backslash |

A backslash followed by any other character gives that character alone. Trailing newlines and spaces are removed. When a text goes into the Declaritive specification, `json()` escapes quotes and backslashes, writes a newline as `\n` and turns every other control character into a space.

### 3.6 Suspending and resuming

`!Help` has two states.

```mermaid
stateDiagram-v2
    [*] --> On
    On --> Suspended : Suspend chosen, or HelpEnable bit 0 set
    Suspended --> On : Suspend chosen, or HelpEnable bit 0 clear
    On --> [*] : Quit
    Suspended --> [*] : Quit
```

While suspended, `!Help` sends no requests, its icon is the sprite `lo!help` and the Suspend item is ticked. The Suspend item toggles the state. Message_HelpEnable (&504) sets the state from bit 0 of its first data word: set means suspended and clear means on. Bit 1 asks for the settings to be read again, and `!Help` ignores it because it has no settings.

`set_on()` changes the state as follows.

1. If the state is unchanged, it returns.
2. It records the new state and forgets the last look and the outstanding reference. Going off also forgets the shown text.
3. It reads the window's state, deletes the Declaritive window and creates it again from `spec()`, because the sprite and the tick are part of the specification.
4. If the window was open, it opens it again at its old visible area and scroll offsets, in front of every other window.

The Quit item and Declaritive's quit event end the loop. `main()` then calls `decl_closedown()`.

### 3.7 Opening a manual

1. When the Filer first sees `!StrongHlp`, it runs its [`!Boot`](../glossary.md#b), an [Obey file](../glossary.md#o). That sets `StrongHelp$BootDir`, the icon sprites, `File$Type_3D6` (`StrHelp`) and `Alias$@RunType_3D6`. The last is the [run type](../glossary.md#a) of &3D6: the command that runs a file of that type when it is double-clicked.
2. A double-click on a file of type &3D6 runs `!StrongHlp.!Run` with the file's Linux path.
3. [`!Run`](../glossary.md#r) sets the application's variables, obeys `StartUp.AppVars` and `StartUp.Commands`, and runs `!RunImage` with the same arguments.
4. `main()` first calls `sh_roslin_args()`. Each argument that starts with `/` is replaced by its canonical RISC OS name from `ro_canonical_name()`, for example `HostFS::Home.$.Manual` for `/home/x/Manual,3d6`. See [RISC OS names on Linux files](../01-high-level-design.md#112-risc-os-names-on-linux-files).
5. StrongHelp treats an argument that contains `.` or `:` and no `,` as a manual's file, and anything else as manual names. It opens the manual's `!Root` page.
6. The process looks for another task named `StrongHelp` with `TaskManager_EnumerateTasks`. If it finds one, it sends that task the request as an unrecorded Help_Word message (reason 17), then calls `Wimp_CloseDown` and exits.

StrongED, PipeDream and Fireworkz link `roslin_args.c` too, for the same reason.

### 3.8 Looking up a word

```mermaid
sequenceDiagram
    participant E as StrongED
    participant W as wimpd
    participant S as StrongHelp
    E->>W: Help_Word &43B00, HelpPath and word
    alt StrongHelp is running
        W->>S: Help_Word
        S->>E: acknowledge, reason 19
        S->>S: manual_paths() and look_in()
        opt Word not found
            S->>E: Help_NotFound &43B01, recorded
        end
    else No StrongHelp
        W->>E: bounce
        E->>E: run !Run -lookup word
    end
```

1. StrongED takes the word at the caret. It writes each of the reserved characters `! [ ] \ < > . $ % & ? # :` as `!xHH`, so `CHR$` becomes `CHR!x24`. It broadcasts Help_Word as a recorded message, with the text `Help_Word` *path* *word*, where *path* is the mode's HelpPath. An empty path is left out.
2. StrongHelp reads the text at data offset 0 into a buffer of 236 bytes, and the first control character ends it. The word is the text after the last space, and the path is what lies between the first space and the word. It acknowledges a message from another task, so that the sender knows StrongHelp is running.
3. `manual_paths()` makes the list of manuals to try. A path that contains `.` or `:` and no `,` is one manual's file, and is the only entry. Otherwise it rescans `Helpdata$Dir` and lists the named manuals in order, without regard to case. The name `StrongHelp` stands for StrongHelp's own manual in `StrongHelpRes:`. A path that is empty or ends in a comma adds every other installed manual and every manual opened from a file. At most 128 manuals are listed.
4. `look_in()` tries each manual in turn and opens the first page that matches.
5. If no manual has the word and the request came from a task, StrongHelp sends Help_NotFound back as a recorded message. If that bounces, it reports error `Err05`, "No help found on" the word. A lookup that came from the command line reports `Err05` at once.
6. If StrongHelp is not running, StrongED's broadcast bounces. StrongED then reads `StrongHelp$Dir`, or `StrongHelp$BootDir` if that is unset, with `OS_ReadVarVal`. It starts `Run <StrongHelp$Dir>.!Run -lookup` *path* *word*, naming whichever variable is set, with `Wimp_StartTask`. If neither is set, it reports "StrongHelp is not available: it has not been seen by the Filer."

A text that starts `Help_Search` opens StrongHelp's Search window and searches for the word instead.

Inside one manual, a word is matched by these rules in turn, without regard to case. `tools/mkmanuals.py` has a Python copy of them, `lookup_in()`, which it uses to test links.

1. An entry with the word's name. A directory of that name stands for its `!Root` page, and the lookup fails if it has none. The Python copy also accepts a name with a `,xxx` type suffix, because the trees that the tool reads from disc keep the suffix.
2. A redirection `word>target` in the directory, which restarts the lookup at `target` from the manual's root.
3. A prefix directory whose name starts the word, longest first. The rest of the word is looked up inside it, so `OS_File` is found as `File` in `OS_`.
4. A letter directory named `[a]`, `[a-f]`, `[-f]` or `[f-]` whose range holds the word's first letter.

The rules nest to a depth of 16, and one lookup visits at most 5000 directories. A word that contains `.` names a page inside directories. StrongHelp finds each part before the last `.` as a directory by the same rules, and looks the last part up inside it. The Python copy finds those directories by their exact names only, without regard to case.

### 3.9 Making the manuals

`make` runs `tools/mkmanuals.py` through the Makefile's `MAN_MAKE` recipe.

1. The host's `taskwindow` runs `*Commands -table` and writes `out/gen/manuals/commands.tab`. See [TaskWindow and Throwback](M05-taskwindow-throwback.md) and [the OS layer](../key/K04-libriscos-os.md).
2. The tool imports `apps/manuals/staged.py` and checks that its manuals are the ones the Makefile's `MAN_STAGED` names.
3. It makes **StarCmds**, a page for each command in the table and for no other. Each page gives the syntax, the help text and the command's group, kind and origin. It gives the `OS_ReadArgs` template too, unless the template is `-` (a command that reads its text whole) or empty (a command with no arguments). The root page lists the commands by group.
4. It reads those of RISC OS 5.30's thirteen manuals that are there. They are [private inputs](../glossary.md#p), so a checkout may lack them. The tool then prints how many it has and makes `!Manuals` without the others.
5. It makes **SWIs** from the SWI table entries in `libriscos/*.c` and `libriscos/*.cpp`, as `tools/swis-table.py` reads them. Only the tables of files directly in `libriscos/` count, so a program's own SWIs are left out. When two tables give the same SWI, the entry whose handler answers it in full is kept. Each page sits in a directory named after the SWI's module prefix, such as `OS_`. It gives the number, the registers read and written, whether the handler answers the SWI in full or in part, and the source file. Where the handler notes what it leaves out, the page lists those notes. It links to the SWI's page in the first of RISC OS's manuals OS, Wimp, VDU, InetSocket, InetSWIs, MiscSWIs, Toolbox, GPIO and VCache that has one.
6. It makes **BASICKeys** from the pages in `apps/manuals/pages/BASICKeys` and from `apps/manuals/basic-keywords.tab`. The keyword table is `out/gen/stronged/basictab.h`, StrongED's header, which is generated from the keyword table in RISC OS's BBC BASIC source. Every keyword in it must have a line, and no line may name another word. Each page links to its "see also" keywords, and to the keyword's page in RISC OS's `Basic` manual where that manual has one. Where F1's spelling of a keyword differs from the keyword, a redirection is added, for example `CHR!x24>CHR$`. An index page lists every keyword in 6 columns.
7. It reads **ROSLIN**, the introduction, **Tk** and **Lisp** from the folders of those names in `apps/manuals/pages`.
8. It stages each of BOX's ten carried manuals with `stage()`, as [section 6.3](#63-the-staged-manuals) describes.
9. It checks that no made manual's name equals one of RISC OS's names without regard to case.
10. For each made manual it checks for `!Root`, runs `fix_links()` and runs `check_commands()`.
11. It deletes files in `Root` that it does not make, then writes each manual whose bytes have changed. RISC OS's manuals are written as their original bytes.
12. It writes `manuals.tab`, `links.txt`, `riscos-links.txt` and a text copy of every made page under `pages/`.
13. It prints one line with the number of manuals, pages and bytes. With `--list` it also prints `manuals.tab`, the counts of unresolved links and the BBC BASIC keywords that have no page in RISC OS's `Basic` manual.

`fix_links()` treats the made manuals as follows.

- In a staged manual, a link to `BOXCmds`, `Basic`, `OS`, `Wimp`, `MiscSWIs`, `Toolbox`, `InetSWIs` or `VDU` goes to `StarCmds`, `BASICKeys` or `SWIs` instead when that manual has the page.
- A link with no target in a staged manual becomes plain text and is listed in `links.txt`. A "Related manuals" or "See also" line keeps only its live links, and is dropped if none is left.
- A link with no target in one of ROSLIN's own manuals stops the build. A link into one of RISC OS's manuals that is not there becomes plain text instead, and the tool prints how many there were.

`check_commands()` finds each `\*Name` in a page. The name must be in the command table, or be an alias set with `Alias$Name` in a file under `apps/` (outside `apps/vendor` and `apps/manuals`), or be on the manual's allow list in `staged.py`. Otherwise the build stops.

Deleting stale files first matters on a disc that ignores case: an old `BASIC,3d6` would otherwise be the file that `Basic,3d6` is written into.

### 3.10 Installing the manuals

The rule for `out/<arch>/!Manuals/!Boot,feb` removes the directory, copies every `,3d6` file from `out/gen/manuals/Root` into `Root/`, copies `!Run`, makes the sprites with `tools/appicons.py` and copies `!Boot` last. The same manuals serve both processors.

The rule for `out/<arch>/!StrongHlp/!RunImage` compiles the staged sources, `apps/stronghelp/roslin_args.c` and `libriscos/lowmem.c`, and links them statically with DrawFile, Draw, RISC OS's C library, JPEG and libriscos. It copies ROSLIN's `!Run` and these of StrongHelp 2.90's files: `!Sprites`, `!Sprites22`, `!Configure`, `DrawWrap`, `MDirWrap`, `Pointers`, `StartUp.AppVars`, `StartUp.Commands`, and `Messages`, `Templates`, the `StrongHelp` manual and the `Menu` manual from `Resources.UK`.

`tools/build-image.sh` puts `!Manuals` and `!StrongHlp` in `sys/Apps` and `!Help` in `sys/bin`. The image mounts `sys` as `/roslin`, so these are `/roslin/Apps` and `/roslin/bin`. See [build, packaging and test](../key/K20-build-test.md).

`!Manuals`' `!Boot` sets `Helpdata$Dir` to its own `Root` when the variable is unset. Its `!Run` sets the variable in any case and opens the directory in the Filer.

### 3.11 F1 paths in StrongED

`tools/stronged-modes.py` edits the `HelpPath` of StrongED's modes so that ROSLIN's manuals come before RISC OS's. Its `HELPPATHS` table gives each mode's prefix.

| Modes | Prefix put first |
|---|---|
| BASIC | `BASICKeys,SWIs,StarCmds,RosBas,` |
| AppBasic, BasAsm, Basalt, DrWimp, WimpWorks | `BASICKeys,SWIs,` |
| C, C++, AspicScript, JavaScript, Message, Dump, AppLua, ASM, ExtASM, ObjAsm | `SWIs,` |

The Mojo mode gets `HelpPath Mojo,`. The Obey mode uses `StarCmds` already. The same tool also adds GraphTask entries to the BASIC and Mojo menus and gives those two modes Run permission in StrongED's `ModeLock` file. [RISC OS's applications](M10-riscos-apps.md) describes those changes. After the edits, the tool checks every mode. A mode whose path names `OS` or `Wimp` without `SWIs` before it, or `Basic` without `BASICKeys` before it, stops the build.

### 3.12 The applications' own manuals

StrongED, its BASIC mode and StrongHelp each hold a manual of their own, which describes their ARM programs. `tools/mkapphelp.py` reads each one from the application's release, corrects it as `apps/manuals/apphelp.py` says, and writes it over the copy in the built application.

| Name | Manual |
|---|---|
| `StrongED` | `!StrongED.Resources.UK.StrongED` |
| `BASIC` | `!StrongED.Defaults.Modes.BASIC.Resources.UK.BASIC` |
| `StrongHelp` | `!StrongHlp.Resources.UK.StrongHelp` |

1. A page of ROSLIN's own from `apps/manuals/apppages/<Name>`, `OnROSLIN`, joins the manual, and the first page gets a link to it.
2. A note that starts "On ROSLIN:" goes under the heading of each page that describes something ROSLIN's program does not do.
3. The tool checks ROSLIN's own words. Every link has its page, in the manual or in one that `!Manuals` holds. Every `*` command is in the command table or is an application's alias. No word is set in a style by mistake.

Every change must apply, or the build stops. The rest of each manual is as its authors wrote it, and is not checked.

## 4. Requirements

- **M04-R01** `!Help` shall look at the pointer on each Declaritive tick, at 10 ticks a second, while it is not suspended.
- **M04-R02** `!Help` shall send a HelpRequest only when the pointer block differs from the one at its previous look.
- **M04-R03** `!Help` shall send each HelpRequest as a recorded message of 40 bytes whose data are the pointer's x, y, buttons, window handle and icon handle.
- **M04-R04** `!Help` shall show its own text, and send no request, when the pointer is over a window's furniture icon from -2 to -14.
- **M04-R05** `!Help` shall clear its text, and send no request, when the pointer is over the desktop's background.
- **M04-R06** `!Help` shall show a HelpReply only when its `your_ref` equals the `my_ref` of the latest request.
- **M04-R07** `!Help` shall show "This is the *name* icon." when a request about an icon bar icon bounces and the owning task's name is known.
- **M04-R08** `!Help` shall clear its text when any other request bounces or cannot be sent.
- **M04-R09** `!Help` shall expand a help text by its GSTrans subset and then by the twelve tokens listed in [section 3.5](#35-expanding-a-help-text).
- **M04-R10** `!Help` shall read no more of a HelpReply's text than the message data holds.
- **M04-R11** `!Help` shall stop sending requests while bit 0 of a HelpEnable's data is set, and shall go on when a HelpEnable arrives with the bit clear.
- **M04-R12** `!Help` shall show the sprite `lo!help` and tick its Suspend item while it is suspended.
- **M04-R13** `sh_roslin_args()` shall replace each argument that starts with `/` by its canonical RISC OS name.
- **M04-R14** A second StrongHelp process shall pass its request to the running StrongHelp task and close down.
- **M04-R15** StrongHelp shall send Help_NotFound to a task whose Help_Word it cannot satisfy, and report `Err05` if that message bounces.
- **M04-R16** StrongHelp shall find installed manuals by scanning `Helpdata$Dir` and its directories to 8 levels below it.
- **M04-R17** `!Manuals`' `!Boot` shall set `Helpdata$Dir` to its `Root` directory when the variable is unset.
- **M04-R18** StarCmds shall have a page for each command of the command table and for no other.
- **M04-R19** The build shall stop when a keyword of the table in `basictab.h` has no line in `basic-keywords.tab` or a line names no keyword.
- **M04-R20** The build shall stop when a link in one of ROSLIN's own manuals has no target.
- **M04-R21** The build shall stop when a page names a `*` command that is not in the command table, not an application's alias and not on the manual's allow list.
- **M04-R22** The build shall stop when a correction in `staged.py` does not apply.
- **M04-R23** The build shall stop when a made manual's name equals the name of one of RISC OS's manuals that it reads, without regard to case. It shall go on without a manual of RISC OS's that is missing, and say so.
- **M04-R24** RISC OS's manuals shall be installed byte for byte as read.
- **M04-R25** `tools/mkmanuals.py` shall give every entry it writes the same date, so that the same pages give the same bytes.
- **M04-R26** Every StrongED mode whose HelpPath names `OS`, `Wimp` or `Basic` shall name ROSLIN's `SWIs` or `BASICKeys` before it.
- **M04-R27** The build shall stop when a correction in `apphelp.py` does not apply.

## 5. Interfaces

### 5.1 Provided

| Interface | Kind | Description |
|---|---|---|
| `help [--closed]` | Program | The `!Help` task, Wimp task name `Help`. Installed as `/roslin/bin/!Help/!RunImage`. |
| Message_HelpRequest &502 | Wimp message, sent | 40 bytes, recorded, to the owner of the window or icon under the pointer. |
| Message_HelpReply &503 | Wimp message, received | The text at data offset 0, which need not end in a zero byte. |
| Message_HelpEnable &504 | Wimp message, received | Bit 0 of the first data word suspends `!Help`. Bit 1 is ignored. |
| `!RunImage [-ping \| -lookup [path] word \| -install path \| -create file \| manual]` | Program | StrongHelp, Wimp task name `StrongHelp`. `-ping` only sets `tmp$running` to `true` or `false` and exits. `-install` opens the manual's `!Root`. `-create` is accepted and does nothing. |
| Help_Word &43B00 | Wimp message, received | `Help_Word [path] word` or `Help_Search [path] word` at data offset 0. |
| Help_NotFound &43B01 | Wimp message, sent | StrongHelp's not-found answer to the sender of a Help_Word. |
| File type &3D6 `StrHelp` | File type | A StrongHelp manual. Run by `Alias$@RunType_3D6`. |
| `sh_roslin_args(int argc, char **argv)` | C function | `apps/stronghelp/roslin_args.c`. Linked into StrongHelp, StrongED, PipeDream and Fireworkz. |
| `!Manuals` | Application directory | `/roslin/Apps/!Manuals`, holding `!Boot`, `!Run`, `!Sprites` and `Root/<Name>,3d6`. |
| `mkmanuals.py --commands TABLE --keywords BASICTAB.H --box DIR --riscos DIR --out DIR [--staged "A B"] [--list]` | Build tool | Makes the manuals and the reports. |
| `mkapphelp.py --commands TABLE --manuals ROOT NAME FROM APP` | Build tool | Corrects the manual NAME of the release FROM and writes it into the application APP. |
| `make manuals` | Make target | Makes the manuals again whatever has changed. |

The StrongHelp icon bar icon responds to SELECT by opening the manuals' menu page, and with Shift by opening `Helpdata$Dir` in the Filer. ADJUST opens the history, and with Shift the Search window. StrongHelp answers HelpRequests for its own windows from the `Hib` (icon bar) and `Hhp` tokens of its Messages file, with a text of at most 200 characters.

### 5.2 Used

| From | What is used |
|---|---|
| [Declaritive](../key/K13-declaritive.md) | `decl_initialise()`, `decl_create()`, `decl_set()`, `decl_open()`, `decl_delete()`, `decl_dispatch()`, `decl_closedown()`, and its own answers to HelpRequests from `help` fields. |
| [The Wimp client](../key/K03-libriscos-wimp.md) | `wimp_poll()`, `wimp_poll_idle()`, `wimp_get_pointer_info()`, `wimp_send_message_to_window()`, `wimp_get_window_state()`, `wimp_open_window()`, `wimp_icon_sprites()` and `wimp_mirror()`. |
| [The Wimp protocol](../key/K02-wimp-protocol.md) | The message numbers, the menu window handles and the bounce of recorded messages. |
| [wimpd](../key/K01-wimpd.md) | Routing of messages to a window's owner and of menu requests to the menu's owner. |
| [The OS layer](../key/K04-libriscos-os.md) | `os_read_var()`, `ro_canonical_name()`, Obey files, run types, `Filer_OpenDir` and the `*Commands -table` output. |
| [The SWI layer](../key/K05-swi-layer.md) | The 32-bit-clean process (`libriscos/lowmem.c`) for StrongHelp, and libriscos's SWI tables as the source of the SWIs manual. |
| [The Wimp and VDU on RISC OS blocks](../key/K06-swi-wimp-vdu.md) | The Wimp SWIs that StrongHelp calls. |
| [Graphics SWIs](../key/K07-swi-graphics.md) | DrawFile, Draw, JPEG and sprites, linked into StrongHelp for drawing pages. |
| [System SWIs](../key/K08-swi-system.md) | `TaskManager_EnumerateTasks`, `taskmanager_task_name_from_handle()`, `OS_GBPB` 10, `OS_File` 17 and MessageTrans. |
| [RISC_OSLib](../key/K09-risc-oslib.md) | The staged headers `swinames.h` and `rl_names.h` in StrongHelp's compiler flags. |
| [BBC BASIC](../key/K15-bbc-basic.md) | BBC BASIC's keyword table, as `basictab.h`. StrongED's `genbasictab.py` generates that header from RISC OS's BASIC source, and `tools/stronged-stage.py` stages it in `out/gen/stronged`. |
| [The Filer](../key/K18-filer.md) | Running `!Boot` files and running files by type. |
| [RISC OS's applications](M10-riscos-apps.md) | StrongED's F1 and its modes. |
| [TaskWindow and Throwback](M05-taskwindow-throwback.md) | The host `taskwindow` program that prints the command table at build time. |
| BOX | StrongHelp's C sources and StrongHelp 2.90's data files, StrongED's `wimp.c` and `msgfile.c`, BOX's `docs/manuals` and RISC OS 5.30's manuals, all read only. |

## 6. Configuration and files

### 6.1 System variables

| Variable | Set by | Meaning |
|---|---|---|
| `Helpdata$Dir` | `!Manuals`' `!Boot` (if unset) and `!Run` | The directory StrongHelp scans for installed manuals. |
| `StrongHelp$Dir` | `!StrongHlp.!Run` | The application directory. |
| `StrongHelp$BootDir` | `!StrongHlp.!Boot` | The application directory, known before StrongHelp has run. StrongED's F1 uses it. |
| `StrongHelp$Path` | `!StrongHlp.!Run` | `<Choices$Write>.StrongHelp.,<StrongHelp$Dir>.`, so that the configuration that the menu's Choices... copies to `Choices.StrongHelp` is read before the application's own. |
| `StrongHelpRes$Path` | `!StrongHlp.!Run` | `<StrongHelp$Dir>.Resources.UK.` |
| `StrongHelp$Debug` | The user | The name of a file for StrongHelp's debug log. |
| `File$Type_3D6` | Both `!Boot` and `!Run` | `StrHelp`. |
| `Alias$@RunType_3D6` | Both `!Boot` and `!Run` | `Run <dir>.!Run %*0`. |

ROSLIN's `!Run` for `!StrongHlp` leaves out three steps of StrongHelp 2.90's `!Run`. It names the UK resources directly instead of using ResFind. It does not load AddPtr, because the program has its own pointers. It does not check for DrawFile, because DrawFile is linked into the program.

### 6.2 Build variables and files

| Name | Where | Meaning |
|---|---|---|
| `SH_PORTS` | `Makefile` | BOX's `rosgd/ports` directory. |
| `SH_APP`, `SH_GEN`, `SH_CFLAGS` | `Makefile` | StrongHelp 2.90's application, the staged sources in `out/gen/stronghelp`, and the compiler flags. The flags rename StrongHelp's `main()` to `ro_main()`, which `libriscos/lowmem.c` calls once it has set up the 32-bit-clean process, and set the task name `StrongHelp`. |
| `MAN_BOX`, `MAN_ROS`, `MAN_ROS_NAMES` | `Makefile` | BOX's manuals, RISC OS's manuals and their thirteen names. |
| `MAN_STAGED` | `Makefile` | The ten carried manuals, which must match `staged.py`. |
| `MAN_GEN` | `Makefile` | `out/gen/manuals`. |
| `STAMP_UNIX` | `tools/mkmanuals.py` | 1794787200, 16 November 2026 at 00:00 UTC, the date of every entry. |
| `RISCOS`, `RISCOS_SWIS`, `STANDS_FOR` | `tools/mkmanuals.py` | RISC OS's manual names, their search order for SWI pages, and the redirection of links in staged manuals. |
| `STAGED` | `apps/manuals/staged.py` | The corrections to BOX's manuals. |
| `HELP` | `apps/manuals/apphelp.py` | The corrections to the applications' own manuals. |
| `HELPPATHS` | `tools/stronged-modes.py` | The prefix for each StrongED mode's HelpPath. |

`tools/stronghelp-stage.py` copies StrongHelp's C files from BOX into `out/gen/stronghelp` and applies three patches. Two declare the pointer fields of StrongED's `wimp.h` (the indirected text and validation, and the sprite area) as `__ptr32 __uptr`. The third calls `sh_roslin_args()` at the start of `main()`. Each patch must match exactly once, or the tool exits.

The made manuals are listed in this table.

| Manual | Source |
|---|---|
| StarCmds | The command table from `libriscos/commands.cpp` |
| SWIs | libriscos's SWI tables |
| BASICKeys | `apps/manuals/basic-keywords.tab`, checked against `basictab.h` |
| ROSLIN | `apps/manuals/pages/ROSLIN`, which has pages on getting help, places, the applications, languages, the services, the keyring, the hardware key, the firewall and what RISC OS has and ROSLIN lacks |
| Tk | `apps/manuals/pages/Tk`: running a script, the mouse, windows, menus, dialogues, the clipboard, fonts, the look, the demos, limits, C, Python, Lua, Mojo, `!TkApp`, `!Wish` and `!Weather` ([Tk](M18-tk.md)) |
| Lisp | `apps/manuals/pages/Lisp`: running a program, files, packages, applications and limits |
| RosBas, Mojo, Synth, FasterBASIC, BCPL, Modula2, Forth, Scheme, Smalltalk, Tcl | BOX's `docs/manuals`, staged |
| Assembly, Basic, FloatingPt, GPIO, InetSWIs, InetSocket, MiscSWIs, OS, SH-RefMan, Toolbox, VCache, VDU, Wimp | RISC OS 5.30, unchanged |

### 6.3 The staged manuals

Each entry of `STAGED` in `apps/manuals/staged.py` names one of BOX's manuals. It has these fields, each of them optional.

- `drop` lists the pages to leave out. Each of them must exist.
- `subs` lists changes as (page, old text, new text). The page `*` means every page. Each old text must be found.
- `banner` is given for a manual carried as BOX wrote it. It is a phrase that names what ROSLIN runs unchanged, such as `engine`. `stage()` puts the fixed text `BANNER`, with this phrase in it, and a `#Line` under the single `#fH1` line of `!Root`. The text says that the manual was written for BOX and links to its `OnROSLIN` page.
- `allow` lists names after `\*`, such as the example programs of the manual, that `check_commands()` accepts as commands.

`stage()` also merges ROSLIN's own pages from `apps/manuals/pages/<Name>`, which replace or join BOX's. A manual with a banner must have an `OnROSLIN` page there.

### 6.4 The manual file format

`manual_bytes()` writes StrongHelp's format. All words are 32-bit little-endian.

| Part | Layout |
|---|---|
| Header, 44 bytes | `HELP`, 44, 290 (the version), -1, then the root's directory entry and the name `$` padded to 4 bytes |
| Directory entry | Six words: offset, load address, execution address, length, flags (`0x13` for a file, `0x113` for a directory), 0, then the name with a zero byte, padded to 4 bytes |
| `DIR$` block | `DIR$`, the size, the size again, then the entries, sorted by lower-case name |
| `DATA` block | `DATA`, 8 plus the data length, then the data padded to 4 bytes |

The load address is `0xFFF00000` OR the file type shifted left 8 OR the top byte of the date. The execution address holds the low 32 bits of the date. The date is a RISC OS time in centiseconds since 1900, masked to 40 bits. A leaf named `Name,xxx` takes the type `xxx`, other leaves take &FFF and directories take &FFD. When the tool reads a manual, an entry of type &AFF, &FF9, &FFC, &FFB or &FCA, or one that holds a zero byte, is kept as bytes rather than text.

### 6.5 Other inputs and outputs

| File | Content |
|---|---|
| `commands.tab` | One command per line, 8 tab-separated fields: name, group, origin (`RISC OS`, `BOX` or `ROSLIN`), kind (`command`, `prompt`, `ignored` or `refused`), syntax, help (lines joined by `\n`), template, and the kinds of the arguments ([the OS layer](../key/K04-libriscos-os.md)), which the manual does not show |
| `apps/manuals/basic-keywords.tab` | One keyword per line, 5 tab-separated fields: keyword, kinds (`S`, `F`, `C`, `O`, `K`, `V`), syntax forms separated by ` \| `, text paragraphs separated by ` \|\| `, see-also keywords separated by spaces. A line `=WORD` TAB `KEYWORD` is a redirection. Empty lines and lines that start with `#` are skipped. |
| `manuals.tab` | One manual per line: name, pages, bytes, origin |
| `links.txt` | The links in BOX's pages that were made text |
| `riscos-links.txt` | The links in RISC OS's manuals that the lookup rules do not resolve. They are listed and never changed. |
| `pages/<Name>/...` | Each made page as text, for reading. It is not installed. |

## 7. Errors and limits

### 7.1 Errors

| Where | Condition | Effect |
|---|---|---|
| `!Help` | `decl_initialise()` or `decl_create()` fails at start | Prints `help: <message>` on stderr and exits with status 1 |
| `!Help` | `decl_create()` fails in `set_on()` | Prints the message and goes on with no window |
| `!Help` | `decl_dispatch()` returns an error | Prints the message and goes on |
| `!Help` | `wimp_get_pointer_info()` fails | Skips that look |
| `!Help` | The request cannot be sent | Clears the text |
| `!Help` | The poll fails because wimpd has gone | Ends the loop and calls `decl_closedown()` |
| StrongHelp | Start-up fails | `fatal()` |
| StrongHelp | A poll returns an error | Reports it with `wimp_report()` and goes on |
| StrongHelp | A word is not found | Help_NotFound to the sender, then `Err05` if it bounces |
| `tools/mkmanuals.py` | Any check fails | Exits with `mkmanuals: <message>` |
| `tools/mkapphelp.py` | A correction does not apply, or ROSLIN's own words fail a check | Exits with `mkapphelp: <message>` |
| `tools/stronghelp-stage.py` | A patch's old text is not found exactly once | Exits with a message |
| `tools/stronged-modes.py` | An edit does not match, or a mode puts RISC OS's manual first | Exits with a message |

The checks of `tools/mkmanuals.py` are:

- a `commands.tab` line that has neither 8 fields nor 7, fewer than 20 commands, an unknown kind or origin, or a command name that is repeated or is not a valid name;
- fewer than 200 SWIs, a SWI number that is neither a number nor a known name, or a SWI name with no module prefix;
- a keyword line without 5 fields, a repeated keyword, an unknown kind, a see-also that is no keyword, a bad `=` line, fewer than 120 keywords, or a mismatch with the keyword table in `basictab.h`;
- a BOX manual that is missing or has no `!Root`, a page to drop that is missing, a change whose old text is not found, or a bannered manual without `OnROSLIN` or without exactly one `#fH1` line in `!Root`;
- a RISC OS manual that is not a StrongHelp manual or is cut short;
- a made manual whose name equals one of RISC OS's without regard to case, or a made manual without `!Root`;
- a dead link in ROSLIN's own pages, unless it leads into a RISC OS manual that is not there;
- a `*` command that ROSLIN does not have;
- a `MAN_STAGED` list that differs from `staged.py`.

### 7.2 Limits

| Item | Limit |
|---|---|
| `!Help` look rate | 10 a second |
| HelpRequest size | 40 bytes |
| `<Var>` value in a help text | 256 bytes |
| Task name for the icon bar fallback | 64 bytes |
| `!Help` text area | 5 rows by 760 OS units |
| `sh_roslin_args()` name buffer | 2048 bytes |
| Help_Word text | 236 bytes |
| StrongHelp command-line path and word | 512 bytes and 256 bytes |
| StrongHelp's own HelpReply text | 200 characters |
| `Helpdata$Dir` scan | 8 levels of directory below `Helpdata$Dir`, `OS_GBPB` 10 in batches of 2048 bytes |
| Manuals per lookup | 128 |
| Lookup rule depth | 16 |
| Directories visited by one lookup | 5000 |
| StrongED's Help_Word request text | 220 bytes |
| Minimum commands, SWIs and keywords | 20, 200 and 120 |

## 8. Verification

The suites are named in `tests/suites.tab`. See [how the system is tested](../01-high-level-design.md#14-how-the-system-is-tested).

| Suite | Program | What it checks |
|---|---|---|
| `helptest` | `tests/helptest.cpp` | `!Help` end to end, on the Mac or in a box. It starts `!Help`, the Filer, the Task Manager and Appearance, moves the pointer with control requests and reads `!Help`'s text through Declaritive's script message. It checks Filer object, viewer, furniture and icon bar texts, Declaritive's icon bar help, the fallback "This is the HelpTest icon.", menu entries of the Filer and the Task Manager, a submenu text, the expansion of tokens, bars and a variable, the icon numbers in the request, suspension and resumption by HelpEnable, and Message_Quit. |
| `ports-stronghelp` | `tests/rosappstest.cpp` | StrongHelp starts and shows its main page, a manual that the test builds runs from the Filer, Help_Word opens a page, and Help_Word `StrongHelp FAQ` opens StrongHelp's own manual. |
| `ports-manuals` | `tests/rosappstest.cpp`, with `tests/rosappstest_manuals.inc` | StarCmds matches the command table, SWIs matches libriscos's table, BASICKeys holds `PRINT` and the `CHR!x24>CHR$` redirection, RISC OS's thirteen manuals are present with `!Root`, no names clash, and SWI pages link to RISC OS's. In a box, it runs the ROSLIN manual and each of RISC OS's by type, and uses F1 in the Obey, BASIC, C and Mojo modes, including F1 with no StrongHelp running. It opens the corrected manuals of StrongED, its BASIC mode and StrongHelp, and checks that the copy that StrongHelp's Choices... makes is read at the next start. |

The build is itself a test: the checks of `tools/mkmanuals.py` and of `tools/stronged-modes.py` stop it when a manual or a mode is wrong.

The suites `classic-menus-help` and `stage4-toolbox` test RISC OS's own Toolbox `!Help`, which the Makefile builds unchanged as `tbapps/!Help`. That program belongs to the [Toolbox](../key/K08-swi-system.md), not to this component.

## 9. Known limitations

- `!Help` has no settings, and ignores HelpEnable's bit 1.
- `!Help` is not in roslin-init's default list of desktop tasks. It runs when the [session](../key/K12-init.md) file names it or when a program starts it. `apps/help` has no `!Run`.
- `!Help`'s GSTrans does only what help texts need.
- StrongHelp has no Create, no Install window, no image filing system, no Edit page, no Add to Hotlist and no Make drawfile. Their menu entries are shaded. It does not run a manual's `!Pre`.
- The SWIs manual has pages only for SWIs that libriscos answers. It lists no reason codes and not the Toolbox's SWIs.
- RISC OS's manuals are carried unchanged and unchecked. Their unresolved links are only listed.
- BOX's language manuals are marked with a banner, not rewritten. Outside their `OnROSLIN` pages they still describe BOX.
- StrongED's other modes' manuals, and the German copies of StrongED's, are carried uncorrected.
- BOX's manuals for BOX itself, its commands, C, its C libraries, workers, Code, Declaritive, GraphTask, the game pane, Movies, Python, Lua, Lisp and its Mojo library are not carried.
- No manual describes libriscos's typed C API, so F1 in a C mode finds SWI names only.
- `!Manuals` has no icon of its own beyond what `tools/appicons.py` gives.
- A manual page whose name holds a character outside `[A-Za-z0-9_!./-]` is not a make prerequisite. A change to it needs `make manuals`.

## 10. Related documents

- [The high-level design](../01-high-level-design.md) and the [glossary](../glossary.md)
- [wimpd, the window server](../key/K01-wimpd.md)
- [The Wimp protocol, the mirror and event rings](../key/K02-wimp-protocol.md)
- [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md)
- [libriscos: the OS layer](../key/K04-libriscos-os.md)
- [The SWI layer and the 32-bit-clean process](../key/K05-swi-layer.md)
- [The Wimp and VDU on RISC OS blocks](../key/K06-swi-wimp-vdu.md)
- [Graphics SWIs](../key/K07-swi-graphics.md)
- [System SWIs](../key/K08-swi-system.md)
- [RISC_OSLib and RISC OS's own C programs](../key/K09-risc-oslib.md)
- [roslin-init and the machine](../key/K12-init.md)
- [Declaritive: declared windows](../key/K13-declaritive.md)
- [BBC BASIC](../key/K15-bbc-basic.md)
- [The Filer and Filer_Action](../key/K18-filer.md)
- [Build, packaging and test system](../key/K20-build-test.md)
- [Task Manager, Free, Pinboard and the Hourglass](M01-desktop-tasks.md)
- [Appearance and Display](M02-appearance-display.md)
- [TaskWindow and Throwback](M05-taskwindow-throwback.md)
- [Language runtimes](M08-languages.md)
- [Development tools](M09-dev-tools.md)
- [RISC OS's applications](M10-riscos-apps.md)
- [Desktop gadgets](M13-gadgets.md)
