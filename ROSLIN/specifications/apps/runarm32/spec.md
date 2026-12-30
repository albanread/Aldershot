# runarm32: specification

runarm32 runs one classic 32-bit ARM RISC OS program in a Linux process
of its own: an Absolute, an AIF image, a Utility, a module entered as the
application, or the rest of an Obey file that libriscos hands over. The
program's instructions run under BOX's ARM container (the dynarmic engine
and the bridge); its SWIs go to runarm32's kernel layer, its private
module chain, or libriscos's register layer. This document states what
runarm32 shall do, in EARS (section 3.1), one behaviour to a requirement.

It sits under [M14, runarm32](../../../ROSLINSPEC/minor/M14-runarm32.md),
which is the design and states the requirements at a higher level
(M14-Rnn). docs/RUNARM32.md is the longer
account. Every requirement here refines one of M14's, and says which, or
covers a behaviour M14 describes without a requirement.

The same sources built with `-DRUNARM_ARM26` make runarm26, whose own
requirements are in [arm26/spec.md](arm26/spec.md). Everything here holds
for runarm26 too, except where that document says otherwise.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the process: start, map, loader, kernel-layer SWIs, dynamic areas, tickers, the bridge's callbacks, faults, the trace | `apps/runarm32/runarm32.c` |
| the module chain: RMA, modules, the shadow policy, SharedCLibrary, OS_Module, services, vectors, InsV, Utilities, the CLI hook | `apps/runarm32/modules.c` |
| the shared map and functions | `apps/runarm32/runarm32.h` |
| native ArtworksRenderer and GDraw | `apps/runarm32/awrender.c`, `apps/runarm32/gdraw.c`, `apps/runarm32/aa.h` |
| ABI's error box, answered by the Wimp's | `apps/runarm32/abibox.c` |
| squeezed modules | `apps/runarm32/unsqueeze.c` |
| the FPA's packed decimal | `apps/runarm32/fpshim.c` |
| the build | `Makefile`, the `out/%/runarm32` rule |

Out of scope: BOX's ARM container itself (`armrun.cpp`, `bridge.c`,
`fpa.c`, dynarmic), which is compiled in as it is; libriscos's decision
that a file is ARM code and its hand-over of Obey files
([K04](../../../ROSLINSPEC/key/K04-libriscos-os.md) 8.4, 8.8); the register
layer that answers the SWIs passed on
([K05](../../../ROSLINSPEC/key/K05-swi-layer.md)); and the drawing in the
native renderers beyond the requirements of section 5.12.

## 2. Terms

M14 1 defines guest, host, Absolute, AIF image, Utility, relocatable
module, RMA, slot, USR and SVC modes, ARM container, SharedCLibrary,
bridge, calls-only task, gateway address, safe point, native module,
stand-in module, shadow policy, hand-over, ticker and modsqz. This
document adds:

| term | meaning |
|---|---|
| the kernel layer | `on_swi()`'s own answers (M14 5.2) |
| a real module | a module in the chain that is not a stand-in |
| a 26-bit sign | `--26bit`, an AIF header whose address-mode word is 26, a module with no flags word or with bit 0 clear, or `AemuExecute` |
| the hand-over to runarm26 | `execv()` of `runarm26` beside runarm32's own executable |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is runarm32 unless a requirement names another.

### 3.2 Numbers and traces

