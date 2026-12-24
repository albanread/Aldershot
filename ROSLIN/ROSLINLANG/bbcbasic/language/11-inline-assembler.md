# The inline assembler

BBC BASIC contains an assembler. Between `[` and `]`, a program can write machine instructions, and BASIC assembles them into memory as it runs. The assembler in ROSLIN's BASIC assembles three instruction sets: AArch64, x86-64, and the 32-bit ARM code of RISC OS. This chapter describes how an assembly block is written, the directives, the passes needed for forward references, and what a program on ROSLIN can do with the code it assembles.

## Running assembled code on ROSLIN

On ROSLIN, `CALL` and `USR` run code that was assembled for the processor of the machine: AArch64 on an ARM machine, and x86-64 on an Intel one. When `]` ends the block, BASIC copies the code into memory from which the processor may run it, and `CALL` runs the copy.

Code for another processor is assembled but does not run. This includes 32-bit ARM code, so machine code written for RISC OS does not run on ROSLIN. `CALL` or `USR` of it raises error &FC, `Call to &XXXXXXXX, which is not compiled code`. The only exception is a word holding an ARM `SWI` instruction followed by `MOV PC,R14`, which BASIC treats as a call of that SWI.

BASIC calls the block as a C function, by the ordinary rules of the processor, so the block must keep the registers that a C function must keep, and end with `ret`. It receives three arguments:

| AArch64 | x86-64 | Holds |
|---|---|---|
| `x0` | `rdi` | The address of the register block: seventeen 32-bit words, for R0 to R15 and the flags. The first eight are `A%` to `H%`. |
| `x1` | `rsi` | The address of a routine that calls a SWI. Its arguments are the SWI's number, and the addresses of ten 32-bit words for the registers going in and ten for those coming out. |
| `x2` | `rdx` | The base of BASIC's memory. BASIC's addresses are 32-bit offsets from it, so add it to an address that BASIC gives before using it. |

This program for an ARM machine adds `A%` and `B%`, and stores the sum at the address in `C%`:

```basic
DIM code% 63, sum% 3
*BasicAsmCPU A64
P% = code%
[OPT 2
  ldr w3, [x0]                : \ A%
  ldr w4, [x0, #4]            : \ B%
  add w3, w3, w4
  ldr w5, [x0, #8]            : \ C%, an address of BASIC's
  add x5, x5, x2              : \ the same place in the machine's memory
  str w3, [x5]
  ret
]
A% = 40 : B% = 2 : C% = sum%
CALL code%
PRINT !sum%                   : REM 42
```

The same block for an Intel machine, after `*BasicAsmCPU X64`, is:

```basic
[OPT 2
  mov eax, dword ptr [rdi]
  add eax, dword ptr [rdi+4]
  mov ecx, dword ptr [rdi+8]
  add rcx, rdx
  mov dword ptr [rcx], eax
  ret
]
```

`USR` calls the block in the same way, and returns the first word of the register block as the block leaves it.

- A load or store at a bad address in the block is a BASIC error, `Internal error: abort on data transfer at &XXXXXXXX`, which `ON ERROR` can catch.
- The copy is made when `]` is reached. A program that changes the code afterwards by indirection must assemble it again.
- A program compiled with [ROSBAS](../guide/05-compiling-with-rosbas.md) refuses `CALL` and `USR`.

## Choosing the instruction set

### *BasicAsmCPU

```basic
*BasicAsmCPU [X64|A64|ARM]
```

`*BasicAsmCPU` chooses the instruction set that `[` assembles, for the running program.

| Argument | Instruction set |
|---|---|
| `A64` | AArch64, the 64-bit ARM instruction set |
| `X64` | x86-64 |
| `ARM` | 32-bit ARM, with VFP and NEON, as RISC OS's BASIC assembles it |
| none | The default: the instruction set of the machine that ROSLIN runs on, AArch64 or x86-64 |

With the default, a program that writes 32-bit ARM instructions is recognised as such and assembled as ARM. A program written for RISC OS can select ARM explicitly with `OSCLI "BasicAsmCPU ARM"`, which also works when it is written for both systems if it uses `SYS "XOS_CLI", "BasicAsmCPU ARM"`, because the `X` form of the SWI ignores the error RISC OS gives for an unknown command.

Errors: `Syntax: *BasicAsmCPU [X64|A64|ARM]` for any other argument.

## Assembly blocks

### [ and ]

```basic
[
  instructions
]
```

`[` starts an assembly block and `]` ends it. Between them, each statement is an instruction, a label, a directive or a comment. Statements are separated by colons or by the ends of lines, as in BASIC.

