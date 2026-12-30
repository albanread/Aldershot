# SWI calls

A SWI is a RISC OS system call. It has a number and a name, such as &02 and `OS_Write0`, and takes its arguments in registers R0 to R9. On ROSLIN the SWIs are handled by libriscos, ROSLIN's library of RISC OS calls, so a BCPL program can use the SWIs that libriscos provides: text output, the keyboard, files, system variables, `*` commands, the Wimp, Declaritive and the game pane. This chapter describes the built-in routines that call SWIs and read their results.

## Registers

A SWI's registers are a vector of ten words, `r!0` to `r!9`, which stand for R0 to R9. `VEC 9` makes one. The program stores the inputs in the vector, calls the SWI, and reads the outputs from the same vector.

- On ROSLIN each register is a whole 64-bit word, so an address of any kind fits: a string, a `VEC`, a `GETVEC` block or a list cell.
- A string is the address of zero-terminated bytes, so it can be placed directly in a register that takes a string.
- After the call, every register holds the SWI's output value. Registers the SWI does not set keep their input values.
- After an error, `r!0` holds the address of the error block, and the other registers keep their input values, because libriscos does not return what the SWI set before it failed.

```bcpl
LET r = VEC 9
r!0 := "Hello*N"
SYS(#X02, r)                      // OS_Write0: R0 is the string
```

A register vector can be reused for many calls.

The diagram shows the path of one call. The program fills the vector, the run-time system passes the registers to libriscos, and the results are returned in the same vector. `SYS` stops the program on an error, whereas `XSYS` returns the error block instead.

```mermaid
sequenceDiagram
    participant P as BCPL program
    participant R as Run-time system
    participant L as libriscos
    P->>R: SYS or XSYS, with the SWI number and r
    R->>L: The SWI, with R0 to R9 from r
    L-->>R: Output registers, or an error block
    R-->>P: r updated, or the error
```

## Calling SWIs

### SYS

```bcpl
SYS(number, r)
```

`SYS` calls the SWI `number` with the registers in the vector `r`, and writes the outputs back to `r`. It returns 0. If the SWI returns an error, `SYS` stops the program with the error's text and number, in the form `<text> (error &<number>)`.

| Parameter | Meaning |
|---|---|
| `number` | The SWI's number, such as `#X42` for `OS_ReadMonotonicTime`. The X bit, &20000, is added for you. |
| `r` | A vector of ten words for R0 to R9, or 0 when the SWI takes no input and the program wants no output |

```bcpl
LET now() = VALOF $( LET r = VEC 9
    SYS(#X42, r)                  // OS_ReadMonotonicTime
    RESULTIS r!0                  // centiseconds
$)
```

