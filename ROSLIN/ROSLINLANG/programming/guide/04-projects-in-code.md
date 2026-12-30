# Projects in !Code

`!Code` is ROSLIN's editor for programs. It edits, builds and runs programs in all the languages that ROSLIN provides, and debugs those that have a debugger. It runs each program in the place that suits its kind. This chapter describes how to start a new project, where its files go, and how `!Code` runs a program in each kind of place.

## New project

New project... on the Project menu, or the button at the head of the Project pane, opens one dialogue. It shows the types of project as tiles, each with a picture and a few words. A small badge shows the language. Type in Find to see fewer, such as `python` or `gamepane`. Below them are a name, a line that states which names are allowed, or why the name typed is not acceptable, and the folder in which the project will be created. Create is shaded while the name is not acceptable. Otherwise it creates the project and opens its first file.

A project is created in `Home.projects.<language>.<name>`, and the folders are created if they do not exist. A name is a letter followed by letters, digits and `_`, of at most 32 characters, and a name that already exists, whatever its case, is refused. The project is created completely or not at all.

These types are bare starts. For a finished program to learn from and change, click New from sample... at the top of the dialogue, or choose it from the Project menu. They are tiles too, and Find works in the same way: try `3d` or `game`. Click a tile to choose it and then Create, or double-click it, for a copy of your own.

| Type | Folder | What it starts with |
|---|---|---|
| `basic` | `basic` | `main`, a BBC BASIC program as text |
| `basic-gamepane` | `basic` | `main`, a game pane program: something that moves, and keys that steer it |
| `basic-graphtask` | `basic` | `main`, a program that draws in `!BASIC`'s window |
| `bcpl` | `bcpl` | `main.bcl` |
| `beef` | `beef` | `main.bf` |
| `c-cli` | `c` | `main.c`, `greet.c`, `greet.h` and a Makefile: a command-line program |
| `c-gamepane` | `c` | `main.c`, a game pane program |
| `c-graphtask` | `c` | `main.c`, a program that draws with VDU codes |
| `c-wimp` | `c` | `main.c` with a Declaritive window, a Makefile, and `!Name` with `!Boot`, `!Run` and `!Sprites`: a desktop application |
| `cpp-boost-cli` | `cpp` | `main.cpp` and a Makefile: a command-line program that uses Boost for its options and files |
| `cpp-cli` | `cpp` | `main.cpp`, `tally.h`, `tally.cpp` and a Makefile |
| `cpp-gamepane` | `cpp` | `main.cpp` and a Makefile: a game pane program |
| `cpp-glazier` | `cpp` | A desktop application whose window is drawn in `!CppIDE` or `!Glazier` |
| `cpp-graphtask` | `cpp` | `main.cpp` and a Makefile: a program that draws with VDU codes |
| `cpp-service` | `cpp` | A web service in C++ on Boost.Asio, with its `!Service`: a page on port 8086 |
| `cpp-wimp` | `cpp` | `main.cpp`, a Makefile and `!Name`: a desktop application |
| `dylan` | `dylan` | `main.dylan` |
| `elixir` | `elixir` | A mix project: `mix.exs`, `lib/NAME.ex`, `main.exs` and `test/` |
| `erlang` | `erlang` | `NAME.erl` and a Makefile |
| `fasterbasic` | `fasterbasic` | `main.fbas` |
| `forth` | `forth` | `main.fth` |
| `gleam` | `gleam` | `gleam.toml` and `src/NAME.gleam` |
| `gleam-service` | `gleam` | A web service in Gleam, with its `!Service`: a page on port 8085 |
| `lisp` | `lisp` | `main.lisp` |
| `logo` | `logo` | `main.lg`, which draws with the turtle in `!GraphTask` |
| `logo-app` | `logo` | A desktop application whose window is drawn in `!LogoIDE` or `!Glazier` |
| `lua` | `lua` | `main.lua` |
| `modula2` | `modula2` | `main.mod` and a module, `Greet` |
| `mojo` | `mojo` | `main.mojo`, `greet.mojo` and a Makefile |
| `mojo-gamepane` | `mojo` | `main.mojo`, a game pane program |
| `mojo-graphtask` | `mojo` | `main.mojo`, a program that draws with VDU codes |
| `oberon` | `oberon` | `Main` and a module, `Shapes` |
| `oberon-wimp` | `oberon` | A desktop application, with windows for documents of styled text |
| `python` | `python` | `main.py` and a module, `greet.py` |
| `scheme` | `scheme` | `main.ss` |
| `smalltalk` | `smalltalk` | `main.st` |
| `tcl` | `tcl` | `main.tcl` |
| `wimpbasic` | `wimpbasic` | A desktop application in BASIC whose window is drawn in `!WimpBASIC` or `!Glazier` |
| `wimpbasic-draw` | `wimpbasic` | A moving drawing in BASIC, in a window of `!GraphTask` |
| `wimpbasic-text` | `wimpbasic` | A desktop application in BASIC whose program makes its own window |

