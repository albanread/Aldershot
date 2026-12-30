# The program environment

## Introduction and Overview

A ROSLIN program works with Linux files, and sees them as RISC OS files, with file types, RISC OS names, access attributes, application directories and Obey files. It shares system variables with every other task, and it runs other programs by their file types as the Filer and FileSwitch do.

All of this is the *OS layer* of libriscos. Its C calls are declared in `libriscos/riscos_os.h` and defined in `libriscos/os.cpp`. The command table is in `libriscos/commands.cpp` and the readers of command text are in `libriscos/cliparse.cpp`. The system variable calls are declared in `libriscos/riscos_wimp.h`, because wimpd holds the variables. The register layer answers RISC OS's own SWIs (OS_File, OS_ReadVarVal, OS_CLI and the rest) with these calls. Chapter *System SWIs* describes the SWIs.

## Technical details

### Files and file types

ROSLIN's files are Linux files. They are given RISC OS file types by the rules of BOX's HostFS:

1. A name that does not exist has no type, and `ro_file_type()` returns -1.
2. A directory whose leaf starts with `!` and has more than one character is an application, &2000. Any other directory is &1000.
3. A leaf of at least 5 characters that ends in `,` and three hexadecimal digits has that type. `Notes,fff` is a Text file called `Notes`. A suffix that ROSLIN writes is always in lower case.
4. Otherwise the extension gives the type, as MimeMap does. Extensions are matched in lower case, and a leaf that starts with `.` has no extension.
5. Otherwise an executable file is &FE6 (UNIX Ex).
6. Anything else is &FFD (Data).

The desktop shows a leaf without its `,xxx` suffix, and shows each `.` in it as `/`, so `readme.txt` is shown as `readme/txt`.

The known extensions are in `kExts[]` in `libriscos/os.cpp`. They include these:

| Extensions | Type |
|---|---|
| `txt`, `text`, `c`, `h`, `cc`, `cpp`, `json`, `yaml`, `toml`, `rs`, `js`, `sh`, `log`, `cfg`, `ini`, `conf` and others | &FFF Text |
| `html`, `htm` | &FAF HTML |
| `xml` | &F80 XML |
| `png` | &B60 PNG |
| `jpg`, `jpeg` | &C85 JPEG |
| `gif` | &695 GIF |
| `pdf` | &ADF PDF |
| `svg` | &AAD SVG |
| `zip` | &A91 Archive |
| `tar` | &C46 |
| `ps`, `eps` | &FF5 PoScript |
| `bas` | &FFB BASIC |
| `py` | &A73 Python |
| `tcl` | &A6D Tcl |
| `tk` | &A6B TkScript |
| `lua` | &18C Lua |
| `mojo` | &A6E Mojo |
| `gleam` | &A69 Gleam |
| `ex`, `exs` | &A68 Elixir |
| `livemd` | &A6A LiveMD |
| `md`, `markdown` | &A8C Markdown |
| `epub` | &A8F EPUB |
| `csv` | &DFE CSV |
| `wav` | &FB1 WAVE |
| `mid`, `midi` | &FD4 MIDI |
| `mp3` | &1AD AMPEG |
| `ogg` | &1A8 Vorbis |
| `flac` | &1CF FLAC |
| `opus` | &A65 Opus |

A type's name is the value of the variable `File$Type_XXX` if it is set, otherwise the built-in name from `kTypes[]` in `libriscos/os.cpp` (&FFF Text, &FEB Obey, &FF8 Absolute, &FF9 Sprite, &AFF DrawFile and the rest), and otherwise `&xxx`.

The header defines these constants:

| Constant | Value | Type |
|---|---|---|
| `FT_DIRECTORY` | 0x1000 | A directory |
| `FT_APPLICATION` | 0x2000 | An application directory |
| `FT_TEXT` | 0xFFF | Text |
| `FT_DATA` | 0xFFD | Data |
| `FT_OBEY` | 0xFEB | Obey |
| `FT_UNIXEX` | 0xFE6 | A Linux program |
| `FT_ABSOLUTE` | 0xFF8 | Absolute |

### Saving a file with its type

To save a file of type &XXX, a program names it with the suffix when the name would not give that type by itself. `ro_save_path()` returns the Linux path to save at, which is also the path to put in Message_DataSaveAck. `ro_set_type()` gives an existing file a type by renaming it. The register layer's whole-file save (OS_File 0 and 10) writes a temporary file, syncs it and renames it into place, so that the target is always wholly old or wholly new.

### Names

A RISC OS name uses `.` to separate directories, has no extension, and may start with a path variable (`Resources:`) or a filing system and disc (`HostFS::Home.$`). The OS layer accepts names in either form, and turns a name into a Linux path in these steps (`ro_host_path()`):

1. Variables in `<` and `>` are expanded.
2. A name of the form `X:rest` reads the path variable `X$Path`. Each of its comma-separated prefixes is joined to the rest in turn, and the first that exists is used. With no `Resources$Path`, `Resources:$.rest` is `$ROSLIN_RES/rest`.
3. An existing Linux path is returned unchanged.
4. A name of the form `FS::Disc.$...` takes its base from the disc of that name. The discs are those of `ROSLIN_DISCS` (`Name=/path;...`), else `Home` at `$HOME` and, on Linux, the mounts of the ordinary disc file systems, named by their leaves. Shares and sticks are added as they are mounted, with a number after a name already taken (`Home2`). `Host` is the Linux root, and a directory of that root may be given as a disc (`HostFS::home.$.x` is `/home/x`). An unknown disc gives the error `Disc '<name>' not known` (&D4).
5. `$` alone is `/`. Each `.` becomes `/` where the part before it is a directory. A part that is `^` is the parent of what comes before it, as in `<Obey$Dir>.^.!CPUMon`, and the parent of the root is the root.
6. In the leaf, `/` becomes `.`, so `readme/txt` finds `readme.txt`.
7. If the result does not exist, each missing part is looked for without regard to case, and the last part without regard to its type suffix.

`ro_riscos_name()` and `ro_canonical_name()` convert the other way. `/home/Documents/Note,fff` is `$.home.Documents.Note` in RISC OS form, and its canonical name, as OS_FSControl 37 returns it, is `HostFS::Home.$.Documents.Note`.

