# Getting started

This chapter shows what you need to write and run a C or C++ program on ROSLIN, and takes you from an empty file to a running program in each of the three ways ROSLIN offers: the `!Code` IDE, the `*CC` and `*C++` commands in a task window, and a Makefile. It ends with the example programs, samples and templates that every ROSLIN machine carries.

## What you need

C and C++ programs are compiled, not interpreted. Everything a program is built with is in ROSLIN's SDK, which is part of the system:

| In the SDK, `/roslin/sdk` | What it is |
|---|---|
| `usr/bin/clang`, `clang++`, `cc`, `c++` | The C and C++ compilers, clang 22.1.2, which also link |
| `usr/bin/make` | ROSLIN's make, which reads Makefiles written for GNU make |
| `usr/include`, `usr/lib` | The C library (musl), the C++ library (libc++), Linux's headers, Boost and OpenSSL |
| `roslin/include`, `roslin/lib` | ROSLIN's own headers and libraries: libriscos, Declaritive, the game pane, Tk |
| `roslin/rlib` | RISC_OSLib, RISC OS's C library for desktop programs |
| `usr/bin/clangd` | The language server that `!Code` uses for errors and completion as you type |
| `usr/bin/lldb-dap` | The debugger that `!Code` drives |
| `examples` | One small program of each kind |

The SDK is found at `/roslin/sdk`, or at the place named by the system variable `ROSLIN$SDK` or the environment variable `ROSLIN_SDK`. [The SDK](02-the-sdk.md) describes all of it.

No network is needed for any of this. The compilers, the libraries, the headers, this manual and the example programs are all on the machine.

## C and C++ source files

A C source file is a text file whose Linux name ends `.c`. A C++ source ends `.cpp`, `.cc`, `.cxx` or `.c++`, and a header ends `.h` (C++ headers may end `.hpp`). The Filer shows `hello.c` as `hello/c`, because RISC OS uses the full stop to separate the parts of a name and shows a Linux file's dot as `/`. Such files are Text files (&FFF), so a double-click opens them in a text editor. To open one in `!Code`, drop it on `!Code`'s icon.

