# FasterBASIC

FasterBASIC is a structured, compiled BASIC. It has the familiar statements of BASIC, such as `PRINT`, `FOR` and `IF`, together with procedures and functions, user-defined types, classes with inheritance, lists, hashmaps, whole-array arithmetic and workers that run on their own threads. A program is compiled to machine code each time it is run, so it runs at the speed of compiled code.

This manual describes FasterBASIC as ROSLIN provides it. ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. On ROSLIN, FasterBASIC is the application `!FasterBASIC`, which comes with an IDE, runs programs in task windows, draws graphics there, in `!GraphTask` or on the game pane, and reaches RISC OS through SWIs.

## Where this implementation comes from

FasterBASIC's compiler and runtime are written in Zig and use LLVM to generate machine code. ROSLIN's build is that compiler with a runtime made for RISC OS. Inside `!FasterBASIC`, the program `bin/fasterbasic` reads a source file, compiles it with LLVM 22 into machine code for the processor (AArch64 or x86-64), and runs it immediately in the same process. It adds the statements `SYS`, `POKE` and `POKEW` and the functions `BLOCK`, `PEEK`, `PEEKW` and `PEEK$` for RISC OS, and sends the graphics statements to ROSLIN's run targets.

Some facilities of FasterBASIC's macOS editions, such as its windows, many of its sprite statements, sound and file statements, are recognised by this build but cannot be run. Each chapter notes this where it applies, and [what this build provides](appendix/03-roslin-build.md) lists them all.

## A first program

```fasterbasic
' Squares and a greeting
total = 0
FOR i = 1 TO 10
    total = total + i * i
NEXT i
PRINT "The squares of 1 to 10 add up to "; total
INPUT "What is your name? "; who$
PRINT "Hello, "; who$
```

Double-click `!FasterBASIC`, type the program, and press F5. [A first session](guide/04-tutorial.md) goes further.

## How this manual is arranged

The manual has five parts. The [glossary](glossary.md) explains the terms it uses.

### Using FasterBASIC

How to start and use FasterBASIC on ROSLIN.

- [The !FasterBASIC application](guide/01-the-application.md): what the application contains, the `*FasterBASIC` command, the file type and the example programs.
- [The IDE](guide/02-the-ide.md): editing, running and building programs.
- [Running programs](guide/03-running-programs.md): task windows, the run targets, GraphTask, the game pane and bundles.
- [A first session](guide/04-tutorial.md): writing and running programs, step by step.

### Language reference

The language itself.

- [Lexical structure](language/01-lexical-structure.md): lines, comments, names, numbers and strings.
- [Types and variables](language/02-types-and-variables.md): the types, declarations, scope and `SHARED`.
- [Expressions and operators](language/03-expressions.md): the operators and their precedence.
- [Control flow](language/04-control-flow.md): `IF`, `SELECT CASE`, the loops and the jumps.
- [Procedures and functions](language/05-procedures.md): `SUB`, `FUNCTION`, parameters and `DEF FN`.
- [Arrays and matrices](language/06-arrays.md): `DIM`, `REDIM`, whole-array expressions and `MAT`.
- [Strings](language/07-strings.md): how strings are held, joined, compared and sliced.
- [User-defined types](language/08-user-defined-types.md): `TYPE`, `CREATE` and `WITH`.
- [Classes and objects](language/09-classes.md): `CLASS`, `NEW`, methods and inheritance.
- [Lists and hashmaps](language/10-lists-and-hashmaps.md): the collections and `MATCH TYPE`.
- [Errors and error handling](language/11-errors.md): compile-time and run-time errors, `THROW` and `ASSERT`.
- [Workers](language/12-workers.md): `WORKER`, `SPAWN`, `AWAIT` and messages.
- [DATA, READ and RESTORE](language/13-data.md): tables of values in a program.

### Library reference

The built-in statements and functions.

- [Console input and output](library/01-console-io.md): `PRINT`, `INPUT`, the cursor and pauses.
- [Numeric functions](library/02-numeric-functions.md): rounding, roots, trigonometry, `RND` and `TIMER`.
- [String functions](library/03-string-functions.md): searching, cutting and building strings.
- [Conversion and bit functions](library/04-conversion-and-bits.md): `STR$`, `VAL`, `CHR$` and the bit functions.
- [Array and matrix functions](library/05-array-functions.md): reductions, sorting and matrix products.
- [Complex numbers](library/06-complex-numbers.md): the `COMPLEX` type and its functions.
- [List and hashmap routines](library/07-collection-methods.md): every method of the collections.

### RISC OS and ROSLIN

How a program reaches RISC OS and the ROSLIN desktop.

- [SWIs and memory](riscos/01-sys.md): `SYS`, `BLOCK`, `PEEK` and `POKE`.
- [Files, commands and system variables](riscos/02-files-and-commands.md): file names, files through SWIs, `SHELL` and system variables.
- [Graphics statements](riscos/03-graphics.md): drawing in GraphTask and on the game pane.
- [Desktop windows with Declaritive](riscos/04-desktop.md): windows declared in JSON.
- [The ROSLIN environment](riscos/05-environment.md): the process, variables, exit status and faults.

### Appendices

- [Messages and error numbers](appendix/01-messages.md)
- [Limits](appendix/02-limits.md)
- [What this build provides](appendix/03-roslin-build.md)
- [Differences from other BASICs](appendix/04-differences.md)
- [Keyword table](appendix/05-keywords.md)
- [Characters and text encoding](appendix/06-character-set.md)

## Conventions

- Syntax lines show keywords in capitals. Square brackets mark optional parts, `|` separates choices, and `...` means that the part before it may be repeated.
- Code examples are complete programs or fragments that you can type into the IDE.
- A comment such as `' prints 15` after a statement shows its output.