A path in either form may appear wherever RISC OS takes a name: in a command, an Obey file, a SWI's block, a Wimp message.

### Access attributes

The RISC OS attribute byte is kept as BOX's HostFS keeps it, in the file's mode and, for what the mode cannot express, in the extended attribute `user.riscos.attr` (`riscos.attr` on macOS).

| Attribute | Constant | Kept as |
|---|---|---|
| Owner read | `AT_OWNER_READ` 0x01 | `S_IRUSR` |
| Owner write | `AT_OWNER_WRITE` 0x02 | `S_IWUSR` |
| Locked | `AT_LOCKED` 0x08 | No write bits, whatever owner and public write are |
| Public read | `AT_PUBLIC_READ` 0x10 | `S_IRGRP` and `S_IROTH` |
| Public write | `AT_PUBLIC_WRITE` 0x20 | `S_IWGRP` and `S_IWOTH` |

With no extended attribute, a file the owner may not write is locked. A file the owner may write is never locked, whatever the attribute says. A directory's mode is never changed. Its access is taken from the attribute, or from its mode when it has none.

### Running a file

Running a file follows the Filer and FileSwitch (`ro_run()`, `ro_run_as()`):

| Type | What runs |
|---|---|
| An application, &2000 | Its `!Boot` first if this process has not booted it, then its `!Run` (an Obey file or a program), or else its `!RunImage` |
| A directory, &1000 | Nothing: the error is `'<leaf>' is a directory` |
| Obey, &FEB | Obeyed here, line by line (`os_obey()`) |
| Absolute, &FF8, of 32-bit ARM code | Started under `runarm32` |
| UNIX Ex, &FE6, and other Absolute files | The program runner, if one is set; otherwise started as a task with Wimp_StartTask |
| BASIC, &FFB | In a process with a CLI hook and `Alias$BASIC` set, `BASIC -quit <file> <args>`. A process that is not a task waits for the program to end, so that the next line of an Obey file can use the variables it sets |
| Any other type | `Alias$@RunType_XXX`, with the file as `%0` and the arguments after it |

A MIDI file with no run action is played by `*PlayMIDI`. With no run action at all the error is `There is no run action for files of type <name>`.

These checks come first. A missing file gives `File '<leaf>' not found`, a file in Downloads whose type runs code gives `RO_DOWNLOAD_WORDS`, and a path that contains `"` gives `Bad file name '<leaf>'`, because a command line cannot quote it.

The types that run code, for the Downloads rule, are &2000, &FEB, &FF8, &FE6, &FFC, &FFB, &FFA, &FFE, &FEA, &E1F, &FD1, &A73, &A6D, &A6B, &18C, &A75, &A74, &A76, &A7B, &ED1, &A71, &D21 and &A68, and any other type whose `Alias$@RunType_XXX` is set and is not of the form `Run <...>.!Run ...` (which passes the file to an application to load).

### Starting a program

A program started by the CLI (a &FE6 or &FF8 file) becomes a separate task through Wimp_StartTask. When the calling process is not a task, as a task window's shell is not, the program is started by a double fork in its own session, with standard input from `/dev/null` and without `ROSLIN_START_TOKEN` and `ROSLIN_TASKWINDOW` in its environment, so that nothing waits for it.

### The command line

`os_cli()` is the entry point for every command line in ROSLIN. OS_CLI, `_kernel_oscli()`, BBC BASIC's `OSCLI`, the task window, Tcl and runarm32 all call it. It obeys a line in this order:

1. Leading spaces and stars are stripped. An empty line, or one that starts with `|` or `#`, does nothing. A leading `%` means no alias is looked up.
2. Redirection braces at the line's end are taken off and applied: `{ < name }`, `{ > name }` and `{ >> name }`.
3. A CLI hook, if one is set, sees the line first.
4. A command in the table that `!Boot` and `!Run` files use runs immediately, before any alias of the same name.
5. Otherwise `Alias$<name>`, if it is set, is obeyed with its parameters `%0` to `%9` and `%*n` filled in.
6. Otherwise the rest of the table's commands are tried.
7. Otherwise a file of that name on `Run$Path` is run.
8. Otherwise one of the SDK's tools (`clang`, `clang++`, `ld`, `ar`, `ranlib`) of that name is run.
9. Otherwise the error is `File '<name>' not found`.

`<Var>` in a line is replaced by the variable's value before the command sees it, unless the command reads its own text (`*Set`, `*If`, `*Echo`). Lines nest at most 16 deep. Chapter *Commands* lists the commands.

### Obey files

An Obey file (&FEB) is a file of `*` commands. `os_obey()` reads the whole file, and obeys it line by line. Each line ends at any control character except a tab, which becomes a space. The parameters `%0` to `%9` and `%*0` are filled in from the arguments. The first error stops the file and is the file's error.

While the file is obeyed, `Obey$Dir` is the file's Linux directory. A nested Obey file has its own directory, and the outer file's is restored when it ends. Each process that obeys a file reads its own `Obey$Dir`, so two programs that obey files at the same time do not disturb each other. A program that an Obey file starts reads the `Obey$Dir` it was started with.

### System variables

System variables are held in wimpd, and every task sees the same ones, except `Obey$Dir` (see *Obey files* above). `*Set` in one task is seen by every other task immediately. The OS layer holds no copy of them. A program reads and writes them with `os_read_var()` and `os_set_var()`, or with OS_ReadVarVal and OS_SetVarVal.

A *macro* is a variable set with `*SetMacro`. It is held with a leading byte 1 and translated by GSTrans each time it is read. A *path variable* `X$Path` holds a comma-separated list of prefixes used by names of the form `X:rest`. An *alias* `Alias$Name` is a command defined as text.

These variables read as values even when unset:

| Variable | Value when unset |
|---|---|
| `Sys$Time` | The time, as `%H:%M:%S` |
| `Sys$Date` | The date, as `%a,%d %b` |
| `Sys$Year` | The year, as `%Y` |
| `Sys$ReturnCode` | `0` |
| `Sys$RCLimit` | `256` |

### Limits

