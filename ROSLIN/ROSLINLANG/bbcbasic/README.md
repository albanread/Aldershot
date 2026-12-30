# BBC BASIC on ROSLIN

BBC BASIC is a structured BASIC with procedures, functions, local variables, block `IF`, `CASE`, `WHILE` and `REPEAT` loops, whole-array arithmetic, direct access to memory, an inline assembler, and statements for graphics, sound and files. It is the built-in language of RISC OS, and a BBC BASIC program can call any part of the operating system through `SYS`. This manual describes BBC BASIC as ROSLIN provides it, and how to use it there.

## Where this BASIC comes from

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. Its BBC BASIC is RISC OS 5's own interpreter, `BASICVFP` version 1.87, translated from ARM code into C so that it runs natively on AArch64 and x86-64. The translation reproduces RISC OS 5.30's interpreter exactly: its output is compared byte for byte with that of a RISC OS 5.30 computer. The interpreter runs inside the BASIC engine, `basengine`, together with RISC OS's own text and graphics drivers and its sprite, colour, drawing, font and sound modules, also translated into C. A bridge inside the engine connects the window manager's SWIs to ROSLIN's window server, so a BBC BASIC desktop program is a real ROSLIN task. The interpreter and those modules are RISC OS Open Ltd's, under the Apache License 2.0, and our translation keeps that licence.

This BASIC is BBC BASIC VI, which holds real numbers as 64-bit IEEE doubles and uses VFP floating-point arithmetic. In every other respect its language is RISC OS's BBC BASIC V.

You use it through the `!BASIC` application, which shows BASIC's screen in a desktop window, or through the `*BASIC` command, which runs a program without a window, for example from an Obey file or an editor. A finished program can also be compiled into a native ROSLIN program with ROSBAS.

## How this manual is arranged

The manual has five parts.

### Using BBC BASIC

How to start BASIC, run programs and work at the prompt.

- [The !BASIC application](guide/01-the-basic-application.md): the application, its window, the file types it opens and how it runs a program.
- [The prompt](guide/02-the-prompt.md): typing program lines and commands, running, stopping, saving and loading.
- [Running programs](guide/03-running-programs.md): `*BASIC`, task windows, alone mode, the interpreter's options and desktop applications written in BASIC.
- [A first session](guide/04-a-first-session.md): writing, correcting, saving and extending a program, step by step.
- [Compiling with ROSBAS](guide/05-compiling-with-rosbas.md): turning a program into a native ROSLIN program.
- [The editor](guide/06-the-editor.md): writing a program in `!BASIC`'s editor beside its screen, with help while you type, errors shown at their line, and the debugger.
- [Windows in BASIC](guide/07-windows-in-basic.md): ROSBAS's words for windows, controls and events.

### Language reference

The language itself.

- [Program text](language/01-program-text.md): lines, line numbers, keywords, names, tokens and program files.
- [Values and types](language/02-values-and-types.md): integers, reals, strings, truth values and conversions.
- [Variables](language/03-variables.md): kinds of variable, assignment, the resident integers, `LET`, `SWAP` and `CLEAR`.
- [Arrays](language/04-arrays.md): `DIM`, elements, whole-array operations, `SUM`, `SUMLEN` and `MOD`.
- [Expressions and operators](language/05-expressions-and-operators.md): precedence and every operator.
- [Control flow](language/06-control-flow.md): `IF`, `CASE`, `FOR`, `REPEAT`, `WHILE`, `GOTO`, `GOSUB`, `ON`, `END` and `STOP`.
- [Procedures and functions](language/07-procedures-and-functions.md): `DEF`, `PROC`, `FN`, parameters, `LOCAL`, scope and recursion.
- [Libraries](language/08-libraries.md): `LIBRARY`, `INSTALL` and `OVERLAY`.
- [Errors](language/09-errors.md): `ON ERROR`, local handlers, `ERROR`, `ERR`, `ERL`, `REPORT` and `TRACE`.
- [Memory and indirection](language/10-memory-and-indirection.md): `PAGE`, `HIMEM` and the rest of BASIC's memory, `DIM` blocks and the operators `?`, `!`, `|` and `$`.
- [The inline assembler](language/11-inline-assembler.md): assembling AArch64, x86-64 and ARM code.

