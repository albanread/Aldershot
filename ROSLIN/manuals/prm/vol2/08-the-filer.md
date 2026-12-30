# The Filer

## Introduction and Overview

The Filer shows the discs and their directories, and is used to open, copy and move files and to pass them to other programs. ROSLIN's Filer is one Wimp task, `filer`, that does the work of two RISC OS programs: a filing system's filer, which places the discs on the icon bar, and the Filer itself, which shows directories in viewers. Each long operation is carried out by a separate task, `filer_action`, as RISC OS's Filer_Action does.

A program meets the Filer through messages. A file dragged from a viewer arrives as Message_DataLoad, a double-clicked file as Message_DataOpen, and a save dragged to a viewer is answered with Message_DataSaveAck. This chapter describes those messages and the Filer's own.

The Filer is written with the C calls of `riscos_wimp.h`. Its sources are `apps/filer/filer.cpp` and `apps/filer_action/filer_action.cpp`, and the messages between the two are in `apps/filer_action/fileraction.h`.

## Overview

### The programs

| Program | Usage | Task name |
|---|---|---|
| `filer` | `filer [--discs "Name=path;Name=path"] [--apps SYSTEM HOME]` | `Filer` |
| `filer_action` | started by the Filer, no arguments | `Filer Action Window` |

`--apps` names the two directories of applications to use in place of the system's and Home's, for tests.

`filer_action` must be in the same directory as `filer`. It exits after 30 s if no Message_FilerAction has arrived.

### Discs

The discs are taken from `$ROSLIN_DISCS`, which has the form `Name=path;Name=path` (`--discs` sets it). If that is not set, the discs are Home (`$HOME`) and, on Linux, each mounted filing system of a type that holds discs. SMB shares mounted under `/run/roslin-shares` and removable discs mounted under `/run/roslin-discs` appear as discs when they are mounted, with a number after a name that another disc already has (`Home2`). The Filer checks every two seconds. A removable disc's icon bar menu has Eject.

A Linux path is shown to RISC OS programs from the root of the disc it is on, as `HostFS::Home.$.Documents.Note`, or from `HostFS::Host.$`, Linux's root.

### Viewers

A viewer shows the objects of a directory as large icons, small icons or with full information, sorted by name, type, size or date. SELECT selects an object, ADJUST adds it to the selection or removes it, and a drag on the background selects the objects in a box. Each viewer checks its directory once a second and reads it again if it has changed. Names beginning with a dot are not shown.

An application seen in a viewer is booted, as *Filer_Boot does: its `!Boot` file is run, or its `!Sprites` file is loaded, so that its icon and its file types are known. The applications in each disc's `Apps` directory, and in the folders inside it, are booted when the Filer starts.

Archives (Zip, Tar and the others SparkFS reads) open as directories on Linux. A file inside one is copied to a scratch directory before it is opened or passed to a task. Files dropped on a Zip file's viewer are written into the archive.

## Technical details

### Double-clicking

```mermaid
sequenceDiagram
    participant F as Filer
    participant W as wimpd
    participant T as Other task
    F->>W: DataOpen, recorded
    W->>T: DataOpen
    alt the task loads it
        T->>F: DataLoadAck
    else nobody claims it
        W-->>F: returned, reason 19
        F->>F: run by type
    end
```

*Opening a file*

A double click on a directory opens it in a viewer. With ADJUST, the viewer that was clicked in closes. With Shift held, an application opens as a directory. For an application or a file the Filer broadcasts Message_DataOpen, recorded:

1. A task that loads files of that type answers with Message_DataLoadAck and loads the file.
2. If the message returns unclaimed, the Filer runs the object by its type (`Alias$@RunType_XXX`) and reports any error.

With Shift held, a file is edited. If an application has set `Alias$@EditType_XXX` for its type, that command is run. Otherwise the type offered is &FFF, so that an editor loads the file as text. A file in the Downloads directory is refused: "This came from the network. Move it out of Downloads before you run it." A path of 212 bytes or more is refused: "The path is too long to pass to an application".

### Drags

When a drag of objects ends:

- over another viewer, the objects are copied there, or moved if Shift is held;
- over one of the Filer's disc icons, they are copied to the disc's root;
- over another task's window, or another task's icon bar icon, the Filer sends that window or icon a Message_DataLoad, recorded, for each object.

When a drag is solid (`Wimp$SolidDrags` is not "0"), the Filer drags the object's sprite with DragASprite.

### Saving to a viewer

A save box dragged to a viewer or a disc icon sends the Filer Message_DataSave. The Filer answers with Message_DataSaveAck, containing the path to save to in that directory, with a `,xxx` suffix added where the name does not give the type. The Message_DataLoad that follows makes the viewer show the new file, and the Filer acknowledges it. A file of the same name and a different type is replaced, as on RISC OS.

### Operations

Copy, move, delete, count, access, set type, stamp and find are each done by a Filer_Action task, one task for each operation. The Filer does not wait for the task. It starts it with Wimp_StartTask and tells it the directory, the objects, the operation and the options by messages, and the task tells the Filer which directories it changed. If the task cannot be started, the Filer does a copy, a move or a delete itself, and the other operations report "Filer_Action cannot be started".

A text too long for one message (a message has 236 bytes of data) continues in further messages of the same number. A message whose text fills its data to the end, with no zero byte, means that more follows.

### Options

The options are Confirm all, Verbose, Force, Newer, Confirm deletes and Faster. They are kept in `$ROSLIN_HOME/Choices/Filer` as one line, such as `options Verbose Newer`, and read when the Filer starts. Without the file, only Verbose is on. RISC OS keeps them in CMOS RAM.

## The messages

