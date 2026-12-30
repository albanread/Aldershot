# Pascal

Pascal is a small language with clear rules. Everything is declared before it is used, each variable has a type, and a program reads from top to bottom in the order it was designed. ROSLIN provides it as `!Pascal`, with an editor and the `*Pascal` command. A program is compiled to machine code and runs immediately. It can use text in a window, files, the sixteen-colour graphics that Pascal books teach, and the processor's own instructions.

## Where it comes from

Niklaus Wirth designed Pascal in 1970 for teaching. Borland's Turbo Pascal brought it to small computers in the 1980s, adding units, strings and graphics, and most Pascal books since then describe that dialect. HighSpeed Pascal was a similar compiler for the Amiga. ROSLIN's compiler is newly written and follows the HighSpeed dialect, which is close to Turbo Pascal 5. [Differences](appendix/03-differences.md) lists where it differs from other compilers, and [Limits](appendix/02-limits.md) lists what it cannot do.

## A first program

Type this in `!Pascal`'s window and press F5:

```pascal
program First;
var i: Integer;
begin
  Writeln('Hello, ROSLIN!');
  for i := 1 to 5 do
    Write(i * i, ' ');
  Writeln
end.
```

It writes:

```text
Hello, ROSLIN!
1 4 9 16 25 
```

[A tutorial](guide/04-tutorial.md) continues from here.

## How this manual is arranged

Using Pascal covers the application, the command and the editor. The language reference describes the language, and the library reference describes what is supplied with it. RISC OS and ROSLIN covers files on the desktop, pictures, and what a program cannot reach. The appendices list the messages, the limits and every name in brief. The [glossary](glossary.md) explains the terms.

In the shorter examples, `{ => 42 }` after an expression shows what `Write` writes for it, and `{ prints abc }` shows what a statement writes. Both are comments, so they can be typed or omitted. Every example has been run.

### Using Pascal

- [Pascal on ROSLIN](guide/01-pascal-on-roslin.md): the application, its files, and the ways to run a program.
- [The *Pascal command](guide/02-the-pascal-command.md): running and checking programs.
- [The editor](guide/03-the-editor.md): its window, keys, menus and examples.
- [A tutorial](guide/04-tutorial.md): a program built step by step.

### Language reference

- [Lexical structure](language/01-lexical-structure.md): names, numbers, strings and comments.
- [Programs and declarations](language/02-programs-and-declarations.md): the parts of a program, constants and variables.
- [Simple types](language/03-simple-types.md): numbers, characters, truth values and your own types.
- [Arrays, strings, records and sets](language/04-structured-types.md).
- [Expressions](language/05-expressions.md): operators, and the size in which a sum is calculated.
- [Statements](language/06-statements.md): choosing, repeating and leaving.
- [Procedures and functions](language/07-procedures-and-functions.md).
- [Pointers](language/08-pointers.md): memory that a program requests.
- [Units](language/09-units.md): programs of several files.
- [Directives](language/10-directives.md): switches, and parts of a program left out.
- [The assembler](language/11-assembler.md): the processor's own instructions.

### Library reference

- [Writing and reading](library/01-writing-and-reading.md).
- [Files](library/02-files.md).
- [Strings](library/03-strings.md).
- [Numbers](library/04-numbers.md).
- [Memory and the program](library/05-memory-and-the-program.md).
- [The unit Crt](library/06-crt.md): the cursor, colours and keys.
- [The unit Dos](library/07-dos.md): directories, dates and other programs.

### RISC OS and ROSLIN

- [Files and their names](riscos/01-files-and-names.md).
- [Graphics](riscos/02-graphics.md): the unit Graph, in `!GraphTask`.
- [Windows and system calls](riscos/03-windows-and-system-calls.md): what a Pascal program can use, and which language to choose for windows.

### Appendices

- [Error messages](appendix/01-error-messages.md).
- [Limits](appendix/02-limits.md).
- [Differences](appendix/03-differences.md) from other Pascals.
- [Syntax summary](appendix/04-syntax-summary.md).
- [Every name](appendix/05-names.md).
