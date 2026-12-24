# String functions

This chapter describes the functions that create, measure, search and take apart strings, those that convert between strings and numbers, and `EVAL`, which evaluates a string as an expression. A string contains 0 to 255 bytes, as [values and types](../language/02-values-and-types.md#strings) describes. The operator `+` joins two strings.

Positions in a string count from 1, so the first character is at position 1.

## Measuring and searching

### LEN

```basic
LEN string
```

`LEN` returns the number of bytes in a string, from 0 to 255.

```basic
PRINT LEN "Hello"        : REM prints 5
IF LEN name$ = 0 THEN PRINT "empty"
```

Without brackets, `LEN` takes only the operand that follows it, so write `LEN(a$+b$)` for the length of a joined string.

See also: [INSTR](#instr), [SUMLEN](../language/04-arrays.md#sumlen).

### INSTR

```basic
INSTR(string, target [, start])
```

`INSTR` searches `string` for `target` and returns the position where it first starts, or 0 when it does not occur. The search starts at position `start`, or 1 when `start` is omitted.

| Parameter | Meaning |
|---|---|
| `string` | The string to search |
| `target` | The string to look for |
| `start` | The position to start from, 1 or more |

An empty `target` is found immediately, at `start`.

```basic
a$ = "Hello world"
PRINT INSTR(a$, "o")       : REM prints 5
PRINT INSTR(a$, "o", 6)    : REM prints 8
PRINT INSTR(a$, "z")       : REM prints 0
```

To find every occurrence, search again from one past the last position found:

```basic
p% = INSTR(text$, ",")
WHILE p%
  PRINT p%
  p% = INSTR(text$, ",", p% + 1)
ENDWHILE
```

See also: [MID$](#mid).

## Taking strings apart

### LEFT$

```basic
LEFT$(string, count)
LEFT$(string)
```

`LEFT$` returns the first `count` characters of the string. A count larger than the string's length returns the whole string. With no count, it returns the whole string except its last character.

```basic
PRINT LEFT$("Hello", 3)    : REM prints Hel
PRINT LEFT$("Hello")       : REM prints Hell
```

See also: [RIGHT$](#right), [MID$](#mid).

### RIGHT$

```basic
RIGHT$(string, count)
RIGHT$(string)
```

`RIGHT$` returns the last `count` characters of the string. With no count, it returns the last character.

```basic
PRINT RIGHT$("Hello", 2)   : REM prints lo
ext$ = RIGHT$(name$, 4)
```

See also: [LEFT$](#left).

### MID$

```basic
MID$(string, start [, count])
```

`MID$` returns `count` characters of the string, starting at position `start`. With no count, or a count that runs past the end, it returns everything from `start` to the end. A start past the end returns the empty string.

```basic
a$ = "Hello world"
PRINT MID$(a$, 7)          : REM prints world
PRINT MID$(a$, 7, 3)       : REM prints wor
FOR i% = 1 TO LEN a$ : PRINT MID$(a$, i%, 1); " "; : NEXT
```

See also: [LEFT$](#left), [INSTR](#instr).

### Changing part of a string

`LEFT$`, `MID$` and `RIGHT$` can also appear on the left of an assignment. They then overwrite part of a string variable in place, without changing its length.

| Statement | Effect |
|---|---|
| `LEFT$(a$, n) = b$` | Overwrites the start of `a$` with up to `n` characters of `b$` |
| `MID$(a$, p, n) = b$` | Overwrites `a$` from position `p` with up to `n` characters of `b$` |
| `RIGHT$(a$, n) = b$` | Overwrites the end of `a$` with up to `n` characters of `b$` |

The count may be omitted, in which case all of `b$` is used. No more characters are written than `b$` contains, or than fit in `a$`.

```basic
a$ = "Hello world"
MID$(a$, 1, 5) = "HOWDY there"
PRINT a$                   : REM prints HOWDY world
```

## Characters and codes

### ASC

```basic
ASC string
```

`ASC` returns the character code, from 0 to 255, of the first character of the string, or -1 for an empty string.

```basic
PRINT ASC "A"              : REM prints 65
upper% = ASC(c$) AND &DF
```

See also: [CHR$](#chr).

### CHR$

```basic
CHR$ code
```

`CHR$` returns a string of one character, whose code is the low eight bits of `code`.

```basic
PRINT CHR$ 72 + CHR$ 105   : REM prints Hi
quote$ = CHR$ 34
```

`CHR$` is often used to send control codes, but `VDU` does that more directly, as [text output](04-text-output.md#vdu) describes.

See also: [ASC](#asc).

### STRING$

```basic
STRING$(count, string)
```

`STRING$` returns `count` copies of the string joined together. A count of 0 returns the empty string.

```basic
PRINT STRING$(20, "-")
PRINT STRING$(3, "ab")     : REM prints ababab
```

Errors: 19, `String too long`, when the result would exceed 255 bytes.

See also: [LEN](#len), [SPC](04-text-output.md#spc).

## Numbers and strings

### STR$

```basic
STR$ number
STR$~ number
```

`STR$` returns the text of a number. `STR$~` returns it in hexadecimal, in capitals, with no `&`.

The format follows `@%` only when byte 3 of `@%` is not 0, which the string form `@%="+..."` sets. Otherwise `STR$` returns the number in the shortest general form that shows its full precision, up to 17 significant digits, with no padding.

```basic
PRINT STR$ 3.0             : REM prints 3
PRINT STR$ PI              : REM prints 3.1415926535897931
PRINT STR$~ 255            : REM prints FF
@% = "+F8.2" : PRINT STR$ PI   : REM prints 3.14
```

See also: [VAL](#val), [@% format](04-text-output.md#-format).

### VAL

```basic
VAL string
```

`VAL` returns the number at the start of a string. It skips leading spaces, reads an optional sign, digits, a decimal point and an exponent, and stops at the first character that cannot be part of the number. A string that does not start with a number returns 0. `VAL` does not read hexadecimal, so `VAL "&FF"` is 0, while `EVAL "&FF"` is 255.

```basic
PRINT VAL "12.5kg"         : REM prints 12.5
PRINT VAL "1E3"            : REM prints 1000
n% = VAL(answer$)
```

See also: [STR$](#str), [EVAL](#eval).

### EVAL

```basic
EVAL string
```

`EVAL` evaluates the string as a BASIC expression and returns its value, which may be a number or a string. The expression can use the program's variables, functions and `FN` calls, so a program can compute a formula that its user types.

```basic
x = 3
PRINT EVAL("x*2+1")        : REM prints 7
INPUT "Formula in x: " f$
FOR x = 0 TO 5 : PRINT x, EVAL(f$) : NEXT
```

Errors: any error the expression raises, such as 26, `Unknown or missing variable`, or 16, `Syntax error`. `ERL` is the line of the statement that called `EVAL`.

See also: [VAL](#val).

## Reading strings from memory and the keyboard

- `$address` reads a string from memory, ended by a carriage return. [Memory and indirection](../language/10-memory-and-indirection.md#the-string-operator) describes it.
- `GET$`, `INKEY$` and `INPUT` read strings from the keyboard. [Keyboard input](05-keyboard-input.md) describes them.
- `GET$#` reads a line from a file. [Files](07-files.md) describes it.

## See also

- [Text output](04-text-output.md), for printing strings.
- [Values and types](../language/02-values-and-types.md), for the rules of strings.
