# libriscos, the OS layer: specification

The OS layer is the part of libriscos that makes ordinary Linux files and
an ordinary Linux process look as a RISC OS program and a RISC OS user
expect. It gives every Linux file a RISC OS file type, converts RISC OS
names to Linux paths and back, keeps access attributes, runs a file by its
type, boots applications, obeys `*` commands and Obey files, reads command
text as RISC OS 5.30 does, builds programs with ROSLIN's SDK, and edits a
line at a task window's prompt. It is a library linked into every ROSLIN
program, with no process of its own. This document states what the layer
shall do, in EARS (section 3.1), one behaviour to a requirement.

It sits under [K04, libriscos: the OS layer](../../../ROSLINSPEC/key/K04-libriscos-os.md),
which is the design and states the requirements at a higher level
(K04-Rnn). docs/COMMANDS.md is the user's
account of the commands. Every requirement here refines one of K04's, and
says which, or covers a behaviour K04 describes without a requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the public C interface | `libriscos/riscos_os.h` |
| file types, name conversion, access, running, booting, starting programs, the command line `cli()`, redirection, the commands `!Boot` and `!Run` files use, `*Spool`, Obey files, the hand-over to runarm32, the readers' C wrappers, archive dispatch | `libriscos/os.cpp` |
| the interface between `os.cpp` and `commands.cpp` | `libriscos/os_commands.h` |
| the table of commands, `*Help`, `*Commands`, the filing, variable and other commands | `libriscos/commands.cpp` |
| the readers: GSTrans, numbers, parameters, expressions, `*If`, templates, redirection, `*Obey`'s options | `libriscos/cliparse.h`, `libriscos/cliparse.cpp` |
| the build commands and the SDK's programs by name | `libriscos/boxtools.cpp` |
| the line editor | `libriscos/riscos_lineedit.h`, `libriscos/lineedit.c` |

Out of scope: the store of system variables, which is wimpd's
([wimpd/spec.md](../../wimpd/spec.md)) and reached through the Wimp client
library ([K03](../../../ROSLINSPEC/key/K03-libriscos-wimp.md)); the register
layer that answers OS_CLI, OS_GSTrans, OS_ReadArgs and the filing SWIs
through this layer ([K05](../../../ROSLINSPEC/key/K05-swi-layer.md),
[K08](../../../ROSLINSPEC/key/K08-swi-system.md)); the archive library
itself (`libriscos/sparkbox.c`); the Services group of commands, which
[services/spec.md](../../services/spec.md) states; and what runarm32 does
with an Obey file handed to it, which
[apps/runarm32/spec.md](../../apps/runarm32/spec.md) 5.9 states (R32-R130,
R32-R131).

## 2. Terms

K04 1, 5 and 8 define file type, SWI, Wimp, wimpd, task window, GSTrans,
Obey file, runarm32, system variable, path variable, program runner, CLI
hook, booting, trusted root, macro, alias, template, archive library and
throwback. This document adds:

| term | meaning |
|---|---|
| the layer | the code of section 1, in whichever process links it |
| a typed name | a Linux leaf with a `,xxx` suffix of three hexadecimal digits |
| a runnable type | a type that runs the file's own contents as code, by the list of K04 8.4 or by its run action |
| a frame | one Obey file being obeyed: its path, the offset of its next line, the offset of the line being obeyed, and its arguments |
| depth | how many commands deep a line is obeyed, counted from 0 at `os_cli()` |
| an early command | a table command without `OS_CMD_AFTER_ALIAS`, obeyed before any alias of its name is looked up |
| a late command | a table command with `OS_CMD_AFTER_ALIAS` |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the layer, or the function or command a requirement
names.

### 3.2 Numbers and traces

A requirement is numbered `LO-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K04 requirement it refines, or "K04 n.n" for the section
that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R13 | system variables are held in wimpd, the same for every task |
| HLD-R15 | a RISC OS program runs in a 32-bit-clean process |
| HLD-R24 | nothing runnable in Downloads is run or booted |
| HLD-R25 | `!Boot` runs only under a trusted root |
| HLD-R26 | a file's type is carried in its Linux name, or inferred from it |
| HLD-R28 | every suite is named in `tests/suites.tab` |

## 5. Requirements

### 5.1 File types and leaf names

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R01 | X | If a path does not exist, then `ro_file_type()` shall return -1. | K04 5.1 |
| LO-R02 | U | `ro_file_type()` shall give a directory whose leaf starts with `!` and has more than one character type &2000, and any other directory type &1000. | K04-R03 |
| LO-R03 | U | `ro_file_type()` shall give a file whose leaf has at least 5 characters and ends in `,` and three hexadecimal digits the type those digits give. | K04-R01 |
| LO-R04 | U | `ro_file_type()` shall give a file with no type suffix the type its extension has in the extension table, matched in lower case, where a leaf that starts with `.` has no extension. | K04-R02 |
| LO-R05 | U | `ro_file_type()` shall give a file with neither suffix nor known extension &FE6 when any execute bit is set, and &FFD otherwise. | K04-R02 |
| LO-R06 | U | `ro_leaf_name()` shall remove a leaf's type suffix and show each `.` in it as `/`. | K04-R04 |
| LO-R07 | U | `ro_type_name()` shall give, for a type below &1000, the value of `File$Type_XXX` when it is set, else the built-in name, else `&` and three upper-case hexadecimal digits. | K04 5.1 |
| LO-R08 | U | `ro_type_from_name()` shall try the built-in names without case, then each `File$Type_XXX` from &000 to &FFF, then one to three hexadecimal digits with or without `&`, and return -1 when none matches. | K04 5.1 |
| LO-R09 | U | `ro_type_sprite()` shall name an application's sprite as its leaf in lower case, with `sm` before it for a small one, cut to 12 characters, falling back to `application` or `small_app` when the pool lacks it. | K04 5.1 |
| LO-R10 | U | `ro_type_sprite()` shall name a directory's sprite `directory` or `small_dir`, and a file's `file_xxx` or `small_xxx`, falling back to `file_xxx` or `small_xxx` literally when the pool lacks the type's own. | K04 5.1 |
| LO-R11 | U | `ro_set_type()` shall change a file's type only by renaming it within its directory, leaving the suffix off when the leaf would have that type without it. | K04-R05 |
| LO-R12 | X | If the rename fails, then `ro_set_type()` shall fail with "Cannot set the type of '\<leaf\>'". | K04 5.1 |
| LO-R13 | X | If an object of the new name exists already and is not the file itself, then `ro_set_type()` shall fail and leave both objects as they were. | K04-R05 |
| LO-R14 | U | `ro_save_path()` shall give the directory, `/`, and the desktop leaf with each `/` shown as `.`, with a lower-case `,xxx` suffix unless the leaf's extension already gives the type, or the type is &FFD and the leaf has no known extension. | K04 5.1 |
| LO-R15 | U | `ro_host_file()` shall give an existing object's path, else the path with this type's suffix if that exists, else the typed name `ro_typed_in()` finds, else, for a typed request whose directory exists, `ro_save_path()`'s answer, else the converted path. | K04 5.1 |
| LO-R16 | U | Every type suffix the layer makes shall be three lower-case hexadecimal digits. | K04 8.1 |

### 5.2 Converting names

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R20 | U | Every function of the layer that gives a path or a file name in a caller's buffer shall give the empty string, never a shortened name, when the result does not fit. | K04-R06 |
| LO-R21 | E | When a name holds `<`, `ro_host_path()` shall expand its variables first. | K04 8.2 |
| LO-R22 | E | When a name has `X:` before any of `.`, `/`, `<` and `$`, and is not `X::`, `ro_host_path()` shall join the rest to each comma-separated prefix of `X$Path`, each translated, and take the first result that exists with or without a type suffix, else the first prefix's. | K04-R07 |
| LO-R23 | U | `ro_host_path()` shall read a macro's value of a path variable without its leading byte 1. | K04 8.2 |
| LO-R24 | S | While `SharedCLibrary$Path` is unset, `ro_host_path()` shall read `SharedCLibrary:` as `Resources:$.Resources.CLib.`. | K04 8.12 |
| LO-R25 | S | While `Resources$Path` is unset, `ro_host_path()` shall read `Resources:$.rest` as `$ROSLIN_RES/rest` (by default `res/rest`), with or without a type suffix. | K04 8.2 |
| LO-R26 | X | If path variables lead back to one another, then `ro_host_path()` shall stop after 16 nested resolutions and give the name unresolved. | K04 8.2 |
| LO-R27 | U | `ro_host_path()` shall remove the first `/` of a name that starts `//`, and give an existing Linux path as it is. | K04 8.2 |
| LO-R28 | U | `ro_host_path()` shall take the base of `FS::Disc.$...` from the disc of that name, other than one at `/`, treat `Host` as the Linux root, and take a directory of the Linux root as a disc where no disc has its name. If the disc is not known, it shall give a path that cannot exist, which `ro_unknown_disc()` recognises, and log the name once. | K04 8.2 |
| LO-R29 | U | The discs shall be those of `ROSLIN_DISCS` (`Name=/path;...`) when it is set, else `Home` at `$HOME` and, on Linux, each mount of `/proc/self/mounts` other than `/` of an ordinary disc file system, named by its leaf, without repeats; and then each share under `/run/roslin-shares` and stick under `/run/roslin-discs`, with a number after a name already taken. They shall be read again when `ROSLIN_DISCS` or the kernel's mounts change. | K04 8.2 |
| LO-R30 | U | `ro_host_path()` shall read `$` alone as `/` and `$.` as `/`, and a `./` after the root as `/.`, so that a Linux name that starts with a dot is reachable. | K04 8.2 |
| LO-R31 | U | `ro_host_path()` shall first turn every `.` after the last `/` into `/` and take that path when the file, typed or not, or its directory exists. | K04 8.2 |
| LO-R32 | U | Otherwise `ro_host_path()` shall turn a `.` into `/` only where the part before it is a directory and the dotted name does not exist. | K04 8.2 |
| LO-R33 | U | `ro_host_path()` shall read a `/` in the leaf after the last converted separator as `.` when that name exists or the other does not, so that `readme/txt` is `readme.txt`. | K04 8.2 |
| LO-R34 | E | When the converted path does not exist, `ro_host_path()` shall look for each missing component without regard to case, the last one also ignoring its type suffix. | K04-R08 |
| LO-R35 | U | `ro_host_path()` shall give the converted path for a file not yet made whose directory exists, and otherwise the name as given. | K04 8.2 |
| LO-R36 | U | `ro_file_path()` shall give the file a name refers to, with its suffix, and return 0 when it exists, else -1 with `ro_host_path()`'s answer. | K04 5.2 |
| LO-R37 | U | `ro_typed_in()` shall prefer `,feb`, then `,ff8`, then `,fe6`, then the first other typed name in the directory's order, matched with or without case as asked. | K04 8.2 |
| LO-R38 | U | `ro_typed_in()` shall keep a directory's names, under a lock, while its modification time (seconds and nanoseconds) is unchanged. | K04 8.2 |
| LO-R39 | U | `ro_typed_in()` shall never cache a directory changed less than 2 s ago, and shall remove its old entry. | K04 8.2 |
| LO-R40 | U | The directory cache shall be emptied when a new entry is due and it holds more than 512 directories. | K04 8.2 |
| LO-R41 | U | `ro_riscos_name()` shall give an absolute Linux path as `$` and its components joined by `.`, dropping `.` components, resolving `..`, removing the leaf's suffix and showing each `.` in a name as `/`. | K04 5.2 |
| LO-R42 | U | `ro_riscos_name()` shall return a name that is not an absolute Linux path unchanged. | K04 5.2 |
| LO-R43 | U | `ro_canonical_name()` shall give a Linux path on a disc as `HostFS::<Disc>.$...` by the longest matching disc path other than `/`, and any other absolute path as `HostFS::Host.$...`. | K04 8.2 |
| LO-R44 | U | `ro_canonical_name()` shall resolve a name with a set path variable to the object it finds, and return any other RISC OS name unchanged. | K04 8.2 |
| LO-R409 | U | In a name that is not an existing Linux path, `ro_host_path()` shall read a `^` between dots as the parent of what is before it, when that is a directory, and the parent of `$` as `$`. | K04 8.2 |
| LO-R410 | E | When `Apps/FOLDER/!NAME` in the system's Apps does not exist and `Apps/!NAME` does, `ro_host_path()` shall give `Apps/!NAME`. | K04-R37 |
| LO-R45 | U | `ro_run_path_find()` shall give a name that holds `/`, `:`, `<` or `.`, or starts with `$`, as its typed path, and look for any other name in each entry of `Run$Path`, or the current directory alone when that is unset. | K04 11 |

