# M33 BCPL: the compiler, its type inference and memory

The goal of ROSLIN's BCPL is to capture the original flavour of BCPL and to provide an optimising compiler. It extends BCPL with some subtle type inference that tracks what is held in each variable, because machines now have floating point and SIMD types that are real machine types and must be recognised. It also extends BCPL with lists and objects, to make programming in it easier, especially with respect to memory. The compiler is MacBCPL, written in Rust, which makes code with LLVM 22 through the inkwell crate. Its runtime is Rust too. Both come from [BOX](../glossary.md#b)'s MacBCPL repository and are built into one static library, `libbcpl-box.a`. ROSLIN links that library into `bcpl`, a static Linux program in the application `!BCPL`, which compiles a program each time it is run and runs it in the same process, in a [task window](../glossary.md#t), in [GraphTask](../glossary.md#g), on the [game pane](../glossary.md#g) or as a Wimp task, reaching RISC OS through [SWIs](../glossary.md#s). This document specifies the compiler, the optimiser, the type inference, the runtime and its memory, as the code has them, and the parts of ROSLIN that build and host them.

## 1. Purpose

The goal of ROSLIN's BCPL is to capture the original flavour of BCPL and to provide an optimising compiler. It extends BCPL with some subtle type inference that tracks what is held in each variable, because machines now have floating point and SIMD types that are real machine types and must be recognised. It also extends BCPL with lists and objects, to make programming in it easier, especially with respect to memory.

So a program in the classic manner, with `LET`, `VALOF`, `RESULTIS`, `SWITCHON`, `$(` and `$)`, `!` and `%`, `MANIFEST`, `GLOBAL` and `GET "libhdr"`, should compile as it stands, with the changes of a 64-bit word that the book lists. The same program may use floats without saying so at every use: the compiler sees that a variable holds a float, and makes float instructions for it. It may use packs, `PAIR` to `FOCT`, which are the machine's SIMD lanes, lists made of cells, and strings that know their length.

On ROSLIN the component exists so that such a program:

- compiles and runs from `*BCPL`, from a double-click on a file of type &A76, and from the IDE;
- calls RISC OS through `SYS`, `XSYS` and `SYSN`, with 64-bit registers;
- reads and writes RISC OS files as BCPL streams;
- draws through the `gamepane` and `riscos` library modules, and opens windows through the `declaritive` module;
- can be built by the IDE into one executable for a run target.

Today's compiler has the type inference, the optimiser, lists and objects. Objects (`CLASS`, `NEW`) are ROSLIN's own (sections 7.7 and 8.7), while the macOS compiler's are Cocoa's. Memory is managed by hand and by scope, without a collector (section 7.6).

The book, [BCPL on ROSLIN](../../ROSLINLANG/bcpl/README.md), is the language's manual. This document does not repeat it. It says how the code behaves, and where the book and the code differ the code is described and the difference is listed under [known limitations](#15-known-limitations).

## 2. Scope and context

Paths that start `src/MacBCPL` are in the MacBCPL checkout beside ROSLIN. Other paths are relative to `src/ROSLIN`. The component covers these files:

| File | Contents |
|---|---|
| `src/MacBCPL/src/newbcpl-lexer/src/lib.rs` | The keyword table (`KEYWORDS`) and the lexer |
| `src/MacBCPL/src/newbcpl-parser/src/parser.rs`, `ast.rs` | The recursive-descent parser, the precedence levels and the syntax tree |
| `src/MacBCPL/src/newbcpl-sema/src/lib.rs` | The checks and the type inference: `TypeHint`, `analyze_let()`, `compute_type_of()`, `binary_result()`, `merge_hints()`, `map_annotation_to_hint()`, `check_coercion()` |
| `src/MacBCPL/src/newbcpl-ir/src/lower.rs` | Lowering to the compiler's IR: the choice of integer or float instructions (`binop_to_ir()`), `LEN` and `FOREACH` by hint, the escape analysis (`escape_analyze_stmt()`, `esc_value()`, `esc_stmt()`, `esc_addr()`), the arenas (`strip_unused_arenas()`) and the release of owned strings |
| `src/MacBCPL/src/newbcpl-llvm/src/emit.rs` | The IR to LLVM IR: words, floats, packs (`build_simd_vector()`), string literals and their cache |
| `src/MacBCPL/src/newbcpl-llvm/src/boxjit.rs` | The box's back end: `linked_module()`, `unbound()`, `compile_box()`, `run_box()`, `box_end_run()`, `box_recover()`, and the JIT's memory manager (`alloc_code()`, `alloc_data()`, `code_pages()`) |
| `src/MacBCPL/src/newbcpl-runtime/src/builtins.rs` | The builtins: output, `WRITEF`, numbers, random numbers, the list cells (`__newbcpl_cons_alloc()`, `APND`, `CONCAT`, `__newbcpl_freelist()`), vectors (`alloc_vec_words()`, `GETVEC`, `__newbcpl_freevec()`, `__newbcpl_len()`), `JOIN`, the builtin table and its lower-case names |
| `src/MacBCPL/src/newbcpl-runtime/src/heap.rs` | The manual heap (`bcpl_heap_alloc()`, `bcpl_heap_free()`) and the arenas (`bcpl_arena_enter()`, `bcpl_arena_free()`, `bcpl_arena_reset()`, `__newbcpl_alloc_rec_arena()`, `bcpl_promote()`) |
| `src/MacBCPL/src/newbcpl-runtime/src/objc_box.rs` | The box's strings (`box_string()`, `bcpl_str_len()`, `bcpl_str_char()`, `bcpl_str_release()`), and Objective-C refused (`no_objects()`) |
| `src/MacBCPL/src/newbcpl-sema/src/objects.rs`, `src/newbcpl-ir/src/objects.rs`, `src/newbcpl-llvm/src/objects.rs`, `src/newbcpl-runtime/src/objects.rs` | Objects: the checks and the table of classes (`analyze_native()`, `ObjectTable`); the lowering and what a routine does with an object it is given (`captures()`); the class descriptors and the calls (`emit_classes()`, `emit_obj_call()`); the memory and the lookups by name (`Pool`, `bcpl_obj_*`) |
| `src/MacBCPL/box/tests/classes`, `box/src/hostrun.rs` | The tests of classes, and `bcpl-run`, which runs this edition on a Mac |
| `src/MacBCPL/src/newbcpl-runtime/src/riscos.rs` | `SYS`, `XSYS`, `SYSN`, `XSYSN`, `SWINUMBER`, `SYSFLAGS`, `ERRNUM`, `ERRTEXT`, `CSTR`, `ADDR`, the streams and `STOP` |
| `src/MacBCPL/src/newbcpl-runtime/src/rosbox.rs` | The hooks, `finish()`, the streams over `OS_Find` and `OS_GBPB`, `rdch()`, the SWI call (`raw_swi()`), and the system allocator (`sys_alloc_zeroed()`, `sys_free()`) |
| `src/MacBCPL/src/newbcpl-runtime/src/gc.rs`, `brk.rs` | The old collector, which nothing allocates from, and `BRK`'s report |
| `src/MacBCPL/box/src/lib.rs`, `bcpl_box.h`, `exports.txt` | The library's C interface: `bcpl_box_run()`, `GET`, the library modules, the errors |
| `src/MacBCPL/box/build.sh`, `box/lib/riscos.bcl`, `box/lib/declaritive.bcl`, `modules-active/libhdr.bcl`, `maths.bcl`, `geom.bcl`, `box/app/!BCPL` | The library's build, the library modules and BOX's application directory |
| `apps/langs/bcpl.c` | ROSLIN's host program `bcpl` |
| `apps/langs/langhost.c`, `bundle.h` | The hooks shared by the compiled languages, specified in [the language runtimes](M08-languages.md#38-the-compiled-languages) |
| `apps/langs/lib/bcpl/gamepane.bcl` | ROSLIN's game pane module |
| `apps/langs/BCPL/!Boot,feb`, `!Run,feb`, `!Help,fff`, `Examples/` | ROSLIN's `!Boot`, `!Run` and `!Help`, and ROSLIN's own examples |
| `apps/langs/langs.mk`, `tools/langlibs.sh`, `tools/langlibs.pin` | How the library and the program are built |
| `apps/ide/ide.cpp` (the `bcpl` row, `bcpl_kw`, `bcpl_builtins`, `bcpl_help()`) | BCPL's part of [the languages' IDE](M09-dev-tools.md#318-the-languages-ide) |

Several terms recur in this document:

- **The compiler** is the lexer, the parser, the checks and the lowering, in the crates `newbcpl-lexer`, `newbcpl-parser`, `newbcpl-sema` and `newbcpl-ir`, with `emit.rs`.
- **The type inference** is the part of `newbcpl-sema` that gives each expression and variable a hint, and the parts of the lowering that choose instructions and routines by it.
- **The optimiser** is LLVM's pass pipeline, which `linked_module()` runs, and the compiler's own choices of arenas and owned strings.
- **The runtime** is `newbcpl-runtime` built with the feature `rosbox`, which the generated code calls by name.
- **The library** is `libbcpl-box.a`, the compiler, LLVM's MCJIT glue and the runtime in one object.
- **The host** is the program that links the library and gives it its hooks. On ROSLIN it is `bcpl`.
- **The hooks** are `struct bcpl_box_hooks` in `bcpl_box.h`: `write`, `read`, `swi`, `swi_number`, `file_load`, `file_kind`, `arena_grow` and `swi64`.
- **A hint** is a `TypeHint`: `Word`, `Int`, `Float`, `String`, `Null`, `Pair`, `FPair`, `Quad`, `FQuad`, `Oct`, `FOct`, `List`, `Vec`, `FVec`, `Object`, `Function` or `Unknown`.
- **An arena** is a stack of memory chunks that belongs to one function or one `{ }` block, and is freed whole when it ends.
- **The heap** is the runtime's manual heap: blocks from the system allocator, each with a header, freed only by `FREEVEC`.
- **A cell** is a list cell: two words, the value and the next cell's address.

Other terms, such as [SWI](../glossary.md#s), [X bit](../glossary.md#x), [VDU](../glossary.md#v), [Declaritive](../glossary.md#d), [musl](../glossary.md#m) and [file type](../glossary.md#f), are defined in the glossary.

```mermaid
flowchart TD
    Src["source, type &A76"]
    Host["bcpl: apps/langs/bcpl.c"]
    Run["bcpl_box_run: box/src/lib.rs"]
    Lex["lexer and parser, GET expanded"]
    Sem["checks and type inference"]
    Low["lowering: instructions by hint, escapes, arenas"]
    Mods["library modules named in the text"]
    Emit["LLVM IR, modules linked"]
    Jit["LLVM passes and MCJIT"]
    Prog["the program's machine code"]
    RT["runtime: builtins, heap, arenas, cells, strings"]
    Box["riscos.rs and rosbox.rs: SYS, streams"]
    LH["langhost: lh_write, lh_swi64"]
    Lib["libriscos: SWIs, files, game pane"]
    Src --> Host --> Run --> Lex --> Sem --> Low --> Emit --> Jit --> Prog
    Mods --> Emit
    Prog --> RT
    Prog --> Box
    Box -- "hooks" --> LH
    LH --> Lib
```

[The language runtimes](M08-languages.md) describe the run of a compiled language's program, bundles and the run targets. [The development tools](M09-dev-tools.md) describe the IDE. This document describes what is BCPL's own.

## 3. Responsibilities

The component:

- reads a BCPL program and the files it includes with `GET`, and reports each error with its file and line;
- gives each expression and variable a hint, and uses it to choose integer or float instructions, packs, and the way `LEN`, `%` and `FOREACH` work;
- finds the library modules the program names, compiles them, renames their routines and links them with the program;
- makes LLVM IR, optimises it, and makes machine code for the processor it runs on, in the same process;
- refuses a program that calls a routine nothing defines, naming it, and a program without `START`;
- runs `START`, and ends the program on its return, on `STOP`, on a run-time error or on a fault without ending the host before it can report;
- provides the runtime: output, input, streams, numbers, strings, vectors, lists, packs and the memory they live in;
- places each vector that does not escape its function in an arena, and frees owned strings that do not escape;
- turns `SYS` and its relatives into calls of the host's 64-bit SWI hook;
- builds as a static library for `aarch64` and `x86_64` Linux, which ROSLIN links into `bcpl`;
- gives `!BCPL` its file type, its run and edit actions, its library and its IDE.

## 4. Requirements

Each requirement is written in EARS (the conventions are in `tools/spec.md`, section 3.1). Each names its part: the compiler, the optimiser, the type inference, the runtime, the allocator, `bcpl`, `!BCPL` or the IDE. Each traces to a [high-level requirement](../01-high-level-design.md#3-design-requirements) or to another component's requirement where one applies.

| Id | Requirement | Traces to |
|---|---|---|
| M33-R01 | The compiler shall take a program through the lexer, the parser with `GET` expanded, the checks, the lowering, LLVM IR, the linking of the library modules, LLVM's verifier, LLVM's passes and MCJIT, in that order, and shall make no code for a program that the lexer, the parser or the checks refused (`compile_and_run()`, `front()`). | |
| M33-R02 | The compiler shall read the source as Latin-1, one character for each byte, and shall skip a UTF-8 byte-order mark (`latin1()`, the lexer). | |
| M33-R03 | The lexer shall read a keyword only in capitals, and shall take the space, tab, line feed, carriage return and form feed as white space and no other byte (`KEYWORDS`, `is_ascii_whitespace`). | |
| M33-R04 | When a program says `GET "name"`, the compiler shall look beside the including file for the name with each `.` turned into `/`, then `name/bcl`, `stem/bcl` and `stem`, then in the library for `name.bcl`, `stem.bcl` and `name`, and shall take the first that exists (`Src::get()`). | |
| M33-R05 | If `GET`s nest more than 32 deep, then the compiler shall report `GET nesting is more than 32 deep (a GET that includes itself?)` and make no code (`parse()`). | |
| M33-R06 | If the lexer, the parser or the checks report errors, then `bcpl_box_run()` shall print each as `FILE:LINE: error: MESSAGE`, at most 50 followed by `(more errors not shown)`, and return -1 (`report()`). | |
| M33-R07 | The compiler shall link a library module `stem.bcl` when the program's text, or the text of a module already linked, holds `stem_` not after a letter, digit, `_` or `.`, and shall rename each of the module's routines `stem_name` (`names_module()`, `library_modules()`, `linked_module()`). | |
| M33-R08 | If the linked module calls a function that neither the module, the runtime's builtin table nor `dlsym()` defines, then the compiler shall make no code and report `no such routine: NAMES` at line 0 (`unbound()`). | HLD-R04 |
| M33-R09 | If the linked module has no `START`, then the compiler shall report `the program has no START` and run nothing (`run_box()`). | |
| M33-R10 | The optimiser shall run LLVM's `default<On>` pipeline, with n the level that `-O1` to `-O3` gives, or 2 when none is given, and shall run no passes at `-O0` (`linked_module()`, `compile_and_run()`). | |
| M33-R11 | The compiler shall make the program's code with MCJIT, in LLVM's large code model, with frame pointers kept, for the processor it runs on (`run_box()`). | HLD-R01 |
| M33-R12 | The allocator shall place the JIT's code in pages from 4 GB up to &170000000 where the kernel gives them, and elsewhere when it does not, and shall make them executable and not writable before the program runs (`code_pages()`, `finalize()`). | |
| M33-R13 | While there is no `arena_grow` hook and SWIs are 64-bit, the allocator shall place the JIT's data sections in pages beside its code (`alloc_data()`). | |
| M33-R14 | The type inference shall give a variable the hint of its first value, or of its `AS` annotation when it has one (`analyze_let()`, `map_annotation_to_hint()`). | |
| M33-R15 | The type inference shall give a variable declared with `FLET` the hint `Float` when its value's hint is `Int`, `Word` or `Unknown` (`analyze_let()`). | |
| M33-R16 | The type inference shall give a float constant, `FLOAT`, `FSQRT`, `FSIN`, `FCOS`, `FTAN`, `FABS`, `FLOG`, `FEXP`, `FRND`, `RND` and the dotted operators the hint `Float`, and a call of the program's own function the hint of its result (`compute_type_of()`, `binary_result()`). | |
| M33-R17 | When both operands of `+`, `-`, `*` or `/` have a float hint, the type inference shall make the float instruction, and otherwise the integer one (`binop_to_ir()`). | |
| M33-R18 | The type inference shall give `LIST(...)`, `TAIL(...)` and `CONCAT(...)` the hint `List`, and `JOIN(...)` and a string constant the hint `String` (`compute_type_of()`). | |
| M33-R19 | `LEN x` shall call `bcpl_str_len()` when `x`'s hint is `String`, `__newbcpl_cons_len()` when it is `List`, and `__newbcpl_len()` otherwise (`lower_unary()`). | |
| M33-R20 | `FOREACH` shall walk cells when the collection's hint is `List`, and words `v!0` to `v!(LEN v - 1)` otherwise (`lower_foreach()`). | |
| M33-R21 | If a value whose hint is `String` is read with `!` or `!#`, or one of its characters is assigned with `%`, then the checks shall refuse the program (`compute_type_of()`). | |
| M33-R22 | The compiler shall hold `PAIR`, `FPAIR`, `QUAD` and `OCT` in one 64-bit word, and `FQUAD` and `FOCT` in an LLVM vector of 4 or 8 lanes (`emit.rs`, `build_simd_vector()`). | |
| M33-R23 | The type inference shall not stop a program from compiling for a coercion it does not like; its warnings shall not be printed in this build (`check_coercion()`, `front()`). | |
| M33-R24 | The runtime shall bind every builtin to the JIT by its capital name and by the same name in lower case (`builtin_addresses()`, `run_box()`). | |
| M33-R25 | `bcpl_box_run()` shall return `START`'s result, -1 when the program did not compile, -3 when the compiler panicked, -5 when the program stopped with an error, and -6 for Escape (`bcpl_box_run()`, `compile_and_run()`). | M08-R17 |
| M33-R26 | When `STOP(n)` runs, the runtime shall end the program at once, by unwinding to `run_box()`, and `bcpl_box_run()` shall return n (`STOP`, `finish()`). | HLD-R04 |
| M33-R27 | If a run-time error ends the program, then the runtime shall print its message on the `write` hook and `bcpl_box_run()` shall return -5 (`finish()`, `compile_and_run()`). | |
| M33-R28 | `bcpl` shall take `[-c] [-t] [-d] [-O0..3] FILE [ARGUMENTS]`, shall print its syntax and exit 2 with no file, and shall exit 1 with `BCPL: FILE not found` when the file is not there (`main()` in `bcpl.c`). | M08-R17 |
| M33-R29 | When the program ends, `bcpl` shall exit with the result ANDed with 255, or with status 1 and its message on standard error for -1, -3, -4, -5 and -6 (`main()`). | M08-R17 |
| M33-R30 | If the program faults with SIGSEGV, SIGBUS or SIGILL, then `bcpl` shall catch it on a 64 KiB alternate stack, call `bcpl_box_recover()`, and print `BCPL: the program stopped: REASON (signal N, address &A, pc &P)` (`on_fault()`, `main()`). | M08-R17, HLD-R04 |
| M33-R31 | When the compiler reports `no such routine` for one name in the program's own file, `bcpl` shall print it as `FILE:LINE: error: no such name: NAME` at the line of the name's first use (`h_write()`, `first_use()`). | |
| M33-R32 | With `-c`, the compiler shall make the code in memory and run nothing; with `-t` it shall print `Compiled in N ms (front end M ms)`; with `-d` it shall print where the JIT placed its sections and `START` (`compile_box()`, `compile_and_run()`, `alloc_code()`). | |
| M33-R33 | `SYS` shall call the X form of the SWI through the host's `swi64` hook with R0 to R9 as 64-bit values from the vector, and copy the ten registers back to it (`call()`, `raw_swi()`). | HLD-R14 |
| M33-R34 | If a SWI called by `SYS` or `SYSN` returns an error, then the runtime shall end the program with `TEXT (error &N)` (`raise()`). | |
| M33-R35 | If a SWI called by `XSYS` or `XSYSN` returns an error, then the runtime shall return the error block's address, and `SYSFLAGS` shall give 1 until the next SWI (`XSYS`, `call()`). | HLD-R14 |
| M33-R36 | If `SYSN`, `XSYSN` names no SWI, then the runtime shall end the program with `SYSN: no SWI is called NAME` (`number_of()`). | |
| M33-R37 | `FINDINPUT`, `FINDOUTPUT` and `FINDAPPEND` shall open the file through `OS_Find` with &4C, &8C and &CC, buffer it in 4096 bytes, and give a stream from 3 up or 0 when it cannot be opened (`open()`). | |
| M33-R38 | When the program ends, the runtime shall close every file stream it opened and select the console again (`close_all()`, `reset_run()`). | |
| M33-R39 | `RDCH` from the console shall read a line through the `read` hook and give its bytes and then 10, and -1 at the end of the input (`rdch()`). | |
| M33-R40 | The allocator shall place a vector made by `LET name = VEC`, `FVEC`, `TABLE` or `FTABLE` whose name the escape analysis does not find escaping in an arena of its function or `{ }` block, and every other vector on the heap (`escape_analyze_stmt()`, `__newbcpl_alloc_rec_arena()`). | |
| M33-R41 | When a function returns, or a `{ }` block ends, by any edge, the allocator shall free its arena whole (`bcpl_arena_free()`, `emit_arena_free()`). | |
| M33-R42 | The optimiser shall remove the arena of a function that places nothing in it (`strip_unused_arenas()`). | |
| M33-R43 | The allocator shall give each heap block a 16-byte header with the mark `HEAP_MAGIC` and its size, shall zero the block, and shall record the block's address and size in its table of live blocks (`bcpl_heap_alloc()`, `TABLE`). | |
| M33-R44 | `GETVEC(n)` and its relatives shall give n + 1 zeroed words with n in the word before the first, or 0 when the system has no memory for them (`alloc_vec_words()`). | |
| M33-R45 | When `FREEVEC v` or `freevec(v)` runs, the allocator shall free the heap block whose vector is `v` when its table of live blocks holds it, taking the size from the table, and shall do nothing for 0 or for a `VEC` in an arena that is in use; it shall read nothing at `v` to decide (`__newbcpl_freevec()`, `heap_free_checked()`, `in_arena()`). | |
| M33-R46 | If the system allocator cannot give memory for a `VEC`, an arena chunk, a list slab or a string, then the runtime shall stop the program with `BCPL: the program stopped: out of memory (WHAT)` (`heap::out_of_memory()`). | HLD-R04 |
| M33-R47 | The runtime shall make list cells from slabs of 16 KB, each aligned to its size, with a header that holds the slab's free cells, its count of cells in use and a bit for each cell in use, and `FREELIST` shall return a list's cells to their slabs (`__newbcpl_cons_alloc()`, `cons_recycle()`, `__newbcpl_freelist()`). | |
| M33-R48 | The runtime shall give a string a 16-byte header, holding the mark `CBTS`, the length, a reference count and the capacity, followed by its Latin-1 bytes and a zero byte (`box_string()`). | |
| M33-R49 | The compiler shall make each distinct string constant once in a run, on its first use, and keep it until the run ends (`emit.rs` string cache, `bcpl_objc_nsstring_immortal()`). | |
| M33-R50 | When a function returns or a block, `{ }` or `$( $)`, ends, the compiler shall release each string that `JOIN`, `CSTR`, `ERRTEXT`, `riscos_getenv`, `declaritive_get` or `declaritive_model_get` made for a `LET` there and that does not escape, and shall set the name's slot to 0 (`is_plus_one_string_call()`, `emit_owned_object_releases()`, `emit_block_owned_releases()`). | |
| M33-R68 | When such a `LET` runs again before its block ends, such as in a loop's body, the compiler shall release the string that the slot holds from the pass before; the slot shall be zeroed once, in the function's entry block (`entry_alloca_zeroed()`, `emit_slot_release()`). | |
| M33-R69 | The compiler shall put every `alloca` in the function's entry block, so that a `LET` in a loop takes no new stack on each pass (`Builder::alloca()`). | |
| M33-R70 | The `declaritive` module shall give an event's strings (`ev!2` to `ev!4`) as kept strings, made once for each distinct text in a run (`__newbcpl_cstr_kept()`, `kept_string()`). | |
| M33-R51 | If the program sends an Objective-C message, then the compiler shall report ``a message to a Mac object, `[object message]`, works only on the Mac`` at its line (`analyze_native()`). | |
| M33-R71 | The compiler shall lay an object out as its class's descriptor in the first word, then the fields of the base class and then its own, 8 bytes each, 16 for `FQUAD` and 32 for `FOCT` (`native_table()`, `field_bytes()`). | |
| M33-R72 | When `NEW C(args)` runs, the runtime shall give zeroed memory for the object, and the code shall then give the fields their first values, the base class's first (`C::init`), and call the nearest `CREATE` with the arguments (`bcpl_obj_new()`). | |
| M33-R73 | The compiler shall call a method directly when it is reached by `SUPER`, is `FINAL` or private, or is overridden by no class of the program; from the method table when it may be overridden; and by a lookup of its name when the object's class is not known. In a library module only the first two kinds are direct (`native_call()`, `ObjTarget`). | |
| M33-R74 | If a member of nil is used, then the runtime shall stop the program with ``BCPL: the program stopped: line N: nil has no `NAME` `` (`bcpl_obj_nil()`, `emit_nil_check()`). | HLD-R04 |
| M33-R75 | If a method call through the table, a lookup by name, `AS_CLASS` or `DISPOSE` is given an object that has been freed and whose memory is not in use again, or a value that is not an object, then the runtime shall stop the program and say which, with the line (`class_or_stop()`). | HLD-R04 |
| M33-R76 | The compiler shall report the errors of the book's [list for classes](../../ROSLINLANG/bcpl/appendix/01-messages.md#classes) at the line of the class, member or use that is wrong (`check_declarations()`, `native_check_methods()`). | |
| M33-R77 | The type inference shall give a field the type of its `AS`, or of its first value, or the one type of everything assigned to it, and shall give the versions of a method in a class and the classes that extend it one type (`native_learnt()`). | |
| M33-R78 | When a `USING` statement ends, or the block of a `LET x = NEW C(...)` whose class is `MANAGED`, by any edge but a `GOTO`, the code shall dispose of the object, the last made first (`bcpl_obj_end()`). | |
| M33-R79 | When a block ends, the code shall free, without a word to the program, the memory of an object that a `LET` made there, whose class has no `RELEASE`, and which the compiler can prove that nothing holds (`escape_objects_*`, `captures()`, `bcpl_obj_free()`). | |
| M33-R80 | `DISPOSE(o)` shall call the nearest `RELEASE` of the object's class, set the object's first word to 0 and free its memory, and shall do nothing for nil (`bcpl_obj_dispose()`). When the program ends, the runtime shall free the objects that are left and call no `RELEASE`. | |
| M33-R81 | `ISMEMBER(o, C)` shall be true for an object of `C` or of a class that extends it, `AS_CLASS(o, C)` shall give `o` or stop the program, and `CLASSNAME(o)` shall give the class's name, unless the program has a routine of that name. | |
| M33-R82 | The compiler shall give the classes of a library module to the program, and to the modules that name it, as `module_Class` (`export_classes()`, `library_modules()`). | |
| M33-R52 | `box/build.sh` shall build `libbcpl-box.a` with cargo for `aarch64-unknown-linux-musl` or `x86_64-unknown-linux-musl`, with the C of its crates compiled by zig 0.15, against LLVM 22's static libraries with MCJIT, and shall refuse another zig. | HLD-R27 |
| M33-R53 | The library shall make every symbol local except the names in `box/exports.txt`. | |
| M33-R54 | `tools/langlibs.sh` shall build the library from the MacBCPL commit that `tools/langlibs.pin` names. | HLD-R27 |
| M33-R55 | `box/build.sh` shall put `libhdr`, `maths` and `geom` from `modules-active` and the `.bcl` files of `box/lib` in the library's `lib`, and `langs.mk` shall add `apps/langs/lib/bcpl/gamepane.bcl` to `!BCPL`'s `lib`. | |
| M33-R56 | `!BCPL`'s `!Boot` shall set `BCPL$Dir`, `Alias$BCPL`, `File$Type_A76` to `BCPL`, a run action that runs the file in a task window named `BCPL`, and an edit action that opens it in the IDE. | M08-R03, HLD-R26 |
| M33-R57 | `!BCPL`'s `!Run` shall start the IDE with `-lang bcpl` and any file it was given. | |
| M33-R58 | The IDE shall colour `bcpl_kw` as keywords, and shall give F1's help for a builtin from `bcpl_builtins`, and for `module_routine` from the module's opening comment or the comment above its `LET` (`bcpl_help()`). | |
| M33-R59 | `bcpl` shall give the library only the `write`, `read`, `swi_number`, `file_load`, `file_kind` and `swi64` hooks, so that the runtime's memory comes from musl's allocator (`hooks` in `bcpl.c`). | |
| M33-R60 | When a run starts and when it ends, the runtime shall close the streams, give back to the system the arenas left on the stack, the heap's blocks, the cell slabs and the kept strings, or forget them when they are in BOX's dynamic area, and reset the JIT's code pages (`reset_run()`, `heap::reset_run_state()`, `builtins::reset_run_state()`, `box_end_run()`). | |
| M33-R61 | If `FREEVEC` is given a vector that it freed already and that is still in the quarantine, then the runtime shall stop the program with `BCPL: the program stopped: FREEVEC: the vector at &A was freed already` (`__newbcpl_freevec()`). | HLD-R04 |
| M33-R62 | If `FREEVEC` is given an address that is not 0, not a live heap vector, not in the quarantine and not in an arena that is in use, then the runtime shall stop the program with `BCPL: the program stopped: FREEVEC: &A is not a vector that GETVEC gave` (`__newbcpl_freevec()`). | HLD-R04 |
| M33-R63 | When `FREEVEC` frees a block, the allocator shall keep it in a quarantine of the last 64 blocks freed, and of at most 1 MB while it holds more than one, before giving it back to the system (`heap_free_checked()`). | |
| M33-R64 | If `FREELIST` meets a cell that is free already, then the runtime shall stop the program with `BCPL: the program stopped: FREELIST: the list cell at &A was freed already (...)`, and if it meets an address that is not a cell of a slab, with `BCPL: the program stopped: FREELIST: &A is not a list cell`, before it writes to it (`__newbcpl_freelist()`). | HLD-R04 |
| M33-R65 | When every cell of a slab is free, the runtime shall give the slab back to the system, unless it is the only slab with no cell in use (`cons_recycle()`). | |
| M33-R66 | `GC()` shall do nothing and return 0; the runtime shall not bind `gc.rs`'s `__newbcpl_new_rec`, `__newbcpl_safepoint`, `__newbcpl_collect` and `__newbcpl_lookup_method` (`GC()`, `builtin_addresses()`). | |
| M33-R67 | If the program aborts with SIGABRT, then `bcpl` shall catch it as it catches a fault and print `BCPL: the program stopped: it ran out of memory, or the runtime gave up (signal 6)` (`on_fault()`, `main()`). | M08-R17, HLD-R04 |

## 5. Interfaces provided

### 5.1 The command

`*BCPL [-c] [-t] [-d] [-O0..3] <file> [<arguments>]` is `Alias$BCPL`, which runs `<BCPL$Dir>.bin.bcpl`. The options end at the first word that does not start with `-`, or at an unknown option, which is then taken as the file. The syntax line that `bcpl` prints leaves out `-d`.

| Option | Effect |
|---|---|
| `-c` | Compile only (`BCPL_COMPILE_ONLY`): the whole back end, the code made in memory and dropped. |
| `-t` | Print the compile time (`BCPL_TIMES`). |
| `-d` | Print where the JIT put its code, its data and `START` (`BCPL_DEBUG`). |
| `-O0` to `-O3` | LLVM's optimisation level (`BCPL_OPT(n)`). Without one the level is 2. |

The arguments after the file are collected by `bcpl` and passed to `bcpl_box_run()`, which drops them: a program cannot read them. [The language runtimes](M08-languages.md#38-the-compiled-languages) give the steps of a run, the fault handler, bundles and the exit statuses, which `bcpl` shares with FasterBASIC and Modula-2.

### 5.2 The file type and the application

| Item | Value |
|---|---|
| File type | &A76, `BCPL` (BOX's &A78 is Fireworkz's FzDraw on ROSLIN; `tools/retype.py` moves BOX's files to &A76) |
| `Alias$@RunType_A76` | `TaskWindow "<BCPL$Dir>.bin.bcpl %0" -name BCPL` |
| `Alias$@EditType_A76` | `Run <BCPL$Dir>.bin.ide -lang bcpl %*0` |
| `!Run` | Runs `!Boot`, then `<BCPL$Dir>.bin.ide -lang bcpl %*0` |
| `bin/bcpl` | The host program |
| `bin/ide` | The IDE ([development tools](M09-dev-tools.md#318-the-languages-ide)) |
| `lib` | `libhdr`, `maths`, `geom`, `riscos`, `declaritive` and `gamepane`, each a `.bcl` file |
| `Examples` | BOX's (`Bench`, `Files`, `Greeter`, `Hello`, `Mandelbrot`, `SWIs`) and ROSLIN's (`Bat`, `Lines`, `Primes`) |

### 5.3 The library's C interface

`bcpl_box.h` declares:

| Function | Effect | Result |
|---|---|---|
| `void bcpl_box_set_hooks(const struct bcpl_box_hooks *h)` | Copies the hooks | None |
| `void bcpl_box_set_library(const char *dir)` | Sets the directory of the library modules | None |
| `int bcpl_box_run(const char *name, int argc, const char *const *argv, uint32_t flags)` | Reads the file `name` through `file_load`, compiles it and, unless `BCPL_COMPILE_ONLY`, runs `START`. `argc` and `argv` are not used | `START`'s result, or -1, -3, -5 or -6 (M33-R25) |
| `void bcpl_box_end_run(void)` | Frees the JIT's engine, its code and its data | None |
| `void bcpl_box_recover(void)` | After a fault the host caught: clears the locks a fault left held, and ends the run as `bcpl_box_end_run()` | None |

`bcpl` gives these hooks:

| Hook | ROSLIN's function |
|---|---|
| `write` | `h_write()`: the one-name `no such routine` rewritten (M33-R31), then `lh_write()` |
| `read` | `h_read()`, over `lh_read_line()` |
| `swi_number` | `lh_swi_number()`, through `swix_number()` |
| `file_load`, `file_kind` | `lh_file_load()`, `lh_file_kind()` |
| `swi64` | `h_swi64()`, which calls `lh_swi64()` |
| `swi`, `arena_grow` | Not given: the 32-bit SWI and the dynamic area are BOX's |

### 5.4 The language

The statements, the operators, the builtins and their errors are the book's. The keyword table is `KEYWORDS` in the lexer; the IDE's `bcpl_kw` is the same list less `ASM`, with `ABSTRACT`, `CREATE` and `RELEASE`. `ABSTRACT` is not a keyword: the parser knows it only before `CLASS` or a method. The precedence is in `parser.rs`: level 7 `*`, `/`, `REM`, `*.` and `/.`; 6 `+` and `-`; 5 the shifts; 4 the comparisons; 3 `&`, `BAND` and `AND`; 2 `|`, `BOR`, `BXOR`, `OR`, `XOR`, `EQV` and `NEQV`; then the conditional `->`, which is right-associative.

## 6. Interfaces required

| From | What is used |
|---|---|
| LLVM 22, the NCL set (`caches/<cpu>/llvm-libs-box-ncl`) | IR, the verifier, the pass builder, the target machine and MCJIT, through inkwell and llvm-sys (`LLVMCreateMCJITCompilerForModule`, `LLVMCreateSimpleMCJITMemoryManager`, `LLVMAddGlobalMapping`) |
| Rust and cargo | The crates, for `aarch64-unknown-linux-musl` and `x86_64-unknown-linux-musl` |
| zig 0.15 | `zig cc` and `zig ar` for the crates' C, as `box/build.sh`'s `cc` and `ar` |
| [The language runtimes](M08-languages.md) | `langhost.c`'s hooks, bundles, `lh_program_name()`, `lh_bundle()`, `lh_fault_pc()` |
| [The SWI layer](../key/K05-swi-layer.md) | `swix_regs()` and `swix_number()`, behind `lh_swi64()` and `lh_swi_number()` |
| [Task windows](M05-taskwindow-throwback.md) | The run action's window, and the terminal behind `lh_read_line()` |
| [GraphTask](M06-graphtask.md) and [the game pane](M07-gamepane.md) | The VDU codes of the `riscos` module, and the GamePane SWIs of `gamepane.bcl` |
| [Declaritive](../key/K13-declaritive.md) | The SWIs of `declaritive.bcl` |
| [Development tools](M09-dev-tools.md) | The IDE, Build for, and `IDE$Dump` for the tests |
| [Build and test](../key/K20-build-test.md) | The Makefile's rules, `rosappstest` and `tests/suites.tab` |
| Linux and musl | `malloc` and `free` behind Rust's allocator, `mmap()`, `mprotect()`, `sigaltstack()`, `sigsetjmp()`, `/proc/self/exe` |

## 7. Data structures

### 7.1 A hint

`TypeHint` (section 2) is the type inference's view of a word. A hint is never stored at run time: every value is a 64-bit word, or for `FQUAD` and `FOCT` an LLVM vector, and the hint decides only which instructions and routines the compiler uses. `merge_hints()` joins the hints of the arms of a conditional or `VALOF`. `HD`, `TL` and `REST` give `Word` whatever their operand, except that of an `FVec` they give `Float`.

### 7.2 A vector

A vector is a block of words with its length in the word before its first. On the heap the block is a 16-byte header (`Hdr`: the mark and the block's size) and the payload, whose first word is the length; the vector's address is one word into the payload, so it is 8 more than a multiple of 16. In an arena the block is the same with the mark `ARENA_MAGIC`. `GETVEC(n)` and `VEC n` hold n + 1 words; `LEN` gives n.

The heap keeps a table (`TABLE` in `heap.rs`, behind a mutex): `live`, a hash map from each live block's payload address to its size, and the quarantine, a queue of the blocks `FREEVEC` freed last with a hash set of their addresses. `FREEVEC v` looks for `v - 8` (or `v` itself, for a payload that `bcpl_promote()` gave) in `live`, and frees only what it finds there, with the table's size: it never trusts the header in front of an address it was given. A freed block waits in the quarantine (M33-R63) so that its address is not given out again at once, and a second `FREEVEC` soon after the first is told apart from a first `FREEVEC` of a new block. Each `GETVEC` and `FREEVEC` costs one hash insertion or removal.

### 7.3 A list

A list is 0, or the address of a cell: `hd` at offset 0 and `tl` at offset 8, with no header. The cells come from slabs of 16 KB, each aligned to 16 KB, so a cell's slab is its address with the low 14 bits cleared. A slab's first 11 cells' room is its header (`SlabHdr`): its free cells, linked through `tl`; how many cells are in use; its links in the pool's list of slabs that have free cells; and a bitmap of 1024 bits, one for each cell in use. The other 1013 cells are given out. The pool (`ConsPool`, thread-local) has that list of slabs and a hash set of every slab's address.

`__newbcpl_cons_alloc()` takes a cell from the first slab with a free cell, or from a new slab, and sets its bit. `FREELIST` checks each cell before it reads its `tl`: its slab must be in the set and its bit set (M33-R64); then the bit is cleared, `hd` is set to 0 and the cell goes back on its slab's free list. A slab whose cells are all free goes back to the system, except one, kept so that a loop that makes and frees a list does not take and give back a slab on each pass (M33-R65).

### 7.4 A string

A string is the address of its first byte. Before it is a 16-byte `StrHdr`: the mark `CBTS`, the length in 32 bits, a reference count and the capacity; after it a zero byte. `bcpl_str_release()` frees it when the count reaches 0. A kept string (`kept_string()`, for `__newbcpl_cstr_kept()`) is one of a table of the run's strings by their bytes, made once for each distinct text, with a count that a release never brings to 0; the table is emptied at the end of the run. A string constant is cached in a private global of the module, made on its first use with a count that keeps it to the end of the run. `__newbcpl_len()` and `bcpl_str_len()` tell a string from a vector by its mark.

### 7.5 An arena

An arena (`Arena` in `heap.rs`) is a list of chunks, the first 1 KB and the others 64 KB or the size asked for, each from the system allocator and zeroed when it is made. Allocation bumps a pointer, 16 bytes aligned. The arenas are a thread-local stack (`ARENA_STACK`): `bcpl_arena_enter()` pushes one and gives its index, and `bcpl_arena_free(i)` truncates the stack to i, so an exit that skips inner frees still frees them.

### 7.6 The memory model

| Kind | Made by | Lives in | Freed by |
|---|---|---|---|
| A local, a parameter | The function | The machine stack | Its return |
| A `VEC`, `FVEC`, `TABLE`, `FTABLE` that does not escape | `LET name = ...` | Its function's or block's arena | The function's return or the block's `}` |
| Any other vector, and `GETVEC` | `__newbcpl_alloc_rec()`, `alloc_vec_words()` | The heap | `FREEVEC`, or the process's end |
| A list cell | `LIST`, `APND`, `CONCAT` | A 16 KB slab of cells | `FREELIST` returns it to its slab; an empty slab goes back to the system (M33-R65) |
| A string from `JOIN`, `CSTR`, `ERRTEXT`, `riscos_getenv`, `declaritive_get`, `declaritive_model_get` | `box_string()` | The system allocator | Its count reaching 0: the end of its function or block, or the next pass of its `LET`, when it does not escape |
| A kept string: an event's strings from `declaritive_poll()` | `kept_string()` | The system allocator | The run's end |
| A string constant | Its first use | The system allocator | The process's end |
| An object | `NEW` | A 16 KB slab of objects of its size, or the system allocator above the largest size a slab takes | `USING`, the block of a `MANAGED` class, `DISPOSE`, its block when nothing can hold it, or the run's end |
| The JIT's code and data | MCJIT | Pages from 4 GB up | `box_end_run()` |

There is no garbage collector. `gc.rs`'s mark and sweep collector remains in the crate, because the Mac build's tests and `HEAP_INFO`'s counters (`HEAP_COUNTERS`) use it, but no program reaches it: `GC()` does nothing and returns 0, and its entry points are not bound (M33-R66).

### 7.7 A class and its objects

A class is a constant in the module's data, `C::class`, of nine words and the method table: a mark, the base class's descriptor, the name, the size of an object, the number of slots, the members' table and its length, the nearest `RELEASE`, and one word kept for later. The method table has a slot for each method that may be overridden, the base class's first and in its order, so that a slot's number is the same in every class of a family. An abstract method's slot is 0, and no object of such a class exists. Each entry of the members' table has the name, the class that declared it, a word that says whether it is a method, how visible it is and how many parameters it takes, and the field's offset or the method's address.

An object's first word is its descriptor's address, and 0 when it has been freed. The objects come from slabs, as list cells do (section 7.3), a slab for each multiple of 16 bytes. A freed place goes to the end of its slab's queue, so that it is given out again as late as possible, and a use of it is found meanwhile. `Pool::place()` tells an object from any other word by the slab it is in and its place there.

## 8. Behaviour

### 8.1 A run

1. `main()` in `bcpl.c` sets its fault handler on an alternate stack, unpacks a bundle if it is one, reads the options and finds the file's RISC OS name with `lh_program_name()`.
2. It sets the library to the bundle's or to `<bin>/../lib`, gives the hooks, and calls `bcpl_box_run()` under `sigsetjmp()`.
3. `bcpl_box_run()` resets the last run's state (M33-R60) and calls `compile_and_run()` inside `catch_unwind`.
4. `compile_and_run()` reads the file through `file_load` as Latin-1, parses it with its `GET`s, checks it and lowers it (`front()`). It finds and compiles the library modules (`library_modules()`).
5. `run_box()` emits the program and each module, renames the modules' routines, links them, verifies, runs the passes, checks for unbound names and for `START`, makes the MCJIT engine with its memory manager, binds the builtins with `LLVMAddGlobalMapping`, and calls `START` inside `catch_unwind`.
6. `START`'s result is returned. `STOP`, `FINISH()`, Escape and a run-time error raise a `Finish` panic, which unwinds through the JIT's code to `run_box()`; `compile_and_run()` turns it into the result.
7. `bcpl` calls `bcpl_box_end_run()`, flushes standard output, and exits as M33-R29 says.

A fault jumps from `on_fault()` back to `main()`, which calls `bcpl_box_recover()` and reports the signal.

### 8.2 The type inference

```mermaid
flowchart LR
    Lit["literals, calls, operators"] --> CT["compute_type_of"]
    Ann["AS annotations"] --> MA["map_annotation_to_hint"]
    CT --> AL["analyze_let: first value, FLET"]
    MA --> AL
    AL --> Env["the variable's hint"]
    Env --> CT
    CT --> L["lowering"]
    L --> Ops["binop_to_ir: float or integer"]
    L --> Len["LEN, %, FOREACH by hint"]
    L --> Pk["packs: word or vector"]
```

- A variable's hint is fixed by its declaration. An assignment of another kind later does not change it; `check_coercion()` warns, and the warning is not printed in this build.
- An integer meeting a float in `+`, `-`, `*` or `/` gives integer arithmetic on the float's bits, since both operands must be float to make the float instruction. The dotted operators always make float instructions, and convert an integer operand.
- A parameter is `Word` unless annotated, so a float passed to it is treated as an integer unless the parameter says `AS FLOAT`.
- A function's result hint is worked out from its body, so a call of a function that gives a float is a float.
- `AS` accepts `INT`, `INTEGER`, `FLOAT`, `REAL`, `STRING`, `WORD`, `LIST` and the six packs. `map_annotation_to_hint()` also knows `VEC` and `FVEC`, but the parser does not take those keywords after `AS`.

### 8.3 Escape analysis and the arenas

The lowering runs `escape_analyze_stmt()` over each function's body before it lowers it. A name escapes when it is used as a value anywhere in the function other than as the base of a subscript (`!`, `%`, `.%`, a lane) or the operand of `LEN`, or as an argument of `WRITES`, `WRITEF` and its numbered forms or `JOIN`: returned, assigned, stored, passed to any other procedure, `SYS` included, or taken with `@`. A `LET name = VEC ...` (or `FVEC`, `TABLE`, `FTABLE`) whose name does not escape is allocated in the arena; any other allocation goes to the heap. A function's arena is entered at its start and freed on each of its exit edges, which `docs/memory_model.md` lists: the fall-through return, `RETURN`, `RESULTIS` outside a `VALOF`, `FINISH` and the others. `strip_unused_arenas()` removes the enter and free from a function that allocates nothing there. A `{ }` block has an arena of its own; a `$( $)` block does not.

### 8.4 Strings that are owned

`JOIN`, `CSTR`, `ERRTEXT`, `riscos_getenv`, `declaritive_get` and `declaritive_model_get` give a string with a count of 1, which the scope owns (`is_plus_one_string_call()` in `newbcpl-sema`, the one list that the type inference and the lowering share). When the `LET` name that holds it does not escape, the lowering releases it at the end of the function or block, `{ }` or `$( $)`, and sets the slot to 0 (`emit_owned_object_releases()`, `emit_block_owned_releases()`). The slot is zeroed once in the function's entry block, and the `LET` releases what the slot holds before it stores a new string (`emit_slot_release()`), so a `LET` in a loop's body frees the last pass's string, and a block that a jump left early, or one never entered, releases nothing that is not there. `bcpl_str_release()` checks the `CBTS` mark, so a 0 or an address that is not a string is passed over. When the name escapes, ownership passes on and nothing frees it. Literals are cached and immortal.

A string that a module hands out in a word for the program to keep, such as an event's strings in `declaritive_poll()`, is a kept string (section 7.4): the program may hold it as long as it likes and nothing releases it, and the table makes each distinct text only once, so a program that polls for hours holds one copy of each name and value it has seen.

Every `alloca` of the lowering goes to the start of the function's entry block (`Builder::alloca()`), so a `LET` in a loop reuses one slot on the machine stack instead of taking a new one on each pass.

### 8.5 SYS

`SYS(n, r)` reads ten words from `r` (or zeros when `r` is 0), calls the `swi64` hook with the X bit set, and writes the ten words back. On ROSLIN, `lh_swi64()` copies the registers back only when the SWI succeeds; after an error R0 holds the error block and the others keep their inputs. The flags are 0 after success and 1 (V) after an error.

### 8.6 The IDE's part

The IDE's `bcpl` row gives the keywords, the comment and string forms, the `*` escape, `#` numbers, `-c` for F9, and the program F5 makes when there is none. F1 looks a name up in `bcpl_builtins`, then as a keyword, then as `module_routine` in `bin/../lib/module.bcl` (`bcpl_help()`). A program that stops with `BCPL: the program stopped: line N: ...` (section 8.7) has the caret put on line N, as a compile error does; one that stops in a library module (`line N of MODULE`) does not (`error_at()`).

### 8.7 Classes

`analyze_native()` first checks the classes' headings, and then runs the checks over the whole program again and again, at most six times, until a pass finds no more than the one before: each pass starts with the types of the fields, the parameters and the methods' results that the last one found. Each use of a member is recorded by its place in the source as an `Access`, with what the lowering needs: a field's offset, a method's function or slot, or a name to look up.

A receiver other than `SELF` is compared with 0 before its member is used, unless it has just been made, and LLVM removes the comparisons that repeat. The path that fails calls `bcpl_obj_nil()` with a string that says which line.

`captures()` finds, for each parameter of each routine and method, whether the object it is given can be kept: stored, returned, or passed to a routine that keeps it. It starts from "nothing is kept" and repeats until nothing changes. A call by name takes the answer for every method of that name. A `LET` whose object is only used in ways that keep nothing has its memory freed at the end of the block. The class must have no `RELEASE`, so the freeing cannot be seen, and what the compiler is able to prove never changes what a program does.

## 9. Concurrency and resources

- A program runs on the thread that called `bcpl_box_run()`. The language has no threads. The arena stack and the cell pool are thread-local; the streams and the hooks are behind mutexes, which `bcpl_box_recover()` clears of poisoning after a fault.
- Memory is not shared between runs. `bcpl` runs one program and exits, so everything the program did not free is given back when the process ends. The library itself can run again in one process (BOX's `/init` does): at the start and the end of each run, `heap::reset_run_state()` and `builtins::reset_run_state()` give back the arenas a fault or a stop left on the stack, the heap's live and quarantined blocks, the cell slabs and the kept strings. In BOX they are in the run's dynamic area, which starts again, so they are forgotten instead. An arena stack or a cell pool that a fault left borrowed, in the middle of a change, is left as it is.
- With no `arena_grow` hook (ROSLIN), the heap, the arena chunks, the cell slabs and the strings come from musl's `malloc` through Rust's allocator. A heap block freed by `FREEVEC` goes back to musl after the quarantine, and musl may give it back to the system. In BOX, with the hook, they come from dlmalloc over a dynamic area below 4 GB, which is never shrunk and is reset at each run.
- The heap's table is behind a mutex, which `bcpl_box_recover()` clears of poisoning; the kept strings' table too. The cell pool is thread-local, like the arena stack.
- The JIT's code and data are in pages from 4 GB up, mapped by `code_pages()` and unmapped by `box_end_run()`.
- Output goes through the `write` hook as each routine writes; `WRITEF` makes its whole text first and writes it once.
- A file stream holds a 4096-byte buffer, taken from the arena allocator or the system allocator, and the RISC OS handle until it is closed or the run ends.

## 10. Errors and failure

### 10.1 From the compiler

| Message | Cause |
|---|---|
| `FILE:LINE: error: lex: ...` | The lexer's errors; the first stops the compile |
| `FILE:LINE: error: expected ...` | The parser's errors; the first stops the compile |
| `FILE:LINE: error: ...` | The checks' errors, at most 50 |
| `FILE:0: error: GET "name": not found beside it or in the library` | M33-R04 |
| `FILE:0: error: GET nesting is more than 32 deep (a GET that includes itself?)` | M33-R05 |
| `FILE:0: error: cannot be read` | `file_load` failed |
| `FILE:0: error: no such routine: NAMES` | M33-R08 |
| `FILE:0: error: the program has no START` | M33-R09 |
| `FILE:0: error: module STEM: ...`, `LLVM verify: ...`, `the JIT could not be made: ...`, `START could not be made`, `code generation: ...` | The back end failed |
| `BCPL: internal error: MESSAGE` | The compiler panicked (result -3) |

### 10.2 From the runtime

| Message | Cause |
|---|---|
| `TEXT (error &N)` | A SWI's error through `SYS` or `SYSN` (M33-R34) |
| `SYSN: no SWI is called NAME` | M33-R36 |
| ``BCPL: the program stopped: line N: nil has no `NAME` `` | M33-R74 |
| ``BCPL: the program stopped: line N: `NAME` of an object that has been freed``, or `of something that is not an object`; `DISPOSE of` either | M33-R75 |
| ``BCPL: the program stopped: line N: `C` has no member named `NAME` ``, and the same for its kind, its arguments and its visibility | M33-R73 |
| ``BCPL: the program stopped: line N: AS_CLASS wants a `C`, and this is ...`` | M33-R81 |
| `BCPL: the program stopped: FREEVEC: the vector at &A was freed already` | M33-R61 |
| `BCPL: the program stopped: FREEVEC: &A is not a vector that GETVEC gave` | M33-R62 |
| `BCPL: the program stopped: FREELIST: the list cell at &A was freed already (a list freed twice, or one that shares cells with a list freed before)` | M33-R64 |
| `BCPL: the program stopped: FREELIST: &A is not a list cell` | M33-R64 |
| `BCPL: the program stopped: out of memory (WHAT)` | M33-R46: WHAT is `a VEC of N bytes`, `a list cell`, `a string of N bytes` or `a copy of N bytes` |
| `BCPL: the program stopped: MESSAGE` | A Rust panic in the runtime that is not a `Finish` |
| `Escape` | An Escape condition, which nothing on ROSLIN raises |

Each `BCPL: the program stopped:` message from the runtime is a `Finish` (`heap::stop()`): the run returns -5 and `bcpl` adds `BCPL: the program stopped with an error` on standard error and exits with status 1. On the Mac, where MacBCPL's driver cannot unwind a panic through the JIT's frames, `heap::stop()` writes the message on standard error and exits with status 1. When memory runs out inside Rust's own collections (the runtime's tables, a `Vec` that `JOIN` or `WRITEF` builds), Rust aborts with SIGABRT, which `bcpl` reports (M33-R67).

### 10.3 From the host

`bcpl` reports the results on standard error: `BCPL: the program did not compile`, `BCPL: the program could not be started`, `BCPL: the program stopped: REASON (signal N, address &A, pc &P)`, `BCPL: the program stopped: it ran out of memory, or the runtime gave up (signal 6)`, `BCPL: the program stopped with an error` and `Escape`, each with exit status 1. The reason is `it used a zero pointer` for an address below 4096, `it used memory it may not use` for another, and `an instruction it may not run` for SIGILL.

## 11. Configuration

| Setting | Effect |
|---|---|
| `-O0` to `-O3` | M33-R10 |
| `ROSLIN_TARGET` | The run target: `graphtask`, `gamepane`, `wimp` or a command ([the language runtimes](M08-languages.md#310-the-run-targets-and-the-runner-table)) |
| `tools/langlibs.pin` | The MacBCPL commit the library is built from |
| `ZIG`, `LLVM_PREFIX`, `BCPL_OUT`, `BCPL_TARGET_DIR` | `box/build.sh`'s tools and places; `tools/langlibs.sh` sets the last three |
| The feature `llvm-outside` | Leaves LLVM out of the library, for the host to link; `box/build.sh` always sets it |

## 12. Security

- A program runs with our privileges and has no [cell](../glossary.md#c). It can read and write any file we can, through SWIs, streams and `*` commands, as on RISC OS. libriscos's rules still apply, including [the Downloads rule](../glossary.md#d) (HLD-R24).
- The program's code is made in the process's own memory by MCJIT; its pages are made executable and not writable before it runs (M33-R12). The compiler binds only the runtime's builtins and what `dlsym()` gives (M33-R08).
- `!` and `%` reach any address; a bad one is a fault, which ends the program (M33-R30). `FREEVEC` and `FREELIST` free only what the heap's table and the slabs' bitmaps say is live, so a wrong one stops the program instead of corrupting memory (M33-R61, M33-R62, M33-R64); a block freed twice after it has been given out again is still not detected (section 15).

## 13. Limits and performance

| Limit | Value |
|---|---|
| A word | 64 bits |
| Errors listed | 50 |
| `GET` nesting | 32 |
| Arguments to `WRITEF` after the format | 7 |
| SWI registers | R0 to R9, 64 bits each |
| A line from the console | 1023 bytes, as `lh_read_line()` keeps them |
| A file stream's buffer, and a file name | 4096 bytes |
| `CSTR` | 65536 bytes |
| An arena's first chunk, and the others | 1 KB, then 64 KB |
| A cell slab | 16 KB: 1013 cells of 16 bytes and a 176-byte header |
| The quarantine of freed heap blocks | 64 blocks, and 1 MB while it holds more than one |
| A heap block's header, a string's header | 16 bytes each |
| The JIT's preferred pages | &100000000 to &170000000 |
| The fault handler's stack | 64 KiB |
| Program file name | 1023 bytes |

A program is compiled at every run. `design/BOX_PORT.md` gives, at `-O2` on the Arm box under QEMU, `fib(30)` in 1.4 ms, a sieve in 4.0 ms and a dictionary test in 40.8 ms, after the safepoint calls and the unused arenas were removed (from 18.5 ms and 11.1 ms). A function with an arena that is used allocates a 1 KB chunk from the system on each call.

## 14. Verification

The suites are named in `tests/suites.tab` (HLD-R28) and run in `rosappstest`, whose BCPL parts are in `tests/rosappstest_langs.inc`. They skip on the Mac, where `bcpl` is not built.

| Suite | What it covers | Requirements |
|---|---|---|
| `ports-bcpl` | `try_bcpl()`: a program's answer and typed input in a task window, a compile error at its line, `Examples.Greeter`'s Declaritive window, the IDE from `!Run`, the run targets through `gamepane`, Build for; then `bcpl_memory()`: a second `FREEVEC` stops with its message and status 1, `freevec` frees 20000 vectors of 800 KB under a 3 GB limit on the address space, and `CSTR` and `ERRTEXT` in a loop of 400000 passes take no more memory than in one of 2000; then `bcpl_classes()`: the programs of `src/MacBCPL/box/tests/classes`, each at `-O0` and `-O2`, one program for each error of the compiler and one for each that stops a program | M33-R01, M33-R06, M33-R28, M33-R29, M33-R39, M33-R45, M33-R50, M33-R56, M33-R57, M33-R61, M33-R68 |
| `ports-bcplide` | `try_bcplide()`: an undeclared name found at the link and a compile error under Run in GamePane both at their lines; a fault said in words; a field of nil at its line; Escape stops a loop; a Declaritive program as a Wimp task | M33-R08, M33-R30, M33-R31, M33-R58 |
| `layout-load` | A layout file loaded by a BCPL program through `declaritive` | M33-R07, M33-R33 |
| `rosapps-codeproj` | A BCPL project made from its template and run from `!Code` | M33-R28 |

These checks run on the host by hand, and are not in `tests/suites.tab`:

| Check | What it checks | Requirements |
|---|---|---|
| `src/MacBCPL/box/tests/classes/run.py` | The same tests of classes on a Mac, with `bcpl-run` (`cargo build -p newbcpl-box --features host-run --bin bcpl-run`); `--pack` and `--check` run them on a ROSLIN machine | M33-R51, M33-R71 to M33-R82 |
| `src/MacBCPL/box/hostcheck.sh` | `box/tests/*.bcl` and the library modules they name, compiled for `x86_64` as the JIT compiles them: ELF x86-64, no 32-bit PC-relative reference out of the object, every name bound by the builtin tables | M33-R08, M33-R11, M33-R55 |
| `cargo test` in `src/MacBCPL` | The crates' own tests, among them the type inference's (`flet_overrides_int_to_float` and the others in `newbcpl-sema`) and the matrix tests in `tests/newbcpl-tests` | M33-R14 to M33-R18 |
| `cargo test -p newbcpl-runtime`, with and without `--features rosbox` | `builtins::memory_tests` and `objc::tests`: `FREEVEC` in either case, a second `FREEVEC`, one of what `GETVEC` did not give, of an arena's `VEC`, the quarantine, `GETVEC` giving 0, out of memory as an error, a second `FREELIST`, one of what is not a cell, slabs reused and given back, strings freed at a count of 0 and kept strings | M33-R43 to M33-R47, M33-R61 to M33-R66 |
| `cargo test -p newbcpl-ir` | `cstr_and_errtext_results_are_released_like_join`, `an_owned_slot_is_zeroed_in_the_entry_block`, `a_string_that_escapes_is_not_released` | M33-R50, M33-R68, M33-R69 |
| `cargo test -p newbcpl-tests --test memory` | BCPL programs run by the Mac driver: `freevec` frees and the memory is used again, loops of `GETVEC` and `FREEVEC` and of a `LET` do not grow, a second `FREEVEC` and `FREELIST` stop with status 1, a list freed and made again, an owned string in a block not run, `GC()` | M33-R45, M33-R50, M33-R61, M33-R62, M33-R64, M33-R66, M33-R69 |

The build of each target checks M33-R52 to M33-R54. No suite covers the arenas, `FREELIST`, the cell pool, `XSYS`, the streams, packs or `-O0`, so M33-R10, M33-R12, M33-R13, M33-R22, M33-R35 to M33-R38, M33-R40 to M33-R44, M33-R46 to M33-R49, M33-R60, M33-R62 to M33-R67, M33-R69 and M33-R70 have no test on ROSLIN; the host's tests above cover most of them. `box/tests/memory.bcl` runs the memory checks under `box/tests/go` in BOX. The book's examples are not run by any suite.

## 15. Known limitations

- There is no collector. Memory that a program loses without `FREEVEC` or `FREELIST` stays allocated until the process ends. A design that is not yet built collects list cells with MMTk while vectors stay managed by hand: M33a. A `VEC` that escapes, such as one passed to `SYS`, goes to the heap, so a `VEC` declared inside a loop and passed on takes new memory on every pass.
- A second `FREEVEC` of a vector is detected while the block is in the quarantine (the last 64 blocks freed). After that its address may have been given out again, and then a second `FREEVEC` cannot be told from the new owner's and frees the new block; if the address has not been given out again, it is reported as not a vector that GETVEC gave. Use after free is not detected: a vector is an address, with no room for a generation that would tell one use of a block from the next.
- `FREELIST` refuses a cell that is free already, so a second `FREELIST` of a list, or a `FREELIST` of a list that shares cells with one freed before (the tail of `CONCAT`, or what `TL` gave), stops the program at the first shared cell; the cells before it in that list have been freed. A `FREELIST` of a list whose shared cells are still in use by a list not yet freed is not detected, and nor is one of cells freed and then given out again to a new list. A cheaper mark could not do better: a cell has no header, and a count of the lists that share it would cost a word in every cell and an update on every `CONCAT`, `TL` kept and assignment.
- Out of memory is said in words (M33-R46) where the runtime allocates, and `GETVEC` gives 0. Linux overcommits memory, so a program may instead be killed by the kernel when it touches pages there is no room for; that is a SIGKILL, which no program can catch. When Rust's own collections run out, the program aborts (M33-R67).
- `TL x` and `REST x` have the hint `Word`, so `LEN TL xs` reads the word before a cell and `FOREACH x IN TL xs` walks it as a vector.
- `+`, `-`, `*` and `/` on `FPAIR`, `FQUAD` or `FOCT` give no useful result: an `FPAIR`'s word is converted as an integer, and a vector gives 0.0 (`as_float_value()`).
- Escape analysis is by name over the whole function: a name that escapes anywhere puts every `VEC` it names on the heap.
- `AS VEC` and `AS FVEC` are known to the type inference but refused by the parser, which does not take those keywords after `AS`.
- Only the program's own file is scanned for library module names (`library_modules()`): a module named only in a file included by `GET` is not linked.
- The checks' warnings are dropped; only errors are printed.
- The program's arguments are dropped (`bcpl_box_run()`).
- `STATIC` is parsed and given no storage.
- `|` and `&` do not short-circuit (`design/BOX_PORT.md`).
- `SYSFLAGS` gives only V (section 8.5).
- `h_write()` rewrites `no such routine` only for one name: with several, the first name keeps its comma and is not found, and the line stays 0.
- An arena chunk reused after `bcpl_arena_reset()` is not zeroed again; the book does not promise that a `VEC` is zero.
- `RETAIN` and `POOL` do nothing of their own on ROSLIN.
- A field of an object that has been freed is read without a check, and so is a direct call of its method. A `GOTO` out of a `USING`, or out of the block of a `MANAGED` class's object, does not dispose of the object.
- A parameter of a method is one word, so an `FQUAD` or `FOCT` cannot be one, nor a method's result.
- A call by name takes some 50 to 120 ns, as it searches the class's members and its bases' for the name each time.
- The objects are not known to a collector. M33a says how they could be.
- `bcpl` is built only for Linux, not for the Mac host (HLD-R27 asks for the Mac where a program needs no low memory). On the Mac the same compiler is MacBCPL, with Cocoa.

Where the book and the code differ:

- The book does not list `VEC` and `FVEC` as `AS` annotations, which agrees with the parser and not with `map_annotation_to_hint()`.

## 16. Related documents

- [Glossary](../glossary.md) and [the high-level design](../01-high-level-design.md), in particular [the kinds of program](../01-high-level-design.md#12-the-kinds-of-program).
- [BCPL on ROSLIN](../../ROSLINLANG/bcpl/README.md), the book, with [vectors and memory](../../ROSLINLANG/bcpl/language/07-vectors-and-memory.md) and [values and types](../../ROSLINLANG/bcpl/language/02-values-and-types.md).
- [Language runtimes](M08-languages.md), for the host hooks, bundles and the run targets.
- [Development tools](M09-dev-tools.md), for the IDE and Build for.
- [FasterBASIC](M32-fasterbasic.md), the other compiled language with a runtime of its own, whose memory manager is SAMM.
- [The SWI layer](../key/K05-swi-layer.md), [GraphTask](M06-graphtask.md), [the game pane](M07-gamepane.md), [task windows](M05-taskwindow-throwback.md) and [Declaritive](../key/K13-declaritive.md).
- [Build and test](../key/K20-build-test.md).
- `src/MacBCPL/design/BOX_PORT.md`, the port's design, and `src/MacBCPL/docs/memory_model.md`, the memory model.
- `src/roslin-gc/README.md` and `docs/MMTK.md`, the collector that Logo and Dylan use.
- M33a BCPL: list cells collected by MMTk, a design that is not yet built.
