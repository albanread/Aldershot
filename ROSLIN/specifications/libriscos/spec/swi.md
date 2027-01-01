# libriscos SWI layer and the 32-bit-clean process: specification

The SWI layer is the part of libriscos that answers RISC OS system calls
inside the calling program. A program calls a SWI by number with ten
32-bit registers; the layer finds the SWI in a table, reads the registers
by the SWI's signature, runs a handler that turns RISC OS's registers and
blocks into libriscos's typed calls, and writes the results back. It also
logs the SWIs it lacks, reports errors in boxes as RISC OS 5.30's Wimp
does, and, in `libriscos/lowmem.c`, makes the process of a RISC OS C
program 32-bit clean and reports its faults as RISC OS 5.30's C library
does. This document states what the layer shall do, in EARS (section
3.1), one behaviour to a requirement.

It sits under [K05, the SWI layer and the 32-bit-clean process](../../../ROSLINSPEC/key/K05-swi-layer.md),
which is the design and states the requirements at a higher level
(K05-Rnn). Every requirement here refines one of K05's, and says which, or
covers a behaviour K05 describes without a requirement. The handlers of
the Wimp, VDU, graphics and system SWIs are
[K06](../../../ROSLINSPEC/key/K06-swi-wimp-vdu.md)'s,
[K07](../../../ROSLINSPEC/key/K07-swi-graphics.md)'s and
[K08](../../../ROSLINSPEC/key/K08-swi-system.md)'s, and only the way the
dispatcher reaches them is stated here.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the dispatcher, the entry points, the built-in table, registration of further tables, the low memory ring, and the SWIs answered in the file itself | `libriscos/swix.c` |
| the register type, the table entry and the hooks the handler files share | `libriscos/swix_internal.h` |
| the SWIs RISC OS's own C programs call that no other file answers, and the kernel's conversions | `libriscos/swix_classic.c` |
| the SWIs for Draw and Paint, in the rosc set | `libriscos/swix_misc.c` |
| Wimp_ReportError as RISC OS 5.30's Wimp gives it | `libriscos/swix_report.c` |
| the log of missing and partial SWIs, and the trace | `libriscos/swix_log.c`, `libriscos/swix_log.h` |
| the list of the SWI tables that every program has | `libriscos/swix_tables.c` |
| the names of every known SWI | `libriscos/swix_names.c` |
| the rosc set's shared header | `libriscos/swix_rosc.h` |
| the RISC OS C library's SWI interface | `libriscos/riscosc/swis.h`, `libriscos/riscosc/kernel.h` |
| the `kernel.h` functions other than `_kernel_swi()` | `libriscos/riscosc_kernel.c` |
| the 32-bit-clean process: heap, stack, faults, signals, output | `libriscos/lowmem.c` |
| the SWI gate of RISC_OSLib's veneers | `rlib/rlib_roslin.h` |

Out of scope: the Wimp and VDU handlers on RISC OS blocks
([libriscos/spec/swi-wimp-vdu.md](swi-wimp-vdu.md), K06), the graphics
handlers ([swi-graphics.md](swi-graphics.md), K07), the system handlers
([swi-system.md](swi-system.md), K08), the typed calls behind them
([K03](../../../ROSLINSPEC/key/K03-libriscos-wimp.md),
[K04](../../../ROSLINSPEC/key/K04-libriscos-os.md)), Declaritive's own
calls ([K13](../../../ROSLINSPEC/key/K13-declaritive.md)), RISC_OSLib's
veneers, which are staged from BOX
([K09](../../../ROSLINSPEC/key/K09-risc-oslib.md)), runarm32's use of
`swix_regs32()` ([apps/runarm32/spec.md](../../apps/runarm32/spec.md)),
and the Makefile's link rules ([K20](../../../ROSLINSPEC/key/K20-build-test.md)).

## 2. Terms

K05 1, 2 and 7 define SWI, the X bit, signature, typed call, veneer,
RISC_OSLib, the rosc set, poll word, program error and 32-bit-clean
process. This document adds:

| term | meaning |
|---|---|
| the layer | the SWI layer as a whole: `libriscos/swix.c`, the files of section 1, and the handlers it calls |
| the dispatcher | `find()` and the entry points of `libriscos/swix.c` that call it |
| a library table | a table of `struct swix_entry` added with `swix_register()` |
| an LP64 process | a process that is not 32-bit clean (`swix_clean32` is 0): one of ROSLIN's own programs, or a 64-bit program written for RISC OS |
| the program thread | the thread `libriscos/lowmem.c` starts on the low stack to run `ro_main()` |
| the low heap | `libriscos/lowmem.c`'s allocator, over its region below 2 GB |
| the ring | the low memory ring of `libriscos/swix.c` that holds Declaritive_Dispatch's blocks |
| a nested call | a SWI called by a handler while another SWI is being answered |
| to end at once | to end the program by its signal, with no box and no handler run (K05 8.5) |
| logged | recorded in the program's SWI log (section 5.14) |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the layer unless a requirement names an entry point, a
handler or `libriscos/lowmem.c`.

### 3.2 Numbers and traces

