# C and C++

ROSLIN itself is written in C and C++: the window server, libriscos, Declaritive, the Filer and most of the applications on the desktop. ROSLIN's SDK includes the compilers, so a ROSLIN machine can build C and C++ programs by itself, with no network and no other computer. This manual describes C and C++ as ROSLIN provides them: the tools that build, run and debug a program, the two languages, their standard libraries, and the libraries through which a program reaches RISC OS's calls and the desktop.

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. On ROSLIN a C or C++ program is an ordinary 64-bit Linux program, on AArch64 or x86-64, linked statically. It can be a command that runs in a task window, a program that draws in a `!GraphTask` window or in the game pane, a service, or a desktop application with windows, menus and an icon on the icon bar.

## Where this implementation comes from

The compiler is clang 22.1.2, with the linker lld, for the target `aarch64-unknown-linux-musl` or `x86_64-unknown-linux-musl`, whichever the machine is. The C library is musl. The C++ library is LLVM's libc++ 22, with libc++abi and libunwind. ROSLIN's SDK contains all of it at `/roslin/sdk`, together with ROSLIN's own headers and libraries: libriscos, Declaritive, RISC_OSLib, the game pane, and Tk. It also contains make, CMake, ninja, git, the language server clangd, and the debugger's adapter lldb-dap, which `!Code` uses.

C is compiled as C17 with GNU extensions (`-std=gnu17`) unless a program asks for another standard. C++ is compiled as C++23 (`-std=c++23`). Exceptions, run-time type information and threads all work.

The [differences](appendix/05-differences.md) appendix describes how this differs from C on RISC OS and from C on other Linux systems.

## A first program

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

Save it as `hello.c` (the Filer shows it as `hello/c`), drop it on `!Code`'s icon and press Ctrl-F5. Alternatively, type `*CC hello.c` in a task window and then `*hello`. See [getting started](guide/01-getting-started.md).

## How this manual is arranged

### Using C and C++

How to write, build, run and debug programs on ROSLIN.

- [Getting started](guide/01-getting-started.md): what you need, a first program three ways, the examples, the samples and the templates.
- [The SDK](guide/02-the-sdk.md): what is in `/roslin/sdk`, where the headers and libraries are, and what each program does.
- [Building programs](guide/03-building-programs.md): `*CC` and `*C++`, clang itself, the kinds of program and what each is linked with, objects and libraries.
- [Make and CMake](guide/04-make-and-cmake.md): the SDK's make and its Makefiles, GNU make, CMake and ninja.
- [!Code](guide/05-code-ide.md): the IDE's language server, building, running, projects, templates and Git.
- [Debugging](guide/06-debugging.md): the debugger in `!Code`, faults, traces and logs.
- [Tutorial: a desktop application](guide/07-tutorial.md): one program, built up from a window to an application with an icon bar icon, a menu and a document.
- [Shipping an application](guide/08-shipping-an-application.md): the application directory, its files, file types and how to hand it on.
- [!CppIDE](guide/09-cppide.md): a desktop application in C++ whose window you draw, with its code following the window.

### Language reference

C17, and the C++ that everyday programs use, for reading without a network.

- [Program text](language/01-program-text.md): source files, translation units, comments, names, keywords and literals.
- [Types](language/02-types.md): the arithmetic types and their sizes on ROSLIN, conversions, `bool`, `void`.
- [Declarations and storage](language/03-declarations-and-storage.md): scope, linkage, storage duration, qualifiers, `typedef`, initialisers.
- [Expressions and operators](language/04-expressions-and-operators.md): every operator with its precedence, and the rules of evaluation.
- [Statements](language/05-statements.md): blocks, `if`, `switch`, the loops, `break`, `continue`, `goto`, `return`.
- [Functions](language/06-functions.md): definitions, prototypes, arguments, variadic functions, `inline`, function pointers.
- [Pointers, arrays and memory](language/07-pointers-arrays-and-memory.md): addresses, arrays, strings, the heap, lifetimes and undefined behaviour.
- [Structures, unions and enumerations](language/08-structures-unions-and-enumerations.md): layout, padding, bit-fields, flexible arrays.
- [The preprocessor](language/09-the-preprocessor.md): `#include`, macros, conditionals and the predefined names.
- [C++ for C programmers](language/10-cpp-for-c-programmers.md): references, namespaces, overloading, `auto`, lambdas, `constexpr`.
- [C++ classes](language/11-cpp-classes.md): members, constructors, destructors, RAII, copying and moving, inheritance, operators.
- [C++ templates and concepts](language/12-cpp-templates.md): function and class templates, concepts, variadic templates.
- [C++ errors and exceptions](language/13-cpp-errors.md): `throw`, `try`, `noexcept`, `std::expected`, and RISC OS errors.
- [C++ language versions and modules](language/14-cpp-versions-and-modules.md): what C++20 and C++23 add, modules, `import std;`, and what is not there.

