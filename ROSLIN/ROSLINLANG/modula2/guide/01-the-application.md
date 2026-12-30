# The Modula-2 application

Modula-2 on ROSLIN is the application `!Modula2`. Like every RISC OS application it is a directory whose name starts with `!`, and the Filer shows it as one icon. This chapter describes what the application contains, the file types it introduces, and what happens when you double-click it or a Modula-2 file.

## What the application holds

`!Modula2` contains these items.

| Item | What it is |
|---|---|
| `!Boot` | An Obey file that the Filer runs when it first sees the application. It sets the system variables, the file types and the run actions. |
| `!Run` | An Obey file that runs when you double-click the application. It opens the IDE. |
| `!Sprites` | The icons of the application and of its file types. |
| `!Help` | A short text about the application. |
| `bin/modula2` | The compiler and run-time system, a static 64-bit Linux program. |
| `bin/ide` | The IDE, the editor that `!Run` opens. |
| `lib` | The standard library: definition modules and implementation modules in subdirectories. |
| `Examples` | [Example programs](09-examples.md), with the modules that some of them import in `Examples.def` and `Examples.mod`. |
| `Docs` | `Docs.Wimp`, the manual of the [Wimp library](10-applications-and-the-wimp-library.md). |

The [library](../glossary.md#l) directory has these subdirectories. Each `...def` directory contains definition modules and the matching `...mod` directory contains their implementations.

| Directories | Contents |
|---|---|
| `boxdef`, `boxmod` | The RISC OS modules: `SWI`, `Declaritive`, `DeclText`, `DeclDraw`, `DeclTree`, `DeclJson`, `Wimp`, `GamePane`, `GamePad`, `Collector` and `System_Memory`. |
| `isodef`, `isomod` | The ISO standard library: text and number input and output, channels and files, strings, conversions, mathematics, exceptions and storage. |
| `pimdef`, `pimmod` | The classic PIM modules, such as `InOut` and `MathLib0`. |
| `shareddef`, `sharedmod` | Utility modules shared with other builds of the compiler, such as `StrBuf`, `Vector` and `StrMap`. |
| `rtdef` | Definition modules for run-time services that the compiler provides. |
| `ulibdef`, `ulibmod` | `XReal`, the formatting engine behind the real number conversions. |
| `utildef`, `utilmod` | `TextRope`. |

The [library reference](../README.md#library-reference) describes every module.

## What `!Boot` sets

When the Filer first sees `!Modula2`, it runs `!Boot`. `!Boot` does these things:

- It sets the [system variable](../glossary.md#s) `Modula2$Dir` to the application's directory. You can then name a file inside it as `<Modula2$Dir>.Examples.Hello`.
- It sets the alias `Alias$Modula2`, so the command `*Modula2` runs `<Modula2$Dir>.bin.modula2` with the arguments you give it.
- It names file type &A7B `Modula2` and file type &A7C `M2Def`.
- It sets the run action for type &A7B: `TaskWindow "<Modula2$Dir>.bin.modula2 %0" -name Modula2`.
- It sets the edit action for type &A7B: `Run <Modula2$Dir>.bin.ide -lang modula2 %*0`.
- It loads the application's sprites with `IconSprites`.

## File types

A [file type](../glossary.md#f) is a 12-bit number that RISC OS keeps with each file. On ROSLIN a file's type is written at the end of its Linux name as `,xxx`, for example `Hello,a7b`. RISC OS programs see the file as `Hello`, of type &A7B.

| Type | Name | Contains |
|---|---|---|
| &A7B | `Modula2` | A program module or an implementation module |
| &A7C | `M2Def` | A definition module |
| &FFF | `Text` | Plain text. The compiler reads a text file as well, and the IDE loads one. |
| &FE6 | `UnixEx` | A Linux executable, such as a [bundle](../glossary.md#b) that the IDE's Build for command writes |

The compiler also accepts the names that other Modula-2 systems use, such as `Hello.mod` and `Queues.def` on Linux. [Source files and the search path](03-source-files.md) gives the rules.

## What a double-click does

| You double-click | What happens |
|---|---|
| `!Modula2` | `!Run` runs `bin/ide -lang modula2` and the IDE opens with the program that was open last, or with a short program the first time. |
| A file of type &A7B | The run action opens a [task window](../glossary.md#t) called `Modula2` and runs `*Modula2` on the file in it. The program's output appears in the task window, which also supplies its input. |
| A file of type &A7C | Nothing runs. A definition module is not a program. Drop it on the IDE or open it with an editor. |
| A bundle (&FE6) made for the command target | It runs as a Linux program. |

To edit a file of type &A7B, use the Filer's edit action (in the file's menu) or drop the file on the IDE window. The edit action runs `bin/ide -lang modula2` with the file.

To open the IDE with a file from the command line, pass the file to `!Run`:

```
*Run <Modula2$Dir>.!Run MyProg
```

## The command

The `*Modula2` command compiles and runs a program from the command line or from a task window:

```
*Modula2 <Modula2$Dir>.Examples.Hello
```

[The Modula2 command](02-the-modula2-command.md) describes its options, its messages and its exit status.

## What is not in this application

- There is no linker of its own. [Building a program](10-applications-and-the-wimp-library.md#building-a-program) as a separate Linux program needs the SDK (`System:sdk`). A [bundle](06-run-targets-and-bundles.md#bundles) carries the compiler with the source instead.
- BOX's own Modula-2 shell, `*Modula2 -edit`, is not part of ROSLIN. The IDE replaces it.
- The macOS and Windows parts of MacModula2 are not available: Cocoa and Objective-C message sends, COM interfaces and the Win32 bindings. [Differences from the standards](../appendix/03-differences.md) lists what this build omits.

## See also

- [The Modula2 command](02-the-modula2-command.md)
- [The Modula-2 IDE](04-the-ide.md)
- [Running programs](05-running-programs.md)
