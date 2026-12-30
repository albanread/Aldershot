# Running ARM32 code

## Introduction and Overview

ROSLIN runs only programs that its build makes from source, but many RISC OS programs exist only as ARM machine code. `runarm32` lets such a program run on ROSLIN unchanged, as an ordinary Linux process and an ordinary Wimp task. `runarm32` itself is built from source.

`runarm32` is a static Linux program that runs one classic 32-bit ARM RISC OS program in its own process. The program can be an Absolute, an AIF image, a Utility, a relocatable module entered as the application, or the rest of an Obey file that libriscos hands over. The ARM instructions run under BOX's ARM container, which translates them to host code with the dynarmic engine. The program's SWIs are passed to the same register layer that RISC OS's own C programs use, so an ARM program gets the same Wimp, files and graphics as any other ROSLIN program.

`runarm32` keeps a private module chain for its process: a private RMA, ARM modules loaded from files, RISC OS 5.30's SharedCLibrary, and the modules that libriscos provides natively. The same sources built for 26-bit code make `runarm26` (see the chapter *Running ARM26 code*).

## Technical details

### Terms

| Term | Meaning |
|---|---|
| Guest | The ARM program and the ARM code it loads |
| Host | `runarm32`'s own native code, and libriscos linked into it |
| Absolute | A file of type &FF8: raw ARM code, loaded and entered at &8000 |
| AIF image | ARM Image Format, also &FF8; its header is ARM code that runs first |
| Utility | A file of type &FFC: transient ARM code run in a block of the RMA in USR mode |
| Relocatable module | A file of type &FFA with RISC OS's module header |
| Slot | The application space, from &8000 to the slot's top |
| Safe point | The return of a SWI, or the bridge's poll after about 500000 ARM instructions without a SWI; callbacks and tickers are entered only there |
| Native module | A RISC OS module whose work libriscos or `runarm32` does |
| Stand-in module | A small header in the RMA holding a native module's title and help, so that OS_Module 18 can return a base address for it |

### How ARM code is started

A program reaches `runarm32` in one of three ways:

- the Filer, or a command line, runs a file of ARM code, and libriscos starts `runarm32 IMAGE`;
- an application's `!Run` file reaches a line that names ARM code, and libriscos hands the rest of the Obey file over (see *The Obey hand-over*);
- a command is given with `runarm32 --cli-hex HEX`.

`RunARM32$RunImage` names the `runarm32` to use. Without it, `runarm32` is found on the `PATH`.

### The Obey hand-over

libriscos obeys an Obey file line by line. In a process with no command-line hook, a line in which any word names a file of ARM code (type &FF8, &FFC or &FFA, and not an ELF file) stops the obeying, and libriscos starts the task:

```
runarm32 --obey FILE OFFSET N ARG1 .. ARGN [--obey ...]
```

with one group for each open Obey file, innermost first. The innermost group starts at the ARM line itself, and each outer group at that file's next line. `runarm32` obeys each group in turn with its command-line hook set, so `RMEnsure`, `RMLoad`, `WimpSlot` and `Run` lines act in its own process. A `Run` of an Absolute or AIF image makes it the application, and the process exits with the application's code. The modules a `!Run` file loads and the image it runs therefore share one process.

```mermaid
sequenceDiagram
    participant F as Filer
    participant O as libriscos
    participant W as wimpd
    participant R as runarm32
    F->>O: obey the application's Run file
    O->>O: obey lines until one names ARM code
    O->>W: start task runarm32 --obey
    W->>R: start the process
    R->>R: RMEnsure, RMLoad, WimpSlot here
    R->>R: Run the image as the application
```

*An application's Run file handed over to runarm32*

### The command line

```
runarm32 IMAGE [ARGS...]
runarm32 --obey FILE OFFSET N ARG1..ARGN [--obey ...]
runarm32 --cli-hex HEX
runarm32 --trace ...
runarm32 --help
```

