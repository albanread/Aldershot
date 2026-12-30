# K09 RISC_OSLib and RISC OS's own C programs

This component lets RISC OS's own C programs run on ROSLIN as ordinary static Linux processes, with their sources unchanged or nearly so. It takes [RISC_OSLib](../glossary.md#r), RISC OS 5's C application library, together with the sources of Edit and Draw, and stages them with a fixed set of asserted edits. Paint is a fork, whose sources are ROSLIN's own copy (`apps/paint/src`, `docs/PAINT.md`). It builds the library as `rlib.a`, links each application in a [32-bit-clean process](../glossary.md#t), and supplies the small compatibility headers with which other RISC OS C code, such as PipeDream, StrongED and the Toolbox programs, is built in the same way.

## 1. Purpose

This document specifies how ROSLIN builds and runs C programs that were written for RISC OS. It describes the staging of RISC_OSLib, the library `rlib.a`, the gate through which RISC_OSLib's [SWI](../glossary.md#s) calls reach [libriscos](../glossary.md#l), ROSLIN's own flex heap, the C form of Edit's BASIC tokeniser, and the packaging of `!Edit`, `!Draw` and `!Paint`. It is written for a reader who knows Linux and C and who has not used RISC OS.

## 2. Scope and context

RISC_OSLib is RISC OS 5's C library for desktop applications. Its part called `rlib` holds about 33,000 lines of C in modules such as `wimpt` (task start-up), `win` and `event` (window event dispatch), `menu`, `dbox` (dialogue boxes), `txt` (text windows), `xferrecv` and `xfersend` (data transfer between tasks), `flex` (a heap of movable blocks) and `drawmod` (the Draw module interface). RISC OS's Edit, Draw and Paint are written on it. Each of them is a [task](../glossary.md#t) of the [Wimp](../glossary.md#w), RISC OS's window manager, which ROSLIN's window server wimpd provides.

RISC OS code keeps addresses in 32-bit `int`s and lays out its memory blocks with 4-byte pointers. ROSLIN builds the code as [LP64](../glossary.md#l) C, in which `long` and pointers are 8 bytes, so it has to keep two properties:

- Every address the program can hold lies below 2 GB, so that an `int` holds it whole. The [32-bit-clean process](K05-swi-layer.md) of `libriscos/lowmem.c` provides this (HLD-R15).
- Every pointer field that RISC OS reads as a 32-bit word stays 4 bytes wide, so that each block keeps RISC OS's sizes and offsets. The staging step provides this.

In scope are `rlib/`, `tools/rlib-stage.py`, `tools/rlib-layouts.py`, `tools/swi-outs.py` and the Makefile rules for `rlib.a`, `rlib_g.a`, `!Edit`, `!Draw` and `!Paint`. The rules for PipeDream, StrongED, StrongHelp, SparkFS, the Toolbox programs and DrawFile are in scope only as far as they use this component's headers and library. The applications themselves, as a user sees them, are specified in [RISC OS's applications](../minor/M10-riscos-apps.md). The register layer and the 32-bit-clean process are specified in [the SWI layer](K05-swi-layer.md).

```mermaid
flowchart TD
    Box["BOX capps pre tree"]
    Stage["tools/rlib-stage.py"]
    Gen["out/gen/rlib"]
    Rlib["rlib.a and rlib_g.a"]
    Apps["!Edit, !Draw, !Paint"]
    Others["PipeDream, StrongED, Toolbox, DrawFile"]
    Low["libriscos/lowmem.c"]
    Reg["Register layer (swix_regs32)"]
    T3["basic-tier3 lexical units"]
    Wimpd["wimpd"]
    Box --> Stage
    T3 --> Stage
    Stage --> Gen
    Gen --> Rlib
    Gen --> Others
    Rlib --> Apps
    Rlib --> Others
    Low --> Apps
    Apps --> Reg
    Reg --> Wimpd
```

## 3. Responsibilities

The component has these responsibilities:

- It stages RISC_OSLib's headers and C, and the sources of Edit and Draw, from [BOX](../glossary.md#b)'s `build/capps/pre` tree into `out/gen/rlib`, and it applies each LP64 edit as an asserted, idempotent text replacement.
- It makes !Draw and !Paint OLE servers. `rlib/olesrv.c`, in `rlib.a`, takes a client's offer, acknowledges it, and tells the client of a save or a close. The patches that `tools/rlib-stage.py` makes to !Draw, and !Paint's own sources in `apps/paint/src`, call it. `rlib/spec/ole.md` has the requirements.
- It makes 23 pointer fields in RISC_OSLib's headers `__ptr32 __uptr`, so that the blocks passed to the Wimp, to FileSwitch (RISC OS's file system interface), to the Draw module (its path renderer) and to ColourPicker (its colour selection dialogue) have RISC OS's layout.
- It generates `inc/swinames.h`, which holds RISC OS's SWI names and numbers, and `inc/rl_names.h`, which renames RISC_OSLib's functions that share names with libriscos's.
- It provides the SWI gate `rlib_swi_psr()`, through which the staged veneers reach libriscos's register layer.
- It provides a flex heap that works in a Linux process.
- It provides `bastxt_tokenise()` and `bastxt_detokenise()` for Edit's BASIC mode, as C over BBC BASIC's own tokeniser.
- It builds `rlib.a` and the debug library `rlib_g.a` for `aarch64` and `x86_64`.
- It builds and packages `!Edit`, `!Draw` and `!Paint`, and gives `rlib.a` and the staged headers to PipeDream.
- It provides shim headers with which BOX's C modules and staged third-party RISC OS C compile inside a ROSLIN program.
- It provides two audit tools that find 64-bit layout faults in the staged code.

## 4. Requirements

