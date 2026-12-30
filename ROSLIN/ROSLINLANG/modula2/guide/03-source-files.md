# Source files and the search path

A Modula-2 program is made of several files: the program module, and a definition module and an implementation module for each module of your own that it imports. This chapter describes how the compiler names and finds those files.

## Names on ROSLIN

ROSLIN keeps files in the Linux file system, and RISC OS programs see them through RISC OS names. The two forms differ in three ways:

- RISC OS separates the parts of a path with `.`, where Linux uses `/`.
- A `/` in a RISC OS leaf name stands for a `.` in the Linux name. The RISC OS name `Queues/def` is the Linux file `Queues.def`.
- A file's type is the suffix `,xxx` of the Linux name. The RISC OS name omits it, so the Linux file `Hello,a7b` is the RISC OS file `Hello`, of type &A7B.

The compiler accepts either form for the program file. It converts a Linux path to its RISC OS name before it starts, so its messages name files in the RISC OS form.

## The program file

The program file contains a program module, which starts with `MODULE Name;`. Give the file the same name as the module. The compiler does not insist on this for a program module, but the IDE and bundles name their files after the module, and the convention keeps a program and its modules together.

The command finds the file in these ways, in order:

1. As a Linux path, if a file of that name exists.
2. As a RISC OS name, through the same rules that RISC OS's FileSwitch uses. A name without a type finds a file with any `,xxx` suffix.

## The module files

A module that the program imports, other than a library module, needs a definition module and usually an implementation module. The compiler looks for each in the directory of the program file. It accepts three layouts. For a module called `Queues` they are:

| Layout | Definition module | Implementation module |
|---|---|---|
| Extensions, as other compilers use them | `Queues/def` (Linux `Queues.def`) | `Queues/mod` (Linux `Queues.mod`) |
| RISC OS subdirectories | `def.Queues` | `mod.Queues` |
| A typed implementation file | | `Queues` (for example `Queues,a7b`) |

The compiler tries the layouts in that order for each file. The subdirectory layout is the usual one on RISC OS. The examples use it, so `Examples.Modules` imports `Queues`, whose files are `Examples.def.Queues` and `Examples.mod.Queues`.

The module's name inside each file must be the name it is imported by. A definition module that starts `DEFINITION MODULE Queue;` but is found as `Queues` produces the error `module name mismatch: file declares "Queue" but was imported as "Queues"`.

## The search path

The compiler builds a search path for each run:

1. The directory of the program file.
2. The library's `boxdef` directory, which contains the RISC OS modules.
3. Every other directory in the library whose name ends in `def`, in alphabetical order: `isodef`, `pimdef`, `rtdef`, `shareddef`, `ulibdef` and `utildef`.

For each import the compiler looks for the definition module along the path, and stops at the first one it finds. A module of your own with the name of a library module therefore hides the library module, for the programs in its directory.

For a library module, the implementation is found in the directory that has the same name with `mod` in place of `def`. For example, `isodef.Strings/def` is implemented by `isomod.Strings/mod`. A definition module with no implementation module is allowed. Some library modules are implemented inside the run-time system, and their procedures are bound to it when the program is compiled.

`SYSTEM` and `COROUTINES` are not files. The compiler provides them itself. [SYSTEM and COROUTINES](../library/02-system-and-coroutines.md) describes them.

## A module not found

If the compiler cannot find a module, it stops with an error that names the module:

```
Prog:2:8: error: module Queuse not found: it is looked for beside the
program as Queuse/def and Queuse/mod (or def.Queuse and mod.Queuse),
then in the library
```

The compiler prints it on one line.

Check the spelling and the case of the name. Modula-2 is case-sensitive, so `queues` and `Queues` are different modules.

## Text in source files

The compiler reads a source file as UTF-8 text. Plain ASCII is UTF-8, so a program written with only ASCII characters needs no care. A byte that is not valid UTF-8, such as a Latin-1 accented letter from an older RISC OS editor, becomes the replacement character U+FFFD in strings and comments. [Character set](../appendix/05-character-set.md) describes characters in more detail.

Line endings may be linefeeds or carriage-return linefeed pairs. A carriage return is treated as white space.

## Files that the compiler writes

To run a program, the compiler writes no files. The machine code exists only in memory while the program runs. `*Modula2 -build` and `-app` write a [program or an application](10-applications-and-the-wimp-library.md#building-a-program). The IDE writes a scratch copy of an untitled program in a temporary directory, and Build for writes a bundle. [Run targets and bundles](06-run-targets-and-bundles.md) describes bundles.

## See also

- [Modules](../language/08-modules.md)
- [The Modula2 command](02-the-modula2-command.md)
- [Files, names and system variables](../riscos/02-files-and-system-variables.md)
