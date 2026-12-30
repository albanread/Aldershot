# Introduction

## About this manual

This is the ROSLIN Programmer's Reference Manual. It describes what ROSLIN provides for a program, and exactly how a program calls it. It is written for a programmer who writes new programs for ROSLIN in C or C++, who brings a program written for RISC OS to ROSLIN, or who writes a language runtime that calls ROSLIN's SWIs.

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. It keeps the Wimp, the RISC OS system calls (SWIs), the file types, the system variables, the `*` commands, sprites, outline fonts and Draw files. Under them is a Linux kernel, and each program is a Linux process.

The manual is written from the code in the ROSLIN repository: the headers in `libriscos/`, the wire protocol in `proto/`, the window server in `wimpd/`, and the rest. Where this manual and the design documents in `ROSLINSPEC/` differ, the code is right, and this manual describes what the code does.

### The five volumes

The manual is in five volumes.

| Volume | Title | What it covers |
|---|---|---|
| 1 | System | What ROSLIN is, its processes, the boot, the program environment, files and names, the `*` commands, the SWI layer and the system SWIs, privilege and cells, shared libraries, building and testing |
| 2 | The Window Manager | wimpd, the Wimp protocol, the libriscos Wimp client, the Wimp SWIs, messages and data transfer, Declaritive, the filer and the desktop's own tasks, interactive help, task windows and throwback, gadgets |
| 3 | Graphics and output | The VDU and graphics SWIs, sprites and fonts, Draw files, the presenter and the display, printing, appearance and themes, GraphTask, the game pane, game controllers and 3D scenes |
| 4 | Sound, networking and services | soundd and the sound calls, the synthesiser and the music service, networking, the keyring, background services and the firewall, the hardware key, power |
| 5 | Applications and languages | The ROSAPPS shell and engines, automation, RISC_OSLib, BBC BASIC, the languages and the tools that build programs, runarm32 and runarm26, web pages and documents, RISC OS applications |

This is Volume 1.

### How each chapter is arranged

Each chapter follows the order of the RISC OS PRMs:

- an *Introduction and Overview*, which explains what the part is for and where it fits;
- *Technical details*, which describe the concepts, data structures, formats and rules;
- the calls, SWIs, requests or messages, each as an entry;
- the `*` commands, each as an entry;
- *Application notes*, where they help, with worked examples and traps.

A chapter that is only about concepts has no entries.

## Conventions

### Entries

Each call, SWI, command, message or request has an *entry*. The entry starts with a heading bar that contains its name and, on the right, its number. Under the heading are labelled parts. The labels used for each kind of entry are these:

| Kind of entry | Labels |
|---|---|
| A C function | Prototype, On entry, On exit, Errors, Threads, Use, Example, Related calls |
| A SWI | On entry, On exit, Interrupts, Processor mode, Re-entrancy, Use, ROSLIN, Related SWIs |
| A `*` command | Syntax, Parameters, Use, Example, Related commands |
| A Wimp message | Message block, Use, Related messages |
| A wire request | Request, Reply, Use, Related requests |
| A protocol line | Syntax, Answer, Use, Example |
| A variable | Value, Use |
| A C type | Definition, Fields, Use |

A label that does not apply to an entry is omitted.

The *ROSLIN* label of a SWI entry describes how the SWI on ROSLIN differs from the same SWI on RISC OS 5, or which part of ROSLIN provides it. RISC OS 5.30 is the release that ROSLIN's behaviour is compared with.

The *Threads* label of a call states whether the call may be made from a thread other than the one that called `wimp_initialise()`. Most of libriscos assumes one thread in each program, and a call's entry states this where it matters.

*Interrupts*, *Processor mode* and *Re-entrancy* are given only where they are meaningful. A program on ROSLIN is an ordinary Linux process that runs in user mode, so it has no interrupts to enable or disable and no supervisor mode to enter.

### Numbers

Numbers in RISC OS's own terms (SWI numbers, file types, error numbers, message numbers, reason codes) are written in hexadecimal with a leading `&`, as RISC OS writes them: `&400C0`, `&FFF`, `&1E6`. Numbers that come from C code (constants in headers, flags, addresses) are written with a leading `0x`: `0x1000`, `0x20000000`. Both forms name the same values, so `FT_TEXT` is `0xFFF` in the header and file type `&FFF` in the text.

### Names

Names from the code (functions, constants, types, files, environment variables) are set in a fixed-pitch font: `ro_file_type()`, `FT_OBEY`, `libriscos/riscos_os.h`, `ROSLIN_HOME`. A function name is written with `()`. A parameter named in running text is set in italic: *path*, *err*.

File names in the repository are given from the repository's root: `libriscos/os.cpp`, `init/roslin-init.cpp`. File names on a running machine are given as Linux paths: `/roslin/bin/wimpd`, `/home/Choices/Boot`. A RISC OS name is given in RISC OS form: `<Obey$Dir>.!RunImage`, `HostFS::Home.$.Documents`.

A `*` command is written with its star: `*Set`, `*Obey`. A SWI is written by its RISC OS name: `OS_File`, `Wimp_Poll`.

