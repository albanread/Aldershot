# Files and RISC OS names

BBC BASIC names files as RISC OS does, while ROSLIN keeps them as ordinary Linux files. The BASIC engine bridges the two by showing Linux directories to BASIC as discs of RISC OS's HostFS filing system, and by converting names in each direction. This chapter describes RISC OS names, how they map to Linux paths in the engine, file types, and the directories a program can use.

## RISC OS names

A full RISC OS name has these parts:

```basic
HostFS::home.$.Documents.Letters.Draft
```

| Part | Meaning |
|---|---|
| `HostFS:` | The filing system |
| `:home` | The disc |
| `$` | The root directory of the disc |
| `.Documents.Letters` | Directories, separated by full stops |
| `.Draft` | The leaf name of the file |

Some names stand for directories:

| Name | Meaning |
|---|---|
| `$` | The root of the current disc |
| `@` | The current directory |
| `^` | The parent directory |
| `&` | The user root directory |
| `%` | The library directory |

A name without a filing system and disc is taken relative to the current directory. A name that starts with a path variable, such as `<MyApp$Dir>.Data` or `Choices:MyApp.Settings`, is expanded first.

In names given to commands such as `*Cat`, `*` matches any number of characters and `#` matches one.

Because `.` separates directories, a full stop in a Linux name appears as `/` in RISC OS. For example, the Linux file `notes.txt` is `notes/txt` to BASIC.

## How the engine maps names to Linux

The engine's HostFS cannot show the Linux root directory itself. Instead, it mounts each top-level Linux directory it needs as a disc with the same name:

| Linux path | Name in BASIC |
|---|---|
| `/home/Documents/notes.txt` | `HostFS::home.$.Documents.notes/txt` |
| `/tmp/data,ffd` | `HostFS::tmp.$.data` |
| `/roslin/Apps/!BASIC` | `HostFS::roslin.$.Apps.!BASIC` |

A top-level directory called `host`, in any case, becomes a disc called `hostTop`, because the engine already has a disc called `Host`.

The engine mounts a disc when it first meets a Linux path under that top-level directory:

- the program it runs, when it runs a program alone or from an application directory;
- the user's choices directory, which the desktop supplies;
- file names in the arguments of a program run alone;
- file names that arrive in desktop messages, such as a file dropped on the program's window.

The ROSLIN commands and the `Synth_` SWIs convert names on discs that are already mounted back into Linux paths. They do not mount new discs.

A name on a disc that has not been mounted reports the error `Disc 'name' not found`. In practice, a program reaches the directories of its own files, of its choices and of files passed to it. The top-level directory that holds the user's choices directory, such as `/home`, is mounted whenever the desktop has a choices directory.

### The session directory

`HostFS::Host.$` is the engine's session directory, a temporary directory that the engine creates when it starts and removes when it ends. A program file opened in a `!BASIC` window runs from a copy in its subdirectory `BT`, which `<BT$Dir>` names. Files written there are lost when the window closes.

When the engine runs a program alone, its current directory is `Resources:$`, which is read-only. Give full names, or names built from a path variable, for the files a program writes.

## File types

A RISC OS file has a type, a 12-bit number that identifies its contents. The engine's HostFS keeps the type as a suffix on the Linux name. For example, the Linux file `Scores,ffb` is the BASIC program `Scores`, of type &FFB. BASIC does not see the suffix.

| Type | Name | Used for |
|---|---|---|
| &FFB | BASIC | Tokenised BASIC programs, as `SAVE` writes them |
| &FD1 | BASICTxt | BASIC programs kept as text |
| &FFF | Text | Plain text |
| &FFD | Data | Data. A file created with `OPENOUT` has this type. |
| &FEB | Obey | Files of `*` commands |
| &FF9 | Sprite | Sprite files |
| &AFF | DrawFile | Drawings |

`*SetType name type` changes a file's type, by number or by name, and `OS_File 18` does the same from a program:

```basic
f% = OPENOUT(name$)
BPUT#f%, "Some text"
CLOSE#f%
OSCLI "SetType " + name$ + " Text"
```

`OS_File 17`, `*FileInfo` and `*Ex` read a file's type.

## Application directories

A directory whose name starts with `!` is an application. When a BASIC program inside an application runs, either from `!BASIC` or alone, the engine sets two system variables from the application's name without its `!`:

| Variable | Value |
|---|---|
| `<App>$Dir` | The application directory, such as `HostFS::home.$.Apps.!Sums` |
| `<App>$Path` | The same followed by `.`, for names such as `Sums:Templates` |
| `<Prog>$Dir` | The directory of a program called `Prog` |

A program in `!Sums` therefore reads its own files as `"<Sums$Dir>.Data"` or `"Sums:Data"`.

## The choices directory

The user's choices directory contains the settings of applications. The desktop supplies its location, and the engine sets:

| Variable | Value |
|---|---|
| `Choices$Write` | The directory to write settings to |
| `Choices$Path` | The directory, followed by `.`, to read settings from |

A program saves its settings in its own directory there:

```basic
OSCLI "CDir <Choices$Write>.Sums"
f% = OPENOUT("<Choices$Write>.Sums.Settings")
PRINT#f%, best%
CLOSE#f%
```

and reads them back with `OPENIN("Choices:Sums.Settings")`, testing for 0 when there are none yet. In alone mode outside the desktop, these variables are not set.

## Names in desktop messages

When another task offers a file to a BASIC desktop program, in a `DataSaveAck`, `DataLoad`, `DataLoadAck` or `DataOpen` message, the engine converts the Linux path in the message to a name on one of its discs, mounting the disc if needed. When the program sends such a message, the engine converts its name back to a Linux path. A BASIC program therefore sees only RISC OS names, as on RISC OS. [Desktop programs](04-wimp-programs.md#files-and-messages) describes the messages.

## See also

- [Files](../library/07-files.md), for reading and writing files.
- [Star commands](01-star-commands.md#files-and-directories), for the file commands.
- [System variables and the environment](08-system-variables-and-environment.md), for path variables.
