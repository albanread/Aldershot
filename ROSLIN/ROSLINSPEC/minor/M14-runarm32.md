# M14 runarm32: running ARM32 RISC OS programs

runarm32 is a static Linux program that runs one classic 32-bit ARM RISC OS program in a process of its own. The program can be an [Absolute](../glossary.md#a), an [AIF](../glossary.md#a) image, a Utility, a relocatable module entered as the application, or the rest of an [Obey file](../glossary.md#o) that libriscos hands over. The ARM instructions run under BOX's ARM container, which translates them to host code with the dynarmic engine. The program's SWIs go to the same [register layer](../key/K05-swi-layer.md) that RISC OS's own C programs use. The same sources built for 26-bit code make [runarm26](M19-runarm26.md).

## 1. Purpose

ROSLIN runs only programs that its build makes from source ([the high-level design](../01-high-level-design.md#1-purpose-and-scope)). Many RISC OS programs exist only as ARM machine code. runarm32 lets such a program run on ROSLIN unchanged, as an ordinary Linux process and an ordinary Wimp [task](../glossary.md#t). runarm32 itself is built from source.

runarm32 does the following:

- It becomes the process, and so the Wimp task, of one classic ARM program.
- It maps the guest's memory at the same addresses in the host, so that a 32-bit address in the guest is the host address of the same byte.
- It loads and enters the program, and gives it the command line, the time it started and the environment handlers that RISC OS gives a program.
- It answers the SWIs that only make sense for an emulated program, and passes every other SWI to libriscos.
- It keeps a private module chain for the process: a private RMA, ARM modules loaded from files, RISC OS 5.30's SharedCLibrary, and a list of the modules that libriscos provides natively.
- It continues the Obey files that libriscos hands to it, so that the modules a `!Run` file loads and the image it runs share one process.
- It reports faults, and traces SWIs when asked.

The words used here are these:

| Term | Meaning |
|---|---|
| Guest | The ARM program and the ARM code it loads. |
| Host | runarm32's own native code, and libriscos linked into it. |
| Absolute | A file of type &FF8: raw ARM code, loaded and entered at &8000. |
| AIF image | ARM Image Format, also of type &FF8. Its fifth word is SWI OS_Exit (&EF000011). Its header is ARM code that runs first. |
| Utility | A file of type &FFC: transient ARM code that runs in a block of the RMA in USR mode. |
| Relocatable module | A file of type &FFA with RISC OS's module header. See [the module header](#53-the-module-header). |
| [RMA](../glossary.md#r) | The Relocatable Module Area: here a heap at &60000000 that belongs to this process only. |
| Slot | The application space, from &8000 to the slot's top. |
| USR and SVC modes | The ARM processor's unprivileged user mode and its privileged supervisor mode. RISC OS enters modules in SVC mode and applications in USR mode. |
| ARM container | BOX's `armrun` runtime: the dynarmic engine, which translates ARM instructions into host instructions, with the bridge and the native FPA around it. |
| SharedCLibrary | RISC OS's shared C library module. ARM programs written in C call it through SWIs in the chunk &80680. |
| Bridge | BOX's `bridge.c`, which sits between the dynarmic engine and runarm32. It models the processor modes and banked registers, and delivers errors to the program's handlers. |
| Calls-only task | An ARM task of the bridge that is used only to call module entries when no application is running. |
| Gateway address | An address from &FFE00000 to &FFE0FFFF that is never memory. The bridge treats a jump to one as a way out to native code. |
| Safe point | A point where callbacks and tickers may be entered: the return of a SWI, or the bridge's poll, which comes after about 500000 ARM instructions without a SWI (about a millisecond). |
| Native module | A RISC OS module whose work libriscos or runarm32 does. libriscos's `os_native_module()` gives the titles and versions of 51 of them. runarm32 adds the FilterManager, 0.30, whose filters are linked into it. |
| Stand-in module | A small header in the RMA that holds a native module's title and help string, so that OS_Module 18 can return a base address for it. |
| Shadow policy | The rule that loading an ARM module whose title is a native module's succeeds without loading anything, unless the title is on the allowlist. |
| Hand-over | libriscos passing the rest of the open Obey files to `runarm32 --obey` at the first line that runs ARM code. |
| Ticker | An event set by OS_CallAfter or OS_CallEvery, entered as a callback at a safe point. |
| modsqz | RISC OS's tool that compresses modules. Bit 31 of the initialisation offset marks a squeezed module. |

## 2. Context

runarm32 is one of the [kinds of program](../01-high-level-design.md#12-the-kinds-of-program) that ROSLIN runs. It is a [32-bit-clean process](../glossary.md#t): its own image, heap and stack lie below 2 GB, so every guest address is also a host address, and SWI blocks pass to libriscos as they are.

```mermaid
flowchart TD
    Filer["Filer or a command line"]
    OS["libriscos OS layer"]
    R["runarm32 process"]
    Guest["Guest ARM code"]
    Engine["dynarmic engine and bridge"]
    FPA["Native FPA"]
    Kernel["Kernel layer in runarm32.c"]
    Mods["Module chain in modules.c"]
    Reg["Register layer swix_regs32"]
    Wimpd["wimpd"]
    Filer --> OS
    OS -- "starts runarm32" --> R
    R --> Engine
    Engine --> Guest
    Engine -- "FPA instructions" --> FPA
    Engine -- "SWI" --> Kernel
    Kernel --> Mods
    Kernel --> Reg
    Reg --> Wimpd
```

The parts are these:

- `apps/runarm32/runarm32.c` is the process. It holds the argument handling, the memory map, the loader, the kernel-layer SWI dispatcher `on_swi()`, dynamic areas, tickers, OS_ReadSysInfo, the bridge's callbacks, fault reports and the trace's watch thread.
- `apps/runarm32/modules.c` is the module chain. It holds the RMA, the loading and finalising of modules, the shadow policy, the native titles, the SharedCLibrary loader, OS_Module, OS_ServiceCall, vector claims, Utilities and the command-line hook `mod_cli()`.
- `apps/runarm32/awrender.c` answers ArtworksRenderer's SWIs natively, and `apps/runarm32/gdraw.c` GDraw's. `apps/runarm32/aa.h` holds the anti-aliased fill they share.
- `apps/runarm32/abibox.c` gives the error box of ABI, Impression Style's library module, to the Wimp's own Wimp_ReportError.
- `apps/runarm32/fpshim.c` links BOX's packed decimal conversions, which the FPA's `STFP` and `LDFP` need.
- `apps/runarm32/unsqueeze.c` restores modules squeezed by modsqz. It is a C translation of the RISC OS kernel's `CheckForSqueezedModule`, under the Apache 2.0 licence, taken from BOX's runtime.
- `apps/runarm32/runarm32.h` holds the address map and the functions that the two main files share.
- BOX's ARM container is compiled into runarm32 from BOX's tree as it is: `armrun.cpp` (the dynarmic wrapper), `bridge.c` and `fpa.c` (the native floating-point accelerator, FPA, reached through the engine's coprocessor hook).
- RISC OS 5.30's SharedCLibrary module image is embedded in the program as the array `armrun_sharedclib[]`.

libriscos decides when a file is ARM code and puts runarm32 in front of it ([running a file](../key/K04-libriscos-os.md#84-running-a-file)). The Task Manager marks a task as an ARM task when the executable of its process has a path ending in `runarm32` (`apps/taskmanager/taskmanager.cpp`). See [the Task Manager](M01-desktop-tasks.md).

## 3. Behaviour

### 3.1 Process start

`libriscos/lowmem.c` provides `main()`. It runs `ro_main()` on a thread whose stack lies at &10000000, with the heap at &20000000 ([start of a 32-bit-clean process](../key/K05-swi-layer.md#84-start-of-a-32-bit-clean-process)). `ro_main()` then does the following:

1. It turns on the trace if the Linux environment variable `RUNARM32_TRACE` is set.
2. If `argv[1]` is `--trace`, it turns on the trace, sends standard error to standard output with `dup2(1, 2)`, drops the option and starts the watch thread. If the next argument is `--dir`, it makes the directory that follows the current one: the Filer starts ARM code so, in the object's own directory. With `--26bit`, or an AIF image whose header says 26-bit, the process becomes [runarm26](M19-runarm26.md), which lies beside it.
3. With no arguments it prints the usage to standard error and returns 2. With `--help` it prints the usage and returns 0.
4. If the trace is off and the system variable `RunARM32$Trace` is set, it reopens standard error in append mode on the file `<value>.<pid>`, makes it line-buffered, writes a line `runarm32: process <pid>:` with the arguments, and starts the watch thread.
5. It installs `host_fault()` for SIGSEGV, SIGBUS, SIGILL, SIGFPE and SIGABRT.
6. It maps the guest's memory with a 16 MB slot (see [the address map](#61-the-address-map)).
7. It sets the code of environment handlers 1 to 16 to the command-line gateway addresses, as RISC OS's command line sets them.
8. It sets `Boot$OSVersion` to `530` if it is unset or empty. It sets `System$Path` to `$ROSLIN_RES/System/` if it is unset or empty. Without `ROSLIN_RES` the value is `/roslin/res/System/`. When `$ROSLIN_HOME/System` is a directory, it comes first in the path.
9. It creates the calls-only task with `arm_task_create_calls()` and makes it the current task.
10. `mod_start()` makes the RMA with OS_Heap 0 at &60000000, of size &10000000. If OS_Heap fails, it writes `runarm32: the RMA could not be made` to standard error.
11. It sets `mod_cli()` as libriscos's command-line hook with `os_set_cli_hook()`, and the hook through which `OS_HeapSort` calls an ARM comparison routine with `swix_set_sort_hook()`.
12. It chooses its work from `argv[1]`: `--cli-hex`, `--obey`, a file of type &FFC, or otherwise an image to run as the application.

```mermaid
stateDiagram-v2
    [*] --> Mapped : map guest memory
    Mapped --> Ready : handlers, variables, calls-only task, RMA, CLI hook
    Ready --> CliHex : --cli-hex
    Ready --> Obey : --obey
    Ready --> Utility : file type FFC
    Ready --> Application : IMAGE
    Obey --> Application : Run of an Absolute
    CliHex --> [*] : exit 0 or 1
    Obey --> [*] : exit 0, 1 or 2
    Utility --> [*] : exit 0 or 1
    Application --> [*] : exit with its code
```

### 3.2 Running an Absolute or AIF image

`rk_run_application()` runs an image as the application. An AIF image whose header has 26 in the low byte of its address mode word is 26-bit code, and the process becomes [runarm26](M19-runarm26.md). For any other image it does the following:

1. `load()` reads the whole file to &8000. It refuses a file it cannot open, an empty file, a file larger than the slot, and an ELF file. For the first three it writes `runarm32: <path>: <reason>` to standard error. For an ELF file it writes `runarm32: <path> is an ELF program, not a RISC OS image: run it as it is`.
2. `set_command_line()` writes OS_GetEnv's command line at &70001000: the image's name, then each argument. An argument that starts with `/` and is the path of an existing object is replaced by its canonical RISC OS name, such as `HostFS::Home.$.Documents.Letter`, from `ro_canonical_name()`. A quoted argument that holds a space stays quoted.
3. It writes the start time at &70001400 as five bytes: centiseconds since 1 January 1900, from `CLOCK_REALTIME`.
4. It invalidates the engine's translated code over the slot with `arm_task_synchronise_all()`.
5. `run_application_at()` creates an ARM task, zeroes the registers, sets R0 to 0, R12 and R13 to &80000000 and R15 to &8000, and enters it in USR mode. The FPA state is shared with the rest of the process.
6. `arm_task_run()` runs the task until it calls OS_Exit, returns through the bridge's R14, or ends with an error that no handler takes.
7. If the task ended with an error, runarm32 prints the error's text on standard output and the result is 1. Otherwise the result is the return code ANDed with &FF.

A 32-bit AIF image needs no special handling. Its header is ARM code, and it runs as such. `is_aif()` is used only to label the trace.

### 3.3 SWI dispatch

Every SWI that the guest makes reaches `on_swi()`, with the [X bit](../glossary.md#x) set in its number.

```mermaid
sequenceDiagram
    participant G as Guest ARM code
    participant B as Bridge
    participant K as on_swi()
    participant M as mod_swi()
    participant L as swix_regs32()
    G->>B: SWI n
    B->>K: n with the X bit
    alt kernel-layer SWI
        K->>K: answer it
    else a module's chunk or SharedCLibrary
        K->>M: n
        M->>B: enter the module's SWI handler in SVC mode
    else any other SWI
        K->>L: n with the X bit, R0 to R9
        L-->>K: registers, or an error block
    end
    K->>K: copy any error into an error buffer
    K->>K: enter due tickers
    K-->>B: registers, V and C
    B-->>G: return
```

The steps are these:

1. The number `n` is the SWI number without the X bit. The V flag is cleared.
2. If the caller is in a privileged mode and its R13 lies above the SVC stack's base and not above the current SVC stack pointer, the SVC stack pointer for nested privileged code is moved to `(R13 - 16) & ~7`. This gives nested code a stack below the caller's frames. The old value is restored after the SWI.
3. The current task is set to the calling task for the length of the SWI, and restored afterwards.
4. The zero-page word MetroGnome at &FFFF010C is set to the monotonic time in centiseconds.
5. If `n` is one of the kernel-layer SWIs in [the SWIs it answers](#52-the-swis-it-answers), runarm32 answers it.
6. Otherwise `mod_swi()` looks for a loaded ARM module whose SWI chunk is `n & ~&3F` and which has a SWI handler. It enters the handler in SVC mode with R11 = `n & &3F` and R12 the private word's address. If no module answers and the chunk is &80680, SharedCLibrary is loaded (see [SharedCLibrary](#36-sharedclibrary)).
7. Otherwise the SWI goes to libriscos. For OS_File (&08), and for OS_Find (&0D) with R0 not 0, a name in R1 that holds a space is cut at the space into a buffer at &70002000, because FileSwitch ends a name at its first space and ARM programs rely on this. R1 is restored afterwards.
8. `rk_libriscos()` copies R0 to R9, sets `swix_carry_now` to -1, and calls `swix_regs32(n | &20000, r)`. On success it copies R0 to R9 back, and, when `swix_carry_now` is 0 or more, sets the C flag if it is non-zero and clears C if it is 0.
9. An error block from libriscos is copied into the next of eight error buffers, and R0 points at it with V set. For OS_ReadVarVal (&23), R2 is also set to 0, as RISC OS does with its "not found" error.
10. A trace line is written if the trace is on (see [trace output](#54-trace-output)).
11. Due tickers are entered, because the return of a SWI is a safe point.

OS_CallASWI (&6F) and OS_CallASWIR12 (&71) call `on_swi()` again with the SWI number in R10 or R12. A call of either of them through itself gives error &1E6 `SWI not known`.

### 3.4 Callbacks, tickers and environment handlers

- OS_AddCallBack calls `arm_task_add_callback()` with R0 the code and R1 its R12. The bridge enters the callback in SVC mode at the next safe point.
- OS_CallAfter adds a ticker with R1 the code, R2 its R12, due R0 centiseconds from now. It runs once.
- OS_CallEvery adds a ticker that repeats every R0 + 1 centiseconds, first due R0 + 1 centiseconds from now.
- `tickers_due()` runs after every SWI and on the bridge's poll. It acts only on the current task, and never on the calls-only task. Each due ticker becomes a callback. An OS_CallAfter ticker is then removed, and an OS_CallEvery ticker is given its next time.
- OS_RemoveTickerEvent removes every ticker whose code is R0 and whose R12 is R1.
- A key that Wimp_Poll gives the task goes first through the claims that ARM modules have made of InsV (&14). When a module has enabled event 11 with OS_Byte 14, its claim of EventV (&10) is told of the key's press, and of its release at the next Wimp_Poll. The first byte that InsV's claimants pass on or put in becomes the task's key, and up to 16 more wait for its next polls. No other claimed vector is called.

OS_ChangeEnvironment keeps handlers 1 to 16 in the table `env[17][3]`: code, R12 and buffer. A non-zero value in R1, R2 or R3 replaces the old one, and the old values are returned in R1 to R3. Handlers 0 (the memory limit) and 14 (the application space) read the slot's top in R1. When R1 lies above &8000 and not above the current top, the top is lowered to R1. R2 and R3 are returned as 0.

OS_ReadDefaultHandler returns `&FFE0F000 + 4n` in R1, with R2 and R3 0. When the bridge asks for a handler, `on_handler()` gives it only when the handler is set and is not a gateway address in &FFE0F000 to &FFE0F1FF. Otherwise the bridge takes the default action, and the task ends.

### 3.5 Loading a module

`place()` loads a module image into the chain:

1. If bit 31 of the initialisation offset is set, `unsqueeze_module()` decodes the squeezed image into a new buffer. A damaged image gives `Squeezed module is damaged`.
2. An image shorter than &34 bytes gives `This is not a relocatable module`. A module with no flags word, or with bit 0 of it clear, is 26-bit code unless its title is a native module's that may not be replaced. If the process has loaded no ARM module, it becomes [runarm26](M19-runarm26.md) and starts again from there. Otherwise the load fails with `Module 'X' is not 32-bit compatible`.
3. If the title is a native module's and is neither on the allowlist nor in `RunARM$Shadowable`, the load succeeds and nothing is loaded. The native module goes on answering.
4. A loaded module with the same title is finalised and dropped. Finalising enters its finalisation code, if it has any, with R10 = 1. A stand-in with the same title is dropped.
5. With 64 modules in the chain, the load fails with `No room for another module`.
6. The image and a 4-byte private word are claimed in the RMA. If either claim fails, the load fails with `Not enough memory in the module area`. The image is copied in, and the engine's translated code is invalidated over it.
7. If the module has initialisation code, it is entered in SVC mode with R10 the tail (copied into the RMA), R11 = 0 and R12 the private word's address. If it returns an error, the module is dropped and the error's text is returned.

```mermaid
stateDiagram-v2
    [*] --> Placed : copied into the RMA
    Placed --> Live : initialisation succeeds
    Placed --> [*] : initialisation fails
    Live --> Finalised : RMKill, OS_Module 4, or a reload of its title
    Finalised --> [*] : RMA blocks freed
```

A live module provides its SWI chunk, its `*` commands and its service entry to this process.

`RMLoad` and OS_Module 0 and 1 reach `place()` through `rm_load()`. It expands the name with [GSTrans](../glossary.md#g), takes it as a path or looks for it on `Run$Path`, and reads the file. A file it cannot read gives `File 'X' not found`. A file that starts with the ELF magic gives `This is not a relocatable module`.

### 3.6 SharedCLibrary

The first SWI in the chunk &80680 that no loaded module answers loads RISC OS 5.30's SharedCLibrary:

1. The embedded image (`ARMRUN_SHAREDCLIB_SIZE` bytes) is copied.
2. A block of that size is claimed in the RMA and freed at once, to learn where `place()` puts the image.
3. Every word `w` of the image for which `w - &FC182320` is not more than the size has the difference between the block's address and &FC182320 added to it. The image is linked to run at its ROM address, &FC182320.
4. The image is placed as a module.
5. If it fails to load, or lands elsewhere than the probed block, it is dropped, a line is written to standard error, and SharedCLibrary is never tried again in this process.

### 3.7 The Obey hand-over

libriscos obeys an Obey file line by line ([obeying an Obey file](../key/K04-libriscos-os.md#88-obeying-an-obey-file)). In a process with no command-line hook, a line any of whose words names a file of ARM code (type &FF8, &FFC or &FFA, not starting with the ELF magic) stops the obeying. `arm_line()` in `libriscos/os.cpp` makes this test. libriscos then starts runarm32 with the rest of every open Obey file.

```mermaid
sequenceDiagram
    participant F as Filer
    participant O as libriscos in the filer
    participant W as wimpd
    participant R as runarm32 --obey
    F->>O: run the application's !Run
    O->>O: obey lines until one names ARM code
    O->>W: start task: runarm32 --obey FILE OFFSET N ARGS
    W->>R: start the process
    R->>R: os_obey_from() with the CLI hook set
    R->>R: RMEnsure, RMLoad, WimpSlot in this process
    R->>R: Run of the image: it becomes the application
```

The steps are these:

1. `hand_to_runarm32()` in `libriscos/os.cpp` builds the command `runarm32 --obey FILE OFFSET N ARG1 .. ARGN` with one group for each open Obey frame, innermost first. The innermost group starts at the offset of the ARM line itself. Each outer group starts at the offset of that file's next line. An empty argument is written as `""`. For the command `AemuExecute`, `--26bit` comes before the groups. The program is `RunARM32$RunImage` if that variable is set, and otherwise `runarm32` on the `PATH`.
2. libriscos starts the command as a task. A process that is not a Wimp task starts it itself, in its own session, by forking twice.
3. runarm32 calls `os_obey_from()` for each group in turn and stops at the first non-zero result. The command-line hook is set, so `RMEnsure`, `RMLoad` and `Run` lines go to `mod_cli()` and act in this process.
4. A `Run` of an Absolute or AIF image makes it the application. The process exits with the application's code.
5. When the files end without running an image, runarm32 exits with 0, or with 1 after printing the error's text on standard output.

### 3.8 The command-line hook

libriscos's command-line interpreter (CLI) calls `mod_cli()` before its own commands for every command line it runs in the process, after it has taken out any redirection. `mod_cli()` first skips leading spaces and `*` characters. The hook returns -1 to let libriscos handle a line. It recognises the commands in [the commands it adds](#55-the-commands-it-adds), every loaded module's own commands, and lines that run ARM files.

A module's command is found by name without regard to case. A name that ends in `.` matches any command it begins. If bit 8 of the command's information word is set, the whole tail is GSTransed. The command code is entered in SVC mode with R0 the tail (copied into the RMA) and R1 the number of words in it.

A line of the form `Run FILE TAIL`, `/FILE TAIL` or `FILE TAIL` is GSTransed and the file is looked for on `Run$Path`. If it is not ARM code, the hook returns -1. Otherwise:

- A Utility (&FFC) runs through `run_utility()`. A block of the RMA of the file's size plus 1024 bytes plus the tail's length plus 8 bytes is claimed. The image is copied to its start. The workspace starts at the next word above the image, and the tail lies 1024 bytes above that. The Utility is entered in USR mode with R0 and R1 the tail, R12 the workspace and R13 the workspace plus 1024. The block is freed when it returns. A file that cannot be read gives `File 'X' not found`, and a failed claim gives `Not enough memory in the module area`.
- A module (&FFA) is loaded as by `RMLoad`.
- An Absolute or AIF image runs as the application, and the process exits with its code.

### 3.9 Entering a module as the application

OS_Module 2 and `*RMRun` enter a module's start code as the application, as RISC OS's kernel does. The command line becomes the title and the parameters. The start code runs in USR mode with R0 pointing at the parameters inside the command line and R12 the private word's address. A start word with any of bits 28 to 31 set is a branch instruction, and the module is then entered at its base. The process exits when this application ends.

### 3.10 Starting another task

Wimp_StartTask (&400DE) and `*WimpTask` start a command as a task in another runarm32:

1. `rk_start_task()` reads the path of its own program from `/proc/self/exe`. If the link cannot be read, it uses `runarm32`.
2. It encodes the command, up to 2000 characters and stopping at the first control character, as two hexadecimal digits for each byte after `--cli-hex `.
3. `os_start_task()` starts it. Wimp_StartTask returns the child's task handle in R0, or error &1E6 with the text of the failure.
4. The child decodes the command into a buffer of 2100 bytes, runs the command with `os_cli()`, prints any error's text on standard output, and exits with 0 or 1.

The hexadecimal form keeps the command's quotes and spaces from being interpreted on the way.

### 3.11 Faults

- A fault in guest ARM code reaches `on_fault()` from the bridge. It writes a line `runarm32: <what> at &<pc>` to standard error, with the module and offset when the address lies in a module, the mode, the nesting depth, the CPSR and the access, followed by R0 to R15. The bridge then delivers RISC OS's error to the program's error handler: &80000000 for an undefined instruction, &80000001 for an abort on instruction fetch, and &80000002 for an abort on data transfer.
- A host SIGSEGV or SIGBUS is first offered to `armrun_handle_fault()`. A guest memory access in translated code becomes the guest's abort.
- Any other host signal is a fault in runarm32's own code. `host_fault()` writes `runarm32: signal N in runarm32's own code at pc ..., address ..., inside SWI &X` and a line with the build and the offset for `tools/symbolise.sh`. It restores the default action and raises the signal again, so the process ends.

### 3.12 Native ArtworksRenderer and GDraw

ArtworksRenderer (SWI chunk &46080) and GDraw (chunk &44540) are answered in the process, and their ARM modules are never loaded, because their titles are native. The drawing is read by BOX's `awdoc.c`, compiled as it is. `FileInit` and `Render` are native entries: gateway addresses from `RK_GATE_LO + &E000` that the bridge hands to runarm32's gate operation, which runs the C routine with the caller's registers and returns to its R14.

| Where the output goes | How a path is drawn |
|---|---|
| The screen, in a redraw or to a sprite | Flattened by Draw_ProcessPath, a stroke thickened into its outline, and filled anti-aliased with 4 by 4 samples a pixel on the redraw's true-colour picture (`swix_vdu_canvas()`). A graduated fill is coloured pixel by pixel |
| A page being printed | Flat fills and strokes go to Draw_Fill and Draw_Stroke. A graduated fill goes as 64 bands, each the path clipped to a half-plane (linear) or a 48-sided disc (radial) |
| Anywhere else, or draft quality | Draw_Fill and Draw_Stroke |

Characters come from the Font Manager's outlines, and sprites are made 32 bits a pixel and plotted with OS_SpriteOp 56.

GDraw's anti-aliased Fill and Stroke are drawn the same way in the graphics foreground colour. Its clip regions are kept in BOX's format (`GDRG`, the span from the screen's bottom left, an anti-aliased flag, and each row's runs of coverage from 0 to 16) in the caller's buffer or a 16 KB block of the RMA. ProcessClipPath, ClipPath, SetClipRegion, ClearClipRegion, GetClipRegion and FillRegion are answered. While a region is set, every Fill and Stroke is multiplied by it. SetFillStyle's types 1 (radial) and 2 (linear) take a table of 256 colours, or 2048 dithered by row: the next Stroke gives the axis and the next Fill or Stroke is painted from the table. ClipPathToPath and the floating-point forms give "Facility not in this version of Draw". While a page is printed, a clip region does not clip.

## 4. Requirements

| Id | Requirement | Traces to |
|---|---|---|
| M14-R01 | runarm32 shall run exactly one guest application task in each process. | HLD-R01 |
| M14-R02 | runarm32 shall map the guest's memory at the host addresses that the guest uses, so that a guest address is the host address of the same byte. | HLD-R15 |
| M14-R03 | runarm32 shall map guest memory with `MAP_FIXED_NOREPLACE`, and shall exit with status 1 if any region cannot be mapped at its address. | HLD-R15 |
| M14-R04 | runarm32 shall load an Absolute or AIF image at &8000 and enter it in USR mode with R12 and R13 set to &80000000. | |
| M14-R05 | runarm32 shall refuse to load as an image a file whose first four bytes are the ELF magic. | |
| M14-R06 | runarm32 shall give OS_GetEnv a command line in which every argument that is the Linux path of an existing object is replaced by its canonical RISC OS name. | HLD-R26 |
| M14-R07 | runarm32 shall try each SWI first in its kernel layer, then in the loaded modules' SWI chunks and SharedCLibrary, and then in libriscos's register layer. | HLD-R14 |
| M14-R08 | runarm32 shall return every error from libriscos in one of eight 256-byte error buffers in the guest's system heap, used in turn. | |
| M14-R09 | runarm32 shall enter callbacks and due tickers only at safe points, and never on the calls-only task. | |
| M14-R10 | runarm32 shall hold at most 32 tickers, and shall refuse a 33rd with error &1E1. | |
| M14-R11 | runarm32 shall give the bridge an environment handler only when the program has set one that is not a gateway address. | |
| M14-R12 | runarm32 shall give each process its own RMA, module chain and dynamic areas, which no other process sees. | HLD-R02 |
| M14-R13 | runarm32 shall load a module whose title is a native module's only when the title is on the allowlist or in `RunARM$Shadowable`, and shall otherwise report success without loading it. | |
| M14-R14 | runarm32 shall unsqueeze a module squeezed by modsqz before it places the module. | |
| M14-R15 | runarm32 shall finalise a loaded module with R10 = 1 before it replaces or removes it. | |
| M14-R16 | runarm32 shall load and relocate RISC OS 5.30's SharedCLibrary on the first SWI in the chunk &80680 that no loaded module answers. | |
| M14-R17 | runarm32 shall answer RMEnsure for a native module from RISC OS 5.30's version of that module. | |
| M14-R18 | runarm32 shall continue each Obey file handed to it from the byte offset given, with its CLI hook set, so that the modules loaded and the image run share the process. | HLD-R15 |
| M14-R19 | runarm32 shall start a child task as another runarm32, with the command passed in hexadecimal. | |
| M14-R20 | runarm32 shall end the process with the application's return code ANDed with &FF, or with 1 after printing the error when the application ends with an error that no handler takes. | |
| M14-R21 | A fault in guest ARM code shall be delivered to the program as RISC OS error &80000000, &80000001 or &80000002. | HLD-R04 |
| M14-R22 | A fault in runarm32's own code shall be reported on standard error and shall end the process with the signal's default action. | HLD-R04 |
| M14-R23 | runarm32 shall set `Boot$OSVersion` and `System$Path` only when they are unset or empty. | HLD-R13 |
| M14-R24 | runarm32 shall build for `aarch64` and `x86_64` Linux as a static musl program linked at &12000000. | HLD-R27 |
| M14-R25 | runarm32 shall answer ArtworksRenderer's and GDraw's SWIs natively and shall never load their ARM modules. | HLD-R15 |
| M14-R26 | For an ARM program, OS_File shall change R6 only for reasons 20 to 23. | HLD-R14 |
| M14-R27 | `OS_HeapSort` and `OS_HeapSort32` shall call an ARM comparison routine of the program's own in SVC mode, with the two words in R0 and R1 and its workspace in R12, and shall sort by the flags it returns. | HLD-R15 |

## 5. Interfaces

### 5.1 The command line

| Form | Effect |
|---|---|
| `runarm32 IMAGE [ARGS...]` | Runs an Absolute or AIF image as the application. The arguments are joined with single spaces into one tail. If the file's type is &FFC, it runs as a Utility through `mod_cli("Run IMAGE ARGS")`. |
| `runarm32 --obey FILE OFFSET N ARG1..ARGN [--obey ...]` | Continues each Obey file from byte OFFSET with its N arguments, innermost first. Bad arguments give exit status 2. |
| `runarm32 --cli-hex HEX` | Decodes a command and runs it with `os_cli()` in this process. |
| `runarm32 --trace ...` | Must be the first argument. Turns on the trace on standard output and starts the watch thread. |
| `runarm32 --dir DIR ...` | Makes DIR the current directory first. It comes after `--trace`. |
| `runarm32 --26bit ...` | Hands the process to `runarm26` beside it, with the arguments that follow. |
| `runarm32 --help` | Prints the usage on standard error and exits with 0. |

The exit status is the application's return code ANDed with &FF. It is 1 when the application ended with an error that no handler took, when the image could not be loaded, or when an Obey file, a command or a Utility failed. It is 2 with no arguments or with bad `--obey` arguments. OS_ExitAndDie exits with R2 ANDed with &FF when R1 is &58454241 ("ABEX"), and with 0 otherwise.

### 5.2 The SWIs it answers

The kernel layer in `on_swi()` answers these SWIs. The bridge itself answers OS_Exit (&11), OS_GenerateError (&2B), OS_EnterOS (&16), OS_LeaveOS (&7C) and OS_SynchroniseCodeAreas (&6E) when it is called directly.

| SWI | Number | Behaviour |
|---|---|---|
| OS_GetEnv | &10 | R0 the command line at &70001000, R1 the slot's top, R2 the start time at &70001400. |
| OS_IntOn, OS_IntOff | &13, &14 | Do nothing. The bridge keeps the I bit. |
| OS_Control | &0F | R0 the error handler, R1 its buffer, R2 the escape handler and R3 the event handler, each set where it is not 0. The old values are returned. |
| OS_SetEnv | &12 | R0 the exit handler, R1 the memory limit, and R4 to R7 the undefined instruction, prefetch abort, data abort and address exception handlers, each set where it is not 0. R2 returns the slot's top and R3 0. The old values are returned. |
| OS_ChangeEnvironment | &40 | See [environment handlers](#34-callbacks-tickers-and-environment-handlers). A number above 16 gives &1E5 `Bad environment number`. |
| OS_ReadDefaultHandler | &55 | R1 = `&FFE0F000 + 4n`, R2 = R3 = 0. A number above 16 gives &1E5. |
| OS_AddCallBack | &54 | Adds a callback to the calling task. |
| OS_CallAfter, OS_CallEvery | &3B, &3C | Add a ticker. |
| OS_RemoveTickerEvent | &3D | Removes matching tickers. |
| OS_ReadSysInfo | &58 | See the table below. |
| OS_ExitAndDie | &50 | Removes the module that R3 names, if any, and exits. |
| Wimp_StartTask | &400DE | Starts a child runarm32. |
| Wimp_SlotSize | &400EC | See below. |
| OS_PlatformFeatures | &6D | Reason 0 returns R0 = 1 (changed code must be synchronised) and R1 = 0. Other reasons give &1E6. |
| FPEmulator_Version | &40480 | R0 = 439. |
| OS_SynchroniseCodeAreas | &6E | Through OS_CallASWI: invalidates translated code over all memory, or over R1 to R2 when bit 0 of R0 is set. |
| OS_CallASWI, OS_CallASWIR12 | &6F, &71 | Call the SWI in R10 or R12. |
| OS_ValidateAddress | &3A | Clears C when every byte from R0 up to R1 is valid memory. Sets C otherwise, and when R1 is below R0. |
| OS_ReadDynamicArea | &5C | -1 gives the application space: R0 &8000, R1 the slot's size, R2 &FFF8000. 1 and &81 give the RMA: R0 &60000000, R1 &10000000 and, for &81, R2 &10000000. An area of this process gives its base, size and maximum. Other numbers go to the loaded modules and then to libriscos. |
| OS_DynamicArea | &66 | Reasons 0 (create), 1 (remove), 2 (read details) and 3 (enumerate). |
| OS_ChangeDynamicArea | &2A | Grows or shrinks an area of this process by R1, and returns in R1 the number of bytes moved. Other areas go to the loaded modules and then to libriscos. |
| OS_Module | &1E | See below. |
| OS_ServiceCall | &30 | Passes R0 to R9 to each loaded module's service entry until R1 becomes 0. |
| OS_Claim, OS_AddToVector | &1F, &47 | Record a vector claim. A 65th gives &1E1 `No room for another vector claim`. |
| OS_Release | &20 | Removes a recorded claim, or gives &1A1 `Bad vector release`. |
| OS_CallAVector | &34 | For InsV, while a key goes through its claimants, puts the byte in R0 into the keyboard buffer. Otherwise does nothing. |
| OS_Byte | &06 | 13 and 14 disable and enable an event for the process's ARM modules. 138 and 153 into buffer 0 put a byte in while a key goes through InsV. Every other OS_Byte goes to libriscos. |
| Wimp_Poll, Wimp_PollIdle | &400C7, &400E1 | Give a key that an InsV claimant put in, if one waits. Otherwise they go to libriscos. |
| XRunARM32_InsVNext | &DFF00 | For runarm32's own use: the end of InsV's chain of claimants. |

Wimp_SlotSize sets the slot when R0 is not negative. The size is clamped to at least 4 KB and at most &FFF8000, and rounded up to 4 KB. A non-negative R1 sets the "next" slot, which starts at 640 KB. It returns R0 the slot's size, R1 the next slot, and R2 the space left above the slot's top.

OS_ReadSysInfo answers these reasons:

| Reason | Result |
|---|---|
| 0 | R0 = &00200000 |
| 1 | R0 = 28, R1 = 1, R2 = 0 |
| 2 | R0 = &FFFFFF00, R1 to R4 = 0 |
| 3, 4, 5 | R0 = R1 = 0 |
| 6 | Kernel items: one item in R2 when R1 is 0, or a list ending in -1 at R1 written to R2. Items 69, 70, 77, 78, 79 and 80 give zero-page addresses. Others give 0. |
| 7 | R1 to R3 = 0 |
| 8 | R0 to R2 = 0 |
| 9 | With R1 0 or 6, R0 points at `RISC OS 5.30 (ROSLIN runarm32)`. Otherwise R0 = 0. |
| 12, 14 | R0 = 0 |
| 15 | R0 = 15, R1 = 0 |
| Others | &1EC `Unknown OS_ReadSysInfo call` |

OS_Module answers these reasons:

| Reason | Behaviour |
|---|---|
| 0, 1 (Run, Load) | Loads the file that R1 names, with the rest of the string as the tail. Errors are &100 with the load's text. Reason 0 loads and does not enter. |
| 2 (Enter) | Enters the module that R1 names as the application, with R2 its parameters. Not found, or a stand-in, gives &102 `Module not found`. No start code gives &103 `This module has no start code`. |
| 4 (Delete) | Finalises and drops the module that R1 names. |
| 5 | Returns the RMA's free space from OS_Heap 1 in R2 and R3. |
| 6 (Claim) | Claims R3 bytes in the RMA and returns the block in R2, or &101 `Not enough memory in module area`. |
| 7 (Free) | Frees the block in R2. An address that is not a block gives OS_Heap's error. |
| 8, 9 | Do nothing. |
| 10 (Insert from memory) | Loads the module at R1, whose length is in the word before it, from a block of the RMA. The image is copied. |
| 13 (Extend) | Changes the block in R2 by R3 bytes through OS_Heap 4. |
| 18 (Lookup) | Finds the title in R1, which ends at a space or `%`. A native title gets a stand-in. Returns R1 the index, R2 0, R3 the base, R4 the private word's value and R5 0. |
| 24 (Claim aligned) | R4 must be a power of two of at least 4, or &117 `Bad alignment request`. The block comes from OS_Heap 7, and reason 7 frees it. |
| Others | &1E6 `OS_Module n is not in runarm32` |

ArtworksRenderer's and GDraw's SWIs are answered as [section 3.12](#312-native-artworksrenderer-and-gdraw) says. OS_File goes to libriscos, and for an ARM program R6 is put back as it was except for reasons 20 to 23, which return the file's type there.

Every other SWI goes to libriscos: the Wimp and VDU SWIs ([the Wimp and VDU](../key/K06-swi-wimp-vdu.md)), the graphics SWIs ([graphics SWIs](../key/K07-swi-graphics.md)) and the system SWIs ([system SWIs](../key/K08-swi-system.md)).

### 5.3 The module header

runarm32 reads these words of a module's header. Each is an offset from the module's base.

| Offset | Field |
|---|---|
| +&00 | Start code |
| +&04 | Initialisation code. Bit 31 set marks a squeezed module. |
| +&08 | Finalisation code. Bit 31 is ignored. |
| +&0C | Service call handler |
| +&10 | Title string |
| +&14 | Help string |
| +&18 | Command table |
| +&1C | SWI chunk base number |
| +&20 | SWI handler code |

A module's version is read from its help string: the number after the first tab, or from column 16 when there is no tab. A version string becomes units times 100 plus hundredths, so `1.03` is 103 and `0.2` is 20.

### 5.4 Trace output

Trace lines go to standard error and start with `runarm32: `. They show:

- each SWI with R0 to R4 on entry and on exit, and its error's text with the address that made the call
- the names given to OS_File, OS_Find and OS_CLI
- the pairs that OS_ReadVduVariables asked for and gave
- the blocks of Wimp_CreateWindow, Wimp_PlotIcon, Wimp_SendMessage, Wimp_ReportError and the Wimp's other calls on windows, icons, drags, the pointer and the caret
- the text that Font_Paint, OS_Write0 and OS_WriteN are given, the boxes and matrices of printing and transformed plots, and the URLs and socket data of the network's calls
- each command given to `mod_cli()`
- the text of an [indirected](../glossary.md#i) text icon from Wimp_GetIconState
- the messages 17 to 19 that Wimp_Poll and Wimp_PollIdle return
- each module placed and each module absorbed by the shadow policy
- the watch thread's samples

OS_ReadMonotonicTime (&42), OS_Mouse (&1C), OS_Byte &98, and a Wimp_Poll or Wimp_PollIdle that returns event 0, are left out, because a program that waits in a loop makes very many of them.

The watch thread wakes every 5 s. When no SWI has been made since the last wake, it prints up to eight of the bridge's PC samples with their counts and module offsets, and then resets the samples.

### 5.5 The commands it adds

| Command | Behaviour |
|---|---|
| `RMEnsure title version [command]` | Succeeds when the loaded module's version, or the native module's RISC OS 5.30 version, is at least the version given. Otherwise it runs the command, or gives `Module X not present` or `Module X is too old`. |
| `RMLoad file [tail]` | Loads a module. |
| `RMRun file [tail]` | Loads a module and, if it has start code, enters it as the application. |
| `RMKill title` | Finalises and drops a loaded module. For a native title with no loaded module it does nothing. Otherwise an unknown title gives `Module 'X' not found`. |
| `WimpSlot [-min] N[K\|M] [-next N] [-max N]` | Sets the slot to the first size given by `-min`, `-next` or a bare number. `-max` is read and ignored. |
| `WimpTask command` | Starts the command as a task in another runarm32. |
| `AemuExecute command` | The process becomes [runarm26](M19-runarm26.md), which carries on from this line of the Obey file. |
| `Modules` | Lists the loaded ARM modules with their number, position, workspace and title. |
| `RMTidy`, `RMClear`, `WimpMode` | Accepted and do nothing. |
| A loaded module's command | Entered as described in [the command-line hook](#38-the-command-line-hook). |
| `Run FILE`, `/FILE`, `FILE` | Runs an ARM file, as described in [the command-line hook](#38-the-command-line-hook). |

### 5.6 What it uses

| From | What |
|---|---|
| [The SWI layer](../key/K05-swi-layer.md) | The 32-bit-clean process in `libriscos/lowmem.c`, and `swix_regs32()` and `swix_carry_now`. |
| [The OS layer](../key/K04-libriscos-os.md) | `os_cli()`, `os_obey_from()`, `os_set_cli_hook()`, `os_start_task()`, `os_read_var()`, `os_set_var()`, `os_gstrans()`, `ro_file_type()`, `ro_file_path()`, `ro_canonical_name()`, `ro_run_path_find()` and `ro_is_arm_code()`, and the hand-over in `libriscos/os.cpp`. |
| [The Wimp and VDU](../key/K06-swi-wimp-vdu.md) | The Wimp and VDU SWIs, null pacing, and `swix_screen_memory()`, which takes the 64 MB of screen memory at &7C000000. |
| [Graphics SWIs](../key/K07-swi-graphics.md) | The Draw, DrawFile, sprite, ColourTrans, font and JPEG SWIs, linked into the program. |
| [System SWIs](../key/K08-swi-system.md) | OS_Heap for the RMA, FileSwitch, MessageTrans, Territory and the rest. |
| [RISC_OSLib](../key/K09-risc-oslib.md) | The objects in `out/<target>/rosc`, linked into the program. |
| [wimpd](../key/K01-wimpd.md) | System variables, and the starting of child tasks. |
| BOX's ARM container | `armrun.cpp`, `bridge.c`, `fpa.c` and `arm/SharedCLibrary,ffa` from `rosgd/runtime/armrun` in BOX's A7232ToolChain tree, and BOX's musl build of dynarmic (`lib/libarmrun-engine.a`), built with `DYNARMIC_EXTERNAL_SIGNALS`. |
| Linux | `mmap()` with `MAP_FIXED_NOREPLACE` and `MAP_NORESERVE` at low fixed addresses, `mprotect()`, `sigaction()`, `/proc/self/exe`, `clock_gettime()` and POSIX threads. |

The bridge is given these callbacks in `struct arm_ops` (`bridge.h`): `on_swi()`, `on_handler()`, `on_valid()`, `on_ended()`, `on_poll()` and `on_fault()`, with the SVC stack's top at &72100000 and the shared FPA state. The gate callback runs the native renderers' entries, and the native callback the one routine that `abibox.c` puts in place of ARM code.

## 6. Configuration and files

### 6.1 The address map

The constants are in `apps/runarm32/runarm32.h`.

| Range | Size | Use |
|---|---|---|
| &00008000 to &0FFFFFFF | Up to &FFF8000 | Application space. Reserved with no access, then readable and writable up to the slot's top. |
| &10000000 to &10FFFFFF | 16 MB | The host's stack (`lowmem.c`) |
| &12000000 upwards | | runarm32's own image |
| &20000000 to &5FFFFFFF | 1 GB | The host's heap (`lowmem.c`) |
| &60000000 to &6FFFFFFF | 256 MB | The RMA |
| &70000000 to &71FFFFFF | 32 MB | The system heap |
| &72000000 to &720FFFFF | 1 MB | The SVC stack, with its top at &72100000 |
| &73000000 to &7BFFFFFF | 144 MB | Dynamic areas |
| &7C000000 to &7FFFFFFF | 64 MB | Screen memory |
| &FFE00000 to &FFE0FFFF | | The bridge's gateway addresses. Never memory. |
| &FFFF0000 to &FFFF7FFF | 32 KB | Zero page |

`on_valid()` accepts an address range that lies inside the slot, the RMA, the system heap, the SVC stack, zero page, an existing dynamic area or screen memory.

### 6.2 Fixed places

| Address | Content |
|---|---|
| &70000000 | Eight error blocks of 256 bytes, used in turn. The text is cut to 251 characters. |
| &70001000 | OS_GetEnv's command line, 1 KB |
| &70001400 | OS_GetEnv's start time, five bytes |
| &70001800 | OS_ReadSysInfo 9's name string |
| &70002000 | The buffer for a FileSwitch name cut at its first space |
| &FFFF0108 | IRQsema |
| &FFFF010C | MetroGnome, set on every SWI |
| &FFFF0FE8 | The C library's counter |
| &FFFF0FEC | RISC_OSLib's word |
| &FFFF0FF0 | The C library's word |
| &FFFF0FF8 | DomainId |

### 6.3 Dynamic areas

Each dynamic area is reserved with no access at its maximum size and made readable and writable as it grows, in whole 4 KB pages. On a kernel with larger pages, the memory is opened in the host's pages, and the size that the program sees stays in 4 KB pages. A gap of 64 KB follows each area. When R1 is -1, the area gets the next number, starting at 256. Any other R1 is used as the area's number. R3 must be -1, because an area at a given address is refused. When R5 is -1, the maximum is 64 MB. The maximum is never less than the initial size in R2. Reason 0 returns the number in R1, the base in R3 and the maximum in R5. The name in R8 is kept, up to 31 characters. The handler and workspace are kept and returned by reason 2, but never called. The address range of a removed area is not used again.

### 6.4 Variables

| Name | Kind | Effect |
|---|---|---|
| `RUNARM32_TRACE` | Linux environment | Any value, even an empty one, turns on the trace to standard error. It does not start the watch thread. |
| `RunARM32$Trace` | System variable | A file name prefix. The trace is appended to `<value>.<pid>`. |
| `RunARM32$RunImage` | System variable, read by libriscos | The path of runarm32 to put in front of ARM code. Without it, `runarm32` is found on the `PATH`. |
| `RunARM$Shadowable` | Linux environment | Extra module titles, separated by commas or spaces, that ARM modules may replace. |
| `Boot$OSVersion` | System variable | Set to `530` if unset or empty. |
| `System$Path` | System variable | Set to `$ROSLIN_RES/System/` if unset or empty, with `$ROSLIN_HOME/System/` before it when that is a directory. |
| `ROSLIN_RES` | Linux environment | The resources root. The default is `/roslin/res`. |
| `RUNARM_ARM_GDRAW` | Linux environment | Loads GDraw's ARM module in place of our own answers to its SWIs. |
| `RUNARM_WATCH`, `RUNARM_INSV`, `RUNARM_FAULT_DUMP`, `AWRENDER_TRACE` | Linux environment | Debugging aids: a watched address, the keys put in through InsV, the stack at a fault, and ArtworksRenderer's calls. |
| `Wimp$NullPace` | System variable, read by libriscos | The pacing of null events, which applies to programs under runarm32 as to any other. |

The allowlist of native titles that an ARM module may replace is MimeMap, Squash, ZLib, CompressPNG, CompressJPEG, BootCommands, ColourPicker and SharedCLibrary. The 51 native titles in libriscos's `native_modules[]` include UtilityModule 5.30, FileSwitch 2.92, WindowManager 5.87, SharedCLibrary 6.23, FPEmulator 4.39, Toolbox 1.60, HostFS 2.06, Aemulor 2.36, ArtworksRenderer 2.16 and GDraw 3.12.

### 6.5 Build

The rules are in the `Makefile` ([the build](../key/K20-build-test.md)).

- `ARMRUN` is `$(MOD_SRC)/runtime/armrun`, where `MOD_SRC` is BOX's A7232ToolChain `rosgd` tree.
- `out/gen/runarm32_scl.h` is made from `$(ARMRUN)/arm/SharedCLibrary,ffa` by `$(MOD_SRC)/tools/bin2c.py`. It defines `armrun_sharedclib[]` and `ARMRUN_SHAREDCLIB_SIZE`.
- `out/<target>/runarm32` is compiled with `zig cc` and `zig c++` for each target, and linked static, not position-independent, with `-Wl,--image-base=0x12000000`. It links the Draw module objects, DrawFile, RISC_OSLib's objects, the JPEG objects, libriscos (`out/<target>/lib.a`) and dynarmic's `libarmrun-engine.a`. The dynarmic build is chosen by `ARMRUN_DYN_aarch64` and `ARMRUN_DYN_x86_64`.
- runarm32 is part of the `linux` target for each of `TARGETS`. It is not built for the Mac host.
- `tools/build-image.sh` copies runarm32 into the image's `sys/bin`, where libriscos finds it on the `PATH`.
- The test images in `out/arm32` are assembled from `tests/arm32/*.s` by BOX's rosasm (`ROSASM`, by default `$(MOD_SRC)/../rosasm/target/release/rosasm`), and their code area is cut out by `$(MOD_SRC)/tools/elftext.py`. Each image's `.expected` file is copied beside it.

## 7. Errors and limits

### 7.1 Errors

| Number | Text | Cause |
|---|---|---|
| &1E6 | `SWI not known` | OS_CallASWI or OS_CallASWIR12 calling itself |
| &1E6 | Various | A dynamic area failure, an unknown OS_DynamicArea or OS_PlatformFeatures reason, a failed Wimp_StartTask, or an unknown OS_Module reason |
| &1E5 | `Bad environment number` | OS_ChangeEnvironment or OS_ReadDefaultHandler above 16 |
| &1E1 | `No room for another ticker event` | A 33rd ticker |
| &1E1 | `No room for another vector claim` | A 65th vector claim |
| &1EC | `Unknown OS_ReadSysInfo call` | An unknown reason |
| &100 | The load's text | OS_Module 0 or 1 failed, for example `File 'x' not found`, `This is not a relocatable module`, `Squeezed module is damaged`, `No room for another module`, `Not enough memory in the module area`, or the module's own initialisation error |
| &1FF | The load's text | OS_Module 10 failed |
| &105 | `This is not a relocatable module` | OS_Module 10 with a block too short to be a module, or outside the RMA |
| &101 | `Not enough memory in module area` | An RMA claim failed |
| &102 | `Module not found` | OS_Module 2, 4 or 18 for an unknown title |
| &103 | `This module has no start code` | OS_Module 2 for a module without start code |
| &117 | `Bad alignment request` | OS_Module 24 with a bad alignment |
| &1A1 | `Bad vector release` | OS_Release of a claim that was not made |

The dynamic-area texts are `No such dynamic area`, `Unable to move memory`, `Not enough memory for a dynamic area`, `A dynamic area at a given address is not on ROSLIN` and `OS_DynamicArea reason not on ROSLIN`. When OS_ChangeDynamicArea fails, R1 is 0.

A module entry that ends with an error from the bridge but with V clear is given the text `The module's code failed`. A Utility that ends that way gives `The utility failed`.

An error raised without the X bit is turned by the bridge into a call of the program's error handler. With no handler, the task ends, `on_ended()` records the text, and the text is printed on standard output.

A region that cannot be mapped gives `runarm32: &ADDR (N bytes) could not be mapped: <reason>` and exit status 1. A failure to create the engine gives `runarm32: the engine could not start` and a result of 1.

### 7.2 Limits

| Limit | Value |
|---|---|
| Slot at start | 16 MB |
| Slot, most | &FFF8000 bytes |
| Slot, least through Wimp_SlotSize | 4 KB |
| RMA | 256 MB |
| System heap | 32 MB |
| SVC stack | 1 MB |
| Dynamic areas | 32, within 144 MB of addresses |
| Dynamic area maximum when not given | 64 MB |
| Screen memory | 64 MB |
| Zero page | 32 KB |
| Error buffers | 8 of 256 bytes, 251 characters of text |
| Command line | 1024 bytes |
| Arguments of `runarm32 IMAGE` joined | 1024 bytes |
| Command passed to a child task | 2000 characters, in a line of 4200 bytes; decoded up to 2100 bytes |
| Modules, stand-ins included | 64 |
| Vector claims | 64 |
| Tickers | 32 |
| Nested ARM engines | 8 (`ARM_DEPTH`) |
| Utility workspace and stack | 1 KB |
| Watch thread | Every 5 s, up to 8 samples |
| Time unit for tickers and MetroGnome | Centiseconds, from `CLOCK_MONOTONIC` |

### 7.3 Concurrency

runarm32 runs one guest application task in each process. `ro_main()` runs on `lowmem.c`'s program thread. The engine has no thread of its own: `arm_task_run()` runs on the calling thread. The only other thread is the optional watch thread, which reads the counters `swis_made`, `swi_now` and `swi_depth` and calls `arm_stats_samples()` and `arm_stats_reset()`.

A SWI can call back into ARM code: a module entry, SharedCLibrary, a service call or a Utility. Each such call runs on a nested engine through `arm_task_call()`, up to eight deep. The current task and the SVC stack pointer are saved and restored around each SWI, so nesting stays correct.

There are no interrupts. Callbacks and tickers are entered only at safe points. A task waiting in Wimp_Poll runs no ARM code, and so enters no tickers until the poll returns.

Separate runarm32 processes share only wimpd's state: the system variables and the Wimp.

### 7.4 Security

runarm32 needs no privilege and does not run in a [cell](../01-high-level-design.md#103-cells). Its isolation is the Linux process. The guest can write over runarm32's own memory, but not over another process's. The guest reaches files and everything else only through libriscos's SWIs, with the user's rights. `RunARM$Shadowable` lets a user load ARM modules over native ones.

## 8. Verification

The test driver `tests/arm32test.c` takes `arm32test --box OUT WIMPD RES APPS HOME NAME [OBEY]`:

1. It sets `ROSLIN_WIMPD` to `/tmp/roslin-<leaf of OUT>-wimpd.sock` and `ROSLIN_RES` to RES.
2. Except for `scl`, it starts a private wimpd with `--theme Classic` and waits up to 5 s for its socket.
3. It runs `APPS/runarm32 APPS/arm32/NAME,ff8`. For `cli` it adds the arguments `one two`. For `obey` it runs `APPS/runarm32 --obey APPS/arm32/obeytest,feb 0 0` instead. Standard output goes to `OUT/NAME.out`.
4. It compares the output byte for byte with `APPS/arm32/NAME.expected`, the output of RISC OS 5.30 on the [farm](../glossary.md#f).
5. It prints `PASS arm32-NAME: N bytes, the same as RISC OS 5.30's`, or `FAIL` with both texts, and then `ALL PASSED: 0 failed` or `FAILED: n failed`.

The suites are rows of `tests/suites.tab` ([the build and test system](../key/K20-build-test.md#71-a-row-of-testssuitestab)). They run in a box, with a time limit of 120 s each unless the table says otherwise. The `arm26-*` suites, which use the same driver, are [runarm26's](M19-runarm26.md).

| Suite | What it shows | Requirements |
|---|---|---|
| `arm32-cli` | Text output, OS_GetEnv's command line and memory limit, the monotonic clock, and OS_Exit with "ABEX" and 7 | M14-R04, M14-R06, M14-R20 |
| `arm32-swi` | X-form errors, error &1E6 for an unknown SWI, R1 to R9 kept, a bad reason's error, and a non-X error with no handler reported | M14-R07, M14-R08, M14-R20 |
| `arm32-aif` | An AIF header's code runs, and the entry is reached through it | M14-R04 |
| `arm32-env` | An error handler of the program's own, with the error in its buffer, an exit handler, and the default handlers | M14-R11 |
| `arm32-calls` | A callback, an OS_CallAfter ticker once, an OS_CallEvery ticker at least three times, and OS_RemoveTickerEvent | M14-R09 |
| `arm32-areas` | OS_ReadDynamicArea of the module area, 1 and &81 | |
| `arm32-sort` | `OS_HeapSort` and `OS_HeapSort32` with a comparison routine of the program's own (R2 above 5), and a block sort by one | M14-R27 |
| `arm32-fpa` | FPA instructions through the native FPA: FLT and FIX with each rounding, the sums, SQT, ABS, RND, compares, STF and LDF, SFM and LFM, and the FPSR | |
| `arm32-smc` | Code the program writes and runs, with OS_SynchroniseCodeAreas over all memory and over a range | |
| `arm32-modes` | USR and SVC through OS_EnterOS and OS_LeaveOS and through MSR, a SWI from SVC mode, and the flags across a SWI | |
| `arm32-nulls` | A Wimp task polling for null events is paced, Wimp_PollIdle's times are kept, and a ticker is still entered. The expected output is ROSLIN's own, because RISC OS does not pace nulls. | M14-R09 |
| `arm32-outsprite` | Output switched to a sprite whose memory the program reads and writes between its plots: each plot is in memory when the SWI returns. The expected numbers are from the kernel's sources. | |
| `arm32-obey` | An Obey file run as libriscos hands it over: RMEnsure of native and ARM modules, RMLoad of the test module `Arm32Test` 1.05 (its initialisation, its SWI chunk &5AE40, its command `*Arm32Hello` and its finalisation), RMKill, a Utility, and an image that finds the module with OS_Module 18 | M14-R13, M14-R15, M14-R17, M14-R18 |

These suites are manual and need private programs, which `tests/run-box.sh` copies in only when `ROSLIN_PRIVATE` is set and removes after the run:

| Suite | What it shows | Requirements |
|---|---|---|
| `arm32-scl` | md5sum's digest, and the SHA-256 of djpeg's PPM file, both the same as RISC OS 5.30's, under 5.30's SharedCLibrary. It passes when the programs are absent. | M14-R16 |
| `arm32-ovation` | Ovation Pro's own `!Run`, run with `runarm32 --trace --obey`, reaches Wimp_Initialise (&400C0) and Wimp_Poll (&400C7) and is still running after 25 s | M14-R18, M14-R19 |
| `arm32-apps` | !Meteors and !MineHunt from RISC OS 5.30's HardDisc4, double-clicked in the filer: icon, window, keys and clicks, and Quit with no error box | M14-R01, M14-R16 |
| `ports-ovation`, `ports-ovation-book`, `ovation-samples` | Ovation Pro under runarm32 on the desktop, with documents | M14-R01 |
| `arm32-store` | !Store under runarm32 fetching a package | M14-R01 |

Ovation Pro is not distributed with ROSLIN. The suites that use it need a private copy.

The desktop tests set `RunARM32$RunImage` to the staged runarm32 and `RunARM32$Trace` to a file in the output directory. The harness in `tests/arm32/bench/` times the engine and is not part of any suite.

## 9. Known limitations

- Vector claims are only recorded, except for keys: InsV's claimants and, for event 11, EventV's are called for each key that Wimp_Poll gives. OS_CallAVector calls no claimant.
- OS_ServiceCall reaches only this process's ARM modules.
- OS_Module answers reasons 0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 13, 18 and 24 only.
- OS_DynamicArea refuses an area at a given base address and every reason beyond 0 to 3. Area handlers are kept but never called.
- Callbacks and tickers run only at safe points. A task asleep in Wimp_Poll with null events masked enters no tickers.
- The guest can write over runarm32's own memory. `on_valid()` ignores whether an access is a write.
- OS_IntOn and OS_IntOff do nothing.
- Wimp_SlotSize's "next" slot is remembered and returned, but not applied to child tasks.
- With `runarm32 IMAGE ARGS...`, the arguments are joined with single spaces before the command line is built, so the original quoting of the Linux arguments is lost.
- runarm32 invalidates translated code after its own loads of images, modules and Utilities, and on OS_SynchroniseCodeAreas. It does not invalidate code that the program loads itself with OS_File or OS_GBPB.
- A fault in native code during a SWI is not recovered, and the process ends.
- runarm32 runs only on Linux. It needs fixed mappings from &8000, so `vm.mmap_min_addr` must not be more than 32 KB.

## 10. Related documents

- [The high-level design](../01-high-level-design.md), for the kinds of program and the 32-bit-clean process
- [runarm26](M19-runarm26.md), the same sources built for 26-bit programs
- [The glossary](../glossary.md)
- [The SWI layer and the 32-bit-clean process](../key/K05-swi-layer.md), which answers the SWIs that runarm32 passes on
- [libriscos: the OS layer](../key/K04-libriscos-os.md), which decides when a file is ARM code and hands Obey files over
- [The Wimp and VDU on RISC OS blocks](../key/K06-swi-wimp-vdu.md), which supplies the Wimp SWIs and paints screen memory
- [Graphics SWIs](../key/K07-swi-graphics.md), linked into runarm32
- [System SWIs](../key/K08-swi-system.md), including OS_Heap, which runs the RMA
- [RISC_OSLib and RISC OS's own C programs](../key/K09-risc-oslib.md), the other programs on the register layer
- [wimpd, the window server](../key/K01-wimpd.md), which holds the system variables and starts tasks
- [Build, packaging and test system](../key/K20-build-test.md), for the build rules and the suites
- [BBC BASIC](../key/K15-bbc-basic.md), which runs BASIC programs, which are not ARM code
- [Task Manager, Free, Pinboard and the Hourglass](M01-desktop-tasks.md), which marks ARM tasks
- [RISC OS's applications](M10-riscos-apps.md), which are built from source and do not need runarm32
- [TaskWindow and Throwback](M05-taskwindow-throwback.md), from whose shell ARM programs can be started