A requirement is numbered `LS-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K05 requirement it refines, or "K05 n.n" for the section
that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R04 | a fault ends that program and no other |
| HLD-R14 | the register layer translates RISC OS blocks into typed calls, and holds no window state |
| HLD-R15 | a RISC OS program runs in a 32-bit-clean process, every address it can hold below 2 GB |
| HLD-R27 | static musl builds for `aarch64` and `x86_64`, and a Mac host build where memory below 2 GB is not needed |

## 5. Requirements

### 5.1 Finding a SWI

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R01 | U | The layer shall answer every SWI inside the calling process, without a system call made for the SWI itself. | K05-R01 |
| LS-R02 | U | A handler shall turn RISC OS's register and block layout into typed calls and back, and shall keep no window state that changes the Wimp's behaviour. | K05-R02 |
| LS-R03 | U | The dispatcher shall clear the X bit (&20000) from a SWI's number before it searches. | K05-R03 |
| LS-R04 | U | The dispatcher shall search the library tables in the order they were registered, then the built-in table, and use the first entry that holds the number. | K05-R03 |
| LS-R05 | U | The dispatcher shall serve every number from OS_WriteI (&100) to &1FF through one entry, whose handler is given the number less &100. | K05-R04 |
| LS-R06 | E | When the dispatcher makes its first search, it shall register every table that the list of `libriscos/swix_tables.c` names, `libriscos/swix_classic.c`'s among them, once. | K05-R24 |
| LS-R07 | E | When the dispatcher makes its first search, it shall write once to standard error the names of the SWIs that two library tables both hold. | K05 8.1 |
| LS-R08 | X | If no table holds the SWI, then the call shall fail with error &1E6 and the text `SWI &<number> not known`, the number given without the X bit. | K05-R05 |
| LS-R09 | U | The dispatcher shall keep the number of the SWI being dispatched, without the X bit, in `swix_swi_now`. | K05 5.3 |
| LS-R10 | O | Where the build is for x86-64, the layer shall mask the floating-point divide-by-zero trap while a handler runs and restore the caller's setting after it. | K05 8.1 |
| LS-R11 | U | No two library tables shall hold the same SWI number. | K05-R23 |
| LS-R12 | U | The error block a call returns shall be the calling thread's own, filled by `swix_fail()` with a text of at most 251 characters. | K05 7.2 |

### 5.2 `_swix()` and `_swi()`

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R20 | U | `_swix()` shall read each input the mask names by the SWI's input signature: a `p` register as a pointer and any other as an `int`, sign-extended. | K05-R06 |
| LS-R21 | S | While the process is 32-bit clean, `_swix()` shall take the low 32 bits of a pointer input and sign-extend them. | K05 8.1 |
| LS-R22 | S | While the process is LP64, `_swix()` shall take a pointer input whose low 32 bits are 0 as 0, one whose low 32 bits are all ones as -1, and any other whole. | K05 8.1 |
| LS-R23 | U | `_swix()` shall write each output the mask names by the output signature, or by `swix_out_now` when the handler set it: a `p` register as a `void *` and any other as an `int`. | K05-R06 |
| LS-R24 | U | `_swix()` shall skip an output whose destination is NULL. | K05 8.1 |
| LS-R25 | E | When the mask holds `_OUT(_FLAGS)`, `_swix()` shall write `_C` if the handler set the carry, and 0 otherwise. | K05 8.1 |
| LS-R26 | X | If the mask has the `_BLOCK` bit (bit 11), then `_swix()` shall log the call as partial and fail with &1E6 `<name>: _BLOCK is not on ROSLIN`, without calling the handler. | K05-R07 |
| LS-R27 | X | If the handler fails, then `_swix()` shall return its error and write no output. | K05 8.1 |
| LS-R28 | U | `_swix()` shall never end the program. | K05 10 |
| LS-R29 | U | `_swix()` and `_swi()` shall clear `swix_out_now` and set `swix_carry_now` to -1 before the handler runs. | K05 5.3 |
| LS-R30 | E | When a nested `_swix()` returns, it shall put back the outer call's `swix_out_now`, `swix_carry_now` and `swix_swi_now`. | K05-R11 |
| LS-R31 | E | When a SWI called through `_swi()` succeeds, `_swi()` shall return the register that `_RETURN(n)` names, or R0 when the mask names none. | K05 5.1 |
| LS-R32 | E | When `_swi()` is called with `_RETURN(_FLAGS)`, it shall return `_C` if the SWI set the carry, and 0 otherwise. | K05 5.1 |
| LS-R33 | X | If a SWI called through `_swi()` fails, then `_swi()` shall pass its error to `swix_fatal()`. | K05-R10 |
| LS-R34 | E | When `swix_fatal()` is called, it shall write `<name>: <text> (error &N)` to standard error, show the error in a box titled `Error`, and call `exit(1)`. | K05-R10 |
| LS-R35 | O | Where `ROSLIN_SWI_TRACE` is set, `_swix()` and `_swi()` shall write `swix: <name> @<time>` to standard error before the handler, the time in microseconds, and `swix: <name> -> ok` or `-> <error text>`, with `+<time>us` for how long it took, after it. | K05 5.7 |
| LS-R36 | O | Where `ROSLIN_SWI_PROFILE` is set, the layer shall time each SWI called through `_swix()`, `_swi()` and an LP64 `_kernel_swi()`, and print the profile once, at the first Wimp_Poll that gives a redraw event. | K05 11.1 |

### 5.3 The other entry points

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R40 | U | `swix_regs()` shall sign-extend from 32 bits each register whose input signature is `i`, and pass every other register whole. | K05 5.2 |
| LS-R41 | E | When `swix_regs()` succeeds, it shall write all ten registers back and put the output signature, or `swix_out_now`, in `out`. | K05 5.2 |
| LS-R42 | X | If `swix_regs()` fails, then it shall leave the caller's registers as they were and `out` as ten `-`. | K05 5.2 |
| LS-R43 | U | `swix_regs32()` shall sign-extend all ten registers on entry, pointer registers included. | K05-R09 |
| LS-R44 | E | When `swix_regs32()` succeeds, it shall write back the low 32 bits of each output marked `p` or `i` and leave each register marked `-` as it was. | K05 8.2 |
| LS-R374 | X | If the handler fails, then `swix_regs32()` shall write back each of R1 to R9 whose output is marked `p` or `i` and is at most &7FFFFFFF, return the error, and leave R0 as it was. | K05 8.2 |
| LS-R45 | X | If a pointer output of `swix_regs32()` lies above 4 GB, then it shall fail with &1E6 `<name> gave an address above 4 GB`. | K05-R09 |
| LS-R46 | O | Where `ROSLIN_SWI_TRACE` is set, `swix_regs32()` shall write one `swi32:` line for each call, with the name, the number, the ten registers in hexadecimal, and `-> ok`, `->` and the ten registers out, or `-> error &<number> <text>`, and the time it returned at, to `<value>.<pid>` when the value begins with `/` and to standard error otherwise. | K05 5.7 |
| LS-R47 | S | While the process is 32-bit clean, `_kernel_swi()` shall call the SWI through `swix_regs32()` and copy all ten registers out, after an error too, when R0 is the error block's address. | K05 5.1 |
| LS-R48 | S | While the process is LP64, `_kernel_swi()` shall refuse a SWI whose input signature holds a `p`, with &1E6 `<name> takes a pointer: call it with _swix on ROSLIN`. | K05-R08 |
| LS-R49 | U | `_kernel_swi_c()` shall set `*carry` to 1 only when the call succeeded and the SWI of this call set the carry. | K05 5.1 |
| LS-R50 | E | When `swix_regs()`, `swix_regs32()` or `_kernel_swi()` finds no SWI, it shall log the low 32 bits of each register and fail with &1E6 `SWI &<number> not known`. | K05-R05 |
| LS-R51 | U | `swix_signature()` shall give a known SWI's two signatures, each NUL-ended, and its name, and return 0, or return -1 for a SWI no table holds. | K05 5.2 |
| LS-R52 | U | `swix_number()` shall give the number of `Name`, or of `XName` with &20000 added, searching the library tables first, or -1 when no table names it. | K05 5.2 |
| LS-R53 | U | `swix_builtin()` shall call the built-in table's handler for the number, ignoring the library tables, or fail with &1E6 `SWI &<number> not known`. | K05 5.2 |
| LS-R54 | U | `swix_library_call()` shall call only a library table's handler, and set `*found` to 0 when no library table holds the number. | K05 5.2 |
| LS-R55 | U | `_kernel_last_oserror()` shall give the thread's last error while its text is not empty, and NULL otherwise, and shall never clear it. | K05 5.1 |
| LS-R56 | U | `swix_name()` shall give a name ended by any control character as a C string: the name itself when it ends at a NUL, a copy in the buffer otherwise, and an empty string, never a shortened name, when the copy does not fit. | K05 5.3 |
| LS-R57 | U | `swix_bp()` shall give NULL for the word 0, the runtime's translation when `swix_set_ptr()` has given one, and otherwise the word as an address. | K05 5.3 |

### 5.4 Registration and services

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R60 | U | `swix_register()` shall keep up to 32 library tables. | K05 7.3 |
| LS-R61 | X | If all 32 places are in use, then `swix_register()` shall leave the table out and say so on standard error. | K05 7.3 |
| LS-R62 | U | `swix_add_service()` shall keep up to 8 OS_ServiceCall handlers, and say on standard error when a further one is left out. | K05 7.3 |
| LS-R63 | E | When OS_ServiceCall (&30) is called, the layer shall give the registers to each service handler in the order they were added, until one sets R1 to 0. | K05 5.6 |
| LS-R64 | U | `swix_registered_twice()` shall count the SWI numbers that two different library tables both hold, and put their names in the buffer. | K05 5.2 |

### 5.5 The RISC_OSLib gate

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R70 | E | When `rlib_swi_psr()` returns, it shall have cleared V, set or cleared C only when the SWI of this call gave a carry, and left N and Z as they were. | K05 5.4 |
| LS-R71 | X | If the SWI fails without the X bit, then `rlib_swi_psr()` shall pass the error to `swix_fatal()`. | K05-R10 |
| LS-R72 | X | If the SWI fails with the X bit, then `rlib_swi_psr()` shall set V and put in R0 a 32-bit address at which the program can read the error block. | K05 5.4 |
| LS-R73 | U | `rlib_swi(n, r)` shall be `rlib_swi_psr()` with a PSR of 0. | K05 5.4 |
| LS-R74 | U | `rlib_regs()` shall set R0 to R5 from its arguments and clear R6 to R9. | K05 5.4 |

### 5.6 The `kernel.h` functions

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R80 | X | If the SWI under an OS veneer (`_kernel_osbyte()` to `_kernel_osbput()`) fails, then the veneer shall return `_kernel_ERROR` (-2). | K05 5.1 |
| LS-R81 | U | `_kernel_osbyte()` shall return the low byte of R1, the low byte of R2 in bits 8 to 15, and C in bit 16. | K05 5.1 |
| LS-R82 | U | `_kernel_osfile()` shall pass the block as R2 to R5, write R2 to R5 back into it, and return R0. | K05 5.1 |
| LS-R83 | U | `_kernel_osgbpb()` shall update the block's pointer, count and file pointer from R2 to R4, and return -1 when C is set and 0 otherwise. | K05 5.1 |
| LS-R84 | U | `_kernel_osbget()` shall return -1 when C is set, which marks the end of the file, and the byte read otherwise. | K05 5.1 |
| LS-R85 | U | `_kernel_osfind()` shall close the handle given when bits 4 to 7 of the reason are 0 and return 0, and otherwise open the name and return R0. | K05 5.1 |
| LS-R86 | U | `_kernel_osargs()` shall return R0 when the reason and the handle are both 0, and R2 otherwise. | K05 5.1 |
| LS-R87 | U | `_kernel_getenv()` shall read a system variable, and fall back to the process environment when the variable is missing or empty. | K05 5.1 |
| LS-R88 | X | If the variable is found in neither, or no buffer is given, then `_kernel_getenv()` shall return &124 `System variable not found`, with the buffer, when there is one, made empty. | K05 5.1 |
| LS-R89 | U | `_kernel_oscli()` shall run the command and return 1, or `_kernel_ERROR` when it fails or no command is given. | K05 5.1 |
| LS-R90 | U | `_kernel_alloc()` shall allocate the number of 4-byte words asked with `malloc()`, and return that number, or 0. | K05 5.1 |
| LS-R91 | U | `_kernel_register_slotextend()` shall record the handler and return the previous one, and the layer shall never call it. | K05 5.1 |

### 5.7 Wimp_Poll and Wimp_PollIdle

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R100 | E | When Wimp_Poll or Wimp_PollIdle is called, the layer shall count the poll and end any redraw the program left open, as Wimp_GetRectangle would, before it polls. | K05 8.3 |
| LS-R101 | U | Wimp_PollIdle shall wait at most until the monotonic time in R2, taken as a signed difference from the clock in centiseconds, and not at all once R2 has passed. | K05-R13 |
| LS-R102 | E | When R0 bit 22 is set and R3 is not 0, the layer shall watch the word at R3 as a poll word, woken by the Worker pool's descriptor. | K05 8.3 |
| LS-R103 | E | When a poll names no word, or another word than the poll before it, the layer shall stop watching the earlier word. | K05 8.3 |
| LS-R104 | S | While a Wimp_Poll waits, the layer shall pace a program that spins on null events. | K05 8.3 |
| LS-R105 | U | The layer shall not pace Wimp_PollIdle. | K05 8.3 |
| LS-R106 | X | If the typed poll fails, then the call shall fail with the Wimp client's error number and its text for that number. | K05 8.3 |
| LS-R107 | E | When the poll gives a user message (reason 17 or 18) whose action, at offset 16, the task did not ask for, the layer shall drop it and poll again with the idle wait recomputed. | K05-R12 |
| LS-R108 | U | The layer shall deliver a message with action 0 (Message_Quit) whatever the task asked for. | K05-R12 |
| LS-R109 | E | When a poll gives an event, the layer shall keep it for Declaritive_Dispatch. | K05 8.3 |
| LS-R110 | E | When a poll gives an event and R1 is not 0, the layer shall copy the event's block to R1 and set R0 to the reason. | K05 8.3 |
| LS-R111 | E | When the event is a poll word event, the block shall hold the word's address and then its value. | K05 8.3 |
| LS-R112 | U | The layer shall convert the event's block to the layout a RISC OS program expects before the call returns. | K05 8.3 |
| LS-R113 | U | OS_ReadMonotonicTime and `swix_monotonic_cs()` shall give the monotonic clock in centiseconds, the clock Wimp_PollIdle compares R2 with. | K05 5.2 |

### 5.8 Declaritive and the low memory ring

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R120 | X | If no Wimp_Poll has given an event, then Declaritive_Dispatch shall fail with error 0 `Declaritive_Dispatch: no event (Wimp_Poll first)`. | K05 8.10 |
| LS-R121 | E | When Declaritive_Dispatch is called, R0 shall replace the kept event's reason before Declaritive turns the event into a result. | K05 8.10 |
| LS-R122 | U | Declaritive_Dispatch shall give its block of eleven words and its three strings in one allocation, below 2 GB whenever the process can map memory there and no runtime has given its own arena. | K05-R14 |
| LS-R123 | U | Declaritive_Dispatch shall give an absent name, id or value as an empty string, never as NULL. | K05 7.4 |
| LS-R124 | U | The block shall hold the kind, the window, the three strings' addresses as `int`s, the number, x, y, the mask, the time to poll again and the flags (bit 0 made by a link, bit 1 about a part of the node), in that order. An address that an `int` cannot hold shall be 0. | K05 7.4 |
| LS-R125 | U | The time to poll again shall be the monotonic time plus the idle time rounded up to centiseconds, with bit 0 set, or 0 when there is no idle time. | K05 7.4 |
| LS-R126 | U | Declaritive_Dispatch shall give R0 the kind, R1 the block, R2 to R4 the strings as whole pointers, R5 the number, R6 the window, R7 the mask and R8 the time to poll again. | K05 8.10 |
| LS-R127 | X | If the block and its strings do not fit in the whole ring, then Declaritive_Dispatch shall fail with error 0 `Declaritive_Dispatch: the event's text is too long`. | K05 8.10 |
| LS-R128 | E | When the ring is first used, the layer shall map 4 MB at &40000000, or at the next free step of 256 MB below 2 GB, and where none can be had, take the ring from `malloc()`. | K05 8.10 |
| LS-R129 | X | If the ring comes from `malloc()` in an LP64 process, then the layer shall warn on standard error that a program keeping Declaritive's strings in `int`s will fail. | K05 8.10 |
| LS-R130 | U | The ring shall round each request to 8 bytes and start again from its beginning when a request does not fit in what is left. | K05 7.7 |
| LS-R131 | E | When `swix_set_low()` is called, the layer shall put later blocks in the runtime's arena and give their strings' addresses by the runtime's translator. | K05 5.2 |
| LS-R132 | U | The other Declaritive SWIs (&C0380 to &C038C) shall call the matching `decl_*` call and return its error as the thread's error block. | K05 5.6 |