A requirement is numbered `R32-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the M14 requirement it refines, or "M14 n.n" for the section
that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R01 | each application is a Linux process of its own |
| HLD-R02 | no memory is writable by two processes outside the shared state |
| HLD-R04 | a fault ends that program and no other |
| HLD-R13 | system variables are wimpd's, the same for every task |
| HLD-R14 | the register layer translates RISC OS blocks |
| HLD-R15 | a RISC OS program runs in a 32-bit-clean process |
| HLD-R26 | a file's type is carried in its Linux name |
| HLD-R27 | static musl builds for `aarch64` and `x86_64` |

## 5. Requirements

### 5.1 Start and arguments

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R01 | U | runarm32 shall run exactly one guest application in each process, on `lowmem.c`'s program thread. | M14-R01 |
| R32-R02 | E | When the Linux environment variable `RUNARM32_TRACE` is set, even to an empty value, runarm32 shall turn on the trace to standard error without starting the watch thread. | M14 6.4 |
| R32-R03 | E | When `argv[1]` is `--trace`, runarm32 shall turn on the trace, send standard error to standard output, drop the option and start the watch thread. | M14 3.1 |
| R32-R04 | E | When the next argument is `--dir DIR`, runarm32 shall make DIR the current directory and drop both arguments; if DIR cannot be entered, it shall say so on standard error and go on. | M14 3.1 |
| R32-R05 | E | When it is given no arguments, runarm32 shall print its usage on standard error and exit with 2. | M14 5.1 |
| R32-R06 | E | When `argv[1]` is `--help`, runarm32 shall print its usage on standard error and exit with 0. | M14 5.1 |
| R32-R07 | S | While the trace is off and the system variable `RunARM32$Trace` is set and not empty, runarm32 shall append the trace to the file `<value>.<pid>`, line-buffered, beginning with a line that names the process and its arguments, and shall start the watch thread. | M14 6.4 |
| R32-R08 | U | runarm32 shall install its fault report for SIGSEGV, SIGBUS, SIGILL, SIGFPE and SIGABRT before it maps the guest's memory. | M14 3.1 |
| R32-R09 | U | runarm32 shall set the code of environment handlers 1 to 16 to the command line's gateway addresses before any guest code runs. | M14 3.1 |
| R32-R10 | E | When `Boot$OSVersion` is unset or empty, runarm32 shall set it to `530`. | M14-R23 |
| R32-R11 | E | When `System$Path` is unset or empty, runarm32 shall set it to `<home>/System/,` (only where `$ROSLIN_HOME/System` is a directory) followed by `$ROSLIN_RES/System/`, or `/roslin/res/System/` without `ROSLIN_RES`. | M14-R23 |
| R32-R12 | U | runarm32 shall leave every other system variable as it finds it at start. | HLD-R13 |
| R32-R13 | U | runarm32 shall create the calls-only task, make the RMA and set its CLI hook before it runs any guest code. | M14 3.1 |
| R32-R14 | X | If the RMA cannot be made, then runarm32 shall write `runarm32: the RMA could not be made` to standard error. | M14 3.1 |
| R32-R15 | U | runarm32 shall choose its work from the first remaining argument: `--cli-hex`, `--obey`, a file of type &FFC, or otherwise an image to run as the application. | M14 3.1 |
| R32-R16 | X | If an `--obey` group is incomplete, or its argument count is negative or runs past the arguments, then runarm32 shall write `runarm32: --obey: bad arguments` to standard error and exit with 2. | M14 5.1 |
| R32-R17 | U | runarm32 shall join the arguments after `IMAGE` with single spaces into one tail of at most 1024 bytes. | M14 7.2 |
| R32-R18 | E | When `IMAGE` is a file of type &FFC, runarm32 shall run it as a Utility through its CLI hook as `Run IMAGE TAIL`, print any error on standard output, and exit with 1 if it failed and 0 otherwise. | M14 5.1 |

### 5.2 The memory map

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R20 | U | runarm32 shall map the guest's memory at the addresses the guest uses, so that a guest address is the host address of the same byte. | M14-R02 |
| R32-R21 | U | runarm32 shall map every guest region with `MAP_FIXED_NOREPLACE` and `MAP_NORESERVE`. | M14-R03 |
| R32-R22 | X | If a region cannot be mapped at its address, then runarm32 shall write `runarm32: &ADDR (N bytes) could not be mapped: <reason>` to standard error and exit with 1. | M14-R03 |
| R32-R23 | U | runarm32 shall reserve application space from &8000 to &10000000 with no access, and make it readable and writable from &8000 to the slot's top only. | M14 6.1 |
| R32-R24 | U | runarm32 shall start the slot at 16 MB. | M14 7.2 |
| R32-R25 | U | runarm32 shall map the RMA (&60000000, 256 MB), the system heap (&70000000, 32 MB), the SVC stack (&72000000, 1 MB), zero page (&FFFF0000, 32 KB) and screen memory (&7C000000, 64 MB) readable and writable. | M14 6.1 |
| R32-R26 | U | runarm32 shall give libriscos the screen memory with `swix_screen_memory()`. | M14 5.6 |
| R32-R27 | U | runarm32 shall link its own image at &12000000, so that its code and data lie below 2 GB. | HLD-R15 |
| R32-R28 | E | When the slot is set to a size, runarm32 shall round its top up to 4 KB, make the host's pages up to the new top readable and writable and those above it inaccessible. | M14 3.4 |
| R32-R29 | X | If a new slot's top is not above &8000 or is above &10000000, or its pages cannot be changed, then runarm32 shall leave the slot as it was. | M14 3.4 |
| R32-R30 | U | `on_valid()` shall accept an address range only when it lies wholly inside the slot, the RMA, the system heap, the SVC stack, zero page, an existing dynamic area or screen memory. | M14 6.1 |
| R32-R31 | U | runarm32 shall keep its fixed places in the system heap: eight error blocks at &70000000, the command line at &70001000, the start time at &70001400, OS_ReadSysInfo 9's name at &70001800, and the cut name at &70002000. | M14 6.2 |

### 5.3 Running an image

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R35 | U | runarm32 shall read the whole image to &8000. | M14-R04 |
| R32-R36 | X | If the image cannot be opened, is empty, or is larger than the slot, then runarm32 shall write `runarm32: <path>: <reason>` to standard error and exit with 1. | M14 3.2 |
| R32-R37 | X | If the image's first four bytes are the ELF magic, then runarm32 shall refuse it with `runarm32: <path> is an ELF program, not a RISC OS image: run it as it is` and exit with 1. | M14-R05 |
| R32-R38 | U | runarm32 shall write OS_GetEnv's command line, of at most 1024 bytes, as the image's name followed by each argument. | M14 3.2 |
| R32-R39 | U | runarm32 shall replace an argument that starts with `/` and is the Linux path of an existing object by its canonical RISC OS name. | M14-R06 |
| R32-R40 | U | runarm32 shall keep the quotes of a quoted argument that holds a space. | M14 3.2 |
| R32-R41 | U | runarm32 shall write the start time as five bytes of centiseconds since 1 January 1900, from `CLOCK_REALTIME`. | M14 3.2 |
| R32-R42 | U | runarm32 shall invalidate the engine's translations over the slot before it enters the image. | M14 3.2 |
| R32-R43 | U | runarm32 shall enter the image at &8000 in USR mode, on an ARM task of its own, with every register 0 but R12 and R13, which are &80000000. | M14-R04 |
| R32-R44 | U | runarm32 shall run an AIF image as ARM code from its first word, with no special handling. | M14 3.2 |
| R32-R45 | E | When the application ends with an error that no handler takes, runarm32 shall print the error's text on standard output and exit with 1. | M14-R20 |
| R32-R46 | E | When the application ends otherwise, runarm32 shall exit with its return code ANDed with &FF. | M14-R20 |
| R32-R47 | E | When OS_ExitAndDie is called, runarm32 shall remove the module that R3 names, if any, flush standard output, and exit with R2 ANDed with &FF when R1 is &58454241 ("ABEX"), and with 0 otherwise. | M14 5.1 |
| R32-R48 | X | If the engine cannot create the application's task, then runarm32 shall write `runarm32: the engine could not start` to standard error and exit with 1. | M14 7.1 |

### 5.4 SWI dispatch

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R50 | U | runarm32 shall try each SWI first in its kernel layer, then in the native renderers, then in the loaded modules' SWI chunks and SharedCLibrary, and last in libriscos's register layer. | M14-R07 |
| R32-R51 | U | runarm32 shall clear V on entry to every SWI. | M14 3.3 |
| R32-R52 | E | When a SWI is made in a privileged mode with R13 above the SVC stack's base and not above the SVC stack pointer, runarm32 shall move the SVC stack pointer for nested privileged code to `(R13 - 16) & ~7` for the length of the SWI. | M14 3.3 |
| R32-R53 | U | runarm32 shall make the calling task current for the length of a SWI, and restore the task and the SVC stack pointer after it. | M14 7.3 |
| R32-R54 | U | runarm32 shall set MetroGnome at &FFFF010C on every SWI, from the same clock as libriscos's OS_ReadMonotonicTime. | M14 3.3 |
| R32-R55 | U | runarm32 shall pass a SWI to libriscos as `swix_regs32(n \| &20000)` with R0 to R9, and copy R0 to R9 back only on success. | M14 3.3 |
| R32-R56 | E | When libriscos sets `swix_carry_now` to 0 or more for a SWI, runarm32 shall set C from it; otherwise it shall leave C as it was. | M14 3.3 |
| R32-R57 | U | runarm32 shall return every error from libriscos in the next of eight 256-byte error buffers in the system heap, used in turn, with its text cut to 251 characters and R0 pointing at it and V set. | M14-R08 |
| R32-R58 | E | When OS_ReadVarVal returns an error, runarm32 shall also set R2 to 0. | M14 3.3 |
| R32-R59 | E | When OS_File, or OS_Find with R0 not 0, is given a name that holds a space before any control character, runarm32 shall give libriscos the name cut at the space, in its own buffer, and restore R1 afterwards. | M14 3.3 |
| R32-R60 | U | For OS_File, runarm32 shall give the program back the R6 it gave, except for reasons 20 to 23. | M14-R26 |
| R32-R61 | E | When OS_CallASWI or OS_CallASWIR12 is called, runarm32 shall dispatch the SWI in R10 or R12 as if it had been made directly. | M14 3.3 |
| R32-R62 | X | If OS_CallASWI or OS_CallASWIR12 is asked to call either of them, then runarm32 shall give error &1E6 `SWI not known`. | M14 7.1 |
| R32-R63 | U | runarm32 shall answer OS_GetEnv, OS_IntOn, OS_IntOff, OS_Control, OS_SetEnv, OS_ChangeEnvironment, OS_ReadDefaultHandler, OS_AddCallBack, OS_CallAfter, OS_CallEvery, OS_RemoveTickerEvent, OS_ReadSysInfo, OS_ExitAndDie, Wimp_StartTask, Wimp_SlotSize, OS_PlatformFeatures, FPEmulator_Version, OS_SynchroniseCodeAreas through OS_CallASWI, OS_ValidateAddress, the dynamic-area SWIs, OS_Byte 13 and 14, OS_Module, OS_ServiceCall and the vector SWIs as M14 5.2 says. | M14 5.2 |
| R32-R64 | U | runarm32 shall answer OS_ReadSysInfo reasons 0 to 9, 12, 14 and 15 as M14 5.2's table says, and give &1EC `Unknown OS_ReadSysInfo call` for any other. | M14 5.2 |
| R32-R65 | E | When Wimp_SlotSize is given a non-negative R0, runarm32 shall set the slot to R0 clamped to at least 4 KB and at most &FFF8000; it shall return the slot's size in R0, the next slot (640 KB at first) in R1 and the space above the slot's top in R2. | M14 5.2 |
| R32-R66 | U | runarm32 shall answer OS_PlatformFeatures 0 with R0 = 1 and R1 = 0, and give &1E6 for every other reason. | M14 5.2 |
| R32-R67 | E | When OS_ValidateAddress is called, runarm32 shall clear C only when every byte from R0 up to R1 lies in memory that `on_valid()` accepts, and set C otherwise, and when R1 is below R0. | M14 5.2 |
| R32-R68 | E | When OS_SynchroniseCodeAreas comes through OS_CallASWI, runarm32 shall invalidate translations over all memory, or over R1 to R2 inclusive when bit 0 of R0 is set. | M14 5.2 |
| R32-R69 | E | When the guest calls Wimp_Poll or Wimp_PollIdle and returns a key (event 8) while a module claims InsV, runarm32 shall put the key through the InsV and EventV claimants as the kernel would, and keep the bytes they leave for buffer 0. | M14 5.2 |
| R32-R192 | E | When OS_HeapSort or OS_HeapSort32 is given a comparison routine of the program's own, runarm32 shall enter it in SVC mode with the two words in R0 and R1 and its workspace in R12, and sort by the flags it returns. | M14-R27 |
| R32-R193 | E | When OS_SpriteOp 60 or 61 has moved output, runarm32 shall send the loaded modules Service_SwitchingOutputToSprite (&72) with the output's state in R2 to R5. | M14 5.2 |
| R32-R194 | E | When a SWI has plotted into a sprite, runarm32 shall have the result in the sprite's memory before the SWI returns. | M14 5.2 |
| R32-R195 | E | When runarm32 itself refuses a SWI that it does not answer, it shall add the call to the program's SWI log, under the program's own name. | K05 |

### 5.5 Callbacks, tickers and handlers

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R70 | U | runarm32 shall enter callbacks and due tickers only at safe points: the return of a SWI and the bridge's poll. | M14-R09 |
| R32-R71 | U | runarm32 shall never enter a ticker on the calls-only task, nor on a task that is not the current one. | M14-R09 |
| R32-R72 | E | When OS_AddCallBack is called, runarm32 shall add R0 with R1 as its R12 to the calling task's callbacks. | M14 3.4 |
| R32-R73 | E | When OS_CallAfter is called, runarm32 shall add a ticker for R1 with R2 as its R12, due once R0 centiseconds from now. | M14 3.4 |
| R32-R74 | E | When OS_CallEvery is called, runarm32 shall add a ticker for R1 with R2 as its R12 that is first due R0 + 1 centiseconds from now and then every R0 + 1 centiseconds. | M14 3.4 |
| R32-R75 | X | If 32 tickers are already held, then runarm32 shall refuse another with &1E1 `No room for another ticker event`. | M14-R10 |
| R32-R76 | E | When OS_RemoveTickerEvent is called, runarm32 shall remove every ticker whose code is R0 and whose R12 is R1. | M14 3.4 |
| R32-R77 | U | runarm32 shall time tickers and MetroGnome in centiseconds from `CLOCK_MONOTONIC`. | M14 7.2 |
| R32-R78 | E | When OS_ChangeEnvironment sets handler 1 to 16, runarm32 shall replace each of code, R12 and buffer given as non-zero, and return the old three in R1 to R3. | M14 3.4 |
| R32-R79 | E | When OS_ChangeEnvironment is called for handler 0 or 14, runarm32 shall return the slot's top in R1 and 0 in R2 and R3, and lower the top to R1 when R1 is above &8000 and not above the current top. | M14 3.4 |
| R32-R80 | X | If OS_ChangeEnvironment or OS_ReadDefaultHandler is given a number above 16, then runarm32 shall give &1E5 `Bad environment number`. | M14 7.1 |
| R32-R81 | U | runarm32 shall answer OS_ReadDefaultHandler n with R1 = &FFE0F000 + 4n and R2 = R3 = 0. | M14 3.4 |
| R32-R82 | U | runarm32 shall give the bridge an environment handler only when the program has set it and it is not a gateway address in &FFE0F000 to &FFE0F1FF. | M14-R11 |
| R32-R83 | U | OS_Control shall set and return handlers 6 (code and buffer), 9 and 10, and OS_SetEnv handlers 11, 0 (lowering only) and 1 to 4, each where the value given is not 0. | M14 5.2 |

### 5.6 Dynamic areas

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R85 | U | runarm32 shall hold at most 32 dynamic areas of its own, within &73000000 to &7C000000, which no other process sees. | M14-R12 |
| R32-R86 | U | runarm32 shall reserve a new area at its maximum with no access, followed by a 64 KB gap, and make it readable and writable as it grows, its size in whole 4 KB pages and its access in the host's pages. | M14 6.3 |
| R32-R87 | U | runarm32 shall give a new area the next number from 256 when R1 is -1, and R1 otherwise; a maximum of 64 MB when R5 is -1; and never a maximum below the initial size. | M14 6.3 |
| R32-R88 | X | If OS_DynamicArea 0 is given an R3 other than -1, then runarm32 shall refuse it with &1E6 `A dynamic area at a given address is not on ROSLIN`. | M14 6.3 |
| R32-R89 | X | If no area is free, or the maximum does not fit, or it cannot be mapped, then runarm32 shall refuse OS_DynamicArea 0 with &1E6 `Not enough memory for a dynamic area`. | M14 7.1 |
| R32-R90 | U | runarm32 shall keep an area's handler and workspace and return them from reason 2, and shall never call the handler. | M14 6.3 |
| R32-R91 | U | runarm32 shall never use a removed area's addresses again in the process. | M14 6.3 |
| R32-R92 | E | When OS_ChangeDynamicArea names one of its areas, runarm32 shall grow or shrink it by R1 and return the bytes moved in R1; if the change does not fit, it shall give &1E6 `Unable to move memory` with R1 = 0. | M14 5.2 |
| R32-R93 | E | When OS_ReadDynamicArea or OS_ChangeDynamicArea names no area of runarm32's, runarm32 shall pass it on as any other SWI; OS_ReadDynamicArea -1 shall give &8000, the slot's size and &FFF8000, and 1 and &81 the RMA's base and size, with its greatest size in R2 for &81. | M14 5.2 |
| R32-R94 | X | If OS_DynamicArea is given a reason other than 0 to 3, then runarm32 shall give &1E6 `OS_DynamicArea reason not on ROSLIN`. | M14 7.1 |

### 5.7 The module chain

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R95 | U | runarm32 shall keep a module chain, RMA and vector claims for each process, which no other process sees, and which go when the process ends. | M14-R12 |
| R32-R96 | U | runarm32 shall make the RMA with OS_Heap 0 at &60000000, of 256 MB. | M14 3.1 |
| R32-R97 | E | When a module image has bit 31 of its initialisation offset set, runarm32 shall unsqueeze it before anything else. | M14-R14 |
| R32-R98 | X | If a squeezed image is damaged, then runarm32 shall refuse it with `Squeezed module is damaged`. | M14 3.5 |
| R32-R99 | X | If an image is shorter than &34 bytes, or starts with the ELF magic, then runarm32 shall refuse it with `This is not a relocatable module`. | M14 3.5 |
| R32-R100 | E | When a module's title is a native module's and is neither on the allowlist nor in `RunARM$Shadowable`, runarm32 shall report success, load nothing and leave the native module answering. | M14-R13 |
| R32-R101 | U | The allowlist shall be MimeMap, Squash, ZLib, CompressPNG, CompressJPEG, BootCommands, ColourPicker and SharedCLibrary, compared without regard to case. | M14 6.4 |
| R32-R102 | E | When a module with the same title as a loaded one is placed, runarm32 shall finalise the old one and drop it first. | M14-R15 |
| R32-R103 | U | runarm32 shall finalise a module by entering its finalisation code, when it has any, in SVC mode with R10 = 1 and R12 its private word's address. | M14-R15 |
| R32-R104 | X | If a module's finalisation returns an error, then runarm32 shall keep the module in the chain and return the error. | M14 3.5 |
| R32-R105 | X | If the chain already holds 64 modules, stand-ins included, then runarm32 shall refuse another with `No room for another module`. | M14 7.2 |
| R32-R106 | X | If the image or its private word cannot be claimed in the RMA, then runarm32 shall refuse the module with `Not enough memory in the module area`. | M14 3.5 |
| R32-R107 | U | runarm32 shall invalidate the engine's translations over a module's image after it copies the image into the RMA. | M14 3.5 |
| R32-R108 | E | When a module has initialisation code, runarm32 shall enter it in SVC mode with R10 the tail in the RMA, R11 = 0 and R12 its private word's address. | M14 3.5 |
| R32-R109 | X | If a module's initialisation returns an error, then runarm32 shall drop the module and return the error's text. | M14 3.5 |
| R32-R110 | E | When a SWI falls in a real module's SWI chunk and that module has a SWI handler, runarm32 shall enter the handler in SVC mode with R11 the SWI's offset in the chunk and R12 the private word's address, and return R0 to R9 and N, Z, C and V as the handler leaves them. | M14 3.3 |
| R32-R111 | E | When a module entry ends with an error from the bridge but with V clear, runarm32 shall give `The module's code failed`. | M14 7.1 |
| R32-R112 | U | runarm32 shall answer OS_Module reasons 0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 13, 18 and 24, and give &1E6 `OS_Module n is not in runarm32` for any other. | M14 5.2 |
| R32-R113 | E | When OS_Module 18 names a native title with no loaded module, runarm32 shall make a stand-in holding its title and its RISC OS 5.30 version, and return the stand-in's base. | M14 5.2 |
| R32-R114 | X | If OS_Module 2, 4 or 18 names no module, then runarm32 shall give &102 `Module not found`. | M14 7.1 |
| R32-R115 | E | When OS_Module 10 is given a module in an RMA block, runarm32 shall copy it into a block of its own and place it, leaving the caller's block to the caller. | M14 5.2 |
| R32-R116 | X | If OS_Module 24 is given an alignment that is not a power of two of at least 4, then runarm32 shall give &117 `Bad alignment request`. | M14 7.1 |
| R32-R117 | E | When OS_ServiceCall is made, runarm32 shall pass R0 to R9 to each real module's service entry in turn, until R1 becomes 0. | M14 5.2 |
| R32-R118 | E | When OS_Claim or OS_AddToVector is made, runarm32 shall record the claim; if 64 are recorded, it shall give &1E1 `No room for another vector claim`. | M14 5.2 |
| R32-R119 | E | When OS_Release names a recorded claim, runarm32 shall remove it; otherwise it shall give &1A1 `Bad vector release`. | M14 5.2 |
| R32-R120 | U | runarm32 shall call vector claimants only for InsV and EventV around a key from Wimp_Poll (R32-R69), and shall otherwise only record them; OS_CallAVector shall put a byte in the buffer when an InsV claimant calls InsV with it, and do nothing else. | M14 9 |
| R32-R121 | U | runarm32 shall read a module's version from its help string: the number after the first tab, or from column 16 when there is no tab, as units times 100 plus hundredths. | M14 5.3 |
| R32-R122 | O | Where the module just placed is ABI and its first five instructions at &56FC are its error box's, runarm32 shall answer that routine natively with the Wimp's Wimp_ReportError. | M14 3.5 |