### 5.3 Access attributes

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R50 | U | The layer shall keep the attribute byte, masked with 0x3F, in the extended attribute `user.riscos.attr` on Linux and `riscos.attr` on macOS, as well as in the mode bits. | K04 8.3 |
| LO-R51 | U | `ro_access()` shall return -1 for a missing object, and a directory's extended attribute as it is when it has one. | K04 8.3 |
| LO-R52 | U | `ro_access()` shall give owner read from `S_IRUSR` and public read from `S_IROTH`. | K04 8.3 |
| LO-R53 | U | `ro_access()` shall report an object its owner may write as owner-writable, public-writable when `S_IWOTH` is set, and never locked, whatever the extended attribute says. | K04-R09 |
| LO-R54 | U | `ro_access()` shall report an object its owner may not write as locked when it has no extended attribute, and otherwise take locked, owner write and public write from that attribute. | K04 8.3 |
| LO-R55 | X | If the object is missing, then `ro_set_access()` shall fail with "'\<leaf\>' not found". | K04 8.3 |
| LO-R56 | U | `ro_set_access()` shall set on a file `S_IRUSR` for owner read, `S_IRGRP` and `S_IROTH` for public read, and, unless locked, `S_IWUSR` for owner write and `S_IWGRP` and `S_IWOTH` for public write, keeping every other mode bit. | K04 8.3 |
| LO-R57 | U | `ro_set_access()` shall never change the mode bits of a directory. | K04-R10 |
| LO-R58 | X | If `chmod()` fails, then `ro_set_access()` shall fail with "Cannot set the access of '\<leaf\>'". | K04 8.3 |
| LO-R59 | U | `ro_set_access()` shall write the extended attribute whenever it succeeds. | K04 8.3 |
| LO-R60 | U | `ro_access_text()` shall give `L`, `W` and `R` for locked, owner write and owner read, then `/`, then `w` and `r` for public write and read. | K04 5.3 |

### 5.4 Running a file

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R65 | X | If the file does not exist, then `ro_run()` and `ro_run_as()` shall fail with "File '\<leaf\>' not found". | K04 8.4 |
| LO-R66 | X | If the file lies inside Downloads and the type is runnable, then `ro_run_as()` shall fail with `RO_DOWNLOAD_WORDS` and run nothing. | K04-R11 |
| LO-R67 | X | If the path holds `"`, then `ro_run_as()` shall fail with "Bad file name '\<leaf\>'". | K04 8.4 |
| LO-R68 | U | `ro_run_as()` shall put `./` before a path that holds no `/`, so that `exec` does not search `PATH`. | K04 8.4 |
| LO-R69 | E | When an application (&2000) is run and has not been booted in full, `ro_run_as()` shall boot it in full first, trusted or not. | K04 8.4 |
| LO-R70 | E | When an application is run, `ro_run_as()` shall obey its `!Run` if that is an Obey file, start it if it is a program, else start its `!RunImage` (under runarm32 if ARM code), else fail with "Application '\<name\>' has no !Run file". | K04 8.4 |
| LO-R71 | X | If the type is &1000, then `ro_run_as()` shall fail with "'\<leaf\>' is a directory". | K04 8.4 |
| LO-R72 | E | When the type is &FEB, `ro_run_as()` shall obey the file with `os_obey()` and its arguments. | K04 8.4 |
| LO-R73 | E | When the type is &FF8, the file is ARM code, and either no program runner is set or the Filer runs it, `ro_run_as()` shall start `runarm32` with the file and its arguments. | K04 8.4 |
| LO-R74 | E | When the type is &FFC and the file is ARM code, `ro_run_as()` shall start it under a runarm32 of its own. | K04 8.4 |
| LO-R75 | E | When the type is &FE6, or &FF8 not run under runarm32, `ro_run_as()` shall give the file to the program runner if one is set, and start it otherwise. | K04 8.4 |
| LO-R76 | O | Where the process has a CLI hook and `Alias$BASIC` is set, `ro_run_as()` shall run a BASIC file (&FFB) as `BASIC -quit <file> <args>`, and wait for the program to end when the process is not a task. | K04 8.4, K04-R41 |
| LO-R77 | U | `ro_run_as()` shall run any other type through `Alias$@RunType_XXX`, with `%0` the file and the arguments after it, and a MIDI file (&FD4) with no run action through `PlayMIDI %*0`. | K04 8.4 |
| LO-R78 | X | If no run action is set, then `ro_run_as()` shall fail: for a programming language's file whose application is not on this machine with "\<language\> is not on this machine: !Stowage puts it back" (languages.h), else with "There is no run action for files of type \<name\>", or for a TkScript or Tcl file with "\<name\> files are run by !Tcl, and !Tcl has not been seen: open the directory that holds it (Apps), then try again". | K04 8.4 |
| LO-R79 | E | When `ro_filer_run_as()` runs ARM code, it shall start runarm32 with `--dir` and the object's own directory, so that the program starts there. | K04 8.4 |
| LO-R411 | U | A parameter with a space shall be put in a run or load action in quotes, and inside the action's own quotes as `""parameter""`; and the splitting into words shall read `""` inside quotes as one double quote. | K04-R39 |
| LO-R412 | E | When `ro_edit()` is given a file whose type has `Alias$@EditType_XXX`, it shall obey that action with the file as `%0`, and return `RO_NO_EDIT` when the type has none. | K04 5.4 |
| LO-R80 | U | `ro_is_arm_code()` shall return 1 only for a file of type &FF8, &FFC or &FFA whose first four bytes exist and are not `\177ELF`. | K04 5.4 |

