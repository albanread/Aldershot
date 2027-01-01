# K18 The Filer and Filer_Action

The Filer and Filer_Action are ROSLIN's desktop file manager. The [filer](../glossary.md#f) (`apps/filer`) puts the discs on the [icon bar](../glossary.md#i) and shows directories in windows, called viewers. For each long file operation it starts a separate [Filer_Action](../glossary.md#f) task (`apps/filer_action`), which does the work in small slices, shows its progress in a window of its own and tells the filer which directories have changed. Both are ordinary Linux programs and [Wimp tasks](../glossary.md#t) of [wimpd](K01-wimpd.md), the window server.

## 1. Purpose

This document specifies the filer and Filer_Action: what they do, the messages and files they offer and use, their data, their behaviour and their limits. It is written for a reader who knows Linux and C well and who has not used RISC OS. Terms are explained where they first appear, or are defined in the [glossary](../glossary.md).

On RISC OS, two programs share this work. A filing system's filer puts that filing system's discs on the icon bar. The Filer module shows directory viewers and starts Filer_Action for copies, moves and deletes. On ROSLIN one program, `filer`, does the work of both, and `filer_action` does the work of RISC OS 5's FilerAct. The two programs talk with RISC OS's own Filer_Action messages, so that the job of each operation is described in the same way as on RISC OS.

## 2. Scope and context

The component consists of these files:

| File | Role |
|---|---|
| `apps/filer/filer.cpp` | The whole filer: discs, viewers, menus, dialogue boxes, drags, messages, archives, interactive help, the fallback file operations, `main()` and the poll loop |
| `libriscos/appfolders.h` | The folders of Apps: the system's table and Home's (`Apps/.folders`), and which applications of the user's hide the system's |
| `apps/filer_action/filer_action.cpp` | The whole Filer_Action task: the job protocol, the tree walk, the operation steps, the progress window, its buttons, its Options menu and its replies to test queries |
| `apps/filer_action/fileraction.h` | The protocol that both programs share: the message numbers, the `ACT_` operation codes and the `OPT_` option bits |

The `Makefile` lists `apps/filer/filer`, `apps/filer_action/filer_action`, `tests/filertest` and `tests/actiontest` in `PROGS`. The variable `EXTRA_<arch>_apps/filer/filer` links the archive library (`archive_objs`: `libriscos/arccell.c`) into the Linux builds of the filer only. The reader itself is another program, `roslin-archive`, in a cell.

The filer depends on the [Wimp client library](K03-libriscos-wimp.md) for its windows, menus and messages, and on the [OS layer](K04-libriscos-os.md) for file types, names, access attributes, running files and booting applications. It reads archives through the archive library described in [the shared libraries](../minor/M16-shared-libraries.md). [roslin-init](K12-init.md) starts it as part of the default session.

```mermaid
flowchart LR
    User["The user"]
    Wimpd["wimpd"]
    Filer["filer: task Filer"]
    Action["filer_action: task Filer Action Window"]
    Others["Other tasks: editors, Pinboard, Task Manager"]
    Lib["libriscos: Wimp client and OS layer"]
    Arc["Archive library: roslin-archive in a cell"]
    FS["Linux file system and mounts"]
    Init["roslin-init"]
    User -- "clicks, drags, keys" --> Wimpd
    Wimpd -- "events and messages" --> Filer
    Wimpd -- "events and messages" --> Action
    Filer -- "Wimp_StartTask and job messages" --> Action
    Action -- "Message_FilerChanged" --> Filer
    Filer -- "DataOpen, DataLoad, DataSaveAck" --> Others
    Others -- "DataLoad, DataSave" --> Filer
    Filer --> Lib
    Action --> Lib
    Filer --> Arc
    Filer --> FS
    Action --> FS
    Init -- "starts" --> Filer
```

## 3. Responsibilities

The filer has these responsibilities:

- It finds the discs and puts an icon on the icon bar for each one.
- It adds and removes a disc for each SMB share that is mounted or unmounted under `/run/roslin-shares/`, and for each removable disc mounted or let go under `/run/roslin-discs/`.
- It starts !Launch with the desktop, and !Launch or !CloseUp when wimpd asks for one that is not running.
- It boots the applications in each `Apps` directory and its folders at start, those put into Home's while the desktop runs, and each other application the first time a viewer shows it.
- The viewer of the system's `Apps` (beside `$ROSLIN_RES`) also shows the applications in Home's `Apps` (`$HOME/Apps`), the user's own; where both have one of a name, in Home's `Apps` or a folder of it, the user's is shown and the system's is not. What is dropped on that viewer, saved to it or made in it goes into Home's `Apps`, which is made when it is not there: that is how a user installs an application. Each object is acted on in its own directory. `--apps SYSTEM HOME` names the two in place of the ones found (the tests).
- It looks at its viewers' directories once a second on any event, not only on a null one, so that a steady stream of messages does not put the look off.
- It opens, lays out, draws, reads again and closes directory viewers, in three display modes and four sort orders.
- It keeps the selection in each viewer, made with clicks, a dragged box and keys.
- It opens directories, applications and archives as viewers, and offers other files to the tasks that load them, or runs them by their type.
- It copies or moves objects that are dragged between viewers and disc icons, and gives objects that are dragged to other tasks' windows and icons.
- It saves into a viewer or a disc icon what other tasks save or load there.
- It offers the Filer menu, its submenus and dialogue boxes, and the icon bar menu.
- It keeps the Filer_Action options in `Choices/Filer`.
- It starts a Filer_Action task for each long operation and describes the job to it.
- It shows Zip, Tar and other archives as directories on Linux, and copies objects into and out of them.
- It answers interactive help requests for its icons, viewers, objects and menu items.
- It obeys the `*Filer_OpenDir`, `*Filer_CloseDir` and `*Filer_Run` commands, which reach it as messages.

Filer_Action has these responsibilities:

- It receives one job from the filer, checks it and walks the tree of objects that it names.
- It copies, moves, deletes, counts, finds, sets access, sets type or stamps the objects, a slice at a time.
- It shows a progress window with the operation, the object being worked on, two counts and a progress bar, and the buttons that the present state needs.
- It makes each copy safe: it writes to a temporary file and puts that file in place only when it is complete.
- It tells the filer which directories have changed.

Both programs answer a test query, FilerQuery, which tells a test where to click.

## 4. Requirements