See also: [XSYS](#xsys), [SYSN](#sysn).

### XSYS

```bcpl
e := XSYS(number, r)
```

`XSYS` calls the SWI as `SYS` does, but does not stop the program on an error. It returns 0 when the SWI succeeded, or the address of the SWI's [error block](../glossary.md#e) when it failed. Read the block with `ERRNUM` and `ERRTEXT`.

```bcpl
LET r = VEC 9
LET e = 0
r!0 := "NoSuchCommand"
e := XSYS(#X05, r)                // OS_CLI
UNLESS e = 0 DO WRITEF("Failed: %s*N", ERRTEXT(e))
```

See also: [ERRNUM](#errnum), [ERRTEXT](#errtext), [SYSFLAGS](#sysflags).

### SYSN

```bcpl
SYSN(name, r)
```

`SYSN` calls the SWI with the given name, as `SYS` calls one by number. The name is looked up in libriscos's table of SWI names each time, so `SYS` with a number is a little quicker in a loop. A name that is not a SWI stops the program with `SYSN: no SWI is called <name>`.

```bcpl
LET r = VEC 9
SYSN("OS_ReadMonotonicTime", r)
WRITEF("Up for %d seconds*N", r!0 / 100)
```

### XSYSN

```bcpl
e := XSYSN(name, r)
```

`XSYSN` calls the SWI with the given name, as `XSYS` calls one by number. It returns 0 or the address of an error block. A name that is not a SWI still stops the program, with `SYSN: no SWI is called <name>`.

### SWINUMBER

```bcpl
n := SWINUMBER(name)
```

`SWINUMBER` returns the number of the SWI with the given name, or -1 when there is no such SWI. Use it to look a name up once, then call `SYS` with the number.

```bcpl
LET writec = SWINUMBER("OS_WriteC")
IF writec < 0 DO STOP(1)
```

### SYSFLAGS

```bcpl
f := SYSFLAGS()
```

`SYSFLAGS` returns the processor flags that the last SWI call left, as four bits: N in bit 3, Z in bit 2, C in bit 1 and V in bit 0. V is set when the SWI returned an error. On ROSLIN, libriscos reports only V, so `SYSFLAGS` is 1 after an error and 0 otherwise.

## Error blocks

A RISC OS error is an error block: a 32-bit error number followed by the error's text, ending with a zero byte. `XSYS` and `XSYSN` return its address.

### ERRNUM

```bcpl
n := ERRNUM(e)
```

`ERRNUM` returns the error number from the error block at `e`. It returns 0 when `e` is 0 or negative.

### ERRTEXT

```bcpl
s := ERRTEXT(e)
```

`ERRTEXT` returns the error's text as a new string. It returns an empty string when `e` is 0 or negative.

```bcpl
LET START() BE $(
    LET r = VEC 9
    LET e = 0
    r!0 := "NotACommand"
    e := XSYSN("OS_CLI", r)
    WRITEF("XOS_CLI gave error &%x (flags %d): ", ERRNUM(e), SYSFLAGS())
    WRITES(ERRTEXT(e)); NEWLINE()
$)
```

## Addresses and strings

### CSTR

```bcpl
s := CSTR(address)
```

`CSTR` makes a new BCPL string from the bytes at `address`, up to the first byte below 32. RISC OS strings end with a zero byte, a carriage return or another control character, and `CSTR` stops at any of them. It reads at most 65536 bytes. For an address of 0 or less, it returns an empty string.

Use `CSTR` to convert a string that a SWI returns, or a buffer that a SWI filled, into a BCPL string.

```bcpl
LET START() BE $(
    LET r = VEC 9
    LET buf = GETVEC(32)                  // 264 bytes
    r!0 := "Sys$Time"; r!1 := buf; r!2 := 255; r!3 := 0; r!4 := 3
    IF XSYSN("OS_ReadVarVal", r) = 0 DO $(
        buf%(r!2) := 0                    // R2 is the length read
        WRITES("Sys$Time is "); WRITES(CSTR(buf)); NEWLINE()
    $)
    FREEVEC(buf)
$)
```

### ADDR

```bcpl
p := ADDR(p)
```

`ADDR` checks that `p` can be passed to a SWI as an address, and returns it. In BOX, where SWIs take 32-bit registers, it stops the program for an address above 4 GB. On ROSLIN every address can be passed to a SWI, so `ADDR` returns `p` unchanged. It is kept so that programs written for BOX run unchanged.

## The SWIs in the library

The library modules use these SWIs. Any other SWI that libriscos provides can be called in the same way.

| Number | Name | Used by |
|---|---|---|
| &00 | `OS_WriteC` | `riscos_vdu` |
| &02 | `OS_Write0` | `riscos_write0` |
| &03 | `OS_NewLine` | `riscos_newline` |
| &05 | `OS_CLI` | `riscos_cli` |
| &06 | `OS_Byte` | `riscos_inkey` |
| &09 | `OS_Args` | `FINDAPPEND` |
| &0C | `OS_GBPB` | File streams |
| &0D | `OS_Find` | `FINDINPUT`, `FINDOUTPUT`, `FINDAPPEND`, `ENDSTREAM` |
| &23 | `OS_ReadVarVal` | `riscos_getenv` |
| &42 | `OS_ReadMonotonicTime` | `riscos_time` |
| &45 | `OS_Plot` | `riscos_plot` |
| &400C7 | `Wimp_Poll` | `declaritive_poll` |
| &400E1 | `Wimp_PollIdle` | `declaritive_poll` |
| &C0280 to &C0296 | `GamePane_...` | The [gamepane module](05-gamepane.md) |
| &C0380 to &C038A, &C0390 to &C0392 | `Declaritive_...` | The [declaritive module](04-declaritive.md) |
| &C04C0 to &C04C5 | `Gamepad_...` | The [gamepad module](05-gamepane.md#game-controllers) |

## Escape

On ROSLIN the run-time system does not watch for Escape, so a SWI call is never interrupted by it. In the IDE, the Escape key ends the program with a termination signal. A program that should stop when a key is pressed can test for it itself, for example with [`riscos_inkey`](02-the-riscos-module.md#riscos_inkey).

## See also

- [The riscos module](02-the-riscos-module.md)
- [Errors](../language/12-errors.md#swis)
- [Strings and characters](../language/08-strings-and-characters.md#strings-and-risc-os)