### 5.9 OS_GBPB's directory reads and OS_FSControl

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R140 | U | OS_GBPB shall pass reasons 1 to 4 to the file handle handlers. | K05 8.8 |
| LS-R141 | X | If OS_GBPB is given reason 5 to 8, then it shall log the call as partial and fail with &1E6 `OS_GBPB <n> is not on ROSLIN`. | K05 8.8 |
| LS-R142 | X | If OS_GBPB is given a reason outside 1 to 12, then it shall fail with &1E6. | K05 8.8 |
| LS-R143 | X | If R1's directory cannot be opened and is not inside an archive, then OS_GBPB shall fail with &D6 `Directory '<name>' not found`, the name up to its first control character. | K05 8.8 |
| LS-R375 | X | If the directory of OS_GBPB 9 to 12 or OS_FSControl 27 is on a disc that is not known, then the call shall fail with &D4 `Disc '<name>' not known`. | K05 10 |
| LS-R144 | U | OS_GBPB 9 to 12 shall match the leaves against R6, when it is neither 0 nor -1, as a wildcard of `*` and `#` ended by a space or a control character, at most 255 characters long, without regard to case. | K05 8.8 |
| LS-R145 | U | OS_GBPB 9 to 12 shall skip every name that begins with `.`. | K05 8.8 |
| LS-R146 | U | OS_GBPB 9 to 12 shall give the names sorted by leaf without regard to case. | K05 8.8 |
| LS-R147 | U | OS_GBPB 9 to 12 shall skip R4 matches and give up to R3, stopping when the next entry would not fit in R5 bytes. | K05 8.8 |
| LS-R148 | U | Each entry shall be a header of 0 bytes (reason 9), 20 (10), 29 (11) or 24 (12), then the leaf and a NUL, padded to a word except for reason 9. | K05 8.8 |
| LS-R149 | U | The header shall hold the load address 0xFFF00000 \| type << 8 \| the date's top byte, the date's low 32 bits in centiseconds since 1900, the length, the attributes and the object type (1 a file, 2 a directory); reason 11 adds the inode number and the 5-byte date, and reason 12 the file type, 0x1000 for a directory. | K05 8.8 |
| LS-R150 | U | OS_GBPB 9 to 12 shall set R3 to the count given and R4 to R4 plus that count, or to -1 when no names remain and fewer than R3 were given. | K05 8.8 |
| LS-R151 | U | OS_FSControl 27 (`*Wipe`) shall delete each object in R1's directory whose leaf matches R1's leaf as a wildcard, a directory with its contents only when R3 bit 0 is set. | K05 12 |
| LS-R152 | X | If OS_FSControl 27 is given an empty name, then it shall fail with &CC `Bad name`. | K05 10 |
| LS-R153 | X | If nothing matches, then OS_FSControl 27 shall fail with &D6 `File '<name>' not found`. | K05 10 |
| LS-R154 | X | If an object's path does not fit in its buffer, then OS_FSControl 27 shall leave that object rather than use a shortened path, and fail with &C3 `Not all of '<name>' could be wiped`. | K05 12 |
| LS-R155 | U | OS_FSControl 31 shall give in R2 the type that R1 names by name or number, or fail with &1E6 `Bad file type '<name>'`. | K05 10 |
| LS-R156 | U | OS_FSControl 37 shall write R1's canonical name into R2's buffer only when it fits in R5 bytes with its terminator, and set R5 to the space left after the name, not counting the terminator. | K05 5.6 |
| LS-R157 | U | OS_FSControl 18 shall give the type's name in R2 and R3, eight characters padded with spaces. | K05 5.6 |
| LS-R158 | U | OS_FSControl 21 shall give HostFS's number (&99) in R2, never ResourceFS's. | K05 5.6 |
| LS-R159 | U | OS_FSControl 2 shall do nothing, and OS_FSControl 4 shall run `Run <R1>`, failing with &D6 and the command's text. OS_FSControl 3 shall do the same, as RISC OS 5's FileSwitch does. | K05 5.6 |
| LS-R160 | U | OS_FSControl 0 and 1 shall log the call as partial and succeed. | K05 15 |
| LS-R161 | U | OS_FSControl 26 shall copy R1 to R2 by `*Copy`, with recursion, force, newer-only and delete-source taken from R3 bits 0, 1, 5 and 6, failing with &D6. | K05 5.6 |
| LS-R376 | X | If OS_FSControl is given reason 12, then it shall fail with &1E6 `ROSLIN cannot add a filing system`. | K05 10 |
| LS-R162 | X | If OS_FSControl is given any other reason, then it shall fail with &1E6 `OS_FSControl <n> is not on ROSLIN`. | K05 10 |