- BASIC assembles each instruction at the address in `P%`, and adds its length to `P%`.
- A comment starts with `;`, `\` or `REM` and runs to the end of the statement.
- `]` must start a statement.
- BASIC statements may not appear inside the block, but expressions in operands are BASIC expressions, and may use variables, functions and `FN` calls.

```basic
DIM code% 256
P% = code%
[
  mov w0, #42
  ret
]
PRINT "assembled "; P% - code%; " bytes"
```

Before the first `[`, set `P%` to the address of a block reserved with `DIM`. [Memory and indirection](10-memory-and-indirection.md#dim-block) describes `DIM` blocks.

See also: [OPT](#opt), [Labels](#labels).

### Labels

A label is a name preceded by a full stop, at the start of a statement: `.loop`. BASIC sets the variable of that name to the value of `P%` at that point. A label is an ordinary BASIC variable: a real, an integer such as `.loop%`, or an array element. Instructions refer to it by its name, and BASIC code after the block can use it too.

```basic
[
.start
  add x0, x0, #1
  b start
]
```

### OPT

```basic
OPT expression
```

`OPT` controls how the assembler works, through the bits of its value:

| Bit | Value | When set |
|---|---|---|
| 0 | 1 | Lists each instruction: its address, its bytes, the label and the source |
| 1 | 2 | Reports errors. When clear, a name that has no value yet reads as the value of `P%`, so that forward references do not stop the first pass. |
| 2 | 4 | Places the code at `O%` instead of `P%`, while labels still take their values from `P%`. This assembles code to run at one address into a block at another. |
| 3 | 8 | Stops with error 2, `Assembler limit reached`, if the code would pass the address in `L%` |

`OPT` is usually the first statement of the block, with its value taken from a loop variable, as the next section shows. Each `[` starts with `OPT 3`, listing and reporting errors.

### Two passes

An instruction that refers to a label defined later in the block cannot know the label's value on the first pass. Assemble the block twice, the first time with errors off:

```basic
DIM code% 256
FOR pass% = 0 TO 2 STEP 2
  P% = code%
  [OPT pass%
  .count
    subs x0, x0, #1
    b.ne count
    b done
  .done
    ret
  ]
NEXT pass%
```

The first pass, with `OPT 0`, records every label. The second, with `OPT 2`, assembles with the correct values and reports any error. Use `FOR pass%=0 TO 3 STEP 3` to list the code on the second pass, and add 4 to both values to assemble at `O%`.

## Directives

| Directive | Effect |
|---|---|
| `EQUB e`, `DCB e` | Places one byte |
| `EQUW e`, `DCW e` | Places two bytes |
| `EQUD e`, `DCD e` | Places four bytes |
| `EQUS s` | Places the bytes of the string `s`, with no terminator |
| `EQUF e`, `DCF e` | Places a floating-point number |
| `= e` | Places a byte, or the bytes of a string |
| `& e` | Places four bytes |
| `ALIGN` | Advances `P%` to a multiple of 4, filling with zero bytes |
| `OPT e` | Sets the options |

```basic
[OPT 2
.message
  EQUS "Hello" : EQUB 0
  ALIGN
.table
  EQUD 1 : EQUD 2 : EQUD 4
]
```

A function called as a statement in a block, such as `FNmacro(5)`, runs as BASIC code and may assemble further instructions. This is how BASIC programs make assembler macros.

## The instruction sets

### AArch64

The AArch64 assembler accepts instructions in the standard syntax, with registers `x0` to `x30`, `w0` to `w30`, `sp`, `xzr` and `wzr`, immediates with `#`, and the usual addressing forms such as `[x1, #8]`. An instruction is aligned to a multiple of 4 before it is placed.

### x86-64

The x86-64 assembler accepts Intel syntax, with registers such as `rax`, `eax` and `al`, and memory operands such as `[rbx + 8]`. Instructions are not aligned. An instruction whose operand can be known on the current pass uses its short encoding, and one that refers to a value another pass may see differently uses the long one, so that every pass places the same number of bytes.

### 32-bit ARM

With `*BasicAsmCPU ARM`, the assembler is RISC OS's own ARM assembler, with its conditional instructions, shifts, `ADR`, the multiply and load-multiple instructions, and the VFP and NEON floating-point and vector instructions. The registers are `R0` to `R15`, with the names `SP`, `LR` and `PC` for `R13`, `R14` and `R15`.

### Operands

An immediate, an offset or a branch target is a BASIC expression. BASIC's integers are 32 bits, so an address at or above &80000000 reads as a negative number. A plain decimal or `0x` hexadecimal number in an x86-64 or AArch64 operand is read as a 64-bit value.

## Errors

| Error | Cause |
|---|---|
| 1, `No such mnemonic` | The instruction is not known |
| 2, `Bad immediate constant` | An immediate does not fit its field |
| 2, `Bad address offset` | An offset or displacement does not fit |
| 2, `Bad shift` | A shift that the instruction cannot perform |
| 2, `Assembler limit reached` | The code passed `L%`, with bit 3 of `OPT` set |
| 3, `Bad register` | A register that the instruction cannot use |
| 16, `Syntax error` | Operands for which the instruction has no form |
| 26, `Unknown or missing variable` | A label with no value, with bit 1 of `OPT` set, or a missing operand |
| &FC, `Call to &..., which is not compiled code` | `CALL` or `USR` of code for another processor |
| `Internal error: abort on data transfer at &...` | A load or store at a bad address while assembled code runs |

## See also

- [System statements](../library/12-system.md#call), for `CALL` and `USR`.
- [Memory and indirection](10-memory-and-indirection.md), for reserving the blocks into which code is assembled.
- [SWIs](../riscos/02-swis.md), for calling the operating system without machine code.