| Limit | Value |
|---|---|
| Command nesting depth | 16 |
| Length of a `<name>` to expand | 255 characters |
| Expression text | less than 1024 bytes |
| Expression depth | 60 |
| Variable read buffer of the command line | 1024 bytes; longer values are truncated |
| OS_CLI line | 1023 bytes |
| Directory cache | 512 directories; a directory changed less than 2 s ago is not cached |
| Sprite names | 12 characters |

### Threads

The OS layer assumes one thread in each process. Only its directory cache is guarded by a lock. Redirection and `*Spool` change descriptors 0 and 1 for the whole process. A program that uses the OS layer from more than one thread must keep the calls to one thread at a time.

## The calls

### File types and leaf names

### `ro_file_type()`

**Prototype**

```
int ro_file_type(const char *path);
```

**On entry**

*path* is a Linux path.

**On exit**

Returns the object's file type: 0x1000 for a directory, 0x2000 for an application directory, or a file's type from 0x000 to 0xFFF. Returns -1 if the object does not exist.

**Use**

This call returns the type of a file by the rules of *Files and file types* above. It does not open the file.

**Related calls**

`ro_set_type()`, `ro_type_name()`, `ro_host_file()`

### `ro_leaf_name()`

**Prototype**

```
void ro_leaf_name(const char *leaf, char *out, size_t n);
```

**On entry**

*leaf* is a Linux leaf name. *out* and *n* are the buffer for the result.

**On exit**

*out* holds the leaf as the desktop shows it: without a `,xxx` suffix, and with each `.` shown as `/`.

**Use**

The filer and the Save boxes use this call to show a name. `Notes,fff` is shown as `Notes`, and `readme.txt` as `readme/txt`.

**Related calls**

`ro_save_path()`, `ro_riscos_name()`

### `ro_type_name()`

**Prototype**

```
void ro_type_name(int type, char *out, size_t n);
```

**On entry**

*type* is a file type.

**On exit**

*out* holds the type's name: the value of `File$Type_XXX`, else the built-in name, else `&xxx`.

**Use**

This is the name `*Info`, `*Ex` and the filer show for a type.

**Related calls**

`ro_type_from_name()`

### `ro_type_from_name()`

**Prototype**

```
int ro_type_from_name(const char *name);
```

**On entry**

*name* is a type's name (`Text`) or hexadecimal number (`fff`, `&FFF`).

**On exit**

Returns the type, or -1 if *name* is neither.

**Use**

The built-in names are tried first, then the `File$Type_` variables, then hexadecimal. `*SetType` and OS_FSControl 31 use this call.

**Related calls**

`ro_type_name()`

### `ro_type_sprite()`

**Prototype**

```
void ro_type_sprite(const char *path, int type, int small, char *out, size_t n);
```

**On entry**

*path* is the object's Linux path, *type* its type, and *small* is non-zero for the small icon.

**On exit**

*out* holds the name of the sprite the filer shows for the object.

**Use**

For a file of type &abc the name is `file_abc`, or `small_abc` when *small* is set. A directory gives `directory` or `small_dir`. An application gives `!name` or `sm!name`, in lower case and truncated to 12 characters. When the Wimp's sprite pool has no such sprite, the name is `file_xxx` or `small_xxx` for a file, and `application` or `small_app` for an application.

**Related calls**

`ro_icon_sprites()`

### `ro_icon_sprites()`

**Prototype**

```
int ro_icon_sprites(const char *name);
```

**On entry**

*name* is a sprite file's name, in either form, without its `,ff9` suffix.

**On exit**

Returns 0 if either the sprites or the vector icons loaded.

**Use**

This call obeys `*IconSprites`. It loads `NAME22` if it exists, else `NAME`, each with or without `,ff9`, into the Wimp's sprite pool. It also loads the vector icons beside it, `NAMEV` (type &A6F), which are drawn in place of the sprites of the same names. Volume 3 describes vector icons.

**Related calls**

`ro_type_sprite()`, `ro_boot()`

### `ro_set_type()`

**Prototype**

```
int ro_set_type(const char *path, int type, char *newpath, size_t n, char *err, size_t en);
```

**On entry**

*path* is a file's Linux path and *type* the type to give it. *newpath* and *n* are a buffer for the new path. *err* and *en* are a buffer for an error.

**On exit**

Returns 0 with the file's new path in *newpath*, or -1 with the error in *err*.

**Errors**

`Cannot set the type of '<leaf>'` if the rename fails.

**Use**

The type is set by renaming the file, so that a `,xxx` suffix is added, changed or removed. The suffix is omitted when the leaf has that type without it, by its extension, or as &FE6 for an executable file or &FFD for any other. The file's path changes, so a program that holds the path must use *newpath* from then on.

**Related calls**

`ro_file_type()`, `ro_save_path()`

### `ro_save_path()`

**Prototype**

```
void ro_save_path(const char *dir, const char *leaf, int type, char *out, size_t n);
```

**On entry**

*dir* is the Linux directory to save in. *leaf* is the leaf name as the desktop shows it (`notes/txt`). *type* is the type of the file to be saved.

**On exit**

*out* holds the Linux path at which to save the file.

**Use**

A `,xxx` suffix is added when the name does not give the type by itself. This is the path a program puts in Message_DataSaveAck.

**Related calls**

`ro_host_file()`, `ro_set_type()`

### `ro_host_file()`

**Prototype**

```
void ro_host_file(const char *in, int type, char *out, size_t n);
```

**On entry**

*in* is a file name that a RISC OS program gives, as in Message_DataLoad or Message_DataSaveAck, in either form. *type* is the file's type, or -1 if it is not known.

**On exit**

*out* holds the file's Linux path.

**Use**

For an existing file the path includes its `,xxx` suffix, and *type* chooses among several files of the same name. For a file that does not exist yet, the path is where a file of this type would be saved, as `ro_save_path()` returns it.

**Related calls**

`ro_host_path()`, `ro_file_path()`

### Names

### `ro_host_path()`

**Prototype**

```
void ro_host_path(const char *in, char *out, size_t n);
```

**On entry**

*in* is a name in RISC OS or Linux form.

**On exit**

*out* holds the Linux path, or the empty string if it does not fit.

**Use**

