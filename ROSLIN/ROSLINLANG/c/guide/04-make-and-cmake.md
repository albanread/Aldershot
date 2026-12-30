# Make and CMake

A program of more than a few files is built by a build tool, which knows which files depend on which and rebuilds only what has changed. ROSLIN's SDK has its own make, which reads Makefiles written for GNU make and is what `!Code` and `*Make` use. It also includes GNU make itself, CMake and ninja, for projects written for them. This chapter describes the SDK's make and how to write a Makefile for each kind of program, then the other tools.

## The SDK's make

`make` is ROSLIN's own program (`/roslin/sdk/usr/bin/make`, also `/roslin/bin/make`). Type `*Make` in a task window (or `make`, because command names are not case sensitive), or press Ctrl-Shift-B in `!Code` for a project with a Makefile.

```
*Make [-f <makefile>] [-C <directory>] [-n] [-k] [-B] [-s] [<variable>=<value>]... [<target>]...
```

| Option | Meaning |
|---|---|
| `-f <makefile>` | Read this Makefile. Without it, make reads the first of `GNUmakefile`, `Makefile`, `makefile`, `Makefile,fe1` and `makefile,fe1` in the directory |
| `-C <directory>` | Change to this directory first |
| `-n` | Print what would be done, and do nothing |
| `-k` | Continue with the other targets after one fails |
| `-B` | Make every target, whether it is up to date or not |
| `-s` | Do not print the recipe lines |
| `-j <n>` | Accepted and ignored, because recipes run one at a time |
| `<variable>=<value>` | Set a variable, overriding the Makefile's own value |

`-f` and `-C` take RISC OS names or Linux ones. A Makefile saved from the desktop has the type &FE1 (Makefile), so its Linux name ends `,fe1`, but make finds it either way.

Every error starts `Make: `, and a failed build ends with status 2. `!Code` recognises a failed build from that status, and marks each compiler error at its line.

### Rules

A Makefile is a list of rules. A rule names a target, what it depends on (its prerequisites), and the recipe that makes it:

```make
greet: main.o greet.o
	$(CC) main.o greet.o -o greet
```

Each recipe line starts with a Tab. A target is rebuilt if it does not exist, if any prerequisite is newer than it, or if `.PHONY` names it. The first target in the Makefile is the one built when none is named.

| Recipe prefix | Meaning |
|---|---|
| `@` | Do not print the line |
| `-` | Continue if the line fails |
| `+` | Run the line even under `-n` |

### Variables

| Form | Meaning |
|---|---|
| `NAME = value` | Expanded each time it is used |
| `NAME := value`, `NAME ::= value` | Expanded once, here |
| `NAME ?= value` | Set only if it is not set already |
| `NAME += value` | Added to the end |
| `override NAME = value` | Takes precedence over the command line |
| `export NAME`, `unexport NAME` | Put in, or keep out of, the recipes' environment |
| `target: NAME = value` | Set for one target and what it makes |

References are `$(NAME)`, `${NAME}` or `$X` for a one-letter name, and `$$` is a dollar sign. `$(SRCS:.c=.o)` and `$(SRCS:%.c=o/%.o)` perform substitution. The automatic variables are:

| Variable | Meaning |
|---|---|
| `$@` | The target |
| `$<` | The first prerequisite |
| `$^` | Every prerequisite, once each |
| `$+` | Every prerequisite, repeats kept |
| `$?` | The prerequisites newer than the target |
| `$*` | The stem a pattern's `%` matched |
| `$(@D)`, `$(@F)`, `$(<D)`, `$(<F)` | The directory and file parts of `$@` and `$<` |

### Built-in variables and rules

| Variable | Value |
|---|---|
| `CC` | `cc`, the SDK's C compiler |
| `CXX` | `clang++` |
| `AR` | `ar` |
| `RM` | `rm -f` |
| `CFLAGS`, `CXXFLAGS`, `CPPFLAGS`, `LDFLAGS`, `LDLIBS` | Empty |
| `MAKE` | This make, with the same `-n`, `-k`, `-B` and `-s` |
| `SDK` | The SDK's directory, such as `/roslin/sdk` |
| `TRIPLE` | The target, such as `aarch64-unknown-linux-musl` |
| `MOJO` | `mojo` |

The built-in rules make an object from a source:

