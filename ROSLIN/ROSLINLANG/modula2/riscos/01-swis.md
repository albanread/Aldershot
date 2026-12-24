# SWIs

A [SWI](../glossary.md#s), a software interrupt, is a call into RISC OS. Everything the system offers, from writing a character to opening a window, is a SWI with a number and a name such as `OS_WriteC` or `Wimp_Poll`. A SWI takes its arguments in the processor's registers R0 to R9 and returns its results in them. On ROSLIN the SWIs are handled by libriscos, ROSLIN's RISC OS library, inside the program's own process.

A Modula-2 program calls SWIs with the module `SWI`. This chapter describes the module and shows how to pass numbers, strings and blocks of memory.

## Calling a SWI

1. Declare a variable of type `SWI.Regs`, the ten registers.
2. Store the arguments in its elements: `r[0]`, `r[1]` and so on.
3. Call the SWI by name with `SWI.CallName`, or by number with `SWI.Call`.
4. Read the results from the same elements.

```modula2
MODULE Uptime;
IMPORT SWI;
FROM STextIO IMPORT WriteString, WriteLn;
FROM SWholeIO IMPORT WriteCard;
VAR r: SWI.Regs;
BEGIN
  SWI.CallName("OS_ReadMonotonicTime", r);
  WriteString("Up for "); WriteCard(r[0] DIV 100, 1); WriteString(" s"); WriteLn
END Uptime.
```

A SWI that fails returns an [error block](../glossary.md#e), which is a word with the error number followed by the error's text. `Call` and `CallName` convert the error into an exception. `XCall` and `XCallName` return the error block instead, or `NIL` if there was no error. The names come from the RISC OS convention that a SWI's "X form" returns errors rather than raising them.

```modula2
r[0] := 255; r[1] := SWI.Str("NoSuchFile");
e := SWI.XCallName("OS_File", r);
IF e # NIL THEN SWI.ErrorText(e, s); WriteString("OS_File said: "); WriteString(s); WriteLn END
```

## Addresses and strings

The registers hold 64 bits each on ROSLIN, so any address in the program can be passed to a SWI, whether it is a global variable, a local variable, or memory from `NEW` or `Storage.ALLOCATE`. Pass an address with `SWI.Addr(ADR(x))`.

RISC OS strings are bytes ending in a zero byte or a control character, while Modula-2's `CHAR` is 16 bits. Strings must therefore be converted:

- To pass a string to a SWI, use `SWI.Str(s)`. It makes a copy of `s` in Latin-1 with a zero byte at the end, and returns its address. The copy lasts until the program ends.
- To read a string that a SWI left in memory, use `SWI.GetStr(address, s)`. It copies bytes into `s` until a control character.
- For a buffer that a SWI fills, declare an `ARRAY OF ACHAR`, whose elements are bytes, and pass `SWI.Addr(ADR(buf))`.

```modula2
VAR r: SWI.Regs; buf: ARRAY [0..255] OF ACHAR; s: ARRAY [0..255] OF CHAR;
...
r[0] := SWI.Str("Sys$Year"); r[1] := SWI.Addr(ADR(buf)); r[2] := 255; r[3] := 0; r[4] := 3;
IF SWI.XCallName("OS_ReadVarVal", r) = NIL THEN
  buf[r[2]] := 0C;                        (* the SWI gives the length, not a terminator *)
  SWI.GetStr(SWI.Addr(ADR(buf)), s); WriteString(s)
END
```

Because `SWI.Str` keeps every copy until the program ends, a loop that calls it many thousands of times uses memory each time. In a long loop, copy the string into your own `ARRAY OF ACHAR` once, and pass its address.

## Blocks of words

Many SWIs read or write a block of 32-bit words. Declare it as an `ARRAY OF CARDINAL32`, or `INTEGER32` for signed words, and pass its address:

```modula2
VAR block: ARRAY [0..63] OF CARDINAL32;
r[1] := SWI.Addr(ADR(block));
SWI.CallName("Wimp_GetWindowState", r)
```

Use `CARDINAL8` for bytes, and record types with sized fields for structured blocks.

## Signed values

The registers are `CARDINAL64`. A SWI that takes or returns a signed 32-bit number, such as a coordinate, needs a conversion:

- To pass a negative number to a SWI that reads a 32-bit register, pass its 32-bit two's complement, as the procedure `W` below does. The `GamePane` module uses the same procedure.
- To read a signed 32-bit result, convert through `INTEGER32`: `VAL(INTEGER, VAL(INTEGER32, VAL(CARDINAL32, r[0])))`.

```modula2
PROCEDURE W (x: INTEGER): CARDINAL64;          (* a signed 32-bit value for a register *)
BEGIN
  IF x >= 0 THEN RETURN VAL(CARDINAL64, x) END;
  RETURN 0FFFFFFFFH - VAL(CARDINAL64, -(x + 1))
END W;
```

## The SWI module

### SWI.Regs

```
TYPE Regs = ARRAY [0..9] OF CARDINAL64;
```

The registers R0 to R9. Every call passes all ten in and reads all ten back.

### SWI.XBit

```
CONST XBit = 20000H;
```

The bit that marks the X form of a SWI number. The module always calls the X form itself, so a program does not need to add it.

### SWI.Call

```
PROCEDURE Call (swi: CARDINAL32; VAR r: Regs);
```

Calls the SWI with number `swi`, with the registers `r` in and out. If the SWI returns an error, it raises an exception whose source is `SWI.Source()`, whose number is the error's number, and whose message is the error's text.

```modula2
PROCEDURE Vdu (c: CARDINAL);                    (* OS_WriteC is SWI 0 *)
BEGIN r[0] := c; SWI.Call(0, r) END Vdu;
```

### SWI.XCall

```
PROCEDURE XCall (swi: CARDINAL32; VAR r: Regs): ADDRESS;
```

Calls the SWI with number `swi`. Returns the address of the error block, or `NIL` if the SWI succeeded.

```modula2
IF SWI.XCall(GPAttach, r) # NIL THEN WriteString("not in a game pane") END
```

### SWI.CallName

```
PROCEDURE CallName (name: ARRAY OF CHAR; VAR r: Regs);
```

Calls the SWI with the given name, as `Call` does. The name is looked up once and remembered for later calls. A name that is not known raises an exception with the number 1E6H and the message `SWI name not known: <name>`.

```modula2
SWI.CallName("OS_NewLine", r)
```

### SWI.XCallName

```
PROCEDURE XCallName (name: ARRAY OF CHAR; VAR r: Regs): ADDRESS;
```

Calls the SWI with the given name, as `XCall` does. A name that is not known still raises an exception.

### SWI.Number

```
PROCEDURE Number (name: ARRAY OF CHAR): CARDINAL32;
```

The number of the SWI with the given name. A name that is not known raises an exception, as for `CallName`.

```modula2
CONST GPPresent = 0C0281H;
n := SWI.Number("GamePane_Present")      (* 0C0281H *)
```

### SWI.Flags

```
PROCEDURE Flags (): CARDINAL32;
```

The processor flags N, Z, C and V after the last call, as bits 3, 2, 1 and 0. On ROSLIN the SWI layer reports only the V flag, so `Flags()` is 1 after a SWI that returned an error and 0 otherwise. A SWI that returns a result in the carry flag on RISC OS cannot be read this way on ROSLIN.

### SWI.Addr

```
PROCEDURE Addr (a: ADDRESS): CARDINAL64;
```

The address `a` as a register value. On ROSLIN every address is valid. On BOX, where registers hold 32 bits, it raises an exception for an address above 4 GB, so programs that use `Addr` run on both.

### SWI.Str

```
PROCEDURE Str (s: ARRAY OF CHAR): CARDINAL64;
```

Makes a copy of the string `s`, in Latin-1 bytes with a zero byte at the end, and returns its address as a register value. A character above 255 becomes `?`. The copy lasts until the program ends.

### SWI.GetStr

```
PROCEDURE GetStr (a: CARDINAL64; VAR s: ARRAY OF CHAR);
```

Copies the string at address `a` into `s`, one byte to each `CHAR`, until a byte below 32 or until `s` is full. A `0C` follows if there is room. An address of 0 produces the empty string.

### SWI.ErrorNumber

```
PROCEDURE ErrorNumber (e: ADDRESS): CARDINAL32;
```

The number of the error block at `e`.

### SWI.ErrorText

```
PROCEDURE ErrorText (e: ADDRESS; VAR s: ARRAY OF CHAR);
```

The text of the error block at `e`. If `e` is `NIL`, `s` is the empty string.

```modula2
e := SWI.XCallName("OS_Byte", r);         (* OS_Byte 0 returns the OS version as an error *)
IF e # NIL THEN SWI.ErrorText(e, s); WriteString(s) END
```

### SWI.Source

```
PROCEDURE Source (): CARDINAL;
```

The exception source of the exceptions that `Call` and `CallName` raise. Compare it in a handler with `EXCEPTIONS.IsCurrentSource`:

```modula2
EXCEPT
  IF EXCEPTIONS.IsCurrentSource(SWI.Source()) THEN
    EXCEPTIONS.GetMessage(msg); WriteString("RISC OS error: "); WriteString(msg); WriteLn
  END;
  RETURN
```

## Errors

| Message | Cause |
|---|---|
| The error's own text | A SWI called with `Call` or `CallName` returned an error |
| `SWI name not known: <name>` | `CallName`, `XCallName` or `Number` with a name that libriscos does not know |
| `SWI: no SWI handler (not in the box)` | A SWI was called where no SWI layer is present |
| `SWI.Str: no memory in the dynamic area` | `Str` could not allocate its copy |

## Which SWIs exist

ROSLIN's libriscos handles the SWIs of RISC OS that its programs use: the `OS_` SWIs for characters, VDU, files, variables, time and memory, the `Wimp_` SWIs, `ColourTrans_`, `Territory_`, `Declaritive_`, `GamePane_` and others. A SWI that it does not know by name produces `SWI name not known`. The other chapters of this part show the most useful ones.

## See also

- [Files, names and system variables](02-files-and-system-variables.md)
- [System recipes](06-system-recipes.md)
- [Low-level programming](../language/12-low-level.md)