### 5.5 Starting a program

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R85 | S | While the process is a Wimp task, `start()` shall start the command through `wimp_start_task()` and keep the new task's handle for `os_start_task()`. | K04 8.5 |
| LO-R86 | X | If `wimp_start_task()` or the fork fails, then `start()` shall fail with "Wimp_StartTask failed for \<command\>". | K04 8.5 |
| LO-R87 | X | If, in a process that is not a task, the program's path holds `/` and is not executable, then `start()` shall fail with "File '\<leaf\>' not found". | K04 8.5 |
| LO-R88 | S | While the process is not a task and not in hand-on mode, `start()` shall run the program in a session of its own by a double fork, with standard input from `/dev/null` and without `ROSLIN_START_TOKEN` or `ROSLIN_TASKWINDOW`, and wait only for the first child. | K04-R29 |
| LO-R89 | O | Where `os_start_hand_on(1)` was called and `ROSLIN_START_TOKEN` is set, `start()` shall fork once, keep the token in the program's environment, and wait up to 8 s for the program to end. | K04 8.5 |
| LO-R413 | X | If the command's program is a file in Downloads whose type is runnable, then `start()` and `os_start_task()` shall fail with `RO_DOWNLOAD_WORDS`. | K04-R11 |
| LO-R414 | X | If the program is a dynamic 64-bit ELF program that needs a shared library found in none of its `RUNPATH` directories, nor in `/roslin/lib` when it has none, then `start()` shall fail and name the library. | DYNLOAD DL-R17 |
| LO-R90 | X | If `execv()` or `execvp()` fails in the program's process, then that process shall exit with status 127. | K04 8.5 |
| LO-R91 | E | When the command's first word, without stars, is `Run`, `Filer_Run`, `/`, or `/` followed by `/`, `<` or a name holding `:`, `os_start_task()` shall obey it as a command line with the program runner cleared for that time. | K04 8.5 |
| LO-R92 | X | If such a command fails, then `os_start_task()` shall write `Wimp_StartTask: <command>: <error>` to standard error and return success with no error. | K04-R30 |
| LO-R93 | E | When the command starts `TaskWindow` as a word, `os_start_task()` shall start `TaskWindow$RunImage`, else `taskwindow` on `PATH`, with the rest of the line. | K04 8.5 |
| LO-R94 | U | `os_start_task()` shall give any other command to `wimp_start_task()` as a Linux command line, and give the new task's handle, or 0, in `*child`. | K04 8.5 |
| LO-R95 | E | When `*WimpTask` is given a command that `*Run` obeys, it shall obey it with the program runner cleared, and give any other command to `start()`. | K04 8.5 |

### 5.6 Booting and Downloads

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R100 | U | The trusted roots shall be the lines `trusted PATH` of `$ROSLIN_HOME/Choices/Boot`, else `$HOME/.roslin/Choices/Boot`, and with no such lines `$ROSLIN_RES/../Apps` and `$ROSLIN_HOME`, else `$HOME`, each taken by real path once in each process. | K04 8.6 |
| LO-R101 | U | A root that does not exist, and the root `/`, shall trust nothing. | K04 8.6 |
| LO-R102 | U | An application shall lie under a trusted root only when its real path starts with the root and `/`, and holds no `/.` after the root. | K04-R12 |
| LO-R103 | E | When `ro_boot()` is given an application outside Downloads under a trusted root, it shall boot it in full. | K04-R12 |
| LO-R104 | E | When `ro_boot()` is given any other application not yet booted or seen, it shall mark it sprites-only and load only its `!Sprites` and `!SpritesV`. | K04-R13 |
| LO-R105 | U | The layer shall boot an application in full at most once in each process, whatever form of its path it is given. | K04-R14 |
| LO-R106 | E | When an application is booted in full, the layer shall obey its `!Boot` if that exists and is an Obey file, and otherwise load its `!Sprites` unless they are loaded already. | K04 8.6 |
| LO-R107 | U | A file shall count as an Obey file when its type is &FEB, or when its type is not &FE6 or &FF8 and none of its first 64 bytes is below 9 or from 14 to 31. | K04 8.6 |
| LO-R108 | E | When `*Filer_Boot` is given an application, it shall boot it in full whether or not it is trusted. | K04 8.6 |
| LO-R109 | U | `ro_booted()` shall return 1 when the process has booted the application in full or loaded its sprites. | K04 5.4 |
| LO-R110 | U | The Downloads folder shall be `Downloads` in `$ROSLIN_HOME`, else `$HOME`, else `/home`, taken by real path, and with no such folder nothing shall count as inside it. | K04 8.4 |
| LO-R111 | U | A path whose real path cannot be found shall count as being where its nearest existing part is, so that an archive's contents in Downloads count as inside it. | K04-R11 |
| LO-R112 | U | The runnable types shall be &2000, &FEB, &FF8, &FE6, &FFC, &FFB, &FFA, &FFE, &FEA, &E1F, &FD1, &A73, &A6D, &A6B, &18C, &A75, &A74, &A76, &A7B, &ED1, &A71, &D21, &A68 and &A89, and any other type whose run action is set and is not `Run <prog>.!Run ...`. | K04 8.4 |
| LO-R113 | U | `ro_download_refused()` shall return 1 exactly when the path is inside Downloads and the type is runnable. | K04-R11 |

### 5.7 The command line

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R120 | U | `os_cli()` shall obey one line at depth 0, clear the caller's error buffer first, and return 0, or non-zero with the error's text. | K04 5.5 |
| LO-R121 | X | If a line is to be obeyed more than 16 commands deep, counting aliases, run actions and every command that obeys another, then the layer shall fail with "Too many nested commands". Each Obey file begins the count again (LO-R418). | K04-R15 |
| LO-R122 | U | `cli()` shall strip leading spaces and stars and trailing CR, LF and spaces, and do nothing for an empty line or one that starts with `\|` or `#`. | K04 8.7 |
| LO-R123 | U | `cli()` shall remove a leading `%` and then look up no alias for the line. | K04 8.7 |
| LO-R124 | U | `cli()` shall put a space before a `"` that follows a run of letters, digits, `_` and `.` at the line's start. | K04 8.7 |
| LO-R125 | U | `cli()` shall put a space after `FX`, `Key` or `Opt` when a decimal or `&` hexadecimal number follows at once and is followed by the end, a space or a comma. | K04 8.7 |
| LO-R126 | E | When a CLI hook is set, `cli()` shall give it the line after redirection is taken, and return its result when that is 0 or more. | K04 5.5 |
| LO-R127 | U | `cli()` shall split the line into words, a quoted part being one word without its quotes, and look the first up in the table without regard to case. | K04 8.7 |
| LO-R128 | U | A word that ends in `.` and is otherwise letters, digits and `_` shall name the first command in the table that starts with it, and `.` alone shall be `*Cat`. | K04 5.8 |
| LO-R415 | U | A word that ends in `.` and names no command of the table shall name the first alias, in name order, that starts with it, other than `Alias$@...`. | K04 8.7 |
| LO-R416 | U | `cli()` shall leave out a filing system's name before a command, as in `-HostFS-Cat` and `HostFS:Cat`. | K04 8.7 |
| LO-R417 | U | In a command line, in an alias that is used and in the value that `*Set` gives an `Alias$` variable, a word that names by a variable an existing directory with a space in its path shall stay one word. | K04-R38 |
| LO-R129 | E | When the line is a table command's name and `?` alone, and the command lacks `OS_CMD_NO_QUERY`, `cli()` shall print its syntax and template and obey nothing. | K04 8.7 |
| LO-R130 | U | An early command shall run before any alias of its name is looked up, with the line's variables expanded by `cl_expand_vars()` unless it is `OS_CMD_RAW` or the line is already expanded. | K04-R16 |
| LO-R131 | U | `cli()` shall read a first word of `/` alone, or one that starts `/<`, as `*Run`. | K04 8.7 |
| LO-R132 | E | When `Alias$<name>` is set and no `%` came first, `cli()` shall obey the alias in place of a late command or file of that name. | K04-R17 |
| LO-R133 | U | `cli()` shall translate an alias that is a macro by GSTrans keeping quotes, and expand any other alias's variables, before putting in its parameters. | K04 8.7 |
| LO-R134 | U | `cli()` shall put an alias's parameters in by `cl_substitute()` with the text after the highest parameter used added, split the result at CR and LF, and obey each part, already expanded, one deeper, stopping at the first that fails. | K04 8.7 |
| LO-R135 | E | When no alias is set, `cli()` shall run a late command. | K04 8.7 |
| LO-R136 | E | When the word is no command and no alias, `cli()` shall run a file found on `Run$Path` by `ro_run()` with the rest of the line. | K04 8.7 |
| LO-R137 | E | When no file is found, `cli()` shall try the word as an SDK tool. | K04 8.7 |
| LO-R138 | X | If the word is no command, alias, file on `Run$Path` or SDK tool, then `cli()` shall fail: for a programming language's command whose application is not on this machine, or an SDK tool's name where there is no SDK, with "\<language\> is not on this machine: !Stowage puts it back" (languages.h), else with "File '\<name\>' not found". | K04-R18 |
| LO-R419 | U | `os_cli_errnum()` shall give RISC OS 5.30's number for the error that the last `os_cli()` on the thread gave, &FE for words that have none, and 0 after a success. | K04 5.5 |
| LO-R139 | U | `os_set_program_runner()` and `os_set_cli_hook()` shall set the runner and the hook, and NULL shall restore the default runner and remove the hook. | K04 5.5 |