```make
%.o: %.c     ;  $(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@
%.o: %.cpp   ;  $(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@
%.o: %.cc    ;  $(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@
o/%: c/%     ;  $(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@
o/%: cpp/%   ;  $(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@
o/%: c++/%   ;  $(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@
```

A Makefile therefore need only state which objects a program is made of. A target's directory is created if it does not exist.

### Functions

The functions are `subst`, `patsubst`, `strip`, `findstring`, `filter`, `filter-out`, `sort`, `word`, `words`, `wordlist`, `firstword`, `lastword`, `dir`, `notdir`, `suffix`, `basename`, `addsuffix`, `addprefix`, `join`, `wildcard`, `foreach`, `if`, `or`, `and`, `shell`, `error`, `warning` and `info`, as in GNU make. `$(wildcard *.c)` lists the C files of the directory.

### Conditionals and includes

Make supports `ifeq`, `ifneq`, `ifdef`, `ifndef`, `else` and `endif`, `include` and `-include` (no error if the file does not exist), and `.PHONY` and `.DEFAULT_GOAL`.

### What it does not do

The directives `define`, `undefine` and `vpath` are refused with an error, and the functions `call`, `eval`, `value`, `origin` and `file` are not provided. Recipes run one at a time. A Makefile that needs these is built with GNU make, described below.

### Recipes and the shell

A ROSLIN machine has `/bin/sh`, which is busybox's, but the Unix tools are not programs on `PATH`, so make runs a recipe line in one of two ways:

- A line that needs a shell (it has a pipe, a redirection, `&&`, `;`, a quote, a wildcard, a `$` left after make's own expansion, or starts with `cd`, `if`, `for`, `test` and the like) is run by `/bin/sh -c` when the machine has `/bin/sh`.
- Any other line is split into words and run as a program, found on `PATH`. The SDK's `usr/bin` is placed first on `PATH`, so `cc`, `clang++`, `ar` and `make` are the SDK's. Where no program of that name exists, make performs `echo`, `rm` (with `-f` and `-r`), `mkdir` (with `-p`), `touch` and `cp` (of one file) itself.

Therefore keep recipes to one command a line, with no `&&` or `|`, and they will work whether there is a shell or not. A recipe line is a Linux command, not a `*` command, so `*Filer_Run` and the like cannot be used in a Makefile.

### The RISC OS layout in a Makefile

The names `c.main`, `h.orbit` and `o.main` in a rule mean the files `c/main`, `h/orbit` and `o/main`, as RISC OS's `amu` reads them. A suffix rule as `amu` writes it, `.c.o:`, becomes both `o/%: c/%` and `%.o: %.c`. A Makefile written for RISC OS's tools therefore works with few changes:

```make
# planets, in RISC OS's layout: c.main and c.orbit, h.orbit
CFLAGS = -O1 -g -Wall

planets: o.main o.orbit
	$(CC) o.main o.orbit -o planets

o.main: c.main h.orbit
o.orbit: c.orbit h.orbit
```

## Makefiles for each kind of program

These are the forms the templates use. Each has a `run` target, which `!Code`'s Ctrl-F5 runs, and a `clean` target.

### A command

```make
PROG    = tally
SRCS    = $(wildcard *.c)
OBJS    = $(SRCS:.c=.o)
CFLAGS  = -O0 -g -Wall

$(PROG): $(OBJS)
	$(CC) $(LDFLAGS) $(OBJS) -o $@

$(OBJS): $(wildcard *.h)

run: $(PROG)
	./$(PROG)

clean:
	rm -f $(PROG) $(OBJS)

.PHONY: run clean
```

`$(OBJS): $(wildcard *.h)` makes every object depend on every header, so a changed header rebuilds them all, which is simple and safe for a small program. For C++ use `.cpp`, `$(CXX)` and `CXXFLAGS = -std=c++23 -O0 -g -Wall`.

### A desktop application

```make
APP     = !Hello
PROG    = $(APP)/!RunImage
SRCS    = $(wildcard *.c)
CFLAGS  = -O0 -g -Wall -Wno-int-to-pointer-cast -I$(SDK)/roslin/include -I$(SDK)/roslin/include/riscosc
LIBS    = -L$(SDK)/roslin/lib -lroslin -lskpdf -lskia -lfreetype2 -lpng -lzlib -lskcms -lc++ -lc++abi -lunwind

$(PROG): $(SRCS)
	$(CC) $(CFLAGS) $(SRCS) $(LIBS) -o $@

run: $(PROG)
	./$(PROG)

clean:
	rm -f $(PROG)

.PHONY: run clean
```

The program is the application's `!RunImage`. In `!Code`, Ctrl-F5 on a project that contains an application builds it with make and then starts the application as a double-click does, through its `!Boot` and `!Run`, not by `make run`. See [shipping an application](08-shipping-an-application.md).

### A program with a library of its own

```make
CFLAGS = -O1 -g -Wall

stats: main.o libstats.a
	$(CC) main.o -L. -lstats -o stats

libstats.a: mean.o range.o
	$(AR) rcs libstats.a mean.o range.o

run: stats
	./stats

clean:
	rm -f stats main.o mean.o range.o libstats.a

.PHONY: run clean
```

### A program on Boost or OpenSSL

```make
PROG     = fetch
CXXFLAGS = -std=c++23 -O1 -g -Wall
LIBS     = -lboost_program_options -lssl -lcrypto

$(PROG): main.o
	$(CXX) main.o $(LIBS) -o $@
```

## Debug builds

`!Code`'s F5 builds a Makefile project for the debugger by running `make -B` with the environment variable `ROSLIN_DEBUG_BUILD` set, which makes the SDK's compilers add `-g -O0` after the Makefile's own options. The objects stay built that way until the next change rebuilds them. A Makefile needs nothing special for this. The program debugged is the Makefile's first target, if that is a program, or the one named in the project's `.box/code-debug`.

## GNU make

The SDK also has GNU make 4.4.1, as `gmake`, for a Makefile that needs the parts the SDK's make omits: `define`, `call`, `eval` and parallel builds with `-j`. Run it by its path, `/roslin/sdk/usr/bin/gmake`, or give it a name at the prompt with an alias:

```
*Set Alias$gmake /roslin/sdk/usr/bin/gmake %*0
```

GNU make runs every recipe line through its shell, `/bin/sh` unless the Makefile sets `SHELL`. Where the machine has no `/bin/sh`, set it to the SDK's bash:

```make
SHELL := /roslin/sdk/usr/bin/bash
```

The SDK includes bash 5.3 for this. `!Code` and `*Make` use the SDK's own make, not `gmake`.

## CMake and ninja

The SDK includes CMake 4.0.3 (with `ctest` and `cpack`, and its modules in `/roslin/sdk/usr/share/cmake-4.0`) and ninja 1.13.2. Name the compilers and ninja when configuring, so that CMake uses the SDK's whatever `PATH` contains:

```
/roslin/sdk/usr/bin/cmake -S . -B build -G Ninja -DCMAKE_MAKE_PROGRAM=/roslin/sdk/usr/bin/ninja -DCMAKE_C_COMPILER=/roslin/sdk/usr/bin/clang -DCMAKE_CXX_COMPILER=/roslin/sdk/usr/bin/clang++
/roslin/sdk/usr/bin/cmake --build build
```

This is a `CMakeLists.txt` for a small C++ program:

```cmake
cmake_minimum_required(VERSION 3.20)
project(tally CXX)
set(CMAKE_CXX_STANDARD 23)
add_executable(tally main.cpp tally.cpp)
```

Boost is found by `find_package(Boost CONFIG REQUIRED COMPONENTS program_options)` and linked as `Boost::program_options`, from Boost's CMake files in `/roslin/sdk/usr/lib/cmake`. A desktop program adds ROSLIN's headers and libraries:

```cmake
target_include_directories(hello PRIVATE /roslin/sdk/roslin/include /roslin/sdk/roslin/include/riscosc)
target_link_directories(hello PRIVATE /roslin/sdk/roslin/lib)
target_link_libraries(hello PRIVATE roslin skpdf skia freetype2 png zlib skcms c++ c++abi unwind)
```

CMake writes `compile_commands.json` with `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`. Put it (or a link to it) at the project's root, and clangd in `!Code` reads it. `!Code` builds a project by its Makefile, so a CMake project is built from a task window, or through a small Makefile whose targets run CMake.

GNU make, bash, CMake and ninja are included so that ROSLIN can be built on ROSLIN. The everyday tool for your own programs is the SDK's make.

## See also

- [Building programs](03-building-programs.md)
- [!Code](05-code-ide.md)
- [Command reference](../appendix/02-command-reference.md)
