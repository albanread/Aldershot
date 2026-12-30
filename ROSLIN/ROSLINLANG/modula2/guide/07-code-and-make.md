# Modula-2 in Code and Make

`!Code` is ROSLIN's general programming editor. Besides its own languages, it edits, builds and runs Modula-2 files, and it can create a new Modula-2 project with a Makefile for `*Make`. This chapter describes that support. The IDE that `!Modula2` opens is simpler and is described in [The Modula-2 IDE](04-the-ide.md), and [!ModulaIDE](11-modulaide.md) is the one for Modula-2 alone.

## Files that Code treats as Modula-2

`!Code` treats a file as Modula-2 when its type is &A7B or &A7C, or when you set its language to Modula-2. For a Modula-2 file it provides:

- Syntax colours for reserved words, the words with a meaning in context (`CLASS`, `INHERIT`, `OVERRIDE`, `GUARD` and others), the standard types, constants and procedures, nested comments, strings and pragmas.
- The re-indenter, on Ctrl-Shift-F. It changes only the white space at the start of lines and removes trailing blanks.
- Errors as you type, each under its place.
- Information on F1 about the name under the caret, `F4` to go to its declaration, `Shift-F4` to list its uses, and a list of names as you type. The compiler itself answers, so `!Modula2` must have been seen.
- Build, Run and Debug. Debug (`F5`) builds the program with debug information and stops at the breakpoints that `F9` sets.
- The Modula-2 samples, in New from sample on the Project menu.

## Building and running one file

| Action | Command that Code runs |
|---|---|
| Build | `*Modula2 -c <file>` |
| Run (Ctrl-F5) | `*Modula2 <file>` |

The commands run in `!Code`'s task window. `!Code` reads the compiler's error lines, in the form `<file>:<line>:<column>: error: <message>`, and lists them as problems. F8 and Shift-F8 move to the next and the previous problem.

`!Code` does not run Modula-2 programs in the game pane. When Run is set to the game pane, a Modula-2 program runs in the task window instead, with a note in the Output tab. A Modula-2 program can run in GraphTask.

## A new Modula-2 project

Choose New Modula-2 project in `!Code`'s palette, or Modula-2 when `!Code` asks for the language of a new project. `!Code` writes these files into the project's directory, keeping any that exist already:

| File | Contents |
|---|---|
| `Makefile` | The rules `all` and `run` |
| `main/mod` | The program module `main`, which imports `Greet` |
| `Greet/def` | The definition module of `Greet`, with one procedure, `Hello` |
| `Greet/mod` | The implementation of `Greet` |

The Makefile has these rules:

```make
all:
	Modula2 -c main/mod

run:
	Modula2 main/mod
```

`*Make` (Ctrl-Shift-B in `!Code`) compiles the program and its modules. `*Make run` (Ctrl-F5) compiles and runs it. `!Code` refuses to create a Modula-2 project in a directory that already contains a Makefile.

The program module of the new project is:

```modula2
MODULE main;
(* Demo: a Modula-2 program. *)
IMPORT Greet;

BEGIN
  Greet.Hello("Demo")
END main.
```

and `Greet` is:

```modula2
DEFINITION MODULE Greet;

PROCEDURE Hello (name: ARRAY OF CHAR);

END Greet.
```

```modula2
IMPLEMENTATION MODULE Greet;

FROM STextIO IMPORT WriteString, WriteLn;

PROCEDURE Hello (name: ARRAY OF CHAR);
BEGIN
  WriteString("Hello from "); WriteString(name); WriteLn
END Hello;

END Greet.
```

`Demo` stands for the project's name, with every character other than a letter, a digit or `_` removed. A name with none of those becomes `Program`.

## Make with Modula-2

Because `*Modula2` compiles everything from source each time, a Makefile for a Modula-2 program has no object files and no dependencies to track. A rule needs only the command that compiles or runs the program module. The compiler finds the program's other modules through the [search path](03-source-files.md#the-search-path).

A rule can test a program and let `*Make` stop on failure, because the command's exit status is 0 only when the program ends normally:

```make
test:
	Modula2 main/mod --self-test
```

## See also

- [The Modula2 command](02-the-modula2-command.md)
- [Source files and the search path](03-source-files.md)
