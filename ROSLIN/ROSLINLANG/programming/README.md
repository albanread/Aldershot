# Programming for ROSLIN

This book is a guide to the kinds of program that a ROSLIN programmer writes, whatever the language. Each language's manual on this shelf describes the language and its bindings to the system. This book describes the places that programs run in: the task window, `!GraphTask`, the game pane, the desktop and the service manager. For each place it describes what a program is provided with, how a program is run there, and which languages can be used, with the same short example in several languages.

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. Every program on it is a Linux process. Terms from RISC OS and ROSLIN are explained in the [glossary](glossary.md).

Start here if you are new to ROSLIN, or new to a kind of program. For the details of a language's calls, see that language's manual.

## The kinds of program

| Kind | Where it runs | Part of this book |
|---|---|---|
| A command-line program | A task window | [The kinds of program](guide/01-kinds-of-program.md) |
| A GraphTask program, which draws with VDU codes | `!GraphTask`'s window | [GraphTask](graphtask/01-what-graphtask-is.md) |
| A game pane program | `!GamePane`'s window | [The game pane](gamepane/01-what-the-game-pane-is.md) |
| A desktop application | The desktop | [Desktop applications](desktop/01-the-life-of-a-task.md) |
| A service | The service manager | [Services](services/01-what-a-service-is.md) |

## How this book is arranged

The book has seven parts.

### The kinds of program

- [The kinds of program](guide/01-kinds-of-program.md): the five kinds, how to choose, and what each language can write.
- [Command-line programs](guide/02-command-line-programs.md): task windows, starting a program, exit status, and one program in five languages.
- [Application directories and file types](guide/03-applications-and-file-types.md): `!Boot`, `!Run`, `!Sprites`, file types and run actions.
- [Projects in !Code](guide/04-projects-in-code.md): New project, `Home.projects`, Run and Build for.
- [Programs in !NZap](guide/05-programs-in-nzap.md): building, running and going to errors from the Zap-like editor.

### Desktop applications

- [The life of a task](desktop/01-the-life-of-a-task.md): `Wimp_Initialise`, the poll loop, redraw, menus, the icon bar, messages and quitting.
- [Declaritive windows](desktop/02-declaritive-windows.md): windows described in JSON, with one window in four languages.
- [Tk](desktop/03-tk.md): Tk on the desktop, from Tcl, Python, Lua, Mojo and C.
- [ROSAPPS engines](desktop/04-rosapps-engines.md): the shell and the engine of a document application.

### GraphTask

- [What GraphTask is](graphtask/01-what-graphtask-is.md): the VDU stream, how a program is run, and the runners.
- [Drawing with VDU codes](graphtask/02-drawing-with-vdu-codes.md): the codes, modes, plot codes and colours, with one drawing in five languages.
- [Input, frames and limits](graphtask/03-input-frames-and-limits.md): keys, screen banks and what GraphTask does not do.

### The game pane

- [What the game pane is](gamepane/01-what-the-game-pane-is.md): the indexed-colour display, running a program, and the two ways a language reaches it.
- [Drawing a frame](gamepane/02-drawing-a-frame.md): the frame loop, colours and drawing, with one program in four languages.
- [Sprites, tiles and scenes](gamepane/03-sprites-tiles-and-scenes.md)
- [Input and sound](gamepane/04-input-and-sound.md): keys, INKEY numbers, the pointer, tunes and effects.
- [The calls and their errors](gamepane/05-the-calls-and-their-errors.md): the SWIs, the C calls, the escape stream, the errors and the limits.
- [Game controllers](gamepane/06-game-controllers.md): sticks, buttons and rumble, in any kind of program.

### The BEAM

- [What the BEAM is](beam/01-what-the-beam-is.md), and the chapters after it: the virtual machine of Erlang, Elixir and Gleam, and the ideas that make it suit services.

### Services

- [What a service is](services/01-what-a-service-is.md): the languages to write one in, where services live, and the parts.
- [The description](services/02-the-description.md): every setting of `!Service`, and the run line.
- [What a service is given](services/03-what-a-service-is-given.md): its user, its cell, its environment, the notify descriptor and its log.
- [Ports and the firewall](services/04-ports-and-the-firewall.md)
- [Running and controlling services](services/05-running-and-controlling-services.md): states, restarts, needs, stopping, `!Services` and the commands.
- [A service in each language](services/06-a-service-in-each-language.md): Gleam, Elixir, Erlang, Python, Tcl, C and Lua.
- [Testing a service](services/07-testing-a-service.md)
- [A teletext board: !Viewdata](services/08-a-teletext-board.md): a Gleam service read through, with its supervision tree, a process for each connection, one actor for what is shared, and its web page.
- [HelpView walked through](services/09-helpview-walked-through.md): a Gleam service with a table of shared state in ETS, an index rebuilt while the old one still answers, and a port open to the local network.

### Targets and languages

- [Targets by language](languages/01-targets-by-language.md): for each kind of program, the chapter of each language's manual.

## Conventions

- Code, names and file paths are shown `like this`.
- Commands typed at ROSLIN's command line start with `*`, as in `*ServiceStart`. In a task window, the `*` can be omitted.
- Numbers written with a leading `&` are hexadecimal, as in RISC OS. For example, &FFB is 0xFFB.
- Coordinates on the desktop and in GraphTask are in OS units, with y counting upwards. Coordinates in the game pane are pixels, with y counting downwards.