### 5.8 SharedCLibrary

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R125 | E | When a SWI in the chunk &80680 is made and no loaded module answers it, runarm32 shall load RISC OS 5.30's SharedCLibrary from the image embedded in it. | M14-R16 |
| R32-R126 | U | runarm32 shall relocate the image from &FC182320 to the block that `place()` will give it, by adding the difference to every word that points into the image. | M14 3.6 |
| R32-R127 | X | If SharedCLibrary fails to load, or lands elsewhere than the block it was relocated for, then runarm32 shall drop it, say so on standard error, and not try it again in the process. | M14 3.6 |

### 5.9 The Obey hand-over and the CLI hook

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R130 | E | When started with `--obey` groups, runarm32 shall continue each Obey file from the byte offset given, innermost first, with its arguments and with its CLI hook set, and stop at the first group that fails. | M14-R18 |
| R32-R131 | E | When the Obey files end without running an image, runarm32 shall exit with 0, or with 1 after printing the error's text on standard output. | M14 3.7 |
| R32-R132 | U | runarm32's CLI hook shall skip leading spaces and `*` characters, and return -1 for any line it does not take, so that libriscos runs it. | M14 3.8 |
| R32-R133 | E | When `RMEnsure title version [command]` is given, runarm32 shall succeed if the loaded module's version, or the native module's RISC OS 5.30 version, is at least the version given; otherwise it shall run the command. | M14-R17 |
| R32-R134 | X | If RMEnsure fails with no command, then runarm32 shall give `Module X not present` when there is no such module and `Module X is too old` otherwise. | M14 5.5 |
| R32-R135 | E | When `RMLoad file [tail]` or OS_Module 0 or 1 is given, runarm32 shall GSTrans the name, take it as a path or look for it on `Run$Path`, and place the file as a module; a file it cannot read shall give `File 'X' not found`. | M14 3.5 |
| R32-R136 | E | When `RMRun file` loads a module with start code, or OS_Module 2 names one, runarm32 shall enter its start code as the application in USR mode with R0 its parameters and R12 its private word's address, and end the process when it ends. | M14 3.9 |
| R32-R137 | U | runarm32 shall enter a module whose start word has any of bits 28 to 31 set at its base. | M14 3.9 |
| R32-R138 | E | When `RMKill title` names a loaded module, runarm32 shall finalise and drop it; for a native title with no loaded module it shall do nothing; for any other title it shall give `Module 'X' not found`. | M14 5.5 |
| R32-R139 | E | When `WimpSlot` is given, runarm32 shall set the slot to the first size given by `-min`, `-next` or a bare number, with K and M, and ignore `-max`. | M14 5.5 |
| R32-R140 | E | When `Modules` is given, runarm32 shall list its real modules with number, position, workspace and title. | M14 5.5 |
| R32-R141 | U | runarm32 shall accept `RMTidy`, `RMClear` and `WimpMode` and do nothing. | M14 5.5 |
| R32-R142 | E | When a line names a loaded module's command, matched without regard to case and with a trailing `.` matching any command it begins, runarm32 shall enter its code in SVC mode with R0 the tail in the RMA (GSTransed when bit 8 of its information word is set) and R1 its number of words. | M14 3.8 |
| R32-R143 | E | When a line is `Run FILE TAIL`, `/FILE TAIL` or `FILE TAIL` and FILE, found on `Run$Path`, is ARM code, runarm32 shall run a Utility, load a module, or run an Absolute or AIF image as the application and exit with its code, by its type. | M14 3.8 |
| R32-R144 | U | runarm32 shall run a Utility in an RMA block of its size plus 1024 plus the tail plus 8 bytes, in USR mode, with R0 and R1 the tail, R12 the workspace above the image and R13 the workspace plus 1024, and free the block when it returns. | M14 3.8 |
| R32-R145 | E | When a Utility ends with an error from the bridge but with V clear, runarm32 shall give `The utility failed`. | M14 7.1 |

