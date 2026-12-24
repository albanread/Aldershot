# runarm26: specification

runarm26 runs one classic 26-bit ARM RISC OS program in a Linux process of
its own: a program for the ARM2 to ARM7 processors of RISC OS 2 to 4, in
which register 15 holds both the program counter and the processor's
flags. It is runarm32's sources built with `-DRUNARM_ARM26`, over a 26-bit
mode of the dynarmic engine (patch 0008), a patched bridge and a 26-bit
SharedCLibrary. This document states what runarm26 shall do beyond
runarm32, in EARS (section 3.1), one behaviour to a requirement.

It sits under [M19, runarm26](../../../ROSLINSPEC/minor/M19-runarm26.md),
which is the design and states the requirements at a higher level
(M19-Rnn). docs/ARM26.md is the longer account.
Every requirement here refines one of M19's, and says which, or covers a
behaviour M19 describes without a requirement.

Every requirement of [runarm32's spec](../spec.md) holds for runarm26
too, with the addresses of section 5.1 here in place of runarm32's, and
except where this document says otherwise. How runarm32 hands a process
over is in that spec, section 5.15.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the low map, 26-bit tasks, page zero, the watch for changing code | `apps/runarm32/runarm32.c`, `apps/runarm32/runarm32.h` under `RUNARM_ARM26` |
| the 26-bit SharedCLibrary's loading, `AemuExecute` | `apps/runarm32/modules.c` under `RUNARM_ARM26` |
| the engine's 26-bit mode | `apps/runarm32/arm26/0008-arm26.patch`, to dynarmic's A32 front end |
| the bridge's 26-bit conventions | `apps/runarm32/arm26/bridge26.patch`, to BOX's `runtime/armrun` |
| the 26-bit SharedCLibrary | `apps/runarm32/arm26/SharedCLibrary26,ffa` |
| the builds and the comparison | `tools/arm26-build.sh`, `tools/arm26-scl.sh`, `tools/arm26-oracle.sh`, `tools/arm26-boximages.py`, and the `Makefile`'s runarm26 rules |

Out of scope: libriscos's side of `AemuExecute`, RMEnsure and the command
line in a native Obey file ([K04](../../../ROSLINSPEC/key/K04-libriscos-os.md)
8.7, 8.8); the SharedCLibrary's own behaviour, which is ROOL's source.

## 2. Terms

M19 2 defines PSR, privileged PSR write, native entry and watch. This
document adds:

| term | meaning |
|---|---|
| a code page | a page of application space or the RMA on which an instruction has been translated |
| a marked word | a word of a code page whose instruction has been translated |
| page zero | the 32 KB at &00000000, which holds the kernel's words at RISC OS 2 to 4's offsets |
| the shadow | the zero page runarm32 keeps at &FFFF0000, of which page zero is a second view |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is runarm26, the engine (dynarmic with patch 0008) or the
bridge (with `bridge26.patch`).

### 3.2 Numbers and traces

A requirement is numbered `R26-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the M19 requirement it refines, or "M19 n.n" for the section
that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R01 | each application is a Linux process of its own |
| HLD-R15 | a RISC OS program runs in a 32-bit-clean process |
| HLD 1 | ROSLIN runs only programs its build makes; a 26-bit program is data to runarm26 |

## 5. Requirements

### 5.1 The low map

| id | pat. | requirement | trace |
|---|---|---|---|
| R26-R01 | U | runarm26 shall map every region that holds guest code or code addresses below 64 MB. | M19-R01 |
| R26-R02 | U | runarm26 shall map application space from &8000 to &01C00000 (28 MB at most), the SVC stack at &01C00000 (1 MB), the system heap at &01D00000 (3 MB) and the RMA at &02100000 (15 MB). | M19 3.2 |
| R26-R03 | U | runarm26 shall use the gateways from &03F00000, which are never memory. | M19 3.2 |
| R26-R04 | U | runarm26 shall keep dynamic areas, screen memory and the shadow where runarm32 has them, above 64 MB, for data only. | M19 3.2 |
| R26-R05 | U | runarm26 shall keep its own image, stack and heap where runarm32 has them, from &10000000. | M19 3.2 |

### 5.2 Page zero

| id | pat. | requirement | trace |
|---|---|---|---|
| R26-R10 | U | runarm26 shall back the shadow with a memory file, so that the same pages can be seen at &FFFF0000 and at zero. | M19 3.2 |
| R26-R11 | X | If the shadow cannot be mapped again on its memory file, then runarm26 shall say so on standard error and exit with 1. | M19 3.2 |
| R26-R12 | O | Where the process may map page zero (it has `CAP_SYS_RAWIO`), runarm26 shall map the shadow there again, read only. | M19 3.2 |
| R26-R13 | E | When a guest load from page zero faults, runarm26 shall answer it from the shadow, with MetroGnome brought up to date first. | M19-R07 |
| R26-R14 | E | When a guest store to page zero faults, runarm26 shall write it to the shadow. | M19 3.2 |
| R26-R15 | U | runarm26 shall bring MetroGnome at &10C up to date at each SWI and at each bridge poll. | M19 3.2 |

### 5.3 The engine's 26-bit mode

| id | pat. | requirement | trace |
|---|---|---|---|
| R26-R20 | S | While the engine's `arm26` option is off, every function patch 0008 changes shall translate as it did before. | M19-R02 |
| R26-R21 | S | While `arm26` is on, the engine shall give R15 read as an operand as the PC with the PSR in bits 26 to 31 and 0 to 1. | M19 3.3 |
| R26-R22 | S | While `arm26` is on, `BL` shall store the PSR with the return address in R14. | M19 3.3 |
| R26-R23 | S | While `arm26` is on, `STM` and `STR` of R15 shall store PC + 12 with the PSR, or PC + 8 where `arm26_stored_pc_offset` is 8. | M19 3.3 |
| R26-R24 | S | While `arm26` is on, `B` and `BL` shall wrap at 64 MB. | M19 3.3 |
| R26-R25 | S | While `arm26` is on, the condition NV shall do nothing, and VFP and NEON instructions shall not be decoded. | M19 3.3 |
| R26-R26 | S | While `arm26` is on, the engine shall raise `TEQP`, `CMPP`, `CMNP`, `TSTP`, `<op>S pc` and `LDM ^` with pc to the bridge. | M19 3.3 |
| R26-R27 | S | While `arm26` is on and the mode is user, `LDM ^` and `STM ^` without pc shall be the plain transfers. | M19 3.3 |
| R26-R28 | S | While `arm26` is on, a store's base shall be written back after the store, so that a store stopped at its access can be run again whole. | M19 3.3 |
| R26-R29 | S | While `arm26` is on, the engine shall raise as unpredictable `STRB` of R15, R15 in a register-shifted operand, R15 as a base with writeback, and `LDM` with the base in the list and writeback. | M19 7 |

### 5.4 The bridge's 26-bit tasks

| id | pat. | requirement | trace |
|---|---|---|---|
| R26-R35 | U | runarm26 shall create every ARM task, the calls-only task included, with `ARM_TASK_ARM26`. | M19 3.3 |
| R26-R36 | U | The bridge shall give code it enters on such a task an R14 that is a marker below 64 MB with the PSR in it, so that `MOVS pc, lr` returns in the right mode. | M19 3.3 |
| R26-R37 | U | The bridge shall give a SWI made in a privileged mode that mode's R14. | M19 3.3 |
| R26-R38 | U | The bridge shall carry out privileged PSR writes with the banked registers. | M19 3.3 |
| R26-R39 | U | The bridge shall give error and exit handlers R15 with the PSR in their buffers. | M19 3.3 |
| R26-R40 | U | The bridge shall keep the registers of FIQ and IRQ modes, and nothing shall enter those modes. | M19 7 |
| R26-R41 | E | When a 26-bit module's SWI returns, the caller shall get back N, Z and C as they went in, unless the module changed them. | M19 3.4 |

### 5.5 Modules and the SharedCLibrary

| id | pat. | requirement | trace |
|---|---|---|---|
| R26-R45 | U | runarm26 shall load 26-bit modules into its low RMA through runarm32's module chain and enter them in SVC mode. | M19 3.4 |
| R26-R46 | E | When a SWI in the chunk &80680 is made and no loaded module answers it, runarm26 shall place the embedded `SharedCLibrary26` as a module, which relocates itself. | M19 3.4 |
| R26-R47 | X | If `SharedCLibrary26` cannot be placed, then runarm26 shall say so on standard error and not try it again in the process. | M19 3.4 |
| R26-R48 | U | runarm26 shall never load RISC OS 5.30's SharedCLibrary. | M19 3.4 |
| R26-R49 | E | When `AemuExecute COMMAND` is given in runarm26, runarm26 shall run COMMAND as it is. | M19 3.1 |
| R26-R50 | U | runarm26 shall accept `--26bit` as its first remaining argument and ignore it. | M19 5.1 |
| R26-R51 | U | A task that runarm26 starts with Wimp_StartTask or `*WimpTask` shall itself be a runarm26. | M19 3.1 |
| R26-R52 | U | A `!Run` that tests for Aemulor and runs its commands through `AemuExecute` shall run without being edited. | M19-R08 |

### 5.6 The watch for changing code

| id | pat. | requirement | trace |
|---|---|---|---|
| R26-R60 | U | runarm26 shall watch for changing code in application space and the RMA by default. | M19-R04 |
| R26-R61 | E | When `RunARM$SMC` is `off`, or the Linux variable `RUNARM_SMC` is `off`, runarm26 shall not watch. | M19 3.5 |
| R26-R62 | X | If the watch's tables cannot be allocated, then runarm26 shall run without the watch. | M19 3.5 |
| R26-R63 | E | When an instruction is translated, runarm26 shall mark its word and write-protect its page, if the page is not already protected. | M19 3.5 |
| R26-R64 | E | When ARM code stores to a protected page and touches no marked word, runarm26 shall make the store, leave the page protected, and do nothing else. | M19 3.5 |
| R26-R65 | E | When ARM code stores to a marked word, runarm26 shall remove that word's translations, stop the store at its access, and have the bridge run the instruction again by itself, which then makes the store and unmarks the word. | M19-R05 |
| R26-R66 | E | When a store crosses two pages of which one is open, runarm26 shall open the protected one and let the bridge make the store. | M19 3.5 |
| R26-R67 | E | When native code writes to a protected page, runarm26 shall open the page in its fault handler, and at the next safe point remove its translations and unmark it. | M19 3.5 |
| R26-R68 | E | When more than 256 pages are opened by native writes before a safe point, runarm26 shall settle every opened page and clear the whole translation cache. | M19 3.5 |
| R26-R69 | U | runarm26 shall clear the whole translation cache at every 512th change, in place of a range. | M19 3.5 |
| R26-R70 | E | When an OS_File load (reasons 12, 14, 16 and 255) or OS_GBPB 1 to 4 is made, runarm26 shall first open every protected page that the SWI may write, in application space and in the RMA. | M19-R06 |
| R26-R71 | E | When the slot is moved, runarm26 shall forget the watch's state for the pages whose protection was set anew. | M19 3.5 |
| R26-R72 | S | While the trace is on, runarm26 shall report at the application's end how many stores came to code pages, how many pages native writes opened, how many times code changed, whether page zero is mapped and how many page-zero loads faulted. | M19 3.5 |

### 5.7 Build

| id | pat. | requirement | trace |
|---|---|---|---|
| R26-R80 | U | `make linux` shall build `runarm26` beside `runarm32` for each target, and `make linux26` it alone. | M19 6 |
| R26-R81 | U | runarm26 shall be built over dynarmic with BOX's seven patches and then patch 0008, kept in BOX's caches under the patch's hash. | M19 6 |
| R26-R82 | U | runarm26 shall be built over a copy of BOX's `runtime/armrun` in `out/gen/arm26` with `bridge26.patch` applied, leaving BOX's tree as it is. | M19 1 |
| R26-R83 | U | runarm32 shall be built from BOX's own engine and files, without patch 0008 or `bridge26.patch`. | M19-R02 |

## 6. Interfaces

M19 5 gives the command lines and variables, and M14 5 everything shared
with runarm32.

| interface | where |
|---|---|
| `runarm26 [--trace] IMAGE \| --obey ... \| --cli-hex ...` | M19 5.1, as runarm32's |
| `RunARM$SMC` | M19 5.1 |
| the address map | M19 3.2 |
| the engine's option `UserConfig::arm26` and `arm26_stored_pc_offset` | M19 3.3 |
| `ARM_TASK_ARM26`, `ARM_GATE26_LO` | `bridge.h` after `bridge26.patch` |

## 7. Verification

The suites have the tag `arm26` in `tests/suites.tab`.

| suite | requirements |
|---|---|
| `arm26-engine` (on the Mac) | R26-R20 to R26-R29 |
| `arm26-psr` | R26-R21 to R26-R27 |
| `arm26-svc` | R26-R36 to R26-R38 |
| `arm26-smc` | R26-R60, R26-R63 to R26-R67, R26-R69 |
| `arm26-modules` | R26-R13, R26-R41, R26-R45 |
| `arm26-scl`, `arm26-scl32` | R26-R46, R26-R48 |
| `arm26-aemu` | R26-R49, R26-R52 |
| `arm26-q5` | R26-R70 (OS_File along a path) |
| `arm26-impression`, `ports-impression` (manual) | R26-R52 |

Impression is not distributed with ROSLIN. The suites that use it need a
private copy.

Tests we want:

- page zero with and without `CAP_SYS_RAWIO`: loads and stores, and
  MetroGnome moving in a loop with no SWI (R26-R12 to R26-R15);
- an OS_File load into an RMA block that shares a page with a module's
  code (R26-R70);
- `RunARM$SMC` set to `off` (R26-R61);
- a child task started from runarm26 (R26-R51).

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| R26-R70 | `on_swi()` opens only application space before an OS_File load (`smc_open(APP_BASE, slot_top - APP_BASE)`), though the RMA is watched too. libriscos's OS_File loads with `fread()` to R2 (`swix_fs.c`), and musl's `fread()` reads straight into that buffer with `readv()`, which fails with EFAULT on a protected page instead of faulting. So a file loaded into an RMA block that shares a page with translated code (a module's) fails with "could not be read". OS_GBPB 1 to 4 open R2 to R2 + R3 wherever it lies, and are right. |

### 8.1 Where M19 is out of date

- M19-R03 says runarm32 hands a process to runarm26 "only when the
  process has loaded no 32-bit ARM module". The code keeps that for a
  26-bit module (runarm32 spec R32-R187), but `AemuExecute` and a 26-bit
  AIF image hand the process over whatever it has loaded, dropping its
  modules, as M19 3.1 says. M19-R03 should be limited to RMLoad.
- 3.5 says OS_File loads open "the pages"; the code opens the slot
  (section 8 above).
- Messages and OS_ReadSysInfo 9 still name runarm32 in a runarm26
  process.

## 9. Known limitations

M19 7 and 9 list them. Those that bear on these requirements:

- Code changed by native code may run old for up to a millisecond if no
  SWI comes first (R26-R67).
- System calls other than file reads that fill a buffer on a watched page
  are not opened first (R26-R70).
- One process cannot mix 26-bit and 32-bit ARM code.
- `MOV`, `MVN` and `MUL` with a non-zero Rn field are undefined
  instructions here; an unaligned word load gives the unaligned word, not
  the rotated one; an address exception above 64 MB is not raised.
- `OS_CallAVector` and vector claimants are kept and not called, beyond
  runarm32's InsV and EventV.

## 10. Related documents

- [M19](../../../ROSLINSPEC/minor/M19-runarm26.md): the design.
- docs/ARM26.md: the account.
- [runarm32's spec](../spec.md): everything runarm26 shares.
- [M14](../../../ROSLINSPEC/minor/M14-runarm32.md): runarm32's design.
- [K04](../../../ROSLINSPEC/key/K04-libriscos-os.md): AemuExecute and RMEnsure in a native Obey file.
