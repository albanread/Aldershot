# !Code

`!Code` is ROSLIN's integrated development environment for C, C++ and Mojo, and it runs programs in many other languages. For C and C++ it colours the source, runs the language server clangd for errors, completion and navigation as you type, builds and runs a file or a project with one key, packages a program as an application, debugs it with lldb, and works with Git. This chapter covers `!Code`'s work with C and C++. [Debugging](06-debugging.md) describes its debugger.

`!Code` is in the Editors folder of Apps. Double-click it to install it on the icon bar. For a desktop application whose windows you draw, [!CppIDE](09-cppide.md) is the IDE.

## Opening files and projects

Drop a C or C++ file on `!Code`'s icon to open it in a tab. `!Code` recognises a file as C or C++ from its name:

| Name | Language |
|---|---|
| `.c` | C |
| `.cpp`, `.cc`, `.cxx`, `.c++` | C++ |
| `.h` | C, or C++ in a C++ project |
| `.hpp`, `.hh`, `.hxx` | C++ |
| A leaf with no extension in a `c` directory (`c.main`) | C |
| A leaf with no extension in a `cpp`, `c++`, `cc` or `cxx` directory | C++ |
| A leaf in an `h` directory | A header |

A tab of `c.main` is titled `c.main`, as RISC OS names it.

Drop a directory on `!Code` to open it as a *project*. With a Makefile, the project is built by make; without one, `!Code` builds every C and C++ file in it as one program. `!Code` opens the project's first file: `main.c`, `main.cpp`, `src/main.c`, `c.main`, `cpp.main`, or otherwise the file whose text contains `main`.

## The language server

When a C or C++ file opens, `!Code` starts clangd, the SDK's `usr/bin/clangd` (or the one `CODE_CLANGD` names), once for all C and C++ files. clangd reads the program as the compiler does, so it:

- marks errors and warnings in the margin as you type, with a wavy line under the place;
- completes names (Ctrl-Space, or after `.`, `->` and `::`), struct members among them;
- shows a function's declaration and its comment (F1 on a name);
- shows a function's parameters as you type its arguments;
- goes to a definition (F4, or Alt-click) and lists the references (Shift-F4);
- renames a name at every use (F2);
- formats the file or the selection (Ctrl-Shift-F);
- offers quick fixes (Ctrl-F8), such as a missing `#include`;
- switches between a source and its header (Ctrl-F4);
- lists the file's functions and types (Ctrl-Shift-O);
- colours names by what they are: types, functions, macros, enum constants.

clangd is given the same options as the compiler: ROSLIN's target, the SDK's headers, C++23 or gnu17, ROSLIN's own headers in `roslin/include`. If a project has its own `compile_commands.json`, that is used instead. `!Code` writes `compile_commands.json` at each build, with every C and C++ file of the project and the command that builds it, and clangd then reads it again.

### Formatting

Ctrl-Shift-F formats according to the project's `.clang-format`. When no directory above the file has one, `!Code` writes one at the project's root, in its own style: four spaces, a function's brace on its own line, 100 columns, no short functions on one line. Edit that file to change the style.

## Building and running

| Key or menu | Action |
|---|---|
| Ctrl-F5 | Saves the file, builds it, and runs it |
| Ctrl-Shift-B, or Project, Build | Saves the file and builds it |
| Project, Build all | Builds everything again |
| Project, Clean | `make clean` |
| Project, Stop | Stops the running program |
| F7, or the Project menu | Moves Run to the next place a program can run |
| Shift-F6 | Builds the program for the place Run uses |
| Ctrl-F6 | Builds the program as an application directory |
| F8, Shift-F8 | Goes to the next or the previous error or warning |
| F5 | Starts debugging, or continues |

### One file

