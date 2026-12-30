# Differences

The BBC BASIC on ROSLIN is RISC OS 5's own interpreter, BASICVFP version 1.87, translated into C, and its output is compared byte for byte with that of RISC OS 5.30. The language is therefore the same. What differs is the machine around it, because ROSLIN runs on Linux, on AArch64 and x86-64 processors, with its own window server. This appendix lists the differences a program can notice, between this BASIC and RISC OS's older BASIC V, between `!BASIC` and a RISC OS 5 computer, and between the interpreter and a program compiled with ROSBAS. It ends with behaviours of the interpreter that surprise programmers who know other languages.

## BASIC VI and BASIC V

RISC OS has had several BBC BASIC interpreters with the same keywords. This one is BASICVFP, which identifies itself as `ARM BBC BASIC VI (VFP)` and is started with `*BASICVFP`. It differs from BASIC V, RISC OS's original `*BASIC`, in its real numbers:

| | BASIC V | BASICVFP |
|---|---|---|
| A real | Five bytes, about 9 significant digits | An IEEE double, eight bytes, about 17 significant digits |
| The `\|` operator | Reads and writes five bytes | Reads and writes eight bytes, low word first |
| `PRINT#` of a real | &80 and five bytes | &88 and eight bytes, high word first |
| `INPUT#` of a real | Five-byte reals | Both forms |
| `SYS(-3)` | 5 | 6 |
| Floating-point instructions in the assembler | FPA | VFP and NEON |

A program that does not look at the bytes of its reals runs the same under both, except that its results are more precise under BASICVFP and so may print differently.

## !BASIC and a RISC OS computer

| Area | On a RISC OS 5 computer | In `!BASIC` on ROSLIN |
|---|---|---|
| Machine code | `CALL` and `USR` run ARM code | `CALL` and `USR` run AArch64 or x86-64 code that BASIC assembled, whichever is the machine's own. ARM code raises error &FC, except for a SWI followed by `MOV PC,R14` |
| The inline assembler | Assembles ARM code | Assembles AArch64 or x86-64 by default, and ARM after `*BasicAsmCPU ARM` |
| `EDIT` | Opens the BASIC screen editor | Opens nothing |
| `TIME$ =` | Sets the clock | Raises error &1E6 |
| `MODE` with a string | Chooses a mode by description | Raises error &1E7 |
| 16-bit colour modes | Available on most machines | Not available |
| The largest mode | Depends on the monitor | 1920 × 1200 pixels |
| The screen | The whole display | A window, scaled to fit |
| The MENU button | Reaches `MOUSE` as 2 | Opens the window's menu and does not reach the program |
| `MOUSE TO`, `MOUSE RECTANGLE`, `POINT TO` | Move or confine the pointer | Change only BASIC's own record of the pointer |
| `ENVELOPE` | Accepted, with no effect | The same |
| File names | Discs and filing systems of the machine | HostFS discs: those the filer shows, and one for each other top-level Linux directory a program needs, as [files and RISC OS names](../riscos/03-files-and-names.md) describes |
| A bad address in an indirection | An `abort on data transfer` error | The engine stops with a fault report |
| `Wimp_ReadSysInfo` | Reads the desktop's information | Raises error &1E6 |
| `Wimp_ReadPixTrans` | Uses the real palette and scale | Returns the nearest colours for sprites of up to 16 colours, an identity table for 256, and scales from eigen factors |
| Wimp redraws | Draw on the screen directly | Are captured into a sprite of up to 4096 × 4096 pixels |
| Strings returned by Wimp SWIs | Stay where the Wimp keeps them | Only the last 8 stay valid |
| Printing | The printer driver draws the page | The page is printed as a picture, as [printing a page](../riscos/02-swis.md#printing-a-page) describes |
| Modules | Any module can be loaded | Only those the engine includes. There is no Toolbox and no network stack inside the engine |
| `*BASIC FILE` | Runs FILE and stays in BASIC | `*BASIC -quit FILE` runs FILE alone, with the words after it as its arguments. At the Task window's prompt, `*BASIC FILE` runs FILE in a `!BASIC` window |
| The current directory of a program run alone | The machine's | `Resources:$`, which is read-only |

On the Mac build of ROSLIN, `Wimp_SlotSize` reports the memory without changing it, and the ChangeFSI image converter is not present.

## The interpreter and ROSBAS

A program compiled with ROSBAS keeps the interpreter's behaviour, with these exceptions:

- It refuses `CHAIN`, `OVERLAY`, `TRACE` other than `TRACE OFF`, assignment to `PAGE`, computed line numbers, and `LIBRARY` with a name that is not a constant.
- `CALL` and `USR` raise `CALL and USR are not available on this target`.
- The interpreter's quirks that give wrong answers or can hang a program are turned off unless the program asks for them, as [compiling with ROSBAS](../guide/05-compiling-with-rosbas.md#quirks) lists.
- It reads its keys from standard input and writes to standard output, and draws through GraphTask.
- `PAGE`, `LOMEM`, `END` and `HIMEM` return its own addresses.
- It closes the files it opened when it ends.

## Behaviours that surprise

These are properties of RISC OS's BBC BASIC, kept exactly by this interpreter:

- Integer `+` and `-` wrap round at 32 bits, so `&7FFFFFFF+1` is -2147483648.
- `DIV` and `MOD` convert their operands to integers first, so `3 MOD 0.5` raises `Division by zero`.
- A real condition is truncated to an integer, so `IF 0.5 THEN` treats the condition as false.
- `-2^2` is 4, because unary minus binds more tightly than `^`.
- `AND` and `OR` always evaluate both operands.
- Comparisons cannot be chained: `1<x<5` is not a valid expression.
- A `FOR` loop always runs its body at least once.
- A function's argument without brackets is a single operand, so `SQR 4*4` is 8.
- Keywords are recognised inside names, so a variable cannot be called `TOTAL`.
- Variables have dynamic scope, so a routine sees the locals of the routine that called it.
- An error caught outside a routine leaves the routine's `LOCAL` variables with their inner values.
- `CLEAR` and `LOMEM=` inside a routine or loop leave BASIC's stack referring to variables that have been forgotten.
- `INPUT` of a number reads the text with `VAL`, so a typed `abc` gives 0 without an error.
- `DATA` items are not tokenised, so a keyword such as `PI` in a numeric item is read as a variable.
- `INSTR` with a start position of 256 or more searches from the start of the string.
- A text program whose lines end in carriage return and linefeed loads as if a blank line followed each line, and is renumbered.

## See also

- [Compiling with ROSBAS](../guide/05-compiling-with-rosbas.md), for the compiler's rules.
- [Limits](03-limits.md), for sizes.
- [Error messages](01-error-messages.md), for every error.