### Types

The C interfaces use the types of `<stdint.h>` and `<stddef.h>`. A buffer is passed as a pointer and a size in bytes (`char *out, size_t n`). A call that can fail returns 0 for success, or -1 with the error's text in a buffer the caller supplies (`char *err, size_t n`). A call that returns a path or a file name never truncates it. A result that does not fit in the buffer is returned as the empty string.

A RISC OS error is returned as a pointer to a `_kernel_oserror`, the RISC OS C library's error block, which holds a 32-bit error number followed by a NUL-terminated text of up to 252 bytes. NULL means success.

## What ROSLIN is

ROSLIN provides a program with a desktop inspired by RISC OS, and with RISC OS's calls, on a Linux kernel. Its parts are Linux programs:

- *wimpd*, the window server, which keeps the window stack, reads the keyboard and pointer, routes messages and composes the screen;
- *libriscos*, the library every desktop program links, which contains the Wimp client, the OS layer (files, names, the command line) and the SWI layer;
- the *presenter*, which shows the composed screen on a machine with a GPU;
- *roslin-init*, process 1 of a ROSLIN machine, which mounts the discs, starts the services and the desktop and powers the machine off;
- the *services*: soundd for sound, roslin-netd for the radio, the keyring's keeper, the print queue, the service manager and the mount service.

Chapter *System overview* describes how these fit together.

ROSLIN adds no code to the Linux kernel. It has no emulator for its own programs. A program written in C for ROSLIN is an ordinary Linux program. A program written in C for RISC OS is compiled from its sources and runs as a 32-bit-clean Linux process (chapter *The SWI layer*). A classic ARM program (an Absolute file, a Utility or a module) is run by `runarm32`, which executes its ARM code in a 32-bit-clean process and passes its SWIs to the same SWI layer. A 26-bit program is run by `runarm26`. Volume 5 describes both.

## How ROSLIN differs from RISC OS 5

### What is the same

A program sees the following as they are on RISC OS 5.30:

- the Wimp's calls, events, messages and data transfer protocols, with the same numbers and block layouts;
- the SWIs, by number, with RISC OS's registers and memory blocks, and RISC OS's error numbers and texts;
- RISC OS file types, carried on Linux files, and the RISC OS form of file names;
- system variables, path variables (`X$Path`), aliases (`Alias$Name`) and the run actions of file types (`Alias$@RunType_XXX`);
- application directories, with their `!Boot`, `!Run`, `!RunImage` and `!Sprites` files;
- Obey files and the `*` commands that `!Boot` and `!Run` files use;
- sprites, outline fonts and Draw files, in their RISC OS formats;
- the VDU, OS_Plot and the colour calls, for a program's drawing in its own windows.

### What is different

The differences that matter to a programmer are these.

| RISC OS 5 | ROSLIN |
|---|---|
| Every task runs in one address space, swapped in and out by the Wimp | Each task is a separate Linux process with its own memory |
| Tasks are co-operative: one task runs until it calls Wimp_Poll | Linux schedules every process pre-emptively. A task that computes for a long time does not hold up any other task |
| A fault in one program can take down the machine | A fault ends only the program that caused it |
| Modules extend the operating system, and the RMA holds their workspace | There are no modules and no RMA. A SWI is answered inside the calling program by libriscos. `*RMEnsure`, `*RMLoad` and `*RMRun` are accepted and ignored |
| SWIs enter the kernel through the SWI instruction | No SWI reaches the kernel. libriscos finds the SWI in a table and calls a C handler in the program's own process |
| The Wimp draws everything on one screen | A task draws its windows' work areas into its own shared memory. wimpd draws the furniture and composes the screen |
| System variables are held in the kernel | System variables are held in wimpd and are the same for every task |
| Files are stored on FileCore discs | Files are Linux files. A type is carried as a `,xxx` suffix on the Linux name, or inferred from the name |
| CMOS RAM holds the configuration | There is no CMOS. OS_Byte 161 reads 0 except where a ROSLIN setting supplies a bit |
| The machine has one user and no login | The same. The machine starts into the desktop, and the desktop's programs all run as one Linux user |

Two consequences follow for a program written for RISC OS:

- A program keeps its RISC OS calls and memory layouts. A RISC OS C program that keeps addresses in `int`s runs in a 32-bit-clean process, in which every address it can hold lies below 2 GB.
- State that RISC OS keeps in the operating system on behalf of every program, such as a module's workspace or a dynamic area, is kept by libriscos inside the program. It is not shared with other programs.

When wimpd ends, every task finds that its connection has closed and ends with exit status 71 (`WIMP_EXIT_DESKTOP_GONE`), unless it has asked to be notified instead. Volume 2 describes this.

## Where to start

- A new C program for the desktop: chapter *System overview* of this volume, then Volume 2.
- A RISC OS C program to be built for ROSLIN: chapters *The SWI layer* and *System SWIs* of this volume, then Volume 2 for the Wimp SWIs and Volume 3 for the graphics SWIs.
- The program's files, names and commands: chapters *The program environment* and *Commands*.
- Building and testing a program: chapter *Building and testing*.
