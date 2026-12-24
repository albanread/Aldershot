# M32 FasterBASIC: the compiler, its runtime and workers

FasterBASIC is ROSLIN's BASIC compiler. Its goal is to be a compiler for traditional BASIC that is recognisable to users of BASIC up to the QuickBASIC era, and that includes structured programming, classes and workers. A program is compiled to machine code by LLVM each time it is run, inside the process that then runs it. The compiler and its runtime come from [BOX](../glossary.md#b)'s zfb2026 repository, written in Zig and C, and are built into a static library, `libfbllvm-box.a`. ROSLIN links that library into `fasterbasic`, a static Linux program in the application `!FasterBASIC`, which runs a program in a [task window](../glossary.md#t), in [GraphTask](../glossary.md#g) or on the [game pane](../glossary.md#g), and reaches RISC OS through [SWIs](../glossary.md#s). This document specifies the compiler, the runtime and the worker runtime as the code has them, and the parts of ROSLIN that build and host them.

## 1. Purpose

The goal of FasterBASIC is to be a BASIC compiler for traditional BASIC that is recognisable to users of BASIC up to the QuickBASIC era, and that includes structured programming, classes and workers. A program written in that manner, with `PRINT`, `INPUT`, line numbers or labels, `GOTO`, `GOSUB`, `ON ... GOTO`, `DATA` and `READ`, should compile as it stands. The same program may use the structured forms of QuickBASIC and its successors: blocks of `IF`, `SELECT CASE`, `DO` and `WHILE`, `SUB` and `FUNCTION` with local variables, `TYPE` and `CONST`, and `REPEAT ... UNTIL` from BBC BASIC. It may also use what those BASICs did not have: classes with inheritance, lists and hashmaps, and workers, which are functions that run on threads of their own and pass messages.

On ROSLIN the component exists so that such a program:

- compiles and runs from `*FasterBASIC`, from a double-click on a file of type &A75, and from the IDE;
- calls RISC OS through `SYS`, with 64-bit registers, and reads and writes memory with `BLOCK`, `PEEK` and `POKE`;
- draws its graphics and sprites where it runs: as [VDU](../glossary.md#v) codes in `!GraphTask`, or on the game pane's canvas;
- can be built by the IDE into one executable for a run target.

The book, [FasterBASIC on ROSLIN](../../ROSLINLANG/fasterbasic/README.md), is the language's manual. This document does not repeat it. It says how the code behaves, and where the book and the code differ the code is described and the difference is listed under [known limitations](#15-known-limitations).

## 2. Scope and context

Paths that start `src/zfb2026` are in the zfb2026 checkout beside ROSLIN. Other paths are relative to `src/ROSLIN`. The component covers these files:

| File | Contents |
|---|---|
| `src/zfb2026/lib/compiler/basic/token.zig`, `lexer.zig` | The tokens, the keyword table (`initKeywordMap`) and the lexer |
| `src/zfb2026/lib/compiler/basic/parser.zig`, `ast.zig` | The recursive-descent parser and the syntax tree |
| `src/zfb2026/lib/compiler/basic/semantic.zig` | The symbol table, and the checks of declarations, line numbers and `MAT` |
| `src/zfb2026/lib/compiler/basic/resolve.zig` | The type of every expression and the meaning of every name, by routine, and the refusals that rest on them (M32-R99) |
| `src/zfb2026/lib/compiler/basic/ast_optimize.zig` | The optimisations on the syntax tree: constant folding, `CONST` propagation, dead branches and others |
| `src/zfb2026/lib/compiler/basic/cfg.zig` | The control-flow graph that the code generator walks, with how each block ends (M32-R96) |
| `src/zfb2026/lib/compiler/basic/llvm_codegen.zig`, `codegen_helpers.zig`, `codegen_types.zig`, `llvm_builder.zig`, `llvm_state.zig`, `llvm_runtime.zig`, `llvm_c.zig` | The code generator, which makes LLVM IR through LLVM's C API |
| `src/zfb2026/lib/compiler/basic/compiler_llvm.zig` | The pipeline, `compile()` |
| `src/zfb2026/lib/compiler/basic/llvm_jit.zig`, `llvm_jit_mcjit.zig` | The JIT engine: ORC's LLJIT on the Mac, MCJIT in this build |
| `src/zfb2026/lib/compiler/basic/runtime/` | The runtime: `basic_runtime.c` (ends of programs, errors, cleanup), `io_ops.zig`, `terminal_io.zig`, `string_*.zig`, `array_ops.zig`, `math_ops.zig`, `list_ops.zig`, `hashmap_runtime.c`, `class_runtime.zig`, `own.zig` (the memory manager), `graphics_audio_stubs.c` and others |
| `src/zfb2026/lib/compiler/basic/runtime/basic_worker_bridge.c`, `messaging.zig`, `marshalling.zig` | The worker runtime: threads, futures, queues, messages, `CANCEL`, and the timers |
| `src/zfb2026/box/fbc_box.h`, `fbc_box.zig` | The library's C interface and its entry point `fbc_box_run()` |
| `src/zfb2026/box/box_stdio.c`, `box_stdio.h` | The standard streams over the host's hooks, and `SHELL` |
| `src/zfb2026/box/riscos_box.c` | `SYS`, `BLOCK`, `PEEK`, `POKE`, `fbc_box_stop()`, `fbc_box_recover()` and `fbc_box_end_run()` |
| `src/zfb2026/box/gfx_box.c`, `gfx_stub_names.h` | The graphics and sprite statements, as calls of the host's `gfx` hook |
| `src/zfb2026/box/build.sh`, `mksymtab.sh`, `exports.txt`, `static_dl.c`, `cli_main.c` | The library's build, the JIT's symbol table, the names the library exports, and BOX's test program |
| `src/zfb2026/box/app/!FasterBASIC` | BOX's application directory: `!Sprites`, `!Help` and `Examples` |
| `apps/langs/fasterbasic.c` | ROSLIN's host program `fasterbasic` |
| `apps/langs/langhost.c`, `lh_gfx.c`, `lh_gamepane.c`, `bundle.h` | The hooks shared by the compiled languages, specified in [the language runtimes](M08-languages.md#38-the-compiled-languages) |
| `apps/langs/FasterBASIC/!Boot,feb`, `!Run,feb`, `Examples/` | ROSLIN's `!Boot` and `!Run`, and ROSLIN's own examples |
| `apps/langs/langs.mk`, `tools/langlibs.sh`, `tools/langlibs.pin` | How the library and the program are built |
| `apps/ide/ide.cpp` (the `fasterbasic` row, `fb_kw`, `fb_help`) | FasterBASIC's part of [the languages' IDE](M09-dev-tools.md#318-the-languages-ide) |

Several terms recur in this document:

- **The compiler** is `lib/compiler/basic` without its `runtime` folder. `src/zfb2026/compiler/basic` is an older copy that the build does not read (`design/BOX_PORT.md`, section 1).
- **The runtime** is the Zig and C of `lib/compiler/basic/runtime` and the C of `src/zfb2026/box`, which the generated code calls by name.
- **The worker runtime** is the part of the runtime that runs workers: `basic_worker_bridge.c` and `messaging.zig`.
- **The library** is `libfbllvm-box.a`, the compiler and the runtime in one object.
- **The host** is the program that links the library and gives it its hooks. On ROSLIN it is `fasterbasic`.
- **The hooks** are `struct fbc_box_hooks` in `fbc_box.h`: `write`, `read`, `swi`, `swi_number`, `block_alloc`, `block_free`, `mem_ok`, `swi64` and `gfx`.
- **A future** is the handle that `SPAWN` gives: the address of the worker's `BasicWorkerContext`.
- **A message** is a `MessageBlob` (`messaging.zig`): a tag that says its type, and a copy of its value.
- **Counted** values are strings, `TYPE` values, arrays, objects, lists and hashmaps: each has a count of the places that hold it, and goes when the last lets go (`own.zig`; the whole rule is `src/zfb2026/docs/OWNERSHIP.md`).
- **A timer** is an `AFTER` or `EVERY` statement: one message, or a message repeated, sent to a queue after a time.

Other terms, such as [SWI](../glossary.md#s), [X bit](../glossary.md#x), [SYS](../glossary.md#s), [VDU](../glossary.md#v), [Declaritive](../glossary.md#d), [musl](../glossary.md#m), [zig](../glossary.md#z) and [file type](../glossary.md#f), are defined in the glossary.

```mermaid
flowchart TD
    Src["source, type &A75"]
    Host["fasterbasic: apps/langs/fasterbasic.c"]
    Run["fbc_box_run: box/fbc_box.zig"]
    Lex["lexer and parser"]
    Sem["semantic analysis"]
    Opt["AST optimiser and CFG"]
    Gen["LLVM code generator"]
    Jit["LLVM passes and MCJIT"]
    Prog["the program's machine code"]
    RT["runtime: strings, arrays, classes, ownership, workers"]
    Box["box: SYS, PEEK, POKE, streams, gfx"]
    LH["langhost: lh_write, lh_swi64, lh_gfx"]
    Lib["libriscos: SWIs, VDU, game pane"]
    Src --> Host
    Host --> Run
    Run --> Lex --> Sem --> Opt --> Gen --> Jit --> Prog
    Prog --> RT
    Prog --> Box
    Box -- "hooks" --> LH
    LH --> Lib
```

[The language runtimes](M08-languages.md) describe the run of a compiled language's program, bundles and the run targets. [The development tools](M09-dev-tools.md) describe the IDE. This document describes what is FasterBASIC's own.

## 3. Responsibilities

The component:

- reads a FasterBASIC program, with or without line numbers, and reports each error with its line, its column and its phase;
- checks the program's types, scopes and declarations, and keeps a worker from reaching what other threads hold;
- makes LLVM IR for the program, optimises it, and makes machine code for the processor it runs on, in the same process;
- refuses a program whose code calls a routine the runtime of this build does not have, naming the routine;
- runs the program's `main`, and ends it on `END`, on a run-time error or on a fault without ending the host before it can report;
- provides the runtime: numbers, strings, arrays, user-defined types, classes, lists, hashmaps, `DATA`, errors and memory;
- provides workers: threads started by `SPAWN`, futures, `AWAIT`, `READY`, two queues of messages for each worker, `MATCH RECEIVE` and `CANCEL`;
- turns `SYS`, `BLOCK`, `PEEK`, `POKE` and `SHELL` into calls of the host's SWI and memory hooks;
- turns each graphics and sprite statement into one call of the host's `gfx` hook;
- builds as a static library for `aarch64` and `x86_64` Linux, which ROSLIN links into `fasterbasic`;
- gives `!FasterBASIC` its file type, its run and edit actions and its IDE.

## 4. Requirements

Each requirement is written in EARS (the conventions are in `tools/spec.md`, section 3.1) and traces to a [high-level requirement](../01-high-level-design.md#3-design-requirements) or to another component's requirement where one applies. Requirements M32-R47 to M32-R54 and M32-R87 to M32-R90 are for the timers' decided behaviour, which `AFTER`, `EVERY` and `TIMER STOP` reach (see [known limitations](#15-known-limitations)). Requirements M32-R61 to M32-R64 are for a run-time error in a worker. Requirements M32-R91 to M32-R95 are for `END` in a block, in a procedure, in a worker and in a destructor. Requirements M32-R96 and M32-R97 are for a method's body made through the CFG, and for the maps the code generator keeps by the number of a block. Requirement M32-R98 is for the parameters of a method and of a constructor.

| Id | Requirement | Traces to |
|---|---|---|
| M32-R01 | The compiler shall take a program through the lexer, the parser, the semantic analyser, the AST optimiser, the control-flow graph, the code generator, LLVM's verifier, LLVM's passes and MCJIT, in that order, and shall make no code for a program that one of the first three refused (`compile()`). | |
| M32-R02 | The lexer shall read a keyword in any case, and shall read a keyword followed at once by a type suffix (`%`, `#`, `!`, `&`, `@`, `^` or `$`) as a name with that suffix (`scanIdentifierOrKeyword()`). | |
| M32-R03 | The parser shall accept lines with and without line numbers, and shall number each line without one from 1000 in steps of 10 (`auto_line_number`). | |
| M32-R04 | If the lexer, the parser or the semantic analyser reports an error, then `fbc_box_run()` shall print each as `Error at line L, column C (PHASE): MESSAGE`, return -1, and run nothing. | |
| M32-R05 | `fbc_box_run()` shall print each warning of the semantic analyser as `Warning at line L, column C: MESSAGE`, and a warning alone shall not stop the program from compiling. | |
| M32-R06 | If a `WORKER` uses a global variable, `SHARED`, `GLOBAL`, `INPUT`, `OPEN`, `CLOSE`, a graphics, sprite or sound statement, `SYS`, `POKE`, `SPAWN`, `CANCEL` or a nested `WORKER`, then the semantic analyser shall refuse the program with the message `validateWorkerStatement()` gives for it. | |
| M32-R07 | If `PARENT` or `CANCELLED(PARENT)` is used outside a `WORKER`, then the semantic analyser shall refuse the program (`validateExpression()`). | |
| M32-R08 | The compiler shall run LLVM's `default<On>` pass pipeline with n the level that `-O0` to `-O3` gives, and level 2 when none is given (`fbc_box_run()`, `FBC_OPT`). | |
| M32-R09 | If the generated module calls a function or uses a variable that the JIT's symbol table does not hold, then the compiler shall make no code and `fbc_box_run()` shall print `Error: the box's runtime has no NAME` (`LLVMJit.addModule()` in `llvm_jit_mcjit.zig`, `fbllvm_missing`). | HLD-R04 |
| M32-R10 | The JIT's symbol table shall hold every function and variable that the runtime's objects define, and the C library functions that `box/mksymtab.sh` names, and no other name. | |
| M32-R11 | The compiler shall make the program's machine code in its own process with MCJIT, in LLVM's large code model, for the processor it runs on (`llvm_jit_mcjit.zig`). | HLD-R01 |
| M32-R12 | The code generator shall give a numeric literal whose value is whole and less than 2^53 in size the type of an integer, and any other numeric literal the type of a double (`emitNumber()`). | |
| M32-R13 | The code generator's statement switch (`emitStatement()`) shall name every statement node the parser makes, except those that the book's appendix "What this build provides" lists as doing nothing. | |
| M32-R14 | `fasterbasic` shall take `[-c] [-t] [-O0..3] FILE [ARGUMENTS]`, and shall give the program FILE and its arguments, at most 64 in all, as its `argv` (`main()` in `fasterbasic.c`, `fbc_box_run()`). | |
| M32-R15 | With `-c`, `fbc_box_run()` shall compile the program and return 0 without running it. With `-t`, it shall print `Compiled N lines in T ms (LLVM On: IR T, passes T, code T)`. | |
| M32-R16 | When the program ends, `fasterbasic` shall exit with the program's exit code ANDed with 255, or with status 1 and a message for the results -1 to -4 of `fbc_box_run()`. | M08-R17 |
| M32-R17 | The runtime shall end a program by a jump back to `basic_jit_exec()` (`basic_exit()`), and never by `exit()`, while `basic_jit_exec()` is running it. The jump buffers and the error state shall be each thread's own. | HLD-R04 |
| M32-R18 | The runtime shall write what the program prints, the compiler's messages and the runtime's errors through the host's `write` hook, in the order they are made: standard output line-buffered and flushed before each SWI, the error stream unbuffered (`box_stdio.c`, `call()` in `riscos_box.c`). | |
| M32-R19 | When the program reads a line (`INPUT`, `LINE INPUT`), the runtime shall flush its output and read the line through the host's `read` hook, keeping at most 1023 characters (`cookie_read()`). | |
| M32-R20 | `SYS` shall call the X form of the SWI through the host's `swi64` hook, with R0 to R7 as whole 64-bit values, and shall give back R0 to R7 as whole 64-bit values (`call()`, `fb_sys_out()` in `riscos_box.c`). | HLD-R14 |
| M32-R21 | A string given to `SYS` shall be passed as a zero-terminated copy of its characters as Latin-1, with `?` for a character above 255, in a block that is freed when the SWI returns (`fb_sys_arg_str()`, `string_bytes()`). | HLD-R14 |
| M32-R22 | If a SWI called by `SYS` without the X bit returns an error, then the runtime shall raise it: with no handler, it shall print `MESSAGE (error &N) at line L` and end the program with status 1 (`run_error()`). | |
| M32-R23 | If a SWI called by `SYS` with the X bit returns an error, then the runtime shall set V in the flags, leave the error block's address in R0, and continue (`call()`, `lh_swi64()`). | HLD-R14 |
| M32-R24 | If `SYS` names a SWI that `lh_swi_number()` does not know, then the runtime shall raise error &1E6 `SWI name not known: NAME`. | |
| M32-R25 | The variable after `;` in `SYS` shall receive V as bit 0, and 0 in bits 1 to 3 (`lh_swi64()`). | |
| M32-R26 | If `PEEK`, `PEEKW`, `PEEK$`, `POKE` or `POKEW` names memory that is not mapped in the process (`lh_mem_ok()`), then the runtime shall end the program with `PEEK of memory a program cannot read` or `POKE of memory a program cannot write`. | |
| M32-R27 | `BLOCK(n)` shall give the address of n bytes set to zero, for n from 1 to 16777216, at most 256 blocks in a run, and `fbc_box_end_run()` shall free them all when the run ends. | |
| M32-R28 | `SHELL` shall run its command through OS_CLI on the 64-bit SWI hook, and give 0 when the command ran and 1, with the error printed, when it failed (`fbbox_system()`). | |
| M32-R29 | Each graphics or sprite statement shall be one call of the host's `gfx` hook, with an `FBC_GFX_` operation, its numbers in an array, and its text as Latin-1 bytes or none (`call()` in `gfx_box.c`). | |
| M32-R30 | `fasterbasic`'s `gfx` hook shall be `lh_gfx()`, whose operation numbers are FasterBASIC's: a `_Static_assert` in `fasterbasic.c` shall fail the build when they differ. | |
| M32-R31 | If a run-time error is raised and no handler is set, then the runtime shall print `Unhandled exception at line N: MESSAGE (error code E)`, or `Assertion failed at line N: TEXT` for a failed `ASSERT` with a message, and end the program with status 1 (`basic_throw()`). | |
| M32-R32 | When `SPAWN` runs, the worker runtime shall make a context, copy each argument into it as 64 bits (an integer as a double, a string or other pointer by its bits), make the worker's two queues, start a thread that runs the worker, and give the context's address as the future (`basic_worker_create()`, `basic_worker_set_arg()`, `basic_worker_start()`). | HLD-R01 |
| M32-R33 | When `AWAIT` runs, the worker runtime shall wait until the worker has returned and, unless the worker stopped on a run-time error (M32-R62), give its result as a double, then close and free both queues and the context (`basic_worker_await_double()`). | |
| M32-R34 | `READY` shall give 1 when the worker has returned and 0 when it has not, without waiting (`basic_worker_ready()`). | |
| M32-R35 | `SEND` shall send a copy of the value with the type the code generator gives it: an integer as `MSG_INTEGER` (its low 32 bits), a string as `MSG_STRING` (a deep copy), a variable of a user-defined type as `MSG_UDT` with its type's number and copies of its string fields, and any other value as `MSG_DOUBLE` (`emitSend()`). | |
| M32-R36 | Each worker shall have two queues of 256 messages, one from the program to the worker and one from the worker to the program (`MSG_QUEUE_CAPACITY`). | |
| M32-R37 | While a queue holds 256 messages, `SEND` to it shall wait, and shall look every 100 ms whether the queue has been closed; if it has, the message shall be freed and not sent (`msg_queue_push()`). | |
| M32-R38 | While a queue is empty and open, `RECEIVE` and `MATCH RECEIVE` from it shall wait (`msg_queue_pop()`, `basic_worker_pop_message()`). | |
| M32-R39 | A plain `RECEIVE` shall take the next message as a `DOUBLE` (`basic_worker_receive_from_worker()`, `basic_worker_receive_from_parent()`). | |
| M32-R40 | If a plain `RECEIVE` takes a message whose tag is not `MSG_DOUBLE`, then the worker runtime shall free the message and raise run-time error 13, `Type mismatch`: in a worker M32-R61 applies, and in the program M32-R31 does (`take_double()`). A cancel signal is not such a message: a plain `RECEIVE` that takes one shall free it and give 0. | |
| M32-R41 | When `MATCH RECEIVE` runs, the code shall take the next message (`basic_worker_pop_message()`) and run the first arm whose type matches the message's tag, with the arm's variable set to the message, or the `CASE ELSE` arm when none matches (`emitMatchReceiveInit()`). | |
| M32-R42 | `HASMESSAGE` shall give 1 when a message is waiting on the queue it names and 0 when none is, without waiting (`basic_worker_hasmessage_from_worker()`, `basic_worker_hasmessage_from_parent()`). In the program, where none is because the worker stopped on a run-time error, M32-R62 applies. | |
| M32-R43 | When `CANCEL` runs, the worker runtime shall set the cancel flag of the worker's inbound queue and put a cancel signal on that queue, and shall not stop the worker's thread (`msg_cancel()`). | |
| M32-R44 | `CANCELLED(PARENT)` shall give 1 once the program has cancelled the worker and 0 before, without waiting (`msg_is_cancelled()`). | |
| M32-R45 | The parser shall read `AFTER D [MS\|SECS\|MINUTES\|FRAMES] SEND H, M`, `EVERY D [unit] SEND H, M`, `TIMER STOP N` and `TIMER STOP ALL`, and shall take a duration without a unit as milliseconds (`parseAfterStatement()`, `parseEveryStatement()`, `parseTimerStatement()`, `parseTimeUnit()`). | |
| M32-R46 | A timer's message shall be copied when the `AFTER` or `EVERY` statement runs, and each sending of an `EVERY` shall send a new copy of it (`timer_after_send()`, `timer_every_send()`, `blobClone()`). | |
| M32-R47 | Where timers are included, the compiler shall compile `AFTER`, `EVERY` and `TIMER STOP` into calls of the runtime's timers, and the code generator shall not drop them. | M32-R13 |
| M32-R48 | Where timers are included, a frame shall be a sixtieth of a second by the runtime's monotonic clock, without a graphics screen, so that `EVERY 1 FRAMES SEND PARENT, 1.0` runs as written: the compiler shall give the duration and its unit to the runtime's `timer_duration_us()`, which turns them into microseconds, exactly for `MS`, `SECS` and `MINUTES` and to the nearest microsecond for `FRAMES`. | M32-R45 |
| M32-R49 | Where timers are included, a timer shall wake the program only through a worker: a timer started in a worker sends to `PARENT`, and the program receives the message on that worker's future. | |
| M32-R50 | Where timers are included, `TIMER STOP N` shall stop the Nth timer started by whoever runs it, counting from one: the program and each worker shall number their own timers, in the order they started them, and shall not use a number again while they live. `TIMER STOP N` for a number that was never given shall stop nothing, and `TIMER STOP ALL` shall stop every timer. | |
| M32-R51 | Where timers are included, if `TIMER STOP` names a one-shot `AFTER` that has not sent its message, then the runtime shall stop it at once, and it shall send nothing. | |
| M32-R52 | Where timers are included, when the program ends, the runtime shall stop every timer that has not finished without waiting for it to send. | |
| M32-R53 | Where timers are included, when `CANCEL` runs, the runtime shall stop every timer that the cancelled worker started. | |
| M32-R54 | Where timers are included, no timer shall send to a queue after `AWAIT` has freed it. | |
| M32-R55 | `box/build.sh` shall build `libfbllvm-box.a` with zig 0.15 for `aarch64-linux-musl` or `x86_64-linux-musl` from `lib/compiler/basic` alone, against LLVM 22's static libraries with MCJIT, and shall refuse to build with another zig or without MCJIT. | HLD-R27 |
| M32-R56 | The library shall make every symbol local except the names in `box/exports.txt`, and shall rename the runtime's `printf`, `putchar`, `puts`, `getchar` and `system` to `box_stdio.c`'s `fbbox_` functions. | |
| M32-R57 | `tools/langlibs.sh` shall build the library from the commit `tools/langlibs.pin` names for zfb2026, and, in the one tree (`ROSLINSRC` set), shall refuse a tree whose imported zfb2026 is another commit. | HLD-R27 |
| M32-R58 | `!FasterBASIC`'s `!Boot` shall set `FasterBASIC$Dir`, `Alias$FasterBASIC`, `File$Type_A75` to `FBasic`, a run action that runs the file in a task window named `FasterBASIC`, and an edit action that opens it in the IDE. | M08-R03, HLD-R26 |
| M32-R59 | `!FasterBASIC`'s `!Run` shall start the IDE with `-lang fasterbasic` and any file it was given. | |
| M32-R60 | The IDE shall place the caret at the line and the column that a FasterBASIC error names (`error_col()`, `error_at()`), and shall give F1's help for a FasterBASIC keyword from `fb_help`. | |
| M32-R61 | If a run-time error stops a worker, then the worker's thread shall end the worker there, on its own stack, keep the error's number and its message in the worker's context, mark the worker done and close its two queues, and shall print nothing (`basic_thread_run()`, `basic_worker_thread_entry()`). | |
| M32-R62 | Where the program waits for a worker that stopped on a run-time error, at `AWAIT`, a plain `RECEIVE`, `MATCH RECEIVE` or `HASMESSAGE`, then the program shall stop with that error: it shall print the message the worker's thread kept and end with status 1 (`raise_failed()`). | |
| M32-R63 | When the program ends, the runtime shall cancel each worker the program never awaited, close its queues and wait up to 200 ms in all for them to return; it shall stop the program with the error of one that stopped on a run-time error; and it shall leave a worker still running to the process's end (`basic_workers_end()`, `basic_workers_stop()`). | |
| M32-R64 | The code generator shall call `basic_workers_end()` before `own_end()` at each of the program's three exits from `main`: its natural end, a `RETURN` at the top level and `END` at the top level (`emitWorkersEnd()`). | M32-R63 |
| M32-R65 | If an element of an array is read, or a `LET` stores into one, where no `DIM` in the program dimensioned that array, it is not an array or a `BYREF` parameter of the `SUB` or `FUNCTION` being checked, and it is not a `LIST` or a `HASHMAP`, then the semantic analyser shall refuse the program with `Array 'NAME' is not dimensioned` at the element's line and column (`checkArrayDeclared()`). | M32-R04 |
| M32-R66 | Every statement that stores a value (`LET`, `INC`, `DEC`, `SWAP`, `READ`, `INPUT`, `DELETE`, `MID$` and a slice) shall find its place by one routine, `placeOf()`, for a variable, an element, a field, and an element or a field of those at any depth. `MID$(s$, p, n) = text` shall write over at most `n` characters and keep the string's length; `s$(p TO n) = text` shall replace the `n` characters from `p` by all of the text. | M32-R09 |
| M32-R67 | When `INPUT` names a variable, the code generator shall read by the variable's type: the type of its place where the program has given it one, else the type its suffix gives, and for a name with neither a `DOUBLE`, the type of a name without a suffix; an integer shall be read with `basic_input_int()`, which gives 32 bits and is extended to the compiler's 64, a real one with `basic_input_double()` and a string with `basic_input_string()` (`emitInput()`). `LINE INPUT` shall read a string. | M32-R19 |
| M32-R68 | Where `KEYS` or `HASKEY` is called as a function (`KEYS(map)`, `HASKEY(map, key$)`) or as a method (`map.KEYS()`, `map.HASKEY(key$)`) and its object is not a `HASHMAP`, the semantic analyser shall refuse the program with `KEYS needs a HASHMAP: 'NAME' is not one`, or the same with `HASKEY`, at the call's line and column, naming the object where it is a variable; a member whose type the analyser does not tell shall not be refused; a parameter declared `AS HASHMAP` is a `HASHMAP` to the analyser (`checkMapFunction()`, `hashmapParameterType()`). | M32-R04 |
| M32-R69 | When `GPOKE` or `GPEEK` is given a base of 0, which is `GBASE`'s answer when the buffers are not there, the code generator shall stop the program with the run-time error `GPOKE's base is 0: no buffer is there`, or the same with `GPEEK`, before the byte is stored to or read from (`emitGfxBaseCheck()`). | M32-R26 |
| M32-R70 | When `KBFLUSH`, or `KBCLEAR`, finds the input at its end, the runtime shall return from it at once: a read that gives 0 ends its draining of the input (`basic_kbflush()`). Until this it turned for ever where `poll()` went on reporting the end of the input as input, and a program with nothing more to read never returned. | M32-R19 |
| M32-R71 | The parser shall accept a block `IF`, a `MATCH`, a `TRY` and a `WHILE`...`WEND` as the last statement of a `WORKER`, of a `CASE` or `WHEN` arm and of a `TRY` or `CATCH` branch, as elsewhere: after such a block, whose parser takes the end of line after its closing word, `parseProgramLine()` shall end its line at `END WORKER`, `CASE`, `WHEN`, `CATCH` or `FINALLY` and leave the word to the enclosing construct's loop. Until this the word went to `parseStatement()` and was read as a variable's name, so the program did not compile, with `Expected '=' in assignment`. | M32-R03 |
| M32-R72 | The parser shall end a `WHILE`...`WEND`, a `REPEAT`...`UNTIL` and a `DO`...`LOOP` at a closing line that carries a line number, as it ends a `FOR`...`NEXT` at a numbered `NEXT` line: the loop's body loop shall skip the line number before its closing word (`skipLineNumberBefore()`). Until this the body loop gave the numbered line to `parseProgramLine()`, which took the word as a statement of the loop's body, one that makes nothing; the loop had no end and took all that followed into its body, with no error. | M32-R03 |
| M32-R73 | The parser shall take a line number at the start of any line of a class's body, as `parseProgramLine()` takes one: before a field, a `CONSTRUCTOR`, `DESTRUCTOR` or `METHOD` line, a line of its body, and `END CONSTRUCTOR`, `END METHOD`, `END DESTRUCTOR` or `END CLASS` (`parseClassDeclaration()`, `parseMethodDeclaration()`, `parseConstructorDeclaration()`, `parseDestructorDeclaration()`). Until this the class's loop took a numbered line for a token it did not know and skipped the whole line, so a field was lost in silence, and `END CLASS` with it, and the loop went on past the class; and the loops of a method, a constructor and a destructor gave the numbered line to `parseProgramLine()`, which read `END` as the program's end and the word after it as a variable's name. | M32-R03 |
| M32-R74 | The parser shall take a line number at the start of any line of a `WITH` block, `END WITH` included, in both its forms: after `WITH target` (`parseWithStatement()`) and after `DIM name AS type WITH` (`parseDimStatement()`), as `parseProgramLine()` takes one. Until this each loop looked for `END WITH` or for a line beginning with a dot and gave any other line to `parseStatement()`, which refuses a line number, so the program did not compile: `Unexpected token at start of statement`. | M32-R03 |
| M32-R75 | The parser shall take a line number at the start of any line of a `MATCH TYPE` block and of a `MATCH RECEIVE` block, `END MATCH` included: in the loop of the block, in that of a `CASE` arm's body and in that of `CASE ELSE`'s body (`parseMatchTypeStatement()`, `parseMatchReceiveStatement()`), as `parseProgramLine()` takes one. Until this each loop of a body gave a numbered line to `parseStatement()`, which refuses a line number, so the program did not compile: `Unexpected token at start of statement`; the loop of the block itself already stepped over the number, as content it did not expect. | M32-R03 |
| M32-R76 | The code generator shall keep the state of a `MATCH RECEIVE`, which it holds by the index of the block that tests the first arm (`match_receive_contexts` and the maps beside it), to the function it is in: when it generates a function inside another's generation, the outer function's maps shall be put by with the rest of its state and put back after, and the inner function's dropped (`saveState()`, `restoreState()`). Until this the outer function's were emptied and never put back, and the inner function's stayed: after a worker with `MATCH RECEIVE`, a `SELECT CASE` of the program whose block before its first test had the index of one of the worker's test blocks was emitted as that worker's `MATCH RECEIVE`, with the worker's values, and LLVM's verifier refused the module: `Referring to an instruction in another function`. | M32-R41 |
| M32-R77 | The control-flow graph shall begin a block at each line of the program that began with a number of its own, when the block it is in is the entry block or already holds statements, and shall map the number to that block (`buildFromProgram()`). A line without a number of its own, which is given 1000, 1010 and so on, shall not begin one, so that a program without numbers is made as before. Until this a jump to a numbered line went to the start of the block that held the line, which could begin with the lines above it, and a jump to a line of the entry block failed LLVM's verification: `Entry block to function must not have predecessors`. | M32-R03 |
| M32-R78 | The control-flow graph shall give the arm of `IF condition THEN line` one edge, a jump to the block of that line, made at once or left with the pending jumps when the line is further on, and no fall to the block after the `IF` (`processIfStatement()`). Until this the arm had the fall only, and the program went on at the next line when the condition was true. | M32-R03 |
| M32-R79 | The parser shall put each target of `ON expression GOTO` and of `ON expression GOSUB`, a label or a line number, in the three lists that the CFG builder reads (`labels`, `line_numbers`, `is_label_list`; `parseOnStatement()`), and the CFG shall leave every target with the pending jumps, so that the edges from the statement's block to its targets are made in the order of the targets (`processOnGoto()`, `processOnGosub()`): the generator reads them in that order. A value that names no target, 0 or one past the last, goes on at the statement after the `ON`, as the book says. Until this the two lists were empty, no target was found and the statement fell through to the next line; and once they were filled, an edge to a line before the statement was made at once and came before those to lines after it, so with one target of each kind the two were swapped. | M32-R03 |
| M32-R80 | The semantic analyser shall refuse a program in which a jump by number names a number that no line of the program's own has at the top of the program: in `GOTO`, in `GOSUB`, in `IF ... THEN line` and in each target of `ON ... GOTO` and of `ON ... GOSUB` (`checkLineNumberTarget()`). A number that no line has shall be refused with the book's words for a target that does not exist, `Undefined label in GOTO` or `Undefined label in GOSUB`; a line of that number inside a block statement, or one that closes a block, with a message that says so and that the line cannot be a target, and not that the line is missing. The labels among the targets of `ON` shall be defined, as those of `GOTO` and `GOSUB` are (`checkOnTargets()`). The parser shall give the numbers of the lines inside a block that began with a number of their own, and which of them close a block (`Program.inner_numbered_lines`); the symbol table's `line_numbers` shall hold the lines that a jump may name. Until this the program compiled, and ended where the jump was, without an error. | M32-R03 |
| M32-R81 | The control-flow graph and the code generator shall take a line's number for the number of a target only when the line has a number of its own: the graph's map of line numbers shall hold the lines that a jump may name (`buildFromProgram()`), and the generator's table of RESTORE points the lines of DATA among them (the pre-scan for DATA). A line without one is given a number by the parser, from 1000 in steps of 10, when it has statements, and that number names no line (language/01 :29). Until this both held every line's number, the first line with a number winning, so the number given to a line without one was a target: a jump, or a `RESTORE`, to a number went to the first line that had it, given or written, before the line written with it; and when that line lay in the entry block, the jump went there and the program did not compile (LLVM's verifier: `Entry block to function must not have predecessors`). The semantic analyser kept the written lines only since M32-R80. | M32-R03 |
| M32-R82 | A line written 0 shall be a target as a line with any other number is (language/01 :29 gives 0 no special place): the graph's map of line numbers shall hold it (`buildFromProgram()`); a target 0 of `ON ... GOTO` and of `ON ... GOSUB` shall have its own edge, in the order of the targets (`processOnGoto()`, `processOnGosub()`); `RESTORE 0` shall go to the first value at or after the line written 0, and a `RESTORE` without a number to the first value (`RestoreStmt.is_line`, the pre-scan for DATA, `emitRestore()`); and the semantic analyser shall refuse a target 0 that no line has as it refuses any other (`checkOnTargets()`). Until this the graph left the number 0 out of its map, so `GOTO 0`, `GOSUB 0` and `IF ... THEN 0` to a line written 0 ended the program in silence; a target 0 of an `ON` was left out, and the targets after it took its place, so `ON 1 GOTO 0, 30` went to line 30; `RESTORE 0` was taken for a `RESTORE` without a number; and `ON ... GOTO 0, 30` with no line 0 was not refused. | M32-R80, M32-R81 |
| M32-R83 | The semantic analyser shall refuse a `RESTORE` whose place does not exist, as it refuses a jump whose target does not (M32-R80): by number, a number that no line of the program's own has, at the top of the program or inside a block, as `DATA` is not run; by label, a label that no line defines (`validateStatement()`, `checkRestoreLineNumber()`). Each shall be refused with `Undefined label in RESTORE`, at the statement's line and column. Until this the code generator took such a `RESTORE` for one without a number, and nothing was said: the pointer went to the first value (`emitRestore()`). | M32-R80 |
| M32-R84 | The semantic analyser shall refuse a program in which two lines of the program's own, at the top of the program, are written with one number: each line after the first shall be refused, at that line, with `Line N is written more than once: the first is at line F`, where `F` is the place of the first in the program's text (`pass1CollectDeclarations()`). A line inside a block statement is not counted. Until this the program compiled, ran the lines in the order of the file, and a jump, or a `RESTORE`, to the number went to the first. | M32-R80, M32-R81 |
| M32-R85 | The code generator's pre-scan for DATA shall walk the statements of every block in a line of the program, in the order in which they are written, and collect each `DATA` it meets: in the arms of an `IF`, taken or not, in the clauses of a `SELECT CASE` and of a `MATCH`, in a `FOR`, a `WHILE`, a `REPEAT`, a `DO`, a `TRY` with each of its parts, a `WITH` and the `WITH` of a `DIM`, and after the `THEN` of a one-line `IF` (`scanData()`), as the book says the compiler collects the values of every `DATA` statement, wherever they are (language/13 :7, :9). Until this a line's own statements were walked alone, and `DATA` inside a block was left out of the table: a `READ` took a later value, or ran past the end and stopped with `OUT OF DATA`. The bodies of a `FUNCTION`, a `SUB`, a `WORKER` and a `CLASS` are not walked: the book says nothing of `DATA` there, and whether it is to be collected is not decided (section 15). | M32-R01 |
| M32-R86 | A `RESTORE` shall go to the first value at or after its place in the program (language/13 :69). By line number, the place of the line written with that number is its line in the file, at the top of the program or inside a block: the parser shall give the file's line of each line inside a block (`InnerNumberedLine.file_line`). By label, it is the first `DATA` after the label, and several labels in a row have the one place (`noteRestoreLine()`, `noteRestoreLabel()`). With no `DATA` after the place, the pointer shall go past the last value, and the next `READ` shall stop the program with `OUT OF DATA` (language/13 :55). Until this the generator looked for a `DATA` statement of the line itself and took a line without one for a `RESTORE` without a number, so the pointer went to the first value; a line inside a block had no place; and a label with no `DATA` after it went to the first value. | M32-R83, M32-R85 |
| M32-R87 | Where timers are included, an `EVERY` shall keep to its own times: each tick shall be due at a whole multiple of its interval from its start, and not one interval after the last sending. When it has fallen behind it shall send no burst to catch up: it sends one message, and its next tick is the first time that is due. | M32-R48 |
| M32-R88 | Where timers are included, a tick of an `EVERY` that finds its queue full shall be skipped, so that a timer nobody reads can be stopped; and an `AFTER` whose queue is full shall wait for room until there is room, the queue is closed or the timer is stopped, and then its message shall be freed. `SEND` shall wait for room as before (`timerPush()`, M32-R37). | M32-R37 |
| M32-R89 | Where timers are included, when a worker returns, the runtime shall stop every timer that the worker started, before the worker is marked done, and none of them shall send after that. A worker that would have its timers send shall wait for them before it returns. | M32-R53 |
| M32-R90 | Where timers are included, the runtime's timers shall take a duration in microseconds, which the runtime's `timer_duration_us()` shall give from the duration as the program writes it, a `DOUBLE` and its unit, rounded once to the nearest microsecond; what is not a number, is below 0 or does not fit shall give -2. `AFTER 0 ... SEND` shall send at once. An `AFTER` whose delay gives -2 and an `EVERY` whose interval gives -2 or 0 shall be refused: the runtime shall free the message, and the program shall stop with run-time error 5, `Illegal function call`. When the runtime gives -1, for no free place or no thread, the program shall stop with the message `no room for a timer`. A duration whose type is not a number, as a string is, shall stop the program at the statement with run-time error 13, `Type mismatch`: the code generator shall look at its type and shall not give its bits to `timer_duration_us()`. | M32-R45 |
| M32-R91 | An `END` alone shall be a statement of the arm of a `MATCH TYPE`, a `MATCH RECEIVE` or a `SELECT CASE` block in which it stands, and it shall end the program when that arm runs: the parser shall tell it from the block's own end by what comes after it (`blockEnd()`), and an `END` with another word after it, or the `END` of another block, in an arm shall be refused at the `END`. Until this any `END` ended the arm and the block there. | M32-R16 |
| M32-R92 | An `END` alone shall be a statement of the body of a `SUB`, of a `FUNCTION`, of a `METHOD` and of a `CONSTRUCTOR`, with a line number before it or without, and shall end the program when it runs: the code generator shall call `basic_end_program()` there, as one call, and shall end the block as unreachable, so that the statements after it compile and never run. Until this any `END` ended the body there, and in a procedure the generator shut SAMM down and returned from the procedure. | M32-R16, M32-R17 |
| M32-R93 | The parser shall refuse `END` in the body of a `WORKER`, wherever it stands, with `END cannot be used in a WORKER: use RETURN`, at the `END` (`end_refused`, `parseEndStatement()`). A worker may still call a procedure that has one: on a worker's thread `basic_end_program()` shall make it a run-time error of that worker, `Runtime error: END cannot be used in a worker`, by the road of any error in a worker (M32-R62). | M32-R62 |
| M32-R94 | The parser shall refuse `END` in the body of a `DESTRUCTOR` with `END cannot be used in a DESTRUCTOR`, at the `END`. A destructor may still call a procedure that has one: `basic_end_program()` shall ask whether its thread is the program's (`basic_on_program_thread()`). In a destructor it shall be a run-time error, `Runtime error: END cannot be used in a DESTRUCTOR`, and the destructor shall not run a second time. `basic_jit_exec()` shall say its thread, and a host that runs the program without it shall say its own (`basic_set_program_thread()`). | M32-R17 |
| M32-R95 | Every routine's body, that of the program, a `SUB`, a `FUNCTION`, a `METHOD`, a `CONSTRUCTOR`, a `DESTRUCTOR` and a `WORKER`, shall be made by the one road: its graph (`cfg.zig`), then the emitter of blocks. There shall be no second emitter of statements. A statement works in every kind of routine or in none, and `RETURN` and `END` may stand in the middle of any block. | M32-R16, M32-R17 |
| M32-R96 | Each block of the graph shall say how it ends (`cfg.Ending`): on to the next, by a condition, by a choice, by a return or not at all. The generator shall read that and shall not look at the statements again to find it. A statement the graph cannot place shall be refused with a message at its line; nothing shall be left out in silence. | M32-R16, M32-R17 |
| M32-R97 | Every map that the code generator keeps by the number of a block shall be the body's own: the clauses of a `SELECT CASE`, the contexts of a `MATCH TYPE` and of a `FOR EACH`, the map of `TRY` and the maps of `MATCH RECEIVE` (`saveState()`, `restoreState()`). Until this only the maps of `MATCH RECEIVE` were, and the body made next found the one before: after a `MATCH TYPE` in a `SUB`, a `SELECT CASE` at the top level was made as a `MATCH` of the `SUB`'s, and the module failed LLVM's verification. | M32-R16 |
| M32-R98 | Every call, of a `SUB`, a `FUNCTION`, a `METHOD`, a `CONSTRUCTOR`, a parent's by `SUPER`, a `DEF FN` or a worker, shall be made by one routine (`callRoutine()`, `emitArguments()`) from the called routine's declared parameters. It shall turn each number into the parameter's type, take a `TYPE`, a string and an array as a `SUB` does, and copy a variable of another type in and back for a `BYREF` parameter. Every class, with its parent, methods and constructor, shall be declared before any body is made, so that a class may use one written after it. | M32-R16 |
| M32-R99 | One pass, `resolve.zig`, shall give every expression its type and every name its meaning in its own routine, before the graph is made. It shall refuse, each with a message at its line and column: a routine, class, field, method or label that does not exist; the wrong number of arguments; a value of the wrong type; a program's variable used in a procedure without `SHARED`; and a program's variable used in a worker. It shall go on after a fault, and shall give one message for each. | M32-R16 |
| M32-R100 | The parser shall read every kind of body with one routine, and a block with no end, or an end with no block, shall be refused by name and line. A name shall be read by where it stands: a keyword after a dot, or a word with a suffix, is a name. | M32-R16 |
| M32-R101 | A `RETURN` in the program with no `GOSUB` to return to shall stop it with error 3, and more than 256 `GOSUB`s without a `RETURN` with error 7. | M32-R16 |
| M32-R102 | Every place shall own one count of the counted value in it: a variable, a parameter, a field, an element, a value in a list or a hashmap. A value in no place yet shall be let go when its statement ends, and a value that no place holds shall go at once, with its destructor, which runs once. A deleted object that is used shall stop the program with `Field access on a deleted object` or `Method call on a deleted object`. At the program's end every object left shall have its destructor run (`own.zig`). | M32-R65 |
| M32-R103 | The parser shall refuse, each at its own line, a second field of one name in a `TYPE` or a `CLASS`, and a second `METHOD` of one name, a second `CONSTRUCTOR` and a second `DESTRUCTOR` in a `CLASS` (`parseClassDeclaration()`, `parseTypeDeclaration()`). The resolver shall refuse a child's field that has the name of a parent's and another type (`declareShapes()`); with the same type it is the parent's field. | M32-R16 |
| M32-R104 | `object IS ClassName` shall give 1 when the object is of the class or of one that extends it at any depth, and 0 otherwise, for `NOTHING` as well (`isOfClass()`). The resolver shall refuse `IS ClassName` after anything that is not an object, a `LIST`, a `HASHMAP` and a `TYPE` included, whose memory has no class number, and shall refuse a name after `IS` that is not a class's. | M32-R16 |
| M32-R105 | An object that goes to a place of a class shall be of that class or of one that extends it. Where its type does not say so when the program is compiled, the program shall look when it runs, and shall stop with `A Cat is not a Dog at line N` when it is not (`converted()`, `checkClass()`, `own_object_is_not()`). It shall look at each object read from a `LIST` of a class, as two variables can have one list. `NOTHING` and a deleted object of the class shall pass. A comparison shall look at nothing, and `IIF` only at the value it chooses. `IIF` of a parent's object and a child's shall give the parent's class. | M32-R16 |
| M32-R106 | An `ABSTRACT CLASS` shall have no objects of its own: the resolver shall refuse `NEW` of it, and a `DIM` of its class shall give `NOTHING`. An `ABSTRACT METHOD` shall be one line. The resolver shall refuse a class that is not abstract and lacks a body for a method that is abstract in it or in an ancestor, and `SUPER.Method()` where the parent's is abstract (`hasBodies()`, `construct()`, `parentHasBody()`). | M32-R16 |
| M32-R107 | A `PRIVATE` field or `METHOD` shall be used only in the routines of the class that first declares it and of those that extend it, in any object. A `READONLY` field shall be read anywhere and changed only there: every statement that stores into a place, a `BYREF` argument, `QSORT`, `INDEX`, and the methods that change a `LIST` or a `HASHMAP` shall be refused elsewhere (`mayUseField()`, `mayCall()`, `mayChange()`). A child shall not mark an inherited part otherwise. | M32-R16 |
| M32-R108 | `ABSTRACT`, `PRIVATE` and `READONLY` shall not be keywords of the lexer. The parser shall take `ABSTRACT` for a word of the language only before `CLASS`, and all three only in a class's body before a field's name or `METHOD` (`isAbstractClass()`, `isPartWord()`), so that a program which has them as names still compiles. | M32-R16 |

## 5. Interfaces provided

### 5.1 The command

`*FasterBASIC [-c] [-t] [-O0..3] <file> [<arguments>]` is `Alias$FasterBASIC`, which runs `<FasterBASIC$Dir>.bin.fasterbasic`. The options end at the first word that does not start with `-`, or at an unknown option, which is then taken as the file.

| Option | Effect |
|---|---|
| `-c` | Compile only (`FBC_COMPILE_ONLY`). |
| `-t` | Print the compile time (`FBC_TIMES`). |
| `-O0` to `-O3` | LLVM's optimisation level (`FBC_OPT(n)`). Without one the level is 2. |

[The language runtimes](M08-languages.md#38-the-compiled-languages) give the steps of a run, the fault handler, bundles and the exit statuses, which `fasterbasic` shares with BCPL and Modula-2.

### 5.2 The file type and the application

| Item | Value |
|---|---|
| File type | &A75, `FBasic` |
| `Alias$@RunType_A75` | `TaskWindow "<FasterBASIC$Dir>.bin.fasterbasic %0" -name FasterBASIC` |
| `Alias$@EditType_A75` | `Run <FasterBASIC$Dir>.bin.ide -lang fasterbasic %*0` |
| `!Run` | Runs `!Boot`, then `<FasterBASIC$Dir>.bin.ide -lang fasterbasic %*0` |
| `bin/fasterbasic` | The host program |
| `bin/ide` | The IDE ([development tools](M09-dev-tools.md#318-the-languages-ide)) |
| `Examples` | BOX's (`Greeter`, `Hello`, `Input`, `SWIs`, `Sieve`) and ROSLIN's (`Bounce`, `Counter`, `Shapes`, `Sprites`, with `Alien.sprtz`) |

`apps/langs/langs.mk`'s `lang_app` rule makes the application from BOX's `box/app/!FasterBASIC`, ROSLIN's `!Boot` and `!Run`, ROSLIN's examples, `bin/fasterbasic` and `bin/ide`.

### 5.3 The library's C interface

`fbc_box.h` declares:

| Function | Effect | Result |
|---|---|---|
| `void fbc_box_set_hooks(const struct fbc_box_hooks *h)` | Copies the hooks. A `write`, `read`, `block_alloc`, `block_free` or `mem_ok` left `NULL` keeps the default; `swi`, `swi_number`, `swi64` and `gfx` are taken as given | None |
| `int fbc_box_run(const char *src, size_t len, int argc, const char *const *argv, uint32_t flags)` | Compiles `src` and, unless `FBC_COMPILE_ONLY`, runs it | The program's exit code; -1 did not compile, -2 no memory, -3 not started |
| `void fbc_box_stop(void)` | From inside a hook: prints `Escape` and ends the program as `END` with code 130 | Does not return |
| `void fbc_box_recover(void)` | After a fault the host caught: resets the jump stack, the exception stack and the memory (`basic_jit_recover()`) | None |
| `void fbc_box_end_run(void)` | Frees the run's `SYS` strings and `BLOCK`s | None |

The library also exports `fbed_*`, BOX's editor core (`box/fbed.zig`). ROSLIN does not call them: its IDE is `apps/ide`.

`fasterbasic` gives these hooks:

| Hook | ROSLIN's function |
|---|---|
| `write` | `lh_write()`: `fwrite` to standard output and flush |
| `read` | `lh_read_line()` |
| `swi_number` | `lh_swi_number()`, through `swix_number()` |
| `block_alloc`, `block_free` | `malloc`, `free` |
| `mem_ok` | `lh_mem_ok()`, which asks `mincore()` whether the pages are mapped, whatever the access |
| `swi64` | `lh_swi64()`, through `swix_regs()` with the X bit |
| `gfx` | `lh_gfx()` |
| `swi` | Not given: the 32-bit SWI is BOX's |

### 5.4 The graphics operations

The `gfx` hook takes `FBC_GFX_SCREEN` (1) to `FBC_GFX_SPRITE_ROW`, as `fbc_box.h` lists them: the screen, clearing, points, lines, rectangles, circles, ellipses, triangles, flood fill, scrolling, text, the palette, `VSYNC` and `FLIP`, the keys and the mouse, the eight buffers and their blits, and the sprites. ROSLIN's `LH_GFX_*` numbers equal them. How each target draws them is in [the language runtimes](M08-languages.md#310-the-run-targets-and-the-runner-table) and the book's [graphics statements](../../ROSLINLANG/fasterbasic/riscos/03-graphics.md).

### 5.5 The language

The statements, the functions and their errors are the book's. The keyword table is `initKeywordMap` in `token.zig`. `RUN` is in the table as a comment only, so it is read as a name.

## 6. Interfaces required

| From | What is used |
|---|---|
| LLVM 22, the NCL set (`caches/<cpu>/llvm-libs-box-ncl`) | The C API for IR, the verifier, the pass builder, the target machine and MCJIT (`LLVMCreateMCJITCompilerForModule`, `LLVMAddSymbol`) |
| zig 0.15 | `zig build-obj` for the Zig, `zig cc` for the C, for `aarch64-linux-musl` and `x86_64-linux-musl` |
| [The language runtimes](M08-languages.md) | `langhost.c`'s hooks, `lh_gfx.c` and `lh_gamepane.c` for the targets, bundles, the fault handler, `llvm_dl.c` and `llvm_extra.c` for LLVM's loader |
| [The SWI layer](../key/K05-swi-layer.md) | `swix_regs()` and `swix_number()`, behind `lh_swi64()` and `lh_swi_number()` |
| [Task windows](M05-taskwindow-throwback.md) | The run action's window, and the terminal behind `lh_read_line()` |
| [GraphTask](M06-graphtask.md) and [the game pane](M07-gamepane.md) | Where the graphics statements are drawn |
| [Declaritive](../key/K13-declaritive.md) | The windows of `Examples.Greeter`, reached by `SYS` |
| [Development tools](M09-dev-tools.md) | The IDE, Build for, and `IDE$Dump` for the tests |
| [Build and test](../key/K20-build-test.md) | The Makefile's rules, `rosappstest` and `tests/suites.tab` |
| Linux and musl | POSIX threads, mutexes and condition variables, `nanosleep()`, `mincore()`, `fopencookie()`, `sigsetjmp()`, `/proc/self/exe` |

## 7. Data structures

### 7.1 A diagnostic

`Diagnostic` in `compiler_llvm.zig` holds a line, a column, a message and a phase: `lex`, `parse`, `semantic`, `codegen`, `link` or `compile`. `CompileResult` holds the errors, the warnings, the timings (`Metrics`), the number of source lines and the JIT session.

### 7.2 Types

`BaseType` in `semantic.zig` names the types: `byte`, `ubyte`, `short`, `ushort`, `integer`, `uinteger`, `long`, `ulong`, `single`, `double`, the string types, and the compound ones. The code generator holds every integer as 64 bits and every floating-point number as a double (the book's [limits](../../ROSLINLANG/fasterbasic/appendix/02-limits.md)).

### 7.3 Strings

A string is a `StringDescriptor` (`runtime/string_descriptor.h`): a data pointer, a length and a capacity in characters, a reference count and an encoding, `STRING_ENCODING_ASCII` (a byte a character) or `STRING_ENCODING_UTF32` (four bytes a character). The runtime passes Latin-1 bytes to SWIs and to the `gfx` hook, with `?` for a character above 255.

### 7.4 Objects

An object (`runtime/class_runtime.h`) is a vtable pointer at offset 0, a class number at offset 8, and its fields from offset 16, the parent's first. A vtable holds the class number, the parent's vtable, the class's name, the destructor and then the methods in order. Class number 0 is `NOTHING`.

### 7.5 A worker's context

`BasicWorkerContext` in `basic_worker_bridge.c`:

| Field | Meaning |
|---|---|
| `args[16]`, `num_args` | The arguments, each 64 bits held as a double |
| `return_value` | The worker's result, as a double |
| `thread`, `mutex`, `cond`, `done` | The thread and the signal that it has returned |
| `func_ptr` | The compiled worker, `void worker_NAME(void *ctx)` |
| `to_worker` | The queue from the program to the worker |
| `to_parent` | The queue from the worker to the program |
| `timers` | The worker's timers (`TimerSet`, `messaging.zig`): made at `basic_worker_start()`, and numbered from one in the worker |
| `started` | 1 once the worker's thread was made. `release()` joins the thread only then: a worker whose set or thread could not be made is marked done without one, as one that stopped on an error, and its two queues are closed (`not_started()`) |
| `failed`, `error_code`, `error_text` | Set by the worker's thread when a run-time error stops the worker, before `done`: the error's number (0 for one without a number) and its message as the runtime words it (M32-R61) |

The compiled worker reads its arguments with `basic_worker_get_arg()`, and stores its result with `basic_worker_set_return()`, as a double: an integer result is converted, and a string's pointer is kept by its bits. Up to 64 contexts are recorded in `g_bridge_live`.

### 7.6 Messages and queues

A `MessageQueue` (`messaging.zig`) is a ring of 256 slots with a mutex, two condition variables, a closed flag and a cancel flag. `SEND` waits for room when the ring is full (M32-R37). A timer pushes with `timerPush()`, which is told what to do then: an `EVERY` skips the tick, and an `AFTER` waits for room until there is room, the queue is closed or the timer is stopped. So a queue that nobody reads stops at 256 messages and does not grow. A `MessageBlob` holds a tag, flags, a type number, a payload length, a payload pointer and an inline value.

| Tag | Value | Holds |
|---|---|---|
| `MSG_DOUBLE` | 0 | The double's bits inline |
| `MSG_INTEGER` | 1 | A 32-bit integer inline |
| `MSG_STRING` | 2 | A copy of the string |
| `MSG_UDT` | 3 | A copy of the record, with copies of its strings |
| `MSG_ARRAY` | 4 | A copy of the array |
| `MSG_CLASS` | 5 | A copy of the object |
| `MSG_MARSHALLED` | 6 | A `MARSHALL`ed block |
| `MSG_SIGNAL` | 7 | A signal; `SIGNAL_CANCEL` is -1 |

### 7.7 The timers' slots

The runtime has 64 places for timers by time (`g_timers`). A timer takes a place, and its thread is made, under one lock, before the thread can end; the thread is detached from its start, and it alone gives the place back, at its end. A place has a flag that a stop sets, and a condition variable that the thread waits on and a stop wakes it with; each time a place is taken it gets a new id, and a stop waits until the id has changed. A stop of several timers sets every flag in a first pass, under the lock, and keeps each place's id then; it waits for each place in a second pass, and only while the place still has that id, as a wait lets the lock go and another starter's timer may have taken the place meanwhile. So nothing comes from a timer once its stop has returned, and a place is given back once. Whoever starts timers has a set (`TimerSet`): the program's, and one for each worker, made by the bridge at `SPAWN` and entered by the worker's thread first. A set numbers its own timers from 1, in the order they are started, and never uses a number again while it lives; `timer_stop()` is the calling thread's set's timer of that number, and `timer_stop_all()` is every set's. A timer remembers its set and the queue it sends to: `timer_set_stop_all()` stops a set's timers (CANCEL, and the worker's end), and `timer_stop_to_queue()` stops the timers sending to a queue (before AWAIT frees it). `timer_duration_us(value, unit)` makes the microseconds from what the program writes (0 MS, 1 SECS, 2 MINUTES, 3 FRAMES), rounded once, half away from zero, and gives -2 for what is not a number, is below 0, does not fit an i64, or has no such unit: the whole conversion is the runtime's, as a `DOUBLE` too large for an integer has no defined conversion in LLVM. `timer_after_send()` and `timer_every_send()` take the delay and the interval in microseconds (`delay_us`, `interval_us`), and return the timer's number in the set of the thread that calls, -1 when there is no place or the thread cannot be made, and -2 when a delay is below 0 or an interval is not positive; the message is freed in each case (M32-R90). No code that the compiler makes calls them today.

## 8. Behaviour

### 8.1 A run

1. `main()` in `fasterbasic.c` sets up its fault handler, unpacks a bundle if it is one, reads the options and loads the file, as [the language runtimes](M08-languages.md#38-the-compiled-languages) describe.
2. It calls `fbc_box_set_hooks()`, then `fbc_box_run()` under `sigsetjmp()`.
3. `fbc_box_run()` calls `compile()` with the source and the level. It prints the errors and the warnings, and with `-t` the times. It returns -1 if there is no JIT session, and 0 with `-c`.
4. It looks up `main` in the JIT and calls `basic_jit_exec()`, which says its thread (`basic_set_program_thread()`), sets a jump buffer and calls `main(argc, argv)`.
5. The program's `main` starts the memory (`own_init()`), runs, and at its natural end calls `basic_workers_end()` (M32-R63), lets go its variables and calls `own_end()`, which runs the destructor of every object left, before it returns 0. An `END` in a procedure is `basic_end_program()` (M32-R92): on the program's thread it calls `basic_workers_end()` and `basic_exit(0)`, which takes step 6's road; on a worker's thread it is that worker's error (M32-R93); in a destructor it is a run-time error (M32-R94).
6. A run-time error that is not handled calls `basic_exit(1)`, which jumps back to `basic_jit_exec()`. That stops the workers never awaited (`basic_workers_stop()`), ends the memory by `own_end()`, or abandons it by `own_abandon()` after a timeout or a memory fault, and calls `basic_runtime_cleanup()`, which stops the timers, frees the workers of `basic_worker_bridge.c` that have returned, closes files and frees the arena.
7. `fasterbasic` calls `fbc_box_end_run()`, flushes standard output, and exits as M32-R16 says.

A fault in the program jumps to `fasterbasic`'s handler, which calls `fbc_box_recover()` and reports the signal (M08-R17). The library's own `basic_jit_arm_signals()` installs nothing in this build (`FBC_BOX`), so the host's handler stays.

### 8.2 The compiler's phases

```mermaid
flowchart LR
    L["lex"] --> P["parse"]
    P --> S["semantic: declarations"]
    S --> R["resolve: names and types"]
    R --> O["AST optimiser"]
    O --> C["CFG"]
    C --> G["LLVM IR"]
    G --> V["verify"]
    V --> X["passes default On"]
    X --> J["MCJIT: names checked, code made"]
```

- The lexer makes tokens that point into the source. A word followed at once by a type suffix is a name, so `LEFT$` and `INTEGER%` are names.
- The parser is recursive descent, with the precedence `IMP`, `EQV`, `OR`, `XOR`, `AND`, `NOT`, the comparisons, `+` and `-`, `*`, `/`, `\` and `MOD`, unary minus, `^`, then members, methods and subscripts.
- The parser makes a `DEF FN` a `FUNCTION` (`parseDefStatement`): the word `FN` is optional in the definition, as the book says; the parameters are names with optional suffixes, typed by their suffixes; the body is one `RETURN` of the expression; the result's type is as a `FUNCTION`'s without `AS`. So a `DEF FN` is declared, made and checked as a `FUNCTION` is, and is called with `FN` before its name. Until this the parser made a node of its own that no pass read, and the call did not compile (`Error: the box's runtime has no name`, for the book's one `DEF FN` program). A parameter list that ended in neither a name nor a comma made the parser stand still for ever: it stops now with the book's `Expected ')' after DEF parameters`.
- A block `IF`, a `MATCH`, a `TRY` and a `WHILE`...`WEND` end their parsing past the end of their line, so `parseProgramLine()`, which gives a `WORKER`, a `CASE` arm and a `TRY` branch their lines, ends its line at the next line's first word when that word is `END WORKER`, `CASE`, `WHEN`, `CATCH` or `FINALLY`, and leaves it to that construct's loop (M32-R71). Until these five joined `ELSE`, `WEND`, `LOOP`, `UNTIL` and `NEXT` there, such a block as the last statement of a `WORKER`, of a `CASE` arm or of a `TRY` branch did not parse.
- A `WEND`, an `UNTIL` and a `LOOP` line may carry a line number: the loop's body loop skips it before its closing word, as a `FOR`'s does before `NEXT` (`skipLineNumberBefore()`, M32-R72). Until this the numbered line went to `parseProgramLine()` and the closing word became a statement of the loop's own body, so the loop never ended: a `REPEAT` or a `DO` lost its condition, and a `WHILE` ran all that followed once per turn.
- A line number may stand before any line of a class's body, `END CLASS` included: each of the four loops takes it as `parseProgramLine()` does (M32-R73). Until this the class's loop skipped a numbered line whole, as a token it did not know, and a numbered `END METHOD` and its like went to `parseProgramLine()`, which read the word after `END` as a variable's name.
- A line number may stand before any line of a `WITH` block, `END WITH` included, in both its forms: each of the two loops takes it as `parseProgramLine()` does (M32-R74). Until this the number went to `parseStatement()`, and the program did not compile.
- A line number may stand before any line of a `MATCH TYPE` block and of a `MATCH RECEIVE` block, `END MATCH` included: each loop takes it as `parseProgramLine()` does (M32-R75). Until this a numbered line of an arm or of `CASE ELSE` went to `parseStatement()`, and the program did not compile.
- An `END` alone is a statement of the arm of a `MATCH` or of a `SELECT CASE` block, and of the body of a `SUB`, a `FUNCTION`, a `METHOD` or a `CONSTRUCTOR`, where it stands: the parser tells it from the block's own end by what comes after it (`blockEnd()`), and an `END` with another word after it is refused at the `END`. The body of a `WORKER` and that of a `DESTRUCTOR` refuse it (`end_refused`, `parseEndStatement()`), wherever it stands (M32-R91 to M32-R94). Until this any `END` ended an arm, a procedure's body or a worker's body there.
- The generator keeps a `MATCH RECEIVE`'s context by the index of its test block, and each function numbers its blocks from 0. When a function is generated inside another's, the outer function's contexts are put by and put back after, and the inner function's are dropped (M32-R76). Until this a worker's stayed in the generator's maps, and a `SELECT CASE` of the program could be emitted as that worker's `MATCH RECEIVE`, which LLVM's verifier refused.
- A line with a number of its own begins a block of the control-flow graph, and a jump to it continues there (M32-R77). A line without one stays in the block it is in, so that a program without numbers is made as before. Until this a jump went to the start of the block that held the line.
- `IF condition THEN line` jumps to the line when the condition is true and goes on when it is false: the arm is one jump to the block of that line (M32-R78). Until this the arm fell to the end of the `IF`, and the line was never reached from it.
- `ON expression GOTO` and `ON expression GOSUB` choose a target as the book says, 1 the first: each target, a label or a line number, is in the three lists that the CFG builder reads, and the edges from the statement's block to its targets are made in the order of the targets (M32-R79). A value of 0, or one past the last target, goes on at the statement after the `ON`, as the book says. Until this the statement fell through to the next line, and with one target by number before it and one after it the two were swapped.
- A jump by number must name a line of the program's own at the top of the program, and a jump by label a label that is defined: from `GOTO`, `GOSUB`, `IF ... THEN line` and `ON ... GOTO` / `GOSUB` alike (M32-R80). A number that no line has is refused with the book's words; a line inside a block, or one that closes a block, is refused with a message that says so and that the line cannot be a target. The parser keeps the numbers of the lines inside a block, which it stepped over (`Program.inner_numbered_lines`), and the symbol table's `line_numbers` holds the lines a jump may name, which nothing filled.
- A number given to a line without one names no line: the graph's map of line numbers and the generator's table of RESTORE points hold the lines that have a number of their own only, where the first line with a number wins (M32-R81). Until this a jump or a `RESTORE` to such a number went to the line that was given it, before the line written with that number, and a jump to a line of the entry block did not compile.
- A line written 0 is a target like the lines with other numbers (M32-R82). Until this a jump to 0 ended the program in silence, a target 0 of an `ON` gave its place to the next target, and `RESTORE 0` was a `RESTORE` without a number.
- A `RESTORE` must name a place that exists, as a jump must name a target that exists: a line of the program's own, inside a block or not, or a label that is defined (M32-R83). Until this the generator took one that does not for a `RESTORE` without a number, and nothing was said.
- Two lines may not be written with one number: each after the first is refused, at its line, and the message names the first one's place (M32-R84). Until this the program compiled and ran both, and a jump to the number went to the first.
- `DATA` is collected wherever it is written, inside a block or not, in the order of the program (M32-R85): the pre-scan walks the statements of every block, with a line's own. Until this it walked a line's own statements only, and `DATA` inside a block was left out of the table.
- A `RESTORE` goes to the first value at or after its place, a line's or a label's, inside a block or not; with none after it the pointer is past the last value, and the next `READ` is `OUT OF DATA` (M32-R86). Until this a line without `DATA` of its own, a line inside a block, and a label with no `DATA` after it went to the first value.
- The semantic analyser collects every declaration in a first pass, links each class to its parent, and checks the program in a second. In a `WORKER` it applies `validateWorkerStatement()` and `validateWorkerExpression()`. Wherever an element of an array is read, or a `LET` stores into one, it asks that the array was dimensioned somewhere in the program; an array or `BYREF` parameter of the `SUB` or `FUNCTION` passes, and a `LIST` or a `HASHMAP`, whose subscript is the book's own (`checkArrayDeclared()`, M32-R65). Before, the generator gave 0 for an array it did not know, and a mistyped name printed 0 and said nothing. It refuses `KEYS` and `HASKEY`, as functions or as methods, of an object that is not a `HASHMAP` (`checkMapFunction()`, M32-R68): until this the generator declared a function of the name, and the box said its runtime had no KEYS. A parameter declared `AS HASHMAP` is a `HASHMAP` to it (`hashmapParameterType()`).
- The AST optimiser folds constants, propagates `CONST`, folds string literals and string functions of constants, reduces powers and divisions by constants, and removes dead branches and loops (`ast_optimize.zig`).
- The CFG builder makes basic blocks and typed edges from the structured statements and resolves `GOTO` and `GOSUB` labels. The code generator emits each function's blocks in reverse post-order.
- Every routine's body is made by one road (M32-R95, M32-R96): `cfg.zig` builds its graph, in which each block says how it ends, and the generator emits the blocks in reverse post-order. Until 22 December 2026 a method's, a constructor's and a destructor's bodies had emitters of their own, which left out `SELECT CASE` and `REPEAT` in silence and did not know `DO`, `MATCH TYPE` or `FOR EACH`.
- Every map the code generator keeps by the number of a block is the body's own (M32-R97): `saveState()` puts away the body's maps, of the clauses of a `SELECT CASE`, of the contexts of a `MATCH TYPE` and of a `FOR EACH`, of `TRY` and of `MATCH RECEIVE`, and gives the body begun inside it empty ones; `restoreState()` puts the body's back. Until 22 December 2026 only the maps of `MATCH RECEIVE` were kept so, and the body made next found the one before: after a `MATCH TYPE` in a `SUB`, a `SELECT CASE` at the top level was made as a `MATCH` of the `SUB`'s, and the module failed LLVM's verification.
- Every call is made by one routine (M32-R98): `callRoutine()` takes the called routine's declared parameters and converts each argument. Until 22 December 2026 there were eight ways of making a call, and four did not convert.
- Names, scopes and types are found by `resolve.zig` (M32-R99), which runs after `semantic.zig` has collected the declarations, and again after the optimiser, so that the generator can ask it the type of any expression. What each file is asked for is written at its head.
- `END` anywhere but at the top level is one call, `basic_end_program()`, and the block ends as unreachable (M32-R92).
- The code generator sets its array checks by the level: at 0 a subscript out of range traps, at 1 it is clamped, and at 3 it adds in-bounds hints and type-based alias information.
- Every place that is stored into is found by `placeOf()`, and what is read or stored there is counted by `loadPlace()` and `storePlace()` (M32-R66, M32-R102).
- `INPUT` reads each variable by its type: its place's type where the program has given it one, else the type its suffix gives, else a `DOUBLE`, as a name without a suffix is; `LINE INPUT` reads a string (`emitInput()`, M32-R67). Until this the type came from the suffix alone: `DIM n AS INTEGER` then `INPUT n` read a line of text into the integer's place, and `basic_input_int` was declared as giving 64 bits where the runtime's gives 32, so the upper half of the value was whatever the callee left in the register.
- `GPOKE` and `GPEEK` test their base for 0 before the byte is stored to or read from: a base of 0 is `GBASE`'s answer when the buffers are not there, and the byte would go to the offset itself, a fault (`emitGfxBaseCheck()`, M32-R69).
- Whole values are read and written as one vector in four places: the whole-array assignment of numbers, `ANY` and `ALL`, the whole-array copy of `COMPLEX` elements, and the sums and products of values of a user-defined `TYPE`. Each of those loads and stores takes the alignment of the element or the field, 8, and not the vector's, 16, 32 or 64, because the value may be at any multiple of 8 (`gc_alloc` gives blocks aligned to 16, and an element or a field is at an offset from there). With the vector's alignment LLVM made an aligned SSE move on x86-64 (`movapd`, `vmovapd`), which stops the program at any other address (the book's two examples of `ANY` and `ALL`). One store keeps 16: a `COMPLEX` element's place in an array is always a multiple of 16.
- `llvm_jit_mcjit.zig` registers the symbol table once with `LLVMAddSymbol()`, checks each function and variable the module declares and uses against it, and only then makes the code, because RuntimeDyld stops the process on a name it cannot resolve.

### 8.3 Workers and messages

```mermaid
sequenceDiagram
    participant P as Program
    participant B as Worker runtime
    participant W as Worker thread
    P->>B: SPAWN: create, set_arg, start
    B->>W: pthread_create, worker_NAME(ctx)
    P->>B: SEND f, v: msg_send_TYPE to to_worker
    W->>B: RECEIVE(PARENT): pop to_worker
    W->>B: SEND PARENT, v: push to_parent
    P->>B: MATCH RECEIVE(f): pop to_parent, test tag
    W-->>B: return: set_return, done
    P->>B: AWAIT f: wait done, join, free queues
```

`SPAWN` always makes both queues, whether or not the worker uses them. The program sends through the future: `basic_worker_get_to_worker_queue()`. A worker sends through `PARENT`, which is its context: `basic_worker_get_to_parent_queue()`. A send makes a `MessageBlob` and pushes it; a receive pops one and unpacks it, which frees it. A queue's waits are timed waits of 100 ms, so a waiting thread sees a close.

`CANCEL` sets the cancel flag of `to_worker` and pushes a `MSG_SIGNAL` with `SIGNAL_CANCEL` on it, so that a worker waiting in `RECEIVE(PARENT)` wakes. It also stops every timer the worker started, and waits for their threads (M32-R53); so does the worker's own thread when the worker returns, before it is marked done. So a worker's own timers stop when it returns (M32-R89): one that says `AFTER 100 MS SEND PARENT, "x"` and then ends sends nothing. A worker that would have its timers send waits for them before it returns. A plain `RECEIVE` that takes the signal gives 0 and raises nothing (M32-R40); `CANCELLED(PARENT)` then gives 1. The worker goes on until it returns. `AWAIT` then stops every timer that sends to the worker's two queues, whoever started it, and frees the queues (M32-R54).

A future kept in a `DOUBLE` variable holds the context's address by its bits (`coerceValue()`), and `coerceWorkerHandlePtr()` turns it back. A future assigned to a variable that was not declared makes that variable a pointer: its first assignment gives its slot the pointer type (`storeVariable()`), as `DIM` and the other declarations do. Until then the slot was made as an integer, and the verifier refused the program at the future's first use (12 of the book's 13 worker programs).

A run-time error in a worker ends the worker on its own thread and stack. The error state of `basic_runtime.c` is each thread's: the current line, the handlers, the last error and the jump buffers. The worker's thread arms a buffer of its own (`basic_thread_run()`), and its thread's entry function sets an error sink in the context (`basic_error_sink()`), so that the message the runtime prints for an error is kept there instead of printed. When the jump comes back, the entry marks the context failed with the number and the message, marks it done and closes its two queues. The program, where it next waits on that worker, finds the context failed and stops with the error: the message is printed by the program's thread, and the exit status is 1 (M32-R62). A worker that could not be started, for want of a queue (`msg_queue_create()`), of a set for its timers (`timer_set_create()`) or of a thread (`pthread_create()`), is marked the same way by `not_started()`: failed and done, with such queues as it has closed and no thread. A plain `RECEIVE` on a worker with no queue goes through the look for a failed worker before it answers. So each wait on it ends with the error at once, `AWAIT`, a plain `RECEIVE`, `MATCH RECEIVE` and `HASMESSAGE` alike (M32-R62), and the program's end reports it.

At the program's end the runtime does for each worker never awaited what `CANCEL` does, closes its queues, and waits up to 200 ms in all for them to return, so that the workers are done before the memory ends. One that stopped on a run-time error stops the program with it; one still running after the wait is left to the process's end (M32-R63).

`END` is refused in a worker's body (M32-R93), but a worker may call a `SUB` that has one. The bridge marks each of its threads (`on_worker_thread`, set where the thread's entry begins), and `basic_end_program()` looks at the mark. On a worker's thread the `END` is a run-time error of the worker, by the road the paragraph before this one describes. On the program's thread it ends the workers and calls `basic_exit(0)`. Any other thread is SAMM's own, where the destructors of freed objects run: there no buffer is armed, and the error ends the process (M32-R94).

### 8.4 SYS and memory

`fb_sys_begin()` clears R0 to R9 and frees the last call's strings. Each argument is set by `fb_sys_arg_int()`, `fb_sys_arg_dbl()` (truncated to an integer) or `fb_sys_arg_str()`. `fb_sys_call_name()` finds the number with the `swi_number` hook, and `call()` flushes the output, calls `swi64` and frees the strings. `fb_sys_out()` gives a register after the call, `fb_sys_out_str()` the string a register points at (up to 1023 bytes, ending at the first byte below 32), and `fb_sys_flags()` the flags.

### 8.5 Timers as they are today

The parser makes `after`, `every` and `timer_stop` nodes. The semantic analyser lets a worker use them, and walks the expressions of each as it walks a `SEND`'s: in a worker a global variable in one is refused, and `PARENT` in the handle marks the worker as one that sends. The code generator compiles `AFTER` and `EVERY` (`emitTimerEvent()`). The duration is evaluated once, and one whose type is not a number stops the program with error 13. The handle and the message go through `SEND`'s own two helpers (`emitHandleQueue()`, `emitMessageToQueue()`), each evaluated once and in `SEND`'s order: a UDT's handle first, a number's, an integer's or a string's message first. The helper calls `msg_marshall_*` where `SEND` calls `msg_send_*`, so that the blob is kept for the timer instead of being pushed. Then the duration and its unit go to `timer_duration_us()`, and the queue, the blob and the microseconds to `timer_after_send()` or `timer_every_send()`. An answer below 0 stops the program: -2 with error 5 and any other with `no room for a timer` (M32-R90). `TIMER STOP n` is `timer_stop()` with the number as an integer, and `TIMER STOP ALL` is `timer_stop_all()` (`emitTimerStop()`); a number whose type is not a number stops the program with error 13. The statement switch names every statement of the timers, so the generator drops none of them (`tests/fbswitch.py`). The runtime has the timers by time in `messaging.zig` (`timer_after_send()`, `timer_every_send()`, `timer_stop()`, `timer_stop_all()`), each a thread that waits on its place's condition variable until its time, by the runtime's monotonic clock. A stop sets the timer's flag and wakes the thread, which looks at the flag before each wait and after the last one; the one-shot looks once more before it pushes. So a one-shot `AFTER` that is stopped sends nothing and the program's end does not wait for one (M32-R51, M32-R52). An `EVERY` has each tick due at a whole multiple of its interval from its start; when its thread wakes late it sends that one tick, and the next is the first whole multiple still to come (M32-R87). The thread alone gives its place back at its end, and a stop waits for that. A timer has a push of its own (`timerPush()`), as `SEND`'s waits for room without a look at the timer's flag: an `EVERY` skips a tick when the queue is full, so that one nobody reads can be stopped and the program ended; an `AFTER` waits for room, unless it is stopped, the program ends or the queue is closed, and its message is freed then. The runtime takes microseconds, so that the compiler can give a frame as a sixtieth of a second (M32-R48); the timers by frames, their table and `timer_tick_frame()` are gone, as nothing called them. A delay of 0 sends at once, and a delay below 0 or an interval that is not positive is refused with -2, the message freed (M32-R90).

### 8.6 Timers as decided

The design was decided on 21 December 2026. A frame is 1/60 second, counted by the runtime's clock, so frame timers need no screen. The program has no queue of its own, so it is woken by a timer through a worker:

```mermaid
sequenceDiagram
    participant P as Program
    participant W as Worker
    participant T as Timer
    P->>W: SPAWN Ticker()
    W->>T: EVERY 1 FRAMES SEND PARENT, 1.0
    T->>P: a copy of the message, each frame
    P->>P: RECEIVE(f) or MATCH RECEIVE(f)
    P->>W: CANCEL f
    W->>T: stopped with the worker
```

`TIMER STOP N` counts the timers of whoever runs it in the order they were started, from one: the program and each worker number their own, and a number is never used again while its starter lives. A number that was never given stops nothing. A one-shot `AFTER` can be stopped before it sends, the program's end stops every pending timer without waiting, and `CANCEL` stops the cancelled worker's timers, and a worker's own timers stop when it returns (M32-R89): one that says `AFTER 100 MS SEND PARENT, "x"` and then ends sends nothing, so a worker that would have its timers send waits for them before it returns. An `EVERY` keeps to its own times: the next tick is due at start + n × interval, and not one interval after the last sending, so it does not drift. If it falls behind it sends no burst to catch up: it skips to the next time that is due. A queue that nobody reads stops at 256 messages and does not grow: an `EVERY` skips the tick, and an `AFTER` waits for room. Requirements M32-R47 to M32-R54, M32-R87 to M32-R90 state this.

Once `TIMER STOP` has returned, nothing more comes from the timer: the stop ends its thread and waits for it. A stop of several timers sets all their flags first and then waits for each (section 7.7), so that it stops none of another starter. A message sent before the stop took hold may already be in the queue, which is what M32-R51 says: the one-shot it names is one that has not sent its message.

## 9. Concurrency and resources

- A program runs on the thread that called `fbc_box_run()`. Each `SPAWN` makes a POSIX thread; there is no pool. Destructors run on the thread that let the object go. A timer by time, when compiled, is a thread of its own.
- A worker shares nothing with the program but its two queues and its context. The semantic checks keep it from globals, from `SHARED` and from the statements of M32-R06.
- Each queue has its own mutex and two condition variables. The cancel flag is atomic. Each timer's place has a condition variable of its own, which its thread waits on; its stop flag is atomic too. A context's `done`, `failed` and `error_code` are guarded by its own mutex and condition variable.
- The error state of the runtime (the current line, the handlers, the last error, the jump buffers) is each thread's. A worker's thread's arena of plain `TYPE` allocations is its own too, and is freed when the thread ends (`gc_arena_reset()`, `gc_arena_deinit()`). So is everything counted: nothing but a copy goes from one thread to another, so no count needs a lock. A `SUB` that a worker calls may put a value in a variable of the program's; the program keeps it when the worker ends, and must not use the variable before `AWAIT`.
- A `PRINT` in a worker is written by several calls of the C library's stream, each locked on its own.
- The streams are made once, by a constructor in `box_stdio.c`. Standard output is line-buffered with 4096 bytes; the error stream is unbuffered. Both write through the `write` hook.
- `BLOCK`s are freed by `fbc_box_end_run()`. Every other allocation of a run ends with the process, since `fasterbasic` runs one program and exits.
- The library holds global state (`fbc_hooks`, the live contexts, the timers), so it runs one program at a time in a process. The jump buffers and the exception stack are each thread's own.

## 10. Errors and failure

### 10.1 From the compiler

| Message | Cause |
|---|---|
| `Error at line L, column C (lex): ...` | The lexer's errors |
| `Error at line L, column C (parse): ...` | The parser's errors, such as `Expected '=' in assignment`, and the refusals of `END` in a worker and in a destructor (M32-R93, M32-R94) |
| `Error at line L, column C (semantic): ...` | The semantic errors, such as `Array 'NAME' is not dimensioned` (M32-R65) and `KEYS needs a HASHMAP: 'NAME' is not one` (M32-R68), and the workers' isolation among them |
| `Error at line L, column C (codegen): LLVM verification failed (function(s): ...): ...` | LLVM's verifier refused the module. L and C are those of the statement whose instruction the verifier's message prints last in its first paragraph, found by the text LLVM prints it with (`verify_loc.zig`): 1 and 1 when it prints no instruction of the module, or none with a location. Before, L and C were always 1 and 1 |
| `Error at line 1, column 1 (codegen): ...` | CFG construction or code generation failed |
| `Error: the box's runtime has no NAME` | The module calls a routine the symbol table lacks (M32-R09) |
| `Error at line 1, column 1 (compile): ...` | MCJIT could not be made, or could not take the module |
| `Warning at line L, column C: ...` | A semantic warning |
| `FasterBASIC: out of memory` | `compile()` could not allocate (result -2) |

### 10.2 From the runtime

| Message | Cause |
|---|---|
| `Unhandled exception at line N: MESSAGE (error code E)` | A run-time error with no handler (M32-R31): in the program, or in a worker, which the program prints where it waits for that worker (M32-R62). N is 0, as no generated code calls `basic_set_line()` |
| `Assertion failed at line N: TEXT` | `ASSERT` with a message |
| `MESSAGE (error &N) at line L` | A SWI's error, without the X bit |
| `SWI name not known: NAME (error &1E6)` | M32-R24 |
| `PEEK of memory a program cannot read`, `POKE of memory a program cannot write` | M32-R26 |
| `Runtime error: GPOKE's base is 0: no buffer is there`, `Runtime error: GPEEK's base is 0: no buffer is there` | `GPOKE` or `GPEEK` with a base of 0 (M32-R69) |
| `Runtime error: OUT OF DATA` | A `READ` past the last `DATA` value (language/13 :55), as after a `RESTORE` to a place with no `DATA` after it (M32-R86) |
| `Runtime error: END cannot be used in a worker`, `Runtime error: END cannot be used in a DESTRUCTOR` | An `END` in a procedure that is reached from a worker or from a destructor, on a thread that is not the program's (`basic_end_program()`, M32-R93, M32-R94) |
| `BLOCK size out of range`, `Too many BLOCKs`, `No room for a BLOCK` | M32-R27 |
| `No room for a SYS string`, `No room for a SWI name` | `malloc` failed |
| `Escape` | `fbc_box_stop()`, which ROSLIN's host does not call |

### 10.3 From the host

`fasterbasic` reports the results of `fbc_box_run()` on standard error, as [the language runtimes](M08-languages.md#38-the-compiled-languages) list them: `FasterBASIC: the program did not compile`, `not enough memory`, `the program could not be run`, and `the program stopped with signal N at &ADDRESS (pc &PC)`. A program run as a command that draws says once `(The graphics are drawn only where the program runs in GraphTask or GamePane: the IDE's Run in, F7)`.

## 11. Configuration

| Setting | Effect |
|---|---|
| `-O0` to `-O3` | M32-R08 |
| `ROSLIN_TARGET` | The run target: `graphtask`, `gamepane`, `wimp` or a command ([the language runtimes](M08-languages.md#310-the-run-targets-and-the-runner-table)) |
| `BASIC_MEMORY_STATS` | When set, `basic_runtime_cleanup()` prints the memory and message statistics |
| `tools/langlibs.pin` | The zfb2026 commit the library is built from |
| `ZIG`, `LLVM_PREFIX`, `FB_OUT`, `FB_ZIG_CACHE`, `OBJCOPY`, `NM`, `AR`, `LLD` | `box/build.sh`'s tools and places; `tools/langlibs.sh` sets `FB_OUT`, `FB_ZIG_CACHE` and `LLVM_PREFIX` |
| `FB_LLVM_INSIDE=1` | Links LLVM into the library itself; ROSLIN does not set it, and links LLVM into `fasterbasic` |

The build flags are `-O ReleaseFast -fPIC -fno-omit-frame-pointer -fstrip` for the Zig, and `-O2 -fPIC -ffunction-sections -fno-omit-frame-pointer -std=gnu99 -D_GNU_SOURCE -DFBC_BOX -include box/box_stdio.h` for the runtime's C.

## 12. Security

- A program runs with our privileges and has no [cell](../glossary.md#c). It can read and write any file we can, through SWIs, `SHELL` and `*` commands, as on RISC OS. libriscos's rules still apply, including [the Downloads rule](../glossary.md#d) (HLD-R24).
- The program's code is made in the process's own memory by MCJIT, which maps it executable. The compiler makes code only for names in its symbol table (M32-R10).
- `PEEK` and `POKE` check only that the memory is mapped. `POKE` to memory that is mapped but not writable is a fault, which ends the program (M08-R17).
- A worker cannot reach globals, call SWIs or `POKE` (M32-R06). Its messages and the program's are copies, so neither side holds the other's memory.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Arguments given to the program | 64 |
| Registers of `SYS` | R0 to R7 in, R0 to R7 out |
| A string read by `PEEK$` or `SYS ... TO s$` | 1023 bytes |
| A line read by `INPUT` | 1023 characters |
| One `BLOCK` | 1 to 16777216 bytes |
| `BLOCK`s in a run | 256 |
| Arguments of a worker | 16 values in the context; more are dropped |
| Contexts recorded for cleanup | 64 |
| Wait at the program's end for workers still running | 200 ms in all |
| Messages waiting on a queue | 256 |
| A queue's wait | 100 ms at a time |
| Timers by time, in the runtime | 64 |
| Jump buffers of a thread (`basic_jit_exec()`, `basic_thread_run()`) | 4 |
| A keyword | 32 characters |
| Array dimensions in `array_new()` | 8 |
| The fault handler's stack | 64 KiB |

A program is compiled at every run. `-t` reports the time of each phase. The default level is 2, the choice of `fbc_box_run()`; `compile()`'s own default is 1.

## 14. Verification

The suites are named in `tests/suites.tab` (HLD-R28) and run in `rosappstest`, whose FasterBASIC parts are in `tests/rosappstest_langs.inc`. Those parts skip on the Mac, where `fasterbasic` is not built.

| Suite | What it covers | Requirements |
|---|---|---|
| `fasterbasic-core` | zfb2026's `tests/basic` programs, staged by `tests/run-box.sh`, each run by `*FasterBASIC` in a task window (`try_fasterbasic_core()`): a `PASS` line for each check and no `FAIL`; `01_hello`'s lines; the stub that skips; `56_try_catch`, `57_try_catch_advanced`, `67_assert` and `79_try_block_last` refused with `Error: the box's runtime has no _setjmp`; `72_undimensioned_array` refused with `Array 'RUN' is not dimensioned`; `74_keys_needs_hashmap` refused with `KEYS needs a HASHMAP: 'stock' is not one`; `75_gpoke_base_zero` stopped with `Runtime error: GPOKE's base is 0: no buffer is there`; `104_hasmessage` stopped with `Unhandled exception at line 0: Type mismatch (error code 13)` at its `HASMESSAGE` of a worker that stopped on it, after its six `PASS` lines, and its other looks give 0, 1 and 0; `102_restore_end` and `103_restore_end_label` stopped with `Runtime error: OUT OF DATA`, after their PASS lines; `168_not_that_class`, `169_list_not_that_class` and `170_byref_not_that_class` stopped with `Runtime error: A Cat is not a Dog` and the line, after a PASS line; `76_kbflush` ends with its PASS line; `87_undefined_line`, `88_line_inside_block` and `89_closing_line` refused, each with the messages that say why its targets are no targets; `91_given_number_target` refused with the messages of a target that does not exist; `97_line_zero_target` refused the same way, its targets being 0 and no line written 0; `98_restore_target` refused with `Undefined label in RESTORE`, once for a number that no line has and once for a label that no line defines; `99_line_twice` refused twice, a number that three lines are written with; `100_data_in_blocks` has `DATA` inside each kind of block that the suite can run; `77_worker_block_last`, `78_select_block_last`, `80_numbered_loops`, `81_numbered_class`, `82_numbered_with`, `83_numbered_match`, `84_numbered_goto`, `85_worker_receive_state`, `86_if_then_line_on_goto`, `90_given_numbers`, `92_line_zero_goto`, `93_line_zero_then`, `94_line_zero_gosub`, `95_line_zero_on`, `96_line_zero_restore`, `100_data_in_blocks` and `101_restore_place` print their PASS lines; `105_after_units`, `106_after_types`, `107_after_once`, `108_every` and `109_after_parent` reach the timers through `AFTER` and `EVERY`: each unit, each sort of message `SEND` takes, a one-shot and an `EVERY`, `PARENT` in a worker and a future in the program, with no check resting on an upper time; `110_after_negative`, `111_every_zero`, `112_every_rounds_to_zero` and `113_after_too_long` stopped with `Unhandled exception at line 0: Illegal function call (error code 5)`, `114_no_room` with `Runtime error: no room for a timer` and `115_after_not_number` with error 13, each after its PASS line; `116_timer_stop_every`, `117_timer_stop_once`, `118_timer_stop_all` and `119_timer_stop_worker` stop timers by `TIMER STOP`: an `EVERY` before its first tick and after two ticks, a one-shot before it sends, by the right number and by a number never given, every timer by `TIMER STOP ALL`, and in a worker by its own numbering. `120_match_end` and `121_select_end` end at an `END` that runs in an arm of `MATCH` and in one of `SELECT CASE`, with status 0; `122_sub_end`, `123_function_end`, `127_method_end` and `128_constructor_end` end at an `END` in a procedure, in a method and in a constructor, and `127` and `128` have `RETURN` in the middle, with lines after it; `124_sub_end_worker` and `125_worker_sub_end` stopped with the run-time error of a worker that an `END` in a `SUB` reports or reaches, after their PASS lines; `126_worker_end` and `129_destructor_end` refused, each `END` with `END cannot be used in a WORKER: use RETURN` or with `END cannot be used in a DESTRUCTOR`; `130_destructor_sub_end` stopped with `Runtime error: END cannot be used in a DESTRUCTOR`, after its PASS line. `131_method_blocks` prints its PASS lines: `SELECT CASE`, `REPEAT`, `DO ... LOOP` with `EXIT DO`, `LOOP UNTIL`, `MATCH TYPE` in a `FOR EACH`, and `SELECT CASE` in a `FOR` in a `REPEAT`, each in a method with `RETURN` out of the middle; a string made in a loop; and a `MATCH TYPE` in a `SUB` and in a method, then a `SELECT CASE` at the top level (M32-R96, M32-R97). `132_routine_params` prints its PASS lines: a `TYPE` parameter and a string parameter of a constructor and of a method, the string after fifty others are made, and a `SELECT CASE` on a method's string parameter (M32-R98). `134` to `137` are what the parser mended: names that are keywords, bodies in bodies, and a `WITH` in a `WITH`. `150_flow` has each kind of block in each kind of routine (M32-R95, M32-R96). `151_try_flow` is `TRY` with jumps out of it, refused in the box as the other `TRY` programs are. `152_return_without_gosub` and `153_gosub_depth` stop with errors 3 and 7 (M32-R101). `154_calls` has each kind of call (M32-R98). `73_slice_assign` and `156_places` store into places of every shape (M32-R66). `157_ownership`, `158_memory_loop` and `162_worker_shared` have the memory (M32-R102); `160_deleted_object` stops with `Runtime error: Field access on a deleted object`, and `161_destructor_error` with an error in a destructor, which runs once. rr22's release build ran its 119 programs, up to `120_match_end`, on both processors, and all passed: 106 with its 8 of 8 and 120 with its 5 of 5; 121 and those after it have not run in a box yet | M32-R01 to M32-R05, M32-R09, M32-R11, M32-R17, M32-R19, M32-R26, M32-R31, M32-R42, M32-R62, M32-R65 to M32-R86, M32-R45 to M32-R52, M32-R54, M32-R87, M32-R89, M32-R90, M32-R91 to M32-R102 |
| `fasterbasic-workers` | `fb_workers` (`try_fasterbasic_workers()`): `SPAWN`, `SEND` of a `DOUBLE`, two answers by `MATCH RECEIVE` (a number and a string), `AWAIT` giving 7. Then the book's first example, its future in a variable never declared, which prints 144. Then five programs: a plain `RECEIVE` in a worker given a string, which stops the program at `AWAIT` with error 13; a plain `RECEIVE` in the program given a string; a worker never awaited, which stops the program at its end; the program's own `OUT OF DATA` after a worker has run, still with status 1; and `CANCEL` waking a worker that waits in `RECEIVE(PARENT)` | M32-R31, M32-R32, M32-R33, M32-R35, M32-R38 to M32-R44, M32-R61 to M32-R64 |
| `ports-fasterbasic` | `try_fasterbasic()`: a program's answer and typed input in a task window; `Examples.Greeter`'s Declaritive window; the IDE from `!Run`; Build for GamePane and for a command | M32-R14, M32-R16, M32-R19, M32-R20, M32-R58, M32-R59 |
| `fasterbasic-gfx` | `try_fasterbasic_gfx()`: the graphics statements in `!GraphTask` and on the game pane, by pixels | M32-R29, M32-R30 |
| `fasterbasic-sprites` | `try_fasterbasic_sprites()`: the sprites in both targets, by pixels | M32-R29 |
| `ports-fbide` | The IDE with FasterBASIC behind it: errors with their columns, F8, F9, F1, the run targets | M32-R60 |

Five checks run on the host by hand, and are not in `tests/suites.tab`:

| Check | What it checks | Requirements |
|---|---|---|
| `zfb2026/tests/runtime-timers/build.sh` | The runtime's Zig built for the host and linked with its C and a driver (`timers_test.c`) that calls the timers as generated code does: a one-shot `AFTER` that is stopped before it sends sends nothing and its stop returns at once, one-shots of 50 to 250 MS stopped in the last piece of their sleep send nothing, the end does not wait for a timer that has not sent, and 64 timers are on at once. After 200 one-shots the address space has grown by under 4 MB, and after a storm of four threads that start and stop short timers at once, nothing comes after the end, every place is free and no thread of a timer is left. Two workers start two timers each and `TIMER STOP 1` in one of them stops its first alone; `CANCEL` stops a worker's timers while it is still running; `AWAIT` returns with timers sending to the worker's queues. A worker that starts an `AFTER` of 100 MS to `PARENT` and returns at once sends nothing, and its `AWAIT` returns at once; one that waits for it sends it while it still runs. A stop of 40 `EVERY`s ten times over, while another set starts 120 one-shots and stops none, stops only its own: every one-shot is sent. The driver is run once more under macOS's GuardedMalloc, where a push into a freed queue faults. An `EVERY` of 10 MS in a child process stopped whole for a second and let go has a few messages at its first look, not the hundred that were missed, and goes on at its rate; an `EVERY` that nobody reads for 500 ms finds its queue full at 256 and is stopped in time; the end stops one too; an `AFTER` to a full queue is stopped without a message, and is sent when room is made. The runtime takes microseconds: an `AFTER` of 0 sends at once, an `AFTER` below 0 and an `EVERY` of 0 and of -5 are refused with -2 and send nothing, an `AFTER` of 4000 µs sends nothing in its first 2 ms, an `EVERY` of 1500 µs and one of a frame, 16667 µs, keep their rates, and at the end `msg_metrics_check_leaks()` finds nothing left. The runtime's one conversion of a duration (`timer_duration_us()`): each unit exactly when whole, a value rounded once half away from zero, -2 for what is not a number, is below 0, does not fit or has no such unit, the whole table against a model of its rule written in the driver; an `AFTER` whose duration rounds to 0 sends at once, and an `EVERY` is refused. The stops of these run in a thread of their own with a wait of two seconds, so that one that does not return is a FAIL and not a hang. Each check on a time is one a slow machine cannot fail. A worker whose queues cannot be made never runs: the program stops with the error at `HASMESSAGE`, at a plain `RECEIVE`, at `MATCH RECEIVE`'s pop and at `AWAIT`, and none of the looks gives an answer; each look is made in a child of the driver's, as the stop ends the program. The programs 105 to 119 of the core suite reach the timers; none has run in a box yet | M32-R50 to M32-R54, M32-R62, M32-R87 to M32-R90 |
| `tests/fbparse.py` | Every FasterBASIC program the suites hold, ROSLIN's `.a75` files and the book's examples go through the compiler's own lexer and parser (`lib/compiler/basic/fbparse.zig`); the programs with a fault on purpose are refused at their line | M32-R02, M32-R03 |
| `tests/fbkeywords.py` | No name in those programs is a keyword of `initKeywordMap` that the parser has a rule for | M32-R02 |
| `tests/fbswitch.py` | Which statement nodes the code generator's switch drops, and that every dropped graphics statement is one the book says does nothing; each sprite command has a runtime function | M32-R13 |
| `fasterbasic-matrix` | 232 programs, each with one kind of statement or value in each routine and block it may stand in, about 28,000 places in all (zfb2026's `tests/matrix`, written out at staging). Each runs by `bin/fasterbasic` alone (`tests/fbbooktest.c`), and must print just what `matrix.py` says. `python3 -I tests/matrix/matrix.py` runs them on the Mac | M32-R95 to M32-R99 |
| `zfb2026/tests/host/refused.py` | On the Mac: each program of `tests/refused` is refused with just the messages in the file beside it | M32-R99, M32-R100 |
| `zfb2026/tests/host/names.py` | On the Mac: every runtime routine that the code generator can call is in the table of names that the box's JIT looks in, made as `box/build.sh` makes it, but for those listed there as absent | M32-R09 |
| `tests/lhcheck.py` | Each file of `apps/langs` compiles with the Makefile's own command line for each target | M32-R30 |

The book's programs are run by the suite `fasterbasic-book` (`tests/fbbooktest.c`, `tests/fasterbasic-book.py`). The build of each target checks M32-R55 to M32-R57. No suite covers `SHELL`, `PEEK` of unmapped memory or `READY`, so M32-R26, M32-R28 and M32-R34 have no test. Of M32-R62, the waits at `MATCH RECEIVE` and at `HASMESSAGE` have no test. M32-R47 to M32-R54 and M32-R87 to M32-R90 describe the timers. `105` to `115` of the core suite reach them through `AFTER` and `EVERY`, and would show M32-R46 to M32-R49, M32-R52, M32-R54 and M32-R87 to M32-R90 when they pass; `116` to `119` would show M32-R50 and M32-R51. All fifteen passed on both processors in rr22's release build. M32-R53 has no program: the runtime's own part of each is shown by the host check above.

## 15. Known limitations

- `TRY` does not compile in this build. The code generator calls `_setjmp`, which the JIT's symbol table does not hold (`box/mksymtab.sh`), so the program is refused with `Error: the box's runtime has no _setjmp`. The other facilities the book's appendix "What this build provides" lists as "Does not compile" are refused the same way, each with the routine it lacks.
- ~~`AFTER`, `EVERY` and `TIMER STOP` are parsed and then dropped by the code generator (section 8.5), so no program reaches the runtime's timers and M32-R47 to M32-R54 are not met.~~ Mended for all three (section 8.5): the code generator compiles them, and `105` to `119` of `tests/basic` reach the timers, and passed on both processors. In the runtime:
  - ~~a one-shot `AFTER` cannot be stopped: its thread sleeps out its delay without looking at its cancel flag (`timerThreadFn()`), and `timer_stop()` waits for it;~~ Mended: the one-shot sleeps as an `EVERY` does, in pieces with a look at its flag before each and after the last (the first mend looked before each piece only, so a stop in the last piece was missed and a one-shot of 100 ms or less could not be stopped), and one that is stopped frees the message it would have sent (M32-R51).
  - ~~`basic_runtime_cleanup()` calls `timer_stop_all()`, which joins every timer thread, so a program waits at its end for each pending `AFTER`;~~ Mended with it: the end's stop ends the sleep at once, and the join is short (M32-R52). Both are shown by the host check of section 14, `zfb2026/tests/runtime-timers/build.sh`; not in a box.
  - ~~A timer pushed with `SEND`'s `msg_queue_push()`, which waits for room without a look at the timer's flag: an `EVERY` that nobody read filled its queue and then waited in the push, and neither `TIMER STOP` nor the program's end returned.~~ Mended: `timerPush()` (section 8.5). An `EVERY` skips the tick when the queue is full; an `AFTER`'s wait ends with a stop, the end or a closed queue;
  - ~~`CANCEL` of a worker sets only its queue's flag (`basic_worker_cancel()`), and leaves its timers running;~~ Mended (M32-R53): it stops them, and so does the worker's own thread when the worker returns;
  - ~~`timer_stop()` takes the slot's index from 0, and a slot is reused when its timer ends, which is not "the Nth timer started";~~ Mended (M32-R50): the program and each worker number their own timers from one, and no number is used again;
  - ~~Three faults of the places: a one-shot that ended by itself left its thread joinable and never joined, so each kept its stack (31 KB on a Mac, and 16 MB of address space with the box's libc, where a joinable thread's stack is unmapped only by a join); the thread's handle was stored after the thread had started, so a quick one's stale handle could go into another timer's place; and `timer_stop()` marked the place free again after its join, by which time another timer could have taken it. In the storm of the host check the old runtime aborts in `Thread.join()`.~~ Mended (section 7.7): the thread alone gives its place back;
  - ~~A stop of several timers could stop another starter's: `stopWhich()` marked the places named and then stopped each in turn, reading the place's id at that moment. A wait for an earlier place let the lock go, and by then another starter's timer could have taken a later place, whose flag was then set. Before the mend, up to a quarter of the one-shots of another set were never sent in the host check's race.~~ Mended (section 7.7): each named place's id is kept in the first pass, and the second pass only waits for a place while it still has that id;
  - ~~`basic_worker_start()`, when the worker's set of timers could not be made, marked the worker done without a thread, and `release()`, reached on every path that ends the program, joined a thread that was never made. The result of `pthread_create()` was not looked at, so a thread the system refused left `AWAIT` waiting for ever.~~ Mended: `release()` joins only a thread that was made (`started`), and a thread the system does not give marks the worker as one that stopped on an error, as a set that cannot be made does. Before the second mend a worker that got no thread was never reported, and the program ended with 0. Shown once, by hand, with a copy of the bridge in which each failure is forced, through `basic_jit_exec()`: the program stops with the error, awaited or at its end, and its end frees the worker. The guard is not run by the host check, as nothing there makes either fail;
  - ~~The worker that could not be started kept its two queues open, so a plain `RECEIVE` or a `MATCH RECEIVE` on it waited for ever and never found the error: only `AWAIT`'s wait ended.~~ Mended: `not_started()` closes both queues, as the thread of a worker that stopped on an error does. With the forced copies, both waits stopped the program with the error within 2 ms, where before the mend they were stopped by an 8-second limit;
  - ~~A queue that `msg_queue_create()` could not give was not looked at: the worker ran with no queue, the program's plain `RECEIVE` on it gave 0 and went on, and what the worker sent was dropped without a word.~~ Mended: it is as a set or a thread that cannot be made (`not_started()`, "out of memory"), and a plain `RECEIVE` with no queue looks for the error first. Seen with a forced copy, through `basic_jit_exec()`: before, `RECEIVE` gave 0, `AWAIT` gave 0 and the program's status was 0; after, the program stops with the error and status 1 at the `RECEIVE`. `HASMESSAGE` with no queue answered 0 until 22 December 2026: `basic_worker_hasmessage_from_worker()` returned on the missing queue before its look for a worker that had failed. It looks first now, and the runtime's driver shows each of the four looks stopping the program (`tests/runtime-timers/timers_test.c`, each look made in a child of the driver's).
  - ~~frame timers count `timer_tick_frame()` calls, which only the macOS graphics make;~~ Mended (M32-R48): the timers by frames, their table and `timer_tick_frame()` are deleted. Nothing called them: in the live tree only `basic_runtime_cleanup()` called `timer_frame_stop_all()`, and `gfx_signal_vsync` is nowhere. A frame is a sixtieth of a second by the clock, which the compiler turns into microseconds;
  - ~~`AWAIT` frees a worker's queues (`msg_drain_and_destroy()`), and a timer thread still holding one would push into freed memory.~~ Mended (M32-R54): the timers sending to them are stopped first.
- A plain `RECEIVE` of a message that is not a `MSG_DOUBLE` raises error 13 and stops the program (M32-R40). `SEND f, 21` and `SEND f, 21.0` both send an integer (M32-R12), so a plain `RECEIVE` of either stops the program; a `DOUBLE` variable or `MATCH RECEIVE` is needed. The design's `EVERY 1 FRAMES SEND PARENT, 1.0` sends an integer for the same reason.
- ~~`HASMESSAGE(f)` in the program gave 1 always, for a time: `basic_worker_hasmessage_from_worker()` wrote its answer after the look for a worker that had stopped on a run-time error, and that returns when the worker has not. A program that polled with `HASMESSAGE` and then said `RECEIVE` waited there.~~ Mended: the answer is what the queue has (M32-R42), and the look stops the program only for a worker that failed (M32-R62). `104_hasmessage`, in the core suite, shows both.
- `CANCEL` puts a `MSG_SIGNAL` on the worker's queue. A plain `RECEIVE(PARENT)` gives 0 for it (M32-R40), but a `MATCH RECEIVE(PARENT)` takes it as a message of no arm, so its `CASE ELSE` arm runs, and `HASMESSAGE(PARENT)` gives 1 for it.
- At the program's end the runtime waits 200 ms in all for the workers never awaited and leaves one still running to the process's end (M32-R63): that one is not joined, and a run-time error it meets after the wait is not reported. Up to 64 contexts are recorded (`MAX_LIVE_BRIDGE_HANDLES`); a worker beyond them is not stopped, waited for or reported at the end.
- A future can be awaited once. `AWAIT` frees the context, and a second `AWAIT`, `SEND` or `RECEIVE` on it uses freed memory.
- The line in a run-time error, and `ERL`, are always 0: no generated code calls `basic_set_line()`.
- Objects that refer to each other in a ring are not let go while the program runs. Their destructors run at its end.
- A memory fault in a worker is caught by the host's handler on the worker's thread, which jumps into the program's `sigsetjmp()` in `fasterbasic.c` from that thread (M08-R17). The runtime's error state is each thread's own now; the host's jump is not.
- `SYS` reports only V among the flags (M32-R25).
- ROSLIN's host does not call `fbc_box_stop()`. Escape in a task window or in the IDE ends the process (M09, section 3.18).
- `fasterbasic` is built only for Linux, not for the Mac host (HLD-R27 asks for the Mac where a program needs no low memory).
- The editor core in the library (`fbed_*`) is not used.

Where the book and the code differ:

- The book's [workers](../../ROSLINLANG/fasterbasic/language/12-workers.md) and [limits](../../ROSLINLANG/fasterbasic/appendix/02-limits.md) give 8 arguments to a worker. The worker runtime keeps 16 values (`BASIC_WORKER_MAX_ARGS`) and drops the rest without a word; nothing checks the number.
- The book's `CANCEL` sets a flag and wakes a plain `RECEIVE`. The code also puts a cancel signal on the worker's queue (M32-R43), which a `MATCH RECEIVE(PARENT)` takes as a message of no arm.
- The book's [appendix](../../ROSLINLANG/fasterbasic/appendix/03-roslin-build.md) puts `AFTER`, `EVERY` and `TIMER STOP` under "Does nothing": what the code did for all three until they were compiled (section 8.5), and not the decided behaviour of M32-R47 to M32-R54. The appendix is to change with the book's text on timers.
- The book says a line may start with a line number, and that a line number is a target for `GOTO` ([lexical structure](../../ROSLINLANG/fasterbasic/language/01-lexical-structure.md#line-numbers)). The open faults, each struck as it is mended:
  - ~~A class's lines: a field, a `CONSTRUCTOR`, `METHOD` or `DESTRUCTOR` line, and `END CONSTRUCTOR`, `END METHOD`, `END DESTRUCTOR` and `END CLASS` with a number. The line was skipped whole, or read as `END` and a name. Mended (M32-R73).~~
  - ~~A [`WITH`](../../ROSLINLANG/fasterbasic/language/08-user-defined-types.md#with) block's lines, in both its forms: `.Field = value`, a statement and `END WITH` with a number did not compile, `Unexpected token at start of statement`. Mended (M32-R74).~~
  - ~~A [`MATCH TYPE`](../../ROSLINLANG/fasterbasic/language/10-lists-and-hashmaps.md#match-type) block's lines, and a [`MATCH RECEIVE`](../../ROSLINLANG/fasterbasic/language/12-workers.md#match-receive) block's: a line of an arm, `CASE ELSE` and `END MATCH` with a number did not compile, `Unexpected token at start of statement`. Mended (M32-R75).~~
  - ~~A jump to a number that no line has, and an `ON` naming a label that is not defined: the program compiled and ended where the jump was, without an error. Refused now with the book's words (M32-R80).~~
  - ~~A numbered line inside a block was no target for `GOTO`, and neither was a numbered closing line, `NEXT`, `WEND`, `UNTIL` or `LOOP`: the CFG maps the numbers of top-level lines only, so the jump went to an unresolved target and the program ended there without an error. Refused now, with a message that says the line is inside a block, or closes one, and cannot be a target (M32-R80).~~
  - ~~A number given to a line without one was a target: a jump or a `RESTORE` to that number went to the line that was given it, before the line written with it, and a jump to a line of the entry block did not compile. Mended (M32-R81).~~
  - ~~A line written 0 was no target: a jump to 0 ended the program in silence, a target 0 of an `ON` gave its place to the next target, and `RESTORE 0` was a `RESTORE` without a number. Mended (M32-R82).~~
  - ~~A `RESTORE` to a number that no line has, or to a label that no line defines, was taken for a `RESTORE` without a number, and nothing was said. Refused now (M32-R83).~~
  - ~~Two lines could be written with one number: the program compiled, ran both in the order of the file, and a jump to the number went to the first. Refused now (M32-R84).~~
  - ~~`DATA` inside a block was not collected: the pre-scan for DATA walked a line's own statements only, so a `READ` took a later value, or ran past the end. Collected now, in the order of the program (M32-R85).~~
  - ~~A `RESTORE` to a line without `DATA` of its own, to a line inside a block, or to a label with no `DATA` after it went to the first value. Mended (M32-R86).~~
  - `DATA` inside a `SUB`, a `FUNCTION`, a `WORKER` or a `CLASS` is not collected: the pre-scan does not walk their bodies (M32-R85). The book says nothing of `DATA` or of `READ` inside a procedure, so whether it is to be collected is not decided; a `READ` there reads the program's table.
  - Whether a numbered line inside a block should be a target of a jump is not decided: it is refused (M32-R80), where a label inside a block can be jumped to.
  - ~~A jump to a numbered line of the program's entry block, the first line and every line before the first block opens, failed LLVM's verification: `Entry block to function must not have predecessors`. Mended (M32-R77).~~
  - ~~[`IF condition THEN line`](../../ROSLINLANG/fasterbasic/language/04-control-flow.md#if) did not jump: the parser keeps the line in `IfStmt.goto_line` and gives the arm no statement, and the CFG gave the arm a fall to the end of the `IF` only, so the program went on at the next line whether the condition was true or false. Mended (M32-R78).~~
  - ~~[`ON expression GOTO` and `ON expression GOSUB`](../../ROSLINLANG/fasterbasic/language/04-control-flow.md#on) did not jump, with labels or with line numbers: the parser put every target in one list and left the two empty that the CFG builder reads, so no target was found and the statement fell through to the next line. The book's own example there printed nothing. With one target by number before the statement and one after it, the two were then swapped. Mended (M32-R79).~~
- The book's `KEYS` and `HASKEY` take any [`HASHMAP`](../../ROSLINLANG/fasterbasic/language/10-lists-and-hashmaps.md#hashmap). One declared `AS HASHMAP` as a parameter of a `SUB` or a `FUNCTION` is passed to a function of the name: the generator has no entry for a parameter among its hashmaps. One that is a field of a `TYPE` is made wrong in both forms. Neither is in a program of the book or of the core suite.

## 16. Related documents

- [Glossary](../glossary.md) and [the high-level design](../01-high-level-design.md), in particular [the kinds of program](../01-high-level-design.md#12-the-kinds-of-program).
- [FasterBASIC on ROSLIN](../../ROSLINLANG/fasterbasic/README.md), the book, with [what this build provides](../../ROSLINLANG/fasterbasic/appendix/03-roslin-build.md).
- [Language runtimes](M08-languages.md), for the host hooks, bundles and the run targets.
- [Development tools](M09-dev-tools.md), for the IDE and Build for.
- [BBC BASIC](../key/K15-bbc-basic.md), ROSLIN's other BASIC.
- [The SWI layer](../key/K05-swi-layer.md), [GraphTask](M06-graphtask.md), [the game pane](M07-gamepane.md), [task windows](M05-taskwindow-throwback.md) and [Declaritive](../key/K13-declaritive.md).
- [Build and test](../key/K20-build-test.md).
- `src/zfb2026/design/BOX_PORT.md`, the port's design.