This call converts a name by the steps of *Names* above. For a file not yet created whose directory exists, *out* is the converted path. Otherwise, when nothing matches, *out* is the input.

**Related calls**

`ro_file_path()`, `ro_riscos_name()`, `ro_canonical_name()`

### `ro_file_path()`

**Prototype**

```
int ro_file_path(const char *in, char *out, size_t n);
```

**On entry**

*in* is a RISC OS name.

**On exit**

Returns 0 if the file exists, with its path in *out*. Returns -1 otherwise, with `ro_host_path()`'s answer in *out*.

**Use**

The path includes the file's `,xxx` suffix if it has one. For example, `StrongEDRes:Messages` may be `.../Resources/UK/Messages,fff`.

**Related calls**

`ro_host_path()`, `ro_typed_in()`

### `ro_typed_in()`

**Prototype**

```
int ro_typed_in(const char *dir, const char *leaf, int nocase, char *out, size_t n);
```

**On entry**

*dir* is a Linux directory and *leaf* a leaf without a suffix. If *nocase* is non-zero, the case of *leaf* is ignored.

**On exit**

Returns 1 with the name found (without the directory) in *out*, or 0.

**Use**

This call finds the name in *dir* that is *leaf* plus a `,xxx` type suffix. It prefers `,feb`, then `,ff8`, then `,fe6`, then the first other match. Directory listings are cached while the directory is unchanged.

**Related calls**

`ro_file_path()`

### `ro_riscos_name()`

**Prototype**

```
void ro_riscos_name(const char *in, char *out, size_t n);
```

**On entry**

*in* is an absolute Linux path.

**On exit**

*out* holds the path in RISC OS form. A name that is not an absolute Linux path is returned unchanged.

**Use**

`/tmp/dir/Note,fff` is `$.tmp.dir.Note`. `.` components are dropped, `..` is resolved, the leaf's suffix is removed and each `.` in a name is shown as `/`.

**Related calls**

`ro_canonical_name()`, `ro_host_path()`

### `ro_canonical_name()`

**Prototype**

```
void ro_canonical_name(const char *in, char *out, size_t n);
```

**On entry**

*in* is a name in either form.

**On exit**

*out* holds the canonical name that OS_FSControl 37 returns.

**Use**

Variables are expanded, and a name with a path variable (`StrongED_Read:StartUp`) is resolved to the object it finds. A Linux path is given in RISC OS form with its filing system and disc. It starts from the root of the filer's disc it is on (`HostFS::Home.$`), using the longest disc path that matches, or otherwise from `HostFS::Host.$`, Linux's root. A RISC OS name with no path variable is returned unchanged. `ro_host_path()` converts either form back.

**Related calls**

`ro_riscos_name()`, `ro_host_path()`

### `ro_run_path_find()`

**Prototype**

```
void ro_run_path_find(const char *name, char *out, size_t n);
```

**On entry**

*name* is a command's name.

**On exit**

*out* holds the file `*Run` would find for it, or *name* unchanged if there is none.

**Use**

A name that is not a path is looked for in each directory of `Run$Path`, a comma-separated list in which an empty entry is the current directory. With `Run$Path` unset, only the current directory is searched.

**Related calls**

`ro_run()`, `os_cli()`

### Access attributes

### `ro_access()`

**Prototype**

```
int ro_access(const char *path);
```

**On entry**

*path* is a Linux path.

**On exit**

Returns the attribute byte, made of the `AT_` bits, or -1 if the object does not exist.

**Use**

The attributes are read from the mode and the extended attribute as *Access attributes* above describes.

**Related calls**

`ro_set_access()`, `ro_access_text()`

### `ro_set_access()`

**Prototype**

```
int ro_set_access(const char *path, int attr, char *err, size_t n);
```

**On entry**

*path* is a Linux path and *attr* the attribute byte to set.

**On exit**

Returns 0, or -1 with the error in *err*.

**Errors**

`'<leaf>' not found` for a missing object. `Cannot set the access of '<leaf>'` when `chmod()` fails.

**Use**

On a file, the mode is set from the attributes (no write bits if the file is locked) and other mode bits are kept. A directory's mode is never changed. The extended attribute is always written.

**Related calls**

`ro_access()`

### `ro_access_text()`

**Prototype**

```
void ro_access_text(int attr, char *out, size_t n);
```

**On entry**

*attr* is an attribute byte.

**On exit**

*out* holds the attributes as `*Ex` shows them, for example `LWR/wr`.

**Related calls**

`ro_access()`

### Running and booting

### `ro_run()`

**Prototype**

```
int ro_run(const char *path, const char *args, char *err, size_t n);
```

**On entry**

*path* is the file to run, in either form. *args* (which may be NULL) are the arguments that follow it on the command line.

**On exit**

Returns 0, or -1 with the error in *err*.

**Errors**

`File '<leaf>' not found`; `RO_DOWNLOAD_WORDS` for a file in Downloads that runs code; `Bad file name '<leaf>'` for a path that contains `"`; `Application '<name>' has no !Run file`; `There is no run action for files of type <name>`.

**Use**

Runs a file by its type, as *Running a file* above describes. `*Run` uses this call.

**Related calls**

`ro_run_as()`, `ro_filer_run_as()`, `ro_boot()`

### `ro_run_as()`

**Prototype**

```
int ro_run_as(const char *path, int type, const char *args, char *err, size_t n);
```

**On entry**

*path* is the file, *type* the type to run it as, and *args* (which may be NULL) its arguments.

**On exit**

Returns 0, or -1 with the error in *err*.

**Use**

Runs a file as if it had *type*. The filer runs a Shift-double-clicked file as Text (&FFF), through `Alias$@RunType_FFF`.

**Related calls**

`ro_run()`, `ro_filer_run_as()`

### `ro_filer_run_as()`

**Prototype**

```
int ro_filer_run_as(const char *path, int type, const char *args, char *err, size_t n);
```

**On entry**

As `ro_run_as()`.

**On exit**

As `ro_run_as()`.

**Use**

This is `ro_run_as()` for the Filer (a double-click, `*Filer_Run`). ARM code is run with the object's own directory as the current directory, as RISC OS's Filer runs it, so that a self-extracting archive unpacks beside itself.