### 5.10 Starting another task

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R150 | E | When Wimp_StartTask or `*WimpTask` is given a command, runarm32 shall start it as a task in another runarm32, `/proc/self/exe` or else `runarm32`, with `--cli-hex` and the command as two hexadecimal digits a byte. | M14-R19 |
| R32-R151 | U | runarm32 shall pass at most 2000 bytes of a command, and stop at its first control character. | M14 7.2 |
| R32-R152 | E | When Wimp_StartTask succeeds, runarm32 shall return the child's task handle in R0; when it fails, &1E6 with the failure's text. | M14 3.10 |
| R32-R153 | E | When started with `--cli-hex HEX`, runarm32 shall decode up to 2100 bytes, run the command with `os_cli()`, print any error's text on standard output, and exit with 0 or 1. | M14 3.10 |

### 5.11 Faults

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R155 | E | When guest ARM code faults, runarm32 shall write `runarm32: <what> at &<pc>` to standard error, with the module and offset where the address lies in a module, the mode, the depth, the CPSR, the access and R0 to R15, and any SWI it is inside. | M14 3.11 |
| R32-R156 | U | A fault in guest code shall reach the program as error &80000000 (undefined instruction), &80000001 (prefetch abort) or &80000002 (data abort). | M14-R21 |
| R32-R157 | E | When a host SIGSEGV or SIGBUS comes, runarm32 shall first offer it to the engine, so that a guest access in translated code becomes the guest's abort. | M14 3.11 |
| R32-R158 | E | When any other host signal of those it watches comes, runarm32 shall write the signal, the PC, the address and the SWI it is inside, and a line for `tools/symbolise.sh`, to standard error, then restore the default action and raise the signal again. | M14-R22 |
| R32-R159 | U | A fault in one runarm32 process shall end no other process. | HLD-R04 |