### 5.8 Variables and the return code

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R145 | U | Every system variable the layer reads or writes shall be read and written in wimpd through `os_read_var()`, `os_set_var()` and `os_enum_vars()`, with no copy held in the layer. | K04-R35 |
| LO-R146 | S | While `Sys$Time`, `Sys$Date` or `Sys$Year` is unset, every reader, OS_ReadVarVal's with them, shall give the local time as `%H:%M:%S`, `%a,%d %b` or `%Y`. | K04 8.7 |
| LO-R147 | S | While `Sys$ReturnCode` or `Sys$RCLimit` is unset, every reader, OS_ReadVarVal's with them, shall give `0` or `256`. | K04 8.7 |
| LO-R148 | U | `os_return_code()` shall set `Sys$ReturnCode` to the code. | K04-R28 |
| LO-R149 | X | If the code is above `Sys$RCLimit`, or 256 when that is unset, then `os_return_code()` shall fail with "Return code limit exceeded". | K04-R28 |
| LO-R150 | E | When `*Set Sys$RCLimit` is obeyed, the layer shall store the value read as a signed number as its absolute value. | K04 8.7 |
| LO-R151 | E | When `*Set Sys$ReturnCode` is obeyed, the layer shall store the value read as a signed number, and fail with "Negative return code" below 0 or "Return code limit exceeded" above the limit. | K04 8.7 |
| LO-R152 | U | `*Set` shall translate its value by GSTrans with a tab read as a space, taking away a string's quotes, and `*SetMacro` shall store its value as written after a byte 1. | K04 8.12 |
| LO-R153 | X | If `*Set` or `*SetMacro` has no value after the name, then it shall fail with its syntax. | K04 8.12 |
| LO-R154 | U | `*Unset` shall remove one variable, or every variable a name holding `*` or `#` matches. | K04 5.8 |
| LO-R155 | U | `*Show` shall print `Name : value`, `Name(Macro) : value` or `Name(Number) : value`, with control characters as `\|X` and 127 as `\|?`. | K04 8.12 |
| LO-R156 | E | When `*Show` is given a name that matches no variable, it shall show nothing and give no error, as RISC OS 5.30 does. | K04 8.12 |
| LO-R157 | U | `*Key n` shall set `Key$n` to its text translated now for n from 0 to 15, and unset it for an empty text. | K04 8.12 |
| LO-R158 | U | `*SetEval` shall store an expression's result, a string as a string and a number as a number variable, which is read as its decimal digits. | K04 8.12 |

### 5.9 Obey files

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R165 | X | If the Obey file cannot be opened, then `obey_run()` shall fail with "File '\<leaf\>' not found". | K04 8.8 |
| LO-R166 | U | `obey_run()` shall read the whole file before its first line is obeyed. | K04 8.8 |
| LO-R167 | U | A line shall end at any control character but a tab, a tab shall be a space, and CR followed by LF shall be one line end. | K04 8.8 |
| LO-R168 | U | `obey_run()` shall put each line's parameters in by `cl_substitute()`, adding nothing to a line that names none. | K04 8.8 |
| LO-R169 | U | `Obey$Dir` shall be set to the Linux directory of the file before each of its lines, in wimpd and for the process itself, which reads its own value whatever another process sets. | K04-R21 |
| LO-R170 | E | When the file ends, `obey_run()` shall restore `Obey$Dir` to the directory of the Obey file that called it, or unset it when there was none. | K04-R21 |
| LO-R418 | X | If 32 Obey files are open inside each other, then `obey_run()` shall fail with "Too many nested Obey files". | K04-R36 |
| LO-R420 | X | If the file is in Downloads, then `obey_run()` shall fail with `RO_DOWNLOAD_WORDS`, whatever command asks for it. | K04-R11 |
| LO-R421 | E | When a line fails, the layer shall set `Obey$FailedFile` and `Obey$FailedLine` to the innermost file and the line's number, both being unset when an outermost Obey file begins. | TASKWINDOW TW-R10 |
| LO-R171 | O | Where `-v` is given, `obey_run()` shall print each line as `Obey: <line>` before obeying it. | K04 8.8 |
| LO-R172 | U | An Obey file shall stop at its first line that fails, and that line's error shall be the file's error. | K04-R20 |
| LO-R173 | S | While the process has no CLI hook, `obey_run()` shall hand the rest of every open Obey file to runarm32 when a word of a line names a file of ARM code, and obey nothing more of them itself. | K04-R22 |
| LO-R174 | U | The hand-over shall start `RunARM32$RunImage`, else `runarm32` on `PATH`, with one `--obey PATH OFFSET NARGS ARGS...` group for each frame, innermost first, the innermost from the line that runs ARM code and each outer one from its next line. | K04 8.8 |
| LO-R175 | U | `os_obey()` shall split its arguments into the parameters `%0` to `%9` and the rest, `%0` being the first argument. | K04 5.5 |
| LO-R176 | U | `os_obey_from()` shall obey a file from a byte offset with its parameters given as words, an empty word as `""`. | K04 5.5 |
| LO-R177 | E | When `*Obey` is given no file and no option, it shall end every Obey file being obeyed after the current line. | K04 8.8 |
| LO-R178 | U | `*Obey` shall accept `-v` and `-c`, together or apart, and fail on `-m` because there is no memory of commands at an address. | K04 8.8 |
| LO-R179 | U | `os_obey_stack()` shall give the frames as `--obey` groups, innermost first from the line being obeyed, and return -1 when they do not fit. | K04 8.8 |
| LO-R180 | E | When `*AemuExecute` is obeyed inside an Obey file, it shall hand its line and the rest of every open file to `runarm32 --26bit`, and alone it shall start `runarm32 --26bit --cli-hex` with the command in hexadecimal. | K04 8.12 |

### 5.10 Redirection and spooling

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R185 | U | `cl_take_redirection()` shall take the first well-formed `{ ... }` outside quotes, holding one or more of `< name`, `> name` and `>> name` each followed by a space, with the spaces after it, and leave any text after it on the line. | K04 8.9 |
| LO-R186 | U | A brace inside quotes, and a malformed pair of braces, shall stay on the line as text. | K04 8.9 |
| LO-R187 | U | The name `null:` shall be `/dev/null`, and an output file shall be resolved by `ro_host_file()` as Text and opened with `O_CREAT` and `O_TRUNC`, or `O_APPEND` for `>>`, mode 0666. | K04 8.9 |
| LO-R188 | U | Redirection shall apply to the one command on its line, and descriptors 0 and 1 shall be put back when that command returns, whatever it returns. | K04-R19 |
| LO-R189 | X | If the input file cannot be opened, then the line shall fail with "File '\<name\>' not found"; and if the output file cannot, with "Cannot write to '\<name\>'". | K04 8.9 |
| LO-R190 | E | When `*Spool` or `*SpoolOn` is obeyed, the layer shall first end any spool, restoring standard output and waiting at most 1 s for the copier. | K04 8.9 |
| LO-R191 | X | If `*SpoolOn`'s file does not exist, then it shall fail with "File '\<name\>' not found". | K04 8.9 |
| LO-R192 | U | A spool shall resolve its file as Data (&FFD), and copy each read of up to 4096 bytes both to the old standard output and to the file. | K04 8.9 |
| LO-R193 | U | The spool's copier shall run in a session of its own by a double fork, and close every descriptor below 4096 but standard output, the file and its two pipe ends. | K04 12 |
| LO-R194 | X | If the copier cannot be started, then `*Spool` shall fail and leave standard output as it was. | K04 8.9 |

