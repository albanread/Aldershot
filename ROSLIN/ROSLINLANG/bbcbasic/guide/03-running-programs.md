# Running programs

A BBC BASIC program on ROSLIN can run in a `!BASIC` window, as [the !BASIC application](01-the-basic-application.md) describes, or without its own window. This chapter describes the second way: the `*BASIC` command, programs started by other programs, and the options that the interpreter itself accepts. It also describes what the Task window does with a BASIC program.

## The interpreter's command

Inside the engine, the interpreter is a RISC OS module called `BASICVFP`, and its `*` command has the same name. The command takes these forms:

| Form | What it does |
|---|---|
| `BASICVFP` | Starts BASIC at the `>` prompt with no program |
| `BASICVFP FILE` or `BASICVFP -chain FILE` | Loads FILE and runs it, then stays at the prompt when it ends |
| `BASICVFP -quit FILE` | Loads FILE and runs it, and leaves BASIC when it ends |
| `BASICVFP -load FILE` | Loads FILE and waits at the prompt without running it |
| `BASICVFP @start,end` | Starts with the program held in memory between two hexadecimal addresses |
| `BASICVFP -chain @start,end` | Runs the program held in memory between two addresses |
| `BASICVFP -help` | Prints a summary of these forms and starts BASIC |

FILE may be tokenised or text. Words after FILE are left for the program, which can read the whole command line with `SYS "OS_GetEnv"`. A program run with `-quit` can tell how it was started, because the function `QUIT` is `TRUE` in such a program and `FALSE` at the prompt.

`!BASIC` uses `BASICVFP -quit` itself for every program it runs.

## *BASIC: a program with no window

On ROSLIN, `*BASIC -quit FILE` runs FILE with no `!BASIC` window, for example from an Obey file or an editor. The Task window's prompt is different, as [task windows](#task-windows) describes. `*BASIC64 -quit FILE` does the same, because RISC OS has two names for the command. Both are aliases that `!BASIC`'s `!Boot` file sets, so they work once the filer has seen `!BASIC`.

The command starts the BASIC engine on its own, in what is called alone mode:

1. `!BASIC`'s shell turns FILE into a Linux path and replaces itself with the engine, `Engine-<arch> -run PATH`.
2. The engine looks for PATH, then for PATH with `,ffb`, then with `,fd1`. If none exists, it prints `basengine: PATH: no such program` on standard error and ends with exit status 1.
3. It gives the program 640 KB of memory, as `*WimpSlot -next 640K` does.
4. It sets `<App>$Dir` and `<App>$Path` if the program is directly inside an application directory, sets `<Prog>$Dir` to the directory of the program `Prog`, sets `Choices$Write` and `Choices$Path` if the desktop has a choices directory, and copies in the desktop's other system variables, as [system variables and the environment](../riscos/08-system-variables-and-environment.md#system-variables-in-the-engine) describes.
5. It runs `BASICVFP -quit NAME`, followed by any arguments.
6. When the program ends, the engine ends with exit status 0. This is so even when the program ended with an error that it did not handle. In that case the engine prints the error, as the next sections describe, and still exits with status 0.

In alone mode, the program's text output is written to the engine's standard error, and so to the terminal or task window that started it. The program still has a full VDU screen in memory, so graphics statements work, but the picture is not displayed. Alone mode suits a program that only prints, or one that opens its own desktop windows with `SYS "Wimp_..."`.

Words after FILE are the program's arguments, which it reads with `SYS "OS_GetEnv"`. An argument that is a Linux path, starting with `/`, is changed to BASIC's name for the file. The alias leaves out its first word, so always give `-quit` before FILE.

### The keyboard in alone mode

When an editor such as StrongED runs a program with `*BASIC -quit` in a task window of its own, the engine reads what is typed there as BASIC's keyboard. Each linefeed becomes a carriage return, so `INPUT` and `GET` work as at the prompt. Escape typed in the task window stops the program.

Outside a task window, the engine reads no keyboard in alone mode, and `INPUT` or `GET` waits for ever. Write programs that run in this way so that they take no keyboard input, or run them in a `!BASIC` window.

### Errors in alone mode

An error that the program does not handle ends it. The message appears in the form that the operating system uses for a program's error, for example:

```basic
Error: Division by zero (Error number &12)
rosgd: task 0: error &12: Division by zero
```

The first line is the operating system's report of the error, and the second is the engine's own record of it. The engine then ends.

## Task windows

