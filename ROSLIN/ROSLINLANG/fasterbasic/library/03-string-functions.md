# String functions

This chapter describes the built-in functions that measure, search, cut, change and build strings. Positions in strings count from 1, and lengths count characters. A function whose name ends in `$` returns a string. The `$` may be omitted, so `LEFT$(s$, 2)` and `LEFT(s$, 2)` are the same.

Several functions have a second name beginning `STR`, which is given in their entries. Both names refer to the same function.

## Measuring and searching

### LEN

```
LEN(s$)
```

`LEN` returns the number of characters in `s$`. The empty string has a length of 0.

```fasterbasic
PRINT LEN("RISC OS")            ' 7
```

See also: [MID$](#mid), [LENGTH](07-collection-methods.md#length).

### INSTR

```
INSTR(haystack$, needle$)
INSTR(start, haystack$, needle$)
```

`INSTR` returns the position of the first occurrence of `needle$` in `haystack$`, or 0 if it does not occur. With `start`, the search begins at that position.

```fasterbasic
PRINT INSTR("banana", "an")         ' 2
PRINT INSTR(3, "banana", "an")      ' 4
PRINT INSTR("banana", "x")          ' 0
```

See also: [INSTRREV](#instrrev), [TALLY](#tally).

### INSTRREV

```
INSTRREV(haystack$, needle$)
INSTRREV(start, haystack$, needle$)
```

`INSTRREV` returns the position of the last occurrence of `needle$` in `haystack$`, or 0 if it does not occur. With `start`, the search runs backwards from that position. `STRINSTRREV` is another name.

```fasterbasic
PRINT INSTRREV("banana", "an")      ' 4
```

See also: [INSTR](#instr).

### TALLY

```
TALLY(s$, pattern$)
```

`TALLY` returns the number of times `pattern$` occurs in `s$`. It counts only occurrences that do not overlap. `STRTALLY` is another name.

```fasterbasic
PRINT TALLY("a,b,c,d", ",")         ' 3
```

See also: [INSTR](#instr), [REPLACE$](#replace).

## Taking parts

### LEFT$

```
LEFT$(s$, n)
```

`LEFT$` returns the first `n` characters of `s$`. If `n` is 0 or less, the result is the empty string. If `n` is more than the length, the result is the whole string.

```fasterbasic
PRINT LEFT$("RISC OS", 4)           ' RISC
```

See also: [RIGHT$](#right), [MID$](#mid).

### RIGHT$

```
RIGHT$(s$, n)
```

`RIGHT$` returns the last `n` characters of `s$`. The limits are the same as for `LEFT$`.

```fasterbasic
PRINT RIGHT$("RISC OS", 2)          ' OS
```

See also: [LEFT$](#left), [MID$](#mid).

### MID$

```
MID$(s$, start [, length])
```

`MID$` returns `length` characters of `s$`, starting at position `start`. Without `length`, it returns the rest of the string from `start`. A `start` beyond the end, or below 1, gives the empty string.

```fasterbasic
s$ = "FasterBASIC"
PRINT MID$(s$, 7)               ' BASIC
PRINT MID$(s$, 2, 3)            ' ast
```

`MID$(...) = text` replaces part of a string. See [assigning to part of a string](../language/07-strings.md#assigning-to-part-of-a-string).

See also: [LEFT$](#left), [RIGHT$](#right), [EXTRACT$](#extract), [slices](../language/07-strings.md#slices).

### EXTRACT$

```
EXTRACT$(s$, first, last)
```

`EXTRACT$` returns the characters of `s$` from position `first` to position `last`, both included. A `last` before `first` gives the empty string. `STREXTRACT$` is another name.

```fasterbasic
PRINT EXTRACT$("FasterBASIC", 7, 11)    ' BASIC
```

See also: [MID$](#mid).

## Changing case and spaces

### UCASE$

```
UCASE$(s$)
```

`UCASE$` returns a copy of `s$` with its lower-case letters converted to capitals.

```fasterbasic
PRINT UCASE$("Hello")               ' HELLO
```

See also: [LCASE$](#lcase).

### LCASE$

```
LCASE$(s$)
```

`LCASE$` returns a copy of `s$` with its capital letters converted to lower case.

```fasterbasic
PRINT LCASE$("Hello")               ' hello
```

See also: [UCASE$](#ucase).

### TRIM$

```
TRIM$(s$)
```

`TRIM$` returns a copy of `s$` without the spaces, tabs and line ends at its start and end.

```fasterbasic
PRINT "["; TRIM$("  padded  "); "]"   ' [padded]
```

See also: [LTRIM$](#ltrim), [RTRIM$](#rtrim).

### LTRIM$

```
LTRIM$(s$)
```

`LTRIM$` returns a copy of `s$` without the spaces at its start.

```fasterbasic
PRINT "["; LTRIM$("  left"); "]"      ' [left]
```

See also: [TRIM$](#trim), [RTRIM$](#rtrim).

### RTRIM$

```
RTRIM$(s$)
```

`RTRIM$` returns a copy of `s$` without the spaces at its end.

```fasterbasic
PRINT "["; RTRIM$("right  "); "]"     ' [right]
```

See also: [TRIM$](#trim), [LTRIM$](#ltrim).

## Building strings

### SPACE$

```
SPACE$(n)
SPC(n)
```

`SPACE$` returns a string of `n` spaces. `SPC` is another name.

```fasterbasic
PRINT "a"; SPACE$(3); "b"            ' a   b
```

See also: [STRING$](#string), [RPAD$](#rpad).

### STRING$

```
STRING$(n, code)
```

`STRING$` returns a string of `n` copies of the character with code `code`.

```fasterbasic
PRINT STRING$(5, 42)            ' *****
```

See also: [REPEAT$](#repeat), [SPACE$](#space), [CHR$](04-conversion-and-bits.md#chr).

### REPEAT$

```
REPEAT$(s$, n)
```

`REPEAT$` returns `s$` repeated `n` times. `STRREPEAT$` is another name.

```fasterbasic
PRINT REPEAT$("ab", 3)          ' ababab
```

See also: [STRING$](#string).

### LPAD$

```
LPAD$(s$, width [, pad$])
```

`LPAD$` adds copies of a pad character at the start of `s$` until it is `width` characters long. The pad character is the first character of `pad$`, or a space. A string that is already `width` characters or longer is unchanged. `STRLPAD$` is another name.

```fasterbasic
PRINT LPAD$("42", 6, "0")       ' 000042
```

See also: [RPAD$](#rpad), [CENTER$](#center).

### RPAD$

```
RPAD$(s$, width [, pad$])
```

`RPAD$` pads `s$` at its end to `width` characters, in the same way as `LPAD$`. `STRRPAD$` is another name.

```fasterbasic
PRINT RPAD$("Name", 8, "."); "Ada"   ' Name....Ada
```

See also: [LPAD$](#lpad), [CENTER$](#center).

### CENTER$

```
CENTER$(s$, width [, pad$])
```

`CENTER$` pads `s$` at both ends to `width` characters. When the padding cannot be split evenly, the extra pad character is added at the end. `STRCENTER$` is another name.

```fasterbasic
PRINT "["; CENTER$("hi", 6); "]"    ' [  hi  ]
```

See also: [LPAD$](#lpad), [RPAD$](#rpad).

## Editing strings

### REVERSE$

```
REVERSE$(s$)
```

`REVERSE$` returns the characters of `s$` in the opposite order. `STRREVERSE$` is another name.

```fasterbasic
PRINT REVERSE$("stressed")           ' desserts
```

See also: [REVERSE](07-collection-methods.md#reverse).

### REPLACE$

```
REPLACE$(s$, old$, new$)
```

`REPLACE$` returns a copy of `s$` with every occurrence of `old$` replaced by `new$`. `STRREPLACE$` is another name.

```fasterbasic
PRINT REPLACE$("a-b-c", "-", "+")   ' a+b+c
```

See also: [REMOVE$](#remove), [TALLY](#tally).

### REMOVE$

```
REMOVE$(s$, pattern$)
```

`REMOVE$` returns a copy of `s$` with every occurrence of `pattern$` removed. `STRREMOVE$` is another name.

```fasterbasic
PRINT REMOVE$("1,000,000", ",")      ' 1000000
```

See also: [REPLACE$](#replace), [DELETE$](#delete).

### INSERT$

```
INSERT$(s$, position, text$)
```

`INSERT$` returns a copy of `s$` with `text$` inserted before the character at `position`. A position past the end appends the text. `STRINSERT$` is another name.

```fasterbasic
PRINT INSERT$("Hello world", 6, ",")    ' Hello, world
```

See also: [DELETE$](#delete).

### DELETE$

```
DELETE$(s$, position, count)
```

`DELETE$` returns a copy of `s$` with `count` characters removed, starting at `position`. `STRDELETE$` is another name.

```fasterbasic
PRINT DELETE$("Hello, world", 6, 1)     ' Hello world
```

See also: [INSERT$](#insert), [REMOVE$](#remove).

## Whole files

### SLURP

```
SLURP(file$)
```

`SLURP` would return the whole contents of a file as a string. It is recognised, but cannot be run in this build. Read files through SWIs instead, as [files, commands and system variables](../riscos/02-files-and-commands.md#reading-a-whole-file) shows.

See also: [SPIT](#spit), [reading a whole file](../riscos/02-files-and-commands.md#reading-a-whole-file).

### SPIT

```
SPIT file$, text$
```

`SPIT` would write a string to a file. It is recognised, but cannot be run in this build. See [writing a whole file](../riscos/02-files-and-commands.md#writing-a-whole-file).

See also: [SLURP](#slurp), [writing a whole file](../riscos/02-files-and-commands.md#writing-a-whole-file).

## See also

- [Strings](../language/07-strings.md)
- [Conversion and bit functions](04-conversion-and-bits.md)
- [Console input and output](01-console-io.md)