A source may also be kept in RISC OS's own layout: C files in a directory called `c`, C++ files in one called `cpp` (or `c++`, `cc`, `cxx`), headers in one called `h`, each with no extension. `c.main` is then the C source `main`, and `#include "orbit.h"` finds `h.orbit`. `!Code`, `*CC`, `*C++`, the SDK's compilers and its make all understand this layout, and a project may mix both. See [the RISC OS layout](03-building-programs.md#the-risc-os-layout).

## Your first program

Every program has a function called `main`, where it starts. Create a file `hello.c` with this text:

```c
#include <stdio.h>

int main(void)
{
    printf("Hello from C\n");
    for (int i = 1; i <= 5; i++)
        printf("%d squared is %d\n", i, i * i);
    return 0;
}
```

### Running it from !Code

1. Drop `hello.c` on `!Code`'s icon (on the icon bar once `!Code` is running, or in the Editors folder of Apps). It opens in a tab, coloured as C. `!Code` starts clangd, which checks the program as you type.
2. Press Ctrl-F5.
3. `!Code` saves the file, compiles it and links it into a program called `hello` beside the source, then runs it. The output appears in the Output tab.

If the program has an error, the compiler's messages appear in the Output tab, the line is marked in the margin, and F8 moves to each error in turn. See [!Code](05-code-ide.md).

### Running it from the command line

1. Open a task window: press Ctrl-F12, or type `*TaskWindow`.
2. Go to the directory that contains the file, for example `*Dir Home.Documents`.
3. Compile it: `*CC hello.c` (or, in RISC OS's form, `*CC hello/c`). The program `hello` is written beside the source.
4. Run it: `*hello`, or `*Run hello`.

For C++, use `*C++` in the same way. For example, `*C++ sum.cpp` creates `sum`. `-o <program>` names the program. See [building programs](03-building-programs.md).

### Building it with make

For a program of more than one file, write a Makefile. In the same directory as `hello.c`, create a file `Makefile` with this text (the lines under each rule start with a Tab):

```make
hello: hello.c
	$(CC) -O1 -g -Wall hello.c -o hello

run: hello
	./hello
```

Then type `*Make` in a task window to build it, and `*Make run` to build it and run it. In `!Code`, a directory with a Makefile is a project, in which Ctrl-Shift-B runs `make` and Ctrl-F5 runs `make run`. See [make and CMake](04-make-and-cmake.md).

## A C++ program

C++ is built the same way, by `clang++` (`*C++`, or `$(CXX)` in a Makefile), and runs the same way:

```cpp
#include <print>
#include <string>
#include <vector>

int main()
{
    std::vector<std::string> names{"Ada", "Brian", "Dennis"};
    for (const auto &n : names)
        std::println("Hello, {}", n);
    std::println("{} names", names.size());
}
```

Save it as `greet.cpp` and press Ctrl-F5 in `!Code`, or type `*C++ greet.cpp` and then `*greet`.

## What a program can do

A C or C++ program on ROSLIN is an ordinary Linux program, so the whole of the C and C++ standard libraries and the Linux calls of POSIX are available to it. Through ROSLIN's libraries it can also:

- print text, which a task window or `!Code`'s Output tab shows;
- read and write files by Linux paths, with the standard library, or by RISC OS names and file types, with [`riscos_os.h`](../riscos/03-files-names-and-types.md);
- call RISC OS's SWIs, with [`_swix`](../riscos/02-calling-swis.md), as a program written for RISC OS does;
- be a desktop application, with windows, menus and an icon bar icon, through [Declaritive](../riscos/07-declaritive.md), [the Wimp's typed calls](../riscos/05-the-wimp-from-c.md), [the Wimp's SWIs](../riscos/06-a-wimp-task-on-swis.md) or [RISC_OSLib](../riscos/09-risc-oslib.md);
- draw as BBC BASIC draws, with VDU codes, in a `!GraphTask` window, or draw a game in `!GamePane`, as described in [GraphTask and the game pane](../riscos/10-graphtask-and-the-game-pane.md);
- be a service that the service manager starts, with sockets, as described in [Other libraries](../riscos/11-other-libraries.md#services).

Programming for ROSLIN, the first book on this shelf, describes each kind of program and the place where it runs, in every language.

## The examples, samples and templates

Every ROSLIN machine carries three sets of C and C++ programs to read, build and change:

| Set | Where | What it is |
|---|---|---|
| The SDK's examples | `/roslin/sdk/examples` | One small program of each kind: a command, a C++ program, a Declaritive window, a VDU program, a game pane program, a RISC_OSLib program, Makefile projects, programs in RISC OS's layout |
| The samples | `Home.Documents.Samples.Languages.c` and `.cpp`, and `/roslin/share/samples` | Whole programs: commands, desktop applications, games and 3D views |
| The templates | `!Code`'s New project, or `*Project new <type> <name>` | The smallest start for each kind of program: `c-cli`, `c-wimp`, `c-graphtask`, `c-gamepane`, `cpp-cli`, `cpp-wimp`, `cpp-glazier`, `cpp-graphtask`, `cpp-gamepane`, `cpp-boost-cli`, `cpp-service` |

The SDK's examples are kept clean, because `!Code` builds one of a single file into its own folder in `/tmp` rather than beside it. Copy one that is a project to your Home before you build it. To change a sample, make your own copy with `!Code`'s New from sample, which places it in `Home.projects.c` or `Home.projects.cpp`. A new project from a template is created in the same place:

```
*Project new c-cli tally
```

creates `Home.projects.c.tally` with `main.c`, `greet.c`, `greet.h` and a Makefile. [Examples on the disc](../appendix/03-examples-on-the-disc.md) lists every one.

## See also

- [The SDK](02-the-sdk.md)
- [Building programs](03-building-programs.md)
- [!Code](05-code-ide.md)
- [Tutorial: a desktop application](07-tutorial.md)