### 5.12 Native ArtworksRenderer and GDraw

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R165 | U | runarm32 shall answer SWIs in ArtworksRenderer's chunk &46080 natively, and never load its ARM module. | M14-R25 |
| R32-R166 | O | Where `RUNARM_ARM_GDRAW` is not set, runarm32 shall answer SWIs in GDraw's chunk &44540 natively, and never load its ARM module. | M14-R25 |
| R32-R167 | U | runarm32 shall reach `FileInit` and `Render` through native entries: gateway addresses from `RK_GATE_LO + &E000`, at most 32. | M14 3.12 |
| R32-R168 | U | Native ArtworksRenderer and GDraw shall send a page being printed to Draw_Fill and Draw_Stroke, with graduated fills as 64 bands. | M14 3.12 |
| R32-R169 | X | If GDraw's ClipPathToPath or a floating-point form is called, then runarm32 shall give "Facility not in this version of Draw". | M14 3.12 |

### 5.13 The trace

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R170 | S | While the trace is on, runarm32 shall write each SWI with R0 to R4 in and out, and its error's text, to standard error, each line starting `runarm32: `. | M14 5.4 |
| R32-R171 | S | While the trace is on, runarm32 shall leave out OS_ReadMonotonicTime, OS_Mouse, OS_Byte &98, and Wimp_Poll and Wimp_PollIdle that return event 0. | M14 5.4 |
| R32-R172 | S | While the watch thread runs, it shall wake every 5 s and, when no SWI has been made since it last woke, print up to eight of the bridge's PC samples with their counts and module offsets, and reset them. | M14 5.4 |
| R32-R173 | U | The watch thread shall only read runarm32's counters and the bridge's samples. | M14 7.3 |

