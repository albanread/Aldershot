# Libraries

A library is a BASIC program file that contains procedures and functions for other programs to use. BBC BASIC loads libraries in three ways: `LIBRARY` loads one for the running program, `INSTALL` loads one that remains available to every program until BASIC ends, and `OVERLAY` loads routines from a list of files one file at a time, as they are needed. This chapter describes the three and the rules a library must follow.

## How BASIC finds a routine

When a program calls `PROCname` or `FNname`, BASIC looks for the `DEF` in this order:

1. the program itself;
2. the libraries loaded with `LIBRARY`;
3. the libraries loaded with `INSTALL`;
4. the files named by the last `OVERLAY` statement.

The first definition found is used, and BASIC remembers where it is. A program can therefore replace a library routine by defining one of the same name itself.

```mermaid
flowchart TD
    Call["PROCname called"]
    Prog["Search the program"]
    Lib["Search LIBRARY files"]
    Inst["Search INSTALLed files"]
    Over["Search OVERLAY files"]
    Found["Run the routine"]
    Err["Error 29: No such function/procedure"]
    Call --> Prog
    Prog -- "not found" --> Lib
    Lib -- "not found" --> Inst
    Inst -- "not found" --> Over
    Over -- "not found" --> Err
    Prog -- "found" --> Found
    Lib -- "found" --> Found
    Inst -- "found" --> Found
    Over -- "found" --> Found
```

## Writing a library

A library is a tokenised BASIC program, of type &FFB, that consists of `DEF PROC` and `DEF FN` definitions. `LIBRARY`, `INSTALL` and `OVERLAY` load the file unchanged and do not convert text, so a library kept as text raises error 52, `Bad program used as function/procedure library`. Write the library as text if you wish, then `LOAD` it and `SAVE` it to make the tokenised file. Follow these rules:

- Start it with a line `REM > name`, where name describes the library. When an error happens inside the library, BASIC adds ` in "name"` to the error's message, so that you can tell where it came from.
- Do not use line numbers in it. `GOTO`, `GOSUB` and `RESTORE` to a line number would find the line in the main program, not in the library. Use procedures, `REPEAT`, `WHILE` and `CASE` instead.
- Do not rely on `DATA` in it unless the library sets the `DATA` pointer itself with `RESTORE +` or `LOCAL DATA`.
- Make every working variable of a routine `LOCAL`, and give global variables of the library names that a program is unlikely to use.
- Any statements outside the definitions never run.

`ERL` for an error in a library is the line number within the library.

```basic
REM > MathLib
DEF FNmax(a, b)
IF a > b THEN = a
= b

DEF FNclamp(x, lo, hi)
IF x < lo THEN = lo
IF x > hi THEN = hi
= x
```

BASIC loads a library unchanged, byte for byte. To make a library smaller, apply `CRUNCH` to it before you save it.

## The statements

### LIBRARY

```basic
LIBRARY filename
```

`LIBRARY` loads the named file as a library for the running program. The file is loaded into the program's variable space, above the variables made so far. Its routines can then be called.

| Parameter | Meaning |
|---|---|
| `filename` | A string expression naming the file |

A library loaded with `LIBRARY` lasts until the variables are cleared, so `RUN`, `CLEAR`, `NEW`, `LOAD` and `CHAIN` remove it. Each `LIBRARY` statement that runs loads its file again and uses more memory, so run it once, at the start of the program.

```basic
10 LIBRARY "<MyApp$Dir>.MathLib"
20 PRINT FNclamp(12, 0, 10)
```

Errors:

| Error | Cause |
|---|---|
| 52, `Bad program used as function/procedure library` | The file is not a tokenised BASIC program, for example a program kept as text |
| 52, `No room for library` | Not enough memory |
| The filing system's error | The file cannot be found or read |

See also: [INSTALL](#install), [OVERLAY](#overlay), [LVAR](../library/01-program-commands.md#lvar).

### INSTALL

```basic
INSTALL filename
```

`INSTALL` loads a library that remains loaded until BASIC ends. BASIC lowers `HIMEM` and keeps the library above it, so the library survives `NEW`, `RUN`, `CLEAR`, `LOAD` and `CHAIN`. Every program run afterwards in the same BASIC session can call its routines.

`INSTALL` is a command. Type it at the prompt. In a program it raises error 16, `Syntax error`.

```basic
>INSTALL "HostFS::home.$.Documents.lib.MathLib"
>PRINT FNmax(3, 9)
         9
```

Errors:

| Error | Cause |
|---|---|
| 52, `Can't install library` | `HIMEM` has been changed, so BASIC cannot place the library above it |
| 52, `Bad program used as function/procedure library` | The file is not a BASIC program |
| 52, `No room for library` | Not enough memory |

See also: [LIBRARY](#library).

### OVERLAY

```basic
OVERLAY array$()
```

`OVERLAY` names a list of library files, held in a string array, from which BASIC loads routines when they are needed. BASIC reserves space for the largest file in the list. When a program calls a routine that is not in the program or another library, BASIC searches the files of the list and loads the one that contains the routine into that space, replacing the file loaded previously.

Overlays let a large program keep only some of its routines in memory at a time. Because a file is replaced while it is not in use, a routine in an overlay must not call a routine in another file of the same overlay list.

```basic
DIM parts$(2)
parts$() = "<MyApp$Dir>.Load", "<MyApp$Dir>.Edit", "<MyApp$Dir>.Print"
OVERLAY parts$()
PROCload_document
```

Errors: 52, `No room for library`, when there is no room for the largest file; the filing system's error when a file cannot be read.

See also: [LIBRARY](#library).

## Listing libraries

`LVAR` lists the libraries loaded with `LIBRARY` and `INSTALL`, and the current overlay, by the text of each library's first line. [Program commands](../library/01-program-commands.md#lvar) describes it.

## Libraries and compiled programs

ROSBAS compiles a library named by `LIBRARY` with a string constant into the program itself. It rejects `OVERLAY` and a library that uses line numbers. [Compiling with ROSBAS](../guide/05-compiling-with-rosbas.md) describes the rules.

## See also

- [Procedures and functions](07-procedures-and-functions.md), for writing the routines a library contains.
- [Memory and indirection](10-memory-and-indirection.md), for where libraries are kept.
