# K04 libriscos: the OS layer (command line, file names, file types, variables)

The OS layer is the part of libriscos that makes ordinary Linux files and an ordinary Linux process look as a RISC OS program and a RISC OS user expect. It gives every Linux file a RISC OS file type, converts RISC OS file names to Linux paths and back, keeps RISC OS access attributes, runs a file by its type, boots applications and obeys `*` commands. It is a library, linked into every ROSLIN program as part of `lib.a`, and it has no process of its own.

## 1. Purpose

This document specifies the OS layer of libriscos. It says what the layer does, which interfaces it offers and needs, how its main flows behave, and which tests check it. It is written for a reader who knows Linux and C but has never used RISC OS.

A few RISC OS terms appear throughout. A [file type](../glossary.md#f) is a 12-bit number, written in hexadecimal with a leading `&`, that says what a file holds. A [SWI](../glossary.md#s) is a RISC OS system call. The [Wimp](../glossary.md#w) is RISC OS's window manager, and [wimpd](../glossary.md#w) is ROSLIN's process that plays its part. A [task window](../glossary.md#t) is a window that runs a command line. [GSTrans](../glossary.md#g) is RISC OS's string translation, and an [Obey file](../glossary.md#o) is a file of `*` commands. [runarm32](../glossary.md#r) is the program that runs 32-bit ARM code. The [glossary](../glossary.md) defines the other terms.

The layer exists because RISC OS programs, and RISC OS users, describe files and commands in RISC OS's own terms. A RISC OS program names a file `<Obey$Dir>.!RunImage`, asks for its file type, and runs `*Set`, `*IconSprites` and `*Run` from its `!Boot` and `!Run` files. ROSLIN keeps every file as an ordinary Linux file, so something must translate. The [high-level design](../01-high-level-design.md#112-risc-os-names-on-linux-files) states the naming rules in outline. This document states them exactly.

## 2. Scope and context

The OS layer covers these areas:

- file types, leaf names and type names;
- the conversion of RISC OS names to Linux paths, and of Linux paths to RISC OS names;
- RISC OS access attributes;
- running a file by its type, booting applications and the Downloads rule;
- the `*` command line (the CLI), its table of commands, `*Help`, aliases and Obey files;
- the pure readers of command text: GSTrans, OS_ReadArgs templates, expressions, parameter substitution and redirection;
- BoxTools, the commands that build programs with ROSLIN's SDK;
- the line editor used at a task window's prompt.

The layer does not store system variables. A **system variable** is a named string shared by every program (see the [glossary](../glossary.md#s)). wimpd holds them, and the OS layer reads and writes them through `os_set_var()`, `os_read_var()` and `os_enum_vars()` in [the Wimp client library](K03-libriscos-wimp.md). The register layer, which answers RISC OS's SWIs, is specified in [the SWI layer](K05-swi-layer.md) and [the system SWIs](K08-swi-system.md). Those layers call the OS layer for OS_CLI, OS_GSTrans, OS_ReadArgs and the other calls listed in [section 5](#5-interfaces-provided).

```mermaid
flowchart LR
    Prog["ROSLIN program"] --> OS["OS layer (libriscos)"]
    SWI["Register layer (swix_*.c)"] --> OS
    TW["Task window shell"] --> OS
    OS --> Wimp["Wimp client (wimp.cpp)"]
    Wimp --> Wimpd["wimpd: system variables, tasks"]
    OS --> Linux["Linux: files, xattrs, processes"]
    OS --> Arm["runarm32"]
    OS --> SDK["ROSLIN SDK: clang, make, git"]
    OS --> Svc["Synth, printing, throwback"]
```

The sources are these files:

| File | Role |
|---|---|
| `libriscos/riscos_os.h` | The public C header of the layer. |
| `libriscos/os.cpp` | File types, name conversion, access, running, booting, the command line `cli()`, redirection, the commands that `!Boot` and `!Run` files use, `*Spool`, the Obey runner, the C wrappers of the readers and the archive dispatch. |
| `libriscos/os_commands.h` | The internal C++ interface between `os.cpp` and `commands.cpp`. |
| `libriscos/commands.cpp` | The table of `*` commands, `*Help`, `*Commands`, and the filing, variable and other commands. |
| `libriscos/deskcmds.cpp`, `libriscos/syscmds.cpp`, `libriscos/netcmds.cpp` | The commands of the desktop and the sound, of the machine, and of the Wi-Fi and SMB shares. |
| `libriscos/inetres/` | BOX's network commands and digests, copied, with their notices. |
| `libriscos/exttypes.h` | The table of extensions and their types. |
| `libriscos/srctypes.h` | The type of a new file of text that is saved under the name of a program's source. !Code and !Edit use it. |
| `libriscos/cliparse.h`, `libriscos/cliparse.cpp` | The pure readers of command text, with no dependency on the desktop. |
| `libriscos/boxtools.cpp` | The build commands and the SDK's programs run by name. |
| `libriscos/riscos_lineedit.h`, `libriscos/lineedit.c` | The line editor. |
| `libriscos/riscos_lang.h`, `libriscos/lang.c`, `libriscos/lang_use.c` | The spelling and grammar checker's calls ([section 8.15](#815-spelling-and-grammar)). |

## 3. Responsibilities

The OS layer has these responsibilities:

1. It gives every Linux object a RISC OS file type.
2. It shows Linux leaf names as the desktop shows them, and names file types.
3. It changes a file's type by renaming the file, and chooses the Linux path for a save of a given type.
4. It converts RISC OS names to Linux paths, and Linux paths to RISC OS names and canonical names.
5. It keeps RISC OS access attributes in the Linux mode bits and an extended attribute.
6. It runs a file by its type.
7. It boots each application once, and runs the application's `!Boot` file only under a trusted root.
8. It refuses to run code from the user's Downloads folder.
9. It obeys a `*` command line, and runs Obey files line by line.
10. It holds the table of `*` commands and answers `*Help` and `*Commands` from it.
11. It reads command text as RISC OS 5.30 does: GSTrans, OS_ReadArgs, OS_EvaluateExpression, OS_SubstituteArgs and redirection.
12. It starts tasks for Wimp_StartTask.
13. It keeps a program's return code in `Sys$ReturnCode`.
14. It edits a line at a task window's terminal.
15. It compiles programs with ROSLIN's SDK and sends compiler errors back to the editor.

## 4. Requirements

| Id | Requirement | Traces to |
|---|---|---|
| K04-R01 | A Linux file whose leaf ends in `,` and three hexadecimal digits, with a leaf of at least 5 characters, shall have the file type those digits give. | HLD-R26 |
| K04-R02 | A file with no type suffix shall take its type from its extension table, else &FE6 if it is executable, else &FFD. | HLD-R26 |
| K04-R03 | A directory shall have type &1000, and a directory whose leaf starts with `!` shall have type &2000. | HLD-R26 |
| K04-R04 | `ro_leaf_name()` shall remove a leaf's type suffix and show each `.` in it as `/`. | HLD-R26 |
| K04-R05 | `ro_set_type()` shall change a file's type only by renaming the file, adding or removing its suffix. | HLD-R26 |
| K04-R06 | A name conversion whose result does not fit the caller's buffer shall return the empty string, never a shortened path. | |
| K04-R07 | `ro_host_path()` shall resolve a name of the form `X:rest` through the path variable `X$Path`, taking the first prefix whose result exists. | |
| K04-R08 | `ro_host_path()` shall match each missing component of a name without regard to case when the exact name does not exist. | |
| K04-R09 | `ro_access()` shall report a file that its owner may write as not locked, whatever the extended attribute says. | |
| K04-R10 | `ro_set_access()` shall never change the mode bits of a directory. | |
| K04-R11 | `ro_run_as()` shall refuse, with the text of `RO_DOWNLOAD_WORDS`, any file inside the user's Downloads folder whose type runs code, judging the folder by real path. | HLD-R24 |
| K04-R12 | `ro_boot()` shall run an application's `!Boot` only when the application's real path lies under a trusted root, below no directory whose name starts with `.`, and outside Downloads. | HLD-R25 |
| K04-R13 | `ro_boot()` shall load only the application's `!Sprites` when the application is not trusted. | HLD-R25 |
| K04-R14 | An application shall be booted in full at most once in each process. | |
| K04-R15 | `os_cli()` shall fail with "Too many nested commands" when commands nest more than 16 deep. | |
| K04-R16 | A command in the table without `OS_CMD_AFTER_ALIAS` shall run before any alias of the same name is looked up. | |
| K04-R17 | A command with `OS_CMD_AFTER_ALIAS` shall be replaced by `Alias$<name>` when that variable is set. | |
| K04-R18 | A command name that is no command, no alias, no file on `Run$Path` and no SDK tool shall fail with "File '\<name\>' not found". | |
| K04-R19 | Redirection of the form `{ > file }`, `{ >> file }` or `{ < file }` shall apply to the one command on the line and shall be undone when that command returns. | |
| K04-R20 | An Obey file shall stop at its first line that fails, and that error shall be the file's error. | |
| K04-R21 | `Obey$Dir` shall be the Linux directory of the Obey file being obeyed before each of its lines. When a file that another obeyed ends, the outer file's shall be restored; when the outermost ends, it shall be unset. An Obey file shall read its own `Obey$Dir`, and a program that it starts shall read the same, whatever another process obeys meanwhile. | |
| K04-R22 | In a process without a CLI hook, an Obey file shall be handed to runarm32 from the first line that runs 32-bit ARM code. | HLD-R15 |
| K04-R23 | `*Help`, `*Commands` and `*Commands -table` shall take every command's name, syntax, help, template and kinds from the one table `os_commands[]`. | |
| K04-R24 | A refused command shall fail with "*Name is not obeyed on ROSLIN. " followed by the second line of its help. | |
| K04-R25 | `cl_gstrans()` shall expand `<Var>`, `<65>`, `<&41>` and the bar escapes as RISC OS 5.30's OS_GSTrans does, and shall nest macros at most 16 deep. | |
| K04-R26 | `cl_evaluate()` shall use RISC OS 5.30's operators, precedences and error texts. | |
| K04-R27 | `cl_read_args()` shall read an OS_ReadArgs template with the qualifiers `/A`, `/K`, `/S`, `/E` and `/G`. | |
| K04-R28 | `os_return_code()` shall set `Sys$ReturnCode`, and shall fail with "Return code limit exceeded" for a code above `Sys$RCLimit`, which is 256 when unset. | |
| K04-R29 | A program started by a process that is not a task shall run in its own session, with standard input from `/dev/null` and without `ROSLIN_TASKWINDOW` in its environment, nor `ROSLIN_START_TOKEN` unless `os_start_hand_on()` asked for it. | |
| K04-R30 | An error from the `Run` or `Filer_Run` form of `os_start_task()` shall be written to standard error and shall not be returned to the caller. | |
| K04-R31 | `*CC` and `*C++` shall refuse the options `-target`, `--target`, `-B`, `--sysroot` and `-isysroot`. | |
| K04-R32 | `*Delete`, `*Remove` and `*Wipe` shall never follow a link and shall never remove a disc's root. | |
| K04-R33 | `lineedit_read()` shall return `LINEEDIT_PLAIN` without reading or writing when its descriptors are not a task window's terminal. | |
| K04-R34 | `lineedit_read()` shall restore the terminal's settings before it returns, and when a signal ends the program during a read. | |
| K04-R35 | Every system variable that the OS layer reads or writes shall be held in wimpd. | HLD-R13 |
| K04-R36 | An Obey file inside 32 others shall fail with "Too many nested Obey files", so that one that obeys itself ends with an error. | |
| K04-R37 | A name in a folder of the system's Apps, `Apps/FOLDER/!NAME`, that is not there shall be `Apps/!NAME` if that is. | |
| K04-R38 | In a command line, in an alias that is used and in the value that `*Set` gives to an `Alias$` variable, a word that has outside quotes a variable whose whole value is the path of an existing directory with a space in it shall stay one word. No other variable's value shall be quoted. | |
| K04-R39 | A file's run or load action that has a parameter inside its own quotes shall be given a parameter with a space as `""parameter""`, and the splitting of a command into words shall read `""` inside quotes as one double quote, so that `TaskWindow "prog %0"` gives prog one name. | |
| K04-R40 | Every line of `os_commands[]` shall have a kinds template that `cl_kinds_ok()` accepts; for a line with a template, the kinds template without its kinds shall be that template. `os_command_kinds(i)` and the eighth field of `*Commands -table` shall give it. | TW-R2 |
| K04-R41 | In a process with a CLI hook that is not a task, a BASIC file (&FFB) run by a command shall have ended before the next command is obeyed. | HLD-R15 |

## 5. Interfaces provided

### 5.1 File types and leaf names

All of these are C functions declared in `libriscos/riscos_os.h` and defined in `libriscos/os.cpp`.

| Function | What it does |
|---|---|
| `ro_file_type(path)` | Returns the file type of a path, or -1 if it does not exist. |
| `ro_leaf_name(leaf, out, n)` | Gives the leaf as the desktop shows it: without the suffix, with `.` shown as `/`. |
| `ro_type_name(type, out, n)` | Gives the type's name: the variable `File$Type_XXX`, else the built-in name, else `&xxx`. |
| `ro_type_from_name(name)` | Reads a type from a name (`Text`) or from hexadecimal (`fff`, `&FFF`). It tries the built-in names first, then the `File$Type_` variables, then hexadecimal. It returns -1 when none matches. |
| `ro_type_sprite(path, type, small, out, n)` | Gives the name of the sprite the filer shows: `file_xxx` or `small_xxx`, `directory` or `small_dir`, or an application's `!name` or `sm!name` in lower case and cut to 12 characters. When the Wimp's sprite pool lacks a file type's or an application's sprite, the name falls back to `file_xxx`, `small_xxx`, `application` or `small_app`. |
| `ro_set_type(path, type, newpath, n, err, en)` | Renames a file to give it a type. The suffix is left off when the leaf would have that type without it: the type of its extension, or else &FE6 for an executable file and &FFD for any other. A failed rename gives "Cannot set the type of '\<leaf\>'". |
| `ro_save_path(dir, leaf, type, out, n)` | Gives the Linux path at which to save a file of a type, given its desktop leaf name. This is the path a program puts in Message_DataSaveAck. |
| `ro_host_file(in, type, out, n)` | Gives the Linux path of a file that a RISC OS program names. For an existing file it includes the suffix, and `type` chooses among several. For a new file it is the save path. |

The file type constants are `FT_DIRECTORY` 0x1000, `FT_APPLICATION` 0x2000, `FT_TEXT` 0xFFF, `FT_DATA` 0xFFD, `FT_OBEY` 0xFEB, `FT_UNIXEX` 0xFE6 and `FT_ABSOLUTE` 0xFF8.

### 5.2 Names

| Function | What it does |
|---|---|
| `ro_host_path(in, out, n)` | Converts a name in RISC OS or Linux form to a Linux path. |
| `ro_file_path(in, out, n)` | Gives the file a RISC OS name refers to, with its suffix if it has one. It returns 0 if the file exists, else -1 with `ro_host_path()`'s answer. |
| `ro_typed_in(dir, leaf, nocase, out, n)` | Finds the name in a directory that is the leaf plus a type suffix. |
| `ro_riscos_name(in, out, n)` | Gives a Linux path in RISC OS form: `/tmp/dir/Note,fff` is `$.tmp.dir.Note`. A name that is not an absolute Linux path is returned unchanged. |
| `ro_canonical_name(in, out, n)` | Gives the canonical name that OS_FSControl 37 returns, such as `HostFS::Home.$.Documents`. |
| `ro_run_path_find(name, out, n)` | Gives the file `*Run` would find for a name, searching `Run$Path`. |
| `ro_unknown_disc(host, disc, n)` | Returns 1, with the disc's name, if a path that `ro_host_path()` gave is of a disc that is not known. |
| `ro_save_name(name, out, n)` | Makes a name typed in a save box whole: `Home.Letters.Staff` is in the disc Home, and `Letters.Staff` is in Home when the directory is there and not where the program runs. |
| `ro_save_place(name, why, n)` | Before a file is made, returns 0 if its directory exists, -1 with the reason if it does not, and 1 with the reason if the whole may be meant as a leaf name, such as `v1.2`. |

Every function here that returns a path returns the empty string when the result does not fit the buffer.

### 5.3 Access attributes

| Function or constant | Meaning |
|---|---|
| `AT_OWNER_READ` 0x01 | The owner may read. |
| `AT_OWNER_WRITE` 0x02 | The owner may write. |
| `AT_LOCKED` 0x08 | The object may not be deleted, renamed or written. |
| `AT_PUBLIC_READ` 0x10 | Others may read. |
| `AT_PUBLIC_WRITE` 0x20 | Others may write. |
| `ro_access(path)` | Returns the attribute byte, or -1 if the object does not exist. |
| `ro_set_access(path, attr, err, n)` | Sets the attributes. |
| `ro_access_text(attr, out, n)` | Gives the attributes as `*Ex` shows them, for example `LWR/wr`. |

### 5.4 Running and booting

| Function | What it does |
|---|---|
| `ro_run(path, args, err, n)` | Runs a file by its type. |
| `ro_run_as(path, type, args, err, n)` | Runs a file as if it had the given type. The filer uses it to run a Shift-double-clicked file as Text (&FFF) when its type has no edit action. |
| `ro_filer_run_as(path, type, args, err, n)` | Runs a file as `ro_run_as()` does, for the filer: ARM code is started by `runarm32 --dir` with the object's own directory as the current one, as RISC OS's Filer runs it. |
| `ro_edit(path, type, err, n)` | Edits a file by its type's edit action, `Alias$@EditType_XXX`, which an application's `!Boot` sets (a language's IDE, !Movies for films). `RO_NO_EDIT` when the type has none. The filer tries it first on a Shift-double-click. |
| `ro_boot(appdir, err, n)` | Boots an application when the filer first shows it. |
| `ro_booted(appdir)` | Returns 1 if this process has booted the application or loaded its sprites. |
| `ro_download_refused(path, type)` | Returns 1 if the path lies inside Downloads and the type runs code. |
| `ro_app_list(out, n)`, `ro_app_folders(out, n)`, `ro_app_used(appdir)` | The applications of the system's Apps and Home's, a line for each with its directory, name, folder and description; the folders in the order they are shown; and a note that the user started an application, which `Choices.AppsUsed` keeps with the eleven before it. |
| `ro_is_arm_code(path)` | Returns 1 for an Absolute (&FF8), Utility (&FFC) or Module (&FFA) file of at least four bytes that does not start with the ELF magic `\177ELF`. |
| `ro_icon_sprites(name)` | Obeys `*IconSprites`: loads a sprite file and its vector icons into the Wimp's pool. It loads `NAME22` in place of `NAME` when that exists, each with or without `,ff9`, and the vector icons `NAMEV,a6f` beside it. It returns 0 when either file loaded. |

### 5.5 The command line

| Function | What it does |
|---|---|
| `os_cli(command, err, n)` | Obeys one command line. It returns 0, or -1 with the error's text. When a CLI hook gives the error it returns 1, so a caller tests for a result other than 0. |
| `os_cli_errnum()` | The number of the error that the last `os_cli()` on this thread gave: RISC OS 5.30's number for the same error, &FE where it has none for the words, and 0 after a success. |
| `os_obey_stack(av, max)` | The Obey files being run, as the words of `--obey` options, for a program that hands them on. |
| `os_set_escape_hook(fn)`, `os_escape_pending()`, `os_escape_peek()` | Escape for a command that runs in this process and waits, such as `*Ping`. The process that has the terminal sets the hook. `os_escape_pending()` clears Escape and `os_escape_peek()` does not. |
| `os_obey(path, args, err, n)` | Runs an Obey file, with `args` split into the parameters `%0` to `%9`. |
| `os_obey_from(path, from, args, nargs, err, n)` | Runs an Obey file from a byte offset, with its parameters given as words. runarm32 uses it to hand an Obey file back. |
| `os_start_task(command, child, err, n)` | Starts the command given to Wimp_StartTask. |
| `os_start_hand_on(on)` | For a process that Wimp_StartTask started only to obey a command: a program that the command starts keeps the start token, and this process waits for its first poll, 8 s at most, before it ends. |
| `os_native_module(title)`, `os_module_version(text)` | The version of a module that libriscos answers natively, as RISC OS 5.30 has it, or NULL; and a version as `*RMEnsure` compares them (units times 100 plus hundredths), or -1. |
| `os_set_program_runner(fn)` | Sets the **program runner**: a callback through which a shell runs Linux programs (&FE6) and Absolute files (&FF8) its own way. NULL restores the default. |
| `os_set_cli_hook(fn)` | Sets the **CLI hook**: a callback that sees every line before the table does. It returns 0, 1 with an error, or -1 for a line that is not its own. NULL removes it. |
| `os_return_code(code, err, n)` | Keeps a program's return code. |
| `os_command_get(i, out)` | Gives line `i` of the command table as an `os_command_info`. It returns 1, or 0 past the end. |
| `os_command_kinds(i)` | Gives line `i`'s **kinds template**: each argument with what it is (`file/A:file,tabexpand/S:switch`), for completion and the help line; `""` for a command with no arguments, NULL past the end. The kinds are in docs/COMMANDS.md 9.12. |
| `os_read_cmos(byte)` | Answers OS_Byte 161. Every byte is 0 except byte 28, whose bit 1 (value 2) is set when the Wimp uses solid drags. |
| `os_keys_held(out)` | Gives the keys held, from wimpd's mirror. It is declared here and defined in `libriscos/swix_os.c`. |

`os_cli()` is the entry point for every command line in ROSLIN. These callers use it:

- the OS_CLI SWI (`libriscos/swix_classic.c`) and OS_FSControl (`libriscos/swix.c`);
- `_kernel_oscli()` of the RISC OS C library (`libriscos/riscosc_kernel.c`);
- Mojo's OS_CLI (`apps/mojo/mojo_swis.c`) and BBC BASIC's SWI bridge (`apps/basic/swi_bridge.c`);
- the task window (`apps/taskwindow/taskwindow.cpp`), Tcl (`apps/tcl/riscos.c`) and runarm32 (`apps/runarm32/runarm32.c`).

The filer and the pinboard do not obey command lines. They run a file through `ro_run()`, `ro_run_as()` or `ro_filer_run_as()`.

The flags of a table line are these:

| Flag | Value | Meaning |
|---|---|---|
| `OS_CMD_RAW` | 1 | The command reads its own text and expands its own variables (`*Set`, `*If`, `*Echo`). |
| `OS_CMD_AFTER_ALIAS` | 2 | An alias of the same name is obeyed in the command's place. |
| `OS_CMD_IGNORED` | 4 | The command is accepted and does nothing (`*WimpSlot`, `*RMEnsure`). |
| `OS_CMD_PROMPT` | 8 | A task window's prompt answers the command (`*Quit`). |
| `OS_CMD_REFUSED` | 16 | The command is known, and is answered with an error that says why it is not obeyed. |
| `OS_CMD_NO_QUERY` | 32 | A `?` alone after the command is its text, not a request for its syntax. |

### 5.6 Readers as C calls

These wrappers in `libriscos/os.cpp` let the register layer answer RISC OS's SWIs with the readers of `libriscos/cliparse.cpp`.

| Function | SWI it serves |
|---|---|
| `os_gstrans(in, out, n)` | The variable-only pass of the command line, also used by OS_ReadVarVal's expansion. |
| `os_gstrans_flags(in, flags, out, n, len, used, err, en)` | OS_GSTrans (0x27), with OS_GSInit's flags: bit 29 a space ends the string, bit 30 `\|` is not read, bit 31 quotes are characters. |
| `os_evaluate_expression(expr, is_string, number, out, n, len, err, en)` | OS_EvaluateExpression (0x2D). |
| `os_substitute_args(args, tmpl, tlen, append, out, n, len)` | OS_SubstituteArgs (0x43) and OS_SubstituteArgs32. The result ends with the character that ended `args`. |
| `os_read_args(keys, args, out, n, strings, room, err, en)` | OS_ReadArgs (0x49). Each result is an `os_arg`, and each string is packed into `strings`, ended by a zero. A template with more than `n` keywords fails with "Too many keywords for OS_ReadArgs", and strings that do not fit in `room` bytes fail with "Buffer overflow". |

### 5.7 Filer messages

`*Filer_OpenDir`, `*Filer_CloseDir` and `*Filer_Run` broadcast these Wimp messages, which [the Filer](K18-filer.md) acts on.

| Constant | Number | Origin |
|---|---|---|
| `RO_MSG_FILER_OPEN_DIR` | 0x400 | RISC OS's Message_FilerOpenDir |
| `RO_MSG_FILER_CLOSE_DIR` | 0x401 | RISC OS's Message_FilerCloseDir |
| `RO_MSG_FILER_RUN` | 0x53D2F | ROSLIN's own: the filer opens the object as a double-click would |

The data of each message is a 32-bit filing system number 0x99 (HostFS), 32-bit flags of 0, and the Linux path ended by a zero. The message size is `(20 + 8 + len + 1 + 3) & ~3` bytes. The message is sent as a broadcast through `wimp_send_message()`.

### 5.8 The `*` commands

The table `os_commands[]` in `libriscos/commands.cpp` has 253 lines in these groups:

| Group | Commands |
|---|---|
| Help | Help, Commands |
| Filing | Cat, Ex, Info, FileInfo, Dir, Up, Back, CDir, Copy, Rename, Delete, Remove, Wipe, Access, SetType, Stamp, Count, Free, ShowFree, HomeMerge, Type, List, Dump, Print, Create, Build, Append, Close, Shut, ShutDown, URD, NoURD, Lib, NoLib, NoDir, LCat, LEx, MimeMap, ReadMimeMap |
| Variables | Set, SetMacro, SetEval, Unset, Show, Echo, Eval, Key, FX |
| Command files | Obey, If, IfThere, Do, X, Error, Time, Spool, SpoolOn, Repeat |
| Running | Run, Load, WimpTask, TaskWindow, Quit, VDUOutput, AemuExecute, StartDesktopTask, ShellCLI |
| Desktop | Filer_OpenDir, Filer_CloseDir, Filer_Run, Filer_Boot, IconSprites, WimpTheme, MachineInfo, BatteryInfo, Battery, LinuxStats, BrowserOpen, Pin, Pinboard, PinboardOptions, AddTinyDir, RemoveTinyDir, BlankTime, Filters |
| Printing | Printers, PrintTo, PrintQueue, PrintInfo |
| Music | PlayABC, PlayMIDI, MusicStop, MusicStatus, MusicEngine, SoundFont, MusicRender |
| Building | RosBas, RosBasRun, Mojo, CC, C++, CXX, Make, Git, RunScrap, Project |
| Scripting | Tcl, Workflow |
| Services | Services, ServiceStart, ServiceStop, ServiceRestart, ServiceLog, Firewall, FirewallOpen, FirewallClose |
| Boot | AppPath, PrepPath, RemPath, Canonical |
| Digests | MD5, SHA1, SHA224, SHA256, SHA384, SHA512, SHA512t256, RMD160, Skein256, Skein512, Skein1024, and each with `Sum` after its name |
| Sound | Volume, Speaker, Audio, SpeakerVolume, ListSpeakers, Stereo, Voices, ChannelVoice, Sound, Tuning, SoundGain, Tempo, QSound |
| Sprites | SList, SInfo, SChoose, SGet, SFlipX, SFlipY, SDelete, SLoad, SMerge, SNew, SSave, SRename, SCopy, ScreenSave, ScreenLoad |
| Territory | Territory, Territories, Country, Countries, Keyboard, Alphabet, Alphabets |
| Network | IfConfig, Ping, GetHost, Route, InetStat, ShowStat, ARP, TraceRoute, SysCtl, IPVars, IfRConfig, Tftp, InetInfo, InetGateway, ResolverConfig, DHCPInfo, DHCPExecute, URLProtoShow, NetTime_Status, NetTime_Kick, CheckMem, TriggerCBs, WiFiStatus, WiFiScan, WiFiJoin, WiFiConnect, WiFiStart, WiFiDisconnect, WiFiForget, WiFiLog, NetConfig, LanMan, LMConnect, LMDisconnect, LMInfo, LMLogon, LMLogoff |
| Refused | Exec, Configure, Status, Desktop, Backdrop |
| Accepted | WimpSlot, WimpMode, RMEnsure, RMLoad, RMRun, AddApp, Opt, ChangeDynamicArea, RMKill, RMReInit, RMInsert, RMFaster, RMTidy, RMClear, Unplug, AppSize, AppSlot, FreePool, ShrinkRMA, AddToRMA, Pointer, WimpVisualFlags, WimpWriteDir, WimpPalette, ToolSprites, WimpKillSprite, Filer_Options, Filer_Truncation, Filer_Layout, Filer_DClickHold, Filer_Visibility, MouseButtons |

The group named `Accepted` holds the commands that are accepted and ignored, except that `*RMEnsure` of a native module runs its command when the version asked for is newer than RISC OS 5.30's, as section 8.12 says. The Services group is specified in [services, the firewall and the BEAM runtimes](K21-services.md). What each command does, beside RISC OS 5.30's, is in docs/COMMANDS.md. The table does not keep a group's lines together: some Command files, Filing and Variables commands come later in the table than the rest of their group.

Each line has an **origin**: `R` for a command of RISC OS, `B` for one of BOX, and `L` for one of ROSLIN's own. An abbreviation such as `C.` names the first command in the whole table whose name starts with the letters, so the order of the table decides it.

`*Commands -table` prints one line per command, with eight fields separated by tabs:

1. the name;
2. the group;
3. the origin, as `RISC OS`, `BOX` or `ROSLIN`;
4. the kind: `command`, `ignored`, `refused` or `prompt`;
5. the syntax;
6. the help, with each newline written as the two characters `\n`;
7. the template: `-` for a command that reads its text whole, empty for one that takes no arguments;
8. the kinds template, empty for one that takes no arguments.

The build reads this output to make the manuals: the `MAN_MAKE` rule of the `Makefile` runs `taskwindow --shell 'Commands -table'` and passes the result to `tools/mkmanuals.py`. [Build, packaging and test](K20-build-test.md) describes the rule.

### 5.9 BoxTools

`boxtools_command(cmd, argc, argv, err, n)` runs one build command. `cmd` is one of `rosbas`, `rosbasrun`, `mojo`, `runscrap`, `cc`, `c++`, `cxx`, `make`, `git`, `project` and `homemerge`, in lower case. It returns 0, or 1 with the error's text.

`boxtools_sdk_tool(name, argc, argv, err, n)` runs one of the SDK's programs `clang`, `clang++`, `ld`, `ar` and `ranlib` by name. It returns -1 if the name is none of these or the SDK lacks it.

### 5.10 The line editor

The line editor is a C interface in `libriscos/riscos_lineedit.h`.

| Function | What it does |
|---|---|
| `lineedit_new()`, `lineedit_free()` | Make and free an editor with its history. |
| `lineedit_history_add()`, `lineedit_history_count()`, `lineedit_history_get()` | Manage the history. |
| `lineedit_set_range()`, `lineedit_set_mask()` | Set the range of characters accepted and the character shown in place of each, for OS_ReadLine. |
| `lineedit_set_wait()` | Sets the caller's wait, a callback that runs while the editor waits for a key. |
| `lineedit_terminal(in, out)` | Gives the kind of terminal: `LINEEDIT_NONE` 0, `LINEEDIT_FULL` 1 or `LINEEDIT_DUMB` 2. |
| `lineedit_read()` | Reads one line at the terminal. |
| `lineedit_read_io()` | Reads one line through a `lineedit_io`, for tests. |
| `lineedit_restore()` | Puts the terminal back as it was. A signal handler may call it. |

`lineedit_read(e, prompt, buf, size, flags)` writes the prompt, reads one line from descriptor 0 and draws it on descriptor 1. It puts at most `size` - 1 bytes in `buf`, followed by a zero and no newline. It returns the line's length, or `LINEEDIT_EOF` (-1) at the end of the input, `LINEEDIT_ESCAPE` (-2) when Escape gives the line up, or `LINEEDIT_PLAIN` (-3) when the descriptors are not a task window's terminal. Bytes typed before the call are the line's first keys, and bytes typed after Return stay in the terminal for the next reader.

The flags of a read are `LINEEDIT_TAB` (1), which makes Tab a character of the line, and `LINEEDIT_UNKEPT` (2), which keeps the line out of the history.

The caller's wait is a function `int wait(ctx, fd, timeout_ms)`. The editor gives it the terminal's descriptor and a time of at most 100 ms. It returns 1 when the descriptor may be readable and 0 when the time is up. It may run any of the program's code that does not itself read the terminal.

A test's `lineedit_io` answers `get()` with a byte from 0 to 255, or with `LINEEDIT_IO_EOF` (-1), `LINEEDIT_IO_ESCAPE` (-2), `LINEEDIT_IO_TIMEOUT` (-3) or `LINEEDIT_IO_RESIZE` (-4). `lineedit_read_io()` does not send the request for the editing keys, so the caller sends it.

These callers use the editor:

- the task window's `*` prompt (`apps/taskwindow/taskwindow.cpp`), with the flag `LINEEDIT_TAB`;
- Tcl's prompt (`apps/tcl/tclmain.c`), with `LINEEDIT_TAB` and, while a script has windows, a caller's wait that polls for events;
- Lua's prompt (`apps/lua/lua.c`), with `LINEEDIT_TAB`;
- OS_ReadLine and OS_ReadLine32 in `libriscos/swix_classic.c`, with a range and a mask, and with `LINEEDIT_UNKEPT` when the line is masked so that it is not kept in the history.

`lineedit_new(keep)` keeps up to `keep` lines of history, or 200 when `keep` is 0. `lineedit_history_add()` ignores an empty line and a line equal to the one before it.

### 5.11 The readers as C++ calls

`libriscos/cliparse.h` declares the readers as pure functions of text. Each one asks for variables through a `cl_lookup` callback, so it can be tested without a desktop.

| Function | What it reads |
|---|---|
| `cl_gstrans()` | A string by GSTrans. |
| `cl_expand_vars()` | `<Var>` and `<65>` only, leaving bar escapes untouched. |
| `cl_read_unsigned()` | A number as OS_ReadUnsigned does. |
| `cl_substitute()` | Parameters `%0` to `%9`, `%*n` and `%%` into a template. |
| `cl_evaluate()`, `cl_value_shown()` | An expression, and its result as `*Eval` shows it. |
| `cl_split_if()` | The condition, THEN part and ELSE part of `*If`. |
| `cl_read_args()`, `cl_template_ok()` | Arguments against a template, and whether a template is well formed. |
| `cl_take_redirection()` | The redirection braces at a line's end. |
| `cl_obey_options()` | The options `-v`, `-c` and `-m` of `*Obey`. |

### 5.12 The interface for writing a command

`libriscos/os_commands.h` is the internal interface between `os.cpp` and `commands.cpp`. A command is a function `int fn(os_cmd &c)`. It reads its words from `c.w` and the text after its name from `c.rest`. It fails through `os_cmd_fail()` with a message, or through `os_cmd_syntax()`, which gives "Syntax: *" and the command's syntax. `os_command_find()` finds the table line a word names. `os_cli_at()` obeys a line at a given depth. `os_look_var()` reads a variable as the readers' `cl_lookup` does. `os_cmd_query()` answers `*Command ?`, and `os_cmd_args()` reads a command's text against its template.

### 5.13 Archive dispatch

`libriscos/os.cpp` also holds the dispatch of the calls declared in `libriscos/riscos_archive.h`. An **archive library** reads archives, such as Zip and Tar files, as if they were directories (see the [glossary](../glossary.md#a)). The library is `libriscos/arccell.c`, which reads each archive in a cell. A program that links it calls `ro_archive_register()` when it starts, and the OS layer then passes each call to it.

| Function | What it does |
|---|---|
| `ro_archive_register(lib)` | Registers the archive library. |
| `ro_archive_available()` | Returns 1 when a library is registered. |
| `ro_archive_type(filetype)` | Returns the library's answer for whether files of a type are archives, or 0 with no library. |
| `ro_archive_split(path, archive, an, inner, in)` | Splits a Linux path at the first part that is a file and an archive. The rest is given in RISC OS form, with `.` and `/` swapped. It returns -1 when the path enters no archive. |
| `ro_archive_list()`, `ro_archive_info()`, `ro_archive_read()`, `ro_archive_write()`, `ro_archive_mkdir()`, `ro_archive_delete()`, `ro_archive_close()` | Pass the call to the library. |

With no library registered, every call that can fail returns -1 with "This program has no archive library". On the Mac host the message is "Archives are not read on the Mac: the archive library needs memory below 2 GB". The filing system SWIs in `libriscos/swix_fs.c` use these calls. The name conversion of [section 8.2](#82-converting-a-risc-os-name-to-a-linux-path) does not use them.

## 6. Interfaces required

| From | What the OS layer uses |
|---|---|
| [The Wimp client library](K03-libriscos-wimp.md) | `os_set_var()`, `os_read_var()` and `os_enum_vars()`, which reach wimpd's variables even before Wimp_Initialise, over a private connection; `wimp_is_task()`, `wimp_start_task()`, `wimp_send_message()`, `wimp_icon_sprites()`, `wimp_sprite_size()`, `wimp_set_theme()`, `wimp_mirror()` and `wimp_solid_drags()`; `taskmanager_enumerate_tasks()`, to see whether a task named Filer runs. |
| [wimpd](K01-wimpd.md) | The store of system variables, task starting for Wimp_StartTask, the sprite pool for `*IconSprites`, and the theme. |
| [The Wimp protocol](K02-wimp-protocol.md) | The mirror's layout, with its sequence count and theme name, and the request numbers `WD_SET_VAR`, `WD_READ_VAR` and `WD_ENUM_VARS`. |
| [The SWI layer](K05-swi-layer.md) | `_swix()` for `*FX` (OS_Byte) and `*Shut` (OS_Find 0, 0). |
| [Shared libraries](../minor/M16-shared-libraries.md) | The archive library `libriscos/arccell.c`, which registers itself through `ro_archive_register()`. The table of extensions and their types, `libriscos/exttypes.h`, is shared with the archive reader. |
| [Sound](K16-sound.md) | `synth_command()` for the Music commands. |
| [Printing](K19-printing.md) | `pdriver_print_to()`, `pdriver_error_text()` and `pdriver_list_printers()` for `*PrintTo` and `*Printers`. |
| [TaskWindow and Throwback](../minor/M05-taskwindow-throwback.md) | The throwback calls for compiler errors; the `taskwindow` program; its terminal, which answers the key request `ESC[?7530h`. |
| [runarm32](../minor/M14-runarm32.md) | The `runarm32` program, which runs ARM code and takes over an Obey file with `--obey`. |
| [Development tools](../minor/M09-dev-tools.md) | The ROSLIN SDK: `rosbas`, `clang`, `clang++`, `make`, `git` and the libraries; the Code engine for `*Mojo`; boxgit for `*Git`. |
| [Language runtimes](../minor/M08-languages.md) | Tcl's `tclsh` for `*Tcl` and `*Workflow`. |
| Linux | `stat()`, `lstat()`, `opendir()`, `realpath()`, `rename()`, `chmod()`, `getxattr()`, `setxattr()`, `statvfs()`, `fork()`, `execv()`, `setsid()`, `waitpid()`, `pipe()`, `dup2()`, termios, `sigaction()`, `pselect()`, `/proc/mounts`, `uname()` and the firmware's model files. |

## 7. Data structures

### 7.1 A line being obeyed: `os_cmd`

`struct os_cmd` (`libriscos/os_commands.h`) holds one command line while it is obeyed.

| Field | Meaning |
|---|---|
| `line` | The line without its leading stars and spaces. |
| `w0` | Its words as written. |
| `ex` | The line with each `<Var>` replaced. It is not made for an `OS_CMD_RAW` command. |
| `w` | The words of `ex`. `w[0]` is the command's name. |
| `rest` | `ex` after the command's name. |
| `expanded` | True when the line's variables are already expanded, as an alias's text is. |
| `depth` | How many commands deep this one is. |
| `err`, `n` | Where an error's text goes, and its size. |
| `entry` | The command's line in the table. |

### 7.2 A table line: `os_command`

| Field | Meaning |
|---|---|
| `name` | The command's name. |
| `section` | Its group. |
| `syntax` | What follows "Syntax: *". |
| `help` | One or more lines of help. The first line is a summary that stands alone. |
| `origin` | `R`, `B` or `L`. |
| `flags` | The `OS_CMD_` flags. |
| `fn` | The function that obeys it. |
| `args` | Its template in OS_ReadArgs form. `nullptr` means the text is read whole. The empty string means no arguments. |

`os_command_info` in `libriscos/riscos_os.h` is the same line as C sees it, without `fn`.

### 7.3 Reader results

| Structure | Fields |
|---|---|
| `os_arg` | `kind` (`OS_ARG_NONE` 0, `OS_ARG_STRING` 1, `OS_ARG_SWITCH` 2, `OS_ARG_NUMBER` 3, `OS_ARG_EXPR_STRING` 4), `at` and `len` into the strings buffer, `number`. |
| `cl_value` | Whether it is text, a 32-bit integer, and a string. |
| `cl_arg` | Kind, text and number. |
| `cl_redirect` | The input file, the output file, and whether output appends. |

### 7.4 Process state in `os.cpp`

| State | Contents |
|---|---|
| Directory cache | A map from a directory's path to its modification time (seconds and nanoseconds) and its list of names. It is emptied when a new entry is due and it already holds more than 512 directories. A `std::mutex` guards it. |
| Disc list | A list of disc names and paths, built once. |
| Trusted roots | A list of real paths, built once. |
| `booted`, `sprites_only` | The application directories booted in full, and those whose sprites only were loaded. |
| Obey frames | A stack of `{path, next offset, args}`, one for each Obey file being run, innermost last, with the flags `obey_handed` and `obey_stopped`. |
| `Redirect` | An object that saves descriptors 0 and 1 around one command and restores them in its destructor. |
| `runner`, `cli_hook` | The program runner and the CLI hook. |
| `last_child` | The task handle of the last program started. |

### 7.5 The line editor's state

`struct lineedit` (`libriscos/lineedit.c`) holds the history, the range and mask, and the state of one read: the input and output, the prompt, the buffer with its capacity, length and cursor, the flags, overwrite mode, the history position, the line typed before browsing, the dumb terminal's view of the screen, an output buffer and the caller's wait.

`struct lineedit_io` (`libriscos/riscos_lineedit.h`) is the editor's view of a terminal. It has `get(ctx, timeout_ms)`, `put(ctx, bytes, n)`, a context and a kind. Tests give the editor one of their own.

A static record holds the terminal's state during a read: whether a read is active (a `sig_atomic_t`), the descriptors, the kind, the saved termios, the saved signal mask and the caller's wait.

### 7.6 Compiler places

`Place` (`libriscos/boxtools.cpp`) is one place a compiler reported: the file, the line, a severity (`THROWBACK_SERIOUS`, `THROWBACK_ERR` or `THROWBACK_WARNING`) and the text.

## 8. Behaviour

### 8.1 Giving a file its type

`ro_file_type()` decides a type in this order:

1. A path that does not exist gives -1.
2. A directory whose leaf starts with `!` and has more than one character gives &2000. Any other directory gives &1000.
3. A leaf of at least 5 characters that ends in `,` and three hexadecimal digits gives that type.
4. A leaf whose extension is in the extension table gives the table's type. Extensions are matched in lower case, and a leaf that starts with `.` has no extension.
5. An executable file gives &FE6.
6. Anything else gives &FFD.

The extension table maps, for example, `txt`, `c`, `h`, `erl`, `json` and `sh` to &FFF (Text), `md` to &A8C (Markdown), `epub` to &A8F, `html` to &FAF, `png` to &B60, `jpg` to &C85, `pdf` to &ADF, `zip` to &A91, `py` to &A73, `tcl` to &A6D, `tk` to &A6B (TkScript), `pas` to &A89 (Pascal), `gleam` to &A69 (Gleam), `ex` and `exs` to &A68 (Elixir), `livemd` to &A6A (LiveMD), `lua` to &18C, `bas` to &FFB, `mid` to &FD4 and `opus` to &A65. The table of names gives each type its built-in name, for example &FFF Text, &FEB Obey, &FF8 Absolute, &FF9 Sprite and &AFF DrawFile. The extension table is in `libriscos/exttypes.h` and the names are in `libriscos/os.cpp`. A suffix that ROSLIN writes is always lower-case hexadecimal.

### 8.2 Converting a RISC OS name to a Linux path

`ro_host_path()` accepts a name in RISC OS form, such as `<Obey$Dir>.!RunImage` or `HostFS::Home.$.Documents.Notes`, or in Linux form, such as `/home/Documents/Notes,fff`. It converts it in these steps:

1. If the name contains `<`, its variables are expanded.
2. If the name has `X:` before any of `.`, `/`, `<` and `$`, and is not `X::`, the path variable `X$Path` is read. With no `Resources$Path`, the name `Resources:$.rest` becomes `$ROSLIN_RES/rest`, where `ROSLIN_RES` defaults to `res`.
3. Each comma-separated prefix of the path variable is translated by GSTrans and joined to the rest. The first result that exists, with or without a type suffix, wins. When none exists, the first prefix's result is used.
4. A path that starts `//` loses its first `/`. An existing Linux path is returned as it is. In any other, a `^` between dots is the parent of what is before it, if that is a directory: `<Obey$Dir>.^.!CPUMon` is the application beside this one. The parent of `$` is `$`.
5. A name of the form `FS::Disc.$...` takes its base from the disc of that name. These are tried in order: `Host`, which is the Linux root; a disc of that exact name; a directory of the Linux root of that name, because !BASIC names a path's first directory as a disc (`HostFS::home.$.x` is `/home/x`, and `hostTop` is `/host`); `Host` or `Root` in any case; and a disc of that name in any case. A disc that is none of these is not known: the result is a path that cannot exist, under `/dev/null`, so that nothing done with it touches a file. `ro_unknown_disc()` recognises it and gives the disc's name, for the error. The name goes in the program's SWI log once.
6. `$` alone is `/`, and `$.` becomes `/`. A `./` sequence after the root becomes `/.`, so that Linux names that start with a dot are reachable.
7. In a quick path, every `.` after the last `/` becomes `/`. The result is taken if the file, typed or not, or its directory exists.
8. Otherwise a slow walk turns each `.` into `/` where the prefix is a directory and the dotted name does not exist.
9. In the leaf, `/` becomes `.` when that name exists or the other does not. So `readme/txt` becomes `readme.txt`.
10. If the result does not exist, each missing component is searched for without regard to case, the last one ignoring its type suffix.
11. For a file not yet made whose directory exists, the converted path is returned. Otherwise the input is returned.

The discs are the fixed ones and then the shares and sticks mounted now. The fixed ones are those of `ROSLIN_DISCS` (`Name=/path;...`), else `Home` at `$HOME` and, on Linux, the mounts of the ordinary disc file systems, named by their leaf. The shares are the cifs, smb3 and 9p mounts under `/run/roslin-shares` (9p is the Mac's folder, in ROSLIN.app), and the sticks the mounts under `/run/roslin-discs`. A share or a stick whose name is taken, or is `Host` or `Root`, has a number after it: a stick called Home is `Home2`. The list is made again when `ROSLIN_DISCS` changes or the kernel reports a change of the mounts (a poll of `/proc/self/mounts`).

```mermaid
flowchart TD
    A["RISC OS or Linux name"] --> B["Expand variables"]
    B --> C{"X: path variable?"}
    C -- yes --> D["Try each prefix of X$Path"]
    C -- no --> E{"Existing Linux path?"}
    D --> E
    E -- yes --> Z["Linux path"]
    E -- no --> F["Disc and $ to a Linux root"]
    F --> G["Dots to slashes, quick or walked"]
    G --> H["Leaf slash to dot"]
    H --> I{"Exists?"}
    I -- yes --> Z
    I -- no --> J["Match components without case"]
    J --> Z
```

`ro_typed_in()` finds the typed variant of a leaf. It prefers `,feb`, then `,ff8`, then `,fe6`, then the first other match in the directory's order. It keeps each directory's names in the directory cache while the directory's modification time is unchanged. A directory changed less than 2 s ago is never cached, and its old entry is removed. The cache is emptied when it holds more than 512 directories.

`ro_riscos_name()` converts the other way. It drops `.` components, resolves `..`, removes the leaf's suffix and shows each `.` in a name as `/`. `ro_canonical_name()` gives a Linux path on a disc as `HostFS::<Disc>.$...`, using the longest disc path that matches other than `/`, and any other path as `HostFS::Host.$...`. It resolves a name with a path variable to the object it finds, and returns any other RISC OS name unchanged.

### 8.3 Keeping access attributes

The attribute byte is kept in two places: the file's mode and an extended attribute of one byte, masked with 0x3F. The extended attribute is `user.riscos.attr` on Linux and `riscos.attr` on macOS.

`ro_access()` reads the attributes:

1. For a directory with an extended attribute, the attribute byte is the answer.
2. Otherwise `S_IRUSR` gives owner read, and `S_IROTH` gives public read.
3. A file the owner may write has owner write, public write if `S_IWOTH` is set, and is never locked.
4. Any other object with no extended attribute is locked.
5. A file the owner may not write, with an extended attribute, takes locked, owner write and public write from that attribute.

`ro_set_access()` fails with "'\<leaf\>' not found" for a missing object, and with "Cannot set the access of '\<leaf\>'" when `chmod()` fails.

`ro_set_access()` sets the attributes. On a file it sets `S_IRUSR` for owner read, `S_IRGRP` and `S_IROTH` for public read, and, unless the file is locked, `S_IWUSR` for owner write and `S_IWGRP` and `S_IWOTH` for public write. Other mode bits are kept. A directory's mode is never changed. The extended attribute is always written.

### 8.4 Running a file

`ro_run_as()` runs a file as a given type in these steps:

1. A missing file fails with "File '\<leaf\>' not found".
2. A file inside Downloads whose type runs code fails with `RO_DOWNLOAD_WORDS`: "This came from the network. Move it out of Downloads before you run it."
3. A path that contains `"` fails with "Bad file name '\<leaf\>'", because a command line cannot quote it.
4. A bare name gets `./` in front, so that `exec` does not search `PATH`.
5. An application (&2000) is booted in full if it has not been, even when untrusted, because the user asked to run it. Then its `!Run` is obeyed if it is an Obey file, or started if it is a program. Without `!Run`, its `!RunImage` is started, under runarm32 if it is ARM code. Without either, the error is "Application '\<name\>' has no !Run file".
6. A directory (&1000) fails with "'\<leaf\>' is a directory".
7. An Obey file (&FEB) is obeyed by `os_obey()`.
8. An Absolute file (&FF8) of ARM code, with no program runner, is started as `runarm32 <file> <args>`. When the Filer runs it, it is started so with a program runner too. A Utility (&FFC) of ARM code always has a runarm32 to itself.
9. A Linux program (&FE6) or Absolute file goes to the program runner if one is set, and is started otherwise. While an application's `!Run` file is obeyed the runner is put aside, as it is for `*Filer_Run` and `*WimpTask`: what a `!Run` starts in a task window is a task of its own, which Escape in the window and the window's close do not end.
10. A BASIC file (&FFB), in a process with a CLI hook and with `Alias$BASIC` set, runs as `BASIC -quit <file> <args>`. If the process is not a task (an application's `!Run` in runarm32), it waits for the program to end, so that the next line has the variables that the program set (K04-R41).
11. Any other type runs through `Alias$@RunType_XXX`. A MIDI file (&FD4) with no run action is played by `PlayMIDI %*0`. With no run action the error is "There is no run action for files of type \<name\>", except that for TkScript and Tcl files it is "\<name\> files are run by !Tcl, and !Tcl has not been seen: open the directory that holds it (Apps), then try again". The run action's `%0` is the file and the arguments follow. A parameter with a space is put in quotes, and inside the action's own quotes in doubled ones (K04-R39).

```mermaid
flowchart TD
    A["ro_run_as"] --> B{"Exists, not in Downloads, no quote?"}
    B -- no --> X["Error"]
    B -- yes --> C{"Type"}
    C -- "&2000" --> D["Boot, then !Run or !RunImage"]
    C -- "&FEB" --> E["os_obey"]
    C -- "&FF8 ARM code" --> F["Start under runarm32"]
    C -- "&FE6 or &FF8" --> G["Program runner, or start"]
    C -- other --> H["Alias$@RunType_XXX"]
```

The types that run code, for the Downloads rule, are &2000, &FEB, &FF8, &FE6, &FFC, &FFB, &FFA, &FFE, &FEA, &E1F, &FD1, &A73, &A6D, &A6B, &18C, &A75, &A74, &A76, &A7B, &ED1, &A71, &D21, &A68 and &A89. Any other type also runs code when its `Alias$@RunType_XXX` is set and is not of the form `Run <...>.!Run ...`, which gives the file to an application to load.

The Downloads folder is `Downloads` in `$ROSLIN_HOME`, else in `$HOME`, else in `/home`, taken by real path. A path whose real path cannot be found, such as a path through an archive, is cut back to its nearest existing part. So the contents of an archive in Downloads count as inside Downloads.

### 8.5 Starting a program

`start()` in `libriscos/os.cpp` starts a command as a program of its own.

1. When this process is a Wimp task, it calls `wimp_start_task()`. A failure is "Wimp_StartTask failed for \<command\>". The new task's handle is kept in `last_child`.
2. When this process is not a task, as a task window's shell is not, it splits the command into words. A path that is not executable fails with "File '\<leaf\>' not found".
3. It forks. The child calls `setsid()`, forks again and exits, so that nothing has to wait for the program. After `os_start_hand_on(1)` it forks once only, leaves `ROSLIN_START_TOKEN` in the environment, and waits up to 8 s for the program.
4. The grandchild removes `ROSLIN_START_TOKEN` and `ROSLIN_TASKWINDOW` from its environment, sets `ROSLIN_OBEY_DIR` to this process's `Obey$Dir` if it has one of its own, takes standard input from `/dev/null`, and calls `execv()` or `execvp()`. If that fails, it exits with status 127.
5. The parent waits for the first child only.

`os_start_task()` answers Wimp_StartTask:

- Stars before the first word are removed.
- A command whose first word is `Run` or `Filer_Run`, or that is `/` alone, begins `//` or `/<`, or begins `/` and holds a colon, as `/FS:name` does, is obeyed as `*Run`, with the program runner cleared for the time it runs. An error is written to standard error as `Wimp_StartTask: <command>: <error>` and is not returned, because on RISC OS the new task reports its own errors.
- A command that starts `TaskWindow` starts the `taskwindow` program (`TaskWindow$RunImage`, else `taskwindow` on `PATH`) with the rest of the line.
- Any other command goes to `wimp_start_task()` as a Linux command line.

### 8.6 Booting an application

**Booting** an application means running its `!Boot` file, which sets its variables and file types, or loading its `!Sprites` when it has no `!Boot`. A **trusted root** is a directory under which `!Boot` may run automatically (see the [glossary](../glossary.md#t)).

The trusted roots are the lines `trusted PATH` in `Choices/Boot`. That file is `$ROSLIN_HOME/Choices/Boot`, else `$HOME/.roslin/Choices/Boot`. With no such lines, the roots are `$ROSLIN_RES/../Apps` and `$ROSLIN_HOME`, else `$HOME`. Each root is taken by real path. A root that does not exist, and the root `/`, trust nothing.

`ro_boot()` works in these steps:

1. If the application is outside Downloads and lies under a trusted root, it is booted in full.
2. Otherwise, the first time only, it is marked as sprites-only and its `!Sprites` (and `!SpritesV`) are loaded.

An application lies under a trusted root when its real path starts with the root followed by `/`, and contains no `/.` after the root. So the filer's scratch copies of archive contents, which live in a directory whose name starts with a dot, are never trusted.

Booting in full happens once per directory. If the application's `!Boot` exists and is an Obey file, it is obeyed. A file counts as an Obey file when its type is &FEB, or when its type is not &FE6 or &FF8 and none of its first 64 bytes is below 9 or from 14 to 31. Otherwise the `!Sprites` are loaded unless they were loaded already. `*Filer_Boot` always boots in full.

```mermaid
stateDiagram-v2
    [*] --> Unseen
    Unseen --> SpritesOnly : ro_boot, not trusted
    Unseen --> Booted : ro_boot, trusted
    Unseen --> Booted : Filer_Boot or ro_run
    SpritesOnly --> Booted : Filer_Boot or ro_run
    Booted --> [*]
```

### 8.7 Obeying a command line

`os_cli()` calls `cli()` at depth 0. `cli()` obeys one line in these steps:

1. At a depth above 16 it fails with "Too many nested commands".
2. It strips leading spaces and stars and trailing CR, LF and spaces. An empty line, or one that starts with `|` or `#`, is a comment and does nothing.
3. A leading `%` is removed and means that no alias is looked up.
4. A run of letters, digits, `_` and `.` followed at once by `"` gets a space before the quote, so `Run"<App$Dir>.!Words"` is read as `Run "<App$Dir>.!Words"`. A filing system's name before a command, as in `-HostFS-Cat` and `HostFS:Cat`, is left out.
5. `FX`, `Key` and `Opt` followed at once by a decimal or `&` hexadecimal number, then the end, a space or a comma, get a space after the name. So `*FX15` and `*Opt4,2` work.
6. Redirection braces are taken off and applied (see [section 8.9](#89-redirection-and-spooling)). A line that is empty after that does nothing.
7. If a CLI hook is set, it sees the line. A result of 0 or more is returned.
8. The line is split into words, with a quoted part as one word. The first word is looked up in the table without regard to case. A word that ends in `.` and is otherwise letters, digits and `_` names the first command that starts with it. `.` alone is `*Cat`.
9. If the line is the command's name and `?` alone, and the command lacks `OS_CMD_NO_QUERY`, its syntax and template are printed.
10. A table command without `OS_CMD_AFTER_ALIAS` runs at once. Its line is first expanded, unless it is `OS_CMD_RAW` or already expanded: `quote_dirs()` puts quotes around each word that names a directory with a space in its path by a variable (K04-R38), and `cl_expand_vars()` replaces the variables.
11. Otherwise the line is expanded. A first word of `/` alone, or one that starts `/<`, is `*Run`.
12. Unless a `%` came first, `Alias$<name>` is read. A word that ends in `.` and names no command of the table names the first alias, in name order, that starts with it. A macro's value (one that starts with byte 1) is translated by GSTrans keeping quotes, and any other value has its variables expanded, each after `quote_dirs()`. The parameters are put in by `cl_substitute()`, and the text after the highest parameter used follows. The text is split at CR and LF, and each part is obeyed at the next depth.
13. Otherwise a table command with `OS_CMD_AFTER_ALIAS` runs.
14. Otherwise the word is looked for on `Run$Path`, and a file found is run by `ro_run()` with the rest of the line.
15. Otherwise the word is tried as an SDK tool.
16. Otherwise the error is "File '\<name\>' not found".

The commands that `!Boot` and `!Run` files use run before any alias of the same name. A boot obeys hundreds of such lines, and an alias lookup is a request to wimpd. For every other command an alias comes first, as on RISC OS.

```mermaid
flowchart TD
    A["Line"] --> B["Strip, comments, %, spacing"]
    B --> C["Take redirection"]
    C --> D{"CLI hook claims it?"}
    D -- yes --> Z["Result"]
    D -- no --> E{"Table command without AFTER_ALIAS?"}
    E -- yes --> F["Expand, run command"]
    E -- no --> G{"Alias set?"}
    G -- yes --> H["Substitute, obey each part"]
    G -- no --> I{"Table command with AFTER_ALIAS?"}
    I -- yes --> F
    I -- no --> J{"File on Run$Path?"}
    J -- yes --> K["ro_run"]
    J -- no --> L{"SDK tool?"}
    L -- yes --> Z
    L -- no --> M["File not found"]
```

A **macro** is a variable set with `*SetMacro`. It is stored with a leading byte 1 and is translated each time it is read. A **number variable** is one that `*SetEval` or OS_SetVarVal sets to a number. It is stored as a byte 2 and its digits, and is read as its digits. An **alias** is a command defined as the text of `Alias$Name`, whose parameters are `%0` to `%9` and `%*n`. `%0` is the first parameter, not the command's name.

Some variables have values even when unset: `Sys$Time` (`%H:%M:%S`), `Sys$Date` (`%a,%d %b`), `Sys$Year` (`%Y`), `Sys$ReturnCode` (`0`) and `Sys$RCLimit` (`256`). `*Set Sys$ReturnCode` and `*Set Sys$RCLimit` read their value as a signed number. The limit is stored as its absolute value. A negative return code is "Negative return code", and one above the limit is "Return code limit exceeded".

### 8.8 Obeying an Obey file

An **Obey file** is a file of `*` commands, of type &FEB. `obey_run()` obeys one in these steps:

1. It opens the file, or fails with "File '\<leaf\>' not found".
2. It saves `Obey$Dir`, sets it to the file's Linux directory, reads the whole file, and pushes a frame for the file.
3. Each line ends at any control character except a tab. A tab becomes a space. CR followed by LF is one line end.
4. Each line's parameters are put in by `cl_substitute()`, with nothing added to a line that names none.
5. `Obey$Dir` is set again before every line, because a nested Obey file changes it.
6. With `-v`, the line is printed as `Obey: <line>`.
7. In a process with no CLI hook, if any word of the line names a file of ARM code, the rest of the file is handed to runarm32 (see below), and obeying stops.
8. Otherwise the line is obeyed at depth 1. The first error stops the file.
9. When the file ends, its frame is popped and `Obey$Dir` is restored, or unset if it was empty.

To hand over, the OS layer starts `runarm32` (`RunARM32$RunImage`, else `runarm32` on `PATH`) with one `--obey PATH OFFSET NARGS ARGS...` group for every frame on the stack, innermost first. The innermost file's offset is that of the line that runs ARM code, and each outer file's offset is that of its next line. runarm32 then runs the rest of every file in one process, so that the modules the files load and the image they run are together. The flag `obey_handed` ends every frame here.

`*Obey` with no file sets `obey_stopped`, which ends every file being obeyed. Both flags are cleared when the stack is empty. `*Obey -c` is accepted, because the file is always read whole. `*Obey -m` fails, because there is no memory of commands at an address.

```mermaid
sequenceDiagram
    participant C as cli()
    participant O as obey_run()
    participant V as wimpd variables
    participant R as runarm32
    C->>O: Obey file args
    O->>V: set Obey$Dir
    loop each line
        O->>V: set Obey$Dir
        alt line runs ARM code, no hook
            O->>R: --obey PATH OFFSET NARGS ARGS
        else other line
            O->>C: cli(line, depth 1)
        end
    end
    O->>V: restore Obey$Dir
```

### 8.9 Redirection and spooling

`cl_take_redirection()` takes the first well-formed pair of braces outside quotes from the line: `{`, a space, then one or more of `< name`, `> name` and `>> name`, each followed by a space, then `}`. The braces and the spaces after them are removed, and any text after them stays on the line. Braces inside quotes are text, and malformed braces are left as text. The name `null:` is `/dev/null`. An output name is resolved by `ro_host_file()` as Text and opened with `O_CREAT` and either `O_TRUNC` or `O_APPEND`, mode 0666. The `Redirect` object saves descriptors 0 and 1, puts the files in their place, and restores them when the command returns. The errors are "File '\<name\>' not found" for input and "Cannot write to '\<name\>'" for output.

`*Spool` and `*SpoolOn` copy a task's output to a file as well as to the screen:

1. Any spool in progress is ended first: standard output is restored, and the OS layer waits up to 1 s for the copier to finish.
2. With no file, nothing more happens. Otherwise the file is resolved as Data (&FFD). `*SpoolOn` needs a file that exists.
3. Two pipes are made. A copier process is started by a double fork, in its own session. It closes every descriptor except standard output, the file and its two pipe ends, up to 4096 descriptors. It copies each read of up to 4096 bytes both to standard output and to the file.
4. The task's standard output is replaced by the write end of the data pipe.

### 8.10 Reading command text

The readers in `libriscos/cliparse.cpp` follow RISC OS 5.30, both its documentation and its kernel's behaviour.

**GSTrans** is RISC OS's string translation. `cl_gstrans()` works as follows:

- Leading spaces are skipped.
- A leading quote starts a string unless quotes are kept. A missing closing quote is an error. Two quotes inside a string are one quote.
- A control character in the text is "String not recognised".
- `||`, `|"` and `|<` give the character itself. `|?` gives 127. `|!` sets the top bit of the next character. Any other `|x` gives a control character.
- `<name>`, up to 255 characters with no spaces or control characters, gives the variable's value. A numeric name gives the character with that code. An unset variable gives nothing.
- A macro's value is translated in turn, and macros are expanded inside one another up to 16 deep. A macro named deeper than that gives nothing.
- With `CL_GS_SPACE_ENDS`, a space outside quotes ends the string. With `CL_GS_KEEP_BARS`, `|` is a plain character. With `CL_GS_KEEP_QUOTES`, `"` is a plain character and a string that starts with one is not unwrapped. `CL_GS_NO_VARS` is ROSLIN's own flag: `<` is a plain character, because the caller has already replaced the text's variables.
- The flag values are `CL_GS_SPACE_ENDS` 0x20000000, `CL_GS_KEEP_BARS` 0x40000000, `CL_GS_KEEP_QUOTES` 0x80000000 and `CL_GS_NO_VARS` 0x01000000. The first three are OS_GSInit's bits 29, 30 and 31.

**Numbers.** `cl_read_unsigned()` reads decimal, `&` hexadecimal, and `base_digits` with a base from 2 to 36. Its errors are "Number too big" for a value above 0xFFFFFFFF, "Number not recognised" and "Base not recognised".

**Parameters.** `cl_substitute()` splits the parameters at spaces. A quoted part is one parameter, kept with its quotes. There are up to 10 parameters and the rest. `%%` gives `%`, `%0` to `%9` give a parameter, and `%*n` gives parameter n and every one after it. With `append`, the parameters after the highest one used follow the text, unless `%*n` was used.

**Expressions.** `cl_evaluate()` reads numbers, quoted strings, bare variable names and the operators `( ) + - * / = <> <= << < >= >>> >> >` and `AND OR EOR NOT RIGHT LEFT MOD STR VAL LEN`. The word operators are upper case only. `<Name>` outside quotes is replaced in the text first.

| Operators | Left and right precedence |
|---|---|
| unary `-`, `+`, `LEFT`, `RIGHT`, `STR`, `VAL`, `LEN`, `NOT` | 9 and 10 |
| `*`, `/`, `MOD` | 8 and 7 |
| `+`, `-` | 7 and 6 |
| comparisons and shifts | 6 and 5 |
| `AND` | 5 and 4 |
| `OR`, `EOR` | 4 and 3 |

Truth is -1 and falsehood is 0. `+` joins two strings. Strings compare byte by byte. A string meeting an integer is converted, or fails with "String is not convertible to integer". `/` and `MOD` truncate toward zero. A shift by a negative amount shifts the other way, and a shift of 32 or more saturates. The errors are "Missing operand", "Mismatched brackets", "Expression stack overflow" (when operands nest more than 60 deep), "Unknown operand", "String too long" (for a string of 1024 bytes or more), "Division by zero" and "Buffer overflow" (for an expression of 1024 bytes or more after its variables are replaced).

**`*If`.** `cl_split_if()` finds ` then` followed by a space or the end, and ` else` followed by a space. `*If` fails with "There is no THEN" when it has none, and with "Expression is a string" when the condition is not a number.

**Templates.** A **template** is an OS_ReadArgs keyword string, such as `file/A,tabexpand/S`. `cl_read_args()` reads one:

- Keywords are separated by `,`, and a keyword's names by `=`.
- `/A` must be given, `/K` only by name, `/S` is a switch, `/E` is evaluated as an expression and `/G` is translated by GSTrans.
- `-name` names a keyword by its full name or its first letter. A first letter stands alone only for a keyword that takes a value. Switches given by letter may run together, as in `-vc`.
- Any other item fills the first keyword not yet given that is neither `/K` nor `/S`.
- The errors are "Parameters not recognised", "Argument repeated" and "String not recognised".

`cl_template_ok()` rejects unknown qualifiers, names with characters other than letters, digits and `_`, and empty names other than the first.

### 8.11 The filing commands

The filing commands accept names in RISC OS or Linux form. In addition, a leading `@` is the current directory, `&` is `$HOME` or the directory that `*URD` gave, `%.` is the library that `*Lib` gave, `\` is the previous `*Dir` location and `^` is the parent, which may repeat. The wildcards `*` and `#` match without regard to case, and only in the last element. Names that start with a dot never match a wildcard. Objects are sorted without regard to case.

The options of `*Copy`, `*Wipe` and `*Count` come from `Copy$Options`, `Wipe$Options` or `Count$Options`, then from the command's own letters. `~` turns the next option off.

| Option | Meaning |
|---|---|
| C | Confirm each object. This needs a terminal to ask at. |
| D | Delete the source after the copy. |
| F | Force: act on locked objects. |
| N | Copy only newer objects. |
| R | Recurse into directories. |
| V | Verbose. It is on by default, except for `*Count`. |

`*Copy` accepts the letters ACDFLNPQRSTV, of which A, L, P, Q, S and T have no effect. `*Wipe` accepts CFRV, and `*Count` accepts CRV.

The rules of the main commands are these:

- `*Delete` and `*Remove` take one name and no wildcards. They never follow links. They refuse a disc's root with "A disc's root cannot be deleted". `*Remove` of a missing object is not an error.
- `*Wipe` without R removes a directory only when it is empty. It removes files whatever the R option says. It unlinks links rather than following them, and refuses a disc's root.
- `*Copy` refuses to copy an object onto itself (the same device and inode) or into itself. It keeps the source's type suffix, mode and modification time, and copies links as links. It copies with a 64 KiB buffer, and removes a partial copy. When the destination has a file of the same name under another type suffix, matched without regard to case, that file is removed. Without R it passes over a directory with a message.
- `*Rename` refuses wildcards, roots, existing targets and locked sources.
- `*Create` takes a length, execution address and load address in hexadecimal. A load address of the form &FFFtttxx gives type ttt, and with no execution address the file is Data.
- `*Build` and `*Append` read standard input a byte at a time and translate each line by GSTrans, keeping leading spaces. At a terminal they prompt with a line number. They end at the end of input (Ctrl-D).

Linux errors are reported in RISC OS words:

`refusal()` in `libriscos/commands.cpp` gives these texts:

| errno | Message |
|---|---|
| `ENOENT` | "'\<name\>' not found" |
| `EACCES`, `EPERM` | "Access not allowed ('\<name\>')" |
| `EROFS` | "This item is locked to stop changes being made to it" |
| `ENOTEMPTY`, `EEXIST` | "Directory '\<name\>' not empty" |
| `ENOSPC` | "Disc full" |
| `EISDIR` | "'\<name\>' is a directory" |
| `ENOTDIR` | "'\<name\>' is not a directory" |
| `EXDEV` | "'\<name\>' is on another disc: use *Copy with the D option" |
| any other | "'\<name\>' could not be changed (\<strerror text\>)" |

### 8.12 The other commands

- `*Show` prints `Name : value`, or `Name(Macro) : value`, or `Name(Number) : value`, with control characters shown as `|X` and 127 as `|?`.
- `*Eval` prints `Result is an integer, value : X` or `Result is a string, value : X`.
- `*Key n` sets `Key$n` for n from 0 to 15, and an empty text unsets it.
- `*Load` runs `Alias$@LoadType_XXX`, or fails with "There is no load action for files of type X".
- `*SetType` takes a type's name or hexadecimal number, or fails with "File type is unrecognised".
- `*Filer_Run`, with no task named Filer running, runs the file that `Run$Path` finds with `ro_filer_run_as()`.
- `*FX` passes up to three numbers to OS_Byte.
- `*Close`, `*Shut` and `*ShutDown` call OS_Find with 0, 0.
- `*X` obeys a command and does not raise its error. It keeps the error's text in `X$Error` when that variable is not already set.
- `*Do` translates its text by GSTrans and then obeys it.
- `*WimpTheme` with no name prints the current theme from wimpd's mirror, or `Classic`. A theme name without `+` keeps the user's choice of controls.
- `*Tcl` and `*Workflow` need `Tcl$Dir`, and run `<Tcl$Dir>.bin.tclsh`.
- `*Repeat` runs a command for each matching object in a directory.
- `*Help` wraps its text at 78 columns and lists names in columns 76 wide. It also lists the aliases that applications added.
- `*Quit` fails with "*Quit ends a task window's command line: there is none here", because a task window's prompt answers it.
- `*SetEval VAR EXPR` stores a number or a string. `*If` and `*SetEval` evaluate sums and differences of operands, comparisons, and `AND` and `OR` of them outside quotes, and take a variable's name as an operand.
- `*Set` takes away a string's quotes, as GSTrans does, so that `Set Alias$ImpRun "AemuExecute "` keeps the space. The value of an `Alias$` variable that does not start with a quote goes through `quote_dirs()` first, so that `Set Alias$@RunType_123 Run <Obey$Dir>.!Run %%*0` works in a folder with a space in its name.
- An alias that names no parameter takes the rest of the line after it.
- `*RMEnsure MODULE VERSION COMMAND` runs COMMAND when MODULE is a native module and VERSION is newer than its RISC OS 5.30 version, as RISC OS 5.30 does. `native_modules[]` in `libriscos/os.cpp`, which `os_native_module()` reads, holds 51 titles, among them `Aemulor` 2.36, `ArtworksRenderer` 2.16 and `GDraw` 3.12. Any other `*RMEnsure` does nothing outside runarm32.
- `*AemuExecute COMMAND` hands its line and the rest of every open Obey file to `runarm32 --26bit --obey`, and alone it runs `runarm32 --26bit --cli-hex` ([runarm26](../minor/M19-runarm26.md#31-how-a-26-bit-program-is-recognised)).
- `*Project` runs `project` ([new projects](../minor/M09-dev-tools.md#323-new-projects)).
- `SharedCLibrary:` with no `SharedCLibrary$Path` is `Resources:$.Resources.CLib.`.

### 8.13 Compiling a program

`*CC` and `*C++` (and `*CXX`) compile C and C++ with the SDK's clang:

1. The words are read. `--desktop` and `--riscos` are ROSLIN's own options and mark a desktop program. `-target`, `--target`, any word that starts `--target=`, `-B` or `--sysroot`, and `-isysroot` are refused with "\<command\>: \<option\> is refused: the target is the SDK's own". Options that take a value, such as `-I`, `-L`, `-D`, `-x` and `-MF`, keep it, and a directory or file given to `-I`, `-L` or `-MF` may be in RISC OS form. `-c`, `-S`, `-E`, `-fsyntax-only`, `-M` and `-MM` stop linking. Every other word is a file that must exist, named in RISC OS or Linux form, or the error is "\<command\>: \<word\> is not there".
2. The program's name comes from `-o`, or from BOX's naming customs: `c.Name` or `Name/c` gives `Name`, and for C++ likewise `c++`, `cc`, `cpp` and `cxx`. A first file that follows neither custom fails with an error that ends "give -o \<program\>". `-c` without `-o` makes one object for each source: `o.Name` for a source `c.Name` when an `o` directory exists beside the `c` directory, else `Name.o`.
3. A program that would be written over one of the files is refused. The sources are read, up to about 4 MiB each. For `*CC` only, and only when the SDK has RISC_OSLib's headers, a source that includes a RISC_OSLib header such as `"wimpt.h"` makes it a RISC_OSLib program. A source that includes `declaritive.h`, `decl.h`, a `riscos_` header, `swis.h` or `kernel.h` makes it a desktop program. A desktop program that is linked needs the SDK's `roslin/lib/libroslin.a`.
4. The compiler gets `--target=<aarch64|x86_64>-unknown-linux-musl` and `--sysroot=` the SDK. C++ gets `-std=c++20`, the SDK's libc++ headers and `-stdlib=libc++`, and C gets `-std=gnu17`. Both get the SDK's include directories, `-Wall`, and `-g -O1 -fno-color-diagnostics`. A RISC_OSLib program also gets RISC_OSLib's definitions and headers.
5. The line's own options and files follow these flags in their order, so an option on the line wins. A source whose leaf has no extension, and whose language clang cannot tell from its directory, gets `-x c` or `-x c++`.
6. The link adds `lowmem.o` and `-lrlib` for a RISC_OSLib program. A desktop program gets ROSLIN's libraries: `roslin`, `skpdf`, `skia`, `freetype2`, `png`, `zlib`, `skcms`, `c++`, `c++abi` and `unwind`. Any other C++ program gets `c++abi` and `unwind`. A source that includes `roslin_tk.h`, `tk.h` or `tcl.h` is compiled with `-isystem roslin/include/tk` and linked with `-Wl,-u,roslin_tk_sdk -ltkroslin -ltk9.1 -ltcl9.1` before the desktop's libraries ([Tk](../minor/M18-tk.md#39-tk-for-c-python-lua-and-mojo)).
7. clang runs with the SDK's `usr/bin` first on `PATH`. Its output is passed through and scanned for lines of the form `FILE:LINE[:COL]: error: TEXT`, where `FILE` is an absolute path and the kind may also be `warning` or `fatal error`. `Sys$ReturnCode` is set to clang's status. On failure the places are sent by throwback when an editor has registered for it, and the error is "\<command\>: \<leaf\> did not compile". The command is `CC` or `C++`, and `*CXX` reports as `C++`.

**Throwback** is the protocol by which a compiler sends error places to an editor such as StrongED (see [TaskWindow and Throwback](../minor/M05-taskwindow-throwback.md)).

The other build commands work alike:

- `*RosBas` compiles a BBC BASIC program with `rosbas compile` to C, then compiles that C with the SDK's clang and links it with `@roslin/lib/rosbas.rsp`. Its naming customs are `bas.Name` and `Name/bas`.
- `*RosBasRun` compiles as `*RosBas` does and runs the result, unless `--no-run` is given. Without `-o` the image is `RosBasRun` in `Wimp$ScrapDir`, else `<source>_jit` beside the source, and it is removed after the run.
- `*Mojo` compiles a Mojo program with the Code engine's `--mojo`. A source whose name does not end `.mojo` is compiled from copies in `<program>.mojo-src`, with the Mojo files beside it. Its naming customs are `mojo.Name` and `Name/mojo`, and its compile errors are also sent by throwback.
- `*RunScrap` runs a program and then removes its file, also when SIGTERM or SIGHUP ends the command.
- `*Make` runs the SDK's `make`, else `/roslin/bin/make`. It converts the names given to `-f`, `--file`, `--makefile`, `-C` and `--directory`. A failed build is "Make: the build failed".
- `*Git` runs the git that !Code uses: `$CODE_GIT`, else the SDK's `usr/bin/git`, else boxgit found through `Git$Dir`, `Code$Dir` or the system's `!Git`. It converts each leading `-C` directory.

Each child gets the default action for SIGINT and SIGQUIT, and its standard error is joined to its standard output. `*CC`, `*C++`, `*Make`, `*Git` and the SDK's programs run by name also get the SDK's `usr/bin` first on `PATH` and `ROSLIN_SDK` set. A child that ends by a signal has status 128 plus the signal. `*Project` also sets `Sys$ReturnCode`. `*RosBas`, `*Mojo`, `*CC`, `*C++`, `*Make`, `*Git`, `*Project` and the SDK's programs report status 130 as "Escape".

```mermaid
sequenceDiagram
    participant U as Task window
    participant B as boxtools
    participant K as clang
    participant E as Editor
    U->>B: *CC c.Hello
    B->>K: clang --target=... c/Hello -o Hello
    K-->>B: output with error places
    B-->>U: output passed through
    alt compile failed
        B->>E: throwback: places
        B-->>U: error: did not compile
    end
```

### 8.14 Reading a line at a terminal

`lineedit_read()` reads one line in these steps:

1. `lineedit_terminal(0, 1)` decides the kind. It is `LINEEDIT_NONE` if `ROSLIN_LINEEDIT` is `0`, if `ROSLIN_TASKWINDOW` is unset, or if either descriptor is not a terminal. It is `LINEEDIT_DUMB` if `TERM` is `dumb`, and `LINEEDIT_FULL` otherwise.
2. It returns `LINEEDIT_PLAIN` without reading if the kind is NONE, a read is already active, this process is not the terminal's foreground process group, or `tcgetattr()` fails. It also returns `LINEEDIT_PLAIN` when `tcsetattr()` cannot put the terminal in raw mode.
3. It puts the terminal in raw mode. It clears `ICANON`, `ECHO`, `ECHOE`, `ECHOK`, `ECHONL` and `IEXTEN`, sets `OPOST` and `ONLCR`, and sets `VMIN` 1 and `VTIME` 0. Signals stay on, so Escape is SIGINT.
4. It blocks SIGINT and SIGWINCH except while it waits in `pselect()`, and installs handlers without `SA_RESTART`. SIGWINCH notes a resize and then calls the program's own handler, if any. SIGINT notes Escape and calls the program's own handler, if the program has one. If SIGINT's action was the default, the editor's handler restores the terminal and ends the program by the signal instead. If SIGINT was ignored, the editor leaves it ignored. SIGTERM, SIGHUP and SIGQUIT get a handler only when their action is the default: it restores the terminal and raises the signal again with the default action.
5. It registers `lineedit_restore()` with `atexit()` once in the process. On a FULL terminal it then writes `ESC[?7530h` to ask for the editing keys.
6. It edits the line. It draws with `ESC 7` (save the cursor), `ESC 8` (return to it) and `ESC[J` (clear to the end), so it never counts columns.
7. Return writes a newline and adds a line that is not empty to the history unless `LINEEDIT_UNKEPT` is set. The terminal's settings and, on a FULL terminal, the key request (`ESC[?7530l`) are restored, and then the old handlers and the signal mask.

When the input ends, a line that was being typed is returned as the last line. At an empty line the result is `LINEEDIT_EOF`.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Active : lineedit_read on a task window terminal
    Active --> Idle : Return
    Active --> Idle : Escape
    Active --> Idle : Ctrl-D at an empty line
    Active --> Restored : fatal signal
    Restored --> [*]
```

The editor reads these keys:

| Key | Bytes | Action |
|---|---|---|
| Return | CR or LF | Ends the line. |
| Backspace | 8 or 127 | Deletes left. |
| Ctrl-U | 21 | Clears the line. |
| Ctrl-D | 4 | Ends the input at an empty line. |
| Arrows | `ESC[A` to `ESC[D`, or `ESC O A` to `ESC O D` | Left and Right move. Up and Down browse the history. |
| Home | 30, `ESC[H`, `ESC O H`, `ESC[1~` or `ESC[7~` | Moves to the start. |
| End (Copy) | `ESC[F`, `ESC O F`, `ESC[4~` or `ESC[8~` | Moves to the end. With Shift it deletes from the cursor to the start of the next word, and with Ctrl it deletes to the end. |
| Insert | `ESC[2~` | Toggles overwrite mode. |
| Delete | `ESC[3~` | Deletes at the cursor, or left at the end. |
| Page Up, Page Down | `ESC[5~`, `ESC[6~` | Act as Shift-Up and Shift-Down, which browse the history. |

A modifier sequence `ESC[1;m x` carries the modifiers in `m - 1`: Shift adds 1 and Ctrl adds 4, so `m` is 2 for Shift, 5 for Ctrl and 6 for both. With Shift, Left and Right move by a word. With Ctrl, they move to the line's start or end. Ctrl-Up shows the oldest line of the history, and Ctrl-Down returns to the line being typed. Tab is accepted only with `LINEEDIT_TAB`. Characters outside the range, by default 32 to 255, are dropped. A UTF-8 sequence is one character. A full buffer beeps on a FULL terminal.

On a DUMB terminal, such as an editor showing a task window's text, there are no cursor movement keys. The editor redraws by writing `\b \b` back to the first difference and then the rest.

### 8.15 Spelling and grammar

`libriscos/riscos_lang.h` is the C face of roslin-lang (`src/roslin-lang`, Rust, MIT OR Apache-2.0), one spelling and grammar checker for every program (docs/LANGUAGE.md). roslin-lang's static library, `libroslin_lang.a`, is linked by each program that checks spelling, static or on libroslin.so (StrongED, !Language, the suites). libroslin.so does not hold it, so that its relocated tables (about 860 KB) are not private memory in every program (DL-R11); libroslin exports only `ro_lang_set` and `ro_lang_notice_hook`, and `lang.c` reaches roslin-lang's `ro_lang_notice` and `ro_lang_write_setting` through weak names, null in a program without it (the notice is then not hooked, and `ro_lang_set` returns -1).

Declaritive's controls check as you type through `ro_lang_use()` (`lang_use.c`, internal), which finds a checker in this order: the program's own linked roslin-lang; else `/roslin/lib/libroslin_lang.so.0` (roslin-lang as a shared object), loaded by `dlopen` the first time a control checks a word, its `ro_lang_notice` then hooked; else none, and nothing is checked. So every Declaritive program on libroslin.so can check spelling without linking anything, and only one that checks pays for the tables. A static program cannot load a shared object: one that should spell links `libroslin_lang.a` with `libriscos/lang_link.cpp`, which asks for the names `ro_lang_use()` finds (!Postbag does). Linking roslin-lang into each program, or one spelling process for the machine, were weighed and not taken (docs/LANGUAGE.md 10.8).

| Call | What it does |
|---|---|
| `int ro_lang_word(const char *w, size_t len)` | 1 known, 0 not (or not UTF-8), -1 no word lists |
| `size_t ro_lang_suggest(w, len, char *out, size_t n)` | Up to 16 suggestions, best first, NUL between; the bytes they need |
| `int ro_lang_check(const char *text, size_t len, ro_lang_issue *out, int most)` | Spelling, and grammar if it is on, as issues in the order of the text; the number found (may be more than `most`) |
| `int ro_lang_misspelt(text, len, size_t *places, int most)` | Spelling only: start and length of each word not known |
| `int ro_lang_learn(w, len)` | Adds to the user's words (appended to `Choices.Language.Words`); -1 for an empty word, one with a space or `/`, or over 100 bytes |
| `int ro_lang_forget(w, len)` | Takes it out of the user's words (the file written again) |
| `size_t ro_lang_words(char *out, size_t n)` | The user's words, NUL between |
| `int ro_lang_ignore(w, len)` | Known to this program until it ends |
| `const char *ro_lang_name(void)` | The English in use: `en_GB-ise`, `en_GB-ize`, `en_US`, `en_CA`, `en_AU`, `en_NZ` or `en_ZA` |
| `int ro_lang_changed(void)` | 1, once, after the setting or the user's words changed |
| `void ro_lang_notice(void)` | Look at the files now (libriscos's poll calls it for Message_LanguageChanged) |
| `size_t ro_lang_setting(char *out, size_t n)` | `Choices.Language` as its lines |
| `int ro_lang_write_setting(const char *lines, size_t len)` | Writes them, without telling other programs |
| `int ro_lang_set(const char *lines)` | Writes them and broadcasts Message_LanguageChanged (`0x53D45`, [K02](K02-wimp-protocol.md)); in `lang.c` |
| `size_t ro_lang_rules(char *out, size_t n)` | The grammar's rules, `+NAME` on or `-NAME` off, NUL between |

`ro_lang_issue` is `at`, `len` (bytes into the text), `kind` (0 spelling, 1 grammar, 2 style), `replacements`, `rule[40]`, `message[200]` and `rep[8][64]`, the same layout in Rust and C (spelltest checks its size).

`Choices.Language` is a directory: `Choices` holds lines `english NAME`, `grammar on|off`, `as-you-type on|off`, `rule NAME on|off`, `kind KIND on|off` and `engine KIND NAME` (which engine answers a kind of check; none named is roslin-lang's own, and an engine that is missing, fails or takes over 200 ms is answered for by its own: docs/LANGUAGE.md 5a, 10.7); lines not known are kept. `Words` holds the user's words, one to a line, UTF-8; at most 100,000 are read. Both are under `$ROSLIN_HOME`. The word lists are `$ROSLIN_RES/Language/en/NAME.rll`, mapped shared and read only, so programs using one list share its pages; without them the library builds a list from the `.aff` and `.dic` files there. Every call takes one lock, and a program looks at the two files' times at most every 200 ms, so a change made by another program is seen within that without a message.

Grammar is Harper's and is off unless chosen: it costs about 150 MB a program once it is first used (docs/LANGUAGE.md 10).

## 9. Concurrency and resources

The OS layer assumes one thread in each process. Only the directory cache is guarded, by a `std::mutex`. The rest of the process state is unguarded: the boot sets, the disc and trusted-root lists, `last_child`, the program runner, the CLI hook, the Obey frames and their flags, the spool's descriptors, the previous `*Dir` location and BoxTools' scrap file.

Redirection and `*Spool` change descriptors 0 and 1 for the whole process.

The layer creates these child processes:

- `start()` forks twice when the process is not a task, so that nothing waits for the program.
- The `*Spool` copier forks twice and runs in its own session.
- BoxTools forks each tool on the same terminal and waits for it.

The line editor uses `volatile sig_atomic_t` flags for Escape, resize and the active read. It blocks SIGINT and SIGWINCH outside `pselect()`, so no wake-up is lost. `lineedit_restore()` is safe to call from a signal handler.

System variables are held in wimpd and shared by every task (HLD-R13). A `*Set` in one task is seen by every other task at once. The OS layer holds no copy of them.

## 10. Errors and failure

Calls return 0, or -1 with a message in the caller's buffer. BoxTools returns 1 for an error. The messages are plain English and are mostly RISC OS 5.30's own. The main ones are listed in [section 8](#8-behaviour) beside the flows that give them.

The register layer turns a -1 into a RISC OS error block. OS_CLI gives the number of `os_cli_errnum()` with the command's error text, or "Bad command" when the text is empty. OS_FSControl gives &D6 for a command that fails. OS_GSTrans and OS_ReadArgs give &FD. OS_EvaluateExpression's errors take the numbers &162 to &169, "Buffer overflow" takes &1E4, and an error with no number of its own takes &161 (see `libriscos/swix_os.c`).

These failures behave specially:

- In an Obey file, the first error stops the file and is the file's error.
- An error from the `Run` or `Filer_Run` form of `os_start_task()` goes to standard error and is not returned. PipeDream's Help relies on this.
- A Linux error from a filing command is reported in RISC OS words, as the table in [section 8.11](#811-the-filing-commands) shows.
- A child that ends with status 130 is reported as "Escape".
- A path too long for the caller's buffer is returned as the empty string.

## 11. Configuration

| Setting | Effect |
|---|---|
| `ROSLIN_RES` | The resources root for `Resources:$.`, and the trusted root `$ROSLIN_RES/../Apps`. The default is `res`. |
| `ROSLIN_HOME` | Home, for the trusted roots, Downloads and `Choices`. Without it `$HOME` is used, and `Choices` is in `$HOME/.roslin`. |
| `HOME` | The Home disc, and `&` in filing commands. |
| `ROSLIN_DISCS` | The fixed discs, as `Name=/path;...`. Without it, Home and the mounts. Shares and sticks are added to either. |
| `ROSLIN_MOUNTS` | For tests: a file read in place of `/proc/self/mounts`. |
| `Choices/Boot` | Lines `trusted PATH` replace the default trusted roots. |
| `Choices/Appearance` | A line `controls NAME`, read by `*WimpTheme`. |
| `ROSLIN_WIMPD` | wimpd's socket for variables. The default is `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`). |
| `ROSLIN_SWI_TRACE` | Traces the variable requests made before Wimp_Initialise. |
| `ROSLIN_TASKWINDOW`, `TERM`, `ROSLIN_LINEEDIT` | Whether the line editor works, and its kind. `ROSLIN_LINEEDIT=0` turns it off. |
| `ROSLIN_SDK`, `ROSLIN$SDK` | The SDK: the environment variable, else the system variable, else `/roslin/sdk`. |
| `ROSLIN_CODE_ENGINE`, `CODE_GIT` | The engine for `*Mojo` and the program for `*Git`. |

The OS layer reads these system variables: `Run$Path`, `X$Path`, `Resources$Path`, `Obey$Dir`, `Alias$*`, `Alias$@RunType_XXX`, `Alias$@LoadType_XXX`, `Alias$BASIC`, `File$Type_XXX`, `Sys$ReturnCode`, `Sys$RCLimit`, `X$Error`, `Key$n`, `Copy$Options`, `Wipe$Options`, `Count$Options`, `RunARM32$RunImage`, `TaskWindow$RunImage`, `Wimp$ScrapDir`, `Code$Dir`, `Git$Dir` and `Tcl$Dir`.

A **path variable** `X$Path` holds a comma-separated list of prefixes used by names of the form `X:rest`. `Run$Path` lists the directories that `*Run` and an unknown command's name search. When it is unset, only the current directory is searched.

## 12. Security

- Commands run with the rights of the task that calls them. Linux refusals are reported in RISC OS words.
- Nothing that runs code is run, booted or obeyed from Downloads (HLD-R24). The folder is judged by real path, so neither a link nor an archive's contents escape the rule. The [high-level design](../01-high-level-design.md#104-what-a-program-may-run) states the rule for the whole system.
- An application's `!Boot` runs automatically only under a trusted root, and never below a directory whose name starts with a dot (HLD-R25). Elsewhere only its sprites load until the user runs it.
- `*Delete` and `*Wipe` never follow a link out of the directory given, and never remove a disc's root. `*Copy` refuses to copy onto or into itself, and honours locks unless the F option is given.
- A file name that contains a double quote is refused by `ro_run_as()`, because it cannot be quoted on a command line.
- `*CC` and `*C++` refuse the options that would change the target or the sysroot, so they build only for the SDK's target.
- A program started outside the desktop loses `ROSLIN_START_TOKEN` and `ROSLIN_TASKWINDOW`, and gets its standard input from `/dev/null`.
- The `*Spool` copier closes every inherited descriptor except its own, so it does not hold the task's connection to wimpd.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Command nesting depth | 16 |
| GSTrans macro nesting | 16 |
| Length of a `<name>` | 255 characters |
| Expression text | less than 1024 bytes |
| Expression string results | less than 1024 bytes |
| Expression depth | 60 |
| Variable read buffer | 1024 bytes; longer values are cut |
| OS_CLI line | 1023 bytes |
| OS_CLI error text | 256 bytes |
| Directory cache | 512 directories; a directory changed less than 2 s ago is not cached |
| Theme read retries | 1000, with 100 µs sleeps |
| `*Spool` end wait | 1 s |
| `*Spool` copier buffer | 4096 bytes |
| `*Copy` buffer | 64 KiB |
| `*Up` levels | 1 to 128 |
| `*Key` numbers | 0 to 15 |
| `*Help` text width | 78 columns; lists 76 columns |
| `*Cat` width | 79 columns |
| Sprite names | 12 characters |
| Line editor history | 200 lines by default |
| Escape sequence | each byte within 200 ms; at most 32 bytes |
| Caller's wait slice | at most 100 ms |
| BoxTools source scan | 4 MiB |
| `Sys$RCLimit` default | 256 |

The directory cache and the quick path of name conversion exist for speed. A RISC OS program such as StrongED makes hundreds of file calls when it starts, and on a network share each listing of a directory is slow. The cache answers repeated lookups in the same directory without reading it again.

## 14. Verification

Every suite is named in `tests/suites.tab` (HLD-R28). [Build, packaging and test](K20-build-test.md) describes how suites run.

| Suite | Program | What it checks | Requirements |
|---|---|---|---|
| `cli-parse` | `tests/cliparsetest.cpp` | GSTrans, alias and Obey parameters, expressions, `*If` splitting, OS_ReadArgs templates, redirection and `*Obey` options, with no desktop, on the Mac and Linux. Each expectation is tagged with its source: RISC OS's reference manuals, the RISC OS 5.30 kernel's behaviour, or ROSLIN's own rule. | K04-R19, K04-R25, K04-R26, K04-R27 |
| `lineedittest` | `tests/lineedittest.cpp` | The editor against the task window's terminal, with made-up keys; the task window's key encodings; `lineedit_read()` on a real pseudo-terminal, including resize, interrupt and a pipe giving `LINEEDIT_PLAIN`. | K04-R33, K04-R34 |
| `cli` | `tests/rosappstest_cli.inc` | One Obey file obeyed in a task window, through `os_cli()` with redirection and through OS_CLI, with the same output from each; `*Help` at a prompt; `*Commands -table`; the refusals of `*Delete` and `*Wipe`; ROSLIN's commands from BASIC's OSCLI. | K04-R18, K04-R19, K04-R20, K04-R23, K04-R32 |
| `cli-obey` | `tests/rosappstest_obey.inc` | `*Obey` options and parameters, `*If` and `*Eval`, redirection, GSTrans in commands, aliases, the return code, the filing and spool commands, refused and ignored commands, every template, and the OS_ReadArgs and OS_GSTrans SWIs. | K04-R16, K04-R17, K04-R20, K04-R24, K04-R25, K04-R27, K04-R28, K04-R38 |
| `cli-lang` | `tests/rosappstest_lang.inc` | The command line against RISC OS 5.30's results: each error's number and words, number variables, abbreviated aliases, a filing system's name before a command, `*Help`'s keywords, OS_GSInit and OS_GSRead. | K04-R18, K04-R25 |
| `cli-system`, `cli-net`, `cli-desk` | `tests/rosappstest_system.inc` and its neighbours | The filing and system commands, the network's, and the desktop's and the sound's. | |
| `cli-tools` | `tests/rosappstest_tools.inc` | The build commands, with and without an SDK: naming customs, `-o`, `-c`, desktop detection, compile errors and throwback, refusals, `*Make`, `*Git` and `*clang` by name. | K04-R31 |

The filer and application suites exercise `ro_file_type()`, `ro_run()` and `ro_boot()` through the desktop, and so cover K04-R01 to K04-R05, K04-R11 to K04-R14 and K04-R22 indirectly. `filertest` double-clicks documents whose application, folder and name have spaces (K04-R38), and one whose run action is a language's, `TaskWindow "<Obey$Dir>.count %%0"` (K04-R39). `rosapps-basic` runs a BBC BASIC application from a folder called `My Things`, by its type and alone (K04-R38 here; BBC BASIC's own names, in which a space is a hard space, are [K15-R42](K15-bbc-basic.md)). `cli-obey` obeys two files at the same time and checks that each reads its own `Obey$Dir` (K04-R21). No suite names a check of the nesting limit (K04-R15). The `cli-tools` suite checks only the `-target` refusal of K04-R31.

## 15. Known limitations

- `*Exec`, `*Backdrop`, `*Configure`, `*Status` and `*Desktop` are refused. The module, slot and mode commands are accepted and do nothing.
- OS_GSInit translates the whole string at once, so a change to the string before OS_GSRead is not seen.
- Variables are replaced across the whole line before most commands see it, which RISC OS does not do.
- A value cannot contain byte 0. A leading byte 1 marks a macro and a leading byte 2 a number.
- `Obey$Dir` is a Linux path. Lines that start with `#` are comments. Tabs in the text of `*Set`, `*Echo`, `*Key` and `*Do` become spaces, where RISC OS gives an error.
- Wimp_StartTask treats only `Run`, `Filer_Run`, `TaskWindow` and the `/` forms of [section 8.5](#85-starting-a-program) as `*` commands. Anything else is a Linux command line.
- Escape does not stop a long `*Copy` or `*Wipe`.
- `*Show` needs a wimpd that answers `WD_ENUM_VARS`.
- A new name `a.b`, where `a` is not a directory, is made as the Linux file `a.b` and shown as `a/b`. The two forms of a name are told apart only by what exists.
- Under `*Spool`, a program that asks whether its output is a terminal is told that it is not.
- !BASIC's OSCLI uses BOX's runtime's own command line, and passes on only the commands of `roslin_names[]` in `apps/basic/swi_bridge.c`. `*CC`, `*C++`, `*Make` and `*Git` are not among them.
- Archives are not available on the Mac host, because the archive library needs memory below 2 GB.
- `ro_type_of_leaf()` is defined with C linkage in `libriscos/os.cpp` but is not declared in `libriscos/riscos_os.h`.
- The header's comment on `boxtools_command()` omits `runscrap`, `cxx`, `project` and `homemerge`, which the function accepts.
- Most process state is not thread-safe.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), especially [RISC OS names on Linux files](../01-high-level-design.md#112-risc-os-names-on-linux-files) and [what a program may run](../01-high-level-design.md#104-what-a-program-may-run)
- [The glossary](../glossary.md)
- [wimpd, the window server](K01-wimpd.md), which holds the system variables
- [The Wimp protocol](K02-wimp-protocol.md), for the variable requests and the mirror
- [libriscos: the Wimp client library](K03-libriscos-wimp.md), for `os_set_var()` and the task calls
- [The SWI layer](K05-swi-layer.md), which answers OS_CLI and the other SWIs through this layer
- [System SWIs](K08-swi-system.md), for FileSwitch and archive names
- [BBC BASIC](K15-bbc-basic.md), whose OSCLI passes commands on
- [Sound](K16-sound.md), for the Music commands
- [The Filer](K18-filer.md), which boots and runs files through this layer
- [Printing](K19-printing.md), for `*PrintTo` and `*Printers`
- [Build, packaging and test](K20-build-test.md), for the library build and the suites
- [TaskWindow and Throwback](../minor/M05-taskwindow-throwback.md)
- [Language runtimes](../minor/M08-languages.md), for `*Tcl`
- [Development tools](../minor/M09-dev-tools.md), for the SDK
- [runarm32](../minor/M14-runarm32.md)