### Library reference

The C and C++ standard libraries as the SDK ships them.

- [The C library](library/01-the-c-library.md): musl's headers, and what each declares.
- [C input and output](library/02-c-input-and-output.md): `stdio.h`, streams, files and the `printf` and `scanf` formats.
- [C strings, memory and utilities](library/03-c-strings-memory-and-utilities.md): `string.h`, `stdlib.h`, `ctype.h` and their neighbours.
- [C mathematics and time](library/04-c-mathematics-and-time.md): `math.h`, `time.h`, `errno.h`, `signal.h`, `setjmp.h`, `locale.h`.
- [Linux calls](library/05-linux-calls.md): files, directories, processes, threads, sockets and time through POSIX.
- [The C++ library](library/06-the-cpp-library.md): libc++'s headers, and what is and is not there.
- [C++ strings and text](library/07-cpp-strings-and-text.md): `std::string`, `std::string_view`, `std::format`, `std::print`, streams, `<charconv>`, `<regex>`.
- [C++ containers](library/08-cpp-containers.md): `vector`, `array`, `deque`, `list`, `map`, `set`, the unordered containers, `span`.
- [C++ algorithms and ranges](library/09-cpp-algorithms-and-ranges.md): `<algorithm>`, `<numeric>`, `<ranges>` and the views.
- [C++ utilities](library/10-cpp-utilities.md): smart pointers, `optional`, `variant`, `expected`, `function`, `chrono`, `random`, `filesystem`.
- [C++ concurrency](library/11-cpp-concurrency.md): threads, mutexes, condition variables, atomics, futures.
- [Boost and OpenSSL](library/12-boost-and-openssl.md): the two third-party libraries the SDK includes.

### RISC OS and ROSLIN

How a C or C++ program reaches RISC OS's calls and the desktop on ROSLIN.

- [How a program reaches RISC OS](riscos/01-how-a-program-reaches-riscos.md): libriscos, the SWI layer, the headers and which to choose.
- [Calling SWIs](riscos/02-calling-swis.md): `_swix`, `_swi`, `kernel.h`, registers, blocks and 32-bit addresses.
- [Files, names and types](riscos/03-files-names-and-types.md): `riscos_os.h`, RISC OS names, file types and running files.
- [System variables and commands](riscos/04-system-variables-and-commands.md): reading and setting variables, `*` commands from C.
- [The Wimp from C](riscos/05-the-wimp-from-c.md): `riscos_wimp.h`, ROSLIN's typed calls for windows, menus and redraws.
- [A Wimp task on SWIs](riscos/06-a-wimp-task-on-swis.md): a task written as on RISC OS, with `Wimp_Poll` through `_swix`.
- [Declaritive](riscos/07-declaritive.md): `declaritive.h`, windows described as data, in C and in C++.
- [Declaritive specs](riscos/08-declaritive-specs.md): every node, property, event and menu a spec can have.
- [RISC_OSLib](riscos/09-risc-oslib.md): RISC OS's own C library for desktop programs, on ROSLIN.
- [GraphTask and the game pane](riscos/10-graphtask-and-the-game-pane.md): VDU codes, `riscos_gamepane.h` and `gpcanvas.h`.
- [Other libraries](riscos/11-other-libraries.md): Tk, throwback, task windows, workers, sound, printing and the rest.
- [libroslin and linking](riscos/12-libroslin-and-linking.md): what a desktop program is linked with, and why it is static.

### Appendices

- [Error messages](appendix/01-error-messages.md)
- [Command reference](appendix/02-command-reference.md)
- [Examples on the disc](appendix/03-examples-on-the-disc.md)
- [Limits](appendix/04-limits.md)
- [Differences](appendix/05-differences.md), from RISC OS's C and from other Linux systems

The [glossary](glossary.md) explains the terms of C, C++, RISC OS and ROSLIN that the manual uses.

## Conventions

- Code, names and file paths are shown `like this`.
- Commands typed at ROSLIN's command line start with `*`, as in `*CC`. In a task window, the `*` can be omitted.
- Numbers written with a leading `&` are hexadecimal, as RISC OS writes them, so &FFF is 0xFFF.
- A Linux path such as `/roslin/sdk/examples/hello.c` and a RISC OS name such as `Home.projects.c.hello` name files in two ways. [Files, names and types](riscos/03-files-names-and-types.md) explains both.

## Licence

MIT OR Apache-2.0 (SPDX `MIT OR Apache-2.0`).