The last column names the [high-level requirements](../01-high-level-design.md#3-design-requirements) that each requirement serves.

| Id | Requirement | Traces to |
|---|---|---|
| K09-R01 | Each program built on RISC_OSLib shall run in a 32-bit-clean process, in which its image, heap, stack and arguments lie below 2 GB. | HLD-R15 |
| K09-R02 | Each staged pointer field that RISC OS reads as a 32-bit word shall occupy 4 bytes. | HLD-R14, HLD-R15 |
| K09-R03 | Staging shall stop with an error when any listed field, header patch, source patch or veneer edit is not found in the form it expects. | |
| K09-R04 | Staging shall write a file only when its bytes differ from the file already there. | |
| K09-R05 | Inside code built with RISC_OSLib's flags, each function that libriscos's headers declare under one of the ten listed prefixes shall be renamed with the prefix `rl_`. | HLD-R14 |
| K09-R06 | `swinames.h` shall define a SWI name only when no earlier header has defined it. | |
| K09-R07 | When a SWI with the X bit fails, the gate shall set V in the returned PSR and put the error block's address in R0. | HLD-R14 |
| K09-R08 | When a SWI without the X bit fails, the gate shall report the error in a Wimp error box and end the program. | HLD-R04 |
| K09-R09 | The gate shall change the C flag only when the SWI has given a carry. | HLD-R14 |
| K09-R10 | A flex block shall move only when it is itself resized, and its anchor shall then point to its new place. | |
| K09-R11 | When `flex_alloc()` cannot allocate the block, it shall return 0 and set the anchor to NULL. | |
| K09-R12 | `flex_midextend()` shall refuse a position outside the block, a shrink past the block's start and a growth past `INT_MAX` bytes. | |
| K09-R13 | `bastxt_detokenise()` shall produce, for a tokenised BASIC program, the same text that RISC OS 5.30's Edit produces. | |
| K09-R14 | `bastxt_tokenise()` shall produce, for a BASIC text, the same bytes that RISC OS 5.30's Edit produces. | |
| K09-R15 | When the BASIC ROM image cannot be mapped at &FC100000, each bastxt call shall raise error &1E7 "BASIC mode is not available" and not return. | |
| K09-R16 | The BASIC ROM copy shall be read-only once it is filled. | |
| K09-R17 | `rlib.a` and each application shall build for `aarch64` and `x86_64` Linux as static, non-PIE musl objects and programs. | HLD-R27 |
| K09-R18 | A change to `RLIB_CFLAGS` shall cause `rlib.a`, and every program linked with it, to be built again. | |
| K09-R19 | Each of `!Edit`, `!Draw` and `!Paint` shall contain `!RunImage`, `!Run`, `!Sprites`, `Messages`, `Templates` and `Library/Messages`. | HLD-R26 |
| K09-R20 | `!Edit`'s `!Run` shall set `Edit$Detokenise` and `Edit$Tokenise` to values other than -1, so that BASIC mode is on. | |
| K09-R21 | The debugging data in `rlib_g.a` shall name each source file by its path in the SDK under `/roslin/sdk`. | |
| K09-R22 | Each test suite that covers these programs shall be named in `tests/suites.tab`. | HLD-R28 |

## 5. Interfaces provided

### 5.1 Libraries and headers

| Interface | Kind | Where | Description |
|---|---|---|---|
| `rlib.a` | Static library | `out/<t>/rlib.a` | RISC_OSLib's `rlib/*.c` except its own `flex.c` and `oldflex.c`, the veneers `swi.c`, `poll.c` and `bastxt.c`, and ROSLIN's `rlib/flex.c`, compiled at `-O2` |
| `rlib_g.a` | Static library | `out/<t>/rlib_g.a` | The same sources at `-O0 -g` with `-fno-sanitize=all`, for the SDK |
| RISC_OSLib API | C headers | `out/gen/rlib/inc` | The staged headers: `akbd`, `baricon`, `bbc`, `colourpick`, `dbox`, `drawmod`, `event`, `flex`, `menu`, `os`, `saveas`, `sprite`, `template`, `txt`, `wimp`, `wimpt`, `win`, `xferrecv`, `xfersend` and the rest, with `Global/` and `Interface/` copied from RISC OS's C headers |
| `swinames.h` | Generated header | `out/gen/rlib/inc/swinames.h` | RISC OS's SWI names as `#define NAME 0xNNNN`, each inside `#ifndef NAME` |
| `rl_names.h` | Generated header | `out/gen/rlib/inc/rl_names.h` | `#define name rl_name` for each clashing function name |
| `!Edit`, `!Draw`, `!Paint` | Applications | `out/<t>/!Edit` and so on | The application directories described in [section 7.6](#76-the-application-directory) |
| Draw-module shim, 32-bit clean | C headers | `rlib/drawshim` | BOX's runtime as far as its Draw, ColourTrans, sprite and SpriteExtend modules need it |
| Draw-module shim, LP64 | C headers | `rlib/drawshim64` | The same for an LP64 program that may hold addresses anywhere, with 32-bit handles |
| Compatibility headers | C headers | `rlib/sparkbox`, `rlib/toolbox`, `rlib/oslcr64`, `rlib/jpegshim.h` | Prefix headers, `kernel.h`, `swis.h` and `tbmodule.h` for SparkFS, the Toolbox modules, oslcr and DrawFile, and the JPEG reader |
| `foo()` for `!TboxCalc` | C source | `rlib/toolbox/tboxcalc_foo.c` | The C form of `!TboxCalc`'s one assembler routine. It loads from `0xF0000000` and then calls address 0, so that the program's divide button tests the C library's fault handling |
| Audit tools | Python scripts | `tools/rlib-layouts.py`, `tools/swi-outs.py` | The layout and output-register audits |

### 5.2 The SWI gate

`rlib/rlib_roslin.h` replaces the gate headers that BOX's veneers include on BOX. A veneer is one of rlib's assembler routines, written in C, which loads registers and calls a SWI register for register as the ARM code did (see [veneer](../glossary.md#v)). The gate is the only path from the veneers to libriscos.

| Function or macro | Behaviour |
|---|---|
| `u32 rlib_swi_psr(u32 n, u32 r[10], u32 psr)` | Calls `swix_regs32(n, r)` and returns the PSR as described in [section 8.3](#83-a-swi-from-risc_oslib) |
| `u32 rlib_swi(u32 n, u32 r[10])` | `rlib_swi_psr(n, r, 0)` |
| `void rlib_regs(u32 r[10], a0, a1, a2, a3, a4, a5)` | Sets R0 to R5 and zeroes R6 to R9 |
| `ADDR(p)` | The low 32 bits of a pointer, as a `u32` |
| `PSR_V`, `PSR_C`, `PSR_Z`, `PSR_N` | Bits 28, 29, 30 and 31 of the PSR, the ARM processor status register, whose flags V (overflow, used by RISC OS to signal an error), C (carry), Z (zero) and N (negative) a SWI returns |
| `X_BIT` | `0x20000`, the [X bit](../glossary.md#x) |

### 5.3 The veneers

The stager copies two of BOX's veneer files into `out/gen/rlib/src/veneers`:

- `swi.c` provides 34 names: `os_swi`, `os_swix`, `os_swi0` to `os_swi6`, `os_swix0` to `os_swix6`, their `r` forms, `os_byte`, `os_word`, `os_read_var_val`, `bbc_vdu`, `bbc_vduw` and `bbc_get`.
- `poll.c` provides `wimp_poll`, `wimp_pollidle`, `wimp_save_fp_state_on_poll` and `wimp_corrupt_fp_state_on_poll`.

Of these names, only `wimp_poll` is also declared in libriscos's headers. Inside RISC_OSLib-built code it therefore becomes `rl_wimp_poll`, through `rl_names.h`, and the other names keep their own spelling.

### 5.4 The flex API

flex is RISC_OSLib's heap of movable blocks. The program keeps a pointer variable for each block, called its anchor, and flex keeps the anchor pointing at the block. `flex_ptr` is the type of the anchor's address. `rlib/flex.c` provides these functions:

| Function | Result |
|---|---|
| `void flex_init(void)` | Does nothing |
| `int flex_alloc(flex_ptr anchor, int n)` | 1 on success. When `malloc()` fails it gives 0 and sets `*anchor` to NULL. A negative `n` gives 0 and leaves `*anchor` as it is |
| `void flex_free(flex_ptr anchor)` | Frees the block and sets `*anchor` to NULL; does nothing for an empty anchor |
| `int flex_size(flex_ptr anchor)` | The block's size in bytes, or 0 for an empty anchor |
| `int flex_extend(flex_ptr anchor, int newsize)` | 1 or 0. A negative `newsize` gives 0. On an empty anchor it is `flex_alloc()` |
| `int flex_midextend(flex_ptr anchor, int at, int by)` | 1 or 0. Inserts `by` bytes at `at`, or removes `-by` bytes before `at` |
| `int flex_reanchor(flex_ptr to, flex_ptr from)` | 0. Gives the block at `*from` the anchor `to` |
| `int flex_budge(int n, void **a)` | 0 |
| `int flex_dont_budge(int n, void **a)` | 0 |
| `int flex_set_budge(int newstate)` | The previous state |
| `int flex_storefree(void)` | `0x1000000` (16 MB) |
| `void flex_display(void)` | Does nothing |

### 5.5 The BASIC text functions

Edit has a BASIC mode for files of type &FFB, which hold tokenised BBC BASIC programs. RISC_OSLib's `txtfile.c` calls two functions for it, with the calling protocol of RISC_OSLib's assembler file `s/bastxt`:

| Function | Purpose |
|---|---|
| `void bastxt_detokenise(int output_buffer, int input_address, int *flag, int *detokeniser)` | Turns one tokenised line into text |
| `void bastxt_tokenise(char **output_buffer, char **input_buffer, int *line_number, int *tokeniser, int increment)` | Turns one line of text into a tokenised line |

## 6. Interfaces required

| From | What this component uses |
|---|---|
| [The SWI layer](K05-swi-layer.md) | `libriscos/lowmem.c`, the 32-bit-clean process; `swix_regs32()`, `swix_fatal()`, `swix_carry_now` and `swix_clean32` in `libriscos/swix.c`; the typed SWI table |
| [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md) | The Wimp SWIs that RISC_OSLib calls, such as Wimp_Poll, Wimp_CreateWindow, Wimp_RedrawWindow, Wimp_CreateMenu, Wimp_DragBox, Wimp_AutoScroll and Wimp_ReportError, and the VDU stream |
| [Graphics SWIs](K07-swi-graphics.md) | The Draw module objects in `out/<t>/drawmod`, the ColourTrans, sprite, SpriteExtend and Font Manager objects in `out/<t>/rosc`, the JPEG objects and DrawFile |
| [System SWIs](K08-swi-system.md) | FileSwitch (OS_File, OS_Find, OS_GBPB, OS_Args), MessageTrans, Territory, OS_ReadVarVal, OS_Byte, OS_HeapSort, PDriver and the Toolbox library |
| [The OS layer](K04-libriscos-os.md) | Path variables and GSTrans, RISC OS names for Linux paths, `ro_canonical_name()`, and the Obey commands that `!Run` uses |
| [The Wimp client](K03-libriscos-wimp.md) | libriscos's own `wimp_*` and `os_*` functions, whose names `rl_names.h` avoids |
| [BBC BASIC](K15-bbc-basic.md) | basic-tier3's lexical units (`lexical_scan`, `lexical_list`, `lexical_match`) and the BASIC ROM image in `rom_basicvfp_t3.c` |
| [Build and test](K20-build-test.md) | zig 0.15 `cc`, `c++` and `ar` for the two musl targets, `lib.a`, the Linux libraries, the test rig and `tools/build-sdk.sh` |
| [wimpd](K01-wimpd.md) | Answers to variable requests from a connection that is not yet a task, because RISC_OSLib reads its messages before Wimp_Initialise |
| BOX | `build/capps/pre` (RISC OS sources patched to parse under clang), `rosgd/rlib/swi.c` and `poll.c`, the Draw module sources and `ports/paint/brushtrans.c` |
| RISC OS sources | The resources of Edit, Draw and Paint, and RISC_OSLib's own `Messages` |
| Linux | `mmap()` with `MAP_FIXED_NOREPLACE`, `mprotect()`, `mincore()`, `sigaction()`, `sigaltstack()`, and pthreads |

## 7. Data structures

### 7.1 The stager's tables

`tools/rlib-stage.py` holds three tables.

| Table | Entries | Form |
|---|---|---|
| `FIELDS` | 23 | (header, exact text). Each `*` in the code part of each line, before any `/*`, becomes `* __ptr32 __uptr ` |
| `SOURCE_PATCHES` | 30 | (file under `src`, old text, new text) |
| `HEADER_PATCHES` | 3 | (header, old text, new text) |

`__ptr32 __uptr` is a clang extension, enabled by `-fms-extensions`. It declares a 4-byte pointer that is stored truncated and loaded zero-extended. In a 32-bit-clean process no address is lost by this.

The `FIELDS` entries cover these headers:

| Header | Fields made 4 bytes |
|---|---|
| `wimp.h` | The icon's name and sprite area; the indirected buffer and validation string; the sprite area; the two `addr` fields of RAMTransmit and RAMFetch; `shape_data`; the `wimp_menuptr` type; the internal handle `h`; the template block's `buf`, `work_free`, `work_end`, `font` and `name` |
| `os.h` | `data_addr`, `wild_fld` and `name` in the OS_GBPB and OS_File blocks |
| `drawmod.h` | `dash_pattern`, `ptr`, `box` and `buffer` |
| `colourpick.h` | `title` and the `colourpicker_d` type |

### 7.2 Patched records

| Record | Where | Layout |
|---|---|---|
| `txt_marker` | staged `inc/txt.h` | `{void *a; int b;}`, which matches Edit's internal `txt1_imarker`, checked by `_Static_assert` |
| `wimp_autoscrollblk` | staged `inc/wimp.h` | 32 bytes; the handler is a `__ptr32` function pointer at +24 and R12 is at +28 |
| `REHandle` | staged `EditIntern/txtregexp.h` | `{int a[3]; void *p[4]; unsigned b[5];}`, the size of `struct re_handle` (72 bytes at 64 bits), checked by `_Static_assert` |
| `draw_jpegstr` | staged `src/Apps/Draw/Draw.h` | The JPEG bytes as `int image[]` at offset 68 |
| `draw_grid` | staged `src/Apps/Draw/Draw.h` | Packed and aligned to 4 bytes (20 bytes) |
| `draw_gridstr` | staged `src/Apps/Draw/Draw.h` | 44 bytes |

### 7.3 The gate's registers

The gate passes ten 32-bit registers, `u32 r[10]`. The PSR returned uses the ARM flag bits listed in [section 5.2](#52-the-swi-gate).

### 7.4 The flex block header

`rlib/flex.c` puts a header just before each block's data:

| Field | Type | Meaning |
|---|---|---|
| `anchor` | `flex_ptr` | The address of the program's pointer to the block |
| `size` | `int` | The block's size in bytes |
| `pad` | `int` | Unused |

The header is 16 bytes at LP64, which keeps the data 16-byte aligned. Each block also has one spare byte after its data. An anchor is either NULL, for an empty or freed block, or the address just past its header.

### 7.5 The bastxt CPU state

`rlib/basic/rosgd/cpu.h` defines a minimal `struct ros_cpu` with `uint32_t r[16]` and the flags `n`, `z`, `c`, `v` and `q`, and the load, store and flag helpers that basic-tier3's lexical units use. Addresses are identity: a 32-bit value is the address itself. `bastxt.c` keeps a static `match_stack` of 64 `uint32_t` words for MATCH, and a static mapping state with three values: 0 (not tried), 1 (mapped) and -1 (failed).

### 7.6 The application directory

Each application directory under `out/<t>` holds these files:

| File | Source |
|---|---|
| `!RunImage` | The static program |
| `!Boot,feb` | `apps/<app>/!Boot,feb`: the types the application opens, and for Draw and Paint `OLEServer$Type_AFF` and `OLEServer$Type_FF9` |
| `!Run,feb` | `apps/<app>/!Run,feb` |
| `!Sprites,ff9` | RISC OS's resources |
| `Sprites,ff9` | RISC OS's resources (Draw and Paint only) |
| `Messages` | RISC OS's UK resources |
| `Templates,fec` | RISC OS's UK resources |
| `Library/Messages` | RISC_OSLib's own UK `Messages`, read through `RISC_OSLibrary$Path` |

The `,xxx` suffix carries the RISC OS [file type](../glossary.md#f), a 12-bit number written in hexadecimal (HLD-R26).

### 7.7 Shim records

| Record | Where | Contents |
|---|---|---|
| `struct ros_cpu`, `os_error`, `ros_module` | `rlib/drawshim/rosgd/shim.h` | A module's registers and flags; an error block `{errnum; errmess[252]}`; a module descriptor with its title, entry points, SWI chunk and SWI names |
| `struct vdu_state` | `rlib/drawshim/vduws.h` | The screen, 13 mode variables, the graphics window, and the sprite area and sprite chosen for output |
| `struct tbmodule` | `rlib/toolbox/tbmodule.h` | A Toolbox module linked into a program: `title`, `swi_base`, `init`, `final`, `swi`, `service` and `swi_names` |
| `_kernel_swi_regs` | `rlib/sparkbox/kernel.h`, `rlib/oslcr64/kernel.h` | `int r[10]` for SparkFS, and `intptr_t r[10]` for oslcr and DrawFile in an LP64 program |

In `rlib/drawshim64` a 32-bit address is a handle. Its top 4 bits choose one of `ROS_REGIONS` (16) regions, and its low 28 bits are an offset, so each region holds up to 256 MB.

## 8. Behaviour

### 8.1 Staging RISC_OSLib

make runs the stager as `python3 tools/rlib-stage.py $(RLIB_PRE) out/gen/rlib libriscos` when `tools/rlib-stage.py`, a libriscos header, `rlib/basic/bastxt.c` or `rlib/basic/rosgd/cpu.h` changes. It then touches the stamp `out/gen/rlib/.staged`. The stager takes these steps:

1. It scans each `libriscos/*.h` except `swix_internal.h` and `riscos_stroke.h` (whose calls Paint makes under their own names), with comments removed, for identifiers followed by `(` that start with `wimp_`, `os_`, `dragasprite_`, `ro_`, `colourpicker_`, `pdriver_`, `taskmanager_`, `rosapps_`, `sound_` or `printers_`. It asserts that `wimp_poll` and `os_cli` are among them, and writes `inc/rl_names.h`.
2. It reads every header in `PRE/inc/RISCOSLIB`. For each `FIELDS` entry it asserts that the text is present, and it rewrites the first occurrence. A text that occurs twice is listed twice.
3. It applies each `HEADER_PATCHES` entry, asserting that the old text occurs exactly once.
4. It writes the headers to `out/gen/rlib/inc`.
5. It reads `PRE/inc/C/swis.h`, collects each line that matches `^#define +([A-Za-z]+_[A-Za-z0-9_]+) +(0x[0-9A-Fa-f]+)`, asserts that there are more than 800, and writes `inc/swinames.h`. It copies `Global/` and `Interface/` unchanged.
6. It walks `src/Lib/RISC_OSLib/VersionNum`, `src/Lib/RISC_OSLib/rlib`, `src/Apps/Edit` and `src/Apps/Draw`. A file with the same name as one of the staged headers is replaced by the staged copy, because the compiler finds a header beside its source first. Each `SOURCE_PATCHES` entry must match exactly once, and the stager asserts that every entry was applied.
7. It copies BOX's `swi.c` and `poll.c`. It asserts that each has BOX's five-line gate include once and replaces it with `#include "rlib_roslin.h"`. In `swi.c` it also replaces the output read `out[i] = va_arg(ap, int *);` with a read of the low 32 bits.
8. It stages bastxt, as [section 8.6](#86-staging-bastxt) describes.
9. It prints one summary line with the number of headers, of fields made 32-bit and of SWI names.

The stager writes a file only when its bytes change, so a repeat run does not trigger later make steps (K09-R04).

```mermaid
flowchart LR
    Pre["capps pre"]
    Names["rl_names.h"]
    Fields["FIELDS and HEADER_PATCHES"]
    Inc["inc headers"]
    Swis["swinames.h"]
    Src["SOURCE_PATCHES"]
    Ven["veneers swi.c, poll.c"]
    Bas["bastxt and units"]
    Pre --> Fields --> Inc
    Pre --> Swis
    Pre --> Src
    Pre --> Ven
    Names --> Inc
    Bas --> Ven
```

### 8.2 Building rlib.a and the applications

The build of `rlib.a` takes these steps:

1. When make reads the Makefile, it writes `RLIB_CFLAGS` to `out/gen/rlib-cflags`, but only when the flags differ from the file. `rlib.a` depends on that file, so a flag change rebuilds it (K09-R18).
2. For each `.c` file in the staged `rlib`, in `src/veneers`, and `rlib/flex.c`, it runs `zig cc -target <t>-linux-musl $(RLIB_CFLAGS) -c`. It skips RISC_OSLib's own `flex.c` and `oldflex.c`.
3. It archives the objects into `rlib.a.new` and renames that over `rlib.a`, so the library is replaced in one step.

`rlib_g.a` is built the same way with `RLIB_G_CFLAGS`. Its `-fdebug-prefix-map` options map each source directory to its place under `/roslin/sdk/roslin/rlib`, `/roslin/sdk/roslin/include/riscosc` or `/zig/lib` (K09-R21).

Each application is then built in these steps:

1. Each staged source in `src/Apps/<App>`, and for Paint each source in `apps/paint/src`, is compiled with `RLIB_CFLAGS`, `-Dmain=ro_main` and the application's directory on the include path. Paint also has `libriscos` on that path, for `riscos_stroke.h`, and compiles BOX's `ports/paint/brushtrans.c`, which is its one assembler routine in C. Draw also has ROSLIN's own `apps/draw/Keep.c`. That file and Paint's `Keep.c` keep a copy of work that is not saved, through `declaritive/decl_keep.h` (`docs/UNSAVED.md`), and both programs link `decl_keep.o`.
2. `libriscos/lowmem.c` is compiled with `-std=c11 -O2 -Wall -fno-PIE`.
3. `zig c++ -static -no-pie` links the objects with the Draw module, `rosc` and JPEG objects, `rlib.a`, `lib.a` and the Linux libraries.
4. The `!Run`, sprites, messages and templates are copied into the directory. A rule of its own (`riscos_boot`) copies the `!Boot`.

`ro_main` is the program's own `main`, renamed by `-Dmain=ro_main`. `lowmem.c` supplies the real `main`.

### 8.3 A SWI from RISC_OSLib

RISC_OSLib calls a veneer such as `os_swix()`, which fills ten registers and calls the gate. `rlib_swi_psr()` takes these steps:

1. It calls `swix_regs32(n, r)`. The register layer sign-extends each register, pointer registers included, and runs the SWI through its typed table. It stores back only the registers that the SWI's signature marks as outputs. It checks that each pointer output lies below 4 GB before it stores it back as 32 bits.
2. It clears V in the PSR.
3. If `swix_carry_now` is 0 or more, it sets C from it. Otherwise C is left as it was (K09-R09).
4. If the SWI failed and the X bit is clear, it calls `swix_fatal()`, which does not return (K09-R08).
5. If the SWI failed and the X bit is set, it puts the error block's address in R0 and sets V (K09-R07).
6. N and Z are kept as the caller gave them.

The error block lies in the program's image, below 2 GB, so its address fits in R0.

```mermaid
sequenceDiagram
    participant App as Edit, Draw or Paint
    participant Ven as Veneer os_swix
    participant Gate as rlib_swi_psr
    participant Reg as swix_regs32
    participant W as wimpd or service
    App->>Ven: SWI number and arguments
    Ven->>Gate: n, r[10]
    Gate->>Reg: n, r[10]
    Reg->>W: typed call, when needed
    W-->>Reg: result
    Reg-->>Gate: 0 or error block
    Gate-->>Ven: PSR with V and C
    Ven-->>App: error pointer or NULL
```

The veneers handle a failure as follows:

- An `r` form stores no outputs after an error.
- `os_swi()` and `os_swix()` store all ten registers back even after an error. `xferrecv` relies on R2 after a failed OS_ReadVarVal of `Wimp$Scrap`.
- `wimp_poll()` stores R0, which is either the reason code or the error's address, in the event block's reason word.
- `wimp_pollidle()` always returns 0, as RISC OS's `s/poll` does.
- `os_byte()` stores R1 and R2 back through its `x` and `y` pointers whether or not the SWI failed.
- `os_read_var_val()` ends the buffer with a NUL at R1 + R2 after a success, and at R1 after an error.
- `bbc_get()` returns the error block's address after an error. Otherwise it returns the character, with &100 added when C is set, which marks an Escape.
- `SWI_NUMBER(n)` clears the top byte of the SWI number, as XOS_CallASWIR12 does.

### 8.4 Starting an application

The following steps describe the start of `!Edit`. Draw and Paint start in the same way.

1. The [filer](../glossary.md#f) obeys `!Run`, the application's [Obey file](../glossary.md#o) of start-up commands (see [!Run](../glossary.md#r)). It sets `Edit$Dir`, `Edit$Path`, `RISC_OSLibrary$Path` (`<Edit$Dir>.Library.`), `Edit$Detokenise` and `Edit$Tokenise`. It loads the sprites with `IconSprites` and runs `!RunImage %*0`. Draw's and Paint's `!Run` also set `Wimp$ScrapDir` to `/tmp` if it is empty, and Draw's sets `Draw$PrintFile` to `printer:` if it is empty.
2. `lowmem.c`'s `main()` copies the arguments below 2 GB, sets `swix_clean32` to 1, maps the 16 MB stack at `0x10000000`, and starts a thread that runs on that stack. The thread installs lowmem's fault handling, tries to map page zero, turns on the x86-64 divide-by-zero trap, and calls `ro_main`.
3. `ro_main` calls `wimpt_init()`, which reads RISC_OSLib's messages and calls Wimp_Initialise. wimpd answers the variable reads before the program is a task.
4. Edit reads `Edit$Detokenise` and `Edit$Tokenise`. BASIC mode is on unless one of them is -1 (K09-R20).
5. The program calls Wimp_Poll and handles each event it returns, until it receives Message_Quit, the Wimp [message](../glossary.md#m) that asks a task to end.

```mermaid
stateDiagram-v2
    [*] --> RunFile : filer obeys !Run
    RunFile --> LowMain : Run !RunImage
    LowMain --> RoMain : low stack thread
    RoMain --> Task : Wimp_Initialise
    Task --> Task : Wimp_Poll
    Task --> [*] : Message_Quit
    Task --> [*] : fatal error
```

### 8.5 flex blocks

1. `flex_alloc(anchor, n)` allocates the header, `n` bytes and one spare byte with `malloc()`, from lowmem's heap below 2 GB. It records the anchor and size, and sets `*anchor` to the address just past the header.
2. `flex_extend()` calls `realloc()` on the header and block. The block may move, and `*anchor` is set to its new place (K09-R10). No other block moves.
3. `flex_midextend(anchor, at, by)` with `by` above 0 grows the block first and then moves the tail up. With `by` below 0 it moves the tail down first and then shrinks the block.
4. `flex_reanchor(to, from)` copies `*from` to `*to` and records `to` as the block's anchor. It leaves `*from` as it is.
5. `flex_free()` frees the block and sets the anchor to NULL.

RISC OS's flex moves any block that lies above a block that is made, freed or resized. ROSLIN's flex makes the narrower promise that only a resized block moves. A program written for RISC OS's flex therefore works unchanged, as long as it does not write flex's headers itself.

### 8.6 Staging bastxt

`stage_bastxt()` in `tools/rlib-stage.py` takes these steps:

1. It copies `rlib/basic/bastxt.c` to `src/veneers`, and `cpu.h` to `src/veneers/basic/rosgd`, with stub `error.h` and `arena.h` that include `cpu.h`.
2. It copies the lexical units' `.c` and `.h` files from basic-tier3's `units` directory. `BASIC_T3` names another checkout.
3. It writes `basic/renames.h`, which renames each `basicvfp_X` to `rlbas_X`, so that the units do not clash with BBC BASIC's own library.
4. It writes `basic/rom_basicvfp.h` from the twin's `rom_basicvfp_t3.c`, which `BASIC_TWIN` may name. It asserts that the base is `0xFC100000` and that the byte count equals the size. The header defines `BASTXT_ROM_BASE`, `BASTXT_ROM_SIZE` and the array `bastxt_rom[]`. The [twin](K15-bbc-basic.md) is basic-tier3's generated file that holds the BASIC ROM image.

### 8.7 Edit's BASIC mode: loading a file of type &FFB

MATCH and TOKENADDR are routines of the BBC BASIC ROM. MATCH is the tokeniser's state machine, and TOKENADDR finds a token's keyword. They read keyword tables at the ROM's own addresses (INDEXTAB &FC10DF00, LEXICALADR &FC10DEAC, RTABLE &FC10E0EC and PLEXA &FC10E244), so the ROM image must lie there.

`txtfile.c` calls `bastxt_detokenise()` once a line, with `*flag` non-zero when line numbers are to be left out. The call takes these steps:

1. At the first call it maps the ROM. It calls `mmap()` at `0xFC100000` with `MAP_FIXED_NOREPLACE`, for the image's size rounded up to 64 KB, copies the image in, and makes it read-only with `mprotect()` (K09-R16). If the mapping fails, it raises error &1E7 by OS_GenerateError without the X bit, and does not return (K09-R15). The failure is remembered, so every later call raises the same error.
2. A first byte of 255 marks the end of the program, and `*flag` is set to 0.
3. Otherwise it reads the line number, high byte first. Unless line numbers are left out, it prints it in five places, padded with spaces. It skips the length byte.
4. It copies bytes up to the carriage return (13), which it writes as a line feed and a NUL. It sets `*flag` to the next line's address.
5. A quote mark toggles string mode. Inside a string, and for a byte below &7F, it copies the byte as it is.
6. The byte &8D introduces an encoded line number. It prints the number when line numbers are kept. When they are left out, it sets `*flag` to -1, which refuses the program.
7. The byte &F4 (REM) stops the expansion of later tokens on the line.
8. Each other token is expanded by `basicvfp_hand_TOKENADDR()`, which gives the keyword's address. The keyword is copied up to its first byte of &7F or above.
9. It sets `*detokeniser` to the end of the output.

### 8.8 Edit's BASIC mode: saving a file of type &FFB

`bastxt_tokenise()` takes these steps for each line:

1. It skips leading spaces. If digits follow, it sets bit 31 of `*line_number` and reads the number. Otherwise it sets bit 30, uses the previous number (bits 0 to 29) plus `increment`, and keeps the leading spaces.
2. It writes the line number, high byte first, and reserves the length byte.
3. It runs MATCH through its `AUMATCH` entry on a zeroed `struct ros_cpu`. R1 is the source, R8 is the destination plus the unit's output offset (the destination is R8 minus &500), R13 is the top of `match_stack` and R14 is 0. It reads back R1 (one past the source's carriage return), R2 (one past the destination's) and R5 (SMODE, MATCH's state result).
4. It removes trailing spaces, writes a carriage return and fills in the length byte.
5. If the first token after leading spaces is &8B (the ELSE of an IF line), it rewrites it as &CC (the ELSE statement).
6. It sets `*tokeniser` to SMODE and advances `*input_buffer` and `*output_buffer`.

```mermaid
sequenceDiagram
    participant Edit as txtfile.c
    participant B as bastxt_tokenise
    participant M as basicvfp_hand_AUMATCH
    participant ROM as ROM tables at FC100000
    Edit->>B: one line of text
    B->>B: line number and flags
    B->>M: ros_cpu with R1, R8, R13
    M->>ROM: keyword lookups
    M-->>B: R1, R2, R5
    B->>B: trim, CR, length, ELSE
    B-->>Edit: tokenised line, SMODE
```

### 8.9 A fault in a RISC OS C program

RISC_OSLib and the applications are built with `-Dsignal=ro_signal`. The handling that follows belongs to `libriscos/lowmem.c` and is specified in [the SWI layer](K05-swi-layer.md). In outline:

1. A handler that the program sets for SIGSEGV, SIGBUS, SIGILL or SIGFPE is recorded, and lowmem's own fault handler is installed on a 256 KB alternate stack.
2. On AArch64 an integer load from below 4 KB reads as 0, as page zero does on RISC OS 5, and the program goes on.
3. A fault while the heap lock is held, on a worker thread, or while a request to wimpd is half sent, ends the program at once.
4. Otherwise lowmem prints the program counter, the address and the callers, and sets the last error to RISC OS 5.30's C library text, such as "Internal error: abort on data transfer at &XXXXXXXX" (&80000002). The program's own handler then runs. RISC_OSLib's `wimpt` handler reports the error.
5. With no handler, or a second fault in the handler before a poll, a box with Postmortem and Cancel appears and the program ends by the signal.

One case comes before steps 4 and 5. A load or store of at most 4 bytes that faults at an address from &80000000 to &FFFFFFFF, in a program with no handler of its own, is treated as RISC OS 5.30 treats it on an ARMv8 core. lowmem shows an "Uncaught trap: Internal error: undefined instruction" box and the program goes on, at its next poll where it can. On AArch64, when there is no poll to go on at, lowmem steps past the instruction and a load gives 0.

### 8.10 The layout audit

`tools/rlib-layouts.py` is run by hand, after make has staged the sources:

1. It compiles each staged unit with `-fsyntax-only` and `-fdump-record-layouts-complete` twice, on 6 threads: for `aarch64-linux-musl`, as ROSLIN builds it, and for `x86-linux-musl` (32-bit i386), which stands for RISC OS's 32-bit layout. It also takes an `-ast-dump` of each unit for `aarch64-linux-musl`, to find pointer casts. The units are rlib's C (except `flex.c` and `oldflex.c`), the veneers, `rlib/flex.c` and the applications' C. It refuses to run until make has staged Draw's sources.
2. It writes `OUTDIR/report.txt` with three sections. The first lists records that have two different layouts at 64 bits. The second lists records whose 64-bit layout differs from the 32-bit one, with the size and the first field that moved. The third lists pointer casts whose sizes agree only at 32 bits.
3. Each fault that the report shows is corrected by an asserted patch in `tools/rlib-stage.py` with a `_Static_assert`.

`tools/swi-outs.py` lists each `&x` given to `os_swi*r`, `os_swix*r`, `_swix` or `_swi` whose clang type is the address of a pointer. Such an argument is an output register that the veneer writes as one 32-bit word. By default it reads `out/gen/rlib/src` and `out/gen/pipedream/src`, and it prints one `FILE:LINE: TYPE` line for each argument it finds.

## 9. Concurrency and resources

- Each application is a single-threaded RISC OS task. `ro_main` runs on one thread with the low stack, and the real `main()` only waits for it.
- lowmem's allocator has one mutex. A fault while it is held ends the program at once.
- bastxt's mapping state and `match_stack` are static and not thread-safe. Edit calls them only from its one thread.
- Each program's memory is its own. The 1 GB heap at `0x20000000` is reserved with `MAP_NORESERVE`, so pages are used only as they are touched.
- `tools/pipedream-build.sh` compiles 8 units at a time. `tools/rlib-layouts.py` uses 6 threads.

## 10. Errors and failure

### 10.1 At staging

Staging fails by a Python assertion, which stops make, in each of these cases (K09-R03):

- A `FIELDS` text is missing. The message is "`<header>: <text> is not there (RISC_OSLib changed?)`".
- A header or source patch is not found exactly once. The message is "`<file>: <text> is not there once`".
- A source patch was not applied. The message is "source patches not applied".
- A veneer's gate include, or `swi_inout`'s output read, is not as expected.
- libriscos's headers lack `wimp_poll` or `os_cli`.
- `swis.h` has 800 or fewer SWI names.
- The three basic-tier3 units together lack `basicvfp_hand_AUMATCH`, `basicvfp_hand_TOKENADDR`, `basicvfp_ERSYNT` or `basicvfp_CHOUT`.
- The twin does not hold `rom_basicvfp_base`, `rom_basicvfp_size` and `rom_basicvfp[]` in the expected form.
- The twin's ROM base is not `0xFC100000`, or its array length or byte count is not its size.

### 10.2 At run time

| Condition | Result |
|---|---|
| Unknown SWI | Error &1E6 "SWI &X not known" |
| A pointer output at or above 4 GB | Error &1E6 "`<name>` gave an address above 4 GB" |
| A SWI without the X bit fails | `swix_fatal()` prints "`<SWI name>: <message> (error &N)`" on standard error, calls `wimp_report_error()` with the title "Error" and flags 1, then `exit(1)` |
| BASIC ROM not mapped | Error &1E7 "BASIC mode is not available", raised without the X bit |
| BASIC program uses line numbers while they are being left out | `*flag` is -1 and Edit refuses the load |
| Data abort | &80000002 |
| Undefined instruction | &80000000 |
| Floating-point division by zero, invalid operation, overflow | &80000202, &80000201, &80000203 |
| Any other floating-point exception | &80000200 "Floating point exception" |
| Integer divide by zero | &80000020 |
| `free()` of a block not from the heap | Error &80000020 "Unrecoverable error in run time system: free failed" in a box, then `_exit(1)` |
| The low heap cannot be mapped | lowmem writes "lowmem: the heap below 2 GB could not be mapped" and calls `abort()` |
| The low stack cannot be mapped | lowmem writes "lowmem: the stack below 2 GB could not be mapped" and `main()` returns 1 |

The basic-tier3 entries `basicvfp_ERSYNT`, `basicvfp_ERTYPESTR` and `basicvfp_CHOUT` raise &1E7 if they are reached. They are not reached on the tokenise and detokenise paths.

## 11. Configuration

### 11.1 Build variables

| Variable | Meaning |
|---|---|
| `RLIB_PRE` | BOX's `build/capps/pre` tree |
| `RLIB_GEN` | `out/gen/rlib` |
| `RLIB_CFLAGS` | The flags in [section 11.2](#112-the-compiler-flags) |
| `RLIB_G_CFLAGS` | `RLIB_CFLAGS` with absolute include paths, `-O0 -g -fno-sanitize=all` and the debug path maps |
| `RLIB_FLAGS_FILE` | `out/gen/rlib-cflags` |
| `EDIT_RES`, `DRAW_RES`, `PAINT_RES`, `RLIB_RES` | The RISC OS resource directories |
| `PAINT_ASM_C` | BOX's `ports/paint/brushtrans.c` |
| `TARGETS` | `aarch64 x86_64` |

The staging environment may set `BASIC_T3` (the basic-tier3 checkout) and `BASIC_TWIN` (the twin's `rom_basicvfp_t3.c`).

### 11.2 The compiler flags

`RLIB_CFLAGS` has these parts:

- `-std=gnu11 -O2 -w -Wno-int-conversion`.
- `-fms-extensions`, which enables `__ptr32 __uptr`.
- `-fno-PIE`, because the image must lie at the linker's low default address.
- `-funsigned-char`, because RISC OS's compiler treats `char` as unsigned.
- `-ftrivial-auto-var-init=zero`. A veneer writes an output register as one 32-bit word, and a program may pass the address of a pointer-sized local for it. Zeroed locals keep the pointer's upper half at zero.
- `-DFIELDNUM -DBIG_WINDOWS -DSETOPTIONS -DALLOW_OLD_PATTERNS -DSET_MISC_OPTIONS -DSIGOSERROR=SIGUSR1`.
- `-Dsignal=ro_signal -Dputs=ro_puts -Dprintf=ro_printf -Dputchar=ro_putchar`, which send these calls to lowmem.
- Include paths for the staged headers, `rlib`, `libriscos/riscosc` (for `kernel.h` and `swis.h`) and the staged rlib sources.
- `-include stddef.h`, `-include swinames.h` and `-include rl_names.h`.

### 11.3 Run-time variables

| Variable | Set by | Meaning |
|---|---|---|
| `Edit$Dir`, `Draw$Dir`, `Paint$Dir` | `!Run` | The application directory |
| `Edit$Path`, `Draw$Path`, `Paint$Path` | `!Run` | The application's resource path |
| `RISC_OSLibrary$Path` | `!Run` | `<App>$Dir.Library.`, where RISC_OSLib finds its messages |
| `Edit$Detokenise`, `Edit$Tokenise` | Edit's `!Run`, to 1 | BASIC mode is off if either is -1 |
| `Wimp$ScrapDir` | Draw's and Paint's `!Run`, to `/tmp` if empty | The directory for data transfer files |
| `Draw$PrintFile` | Draw's `!Run`, to `printer:` if empty | Where Draw prints |
| `ROSLIN_FPE` | The environment | 0 turns off the x86-64 divide-by-zero trap in lowmem |

## 12. Security

- These programs run with the user's rights, like any ROSLIN task. Nothing here is set-uid or networked.
- A 32-bit-clean process is not a sandbox. An `int` that holds an address is trusted whole.
- lowmem treats `free()` of a block that is not from its heap as fatal, as RISC OS's C library does. This stops some heap corruption from going further.
- Every low mapping uses `MAP_FIXED_NOREPLACE`, so it never replaces an existing mapping.
- Reads from page zero read as 0 on AArch64. Writes to page zero still fault.
- The BASIC ROM copy is read-only after it is filled.
- Signals from outside the program, such as SIGTERM from roslin-init, SIGHUP and SIGPIPE, keep Linux's default action. They are not passed to handlers written for RISC OS, because such a handler may `longjmp()` out of a SWI. `ro_signal()` only records the program's handler for them, and honours `SIG_IGN`.
- SIGINT, which RISC_OSLib uses for Escape, and SIGABRT still reach the program's own handlers.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Heap | 1 GB at `0x20000000` |
| Stack | 16 MB at `0x10000000` |
| Program addresses | Below 2 GB |
| Pointer returned by a SWI | Below 4 GB |
| Alternate signal stack | 256 KB |
| lowmem small size classes | Up to 32,768 bytes, 64 classes |
| `flex_storefree()` | 16 MB, fixed |
| flex block overhead | 16-byte header and 1 spare byte |
| BASIC ROM mapping | At `0xFC100000`, in 64 KB units |
| MATCH stack | 64 words |
| drawshim64 handles | 16 regions of 256 MB each, valid for one call |
| `ro_printf()` buffer | 512 bytes before it uses `malloc()` |
| SWI names | More than 800 asserted |
| Pointer fields made 4 bytes | 23 |
| Source patches, header patches | 30, 3 |

flex costs one `malloc()` or `realloc()` a call and never moves other blocks, so its cost does not grow with the number of blocks.

## 14. Verification

| Test | What it covers | Requirements |
|---|---|---|
| `tests/lowtest.c` | No file is mapped above 2 GB; 60,000 rounds of heap churn over 4,000 slots; every address fits an `int`; a window title passes through `int`s. It starts as task LowOK or LowFail | K09-R01 |
| `tests/editbasic/tokt.c` | A host-side harness that detokenises, stripped and numbered, and tokenises again, for comparison with RISC OS 5.30's outputs | K09-R13, K09-R14 |
| Suite `rosapps-edittools` | Typing, cursor keys, Undo and Redo, Find and Replace, and the BASIC files section, which loads and saves each &FFB program and compares the bytes with RISC OS 5.30's, including exactly one warning box for mixed numbered and unnumbered lines | K09-R13, K09-R14, K09-R20 |
| Suites `rosapps-edit`, `rosapps-editkeys`, `rosapps-editmenus` | `!Edit` starts, takes typing, and its menus work | K09-R01, K09-R05, K09-R19 |
| Suites `rosapps-draw`, `rosapps-drawdrag`, `rosapps-drawtools` | Draw's drawing, drags, auto-scrolling, and a JPEG and a sprite dropped, saved and read back | K09-R02, K09-R07 |
| Suites `rosapps-paint`, `rosapps-paintwork`, `rosapps-paintpal`, `rosapps-paintnew`, `rosapps-painttools` | Paint's windows, tools and palette | K09-R02 |
| Suites `rosapps-paintfast`, `paintpixels` | Paint's quick strokes: no gaps, the processor time of a move; its drawing core alone ([M10](../minor/M10-riscos-apps.md)) | |
| Suite `rosapps-paintsort` | Paint's sort by name and by size, through OS_HeapSort and `flex_reanchor()` | K09-R10 |
| Suites `classic-menus-edit`, `-draw`, `-paint`, `-pipedream`, `-stronged`, `-tboxcalc`, `-help` | Every menu item is chosen, and the task must stay alive with no unlisted error box | K09-R01, K09-R07 |
| Suites `ports-pipedream`, `ports-pipedream-scroll`, `ports-stronged`, `ports-print` | PipeDream and StrongED, and Edit printing to PDF | K09-R01 |
| Suites `stage4-toolbox`, `stage4-tbfaults`, `stage4-drawfile` | The Toolbox programs, `!TboxCalc`'s faults against RISC OS 5.30's boxes, and DrawFile | K09-R08 |
| Suite `taskwindow-edit` | `!Edit` and StrongED claim `*TaskWindow` | K09-R01 |
| `tools/rlib-layouts.py`, `tools/swi-outs.py` | Manual audits of record layouts and output registers | K09-R02 |
| The stager's assertions | Every edit is checked on every staging | K09-R03, K09-R06 |
| Every suite above is a row of `tests/suites.tab` | | K09-R22 |

K09-R11, K09-R12, K09-R15, K09-R16, K09-R17, K09-R18 and K09-R21 have no dedicated test. The build for both targets exercises K09-R17.

## 15. Known limitations

- These programs build and run only on Linux. macOS maps nothing below 4 GB, so they cannot be built for the Mac host or run in the host test suites.
- ROSLIN's flex moves blocks only when they are resized. Code that writes its own flex header, or keeps a heap inside a flex block, needs a patch. PipeDream's `alloc.c` is patched for this reason, and Paint's sort is changed in the fork.
- Each kind of 64-bit fault must be found and patched by hand. `tools/rlib-layouts.py` does not see storage used as two types, such as an `int` read through a pointer, and `tools/swi-outs.py` covers only veneer output arguments. `-ftrivial-auto-var-init=zero` protects only local variables.
- The `rlib_g.a` rule does not depend on `out/gen/rlib-cflags`, so a flag change does not rebuild it.
- BASIC mode needs the range at `0xFC100000` to be free. If it is taken, Edit's load and save of &FFB files fail with error &1E7.
- The floating-point state switches `wimp_save_fp_state_on_poll()` and `wimp_corrupt_fp_state_on_poll()` are kept, but nothing reads their state, because each task is its own process.
- OS_CallASWIR12 is not answered. The veneers call each SWI directly.
- Edit's `!Run` does not set `Wimp$ScrapDir`, as Draw's and Paint's do.
- Debugging data describes a `__ptr32` field without its size. The SDK's lldb is patched for structure members only, so a local `char *__ptr32` still reads as 8 bytes.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), in particular [the kinds of program](../01-high-level-design.md#12-the-kinds-of-program)
- [The glossary](../glossary.md)
- [The SWI layer and the 32-bit-clean process](K05-swi-layer.md)
- [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md)
- [Graphics SWIs](K07-swi-graphics.md)
- [System SWIs](K08-swi-system.md)
- [libriscos: the OS layer](K04-libriscos-os.md)
- [libriscos: the Wimp client library](K03-libriscos-wimp.md)
- [BBC BASIC](K15-bbc-basic.md)
- [Build, packaging and test system](K20-build-test.md)
- [RISC OS's applications: Edit, Draw, Paint, StrongED, PipeDream, ChangeFSI](../minor/M10-riscos-apps.md)
- [Development tools](../minor/M09-dev-tools.md), for the SDK's `librlib.a`
- [TaskWindow and Throwback](../minor/M05-taskwindow-throwback.md)
- [Help, StrongHelp and the manuals](../minor/M04-help.md)
