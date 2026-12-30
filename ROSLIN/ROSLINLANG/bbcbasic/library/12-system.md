# System statements

This chapter describes the statements and functions that reach the operating system directly: the clock (`TIME`, `TIME$`), operating-system calls (`SYS`), machine code (`CALL`, `USR`), commands (`OSCLI` and `*`), the input devices (`ADVAL`), waiting for the display (`WAIT`) and leaving BASIC (`QUIT`). [SWIs](../riscos/02-swis.md) describes `SYS` in more depth, and [star commands](../riscos/01-star-commands.md) lists the commands.

## The clock

### TIME

```basic
TIME
TIME = value
```

`TIME` is a clock that counts centiseconds, hundredths of a second. Reading it returns its count. Assigning to it sets the count, which then continues from the new value. It is the usual way to time part of a program or to pace a game.

```basic
TIME = 0
PROCwork
PRINT "That took "; TIME / 100; " seconds"
```

```basic
next% = TIME + 5
REPEAT UNTIL TIME >= next%    : REM wait 5 centiseconds
```

`LET TIME = 0` is a syntax error. Write `TIME = 0`.

See also: [TIME$](#time-1), [WAIT](#wait).

### TIME$

```basic
TIME$
```

`TIME$` returns the date and time as a string of 24 characters, in the form `Wed,18 Nov 2026.14:28:37`.

```basic
PRINT "Started at "; TIME$
date$ = LEFT$(TIME$, 15)
clock$ = RIGHT$(TIME$, 8)
```

On RISC OS, assigning a string to `TIME$` sets the computer's clock. On ROSLIN the clock belongs to Linux, and the assignment raises error &1E6, `SWI &4305F not known`.

The system variables `Sys$Time`, `Sys$Date` and `Sys$Year` also give the parts of the date and time.

See also: [TIME](#time).

## Calling the operating system

### SYS

```basic
SYS swi [, input, ...] [TO [output] [, output ...] [; flags]]
```

`SYS` calls an operating-system routine, which RISC OS calls a SWI. The SWI is given by its name, as a string such as `"OS_WriteC"`, or by its number. Up to ten inputs are passed in the processor registers R0 to R9. A number is passed unchanged, and a string is passed as the address of a copy ended by a zero byte. After `TO`, up to ten variables receive R0 to R9, left to right. A comma with no variable skips a register. A variable after `;` receives the processor's flags, N, Z, C and V, as a number from 0 to 15, in which V, the error flag, is 1.

```basic
SYS "OS_WriteC", 65                         : REM writes A
SYS "OS_ReadMonotonicTime" TO t%
SYS "OS_File", 17, "<Choices$Write>.Scores" TO type%, , , , length%
SYS "XOS_File", 17, name$ TO type% ; flags%
IF flags% AND 1 THEN PRINT "failed"
```

A SWI whose name starts with `X` returns an error by setting the V flag instead of raising it, so the program can test it with `;`. Without the `X`, an error from the SWI is raised as a BASIC error.

A variable after `TO` that is a string variable receives the string at the address the register holds, up to the first zero byte, linefeed or carriage return. A string of 255 bytes or more is returned as an empty string.

[SWIs](../riscos/02-swis.md) describes the conventions in full, and which SWIs ROSLIN provides.

Errors:

| Error | Cause |
|---|---|
| 51, `Too many input expressions for SYS` | More than ten inputs |
| 51, `Too many output variables for SYS` | More than ten outputs |
| &1E6, `SWI &... not known` | A SWI that does not exist on ROSLIN |
| The SWI's own error | A SWI that fails, called without the `X` |

See also: [SYS(](#sys-1), [CALL](#call), [OSCLI](#oscli).

### SYS(

```basic
SYS(name$)
SYS(number)
SYS(-n)
```

As a function, `SYS` converts between SWI names and numbers, and reports facts about BASIC itself.

| Argument | Returns |
|---|---|
| A string | The number of the SWI with that name |
| A number, 0 or more | The name of the SWI with that number, as a string |
| -1 | &BA51C005, which identifies BBC BASIC |
| -2 | BASIC's version multiplied by 100 |
| -3 | The language version: 6 for this BASIC |
| -4 | A word of flags: 0 for this BASIC |
| -5 | The processor that BASIC's own code was written for: 0, 32-bit ARM |
| -6 | The width of a machine word, in bits: 32 |
| -7 | The width of an integer, in bits: 32 |
| -8 | The width of a real, in bits: 64 |
| -9 | The longest string, as a power of two: 8, for 256 |
| -10 | The form of reals: 2, for the VFP form |
| -11 | The address of BASIC's workspace |
| -12 | The address of BASIC's table of routines for machine code |

```basic
PRINT ~SYS("OS_WriteC")       : REM prints 0
PRINT SYS(&20000)             : REM prints XOS_WriteC
IF SYS(-3) >= 6 THEN PRINT "64-bit reals"
```

Errors: 15, `Subscript out of range`, for a negative argument beyond -12.

See also: [SYS](#sys).

## Machine code

On ROSLIN, BASIC runs machine code that its assembler made for the machine's own processor, AArch64 or x86-64, as [the inline assembler](../language/11-inline-assembler.md#running-assembled-code-on-roslin) explains. `CALL` and `USR` of any other address, or of ARM code, raise error &FC, `Call to &XXXXXXXX, which is not compiled code`. The one exception is a word holding an ARM `SWI` instruction followed by the word &E1A0F00E (`MOV PC,R14`), which BASIC runs as a call of that SWI.

### CALL

```basic
CALL address [, parameter ...]
```

`CALL` calls machine code at `address`. Before the call, the resident integers `A%` to `H%` are copied into the registers R0 to R7. The parameters, which must be variables, are described in a block whose address is in R9, with their number in R10, so that the code can read and change them. Assembled code finds these registers in the [register block](../language/11-inline-assembler.md#running-assembled-code-on-roslin).

```basic
DIM c% 8
!c% = &EF000100 + 65          : REM SWI OS_WriteI+65
c%!4 = &E1A0F00E              : REM MOV PC,R14
CALL c%                       : REM writes A
```

Errors: &FC, `Call to &..., which is not compiled code`.

See also: [USR](#usr), [SYS](#sys).

### USR

```basic
USR address
```

`USR` calls machine code as `CALL` does, with `A%` to `H%` in R0 to R7, and returns the value left in R0 as an integer.

```basic
DIM c% 8
!c% = &EF000000               : REM SWI OS_WriteC
c%!4 = &E1A0F00E
A% = 66
X% = USR c%                   : REM writes B, and X% is 66
```

Errors: as for [CALL](#call).

See also: [CALL](#call), [SYS](#sys), [The inline assembler](../language/11-inline-assembler.md).

## Commands

### OSCLI

```basic
OSCLI string
```

`OSCLI` passes a string to the operating system's command line interpreter, as if it had been typed after `*`. Unlike a `*` line, the string may be built by the program.

```basic
OSCLI "Cat " + dir$
OSCLI "Copy " + from$ + " " + to$ + " ~CF"
```

Errors: the command's own error, such as `File 'name' not found`.

See also: [* commands](#-commands).

### * commands

```basic
*command
```

A statement that starts with `*` passes the rest of its line, unchanged, to the command line interpreter. Nothing after it on the line is treated as BASIC, including colons. Use `OSCLI` when the command must include the value of a variable.

```basic
*Cat
*Set MyApp$Option on
```

See also: [OSCLI](#oscli), [star commands](../riscos/01-star-commands.md).

## Input devices

### ADVAL

```basic
ADVAL n
```

`ADVAL` reads RISC OS's input buffers and analogue devices.

| Argument | Returns |
|---|---|
| -1 | The number of characters waiting in the keyboard buffer |
| -2 | The number of characters waiting in the serial input buffer |
| -3 to -9 | The free space in other buffers |
| 0 | The two fire buttons, in bits 0 and 1: the lowest button of the first and the second game controller |
| 1, 2 | The first controller's left stick, x and y, 0 to 65520, as on the BBC Micro: about 32768 at rest. x grows to the left and y upwards |
| 3, 4 | The same for the second controller. With no controller, 0 to 4 return 0 |

```basic
IF ADVAL(-1) > 0 THEN k% = GET
```

See also: [INKEY](05-keyboard-input.md#inkey), [game controllers](#game-controllers).

### Game controllers

`SYS "Gamepad_Read"` reads a game controller, selected by slot 0 to 3, or -1 for every controller as one. It returns the buttons held, the buttons pressed since the last read, the two sticks from -32767 to 32767 (right and up are positive), and the two triggers. [Game controllers](../../programming/gamepane/06-game-controllers.md) lists the buttons' numbers and the other calls.

```basic
x% = 640 : y% = 512
REPEAT
  WAIT
  SYS "Gamepad_Read",-1 TO held%,pressed%,lx%,ly%
  x% += lx% DIV 2048 : y% += ly% DIV 2048
  IF held% AND 1 THEN GCOL 1 ELSE GCOL 7
  CIRCLE FILL x%,y%,16
  IF pressed% AND 2 THEN SYS "Gamepad_Rumble",-1,70,70,20
UNTIL INKEY(-113)
```

The stick moves the circle, the lowest button colours it, and the button at the right shakes the controller for a fifth of a second. While a program is reading the controllers, they type no keys.

`SYS "Gamepad_Event" TO what%,slot%` reports one controller that has been connected (1) or disconnected (2) since the program last asked, or returns 0 when there is nothing more to report.

## Waiting

### WAIT

```basic
WAIT
```

`WAIT` waits until the display starts its next frame. In a `!BASIC` window that happens 50 times a second. A game that draws once a frame and then runs `WAIT` moves smoothly, at the same speed on every machine.

```basic
REPEAT
  PROCdraw_frame
  WAIT
UNTIL INKEY(-113)             : REM until Escape is held
```

See also: [TIME](#time).

## Leaving BASIC

### QUIT

```basic
QUIT [code]
QUIT
```

The statement `QUIT` ends the program and leaves BASIC immediately, from anywhere in the program. With `code`, it also sets the return code that the operating system keeps in `Sys$ReturnCode`. A code greater than `Sys$RCLimit`, which is 256 unless it is set, makes the caller receive error &1E2, `Return code limit exceeded`.

As a function, `QUIT` returns `TRUE` when BASIC was started with `-quit`, so that it will leave BASIC when the program ends, and `FALSE` otherwise. `!BASIC` starts every program it runs with `-quit`.

```basic
IF errors% THEN QUIT 1
IF NOT QUIT THEN PRINT "Type RUN to try again"
```

In a `!BASIC` window, `QUIT` typed at the `>` prompt leaves the window open with BASIC ended, and the next key starts BASIC again, as [the prompt](../guide/02-the-prompt.md#leaving-basic) describes.

See also: [END](../language/06-control-flow.md#end).

## See also

- [SWIs](../riscos/02-swis.md), for the registers and conventions of `SYS`.
- [Star commands](../riscos/01-star-commands.md), for the commands that `OSCLI` can issue.
- [System variables and the environment](../riscos/08-system-variables-and-environment.md), for `Sys$ReturnCode` and other variables.
