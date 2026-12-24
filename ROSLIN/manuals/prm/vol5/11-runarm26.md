# Running ARM26 code

## Introduction and Overview

`runarm26` runs one classic 26-bit ARM RISC OS program in its own process, as `runarm32` runs a 32-bit one. A 26-bit program is one written for the ARM2 to ARM7 processors of RISC OS 2 to 4, in which the program counter and the processor's flags share register 15. On RISC OS 5 such a program needed Aemulor, but on ROSLIN it runs with its `!Run` file unchanged.

`runarm26` is `runarm32`'s own sources built with `-DRUNARM_ARM26`, over a 26-bit mode of the dynarmic engine, with a 26-bit SharedCLibrary. Everything in the chapter *Running ARM32 code* applies to it, except where this chapter says otherwise. In addition, `runarm26`:

- maps the guest's memory as a Risc PC had it, below 64 MB, so that a 26-bit program counter reaches every piece of code;
- runs the guest under the engine's 26-bit mode, and makes its tasks follow a 26-bit kernel's conventions;
- loads a 26-bit SharedCLibrary in place of RISC OS 5.30's;
- keeps the kernel's words in page zero, where 26-bit programs read them;
- watches for code that changes itself without OS_SynchroniseCodeAreas.

One process cannot mix 26-bit and 32-bit ARM code.

```mermaid
flowchart TD
    Obey[A Run file]
    R32[runarm32]
    R26[runarm26]
    Engine[dynarmic in 26-bit mode]
    SCL[SharedCLibrary26]
    Reg[libriscos]
    Obey -->|ARM line| R32
    Obey -->|AemuExecute| R26
    R32 -->|26-bit sign| R26
    R26 --> Engine
    Engine --> SCL
    Engine --> Reg
```

*How a 26-bit program reaches runarm26*

## Technical details

### How a 26-bit program is recognised

| What the program or its `!Run` does | What happens |
|---|---|
| `runarm32 --26bit ...`, or an AIF image whose header says 26-bit | `runarm32` execs `runarm26` beside it |
| `RMEnsure UtilityModule 6.00 ...` and its kin, in a native Obey file | libriscos answers an RMEnsure of a native module at a version newer than RISC OS 5.30's by running the command, as 5.30 does |
| `RMEnsure Aemulor 1.00 ...` | Passes, because `Aemulor` is one of libriscos's native modules |
| `AemuExecute COMMAND` in a native Obey file | The line and the rest of every open Obey file go to `runarm32 --26bit --obey ...`; alone, to `runarm32 --26bit --cli-hex ...` |
| `AemuExecute COMMAND` in a `runarm32` process | The process becomes `runarm26` and starts again from that line; in `runarm26` the command runs directly |
| `RMLoad` of a module with no flags word, or with bit 0 clear, in `runarm32` | If no ARM module is loaded yet, the process becomes `runarm26` from that line; otherwise RISC OS 5.30's refusal, "Module ... is not 32-bit compatible" |
| `Run` of an AIF image that says 26-bit, from an Obey file in `runarm32` | The process becomes `runarm26` |
| An Absolute that is not AIF, with no `AemuExecute` | It runs as 32-bit code |

A process that becomes `runarm26` drops the ARM modules it had loaded as 32-bit code. A task that `runarm26` starts with Wimp_StartTask is also a `runarm26`.

libriscos's command line supports what such `!Run` files use, for every program: `SetEval` with numbers; `If` with `AND` and `OR` and a variable's name as an operand; `Set` that removes a string's quotes; and an alias with no parameter that takes the rest of the line.

### The address map

| From | To | What |
|---|---|---|
| &00000000 | &00007FFF | Page zero, read-only: the kernel's words at RISC OS 2 to 4's offsets |
| &00008000 | &01BFFFFF | Application space, 28 MB at most |
| &01C00000 | &01CFFFFF | The SVC stack |
| &01D00000 | &01FFFFFF | The system heap, the error buffers, the environment |
| &02100000 | &02FFFFFF | The RMA: 26-bit modules and the SharedCLibrary |
| &03F00000 | &03FFFFFF | Gateways, never memory |
| Above 64 MB | | Dynamic areas, which hold data only |

The host's own image, stack and heap stay where `runarm32` has them, above &10000000. Page zero is mapped at zero where the process has `CAP_SYS_RAWIO`. Where it has not, a load from page zero faults and is answered by the bridge. A store there always reaches the bridge. MetroGnome at &10C is updated at each SWI and about every millisecond.

### The 26-bit processor

With the engine's 26-bit mode on:

