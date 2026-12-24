# RISC_OSLib and RISC OS C programs

## Introduction and Overview

RISC_OSLib is RISC OS 5's C library for desktop applications. RISC OS's own Edit, Draw and Paint are written on it. ROSLIN builds RISC_OSLib as a static library, `rlib.a`, and links programs written for it as ordinary static Linux processes, with their sources unchanged or nearly so.

RISC OS code keeps addresses in 32-bit `int`s and lays out its blocks with 4-byte pointers. ROSLIN builds the code as LP64 C, in which `long` and pointers are 8 bytes. Two properties are preserved:

- every address the program can hold lies below 2 GB, so that it fits in an `int`, which the *32-bit-clean process* of `libriscos/lowmem.c` provides;
- every pointer field that RISC OS reads as a 32-bit word stays 4 bytes wide, so that each block keeps RISC OS's sizes and offsets, which the staging step provides.

`tools/rlib-stage.py` stages RISC_OSLib's headers and sources, and Edit's and Draw's, from BOX's `build/capps/pre` tree into `out/gen/rlib`, applying each LP64 edit as an asserted text replacement. Paint's sources are ROSLIN's own fork, in `apps/paint/src`, with these edits already made. The same headers and library build PipeDream, StrongED, the Toolbox programs and DrawFile.

This chapter describes what is provided to a program built this way: the libraries and headers, the SWI gate through which RISC_OSLib's calls reach libriscos, ROSLIN's flex heap, the BASIC text functions for Edit, the OLE server calls for Draw and Paint, and the rules a program must keep.

## Technical details

### Libraries and headers

| Interface | Where | Contents |
|---|---|---|
| `rlib.a` | `out/<t>/rlib.a` | RISC_OSLib's `rlib/*.c` except its own `flex.c` and `oldflex.c`; the veneers `swi.c`, `poll.c` and `bastxt.c`; ROSLIN's `rlib/flex.c`; compiled at `-O2` |
| `rlib_g.a` | `out/<t>/rlib_g.a` | The same at `-O0 -g`, for the SDK |
| The RISC_OSLib headers | `out/gen/rlib/inc` | `akbd`, `baricon`, `bbc`, `colourpick`, `dbox`, `drawmod`, `event`, `flex`, `menu`, `os`, `saveas`, `sprite`, `template`, `txt`, `wimp`, `wimpt`, `win`, `xferrecv`, `xfersend` and the rest, with `Global/` and `Interface/` |
| `swinames.h` | `out/gen/rlib/inc` | RISC OS's SWI names as `#define NAME 0xNNNN`, each inside `#ifndef NAME` |
| `rl_names.h` | `out/gen/rlib/inc` | `#define name rl_name` for each RISC_OSLib function whose name libriscos also uses |
| Draw module shims | `rlib/drawshim`, `rlib/drawshim64` | BOX's runtime as far as its Draw, ColourTrans, sprite and SpriteExtend modules need it, for a 32-bit-clean program and for an LP64 one |
| Compatibility headers | `rlib/sparkbox`, `rlib/toolbox`, `rlib/oslcr64`, `rlib/jpegshim.h` | `kernel.h`, `swis.h`, `tbmodule.h` and prefix headers for SparkFS, the Toolbox modules, oslcr and DrawFile, and the JPEG reader |
| The OLE server | `rlib/olesrv.h`, `rlib/olesrv.c` | Acorn OLE as the server, for Draw and Paint |

Targets `<t>` are `aarch64` and `x86_64`. These programs build and run only on Linux, because macOS maps nothing below 4 GB.

### Renamed functions

Inside code built with RISC_OSLib's flags, each function that libriscos's headers also declare is renamed with the prefix `rl_` by `rl_names.h`, which every unit includes. Therefore RISC_OSLib's `wimp_poll` is `rl_wimp_poll` in the library, and libriscos's `wimp_poll()` is unchanged. A program written for RISC_OSLib uses the names as RISC_OSLib spells them.

### The 4-byte pointer fields

