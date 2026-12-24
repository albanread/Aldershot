# SWI calls

A SWI, short for software interrupt, is a RISC OS system call. Each SWI has a number and a name, such as `OS_Write0` or `Wimp_Initialise`, takes its arguments in registers R0 to R9, and returns its results in the same registers. On ROSLIN the SWIs are provided by libriscos, the library that every ROSLIN program is linked with, so a Forth program reaches RISC OS's services, the Wimp and ROSLIN's own modules through them.

Forth keeps a block of registers in memory, `regs`. A call copies `regs` into the registers, makes the call, and copies the registers back, so the results can be read from `regs` afterwards with `r0` to `r9`.

```forth
\ needs RISC OS: it calls a SWI
: hello ( -- ) z" Hello from a SWI" 1 swi" OS_Write0" sys  0 swi" OS_NewLine" sys ;
: ticks ( -- cs ) 0 swi" OS_ReadMonotonicTime" sys r0 ;
hello  ticks .
\ prints Hello from a SWI <n>
```

The SWI words are written in Forth, on top of two words, `(swi)` and `(swi#)`, that reach libriscos.

## How a call works on ROSLIN

- **Addresses.** Every address that belongs to the Forth, such as `here`, `pad`, a `create`d buffer, a string literal or a block from `allocate`, is below 2 GB. It can be passed to a SWI unchanged, and it can be stored in a 32-bit field of a block with `L!`, as the Wimp's blocks need.
- **Registers are 64 bits.** A SWI that returns a 32-bit value may return it without its sign. [`32>s`](#32s) turns such a value into a signed number, and [`s>32`](#s32) keeps the low 32 bits of a value.
- **Every call is made in the X form.** Forth on ROSLIN always sets the X bit, so a SWI that fails does not stop the process. Instead it returns an error block, and the Forth decides what to do with it. `sys` and `swi` print the error and throw -2. `xsys` and `xswi` pass the error block to the program.
- **An error block** is the address of a word holding the error number, followed by the error's text, ending with a byte of 0. [`.error`](#error) prints the text.
- **The flags.** After each call the cell `swi-flags` is 1 when the SWI returned an error and 0 when it did not. ROSLIN reports the V flag only, and the N, Z and C flags are always 0.
- **Names** are looked up in libriscos's table of SWIs. A name may start with `X`, which is the same SWI. A SWI that is in the table but that ROSLIN does not provide returns an error when it is called.

```mermaid
sequenceDiagram
    participant P as Forth program
    participant R as regs block
    participant L as libriscos
    P->>R: >regs puts R0 to Rk-1
    P->>L: (swi) with the number
    L-->>R: results in R0 to R9
    L-->>P: 0, or an error block
    P->>R: r0, r1 ... read results
```

## Calling a SWI

### sys

```forth
sys ( x0 ... xk-1 k n -- )
```

Calls SWI `n` with R0 to Rk-1 set from the stack, `x0` in R0, and the other registers up to R9 set to 0. When the SWI returns an error, `sys` prints a new line, the error's text and another new line, and throws -2.

| Operand | Meaning |
|---|---|
| `x0 ... xk-1` | The values for R0 to Rk-1, with R0 deepest |
| `k` | How many registers are given, from 0 to 10 |
| `n` | The SWI's number, usually from `swi"` |

```forth
\ needs RISC OS: it calls a SWI
: mode ( -- n ) 135 0 0 3 swi" OS_Byte" sys r2 ;   \ OS_Byte 135 gives the screen mode in R2
\ prints nothing
```

See also: [`xsys`](#xsys), [`swi`](#swi), [`swi"`](#swi-2).

### xsys

```forth
xsys ( x0 ... xk-1 k n -- err | 0 )
```

Calls SWI `n` as `sys` does, but returns the error block, or 0 when there was no error, instead of throwing.

```forth
\ needs RISC OS: it calls a SWI
create buf 256 allot
: var ( z-name -- c-addr u | 0 0 )
  buf 255 0 3 5 swi" OS_ReadVarVal" xsys if 0 0 else buf r2 then ;
z" Sys$Time" var type cr
\ prints <time> — Sys$Time, the time of day as RISC OS gives it, such as 16:15:41
```

See also: [`sys`](#sys), [`.error`](#error).

### swi

```forth
swi ( n -- )
```

Calls SWI `n` with the registers as they are in `regs`. When the SWI returns an error, `swi` prints it and throws -2. Use it when the registers have been set by hand.

```forth
\ needs RISC OS: it calls a SWI
z" Hi" regs !  swi" OS_Write0" swi
\ prints Hi
```

See also: [`xswi`](#xswi), [`regs`](#regs).

### xswi

```forth
xswi ( n -- err | 0 )
```

Calls SWI `n` with the registers in `regs`, and returns the error block or 0.

```forth
\ needs RISC OS: it calls a SWI
z" Hello" regs !
swi" OS_Write0" xswi ?dup if .error then
\ prints Hello
```

See also: [`swi`](#swi).

### (swi)

```forth
(swi) ( addr n -- err | 0 )
```

Calls SWI `n` with R0 to R9 taken from the ten cells at `addr`, writes the registers back there, and writes the flags into the eleventh cell. It returns the error block or 0. `xswi` is `regs swap (swi)`.

```forth
\ needs RISC OS: it calls a SWI
create my-regs 11 cells allot
my-regs 11 cells 0 fill
my-regs swi" OS_ReadMonotonicTime" (swi) drop  my-regs @ .
\ prints <n>
```

See also: [`xswi`](#xswi).

## The register block

### regs

```forth
regs ( -- addr )
```

Returns the address of the register block, which is eleven cells holding R0 to R9 and then the flags.

```forth
\ needs RISC OS: the call of the example before
regs 3 cells + @ .   \ R3 after the last call
\ prints <n>
```

See also: [`>regs`](#regs-1), [`r0`](#r0).

### >regs

```forth
>regs ( x0 ... xk-1 k -- )
```

Sets R0 to R9 in `regs` to 0, then stores `x0` to `xk-1` in R0 to Rk-1. `sys` and `xsys` use it.

```forth
10 20 30 3 >regs  r0 . r1 . r2 . r3 .    \ prints 10 20 30 0
```

See also: [`regs`](#regs).

### r0

```forth
r0 ( -- x )
```

Returns R0 after the last call.

```forth
\ needs RISC OS: it calls a SWI
0 swi" OS_ReadMonotonicTime" sys  r0 .    \ the time in centiseconds
\ prints <n>
```

See also: [`r1`](#r1), [`regs`](#regs).

### r1

```forth
r1 ( -- x )
```

Returns R1 after the last call.

```forth
1 2 2 >regs  r1 .    \ prints 2
```

See also: [`r0`](#r0).

### r2

```forth
r2 ( -- x )
```

Returns R2 after the last call.

```forth
\ needs RISC OS: it calls a SWI
135 0 0 3 swi" OS_Byte" sys  r2 .    \ the screen mode
\ prints <n>
```

See also: [`r0`](#r0).

### r3

```forth
r3 ( -- x )
```

Returns R3 after the last call.

See also: [`r0`](#r0).

### r4

```forth
r4 ( -- x )
```

Returns R4 after the last call.

See also: [`r0`](#r0).

### r5

```forth
r5 ( -- x )
```

Returns R5 after the last call.

See also: [`r0`](#r0).

### r6

```forth
r6 ( -- x )
```

Returns R6 after the last call.

See also: [`r0`](#r0).

### r7

```forth
r7 ( -- x )
```

Returns R7 after the last call.

```forth
1 2 3 4 5 6 7 8 8 >regs  r7 .    \ prints 8
```

See also: [`r0`](#r0), [`regs`](#regs).

### r8

```forth
r8 ( -- x )
```

Returns R8 after the last call.

```forth
1 2 3 4 5 6 7 8 9 9 >regs  r8 .    \ prints 9
```

See also: [`r0`](#r0), [`regs`](#regs).

### r9

```forth
r9 ( -- x )
```

Returns R9 after the last call.

```forth
1 2 3 4 5 6 7 8 9 10 10 >regs  r9 .    \ prints 10
```

See also: [`r0`](#r0), [`regs`](#regs).

### swi-flags

```forth
swi-flags ( -- addr )
```

Returns the address of the cell that holds the flags of the last call, which is 1 when it returned an error and otherwise 0.

```forth
\ needs RISC OS: it calls a SWI
z" NoSuch$Var" buf 255 0 3 5 swi" XOS_ReadVarVal" xsys drop swi-flags @ .   \ prints 1
```

See also: [`xsys`](#xsys).

## SWI numbers

### swi"

```forth
swi" name" ( -- n )
```

Returns the number of the SWI called `name`. The name is looked up when the word is read, so in a definition the number is compiled as a literal and costs nothing at run time. Spaces around the name are ignored.

```forth
\ needs RISC OS: it calls a SWI
swi" OS_Write0" hex. \ prints 2
```

Errors: an unknown name reports `no such SWI: NAME`.

See also: [`swi#`](#swi-3).

### swi#

```forth
swi# ( c-addr u -- n )
```

Returns the number of the SWI whose name is the string `c-addr u`, or -1 when there is none. It looks the name up when it runs.

```forth
\ needs RISC OS: only there are SWIs known by name
s" Wimp_Poll" swi# hex.   \ prints 400C7
```

See also: [`swi"`](#swi-2).

### (swi#)

```forth
(swi#) ( c-addr u -- n )
```

The word that `swi#` is built on. It returns the same result.

```forth
\ needs RISC OS: only there are SWIs known by name
s" OS_Write0" (swi#) hex.    \ prints 2
```

See also: [`swi#`](#swi-3).

## Errors and 32-bit values

### .error

```forth
.error ( err -- )
```

Prints the text of the error block `err`.

```forth
\ needs RISC OS: it calls a SWI
: try-read ( z-name -- )
  buf 255 0 3 5 swi" XOS_ReadVarVal" xsys ?dup if ." error: " .error else buf r2 type then cr ;
z" NoSuch$Variable" try-read
\ prints error: System variable 'NoSuch$Variable' not found
```

See also: [`xsys`](#xsys).

### s>32

```forth
s>32 ( n -- u )
```

Keeps the low 32 bits of `n`, so that -1 becomes 4294967295. Use it to compare a register with a 32-bit value.

```forth
-1 s>32 .    \ prints 4294967295
```

See also: [`32>s`](#32s).

### 32>s

```forth
32>s ( u -- n )
```

Reads the low 32 bits of `u` as a signed 32-bit number, so that 4294967295 becomes -1.

```forth
$FFFFFFFF 32>s .   \ prints -1
```

See also: [`s>32`](#s32).

## Common SWIs

These are SWIs that Forth programs often use. The [System services](04-system-services.md) chapter shows more of them in use.

| SWI | Registers in | Registers out | What it does |
|---|---|---|---|
| `OS_WriteC` | R0 a character | | Writes one character |
| `OS_Write0` | R0 a zero-terminated string | | Writes the string |
| `OS_NewLine` | | | Writes a new line |
| `OS_ReadMonotonicTime` | | R0 centiseconds | Time since the machine started |
| `OS_ReadVarVal` | R0 name, R1 buffer, R2 size, R3 0, R4 3 | R2 length | Reads a system variable |
| `OS_SetVarVal` | R0 name, R1 value, R2 length, R3 0, R4 type | | Sets a system variable |
| `OS_CLI` | R0 a command line | | Runs a `*` command |
| `OS_File` | R0 reason, R1 name, ... | depends on the reason | Reads and sets a file's information |
| `OS_Byte` | R0 reason, R1, R2 | R1, R2 | Many small services |
| `Wimp_Initialise` | R0 version, R1 `TASK`, R2 name | R1 task handle | Makes the program a Wimp task |

The register layouts are those of RISC OS. ROSLIN's own specification lists the SWIs it provides.
