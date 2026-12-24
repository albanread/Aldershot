# Dylan

Dylan is a language in which everything is an object, including functions, and a function may have several bodies, chosen by the classes of all its arguments. It reads like an ordinary structured language, with names and infix operators, and compiles to native code. Classes may have several superclasses, errors are objects that a program can handle and continue from, and macros add new forms. ROSLIN provides it in two applications: `!Dylan`, with a simple editor and the `*Dylan` command, and `!DylanIDE`, which shows a program as its classes and functions and changes them while it runs.

## Where it comes from

Dylan was designed at Apple in the early 1990s, by people who knew Lisp and its object system well. It is defined by the *Dylan Reference Manual*, and Open Dylan ([opendylan.org](https://opendylan.org)) is the implementation that has been maintained since. ROSLIN's compiler is a separate implementation, written from the manual and tested against Open Dylan. [Differences](appendix/03-differences.md) lists where it differs, and [Limits](appendix/02-limits.md) lists what it cannot do.

## A first program

Type this in `!Dylan`'s window and press F5:

```dylan
Module: first

define function greet (name :: <string>) => ()
  format-out("Hello, %s!\n", name);
end function greet;

define function main () => ()
  greet("ROSLIN");
  format-out("The squares: %=\n", map(method (x) x * x end, #(1, 2, 3, 4)));
end function main;
```

It writes:

```text
Hello, ROSLIN!
The squares: #(1, 4, 9, 16)
```

[A tutorial](guide/04-tutorial.md) continues from here.

## How this manual is arranged

The manual has five parts. Using Dylan covers the two applications and the command. The language reference describes the language, and the library reference describes what is supplied with it. RISC OS and ROSLIN explains how a program creates windows and reaches the rest of the system. The appendices contain the messages, the limits and a summary of the syntax. The [glossary](glossary.md) explains the terms.

In the examples, the text after `// =>` is the value of the expression, `// prints` shows what a statement writes, and `// error:` shows the message of the error it causes. Every example has been run.

### Using Dylan

- [Dylan on ROSLIN](guide/01-dylan-on-roslin.md): the applications, the files, and which to use for what.
- [The *Dylan command](guide/02-the-dylan-command.md): running, checking and building programs.
- [The editor in !Dylan](guide/03-the-editor.md): its window, keys and menus.
- [A tutorial](guide/04-tutorial.md): a program built step by step.
- [!DylanIDE: projects and definitions](guide/05-dylanide-projects.md): a program seen as its definitions.
- [!DylanIDE: the browsers](guide/06-dylanide-browsers.md): classes, generic functions, uses and finding.
- [!DylanIDE: the listener](guide/07-dylanide-listener.md): trying things in the program while it runs, the inspector, and stopping at errors.
- [The samples](guide/08-samples.md): the programs supplied to read and change.

### Language reference

- [Lexical structure](language/01-lexical-structure.md): the header, comments, names and literals.
- [Variables and expressions](language/02-variables-and-expressions.md): `let`, assignment, calls and operators.
- [Control](language/03-control.md): choosing, repeating and leaving early.
- [Functions](language/04-functions.md): parameters, values, and functions as values.
- [Classes and objects](language/05-classes.md): slots, `make` and superclasses.
- [Generic functions and methods](language/06-generic-functions.md): which method is called, and methods on operators.
- [Types](language/07-types.md): types that are not classes, and what is checked.
- [Conditions and errors](language/08-conditions.md): signalling, handling and cleaning up.
- [Macros](language/09-macros.md): new forms.
- [Libraries and modules](language/10-libraries-and-modules.md): programs of several files.

### Library reference

- [Objects](library/01-objects.md): making, converting and comparing.
- [Numbers](library/02-numbers.md).
- [Characters, strings and symbols](library/03-characters-and-strings.md).
- [Collections](library/04-collections.md): what all of them can do.
- [Kinds of collection](library/05-kinds-of-collection.md): lists, vectors, tables and others.
- [Functions on functions](library/06-functions.md).
- [Streams and files](library/07-streams-and-files.md).
- [Format and print](library/08-format-and-print.md).
- [Files, dates and the system](library/09-system.md).
- [Testing](library/10-testing.md).

### RISC OS and ROSLIN

- [Building a program](riscos/01-building-a-program.md): a program that runs without `!Dylan`, and its memory.
- [Windows](riscos/02-windows.md): desktop programs.
- [Calling RISC OS and C](riscos/03-calling-riscos-and-c.md).
- [Files and their names](riscos/04-files-and-names.md).
- [JSON](riscos/05-json.md).
- [The game pane](riscos/06-game-pane.md): games, with sprites and sound.

### Appendices

- [Error messages](appendix/01-error-messages.md).
- [Limits](appendix/02-limits.md).
- [Differences](appendix/03-differences.md) from other Dylans.
- [Syntax summary](appendix/04-syntax-summary.md).