### 5.11 GSTrans, numbers and parameters

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R200 | U | `cl_gstrans()` shall skip leading spaces and, unless quotes are kept, read a leading quote as the start of a string in which `""` is one quote. | K04 8.10 |
| LO-R201 | X | If a string has no closing quote, or the text holds a control character, then `cl_gstrans()` shall fail with "String not recognised". | K04 8.10 |
| LO-R202 | U | `cl_gstrans()` shall read `\|\|`, `\|"` and `\|<` as the character, `\|?` as 127, `\|!` as setting the top bit of the next character, and any other `\|x` as a control character. | K04-R25 |
| LO-R203 | U | `cl_gstrans()` shall read `<name>`, of up to 255 characters with no space or control character, as the variable's value, nothing when unset, and a numeric name as the character of that code. | K04-R25 |
| LO-R204 | U | `cl_gstrans()` shall translate a macro's value in turn, nesting macros at most 16 deep, and give nothing for a macro named deeper. | K04-R25 |
| LO-R205 | X | If a translation would read more than a bounded number of macro values in all, then `cl_gstrans()` shall stop and fail rather than run on. | K04 13 |
| LO-R206 | U | `cl_gstrans()` shall end at a space outside quotes with `CL_GS_SPACE_ENDS`, read `\|` as a plain character with `CL_GS_KEEP_BARS`, `"` with `CL_GS_KEEP_QUOTES`, and `<` with `CL_GS_NO_VARS`. | K04 8.10 |
| LO-R207 | U | `cl_expand_vars()` shall replace `<Var>` and `<65>` only, translating a macro's value, and leave each bar and the character after it untouched. | K04 5.11 |
| LO-R208 | U | `cl_read_unsigned()` shall read decimal, `&` hexadecimal and `base_digits` with a base from 2 to 36. | K04 8.10 |
| LO-R209 | X | If a number is above 0xFFFFFFFF, has no digits, or has a base outside 2 to 36, then `cl_read_unsigned()` shall fail with "Number too big", "Number not recognised" or "Base not recognised". | K04 8.10 |
| LO-R210 | U | `cl_substitute()` shall split its arguments at spaces into up to 10 parameters and the rest, a quoted part being one parameter with its quotes, up to the first line end. | K04 8.10 |
| LO-R211 | U | `cl_substitute()` shall give `%%` as `%`, `%0` to `%9` as a parameter, and `%*n` as parameter n and all after it. | K04 8.10 |
| LO-R212 | O | Where `append` is asked, `cl_substitute()` shall add the parameters after the highest one used, unless `%*n` was used. | K04 8.10 |

### 5.12 Expressions, `*If` and templates

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R220 | U | `cl_evaluate()` shall read numbers, quoted strings, bare variable names and the operators of K04 8.10, the word operators in upper case only. | K04-R26 |
| LO-R221 | U | `cl_evaluate()` shall replace each `<Name>` outside quotes before reading, unless the text is already expanded. | K04 8.10 |
| LO-R222 | U | `cl_evaluate()` shall bind operators by RISC OS 5.30's left and right precedences as K04 8.10's table gives them. | K04-R26 |
| LO-R223 | U | Truth shall be -1 and falsehood 0, `+` shall join two strings, and strings shall compare byte by byte. | K04 8.10 |
| LO-R224 | X | If a string meets an integer and is not wholly a signed number, then `cl_evaluate()` shall fail with "String is not convertible to integer". | K04 8.10 |
| LO-R225 | U | `/` and `MOD` shall truncate toward zero, a negative shift shall go the other way, and a shift of 32 or more shall saturate. | K04 8.10 |
| LO-R226 | X | If operands nest more than 60 deep, a string reaches 1024 bytes, or the expanded text reaches 1024 bytes, then `cl_evaluate()` shall fail with "Expression stack overflow", "String too long" or "Buffer overflow". | K04 13 |
| LO-R227 | X | If an operand is missing, brackets do not match, an operand is unknown, or a divisor is 0, then `cl_evaluate()` shall fail with "Missing operand", "Mismatched brackets", "Unknown operand" or "Division by zero". | K04-R26 |
| LO-R228 | U | `cl_evaluate()` shall read a bare variable whose text is wholly a decimal integer within 32 bits as that number. | K04 15 |
| LO-R229 | U | `cl_value_shown()` shall show a number in decimal, and a string with control characters as `\|X`, 127 as `\|?`, and `\|`, `"` and `<` after a bar. | K04 5.11 |
| LO-R230 | U | `cl_split_if()` shall find ` then` followed by a space or the end, and ` else` followed by a space, in either case. | K04 8.10 |
| LO-R231 | X | If `*If` has no THEN, or its condition is a string, then it shall fail with "There is no THEN" or "Expression is a string". | K04 8.10 |
| LO-R232 | U | `*If` shall obey the THEN part for a non-zero condition and the ELSE part otherwise, one deeper. | K04 8.12 |
| LO-R233 | U | `*IfThere` shall obey its THEN part when the one object named before Then exists, typed or not, and its ELSE part otherwise. | K04 5.8 |
| LO-R234 | U | `cl_read_args()` shall read keywords separated by `,`, a keyword's names separated by `=`, and the qualifiers `/A`, `/K`, `/S`, `/E` and `/G`. | K04-R27 |
| LO-R235 | U | `cl_read_args()` shall read `-name` as a keyword by its full name or by its first letter, the letter standing alone for a keyword that takes a value, and switches given by letter running together. | K04 8.10 |
| LO-R236 | U | `cl_read_args()` shall give any other item to the first keyword not yet given that is neither `/K` nor `/S`. | K04 8.10 |
| LO-R237 | X | If an item has no keyword to fill, a keyword is unknown, a `/A` keyword is missing, a keyword is given twice, or a quote is not closed, then `cl_read_args()` shall fail with "Parameters not recognised", "Argument repeated" or "String not recognised". | K04 8.10 |
| LO-R238 | U | `cl_read_args()` shall evaluate a `/E` value as an expression and translate a `/G` value by GSTrans. | K04-R27 |
| LO-R239 | U | `cl_template_ok()` shall reject an unknown qualifier, a name with characters other than letters, digits and `_`, and an empty name other than the first. | K04 8.10 |
| LO-R240 | X | If a command's text does not fit its template, or a command that takes no arguments is given some, then the command shall fail with its syntax. | K04 5.12 |

### 5.13 The table, `*Help` and `*Commands`

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R250 | U | `*Help`, `*Commands`, `*Commands -table`, `*Command ?`, a command's syntax error and `os_command_get()` shall all take a command's name, group, syntax, help, origin, flags and template from the one table `os_commands[]`. | K04-R23 |
| LO-R251 | U | `os_command_get()` shall give line `i` of the table and return 1, or 0 for an `i` outside it or a null `out`. | K04 5.5 |
| LO-R252 | U | `*Commands -table` shall print one line per command with eight tab-separated fields: name, group, origin (`RISC OS`, `BOX` or `ROSLIN`), kind (`command`, `ignored`, `refused` or `prompt`), syntax, help with each newline as `\n`, template (`-` for text read whole) and the kinds template that `os_command_kinds()` gives. | K04 5.8, K04-R40 |
| LO-R253 | U | `*Help` alone shall say how to ask and list the groups; with a command's name it shall give that command's help and syntax, with letters and a dot each command that starts with them, and with a group's name a line for each of its commands. | K04 8.12 |
| LO-R254 | U | `*Help Commands` and `*Commands` shall list the commands by group in the table's order, and then the aliases applications added, other than `Alias$@...`. | K04 8.12 |
| LO-R255 | E | When `*Help` is given a name that is no command or group, it shall describe `Alias$<name>` if set, and otherwise say "No help found for '\<name\>'". | K04 8.12 |
| LO-R256 | U | `*Help` shall wrap its text at 78 columns, printing a line that starts with a space as it is, and list names in columns 76 wide. | K04 13 |
| LO-R257 | X | If a refused command is obeyed, then it shall fail with "*Name is not obeyed on ROSLIN. " followed by the second line of its help. | K04-R24 |
| LO-R258 | U | An ignored command shall succeed and do nothing. | K04 5.5 |
| LO-R259 | U | `*RMEnsure MODULE VERSION COMMAND` shall obey COMMAND, one deeper, only when MODULE is one of the 51 native modules and VERSION is newer than its RISC OS 5.30 version, compared as units times 100 plus hundredths. | K04 8.12 |
| LO-R260 | X | If `*Quit` is obeyed, then it shall fail with "*Quit ends a task window's command line: there is none here". | K04 8.12 |

