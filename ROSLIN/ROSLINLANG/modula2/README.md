# Modula-2

Modula-2 is a structured, strongly typed programming language for systems and applications. A program is built from modules. Each library module has a definition module, which declares what it offers, and an implementation module, which contains the code. The compiler checks every use of a name against its definition, so a program that compiles uses each module only in the ways that module allows.

This manual describes Modula-2 as ROSLIN provides it. [ROSLIN](glossary.md#r) is a desktop inspired by RISC OS, made of ordinary Linux programs. The Modula-2 application, `!Modula2`, is one of its programming languages.

## Where this implementation comes from

The compiler and its run-time library are MacModula2, a Modula-2 compiler written in Rust that generates machine code through LLVM 22. It accepts the language of the fourth edition of Wirth's report (known as PIM 4) together with the ISO standard (ISO/IEC 10514-1), and it adds classes, exceptions and several other extensions.

On ROSLIN, running a program does not write an executable file first. The program `bin/modula2` reads a program module and the modules it imports, compiles them all to machine code in memory, and runs the result immediately. LLVM's [MCJIT](glossary.md#m) does the in-memory code generation. A program can also be [built as a separate Linux program](guide/10-applications-and-the-wimp-library.md#building-a-program).

The implementation is 64-bit. `INTEGER` and `CARDINAL` hold 64 bits, `REAL` is an IEEE double, `CHAR` is a 16-bit code unit, and the registers that a program passes to RISC OS system calls hold 64 bits each.

## What this manual contains

The manual has five parts.

### Using Modula-2

These chapters show how to write and run programs on ROSLIN.

- [The Modula-2 application](guide/01-the-application.md): the `!Modula2` application directory, its file types and what a double-click does.
- [The Modula2 command](guide/02-the-modula2-command.md): `*Modula2`, its options, its messages and its exit status.
- [Source files and the search path](guide/03-source-files.md): how files are named and how imported modules are found.
- [The Modula-2 IDE](guide/04-the-ide.md): the editor that `!Modula2` opens, with its menus and keys.
- [Running programs](guide/05-running-programs.md): task windows, input and output, arguments, stopping a program and faults.
- [Run targets and bundles](guide/06-run-targets-and-bundles.md): running a program in GraphTask or the game pane, and packaging it as one executable file.
- [Modula-2 in Code and Make](guide/07-code-and-make.md): building Modula-2 projects with the `!Code` editor and `*Make`.
- [A tutorial](guide/08-tutorial.md): a first program, a module of your own, exceptions and a desktop window.
- [The example programs](guide/09-examples.md): the programs in `!Modula2.Examples`.
- [!ModulaIDE](guide/11-modulaide.md): the graphical IDE, step by step: a first program, a class, a window that you draw, the samples and the debugger.
- [Applications and the Wimp library](guide/10-applications-and-the-wimp-library.md): programs built as Linux programs and applications for both processors, Declaritive's models and controls, and the object-oriented Wimp library.

### Language reference

These chapters describe the language itself.

- [Lexical elements](language/01-lexical-elements.md): characters, identifiers, reserved words, numbers, characters, strings and comments.
- [Conditional compilation and pragmas](language/02-conditional-compilation.md): `%IF` directives and `<* *>` pragmas.
- [Types](language/03-types.md): the basic types, enumerations, subranges, arrays, records, sets, pointers, procedure types and type compatibility.
- [Declarations and scope](language/04-declarations.md): constants, types, variables and the visibility of names.
- [Expressions](language/05-expressions.md): operands, operators and their precedence, and set and array constructors.
- [Statements](language/06-statements.md): every statement of the language.
- [Procedures](language/07-procedures.md): procedure declarations, parameters, function procedures, procedure types and external procedures.
- [Modules](language/08-modules.md): program, definition, implementation and local modules, imports and exports, and the order of initialisation.
- [Exceptions and termination](language/09-exceptions.md): `EXCEPT`, `FINALLY`, `RETRY`, raising exceptions and how a program ends.
- [Classes](language/10-classes.md): `CLASS`, inheritance, methods, `ISMEMBER` and `GUARD`.
- [Coroutines](language/11-coroutines.md): `NEWPROCESS`, `NEWCOROUTINE` and `TRANSFER`.
- [Low-level programming](language/12-low-level.md): the `SYSTEM` module, addresses, type transfers and inline assembly.

### Library reference

These chapters describe every standard identifier and every library module that `!Modula2` provides.

- [Standard identifiers](library/01-standard-identifiers.md): the types, constants, procedures and functions that every module can use without an import.
- [SYSTEM and COROUTINES](library/02-system-and-coroutines.md): the two modules that the compiler provides itself.
- [Text input and output](library/03-text-io.md): `STextIO`, `TextIO`, `IOConsts`, `SIOResult` and `IOResult`.
- [Number input and output](library/04-number-io.md): whole and real numbers on channels, and raw input and output.
- [Channels and files](library/05-channels-and-files.md): `ChanConsts`, `IOChan`, `IOLink`, `StdChans`, `SeqFile`, `StreamFile`, `RndFile`, `TermFile` and `ProgramArgs`.
- [Strings and conversions](library/06-strings-and-conversions.md): `Strings`, `CharClass` and the number conversion modules.
- [Mathematics](library/07-mathematics.md): `RealMath`, `LongMath`, `LowReal`, `LowLong`, `ComplexMath` and `LongComplexMath`.
- [Exceptions, storage and processes](library/08-exceptions-and-storage.md): `EXCEPTIONS`, `M2EXCEPTION`, `GeneralUserExceptions`, `TERMINATION`, `Storage`, `Collector`, `SysClock`, `Processes` and `Semaphores`.
- [The PIM modules](library/09-pim-modules.md): `InOut`, `StrIO`, `NumberIO`, `MathLib0` and the other classic modules.
- [Text utilities](library/10-text-utilities.md): `ExStrings`, `StrUtil`, `StrBuf`, `Conversions`, `FormatString`, `Utf8`, `Base64`, `Hex` and `TextRope`.
- [Data utilities](library/11-data-utilities.md): `Vector`, `StrMap`, `SortLib`, `Hashing`, `GenCRC`, `BigNum`, `Money`, `SpecialReals`, `MemUtils` and `Heap`.
- [Other modules](library/12-other-modules.md): `Terminal`, `Ptcl`, `Audio`, `Abc`, `WavFile`, `SmfFile` and `PathStr`.
- [Run-time modules](library/13-runtime-modules.md): the modules that the library uses internally.

### RISC OS and ROSLIN

These chapters show how a Modula-2 program reaches the system around it.

- [SWIs](riscos/01-swis.md): calling RISC OS system calls with the `SWI` module.
- [Files, names and system variables](riscos/02-files-and-system-variables.md): RISC OS path names and file types, files through the ISO modules, and system variables.
- [Declaritive windows](riscos/03-declaritive.md): desktop windows described in JSON, with the `Declaritive` module.
- [The game pane](riscos/04-gamepane.md): drawing on `!GamePane`'s canvas with the `GamePane` module.
- [VDU graphics](riscos/05-vdu-graphics.md): drawing with VDU codes and `OS_Plot`, in GraphTask.
- [System recipes](riscos/06-system-recipes.md): the time and date, keys, memory, the screen mode and other common tasks.

### Appendices

- [Messages](appendix/01-messages.md): the messages of the command, the compiler and the run-time system.
- [Limits and sizes](appendix/02-limits.md): the sizes of the types and the limits of the implementation.
- [Differences from the standards](appendix/03-differences.md): where this implementation departs from PIM, ISO and the upstream compiler.
- [Reserved words and symbols](appendix/04-reserved-words.md): the reserved words, the words with a meaning in context, and the operator and delimiter tokens.
- [Character set](appendix/05-character-set.md): `CHAR`, `ACHAR` and `UCHAR`, the source text and the conversions at the system boundary.

The [glossary](glossary.md) explains the terms that the manual uses.

## How the manual is arranged

The guide chapters are task-based and can be read in order. The language and library chapters are references. In those chapters each reserved word, statement, standard procedure, library procedure and SWI has its own heading, so the Index lists them all. An entry gives the syntax, what the item does, its parameters, its result, an example, its errors and related entries.

Library procedures are named in the manual as `Module.Procedure`, for example `STextIO.WriteString`. In a program you can write them that way after `IMPORT STextIO`, or import the name with `FROM STextIO IMPORT WriteString` and write it alone.

## A first program

This program prints a greeting and the first ten squares.

```modula2
MODULE Hello;
FROM STextIO IMPORT WriteString, WriteLn;
FROM SWholeIO IMPORT WriteInt;
VAR i: INTEGER;
BEGIN
  WriteString("Hello from Modula-2 on ROSLIN"); WriteLn;
  FOR i := 1 TO 10 DO WriteInt(i * i, 5) END;
  WriteLn
END Hello.
```

To run it:

1. Double-click `!Modula2` to open the IDE.
2. Press Ctrl-N for a new program, and type the one above.
3. Press F5. The IDE saves the program, compiles it and runs it, and the output appears in the pane below the program.

You can also save the program as a file of type `Modula2` (&A7B) called `Hello` and double-click it, or type `*Modula2 Hello` at the command line. [The Modula-2 application](guide/01-the-application.md) describes these methods.
