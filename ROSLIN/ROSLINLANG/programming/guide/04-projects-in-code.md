# Projects in !Code

`!Code` is ROSLIN's editor for programs. It edits, builds, runs and debugs programs in C, C++, Mojo, Python, Lua, Tcl, BBC BASIC, FasterBASIC, BCPL, Modula-2, Gleam and Elixir, and runs each in the place that suits its kind. This chapter describes how to start a new project, where its files go, and how `!Code` runs a program in each kind of place.

## New project

New project... on the Project menu, or the button at the head of the Project pane, opens one dialogue. It shows the types of project as tiles, each with a picture and a few words. A small badge shows the language. Type in Find to see fewer, such as `python` or `gamepane`. Below them are a name, a line that states which names are allowed, or why the name typed is not acceptable, and the folder in which the project will be created. Create is shaded while the name is not acceptable. Otherwise it creates the project and opens its first file.

A project is created in `Home.projects.<language>.<name>`, and the folders are created if they do not exist. A name is a letter followed by letters, digits and `_`, of at most 32 characters, and a name that already exists, whatever its case, is refused. The project is created completely or not at all.

These types are bare starts. For a finished program to learn from and change, click New from sample... at the top of the dialogue, or choose it from the Project menu. They are tiles too, and Find works in the same way: try `3d` or `game`. Click a tile to choose it and then Create, or double-click it, for a copy of your own.

| Type | Folder | What it starts with |
|---|---|---|
| `c-cli` | `c` | `main.c`, `greet.c`, `greet.h` and a Makefile: a command-line program |
| `c-wimp` | `c` | `main.c` with a Declaritive window, a Makefile, and `!Name` with `!Boot`, `!Run` and `!Sprites`: a desktop application. Names of at most 9 characters |
| `cpp-cli` | `cpp` | `main.cpp`, `tally.h`, `tally.cpp` and a Makefile |
| `mojo` | `mojo` | `main.mojo`, `greet.mojo` and a Makefile |
| `basic` | `basic` | `main`, a BBC BASIC program as text |
| `python` | `python` | `main.py` and a module, `greet.py` |
| `lua` | `lua` | `main.lua` |
| `tcl` | `tcl` | `main.tcl` |
| `fasterbasic`, `bcpl`, `modula2` | the language | The language's first files |
| `gleam` | `gleam` | `gleam.toml` and `src/NAME.gleam` |
| `gleam-service` | `gleam` | A web service in Gleam, with its `!Service`: a page on port 8085 |
| `elixir` | `elixir` | A mix project: `mix.exs`, `lib/NAME.ex`, `main.exs` and `test/` |

Each project contains a `README` that explains how to build and run it. In a project's files, the name typed replaces the template's placeholder, so a project named `notes` has `src/notes.gleam`, and a desktop application named `Notes` has `!Notes` with the sprites `!notes` and `sm!notes`.

The same projects can be created with the command `*Project`:

| Command | What it does |
|---|---|
| `*Project list` | Lists the types |
| `*Project new <type> <name>` | Creates the project and reports its location |
| `*Project where <type> <name>` | Reports where the project would be created, or why it would not be |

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
| `!Code`'s Output tab | Command-line programs | Run |
| A task window | Command-line programs that read the keyboard | Run in Task |
| `!GraphTask` | GraphTask programs | Run in GraphTask |
| `!GamePane` | Game pane programs | Run in GamePane |
| The desktop | Desktop applications, which open their own windows | Run |

A program run in GraphTask or the game pane ends when its window is closed.

## Build for

Build for packages a program that `!Code` builds itself as an application directory, `!Name`, beside it. Shift-F6 builds for the place where Run runs, which is GraphTask or the game pane. Ctrl-F6 builds for the desktop. The application contains the program as `!RunImage`, with `!Boot`, `!Run` and `!Sprites`. Its `!Run` is the one for its kind, which [Application directories and file types](03-applications-and-file-types.md#an-application-for-each-kind-of-program) lists.

## Services

New Gleam service, on the Project menu, writes a Gleam service into an empty directory: `gleam.toml`, `src/NAME.gleam`, `src/NAME_ffi.erl` and a `!Service`. Run runs it in `!Code`, answering on `http://127.0.0.1:8085/`. Install as a service builds it, and creates `Home.Services.!Name` from its `!Service` and the compiled program, without the sources. The service manager sees the new service immediately. [A service in each language](../services/06-a-service-in-each-language.md#gleam) describes the result.

## See also

- [The kinds of program](01-kinds-of-program.md)
- [Application directories and file types](03-applications-and-file-types.md)
- The editing chapter of each language's manual, listed in [Targets by language](../languages/01-targets-by-language.md)