The name of a project that is a desktop application with a directory of its own has at most 9 characters. These are `c-wimp`, `cpp-glazier`, `cpp-wimp`, `logo-app`, `oberon-wimp`, `wimpbasic`, `wimpbasic-draw` and `wimpbasic-text`.

Each project contains a `README` that explains how to build and run it. In a project's files, the name typed replaces the template's placeholder, so a project named `notes` has `src/notes.gleam`, and a desktop application named `Notes` has `!Notes` with the sprites `!notes` and `sm!notes`.

The same projects can be created with the command `*Project`:

| Command | What it does |
|---|---|
| `*Project list` | Lists the types |
| `*Project new <type> <name>` | Creates the project and reports its location |
| `*Project where <type> <name>` | Reports where the project would be created, or why it would not be |
| `*Project sample` | Lists the samples |
| `*Project sample <language/sample> [<name>]` | Creates a copy of a sample as a project |

## Building and running

| Key | Action |
|---|---|
| Ctrl-Shift-B | Builds the project, or checks a script |
| Ctrl-F5 | Runs it |
| F5 | Runs it under the debugger, where the language has one |
| F7 | Changes where Run runs |

A project with a Makefile is built with the SDK's `make`, and Run runs `make run`. A compiler's errors are listed in `!Code`'s Problems, and clicking one opens the file at that line.

## Where Run runs

Run runs a program in the place that its kind needs. The Project menu names each place:

| Place | For | Project menu item |
|---|---|---|
| `!Code`'s own task window, whose text is in the Output tab | Command-line programs | Run in task window |
| `!GraphTask` | GraphTask programs | Run in GraphTask |
| `!GamePane` | Game pane programs | Run in GamePane |
| The desktop, as if double-clicked in the Filer | Desktop applications, which open their own windows | Run on the desktop |

The choice is kept with the project, and Run then uses it. A program run in GraphTask or the game pane ends when its window is closed. The menu item for a place is shaded when the language cannot be run there from `!Code`. For the game pane, `!Code` runs programs in BBC BASIC, C, C++, assembler, Lisp, Logo, Lua, Mojo, Python and Tcl. Drag a program in BCPL, Dylan, FasterBASIC, Forth, Modula-2, Scheme or Smalltalk to `!GamePane`'s icon instead.

## Build for

Build for packages a program that `!Code` builds itself as an application directory, `!Name`, beside it. Shift-F6 builds for the place where Run runs, which is GraphTask or the game pane. Ctrl-F6 builds for the desktop. Deploy to Apps, on the Project menu, builds for the desktop and copies the application into Home's `Apps`. The application contains the program as `!RunImage`, with `!Boot`, `!Run` and `!Sprites`. Its `!Run` is the one for its kind, which [Application directories and file types](03-applications-and-file-types.md#an-application-for-each-kind-of-program) lists.

## Services

New Gleam service, on the Project menu, writes a Gleam service into an empty directory: `gleam.toml`, `src/NAME.gleam`, `src/NAME_ffi.erl` and a `!Service`. Run runs it in `!Code`, answering on `http://127.0.0.1:8085/`. Install as a service builds it, and creates `Home.Services.!Name` from its `!Service` and the compiled program, without the sources. The service manager sees the new service immediately. [A service in each language](../services/06-a-service-in-each-language.md#gleam) describes the result.

## See also

- [The kinds of program](01-kinds-of-program.md)
- [Application directories and file types](03-applications-and-file-types.md)
- The editing chapter of each language's manual, listed in [Targets by language](../languages/01-targets-by-language.md)