**Related calls**

`ro_run_as()`

### `ro_boot()`

**Prototype**

```
int ro_boot(const char *appdir, char *err, size_t n);
```

**On entry**

*appdir* is an application directory.

**On exit**

Returns 0, or -1 with the error in *err* (an error from the `!Boot` file).

**Use**

Boots an application when the filer first shows it, once. Under a trusted root, outside Downloads, the application is booted in full: its `!Boot` is obeyed or, if it has none, its `!Sprites` are loaded. Elsewhere only the `!Sprites` (and `!SpritesV`) are loaded, the first time only, and running the application with `ro_run()` boots it in full. Chapter *Booting* describes trusted roots and `Choices/Boot`.

**Related calls**

`ro_booted()`, `ro_run()`, `ro_icon_sprites()`

### `ro_booted()`

**Prototype**

```
int ro_booted(const char *appdir);
```

**On exit**

Returns 1 if this process has booted the application or loaded its sprites, and 0 otherwise.

**Use**

Booting is recorded for each process. A second filer process boots the same application again.

**Related calls**

`ro_boot()`

### `ro_download_refused()`

**Prototype**

```
int ro_download_refused(const char *path, int type);
```

**On entry**

*path* is an object's path and *type* its type.

**On exit**

Returns 1 if *path* is inside the home's Downloads folder and *type* is one that runs code, and 0 otherwise.

**Use**