The first form runs an Absolute or AIF image as the application, with its arguments joined by single spaces into one tail. A file of type &FFC runs as a Utility. `--obey` continues each Obey file from byte `OFFSET` with its `N` arguments. `--cli-hex` decodes a command and runs it with `os_cli()` in this process. `--trace`, which must come first, sends a trace of every SWI to standard output.

The exit status is the application's return code ANDed with &FF. It is 1 when the application ended with an error that no handler took, the image could not be loaded, or an Obey file, command or Utility failed, and 2 with no arguments or bad `--obey` arguments. OS_ExitAndDie exits with R2 ANDed with &FF when R1 is &58454241 ("ABEX").

### Running an image

1. The whole file is read to &8000. A file that cannot be opened, an empty file, a file larger than the slot and an ELF file are refused, the last with `runarm32: <path> is an ELF program, not a RISC OS image: run it as it is`.
2. OS_GetEnv's command line is written at &70001000: the image's name, then each argument. An argument that starts with `/` and names an existing object is replaced by its canonical RISC OS name, such as `HostFS::Home.$.Documents.Letter`.
3. The start time is written at &70001400 as five bytes of centiseconds since 1 January 1900.
4. The image is entered in USR mode with R0 = 0, R12 and R13 = &80000000 and R15 = &8000.
5. It runs until it calls OS_Exit, returns, or ends with an error that no handler takes. An error's text is printed on standard output and the result is 1. Otherwise the exit status is the return code ANDed with &FF.

The slot starts at 16 MB. The environment handlers 1 to 16 are set as RISC OS's command line sets them. `Boot$OSVersion` is set to `530`, and `System$Path` to `$ROSLIN_RES/System/` (default `/roslin/res/System/`), when they are unset or empty.

### The module chain

Modules are loaded into the process's own RMA, a heap at &60000000 of 256 MB. A squeezed module (bit 31 of its initialisation offset set) is restored first. A module's version is read from its help string, as the number after the first tab, or from column 16 when there is no tab. For example, `1.03` is 103.

Loading an ARM module whose title is a native module's succeeds without loading anything (the *shadow policy*), unless the title is on the allowlist: MimeMap, Squash, ZLib, CompressPNG, CompressJPEG, BootCommands, ColourPicker and SharedCLibrary. `RunARM$Shadowable` adds titles to the list. libriscos's native titles include UtilityModule 5.30, FileSwitch 2.92, WindowManager 5.87, SharedCLibrary 6.23, FPEmulator 4.39, Toolbox 1.60, HostFS 2.06, Aemulor 2.36, ArtworksRenderer 2.16 and GDraw 3.12. `RMEnsure` of a native title compares with its RISC OS 5.30 version.

RISC OS 5.30's SharedCLibrary is built into `runarm32`, so ARM programs written in C call it through the SWIs in the chunk &80680. ArtworksRenderer's and GDraw's SWIs are answered natively.

`runarm32` reads these words of a module's header, each an offset from the module's base:

| Offset | Field |
|---|---|
| +&00 | Start code |
| +&04 | Initialisation code (bit 31 marks a squeezed module) |
| +&08 | Finalisation code |
| +&0C | Service call handler |
| +&10 | Title string |
| +&14 | Help string |
| +&18 | Command table |
| +&1C | SWI chunk base number |
| +&20 | SWI handler code |

A module's command is found by name, ignoring case, and a name ending in `.` matches any command that it begins. If bit 8 of the command's information word is set, the tail is GSTransed. The code is entered in SVC mode with R0 the tail and R1 the number of words in it.

### The address map

| Range | Use |
|---|---|
| &00008000 to &0FFFFFFF | Application space, readable and writable up to the slot's top |
| &10000000 to &10FFFFFF | The host's stack |
| &12000000 upwards | `runarm32`'s own image |
| &20000000 to &5FFFFFFF | The host's heap |
| &60000000 to &6FFFFFFF | The RMA |
| &70000000 to &71FFFFFF | The system heap |
| &72000000 to &720FFFFF | The SVC stack, its top at &72100000 |
| &73000000 to &7BFFFFFF | Dynamic areas |
| &7C000000 to &7FFFFFFF | Screen memory |
| &FFE00000 to &FFE0FFFF | The bridge's gateway addresses, never memory |
| &FFFF0000 to &FFFF7FFF | Zero page |

