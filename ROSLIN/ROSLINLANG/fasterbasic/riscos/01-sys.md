# SWIs and memory

RISC OS provides its services as **SWIs** (software interrupts), which are numbered calls that take values in registers and return values in registers. On ROSLIN the SWIs are answered by libriscos, ROSLIN's RISC OS library, inside the program's own process. A FasterBASIC program calls them with `SYS`, and uses `BLOCK`, `PEEK` and `POKE` to work with the memory blocks that they read and fill.

## How SYS works

```mermaid
flowchart LR
    args["Arguments"] --> regs["Registers R0 to R7"]
    regs --> swi["SWI, always called in its X form"]
    swi -->|"no error"| outs["TO variables and flags"]
    swi -->|"error, plain form"| stop["Program stops with the SWI's message"]
    swi -->|"error, X form"| flags["V flag set, R0 points at the error"]
```

1. Each argument is placed in a register, the first in R0, the second in R1, and so on up to R7. Registers without an argument are 0.
2. The SWI is called. ROSLIN's registers are 64 bits wide, so a register holds a whole address.
3. The registers named after `TO` are copied into variables, and the flags into the variable after `;`.

## The SYS statement

`SYS` is the only statement that calls a SWI. Its arguments are passed in registers, and its results are returned in variables.

### SYS

```
SYS swi [, argument ...] [TO [variable] [, [variable] ...] [; flags]]
```

| Part | Meaning |
|---|---|
| `swi` | The SWI's name as a string, such as `"OS_Write0"`, or its number, such as `&10A` or `0`. |
| `argument` | The value for the next register. An argument may be left empty, as in `SYS "X", 1, , 3`, to leave that register 0. |
| `TO variable, ...` | The variables that receive R0, R1 and so on after the call. Leave a place empty to skip a register. For example, `TO , , n%` reads only R2. |
| `; flags` | A variable that receives the processor flags after the call. |

#### Arguments

| Argument type | Register value |
|---|---|
| An integer | The integer, as 64 bits. |
| A double | The double truncated to an integer. |
| A string | The address of a copy of the string, ending in a zero byte. Each character from 0 to 255 is copied as one byte, and any other character as `?`. The copy is freed after the call. |

At most 8 arguments are used, for R0 to R7.

```fasterbasic
SYS "OS_Write0", "A string argument"     ' R0 is the string's address
SYS "OS_WriteC", 65.9                   ' R0 is 65, so A is written
```