The folder is judged by real path, so a link cannot evade the rule, and the contents of an archive in Downloads count as in Downloads. `ro_run()` and `ro_run_as()` (and so `*Run` and `*Filer_Run`) refuse such a file with `RO_DOWNLOAD_WORDS`. So do `*Obey` and every Obey file obeyed (an application's `!Run`, `*Filer_Boot`), and `Wimp_StartTask`, `*WimpTask` and a task window's line when the program they name is such a file. Only the program is examined, so a downloaded script given to an editor opens as any file does.

```
#define RO_DOWNLOAD_WORDS "This came from the network. Move it out of Downloads before you run it."
```
`ro_boot()` loads such an application's sprites and runs nothing. A program that offers to run a file can call this first to grey out the choice.

**Related calls**

`ro_run()`, `ro_boot()`

### `ro_is_arm_code()`

**Prototype**

```
int ro_is_arm_code(const char *path);
```

**On exit**

Returns 1 if *path* is 32-bit ARM code: an Absolute (&FF8), Utility (&FFC) or Module (&FFA) file that does not start with the ELF magic number. Returns 0 otherwise.

**Use**

Such a file is run under `runarm32`.

**Related calls**

`ro_run()`

### The command line

### `os_cli()`

**Prototype**

```
int os_cli(const char *command, char *err, size_t n);
```

**On entry**

*command* is one command line, with or without leading `*`.

**On exit**

Returns 0, or -1 with the error's text in *err*.

**Use**

Obeys the line as *The command line* above describes. The register layer's OS_CLI returns error number &FE with this text, or `Bad command` when the text is empty.

**Example**

```
char err[256];
if (os_cli("Set MyApp$Dir /home/projects/myapp", err, sizeof err))
    fprintf(stderr, "%s\n", err);
```

**Related calls**

`os_obey()`, `os_set_cli_hook()`, `os_command_get()`

### `os_obey()`

**Prototype**

```
int os_obey(const char *path, const char *args, char *err, size_t n);
```

**On entry**

*path* is an Obey file. *args* are split into words for `%0` to `%9` and `%*0`.

**On exit**

Returns 0, or -1 with the first error of the file in *err*.

**Errors**

`File '<leaf>' not found`.

**Use**

Obeys the file as *Obey files* above describes.

**Related calls**

`os_obey_from()`, `os_cli()`

### `os_obey_from()`

**Prototype**

```
int os_obey_from(const char *path, size_t from, const char *const *args, int nargs, char *err, size_t n);
```

**On entry**

*path* is an Obey file and *from* the byte offset to start at. *args* and *nargs* are its parameters, given as words.

**On exit**

As `os_obey()`.

**Use**

runarm32's `--obey` option uses this call for the rest of an Obey file that a native program handed over.

**Related calls**

`os_obey()`, `os_obey_stack()`

### `os_obey_stack()`

**Prototype**

```
int os_obey_stack(char **av, int max);
```

**On entry**

*av* is an array of *max* string pointers.

**On exit**

Returns the number of words stored in *av*, 0 if no Obey file is open, or -1 if there were more than *max*. The caller must free the strings.

**Use**

The words describe the Obey files being run, innermost first: `--obey`, the file, the offset, the number of arguments and the arguments, for each. The innermost file's offset is that of the line now being run. A program that hands the files on to another (runarm32 to runarm26) passes these words.

**Related calls**

`os_obey_from()`

### `os_start_task()`

**Prototype**

```
int os_start_task(const char *command, int32_t *child, char *err, size_t n);
```

**On entry**

*command* is the command given to Wimp_StartTask.

**On exit**

Returns 0 with the new task's handle in `*child`, or 0 there if it has ended. Returns -1 with the error in *err*.

**Use**

A command whose first word is `Run` or `Filer_Run` is obeyed as `*Run`. Its error is written to standard error as `Wimp_StartTask: <command>: <error>` and is not returned, because on RISC OS the new task reports its own errors. A command that starts `TaskWindow` starts ROSLIN's program `taskwindow` (`TaskWindow$RunImage`, else `taskwindow` on `PATH`). Any other command is passed to `wimp_start_task()` as a Linux command line.

**Related calls**

`os_start_hand_on()`, `wimp_start_task()` (Volume 2)

### `os_start_hand_on()`

**Prototype**

```
void os_start_hand_on(int on);
```

**On entry**

*on* is non-zero to turn the behaviour on.

**Use**

This call is for a process that Wimp_StartTask started only to obey a command while its parent waits (`runarm32 --cli-hex`). A program the command starts is given the start token, so that its first poll lets the parent continue, and this process waits for that, for at most 8 s, before it ends.

**Related calls**

`os_start_task()`

### `os_set_program_runner()`

**Prototype**

```
typedef int (*os_program_runner)(const char *path, const char *args, char *err, size_t n);
void os_set_program_runner(os_program_runner fn);
```

**On entry**

*fn* is the runner, or NULL to restore the default.

**Use**

The CLI starts a program (&FE6 or &FF8) as a separate task. A program that runs commands itself, such as a task window's command line, can run them in its own way. *fn* is given the program's Linux path and its arguments, and returns as the CLI does.

**Related calls**

`os_set_cli_hook()`

### `os_set_cli_hook()`

**Prototype**

```
typedef int (*os_cli_hook)(const char *line, char *err, size_t n);
void os_set_cli_hook(os_cli_hook fn);
```

**On entry**

*fn* is the hook, or NULL to remove it.

**Use**

Lets a program handle its own commands before the CLI's table. *fn* returns 0, or 1 with *err* set, as a command does, or -1 when the line is not one of its own. runarm32 uses it for `*RMLoad`, `*RMEnsure`, module commands and running ARM code. A process with a hook runs every Obey line itself, ARM code included. A process without one hands an Obey file to runarm32 from the first line that runs ARM code.

**Related calls**

`os_set_program_runner()`, `os_cli()`

### `os_return_code()`

**Prototype**

```
int os_return_code(int code, char *err, size_t n);
```

**On entry**

*code* is a program's return code.

**On exit**

Returns 0, or -1 with the error's text.

**Errors**

`Return code limit exceeded` when *code* is above `Sys$RCLimit` (256 when that is unset). `Negative return code`.

**Use**

This call is for a caller that ran a program and waited for it (a task window's command line, Tcl, the commands that build programs). `Sys$ReturnCode` is set to *code*.

### `os_command_get()`

**Prototype**

```
typedef struct { const char *name, *section, *syntax, *help; char origin; unsigned flags; const char *args; } os_command_info;
int os_command_get(int i, os_command_info *out);
const char *os_command_kinds(int i);
```

**On entry**

*i* is a line of the command table, from 0.

**On exit**

Returns 1 with `*out` filled, or 0 past the end.

**Use**

Returns line *i* of the table of `*` commands that `os_cli()` answers, for a program that lists them or passes them on. The fields are these:

| Field | Meaning |
|---|---|
| `name` | The command's name |
| `section` | Its group (`Filing`, `Variables` and so on) |
| `syntax` | What follows `Syntax: *` |
| `help` | Its help, with lines separated by `\n`, of which the first is a summary |
| `origin` | `R` RISC OS, `B` BOX, `L` ROSLIN's own |
| `flags` | The `OS_CMD_` bits below |
| `args` | Its template in OS_ReadArgs's form, or NULL for a command whose text is read whole |

The flags are these:

| Flag | Value | Meaning |
|---|---|---|
| `OS_CMD_RAW` | 1 | The command expands its own variables (`*If`, `*Set`) |
| `OS_CMD_AFTER_ALIAS` | 2 | An alias of the same name is obeyed in its place |
| `OS_CMD_IGNORED` | 4 | Accepted and ignored (`*WimpSlot`, `*RMEnsure`) |
| `OS_CMD_PROMPT` | 8 | Answered by a task window's prompt (`*Quit`) |
| `OS_CMD_REFUSED` | 16 | Known, and answered with a plain error that says why it is not obeyed (`*Configure`) |
| `OS_CMD_NO_QUERY` | 32 | `?` alone after it is its text, not a question (`*Echo ?`) |

`os_command_kinds()` returns the template of line *i* with the kind of each argument added (`file/A:file,tabexpand/S:switch`), for completion and a line of help. It returns `""` for a command that takes no arguments, and NULL past the end.

`*Commands -table` prints the same table for a tool. BBC BASIC's engine uses this call to give its own command line the commands it lacks.

**Related calls**

`os_cli()`

### `os_native_module()`

**Prototype**

```
const char *os_native_module(const char *title);
int os_module_version(const char *s);
```

**On entry**

*title* is a module's title. *s* is a version string.

**On exit**

`os_native_module()` returns the version of a module that libriscos answers natively, as RISC OS 5.30 has it (`5.87`), or NULL. `os_module_version()` returns a version as `*RMEnsure` compares them (units times 100 plus hundredths), or -1 if *s* has none.

**Use**

`*RMEnsure` uses these calls. A module that libriscos answers natively passes `*RMEnsure` up to RISC OS 5.30's version, and a newer version runs the command.

### Reading command text

### `os_gstrans()`

**Prototype**

```
void os_gstrans(const char *in, char *out, size_t n);
```

**On entry**

*in* is a line of text.

**On exit**

*out* holds the line with each `<Var>` replaced by the variable's value and each `<65>` or `<&41>` by the character of that code.

**Use**

This is the pass the command line makes over a line before its command sees it, and nothing more. Bar escapes are left unchanged.

**Related calls**

`os_gstrans_flags()`

### `os_gstrans_flags()`

**Prototype**

```
int os_gstrans_flags(const char *in, unsigned flags, char *out, size_t n, size_t *len, size_t *used, char *err, size_t en);
```

**On entry**

*in* is the string. *flags* are OS_GSInit's: with bit 29 a space ends the string, with bit 30 `|` is not read, and with bit 31 quotes are characters.

**On exit**

Returns 0, or -1 with RISC OS's error (`String not recognised`). *out* receives at most *n* bytes, and a zero if there is room. `*len` is the whole length, and `*used` is how much of *in* was read.

**Use**

This is OS_GSTrans as RISC OS 5.30 has it. Besides the variables, `|M` is a control character, `|?` is delete, `|!` sets the top bit of the next character, and `||`, `|"` and `|<` give the character. Without bit 31, a string that starts with a quote runs to its closing quote.

**Related calls**

`os_gstrans()`

### `os_evaluate_expression()`

**Prototype**

```
int os_evaluate_expression(const char *expr, int *is_string, int32_t *number, char *out, size_t n, size_t *len, char *err, size_t en);
```

**On entry**

*expr* is the expression, ended by a zero, LF or CR.

**On exit**

Returns 0, or -1 with RISC OS's error (`Missing operand` and the rest). `*is_string` shows which kind the result is: an integer in `*number`, or a string, of which *out* receives at most *n* bytes, with no zero after it, and `*len` is the whole length.

**Use**

This is OS_EvaluateExpression, performed by `*Eval`'s evaluator in `libriscos/cliparse.cpp`.

### `os_substitute_args()`

**Prototype**

```
void os_substitute_args(const char *args, const char *tmpl, size_t tlen, int append, char *out, size_t n, size_t *len);
```

**On entry**

*args* are the parameters, ended by a zero, LF or CR. *tmpl* is a template of *tlen* bytes. A non-zero *append* adds the parameters after the highest one used.

**On exit**

*out* receives at most *n* bytes, ended by the character that ended *args*, as RISC OS writes it. `*len` is the whole length, including that character.

**Use**

Replaces `%0` to `%9`, `%*n` and `%%` in the template, as an alias's are. This is OS_SubstituteArgs.

### `os_read_args()`

**Prototype**

```
enum { OS_ARG_NONE, OS_ARG_STRING, OS_ARG_SWITCH, OS_ARG_NUMBER, OS_ARG_EXPR_STRING };
typedef struct { int kind; size_t at, len; int32_t number; } os_arg;
int os_read_args(const char *keys, const char *args, os_arg *out, int n, char *strings, size_t room, char *err, size_t en);
```

**On entry**

*keys* is a keyword template. *args* are the items to read. *out* has room for *n* results, and *strings* for *room* bytes of text.

**On exit**

Returns 0, or -1 with the error in *err*.

**Errors**

`Parameters not recognised`, `Argument repeated`, `String not recognised`, an expression's error, `Too many keywords for OS_ReadArgs`, `Buffer overflow`.

**Use**

This is OS_ReadArgs. *keys* is a list of keywords separated by `,`. Each consists of its names separated by `=`, then its qualifiers: `/A` must be given, `/K` only by name, `/S` a switch, `/E` an expression, `/G` translated by GSTrans. *args* are items separated by spaces. A quoted item may contain spaces, and `""` inside it is one quote. `-name` names a keyword. With `/S` it is set, and otherwise the next item is its value. Any other item is the value of the first keyword not yet given that is neither `/K` nor `/S`. A keyword may be given by its first letter (`-v`), and switches so given may run together (`-vc`), as on RISC OS 5.30.

`out[i]` describes keyword *i*: its kind, and its text (at offset `at` in *strings*, `len` bytes, ended by a zero) or its number. The commands' templates are read by the same code.

**Example**

```
os_arg a[3];
char text[256], err[256];
if (os_read_args("file/A,to/K,all/S", "Notes -to Out -all", a, 3, text, sizeof text, err, sizeof err) == 0
    && a[2].kind == OS_ARG_SWITCH)
    printf("copy %s to %s\n", text + a[0].at, text + a[1].at);
```

**Related calls**

`os_command_get()`

### System variables

### `os_read_var()`

**Prototype**

```
int os_read_var(const char *name, char *buf, size_t n);
```

**On entry**

*name* is the variable's name. *buf* and *n* are the buffer for its value.

**On exit**

Returns 0 with the value in *buf*. If the variable is unset, *buf* is `""` and the call returns `WE_BAD_PATH`.

**Use**

Reads a system variable from wimpd. The call is declared in `libriscos/riscos_wimp.h`. It works before `wimp_initialise()`, through its own connection.

**Related calls**

`os_set_var()`, `os_enum_vars()`

### `os_set_var()`

**Prototype**

```
int os_set_var(const char *name, const char *value);
```

**On entry**

*name* is the variable's name and *value* its new value, or NULL to unset it.

**On exit**

Returns 0, or a `WE_` error from wimpd.

**Use**

Sets a system variable in wimpd. Every task sees the new value immediately. The call is declared in `libriscos/riscos_wimp.h`.

**Related calls**

`os_read_var()`

### `os_obey_dir()`

**Prototype**

```
void os_obey_dir(const char *dir);
const char *os_obey_dir_now(void);
void os_obey_dir_env(void);
```

**On entry**

*dir* is the directory this process reads as `Obey$Dir`, or NULL for none.

**On exit**

`os_obey_dir_now()` returns the directory given, or NULL.

**Use**

Gives this process an `Obey$Dir` of its own, as `os_obey()` does. `os_obey_dir_env()` hands the directory on to another program. A process that starts a program itself calls it in the child, between `fork()` and `exec()`. `wimp_start_task()` hands the directory on without this call. The calls are declared in `libriscos/riscos_wimp.h`.

**Related calls**

`os_obey()`, `os_read_var()`

### `os_enum_vars()`

**Prototype**

```
int os_enum_vars(const char *pattern, void (*fn)(const char *name, const char *value, void *ctx), void *ctx);
```

**On entry**

*pattern* matches names: `*` any run of characters and `#` any one, without regard to case. NULL or `""` matches all. *fn* is called for each match with *ctx*.

**On exit**

Returns 0, or an error if wimpd cannot be asked or is too old to list variables.

**Use**

Lists the variables in name order. A macro's value starts with a byte 1. `*Show` uses this call.

**Related calls**

`os_read_var()`

### The Filer and the machine

### `os_read_cmos()`

**Prototype**

```
int os_read_cmos(int byte);
```

**On exit**

Returns the value of CMOS byte *byte*, as OS_Byte 161 reads it.

**Use**

ROSLIN keeps no CMOS, so every byte is 0 except where a ROSLIN setting supplies a bit. Byte 28 bit 1 is solid drags, from `Wimp$SolidDrags`.

### `os_keys_held()`

**Prototype**

```
void os_keys_held(uint32_t out[4]);
```

**On exit**

*out* holds the keys held now, from wimpd's mirror.

**Use**

Internal key number *k* is bit `k & 31` of `out[k >> 5]`. `INKEY(-n)` tests key n - 1. Keys 0 to 2 are Shift, Ctrl and Alt, and 9 to 11 are SELECT, MENU and ADJUST. The call reads the mirror without a lock. It is defined in `libriscos/swix_os.c`.

### BoxTools

### `boxtools_command()`

**Prototype**

```
int boxtools_command(const char *cmd, int argc, const char *const *argv, char *err, size_t n);
```

**On entry**

*cmd* is one of `rosbas`, `rosbasrun`, `mojo`, `cc`, `c++`, `make` and `git`, in lower case. *argc* and *argv* are its words.

**On exit**

Returns 0, or 1 with the error's text in *err*.

**Use**

Runs one of BOX's BoxTools commands that compile a program (`boxtools.cpp`). `os_cli()` obeys `*CC`, `*Make` and the rest through it. Chapter *Commands* describes them.

**Related calls**

`boxtools_sdk_tool()`

### `boxtools_sdk_tool()`

**Prototype**

```
int boxtools_sdk_tool(const char *name, int argc, const char *const *argv, char *err, size_t n);
```

**On exit**

Returns -1 if *name* is none of `clang`, `clang++`, `ld`, `ar` and `ranlib`, or the SDK does not have it. Otherwise returns 0, or 1 with the error's text in *err*.

**Use**

`os_cli()` tries this when a command's name is not a command, an alias or a file. The SDK is `$ROSLIN_SDK`, else the system variable `ROSLIN$SDK`, else `/roslin/sdk`.

### Filer messages

`os_cli()` broadcasts these Wimp messages for `*Filer_OpenDir`, `*Filer_CloseDir` and `*Filer_Run`, and the filer acts on them.

### `Message_FilerOpenDir` (&400)

**Message block**

| Offset | Contents |
|---|---|
| R1+20 | Filing system number: &99 (HostFS) |
| R1+24 | Flags: 0 |
| R1+28 | The directory's Linux path, ended by a zero |

**Use**

Asks the filer to open a directory viewer. The constant is `RO_MSG_FILER_OPEN_DIR`. The message is broadcast, and its size is `(20 + 8 + len + 1 + 3) & ~3` bytes.

**Related messages**

Message_FilerCloseDir, Message_FilerRun

### `Message_FilerCloseDir` (&401)

**Message block**

As Message_FilerOpenDir.

**Use**

Asks the filer to close the viewers of a directory and those inside it. The constant is `RO_MSG_FILER_CLOSE_DIR`.

**Related messages**

Message_FilerOpenDir

### `Message_FilerRun` (&53D2F)

**Message block**

As Message_FilerOpenDir, with the object's Linux path.

**Use**

This is ROSLIN's own message, with the constant `RO_MSG_FILER_RUN`. The filer opens the object as a double-click would.

**Related messages**

Message_FilerOpenDir

## System variables used by the OS layer

### `Run$Path`

**Value**

A comma-separated list of directories, in either form. An empty entry is the current directory.

**Use**

`*Run`, and a command that is not in the table and not an alias, look for a name that is not a path in each directory in turn. When it is unset, only the current directory is searched.

### `Obey$Dir`

**Value**

The Linux directory of the Obey file being obeyed.

**Use**

Set while an Obey file is obeyed, and restored (or unset) when the file ends. Each process that obeys a file has its own, and a program reads the one it was started with. `!Run` files use it as `<Obey$Dir>`. It needs no double quotes in a command when the directory's path contains a space (see *A directory with a space in its name* in the chapter on commands).

### `File$Type_XXX`

**Value**

The name of file type &XXX, such as `Text`.

**Use**

`ro_type_name()` returns this name for the type, and `ro_type_from_name()` reads it back. An application's `!Boot` sets it for the types it owns.

### `Alias$@RunType_XXX`

**Value**

A command, with `%0` for the file and `%*0` for the arguments.

**Use**

The run action of file type &XXX. `ro_run()` obeys it for a type that has no built-in run action.

### `Alias$Name`

**Value**

A command line, with parameters `%0` to `%9` and `%*n`.

**Use**

Makes `*Name` an alias. The text is split at CR and LF, and each part is obeyed. `%0` is the first parameter after the command's name.

### `Sys$ReturnCode`

**Value**

The return code of the last program run and waited for, as a signed number. `0` when unset.

**Use**

Set by `os_return_code()`.

### `Sys$RCLimit`

**Value**

A number, stored as its absolute value. `256` when unset.

**Use**

A return code above it gives the error `Return code limit exceeded`.

### `ROSLIN_HOME`

**Value**

An environment variable: the home directory, `/home` on a disc boot.

**Use**

The home for the trusted roots, Downloads and `Choices`. Without it `$HOME` is used, and `Choices` is in `$HOME/.roslin`.

### `ROSLIN_RES`

**Value**

An environment variable: the resources directory. The default is `res`.

**Use**

The root for `Resources:$.` when `Resources$Path` is unset, and the default trusted root `$ROSLIN_RES/../Apps`.

### `ROSLIN_DISCS`

**Value**

An environment variable: `Name=/path;...`.

**Use**

The discs that `FS::Disc.$` names and canonical names use. Without it, `Home` is `$HOME` and the mounts of the ordinary disc file systems are discs. Shares and sticks are added to either.

## Other calls of the OS layer

These headers belong to the OS layer and are described where they are used:

| Header | What it provides | Where described |
|---|---|---|
| `libriscos/riscos_lineedit.h` | The line editor of a task window's prompt and OS_ReadLine | Volume 2, chapter *Gadgets* |
| `libriscos/riscos_archive.h` | Archives (Zip, Tar and SparkFS's types) read as directories, through an archive library that a program registers | chapter *Shared libraries* |
| `libriscos/cliparse.h` | The readers of command text as pure C++ functions, for testing without a desktop | chapter *Commands* |

## Application notes

### Saving a file the desktop can see

A program saving a file of type &123 (an example type) named `Report` into a directory should use `ro_save_path()`:

```
char path[1024];
ro_save_path("/home/Documents", "Report", 0x123, path, sizeof path);
/* path is "/home/Documents/Report,123" */
```

A Text file named `notes/txt` saves as `notes.txt`, because the extension gives the type.

### Accepting a dropped file

The name in Message_DataLoad is a Linux path, but a RISC OS program may also put a RISC OS name there. `ro_host_file()` accepts both:

```
char path[1024];
ro_host_file(name_from_message, type_from_message, path, sizeof path);
FILE *f = fopen(path, "rb");
```

### Paths are never cut short

Every call here that returns a path returns the empty string when the result does not fit the buffer. A shortened path could name another object. Test for an empty result where a path may be long.
