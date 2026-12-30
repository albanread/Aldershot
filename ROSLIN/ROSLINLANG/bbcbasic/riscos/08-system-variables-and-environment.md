# System variables and the environment

RISC OS keeps named settings called system variables, such as `Sys$Time` or `MyApp$Dir`. Commands, path names and programs read them. This chapter describes system variables as a BASIC program sees them in the engine, the variables that matter to BASIC on ROSLIN, and the Linux environment variables that change how the engine runs.

## System variables in the engine

The BASIC engine has its own set of system variables, as each RISC OS machine has. When it starts, it copies in the few it needs from ROSLIN, such as the choices directory. What happens to a variable that a BASIC program sets depends on how the program runs:

- In a `!BASIC` window, the variable exists only in the engine. Other desktop tasks do not see it, and it is lost when the engine ends.
- In alone mode, with `*BASIC -quit`, the engine first copies in the desktop's variables, with the file names in them converted. When the program ends, the variables that it set, changed or removed are set, changed or removed in the desktop too.

The variables that belong to one side only are not copied. Their names start with `Alias$`, `File$`, `Sys$`, `Key$`, `CLI$`, `Run$`, `Font$`, `Choices$`, `FileSwitch$` or `Obey$Failed`.

A variable has a name and a value. Names are not case sensitive and are usually written with a `$` between the owner and the item: `MyApp$Dir`, `Sys$Year`. The kinds are:

| Kind | Set with | Value |
|---|---|---|
| String | `*Set name value` | The text, with `<name>` references left unexpanded |
| Number | `*SetEval name expression` | An integer |
| Macro | `*SetMacro name value` | Text whose `<name>` references are expanded each time it is read |
| Expanded string | `*SetEval name "text"` | Text expanded once, when it is set |

`*Show pattern` lists variables, with `*` as a wildcard, and `*Unset name` removes one.

### Reading and setting variables in a program

```basic
*Set MyApp$Level 3
OSCLI "Set MyApp$Player " + name$
```

To read a variable into BASIC, call `OS_ReadVarVal`:

```basic
DEF FNvar(name$)
LOCAL len%, f%
DIM b% LOCAL 255
SYS "XOS_ReadVarVal", name$, b%, 256, 0, 3 TO , , len% ; f%
IF f% AND 1 THEN = ""
b%?len% = 13
= $b%
```

The `3` in R4 asks for the value converted to a string, whatever the variable's kind. The function returns an empty string for a variable that does not exist.

### Path variables

A variable whose name ends in `$Path` contains a list of directories, each ending in `.`, separated by commas. A file name that starts with the variable's name and a colon is searched for in each directory in turn. For example, with `MyApp$Path` set to `<MyApp$Dir>.`, the name `MyApp:Data` means `<MyApp$Dir>.Data`. `Choices:` works in the same way.

A name in `<` `>` inside a file name or command is replaced by the variable's value, as in `<MyApp$Dir>.Data`.

## Variables that matter to BASIC

| Variable | Set by | Meaning |
|---|---|---|
| `BASIC$Dir` | `!BASIC`'s `!Boot` and `!Run` | The `!BASIC` application directory |
| `Alias$BASIC`, `Alias$BASIC64` | `!BASIC`'s `!Boot` | The commands that `*BASIC -quit FILE` and `*BASIC64 -quit FILE` run |
| `Alias$@RunType_FFB`, `Alias$@RunType_FD1` | `!BASIC`'s `!Boot` | What a double-click on a BASIC program runs |
| `BT$Dir` | The engine | The directory that contains the copy of a program run in a `!BASIC` window |
| `<App>$Dir`, `<App>$Path` | The engine | The application directory of a program run from one |
| `<Prog>$Dir` | The engine | The directory that the program `Prog` is in, so that it can find the files beside it, as in `LIBRARY "<Prog$Dir>.MyLib"`. A program called `!RunImage`, or with a name that is not letters, digits and `_`, has none |
| `Choices$Write`, `Choices$Path` | The engine, from the desktop | The user's choices directory |
| `Obey$Dir` | `*Obey` | The directory of the Obey file being obeyed |
| `Sys$ReturnCode` | `QUIT n` and other programs | The return code of the last program |
| `Sys$RCLimit` | The system | The largest return code allowed: 256 |
| `Sys$Time`, `Sys$Date`, `Sys$Year` | The system | The time and date, as text |
| `Sys$DateFormat` | The system | The format of the date that `*Time` prints |

The first three rows are variables of the desktop. The others are in the engine, where a BASIC program reads them.

## Memory

A RISC OS task has a slot of memory, its application space, which starts at &8000. BASIC keeps its program, variables and stack in it, as [memory and indirection](../language/10-memory-and-indirection.md) describes. The slot's size depends on how the program runs:

| How the program runs | Memory |
|---|---|
| A program file opened in a `!BASIC` window | 16 MB |
| A program inside an application directory, opened in `!BASIC` | 16 MB |
| BASIC at the `>` prompt | 16 MB, which `!BASIC` sets with `*WimpSlot 16M` when it starts |
| Alone, with `*BASIC -quit` or from an application's `!Run` | 640 KB, or `$BASENGINE_SLOT` |

`*WimpSlot -next size` sets the size for the next program started, and `Wimp_SlotSize` or `END=` changes the size of the running one.

## Environment variables

These Linux environment variables, set before `!BASIC` or the engine starts, change how the engine runs:

| Variable | Effect |
|---|---|
| `ROSGD_HOSTED_DISPLAY` | The size of the first screen, such as `800x600`. The default is `640x480`. |
| `ROSLIN_TASKWINDOW` | In alone mode, makes the engine read its standard input as the keyboard. It is set for programs run in a task window. |
| `BASENGINE_SLOT` | In alone mode, the memory for the program, in the form `*WimpSlot` accepts, in place of `640K` |
| `ROSLIN_SWI_TRACE` | Prints each SWI that is sent to the desktop, and each redraw, on standard error |
| `ROSLIN_SWILOG` | The directory for the log of missing SWIs. `off` or `0` turns the log off. |
| `ROSLIN_MOUSE_TRACE` | The name of a file in which to log each mouse press, release and reading |

## See also

- [Star commands](01-star-commands.md#system-commands), for `*Set`, `*Show` and the other commands.
- [Files and RISC OS names](03-files-and-names.md), for how names and paths are formed.
- [Running programs](../guide/03-running-programs.md), for the ways a program is started.
