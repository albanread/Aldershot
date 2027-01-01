# K05 The SWI layer and the 32-bit-clean process

The SWI layer is the part of [libriscos](../glossary.md#l), ROSLIN's user-space library, that answers RISC OS system calls inside the calling program. A program written for RISC OS calls a [SWI](../glossary.md#s) by number, with ten 32-bit registers. ROSLIN's Linux kernel has no SWIs, so the layer finds the SWI in a table, reads the registers by the SWI's signature, runs a handler that turns RISC OS's registers and blocks into libriscos's [typed calls](../glossary.md#t), and writes the results back. The 32-bit-clean process is the run-time arrangement, in `libriscos/lowmem.c`, that lets RISC OS's own C programs keep addresses in `int`s while they run as 64-bit Linux processes. A [32-bit-clean process](../glossary.md#t) is one whose image, heap, stack and arguments all lie below 2 GB.

## 1. Purpose

The component exists so that programs written for RISC OS run on ROSLIN with their RISC OS calls and memory layouts unchanged. It serves four kinds of caller:

- C programs that use the RISC OS C library's SWI interface, `_swix()`, `_swi()` and `_kernel_swi()`;
- RISC OS's own C programs (Edit, Draw, Paint, PipeDream, StrongED, StrongHelp and the Toolbox, RISC OS's library of ready-made window objects), most of which call SWIs through [RISC_OSLib](../glossary.md#r)'s [veneers](../glossary.md#v);
- language runtimes (BBC BASIC's `SYS`, Lua, Tcl, Forth, Mojo) that call SWIs on arrays of registers;
- [runarm32](../minor/M14-runarm32.md), which passes the SWIs of classic ARM code to the same table.

The component also gives such programs the fault reports, error boxes and standard output that RISC OS 5.30's C library gives. RISC OS 5.30 is the release of RISC OS that ROSLIN's behaviour is compared with.

## 2. Scope and context

The component covers these files:

| File | Contents |
|---|---|
| `libriscos/swix.c` | The dispatcher, the entry points, the built-in table, registration of further tables, the low memory ring, and the SWIs answered in the file itself |
| `libriscos/swix_internal.h` | The internal header shared by every `swix_*` file |
| `libriscos/swix_classic.c` | 77 SWIs: those that RISC OS's own C programs call and no other file answers, and the kernel's 23 conversions, which any program may call |
| `libriscos/swix_misc.c` | 10 SWIs for Draw and Paint, in the rosc set |
| `libriscos/swix_report.c` | Wimp_ReportError as RISC OS 5.30's Wimp gives it |
| `libriscos/swix_log.c`, `libriscos/swix_log.h` | The log of missing and partly answered SWIs, and the trace |
| `libriscos/swix_names.c` | A generated table of 1388 SWI names |
| `libriscos/swix_rosc.h` | The header shared by the rosc set, the files that answer SWIs for RISC OS's own C programs: mode variables, mode flags and the sprite and font calls they share |
| `libriscos/riscosc/swis.h`, `libriscos/riscosc/kernel.h` | The public headers of the RISC OS C library's SWI interface |
| `libriscos/riscosc_kernel.c` | The `kernel.h` functions other than `_kernel_swi()` |
| `libriscos/lowmem.c` | The 32-bit-clean process |
| `rlib/rlib_roslin.h` | The SWI gate of RISC_OSLib's veneers |

The handlers for most Wimp, VDU, graphics and system SWIs live in other files. They are specified in [the Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md), [the graphics SWIs](K07-swi-graphics.md) and [the system SWIs](K08-swi-system.md). This document specifies how every SWI reaches its handler, and the handlers in the files listed above.

```mermaid
flowchart TD
    CProg["C program: _swix, _swi"]
    Rlib["RISC_OSLib veneers: rlib_swi"]
    Lang["BASIC, Lua, Tcl, Forth: swix_regs"]
    Arm["runarm32"]
    Disp["Dispatcher in swix.c"]
    Libs["Registered library tables"]
    Table["Built-in table"]
    Log["SWI log"]
    Typed["Typed calls of the Wimp client and the OS layer"]
    Wimpd["wimpd"]
    Low["lowmem.c: low heap, low stack, faults"]
    CProg --> Disp
    Rlib --> Disp
    Lang --> Disp
    Arm --> Disp
    Disp --> Libs
    Disp --> Table
    Disp --> Log
    Libs --> Typed
    Table --> Typed
    Typed --> Wimpd
    Low -.-> CProg
    Low -.-> Rlib
```

The whole layer runs inside the calling program's process. It is linked into every program through `lib.a`, or is in `libroslin.so.0` for the programs that share it. The rosc set is the group of handler files, among them `libriscos/swix_misc.c`, that only RISC OS's own C programs need. The files of the rosc set and `libriscos/lowmem.c` are linked only into RISC OS's own C programs, runarm32 and the tests built like them (see [Configuration](#11-configuration)).

## 3. Responsibilities

The component:

1. provides the RISC OS C library's SWI entry points, `_swix()`, `_swi()`, `_kernel_swi()`, `_kernel_swi_c()` and `_kernel_last_oserror()`, and its OS veneers such as `_kernel_osbyte()` and `_kernel_osfile()`;
2. holds the built-in SWI table of 246 entries and finds a SWI in it by number;
3. lets libraries linked into a program add SWI tables of their own, which are searched before the built-in table, and add handlers for OS_ServiceCall;
4. converts each register between the caller's form and the handler's form according to the SWI's signature;
5. provides further entry points for language runtimes and for RISC_OSLib: `swix_regs()`, `swix_regs32()`, `swix_signature()`, `swix_number()`, `swix_library_call()` and `swix_builtin()`;
6. answers Wimp_Poll and Wimp_PollIdle, the SWIs of [Declaritive](K13-declaritive.md), ROSLIN's JSON-declared window library, OS_GBPB's directory reads, OS_FSControl, OS_Module's memory reasons, the Hourglass SWIs, Wimp_StartTask, TaskWindow_TaskInfo, OS_SWINumberToString, OS_SWINumberFromString, OS_ReadMonotonicTime and OS_ServiceCall;
7. answers the SWIs that RISC OS's own C programs need and no other file answers;
8. reports errors in boxes as RISC OS 5.30's Wimp does;
9. logs each SWI that a program calls and the layer lacks or answers only in part, and traces or times SWIs on request;
10. names every known SWI by its number;
11. makes the process of a RISC OS program 32-bit clean, and reports its faults as RISC OS 5.30's C library does;
12. sends such a program's standard output to the VDU while a redraw or a sprite has the output.

## 4. Requirements

- **K05-R01** The layer shall answer every SWI inside the calling process, without a system call made for the SWI itself ([HLD-R14](../01-high-level-design.md#3-design-requirements)).
- **K05-R02** A handler shall turn a RISC OS register and block layout into typed calls and back, and shall keep no window state that changes the Wimp's behaviour ([HLD-R14](../01-high-level-design.md#3-design-requirements)).
- **K05-R03** The dispatcher shall find a SWI by its number with the [X bit](../glossary.md#x) (0x20000, which asks for an error to be returned rather than raised) cleared, searching the registered library tables in registration order before the built-in table.
- **K05-R04** The dispatcher shall serve every number from OS_WriteI (&100) to OS_WriteI+255 (&1FF) through one table entry.
- **K05-R05** A call to a SWI that no table holds shall return error &1E6 with the text `SWI &<number> not known`.
- **K05-R06** `_swix()` shall read each input register by the SWI's input signature and write each requested output by its output signature.
- **K05-R07** `_swix()` shall refuse a mask with the `_BLOCK` bit (bit 11) set, with error &1E6.
- **K05-R08** In an LP64 process, `_kernel_swi()` shall refuse any SWI whose input signature names a pointer register, with error &1E6.
- **K05-R09** `swix_regs32()` shall sign-extend all ten registers on entry, and shall fail with error &1E6 when a pointer output lies above 4 GB.
- **K05-R10** A SWI called without the X bit through `_swi()` or `rlib_swi_psr()` that fails shall report its error in a box and end the program with exit status 1.
- **K05-R11** `_swix()` shall restore the outer call's output signature, carry and SWI number when a nested call returns.
- **K05-R12** Wimp_Poll and Wimp_PollIdle shall drop each user message whose action is not 0 and that the task did not ask for, and poll again.
- **K05-R13** Wimp_PollIdle shall return by the time given in R2 at the latest, measured on the monotonic clock in centiseconds.
- **K05-R14** Declaritive_Dispatch shall give its result block and its three strings in one allocation, placed below 2 GB whenever the process can map memory there and no runtime has given its own arena ([HLD-R15](../01-high-level-design.md#3-design-requirements)).
- **K05-R15** Each SWI that a program calls and the layer lacks, or answers only in part, shall be recorded in that program's SWI log with its registers and its caller.
- **K05-R16** The SWI log shall be written whole to a temporary file and renamed into place.
- **K05-R27** When copies of a program run together, the log shall count the calls of each. A line taken out of the file shall not be written again unless the call is made again.
- **K05-R28** Each line of the log shall have the day of the last such call and the release it was made on.
- **K05-R29** A SWI that `OS_SWINumberFromString` is asked for by a name that ROSLIN does not know shall have one line in the log, which says that it was asked for by name.
- **K05-R30** The log of an ARM program shall have that program's name, and shall hold the calls that runarm32 itself refuses.
- **K05-R17** Wimp_ReportError shall show a program error first as the `may have gone wrong` box, with Continue, Quit and Describe.
- **K05-R18** In a 32-bit-clean process, the heap, the program's main stack and its argument strings shall lie below 2 GB ([HLD-R15](../01-high-level-design.md#3-design-requirements)).
- **K05-R19** A fault in a 32-bit-clean program shall end that program and no other, unless the program's own handler or the uncaught-trap rule lets it continue ([HLD-R04](../01-high-level-design.md#3-design-requirements)).
- **K05-R20** A fault that a 32-bit-clean program does not catch shall be reported with RISC OS 5.30's C library error number and text.
- **K05-R21** A fault while the heap lock is held, or while a request to [wimpd](../glossary.md#w), the window server, is half sent, shall end the program at once without a box.
- **K05-R22** A signal other than SIGSEGV, SIGBUS, SIGILL, SIGFPE, SIGINT and SIGABRT shall keep Linux's default action, or be ignored, when a RISC OS program sets a handler for it.
- **K05-R23** No two registered library tables shall hold the same SWI number.
- **K05-R24** The SWI layer shall register the SWI table of every file in `lib.a` that has one in every program that calls a SWI, whether the program is linked static or on `libroslin.so`.
- **K05-R25** When a file in `lib.a` that registers a SWI table is not named in the list of `libriscos/swix_tables.c`, or registers its table from a constructor, the build shall fail.
- **K05-R26** The kernel's conversions, OS_ConvertFileSize &EC to OS_ConvertSpacedInteger4 &E8, shall be in `libriscos/swix_classic.c`'s table and so in every program that calls a SWI, as on RISC OS, where any program may call them.

## 5. Interfaces provided

### 5.1 The RISC OS C library interface

These functions are declared in `libriscos/riscosc/swis.h` and `libriscos/riscosc/kernel.h`.

| Function | Behaviour |
|---|---|
| `_swix(int swi_no, unsigned mask, ...)` | Calls the SWI. Returns NULL, or an error block, which is usually the calling thread's. Never ends the program. |
| `_swi(int swi_no, unsigned mask, ...)` | As `_swix()`, but an error goes to `swix_fatal()`. Returns the register that `_RETURN(n)` names (R0 by default). For `_RETURN(_FLAGS)` it returns `_C` when the SWI set the carry, and 0 otherwise. |
| `_kernel_swi(int no, _kernel_swi_regs *in, _kernel_swi_regs *out)` | Calls the SWI on ten `int` registers. In a 32-bit-clean process it goes through `swix_regs32()`, and after an error R0 of `out` is the error block's address. |
| `_kernel_swi_c(no, in, out, int *carry)` | As `_kernel_swi()`. `*carry` is 1 when the call succeeded and the SWI set the carry, and 0 otherwise. |
| `_kernel_last_oserror()` | The thread's last error, if its text is not empty. The error is never cleared. In a 32-bit-clean program the program thread's error block is below 2 GB. |
| `_kernel_osbyte()`, `_kernel_osword()`, `_kernel_osfile()`, `_kernel_osgbpb()`, `_kernel_osfind()`, `_kernel_osargs()`, `_kernel_osbget()`, `_kernel_osbput()` | Veneers over `_swix()`. Each returns `_kernel_ERROR` (-2) when the SWI fails. `_kernel_osbyte()` returns the low byte of R1, the low byte of R2 in bits 8 to 15, and C in bit 16. `_kernel_osgbpb()` returns -1 when C is set. `_kernel_osbget()` returns -1 when C is set, which marks the end of the file. |
| `_kernel_getenv()` | Reads a [system variable](../glossary.md#s), and falls back to the process environment when the variable is missing or empty. A variable found in neither gives error &124 `System variable not found`. |
| `_kernel_oscli()` | Runs a `*` command. Returns 1, or `_kernel_ERROR` (-2). |
| `_kernel_alloc(words, &block)` | Allocates `words` words of 4 bytes with `malloc()`, and returns the number given, or 0. |
| `_kernel_register_slotextend()` | Records the slot-extend handler and returns the previous one. The handler is never called. |

`libriscos/riscosc/swis.h` also defines the numbers of the SWIs that `libriscos/swix.c` answers, such as `OS_WriteC` (0x00), `OS_WriteI` (0x100) and the `Socket_` and `AcornSSL_` SWIs.

The mask word of `_swix()` and `_swi()` has this layout:

| Macro | Bits | Meaning |
|---|---|---|
| `_IN(i)` | `1 << i`, bits 0 to 9 | Register Ri is an input |
| `_OUT(i)` | `1 << (31 - i)`, bits 22 to 31 | Register Ri is an output, written to the next argument |
| `_OUT(_FLAGS)` | bit 21 | The flags are an output |
| `_BLOCK(i)` | bit 11, with i in bits 12 to 15 | Refused on ROSLIN |
| `_RETURN(i)` | `i << 16` | The register `_swi()` returns; 0xF means the flags |
| `_N`, `_Z`, `_C`, `_V` | `1 << 31`, `1 << 30`, `1 << 29`, `1 << 28` | The flag bits written for `_OUT(_FLAGS)` |

### 5.2 Entry points for runtimes and libraries

| Function | Behaviour | Callers |
|---|---|---|
| `swix_regs(int no, uintptr_t r[10], char out[11])` | Calls the SWI on whole registers. Integer inputs are sign-extended from 32 bits. `out` receives the output signature. | Lua, Tcl, Forth, the Forth and language host, the BASIC bridge |
| `swix_regs32(int n, uint32_t r[10])` | Calls the SWI on ten 32-bit registers. Returns the error, or NULL. | `rlib/rlib_roslin.h`, runarm32, `_kernel_swi()` in a 32-bit-clean process |
| `swix_signature(no, in, out, &name)` | Gives the two signatures and the name. Returns 0 if the SWI is known and -1 if not. | The BASIC bridge |
| `swix_number(name)` | Gives the number of `Name` or `XName` (the X form adds 0x20000), or -1. Libraries are searched first. | Lua, Tcl, the language host |
| `swix_register(e, n)` | Adds a library's table of `n` entries. | The list of `libriscos/swix_tables.c` for the tables of `lib.a`; constructors for the object sets linked whole (rosc, the Draw module, DrawFile, JPEG, the Toolbox, SparkFS) |
| `swix_tables_register()` | Registers every table of `lib.a` once, by the list of `libriscos/swix_tables.c`. Each table's file gives a function `swix_NAME_register()`, which the list names; the list's reference takes the file's member into a static link. | `find()`, `swix_number()` and `swix_library_call()` in `swix.c`, before their first search |
| `swix_set_sort_hook(fn)` | Sets the call through which OS_HeapSort runs a program's own comparison routine. | runarm32 |
| `swix_add_service(handler)` | Adds an OS_ServiceCall handler. | The Toolbox |
| `swix_builtin(number, r)` | Calls the built-in table's handler, ignoring the libraries. | The Toolbox's Wimp_Poll filter, Mojo |
| `swix_library_call(number, r, &found)` | Calls only a registered library's handler. | Mojo, PDriver_SelectDriver |
| `swix_set_low(base, size, addr)` | Puts Declaritive_Dispatch's block in a runtime's own arena. | BBC BASIC |
| `swix_set_ptr(ptr)` | Gives `swix_bp()` a translator from a 32-bit block word to a host pointer. | BBC BASIC |
| `swix_monotonic_cs()` | The monotonic clock in centiseconds, as an `unsigned int`. It is the clock that Wimp_PollIdle compares R2 with. | BBC BASIC, OS_Mouse |
| `swix_swi_name(number)` | The name of any SWI in `libriscos/swix_names.c`, without the X, found by binary search, or NULL. | The SWI log |
| `swix_registered_twice(buf, n)` | Counts the SWI numbers that two library tables both hold, and puts their names in `buf`. | The dispatcher, `tests/swistest.cpp`, `tests/libtest.c` |
| `swix_set_redraw(begin, end)`, `swix_set_colour_hook(fn)` | Let a runtime draw a program's VDU output in a redraw, and set its colours. These are specified with the VDU handlers in [the Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md). | BBC BASIC |
| `swix_fatal(n, error)` | Prints `<name>: <text> (error &N)` to standard error, shows the error in a box titled `Error`, and calls `exit(1)`. | `_swi()`, `rlib_swi_psr()` |

### 5.3 Internal interface for handlers

These names are used only by libriscos's own files. Most are declared in `libriscos/swix_internal.h` and `libriscos/swix_log.h`. `swix_report()`, `swix_program_error()`, `swix_clean32` and `swix_polls` are declared with `extern` in the files that use them, such as `libriscos/lowmem.c`.

| Name | Meaning |
|---|---|
| `reg` | The handler's register type, `uintptr_t` |
| `struct swix_entry` | One table entry (see [Data structures](#7-data-structures)) |
| `swix_fail(num, fmt, ...)` | Fills the thread's error block and returns it |
| `swix_out_now` | Set by a handler to replace the output signature for one call |
| `swix_carry_now` | Set by a handler to -1 (no change), 0 or 1 for the C flag |
| `swix_swi_now` | The number of the SWI being dispatched |
| `swix_name(p, buf, n)` | A RISC OS name ended by any control character, as a C string. It returns `p` itself when the name ends at a NUL. A name too long for `buf` gives an empty string, never a shortened name. |
| `swix_bp(word)` | A host pointer from a 32-bit block word, with 0 giving NULL |
| `swix_part(reason, fmt, ...)` | Marks the current call as answered in part, for the log |
| `swix_log_quiet(on)` | Stops the log for calls that are expected to miss |
| `swix_log_asked(name)` | Logs a SWI that was asked for by a name that is not known |
| `swix_log_refused(number, r, message)` | Logs a refusal that is not libriscos's: runarm32's own SWIs |
| `swix_log_program(path)` | Names the program that the log is for, from its file: runarm32 gives the ARM program's. What was counted before goes to the log of the name before |
| `swix_report(num, text, flags, name, sprite, buttons)` | Wimp_ReportError for libriscos's own boxes; returns the button chosen |
| `swix_program_error(n)` | 1 if `n` is a program error |
| `swix_clean32` | 1 in a 32-bit-clean process |
| `swix_polls` | The number of Wimp_Poll and Wimp_PollIdle calls made |

### 5.4 The RISC_OSLib gate

`rlib/rlib_roslin.h` gives RISC_OSLib's veneers `rlib_swi_psr(n, r, psr)`, `rlib_swi(n, r)`, `rlib_regs()` and `ADDR(p)`. The `psr` argument is the ARM processor status register word, which holds the N, Z, C and V flags in bits 31 to 28. `rlib_swi_psr()` calls `swix_regs32()`, clears V, and sets or clears C when the SWI gave a carry. On an error without the X bit it calls `swix_fatal()`. On an error with the X bit it puts the error block's address in R0 and sets V. N and Z are left as they were. `rlib_swi(n, r)` is `rlib_swi_psr()` with a PSR of 0. `rlib_regs()` sets R0 to R5 and clears R6 to R9. `ADDR(p)` gives a pointer as a 32-bit word. Pointer registers reach the handler sign-extended by `swix_regs32()`. The comment at the top of the header calls them zero-extended, and the code, not the comment, gives the behaviour.

### 5.5 The link-time contract

A RISC OS program built on RISC_OSLib is compiled with the Makefile's `RLIB_CFLAGS`, which hold `-Dsignal=ro_signal -Dputs=ro_puts -Dprintf=ro_printf -Dputchar=ro_putchar`, and with `-Dmain=ro_main`. Programs that are not built on RISC_OSLib, such as StrongHelp, take at least `-Dmain=ro_main`. Each is linked with `lowmem.o`, which is `libriscos/lowmem.c` compiled with `-fno-PIE`. `libriscos/lowmem.c` then supplies:

- `main()`, which runs the program's `ro_main()` (see [process start](#84-start-of-a-32-bit-clean-process));
- `malloc()`, `free()`, `calloc()`, `realloc()`, `aligned_alloc()`, `posix_memalign()`, `memalign()` and `malloc_usable_size()`, which replace musl's;
- `ro_signal()`, which records the program's signal handlers and installs the fault handler (see [a fault](#85-a-fault-in-a-32-bit-clean-process));
- `ro_printf()`, `ro_puts()` and `ro_putchar()`, which send output to the VDU while a redraw or a sprite has the output, and otherwise to standard output;
- `ro_trap_resume`, a `jmp_buf` pointer that the Toolbox's event library sets so that the program can go on at its next poll after a trap.

### 5.6 SWIs answered

The built-in table in `libriscos/swix.c` holds 246 entries. Many of them call handlers in other files. The SWIs answered by code in this component's files are these.

| File | SWIs |
|---|---|
| `libriscos/swix.c` | Wimp_Poll &400C7, Wimp_PollIdle &400E1, Wimp_StartTask &400DE, the 16 Declaritive SWIs &C0380 to &C038C and &C0390 to &C0392, OS_GBPB &0C (reasons 9 to 12), OS_FSControl &29 (reasons 0 and 1, logged as partial, and 2, 3, 4, 18, 21, 26, 27, 31 and 37), OS_Module &1E (reasons 6, 7 and 13), Hourglass &406C0 to &406C5, TaskWindow_TaskInfo &43380, OS_SWINumberToString &38, OS_SWINumberFromString &39, OS_BinaryToDecimal &28, OS_ReadMonotonicTime &42, OS_ServiceCall &30 |
| `libriscos/swix_classic.c` | 77 SWIs, among them OS_ChangeEnvironment &40, OS_CheckModeValid &3F, OS_ScreenMode &65, OS_Memory &68, OS_ReadLine &0E and &7D, OS_HeapSort &4F and &7F, OS_ReadUnsigned &21, OS_ReadSysInfo &58, OS_PlatformFeatures &6D, OS_DynamicArea &66, OS_ReadDynamicArea &5C (which answers RISC OS's own areas 0 to 6 too), OS_ValidateAddress &3A, OS_CLI &05, Wimp_ReadSysInfo &400F2, Wimp_ReportError &400DF, the Territory tables, DragAnObject_Start &49C40, PDriver_SelectDriver &80158 and Font_Caret &40087; and the kernel's conversions, OS_ConvertHex8 &D4, OS_ConvertCardinal1 to 4 &D5 to &D8, OS_ConvertInteger1 to 4 &D9 to &DC, OS_ConvertBinary1 to 4 &DD to &E0, OS_ConvertSpacedCardinal1 to 4 &E1 to &E4, OS_ConvertSpacedInteger1 to 4 &E5 to &E8, OS_ConvertFixedFileSize &EB and OS_ConvertFileSize &EC, which any program may call (K05-R26) |
| `libriscos/swix_misc.c` | Wimp_BaseOfSprites &400EA, Wimp_ReadPixTrans &400ED, Wimp_SpriteOp &400E9 (reason 36 itself, the others passed on), Wimp_Extend &400FB (reasons 11, 13 and 15), Wimp_CreateWindow &400C1, ColourPicker_OpenDialogue to ColourPicker_ReadDialogue &47702 to &47705 and DragAnObject_Stop &49C41 |

Because libraries are searched first, `libriscos/swix_classic.c`'s Wimp_ReportError replaces the table's. When the rosc set is linked, `libriscos/swix_misc.c`'s Wimp_CreateWindow and Wimp_SpriteOp replace the table's, and call the table's handlers for the work they do not do themselves.

### 5.7 Files and streams

| Output | Where | Form |
|---|---|---|
| SWI log | `$ROSLIN_SWILOG/<program>,fff`, or `$ROSLIN_HOME/SWILogs/<program>,fff` (else `$HOME`) | One header line, then one line per entry (see [the log entry](#75-the-log-entry)) |
| SWI trace, `_swix()` and `_swi()` calls | Standard error | Lines `swix: <name> @<time>` and `swix: <name> -> ok +<n>us`, or `-> <error text> +<n>us`. The time is in microseconds and n is how long the call took |
| SWI trace, `swix_regs32()` calls | Standard error, or `<value>.<pid>` when `ROSLIN_SWI_TRACE` begins with `/` | Lines `swi32: <name> &<number>`, then the ten registers in hexadecimal, then `-> ok`, `->` and the ten registers out, or `-> error &<number> <text>` |
| SWI profile | Standard error | `swiprof:` lines, printed once at the first Wimp_Poll that gives a redraw event |

## 6. Interfaces required

| From | What the layer uses |
|---|---|
| [the Wimp client](K03-libriscos-wimp.md) | `wimp_poll_given()`, `wimp_poll_word()`, `wimp_pace_nulls()`, `wimp_error_message()`, `wimp_report_error()`, `wimp_report_error_ex()`, `wimp_hourglass()`, `wimp_current_task()`, `wimp_task_name()`, `wimp_read_palette()`, `wimp_pool_area()`, `wimp_set_pointer_shape()`, `wimp_sprite_size()`, `wimp_get_furniture()`, `wimp_request_busy`, and the `wimp_event` layout |
| [the Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md) | The `wb_*` Wimp handlers, `swix_wimp_before_poll()`, `swix_wimp_fix_event()`, `swix_message_wanted()`, and the VDU handlers such as `swix_os_writec()` and `swix_vdu_stdout()` |
| [the OS layer](K04-libriscos-os.md) | `os_cli()`, `os_start_task()`, `os_read_var()`, `ro_host_path()`, `ro_leaf_name()`, `ro_file_type()`, `ro_access()`, `ro_type_name()`, `ro_canonical_name()` |
| [the system SWIs](K08-swi-system.md) | The FileSwitch, OS, MessageTrans, font, socket, SSL, URL and Toolbox handlers declared in `libriscos/swix_internal.h` |
| [the graphics SWIs](K07-swi-graphics.md) | The tables that the graphics files register, and OS_SpriteOp &2E for DragAnObject_Start |
| [Declaritive](K13-declaritive.md) | `decl_initialise()`, `decl_dispatch()` and the other `decl_*` calls behind the Declaritive SWIs |
| [RISC_OSLib](K09-risc-oslib.md) | The veneers that call `rlib_swi()` |
| [TaskWindow and Throwback](../minor/M05-taskwindow-throwback.md) | The throwback calls, `taskwindow_in_task_window()`, and the line editor used by OS_ReadLine |
| [shared libraries](../minor/M16-shared-libraries.md) | `worker_wake_fd()`, `worker_wake_drain()` and `worker_fault()`, `taskmanager_enumerate_tasks()`, and the colour picker calls |
| [the game pane](../minor/M07-gamepane.md), [sound](K16-sound.md), [printing](K19-printing.md) | The GamePane, Synth and PDriver handlers |
| [build and test](K20-build-test.md) | The Makefile's link rules, `tools/swis-table.py`, `tools/rlib-stage.py`, `tools/toolbox-stage.py` and `tools/symbolise.sh` |
| Linux | `mmap()` with `MAP_FIXED_NOREPLACE`, threads with a given stack, `sigaction()` and `sigaltstack()`, `ucontext_t`, `/proc/self/exe`, `msync()`, `CLOCK_MONOTONIC`, and a static musl link that allows `malloc()` to be replaced |
| macOS | The host build of `libriscos/swix.c`, without `libriscos/lowmem.c` |

## 7. Data structures

### 7.1 The table entry

```c
struct swix_entry {
    int number;
    const char *name, *in, *out;
    _kernel_oserror *(*fn)(reg *r);
};
```

`in` and `out` are the SWI's signatures. A signature has one character for each of R0 to R9: `-` for a register that is not used, `i` for an integer and `p` for a pointer. The handler receives an array of ten `reg` values, reads its inputs from it and writes its outputs into it. The built-in table's `struct swi` has the same layout, and the dispatcher casts between the two.

### 7.2 The error block and the registers

| Type | Layout | Notes |
|---|---|---|
| `_kernel_oserror` | `int errnum; char errmess[252];`, 256 bytes | Each thread has one in `libriscos/swix.c`, which `swix_fail()` fills and returns. It is defined once, guarded by `DECL_OSERROR_DEFINED`, so that Declaritive's error is the same type. |
| `_kernel_swi_regs` | `int r[10];` | The registers of `_kernel_swi()` |

### 7.3 The registration lists

| Variable | Size | Contents |
|---|---|---|
| `extra[]`, `nextra[]`, `nlists` | 32 lists | Library tables, searched in the order they were registered |
| `services[]` | 8 handlers | OS_ServiceCall handlers |

### 7.4 The Declaritive_Dispatch block

The block is eleven 32-bit words followed by three NUL-terminated strings, in one allocation.

| Word | Contents |
|---|---|
| 0 | The event kind |
| 1 | The window |
| 2, 3, 4 | The addresses of the name, id and value strings, as `int`s, or as the runtime's own addresses after `swix_set_low()`; 0 when the address is not below 2 GB |
| 5 | The number |
| 6, 7 | x and y |
| 8 | The mask |
| 9 | When to poll again: the monotonic time plus the idle time rounded up to centiseconds, with bit 0 set, or 0 |
| 10 | The flags: bit 0, made by a link; bit 1, about a part of the node |

The three strings are never NULL. An absent string is empty.

R2-R4 give the same three strings as whole pointers. Words 2-4 serve only a 32-bit-clean program and BBC BASIC. A 64-bit caller reads R2-R4, because the ring lies below 2 GB only where the process can map memory there. The ring is mapped at 1 GB, or at the next free 256 MB step below 2 GB, and on the heap when nothing below 2 GB can be mapped. In that case words 2-4 are 0.

### 7.5 The log entry

Each entry holds the SWI number without the X bit, the reason (-1 for none), a count, the kind (`none` or `part`), the low 32 bits of the ten registers of the first call, a name of up to 47 characters, a note of up to 119 characters and a caller of up to 199 characters. The log holds at most 512 entries. A SWI that no table names takes its name from `swix_swi_name()`, or `SWI_&<number>` when that has none. Double quotes and line ends in a note become single quotes.

The file starts with one header line, `# SWIs <program> called that ROSLIN's libriscos lacks (none) or has in part (part): docs/SWIS.md`. Each further line has this form, with the number given as at least five hexadecimal digits and `reason=-` for none:

```
&400F2 Wimp_ReadSysInfo reason=9 count=1 kind=part R0=&9 ... R9=&0 caller=main+0x40<... last=2026-12-28 release=rr35 note="..."
```

`last` is the day of the last such call, and `release` is the release of that day, from `/roslin/VERSION` (`-` where there is none, as on a Mac). Both are `-` in a line that rr34 or earlier wrote.

A name has a line of another kind, once for each name, as `swix_log_name()` and `swix_log_asked()` write it:

```
name "NoSuch_Thing" why="SWI asked for by its name, not on ROSLIN" last=2026-12-28 release=rr35
```

Each write takes a lock (`flock`) on the log's directory, reads the file again, and adds what this process has counted since its last write. So copies of a program that run together do not lose each other's counts.

An entry of kind `none` has the note `not in libriscos's table`.

A thread-local stack of 16 records keeps the registers of each call as they came in, so that a nested call does not lose the outer call's registers.

### 7.6 The low heap of a 32-bit-clean process

| Part | Value |
|---|---|
| Region | 0x20000000 to 0x60000000, 1 GB, reserved with `MAP_NORESERVE` |
| Block header | 16 bytes, holding the size; bit 0 is set while a small block is on a free list |
| Alignment | 16 bytes |
| Small blocks | Up to 32768 bytes, in 64 classes, four to each power of two from 16, each class with its own last-in, first-out free list |
| Large blocks | First fit from an address-ordered list of free extents, merged with their neighbours when freed, and split when the remainder is at least 32768 + 32 bytes |
| New memory | Taken from the unused top of the region |
| Guard | One mutex, with a per-thread flag that says the thread holds it |

### 7.7 Other state

| Structure | File | Contents |
|---|---|---|
| Low memory ring | `libriscos/swix.c` | 4 MB at 0x40000000, used cyclically, 8-byte rounding |
| Profile table | `libriscos/swix.c` | 160 entries of name, nanoseconds and count |
| Dynamic areas | `libriscos/swix_classic.c` | 8 areas, numbered 256 to 263, each with a base, a size, a maximum and a name |
| Environment handlers | `libriscos/swix_classic.c` | 17 records of address, R12 value and buffer. MemoryLimit (0) and ApplicationSpace (14) start as 0x60000000. |
| Pointer shapes | `libriscos/swix_misc.c` | 5 records of name and active point |
| Pooled sprite areas | `libriscos/swix_misc.c` | 8 sprite areas that a program has given to the Wimp's sprite pool |
| Program errors | `libriscos/swix_report.c` | The Wimp's list of program-error numbers, such as &105, &10E and &1E6 |

## 8. Behaviour

### 8.1 A call through `_swix()`

1. `_swix()` saves `swix_out_now`, `swix_carry_now` and `swix_swi_now`, and counts one more level of nesting.
2. The dispatcher finds the SWI. On the first search it registers the tables of `lib.a` by the list of `libriscos/swix_tables.c` (`swix_classic.c`, `swix_heap.c`, `swix_pdriver.cpp`, `swix_territory.c`, `swix_workers.c`, `swix_view3d.c`), and prints once to standard error any SWI that two libraries both registered.
3. The search clears the X bit (0x20000) and records the number. A number from &100 to &1FF selects the shared OS_WriteI entry.
4. If no table holds the SWI, the low 32 bits of each input are logged, and the call fails with &1E6 `SWI &<number> not known`.
5. If the mask has the `_BLOCK` bit, the call is logged as partial and fails with &1E6 `<name>: _BLOCK is not on ROSLIN`.
6. Each input register is read by the input signature. A pointer is read whole. In a 32-bit-clean process its low 32 bits are taken and sign-extended. In an LP64 process a pointer whose low 32 bits are 0 becomes 0, and one whose low 32 bits are all ones becomes -1. An integer is read as an `int` and sign-extended.
7. The handler runs. On x86-64 the floating-point divide-by-zero trap is masked while it runs.
8. If the error is &1E6 and its text contains `not on ROSLIN`, the call is logged as partial.
9. On an error, the error is returned. Otherwise the ten registers are kept for `_swi()`'s `_RETURN(n)`, and each requested output is written by the output signature, or by `swix_out_now` if the handler set it. A pointer output is written as a `void *`. Any other output, including one marked `-`, is written as an `int`. A NULL destination is skipped.
10. For `_OUT(_FLAGS)` the flags word is `_C` if the handler set the carry, and 0 otherwise.
11. When the call was nested inside another handler, the saved values are put back.

`swix_regs()`, `swix_regs32()`, `_kernel_swi()` and `_swi()` do not save and restore the nested state. `swix_regs()` and `swix_regs32()` search and log as `_swix()` does, and convert the registers as [their entries](#52-entry-points-for-runtimes-and-libraries) describe. Neither has a `_BLOCK` check or a profile, and `swix_regs()` is not traced.

```mermaid
sequenceDiagram
    participant P as Program
    participant S as _swix
    participant F as find
    participant H as Handler
    participant L as SWI log
    P->>S: number, mask, arguments
    S->>F: number
    F-->>S: entry or none
    alt no entry
        S->>L: kind=none
        S-->>P: error &1E6
    else entry found
        S->>H: ten registers by signature
        H-->>S: NULL or error
        S->>L: kind=part if not on ROSLIN
        S-->>P: outputs written, or error
    end
```

### 8.2 A call from RISC_OSLib

1. The veneer fills ten 32-bit registers and calls `rlib_swi_psr()`.
2. `swix_regs32()` sign-extends every register, pointers included, so that -1 arrives as RISC OS's "none".
3. The handler runs, with logging.
4. A pointer output above 4 GB fails with &1E6 `<name> gave an address above 4 GB`. Pointer and integer outputs are truncated to 32 bits. Registers marked `-` are left unchanged. The registers are given back after an error too.
5. `rlib_swi_psr()` sets the flags as described in [the RISC_OSLib gate](#54-the-risc_oslib-gate).

### 8.3 Wimp_Poll and Wimp_PollIdle

1. The poll count is increased. If the program left a redraw open, `swix_wimp_before_poll()` ends it as Wimp_GetRectangle would.
2. For Wimp_PollIdle, the wait in milliseconds is ten times the difference between R2 and the monotonic clock in centiseconds, or 0 if R2 has passed.
3. If R0 bit 22 is set and R3 is not 0, the word at R3 is watched as a [poll word](../glossary.md#p), with the wake descriptor of the Worker pool, the thread pool of [the shared libraries](../minor/M16-shared-libraries.md). A word watched by the previous poll and not named by this one stops being watched.
4. Wimp_Poll paces a program that spins on null events. Wimp_PollIdle is not paced.
5. The typed poll, `wimp_poll_given()`, is made with R0 as the mask. An error from it is returned with the Wimp client's error number and its text for that number.
6. A user message (reason 17 or 18) whose action, at offset 16 of the block, the task did not ask for is dropped, and the poll is made again with the idle wait recomputed. A message with action 0 (Message_Quit) is always delivered, and so is every message when the task asked for all of them.
7. The event is kept for Declaritive_Dispatch. The first redraw event prints the profile when profiling is on.
8. The event's block is copied to R1 when R1 is not 0, and R0 is set to the reason. For a poll word event the block holds the word's address and then its value.
9. The block is converted to the layout a RISC OS program expects.

```mermaid
stateDiagram-v2
    [*] --> Waiting
    Waiting --> Filtering : event from wimpd or a null
    Filtering --> Waiting : message not wanted
    Filtering --> Delivered : event wanted
    Waiting --> Failed : poll error
    Delivered --> [*]
    Failed --> [*]
```

### 8.4 Start of a 32-bit-clean process

1. `main()` copies the argument strings with the low heap. The first allocation reserves the heap at 0x20000000. If the heap cannot be mapped, the program writes `lowmem: the heap below 2 GB could not be mapped` and aborts.
2. `swix_clean32` is set to 1.
3. A 16 MB stack is mapped at 0x10000000 with `MAP_FIXED_NOREPLACE`. When that place is taken, as it can be by the brk heap that Linux places up to 1 GB above the program on arm64, the stack is mapped at 0x11000000, the 16 MB below runarm32's code. If neither can be mapped, the program writes `lowmem: the stack below 2 GB could not be mapped` and returns 1.
4. A thread starts on that stack. If it cannot start, the program writes `lowmem: the program's thread could not start` and returns 1. The thread records itself as the program thread, sends SIGSEGV, SIGBUS, SIGILL and SIGFPE to the fault handler on a 256 KB alternate stack, maps a read-only page at address 0 where Linux allows it, and on x86-64 turns on the floating-point divide-by-zero trap unless `ROSLIN_FPE` begins with `0`.
5. The thread calls `ro_main()`.
6. `main()` waits for the thread and returns `ro_main()`'s result.

The image itself is low because the program is linked static and not position-independent.

The program thread's thread-local storage is not low: the C library maps it wherever it likes when there are more than 2 KB of it. The last error is kept there for every other thread, so before `ro_main()` runs, `swix_error_in_image()` moves the program thread's error block into the image. RISC_OSLib's veneers carry an error's address in an int, and `wimpt_noerr()` gives it back to OS_GenerateError.

### 8.5 A fault in a 32-bit-clean process

1. On AArch64, a SIGSEGV below address 4096 caused by an integer load (LDR in its offset, indexed and register forms, LDP or LDPSW) sets the destination registers to 0, writes back the base where the instruction does, steps past the instruction and continues. This makes page zero read as zeros.
2. A fault while the thread holds the heap lock ends the program at once.
3. A fault on a thread other than the program thread goes to the Worker pool's `worker_fault()`, which fails that thread's job and lets the thread go on. If there is no pool, or the pool does not take the fault, the program ends at once.
4. A fault while a request to wimpd is half sent or unanswered ends the program at once.
5. To end at once, the handler writes two lines to standard error, one naming the program counter and the cause and one that `tools/symbolise.sh` can read. It then restores the signal's default action and raises the signal again, so the process ends by that signal. If the raise returns, the process ends with `_exit()` and status 128 plus the signal number.
6. Otherwise the fault is written to standard error as a line naming the signal, the program counter, the address and the caller. On AArch64 the line also holds up to 8 callers read from the frame records on the program's stack. A second line follows that `tools/symbolise.sh` can read.
7. The program's last error is set to RISC OS 5.30's C library number and text (see [Errors and failure](#10-errors-and-failure)).
8. An uncaught trap is a SIGSEGV or SIGBUS in a 32-bit-clean process with no program handler, at an address from 0x80000000 to 0xFFFFFFFF, made by an integer load or store of at most 4 bytes, when no box is already showing. On x86-64 it also needs `ro_trap_resume` to be set. For one, the box `Uncaught trap: Internal error: undefined instruction at &<pc>, pc = <pc>: registers at <address>` is shown, and the program goes on at its next poll through `ro_trap_resume`. On AArch64, when no resume point is set, the instruction is stepped past: a load gives 0, and the base register is written back for the pre-indexed and post-indexed forms.
9. If the program has no handler, or its handler faulted again before another poll, the error is reported through `swix_report()` with a Cancel button and an extra button, Postmortem. The error number is a program error, so the `may have gone wrong` box of [Wimp_ReportError](#86-wimp_reporterror) comes first. Continue resumes at the next poll where that is possible. Postmortem writes a line to standard error. The box `Return code too large` follows, the signal's default action is restored, and the signal is raised again so that the program ends. Where `swix_report()` is not linked, the box `Unrecoverable internal error (<text>), must exit immediately` is shown instead.
10. If the program has a handler, the handler is called, and the poll count is recorded so that a second fault before the next poll is known to come from the handler.

```mermaid
flowchart TD
    Fault["Signal"]
    Zero["Page-zero load on AArch64"]
    Heap["Heap lock held"]
    Other["Not the program thread"]
    Req["Request to wimpd half done"]
    Trap["Uncaught trap"]
    Handler["Program handler set"]
    Box["Error boxes, then end"]
    Fault --> Zero
    Zero -->|"yes"| Cont["Continue with 0"]
    Zero -->|"no"| Heap
    Heap -->|"yes"| End["End at once"]
    Heap -->|"no"| Other
    Other -->|"yes"| Worker["Worker pool fails the job"]
    Other -->|"no"| Req
    Req -->|"yes"| End
    Req -->|"no"| Trap
    Trap -->|"yes"| Resume["Uncaught trap box, go on"]
    Trap -->|"no"| Handler
    Handler -->|"yes"| Call["Call the handler"]
    Handler -->|"no"| Box
```

### 8.6 Wimp_ReportError

1. The name is read from R2, without a leading `\`, up to the first control character and at most 63 characters.
2. The title is `Error` when there is no name, the name itself when R1 bit 4 is set, and otherwise `Message from <name>`.
3. When R1 bit 8 is set (a new-style report), R3 names the sprite and R5 the extra buttons. When there is a name and no sprite, the sprite is `!` followed by the name in lower case, cut to 15 characters in all. A program error's boxes have that sprite whether bit 8 is set or not. Any other error's box has a sprite only when it is set.
4. A program error is an error number with bit 31 set, a number of the form &1Bxxxxxx, or a number in the Wimp's list. For one, the first box says `<name> may have gone wrong. Click Continue to try to resume or Quit to stop <name>.`, with `Application` in place of a missing name.
5. Describe shows the error itself with the program's buttons, and that answer is returned. Continue returns R1 bits 24 to 27, or 1. Quit returns R1 bits 28 to 31, or 2 when R1 bit 1 allows Cancel, and otherwise ends the program with `exit(1)`.
6. Any other error is shown in one box.
7. R1 is set to the answer, which is at least 1.

R4, the sprite area, is ignored. The Wimp's sprite pool is always used.

The table in `libriscos/swix.c` also holds a simpler Wimp_ReportError, which uses R2 as the title. Because `libriscos/swix_classic.c`'s table is always registered and libraries are searched first, that entry is never reached through the dispatcher.

### 8.7 Logging a missing or partial SWI

1. If logging is quiet, nothing is done.
2. On the first miss, the log's path is chosen. `ROSLIN_SWILOG` set to `off` or `0` turns the log off. When `ROSLIN_SWILOG` is unset or empty and neither `ROSLIN_HOME` nor `HOME` is set, the log is off too. The directory is made with mode 0755, and an exit handler is registered so that the log is written again when the program ends.
3. The existing log is read once, so that counts accumulate across runs.
4. The program's name is the leaf of `/proc/self/exe`. When the leaf is `!Run`, `!RunImage` or `RunImage`, with or without a type suffix, or is empty or begins `Engine-`, the parent directory's name is used. A leading `!` is dropped, `/`, `,` and `.` become `_`, and a trailing `_` with three hexadecimal digits is dropped. The name is at most 63 characters, and `program` when nothing is left. On macOS the name is `getprogname()`.
5. A call with the same number, reason, kind and note as an existing entry increases its count. Any other call makes a new entry, while fewer than 512 entries exist, with the first call's registers and up to three caller frames. The frames are named from the image's symbol table and skip the layer's own gate functions and RISC_OSLib's veneers.
6. The log file is written again each time a new entry is made.
7. A handler that calls `swix_part()` gives the reason itself. When the log is made from a `... not on ROSLIN` error, the reason is R0 as it came in, except that for OS_SpriteOp it is the low byte of R0.

### 8.8 OS_GBPB directory reads

1. Reasons 1 to 4 go to the file handle handlers. Reasons 5 to 8 are logged as partial and fail with &1E6. Reasons outside 1 to 12 fail with &1E6.
2. R1 names the directory, which is turned into a host path. A directory that cannot be opened is tried as an archive, and otherwise fails with &D6 `Directory '<name>' not found`.
3. R6, when it is neither 0 nor -1, is a wildcard with `*` and `#`, ended by a space or a control character, at most 255 characters long, and matched without regard to case. Names that begin with `.` are skipped.
4. The names are sorted by leaf without regard to case, as FileCore and HostFS give them.
5. R4 matches are skipped and up to R3 are given. Each entry has a header of 0 bytes (reason 9), 20 bytes (reason 10), 29 bytes (reason 11) or 24 bytes (reason 12), followed by the leaf and a NUL. Entries are padded to a word, except for reason 9. The read stops when the buffer of R5 bytes is full.
6. The load address is 0xFFF00000 \| type << 8 \| the top byte of the date. The execution address is the low 32 bits of the date, in centiseconds since 1900. A directory's type, for reason 12, is 0x1000.
7. R3 is set to the count given. R4 is set to R4 plus that count, or to -1 when no names remain and fewer than R3 names were given.

For reason 10 the header is the load address, the execution address, the length, the attributes and the object type (1 for a file, 2 for a directory). Reason 11 adds a 4-byte internal name, which is the file's inode number, and the 5-byte date. Reason 12 adds the file type to reason 10's header.

### 8.9 OS_ReadLine

1. For OS_ReadLine, the flags are taken from R0 bits 30 and 31 only when R0 holds a 32-bit value with bit 31 set. The buffer's address is then the low 30 bits.
2. In a [task window](../glossary.md#t), the line editor reads the line, with the range R2 to R3 and, when bit 30 is set, the mask character R4.
3. Otherwise standard input is read one byte at a time up to a line feed or carriage return. An interrupted read, or the end of input with nothing read, is Escape. Characters below 32 or outside the range are dropped, and so are characters that do not fit in the buffer.
4. The buffer ends with 13. R1 is the length without it. C is set for Escape, and R1 is then 0.

A buffer address of 0, or a size of 0, fails with &1E4 `OS_ReadLine: no buffer`. OS_ReadLine32 (&7D) takes the buffer whole from R0 and the flags from R4 bits 30 and 31.

### 8.10 Declaritive_Dispatch

1. The call needs an event kept by Wimp_Poll. Without one it fails with error 0 `Declaritive_Dispatch: no event (Wimp_Poll first)`.
2. R0 replaces the kept event's reason, and Declaritive turns the event into a named result.
3. The block and its strings are allocated together in the low memory ring, or in the runtime's arena after `swix_set_low()`. When they do not fit in the whole ring, the call fails with error 0 `Declaritive_Dispatch: the event's text is too long`.
4. R0 is the kind, R1 the block, R2 to R4 the strings as whole pointers, R5 the number, R6 the window, R7 the mask and R8 when to poll again.

The low memory ring is mapped at 0x40000000 on first use. Where it cannot be mapped there, as on macOS, the ring is taken from `malloc()`, and a warning is written to standard error unless the process is 32-bit clean. A request larger than the ring gives NULL. A full ring starts again from its beginning, so a block stays valid only until later calls reuse its space.

## 9. Concurrency and resources

- The error block, the last registers, the OS_WriteI character, the nesting depth and the log's call stack are per thread.
- `swix_out_now`, `swix_carry_now` and `swix_swi_now` are process-wide. Two threads that call SWIs at the same moment can therefore see each other's output signature, carry and SWI number.
- The registration lists, the profile table, the low memory ring, the kept event, the watched poll word, the pointer shapes, the dynamic areas and the environment handlers are unguarded globals. They are meant for the program thread.
- `libriscos/swix_log.c` guards its entries with one mutex. Its quiet flag is a process-wide global.
- `libriscos/lowmem.c`'s heap has one mutex. A fault while a thread holds it ends the program without a box (K05-R21).
- The x86-64 floating-point trap mask is the thread's own MXCSR register, set around each handler.
- Wimp_Poll wakes on the Worker pool's descriptor while it watches a poll word.
- A fault on a thread other than the program thread is passed to the Worker pool.

The layer holds no lock across a call to wimpd. It owns no descriptors, except the log's temporary file while it is written and the trace file, which stays open while `ROSLIN_SWI_TRACE` names one.

## 10. Errors and failure

Every handler returns NULL or the thread's error block. The layer's own errors are these:

| Number | Text | Cause |
|---|---|---|
| &1E6 | `SWI &<number> not known` | No table holds the SWI. This is RISC OS's number for an absent module's SWI. |
| &1E6 | `... is not on ROSLIN` | A reason the layer does not support. Logged as `kind=part`. |
| &1E6 | `<name> takes a pointer: call it with _swix on ROSLIN` | `_kernel_swi()` in an LP64 process |
| &1E6 | `<name> gave an address above 4 GB` | `swix_regs32()` |
| &1E6 | `<name>: _BLOCK is not on ROSLIN` | A `_BLOCK` mask |
| &1E6 | `SWI name not known` | OS_SWINumberFromString |
| &1E6 | `OS_Module <n> is not on ROSLIN` | OS_Module reasons other than 6, 7, 13 and 18 to 21 |
| &1E6 | `Bad file type '<name>'` | OS_FSControl 31 |
| &D4 | `Disc '<name>' not known` | OS_GBPB 9 to 12 and OS_FSControl 27 for a name on a disc that is not known |
| &D6 | `Directory '...' not found` | OS_GBPB and OS_FSControl |
| &D6 | `File '<name>' not found` | OS_FSControl 27 when nothing matches, and Wimp_Extend 13 |
| &C3 | `Not all of '<name>' could be wiped` | OS_FSControl 27 |
| &CC | `Bad name` | OS_FSControl 27 with an empty name |
| &101 | `Not enough memory in module area` | OS_Module 6 and 13 |
| &102 | `Module not found` | OS_Module 18 to 21 |
| 0 | `Declaritive_Dispatch: no event (Wimp_Poll first)` | Declaritive_Dispatch before any poll |
| 0 | `Declaritive_Dispatch: the event's text is too long` | Declaritive_Dispatch |
| 0 | `The hourglass could not be shown` | Hourglass_On in a program that is a task |
| &124 | `System variable not found` | `_kernel_getenv()` |
| &1C0 | `Unable to create a dynamic area of that size`, and others | OS_DynamicArea and OS_ChangeDynamicArea |
| &190, &193 | `Territory <n> not loaded`, `Unknown property` | The Territory SWIs, for any territory but 1 or -1 |
| &86 | `Sprite '<name>' not found` | Wimp_ReadPixTrans, and the pointer shape of Wimp_SpriteOp 36 |
| &20D06 | `Unknown colour model` | The ColourPicker model SWIs |
| &1E4 | `Buffer overflow` | The conversion SWIs and Wimp_Extend 13 |
| &1E4 | `Wimp_Extend 11: no block` | Wimp_Extend 11 with no block |
| &1E6 | `DragAnObject_Start: no box` | DragAnObject_Start with no box |
| &1E6 | `Parameters not recognised` | OS_CRC with a step that never meets the end |
| &1EA | Parameters not recognised | OS_HeapSort with a comparison routine outside runarm32, or a block move with no block size or no spare slot |
| &1EC | Unknown OS_ReadSysInfo call | OS_ReadSysInfo |
| &1F0 | Unknown OS_PlatformFeatures reason code | OS_PlatformFeatures |
| &1F7 | Bad environment number | OS_ChangeEnvironment |
| &29E | Bad parameter passed to Wimp in R0 | Wimp_ReadSysInfo |
| &C01E6 | There is no printer driver | PDriver_SelectDriver |
| RISC OS 5.30's number for the error, or &FE where it has none | The command's error | OS_CLI |

`_swix()` never ends the program. A failing SWI called without the X bit through `_swi()` or RISC_OSLib's gate goes to `swix_fatal()`, which shows the error and calls `exit(1)`.

A fault in a 32-bit-clean program sets the program's last error to these values, which are RISC OS 5.30's C library's:

| Signal | Number | Text |
|---|---|---|
| SIGILL | &80000000 | `Internal error: undefined instruction at &<pc>` |
| SIGSEGV, SIGBUS | &80000002 | `Internal error: abort on data transfer at &<pc>` |
| SIGFPE | &80000200 | `Floating point exception` |
| SIGFPE, division by zero | &80000202 | `Floating point exception: division by zero` |
| SIGFPE, invalid operation | &80000201 | `Floating point exception: invalid operation` |
| SIGFPE, overflow | &80000203 | `Floating point exception: overflow` |
| SIGFPE, integer division | &80000020 | `Divide by zero` |

`free()` of a block that is not in use in the heap writes `lowmem: free of a block that is not the heap's`, shows &80000020 `Unrecoverable error in run time system: free failed`, and ends the program with `_exit(1)`. In a 32-bit-clean program, the loss of wimpd ends the program with `_exit()`, without its exit handlers, as [the Wimp client](K03-libriscos-wimp.md) describes.

## 11. Configuration

### 11.1 Environment variables

| Variable | Effect |
|---|---|
| `ROSLIN_SWILOG` | The directory of the SWI logs, when it is set and not empty. `off` or `0` turns the log off. |
| `ROSLIN_HOME`, else `HOME` | The home under which `SWILogs` is made when `ROSLIN_SWILOG` is not set. With neither, the log is off. |
| `ROSLIN_SWI_TRACE` | Traces the SWIs called through `_swix()`, `_swi()` and `swix_regs32()`, each Wimp_Poll event and each Wimp_ReportError. The `swi32:` lines of `swix_regs32()` go to `<value>.<pid>` when the value begins with `/`, and to standard error otherwise. All other trace lines go to standard error. |
| `ROSLIN_SWI_PROFILE` | Times each SWI called through `_swix()`, `_swi()` and `_kernel_swi()` in an LP64 process, and prints the profile at the first Wimp_Poll that gives a redraw event: the time since start, the time since the first SWI, the time in SWIs whose names do not begin `Wimp_Poll`, and up to 15 of the costliest SWIs that took at least 1 ms |
| `ROSLIN_FPE` | A value that begins with `0` leaves the x86-64 floating-point divide-by-zero trap off in 32-bit-clean programs |

### 11.2 Build

- Every program links `lib.a`, which holds `libriscos/swix.c`, `libriscos/riscosc_kernel.c`, `libriscos/swix_log.c`, `libriscos/swix_classic.c`, `libriscos/swix_names.c`, `libriscos/swix_report.c` and the other base handler files.
- The rosc set is the files that the Makefile's `ROSC_C` and `ROSC_CXX` name, among them `libriscos/swix_misc.c`, together with modules staged from BOX. Most of its files share `libriscos/swix_rosc.h`. It is built into `out/<target>/rosc` for the musl targets without position independence, and linked only into 32-bit-clean programs.
- A RISC OS program on RISC_OSLib is compiled with the renaming flags of [the link-time contract](#55-the-link-time-contract), `-fno-PIE` and `-ftrivial-auto-var-init=zero`, and linked with `lowmem.o` using `-static -no-pie`.
- `libriscos/swix_names.c` is generated by `tools/swis-table.py --names`.

[Build and test](K20-build-test.md) describes the rules.

## 12. Security

- The layer runs inside the calling program, with that program's privileges. It is not a boundary between programs.
- Handlers trust the program's pointers. Blocks and strings are read and written without checks, except where named: OS_ValidateAddress tests each page with `msync()`, `swix_name()` bounds its copy, and the sprite pool code checks a sprite area's header.
- OS_FSControl 27 (`*Wipe`) skips any object inside a directory whose path does not fit in 1024 bytes, rather than shortening the path, so that it cannot delete the wrong object. It then fails with &C3.
- A RISC OS program's handlers for signals that Linux sends from outside, such as roslin-init's SIGTERM, are recorded but not installed (K05-R22). A request to ignore such a signal is honoured. SIGKILL and SIGSTOP report success without effect.
- Page zero is mapped only where Linux allows it, which needs `CAP_SYS_RAWIO`.
- The SWI log holds SWI numbers, register values and symbol names. It is written in `ROSLIN_SWILOG`'s directory or in the user's home.

## 13. Limits and performance

| Item | Limit |
|---|---|
| Built-in table | 246 entries |
| `libriscos/swix_classic.c` table | 77 entries |
| `libriscos/swix_misc.c` table | 10 entries |
| Registered library tables | 32 |
| OS_ServiceCall handlers | 8 |
| Names in `libriscos/swix_names.c` | 1388 |
| Error text | 252 bytes, with its terminating NUL |
| Low memory ring | 4 MB at 0x40000000, 8-byte rounding |
| Low heap | 1 GB at 0x20000000; small blocks up to 32768 bytes |
| Program stack | 16 MB at 0x10000000, or else at 0x11000000 |
| Alternate signal stack | 256 KB |
| Log | 512 entries, 3 caller frames, call stack depth 16 |
| Fault report callers | 8, on AArch64 only |
| Profile | 160 SWIs |
| Dynamic areas | 8, each at most 32 MB |
| Pooled sprite areas | 8, each at most 16 MB |
| DragAnObject sprite | 2048 by 2048 pixels |
| Name buffers | OS_GBPB path 1024 bytes, `*Wipe` path 1024 bytes, SWI name 64 bytes, OS_CLI line 1024 bytes |

The dispatcher searches the library tables and then the built-in table in order, so a search takes time in proportion to the number of entries. A call reaches no other process unless its handler sends a request to wimpd or a service.

## 14. Verification

| Test | What it checks | Requirements |
|---|---|---|
| `tests/swistest.cpp` (suite `swistest`) and `tests/libtest.c` | The unknown-SWI error, the log's path, counts, registers and caller, `kind=part`, the names, and the SWIs of `libriscos/swix_classic.c` such as OS_ReadLine, OS_HeapSort, OS_ReadUnsigned, OS_ReadSysInfo and the dynamic areas; that no SWI is registered twice; in a static program, the first SWI of each table of `lib.a` by its name, and OS_ConvertDateAndTime called by its name; the kernel's 23 conversions found by their names and called with &C0FFEE | K05-R03, R05, R15, R23, R24, R26 |
| `tools/swix-tables.py` (`make swix-tables-check`, and before each build of `swix_tables.o`) | Each file of `lib.a` that calls `swix_register()` is in the list of `libriscos/swix_tables.c` or is `swix_spell.c`, which joins a program with roslin-lang; none registers from a constructor; each listed function is defined in `lib.a`; `tests/swistest.cpp` names the first SWI of each listed table; every other registering file of libriscos is linked as an object by a rule | K05-R24, R25 |
| `tests/f66test.c` (suite `f66-conformance`) | !Forth's f66, linked static, calls OS_ConvertDateAndTime by its name with the words of the Forth book's example (`ROSLINLANG/forth/riscos/04-system-services.md` :21) | K05-R24 |
| `tests/lowtest.c` (suite `rosapps-lowmem`) | No file mapped above 2 GB, heap churn of 60000 rounds over 4000 slots, every address below 2 GB, an indirected title held in `int`s | K05-R18 |
| `tests/swilog_check.h` | Each suite that runs RISC OS programs fails on a log line that is not on its known list | K05-R15 |
| `tests/swi-compare.py` with `tests/opsplay.c` | SWI results in an Arm box against RISC OS 5.30 on the [farm](../glossary.md#f). A case passes when the results that differ are exactly those recorded in `tests/swi-compare.known`, which the script's `--record` option writes. | K05-R02, R06 |
| `stage4-tbfaults` | The fault boxes of `!TboxCalc`, key by key, against RISC OS 5.30's C library | K05-R17, R19, R20 |
| `rosapps-edit` and the other suites of RISC OS's own programs | Edit, Draw, Paint, PipeDream and StrongED run as 32-bit-clean programs, most of them through RISC_OSLib's gate | K05-R09, R18 |
| `tools/swis-table.py --check` | `docs/SWIS.md` and `libriscos/swix_names.c` agree with the sources | — |

[Build and test](K20-build-test.md) describes how the suites are run.

## 15. Known limitations

- A 32-bit-clean process exists only on Linux. macOS maps nothing below 4 GB, so RISC OS's own C programs run only on Linux, and the low memory ring falls back to the heap on the Mac.
- `_BLOCK` masks are refused.
- `_kernel_swi()` in an LP64 process refuses any SWI with a pointer input.
- OS_GBPB reasons 5 to 8, and the current directory and library of OS_FSControl 0 and 1, are not kept.
- OS_Module reasons 18 to 21 give `Module not found`. Other module operations are not supported.
- Environment handlers and ColourPicker colour models are ARM code, and are never called. An OS_HeapSort comparison routine is called only in runarm32, which sets the hook `swix_set_sort_hook()`.
- OS_ReadPoint reads as off the screen. Wimp_SetMode, Wimp_SetPalette, Wimp_SetColourMapping, TaskManager_Shutdown and the opening of Wimp_CommandWindow do nothing, and are logged.
- Wimp_ReadSysInfo reasons 9, 10, 12, 13, 14, 16 and 28 ask for the Wimp's workspace, its sprite areas or its window flags, which wimpd holds. They give 0 and are logged. Reasons 6, 15, 18, 19, 20, 22 and 27 fail with &29E, and any other unknown reason gives 0 and is logged.
- Wimp_Extend reasons 1 to 10, 12 and 14 also concern state that wimpd holds. They leave the registers unchanged and are logged. Any other unknown reason is not an error.
- Only the UK territory exists.
- Page-zero reads are emulated only on AArch64.
- On x86-64 there is no instruction stepper, so an uncaught trap continues only when `ro_trap_resume` is set.
- AArch64 has no floating-point divide-by-zero trap, so that fault gives no box on Arm.
- `aligned_alloc()` with an alignment above 16 always makes a large block and loses the bytes it skips.
- `realloc()` to a smaller size keeps the block, unless a large block shrinks to half its size or less.
- `posix_memalign()` reports `ENOMEM` for every failure, including an alignment that is not a power of two.
- Wimp_ReportError ignores R4.
- A Declaritive_Dispatch block is valid only until later calls wrap the 4 MB ring, or the runtime's arena after `swix_set_low()`.
- `swix_out_now`, `swix_carry_now` and `swix_swi_now` are shared by all threads (see [Concurrency and resources](#9-concurrency-and-resources)).

## 16. Related documents

- [The high-level design](../01-high-level-design.md), and [its programs and processes](../01-high-level-design.md#16-the-components)
- [The glossary](../glossary.md)
- [The Wimp client](K03-libriscos-wimp.md) and [the OS layer](K04-libriscos-os.md), the typed calls the handlers use
- [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md), [the graphics SWIs](K07-swi-graphics.md) and [the system SWIs](K08-swi-system.md), the handlers this layer dispatches to
- [RISC_OSLib and RISC OS's own C programs](K09-risc-oslib.md), the main users of the 32-bit-clean process
- [Declaritive](K13-declaritive.md), behind the Declaritive SWIs
- [BBC BASIC](K15-bbc-basic.md), whose `SYS` uses the SWI bridge
- [Language runtimes](../minor/M08-languages.md) and [development tools](../minor/M09-dev-tools.md), which call `swix_regs()` and `swix_library_call()`
- [runarm32](../minor/M14-runarm32.md), which passes ARM code's SWIs to `swix_regs32()`
- [TaskWindow and Throwback](../minor/M05-taskwindow-throwback.md), [shared libraries](../minor/M16-shared-libraries.md), [the game pane](../minor/M07-gamepane.md), [sound](K16-sound.md) and [printing](K19-printing.md)
- [Build and test](K20-build-test.md)