### `Message_FilerOpenDir` (&400)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The filing system number |
| +24 | Flags |
| +28 | The directory's path |

**Use**

Opens a viewer of the directory. *Filer_OpenDir broadcasts it. The path is converted from a RISC OS name if it is one.

**Related messages**

Message_FilerCloseDir

### `Message_FilerCloseDir` (&401)

**Message block**

As Message_FilerOpenDir.

**Use**

Closes the viewer of the path and every viewer below it. *Filer_CloseDir broadcasts it.

### `Message_FilerSelectionDirectory` (&403)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The directory that contains the objects, a Linux path terminated by a zero byte |

**Use**

The first message of a job, from the Filer to Filer_Action. It clears the list of objects.

### `Message_FilerAddSelection` (&404)

**Message block**

| Offset | Contents |
|---|---|
| +20 | One object's leaf name |

**Use**

One message for each object. The RISC OS Filer puts several leaf names in one message, with spaces between them. A Linux name may contain spaces, so ROSLIN sends one name in each message.

### `Message_FilerAction` (&405)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The operation |
| +24 | The options |
| +28 | The argument |

**Use**

Starts the job. A second Message_FilerAction is ignored. The operations are:

| Code | Name | Argument |
|---|---|---|
| 0 | `ACT_COPY` | The destination directory |
| 1 | `ACT_MOVE` | The destination directory |
| 2 | `ACT_DELETE` | None |
| 3 | `ACT_ACCESS` | A word: the attributes to keep (high 16 bits) and to set (low 16 bits) |
| 4 | `ACT_SETTYPE` | A word: the file type |
| 5 | `ACT_COUNT` | None |
| 6 | `ACT_COPYMOVE` | The destination directory: copy, then delete the originals |
| 7 | `ACT_COPYLOCAL` | The whole path of the copy: one object under a new name |
| 8 | `ACT_STAMP` | None |
| 9 | `ACT_FIND` | The name to look for |

The options are:

| Bit | Name | Meaning |
|---|---|---|
| &01 | `OPT_VERBOSE` | Show the progress window immediately |
| &02 | `OPT_CONFIRM` | Ask before each object |
| &04 | `OPT_FORCE` | Change locked objects too |
| &08 | `OPT_NEWER` | Copy only when the source is newer |
| &10 | `OPT_RECURSE` | Set access inside directories too |
| &20 | `OPT_CONFIRM_DELETES` | Ask before each object, for deletes only |
| &40 | `OPT_FASTER` | Work in slices of 1 s instead of 0.1 s |

### `Message_FilerControlAction` (&406)

**Message block**

| Offset | Contents |
|---|---|
| +20 | 1 to show Filer_Action windows, 2 to hide them |

**Use**

Broadcast by the Filer when Verbose is changed.

### `Message_FilerQuery` (&53D20)

**Message block**

A list of texts from +20, each terminated by a zero byte.

**Use**

This message is ROSLIN's own, for tests. The Filer answers with Message_FilerReply. The queries are:

| Query | Reply |
|---|---|
| `view PATH` | `ok` and the window handle of the viewer of that directory |
| `item WINDOW NAME` | `ok`, the screen x and y of the object's centre, 1 or 0 for selected, its type in hexadecimal and its sprite's name |
| `menu LEVEL ITEM ARROW` | `ok` and a point on that item of the open menu; ARROW `1` gives a point on its submenu arrow. Then 1 or 0 for ticked |
| `disc NAME` | `ok` and the disc's icon bar icon |
| `actions` | `ok` and the Filer_Action tasks started, the latest first |
| `options` | `ok` and the options as a number |
| `access ICON` | `ok`, the centre of that icon of the Access box, and 1 or 0 for selected |

### `Message_FilerReply` (&53D21)

**Message block**

A list of texts from +20, each terminated by a zero byte, beginning with `ok`, or the single text `error`.

### `Message_FilerChanged` (&53D22)

**Message block**

| Offset | Contents |
|---|---|
| +20 | A changed directory's path |

**Use**

This message is ROSLIN's own. Filer_Action sends it to the Filer that started it when a directory has changed, and the Filer reads the directory again if a viewer shows it. On RISC OS, UpCall_ModifyingFile tells the Filer the same.

### `Message_FilerRun` (&53D2F)

**Message block**

As Message_FilerOpenDir.

**Use**

This message is ROSLIN's own. *Filer_Run broadcasts it, and the Filer opens the object as a double click would.

## The commands

### `*Filer_OpenDir`

**Syntax**

`*Filer_OpenDir directory`

**Use**

Broadcasts Message_FilerOpenDir, so that the Filer opens a viewer of the directory.

### `*Filer_CloseDir`

**Syntax**

`*Filer_CloseDir directory`

**Use**

Broadcasts Message_FilerCloseDir.

### `*Filer_Run`

**Syntax**

`*Filer_Run object`

**Use**

Broadcasts Message_FilerRun, so that the Filer opens the object as a double click would.

## Application notes

### What a program must do

- To accept files from the Filer, answer a Message_DataLoad to your window or icon bar icon by loading the file and sending Message_DataLoadAck.
- To be opened by a double click, answer Message_DataOpen for your file types by sending Message_DataLoadAck and loading the file. Set `Alias$@RunType_XXX` in your `!Boot` file so that the Filer can start you when you are not running.
- To save to a viewer, send Message_DataSave to the window under the pointer when your save drag ends, write the file to the path in the Message_DataSaveAck, and send Message_DataLoad.

### Limits

- Only Zip and Tar archives can be written. A copy from one archive straight into another is refused, and a move into or out of an archive is only a copy.
- Filer_Action does not answer Message_PreQuit.
- The fallback operations, done in the Filer when Filer_Action cannot start, block the Filer's own poll loop.