A 32-bit address in the guest is the host address of the same byte, so SWI blocks are passed to libriscos unchanged. The guest can write over `runarm32`'s own memory.

| Address | Content |
|---|---|
| &70000000 | Eight error blocks of 256 bytes, used in turn |
| &70001000 | OS_GetEnv's command line, 1 KB |
| &70001400 | OS_GetEnv's start time |
| &70001800 | OS_ReadSysInfo 9's name string |
| &FFFF0108 | IRQsema |
| &FFFF010C | MetroGnome, set on every SWI |
| &FFFF0FF8 | DomainId |

### The SWIs

`runarm32` answers the SWIs that only make sense for an emulated program, and passes every other SWI to libriscos.

| SWI | Number | On ROSLIN |
|---|---|---|
| OS_GetEnv | &10 | R0 the command line, R1 the slot's top, R2 the start time |
| OS_IntOn, OS_IntOff | &13, &14 | Do nothing |
| OS_Control | &0F | Sets the error, escape and event handlers where not 0; returns the old values |
| OS_SetEnv | &12 | Sets the exit handler, memory limit and exception handlers where not 0 |
| OS_ChangeEnvironment | &40 | Handlers 0 to 16; above 16 gives &1E5 `Bad environment number` |
| OS_ReadDefaultHandler | &55 | R1 = &FFE0F000 + 4n, R2 = R3 = 0 |
| OS_AddCallBack | &54 | Adds a callback to the calling task |
| OS_CallAfter, OS_CallEvery, OS_RemoveTickerEvent | &3B, &3C, &3D | Tickers, at most 32, entered at safe points |
| OS_ReadSysInfo | &58 | Reasons 0 to 9, 12, 14 and 15; 9 gives `RISC OS 5.30 (ROSLIN runarm32)` |
| OS_ExitAndDie | &50 | Removes the module that R3 names, and exits |
| Wimp_StartTask | &400DE | Starts a child `runarm32` |
| Wimp_SlotSize | &400EC | Sets the slot, clamped to 4 KB to &FFF8000 and rounded up to 4 KB |
| OS_PlatformFeatures | &6D | Reason 0: R0 = 1 (changed code must be synchronised), R1 = 0 |
| FPEmulator_Version | &40480 | R0 = 439 |
| OS_SynchroniseCodeAreas | &6E | Invalidates translated code |
| OS_CallASWI, OS_CallASWIR12 | &6F, &71 | Call the SWI in R10 or R12 |
| OS_ValidateAddress | &3A | Clears C when every byte is valid memory |
| OS_ReadDynamicArea, OS_DynamicArea, OS_ChangeDynamicArea | &5C, &66, &2A | Dynamic areas of this process; others go to the modules and then to libriscos. OS_ReadDynamicArea also answers for the module area (1, or &81 for its greatest size too), which is the RMA of this process |
| OS_HeapSort, OS_HeapSort32 | &4F, &7F | libriscos sorts, and `runarm32` calls a comparison routine of the program's own in SVC mode, as RISC OS does |
| OS_Module | &1E | Reasons 0, 1, 2, 4, 5, 6, 7, 8, 9, 13, 18 and 24 |
| OS_ServiceCall | &30 | Passed to this process's ARM modules |
| OS_Claim, OS_AddToVector, OS_Release | &1F, &47, &20 | Recorded; at most 64 claims |
| OS_CallAVector | &34 | Does nothing, except that a call of InsV by a claimant that is being given a key inserts the byte |

The floating-point instructions run on a native FPA emulation. OS_File for an ARM program restores R6, except for reasons 20 to 23, which return the file's type there.

