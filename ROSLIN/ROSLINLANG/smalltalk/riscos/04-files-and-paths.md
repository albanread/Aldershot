# Files, paths and system variables

ROSLIN runs on Linux, and its files are ordinary Linux files. The desktop shows them with RISC OS names. For example, `/home/user/Documents/Notes,fff` appears as `HostFS::Home.$.Documents.Notes`, a Text file. The suffix after the comma is the RISC OS file type in hexadecimal, and a file without one takes its type from its extension. The Smalltalk engine is a Linux program, so every path it handles is a Linux path. This chapter explains where the two kinds of name meet and how a program reads and writes files.

## Names the engine is given

The front end converts every RISC OS name to a Linux path before the engine sees it:

| Name | Where it comes from | What the engine gets |
|---|---|---|
| A program's file | `*Smalltalk FILE` or a double-click | The Linux path, which `BoxRun path` answers |
| A file dropped on a window or the icon bar icon | Declaritive's drop event | The Linux path, with the RISC OS name as an extra field |
| A file saved from a Save box | Declaritive's save event | The Linux path |
| The directory of your changes | `<Choices$Write>.Smalltalk` | The Linux path, created if it does not exist |
| `-edit FILE`, `-app FILE` | the command | The Linux path |

A program that names a file itself gives a Linux path, such as `/home/user/notes.txt`, or a path relative to the program's current directory. To find the Linux path of a RISC OS name, have the user drop the file on the program's window, or read a system variable whose value is a Linux path.

## Reading and writing files

A program reads and writes files with the engine's file service, through [`Box query:`](01-engine-and-front-end.md#query). It reads or writes a whole file as text, and the name is a Linux path. The IDE uses the same service.

```smalltalk
| t text |
t := String with: Character tab.
(Box query: 'write' , t , '/tmp/out.txt' , t , 'Line one' , (String with: Character nl)) = 'ok'
    ifFalse: [ self error: 'not written' ].
text := Box query: 'read' , t , '/tmp/out.txt'
```

`write` answers `ok`, or the text of the Linux error. `read` answers the file's text, or, when it cannot be read, a text in double quotes that starts with the path and a colon.

MACVM's file classes on macOS, such as `PosixFile`, are not in `!Smalltalk`'s world (see [POSIX, files and sockets](../library/10-posix-files-and-sockets.md)).

A file that a program writes takes its type from its name. For example, `notes.txt` is Text because of its extension, and `notes,fff` is Text because of its suffix. A name with neither is Data (&FFD), unless the file is executable.

## Smalltalk files

| File | Type | Notes |
|---|---|---|
| A program | &A71, `Smalltlk`, or a name that ends `.mst` or `.st` | Double-click runs it |
| A Workspace saved with Save as | &FFF, Text | Open it again by dropping it on a Workspace or with `*Smalltalk -edit` |
| Your changes | `Changes,ffd` in `<Choices$Write>.Smalltalk` | An SQLite database |
| Your changes put by | `Changes-old,ffd` in the same directory | Created by World as shipped |

## System variables

| Variable | Set by | Value |
|---|---|---|
| `Smalltalk$Dir` | `!Boot` | The `!Smalltalk` directory |
| `File$Type_A71` | `!Boot` | `Smalltlk` |
| `Alias$@RunType_A71` | `!Boot` | `Smalltalk %*0`: a double-click runs the file with `*Smalltalk` |
| `Alias$Smalltalk` | `!Boot` | `Run <Smalltalk$Dir>.!RunImage %*0`: the `*Smalltalk` command |
| `Choices$Write` | the desktop session | Where your changes are kept, as `Smalltalk.Changes` |
| `GamePane$Dir`, `GraphTask$Dir` | those applications' `!Boot` | Where `!Smalltalk` finds the panes |
| `Smalltalk$Dump` | you, for tests | A Linux path: each line to and from the engine is written there |

A Smalltalk program does not read RISC OS system variables itself. `getenv`, which the FFI can call, reads the Linux environment of the engine's process. In a pane, `stpane` takes the location of your changes from the Linux environment variable `ROSLIN_HOME` (`$ROSLIN_HOME/Choices/Smalltalk`), or else `$HOME/.roslin/Choices/Smalltalk`, and finds `!Smalltalk` from `ROSLIN_SMALLTALK` when it is set.

## The engine's own files

The engine reads the world's sources from `!Smalltalk.world` and `!Smalltalk.boxworld` each time it starts, and keeps no image. It writes nothing inside `!Smalltalk`, which on a ROSLIN machine is part of the read-only system. A file named `debug` beside the engine, in the hidden directory `.engine` inside `!Smalltalk`, makes it write its printed output to `engine.log` there.
