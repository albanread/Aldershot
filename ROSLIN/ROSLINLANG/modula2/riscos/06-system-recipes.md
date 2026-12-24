# System recipes

This chapter gives short procedures for common tasks that a Modula-2 program performs through RISC OS SWIs. Each is written for the `SWI` module and can be copied into a program. They are taken from, or based on, the example programs `Machine`, `Guess` and `Bench`.

All the recipes assume these declarations:

```modula2
IMPORT SWI;
FROM SYSTEM IMPORT ADR, ADDRESS;
FROM STextIO IMPORT WriteString, WriteLn;
FROM SWholeIO IMPORT WriteCard;
VAR r: SWI.Regs; s: ARRAY [0..255] OF CHAR;
    buf: ARRAY [0..255] OF ACHAR;
```

## The time and date

RISC OS keeps the time as a five-byte number of centiseconds since the start of 1900. `OS_Word` 14 with reason 3 reads it into a block.

```modula2
VAR time5: ARRAY [0..7] OF CARDINAL8;

PROCEDURE Now;
BEGIN time5[0] := 3; r[0] := 14; r[1] := SWI.Addr(ADR(time5)); SWI.CallName("OS_Word", r) END Now;
```

To write the date in the user's own format, pass the time to `Territory_ConvertStandardDateAndTime`:

```modula2
PROCEDURE WriteDate;
BEGIN
  Now;
  r[0] := 0FFFFFFFFH;                    (* the current territory *)
  r[1] := SWI.Addr(ADR(time5)); r[2] := SWI.Addr(ADR(buf)); r[3] := 255;
  SWI.CallName("Territory_ConvertStandardDateAndTime", r);
  SWI.GetStr(SWI.Addr(ADR(buf)), s); WriteString(s)
END WriteDate;
```

To choose the format yourself, use `OS_ConvertDateAndTime` with a format string. `%24`, `%MI` and `%SE` are the hours, minutes and seconds, and `%WE` the day of the week:

```modula2
PROCEDURE WriteTime;
BEGIN
  Now;
  r[0] := SWI.Addr(ADR(time5)); r[1] := SWI.Addr(ADR(buf)); r[2] := 255;
  r[3] := SWI.Str("%24:%MI:%SE on %WE");
  SWI.CallName("OS_ConvertDateAndTime", r);
  SWI.GetStr(SWI.Addr(ADR(buf)), s); WriteString(s)
END WriteTime;
```

The ISO module `SysClock` does not compile on ROSLIN, as [SysClock](../library/08-exceptions-and-storage.md#sysclock) explains.

## Measuring time

`OS_ReadMonotonicTime` returns the time since the machine started, in centiseconds. The difference of two readings measures an interval:

```modula2
VAR start: CARDINAL64;
SWI.CallName("OS_ReadMonotonicTime", r); start := r[0];
Work;
SWI.CallName("OS_ReadMonotonicTime", r);
WriteString("took "); WriteCard((r[0] - start) * 10, 1); WriteString(" ms"); WriteLn
```

## Reading a key

`OS_Byte` 129 reads one key without waiting for Return, as BBC BASIC's `INKEY` does. R1 and R2 give a time limit in centiseconds, low byte and high byte. On return, R2 is 0 if a key was read, and R1 contains it.

```modula2
PROCEDURE Inkey (t: CARDINAL32): INTEGER;    (* a key within t centiseconds, or -1 *)
BEGIN
  r[0] := 129; r[1] := t MOD 256; r[2] := t DIV 256;
  SWI.CallName("OS_Byte", r);
  IF r[2] = 0 THEN RETURN VAL(INTEGER, r[1]) ELSE RETURN -1 END
END Inkey;
```

`Inkey(0)` checks the keyboard without waiting, which suits a loop that must keep running:

```modula2
REPEAT Step UNTIL Inkey(0) >= 0
```

## The version of RISC OS

`OS_Byte` 0 with R1 = 0 returns the version as an error message:

```modula2
PROCEDURE WriteVersion;
VAR e: ADDRESS;
BEGIN
  r[0] := 0; r[1] := 0;
  e := SWI.XCallName("OS_Byte", r);
  IF e # NIL THEN SWI.ErrorText(e, s); WriteString(s) END
END WriteVersion;
```

## Memory

`OS_ReadMemMapInfo` returns the size of a page in R0 and the number of pages in R1:

```modula2
SWI.CallName("OS_ReadMemMapInfo", r);
WriteCard(r[0] * r[1] DIV (1024 * 1024), 1); WriteString(" MB of RAM")
```

## System variables

[Files, names and system variables](02-files-and-system-variables.md#system-variables) provides procedures that read and set system variables with `OS_ReadVarVal` and `OS_SetVarVal`.

## Running a command

`OS_CLI` runs a `*` command:

```modula2
r[0] := SWI.Str("Filer_OpenDir <Modula2$Dir>.Examples"); SWI.CallName("OS_CLI", r)
```

## Random numbers

The library has no random number module. A linear congruential generator, seeded from the clock, is adequate for games:

```modula2
VAR seed: CARDINAL32;

PROCEDURE Random (n: CARDINAL32): CARDINAL32;     (* 0 to n - 1 *)
BEGIN seed := seed * 1103515245 + 12345; RETURN (seed DIV 65536) MOD n END Random;

SWI.CallName("OS_ReadMonotonicTime", r); seed := r[0]
```

`seed` is a `CARDINAL32`, so the multiplication wraps around at 32 bits as the method requires.

## Desktop windows

For windows, use the `Declaritive` module, described in [Declaritive windows](03-declaritive.md). A program can also call the `Wimp_` SWIs directly, with `Wimp_Initialise`, `Wimp_CreateWindow` and a `Wimp_Poll` loop, building the Wimp's blocks as arrays of `CARDINAL32`. That takes more code, and Declaritive does it for you.

## See also

- [SWIs](01-swis.md)
- [The example programs](../guide/09-examples.md)
