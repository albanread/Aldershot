# Differences

This appendix compares ROSLIN's BCPL with classic BCPL, with MacBCPL on macOS, and with BCPL in BOX. It is intended for readers who bring programs or habits from one of them.

## From classic BCPL

Classic BCPL is the language as its designer described it and as its later portable compilers implement it. Programs written for it need these changes.

| Topic | Classic BCPL | This BCPL |
|---|---|---|
| Word size | Often 32 bits | 64 bits |
| Addresses | Count words: `v + 1` is the next word | Count bytes: `v + 8` is the next word; `v!1` still reaches it |
| `TRUE` | -1, every bit set | 1 |
| Strings | The first byte holds the length; `s%0` is the length | Zero-terminated, with a hidden header; `s%0` is the first character and `LEN s` the length |
| `&` and `\|` | Logical in conditions, bitwise elsewhere | Always bitwise; `AND`, `OR` and `NOT` are the logical operators |
| `AND` and `OR` | Evaluate the second operand only when needed, in conditions | Always evaluate both operands |
| `EQV`, `NEQV` | Bitwise equivalence and its negation | `EQV` is equality; `NEQV` is bitwise exclusive OR |
| `OR` after `IF` | Sometimes an "else" | Never; `IF` has `ELSE`, and `TEST` has `THEN` and `ELSE` |
| Comparisons | `a < b < c` can mean both comparisons | Comparisons do not chain |
| Keywords | Often accepted in any case | Capitals only; `let` is a name |
| Section brackets | May carry tags, as `$(loop` | No tags |
| Globals | A global vector, `GLOBAL $( name : 100 $)` | Named globals, `GLOBAL $( name = 0 $)`; `GLOBALS` and `name : n` are refused |
| `STATIC` | A variable that keeps its value | Parsed, but given no storage; use `GLOBAL` |
| `LET a = 1 AND b = 2` | Declares two variables | Only procedures chain with `AND`; write `LET a, b = 1, 2` |
| Multiple assignment | Not in the classic language | Stored one pair at a time, so `a, b := b, a` does not swap |
| `FOR` limits | The end and step are evaluated once | The end and step are evaluated before each pass |
| `FINISH` | Ends the program | Returns from the current procedure; `STOP(0)` ends the program |
| Procedure values | A procedure's name is a value that can be called later | Procedures are called by name only |
| Nested procedures | Allowed inside blocks | Top level only |
| `WRITEF` | `%N`, `%S`, `%C`, `%I5`, `%X4` and others | `%d`, `%i`, `%N`, `%s`, `%c`, `%x`, `%X`, `%o`, `%f`, `%%`; no widths; `%S` and `%C` are not recognised |
| `libhdr` | Declares the global vector's routines | Declares only `ENDSTREAMCH`; the routines are built in |
| Classes | Not in the original language | `CLASS`, `NEW` and the rest; see [classes and objects](../language/14-classes-and-objects.md) |
| Floating point | Not in the original language | Float constants, `FLET`, dotted operators and float routines |
| Command-line arguments | Read through the library | Not available to the program |

## From MacBCPL on macOS

ROSLIN's compiler is MacBCPL's, built as BOX builds it. The language is the same, but the run-time system differs.

| Topic | macOS | ROSLIN |
|---|---|---|
| Strings | Cocoa `NSString` objects; a character is a Unicode code point | Latin-1 bytes; a character is a byte |
| [Classes](../language/14-classes-and-objects.md) | Cocoa objects, freed by reference counts | ROSLIN's own objects, freed by scope, by `USING` or by `DISPOSE` |
| `ABSTRACT`, `ISMEMBER`, `AS_CLASS`, `CLASSNAME`, `DISPOSE` | Not available | Built in |
| A member of nil | Ignored, or reads 0 | Stops the program with the line and the name |
| An unknown class or member, or the wrong number of arguments | Not reported | A compile error |
| First values of a base class's fields | Only if its `CREATE` is called | Always given |
| Objective-C messages, `[object message]` | Sent to Cocoa objects | A compile error |
| `ASM` procedures | Assembled into the program | Not built; calling one reports `no such routine` |
| iGui windows, `Sound_*` and `Music_*` | Routines that do nothing | The same |
| Output | The process's standard output | The selected stream: the console or a RISC OS file |
| SWIs, streams, `STOP` | Not available | Built in |
| Library modules | From `modules-active` | From `<BCPL$Dir>.lib`, linked by name |
| Standalone executables | `build` writes one | The IDE's Build for writes a bundle with the compiler inside |
| `FINISH` statement | Returns from the current procedure | The same |

## From BCPL in BOX

The compiler, library and examples are BOX's. ROSLIN runs them as an ordinary Linux program instead of inside BOX's `/init`.

| Topic | BOX | ROSLIN |
|---|---|---|
| SWI registers | 32 bits; a word above 4 GB is an error | 64 bits; any word can be passed |
| The program's data | In a dynamic area called `BCPL`, below 4 GB | In the program's own heap, anywhere |
| `ADDR(p)` | Checks that `p` is below 4 GB | Returns `p` |
| `*BCPL` | A module command in BOX | `<BCPL$Dir>.bin.bcpl`, run through an alias |
| Escape | Stops the program at its next output, input or SWI | The IDE ends the program; see [running programs](../guide/04-running-programs.md#stopping-a-program) |
| The game pane module | Not in BOX's library | `gamepane`, from ROSLIN |
| Editor | BOX's | ROSLIN's IDE |

## See also

- [Reserved features](../language/13-reserved-features.md)
- [Keywords and tokens](04-keywords-and-tokens.md)