Each requirement below refines the high-level requirement named in its last column. Those are defined in [the design requirements](../01-high-level-design.md#3-design-requirements) of the high-level design.

| Id | Requirement | Traces to |
|---|---|---|
| K18-R01 | The filer shall put one icon on the icon bar for each disc it finds, named by the disc's name cut to 15 characters. | |
| K18-R02 | The filer shall show a file's type from the `,xxx` suffix of its Linux name, or from its name when it has no suffix, and shall hide the suffix in the name it shows. | HLD-R26 |
| K18-R03 | The filer shall run an application's `!Boot` file only when the application lies under a trusted root, and shall otherwise load only its sprites. | HLD-R25 |
| K18-R04 | The filer shall not run, open by type or boot anything runnable that lies inside the user's Downloads folder, including through links and archives. | HLD-R24 |
| K18-R05 | The filer shall do every copy, move, delete, count, access change, type change, stamp and find in a separate Filer_Action task, and shall not wait for that task. | HLD-R01 |
| K18-R06 | The filer shall read a viewer's directory again within 2 s of a change to the directory's modification time. | |
| K18-R07 | The filer shall close a viewer when its directory has been removed. | |
| K18-R08 | The filer shall broadcast Message_DataOpen as a recorded message before it runs a file by its type, and shall run the file itself only if the message returns unclaimed. | |
| K18-R09 | The filer shall refuse to send a path of 212 bytes or more in Message_DataOpen, Message_DataLoad or Message_DataSaveAck. | |
| K18-R10 | The filer shall keep its Filer_Action options in `Choices/Filer`, write the file atomically, and read it at start. | |
| K18-R11 | The filer shall broadcast Message_FilerControlAction when the Verbose option changes. | |
| K18-R12 | The filer shall keep archive members that it extracts in a scratch directory of mode 0700 that the user owns, and shall empty it at start and at quit. | |
| K18-R13 | When it cannot start Filer_Action, the filer shall still copy, move, copy under a new name and delete in its own process. | |
| K18-R14 | Filer_Action shall end without doing anything when its job names an unknown operation, a directory that is not absolute, or a leaf that is `.`, `..` or contains `/`. | |
| K18-R15 | Filer_Action shall write each copied file to a temporary file and shall rename it to its final name only when the whole file has been written. | |
| K18-R16 | Filer_Action shall never write through a symbolic link, and shall never open a FIFO, socket or device for reading. | |
| K18-R17 | Filer_Action shall refuse to copy or move a directory into itself. | |
| K18-R18 | Filer_Action shall keep a copied object's modification time and access attributes. | |
| K18-R19 | Filer_Action shall leave a locked object unchanged unless the Force option is on. | |
| K18-R20 | Filer_Action shall poll the Wimp at least every 100 ms of work, or every 1 s with the Faster option, so that other tasks and its own window keep answering. | HLD-R06 |
| K18-R21 | Filer_Action shall tell the filer of each changed directory with Message_FilerChanged, at most every 0.5 s and once more when it ends. | |
| K18-R22 | Filer_Action shall show its window at once when Verbose is on, and otherwise only when it must ask or tell the user something. | |
| K18-R23 | Filer_Action shall leave no partly written file behind when the user aborts it. | |
| K18-R24 | Filer_Action shall end when no job has arrived within 30 s of its start. | |
| K18-R25 | Both programs shall answer Message_FilerQuery with Message_FilerReply. | |
| K18-R26 | The filer shall show each mount directly under `/run/roslin-discs/` as a disc with Eject in its menu, and shall remove it within 2 s of its going. | |
| K18-R27 | The filer shall boot every application in an Apps as it starts: the system's, then those of the discs it starts with, then Home's, each directly in Apps and then in its folders, one level deep, by name. | |
| K18-R28 | A `!Boot` that ends its process, or takes more than 2 seconds, shall stop no other application from being booted, nor the filer. One box shall say which went wrong, and it shall not be tried again until it changes. | |
| K18-R29 | While the desktop runs, an application put into Home's Apps or a folder of it shall be booted within 6 seconds of being whole, and one whose `!Boot` or sprites change booted again. | |
| K18-R30 | When an application is taken out of Home's Apps, every system variable that names its directory shall be removed. If one was a file type's action, each other application whose `!Boot` has that type in it, or obeys another file, shall be booted again, so that the type goes back to one that has it. The system's application of the same name shall be booted again too. | |
| K18-R31 | The viewer of the system's Apps shall show an application of the system's in the folder that `Apps/.folders` gives it, or Home's `Apps/.folders` before that, and at the top if it has no line or there is no such folder. The application shall stay where it is on the disc. | |
| K18-R32 | A folder's viewer shall show the system's applications of that folder and those in Home's folder of the same name together, and a folder with neither shall not be shown. An application of the user's, in Home's Apps or a folder of it, shall hide the system's of the same name wherever the tables put that. | |
| K18-R33 | An application of the system's dragged to another viewer of the Apps shall be shown there from then on, by a line in Home's table, and not be copied. One of Home's shall be moved. | |
| K18-R34 | Started with no arguments, as roslin-init starts it, the filer shall start !Launch once the applications are booted, unless Home's `Choices/Launch` has `start off`. `RO_MSG_LAUNCH` shall start it at any time. | |
| K18-R35 | An application that is run from a viewer or by `*Filer_Run` shall be the first of those in Home's `Choices/AppsUsed`, which holds twelve. | |
| K18-R36 | `ro_app_list`, and so !Launch, shall give the applications by name, but one that a `#beside` line of the system's `Apps/.folders` puts beside another shall come straight after that one when both are shown in one folder. | |
| K18-R37 | With Shift held, a double-click on a file shall run the edit action of its type, `Alias$@EditType_XXX`, when an application has set one, and shall otherwise offer the file as Text. | |

## 5. Interfaces provided

### 5.1 The programs

| Program | Usage | Task name | Notes |
|---|---|---|---|
| `filer` | `filer [--discs "Name=path;Name=path"] [--apps SYSTEM HOME]` | `Filer` | `--discs` sets `ROSLIN_DISCS`, and the applications booted are then those in the discs' own Apps and in Home's. `--apps` names the system's Apps and Home's, in place of the machine's. Tests use both. With either, the filer does not start !Launch. `filer --boot` is the process that boots applications (see [booting](#817-booting-applications)); it is no Wimp task. If `wimp_initialise()` fails, the program prints `filer: no wimpd` and exits with status 1. |
| `filer_action` | `filer_action` (no arguments) | `Filer Action Window` | The filer starts it with Wimp_StartTask. It exits after 30 s if no Message_FilerAction has arrived. If `wimp_initialise()` fails, it prints `filer_action: no wimpd` and exits with status 1. |

### 5.2 The job messages

The filer describes each job to Filer_Action with four RISC OS messages. A Wimp message carries at most 236 bytes of data (see [the Wimp protocol](K02-wimp-protocol.md#7-data-structures)). A text longer than that continues over several messages of the same number: a message whose text fills its data to the end with no NUL ending it means that more follows. The size of each message is `(20 + at + min(n + 1, room) + 3) & ~3`, where `at` is the offset of the text and `room` is the space left after it.

| Message | Number | Direction | Contents |
|---|---|---|---|
| Message_FilerSelectionDirectory | &403 | filer to Filer_Action | The absolute Linux directory that holds the objects, ended by a NUL. Receiving it clears the list of leaves. |
| Message_FilerAddSelection | &404 | filer to Filer_Action | One leaf name per message. RISC OS sends a list separated by spaces instead. |
| Message_FilerAction | &405 | filer to Filer_Action | Word 0 is the operation. Word 1 is the options. The rest depends on the operation, as the next table shows. Filer_Action ignores a second Message_FilerAction. |
| Message_FilerControlAction | &406 | filer, broadcast | Word 0 is 1 to show Filer_Action windows (Verbose on) or 2 to hide them. The size is 24 bytes. A Filer_Action task that receives 1 turns Verbose on and opens its window if it has a job. A task that receives 2 turns Verbose off and closes its window, unless it is paused or waiting for the user. |

The operations of Message_FilerAction are these:

| Code | Name | Argument |
|---|---|---|
| 0 | `ACT_COPY` | Text from byte 8: the destination directory |
| 1 | `ACT_MOVE` | Text from byte 8: the destination directory |
| 2 | `ACT_DELETE` | Empty text |
| 3 | `ACT_ACCESS` | Word 2: the access word |
| 4 | `ACT_SETTYPE` | Word 2: the file type |
| 5 | `ACT_COUNT` | Empty text |
| 6 | `ACT_COPYMOVE` | Text from byte 8: the destination directory |
| 7 | `ACT_COPYLOCAL` | Text from byte 8: the full path of the new copy |
| 8 | `ACT_STAMP` | Empty text |
| 9 | `ACT_FIND` | Text from byte 8: the pattern |

A "copy move" copies the objects and then deletes the originals. A "copy local" copies one object under a new name in the same place, for the Copy dialogue box. The access word is 32 bits wide: its high 16 bits are the attributes to keep, and its low 16 bits are the attributes to set. The new attributes are `(old & keep) | (set & ~keep)`. A text that continues into further messages does not repeat words 0 and 1.

The option bits of word 1 are these:

| Bit | Name | Meaning |
|---|---|---|
| &01 | `OPT_VERBOSE` | Show the progress window at once |
| &02 | `OPT_CONFIRM` | Ask before each object |
| &04 | `OPT_FORCE` | Change locked objects too |
| &08 | `OPT_NEWER` | Copy only when the source is newer than the destination |
| &10 | `OPT_RECURSE` | Set access inside directories too |
| &20 | `OPT_CONFIRM_DELETES` | Ask before each object, for deletes only |
| &40 | `OPT_FASTER` | Work in slices of 1 s instead of 0.1 s |

### 5.3 Messages that Filer_Action sends

| Message | Number | Direction | Contents |
|---|---|---|---|
| Message_FilerChanged | &53D22 | Filer_Action to the filer that started it | ROSLIN's own message, in place of RISC OS's UpCall_ModifyingFile. The text is one changed directory's path, with the same continuation rule. |
| Message_FilerOpenDir | &400 | Filer_Action, broadcast | Sent by Find's View button (the parent directory) and Open button (a found directory). The layout is the same as the one the filer receives (see [section 5.4](#54-messages-that-the-filer-receives)), with words 0 and 1 set to 0. The path must be shorter than 228 bytes. |

Filer_Action also obeys Message_Quit (0): it drops any unfinished copy, tells the filer of the last changes and exits.

### 5.4 Messages that the filer receives

| Message | Number | Effect |
|---|---|---|
| Message_FilerOpenDir | &400 | Word 0 is a filing system number, word 1 is flags, and the path starts at byte 8. The filer converts the path with `ro_host_path()` and opens a viewer of it. |
| Message_FilerCloseDir | &401 (`RO_MSG_FILER_CLOSE_DIR`) | The same layout. The filer closes the viewer of the path and every viewer below it. |
| Message_FilerRun | &53D2F (`RO_MSG_FILER_RUN`) | The same layout. `run_path()` reports `File 'x' not found` for a missing object, opens a directory in a viewer, applies the Downloads refusal, runs an application with `ro_run()`, and offers any other file in a recorded Message_DataOpen with window 0, running it by type if no task claims it. |
| Message_Launch | &53D60 (`RO_MSG_LAUNCH`) | From wimpd, for Ctrl-Alt-A when !Launch is not running. The filer runs the system's `!Launch` with `-open`. |
| Message_CloseUp | &53D61 (`RO_MSG_CLOSEUP`) | From wimpd, for Ctrl-Alt-Z when !CloseUp is not running. The filer runs the system's `!CloseUp`. |
| Message_FilerChanged | &53D22 | The filer keeps the partial text for each sender, and reads again the viewer of the completed path if one is open. |
| Message_DataSave | 1 | Sent to a viewer or disc icon. The filer answers with Message_DataSaveAck, whose path is `ro_save_path(dir, leaf, type)`, and remembers it by the reply's reference. |
| Message_DataLoad | 3 | If it answers a DataSaveAck, the filer acknowledges it and removes any other file of the same shown name and a different type. Otherwise it acknowledges it and copies the file into the directory with `copy_objects()`, unless the file already lies in that directory. In both cases it then reads the directory again. |
| Message_DataLoadAck | 4 | A task has claimed the filer's Message_DataOpen. The filer forgets the entry under the message's `your_ref`. |
| Message_HelpRequest | &502 | The filer answers with Message_HelpReply for its icons, viewers, objects and menu items. |
| Message_MenuWarning | &400C0 | See [the menu flow](#86-menus-and-dialogue-boxes). |
| Message_MenusDeleted | &400C9 | See [the menu flow](#86-menus-and-dialogue-boxes). |
| Message_ModeChange | &400C1 | The filer reads the screen size again, so that new viewers are placed to suit it. |
| Message_FilerQuery | &53D20 | See [the test query](#56-the-test-query). |
| Message_Quit | 0 | The filer empties the scratch directory and closes the task, as Quit does. |

A recorded Message_DataOpen that no task acknowledges returns to the filer as event reason 19. The filer then runs the file itself (see [double-clicking](#85-double-clicking)).

`os_cli` broadcasts the first three messages for the `*Filer_OpenDir`, `*Filer_CloseDir` and `*Filer_Run` commands, as [the OS layer](K04-libriscos-os.md) describes. The filer ignores DataLoad and DataSave messages that it sent itself.

### 5.5 Messages that the filer sends to other tasks

| Message | Number | Contents |
|---|---|---|
| Message_DataOpen | 5 | Broadcast as a [recorded message](../glossary.md#r). Words: the viewer's window, -1, the screen x and y of the object's centre, 0 and the file type. The path starts at byte 24. With Shift held, the type is &FFF, unless the file's type has an edit action, which is run instead. |
| Message_DataLoad | 3 | Sent, recorded, to the window or icon an object is dragged to. Words: window, icon, x, y, size (no more than &7FFFFFFF) and type. The path starts at byte 24. |
| Message_HelpReply | &503 | The help text, in RISC OS Filer help-token form (`\T`, `\S`, `\A`, `\D`, `\R`, `\G` and `\|M` for a new line). |

### 5.6 The test query

Message_FilerQuery (&53D20) and Message_FilerReply (&53D21) are a test protocol. The query is a list of texts, each ended by a NUL. The reply is a list of texts ended by NULs, beginning with `ok`, or the single text `error`.

The filer parses at most 6 fields and answers these queries:

| Query | Reply |
|---|---|
| `view PATH` | `ok WIN`: the viewer's window handle |
| `item WIN NAME` | `ok X Y SEL TYPE SPRITE`: the object's screen centre, whether it is selected, its type as `%03X`, and its sprite |
| `menu LEVEL ITEM ARROW` | `ok X Y TICKED`: where to click on a menu item or its arrow, and 1 if the item is ticked or 0 if not |
| `disc NAME` | `ok ICON`: the icon bar icon of the disc |
| `actions` | `ok TASK ...`: the last four Filer_Action task handles, latest first |
| `options` | `ok N`: the options word |
| `access ICON` | `ok X Y SEL`: an icon of the Access details box |

Filer_Action parses at most 4 fields and answers these queries:

| Query | Reply |
|---|---|
| `action` | `ok TITLE PATH TOP BOTTOM SHOWN ERRORTEXT`. Each field is cut to 60 characters, except the path, which keeps its last 90. `SHOWN` is 1 or 0. |
| `button TEXT` | `ok X Y`: the centre of the visible button with that text |

### 5.7 Files and variables

| Name | Kind | Meaning |
|---|---|---|
| `$ROSLIN_HOME/Choices/Filer` | file | The options. See [configuration](#11-configuration). |
| `$ROSLIN_HOME/.filer-archive` | directory | The scratch directory for archive members. See [security](#12-security). |
| `$ROSLIN_HOME/Choices/Launch` | file | !Launch's choices. The filer reads only the line `start off`, which keeps !Launch from starting with the desktop. |
| `$ROSLIN_HOME/Choices/AppsUsed` | file | The last twelve applications run, one directory a line, the latest first. `ro_app_used()` writes it. |
| `Apps/.folders`, beside `$ROSLIN_RES` and in Home | file | In which folder each application of the system's is shown: its name, the folder and some words, with tabs between them. Home's lines win. The filer writes only Home's. |
| `FilerAction$Pace` | system variable | A test hook: microseconds that Filer_Action sleeps after it takes each object. |
| `FILER_DEBUG` | environment variable | When set, the filer prints clicks, drags, drag ends and the routing of DataLoad and DataSave to standard error. |

## 6. Interfaces required

| From | What is used |
|---|---|
| [The Wimp client library](K03-libriscos-wimp.md) | Task start and end, `wimp_poll()` and `wimp_poll_idle()`, windows and icons, `wimp_redraw()` with a paint callback, sprite and text painting, menus and their state, `wimp_send_message()`, `wimp_start_task()`, icon bar icons, `wimp_drag_box()`, `dragasprite_start()`, `wimp_solid_drags()`, `wimp_get_pointer_info()`, `wimp_report_error()` and `wimp_process_key()` |
| [The Wimp protocol](K02-wimp-protocol.md) | `struct wd_message` with 236 bytes of data, the event reasons, the message numbers for menus, help and mode changes, and the [mirror](../glossary.md#m): the modifier keys, the icon bar and the windows' owners |
| [wimpd](K01-wimpd.md) | The routing of messages, broadcasts and returned recorded messages; mouse events for button type 10 (click, drag and double-click); drag boxes of types 5 and 6; starting tasks; the icon bar; the system variables |
| [The OS layer](K04-libriscos-os.md) | `ro_file_type()`, `ro_leaf_name()`, `ro_type_name()`, `ro_type_from_name()`, `ro_type_sprite()`, `ro_set_type()`, `ro_save_path()`, `ro_access()`, `ro_set_access()`, `ro_access_text()`, `ro_run()`, `ro_filer_run_as()`, `ro_edit()`, `ro_app_used()`, `ro_boot()`, `ro_canonical_name()`, `ro_download_refused()`, `ro_host_path()`, `os_enum_vars()` and `os_set_var()`; in Filer_Action, `os_read_var()` |
| [The shared libraries](../minor/M16-shared-libraries.md) | The archive library (`libriscos/riscos_archive.h`): `ro_archive_type()`, `ro_archive_split()`, and the list, info, read, write, mkdir and close calls. Only the Linux filer links it. |
| [The look](K10-gfx-look.md) | `build_menu()`, to work out where menu items lie for the menu query, and the sprites `harddisc`, `directory`, `application`, `file_xxx`, `small_xxx`, `package`, `radiooff`, `radioon`, `optoff`, `opton` and `error` |
| [roslin-init](K12-init.md) | Starting the filer in the default session, and the mounting of SMB shares under `/run/roslin-shares/` |
| [Network settings and the Keyring](../minor/M03-network-keyring.md) | The SMB shares that the user connects, which appear as discs |
| Linux | POSIX file calls, `/proc/mounts`, `statvfs()`, `realpath()`, `mkdtemp()` and `utimensat()` |
| `time_choices.h` | `rl_zone_follow()`, which takes up a time zone changed in the time choices before dates are formatted |
| `proto/wire.h` | `wire::now_us()`, the microsecond clock that Filer_Action uses for slices, timers and its idle exit |

## 7. Data structures

### 7.1 Names

A leaf is a Linux directory entry name, such as `notes,fff` or `readme.txt`. The shown name is `ro_leaf_name()` of the leaf, such as `notes` or `readme/txt`. It hides the `,xxx` type suffix and shows a `.` as `/`, because `.` separates the parts of a RISC OS path. `host_leaf()` turns a name the user types back into a Linux leaf: `/` becomes `.`, and a rename keeps the old `,xxx` suffix.

A viewer's title is `HostFS::<disc>.$` followed by each further part of the path, converted by `ro_leaf_name()`. The disc is the one with the longest root that matches the path, or `Root` if none matches.

### 7.2 The filer's structures

| Structure | Fields | Where |
|---|---|---|
| `Item` | `leaf`, `name`, `path`, `sprite`, `type_name`, `size_shown`, `date_shown`, `type`, `size`, `mtime`, `sel`, `in_archive`, and `tw`, the name's width in OS units. The shown texts are worked out when the directory is read, so that painting needs no requests. | `apps/filer/filer.cpp` |
| `Viewer` | `win`, `path`, `title`, `items`, `mode` (large icons, small icons or full info), `sort` (by name, type, size or date), `cellw`, `cellh`, `cols`, `width`, `seen`, the directory's modification time at the last scan, and for a viewer of the Apps `also`, the directory of Home's that it lists too, with `also_seen` and `tables_seen`, the times of that directory and of the tables | `apps/filer/filer.cpp` |
| `Disc` | `name`, `path`, `icon`, `share`, which marks a disc added for an SMB share, and `removable`, which marks a removable disc | `apps/filer/filer.cpp` |

The filer also keeps these globals:

- the discs and the viewers
- the cascade position for the next viewer
- the options word, `g_options`, and the path of `filer_action`, `g_action_exe`
- `g_actions`, the last four Filer_Action task handles
- `opening`, a map from the reference of each DataOpen to its path and type
- `saving`, a map from the reference of each DataSaveAck to its path
- `g_drag`, the drag in progress: its kind (none, objects or a selection box), the path of the viewer it began in, whether ADJUST started it, and whether it is a DragASprite drag that must be stopped when it ends
- the menu state: the path of the viewer the menu belongs to, the icon of the disc the icon bar menu belongs to, `menu_temp`, whether the icon bar menu is open, and the open root menu with the place it was opened at
- the applications booted (`g_booted`), those that went wrong (`g_failed`, and `g_bad` until the user has been told), and what each of Home's looked like when it was booted (`g_stamps`)
- the handles of the dialogue boxes and of the Info, Free and Access details windows

`menu_temp` is the leaf of an object that the filer selected only because a menu opened over it while nothing was selected. It is deselected when the menu closes.

### 7.3 The layout of a viewer

Each mode has its own cell size, worked out by `measure()` from the widest name, `maxw`:

| Mode | Cell width | Cell height |
|---|---|---|
| Large icons | `clamp(maxw + 32, 180, 420)` | 136 |
| Small icons | `clamp(maxw + 74, 260, 560)` | 44 |
| Full info | `clamp(maxw + 74, 300, 600) + 840` | 44 |

The number of columns is `max(1, (width - 16) / cellw)`. Cell `i`, in row `r` and column `c`, has its left edge at `16 + c * cellw` and its top at `-12 - r * cellh`. The work area is `max(width, cellw + 32)` wide and `max(rows * cellh + 24, 160)` high. All sizes are in [OS units](../glossary.md#o).

In full info, the type name, the size and the date follow the name. The type name starts 840 units from the right edge of the cell. The size is right-aligned 420 units further on, and the date starts 440 units from the type name. Directories and applications, whose types are `FT_DIRECTORY` (&1000) and `FT_APPLICATION` (&2000), show no type or size.

Sorting is stable, with a case-insensitive comparison of names to break ties. By type puts directories and applications first, then files by type, highest first. By size and by date put the largest or newest first.

Sizes are shown as `N bytes` below 4096, then as `NK`, `NM` or `NG`, each rounded up and each used while the number is below 4096. Dates are shown with `strftime()` as `%H:%M:%S %d-%b-%Y`.

### 7.4 Filer_Action's structures

| Structure | Fields and meaning |
|---|---|
| `Frame` | One directory being worked through: `src`, `dst`, its `names`, its `share` of the progress bar, its byte total, and `there`, a map of the names already at the destination. `g_stack` holds the frames, innermost last. |
| `Node` | One object to work on. A directory comes once before its contents and again, with `after` set, when they are done. `copymove` marks a move that has become a copy and a delete. |
| `Copy` | A file copy in progress: the source and temporary descriptors, the temporary path, the final path, the object it replaces, and the number of bytes copied so far. The source descriptor is -1 when no copy is in progress. |
| `ButtonSet` | Whether the set waits for the user, and the text and action of each of the five buttons. The sets are `kAbortPause`, `kConfirm`, `kOK`, `kNoRestart`, `kRestart`, `kRunView` and `kOpen`. |
| `Fault` | An error's text, whether the disc is full, and whether it happened when reading or when writing. |
| `kStrings` | For each operation, its title, the labels of its two counts and the verb used when confirming. |

The texts of `kStrings` for three of the operations are these:

| Operation | Title | Top count | Bottom count | Confirm verb |
|---|---|---|---|---|
| Copy | Copying files | bytes to go | files copied | Copy |
| Count | Counting files | files counted | bytes total | |
| Find | Finding an object | directories checked | files checked | Check |

The progress runs from 0 to 1. Each top-level object gets an equal share of the bar, and a directory's share is divided equally among its children.

`fault_of()` maps an error number to a text:

| errno | Text |
|---|---|
| `ENOSPC` | Disc full |
| `ENOENT` | Object 'x' not found |
| `EACCES`, `EPERM` | Access violation: 'x' |
| `EROFS`, `ENOTEMPTY`, `EISDIR`, `ENOTDIR` | A text of its own for each |
| any other | `strerror()` |

## 8. Behaviour

### 8.1 Filer start

1. The filer turns `--discs` into `ROSLIN_DISCS` and takes the two directories of `--apps`. With `--boot` alone it does only what [booting](#817-booting-applications) describes, and ends.
2. It takes the directory of `realpath(argv[0])` and sets `g_action_exe` to `filer_action` in that directory, if that file is executable and its path holds no `"`.
3. It reads its options from `Choices/Filer` with `load_options()`.
4. It becomes the task `Filer`.
5. It reads the screen size, which defaults to 2560 x 1600.
6. It loads the sprites of the archive types from `Resources:$.SparkFS.Sprites`, and those of types that no application gives a sprite from `Resources:$.FileTypes.Sprites`, if they can be read.
7. It empties the scratch directory.
8. It finds the discs and makes an icon bar icon for each one, with the sprite `harddisc` and the disc's name cut to 15 characters.
9. It boots every application of each Apps (`boot_apps()`, K18-R27).
10. With no arguments, and unless `Choices/Launch` has the line `start off`, it runs the system's `!Launch` with `-start`.
11. It makes its dialogue boxes, titled `Copy as`, `Rename to`, `Name:`, `Set type` and `Find file`, and its Info, Access details and Free windows.
12. It polls with `wimp_poll_idle(0, &ev, 1000)`.

The discs come from `$ROSLIN_DISCS`, a list of `Name=path` pairs separated by `;`. A pair without `=`, or with an empty name, is ignored. Without the variable, the discs are Home (`$HOME`, if it is a directory) and, on Linux, each mount in `/proc/mounts` whose file system type is one of 9p, ext2, ext3, ext4, vfat, exfat, btrfs, xfs, ntfs, ntfs3, virtiofs, nfs, nfs4, cifs, smb3, hfsplus and f2fs. The root `/` is skipped, the disc's name is the mount's leaf, and a duplicate path or name is skipped. On the Mac host only Home is found.

### 8.2 The periodic tick

On any event, at most once in each wall-clock second, the filer does this:

1. On an even second, it calls `look_at_shares()`. This reads `/proc/mounts` for cifs, smb3 and 9p mounts directly under `/run/roslin-shares/`, and for mounts of any type directly under `/run/roslin-discs/`, removes the icons and discs that have gone, and adds a disc for each new one, with the `harddisc` sprite. libriscos gives the disc's name, so that a viewer's title is a name every program can open: the mount's leaf, with a number after it where another disc has that name. Eject uses the mount's own leaf. The 9p mount is the folder shared with a Mac, the disc `Mac`, in ROSLIN.app.
2. On an even second it also calls `look_at_apps()` (see [booting](#817-booting-applications)).
3. If an application could not be booted, it says so in one box.
4. For each viewer, it calls `stat()` on the directory, or on the archive file for a viewer inside an archive. If the call fails, it closes the viewer and ends the tick. If the modification time differs from `seen`, it reads the directory again. A viewer of the Apps is also read again when Home's Apps, a directory in it, or a table has changed.

### 8.3 Opening a viewer

1. If a viewer of the path is open, the filer brings it to the front.
2. If the path is neither a directory nor a directory inside an archive, it reports `'path' is not a directory`.
3. It makes the title.
4. It reads the directory with `scan()`. Dot-files are left out. A viewer of the system's Apps, or of a folder of it, is put together from both Apps and both tables (K18-R31, K18-R32). An archive is listed with the archive library. Applications not yet booted are booted, all together. Each item's type, sprite, name width, type name, size text and date text are worked out, then the items are sorted and measured.
5. It sizes the window at 3 to 5 columns for large icons, or 3 for the other modes, no wider than the screen less 200 units, and from 280 to 900 units high.
6. It places the window, starting at (160, screen height - 160) and moving 48 units for each further viewer, back to the start after 8.
7. It creates and opens the window, with flags &BF000002 (move, back, close, title, toggle size, vertical scroll bar and adjust size), a work area of button type 10 and a minimum size of 200 x 160.

When the Wimp asks the filer to open a viewer at a new width, the filer lays the objects out again for that width before it opens the window. A click on a viewer's close icon closes the viewer. With ADJUST, the filer then opens the parent directory, with its top left corner where the closed viewer's was.

### 8.4 The mouse in a viewer

RISC OS names the three mouse buttons by their roles: SELECT is the left button, MENU the middle one and ADJUST the right one. ADJUST usually does the opposite of SELECT, or does it without closing a menu or window.

The filer converts the pointer to [work-area](../glossary.md#w) coordinates and finds the object under it. Then it acts on the buttons:

| Buttons | Meaning | Action |
|---|---|---|
| 2 | MENU | If nothing is selected and the pointer is over an object, select that object for the menu only (`menu_temp`). Open the Filer menu 64 units left of the pointer. |
| 1024 | SELECT click | Select this object alone, or keep the selection if the object is already in it. On the background, clear the selection. |
| 256 | ADJUST click | Toggle the object's selection. |
| 64, 16 | SELECT or ADJUST drag | On an object that is not selected, SELECT selects it alone and ADJUST adds it to the selection. Then start a drag of the selection. On the background, SELECT first clears the selection. Then start a selection box confined to the window. |
| 4, 1 | SELECT or ADJUST double-click | Run the object. See [section 8.5](#85-double-clicking). |

The drag of objects uses a DragASprite drag, in which the object's sprite follows the pointer, when solid drags are on, with the sprite `package` when several objects are selected. Otherwise it uses a drag box of type 5, the size of the object, confined to the screen. A selection box is a drag box of type 6. Ctrl-A selects every object and Ctrl-Z clears the selection. Return in a dialogue box acts on that box. The filer passes every other key on to other tasks with `wimp_process_key()`.

### 8.5 Double-clicking

`run_item()` decides what a double-click does:

1. A directory, an archive (not inside another archive, and without Shift held), or an application with Shift held, opens as a viewer. With ADJUST, the old viewer closes.
2. Otherwise, a file inside an archive is first copied to the scratch directory. With Shift held, the type is &FFF (Text).
3. If `ro_download_refused()` refuses the file, the filer reports `This came from the network. Move it out of Downloads before you run it.` and stops.
4. If the path is 212 bytes or longer, the filer reports `The path is too long to pass to an application`.
5. With Shift held, `ro_edit()` runs the edit action of the file's own type, `Alias$@EditType_XXX`, if there is one, and nothing more is done. A language's `!Boot` sets it to open a program in its editor.
6. An application is noted as the latest used with `ro_app_used()`. The filer broadcasts a recorded Message_DataOpen and remembers the path and type under the message's reference. With ADJUST, the viewer closes.
7. If a task answers with Message_DataLoadAck, the filer forgets the entry. If the message returns unclaimed, the filer runs the file with `ro_filer_run_as(path, type)` and reports any error. ARM code is then run with the object's directory as the current one.

```mermaid
sequenceDiagram
    participant U as User
    participant F as filer
    participant W as wimpd
    participant T as Other task
    U->>W: double-click on a file
    W->>F: mouse click, buttons 4
    F->>W: DataOpen, recorded broadcast
    alt a task loads it
        W->>T: DataOpen
        T->>W: DataLoadAck
        W->>F: DataLoadAck
        F->>F: forget the entry
    else no task claims it
        W->>F: the message returns, reason 19
        F->>F: ro_filer_run_as(path, type)
    end
```

### 8.6 Menus and dialogue boxes

The Filer menu has these items:

- **Display**: Large icons, Small icons, Full info, then Sort by name, type, size and date. A choice sets the mode or the order and lays the viewer out again.
- **File 'name'**, **Dir. 'name'**, **App. 'name'** or **Selection**, shaded when nothing is selected and cut to 60 characters. Its submenu holds Copy and Rename (each for exactly one object), Delete, Access, Count, Info (for exactly one object), Find, Set type and Stamp.
- **Select all** and **Clear selection**.
- **Options**: Confirm all, Verbose, Force, Newer, Confirm deletes and Faster. A choice toggles the option and saves the options. Confirm all and Confirm deletes exclude each other. Changing Verbose broadcasts Message_FilerControlAction.
- **New directory**, which leads to a dialogue box.
- **Open parent**.

The Access submenu holds Protected, Unprotected, Public, Private and Access details. Delete, Count, Stamp and the first four Access items start a Filer_Action job on the selection. The Access items always add `OPT_RECURSE`. Their access words are these, where L is locked, OW and PW are owner and public write, and PR is public read:

| Item | Keep | Set |
|---|---|---|
| Protected | everything but L, OW and PW | L |
| Unprotected | everything but L and OW | OW |
| Public | everything but PR | PR |
| Private | everything but PR and PW | nothing |

The attribute bits are `AT_OWNER_READ` (1), `AT_OWNER_WRITE` (2), `AT_LOCKED` (8), `AT_PUBLIC_READ` (&10) and `AT_PUBLIC_WRITE` (&20).

When a choice is made with ADJUST, the filer opens the menu again at the same place, as RISC OS does, with its ticks and shading as the choice has left them.

When the Wimp sends Message_MenuWarning for an item that leads to a dialogue box, the filer fills the box and opens it as a submenu with `wimp_create_sub_window()`, with the caret at the end of its text. Rename and Copy get the object's name, New directory gets `Directory`, Find is empty, and Set type gets the type name of the first selected object (`Data` for a directory). When the Wimp sends Message_MenusDeleted, the filer drops the temporary selection.

A dialogue box acts when the user presses Return. `dialogue_done()` does this:

1. It strips trailing spaces and refuses a Linux leaf of `.` or `..`.
2. New directory makes the directory with mode 0755.
3. Rename refuses an empty name, a name containing `.`, and a name that exists, then renames the object, keeping its type suffix.
4. Copy starts an `ACT_COPYLOCAL` job, or copies in its own process if Filer_Action cannot start.
5. Set type turns the text into a type with `ro_type_from_name()`, or reports `'x' is not a file type` and leaves the menu open. Otherwise it starts an `ACT_SETTYPE` job.
6. Find starts an `ACT_FIND` job with the text as the pattern.
7. Unless it reported an error, it closes the menu. It reads the viewer again.

The Access details box has a Yes and a No radio icon for each of Locked, Owner read, Owner write, Public read and Public write, a Recurse option and an OK button. When it opens, Yes is set if every selected object has the attribute, No if none has it, and neither if they differ. A click on Yes or No sets it and clears its partner, and ADJUST on a set one clears it. OK keeps every attribute whose row is undecided, sets the attributes whose Yes is set, clears the attributes whose No is set, and starts an `ACT_ACCESS` job, adding `OPT_RECURSE` only when Recurse is ticked. OK with SELECT closes the menu. OK with ADJUST leaves it open.

The Info box shows five lines for the one selected object: `Name:`, `Type:`, `Size:` (a dash for a directory or an application), `Access:` and `Date:`.

### 8.7 The icon bar

- SELECT or ADJUST on a disc opens a viewer of its root.
- MENU opens the menu `HostFS`, with Open, Free and Quit, 64 units left of the pointer and just above the icon bar. A removable disc's menu has Eject before Quit.
- Eject sends `eject NAME` to the mount service on `$ROSLIN_MOUNT_SOCK` or `/run/roslin/mount/sock`, or runs `roslin-shares eject NAME` when no service answers ([removable discs](K17-netd.md#816-removable-discs)). A refusal is shown as "The disc NAME cannot be ejected: " and the service's words.
- Free reads `statvfs()` and shows the disc's Size, Free and Used in a window called `Free on <disc>`, in the centre of the screen. The window is opened on its own, not from a menu, so it has a back icon and a close icon; a click on the close icon closes it.
- Quit ends the poll loop, empties the scratch directory and closes the task.

### 8.8 Drags

When a drag ends, the filer acts on the kind of drag:

1. A selection box selects every object that it touches, or toggles them when ADJUST started it.
2. A drag of objects reads the pointer. Shift held makes it a move.
3. Over no window, the filer looks in the mirror's icon bar. On one of its own disc icons, it copies the objects into the disc's root. On another task's icon, it sends a Message_DataLoad for each object to that task, with window -2.
4. Over another viewer, it copies or moves the objects there and reads both viewers again. Over the same viewer, it does nothing. In a viewer of the Apps, an application of the system's is not copied: a line in Home's `Apps/.folders` says where it is shown from then on. One of Home's is moved.
5. Over another task's window, it sends a Message_DataLoad for each object to that window.

An archive member is copied to the scratch directory before it is sent in a Message_DataLoad.

`copy_objects()` copies or moves the objects:

1. If both the source and the destination are inside archives, it refuses with `Copy from an archive to a directory first, then into the other archive`.
2. If only the source is inside an archive, it copies each object out, asking once for each object whether to replace what is there. Without the Force option a locked file that is there is kept (K18-R19), and a box says how many were.
3. If only the destination is inside an archive, it copies each object in and then closes the archive, which makes the writes durable. A move into or out of an archive is only a copy.

   In 2 and 3 every object is tried, whatever fails before it. One box then names those that could not be copied: as many as fit on its line, and how many more, with each name on standard error.
4. Otherwise it starts an `ACT_MOVE` or `ACT_COPY` job.
5. If Filer_Action cannot start, it transfers each object in its own process with `transfer()`. It asks before replacing an object. A move first tries to rename the object. Otherwise the object is copied, and a move then deletes the original. When an object is replaced, the copy is written to `.<leaf>.part` beside it, and the old object is deleted and the copy renamed only when the copy is complete. The fallback copy skips FIFOs, sockets and devices.

### 8.9 Starting a job

`start_action()` does this:

1. It calls `wimp_start_task()` with the quoted path of `filer_action`. It fails if the path is empty, the call fails or the task handle is not positive.
2. It adds the task handle to `g_actions`, which keeps four.
3. It sends Message_FilerSelectionDirectory with the directory, then one Message_FilerAddSelection for each leaf.
4. For Access and Set type, it sends one Message_FilerAction of 32 bytes with three words: the operation, the options and the argument word. For the other operations, it sends Message_FilerAction with the operation and options in its first 8 bytes and the text after them.

Every message is sent unrecorded (reason 17) to the new task. The filer does not wait for the task. When `start_action()` fails, the filer copies, moves, copies under a new name or deletes in its own process. For Count, Access, Set type, Stamp and Find it reports `Filer_Action cannot be started`.

```mermaid
sequenceDiagram
    participant F as filer
    participant W as wimpd
    participant A as filer_action
    F->>W: Wimp_StartTask filer_action
    W->>A: start the process
    A->>W: Wimp_Initialise
    W->>F: the new task handle
    F->>A: FilerSelectionDirectory
    F->>A: FilerAddSelection, one per leaf
    F->>A: FilerAction
    loop while working
        A->>A: slice of up to 100 ms
        A->>F: FilerChanged, at most every 0.5 s
    end
    A->>F: FilerChanged, final
    A->>W: Wimp_CloseDown
```

### 8.10 Filer_Action taking a job

1. Filer_Action becomes the task `Filer Action Window` and makes its window, which it does not open.
2. Message_FilerSelectionDirectory sets the source directory and clears the leaves. Message_FilerAddSelection adds a leaf if it is not empty. `take_text()` joins each text from its parts.
3. The first part of Message_FilerAction gives the operation and options, and its sender becomes the filer to tell of changes. Access and Set type take their argument from word 2. The others join their text from byte 8.
4. Filer_Action checks the job. If the operation is outside 0 to 9, the directory is not absolute, or a leaf is `.`, `..` or contains `/`, it ends.
5. `start()` sets the working options from the options word. Confirm deletes means Confirm for deletes only, and Count and Find never confirm. It reads `FilerAction$Pace`, clamped to 0 to 1,000,000 microseconds. It sets the count labels and the summary text (the object's name, `<many>` or `<nothing>`), makes the top frame and adds up the bytes. It shows the window if Verbose is on.

### 8.11 Filer_Action's states

```mermaid
stateDiagram-v2
    [*] --> Waiting
    Waiting --> S_NEXT : job checked
    Waiting --> [*] : bad job or 30 s
    S_NEXT --> S_DO : object taken
    S_NEXT --> S_CONFIRM : Confirm on
    S_NEXT --> S_FOUND : Find matched
    S_NEXT --> S_DONE : no objects left
    S_CONFIRM --> S_DO : Yes or Quiet
    S_CONFIRM --> S_NEXT : No
    S_DO --> S_NEXT : object done
    S_DO --> S_ERROR : fault
    S_ERROR --> S_DO : Retry or Restart
    S_ERROR --> S_NEXT : Skip
    S_FOUND --> S_NEXT : Continue
    S_DONE --> S_FINISHED : a count, or locked items left
    S_DONE --> [*] : nothing to show
    S_FINISHED --> [*] : OK
```

Abort ends the task from any state. Message_Quit does the same. While a file is being copied, the state stays S_DO, and each step copies one more piece.

While it has work and is not paused, Filer_Action polls with `wimp_poll(0)`, so that a null event comes back at once. Otherwise it waits with `wimp_poll_idle()` for up to 1000 ms, or less when the window is due to close.

On each null event, `slice()` calls `step()` until 100 ms have passed (1 s with Faster) or the task must wait for the user. After each object it takes it sleeps for the pace, if one is set. Then it brings the counts up to date (for copies, the top count is the bytes still to go), redraws the fields, and tells the filer of changes.

`step()` acts on the state:

- **S_NEXT** takes the next node with `next_node()`. Count and Find do their work at once. Newer skips an object that is not newer. Access and Stamp skip the second visit of a directory. If Confirm is on, the state becomes S_CONFIRM. Otherwise it becomes S_DO.
- **S_DO** calls `do_copy()`, `do_move()`, `do_delete()`, `do_access()`, `do_settype()` or `do_stamp()`. On a fault it shows the error and the state becomes S_ERROR. When the object is done, the state becomes S_NEXT.
- **S_DONE** shows `Finished` with an OK button after a Count, and `N locked item(s) not deleted` with an OK button after a delete that left locked objects. Otherwise it closes any copy, tells the filer of the last changes, closes down and exits with status 0.

### 8.12 Copying a file

1. `there_now()` finds what is at the destination: an object with the exact name, or else an object that the desktop shows under the same name (from the frame's `there` map). A copy under a new name matches only the exact name at the top level.
2. If the destination is the source (the same device and inode), there is nothing to do. A directory at the destination is a fault. A locked destination is a fault unless Force is on.
3. Filer_Action opens the source with `O_RDONLY | O_NOFOLLOW | O_NONBLOCK` and checks with `fstat()` that it is the same regular file that `lstat()` found. It removes any temporary file that an earlier copy left, and then opens the temporary file `<dstdir>/.FilerAction-<pid>.part` with `O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW` and the source's mode with owner read and write added.
4. Each step reads and writes 256 KiB.
5. At the end of the file it calls `fsync()` for a copy move, closes the file, removes the object it replaces, renames the temporary file to the destination, and copies the times (with `utimensat()`) and, for files, the access attributes.
6. A copy move then removes the source. The changed directories are recorded for the filer.

A symbolic link is copied as a new link with the same target, and a FIFO is made again with `mkfifo()`. In both cases an object already at the destination is removed first. A directory is made at the destination with its source's mode plus owner access, or an existing directory of that name is used. A file of that name is replaced by the new directory. The directory's own mode and times are set after its contents are done, so that a read-only directory can still be filled.

### 8.13 Moving, deleting and the other operations

A move refuses a locked object unless Force is on, and refuses to move a directory into itself (checked with `realpath()` on both sides). It renames the object when nothing is at the destination. If the rename fails with `EXDEV`, or something is at the destination, the move becomes a copy move, which Newer may skip. The copy is synced before the source is removed.

A delete skips a locked object, and the whole of a locked directory, unless Force is on, and counts what it skips. `ENOTEMPTY`, `EEXIST` and `ENOENT` from `rmdir()` or `unlink()` are not errors. A symbolic link is never locked.

Access skips links and counts them. It goes into directories only with `OPT_RECURSE`. It applies to directories as well as files.

Set type leaves directories alone and counts them in the top count. It renames each file with `ro_set_type()`, which adds, changes or removes the `,xxx` suffix.

Stamp sets each object's times to now with `utimensat()`, passing no times and the flag `AT_SYMLINK_NOFOLLOW`, and always goes into directories.

Find matches each name against the pattern, ignoring case. `*` matches any run of characters and `#` matches one. When it finds a match, the state becomes S_FOUND and the title ends in `Found`. A found directory whose name does not start with `!` gets the buttons of `kOpen`. Anything else gets `kRunView`.

### 8.14 The progress window and its buttons

The window is 800 x 296 units, or 636 units high while it shows an error. It holds the title, the path of the object being worked on, the two counts, a progress bar and five buttons. The title is `<operation title> - <info>`, where the info is Reading or Writing, the confirm verb, `Error [when reading|writing]`, `Disc full ...`, `Paused [reading|writing]`, `Found` or `Finished`. Counts are written with commas, such as 3,000. With Faster on, a copy's top count shows `-`.

The buttons act as follows:

| Button | Action |
|---|---|
| Abort | End the task at once. |
| Pause | Pause. The title shows `Paused`, and the button becomes Continue. |
| Continue | End a pause. After Find has found an object, go on searching, inside the object if it is a directory. |
| Faster, Slower | Toggle Faster. |
| No, Skip | Pass over the object, and everything in it if it is a directory, dropping a partial copy. |
| Yes | Do the object. |
| Quiet | Turn Confirm off and do the object. |
| Retry, Restart | Drop the partial copy and do the object again from its start. |
| Run | Run the found application or file with `ro_run()`. |
| Open, View | Broadcast Message_FilerOpenDir for the found directory, or for the found object's parent. |
| OK | End the task. |

While the window waits for the user, Escape presses the first button, or OK when that is the only one. Return in Confirm presses Yes. Filer_Action passes every other key on to other tasks with `wimp_process_key()`. MENU on the window opens the Options menu, with Faster, Confirm, Verbose, Force and Newer.

With Verbose on, the window opens at once. With Verbose off, it opens only to ask or to tell, and closes 2 s after the question or message has been answered.

### 8.15 Archives

On Linux, the filer shows an archive as a directory. An archive's entries carry RISC OS load and execution addresses. When `(load & 0xFFF00000) == 0xFFF00000`, the type is `(load >> 8) & 0xFFF` and the date is a 40-bit count of centiseconds since 1900, `((load & 0xFF) << 32) | exec`. An entry of type 2 is a directory. Names in an archive swap `.` and `/` against Linux leaves.

Copying out of an archive keeps each member's type and date. It refuses a member name that is empty, `.`, `..` or contains `/`, and the path it writes must stay under the destination. It opens each file with `O_CREAT | O_EXCL | O_NOFOLLOW` and refuses a link in place of a directory. A directory is copied with everything in it, and one member that cannot be copied does not stop the rest; the filer then says that something in it could not be copied. The other objects chosen are copied too. Copying into an archive skips names inside a directory that start with `.`, and says how many it skipped. It stores each file's type and modification time in the entry's load and execution addresses, in the form above. Only Zip and Tar archives are written.

### 8.16 Interactive help

The filer answers Message_HelpRequest when the pointer is over a disc icon, a viewer's background, an object in a viewer or one of its menu items. The text uses RISC OS Filer help tokens. When the pointer is over nothing of the filer's, it does not answer. [Help](../minor/M04-help.md) describes the help system.

### 8.17 Booting applications

Booting is done by a process of its own, this program started as `filer --boot`, so that an application whose `!Boot` goes wrong cannot take the filer with it. `boot_list()` starts it:

1. It gives the process the applications' paths on its standard input, each ended by a NUL.
2. The process calls `ro_boot()` for each, and writes `b` before it and `e` after it on descriptor 3. The filer waits for that.
3. If the process ends inside one, or 2 seconds go by with nothing said, that application is the fault. It is noted, and another process goes on after it.

What a `!Boot` sets is kept by wimpd, so it outlives the process. If no process can be started, the filer boots the applications itself.

`every_app()` gives the order at the start: the system's Apps, the `Apps` of each disc that is no share and not removable, and Home's, each directly in Apps and then in its folders. With `--discs` and no `--apps`, the system's are left out.

Every two seconds `look_at_apps()` reads Home's Apps and its folders. An application counts once it has a `!Run` or a `!RunImage`. It is known by its `!Boot`'s and its sprites' times and sizes, and one that is new or changed is booted when two looks agree, since the first may see half of a copy. For one that is taken out, `forget_apps()` removes the variables that name its directory (K18-R30).

## 9. Concurrency and resources

The filer is single-threaded and event-driven around `wimp_poll_idle(0, &ev, 1000)`. Each long operation runs in its own Filer_Action process, which the filer never waits for, so several jobs may run at once. Each job's temporary file name contains its process id, so jobs do not collide.

Filer_Action is single-threaded too. It does about 100 ms of work for each null event, so its window, the filer and every other task keep answering while it works.

Two paths tell the filer of changes: Message_FilerChanged from Filer_Action, and the filer's own check of each viewer's modification time once a second. The filer joins long FilerChanged texts for each sender in a static map.

The filer does wait for its boot process: for as long as the applications take, and for at most 2 seconds after the last sign of life.

The fallback operations that the filer does in its own process (transfer, copy and delete of trees, and copies into and out of archives) block its poll loop until they end. Archive writes are made durable by `ro_archive_close()` before `copy_objects()` returns.

## 10. Errors and failure

The filer reports errors with `report()`, which opens an error box titled `Error from Filer` with an OK button. Typical texts are:

- `'x' is not a directory` and `Cannot make a viewer`
- `Cannot make the directory 'x'`, `'x' already exists` and `Cannot rename 'x'`
- `'x' is not a file type`
- `Filer_Action cannot be started`
- `The path is too long to pass to an application`
- the Downloads refusal, `File 'x' not found`, the error from `ro_run()`, `ro_filer_run_as()` or `ro_edit()`, `Cannot run that` and `Cannot edit that`
- `'x', or something in it, could not be copied out of the archive`, `2 objects, or something in them, could not be copied out of the archive: 'x', 'y'`, both also with `into the archive`, `1 file there already is locked, and was not replaced`, `2 hidden objects were not copied into the archive: the name begins with a dot, which the Filer does not show` and `Copy from an archive to a directory first, then into the other archive`
- `Not made ready: !Foo (its !Boot did not end). The other applications are.`, with `its !Boot went wrong` for one that ended its process, up to three names and the number of the rest
- `The folder of 'x' could not be changed`
- `The disc x cannot be ejected: ` and the reason
- `Cannot copy a directory into itself`, and texts of the form `Cannot open 'x'`, `Cannot write 'x'`, `Cannot copy 'x'`, `Cannot delete 'x'`, `Cannot read 'x'`, `Cannot make 'x'`, `Cannot replace 'x'`, `Cannot read the link 'x'` and `Cannot make the link 'x'`

Questions use a box titled `Message from Filer` with OK and Cancel, such as `'x' already exists. Replace it?`.

A command that fails in a `!Boot`, and an archive that cannot be listed, go only to standard error, as lines beginning `filer:`. An application whose `!Boot` ends its process or does not end is named in a box too (`tell_bad()`).

A directory that cannot be read gives an empty viewer. A viewer whose directory has gone closes on a later tick, with no message.

Filer_Action shows its errors inside its own window, which grows to 636 units high. A read or write fault during a copy gets the buttons of `kRestart`. Other faults get `kNoRestart`. The task then waits for the user. A locked object gives the text `This item is locked to stop changes being made to it`. A directory copied or moved into itself gives `'x' cannot be copied into itself` or `'x' cannot be moved into itself`. Only a failure of Run and a path too long for Message_FilerOpenDir use an error box, titled `Error from Filer Action Window`. The text for the long path is `The path is too long to pass to the filer`.

A malformed job ends Filer_Action silently. Abort never leaves a partly written file, because `close_copy(false)` removes the temporary file.

## 11. Configuration

| Setting | Effect |
|---|---|
| `$ROSLIN_DISCS`, or `filer --discs` | The discs, as `Name=path` pairs separated by `;`. Without it, Home and the Linux mounts. |
| `$ROSLIN_HOME` | Holds `Choices/Filer`, `Choices/Launch`, `Choices/AppsUsed` and `.filer-archive`. Without it, `$HOME/.roslin` is used. |
| `$HOME` | The Home disc. Its `Apps` holds the user's applications. |
| `$ROSLIN_RES` | The system's Apps is the directory `Apps` beside it. Without it, `/roslin/res` is used. |
| `$ROSLIN_MOUNT_SOCK` | The mount service's socket, for Eject. Without it, `/run/roslin/mount/sock` is used. |
| `Choices/Filer` | One line, `options` followed by option names from Confirm, Verbose, Force, Newer, ConfirmDeletes and Faster, read without regard to case. The filer writes it through `Filer.new` and a rename. Without the file, only Verbose is on. |
| `FILER_DEBUG` | Traces clicks, drags and messages to standard error. |
| `FilerAction$Pace` | Microseconds of sleep after each object, from 0 to 1,000,000, for tests. |
| `Wimp$SolidDrags` (through `wimp_solid_drags()`) | A DragASprite drag instead of a dashed box. Solid drags are on unless the variable is set to `0`. |
| `/run/roslin-shares/` | Where SMB shares are mounted to become discs. |
| `/run/roslin-discs/` | Where the mount service mounts removable discs. |
| `Resources:$.SparkFS.Sprites` | The sprites for archive file types. |
| `Resources:$.FileTypes.Sprites` | The sprites for named types that no application gives one. |
| `File$Type_XXX`, `Alias$@RunType_XXX`, `Alias$@EditType_XXX` | Set by applications' `!Boot` files. They give the type names, the commands that run each type and those that edit it. |

`filer_action` must lie in the same directory as the `filer` binary.

## 12. Security

- Copies never write through links. The temporary file and every file extracted from an archive are opened with `O_EXCL` and `O_NOFOLLOW`.
- Filer_Action checks the opened source with `fstat()` against the device and inode that `lstat()` found, so that an object swapped in between is not copied.
- FIFOs, sockets and devices are never opened for reading. A FIFO is made again at the destination with `mkfifo()`. Sockets and devices are skipped.
- A copy or move into itself is checked with `realpath()` on both sides.
- Archive member names are confined. A name that is empty, `.`, `..` or contains `/` is refused, and the path that `ro_save_path()` returns must stay under the destination.
- The scratch root must be a real directory owned by the user, of mode 0700. Each extracted file gets a directory of its own made by `mkdtemp()`.
- Filer_Action checks its job: the directory must be absolute and each leaf must be a single name.
- The filer refuses a `filer_action` path that holds `"`, because it starts the program inside quotes.
- Nothing runnable is run or opened from inside the user's Downloads folder, even through links or archives (HLD-R24).
- An application's `!Boot` runs only under a trusted root (HLD-R25). An application elsewhere, such as on a USB stick, shows its sprite but runs none of its commands until the user runs it.
- Locked objects are kept unless Force is on.
- FilerQuery is answered for any sender, and its replies give window positions, object positions and paths.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Filer poll wait | 1000 ms |
| Viewer change check | at most once a second |
| Look for shares, removable discs and Home's applications | every 2 s, on even seconds |
| One application's `!Boot` | 2 s |
| Applications in `Choices/AppsUsed` | 12 |
| Vanished viewers closed per tick | 1 |
| Message data | 236 bytes |
| Paths in DataOpen, DataLoad and DataSaveAck | below 212 bytes |
| Paths in Filer_Action's FilerOpenDir | below 228 bytes |
| Disc name on the icon bar | 15 characters |
| File menu item title | 60 characters |
| Filer_Action handles remembered | 4 |
| Viewer cascade | 48 units, 8 places |
| Viewer height | 280 to 900 units |
| Viewer width | at most the screen width less 200 units |
| FilerQuery fields | 6 (filer), 4 (Filer_Action) |
| Filer_Action reply fields | 60 characters, the path its last 90 |
| Filer_Action slice | 100 ms, or 1 s with Faster |
| Filer_Action copy piece | 256 KiB |
| Filer fallback copy buffer | 64 KiB |
| FilerChanged interval | at least 500 ms |
| Window close delay with Verbose off | 2 s |
| Filer_Action idle exit | 30 s |
| `FilerAction$Pace` | at most 1 s |
| `readlink()` and `ro_host_path()` buffers | 4096 bytes |

Filer_Action is required to copy 3,000 files of 16 KiB in 30 directories, 49,152,000 bytes in all, within 120 s while the filer keeps answering. The `actiontest` suite checks this figure.

## 14. Verification

The suites are named in `tests/suites.tab` and run as [build and test](K20-build-test.md) describes. `tests/run-box.sh` stages the programs in a test box.

| Suite | What it checks | Requirements |
|---|---|---|
| `filertest` (`tests/filertest.cpp`) | The disc icon; a removable disc under `/run/roslin-discs/` with its icon, its four-item menu and Eject sent to a stand-in mount service, and a plain disc's menu with no Eject; opening the root; types and sprites from names; booting and the types `!Boot` files claim; selection by SELECT, ADJUST and box; running by type and by `!Run`; Shift opening an application; `*Filer_Run`, `*Filer_OpenDir` and `*Filer_CloseDir`; DataOpen claimed; drag copy and Shift-drag move; the Pinboard; Rename, Set type, New directory, Delete and Full info; DataLoad and DataSave into a viewer; the untrusted-root boot rule; the Downloads refusals; the menu's ticks after a choice with ADJUST; the edit action; 300 applications booted with some that fail, loop or wait; applications put in, changed and taken out; Apps in folders, with the user's own; Quit | K18-R01 to K18-R04, K18-R06, K18-R08, K18-R25 to K18-R33, K18-R37 |
| `launchtest` (`tests/launchtest.cpp`) | !Launch with a filer beside it: the order of the applications, and those used lately | K18-R35, K18-R36 |
| `actiontest` (`tests/actiontest.cpp`) | The default options and Newer kept in `Choices/Filer`; a background copy of 3,000 files with the filer answering meanwhile; Pause, Continue and Abort with no partial file; Confirm; Newer; locked errors with Abort, Skip, Restart and Retry; Force; locked delete; Count; the Access items and Access details; Set type; Stamp; Find with Run, View and Continue; deleting a tree; Verbose off; FIFOs; links; copying into itself; malformed jobs | K18-R05, K18-R10, K18-R11, K18-R14 to K18-R24 |
| `dragtest` (`tests/dragtest.cpp`) | The filer as one party in the drag and data transfer tests | |
| `helptest` (`tests/helptest.cpp`) | Help for a viewer object, the background, the close icon and menu items | |
| `sharestest` (`tests/sharestest.cpp`) | A share mounted under `/run/roslin-shares/` appears as a disc, and its icon goes when the share is released. This test is not listed in `tests/suites.tab`. It runs in a virtual machine started by `tests/vmtest.py --shares`. | K18-R01 |
| `samplestest` (`tests/samplestest.cpp`) | Every sample in Home's `Documents.Samples`, archives included, double-clicked in a filer of its own | K18-R08, K18-R12 |
| `stage4-archives` (`tests/stage4test.cpp`, part `filer-archives`) | Browsing Zip and other archives, copying out and copying in | K18-R12 |

K18-R07, K18-R09, K18-R13 and K18-R34 have no test of their own. `launchtest` starts !Launch itself, as the filer would.

## 15. Known limitations

- The archive library is linked only into the Linux builds, so on the Mac host archives do not open as directories.
- SMB share discs and disc discovery from `/proc/mounts` work only on Linux.
- Without Filer_Action, only copy, move, copy under a new name and delete are done in the filer's own process. Count, Access, Set type, Stamp and Find report `Filer_Action cannot be started`, which RISC OS does not.
- The fallback operations and archive copies block the filer's event loop.
- A copy from one archive straight into another is refused. A move into or out of an archive is only a copy. Only Zip and Tar can be written.
- Retry and Restart do the same: both start the object again from its beginning.
- Filer_Action has no help texts. It does not answer Message_PreQuit, the message with which RISC OS lets a task object to a shutdown.
- There is no display delay. With Verbose on, the window opens at once.
- The options are kept in `Choices/Filer`, not in CMOS RAM, the small battery-backed memory in which RISC OS keeps settings. They are read only at start.
- The tick closes at most one vanished viewer each second.
- Dot-files are always hidden in viewers.
- The interactive help for a removable disc does not name Eject: its text for the third item is Quit's, and Quit has none.
- The icon bar menu is titled `HostFS` for every disc, and the Free window shows only Size, Free and Used.
- A DataLoad from another task is copied in by Filer_Action, which asks about replacing only as Filer_Action's options say.
- Dialogue boxes act only on Return. They have no OK buttons.
- FilerQuery is a test hook that any task can use.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), especially [security](../01-high-level-design.md#104-what-a-program-may-run) and [RISC OS names on Linux files](../01-high-level-design.md#112-risc-os-names-on-linux-files)
- [The glossary](../glossary.md)
- [wimpd, the window server](K01-wimpd.md)
- [The Wimp protocol, the mirror and event rings](K02-wimp-protocol.md)
- [libriscos: the Wimp client library](K03-libriscos-wimp.md)
- [libriscos: the OS layer](K04-libriscos-os.md)
- [System SWIs](K08-swi-system.md), for FileSwitch, which shows archives as directories to programs written for RISC OS
- [Graphics: the look](K10-gfx-look.md)
- [roslin-init and the machine](K12-init.md)
- Folders of applications and !Launch
- [Declaritive: declared windows](K13-declaritive.md), whose save boxes save into viewers
- [Build, packaging and test system](K20-build-test.md)
- [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md)
- [Network settings and the Keyring](../minor/M03-network-keyring.md)
- [Help, StrongHelp and the manuals](../minor/M04-help.md)
- [Shared libraries](../minor/M16-shared-libraries.md), for the archive library