### 5.14 Build

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R180 | U | runarm32 shall build for `aarch64` and `x86_64` Linux as a static musl program, not position-independent, linked at &12000000. | M14-R24 |
| R32-R181 | U | runarm32 shall be built from BOX's `armrun.cpp`, `bridge.c` and `fpa.c` as they are, with dynarmic built with `DYNARMIC_EXTERNAL_SIGNALS`. | M14 6.5 |
| R32-R182 | U | runarm32 shall embed RISC OS 5.30's SharedCLibrary as `armrun_sharedclib[]`, made from BOX's `arm/SharedCLibrary,ffa` at build. | M14 6.5 |
| R32-R183 | U | runarm32 shall not be built for the Mac host. | HLD-R15 |

### 5.15 Handing a process to runarm26

| id | pat. | requirement | trace |
|---|---|---|---|
| R32-R185 | E | When the first remaining argument is `--26bit`, runarm32 shall hand the process to runarm26 with the rest of its arguments. | M19 3.1 |
| R32-R186 | E | When `IMAGE` is an AIF image whose header's address-mode word is 26, runarm32 shall hand the process to runarm26 with its arguments. | M19 3.1 |
| R32-R187 | E | When a module with no flags word, or with bit 0 of its flags clear, is placed and its title is not absorbed, runarm32 shall hand the process to runarm26 from the current Obey line if no real module is loaded; otherwise it shall refuse it with `Module 'X' is not 32-bit compatible`. | M19-R03 |
| R32-R188 | E | When `AemuExecute` is given, runarm32 shall hand the process to runarm26 from the current Obey line. | M19 3.1 |
| R32-R189 | E | When an Obey line runs an AIF image whose header says 26-bit, runarm32 shall hand the process to runarm26 from that line. | M19 3.1 |
| R32-R190 | U | runarm32 shall start runarm26 as `runarm26`, or else `runarm26,e1f`, in the directory of its own executable, passing `--trace` on when it was given. | M19 5.1 |
| R32-R191 | X | If runarm26 cannot be started, then runarm32 shall say so on standard error, and shall not run 26-bit code as 32-bit code. | M19 3.1 |

