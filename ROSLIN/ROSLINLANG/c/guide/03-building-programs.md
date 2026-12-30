# Building programs

A C or C++ program is built in two steps: each source file is *compiled* to an object, and the objects are *linked* with the libraries into a program. clang does both, one after the other, when it is given sources and no `-c`. This chapter describes the `*CC` and `*C++` commands, which build a program as `!Code` builds it, clang used directly, the kinds of program and what each is linked with, objects and static libraries, and RISC OS's layout of sources.

## *CC and *C++

`*CC` builds a C program and `*C++` (also `*CXX`) a C++ program, at a task window's prompt, in an Obey file, or from `OS_CLI`:

```
*CC [<options>] <source>... [-o <program>]
*C++ [<options>] <source>... [-o <program>]
```

Each runs the SDK's `clang` or `clang++` with the same options as `!Code`'s Build of one file, so the program is the same whichever way it is built.

```
*CC hello.c
*CC main.c greet.c -o greet
*C++ -O2 tally.cpp
*CC c.main c.orbit -o planets
```

### The program's name

With no `-o`, the program is named after the first source, as RISC OS's tools name it:

| Source | Program |
|---|---|
| `hello.c` (`hello/c` in the Filer) | `hello`, beside it |
| `c.hello` (the file `c/hello`) | `hello`, beside the `c` directory |
| `tally.cpp`, `cpp.tally` (for `*C++`; also `cc`, `cxx`, `c++`) | `tally` |

A source named any other way needs `-o`. The program is never written over a file named on the line.

### Names on the line

Sources, `-o`, and the values of `-I`, `-L`, `-isystem`, `-iquote`, `-idirafter` and `-include` may be RISC OS names or Linux ones. For example, `Home.projects.c.tally.main/c` and `/home/projects/c/tally/main.c` are the same file. `@` is the current directory and `^` its parent, as the filing commands read them.

### The flags

These are the options `*CC`, `*C++` and `!Code` pass to clang, before the line's own:

| Option | Why |
|---|---|
| `--target=<cpu>-unknown-linux-musl`, `--sysroot=/roslin/sdk` | A program for this machine, from the SDK's headers and libraries |
| `-std=gnu17` (C), `-std=c++23` (C++) | The language standard |
| `-isystem /roslin/sdk/roslin/include`, `-isystem /roslin/sdk/roslin/include/riscosc` | ROSLIN's headers, found with no `-I` |
| `-Wall` | The common warnings |
| `-g -O1` | Debugging information, and light optimisation |
| `-stdlib=libc++` | C++ only: LLVM's C++ library |

The line's options come after these, so they take precedence. For example, `*CC -O2 -std=c11 prog.c` builds with `-O2` and C11. `-c` produces objects and does not link. `-target`, `--target`, `-B` and `--sysroot` are refused, because the target is the SDK's own.

### What a program is linked with

`*CC`, `*C++` and `!Code` read the sources' `#include` lines to decide what kind of program it is:

| Kind | Recognised by | Linked with |
|---|---|---|
| A command | Any other source | The C library; for C++ also libc++, libc++abi and libunwind |
| A desktop program | It includes `declaritive.h`, `decl_app.hpp`, `decl.h`, a `riscos_*` header, `swis.h` or `kernel.h` | `-L/roslin/sdk/roslin/lib -lroslin -lskpdf -lskia -lfreetype2 -lpng -lzlib -lskcms -lc++ -lc++abi -lunwind` |
| A Tk program | It includes `tk.h`, `tcl.h` or `roslin_tk.h` | Tk's libraries (`-ltkroslin -ltk9.1 -ltcl9.1`) and the desktop's, with `roslin/include/tk` on the include path |
| A RISC_OSLib program (C only) | It includes one of RISC_OSLib's headers: `"wimpt.h"`, `"wimp.h"`, `"event.h"`, `"win.h"`, `"baricon.h"`, `"dbox.h"`, `"werr.h"`, `"template.h"`, `"resspr.h"`, `"saveas.h"`, `"xfersend.h"`, `"xferrecv.h"`, `"visdelay.h"`, `"txt.h"`, `"menu.h"`, `"res.h"` or `"msgs.h"` | RISC_OSLib's options, `-no-pie`, `lowmem.o`, `-lrlib` and the desktop's libraries. See [RISC_OSLib](../riscos/09-risc-oslib.md) |

`--desktop` (or `--riscos`) on the line makes a program a desktop program whatever its headers say, for one whose `#include` lines are in another file.

### How the commands run

The compiler runs on the command's own terminal, so its messages appear in the task window and Escape stops it. If the compiler fails, the command fails with `CC: <source> did not compile`, so an Obey file stops there, and the compiler's status is left in `Sys$ReturnCode`. The errors are also thrown back to the desktop's editor, so `!Code` or StrongED lists them if it is running.

## clang itself

The SDK's own programs `clang`, `clang++`, `ld`, `ar` and `ranlib` can be run by name at a task window's prompt. They take Linux names and clang's own options, with nothing added except what their configuration supplies (the target, a static link and the SDK as the system root). Command names are not case sensitive, so `cc` and `c++` typed at the prompt are `*CC` and `*C++`, with their flags. Inside a Makefile, however, `cc` and `c++` are the SDK's programs, as `clang` and `clang++` are.

