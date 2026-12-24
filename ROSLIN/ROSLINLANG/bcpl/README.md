# BCPL

BCPL is a small systems programming language from the late 1960s. It has one data type, the machine word, and a handful of operators that treat a word as a number, an address, a character or a truth value. Its descendants include B and C. This manual describes the BCPL that ROSLIN provides, a modern dialect with floating point, strings, lists and vectors, which is compiled to machine code in memory and run immediately.

## The goal

The goal of ROSLIN's BCPL is to capture the original flavour of BCPL and to provide an optimising compiler. It extends BCPL with some subtle type inference that tracks what is held in each variable, because machines now have floating point and SIMD types that are real machine types and must be recognised. It also extends BCPL with lists and objects, to make programming in it easier, especially with respect to memory.

Today's compiler has all of these. The type inference is described in [values and types](language/02-values-and-types.md#how-the-compiler-infers-kinds), and the compiler optimises at `-O2` unless told otherwise. Lists are in [lists](language/09-lists.md). Objects are in [classes and objects](language/14-classes-and-objects.md). Memory is managed by hand and by scope, without a collector. See [where memory comes from](language/07-vectors-and-memory.md#where-memory-comes-from).

## Where this BCPL comes from

ROSLIN's BCPL is MacBCPL, a compiler and run-time system written in Rust that uses LLVM 22 to generate code. MacBCPL descends from NewBCPL, which recreates the modern BCPL dialect of an earlier compiler called NBCPL. ROSLIN builds the compiler as an ordinary 64-bit Linux program, `bin/bcpl`, and provides a desktop application for it, `!BCPL`.

Each time you run a program, the compiler reads the source, checks it, translates it to LLVM's intermediate form, links in the library modules the program uses, and has LLVM's MCJIT engine turn it into machine code in memory. The program then starts at its `START` routine. Nothing is written to disc. A program cannot be saved as a separate executable by the compiler, but the IDE can wrap the compiler and a program together into a [bundle](guide/04-running-programs.md#bundles).

On ROSLIN a BCPL program reaches RISC OS through SWIs, the numbered system calls of RISC OS. ROSLIN handles them in its own library, libriscos. A program can therefore write text, read keys, open files by their RISC OS names, read system variables, open desktop windows through [Declaritive](riscos/04-declaritive.md) and draw in the [game pane](riscos/05-gamepane.md).

## How this manual is arranged

The manual has five parts and a glossary.

### Using BCPL

- [The !BCPL application](guide/01-the-application.md): what the application contains, the file type and what a double-click does.
- [The *BCPL command](guide/02-the-bcpl-command.md): the command line, its options and its exit status.
- [The IDE](guide/03-the-ide.md): the editor that runs programs, shows their output and builds bundles.
- [Running programs](guide/04-running-programs.md): task windows, input and output, run targets, bundles and faults.
- [A tutorial](guide/05-tutorial.md): a first program, built up step by step.

### Language reference

- [Lexical elements](language/01-lexical-elements.md): characters, comments, names, numbers, characters and strings.
- [Values and types](language/02-values-and-types.md): the word and the kinds of value it holds.
- [Declarations](language/03-declarations.md): `LET`, `FLET`, `MANIFEST`, `GLOBAL`, `STATIC` and scope.
- [Expressions and operators](language/04-expressions.md): every operator, with its precedence.
- [Statements](language/05-statements.md): assignment, conditions, loops, `SWITCHON` and jumps.
- [Procedures and programs](language/06-procedures-and-programs.md): functions, routines, `START` and recursion.
- [Vectors and memory](language/07-vectors-and-memory.md): `VEC`, `TABLE`, indirection and where memory comes from.
- [Strings and characters](language/08-strings-and-characters.md): how strings are stored and used.
- [Lists](language/09-lists.md): `LIST`, `HD`, `TL`, `FOREACH` and the list routines.
- [Packs](language/10-packs.md): `PAIR`, `QUAD`, `OCT` and their float forms.
- [Modules and GET](language/11-modules-and-get.md): including files and using library modules.
- [Errors](language/12-errors.md): compile errors, run-time errors and how a program deals with them.
- [Classes and objects](language/14-classes-and-objects.md): data with the routines that work on it.
- [Reserved features](language/13-reserved-features.md): keywords that the compiler knows but that ROSLIN does not provide.

### Library reference

- [Output](library/01-output.md): `WRITES`, `WRITEF`, `WRITEN` and the rest.
- [Input and streams](library/02-input-and-streams.md): `RDCH`, files and stream selection.
- [Arithmetic](library/03-arithmetic.md): integer and floating-point routines and random numbers.
- [Allocation](library/04-allocation.md): `GETVEC`, `FREEVEC` and the typed allocators.
- [Lists and strings](library/05-lists-and-strings.md): `APND`, `CONCAT`, `JOIN` and the type casts.
- [Time and program control](library/06-time-and-program-control.md): `STOP`, timers and `SLEEP`.
- [Library modules](library/07-library-modules.md): `libhdr`, `maths` and `geom`.
- [Other run-time names](library/08-other-runtime-names.md): names that exist in the run-time system but do nothing useful on ROSLIN.

### RISC OS and ROSLIN

- [SWI calls](riscos/01-swi-calls.md): `SYS`, `XSYS` and their companions.
- [The riscos module](riscos/02-the-riscos-module.md): common RISC OS calls as routines.
- [Files and names](riscos/03-files-and-names.md): RISC OS file names, file types and system variables.
- [Declaritive windows](riscos/04-declaritive.md): desktop windows described in JSON.
- [The game pane](riscos/05-gamepane.md): drawing, keys and the pointer in `!GamePane`.
- [Graphics and sound](riscos/06-graphics-and-sound.md): VDU graphics in GraphTask and sound through the game pane.

### Appendices

- [Messages](appendix/01-messages.md): every error message, with its cause.
- [Limits](appendix/02-limits.md): sizes and counts that the compiler and run-time system fix.
- [Differences](appendix/03-differences.md): how this BCPL differs from classic BCPL and from MacBCPL on macOS.
- [Keywords and tokens](appendix/04-keywords-and-tokens.md): every reserved word and every symbol.
- [Character set](appendix/05-character-set.md): the characters of source text and of strings.

The [glossary](glossary.md) explains the terms that this manual uses.

## A first program

Every program has a routine called `START`, where it begins. This one prints a greeting and a table of squares.

```bcpl
// Squares: a first BCPL program
LET START() BE $(
    WRITES("Hello from BCPL*N")
    FOR i = 1 TO 5 DO
        WRITEF("%d squared is %d*N", i, i * i)
$)
```

To run it:

1. Double-click `!BCPL` in a filer window. The IDE opens with a short program in it.
2. Replace that program with the one above.
3. Press F5. The IDE saves a copy of the program, compiles it and runs it. The output appears in the pane below the program.

`$(` and `$)` are BCPL's section brackets, which group statements as braces do in C. `*N` inside a string is a new line. [The tutorial](guide/05-tutorial.md) explains each part of this program and builds on it.
