# !Code

!Code is ROSLIN's integrated development environment for C, C++ and Mojo, and for running programs in many other languages. For Mojo it colours the source, runs Mojo's language server for errors and completion as you type, builds and runs a program with one key, packages it as an application, and debugs it with `lldb`. This chapter covers !Code's support for Mojo, and [its own page](../../rosapps/apps/code.md) in the applications' guide describes the rest.

## Opening a Mojo file

Double-click a Mojo file in the Filer, or drag it to !Code's icon. !Code decides that a file is Mojo by the first of these that applies:

1. Its file type is &A6E, shown in its Linux name as the suffix `,a6e`.
2. Its name ends `.mojo` (`/mojo` in RISC OS terms).
3. It is in a directory called `mojo`, the RISC OS layout, as `mojo.Name`.

A directory opened in !Code is a project. In a project with a Makefile, !Code opens `main.mojo` first if there is one.

## Colouring and the language server

!Code colours Mojo a line at a time, as you type. Its keywords are coloured as keywords, the built-in types (`Int`, `String`, `List`, `SIMD` and the others) as types, and `True`, `False`, `None` and `self` as constants. Comments start with `#`, and triple-quoted strings may run over several lines. The comment toggle uses `# `.

When a Mojo file opens, !Code starts Mojo's language server, `mojo-lsp-server`, once for all Mojo files. The server reads the program as the compiler does, so it reports errors and warnings in the margin as you type, completes names, shows a function's signature and docstring, goes to a definition, finds references, renames, and colours names by what they are. !Code looks for the server in this order:

1. `$CODE_MOJO_LSP`;
2. the SDK's `usr/bin/mojo-lsp-server`;
3. `/usr/lib/mojo/bin/mojo-lsp-server`, then `/usr/bin/mojo-lsp-server`;
4. `mojo-lsp-server-<cpu>` beside !Code's engine.

