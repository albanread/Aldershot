# Glossary

## A

**Alias.** A system variable `Alias$<name>` that defines a `*` command. `Alias$@RunType_XXX` is the run action of file type &XXX. See [shipping an application](guide/08-shipping-an-application.md#file-types).

**Application directory.** A directory whose name starts with `!`, containing a program and the files it needs, which the Filer shows as one icon and runs through its `!Run` file. See [shipping an application](guide/08-shipping-an-application.md).

**Archive, static library.** A file of objects, `lib<name>.a`, made by `ar`, which the linker searches. See [static libraries](guide/03-building-programs.md#static-libraries).

**Automatic storage.** The storage of a function's variables, which end when their block does. See [storage duration](language/03-declarations-and-storage.md#storage-duration).

## B

**Block.** In RISC OS, an area of memory laid out as 32-bit words that a SWI reads or fills, such as a window definition or a poll block. On ROSLIN an address in one must be below 4 GB. See [32-bit words in blocks](riscos/02-calling-swis.md#32-bit-words-in-blocks).

**Boost.** A collection of C++ libraries, included in the SDK. See [Boost and OpenSSL](library/12-boost-and-openssl.md).

**Build for.** `!Code`'s packaging of a program as a command or an application. See [!Code](guide/05-code-ide.md#build-for).

## C

**Callback.** A function passed to a library to be called later, such as a Declaritive handler. See [pointers to functions](language/06-functions.md#pointers-to-functions).

**Canvas.** A Declaritive node drawn from a list of commands; also the game pane's picture. See [a canvas](riscos/07-declaritive.md#a-canvas).

**clang.** The C and C++ compiler of LLVM, version 22.1.2 in the SDK. See [the SDK](guide/02-the-sdk.md).

**clangd.** The language server that `!Code` runs for C and C++, which provides errors, completion and navigation as you type. See [the language server](guide/05-code-ide.md#the-language-server).

**!Code.** ROSLIN's integrated development environment for C, C++ and Mojo. See [!Code](guide/05-code-ide.md).

**Concept.** In C++, a named requirement on a template's types. See [concepts](language/12-cpp-templates.md#concepts).

**Constructor, destructor.** A C++ class's functions that initialise an object and release what it holds when its lifetime ends. See [C++ classes](language/11-cpp-classes.md#constructors).

## D

**Declaration, definition.** A declaration states what a name is, and a definition creates it. See [declarations and definitions](language/03-declarations-and-storage.md#declarations-and-definitions).

**Declaritive.** ROSLIN's library of windows described as JSON. See [Declaritive](riscos/07-declaritive.md).

**Desktop program.** A program that includes one of ROSLIN's headers, and so is linked with `libroslin.a`. See [what a program is linked with](guide/03-building-programs.md#what-a-program-is-linked-with).

## E

**Event.** In Declaritive, a named occurrence that a handler responds to, such as a click, a change or a tick. In the Wimp, what `Wimp_Poll` returns, identified by its reason code. See [events](riscos/07-declaritive.md#events).

**Exception.** In C++, an error thrown and caught, unwinding the calls between. See [exceptions](language/13-cpp-errors.md#exceptions).

## F

**File descriptor.** The kernel's small integer for an open file, pipe or socket. See [Linux calls](library/05-linux-calls.md#files-and-directories).

**File type.** A number from &000 to &FFF that identifies what a file contains, kept on ROSLIN as a `,xxx` suffix on its Linux name. See [file types](riscos/03-files-names-and-types.md#file-types).

## G

**Game pane.** `!GamePane`'s window, a canvas of indexed colours for a game. See [the game pane](riscos/10-graphtask-and-the-game-pane.md#the-game-pane).

**GraphTask.** `!GraphTask`, which runs a program and draws its VDU codes in a window. See [GraphTask](riscos/10-graphtask-and-the-game-pane.md#graphtask).

## H

**Header.** A file of declarations that source files include. See [source files and translation units](language/01-program-text.md#source-files-and-translation-units).

**Heap.** The memory a program allocates while it runs, with `malloc` or `new`. See [the heap](language/07-pointers-arrays-and-memory.md#the-heap).

## L

**libc++.** LLVM's C++ standard library, version 22 in the SDK. See [the C++ library](library/06-the-cpp-library.md).

**libriscos.** ROSLIN's library that provides a Linux program with RISC OS's calls and the desktop. With Declaritive and the look, it forms `libroslin.a`. See [libroslin and linking](riscos/12-libroslin-and-linking.md).

**Linkage.** Whether a name means the same thing in other translation units. See [linkage](language/03-declarations-and-storage.md#linkage).

**lldb-dap.** LLVM's debugger behind the Debug Adapter Protocol, which `!Code` drives. See [debugging](guide/06-debugging.md).

**lowmem.o.** The start-up object that makes a program 32-bit clean by placing its stack, heap and image below 2 GB. RISC_OSLib's programs are linked with it. See [the 32-bit-clean process](riscos/09-risc-oslib.md#the-32-bit-clean-process).

**LP64.** The model of 64-bit Linux: `int` is 32 bits, and `long` and pointers are 64. See [sizes on ROSLIN](language/02-types.md#sizes-on-roslin).

## M

**Macro.** A name the preprocessor replaces with text. See [macros](language/09-the-preprocessor.md#macros).

**Module.** In C++20, a unit of code imported rather than included. See [modules](language/14-cpp-versions-and-modules.md#modules).

**musl.** The C library linked into every ROSLIN program. See [the C library](library/01-the-c-library.md).

## O

**Obey file.** A text file of `*` commands, type &FEB, obeyed line by line. `!Boot` and `!Run` are Obey files.

**OS unit.** The desktop's unit of length. There are two to a pixel, and y counts upwards.

## P

**Poll word.** A word that makes `wimp_poll` return `WR_POLLWORD` while it is not zero. It is how a thread or a descriptor wakes a desktop program. See [threads in a desktop program](library/11-cpp-concurrency.md#threads-in-a-desktop-program).

**Project.** A folder that `!Code` builds as one program, by its Makefile or by every source in it. See [opening files and projects](guide/05-code-ide.md#opening-files-and-projects).

## R

**RAII.** Resource acquisition is initialisation: a resource is held by an object and released by its destructor. See [RAII](language/11-cpp-classes.md#destructors-and-raii).

**RISC_OSLib.** RISC OS's own C library for desktop programs, included in the SDK. See [RISC_OSLib](riscos/09-risc-oslib.md).

**RISC OS layout.** Sources kept in directories called `c`, `cpp` and `h`, with no extensions. See [the RISC OS layout](guide/03-building-programs.md#the-risc-os-layout).

## S

**SDK.** ROSLIN's toolchain on the machine itself, at `/roslin/sdk`. See [the SDK](guide/02-the-sdk.md).

**Spec.** The JSON text that describes a Declaritive window. See [Declaritive specs](riscos/08-declaritive-specs.md).

**Static program.** One that contains every library it uses, and needs nothing from the disc. See [why programs are static](riscos/12-libroslin-and-linking.md#why-programs-are-static).

**SWI.** A call of RISC OS, by name and number, with registers R0 to R9. On ROSLIN it is handled by libriscos inside the program. See [calling SWIs](riscos/02-calling-swis.md).

**SWI log.** The file in `SWILogs` where a program records each SWI it called that ROSLIN lacks. See [the log of missing SWIs](guide/06-debugging.md#the-log-of-missing-swis).

**System variable.** A named setting of RISC OS, such as `Choices$Write`, kept by `wimpd` for every task. See [system variables](riscos/04-system-variables-and-commands.md#system-variables).

## T

**Task.** A program on the desktop: one that has called `Wimp_Initialise`.

**Task window.** A window with a `*` command line, in which commands and command-line programs run. Ctrl-F12 opens one.

**Template.** In C++, a function or class written for any type. See [C++ templates](language/12-cpp-templates.md). In `!Code`, a starting project. See [new projects](guide/05-code-ide.md#new-projects).

**Throwback.** RISC OS's way of sending a compiler's errors, with their files and lines, to an editor. See [throwback](guide/05-code-ide.md#throwback).

**Translation unit.** A source file with its headers included, which the compiler compiles as one unit. See [source files and translation units](language/01-program-text.md#source-files-and-translation-units).

## U

**Undefined behaviour.** What C leaves undefined for an incorrect program, so anything may happen. See [undefined behaviour](language/07-pointers-arrays-and-memory.md#undefined-behaviour).

## V

**VDU codes.** The byte codes by which BBC BASIC and RISC OS draw: modes, colours, plots and text. See [VDU codes from C](riscos/10-graphtask-and-the-game-pane.md#vdu-codes-from-c).

**View.** In C++, a lazy range that refers to another. See [views](library/09-cpp-algorithms-and-ranges.md#views).

## W

**Wimp.** RISC OS's Window Manager. On ROSLIN it is `wimpd` and libriscos's client. See [the Wimp from C](riscos/05-the-wimp-from-c.md).

**wimpd.** ROSLIN's window server, which every task talks to.