### Library reference

Every built-in statement, function and command.

- [Program commands](library/01-program-commands.md): `LIST`, `RENUMBER`, `SAVE`, `LOAD`, `RUN`, `CHAIN` and the other commands.
- [Arithmetic functions](library/02-arithmetic-functions.md): trigonometry, logarithms, rounding and `RND`.
- [String functions](library/03-string-functions.md): `LEN`, `INSTR`, `LEFT$`, `MID$`, `RIGHT$`, `STR$`, `VAL`, `EVAL` and others.
- [Text output](library/04-text-output.md): `PRINT`, the number format `@%`, `TAB`, `SPC`, `VDU` and the cursor.
- [Keyboard input](library/05-keyboard-input.md): `INPUT`, `GET` and `INKEY`.
- [Data statements](library/06-data.md): `DATA`, `READ` and `RESTORE`.
- [Files](library/07-files.md): opening, reading and writing files.
- [Screen modes and colours](library/08-screen-modes-and-colour.md): `MODE`, `COLOUR`, `GCOL` and `TINT`.
- [Drawing](library/09-drawing.md): lines, shapes, fills and `PLOT`.
- [The mouse](library/10-the-mouse.md): `MOUSE` and the pointer.
- [Sound](library/11-sound.md): `SOUND`, voices, stereo and timing.
- [System statements](library/12-system.md): `TIME`, `SYS`, `CALL`, `USR`, `OSCLI`, `ADVAL`, `WAIT` and `QUIT`.

### RISC OS and ROSLIN

How a BASIC program reaches the operating system and the desktop.

- [Star commands](riscos/01-star-commands.md): the `*` commands, including those ROSLIN adds.
- [SWIs](riscos/02-swis.md): calling the operating system with `SYS`, and which SWIs ROSLIN provides.
- [Files and RISC OS names](riscos/03-files-and-names.md): RISC OS names, how they map to Linux files, and file types.
- [Desktop programs](riscos/04-wimp-programs.md): writing a Wimp task in BASIC.
- [Declaritive](riscos/05-declaritive.md): windows made from a description.
- [Music and the synthesiser](riscos/06-music-and-synth.md): ABC and MIDI tunes and the `Synth_` SWIs.
- [The screen and VDU codes](riscos/07-the-screen-and-vdu.md): VDU codes and variables, and the numbered modes.
- [System variables and the environment](riscos/08-system-variables-and-environment.md): system variables, memory and environment variables.

### Appendices

- [Error messages](appendix/01-error-messages.md): every error, with its number and cause.
- [Keywords and tokens](appendix/02-keywords-and-tokens.md): every keyword, its token and its shortest abbreviation.
- [Limits](appendix/03-limits.md): the sizes and limits of the language and the engine.
- [Differences](appendix/04-differences.md): how this BASIC differs from BASIC V, from a RISC OS computer and from compiled programs.
- [Keys and characters](appendix/05-keys-and-characters.md): key codes, `INKEY` numbers and the character set.

The [glossary](glossary.md) explains the terms of RISC OS and of BBC BASIC that the manual uses.

### Conventions

- Keywords, names, file names and code are written `like this`.
- In syntax lines, square brackets mark parts that may be left out, `...` marks a part that may be repeated, and words in lower case stand for values that you supply.
- Hexadecimal numbers are written with `&`, as BBC BASIC writes them, so `&FF` is 255.
- Examples are BBC BASIC programs that run on ROSLIN. Lines typed at the prompt are shown after the `>` prompt.

## A first program

Double-click `!BASIC`, and type these lines at the `>` prompt:

```basic
10 REM > Hello
20 INPUT "What is your name", name$
30 FOR i% = 1 TO 3
40   PRINT "Hello, "; name$; "!"
50 NEXT
60 PRINT "Today is "; LEFT$(TIME$, 15)
```

Then type `RUN` and press Return. The program asks for your name, greets you three times and prints the date. Type `SAVE` to save it under the name `Hello`, given in its first line. [A first session](guide/04-a-first-session.md) continues from here.