The stager makes 23 pointer fields in RISC_OSLib's headers `__ptr32 __uptr`, so that the blocks passed to the Wimp, to FileSwitch, to the Draw module and to ColourPicker have RISC OS's layout. `-fms-extensions` enables the qualifiers. A field so declared holds the low 32 bits of an address, which is the whole address because the process keeps every address below 2 GB.

### The compiler flags

`RLIB_CFLAGS`, which a program built against RISC_OSLib must also use, has these parts:

| Flags | Why |
|---|---|
| `-std=gnu11 -O2 -w -Wno-int-conversion` | RISC OS's C as written |
| `-fms-extensions` | `__ptr32 __uptr` |
| `-fno-PIE` | The image must lie at the linker's low default address |
| `-funsigned-char` | RISC OS's compiler treats `char` as unsigned |
| `-ftrivial-auto-var-init=zero` | A veneer writes an output register as one 32-bit word; zeroed locals keep a pointer-sized local's upper half at zero |
| `-DFIELDNUM -DBIG_WINDOWS -DSETOPTIONS -DALLOW_OLD_PATTERNS -DSET_MISC_OPTIONS -DSIGOSERROR=SIGUSR1` | RISC_OSLib's build options |
| `-Dsignal=ro_signal -Dputs=ro_puts -Dprintf=ro_printf -Dputchar=ro_putchar` | These calls are handled by lowmem |
| `-include stddef.h -include swinames.h -include rl_names.h` | Every unit sees the SWI names and the renames |

The include paths are the staged headers, `rlib`, `libriscos/riscosc` (for `kernel.h` and `swis.h`) and the staged sources.

### The 32-bit-clean process

`lowmem.c`'s `main()` copies the arguments below 2 GB, maps a 16 MB stack at `0x10000000` and runs the program's `ro_main` on a thread on that stack. The heap is 1 GB at `0x20000000`. Every low mapping uses `MAP_FIXED_NOREPLACE`.

| Limit | Value |
|---|---|
| Heap | 1 GB at `0x20000000` |
| Stack | 16 MB at `0x10000000` |
| Program addresses | Below 2 GB |
| A pointer returned by a SWI | Below 4 GB |
| Alternate signal stack | 256 KB |

### Faults

A handler that the program sets for SIGSEGV, SIGBUS, SIGILL or SIGFPE is recorded, and lowmem's own fault handler runs first. On AArch64 an integer load from below 4 KB reads as 0, as page zero does on RISC OS 5. Otherwise lowmem prints the program counter, the address and the callers, and sets the last error to RISC OS 5.30's C library text. The program's handler then runs. If there is no handler, a box with Postmortem and Cancel appears and the signal ends the program.

| Condition | Error |
|---|---|
| Data abort | &80000002 |
| Undefined instruction | &80000000 |
| Floating-point division by zero, invalid operation, overflow | &80000202, &80000201, &80000203 |
| Any other floating-point exception | &80000200 |
| Integer divide by zero | &80000020 |
| `free()` of a block not from the heap | &80000020, in a box, then the program ends |

Signals from outside the program, such as SIGTERM, SIGHUP and SIGPIPE, keep Linux's default action and do not reach handlers written for RISC OS. SIGINT, which RISC_OSLib uses for Escape, and SIGABRT still reach the program's own handlers.

### The application directory

| File | Contents |
|---|---|
| `!RunImage` | The static program |
| `!Run,feb` | Sets `<App>$Dir`, `<App>$Path` and `RISC_OSLibrary$Path`, loads the sprites and runs `!RunImage %*0` |
| `!Sprites,ff9`, `Sprites,ff9` | RISC OS's sprites |
| `Messages`, `Templates,fec` | RISC OS's UK resources |
| `Library/Messages` | RISC_OSLib's own messages, read through `RISC_OSLibrary$Path` |

## The calls

### The SWI gate

`rlib/rlib_roslin.h` replaces the gate headers that BOX's veneers include. A *veneer* is one of RISC_OSLib's assembler routines written in C, which loads registers and calls a SWI register for register. The gate is the only path from the veneers to libriscos.