### 5.14 The filing commands

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R270 | U | The filing commands shall accept names in RISC OS or Linux form, with a leading `@` the current directory, `&` Home or the directory that `*URD` gave, `%` Home or the library that `*Lib` gave, `\` the previous `*Dir` location and `^` the parent, which may repeat. | K04 8.11 |
| LO-R271 | U | The wildcards `*` and `#` shall match without regard to case, in the last element only, and never a name that starts with a dot. | K04 8.11 |
| LO-R272 | X | If a wildcard is in any element but the last, then the command shall fail with "Wildcards are for the last name only". | K04 8.11 |
| LO-R408 | U | In a name in Linux form, a last element after the last slash that holds dots shall be read as RISC OS names after a Linux directory (as `<Obey$Dir>.Leaf.*` makes them), when what is before its last dot is a directory: the last name, where wildcards go and which `*Copy`'s destination `*` stands for, is then after that dot. | K04 8.11 |
| LO-R273 | X | If a pattern would need more than a bounded number of steps to match a name, then the matcher shall stop and count it as no match. | K04 13 |
| LO-R274 | U | Objects shall be listed in name order without regard to case. | K04 8.11 |
| LO-R275 | U | The options of `*Copy`, `*Wipe` and `*Count` shall come from `Copy$Options`, `Wipe$Options` or `Count$Options` and then the command's letters, `~` turning the next one off, with V on by default except for `*Count`. | K04 8.11 |
| LO-R276 | X | If an option letter is not the command's, or C is given with no terminal on standard input, then the command shall fail and change nothing. | K04 8.11 |
| LO-R277 | U | `*Delete` and `*Remove` shall take one name and no wildcards, and `*Remove` of a missing object shall succeed. | K04 8.11 |
| LO-R278 | U | `*Delete`, `*Remove` and `*Wipe` shall never follow a link, at the object given or at any depth below it, and shall remove a link itself. | K04-R32 |
| LO-R279 | X | If the object is a disc's root or the Linux root, then `*Delete`, `*Remove`, `*Wipe` and `*Rename` shall fail with "A disc's root cannot be deleted" (or renamed). | K04-R32 |
| LO-R280 | X | If an object is locked, and for `*Wipe` F is not given, then `*Delete`, `*Remove` and `*Wipe` shall fail with RISC OS 5.30's error &C3, "This item is locked to stop changes being made to it". | K04 12 |
| LO-R281 | U | `*Wipe` without R shall remove a directory only when it is empty, and shall remove files whatever R says. | K04 8.11 |
| LO-R282 | X | If `*Copy` would copy an object onto itself (same device and inode) or a directory into itself, then it shall refuse. | K04 12 |
| LO-R283 | U | `*Copy` shall keep the source's type suffix, mode and modification time, copy a link as a link, and copy with a 64 KiB buffer. | K04 8.11 |
| LO-R284 | X | If a copy fails part way, then `*Copy` shall remove the partial file. | K04 8.11 |
| LO-R285 | U | `*Copy` shall remove a regular file of the destination's name under another type suffix, matched without case, once the copy is made. | K04 8.11 |
| LO-R286 | U | `*Copy` without R shall skip a directory and say so when verbose. | K04 8.11 |
| LO-R287 | X | If the destination is locked and F is not given, then `*Copy` shall refuse. | K04 12 |
| LO-R288 | X | If `*Rename` is given wildcards, a root, an existing target that is not the source, or a locked source, then it shall refuse. | K04 8.11 |
| LO-R289 | U | `*Create` shall read its length, execution address and load address in hexadecimal, give the file type ttt for a load address `&FFFtttxx`, and make it Data with no execution address. | K04 8.11 |
| LO-R290 | U | `*Build` and `*Append` shall read standard input a byte at a time until it ends, translating each line by GSTrans keeping its leading spaces, and prompt with a line number at a terminal. | K04 8.11 |
| LO-R291 | X | If `*Append`'s file does not exist, then it shall fail with "File '\<name\>' not found". | K04 8.11 |
| LO-R292 | U | The filing commands shall report a Linux error in the words of K04 8.11's table. | K04 8.11 |
| LO-R293 | U | `*Type` and `*List` shall show a control character other than a tab as `\|X`, 127 as `\|?`, and `\|` as `\|\|`, read CR and CR LF as a line end, and with `-tabexpand` expand a tab to the next column of eight. | K04 5.8 |
| LO-R294 | U | `*Up` shall take a count from 1 to 128, and `*Dir` with no name shall go to Home. | K04 13 |

### 5.15 The other commands

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R300 | U | `*Eval` shall print `Result is an integer, value : X` or `Result is a string, value : X`. | K04 8.12 |
| LO-R301 | X | If `*Load`'s type has no `Alias$@LoadType_XXX`, then it shall fail with "There is no load action for files of type X". | K04 8.12 |
| LO-R302 | X | If `*SetType` is given a type that is no name and no number, then it shall fail with RISC OS 5.30's error &41D, "File type is unrecognised". | K04 8.12 |
| LO-R303 | E | When `*Filer_Run` is given an object and no task named Filer is running, it shall run the object found on `Run$Path` as the Filer would, by `ro_filer_run_as()`. | K04 8.12 |
| LO-R304 | U | `*Filer_OpenDir`, `*Filer_CloseDir` and `*Filer_Run` shall broadcast messages &400, &401 and &53D2F holding 0x99, 0, and the Linux path ended by a zero, of size `(20 + 8 + len + 1 + 3) & ~3`. | K04 5.7 |
| LO-R305 | X | If a Filer message cannot be sent, then the command shall fail with "*\<command\> needs the desktop". | K04 5.7 |
| LO-R306 | U | `*FX` shall pass up to three numbers to OS_Byte, and fail with "Too many parameters" for a fourth. | K04 8.12 |
| LO-R307 | U | `*Close`, `*Shut` and `*ShutDown` shall call OS_Find with 0, 0. | K04 8.12 |
| LO-R308 | U | `*X` shall obey its command one deeper, never raise its error, and keep the error's text in `X$Error` when that is not already set. | K04 8.12 |
| LO-R309 | U | `*Do` shall translate its text by GSTrans and then obey it one deeper. | K04 8.12 |
| LO-R310 | U | `*Error` shall fail with its text translated by GSTrans after any leading number, or "Error" when that is empty. | K04 5.8 |
| LO-R311 | E | When `*WimpTheme` is given no name, it shall print the theme in wimpd's mirror, or `Classic` when there is none. | K04 8.12 |
| LO-R312 | U | `*WimpTheme` shall keep the user's choice of controls for a name without `+`. | K04 8.12 |
| LO-R313 | U | The layer shall read the theme from the mirror by its sequence count, retrying at most 1000 times with 100 µs sleeps. | K04 13 |
| LO-R314 | X | If `Tcl$Dir` is unset, then `*Tcl` and `*Workflow` shall fail with "Tcl is not there: the Filer has not seen !Tcl (Tcl$Dir is not set)". | K04 8.12 |
| LO-R315 | U | `*Tcl` and `*Workflow` shall run `<Tcl$Dir>.bin.tclsh` one deeper, and fail when a script ends with a non-zero `Sys$ReturnCode`. | K04 8.12 |
| LO-R316 | U | `*Repeat` shall obey its command, one deeper, for each object of the directory it chooses, with the object's name and the tail after it. | K04 8.12 |
| LO-R317 | U | `*IconSprites` shall load `NAME22` in place of `NAME` when it exists, each with or without `,ff9`, and the vector icons `NAMEV,a6f`, and succeed when either loaded. | K04 5.4 |
| LO-R318 | U | `os_read_cmos()` shall answer 0 for every byte but 28, whose bit 1 shall be set when the Wimp uses solid drags. | K04 5.5 |

