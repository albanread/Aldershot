# Examples on the disc

Every ROSLIN machine carries C and C++ programs to read, build, run and change, with no network needed. This appendix lists them: the SDK's examples, the samples, and the templates, with where each is and what it shows.

## The SDK's examples

These are in `/roslin/sdk/examples` (in the Filer, through `$.roslin.sdk.examples`). Drop one of a single file on `!Code` and press Ctrl-F5. `!Code` builds it in its own folder in `/tmp`, so that the SDK is left unchanged. Copy a project somewhere in your Home first and build the copy. Do the same with any example that you want to change.

| Example | Kind | Shows |
|---|---|---|
| `hello.c` | Command | The smallest program |
| `sum.cpp` | Command, C++ | `std::vector`, `std::accumulate`, `std::string` |
| `steps.c` | Command | A program to step through in the debugger: a structure, a loop, a function call |
| `window.c` | Desktop | A Declaritive window with a button that responds |
| `window.cpp` | Desktop, C++ | The same in C++, with the program's state in an object and a lambda for the handler |
| `counter.c` | Desktop, RISC_OSLib | A window made from a block, an indirected icon that counts clicks, on `wimpt`, `win` and `event` |
| `counterproj` | Project | `counter.c` built by make: the Makefile includes `rlib.mk`, which gives RISC_OSLib's options |
| `vdu.c` | GraphTask | VDU codes: a mode, a filled rectangle, a filled circle, text at a place |
| `gamepane.c` | Game pane | Drawing on `!GamePane`'s canvas through `gpcanvas.h`: a red box, a green ball, a dot moved by the arrow keys |
| `tkhello.c` | Desktop, Tk | A Tk window from C, with a command written in C |
| `greet` | Project | A Makefile project: `main.c`, `greet.c`, `greet.h`, `make` and `make run` |
| `stats` | Project | A static library of two files, made with `ar`, and a program linked with it |
| `orbits` | Project | RISC OS's layout (`c.main`, `c.orbit`, `h.orbit`) with a Makefile as RISC OS's `amu` reads it, and `-throwback` |
| `planets` | Project | RISC OS's layout with C and C++ (`c`, `cpp`, `h`), Linux files among them, and no Makefile: `!Code` builds every file |
| `tally` | Project | C++ with no Makefile: `main.cpp` and `count.cpp` |

The Mojo examples (`hello.mojo`, `twice.mojo`, `picture.mojo`, `tkhello.mojo`) and `tkhello.lua` are there too.

## The samples

The samples are whole programs, each a project with a README that describes what it is, how it is built, and what to try next. They are in `Home.Documents.Samples.Languages.c` and `.cpp`, where you can look at them and double-click them, and in `/roslin/share/samples`. `!Code`'s Project menu, New from sample (or `*Project sample c/Notes`), copies one into `Home.projects.c` (or `.cpp`) for you to change.