The veneers are those of `swi.c` (`os_swi`, `os_swix`, `os_swi0` to `os_swi6`, `os_swix0` to `os_swix6`, their `r` forms, `os_byte`, `os_word`, `os_read_var_val`, `bbc_vdu`, `bbc_vduw` and `bbc_get`) and of `poll.c` (`wimp_poll`, `wimp_pollidle`, `wimp_save_fp_state_on_poll` and `wimp_corrupt_fp_state_on_poll`).

| Name | Value |
|---|---|
| `PSR_V` | `1u << 28` |
| `PSR_C` | `1u << 29` |
| `PSR_Z` | `1u << 30` |
| `PSR_N` | `1u << 31` |
| `X_BIT` | `0x20000u` |
| `ADDR(p)` | `((u32)(uintptr_t)(p))`, the low 32 bits of a pointer |

### `rlib_swi_psr()`

**Prototype**

```
static inline u32 rlib_swi_psr(u32 n, u32 r[10], u32 psr);
```

**On entry**

`n` is the SWI number, with `X_BIT` for the error-returning form. `r` holds R0 to R9. `psr` holds the caller's flags.

**On exit**

Returns the PSR. `r` holds the SWI's outputs.

**Use**

The gate calls `swix_regs32(n, r)`, which sign-extends each register, runs the SWI through libriscos's typed table, and stores back only the registers the SWI's signature marks as outputs. A pointer output at or above 4 GB is an error. The gate then:

1. clears V;
2. sets or clears C if the SWI returned a carry (`swix_carry_now` 0 or more), and otherwise leaves C as it was;
3. if the SWI failed without the X bit, calls `swix_fatal()`, which prints the error on standard error, shows it in an error box titled "Error" and ends the program with status 1;
4. if the SWI failed with the X bit, stores the error block's address in R0 and sets V.

N and Z keep the caller's values. An unknown SWI is error &1E6, "SWI &X not known".

**Related calls**

`rlib_swi()`, `rlib_regs()`

### `rlib_swi()`

**Prototype**

```
static inline u32 rlib_swi(u32 n, u32 r[10]);
```

**Use**

`rlib_swi_psr(n, r, 0)`.

### `rlib_regs()`

**Prototype**

```
static inline void rlib_regs(u32 r[10], u32 a0, u32 a1, u32 a2, u32 a3, u32 a4, u32 a5);
```

**Use**

Sets R0 to R5 and zeroes R6 to R9.

The veneers treat a failure as RISC OS's did:

- an `r` form stores no outputs after an error;
- `os_swi()` and `os_swix()` store all ten registers back even after an error;
- `wimp_poll()` stores R0, the reason code or the error's address, in the event block's reason word;
- `wimp_pollidle()` always returns 0;
- `os_byte()` stores R1 and R2 back through its `x` and `y` pointers whether or not the SWI failed;
- `os_read_var_val()` ends the buffer with a NUL at R1 + R2 after a success, and at R1 after an error;
- `bbc_get()` returns the error block's address after an error, or else the character, with &100 added when C is set (an Escape).

### flex

flex is RISC_OSLib's heap of movable blocks. The program keeps a pointer variable for each block, its *anchor*, and flex keeps the anchor pointing at the block. `flex_ptr` is the type of the anchor's address. ROSLIN's `rlib/flex.c` puts a 16-byte header before each block (its anchor, its size and a pad word) and one spare byte after it, and allocates from lowmem's heap below 2 GB.

RISC OS's flex moves any block above one that is allocated, freed or resized. ROSLIN's flex moves a block only when that block is resized. A program written for RISC OS's flex works unchanged, as long as it does not write flex's headers itself or keep a heap inside a flex block.

### `flex_alloc()`

**Prototype**

```
int flex_alloc(flex_ptr anchor, int n);
```

**On exit**

Returns 1 and sets `*anchor` to the block. When the allocation fails it returns 0 and sets `*anchor` to NULL. A negative `n` returns 0 and leaves `*anchor` unchanged.

**Related calls**

`flex_free()`, `flex_extend()`

### `flex_free()`

**Prototype**

```
void flex_free(flex_ptr anchor);
```

**Use**

Frees the block and sets `*anchor` to NULL. It does nothing for an empty anchor.

