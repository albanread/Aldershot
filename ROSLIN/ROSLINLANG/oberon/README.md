# Oberon

Oberon is a small language for programs of any size. A program is made of modules, and each module declares what other modules may use. Types are checked when a program is compiled. A record can be extended with more fields, and can have procedures that are chosen by the object's actual type. Unused memory is freed for you. On ROSLIN, `!Oberon` compiles to native code, and the programs it builds run on computers that do not have `!Oberon`.

## Where it comes from

Niklaus Wirth designed Pascal in 1970, Modula-2 at the end of that decade, and then Oberon, with Jürg Gutknecht, in the late 1980s. Each time he removed more than he added. Oberon-2 added procedures that are bound to types, and Component Pascal, of 1997, specifies more exactly what may be extended and changed. ROSLIN's Oberon is Component Pascal. It also accepts modules written in Oberon-2.

The compiler began as NewCP, and most of it has been rewritten for ROSLIN. [Differences](appendix/02-differences.md) describes how it differs from other Oberons.

## A first program

Open `!Oberon`, type this, and press F5:

```oberon
MODULE First;
  IMPORT Out;

  PROCEDURE Squares (n: INTEGER);
    VAR i: INTEGER;
  BEGIN
    FOR i := 1 TO n DO Out.Int(i * i, 5) END;
    Out.Ln
  END Squares;

BEGIN
  Out.String("Squares:"); Out.Ln;
  Squares(5)
END First.
```

```text
Squares:
    1    4    9   16   25
```

[A tutorial](guide/03-tutorial.md) continues from here.

## How this manual is arranged

Using Oberon covers the editor and the command. The language reference describes the language, and the library reference describes the modules supplied with it. Desktop applications covers programs with windows. RISC OS and ROSLIN covers stand-alone programs and calling C. The [glossary](glossary.md) explains the terms.

A program that is shown complete, from `MODULE` to its final full stop, has been run, and the text below it is its output. A program with a window has been operated through its keys and buttons.

### Using Oberon

- [The editor](guide/01-the-editor.md): `!Oberon`'s window, and Oberon in `!Code`.
- [The *Oberon command](guide/02-the-command.md): running, checking and building.
- [A tutorial](guide/03-tutorial.md): a program of two modules, built step by step.
- [The examples](guide/04-examples.md).
- [The Oberon IDE](guide/05-the-ide.md): `!OberonIDE`, for programs of many modules.

### Language reference

- [Words, numbers and strings](language/01-words-numbers-strings.md).
- [Modules](language/02-modules.md): what others may use, and where they are found.
- [Types](language/03-types.md): numbers, characters, sets, arrays and records.
- [Expressions](language/04-expressions.md).
- [Statements](language/05-statements.md).
- [Procedures](language/06-procedures.md), and the kinds of parameter.
- [Pointers and memory](language/07-pointers.md).
- [Extending records](language/08-extending-records.md), and the procedures bound to them.
- [Oberon-2 modules](language/09-oberon-2.md).

### Library reference

- [In and Out](library/01-in-and-out.md).
- [Strings](library/02-strings.md).
- [Files](library/03-files.md).
- [Math and Random](library/04-math-and-random.md).
- [Dates and Kernel](library/05-dates-and-kernel.md).
- [Other programs, and JSON](library/06-programs-and-json.md).

### Desktop applications

- [A first window](desktop/01-a-first-window.md): buttons, fields, and how such a program is organised.
- [Documents](desktop/02-documents.md): windows that show files.
- [Drawing](desktop/03-drawing.md): by the program, and with shapes that the user moves.
- [Controls](desktop/04-controls.md): all of them.
- [Windows and programs](desktop/05-windows-and-programs.md): menus, keys, and the rest of `Wimp`.

### RISC OS and ROSLIN

- [Programs that stand alone](riscos/01-programs-that-stand-alone.md).
- [Calling C and RISC OS](riscos/02-calling-c.md), and SYSTEM.
- [The RiscOS module](riscos/03-the-riscos-module.md): commands, file types, text for C, and Declaritive's own calls.

### Appendices

- [Messages](appendix/01-messages.md): errors and traps.
- [Differences](appendix/02-differences.md) from the report and from other Oberons.
- [Words in short](appendix/03-words.md): the reserved words and the predeclared names.
