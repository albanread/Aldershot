# The SWI layer

## Introduction and Overview

A program written for RISC OS calls the operating system through SWIs. It names a SWI by number and passes ten 32-bit registers. ROSLIN's Linux kernel has no SWIs. The *SWI layer* of libriscos answers them inside the calling program. It finds the SWI in a table, reads the registers by the SWI's signature, runs a C handler that turns RISC OS's registers and blocks into libriscos's typed calls, and writes the results back. No system call is made for the SWI itself, and a handler sends a request to wimpd or a service only when its work needs one.

The SWI layer serves four kinds of caller:

- C programs that use the RISC OS C library's SWI interface, `_swix()`, `_swi()` and `_kernel_swi()`;
- C programs written for RISC OS (Edit, Draw, Paint, PipeDream, StrongED, StrongHelp and the Toolbox), most of which call SWIs through RISC_OSLib's veneers;
- language runtimes (BBC BASIC's `SYS`, Lua, Tcl, Forth, Mojo) that call SWIs on arrays of registers;
- `runarm32`, which passes the SWIs of classic ARM code to the same table.

This chapter describes how a SWI reaches its handler, how to call SWIs from C, the 32-bit-clean process in which RISC OS's own C programs run, faults, and the log of missing SWIs. The handlers themselves are described in chapter *System SWIs*, in Volume 2 (the Wimp SWIs) and in Volume 3 (the graphics SWIs).

The code is `libriscos/swix.c` (the dispatcher and the entry points), `libriscos/riscosc/swis.h` and `libriscos/riscosc/kernel.h` (the public headers), `libriscos/riscosc_kernel.c` (the `kernel.h` functions), `libriscos/swix_log.c` (the log) and `libriscos/lowmem.c` (the 32-bit-clean process).

## Technical details

### The path of a SWI

```mermaid
flowchart TD
    Caller[Program or runtime]
    Disp[Dispatcher]
    Libs[Library tables]
    Table[Built-in table]
    Log[SWI log]
    Handler[Handler]
    Typed[Typed calls]
    Caller -->|number and registers| Disp
    Disp --> Libs
    Disp --> Table
    Disp -->|not known| Log
    Libs --> Handler
    Table --> Handler
    Handler --> Typed
```

*How a SWI reaches its handler*

1. The caller supplies a SWI number and registers through `_swix()`, through RISC_OSLib's gate `rlib_swi_psr()`, through `swix_regs()` for a runtime, or through `swix_regs32()` from runarm32.
2. The dispatcher clears the X bit (&20000) and looks the number up, first in the tables that libraries linked into the program have registered, in the order they registered them, and then in the built-in table. Every number from OS_WriteI (&100) to OS_WriteI+255 (&1FF) is served by one entry.
3. A number that is in no table is logged, and the call fails with error &1E6 `SWI &<number> not known`. This is RISC OS's number for the SWI of a module that is not loaded, so a program reports it as it would on RISC OS.
4. Each input register is read by the SWI's input signature and passed to the handler.
5. The handler runs, in the caller's process and on the caller's thread.
6. On success, each output register the caller asked for is written by the output signature.

A SWI called without the X bit that fails ends the program after reporting the error in a box, as the RISC OS C library's default handler does. A SWI called with the X bit returns its error.

### Signatures

Each table entry has two signatures, one character for each of R0 to R9:

| Character | Register |
|---|---|
| `-` | Not used |
| `i` | An integer, passed as a 32-bit `int` and sign-extended |
| `p` | A pointer, passed whole |

OS_File's signatures, for example, are `ippipp----` in and `i-iiiii---` out. The signature lets a 64-bit program pass a 64-bit pointer in a "register" through `_swix()`, because the layer knows which arguments are pointers.

### Calling a SWI from C

`libriscos/riscosc/swis.h` provides the RISC OS C library's `_swix()` and `_swi()`, with the same mask encoding. A program includes it as `riscosc/swis.h`, with `libriscos` on its include path:

```
#include "riscosc/swis.h"

int type, length;
_kernel_oserror *e = _swix(0x08 /* OS_File */, _INR(0, 1) | _OUT(4) | _OUT(6),
                           23, "/home/Documents/Notes", &length, &type);
if (e) fprintf(stderr, "%s (&%X)\n", e->errmess, e->errnum);
```

The mask word has this layout:

| Macro | Bits | Meaning |
|---|---|---|
| `_IN(i)` | `1 << i`, bits 0 to 9 | Register Ri is an input, taken from the next argument |
| `_INR(i, j)` | bits i to j | Registers Ri to Rj are inputs |
| `_OUT(i)` | `1 << (31 - i)`, bits 22 to 31 | Register Ri is an output, written through the next argument |
| `_OUTR(i, j)` | | Registers Ri to Rj are outputs |
| `_OUT(_FLAGS)` | bit 21 | The flags are an output |
| `_BLOCK(i)` | bit 11, with i in bits 12 to 15 | Refused on ROSLIN |
| `_RETURN(i)` | `i << 16` | The register `_swi()` returns, or the flags for `_RETURN(_FLAGS)` |

Inputs are taken from the arguments in register order, and then outputs are written through the following arguments in register order. An input that is a pointer is passed as a pointer. An output that is a pointer is written as a `void *`, and any other output as an `int`. A NULL destination is skipped. For `_OUT(_FLAGS)` the flags word is `_C` if the SWI set the carry, and 0 otherwise. The flag bits are `_N` (bit 31), `_Z` (30), `_C` (29) and `_V` (28), the ARM's PSR bits.

`XOS_Bit` is defined as 0x20000.

### The 32-bit-clean process

RISC OS's own C programs keep addresses in 32-bit `int`s throughout. On ROSLIN such a program runs as a *32-bit-clean process*: a 64-bit Linux process whose image, heap, stack and argument strings all lie below 2 GB, so that every address it can hold fits. The program is linked statically and not position-independent, with `libriscos/lowmem.c`, which supplies:

- `main()`, which copies the argument strings into the low heap, maps a 16 MB stack at 0x10000000 (or 0x11000000 when that place is taken), and runs the program's own `ro_main()` on a thread on that stack;
- `malloc()`, `free()`, `calloc()`, `realloc()` and the aligned allocators, over a 1 GB heap reserved at 0x20000000;
- `ro_signal()`, which records the program's signal handlers and installs the fault handler;
- `ro_printf()`, `ro_puts()` and `ro_putchar()`, which send output to the VDU while a redraw or a sprite has the output, and otherwise to standard output.

The program is compiled with `-Dmain=ro_main`, and a RISC_OSLib program also with `-Dsignal=ro_signal -Dputs=ro_puts -Dprintf=ro_printf -Dputchar=ro_putchar`, `-fno-PIE` and `-ftrivial-auto-var-init=zero`. Chapter *Building and testing* gives the rules.

| Region | Address | Size |
|---|---|---|
| Program stack | 0x10000000, or else 0x11000000 | 16 MB |
| Low heap | 0x20000000 to 0x60000000 | 1 GB |
| Low memory ring (Declaritive_Dispatch's blocks) | 0x40000000 | 4 MB |
| Page zero | 0 | one read-only page, where Linux allows it |

The environment handlers MemoryLimit (0) and ApplicationSpace (14) read as 0x60000000.

A 32-bit-clean process exists only on Linux, because macOS maps nothing below 4 GB. A program that needs one is not built for the Mac host.

On AArch64, a load from below address 4096 by an integer load instruction reads as zero and the program continues, so that page zero reads as zeros as it does on RISC OS.

### Faults in a 32-bit-clean process

A fault ends the program that caused it, and no other. The handler acts in this order:

1. A fault while the heap lock is held, or while a request to wimpd is half sent, ends the program immediately, without a box.
2. A fault on a thread other than the program thread is passed to the Worker pool, which fails that thread's job.
3. An *uncaught trap* (a load or store of at most 4 bytes at an address from &80000000 to &FFFFFFFF, with no program handler) shows the box `Uncaught trap: Internal error: undefined instruction at &<pc>` and the program continues at its next poll where it can.
4. With a program handler set by `signal()`, the handler is called, and the error is set as below.
5. Otherwise the error is reported through Wimp_ReportError, with the `may have gone wrong` box first, Continue, Quit and Describe, and the program ends by the signal.

The program's last error is set to RISC OS 5.30's C library's number and text:

| Signal | Number | Text |
|---|---|---|
| SIGILL | &80000000 | `Internal error: undefined instruction at &<pc>` |
| SIGSEGV, SIGBUS | &80000002 | `Internal error: abort on data transfer at &<pc>` |
| SIGFPE | &80000200 | `Floating point exception` |
| SIGFPE, invalid operation | &80000201 | `Floating point exception: invalid operation` |
| SIGFPE, division by zero | &80000202 | `Floating point exception: division by zero` |
| SIGFPE, overflow | &80000203 | `Floating point exception: overflow` |
| SIGFPE, integer division | &80000020 | `Divide by zero` |

Each fault also writes two lines to standard error: one naming the signal, the program counter and the cause, and one that `tools/symbolise.sh` turns into source lines. A RISC OS program's handlers for signals that Linux sends from outside, such as `SIGTERM`, are recorded but not installed, so that the program can still be stopped.

### The log of missing SWIs

Every program that has the SWI layer records, as it runs, each SWI it calls that libriscos lacks or answers only in part. It costs nothing until something is missing. The log is a Text file, `SWILogs/<program>,fff`, in the home (`$ROSLIN_HOME`, else `$HOME`), which the filer opens. `ROSLIN_SWILOG=DIR` writes the logs to DIR, and `ROSLIN_SWILOG=off` turns them off. An existing log is read first, so that its counts accumulate over runs.

The file starts with a header line, and has one line for each distinct SWI and reason:

```
&80159 PDriver_EnumerateDrivers reason=- count=8 kind=none R0=&0 ... caller=swi_inout+0x35b<draw_print_have_postscript+0x1f last=2026-12-28 release=rr35 note="not in libriscos's table"
```

| Kind | Meaning |
|---|---|
| `none` | The SWI is in no table. The program received error &1E6 `SWI &<number> not known` |
| `part` | The SWI is present, but not this reason, flag or register. Its handler returned an error that says `... is not on ROSLIN`, or recorded what it omitted |

`last` and `release` are the day and the ROSLIN release of the latest such call. They are `-` on a line written before the log recorded them.

A line of another kind records a name that the program asked for and that is not known, such as a disc in a file name, or a SWI given to OS_SWINumberFromString:

```
name "HostFS::NoDisc.$.x" why="Disc not known" last=2026-12-28 release=rr35
```

The log holds at most 512 SWI entries and 128 names. The program's name is the leaf of its executable, or the application directory's name for a `!RunImage` or an engine. For an ARM program under runarm32 it is the name of the program's own application. Several copies of a program may write one log, and their counts are added together.

### Tracing and profiling

| Variable | Effect |
|---|---|
| `ROSLIN_SWI_TRACE=1` | Traces every SWI with its registers in and out, each Wimp_Poll event and each Wimp_ReportError, on standard error |
| `ROSLIN_SWI_TRACE=/path` | As above, with the register lines of `swix_regs32()` written to `/path.<pid>` |
| `ROSLIN_SWI_PROFILE` | Times each SWI and prints the costliest at the first Wimp_Poll that returns a redraw event |
| `ROSLIN_FPE` | A value that begins with `0` leaves the x86-64 floating-point divide-by-zero trap off in 32-bit-clean programs |

### Threads

The error block, the last registers and the nesting depth are kept for each thread. The output signature and carry that a handler sets for one call (`swix_out_now`, `swix_carry_now`) and the number of the SWI being dispatched (`swix_swi_now`) are shared by the whole process, so two threads that call SWIs at the same moment can see each other's. Most handlers keep state that is meant for the program thread. A program should call its SWIs from one thread. The Worker SWIs (chapter *System SWIs*) provide threads for its own work.

## The calls

### The RISC OS C library interface

These are declared in `libriscos/riscosc/swis.h` and `libriscos/riscosc/kernel.h`.

### `_kernel_oserror`

**Definition**

```
typedef struct _kernel_oserror {
    int errnum;
    char errmess[252];
} _kernel_oserror;
```

**Fields**

| Field | Meaning |
|---|---|
| `errnum` | The error number |
| `errmess` | The error's text, ended by a zero |

**Use**

The RISC OS error block. Each thread has one, which the layer fills and returns, and it stays valid until the thread's next failing SWI. It is defined once, guarded by `DECL_OSERROR_DEFINED`, so that Declaritive's error is the same type.

### `_kernel_swi_regs`

**Definition**

```
typedef struct {
    int r[10];
} _kernel_swi_regs;
```

**Use**

The registers of `_kernel_swi()`. They are `int`s, so a SWI that takes a pointer can be called this way only in a 32-bit-clean process.

### `_swix()`

**Prototype**

```
_kernel_oserror *_swix(int swi_no, unsigned int mask, ...);
```

**On entry**

*swi_no* is the SWI's number, with or without the X bit. *mask* specifies which registers are inputs and outputs (see *Calling a SWI from C*). The inputs follow, then pointers to the outputs.

**On exit**

Returns NULL, or a pointer to the calling thread's error block. The outputs are written only on success.

**Errors**

&1E6 `SWI &<number> not known`. &1E6 `<name>: _BLOCK is not on ROSLIN` for a mask with `_BLOCK`. Any error the handler returns.

**Threads**

May be called from any thread, with the limits of *Threads* above.

**Use**

Calls the SWI and never ends the program. A call made from inside another SWI's handler restores the outer call's output signature, carry and SWI number when it returns.

**Related calls**

`_swi()`, `_kernel_swi()`, `swix_regs()`

### `_swi()`

**Prototype**

```
int _swi(int swi_no, unsigned int mask, ...);
```

**On entry**

As `_swix()`.

**On exit**

Returns the register that `_RETURN(n)` names, R0 by default. For `_RETURN(_FLAGS)` it returns `_C` when the SWI set the carry, and 0 otherwise.

**Use**

As `_swix()`, but an error is reported in a box and ends the program with exit status 1, through `swix_fatal()`.

**Related calls**

`_swix()`

### `_kernel_swi()`

**Prototype**

```
_kernel_oserror *_kernel_swi(int no, _kernel_swi_regs *in, _kernel_swi_regs *out);
```

**On entry**

*no* is the SWI's number. *in* holds R0 to R9.

**On exit**

Returns NULL with the registers in *out*, or the error.

**Errors**

In an LP64 process, any SWI whose input signature names a pointer register fails with &1E6 `<name> takes a pointer: call it with _swix on ROSLIN`.

**Use**

In a 32-bit-clean process this goes through `swix_regs32()`, and pointers in `int`s work as on RISC OS. In an ordinary 64-bit program use `_swix()` for any SWI that takes a pointer.

**Related calls**

`_kernel_swi_c()`, `_swix()`

### `_kernel_swi_c()`

**Prototype**

```
_kernel_oserror *_kernel_swi_c(int no, _kernel_swi_regs *in, _kernel_swi_regs *out, int *carry);
```

**On exit**

As `_kernel_swi()`. `*carry` is 1 when the call succeeded and the SWI set the carry, and 0 otherwise.

**Related calls**

`_kernel_swi()`

### `_kernel_last_oserror()`

**Prototype**

```
_kernel_oserror *_kernel_last_oserror(void);
```

**On exit**

Returns the thread's last error, if its text is not empty, or NULL.

**Use**

The error is never cleared.

### `_kernel_getenv()`

**Prototype**

```
_kernel_oserror *_kernel_getenv(const char *name, char *buffer, unsigned size);
```

**On entry**

*name* is a variable's name. *buffer* and *size* describe the buffer for its value.

**On exit**

Returns NULL with the value in *buffer*, or the error &124 `System variable not found`.

**Use**

Reads a system variable, and falls back to the process environment when the variable is missing or empty.

### `_kernel_oscli()`

**Prototype**

```
int _kernel_oscli(const char *s);
```

**On exit**

Returns 1, or `_kernel_ERROR` (-2) with the error for `_kernel_last_oserror()`.

**Use**

Obeys a `*` command through `os_cli()`. Chapter *Commands* describes the commands.

### `_kernel_alloc()`

**Prototype**

```
unsigned _kernel_alloc(unsigned words, void **block);
```

**On exit**

Returns *words*, the number asked for, with the block in `*block`, or 0 if there is no memory.

**Use**

Allocates *words* words of 4 bytes with `malloc()`.

### `_kernel_register_slotextend()`

**Prototype**

```
typedef int _kernel_ExtendProc(int n, void **p);
_kernel_ExtendProc *_kernel_register_slotextend(_kernel_ExtendProc *proc);
```

**On exit**

Returns the previous handler.

**Use**

Records the slot-extend handler (flex's budge). The handler is never called: a Linux process has no application slot to move.

### `_kernel_osbyte()`

**Prototype**

```
int _kernel_osbyte(int op, int x, int y);
```

**On exit**

Returns the low byte of R1 in bits 0 to 7, the low byte of R2 in bits 8 to 15, and C in bit 16; or `_kernel_ERROR` (-2).

**Use**

A veneer over OS_Byte.

**Related calls**

`_kernel_osword()`

### `_kernel_osword()`

**Prototype**

```
int _kernel_osword(int op, int *data);
```

**On exit**

Returns `_kernel_ERROR` (-2) if the SWI fails.

**Use**

A veneer over OS_Word.

### `_kernel_osfile()`

**Prototype**

```
typedef struct {
    int load, exec;
    int start, end;
} _kernel_osfile_block;
int _kernel_osfile(int op, const char *name, _kernel_osfile_block *inout);
```

**On entry**

*op* is OS_File's reason, *name* the object, and *inout* R2 to R5.

**On exit**

Returns R0 (the object type), with R2 to R5 in *inout*; or `_kernel_ERROR` (-2).

**Use**

A veneer over OS_File.

### `_kernel_osgbpb()`

**Prototype**

```
typedef struct {
    void *dataptr;
    int nbytes, fileptr;
    int buf_len;
    char *wild_fld;
} _kernel_osgbpb_block;
int _kernel_osgbpb(int op, unsigned handle, _kernel_osgbpb_block *inout);
```

**On exit**

Returns 0, or -1 if the C flag was set, with the block updated from R2 to R4; or `_kernel_ERROR` (-2).

**Use**

A veneer over OS_GBPB.

### `_kernel_osfind()`

**Prototype**

```
int _kernel_osfind(int op, char *name);
```

**On exit**

Returns the handle, or `_kernel_ERROR` (-2).

**Use**

A veneer over OS_Find.

### `_kernel_osargs()`

**Prototype**

```
int _kernel_osargs(int op, unsigned handle, int arg);
```

**On exit**

Returns R2, or `_kernel_ERROR` (-2).

**Use**

A veneer over OS_Args.

### `_kernel_osbget()`

**Prototype**

```
int _kernel_osbget(unsigned handle);
```

**On exit**

Returns the byte, -1 at the end of the file (C set), or `_kernel_ERROR` (-2).

**Use**

A veneer over OS_BGet.

### `_kernel_osbput()`

**Prototype**

```
int _kernel_osbput(int ch, unsigned handle);
```

**On exit**

Returns `_kernel_ERROR` (-2) if the SWI fails.

**Use**

A veneer over OS_BPut.

### Calls for language runtimes

These are declared in `libriscos/riscosc/swis.h`, for a runtime that calls SWIs on behalf of the programs it runs.

### `swix_number()`

**Prototype**

```
int swix_number(const char *name);
```

**On exit**

Returns the number of the SWI `Name`, or of `XName` with the X bit (0x20000) added, or -1.

**Use**

The registered libraries' tables are searched first, then the built-in table.

**Related calls**

`swix_signature()`, `swix_swi_name()`

### `swix_regs()`

**Prototype**

```
_kernel_oserror *swix_regs(int no, uintptr_t r[10], char out[11]);
```

**On entry**

*no* is the SWI's number and *r* its ten registers, whole.

**On exit**

Returns NULL, or the error. *r* holds the registers out, and *out* the output signature, one of `i`, `p` or `-` for each register.

**Use**

Integer inputs are sign-extended from 32 bits. Lua, Tcl, Forth and BBC BASIC's bridge use this call.

**Related calls**

`swix_regs32()`, `swix_signature()`

### `swix_signature()`

**Prototype**

```
int swix_signature(int no, char in[11], char out[11], const char **name);
```

**On exit**

Returns 0 if the SWI is known, with its signatures in *in* and *out* and its name in `*name`, or -1 if it is not known.

**Use**

A runtime uses this to find out which registers to read as pointers before it calls `swix_regs()`.

### `swix_set_low()`

**Prototype**

```
void swix_set_low(void *base, size_t size, int32_t (*addr)(const void *p));
```

**On entry**

*base* and *size* describe the runtime's own arena. *addr* returns a pointer as the program holds it in an `int`.

**Use**

This call is for a runtime with its own memory (BBC BASIC). Declaritive_Dispatch's block and strings are placed in the arena, at addresses the program can hold, instead of in the low memory ring.

### `swix_monotonic_cs()`

**Prototype**

```
unsigned int swix_monotonic_cs(void);
```

**On exit**

Returns the monotonic clock in centiseconds.

**Use**

This is the clock that Wimp_PollIdle's R2 is compared with. A runtime whose OS_ReadMonotonicTime uses another clock converts the program's time to this one before the call.

### `swix_set_ptr()`

**Prototype**

```
void swix_set_ptr(void *(*ptr)(uint32_t a));
```

**Use**

*ptr* converts an address that the program put in a block (an indirected icon's text) into a host pointer. BBC BASIC, whose addresses are offsets in its own arena, sets it.

### `swix_set_redraw()`

**Prototype**

```
typedef int swix_redraw_begin(int32_t window, int32_t x0, int32_t y0, int32_t x1, int32_t y1, uint32_t bg);
typedef int swix_redraw_end(const uint32_t **argb, int *w, int *h, size_t *stride);
void swix_set_redraw(swix_redraw_begin *begin, swix_redraw_end *end);
```

**Use**

Lets a runtime do a program's own drawing in a redraw. *begin* sends output to a picture of the visible area (given in screen OS units), cleared to *bg* (&BBGGRR00), and returns 0 if it can. *end* supplies the picture (0xAARRGGBB, top row first) and returns 0 if there is one. Volume 3 describes drawing in a redraw.

**Related calls**

`swix_set_colour_hook()`

### `swix_set_colour_hook()`

**Prototype**

```
typedef void swix_colour_fn(int which, uint32_t colour, int bg);
void swix_set_colour_hook(swix_colour_fn *fn);
```

**Use**

Sets the runtime's colours for Wimp_SetColour and Wimp_SetFontColours. *which* 0 sets the graphics colour, or the background if *bg* is non-zero. *which* 1 sets the font colours, with *colour* the foreground and *bg* the background, as &BBGGRR00.

### Calls for libraries and RISC_OSLib

These are declared in `libriscos/swix_internal.h`, which is internal to libriscos, and in `rlib/rlib_roslin.h`. A library linked into a program (the Toolbox, a sound or printing library) uses them to add its SWIs.

### `swix_entry`

**Definition**

```
typedef uintptr_t reg;
struct swix_entry {
    int number;
    const char *name, *in, *out;
    _kernel_oserror *(*fn)(reg *r);
};
```

**Fields**

| Field | Meaning |
|---|---|
| `number` | The SWI's number, without the X bit |
| `name` | Its name |
| `in`, `out` | Its signatures, ten characters each |
| `fn` | The handler. It reads its inputs from `r[0]` to `r[9]`, writes its outputs there, and returns NULL or an error |

**Use**

One SWI of a table that a library adds with `swix_register()`. A handler fails with `swix_fail(num, fmt, ...)`, which fills the thread's error block and returns it.

### `swix_register()`

**Prototype**

```
void swix_register(const struct swix_entry *e, size_t n);
```

**On entry**

*e* is a table of *n* entries, which must stay valid.

**Use**

Adds a library's table. A file of `lib.a` registers its table from the list of `libriscos/swix_tables.c` (give it a function `swix_NAME_register()` and name that in the list; `tools/swix-tables.py` checks it), never from a constructor, which a static link leaves out with the file. An object linked whole, such as the Draw module's, may register from a constructor. Registered tables are searched before the built-in table, in the order they were registered. At most 32 tables may be registered. No two tables may contain the same number. The first search prints, once, any SWI that two libraries both contain.

**Related calls**

`swix_registered_twice()`, `swix_builtin()`

### `swix_add_service()`

**Prototype**

```
void swix_add_service(void (*handler)(reg *r));
```

**Use**

OS_ServiceCall has one dispatcher. A linked library that has modules adds its handler here. Each handler receives the registers (R1 is the service) until one claims the call by setting R1 to 0. At most 8 handlers may be added.

### `swix_builtin()`

**Prototype**

```
_kernel_oserror *swix_builtin(int number, reg *r);
```

**Use**

Calls the built-in table's handler for *number*, ignoring the libraries. A library that registers a SWI in front of the table's uses it to pass on what it does not do itself. `swix_swi_now` holds the number of the SWI being called.

### `swix_library_call()`

**Prototype**

```
_kernel_oserror *swix_library_call(int number, reg *r, int *found);
```

**On exit**

Returns the handler's result. `*found` is 0 if no library has the SWI.

**Use**

Calls a SWI that a linked library has registered, on the registers as given.

### `swix_registered_twice()`

**Prototype**

```
int swix_registered_twice(char *buf, size_t n);
```

**On exit**

Returns the number of SWIs that two libraries have both registered (there must be none), with their names in *buf*.

### `swix_regs32()`

**Prototype**

```
const void *swix_regs32(int n, uint32_t r[10]);
```

**On entry**

*n* is the SWI's number and *r* ten 32-bit registers.

**On exit**

Returns NULL, or the error block. *r* holds the registers out, truncated to 32 bits, and a register marked `-` is left unchanged.

**Errors**

&1E6 `<name> gave an address above 4 GB` for a pointer output that does not fit.

**Use**

All ten registers are sign-extended on entry, pointers included, so that -1 arrives as RISC OS's "none". RISC_OSLib's gate, runarm32 and `_kernel_swi()` in a 32-bit-clean process use this call.

**Related calls**

`rlib_swi_psr()`

### `rlib_swi_psr()`

**Prototype**

```
static inline u32 rlib_swi_psr(u32 n, u32 r[10], u32 psr);
static inline u32 rlib_swi(u32 n, u32 r[10]);
```

**On entry**

*n* is the SWI's number, *r* its registers and *psr* the ARM processor status word, which holds N, Z, C and V in bits 31 to 28.

**On exit**

Returns the new status word. V is clear on success. On an error with the X bit, R0 is the error block's address (below 2 GB) and V is set. C is set or cleared when the SWI returned a carry. N and Z are unchanged.

**Use**

The SWI gate of RISC_OSLib's veneers, in `rlib/rlib_roslin.h`. On an error without the X bit it calls `swix_fatal()`. `rlib_swi(n, r)` is `rlib_swi_psr(n, r, 0)`. `rlib_regs()` sets R0 to R5 and clears R6 to R9, and `ADDR(p)` gives a pointer as a 32-bit word.

### `swix_fatal()`

**Prototype**

```
void swix_fatal(int n, const void *error);
```

**Use**

Prints `<name>: <text> (error &N)` to standard error, shows the error in a box titled `Error`, and calls `exit(1)`. It does not return. `_swi()` and `rlib_swi_psr()` call it for a SWI without the X bit that fails.

### `swix_swi_name()`

**Prototype**

```
const char *swix_swi_name(int number);
```

**On exit**

Returns the name of any SWI that `libriscos/swix_names.c` knows, without the X, or NULL.

**Use**

The table of 1388 names is made from RISC OS's `swis.h`, BOX's list of SWIs and the PRMs by `tools/swis-table.py --names`, and covers SWIs that libriscos does not answer. The log uses it to name a missing SWI.

## Application notes

### Calling a SWI that takes a pointer

In an ordinary 64-bit program, call every SWI that takes or returns a pointer with `_swix()`, so that the signature carries the pointer whole:

```
char buf[256];
int len;
_kernel_oserror *e = _swix(0x23 /* OS_ReadVarVal */, _INR(0, 4) | _OUT(2),
                           "Wimp$ScrapDir", buf, (int)sizeof buf - 1, 0, 3, &len);
```

`_kernel_swi()` with `int` registers works only in a 32-bit-clean process.

### Telling what a program misses

Run the program, then open `SWILogs` in the home. Each line names a SWI the program called and libriscos lacked (`kind=none`) or answered in part (`kind=part`), with the registers of the first call and the program's function that made it. A suite that runs RISC OS programs fails on a log line that is not on its list of known misses, so a SWI that a program starts to call is found when its suite runs.

### Errors in RISC OS's words

The SWI layer returns RISC OS's error numbers. A program that tests for a number (&D6 not found, &1E6 SWI not known) behaves as it does on RISC OS. The texts are RISC OS 5.30's where RISC OS has one. Where ROSLIN does not provide a reason, the text says `is not on ROSLIN`.