### Dynamic areas

Each dynamic area is reserved at its maximum size and made usable as it grows, in 4 KB pages, with a gap of 64 KB after it. When R1 is -1 the area is given the next number, starting from 256. R3 must be -1, because an area at a given address is refused with `A dynamic area at a given address is not on ROSLIN`. When R5 is -1, the maximum is 64 MB. Handlers are kept but never called. At most 32 areas fit in the 144 MB of addresses.

## The commands

### `*RMEnsure`

**Syntax**

```
*RMEnsure title version [command]
```

**Use**

In a `runarm32` process, this succeeds when the loaded module's version, or a native module's RISC OS 5.30 version, is at least `version`. Otherwise it runs `command`, or reports `Module X not present` or `Module X is too old`.

**Related commands**

`*RMLoad`

### `*RMLoad`

**Syntax**

```
*RMLoad file [tail]
*RMRun file [tail]
*RMKill title
```

**Use**

In a `runarm32` process, `*RMLoad` loads a module into the process's RMA. `*RMRun` also enters it as the application if it has start code. `*RMKill` finalises and removes a loaded module, and does nothing for a native title with no loaded module. `*RMTidy` and `*RMClear` are accepted and do nothing. `*Modules` lists the loaded ARM modules.

**Related commands**

`*RMEnsure`

### `*WimpSlot`

**Syntax**

```
*WimpSlot [-min] N[K|M] [-next N] [-max N]
```

**Use**

In a `runarm32` process, this sets the slot to the first size given by `-min`, `-next` or a bare number. `-max` is read and ignored. `*WimpTask command` starts the command as a task in another `runarm32`.

## Variables

### `RunARM32$RunImage`

**Value**

The path of `runarm32`.

**Use**

Read by libriscos when it puts `runarm32` in front of ARM code. Without it, `runarm32` is found on the `PATH`.

### `RunARM32$Trace`

**Value**

A file name prefix.

**Use**

The trace is appended to `<value>.<pid>`, one file for each process, with a line naming the process and its arguments. A watch thread prints the bridge's program counter samples when no SWI has been made for 5 s. The Linux environment variable `RUNARM32_TRACE` turns the trace on to standard error.

### `RunARM$Shadowable`

**Value**

Module titles, separated by commas or spaces.

**Use**

A Linux environment variable. It holds titles of native modules that ARM modules may replace, which are added to the allowlist.

## Application notes

### Running a RISC OS application from ARM code

An application directory whose `!Run` file loads ARM modules and runs an ARM image needs no change. When it is double-clicked, the Filer obeys `!Run` until the first ARM line and then hands the rest to `runarm32`. The trace shows what the program asked of the system:

```
*Set RunARM32$Trace /tmp/arm
```

then run the application, and read `/tmp/arm.<pid>`.

### Limits

| Limit | Value |
|---|---|
| Slot at start | 16 MB |
| Slot, most | &FFF8000 bytes |
| RMA | 256 MB |
| Modules, stand-ins included | 64 |
| Vector claims | 64 |
| Tickers | 32 |
| Dynamic areas | 32 |
| Command line | 1024 bytes |

### Traps

- Vector claims are recorded. InsV and EventV claimants are called when a key arrives from Wimp_Poll, and no other claimant is ever called. OS_CallAVector does nothing else.
- OS_ServiceCall reaches only this process's ARM modules.
- Callbacks and tickers run only at safe points. A task asleep in Wimp_Poll with null events masked enters no tickers.
- Code that the program loads itself with OS_File or OS_GBPB is not invalidated unless the program calls OS_SynchroniseCodeAreas.
- A fault in native code during a SWI is not recovered, and the process ends.
- `runarm32` runs only on Linux, and needs `vm.mmap_min_addr` to be no more than 32 KB.

See also: M14 of ROSLINSPEC; `docs/RUNARM32.md`; the chapter *Running ARM26 code*.