### 5.10 The other SWIs of `libriscos/swix.c`

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R170 | U | OS_Module 6 shall claim R3 + 16 bytes of zeros and give their address in R2, or fail with &101 `Not enough memory in module area`. | K05 5.6 |
| LS-R171 | U | OS_Module 7 shall free the block at R2. | K05 5.6 |
| LS-R172 | U | OS_Module 13 shall change the block at R2 by the signed R3 bytes, give the new address in R2 with any new bytes 0, or fail with &101. | K05 5.6 |
| LS-R173 | X | If OS_Module is given reason 18 to 21, then it shall log the call as partial and fail with &102 `Module not found`. | K05 10 |
| LS-R174 | X | If OS_Module is given any other reason, then it shall log the call as partial and fail with &1E6 `OS_Module <n> is not on ROSLIN`. | K05 10 |
| LS-R175 | X | If Hourglass_On cannot show the hourglass while the program is a task, then it shall fail with error 0 `The hourglass could not be shown`, and succeed otherwise. | K05 10 |
| LS-R176 | U | Hourglass_Off, Smash, Start and Percentage shall pass to the Wimp client, and Hourglass_LEDs shall give 0 in R0. | K05 5.6 |
| LS-R177 | U | Wimp_StartTask shall run R0's command, read up to its first control character, in a new task and give the new task's handle in R0, or fail with &1E6 and the reason. | K05 5.6 |
| LS-R178 | U | TaskWindow_TaskInfo 0 shall give in R0 whether the program runs in a task window, and any other reason shall fail with &1E6. | K05 5.6 |
| LS-R179 | U | OS_SWINumberFromString shall give in R0 the number of R1's name, ended by a space or a control character, or log the name (LS-R384) and fail with &1E6 `SWI name not known`. | K05 10 |
| LS-R180 | U | OS_SWINumberToString shall give the SWI's name with `X` before it for the X form, `OS_WriteI+<n>` for &100 to &1FF, or `&<hex>` for a number no table holds. | K05 5.6 |
| LS-R181 | U | OS_SWINumberToString shall copy as much of the name as fits in R2 bytes with a terminator, set R2 to the name's length with its terminator, and leave `swix_swi_now` as it was. | K05 5.6 |
| LS-R182 | U | OS_BinaryToDecimal (&28) shall write the signed R0 in decimal at R1 without a terminator and give the count in R2, or fail with &1E4 `Buffer overflow` when R2 is too small. | K05 5.6 |

