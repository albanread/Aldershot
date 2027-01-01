# Command reference

This appendix lists the commands a C or C++ programmer uses on ROSLIN, with their syntax and options: ROSLIN's `*` commands that build programs, the SDK's own programs, and the options of clang that are used most.

## ROSLIN's commands

These are `*` commands, which work at a task window's prompt (where the `*` may be omitted), in an Obey file, and from `OS_CLI` or `os_cli()`. Their names are not case sensitive.

### *CC and *C++

```
*CC [<options>] <source>... [-o <program>]
*C++ [<options>] <source>... [-o <program>]
*CXX [<options>] <source>... [-o <program>]
```

Builds a C or C++ program with the SDK's clang, as `!Code` builds one file. See [Building programs](../guide/03-building-programs.md#cc-and-c).

| Option | Meaning |
|---|---|
| `-o <program>` | The program's name; without it, the first source's name without its extension or directory |
| `-c` | Compile to objects, and do not link: `o.<name>` beside `c.<name>` where there is an `o` directory, else `<name>.o` |
| `--desktop`, `--riscos` | Link with ROSLIN's libraries whatever the headers say |
| `-I <dir>`, `-L <dir>`, `-isystem <dir>`, `-iquote <dir>`, `-idirafter <dir>`, `-include <file>` | As clang's; the names may be RISC OS names |
| `-l<name>`, `-D<name>[=<value>]`, `-U<name>`, `-O<n>`, `-std=<std>`, `-W...`, `-g` | As clang's, after `*CC`'s own |

### *Make

```
*Make [-f <makefile>] [-C <directory>] [-n] [-k] [-B] [-s] [-j <n>] [<variable>=<value>]... [<target>]...
```

Runs the SDK's make. See [Make and CMake](../guide/04-make-and-cmake.md).

### *Project

```
*Project list
*Project new <type> <name>
*Project where <type> <name>
*Project sample [<language>/<sample> [<name>]]
```

`list` lists the templates. `new` creates a project from one in `Home.projects.<language>.<name>`. `where` reports where it would be created, or why it cannot be. `sample` lists the samples, or copies one. `-t` produces tab-separated fields, for programs.

### *Git

```
*Git [-C <directory>] <command> [<options>]
```

Runs the SDK's git, which is boxgit, a git over libgit2. It does what `!Code`'s Git menu asks of it (status, changes, history, commit, pull, push, fetch, branches, clone, init). An option it does not have is refused by its name: `init` has `-q`, `--bare` and `-b <branch>`, and `clone` has `-q` and `-b <branch>`.

### Other useful commands

| Command | Does |
|---|---|
| `*TaskWindow` | Opens a task window. Ctrl-F12 does too |
| `*Dir <directory>` | Changes the task window's current directory |
| `*Cat`, `*Ex` | Lists a directory; with details |
| `*Run <file>`, `*<program>` | Runs a program |
| `*Filer_Run <object>` | Runs an object as a double-click does |
| `*Filer_OpenDir <directory>` | Opens a directory display |
| `*Set <variable> <value>`, `*Show <pattern>`, `*Unset <variable>` | System variables |
| `*Obey <file>` | Runs an Obey file |
| `*IconSprites <file>` | Loads sprites into the desktop's pool |
| `*Help <command>` | A command's help |
| `*Commands` | Lists the commands |

## The SDK's programs

The SDK's programs are in `/roslin/sdk/usr/bin`. `clang`, `clang++`, `ld`, `ar` and `ranlib` can be run at the prompt by name. The others are run by their path, or given a name with an alias such as `*Set Alias$cmake /roslin/sdk/usr/bin/cmake %*0`. Inside a Makefile, all of them are found on `PATH`.

| Program | Is |
|---|---|
| `clang`, `cc` | The C compiler and linker |
| `clang++`, `c++` | The C++ compiler and linker |
| `clang-cpp` | The preprocessor alone |
| `ld.lld`, `ld` | The linker |
| `llvm-ar`, `ar` | Creates static libraries: `ar rcs libname.a a.o b.o`; `ar t libname.a` lists one |
| `ranlib`, `llvm-ranlib` | Adds an index to a static library |
| `make` | The SDK's make |
| `gmake` | GNU make 4.4.1 |
| `bash` | GNU bash 5.3 |
| `cmake`, `ctest`, `cpack` | CMake 4.0.3 |
| `ninja`, `gn` | Build tools that CMake and Skia use |
| `git` | boxgit, over libgit2 |
| `throwback <command>...` | Runs a command, and sends the compiler errors in its output to the editor by throwback |
| `clangd` | The C and C++ language server (`!Code` runs it) |
| `lldb-dap`, `lldb-server` | The debugger (`!Code` runs them) |
| `lldb` | The debugger's command line |

## clang's options

| Option | Does |
|---|---|
| `-o <file>` | Names the output |
| `-c` | Compiles to an object, and does not link |
| `-E` | Preprocesses only, to standard output |
| `-S` | Compiles to assembly language |
| `-fsyntax-only` | Checks the source, and produces no output |
| `-x c`, `-x c++`, `-x none` | Takes the files after it as C, as C++, or by their names |
| `-std=<standard>` | `gnu17`, `c17`, `c23`, `c++17`, `c++20`, `c++23` ... |
| `-I <dir>`, `-isystem <dir>` | Adds a directory for `#include`; `-isystem` for headers whose warnings are not wanted |
| `-D<name>[=<value>]`, `-U<name>` | Defines, undefines a macro |
| `-include <file>` | Includes a header before the source |
| `-L <dir>`, `-l<name>` | Searches a directory for libraries; links `lib<name>.a` |
| `-O0`, `-O1`, `-O2`, `-O3`, `-Os`, `-Oz` | Optimisation |
| `-g` | Debugging information |
| `-Wall`, `-Wextra`, `-Wpedantic`, `-Werror`, `-W<name>`, `-Wno-<name>` | Warnings |
| `-march=native` | Uses every instruction of this processor |
| `-fno-exceptions`, `-fno-rtti` | C++ without exceptions, without type information |
| `-fsanitize=undefined` | Checks for undefined behaviour while running, and reports it; with `-fsanitize-trap=undefined`, stops at the first |
| `-fsanitize=address`, `leak`, `thread`, `memory` | Other [sanitizers](../guide/06-debugging.md#the-sanitizers), for a dynamically linked program |
| `-funsigned-char`, `-fsigned-char` | The sign of plain `char` |
| `-MMD -MP` | Writes a `.d` file of each object's headers, for a Makefile to `-include` |
| `-throwback` | ROSLIN's: sends errors to the editor by throwback |
| `-v` | Shows the commands clang runs |
| `--version` | The version |
| `-print-library-module-manifest-path` | Where `libc++.modules.json` is, for `import std;` |
| `--no-default-config --config=<file>` | Other settings in place of the SDK's: `roslin-shared.cfg` for a dynamically linked program |

The environment variable `ROSLIN_DEBUG_BUILD`, when set to anything but `0`, makes the SDK's compilers add `-g -O0` after a compile's own options.

## !Code's environment

| Variable | Effect |
|---|---|
| `ROSLIN_SDK` | Names the SDK |
| `CODE_CC` | The C compiler `!Code` uses |
| `CODE_CLANGD` | The language server for C and C++ |
| `CODE_GIT`, `CODE_LLDB_DAP` | git, and the debugger's adapter |

## See also

- [Building programs](../guide/03-building-programs.md)
- [Error messages](01-error-messages.md)
