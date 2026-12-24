# The *Dylan command

The command is available once the Filer has seen `!Dylan`. Type it in a task window, or use it in an Obey file.

### *Dylan

```
*Dylan FILE [FILE ...] [-- ARGUMENT ...]
*Dylan -c FILE [FILE ...]
*Dylan -e EXPRESSION
*Dylan -build [-o PROGRAM] FILE [FILE ...]
*Dylan
```

| Form | What it does |
|---|---|
| with files | Compiles them as one program and runs its `main`. The arguments after `--` are passed to the program, which reads them with [`application-arguments()`](../library/09-system.md#the-program) |
| `-c` | Compiles only, and reports any errors |
| `-e` | Evaluates an expression and writes its value |
| `-build` | Builds a program that runs on its own: see [Building a program](../riscos/01-building-a-program.md) |
| with nothing | Reads expressions, one to a line, and writes the value of each. Ctrl-D ends it |

```
*Dylan Hello
*Dylan -e map(abs, #(-1, 2))
*Dylan sort -- names 5
```

A file may be named in the RISC OS or the Linux way. The type or `.dylan` at the end may be omitted. One file may be a `.lid`, in which case the program consists of the files it names.

With `-e` and with nothing, each expression is separate, so a variable created in one is not available to the next. The [listener](07-dylanide-listener.md) keeps them.

## What it says

Errors found while compiling are reported one to a line, with the file, the line and the column. Editors use these to go to the place.

```
/Home/Hello,a88:4:23: error: unexpected `)`
```

An error that the program does not handle ends it, with a message such as this:

```
Dylan: unhandled signalled condition: <type-error>: 5 is not an instance of <list>
```

[Error messages](../appendix/01-error-messages.md) explains what they mean.

## Settings

These are variables of the Linux environment, which a program can pass to another that it starts. `*Set` creates a RISC OS system variable, which is a different thing and does not affect them.

| Variable | |
|---|---|
| `NOD_HEAP_MB` | The most memory the program may use, in MB. See [Memory](../riscos/01-building-a-program.md#memory) |
| `NOD_LIBRARY_PATH` | Directories to search for libraries, by their Linux names, separated by `:`. `!Dylan`'s own directory is always searched |
