# Forth

This is the manual of Forth on ROSLIN, a desktop inspired by RISC OS and made of ordinary Linux programs. Forth is a small, extensible language built on a stack. Words take their arguments from a stack and leave their results there, and a program is a set of new words defined in terms of older ones. You can type Forth at a prompt and see each word run immediately, or keep it in files and run them as programs.

Forth on ROSLIN is an optimizing Forth. Every definition is compiled to native machine code as soon as it is read, by the Forth's own code generator, with no external compiler. Small words are copied into the words that use them, the top of the stack is kept in processor registers, and constants are worked out at compile time, so programs written in the usual Forth style of many short definitions run fast.

This manual is the reference for Forth as ROSLIN provides it: the language, every word, the ways to run a program, and the words that reach RISC OS.

## Where F66 comes from

Forth is ROSLIN's own Forth, and was called F66 until it was renamed. It is a conventional Forth that follows the Forth 2012 standard, with 64-bit cells, and it is the same language on both kinds of processor that ROSLIN runs on, 64-bit Arm and x86-64. It replaced two earlier Forths, MF66 and WF66, one for each processor, and [Differences](appendix/03-differences.md#from-the-forths-before-it) describes what changed for programs written for them.

ROSLIN runs the Forth as a Linux program, joined to RISC OS's services through libriscos.

## A first program

Double-click `!Forth` to open the Forth shell, type these lines into its entry, and press Return after each:

```forth
: square ( n -- n*n ) dup * ;
: squares ( n -- ) 1+ 1 do i square . loop cr ;
10 squares
```

The last line prints `1 4 9 16 25 36 49 64 81 100`. The first line defines a word `square`, which duplicates the number on top of the stack and multiplies the two copies. The second defines `squares`, which counts from 1 to `n` and prints the square of each count. [A first session](guide/05-tutorial.md) continues from here.

## How this manual is arranged

The manual has five parts, and a [Glossary](glossary.md) of the terms it uses.

### Using Forth

How to start Forth, run programs and use the Forth shell.

- [The !Forth application](guide/01-the-application.md): what is in it, and the ways to start Forth.
- [The Forth command](guide/02-the-forth-command.md): `*Forth`, its options, the prompt and exit statuses.
- [The Forth shell](guide/03-the-forth-shell.md): the desktop window for trying and writing Forth, with its entry, its editor, the program pane, its keys, commands and menus.
- [Running programs](guide/04-running-programs.md): task windows, the shell, GraphTask, the game pane and Wimp tasks.
- [A first session](guide/05-tutorial.md): a walk-through for a reader new to Forth.
- [The examples](guide/06-examples.md): the programs in `!Forth.Examples` and the library.

### Language reference

The language as ROSLIN's Forth provides it.

- [Lexical rules](language/01-lexical-rules.md): words, numbers, comments and strings.
- [Cells and stacks](language/02-cells-and-stacks.md): the cell, the kinds of value, the stacks and the stack notation.
- [Interpreting and compiling](language/03-interpreting-and-compiling.md): the outer interpreter, colon definitions and the optimizer.
- [Control structures](language/04-control-structures.md): conditionals, loops and `case`.
- [Defining words](language/05-defining-words.md): variables, constants, values, deferred words, `create`, `does>` and structures.
- [Local variables](language/06-locals.md): `{: ... :}`.
- [Errors and exceptions](language/07-exceptions-and-errors.md): `catch`, `throw`, error messages and faults.
- [Objects](language/08-objects.md): classes, instance variables, methods and messages.
- [Programs and source files](language/09-programs-and-files.md): `include`, conditional compilation, `marker`, `bye` and `quit`.

### Library reference

Every built-in word, grouped by subject.

- [Stack words](library/01-stack-words.md)
- [Arithmetic](library/02-arithmetic.md)
- [Comparison and logic](library/03-comparison-and-logic.md)
- [Memory and data space](library/04-memory.md)
- [Strings and characters](library/05-strings-and-characters.md)
- [Numbers in and out](library/06-numbers-in-and-out.md)
- [Floating point](library/07-floating-point.md)
- [Files](library/08-files.md)
- [Console and time](library/09-console-and-time.md)
- [System words](library/10-system-words.md)
- [Compiling and word lists](library/11-compiling-and-word-lists.md)
- [Managed strings and vectors](library/12-managed-data.md)

### RISC OS and ROSLIN

How a Forth program uses the system it runs on.

- [SWI calls](riscos/01-swi-calls.md): the register block, `sys`, `xsys` and the SWI words.
- [Files and names](riscos/02-files-and-names.md): RISC OS file names, file types and directories.
- [Desktop windows with Declaritive](riscos/03-declaritive-windows.md): windows described in JSON.
- [System services](riscos/04-system-services.md): time, system variables, commands and the machine.
- [Graphics and the game pane](riscos/05-graphics-and-the-game-pane.md): VDU codes under GraphTask, and the game pane's SWIs.

### Appendices

- [Error messages](appendix/01-error-messages.md)
- [Limits](appendix/02-limits.md)
- [Differences](appendix/03-differences.md): from the Forth standard, and from the Forths before it.
- [Word list](appendix/04-word-list.md): every word, in alphabetical order.
- [Character set](appendix/05-character-set.md)

## Conventions

- Forth words, names and code are written in a fixed-width font, such as `dup`.
- A word's stack effect is written as a comment, `( before -- after )`, with the top of the stack on the right. [Cells and stacks](language/02-cells-and-stacks.md#stack-notation) explains the notation.
- Examples are tagged `forth`. A comment `\ prints ...` after an example line shows all that the example prints, and `\ prints nothing` marks one that only defines a word or leaves a result on the stack. In a promise, `<word>` stands for a value that differs from one run to the next, such as an address or the date.
- `\ needs ...` states what an example needs before it can run, such as RISC OS or a file of `!Forth`. `\ continues the example before` marks an example that runs on the stack left by the previous example.
