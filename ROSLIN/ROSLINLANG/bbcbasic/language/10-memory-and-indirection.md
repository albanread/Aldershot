# Memory and indirection

BBC BASIC lets a program see and use its memory directly. A program can reserve blocks of bytes, read and write any byte, word, real or string by its address, and move the boundaries between the parts of BASIC's memory. This is how BASIC programs build data structures, pass blocks to the operating system with `SYS`, and hold machine code. This chapter describes BASIC's memory, the pseudo-variables that mark its parts, `DIM` blocks and the indirection operators.

## The layout of BASIC's memory

BASIC runs in the task's application space, which starts at the address &8000. Addresses are 32-bit numbers. BASIC divides its memory into these parts, from the bottom up:

| From | To | What is there |
|---|---|---|
| &8000 | `PAGE` | BASIC's own workspace |
| `PAGE` | `TOP` | The program, tokenised |
| `LOMEM` | `END` | Variables, arrays, strings, `DIM` blocks and `LIBRARY` files, growing upwards |
| `END` | the stack | Free memory |
| the stack | `HIMEM` | BASIC's stack of loops, calls and local values, growing downwards |
| `HIMEM` | the top of the slot | Libraries loaded with `INSTALL`, and memory the program has set aside by lowering `HIMEM` |

```mermaid
flowchart TB
    Top["Top of the task's memory"]
    Inst["INSTALLed libraries"]
    Himem["HIMEM"]
    Stack["Stack, growing down"]
    Free["Free memory"]
    End["END"]
    Vars["Variables, arrays and DIM blocks"]
    Lomem["LOMEM"]
    Prog["The program, from PAGE to TOP"]
    Work["BASIC's workspace from &8000"]
    Top --- Inst --- Himem --- Stack --- Free --- End --- Vars --- Lomem --- Prog --- Work
```

When the free memory between `END` and the stack runs out, BASIC raises an error: `No room` for a variable or string, `No room for this DIM` for a block or array, or `No room for function/procedure call` when the stack cannot grow.

In a `!BASIC` window, a program file has 16 MB. A program run alone has 640 KB unless it asks for more with `SYS "Wimp_SlotSize"`.

## The memory pseudo-variables

### PAGE

```basic
PAGE
PAGE = address
```

`PAGE` is the address of the start of the program. Assigning to it makes BASIC look for the program at another address, which lets you keep more than one program in memory. The address is rounded to a multiple of 4. An address out of range prints `Out of range value assigned to PAGE` and changes nothing.

```basic
PRINT ~PAGE
```