### 5.16 BoxTools

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R330 | U | `boxtools_command()` shall answer `rosbas`, `rosbasrun`, `mojo`, `runscrap`, `cc`, `c++`, `cxx`, `make`, `git`, `project` and `homemerge`, returning 0, or 1 with the error's text. | K04 5.9 |
| LO-R331 | U | The SDK shall be `$ROSLIN_SDK`, else the system variable `ROSLIN$SDK`, which is then put in the environment, else `/roslin/sdk`. | K04 11 |
| LO-R332 | U | `*CC` and `*C++` shall refuse `-target`, `--target`, every word that starts `--target=`, `-B` or `--sysroot`, and `-isysroot` in any form, with "\<command\>: \<option\> is refused: the target is the SDK's own". | K04-R31 |
| LO-R333 | X | If a word that is not an option names no file, then `*CC` and `*C++` shall fail with "\<command\>: \<word\> is not there". | K04 8.13 |
| LO-R334 | U | `*CC` and `*C++` shall convert a RISC OS name given to `-I`, `-L`, `-isystem`, `-iquote`, `-idirafter`, `-include` or `-MF`. | K04 8.13 |
| LO-R335 | U | The program's name shall come from `-o`, or from `c.Name` or `Name/c` (and for C++ `c++`, `cc`, `cpp` and `cxx`), and otherwise the command shall fail with an error that ends "give -o \<program\>". | K04 8.13 |
| LO-R336 | U | `-c` without `-o` shall make one object for each source, `o.Name` beside `c.Name` when an `o` directory exists, else `Name.o`. | K04 8.13 |
| LO-R337 | X | If the program would be written over one of the files named, then the command shall refuse. | K04 8.13 |
| LO-R338 | U | A source that includes `declaritive.h`, `decl.h`, a `riscos_` header, `swis.h` or `kernel.h`, or `--desktop` or `--riscos`, shall make a desktop program, reading at most about 4 MiB of each source. | K04 8.13 |
| LO-R339 | X | If a desktop program is to be linked and the SDK lacks `roslin/lib/libroslin.a`, then the command shall fail. | K04 8.13 |
| LO-R340 | U | The compiler shall get `--target=<aarch64\|x86_64>-unknown-linux-musl`, `--sysroot=` the SDK, the language standard, the SDK's include directories, `-Wall` and `-g -O1 -fno-color-diagnostics`, before the line's own options and files in their order. | K04 8.13 |
| LO-R341 | U | A source whose leaf has no extension and whose language its directory does not tell clang shall be given `-x c` or `-x c++`. | K04 8.13 |
| LO-R342 | U | The link shall add RISC_OSLib's objects for a RISC_OSLib program, ROSLIN's libraries for a desktop program, Tk's for a source that includes Tk's or Tcl's header, and `c++abi` and `unwind` for any other C++ program. | K04 8.13 |
| LO-R343 | U | The layer shall pass a compiler's output on as it comes and read from it the places `FILE:LINE[:COL]: error\|warning\|fatal error: TEXT` with an absolute `FILE`. | K04 8.13 |
| LO-R344 | E | When a compile fails and an editor has registered for throwback, the layer shall send it the places, and fail with "\<command\>: \<leaf\> did not compile". | K04 8.13 |
| LO-R345 | U | `*CC`, `*C++`, `*Make`, `*Git`, `*Project` and the SDK's programs run by name shall set `Sys$ReturnCode` to the child's status. | K04 8.13 |
| LO-R346 | U | Each child shall get the default action for SIGINT and SIGQUIT and its standard error joined to its standard output, and a child ended by a signal shall have status 128 plus the signal. | K04 8.13 |
| LO-R347 | U | `*CC`, `*C++`, `*Make`, `*Git` and the SDK's programs shall run with the SDK's `usr/bin` first on `PATH` and `ROSLIN_SDK` set. | K04 8.13 |
| LO-R348 | U | `*RosBas`, `*Mojo`, `*CC`, `*C++`, `*Make`, `*Git`, `*Project` and the SDK's programs shall report status 130 as "Escape". | K04 8.13 |
| LO-R349 | U | `*RosBasRun` without `-o` shall build `RosBasRun` in `Wimp$ScrapDir`, else `<source>_jit` beside the source, and remove it after the run. | K04 8.13 |
| LO-R350 | U | `*RunScrap` shall run its program and then remove the file, also when SIGTERM or SIGHUP ends the command. | K04 8.13 |
| LO-R351 | U | `*Mojo` shall compile a source not named `.mojo` from copies in `<program>.mojo-src`, with the Mojo files beside it, and remove the copies afterwards. | K04 8.13 |
| LO-R352 | U | `*Make` shall run the SDK's `make`, else `/roslin/bin/make`, converting the names given to `-f`, `--file`, `--makefile`, `-C` and `--directory`, and fail with "Make: the build failed" on a non-zero status. | K04 8.13 |
| LO-R353 | U | `*Git` shall run `$CODE_GIT`, else the SDK's `usr/bin/git`, else boxgit through `Git$Dir`, `Code$Dir` or the system's `!Git`, converting each leading `-C` directory. | K04 8.13 |
| LO-R354 | U | `boxtools_sdk_tool()` shall run `clang`, `clang++`, `ld`, `ar` or `ranlib` from the SDK with its words as they are, and return -1 for any other name or a tool the SDK lacks. | K04 5.9 |

### 5.17 The line editor

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R370 | U | `lineedit_terminal()` shall give `LINEEDIT_NONE` when `ROSLIN_LINEEDIT` is `0`, `ROSLIN_TASKWINDOW` is unset or either descriptor is not a terminal, else `LINEEDIT_DUMB` when `TERM` is `dumb`, else `LINEEDIT_FULL`. | K04 8.14 |
| LO-R371 | X | If the kind is NONE, a read is already active, the process is not the terminal's foreground group, or `tcgetattr()` or `tcsetattr()` fails, then `lineedit_read()` shall return `LINEEDIT_PLAIN` having read and written nothing. | K04-R33 |
| LO-R372 | U | `lineedit_read()` shall clear `ICANON`, `ECHO`, `ECHOE`, `ECHOK`, `ECHONL` and `IEXTEN`, set `OPOST` and `ONLCR`, `VMIN` 1 and `VTIME` 0, and keep signals on. | K04 8.14 |
| LO-R373 | U | `lineedit_read()` shall block SIGINT and SIGWINCH except while it waits in `pselect()`, and install its handlers without `SA_RESTART`. | K04 9 |
| LO-R374 | U | The editor's SIGINT and SIGWINCH handlers shall note Escape or the resize and call the program's own handler, if it has one. | K04 8.14 |
| LO-R375 | S | While SIGINT's action was the default, the editor's handler shall restore the terminal and end the program by the signal. | K04 8.14 |
| LO-R376 | S | While SIGINT was ignored, `lineedit_read()` shall leave it ignored. | K04 8.14 |
| LO-R377 | U | `lineedit_read()` shall restore the terminal's settings, and on a FULL terminal send `ESC[?7530l`, before it returns, and then put back the old handlers and signal mask. | K04-R34 |
| LO-R378 | E | When a signal whose action is the default ends the program during a read, the terminal's settings shall be restored first. | K04-R34 |
| LO-R379 | U | `lineedit_read()` shall register `lineedit_restore()` with `atexit()` once in the process. | K04 8.14 |
| LO-R380 | U | `lineedit_restore()` shall be safe to call from a signal handler and do nothing when no read is active. | K04 9 |
| LO-R381 | E | When a read starts on a FULL terminal, `lineedit_read()` shall send `ESC[?7530h` to ask for the editing keys. | K04 8.14 |
| LO-R382 | U | `lineedit_read()` shall put at most `size` - 1 bytes in the buffer, followed by a zero and no newline, and return the length, `LINEEDIT_EOF`, `LINEEDIT_ESCAPE` or `LINEEDIT_PLAIN`. | K04 5.10 |
| LO-R383 | U | The editor shall read the terminal one byte at a time, so that bytes typed after Return stay for the next reader. | K04 5.10 |
| LO-R384 | U | A FULL terminal's line shall be drawn with `ESC 7`, `ESC 8` and `ESC[J`, never counting columns. | K04 8.14 |
| LO-R385 | U | A DUMB terminal shall have no cursor movement keys, and the editor shall redraw it by `\b \b` back to the first difference and then the rest. | K04 8.14 |
| LO-R386 | U | The editor shall read the keys of K04 8.14's table, and the modifiers of `ESC[1;m x` as Shift for bit 0 and Ctrl for bit 2 of `m - 1`. | K04 8.14 |
| LO-R387 | U | The editor shall take each byte of an escape sequence within 200 ms, and read at most 32 bytes of one. | K04 13 |
| LO-R388 | U | The editor shall accept Tab only with `LINEEDIT_TAB`, drop characters outside the range (by default 32 to 255), treat a UTF-8 sequence as one character, and beep at a full buffer on a FULL terminal. | K04 8.14 |
| LO-R389 | U | A masked line shall show the mask once for each character. | K04 5.10 |
| LO-R390 | E | When the input ends, the editor shall return a line being typed as the last line, and `LINEEDIT_EOF` at an empty line. | K04 8.14 |
| LO-R391 | E | When Return ends a line that is not empty and `LINEEDIT_UNKEPT` is not set, the editor shall add it to the history. | K04 8.14 |
| LO-R392 | U | `lineedit_new()` shall keep up to `keep` lines, or 200 when it is 0, and `lineedit_history_add()` shall ignore an empty line and a line equal to the one before. | K04 5.10 |
| LO-R393 | U | The caller's wait shall be given the terminal's descriptor and at most 100 ms at a time. | K04 5.10 |

### 5.18 The readers as C calls, and archives

| id | pat. | requirement | trace |
|---|---|---|---|
| LO-R400 | U | `os_gstrans_flags()` shall pass only OS_GSInit's bits 29, 30 and 31 to `cl_gstrans()`, give the whole length and where reading stopped, and write a terminating zero only when it fits. | K04 5.6 |
| LO-R401 | U | `os_evaluate_expression()` shall give whether the result is a string, its number, and a string's bytes and length. | K04 5.6 |
| LO-R402 | U | `os_substitute_args()` shall end the result with the character that ended its arguments. | K04 5.6 |
| LO-R403 | X | If a template has more keywords than `n`, or the strings do not fit in `room`, then `os_read_args()` shall fail with "Too many keywords for OS_ReadArgs" or "Buffer overflow". | K04 5.6 |
| LO-R404 | U | `os_read_args()` shall pack each string, ended by a zero, into the strings buffer and give its offset and length. | K04 5.6 |
| LO-R405 | X | If no archive library is registered, then every archive call that can fail shall fail with "This program has no archive library", or on the Mac host "Archives are not read on the Mac: the archive library needs memory below 2 GB". | K04 5.13 |
| LO-R406 | U | `ro_archive_split()` shall split an absolute path at its first part that is a regular file of an archive type, typed name or not, and give the rest with `.` and `/` swapped. | K04 5.13 |
| LO-R407 | U | Name conversion shall not call the archive library. | K04 5.13 |

## 6. Interfaces

K04 gives each in full; this document does not repeat them.