```
clang -std=c17 -O2 -Wall -Wextra -o wc wc.c
clang++ -std=c++23 -O2 -o calc calc.cpp
```

A desktop program built this way names ROSLIN's headers and libraries itself:

```
clang -O1 -g -Wall -I/roslin/sdk/roslin/include -I/roslin/sdk/roslin/include/riscosc \
    window.c -L/roslin/sdk/roslin/lib -lroslin -lskpdf -lskia -lfreetype2 -lpng -lzlib -lskcms \
    -lc++ -lc++abi -lunwind -o window
```

This is what the templates' Makefiles do. Inside a Makefile, `$(SDK)` is the SDK's directory (see [make](04-make-and-cmake.md#the-sdks-make)).

## Several source files

A program of several files is compiled file by file and linked once. The simplest way is to give every source to one command:

```
*CC main.c greet.c -o greet
```

For more than a few files, compile each to an object with `-c` and link the objects, so that a change to one file recompiles only that one. A Makefile does this for you. `*CC -c main.c` produces `main.o`, and `*CC -c c.main` produces `o.main` when there is an `o` directory beside `c`, as RISC OS's tools do.

Each file sees only what it declares or includes. A function defined in `greet.c` and called from `main.c` is declared in a header, `greet.h`, which both include:

```c
/* greet.h: what greet.c gives the rest of the program */
#ifndef GREET_H
#define GREET_H

void greet(const char *name);

#endif
```

[Declarations and storage](../language/03-declarations-and-storage.md#linkage) explains why.

## Static libraries

A static library is an archive of objects, which the linker searches for the functions a program calls. `ar` (llvm-ar) creates one, and `ranlib` adds the index that the linker reads:

```
clang -c mean.c range.c
ar rcs libstats.a mean.o range.o
clang main.c -L. -lstats -o stats
```

`-lstats` finds `libstats.a` in the directories that `-L` names. A library is searched once, at its position on the line, so a library must follow the objects that call it. The SDK's example `stats` is such a project.

## The RISC OS layout

A project may keep its sources as RISC OS's tools do, with a directory for each kind of file and no extension on the files in it.

| Directory | Holds | Language |
|---|---|---|
| `c` | C sources | C |
| `cpp`, `c++`, `cc`, `cxx` | C++ sources | C++ |
| `h` | Headers | |
| `o` | Objects | |

On ROSLIN the RISC OS name `c.main` is the Linux file `c/main`. The SDK's compilers determine such a source's language from its directory (`-x c` or `-x c++`), and make `#include "orbit.h"` find `h.orbit` (with or without a `,fff` type on its name) by a directory of links in `/tmp/boxtools-h`. A name such as `c.main` or `o.main` on a compiler's line is read as `c/main` or `o/main` when no file has the dotted name. The SDK's make also understands the layout (see [make](04-make-and-cmake.md#the-risc-os-layout-in-a-makefile)).

The SDK's examples `orbits` (with a Makefile as RISC OS's `amu` reads it) and `planets` (no Makefile, C and C++ with Linux files among them) are in this layout.

## Optimisation and debugging

| Option | Effect |
|---|---|
| `-O0` | No optimisation: the code follows the source line by line. The debugger's builds use it |
| `-O1` | Light optimisation: `*CC`'s and `!Code`'s default |
| `-O2` | Full optimisation, for a finished program |
| `-O3` | `-O2` and more aggressive loop work |
| `-Os`, `-Oz` | Optimise for size |
| `-g` | Debugging information: lines, variables and types for the debugger |
| `-march=native` | Use every instruction this processor has. The program may then not run on another machine |

Debugging information makes a program larger on the disc but not slower. A finished program can be built without `-g`.

## Warnings

`-Wall` turns on the warnings that point at likely mistakes. `-Wextra` adds more, `-Wpedantic` warns of anything outside the standard, and `-Werror` makes every warning an error. `-Wno-<name>` turns one off. The desktop templates use `-Wno-int-to-pointer-cast`, because `declaritive.h` reads an event's words as pointers on purpose.

## Language standards

| Option | Language |
|---|---|
| `-std=gnu17` | C17 with GNU extensions: the default of `*CC` and `!Code` |
| `-std=c17`, `-std=c11`, `-std=c99` | Those standards, strictly |
| `-std=c23`, `-std=gnu23` | C23 |
| `-std=c++23` | C++23: the default of `*C++` and `!Code` |
| `-std=c++20`, `-std=c++17`, `-std=c++14`, `-std=c++11` | Earlier C++ |
| `-std=c++2c` | The parts of the next C++ that clang 22 has |

## Linked statically

Every program the SDK builds is static, unless you ask for a dynamic one. The C library, libc++ and ROSLIN's libraries are copied into it, and it needs nothing from the disc to run except the Linux kernel. A program built on one ROSLIN machine therefore runs on every ROSLIN machine with the same processor, whatever is installed there, but a program for AArch64 does not run on x86-64.

ROSLIN's own desktop programs share a library, `libroslin.so.0`, in `/roslin/lib`, but a program built with the SDK does not use it. [libroslin and linking](../riscos/12-libroslin-and-linking.md) explains why, and how a dynamically linked program is made.

## See also

- [Make and CMake](04-make-and-cmake.md)
- [!Code](05-code-ide.md)
- [Command reference](../appendix/02-command-reference.md)