### 5.11 The SWIs of `libriscos/swix_classic.c`

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R190 | U | OS_DynamicArea 0 shall make an area in the first of 8 free places, numbered 256 to 263, of the maximum R5 (32 MB when R5 is -1 or more than 32 MB), rounded up to pages, and give its number in R1, its base in R3 and its maximum in R5. | K05 7.7 |
| LS-R191 | X | If R2 is more than the maximum, then OS_DynamicArea 0 shall fail with &1C0 `Unable to create a dynamic area of that size`, and if all 8 places are in use, with &1E6 `Too many dynamic areas`. | K05 10 |
| LS-R192 | U | OS_DynamicArea 1 shall remove an area, 2 shall read its size, base, maximum and name, and 3 shall give the next area after R1 (-1 the first) or -1 when there are no more. | K05 5.6 |
| LS-R193 | X | If an area number names no area, or OS_DynamicArea is given another reason, then the call shall fail with &1E6. | K05 10 |
| LS-R194 | U | A handler shall give a host address only in a register whose output signature is `p`. | K05-R06 |
| LS-R195 | U | OS_ChangeDynamicArea shall change an area's size by the signed R1, rounded up to pages and at least 0, give the size of the change in R1, or fail with &1C0 beyond the maximum. | K05 5.6 |
| LS-R196 | U | OS_ReadDynamicArea shall give an area's base, size and maximum in R0 to R2, and for RISC OS's own areas 0 to 6 a base of 0 and sizes such as a machine has. | K05 5.6 |
| LS-R197 | U | OS_ValidateAddress shall clear C when every page from R0 to R1 passes `msync()`, and set it otherwise. | K05 12 |
| LS-R198 | U | OS_ChangeEnvironment shall keep each of handlers 0 to 16, give back the previous address, R12 value and buffer in R1 to R3, and change only those of R1 to R3 that are not 0. | K05 7.7 |
| LS-R199 | U | OS_ChangeEnvironment shall start MemoryLimit (0) and ApplicationSpace (14) as &60000000, the top of the low heap. | K05 7.7 |
| LS-R200 | X | If OS_ChangeEnvironment is given a handler above 16, then it shall fail with &1F7 `Bad environment number`. | K05 10 |
| LS-R201 | E | When a program sets an environment handler other than 0, 13 or 14, OS_ChangeEnvironment shall log the call as partial and never call the handler. | K05 15 |
| LS-R202 | U | OS_ReadEscapeState shall clear C, and OS_ReadC shall log the call, give 27 and set C. | K05 5.6 |
| LS-R203 | U | OS_ReadLine (&0E) shall take flags from R0 bits 30 and 31, and the buffer from its low 30 bits, only when R0 holds a 32-bit value with bit 31 set. | K05 8.9 |
| LS-R204 | U | OS_ReadLine32 (&7D) shall take the buffer whole from R0 and the flags from R4 bits 30 and 31. | K05 8.9 |
| LS-R205 | S | While the program runs in a task window, OS_ReadLine shall read the line with the line editor, the range R2 to R3, and the mask character R4 when bit 30 is set. | K05 8.9 |
| LS-R206 | S | While the program does not run in a task window, OS_ReadLine shall read standard input a byte at a time up to a line feed or carriage return, dropping characters below 32, outside R2 to R3, or beyond the buffer. | K05 8.9 |
| LS-R207 | E | When the read is interrupted, or the input ends with nothing read, OS_ReadLine shall set C as for Escape and give 0 in R1. | K05 8.9 |
| LS-R208 | U | OS_ReadLine shall end the buffer with 13, give the length without it in R1, and clear C. | K05 8.9 |
| LS-R209 | X | If the buffer's address or size is 0, then OS_ReadLine shall fail with &1E4 `OS_ReadLine: no buffer`. | K05 8.9 |
| LS-R210 | U | OS_HeapSort32 (&7F) shall sort by heapsort with comparison types 0 to 5, or a routine of the program's own through the call that `swix_set_sort_hook()` gave, build the pointer array when R7 bit 30 is set, and move the blocks into order through a spare slot when bit 31 is set. | K05 5.6 |
| LS-R211 | X | If R2 is above 5 (a comparison routine) and no such call is set, then OS_HeapSort32 shall log the call as partial and fail with &1EA `Parameters not recognised`. | K05 15 |
| LS-R212 | X | If blocks are to be moved with no block size, or with no spare slot when one is needed, then OS_HeapSort32 shall fail with &1EA. | K05 10 |
| LS-R213 | U | OS_HeapSort (&4F) shall take its flags from R1's top bits, bit 30 implying bit 31, and give R1 and R7 back as they came. | K05 5.6 |
| LS-R214 | U | OS_ReadUnsigned shall read a number after any spaces, in R0's base (10 when it is outside 2 to 36), in base 16 after `&`, or in the base before `_`, give it in R2 (and R3 for a wide read) and R1 after it, and fail with &16A, &16B or &16C as BOX's kernel does. | K05 5.6 |
| LS-R215 | U | OS_ConvertHex1, 2, 4 and 6 shall write the low digits of R0 into R1's buffer, giving R0 the buffer, R1 the terminator and R2 the bytes left, or fail with &1E4 `Buffer overflow`. | K05 5.6 |
| LS-R216 | U | OS_PlatformFeatures shall answer reasons 0, 32 and 35, log reasons 33 and 34 as partial, and fail with &1F0 for every reason it does not answer. | K05 10 |
| LS-R217 | U | OS_ReadSysInfo shall answer reasons 0 to 9 and 11 to 15 as BOX's kernel does, and fail with &1EC for any other. | K05 10 |
| LS-R377 | U | OS_CheckModeValid shall clear C for a mode number or mode word that a sprite may have, for -1, and for a mode selector no larger than the desktop, and otherwise set C and give -1 in R0 and the desktop's mode in R1. | K05 5.6 |
| LS-R378 | U | OS_ScreenMode 1 shall give the desktop's mode in R1, and 2 shall list one mode, the desktop's size at 32 bits a pixel; any other reason shall be logged as partial and fail with &1E6. | K05 5.6 |
| LS-R379 | U | OS_Memory 8 shall give the pages of a kind of memory and their size, the RAM's as OS_ReadMemMapInfo gives them (65536 pages of 4096 bytes) and none of the others; any other reason shall be logged as partial and fail with &1E6. | K05 5.6 |
| LS-R218 | X | If Wimp_ReadSysInfo is given reason 6, 15, 18, 19, 20, 22 or 27, then it shall fail with &29E `Bad parameter passed to Wimp in R0`. | K05 15 |
| LS-R219 | U | Wimp_ReadSysInfo shall give 0 and log the call for reasons 9, 10, 12, 13, 14, 16, 28 and any reason it does not know, and RISC OS 5.30's values with CMOS at its defaults for the rest. | K05 15 |
| LS-R220 | U | The Territory SWIs shall answer only for territory 1 or -1, giving the UK's tables, and fail with &190 `Territory <n> not loaded` for any other; Territory_CharacterPropertyTable shall fail with &193 `Unknown property` above 10. | K05 10 |
| LS-R221 | U | OS_CLI shall run R0's command, read up to its first control character, and fail with the command's error and its number from `os_cli_errnum()` (LO-R419 of [os.md](os.md)), or do nothing when R0 is 0. | K05 10 |
| LS-R222 | X | If a command for OS_CLI, OS_FSControl 3 or OS_FSControl 4 does not fit in the handler's line, then the call shall fail rather than run a shortened command. | K05 13 |
| LS-R223 | U | PDriver_SelectDriver shall read the driver selected for R0 -2, select none for -1, select the one driver for its own type, and give the one selected before in R0. | K05 5.6 |
| LS-R224 | X | If no PDriver_Info is linked, or R0 names another type, then PDriver_SelectDriver shall fail with &C01E6. | K05 10 |
| LS-R225 | U | DragAnObject_Start shall render the object twice, on white and on black, into sprites of its box's size at most 2048 by 2048 pixels, mask the pixels that agree, and drag the sprite with DragASprite. | K05 5.6 |
| LS-R226 | X | If DragAnObject_Start cannot render or drag the sprite, then it shall log the call as partial and drag the box's dotted outline with Wimp_DragBox 5. | K05 5.6 |
| LS-R227 | X | If the ColourPicker model SWIs are called, then the layer shall log the call as partial and fail with &20D06 `Unknown colour model`. | K05 15 |
| LS-R228 | U | Wimp_SetMode, Wimp_SetPalette, Wimp_SetColourMapping, TaskManager_Shutdown and the opening of Wimp_CommandWindow shall do nothing and be logged. | K05 15 |
| LS-R229 | U | Font_Caret shall draw an EORed vertical line in a redraw, and outside a redraw shall draw nothing, be logged, and succeed. | K05 5.6 |
| LS-R230 | U | OS_ReadPoint shall give a point off the screen (R4 -1) and be logged. | K05 15 |
| LS-R231 | U | OS_Mouse shall give the pointer's position and buttons from Wimp_GetPointerInfo and the monotonic time in R3. | K05 5.6 |
| LS-R232 | U | The kernel's conversions, OS_ConvertHex8 &D4 to OS_ConvertFileSize &EC, shall be in `libriscos/swix_classic.c`'s table, which every program that calls a SWI has, as on RISC OS, where any program may call them. | K05-R26 |
| LS-R240 | U | The OS_Convert SWIs of `libriscos/swix_classic.c` shall write their text into R1's buffer, giving R0 the buffer, R1 the terminating zero and R2 the bytes left, or fail with &1E4 `Buffer overflow` when R2 is not more than the text's length. | K05 10 |
| LS-R241 | U | OS_ConvertFileSize shall divide the size by 1024 while it is 4096 or more, rounding the lost bit, and name the unit as bytes, kbytes, Mbytes or Gbytes, singular for 1. | K05 5.6 |

### 5.12 The SWIs of `libriscos/swix_misc.c`

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R242 | U | Wimp_Extend 11 shall write the furniture's sizes for the window in the block's first word from the block's offset 4, or fail with &1E4 when there is no block. | K05 5.6 |
| LS-R243 | U | Wimp_Extend 13 shall give R1's name with `22` added when that file exists, else the name itself, in R2's buffer, with R3 set to the bytes left. | K05 5.6 |
| LS-R244 | X | If neither file exists, then Wimp_Extend 13 shall fail with &D6 `File '<name>' not found`, and if the buffer is too small, with &1E4. | K05 10 |
| LS-R245 | U | Wimp_Extend 15 shall give Wimp_SlotSize's three values in 4 KB pages. | K05 5.6 |
| LS-R246 | U | Wimp_Extend 1 to 10, 12 and 14 shall leave the registers as they were and be logged, and any other unknown reason shall not be an error. | K05 15 |
| LS-R247 | U | Wimp_SpriteOp 36 and OS_SpriteOp 36 shall define pointer shape 2 to 4 from a sprite in the Wimp's pool, adding a sprite from the program's area to the pool first, with the active point R4 and R5 taken modulo 64. | K05 5.6 |
| LS-R373 | E | When OS_SpriteOp 512+36 is called, the register layer shall take the sprite from its address in R2 alone, without reading R1, adding it to the Wimp's pool by its name with the other sprites so given, at most 16. | K05 5.6 |
| LS-R248 | X | If the shape number is outside 1 to 4, then SpriteOp 36 shall fail with &1E6, and if the sprite is not in the pool, with &86 `Sprite '<name>' not found`. | K05 10 |
| LS-R249 | U | Wimp_SpriteOp shall pass every reason but 36 to the built-in table's handler. | K05 5.6 |
| LS-R250 | U | Wimp_CreateWindow shall add the sprite area at the window block's offset 64 to the task's pool, once for each area and again when its used size changes, for up to 7 areas of at most 16 MB, before it calls the built-in handler. | K05 7.7 |
| LS-R251 | U | Wimp_ReadPixTrans shall give the scale factors at R6 and, for a sprite of 16 colours or fewer, a translation table at R7 from the sprite's palette or the Wimp's. | K05 5.6 |
| LS-R252 | U | Wimp_BaseOfSprites shall give two empty sprite areas. | K05 5.6 |
| LS-R253 | U | ColourPicker_OpenDialogue to ColourPicker_ReadDialogue shall turn RISC OS's block into the typed picker's calls and back, failing with the picker's error. | K05 5.6 |