- R15 read as an operand gives the PC and the PSR; `BL` stores the PSR in R14; `STM` and `STR` of R15 store PC + 12 with the PSR;
- `B` and `BL` wrap at 64 MB;
- the condition NV does nothing, and VFP and NEON are not decoded;
- `TEQP`, `CMPP`, `CMNP`, `TSTP`, `<op>S pc` and `LDM ^` with pc change the mode or the interrupt masks, and are carried out by the bridge with the banked registers.

Code that a task enters gets R14 as a marker below 64 MB with the PSR in it, so that `MOVS pc, lr` returns in the right mode. A SWI in a privileged mode takes that mode's R14. Error and exit handlers get R15 with the PSR in their buffers.

Where `runarm26` differs from the real processors:

| Case | The real processor | `runarm26` |
|---|---|---|
| `MOV`, `MVN` or `MUL` with a non-zero Rn field | Ignores the field | Undefined instruction |
| `STRB` of R15, R15 in a register-shifted operand, R15 as a base with writeback, `LDM` with the base in the list and writeback | Defined by processor | Raised as unpredictable |
| A word load from an unaligned address | The word, rotated | The unaligned word |
| An address exception above 64 MB | Raised on ARM2 and ARM3 | Not raised |
| FIQ and IRQ modes | Entered by interrupts | Their registers are kept; nothing enters them |

### Modules and the SharedCLibrary

26-bit modules load into the low RMA through the module chain, and are entered in SVC mode. A module's SWI returns the caller's N, Z and C unchanged, unless the module changes them. `SharedCLibrary26` is built into `runarm26` and placed at the first SWI of its chunk, &80680. It was built from RISC OS's RISC_OSLib sources with `Machine` 26 and APCS-R, and accepts both APCS-R and APCS-32 clients.

ArtworksRenderer's and GDraw's SWIs are answered natively, as in `runarm32`.

### The watch for changing code

Code written for RISC OS 2 to 4 may change itself without calling OS_SynchroniseCodeAreas, which those systems did not have. `runarm26` watches for this.

| What writes | What happens |
|---|---|
| ARM code stores to a page with translated code | A page is write-protected once an instruction on it is translated, and each translated word is marked. A store to an unmarked word is written and nothing else happens. A store to a marked word removes its translations, and the store is run again by itself |
| Native code writes to such a page | The fault is taken, the page is opened, and its translations are removed at the next safe point |
| OS_File loads and OS_GBPB 1 to 4 | The pages are opened first |

Every 512th change clears the whole translation cache. `runarm26 --trace` reports when it ends how many stores reached code pages, how many pages native writes opened, and how many times code changed.

## The commands

### `*AemuExecute`

**Syntax**

```
*AemuExecute COMMAND
```

**Use**

Runs `COMMAND` in a 26-bit process. In a native Obey file, the line and the rest of every open Obey file are handed to `runarm32 --26bit --obey ...`, which execs `runarm26`. In a `runarm32` process, the process becomes `runarm26` and starts again from that line. In `runarm26` the command runs directly. A `!Run` file written for Aemulor therefore runs unchanged.

**Example**

```
RMEnsure Aemulor 1.00 Error This application needs Aemulor
AemuExecute Run <Obey$Dir>.!RunImage %*0
```

The command lines are those of `runarm32`, with `runarm26` in its place, and `runarm32 --26bit ...` hands a process over:

```
runarm26 [--trace] IMAGE
runarm26 [--trace] --obey ...
runarm26 [--trace] --cli-hex ...
```

## Variables

### `RunARM$SMC`

**Value**

`watch` (the default) or `off`.

**Use**

Turns the watch for changing code on or off.

### `ARM32_HOME`

**Value**

A directory.

**Use**

A Linux variable for a held run: the Home for the run. `AWRENDER_TRACE=1` traces the native renderers' SWIs.

## Application notes

### Limits

- The old version of code changed by native code may run for up to a millisecond if no SWI is made first.
- System calls other than file reads that fill a buffer on a watched page are not opened first.
- OS_CallAVector does nothing, and vector claimants are recorded and not called, except InsV and EventV claimants when a key arrives, as in runarm32. SWIs that carry flags in the top bits of an address are not split.
- A program that draws with the VDU outside a redraw and waits on OS_Mouse is not seen on the desktop.
- A BBC BASIC `!RunImage` with 26-bit assembler inside is not supported.
- No machine with Aemulor has been used to check the expected test output, but two of ROSLIN's engines agree on it.

### Building

`make linux` builds `runarm26` for both processors beside `runarm32`, and `make linux26` builds it alone. The 26-bit mode is a patch to dynarmic's A32 front end (`apps/runarm32/arm26/0008-arm26.patch`) and to BOX's bridge (`apps/runarm32/arm26/bridge26.patch`). With the mode off, every 32-bit translation is unchanged.

See also: M19 of ROSLINSPEC; `docs/ARM26.md`; the chapter *Running ARM32 code*.