The server finds the standard library and the riscos package through the same settings as the compiler. See [the compiler's settings](02-the-mojo-command.md#the-compilers-settings).

## Building and running

| Key or menu | Does |
|---|---|
| Ctrl-F5 | Saves the file, builds it, and runs it |
| Build on the Project menu, or Ctrl-Shift-B for a file that is not one of the project's | Saves the file and builds it |
| F7, or the Project menu | Moves Run to the next place a program can run: the task window, GraphTask, the game pane or the desktop |
| Shift-F6 | Builds the program for the place Run uses: a command, GraphTask or the game pane |
| Ctrl-F6, or the Project menu | Builds the program as an application directory |
| F8, Shift-F8 | Goes to the next or the previous error or warning |
| F5 | Starts debugging, or continues |

A Mojo file without `def main(` is refused with `This file has no main(): it is not a program of its own (a project builds it with others)`. A file that has not been saved is refused with `Save the file first: Build and Run work from its file`.

The program is written beside the source, so `hello.mojo` produces `hello`, and `mojo.hello` produces `hello` beside the `mojo` directory. If its directory is one !Code keeps clean (inside the SDK, or one that cannot be written), it is written to `/tmp/roslin-code-<pid>/built/<leaf>` instead. The program and its object are added to the Git repository's exclude file, so they are not committed by mistake.

The build is the one that [`*Mojo`](02-the-mojo-command.md#how-a-program-is-built) runs, which is a compile with `mojo` followed by a link with `clang`. Each step's output appears in the Output tab, and a final note reports `Build: done; N warnings`, or `Build: failed; N errors; M warnings`, with `(F8 goes to each)` when there are problems. A line of the form `/file:line:col: error: message` is treated as a problem and marked in the margin.

### The Output tab

The Output tab shows the build's messages and then the program's output. A program run in the task window takes its standard input from `/dev/null`, so a program that reads its input, with `input` or `riscos.system.get_key`, reaches the end of its input immediately. Run such a program in a separate task window with `*Run`.

A program that draws with `riscos.vdu` but imports none of `riscos.wimp`, `riscos.desktop` and `riscos.declaritive` receives the note `Run in GraphTask (F7, or the Project menu) gives it a screen` when it is run in the task window.

## Where Run runs

F7 moves Run between four places, each an item of the Project menu (Run in task window, Run in GraphTask, Run in GamePane, Run on the desktop). !Code keeps the choice for the project in `.box/code-run` (`task`, `graphtask`, `gamepane` or `desktop`), which it excludes from Git, or for the session when the project is kept clean.

| Place | How the program starts |
|---|---|
| Task window | `Run <program>` in a task window, whose output goes to the Output tab |
| GraphTask | `Run <GraphTask$Dir> <program>`, so that `!GraphTask`'s window is the program's screen |
| Game pane | `!GamePane`'s engine runs the program in the game pane, as dropping it on its icon does. `!GamePane` must be beside `!Code` |
| Desktop | `Filer_Run <program>`, as double-clicking it in the Filer does. It runs as a separate task, with its own windows and output |

A Mojo program can run in all four. A project with an application directory (`!Name`) is always started as a double-click starts it, through its `!Boot` and `!Run`. [Kinds of program](04-kinds-of-program.md#where-a-program-runs) explains which place suits each kind of program.

## Build for

Build for packages the program, after building it:

| Target | Makes |
|---|---|
| A command (Shift-F6, when Run is the task window) | Only the program, with a note |
| The desktop (Ctrl-F6) | An application directory `!Name` beside the source |
| GraphTask or the game pane (Shift-F6) | An application directory whose `!Run` runs the program there |
| Deploy to Apps, on the Project menu | The application that Ctrl-F6 makes, copied into `Apps` in your Home, where a double-click starts it. An application of the same name that !Code did not make is left unchanged |

The application's name is the program's leaf name, letters, digits and underscores, with its first letter in upper case. Its directory holds:

| File | Contents |
|---|---|
| `!RunImage` | The program |
| `!Run` | For the desktop: `Set Name$Dir <Obey$Dir>`, `IconSprites <Name$Dir>.!Sprites`, `Run <Name$Dir>.!RunImage %*0` |
| `!Run` | For GraphTask: `IconSprites <Obey$Dir>.!Sprites`, `Run <GraphTask$Dir> <Obey$Dir>/!RunImage %*0` |
| `!Run` | For the game pane: `IconSprites <Obey$Dir>.!Sprites`, `Run <GamePane$Dir>.!RunImage <Obey$Dir>/!RunImage %*0` |
| `!Boot` | The same lines as `!Run`, without the last `Run` |
| `!Sprites` | The SDK's application sprites, named after the application |

Build for is not offered for a file of a Makefile project.

## Debugging

!Code debugs Mojo programs with `lldb-dap`, LLVM's debug adapter, when the SDK has it.

1. Press F9 on a line, or click in its margin, to set a breakpoint there. A breakpoint may have a condition.
2. Press F5. !Code builds the program for debugging, with `-O0 --debug-level=full` and a small wait object that holds the program before `main` until the debugger is attached, and starts it where Run runs.
3. When the program stops, the Debug pane shows up to 32 frames of the stack and the variables of the chosen frame. A struct is shown one level deep, as `{x=3, y=4}`, and a SIMD vector of one element as that element.
4. Step with F10 (over), F11 (into) and Shift-F11 (out). F6 pauses a running program, F5 continues, and Shift-F5 stops debugging.
5. F1 evaluates the word under the caret. A watch is an expression, or, in backquotes, an `lldb` command.

The program's own output goes to the Output tab, and its end is reported as `-- the program ended, status N`.

`breakpoint()` in the program stops it in the debugger as a breakpoint does.

## The SDK's examples

The SDK's `examples` directory contains four Mojo programs that you can open in !Code:

| Example | Shows |
|---|---|
| `twice.mojo` | A function and `print`, linked with the Mojo runtime alone |
| `hello.mojo` | The riscos package's `os.write0` and `demos.vdu`, in the task window |
| `picture.mojo` | Drawing with `riscos.vdu`. Run it in GraphTask (press F7 until Run shows GraphTask, then Ctrl-F5) |
| `tkhello.mojo` | A window made with the [`tk` package](../riscos/13-tk.md) |

## See also

- [The *Mojo command](02-the-mojo-command.md)
- [Kinds of program](04-kinds-of-program.md)
- [Tutorial](05-tutorial.md)