### 5.13 Wimp_ReportError

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R260 | U | Wimp_ReportError shall read the name from R2, without a leading `\`, up to its first control character and at most 63 characters. | K05 8.6 |
| LS-R261 | U | The title shall be `Error` when there is no name, the name itself when R1 bit 4 is set, and `Message from <name>` otherwise. | K05 8.6 |
| LS-R262 | S | While R1 bit 8 is set, Wimp_ReportError shall take the sprite's name from R3 and the extra buttons from R5. | K05 8.6 |
| LS-R263 | U | When there is a name and no sprite, the sprite shall be `!` and the name in lower case, at most 15 characters in all. | K05 8.6 |
| LS-R264 | U | A program error shall be an error number with bit 31 set, one of the form &1Bxxxxxx, or one in the Wimp's list. | K05 8.6 |
| LS-R265 | E | When the error is a program error, Wimp_ReportError shall first show `<name> may have gone wrong. Click Continue to try to resume or Quit to stop <name>.`, with `Application` for a missing name, and the buttons Continue, Quit and Describe. | K05-R17 |
| LS-R266 | E | When Describe is chosen, Wimp_ReportError shall show the error with the program's buttons and return that box's answer. | K05 8.6 |
| LS-R267 | E | When Continue is chosen, Wimp_ReportError shall return R1 bits 24 to 27, or 1 when they are 0. | K05 8.6 |
| LS-R268 | E | When Quit is chosen, Wimp_ReportError shall return R1 bits 28 to 31, or 2 when they are 0 and R1 bit 1 allows Cancel, and otherwise end the program with `exit(1)`. | K05 8.6 |
| LS-R269 | U | Wimp_ReportError shall show any other error in one box. | K05 8.6 |
| LS-R270 | U | Wimp_ReportError shall set R1 to the answer, at least 1, and ignore R4. | K05 8.6 |
| LS-R271 | U | `swix_report()` shall show its error through the same handler and return the answer. | K05 5.3 |

### 5.14 The SWI log and the trace

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R280 | U | Each SWI that a program calls and the layer lacks, or answers in part, shall be recorded in that program's SWI log with its registers and its caller. | K05-R15 |
| LS-R281 | U | A call shall be logged as partial when its handler calls `swix_part()` or fails with &1E6 and a text that contains `not on ROSLIN`. | K05 8.1 |
| LS-R282 | S | While `swix_log_quiet()` is on, the layer shall log nothing. | K05 8.7 |
| LS-R283 | U | The log shall be `$ROSLIN_SWILOG/<program>,fff` when `ROSLIN_SWILOG` is set and not empty, and `SWILogs/<program>,fff` under `$ROSLIN_HOME`, else `$HOME`, otherwise. | K05 5.7 |
| LS-R284 | X | If `ROSLIN_SWILOG` is `off` or `0`, or it is unset or empty and neither `ROSLIN_HOME` nor `HOME` is set, then the layer shall keep no log. | K05 8.7 |
| LS-R285 | E | When the first entry is made, the layer shall make the log's directory with mode 0755 and register an exit handler that writes the log again. | K05 8.7 |
| LS-R286 | U | The program's name shall be the leaf of its executable, or the parent directory's name for `!Run`, `!RunImage`, `RunImage`, an empty leaf or a leaf beginning `Engine-`, without a leading `!`, with `/`, `,` and `.` made `_`, without a trailing `_` and three hexadecimal digits, at most 63 characters, and `program` when nothing is left. | K05 8.7 |
| LS-R287 | E | When a call has the number, reason, kind and note of an existing entry, the layer shall add one to its count. | K05 8.7 |
| LS-R288 | E | When a call matches no entry and fewer than 512 entries exist, the layer shall make an entry with the low 32 bits of the registers as they came in and up to three caller frames, named from the image's symbols, that are not the layer's gate functions or RISC_OSLib's veneers. | K05 8.7 |
| LS-R289 | U | The layer shall keep the registers of each call as they came in on a per-thread stack of 16, so that a nested call does not lose the outer call's. | K05 7.5 |
| LS-R290 | U | An entry's reason shall be the one `swix_part()` gives, or for a `not on ROSLIN` error R0 as it came in, its low byte for OS_SpriteOp. | K05 8.7 |
| LS-R291 | U | An entry's name shall be the table's, else `swix_swi_name()`'s, else `SWI_&<number>`, at most 47 characters, and its note at most 119 characters with double quotes and line ends made single quotes. | K05 7.5 |
| LS-R292 | U | An entry of kind `none` shall have the note `not in libriscos's table`. | K05 7.5 |
| LS-R293 | E | When an entry is made, the layer shall write the whole log again. | K05 8.7 |
| LS-R380 | U | Each write of the log shall take a lock on its directory, read the log again, and add what the process has counted since it last wrote, so that copies of a program that run together do not lose each other's counts and an entry taken out of the file comes back only when the call is made again. | K05-R27 |
| LS-R381 | U | Each line of the log shall end its registers and caller with the day of the last such call and the release it was made on, `-` where that is not known. | K05-R28 |
| LS-R382 | E | When `swix_log_program()` names the file of an ARM program, the log shall be that program's from then on, and `swix_log_refused()` shall add the calls that runarm32 itself refuses. | K05-R30 |
| LS-R383 | U | `swix_log_name()` shall add a line `name "<name>" why="<reason>"` with the day and the release, once for each name and reason, at most 128 in all. | K05 7.5 |
| LS-R384 | E | When a program asks OS_SWINumberFromString for a name that ROSLIN does not know, the layer shall add such a line for the name. | K05-R29 |
| LS-R294 | U | The SWI log shall be written whole to a temporary file and renamed into place. | K05-R16 |
| LS-R295 | U | The log shall begin with the line `# SWIs <program> called that ROSLIN's libriscos lacks (none) or has in part (part): docs/SWIS.md`, and give each entry on one line with the number in at least five hexadecimal digits, the name, the reason (`-` for none), the count, the kind, R0 to R9, the caller, the day, the release and the note. | K05 7.5 |
| LS-R296 | U | `swix_swi_name()` shall give the name, without the X, of any of the 1388 SWIs in `libriscos/swix_names.c` by binary search, or NULL. | K05 5.2 |

### 5.15 The 32-bit-clean process

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R300 | S | While a process is 32-bit clean, its heap, its program's main stack and its argument strings shall lie below 2 GB. | K05-R18 |
| LS-R301 | S | While a process is 32-bit clean, every other address its program can be given by the C library or the layer, its environment strings and its thread-local storage included, shall lie below 2 GB. | K05-R18 |
| LS-R302 | E | When `main()` starts, `libriscos/lowmem.c` shall copy the argument strings into the low heap, set `swix_clean32` to 1, and only then start the program. | K05 8.4 |
| LS-R303 | E | When `main()` starts, `libriscos/lowmem.c` shall map a 16 MB stack at &10000000 without replacing a mapping, or at &11000000 when that place is taken. | K05 8.4 |
| LS-R304 | X | If neither place can be mapped, then `main()` shall write `lowmem: the stack below 2 GB could not be mapped` and return 1. | K05 8.4 |
| LS-R305 | X | If the program's thread cannot start, then `main()` shall write `lowmem: the program's thread could not start` and return 1. | K05 8.4 |
| LS-R306 | E | When the program thread starts, it shall record itself as the program thread, send SIGSEGV, SIGBUS, SIGILL and SIGFPE to the fault handler on a 256 KB alternate stack, and map a read-only page at address 0 where Linux allows it. | K05 8.4 |
| LS-R307 | O | Where the build is for x86-64, the program thread shall turn on the floating-point divide-by-zero trap unless `ROSLIN_FPE` begins with `0`. | K05 8.4 |
| LS-R308 | E | When `ro_main()` returns, `main()` shall wait for the thread and return `ro_main()`'s result. | K05 8.4 |

### 5.16 The low heap

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R320 | E | When the first block is asked for, the low heap shall reserve &20000000 to &60000000 without replacing a mapping and without reserving swap. | K05 7.6 |
| LS-R321 | X | If that region cannot be mapped, then the low heap shall write `lowmem: the heap below 2 GB could not be mapped` and abort. | K05 8.4 |
| LS-R322 | U | The low heap shall give every block 16-byte alignment and a 16-byte header that holds its size. | K05 7.6 |
| LS-R323 | U | The low heap shall keep blocks of up to 32768 bytes in classes, four to each power of two, each with its own last-in, first-out free list. | K05 7.6 |
| LS-R324 | U | The low heap shall give larger blocks first fit from an address-ordered list of free extents, split when the rest is at least 32768 + 32 bytes and merged with their neighbours when freed. | K05 7.6 |
| LS-R325 | U | The low heap shall take new memory from the unused top of the region, and return NULL with `ENOMEM` when the region cannot hold the block. | K05 7.6 |
| LS-R326 | U | The low heap shall guard its lists with one mutex, and mark the thread that holds it. | K05 7.6 |
| LS-R327 | X | If `free()` or `realloc()` is given a block that is not one in use in the low heap, then the low heap shall write `lowmem: free of a block that is not the heap's`, show &80000020 `Unrecoverable error in run time system: free failed`, and end the program with `_exit(1)`. | K05 10 |
| LS-R328 | U | `calloc()` shall fail with `ENOMEM` when the product of its arguments overflows. | K05 5.5 |
| LS-R329 | U | `realloc()` to a smaller size shall keep the block, unless a large block shrinks to half its size or less. | K05 15 |
| LS-R330 | U | `aligned_alloc()`, `memalign()` and `posix_memalign()` with an alignment above 16 shall give a large block whose header lies just below the aligned address. | K05 15 |
| LS-R331 | U | `malloc_usable_size()` shall give a block's size, or 0 for a pointer that is not a block in use. | K05 5.5 |