### `flex_size()`

**Prototype**

```
int flex_size(flex_ptr anchor);
```

**On exit**

The block's size in bytes, or 0 for an empty anchor.

### `flex_extend()`

**Prototype**

```
int flex_extend(flex_ptr anchor, int newsize);
```

**On exit**

Returns 1, or 0 if the block cannot be resized or `newsize` is negative.

**Use**

Resizes the block with `realloc()`. The block may move, and `*anchor` is set to its new address. No other block moves. On an empty anchor it behaves as `flex_alloc()`.

### `flex_midextend()`

**Prototype**

```
int flex_midextend(flex_ptr anchor, int at, int by);
```

**On exit**

Returns 1, or 0.

**Use**

Inserts `by` bytes at offset `at`, or with `by` negative removes `-by` bytes before `at`. It refuses a position outside the block, a shrink past the block's start and a growth past `INT_MAX` bytes.

### `flex_reanchor()`

**Prototype**

```
int flex_reanchor(flex_ptr to, flex_ptr from);
```

**On exit**

Returns 0.

**Use**

Gives the block at `*from` the anchor `to`, by copying `*from` to `*to` and recording `to`. It leaves `*from` unchanged.

The remaining flex calls are kept for programs that call them:

| Call | Result |
|---|---|
| `void flex_init(void)` | Does nothing |
| `int flex_budge(int n, void **a)` | 0 |
| `int flex_dont_budge(int n, void **a)` | 0 |
| `int flex_set_budge(int newstate)` | The previous state |
| `int flex_storefree(void)` | `0x1000000` (16 MB) |
| `void flex_display(void)` | Does nothing |

### BASIC text

Edit has a BASIC mode for files of type &FFB. RISC_OSLib's `txtfile.c` calls two functions for it, with the calling protocol of RISC_OSLib's assembler file `s/bastxt`. ROSLIN's `bastxt.c` runs BBC BASIC's own tokeniser and detokeniser routines (MATCH and TOKENADDR, from the hand translation of BBC BASIC), whose keyword tables are at the BASIC ROM's own addresses. At the first call it maps a copy of the ROM image at `0xFC100000` with `MAP_FIXED_NOREPLACE`, and makes it read-only.

### `bastxt_detokenise()`

**Prototype**

```
void bastxt_detokenise(int output_buffer, int input_address, int *flag, int *detokeniser);
```

**On entry**

`input_address` is a tokenised line. `*flag` is non-zero when line numbers are to be omitted.

**On exit**

The line's text is at `output_buffer`, ended by a line feed and a NUL. `*flag` is the next line's address, 0 at the end of the program (a first byte of 255), or -1 when line numbers are being omitted and the line contains an encoded line number (&8D), in which case the program is refused. `*detokeniser` is the end of the output.

**Errors**

Error &1E7 "BASIC mode is not available", raised without the X bit, when the ROM image cannot be mapped. The call does not return.

**Use**

Converts one tokenised line into text, as RISC OS 5.30's Edit does. Unless line numbers are omitted, the number is printed in five places. A quote mark toggles string mode, and the token &F4 (REM) stops the expansion of later tokens on the line.

**Related calls**

`bastxt_tokenise()`

### `bastxt_tokenise()`

**Prototype**

```
void bastxt_tokenise(char **output_buffer, char **input_buffer, int *line_number,
                     int *tokeniser, int increment);
```

**On entry**

`*input_buffer` is a line of text. `*line_number` holds the previous line number in bits 0 to 29. `increment` is added to make a number for a line that has none.

**On exit**

The tokenised line is written at `*output_buffer`, and both buffers are advanced. Bit 31 of `*line_number` is set if the line supplied its own number, or bit 30 if one was generated. `*tokeniser` is MATCH's state result.

**Errors**

As `bastxt_detokenise()`.

**Use**

Converts one line of text into a tokenised line, as RISC OS 5.30's Edit does. Trailing spaces are removed. An &8B token (the ELSE of an IF line) at the start of the line is rewritten as &CC (the ELSE statement).