| interface | where |
|---|---|
| file types and leaf names | K04 5.1 |
| names | K04 5.2 |
| access attributes | K04 5.3 |
| running and booting | K04 5.4 |
| the command line, its flags and its callers | K04 5.5 |
| the readers as C calls | K04 5.6 |
| Filer messages | K04 5.7 |
| the table of commands | K04 5.8 |
| BoxTools | K04 5.9 |
| the line editor | K04 5.10 |
| the readers as C++ calls, and writing a command | K04 5.11, 5.12 |
| archive dispatch | K04 5.13 |
| what the layer needs | K04 6 |
| data structures | K04 7 |
| configuration | K04 11 |
| the hand-over to runarm32, its side | [apps/runarm32/spec.md](../../apps/runarm32/spec.md) 5.9 |

## 7. Verification

The suites are rows of `tests/suites.tab` (HLD-R28, K04 14).

| suite | requirements |
|---|---|
| `cli-parse` (`tests/cliparsetest.cpp`) | LO-R185, LO-R186, LO-R200 to LO-R204, LO-R206 to LO-R212, LO-R220 to LO-R231, LO-R234 to LO-R239, LO-R178 |
| `lineedittest` (`tests/lineedittest.cpp`) | LO-R370 to LO-R374, LO-R377, LO-R381 to LO-R393 |
| `cli` (`tests/rosappstest_cli.inc`) | LO-R120, LO-R138, LO-R172, LO-R188, LO-R250, LO-R252, LO-R253, LO-R277 to LO-R281 |
| `cli-obey` (`tests/rosappstest_obey.inc`) | LO-R130, LO-R132 to LO-R135, LO-R147 to LO-R152, LO-R157, LO-R171, LO-R172, LO-R177, LO-R178, LO-R187 to LO-R192, LO-R240, LO-R257, LO-R258, LO-R289, LO-R290, LO-R306, LO-R307, LO-R309, LO-R310, LO-R316, LO-R400, LO-R403 |
| `cli-lang` (`tests/rosappstest_lang.inc`) | LO-R155, LO-R158, LO-R415, LO-R416, LO-R419 |
| `cli-tools` (`tests/rosappstest_tools.inc`) | LO-R332 (`-target` only), LO-R333 to LO-R338, LO-R343, LO-R344, LO-R352 to LO-R354 |
| `filertest` | LO-R01 to LO-R06, LO-R100 to LO-R104, LO-R110, LO-R111, LO-R112, LO-R113 |
| `swistest` | LO-R110 (Downloads from `$HOME`), LO-R113, LO-R146, LO-R147 |
| `arm32-obey` (apps/runarm32/spec.md) | LO-R173, LO-R174 |
| the filer and application suites, through the desktop | LO-R11, LO-R65 to LO-R78, LO-R105, LO-R106 |

Tests we want:

- the nesting limits through an alias, an Obey file that obeys itself, and
  a run action that runs the file again (LO-R121, LO-R418);
- `Obey$Dir` before each line, across a nested Obey file, and after the
  file ends (LO-R169, LO-R170);
- `ro_set_type()` onto a name that exists, and into a buffer too small
  (LO-R13, LO-R20);
- a path variable whose prefix names itself (LO-R26);
- a macro that names itself several times (LO-R205);
- every refused option of `*CC`, in both forms (LO-R332);
- `*Wipe R` of a tree whose directory is swapped for a link while it runs
  (LO-R278);
- an application booted by the filer and then run by a relative name
  (LO-R105);
- `ro_host_path()` and `ro_canonical_name()` round trips on discs, dot
  names and typed leaves (LO-R20 to LO-R44);
- the access attributes on files and directories, with and without the
  extended attribute (LO-R50 to LO-R59);
- `start()` outside a task, and `os_start_task()`'s `Run` error to
  standard error (LO-R88, LO-R92).

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| LO-R121 | `ro_run_as()` obeys a run action and `BASIC -quit` by `cli()` at depth 1, so the count starts again there with no Obey file to be counted. `*Set Alias$@RunType_123 Run %0` then `*Run x,123` recurses with no limit until the stack overflows: the task window's shell, or the filer that double-clicked it, dies with SIGSEGV. Medium. |
| LO-R13 | `ro_set_type()` calls `rename()` onto the new name without looking whether it exists, and `rename()` replaces a file there. With `Note` (Data) and `Note,fff` in one directory, `*SetType Note,fff Data`, or OS_File 18, or the filer's Set type, renames `Note,fff` to `Note` and the old `Note` is lost. Medium: data loss. |
| LO-R205 | `cl_gstrans()` limits only the nesting of macros, to 16, not their number. `*SetMacro M <M><M><M><M>` makes any later reading of `<M>` read about 4^16 (4 × 10^9) macro values, each a request to wimpd, and the task hangs; variables are shared, so every task that expands it hangs too. Medium. |
| LO-R26 | `host_path()` resolves a prefix that starts `Resources:$.` by calling itself, with no limit. After `*Set Resources$Path Resources:$.Fonts.`, any name `Resources:X` grows to `Resources:$.Fonts.Fonts...X` until the stack overflows. Low: it needs that variable set so. |
| LO-R20 | `ro_set_type()` copies the new path with `put()`, which is `snprintf()` and shortens it; `ro_typed_in()` does the same for the leaf. A caller whose buffer is one byte short gets a shortened name that may be another object's. Low: the callers in the tree pass 1024 bytes or more. |
| LO-R105 | The boot sets are keyed by the path as given. `ro_run_as()` gives `run_app()` `./!App` for a bare name, so an application the filer booted as `/home/u/Apps/!App` and then run as `*Run !App` from that directory has its `!Boot` obeyed a second time. Low. |
| LO-R278 | `remove_tree()` checks each object with `lstat()` and then opens and removes by path. A directory below the one given that another user swaps for a link between the `lstat()` and the `opendir()`, or before a deeper path is used, is followed, and `*Wipe ... R` removes the files at the link's target. Low to medium: it needs someone else writing in the tree, as in `/tmp`. |
| LO-R332 | `cmd_cc()` refuses `-isysroot` only as a word of its own, so `-isysroot/other` (clang's joined form) passes, as does `-Xclang` with a target or sysroot of cc1's. Low: it changes only the user's own build. |
| LO-R188 | `Redirect::take()` does not check `dup()`. In a process at its descriptor limit `dup(0)` gives -1, `dup2()` still puts the file on descriptor 0, and the destructor has nothing to put back: the process reads the file as its standard input from then on. Low. |
| LO-R194 | In `oscmd_spool()` a failed second `fork()` returns -1, which `fork() != 0` takes as the parent, so no copier runs; `*Spool` still puts the pipe on standard output with no reader, and the task's next write raises SIGPIPE and ends it. Low. |
| LO-R378 | `lineedit_read()` restores the terminal for SIGINT, SIGTERM, SIGHUP and SIGQUIT only. SIGALRM, SIGUSR1, SIGUSR2, SIGPIPE or a fault during a read (in Tcl's wait, say) ends the program with the terminal raw and without echo, and the next reader saves those settings as the ones to restore. Low. |
| LO-R273 | `match()` in `commands.cpp` tries every place for each `*` by recursion. A pattern of 15 `*`s and a letter no name holds, against a directory of 60-character names, takes some 10^13 steps, and `*Wipe`, `*Copy`, `*Count` or `*Access` hangs the task. Low. |

## 9. Known limitations

K04 15 lists them. Those that bear on these requirements:

- Variables are replaced across the whole line before most commands see
  it, which RISC OS does not do (LO-R130).
- A filing system's name before a command is left out: it does not choose
  a filing system (LO-R416).
- `Obey$Dir` is a Linux path (LO-R169).
- Escape does not stop a long `*Copy` or `*Wipe`.
- Under `*Spool` a program is told its output is not a terminal
  (LO-R192).
- The two forms of a name are told apart only by what exists (LO-R31 to
  LO-R35).
- Most process state is not thread-safe; only the directory cache has a
  lock (LO-R38).
- `*Wipe` stops at a disc's root after deleting the objects before it in
  name order (LO-R279).

## 10. Related documents

- [K04](../../../ROSLINSPEC/key/K04-libriscos-os.md): the OS layer's design.
- docs/COMMANDS.md: the commands, for users.
- docs/PRIVILEGE.md: Downloads and the trusted roots.
- [K03](../../../ROSLINSPEC/key/K03-libriscos-wimp.md): the Wimp client library and its variable calls.
- [K05](../../../ROSLINSPEC/key/K05-swi-layer.md): the register layer that calls this one.
- [K08](../../../ROSLINSPEC/key/K08-swi-system.md): the system SWIs and archive names.
- [K18](../../../ROSLINSPEC/key/K18-filer.md): the Filer, which boots and runs through this layer.
- [K20](../../../ROSLINSPEC/key/K20-build-test.md): the build and the suites.
- [M05](../../../ROSLINSPEC/minor/M05-taskwindow-throwback.md): the task window and throwback.
- [M14](../../../ROSLINSPEC/minor/M14-runarm32.md): runarm32's design.
- [apps/runarm32/spec.md](../../apps/runarm32/spec.md): runarm32, and its side of the hand-over.
- [wimpd/spec.md](../../wimpd/spec.md): the store of system variables.
- [services/spec.md](../../services/spec.md): the Services commands.
