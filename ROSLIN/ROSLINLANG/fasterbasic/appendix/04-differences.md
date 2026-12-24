# Differences from other BASICs

FasterBASIC belongs to the family of structured, compiled BASICs. A reader who knows RISC OS's own BBC BASIC, or another FasterBASIC build, will find much that is familiar and some things that are not. This appendix lists the differences that matter most.

## Where this implementation comes from

FasterBASIC is a compiled BASIC whose compiler and runtime are written in Zig and use LLVM to generate machine code. Its main editions run on macOS, with their own editor and facilities for windows, sprites and sound. ROSLIN's build uses the same compiler with a runtime made for RISC OS. It adds `SYS`, `BLOCK`, `PEEK` and `POKE`, sends the graphics statements to ROSLIN's run targets, and omits most of the macOS facilities, namely its windows and its sound. [What this build provides](03-roslin-build.md) lists exactly what is omitted.

## Compared with BBC BASIC

| Topic | BBC BASIC | FasterBASIC |
|---|---|---|
| How a program runs | Interpreted, from tokenised text, with an immediate mode and commands such as `LIST`, `RUN` and `SAVE` | Compiled to machine code each time it is run; there is no immediate mode, and the program is plain text edited in the IDE |
| Procedures | `DEF PROCname` and `DEF FNname` with `ENDPROC` and `=value` | `SUB ... END SUB` and `FUNCTION ... END FUNCTION`; `DEF FN` only for one-line functions |
| Local variables | `LOCAL` inside a procedure; globals visible everywhere | Variables created in a procedure are local; a procedure must name globals with `SHARED` |
| True | -1 | Comparisons give 1; `NOT` gives -1; any value other than 0 is true |
| `AND`, `OR`, `EOR`, `NOT` | Bitwise | `AND`, `OR`, `XOR` are logical; `BAND`, `BOR`, `BXOR`, `BNOT` are bitwise |
| Integer types | 32-bit `%` variables, 64-bit floats | All integer types are 64-bit; `SINGLE` and `DOUBLE` are both 64-bit floats |
| Default variable type | Floating point | `DOUBLE` |
| `FOR` | Works with fractional steps | Counts in integers only |
| Error handling | `ON ERROR`, `ERR`, `ERL`, `REPORT$` | `TRY ... CATCH`, `THROW`, `ERR()`, `ERL()`; this build cannot run `TRY` |
| `SYS` | 32-bit registers R0 to R7 | 64-bit registers R0 to R7; strings copied for the call |
| Memory | `DIM b% 255`, `?`, `!`, `$` indirection | `BLOCK(256)`, `PEEK`, `PEEKW`, `PEEK$`, `POKE`, `POKEW` |
| Screen | `MODE`, `GCOL`, `PLOT`, `VDU`, `COLOUR` | `SCREEN`, `PSET`, `LINE`, `RECT`, `CIRCLE`, `PALETTE`; VDU codes by `SYS "OS_WriteC"` |
| `PRINT` of numbers | Right-aligned in fields set by `@%` | No padding; up to 6 significant digits for doubles |
| `INPUT` | Adds a `?` prompt | Writes only the prompt given; reads strings in this build |
| Hexadecimal | `&FF` | `&FF`, `&HFF` or `0xFF` |
| Structures | None | `TYPE`, `CLASS`, `LIST`, `HASHMAP` |
| Threads | None | `WORKER`, `SPAWN`, `AWAIT` |
| Assembler | Built in | None |

BBC BASIC on ROSLIN is a separate application, described in its own manual.

## Compared with other FasterBASIC builds

| Topic | Other builds | This build |
|---|---|---|
| Platform | macOS, with a graphical editor | ROSLIN, with the shared IDE and task windows |
| `OPTION` | Words such as `OPTION BASE` appear in FasterBASIC programs | Every `OPTION` is rejected |
| RISC OS calls | None | `SYS`, `BLOCK`, `PEEK`, `PEEKW`, `PEEK$`, `POKE`, `POKEW` |
| Hexadecimal | `&H` and `0x` | Also `&FF` |
| Graphics | A window of the editor | `!GraphTask` or the game pane, by run target |
| Windows, menus, dialogs, sound | Provided | Not provided; use Declaritive and SWIs |
| Sprites | Provided | [Provided](../riscos/03-graphics.md#sprites), for the graphics of this build |
| Files | `OPEN`, `PRINT #`, `SLURP` and the rest | Not provided; use SWIs |
| `TRY ... CATCH` | Provided | Recognised, but does not compile |

## See also

- [What this build provides](03-roslin-build.md)
- [Keyword table](05-keywords.md)
- [The language reference](../language/01-lexical-structure.md)