A file not in a project with a Makefile is built by itself, with the options `*CC` and `*C++` use ([the flags](03-building-programs.md#the-flags)), and linked according to its `#include` lines ([what a program is linked with](03-building-programs.md#what-a-program-is-linked-with)). The program is written beside the source, so `hello.c` produces `hello`, and `c.hello` produces `hello` beside the `c` directory. A source inside the SDK, or in a directory that cannot be written, is built in `/tmp/roslin-code-<number>/built` instead.

A file is also linked with the other C and C++ sources of its folder that have no `main` of their own, so a helper beside a program becomes part of it. A file with its own `main` is never linked into another, so a folder of separate programs builds each one separately.

A file without `main(` is refused with `This file has no main(): it is not a program of its own (a project builds it with others)`. A file that has never been saved is refused with `Save the file first: Build and Run work from its file`.

A project inside the SDK, or in a directory that cannot be written, is not built. The Output tab says `Copy it to your Home (drag its directory to a Filer viewer there) and build the copy.`

### A project without a Makefile

Every C and C++ file of the project, four levels down, in either layout, is compiled to an object in the project's `o` directory (`o/c.main.o`, `o/units.c.o`) and linked into one program at the project's root, named after the folder. Each file is compiled in its own language, so a project may mix C and C++. The SDK's example `planets` is such a project.

### A project with a Makefile

Build is `make -C <project>`, Build all is `make -B`, Run is `make run` and Clean is `make clean`, by the SDK's make. A compiler error with a relative path is completed from the project's directory, so F8 finds it. A project that contains an application directory (a `!Name` at its root with a `!Run`) is run as a double-click runs it. Ctrl-F5 builds it with make and passes the application to `Filer_Run`, so its `!Boot` and `!Run` are obeyed.

### The Output tab

The Output tab shows the build's messages and then the program's output. At the end of a build a line reads `Build: done; N warnings`, or `Build: failed; N errors; M warnings`, with `(F8 goes to each)`. A line of the form `<file>:<line>:<column>: error: <message>` is treated as a problem and marked in the margin.

A program run in the Output tab takes its standard input from `/dev/null`, so a program that reads its input sees the end immediately. Run such a program in its own task window, with `*Run`.

### Git

A project that is a Git repository has `!Code`'s Git menu: status, the changes, the history, commit, commit all, pull, push, fetch, branches and clone, using the SDK's git. Its items at the end go to the next or the previous change since the last commit (also Ctrl-F7 and Ctrl-Shift-F7), show the changes and revert one. A build lists what it made (the program, `o`, `compile_commands.json`, `.clang-format`) in the repository's `.git/info/exclude`, so that Status shows only the project's own files and Commit all does not include objects.

## Where Run runs

F7 moves Run between four places, each an item of the Project menu (Run in task window, Run in GraphTask, Run in GamePane and Run on the desktop). `!Code` keeps the choice for the project in its `.box/code-run`.

| Place | `.box/code-run` | How the program starts |
|---|---|---|
| The task window | `task` | In `!Code`'s task window, with its output in the Output tab |
| GraphTask | `graphtask` | Passed to `!GraphTask`, whose window is the program's screen. For a program that writes VDU codes |
| The game pane | `gamepane` | Passed to `!GamePane`, whose canvas the program draws on |
| The desktop | `desktop` | Started as a double-click in the Filer starts it, as a separate task |

A desktop program (one that includes ROSLIN's headers) runs as a separate Wimp task wherever it is started from. Run on the desktop of a command-line program shows nothing, like a double-click on it in the Filer, because its output is discarded.

## Build for

Build for packages a program that `!Code` builds itself (not a Makefile project, whose Makefile has its own targets):

| Key | Target | What is made |
|---|---|---|
| Shift-F6, with Run in the task window | A command | The program itself, beside its source |
| Ctrl-F6 | The desktop | An application directory `!Name` beside the source |
| Shift-F6, with Run in GraphTask or the game pane | GraphTask, the game pane | An application whose `!Run` runs the program there |
| Project, Deploy to Apps | The desktop, in Home's `Apps` | The application that Ctrl-F6 makes, copied into `Apps` in your Home, where a double-click starts it. An application of the same name that `!Code` did not make is left unchanged |

The application's name is the program's leaf name, letters, digits and underscores, with its first letter in capitals. It contains:

| File | Contents |
|---|---|
| `!RunImage` | The program |
| `!Run` | For the desktop: `Set Name$Dir <Obey$Dir>`, `IconSprites <Name$Dir>.!Sprites`, `Run <Name$Dir>.!RunImage %*0` |
| `!Boot` | The same lines without the last `Run` |
| `!Sprites` | The SDK's application sprites (`app-sprites,ff9`), named after the application |

Draw the application's own icon over its sprites with `!Paint`. [Shipping an application](08-shipping-an-application.md) describes the directory in full.

## New projects

The Project menu's New (the first item) lists the templates. Choose one and give a name, and `!Code` creates the project in `Home.projects.<language>.<name>` and opens it. New project... at the end of the menu does the same in one dialogue, and New from sample... copies a sample. `*Project` does the same in a task window:

```
*Project list
*Project new cpp-cli wordcount
*Project where c-wimp Notes
```

The C and C++ templates are these:

| Type | Starts with | Built by |
|---|---|---|
| `c-cli` | `main.c`, `greet.c`, `greet.h`, Makefile | make; `make run` |
| `c-wimp` | `main.c` (a Declaritive window and a button), Makefile, `!Name` with `!Boot`, `!Run`, `!Sprites` | make builds `!Name.!RunImage`; Ctrl-F5 starts the application |
| `c-graphtask` | `main.c` (VDU codes), `.box/code-run` | `!Code` itself; Ctrl-F5 runs it in GraphTask |
| `c-gamepane` | `main.c` (`riscos_gamepane.h`), `.box/code-run` | `!Code` itself; Ctrl-F5 runs it in the game pane |
| `cpp-cli` | `main.cpp`, `tally.h`, `tally.cpp` (a class), Makefile | make, C++23 |
| `cpp-wimp` | `main.cpp` (an icon bar icon, a window, a menu with Info and Quit, a lambda for a handler), Makefile, `!Name` | as `c-wimp` |
| `cpp-glazier` | `!Name` with a drawn window (`Layout`), your code (`Name.cpp`) and the code made from the window, Makefile. Open it in [!CppIDE](09-cppide.md) | make |
| `cpp-graphtask` | `main.cpp` (VDU codes, a key read), Makefile, `.box/code-run` | make; runs in GraphTask |
| `cpp-gamepane` | `main.cpp` (a canvas class over `gpcanvas.h`), Makefile, `.box/code-run` | make; runs in the game pane |
| `cpp-boost-cli` | `main.cpp` (Boost.Program_options, Boost.Filesystem), Makefile | make, `-lboost_program_options -lboost_filesystem` |
| `cpp-service` | `main.cpp` (Boost.Asio and Beast: a web page on port 8086), Makefile, `!Service` | make; a service once copied to `Home.Services` |

A name is a letter followed by letters, digits and `_`, with at most 32 characters. A desktop application's name has at most 9, because the Wimp finds its icon by `sm!name`, and a sprite's name has at most 12 characters.

Open recent, the second item of the Project menu, lists the last ten projects opened.

## Throwback

`!Code` accepts RISC OS's throwback messages from any program, not only from its own builds. A compile run in a task window with `-throwback` (`cc -throwback c.main`, or a Makefile whose `CFLAGS` has it), or by `*CC` and `*C++`, sends each error with its file and its line. `!Code` lists them as its problems (`Throwback: 2 errors; 0 warnings`), and F8 moves to each.

## Keys

| Key | Action |
|---|---|
| F1 | Information on the name under the caret; while debugging, its value |
| F2 | Rename |
| Ctrl-F, F3, Shift-F3 | Find, find the next, find the previous |
| Ctrl-F3 | Search the project's files for the selected text |
| F4, Shift-F4 | Go to the definition; list the references |
| Ctrl-F4 | Switch between a source and its header |
| F5, Shift-F5, Ctrl-F5 | Debug go, debug stop, Run |
| F6, Shift-F6, Ctrl-F6 | Pause the debugged program; Build for where Run runs; Build for the desktop |
| F7 | Next place for Run |
| Ctrl-F7, Ctrl-Shift-F7 | Next and previous change since the last commit |
| F8, Shift-F8, Ctrl-F8 | Next and previous problem; quick fix |
| F9 | Breakpoint |
| F10, F11, Shift-F11 | Step over, step in, step out |
| Ctrl-P, Ctrl-G | Go to a file of the project, to a line |
| Ctrl-Tab | Next tab |
| Ctrl-Space | Complete |
| Ctrl-Shift-B | Build |
| Ctrl-Shift-F | Format |
| Ctrl-Shift-O | The file's symbols |

## See also

- [Debugging](06-debugging.md)
- [Make and CMake](04-make-and-cmake.md)
- [Shipping an application](08-shipping-an-application.md)