Edit reads `Edit$Detokenise` and `Edit$Tokenise`, and BASIC mode is off if either is -1.

### The OLE server

RISC OS's Draw and Paint had no OLE of their own, so on RISC OS a client reached them through a separate module. On ROSLIN the program answers for itself, through `rlib/olesrv.h`. It opens the client's file in its own window, tells the client each time that file is saved, and ends the session when the window closes. A document is the program's own pointer (Draw's `diagrec`, Paint's `main_window`).

| Name | Value |
|---|---|
| `OLESRV_FILE_CHANGED` | `0x80E1E` |
| `OLESRV_OPEN_SESSION` | `0x80E21` |
| `OLESRV_OPEN_ACK` | `0x80E22` |
| `OLESRV_CLOSE_SESSION` | `0x80E23` |

### `olesrv_open()`

**Prototype**

```
int olesrv_open(wimp_msgstr *m, const char *me, int type, char *file, int n, void **doc);
```

**On entry**

`m` is a Message_OLEOpenSession, for a program called `me` that edits files of type `type`. `file` and `n` give a buffer.

**On exit**

Returns 0 if the message is not for this program. Returns 1 if the session is new and acknowledged. Its file's name is then in `file`, and the program opens it and calls `olesrv_bind()`. Returns 2 if the session is already open. `*doc` is then its document, whose window should be brought to the front.

**Related calls**

`olesrv_bind()`, `olesrv_message()`

### `olesrv_bind()`

**Prototype**

```
void olesrv_bind(wimp_msgstr *m, void *doc, char *title, int n);
```

**Use**

Gives the new session its document once its file is open. The title by which the client is named, such as "Drawing from Publish", is written into `title`.

### `olesrv_saved()`

**Prototype**

```
void olesrv_saved(void *doc, const char *file);
```

**Use**

Call after every save. If `file` is the session's file, the client is sent Message_OLEFileChanged.

### `olesrv_closed()`

**Prototype**

```
void olesrv_closed(void *doc);
```

**Use**

Call this when the document's window has closed. It tells the client and ends the session.

### `olesrv_message()`

**Prototype**

```
void *olesrv_message(wimp_msgstr *m);
const char *olesrv_file(void *doc);
```

**On exit**

`olesrv_message()` returns the document whose session a client's Message_OLECloseSession ended, or 0, and forgets the session. `olesrv_file()` returns the document's session file, or 0 if it has none.

## Application notes

### Starting a RISC_OSLib program

1. The Filer obeys `!Run`, which sets `<App>$Dir`, `<App>$Path` and `RISC_OSLibrary$Path` (`<App>$Dir.Library.`), loads the sprites with `IconSprites`, and runs `!RunImage %*0`. Draw's and Paint's `!Run` also set `Wimp$ScrapDir` to `/tmp` if it is empty, and Draw's sets `Draw$PrintFile` to `printer:` if it is empty.
2. lowmem's `main()` sets up the low stack and heap and calls `ro_main`.
3. `ro_main` calls `wimpt_init()`, which reads RISC_OSLib's messages and calls Wimp_Initialise.
4. The program calls Wimp_Poll and handles each event until Message_Quit.

### Traps

- A local variable of pointer size whose address is passed for an output register has only its low 32 bits written. `-ftrivial-auto-var-init=zero` keeps the upper half zero for locals, but a field or global used in this way needs a patch.
- Each kind of 64-bit layout fault is found and patched by hand. `tools/rlib-layouts.py` compares record layouts at 64 bits with the 32-bit layout, and `tools/swi-outs.py` audits veneer output arguments.
- Code that writes its own flex header, or keeps a heap inside a flex block, needs a patch. Paint's sort and PipeDream's `alloc.c` are patched for this.
- BASIC mode needs the range at `0xFC100000` to be free.
- OS_CallASWIR12 is not answered. The veneers call each SWI directly.
- The floating-point state calls `wimp_save_fp_state_on_poll()` and `wimp_corrupt_fp_state_on_poll()` are kept, but have no effect, because each task is its own process.

See also: K09 and K05 of ROSLINSPEC; the chapter *RISC OS applications*.