See also: [TOP](#top), [LOMEM](#lomem).

### TOP

```basic
TOP
```

`TOP` is the address of the first byte after the program. `TOP-PAGE` is the size of the program in bytes. `TOP` cannot be assigned.

```basic
PRINT "The program uses "; TOP - PAGE; " bytes"
```

See also: [PAGE](#page).

### LOMEM

```basic
LOMEM
LOMEM = address
```

`LOMEM` is the address where the variables start. It is `TOP` rounded up to a multiple of 4, unless the program has set it.

Assigning to `LOMEM` moves the start of the variables, and forgets every variable, array and block, as `CLEAR` does. The resident integers and the `DATA` pointer are kept. Set `LOMEM` only at the start of a program, before it makes any variable, and not inside a routine or loop. An address out of range prints `Out of range value assigned to LOMEM` and changes nothing. `CLEAR` restores `LOMEM` to its original value.

See also: [HIMEM](#himem), [CLEAR](03-variables.md#clear).

### HIMEM

```basic
HIMEM
HIMEM = address
```

`HIMEM` is the top of the memory BASIC uses. BASIC's stack grows down from it.

Lowering `HIMEM` sets aside the memory above it for the program to use as it wishes, for example for machine code or a sprite area that must not move. Assigning to `HIMEM` also empties BASIC's stack, so do it at the start of the program, outside any routine or loop. The address is rounded down to a multiple of 4. An address out of range prints `Out of range value assigned to HIMEM` and changes nothing.

```basic
10 HIMEM = HIMEM - 65536
20 buffer% = HIMEM
```

See also: [END](#end), [LOMEM](#lomem).

### END

```basic
END
END = address
```

As a function, `END` is the address of the first free byte above the variables. It starts equal to `LOMEM` and rises as the program makes variables, arrays and blocks. `HIMEM - END` is roughly the free memory.

`END = address` asks the operating system to change the size of the task's memory so that `HIMEM` becomes `address`, rounded up to a whole page of 4096 bytes. Use it to give a program more memory, or to give memory back.

As a statement on its own, `END` ends the program, as [control flow](06-control-flow.md#end) describes.

```basic
PRINT "Free: "; HIMEM - END; " bytes"
END = HIMEM + 1024 * 1024
```

Errors:

| Error | Cause |
|---|---|
| 11, `Attempt to allocate insufficient memory` | The new size leaves too little room for BASIC's stack, or the memory is not available |
| 54, `END= not allowed within DIM LOCAL` | A `DIM LOCAL` block exists |
| 11, `Unreferenced local array in END=` | A local array in an outer routine prevents the move |

See also: [HIMEM](#himem).

## DIM blocks

### DIM block

```basic
DIM variable size
DIM variable -1
```

`DIM` followed by a numeric variable and a size, with no bracket directly after the name, reserves a block of `size`+1 bytes and stores its address in the variable. The block lies above everything reserved before it, and its address is a multiple of 4. It stays reserved until `CLEAR`, `RUN` or an assignment to `LOMEM`.

The contents of a new block are not cleared.

`DIM variable -1` reserves nothing and stores the address that `END` has at that moment.

```basic
DIM buf% 255          : REM 256 bytes, buf% to buf%+255
DIM block% 4*10-1     : REM ten words
!block% = 1
block%!4 = 2
```

A space between the name and a bracket makes the bracket part of the size: `DIM a (3)` reserves four bytes and makes no array.

Errors:

| Error | Cause |
|---|---|
| 10, `Can't DIM negative amount` | A size below -1 |
| 10, `Bad DIM statement` | Something other than a variable name after `DIM` |
| 11, `No room for this DIM` | Not enough memory |
| 6, `Type mismatch: numeric variable needed` | A string variable |

See also: [DIM LOCAL](#dim-local), [DIM](04-arrays.md#dim).

### DIM LOCAL

```basic
DIM variable LOCAL size
```

`DIM ... LOCAL` reserves a block for the procedure or function that runs it. The block is released when the routine ends, even when it ends because of an error. It lies above `END` and below `HIMEM`, so it does not use up the program's variable space permanently.

`DIM ... LOCAL` is allowed only where `LOCAL` is, that is, directly in the body of a routine. This function reads a system variable into a block that lasts only while the function runs:

```basic
DEF FNsysvar(name$)
LOCAL len%
DIM blk% LOCAL 255
SYS "XOS_ReadVarVal", name$, blk%, 256, 0, 3 TO ,,len%
blk%?len% = 13
= $blk%
```

Errors: 12, `Items can only be made local in a function or procedure`, outside a routine's body; the errors of `DIM`.

See also: [DIM block](#dim-block), [LOCAL](07-procedures-and-functions.md#local).

## Indirection operators

The indirection operators read and write memory by address. Each can be read in an expression and written by an assignment.

| Operator | Unary form | Two-operand form | What it reaches |
|---|---|---|---|
| `?` | `?a` | `v?d` | One byte, 0 to 255 |
| `!` | `!a` | `v!d` | Four bytes: a 32-bit integer, low byte first |
| `\|` | `\|a` | none | Eight bytes: a 64-bit real |
| `$` | `$a` | none | A string ended by a carriage return |

- In the unary form, the address is the value of the operand `a`, which is a single operand. Therefore `?p%+1` is `(?p%)+1`, and `?(p%+1)` needs its brackets.
- In the two-operand form, the address is the value of the variable `v` plus the offset `d`. `v` must be a variable or an array element. `buf%?3` is the byte at `buf%+3`, and `rec%!8` is the word at `rec%+8`.

### The byte operator

`?a` reads one byte as an integer from 0 to 255. Assigning to it stores the low eight bits of the value, so `?a=300` stores 44 and `?a=-1` stores 255.

### The word operator

`!a` reads four bytes as a signed 32-bit integer, the least significant byte first. Assigning to it stores four bytes. The address need not be a multiple of 4.

### The real operator

`|a` reads eight bytes as an IEEE double, low word first. Assigning to it stores eight bytes. The address should be a multiple of 4. A value read with `|` can be an infinity or a "not a number", which arithmetic never produces.

### The string operator

`$a` reads the bytes from `a` up to, but not including, the first carriage return (13). Assigning a string to `$a` writes its bytes and then a carriage return, so a block that holds a string of `n` bytes needs `n`+1 bytes. An address below &8000 raises error 8, `Too low a value for $<number>`.

The operating system usually ends strings with a zero byte instead of a carriage return. To read such a string, collect bytes up to the zero:

```basic
DEF FNzstring(a%)
LOCAL s$
WHILE ?a% <> 0 AND LEN s$ < 255
  s$ += CHR$ ?a%
  a% += 1
ENDWHILE
= s$
```

To write a zero-ended string, write it with `$` and then replace the carriage return: `$a%=s$ : a%?LEN s$=0`.

### Examples

```basic
DIM rec% 15
!rec% = 42                 : REM a word at rec%
rec%!4 = -1                : REM a word at rec%+4
rec%?8 = 65                : REM a byte at rec%+8
$(rec% + 9) = "Hi"         : REM "Hi" and a carriage return
PRINT !rec%, rec%!4, CHR$(rec%?8), $(rec% + 9)
```

Indirections can be the target of `+=`, `-=`, `SWAP`, `LOCAL`, `INPUT`, `READ` and `FOR`.

### Memory that the program does not own

BASIC does not check addresses. Writing past the end of a block changes whatever lies beyond it, which may be another block, a variable or BASIC's own data. Reading or writing an address that is not part of the task's memory at all is a fault. On ROSLIN the engine stops with a fault report instead of raising a BASIC error. Use addresses that `DIM`, `HIMEM` or the operating system have given you.

## See also

- [Arrays](04-arrays.md), for arrays, which `DIM` also makes.
- [SWIs](../riscos/02-swis.md), for passing blocks of memory to the operating system.
- [The inline assembler](11-inline-assembler.md), for assembling machine code into a block.
