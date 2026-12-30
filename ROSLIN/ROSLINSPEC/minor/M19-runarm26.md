# M19 runarm26: running 26-bit ARM RISC OS programs

runarm26 runs one classic 26-bit ARM RISC OS program in a process of its own, as [runarm32](M14-runarm32.md) runs a 32-bit one. A 26-bit program is one written for the ARM2 to ARM7 processors of RISC OS 2 to 4, in which the program counter and the processor's flags share register 15. runarm26 is runarm32's own sources built for 26-bit code, over a 26-bit mode of the dynarmic engine, with a 26-bit SharedCLibrary.

## 1. Purpose

ROSLIN runs only programs that its build makes from source ([the high-level design](../01-high-level-design.md#1-purpose-and-scope)), and a 26-bit program is data to runarm26, which is built from source. runarm26 lets a program that needed Aemulor on RISC OS 5 run on ROSLIN with its `!Run` unchanged.

runarm26 does what runarm32 does, and in addition:

- It maps the guest's memory as a Risc PC had it, below 64 MB, so that a 26-bit program counter reaches every piece of code.
- It runs the guest under the engine's 26-bit mode, and makes its tasks follow a 26-bit kernel's conventions.
- It loads a 26-bit SharedCLibrary in place of RISC OS 5.30's.
- It keeps the kernel's words in page zero, where 26-bit programs read them.
- It watches for code that changes itself without `OS_SynchroniseCodeAreas`.

It covers these sources:

| Source | What it holds |
|---|---|
| `apps/runarm32/runarm32.c`, `apps/runarm32/modules.c`, `apps/runarm32/runarm32.h` | runarm32's sources, compiled with `-DRUNARM_ARM26`: the low map, 26-bit tasks, page zero, the watch for changing code |
| `apps/runarm32/arm26/0008-arm26.patch` | The 26-bit mode of dynarmic's A32 front end, applied after BOX's seven patches |
| `apps/runarm32/arm26/bridge26.patch` | The 26-bit conventions of BOX's bridge, applied to a copy of BOX's `runtime/armrun` in `out/gen/arm26` |
| `apps/runarm32/arm26/SharedCLibrary26,ffa` | The 26-bit SharedCLibrary, built from ROOL's RISC_OSLib source with `Machine` 26 and APCS-R |
| `tools/arm26-build.sh`, `tools/arm26-scl.sh`, `tools/arm26-oracle.sh`, `tools/arm26-boximages.py` | The engine's build, the library's build on the farm, the comparison with a real machine, and the test images |

The [native renderers](M14-runarm32.md#312-native-artworksrenderer-and-gdraw) for ArtWorks and GDraw are runarm32's and are in runarm26 too.

## 2. Context

```mermaid
flowchart TD
    Obey["A !Run file in libriscos"]
    R32["runarm32"]
    R26["runarm26"]
    Engine["dynarmic with patch 0008"]
    Bridge["BOX's bridge with bridge26.patch"]
    SCL["SharedCLibrary26"]
    Reg["libriscos register layer"]
    Obey -- "AemuExecute or --26bit" --> R26
    Obey -- "an ARM line" --> R32
    R32 -- "a 26-bit sign: exec" --> R26
    R26 --> Engine
    Engine --> Bridge
    Bridge --> SCL
    Bridge --> Reg
```

These terms are used throughout the document:

| Term | Meaning |
|---|---|
| PSR | The processor status: the N, Z, C and V flags, the interrupt masks I and F, and the mode. In 26-bit code it is held in bits 26 to 31 and 0 to 1 of R15. |
| Privileged PSR write | An instruction that sets the mode or the masks: `TEQP`, `<op>S pc`, `LDM ^` with pc. The engine raises it to the bridge, which carries it out. |
| Native entry | A gateway address that the bridge hands to runarm32's gate operation, which runs a C routine with the caller's registers. |
| Watch | runarm26's guard against stale translations of code that has been changed. |

## 3. Behaviour

### 3.1 How a 26-bit program is recognised

| What the program or its `!Run` does | What happens |
|---|---|
| `runarm32 --26bit ...`, or an AIF image whose header says 26-bit | runarm32 execs `runarm26` beside it |
| `RMEnsure UtilityModule 6.00 ...` and its kin in a native Obey file | libriscos answers RMEnsure of a native module at a version newer than RISC OS 5.30's by running the command, as 5.30 does |
| `RMEnsure Aemulor 1.00 ...` | Passes: `Aemulor` is in libriscos's list of native modules (`os_native_module()`) |
| `AemuExecute COMMAND` in a native Obey file | The line and the rest of every open Obey file go to `runarm32 --26bit --obey ...`. Alone, it is `runarm32 --26bit --cli-hex ...` |
| `AemuExecute COMMAND` in a runarm32 process | The process becomes runarm26 and starts again from that line. In runarm26 the command runs as it is |
| `RMLoad` of a module with no flags word, or with bit 0 clear, in runarm32 | If no ARM module is loaded yet, the process becomes runarm26 from that line. Otherwise RISC OS 5.30's refusal, "Module ... is not 32-bit compatible" |
| `Run` of an AIF image that says 26-bit, from an Obey file in runarm32 | The process becomes runarm26 |
| An Absolute that is not AIF, with no `AemuExecute` | It runs as 32-bit code |

A process that becomes runarm26 drops the ARM modules it had loaded as 32-bit code. A task that runarm26 starts with `Wimp_StartTask` is also a runarm26.

libriscos's command line serves what such `!Run` files use, for every program: `SetEval` with numbers; `If` with `AND` and `OR` and a variable's name as an operand; `Set` that removes a string's quotes; and an alias with no parameter that takes the rest of the line ([obeying a command line](../key/K04-libriscos-os.md#87-obeying-a-command-line)).

### 3.2 The address map

| From | To | What |
|---|---|---|
| &00000000 | &00007FFF | Page zero, read-only: the kernel's words at RISC OS 2 to 4's offsets |
| &00008000 | &01BFFFFF | Application space, 28 MB at most |
| &01C00000 | &01CFFFFF | The SVC stack |
| &01D00000 | &01FFFFFF | The system heap, the error buffers, the environment |
| &02100000 | &02FFFFFF | The RMA: 26-bit modules and the SharedCLibrary |
| &03F00000 | &03FFFFFF | Gateways, never memory |
| Above 64 MB | | Dynamic areas, which hold data only |

The host's own image, stack and heap stay where runarm32 has them, above &10000000. Page zero is the page runarm32 keeps at &FFFF0000, mapped again at zero where the process has `CAP_SYS_RAWIO`. Where it has not, a load from page zero faults and the bridge's `load` operation answers it. A store there always comes to the `store` operation. MetroGnome at &10C is brought up to date at each SWI and about every millisecond.

### 3.3 The engine and the bridge

Patch 0008 gives dynarmic's A32 front end the option `UserConfig::arm26`. With it on:

- R15 read as an operand gives the PC and the PSR. `BL` stores the PSR in R14. `STM` and `STR` of R15 store PC + 12 with the PSR (PC + 8 when `arm26_stored_pc_offset` says 8).
- `B` and `BL` wrap at 64 MB.
- The condition NV does nothing, and VFP and NEON are not decoded.
- `TEQP`, `CMPP`, `CMNP`, `TSTP`, `<op>S pc` and `LDM ^` with pc are raised to the bridge. In user mode, `LDM ^` and `STM ^` without pc are the plain transfers.
- A store's base is written back after the store, so that a store stopped at its access can be run again whole.

With the option off, every changed function does what it did before. The patched bridge makes a task created with `ARM_TASK_ARM26` follow a 26-bit kernel: code it enters gets R14 as a marker below 64 MB with the PSR in it, so that `MOVS pc, lr` returns in the right mode; a SWI in a privileged mode takes that mode's R14; the privileged PSR writes are carried out with the banked registers; and error and exit handlers get R15 with the PSR in their buffers.

### 3.4 Modules and the SharedCLibrary

26-bit modules load into the low RMA through runarm32's module chain, and are entered in SVC mode. A module's SWI returns the caller's N, Z and C as they went in, unless the module changes them. `SharedCLibrary26` is embedded in runarm26 and placed at the first SWI of its chunk, &80680. It accepts both APCS-R and APCS-32 clients.

### 3.5 The watch for changing code

`RunARM$SMC` is `watch`, the default, or `off`.

| What writes | What happens |
|---|---|
| ARM code stores to a page with translated code | A page is write-protected once an instruction on it is translated, and each translated word is marked. A store to an unmarked word is written and nothing else. A store to a marked word removes its translations, is stopped at its access and is run again by itself; what follows is translated afresh |
| Native code writes to such a page | The fault is taken in runarm26's handler and the page opened. At the next safe point its translations go |
| `OS_File` loads and `OS_GBPB` 1 to 4 | The pages are opened first (the whole application slot for a load), since a `read()` into a protected page fails without a fault |

Every 512th change clears the whole translation cache. `runarm26 --trace` reports at its end how many stores came to code pages, how many pages native writes opened, and how many times code changed.

## 4. Requirements

- **M19-R01** runarm26 shall map every region that holds guest code or code addresses below 64 MB.
- **M19-R02** The engine's 26-bit mode shall leave every 32-bit translation unchanged when the option is off.
- **M19-R03** When `*RMLoad` asks for a 26-bit module, runarm32 shall hand the process to runarm26 only when the process has loaded no 32-bit ARM module. `AemuExecute` and a 26-bit AIF image hand it over whatever is loaded.
- **M19-R04** runarm26 shall watch for changing code by default.
- **M19-R05** A store to a translated word shall cause the next execution of that word to run the stored instruction.
- **M19-R06** runarm26 shall open a watched page before a SWI reads a file into it.
- **M19-R07** runarm26 shall answer every load from page zero, whether or not page zero can be mapped.
- **M19-R08** A `!Run` that tests for Aemulor and runs its commands through `AemuExecute` shall run without being edited.

## 5. Interfaces

### 5.1 Provided

| Interface | What it is |
|---|---|
| `runarm26 [--trace] IMAGE \| --obey ... \| --cli-hex ...` | As runarm32's command line |
| `runarm32 --26bit ...` | Hands the process to `runarm26` beside it |
| `*AemuExecute COMMAND` | Runs COMMAND in a 26-bit process |
| `RunARM$SMC` | `watch` or `off` |
| `AWRENDER_TRACE=1`, `ARM32_HOME=DIR` | Linux variables for a held run: the renderers' SWIs, and the Home for the run |

### 5.2 Used

| From | What |
|---|---|
| [runarm32](M14-runarm32.md) | Every part of runarm32 not named here |
| [The OS layer](../key/K04-libriscos-os.md) | The hand-over of Obey files, `os_native_module()`, RMEnsure, `If`, `SetEval`, `Set` |
| BOX's `runtime/armrun` | The dynarmic wrapper, the bridge and the FPA, with the two patches |

## 6. Configuration and files

`make linux` builds `runarm26` for both processors beside `runarm32`, and `make linux26` builds it alone. `tools/arm26-build.sh TARGET engines` builds the engine with patch 0008 once for each patch and target, and keeps it in BOX's caches at `caches/roslin-arm26/<the patch's hash>`. `tools/arm26-scl.sh` builds `SharedCLibrary26` on a RISC OS 5.30 machine of the farm with the DDE.

## 7. Errors and limits

| Case | The real processor | runarm26 |
|---|---|---|
| `MOV`, `MVN` or `MUL` with a non-zero Rn field | Ignores the field | Undefined instruction |
| `STRB` of R15, R15 in a register-shifted operand, R15 as a base with writeback, `LDM` with the base in the list and writeback | Defined by processor | Raised as unpredictable |
| A word load from an unaligned address | The word, rotated | The unaligned word |
| An address exception above 64 MB | Raised on ARM2 and ARM3 | Not raised |
| FIQ and IRQ modes | Entered by interrupts | Their registers are kept; nothing enters them |

- Code changed by native code may run old for up to a millisecond if no SWI comes first.
- System calls other than file reads that fill a buffer on a watched page are not opened first.
- One process cannot mix 26-bit and 32-bit ARM code.

## 8. Verification

The suites have the tag `arm26` in `tests/suites.tab`. `tests/arm32test.c` runs an image in a box and compares its output byte for byte. `tests/gate.sh quick arm26` runs them all.

| Suite | What it checks |
|---|---|
| `arm26-engine` | On the Mac: the engine against a reference interpreter, on 26-bit images and on random blocks |
| `arm26-psr`, `arm26-svc` | User-mode code with real SWIs; the modes |
| `arm26-handed`, `arm26-aemu`, `arm26-header` | The hand-overs of section 3.1 |
| `arm26-smc` | The watch |
| `arm26-modules` | A 26-bit module: initialisation, commands, SWIs, services, finalisation, page zero |
| `arm26-scl`, `arm26-scl32` | One C program built APCS-R and APCS-32, against the output of RISC OS 5.30 |
| `arm26-q5` | Cases found by running Impression Style |
| `arm26-impression`, `ports-impression` | Impression Style itself, from a private tree, run by hand |

## 9. Known limitations

- No machine with Aemulor has been used to check the expected files. Two engines of ROSLIN's agree on them.
- `OS_CallAVector` and vector claimants are kept and not called. SWIs that carry flags in the top bits of an address are not split.
- A program that draws with the VDU outside a redraw and waits on `OS_Mouse` is not seen on the desktop.
- A BBC BASIC `!RunImage` with 26-bit assembler inside is not supported.

## 10. Related documents

- [runarm32](M14-runarm32.md)
- [The high-level design](../01-high-level-design.md), especially [the kinds of program](../01-high-level-design.md#12-the-kinds-of-program)
- [libriscos: the OS layer](../key/K04-libriscos-os.md)
- [The SWI layer and the 32-bit-clean process](../key/K05-swi-layer.md)