### 5.17 Faults

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R340 | U | A fault in a 32-bit-clean program shall end that program and no other, unless the program's own handler or the uncaught-trap rule lets it continue. | K05-R19 |
| LS-R341 | O | Where the build is for AArch64, a SIGSEGV below address 4096 made by an integer load (LDR, LDUR, LDP or LDPSW) shall set the destination registers to 0, write back the base for the indexed forms, and go on at the next instruction. | K05 8.5 |
| LS-R342 | X | If a fault comes while the thread holds the heap's lock, then the fault handler shall end the program at once. | K05-R21 |
| LS-R343 | X | If a fault comes on a thread other than the program thread, then the fault handler shall give it to the Worker pool, and end the program at once when the pool does not take it. | K05 8.5 |
| LS-R344 | X | If a fault comes while a request to wimpd is half sent or unanswered, then the fault handler shall end the program at once. | K05-R21 |
| LS-R345 | E | When the fault handler ends the program at once, it shall write a line naming the program counter and the cause and a line that `tools/symbolise.sh` can read, restore the signal's default action and raise it, and `_exit()` with 128 plus the signal when the raise returns. | K05 8.5 |
| LS-R346 | E | When any other fault comes, the fault handler shall write a line naming the signal, the program counter, the address and the caller, with up to 8 frame-record callers on AArch64, then a line that `tools/symbolise.sh` can read. | K05 8.5 |
| LS-R347 | U | A fault that a 32-bit-clean program does not catch shall be reported with RISC OS 5.30's C library error number and text, set as the program's last error. | K05-R20 |
| LS-R348 | E | When a SIGSEGV or SIGBUS with no program handler, at an address from &80000000 to &FFFFFFFF, is made by an integer load or store of at most 4 bytes while no box is showing, the fault handler shall show `Uncaught trap: Internal error: undefined instruction at &<pc>, pc = <pc>: registers at <address>` and go on at the next poll through `ro_trap_resume`. | K05 8.5 |
| LS-R349 | O | Where the build is for AArch64 and no resume point is set, the fault handler shall step past an uncaught trap's instruction, a load giving 0. | K05 8.5 |
| LS-R350 | O | Where the build is for x86-64, the fault handler shall treat a fault as an uncaught trap only while `ro_trap_resume` is set. | K05 8.5 |
| LS-R351 | E | When the program has no handler for the fault, or its handler faulted again before another poll, the fault handler shall report the error through `swix_report()` with Cancel and Postmortem, then show `Return code too large`, then restore the signal's default action and raise it. | K05-R19 |
| LS-R352 | E | When Continue is chosen in that report and a resume point is set, the fault handler shall go on at the program's next poll. | K05 8.5 |
| LS-R353 | E | When Postmortem is chosen, the fault handler shall write a line to standard error. | K05 8.5 |
| LS-R354 | O | Where `swix_report()` is not linked, the fault handler shall show `Unrecoverable internal error (<text>), must exit immediately` instead. | K05 8.5 |
| LS-R355 | E | When the program has a handler for the fault, the fault handler shall call it and record the poll count, so that a second fault before the next poll is known to be the handler's. | K05 8.5 |

### 5.18 Signals and standard output

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R360 | E | When the program sets a handler for SIGSEGV, SIGBUS, SIGILL or SIGFPE, `ro_signal()` shall record it, keep the fault handler installed, and return the previous one. | K05 5.5 |
| LS-R361 | E | When the program sets a handler for SIGKILL or SIGSTOP, `ro_signal()` shall report success without effect. | K05 12 |
| LS-R362 | E | When the program sets a handler for a signal other than SIGSEGV, SIGBUS, SIGILL, SIGFPE, SIGINT and SIGABRT, `ro_signal()` shall record it and give the signal Linux's default action, or ignore it when the handler is `SIG_IGN`. | K05-R22 |
| LS-R363 | U | `ro_signal()` shall install the program's handlers for SIGINT and SIGABRT. | K05 5.5 |
| LS-R364 | S | While a redraw or a sprite has the VDU's output, `ro_printf()`, `ro_puts()` and `ro_putchar()` shall send the program's output to the VDU, and to standard output otherwise. | K05 5.5 |

### 5.19 Concurrency

| id | pat. | requirement | trace |
|---|---|---|---|
| LS-R370 | U | The error block, the last registers, the OS_WriteI number, the nesting depth and the log's call stack shall be per thread. | K05 9 |
| LS-R371 | U | The SWI log shall guard its entries with one mutex. | K05 9 |
| LS-R372 | U | The layer shall hold no lock across a call to wimpd. | K05 9 |

## 6. Interfaces

K05 gives each in full; this document does not repeat them.

| interface | where |
|---|---|
| `_swix()`, `_swi()`, `_kernel_swi()` and the `kernel.h` veneers; the mask word | K05 5.1 |
| the entry points for runtimes and libraries | K05 5.2 |
| the internal interface for handlers | K05 5.3 |
| the RISC_OSLib gate | K05 5.4 |
| the link-time contract of `libriscos/lowmem.c` | K05 5.5 |
| the SWIs answered | K05 5.6 |
| the SWI log, the trace and the profile | K05 5.7, 7.5 |
| the table entry, the error block and the Declaritive_Dispatch block | K05 7.1, 7.2, 7.4 |
| the low heap and the other state | K05 7.6, 7.7 |
| errors | K05 10 |
| environment variables and the build | K05 11 |

## 7. Verification

The suites are in `tests/suites.tab` (K05 14).

| test | requirements |
|---|---|
| `tests/swistest.cpp` (suite `swistest`) | LS-R08, LS-R11, LS-R64, LS-R144 to LS-R150, LS-R190 to LS-R192, LS-R197, LS-R198, LS-R199, LS-R202, LS-R203 to LS-R209, LS-R210, LS-R211, LS-R214, LS-R215, LS-R216, LS-R217, LS-R220, LS-R229, LS-R232, LS-R240, LS-R241, LS-R280, LS-R283, LS-R287, LS-R288, LS-R292 |
| `tests/libtest.c` | LS-R11, LS-R64 |
| `tests/lowtest.c` (suite `rosapps-lowmem`) | LS-R300, LS-R320, LS-R322 to LS-R325 |
| `tests/swilog_check.h`, in each suite that runs RISC OS programs | LS-R280, LS-R295 |
| `tests/swi-compare.py` with `tests/opsplay.c` | LS-R02, LS-R20, LS-R23 |
| `nullpacetest` | LS-R101, LS-R104, LS-R105, LS-R107 |
| `stage4-tbfaults` | LS-R264, LS-R265, LS-R340, LS-R347, LS-R348, LS-R351 |
| `rosapps-edit`, `rosapps-draw`, `rosapps-paint` and the other suites of RISC OS's own programs | LS-R43, LS-R44, LS-R300, LS-R302, LS-R303 |
| `rosapps-dao` | LS-R225 |
| `rosapps-drawdrag` | LS-R247 |
| `rosapps-paintsort` | LS-R210 |
| `tools/swis-table.py --check` | LS-R296 |

Tests we want:

- an X SWI that fails through `rlib_swi_psr()` in a RISC_OSLib program,
  and the error read back through R0 (LS-R72);
- every address a 32-bit-clean program can hold, its environment
  strings and a thread-local variable's included (LS-R301);
- `_BLOCK` refused, a nested `_swix()` that keeps the outer output
  signature, and a pointer above 4 GB from `swix_regs32()` (LS-R26,
  LS-R30, LS-R45);