## 6. Interfaces

M14 gives each in full; this document does not repeat them.

| interface | where |
|---|---|
| the command line and exit status | M14 5.1 |
| the SWIs it answers | M14 5.2 |
| the module header | M14 5.3 |
| trace output | M14 5.4 |
| the commands it adds | M14 5.5 |
| what it uses | M14 5.6 |
| the address map and fixed places | M14 6.1, 6.2 |
| variables | M14 6.4 |

## 7. Verification

The suites are rows of `tests/suites.tab`, run by `tests/arm32test.c` in a
box; each compares the program's output byte for byte with RISC OS 5.30's
(M14 8).

| suite | requirements |
|---|---|
| `arm32-cli` | R32-R38, R32-R39, R32-R43, R32-R46, R32-R47 |
| `arm32-swi` | R32-R50, R32-R55, R32-R57, R32-R45 |
| `arm32-aif` | R32-R44 |
| `arm32-env` | R32-R78, R32-R81, R32-R82 |
| `arm32-calls` | R32-R70, R32-R72 to R32-R76 |
| `arm32-areas` | R32-R93 |
| `arm32-sort` | R32-R192 |
| `arm32-outsprite` | R32-R194 |
| `arm26-modules` | R32-R193 |
| `arm32-fpa` | R32-R181 (the FPA as BOX has it) |
| `arm32-smc` | R32-R68 |
| `arm32-modes` | R32-R52, R32-R53 |
| `arm32-nulls` | R32-R70 |
| `arm32-obey` | R32-R100, R32-R102, R32-R103, R32-R108, R32-R110, R32-R113, R32-R130, R32-R133, R32-R138, R32-R142, R32-R143, R32-R144 |
| `arm26-handed`, `arm26-header`, `arm26-aemu` | R32-R185, R32-R187, R32-R188 |
| `arm32-scl` (manual) | R32-R125, R32-R126 |
| `arm32-ovation`, `ports-ovation` (manual) | R32-R69, R32-R130, R32-R150 |
| `arm32-apps`, `arm32-store` (manual) | R32-R01, R32-R125 |