| Sample | Language | Shows |
|---|---|---|
| `wc` | C | A command: counts the lines, words and bytes of files, as Unix's `wc`, with `getopt`-style options |
| `Notes` | C | A desktop application on Declaritive: an icon bar icon, a window with a field and a list, a menu with Info, Save, Clear and Quit, a save box, a dropped file loaded, a file's type set |
| `Mines` | C | A game on Declaritive: a canvas drawn from commands, clicks with Select and Adjust, a menu, the icon bar; the rules in their own file |
| `Reversi` | C | A game on the Wimp's own SWIs through `_swix`: a window block, a poll loop, a redraw loop with ColourTrans and OS_Plot, a menu block, an Info box as a menu's dialogue, null events with Wimp_PollIdle, and every block kept below 4 GB |
| `Meteors` | C | One game with two front ends: a Wimp task with null events 30 times a second and keys held read by OS_Byte 129, and a game pane program |
| `Teapot`, `StillLife` | C | 3D views made as scenes: a spinning teapot in china, metal or glass, and a table of glass and brass drawn by following the light |
| `Gears`, `Vase`, `Fells` | C | 3D views drawn with OpenGL ES: three gear wheels (the shortest), a pot turned with the mouse, and hills to walk in |
| `calc` | C++ | A command: a calculator with a tokeniser and a parser, C++23's `std::expected`, `std::variant` and `std::print` |
| `Meteors` | C++ | The game in `!GamePane`, in classes: a vector value type with operators, the game's state in `std::vector`s, the canvas mapped by a constructor and unmapped by a destructor |
| `Abacus` | C++ | A desk calculator with a window drawn in `!Glazier`: keys in a grid, memory, a history |
| `Folders` | C++ | A file browser: a tree beside a table of files, a toolbar, sorting |
| `Seek` | C++ | Finds words in a folder's files, a little at each tick, with a progress bar and a table |
| `Settings` | C++ | A settings dialogue: tabs, options, sliders and colours, saved in Choices |
| `Orrery`, `Soldiers` | C++ | 3D scenes of ready shapes: a model of the planets, and toy soldiers on parade |
| `ModelView` | C++ | Shows 3D models from glTF, OBJ and STL files, measures them and cuts through them |

Open `Abacus`, `Folders`, `Seek`, `Settings`, `Orrery`, `Soldiers` and `ModelView` in [!CppIDE](../guide/09-cppide.md), where F5 builds and runs them. `!CppIDE` has three samples too, on its own menu.

The rules every language's Mines, Reversi and Meteors follow are in `Home.Documents.Samples.Languages.games`.

## The templates

A template is the smallest start for each kind of program. `!Code`'s Project menu, New, or `*Project new <type> <name>`, creates a project from one in `Home.projects.c.<name>` or `Home.projects.cpp.<name>`. The templates are kept in `/roslin/share/templates`.

| Template | Starts |
|---|---|
| `c-cli` | A command of three files, with a Makefile |
| `c-wimp` | A desktop application on Declaritive, with its `!App` |
| `c-graphtask` | A GraphTask program of VDU codes, which a key changes |
| `c-gamepane` | A game pane program on `riscos_gamepane.h` |
| `cpp-cli` | A C++ command with a class in its own file |
| `cpp-wimp` | A C++ desktop application: an icon bar icon, a window, a menu with Info and Quit |
| `cpp-glazier` | A C++ desktop application whose window is drawn, for `!CppIDE` |
| `cpp-graphtask` | A C++ GraphTask program |
| `cpp-gamepane` | A C++ game pane program: a canvas class over `gpcanvas.h` |
| `cpp-boost-cli` | A C++ command on Boost.Program_options and Boost.Filesystem |
| `cpp-service` | A web service: Boost.Asio and Beast, C++20 coroutines, a page on port 8086, and its `!Service` |

## This manual's own programs

Every complete program in this manual is a working program, compiled and linked against the SDK. These are the larger ones:

| Program | In |
|---|---|
| `Tea`, a tea timer on Declaritive with an icon bar icon and a menu | [Tutorial: a desktop application](../guide/07-tutorial.md) |
| `Circles`, a task on `riscos_wimp.h` with painting calls and a menu | [The Wimp from C](../riscos/05-the-wimp-from-c.md#a-complete-program) |
| `Spots`, a task on the Wimp's SWIs | [A Wimp task on SWIs](../riscos/06-a-wimp-task-on-swis.md#a-complete-program) |
| `Dots`, a Declaritive canvas | [Declaritive](../riscos/07-declaritive.md#a-canvas) |
| `Hello`, a RISC_OSLib program with an icon bar icon and a menu | [RISC_OSLib](../riscos/09-risc-oslib.md#a-program) |
| A Tk window with a command in C | [Other libraries](../riscos/11-other-libraries.md#tk) |

## See also

- [Getting started](../guide/01-getting-started.md#the-examples-samples-and-templates)
- [!Code](../guide/05-code-ide.md#new-projects)