- `_kernel_swi_c()`'s carry after an earlier SWI set it, and
  `rlib_swi_psr()`'s C after an unknown SWI (LS-R49, LS-R70);
- OS_SWINumberToString for X forms below &100 (LS-R180);
- Wimp_PollIdle with R2 far ahead of the clock (LS-R101);
- `*Wipe` and OS_CLI with names and commands longer than their buffers
  (LS-R154, LS-R222);
- the log written on a full disc (LS-R294);
- the ends-at-once paths: a fault inside the heap, on a pool thread and
  in a request to wimpd (LS-R342 to LS-R345);
- `ro_signal()` for SIGTERM and SIGPIPE (LS-R362).

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| LS-R72 | `rlib_swi_psr()` (`rlib/rlib_roslin.h`) puts `(u32)(uintptr_t)e` in R0, and RISC_OSLib's veneers turn it back with `(os_error *)(unsigned long)r[0]` (BOX's `rosgd/rlib/swi.c`, `error_of()`). The error block is `last_error`, a `__thread` variable of `libriscos/swix.c`, not in the image as the header's comment says. musl's `pthread_create()` (zig 0.15.2, `src/thread/pthread_create.c`:279) puts a thread's TLS on the stack it is given only when the TLS and its 1 KB of keys come to less than 2 KB; libriscos's TLS alone (`last_error` 256 bytes, the log's `now[16]` 1536) takes it past that, so the program thread's TLS is in an `mmap()` of its own, above 4 GB. An X SWI that fails in Edit, Draw or Paint (an XOS_File of a missing file through `os_swix()`, say) gives the program an error pointer with its top 32 bits gone, and reading its text faults or shows other memory. |
| LS-R301 | `main()` (`libriscos/lowmem.c`) copies `argv` below 2 GB but not the environment, so `getenv()` gives a pointer into the kernel's initial stack, far above 2 GB; and every `__thread` variable of the program thread is above 4 GB, as in the row above. A program that keeps `getenv("App$Dir")`'s result in an `int`, or passes it to a SWI through RISC_OSLib's `os_regset`, uses an address cut to 32 bits; `_swix()` in a 32-bit-clean process sign-extends the low 32 bits of such a pointer (`call()`, `libriscos/swix.c`) and the handler reads the wrong memory. |
| LS-R49 | The LP64 path of `_kernel_swi()` (`libriscos/swix.c`) runs the handler without setting `swix_carry_now` to -1 first, and `_kernel_swi_c()` (`libriscos/riscosc_kernel.c`) reads it. After an OS_BGet through `_swix()` that hits the end of a file (C set), a `_kernel_swi_c()` of OS_ReadMonotonicTime gives `*carry` 1. |
| LS-R70 | `swix_regs32()` (`libriscos/swix.c`) returns "not known" before it sets `swix_carry_now` to -1, and `rlib_swi_psr()` then sets C from the previous call. An XSWI that no table holds, called after an OS_BGet at the end of a file, comes back with C set as well as V. |
| LS-R101 | `swi_poll()` (`libriscos/swix.c`) computes the wait, at the start and after a dropped message, as `d * 10` in an `int32_t`, which overflows when R2 is more than 214,748,364 cs (about 24.8 days) ahead of the clock. In practice the product is negative, the wait is 0, and a Wimp_PollIdle meant to sleep returns a null event at once; since Wimp_PollIdle is not paced, a program that asks so spins on the processor. |
| LS-R180 | `so_swi_number_to_string()` (`libriscos/swix.c`) tests `no >= OS_WriteI` on the number with its X bit, so every X form of a SWI below &100 that a table holds is named as an OS_WriteI: XOS_Byte (&20006) gives `XOS_WriteI+-250`. |
| LS-R154 | `fs_wipe()` (`libriscos/swix.c`) builds each top-level object's path with `snprintf()` into 1100 bytes and does not check for truncation; with a directory path of 1023 bytes and a matching leaf of 100 characters the path is cut to a 75-character prefix of the leaf, and if an object of that shorter name exists it is the one unlinked, or wiped with its contents when R3 bit 0 is set. (Only `wipe_tree()`, below the top level, checks.) |
| LS-R222 | `os_cli_swi()` (`libriscos/swix_classic.c`) copies at most 1023 characters and runs what it has; OS_FSControl 3 and 4 (`swi_fscontrol()`, `libriscos/swix.c`) do the same at 1094. A `Delete` or `Wipe` whose name runs past the line runs on a shorter name, which can be another file's. |
| LS-R194 | The table of `libriscos/swix_classic.c` declares OS_DynamicArea's outputs and OS_ReadDynamicArea's as `i`, though R3 (and R8 for reason 2) and R0 hold host addresses; in an LP64 process `dynamic_area()` takes the area's 32 MB with musl's `malloc()`, which maps it above 4 GB, and `_swix()` writes the base as an `int`. `_kernel_osgbpb()` (`libriscos/riscosc_kernel.c`) likewise sets `dataptr` from R2 cut to 32 bits. An LP64 program that makes a dynamic area and writes to its base faults. |
| LS-R294 | `write_log()` (`libriscos/swix_log.c`) does not check `fprintf()` or `fclose()`, and renames the temporary file into place whatever they gave; on a full disc a log cut short replaces the whole one, and its earlier counts are lost on the next run. |
| LS-R348 | `narrow_access()` on x86-64 (`libriscos/lowmem.c`) takes every instruction that does not begin `0F` after its prefixes, and has no REX.W, as an integer access of at most 4 bytes: a VEX-coded AVX store (`C4`, `C5`), an x87 store of a double (`DD`) or a `rep movsb` (`F3 A4`) at &80000000 or above is taken as an uncaught trap, and the program goes on at its next poll where RISC OS 5.30 would end it with "abort on data transfer". |
| LS-R143 | `swi_gbpb()` and `fs_wipe()` (`libriscos/swix.c`) put R1 itself in their error text with `%s`, so a name ended by a carriage return is followed in the box by whatever bytes lie after it, up to the next NUL, which may be past the end of the program's memory. |

## 9. Known limitations

K05 15 lists them. Those that bear on these requirements:

- A 32-bit-clean process exists only on Linux; on the Mac the ring falls
  back to the heap (LS-R128, LS-R129).
- `_BLOCK` masks are refused, and an LP64 `_kernel_swi()` refuses every
  SWI with a pointer input (LS-R26, LS-R48).
- `swix_regs()`, `swix_regs32()`, `_kernel_swi()` and `_swi()` do not save
  and restore the nested state, and `swix_out_now`, `swix_carry_now` and
  `swix_swi_now` are shared by all threads (LS-R30).
- Handlers trust the program's pointers, except where K05 12 names a check
  (LS-R56, LS-R197, LS-R250).
- OS_GBPB 5 to 8, the current directory and library, module operations
  other than claim, free and extend, environment handlers and
  ColourPicker's models are not kept (LS-R141, LS-R160, LS-R174, LS-R201,
  LS-R227), and OS_HeapSort's comparison routines are called only in
  runarm32 (LS-R211).
- Only the UK territory exists (LS-R220).
- Page-zero reads are emulated only on AArch64, and on x86-64 an uncaught
  trap goes on only at a poll (LS-R341, LS-R350).
- `aligned_alloc()` loses the bytes it skips, and `posix_memalign()`
  reports `ENOMEM` for every failure (LS-R330).
- A Declaritive_Dispatch block is valid only until the ring wraps
  (LS-R130).

## 10. Related documents

- [K05](../../../ROSLINSPEC/key/K05-swi-layer.md): the design.
- docs/SWIS.md: the table of SWIs and the log.
- [swi-wimp-vdu.md](swi-wimp-vdu.md), [swi-graphics.md](swi-graphics.md)
  and [swi-system.md](swi-system.md): the handlers the dispatcher reaches.
- [os.md](os.md): the OS layer's typed calls.
- [K09](../../../ROSLINSPEC/key/K09-risc-oslib.md): RISC_OSLib and RISC OS's own C programs.
- [K13](../../../ROSLINSPEC/key/K13-declaritive.md): Declaritive.
- [apps/runarm32/spec.md](../../apps/runarm32/spec.md): runarm32, which calls `swix_regs32()` and runs on `libriscos/lowmem.c`.
- [The high-level design](../../../ROSLINSPEC/01-high-level-design.md): HLD-R04, R14, R15 and R27.
