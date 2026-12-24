# The Forth command

`*Forth` runs the program `!Forth.bin.f66`. It runs a Forth file, runs one line of Forth, or provides an interactive prompt, in the task window or command line it is typed in. The command is available once the Filer has seen `!Forth`.

A task window is a desktop window that runs a command-line program, with its own line editor. Open one from the Task Manager's menu on the icon bar.

## Syntax

```text
*Forth [-i] [file]
*Forth [-i] -e "forth"
```

| Option | Meaning |
|---|---|
| `file` | A Forth source file to run, by its RISC OS name or its Linux path |
| `-e "forth"` | Runs the line `forth` instead of a file |
| `-i` | After the file or the line, shows the prompt instead of ending |

With no file and no `-e`, `*Forth` shows the prompt immediately. The options must come before the file name. Only one file can be given, and any words after its name are ignored.

```text
*Forth <Forth$Dir>.Examples.Sieve
*Forth -e "6 7 * . cr"
*Forth -i MyWords
*Forth
```

Any other option produces this message, and the command ends with status 2:

```text
Syntax: Forth [-i] [<file>]  |  Forth [-i] -e "<forth>"
```

## Running a file

`*Forth file` loads a fresh Forth, runs the file a line at a time, and ends. Output appears in the task window as the program produces it. When a line has an error, the file stops there with a message such as

```text
MyWords:12: error: undefined word: frob
```

and the command ends with status 1, unless `-i` was given. [Error messages](../appendix/01-error-messages.md) lists them. In the line given with `-e` the name in the message is `-e`.

The file is found as [Files and names](../riscos/02-files-and-names.md#how-forth-finds-a-file) describes. When it cannot be found, the command prints `Forth: file not found`, with the name as it was given in place of `file`, and ends with status 1.

## The prompt

With no file, or with `-i`, `*Forth` prints a banner and waits for lines of Forth:

```text
Forth, the optimizing Forth, on ROSLIN.  Type bye to leave.
```

Each line you type is run when you press Return. After it, Forth prints ` ok`, or ` compiled` while a definition or a control structure you have started is still open. The task window's line editor lets you edit the line before you press Return. A line can be up to 1023 characters long.

```text
: square ( n -- n*n ) dup * ;
 ok
7 square .
49  ok
```

An error prints ` ? ` and a message, empties the stacks, and the prompt carries on. The words you defined before the error stay defined.

```text
7 squar .
 ? undefined word: squar
```

When the error is in a file that the line loaded, the file and the line come first:

```text
include MyWords
 ? MyWords:12: error: undefined word: frob
```

`bye` ends the program. So does the end of the input, for example when the input comes from a file through redirection.

## Exit status

| Status | Meaning |
|---|---|
| 0 | The file, the line or the prompt ended normally, or with `bye` or `quit` |
| 1 | The file or the line had an error, the file was not found, or the Forth could not start |
| 2 | An option was not understood |

The status is stored in the system variable `Sys$ReturnCode`, where an Obey file can test it.

## Faults and Escape

When Forth code faults, for example by reading a bad address, `*Forth` prints

```text
Forth: Forth code stopped with signal 11
```

and treats it as an error, so a file stops and the prompt carries on. See [Errors and exceptions](../language/07-exceptions-and-errors.md#faults).

Escape, pressed in the task window, interrupts the `f66` program and ends it. To stop a long-running word without losing the session, use the Forth shell, in which Escape stops only the word.

## The command's settings

| Variable | Set by | Value |
|---|---|---|
| `Alias$Forth` | `!Boot` | `Run <Forth$Dir>.bin.f66 %*0` |
| `Alias$@RunType_A74` | `!Boot` | `TaskWindow "<Forth$Dir>.bin.f66 %0" -name Forth` |
| `Alias$@EditType_A74` | `!Boot` | `Run <Forth$Dir>.bin.forthshell -edit %*0` |
| `File$Type_A74` | `!Boot` | `Forth` |
| `Forth$Dir` | `!Boot` | The `!Forth` directory |

`%*0` stands for all the arguments typed after the command, and `%0` for the file that was double-clicked.

For one release after the application was renamed (it was called F66), `!Boot` also sets `F66$Dir` and `Alias$F66`, so `*F66 file` runs a file as `*Forth file` does.
