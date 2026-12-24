# Conversion and bit functions

This chapter describes the functions that convert between numbers and strings, between characters and their codes, and the functions that work on the bits of integers.

The `$` at the end of `STR$`, `CHR$`, `HEX$`, `OCT$`, `BIN$`, `MKI$`, `MKS$` and `MKD$` may be omitted, so `HEX(255)` is the same as `HEX$(255)`.

## Numbers and strings

### STR$

```
STR$(x)
```

`STR$` returns the decimal text of a number. An integer gives its digits. A double gives up to 15 significant digits, without trailing zeros, in the C format `%.15g`. No space is added before a positive number.

```fasterbasic
PRINT "[" + STR$(42) + "]"          ' [42]
PRINT STR$(1 / 3)                   ' 0.333333333333333
PRINT STR$(2.5E20)                  ' 2.5e+20
```

See also: [VAL](#val).

### VAL

```
VAL(s$)
```

`VAL` reads the number at the start of `s$` and returns it as a double. Leading spaces are skipped. The number may have a sign, a fraction and an exponent, and may be hexadecimal when written `0x...`. Text that does not start with a number gives 0.

```fasterbasic
PRINT VAL("42"), VAL(" -3.5e2"), VAL("12 apples"), VAL("none")   ' 42 -350 12 0
```

See also: [STR$](#str), [INPUT](01-console-io.md#input).

### HEX$

```
HEX$(n)
```

`HEX$` returns the hexadecimal digits of the integer `n`, in capitals, with no leading zeros. A negative number gives a `-` followed by the digits of its magnitude.

```fasterbasic
PRINT HEX$(255), HEX$(4096)         ' FF 1000
```

See also: [STR$](#str), [OS_ConvertHex8](../riscos/01-sys.md#which-swis-there-are).

### OCT$

```
OCT$(n)
```

`OCT$` returns the octal digits of `n`. This build cannot run `OCT$`, so a program that uses it does not compile.

See also: [HEX$](#hex), [BIN$](#bin).

### BIN$

```
BIN$(n)
```

`BIN$` returns the binary digits of `n`. This build cannot run `BIN$`, so a program that uses it does not compile. Build the digits with [BITGET](#bitget) instead:

```fasterbasic
FUNCTION Binary$(n AS INTEGER, digits AS INTEGER)
    DIM s AS STRING, i AS INTEGER
    FOR i = digits - 1 TO 0 STEP -1
        s = s + CHR$(48 + BITGET(n, i))
    NEXT i
    Binary$ = s
END FUNCTION
PRINT Binary$(10, 8)                ' 00001010
```

See also: [HEX$](#hex), [BITGET](#bitget).

## Characters and codes

### CHR$

```
CHR$(code)
```

`CHR$` returns a string of one character, which is the character with the given code. Codes from 0 to 127 are ASCII. Codes from 128 are Unicode code points, so `CHR$(163)` is the pound sign.

When a string is printed it is written as UTF-8, so `PRINT CHR$(200);` writes two bytes. To write single bytes, use `SYS "OS_WriteC"`; see [writing control codes](01-console-io.md#writing-control-codes).

```fasterbasic
PRINT CHR$(65); CHR$(66); CHR$(67)  ' ABC
PRINT CHR$(163); "5"                 ' a pound sign and 5
```

See also: [ASC](#asc), [STRING$](03-string-functions.md#string).

### ASC

```
ASC(s$)
```

`ASC` returns the code of the first character of `s$`, or 0 for the empty string.

```fasterbasic
PRINT ASC("A")                      ' 65
```

See also: [CHR$](#chr).

## Packing numbers into strings

`MKI$`, `MKS$` and `MKD$` pack a number into a string of bytes, and `CVI`, `CVS` and `CVD` unpack it. They are used with record files in other builds of FasterBASIC. This build cannot run them, so a program that uses one does not compile.

### MKI$

```
MKI$(n)
```

`MKI$` packs an integer into a string of bytes. It is not available in this build.

See also: [CVI](#cvi), [BLOCK](../riscos/01-sys.md#block).

### MKS$

```
MKS$(x)
```

`MKS$` packs a single-precision number into a string of bytes. It is not available in this build.

See also: [CVS](#cvs).

### MKD$

```
MKD$(x)
```

`MKD$` packs a double into a string of bytes. It is not available in this build.

See also: [CVD](#cvd).

### CVI

```
CVI(s$)
```

`CVI` unpacks an integer packed by `MKI$`. It is not available in this build.

See also: [MKI$](#mki), [PEEKW](../riscos/01-sys.md#peekw).

### CVS

```
CVS(s$)
```

`CVS` unpacks a number packed by `MKS$`. It is not available in this build.

See also: [MKS$](#mks).

### CVD

```
CVD(s$)
```

`CVD` unpacks a double packed by `MKD$`. It is not available in this build.

For packed binary data in this build, use a [BLOCK](../riscos/01-sys.md#block) with `POKE`, `POKEW`, `PEEK` and `PEEKW`.

See also: [MKD$](#mkd).

## The environment

### ENVIRON$

```
ENVIRON$(name$)
```

`ENVIRON$` returns the value of an environment variable. This build cannot run `ENVIRON$`. Read a RISC OS system variable with `OS_ReadVarVal` instead; see [system variables](../riscos/02-files-and-commands.md#system-variables). ROSLIN's system variables include the Linux environment.

See also: [reading a system variable](../riscos/02-files-and-commands.md#reading-a-system-variable).

## Bit functions

These functions treat their arguments as 64-bit integers, and a double is truncated first. Bits are numbered from 0, the least significant.

### BITGET

```
BITGET(value, bit)
```

`BITGET` returns 1 if the bit numbered `bit` of `value` is set, and 0 if it is clear.

```fasterbasic
PRINT BITGET(10, 1), BITGET(10, 2)  ' 1 0
```

See also: [BITSET](#bitset), [BITCLR](#bitclr), [BITTGL](#bittgl).

### BITSET

```
BITSET(value, bit)
```

`BITSET` returns `value` with the bit numbered `bit` set.

```fasterbasic
PRINT BITSET(0, 3)                  ' 8
```

See also: [BITGET](#bitget), [BITCLR](#bitclr).

### BITCLR

```
BITCLR(value, bit)
```

`BITCLR` returns `value` with the bit numbered `bit` cleared.

```fasterbasic
PRINT BITCLR(15, 0)                 ' 14
```

See also: [BITSET](#bitset), [BITCLRF](#bitclrf).

### BITTGL

```
BITTGL(value, bit)
```

`BITTGL` returns `value` with the bit numbered `bit` inverted.

```fasterbasic
PRINT BITTGL(5, 1), BITTGL(7, 1)    ' 7 5
```

See also: [BITSET](#bitset), [BITCLR](#bitclr).

### BITFIELD

```
BITFIELD(value, start, width)
```

`BITFIELD` returns the `width` bits of `value` that start at bit `start`, as an unsigned number.

```fasterbasic
PRINT BITFIELD(&HABCD, 4, 8)        ' 188, which is &BC
```

See also: [BITSFIELD](#bitsfield), [BITINS](#bitins).

### BITSFIELD

```
BITSFIELD(value, start, width)
```

`BITSFIELD` reads the same field as `BITFIELD`, but as a signed number, so the result is negative when the field's top bit is set.

```fasterbasic
PRINT BITFIELD(&HF0, 4, 4), BITSFIELD(&HF0, 4, 4)   ' 15 -1
```

See also: [BITFIELD](#bitfield).

### BITINS

```
BITINS(dest, source, start, width)
```

`BITINS` returns `dest` with the `width` bits that start at bit `start` replaced by the low `width` bits of `source`.

```fasterbasic
PRINT HEX$(BITINS(&HFF00, &H5, 4, 4))   ' FF50
```

See also: [BITFIELD](#bitfield), [BITCLRF](#bitclrf).

### BITCLRF

```
BITCLRF(value, start, width)
```

`BITCLRF` returns `value` with the `width` bits that start at bit `start` cleared.

```fasterbasic
PRINT HEX$(BITCLRF(&HFFFF, 4, 8))   ' F00F
```

See also: [BITINS](#bitins), [BITCLR](#bitclr).

### CLZ

```
CLZ(value)
```

`CLZ` counts the zero bits above the highest set bit, in 64 bits. `CLZ(1)` is 63 and `CLZ(0)` is 64.

```fasterbasic
PRINT 63 - CLZ(1000)                ' 9: the highest set bit of 1000
```

See also: [CTZ](#ctz), [POPCNT](#popcnt).

### CTZ

```
CTZ(value)
```

`CTZ` counts the zero bits below the lowest set bit. `CTZ(8)` is 3 and `CTZ(0)` is 64.

```fasterbasic
PRINT CTZ(8), CTZ(12)               ' 3 2
```

See also: [CLZ](#clz).

### POPCNT

```
POPCNT(value)
```

`POPCNT` counts the set bits. `POPCNT(255)` is 8.

```fasterbasic
PRINT POPCNT(255), POPCNT(&H101)    ' 8 2
```

See also: [CLZ](#clz), [CTZ](#ctz).

### BITREV

```
BITREV(value)
```

`BITREV` returns the 64 bits of `value` in the opposite order. Bit 0 becomes bit 63.

```fasterbasic
PRINT BITREV(1) = BITSET(0, 63)     ' 1
```

See also: [BYTEREV](#byterev).

### BYTEREV

```
BYTEREV(value)
```

`BYTEREV` returns the 8 bytes of `value` in the opposite order. It converts a 64-bit value between big-endian and little-endian.

```fasterbasic
PRINT HEX$(BYTEREV(&H0102030405060708))   ' 807060504030201
```

See also: [BITREV](#bitrev), [bitwise operators](../language/03-expressions.md#bitwise-operators).

## See also

- [String functions](03-string-functions.md)
- [Numeric functions](02-numeric-functions.md)
- [Characters and text encoding](../appendix/06-character-set.md)