See also: [Results](#results), [BLOCK](#block).

#### Results

| Variable after TO | Receives |
|---|---|
| A numeric variable | The register's value, as a 64-bit integer. A variable that is not yet declared is created as an integer. |
| A string variable | The string that the register points at, read up to the first character below 32, or the empty string if the register is 0. At most 1023 characters are read. |

```fasterbasic
SYS "OS_Write0", "Hello from OS_Write0"
SYS &03                                     ' OS_NewLine, by number
SYS "OS_ReadMonotonicTime" TO t%
PRINT "Centiseconds since the machine started: "; t%
b = BLOCK(64)
SYS "OS_ConvertHex8", &C0FFEE, b, 16 TO hex$
PRINT "In hexadecimal: "; hex$              ' 00C0FFEE
```

Errors: `SWI name not known: NAME` (error &1E6), `No room for a SYS string`.

See also: [BLOCK](#block), [SWI errors](#swi-errors).

#### The flags

The variable after `;` receives the processor flags N, Z, C and V as bits 3 to 0. On ROSLIN, libriscos reports only V, so the variable is 1 when an X SWI has returned an error, and 0 otherwise. N, Z and C are always 0, even for a SWI that sets one of them on RISC OS, such as `OS_BGet` or `OS_ReadEscapeState`.

| Flag | Bit | Test | On ROSLIN |
|---|---|---|---|
| V, overflow: set when an X SWI returns an error | 0 | `flags% BAND 1` | Reported |
| C, carry | 1 | `flags% BAND 2` | Always 0 |
| Z, zero | 2 | `flags% BAND 4` | Always 0 |
| N, negative | 3 | `flags% BAND 8` | Always 0 |

```fasterbasic
SYS "XOS_CLI", "NoSuchCommand" TO ; f%
IF f% BAND 1 THEN PRINT "The command failed"
```

Where RISC OS returns a result in the C flag, use a register instead. For example, `OS_BGet` returns a value above 255 in R0 at the end of a file.

See also: [SWI errors](#swi-errors).

## SWI errors

A SWI can fail with an **error**, which is a number and a message. The effect depends on how the SWI is named.

- **The plain form**, such as `"OS_File"`, or a number without bit 17 (&20000) set. An error stops the program immediately with exit status 1. The runtime prints the SWI's message and number on standard error:

  ```
  File 'nothere' not found (error &D6)
  ```

- **The X form**, such as `"XOS_File"`, or a number with &20000 added. An error does not stop the program. The V flag is set, and R0 contains the address of the RISC OS error block. The other registers are not copied back. The error block contains the error number as a word at offset 0, and the message as a string from offset 4.

```fasterbasic
SYS "XOS_ReadVarVal", "No$Such$Variable", 0, -1, 0, 0 TO e, , n%; f%
IF f% BAND 1 THEN
    PRINT "Error &"; HEX$(PEEKW(e)); ": "; PEEK$(e + 4)
END IF
```

Use the X form whenever an error is expected and must not end the program. In this build, `TRY ... CATCH` cannot be compiled, so the X form is the only way to recover from a SWI error.

## Which SWIs there are

The SWIs come from libriscos, which answers the RISC OS SWIs that ROSLIN supports: the operating system's `OS_` calls, the file system, the Wimp, the VDU drivers, fonts and sprites, sound, and ROSLIN's own modules such as `Declaritive`. A name that libriscos does not know stops the program with `SWI name not known: NAME`.

Some SWIs that programs use often:

| SWI | Number | Use |
|---|---|---|
| `OS_WriteC` | &00 | Write one byte, R0. |
| `OS_Write0` | &02 | Write the string R0 points at. |
| `OS_NewLine` | &03 | Write a new line. |
| `OS_CLI` | &05 | Run a * command, R0. |
| `OS_File` | &08 | Load, save and read information about files. |
| `OS_ReadMonotonicTime` | &42 | R0 = centiseconds since the machine started. |
| `OS_ReadVarVal` | &23 | Read a system variable. |
| `OS_SetVarVal` | &24 | Set a system variable. |
| `OS_ConvertHex8` | &D4 | Convert R0 to 8 hexadecimal digits. |
| `OS_SWINumberFromString` | &39 | Find a SWI's number from its name, R1. |
| `Wimp_Initialise`, `Wimp_Poll` | &400C0, &400C7 | Run as a desktop task. |

[Files, commands and system variables](02-files-and-commands.md) and [desktop windows with Declaritive](04-desktop.md) show some of these in use.

## Memory

### BLOCK

```
BLOCK(size)
```

`BLOCK` allocates `size` bytes of memory, sets them to zero, and returns their address. Use it for the buffers that SWIs read and fill. All the blocks that a program allocates are freed when it ends, and there is no way to free one earlier.

| Limit | Value |
|---|---|
| Size | 1 to 16777216 bytes (16 MB) |
| Blocks in one run | 256 |

```fasterbasic
b = BLOCK(256)
SYS "OS_ReadVarVal", "Sys$Time", b, 255, 0, 3 TO , , got%
POKE b + got%, 0
PRINT "The time is "; PEEK$(b)
```

Errors: `BLOCK size out of range`, `Too many BLOCKs`, `No room for a BLOCK`.

See also: [PEEK](#peek), [POKE](#poke).

### PEEK

```
PEEK(address)
```

`PEEK` returns the byte at an address, as a number from 0 to 255.

```fasterbasic
b = BLOCK(4)
POKE b, 200
PRINT PEEK(b), PEEK(b + 1)          ' 200 0
```

Errors: `PEEK of memory a program cannot read`.

See also: [POKE](#poke), [PEEKW](#peekw), [PEEK$](#peek-1).

### PEEKW

```
PEEKW(address)
```

`PEEKW` returns the 32-bit word at an address, read little-endian, as a signed number from -2147483648 to 2147483647. The address need not be a multiple of 4.

```fasterbasic
b = BLOCK(4)
POKEW b, -1
PRINT PEEKW(b), PEEK(b)             ' -1 255
```

Errors: `PEEK of memory a program cannot read`.

See also: [POKEW](#pokew), [PEEK](#peek).

### PEEK$

```
PEEK$(address)
```

`PEEK$` returns the string at an address, up to the first byte below 32, which is not included. At most 1023 bytes are read. Each byte becomes one character.

```fasterbasic
b = BLOCK(16)
POKE b, 72 : POKE b + 1, 105 : POKE b + 2, 0
PRINT PEEK$(b)              ' Hi
```

Errors: `PEEK of memory a program cannot read`.

See also: [PEEK](#peek), [Results](#results).

### POKE

```
POKE address, value
```

`POKE` writes the low 8 bits of `value` to the byte at an address.

```fasterbasic
b = BLOCK(4)
POKE b, 321                         ' only the low 8 bits: 65
PRINT PEEK(b)                       ' 65
```

Errors: `Expected ',' after the POKE address`, `POKE of memory a program cannot write`.

See also: [PEEK](#peek), [POKEW](#pokew).

### POKEW

```
POKEW address, value
```

`POKEW` writes the low 32 bits of `value` to the word at an address, little-endian.

```fasterbasic
b = BLOCK(8)
POKEW b, &12345678
PRINT HEX$(PEEKW(b)), HEX$(PEEK(b))     ' 12345678 78
```

Errors: `POKE of memory a program cannot write`.

See also: [PEEKW](#peekw), [POKE](#poke).

### Checked addresses

Before each `PEEK` and `POKE`, the runtime checks that the address is in memory that the program's process has mapped. An address outside it stops the program with the message above, instead of with a fault. Memory that is mapped but read-only is not detected by this check, so a `POKE` there causes a [fault](05-environment.md#faults).

See also: [PEEK](#peek), [POKE](#poke), [faults](05-environment.md#faults).

### Building a parameter block

Many SWIs take the address of a block of words. Build it with `BLOCK` and `POKEW`:

```fasterbasic
' OS_Word 1: read the system clock as a 5-byte number of centiseconds
b = BLOCK(8)
SYS "OS_Word", 1, b
PRINT "Low word of the clock: "; PEEKW(b)
```

See also: [BLOCK](#block), [POKEW](#pokew).

## See also

- [Files, commands and system variables](02-files-and-commands.md)
- [Desktop windows with Declaritive](04-desktop.md)
- [Errors and error handling](../language/11-errors.md)