A [task window](../glossary.md#t) is a desktop window that holds a command line, like a terminal. `*TaskWindow` opens one. At its `*` prompt, the Task window starts BASIC in a `!BASIC` window, and its own prompt returns immediately:

```basic
*BASIC -quit HostFS::home.$.Documents.progs.Sums
```

| Typed in the Task window | What happens |
|---|---|
| `*BASIC` | A `!BASIC` window opens at the `>` prompt |
| `*BASIC FILE`, or `*BASIC -quit FILE` | FILE runs in a `!BASIC` window. Words after FILE are its arguments. |
| The name of a BASIC program, or `*Run` and its name | The same |
| `*BASIC -load FILE` | FILE opens in [the editor](06-the-editor.md) |

The program therefore has a screen, the keyboard and Escape, and it continues when you close the Task window. [The Task window](../../taskwindow/README.md) has its own book.

## Programs that start BASIC

Several parts of ROSLIN run BASIC programs for you:

- **The filer.** A double-click on a program of type &FFB or &FD1 runs it in a `!BASIC` window.
- **StrongED.** Its BASIC mode runs the program it is editing with `BASIC -quit`, in its own task window. The program prints there, and reads what you type there.
- **GraphTask.** When `!GraphTask` is asked to run `BASIC -quit FILE`, it passes the program to `!BASIC`, which draws it in its own window. BASIC draws with its own graphics drivers, so it needs a `!BASIC` window rather than GraphTask's.
- **runarm32.** When a RISC OS ARM program runs a type &FFB program, ROSLIN runs it with `BASIC -quit`.
- **Desktop applications written in BASIC.** An application's `!Run` file can start its program with `Run <BASIC$Dir>.!RunImage -run <MyApp$Dir>.!RunImage`. The program then runs in alone mode as a desktop task, with no `!BASIC` window. RISC OS's ChangeFSI is started in this way.

## Writing a desktop application in BASIC

A desktop application is an application directory that holds the program and its `!Run` file. A small one looks like this:

| File | Contents |
|---|---|
| `!Hello.!Run` | An Obey file that starts the program |
| `!Hello.!RunImage` | The BASIC program, type &FFB or &FD1 |
| `!Hello.!Sprites` | The application's icon, optional |

The `!Run` file sets the application's directory variable and starts the program in the BASIC engine:

```basic
Set Hello$Dir <Obey$Dir>
Run <BASIC$Dir>.!RunImage -run <Hello$Dir>.!RunImage
```

`<BASIC$Dir>` is set once the filer has seen `!BASIC`. The program starts with 640 KB of memory. A program that needs more asks for it with `SYS "Wimp_SlotSize"`, which on ROSLIN's Linux builds resizes the engine's memory for the program. Inside the program, `<Hello$Dir>` names the application's directory, so the program can load its own files with names such as `"<Hello$Dir>.Templates"`. [Desktop programs](../riscos/04-wimp-programs.md) and [Declaritive](../riscos/05-declaritive.md) describe the program's side.

## Exit status and return codes

A BASIC program can set a return code with `QUIT n`. The operating system keeps it in the [system variable](../glossary.md#s) `Sys$ReturnCode`. A value greater than `Sys$RCLimit`, which is 256 by default, makes the caller receive error &1E2, `Return code limit exceeded`. The return code stays inside the engine and does not become the engine's Linux exit status.

The engine's own Linux exit status in alone mode is 1 when it cannot run the program at all, for example when the file does not exist. Otherwise it is 0, whether or not the program ended with an error. A caller outside the engine that needs to know whether a program succeeded must have the program write its result to a file.

## Environment variables

These Linux environment variables change how the engine runs:

| Variable | Effect |
|---|---|
| `ROSLIN_TASKWINDOW` | Set for programs run in a task window. In alone mode the engine reads its standard input as the keyboard. |
| `BASENGINE_SLOT` | In alone mode, the memory given to the program in place of `640K`, in the form `*WimpSlot` takes, such as `4M` |
| `ROSGD_HOSTED_DISPLAY` | The size of the engine's first screen, `640x480` unless it is set |
| `ROSLIN_SWI_TRACE` | Prints each SWI that is sent to the desktop, on standard error |

## See also

- [Compiling with ROSBAS](05-compiling-with-rosbas.md), for turning a program into a native ROSLIN program.
- [Star commands](../riscos/01-star-commands.md), for `*TaskWindow` and the other commands.
- [Errors](../language/09-errors.md), for how errors end a program.