Ovation Pro is not distributed with ROSLIN. The suites that use it need a
private copy.

Tests we want:

- the start's arguments and exits: `--help`, no arguments, incomplete and
  bad `--obey` groups, an ELF image, an empty image, an image larger than
  the slot (R32-R05, R32-R06, R32-R16, R32-R36, R32-R37);
- dynamic areas: create, grow, shrink, remove, enumerate, the 33rd, a
  given address (R32-R85 to R32-R94);
- the module chain's edges: a squeezed module, a damaged one, the 65th, a
  finalisation that returns an error, OS_Module 10 and 24 (R32-R97,
  R32-R98, R32-R104, R32-R105, R32-R115, R32-R116);
- OS_ExitAndDie with and without "ABEX" (R32-R47);
- Wimp_StartTask with a command holding quotes and spaces (R32-R150 to
  R32-R153);
- a 26-bit AIF image when runarm26 is missing (R32-R191).

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| R32-R16 | An `--obey` group with fewer than three words after it (`runarm32 --obey FILE 0`, say) ends the loop in `ro_main()` with `break`, not with the error: nothing runs and the process exits with 0. Only a negative count, or one that runs past the arguments, gives exit status 2. |
| R32-R104 | `RMKill`, OS_Module 4, and the replacing of a module of the same title in `place()` all enter the finalisation code and then `drop()` the module whatever it returns. RISC OS keeps a module whose finalisation refuses, and returns its error; a module that refuses because it is still in use is freed under its users. |
| R32-R191 | In `rk_run_application()`, a 26-bit AIF image reached from an Obey line or a command calls `rk_become_26bit()`, which returns when runarm26 cannot be started; the image is then loaded and run as 32-bit code. (`AemuExecute` returns an error in that case, and a 26-bit module is refused.) |

## 9. Known limitations

M14 9 lists them. Those that bear on these requirements:

- The guest can write over runarm32's own memory: `on_valid()` ignores
  whether an access is a write (R32-R30).
- A fault in native code during a SWI is not recovered; the process ends
  (R32-R158). Several kernel-layer SWIs (OS_ReadSysInfo 6's list,
  Wimp_StartTask's command, a module's command table) read guest memory
  without checking it first, so a bad pointer ends the process this way.
- With `runarm32 IMAGE ARGS...` the Linux arguments' quoting is lost
  (R32-R17).
- runarm32 does not invalidate code that the program loads itself with
  OS_File or OS_GBPB; runarm26's watch does (arm26/spec.md).
- runarm32 needs `vm.mmap_min_addr` of at most 32 KB (R32-R23).

## 10. Related documents

- [M14](../../../ROSLINSPEC/minor/M14-runarm32.md): the design.
- docs/RUNARM32.md: the account.
- [arm26/spec.md](arm26/spec.md): runarm26.
- [M19](../../../ROSLINSPEC/minor/M19-runarm26.md): runarm26's design.
- [K04](../../../ROSLINSPEC/key/K04-libriscos-os.md): the OS layer and the hand-over.
- [K05](../../../ROSLINSPEC/key/K05-swi-layer.md): the register layer and the 32-bit-clean process.
