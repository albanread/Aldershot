# Strings

A **string** is a sequence of characters. This chapter describes how strings are held, written, joined, compared and cut into parts. The [string functions](../library/03-string-functions.md) are described in the library reference.

## String values

A string variable has the suffix `$`, or is declared `AS STRING`. Its value is a reference to a string that the runtime manages. Memory is allocated when a string is created and freed when no variable refers to it any more. There is no fixed limit on a string's length other than memory.

A string's characters are Unicode code points. A string made only of characters below 128 is stored as one byte per character, and any other string is stored as 32-bit code points. The program sees no difference, because `LEN` counts characters, and `MID$` and the other functions count in characters too.

When a string is printed, it is written as UTF-8. When it is passed to a SWI, or drawn by a graphics statement, each character from 0 to 255 is passed as one byte, and any other character as `?`. See [characters and text encoding](../appendix/06-character-set.md).

## Writing strings

A string literal is written between double quotes on one line, or between triple double quotes across lines. See [strings in the lexical chapter](01-lexical-structure.md#strings).

```fasterbasic
a$ = "one line"
b$ = """two
lines"""
q$ = "She said " + CHR$(34) + "yes" + CHR$(34)
```

## Joining

`+` and `&` join two strings. Both sides must be strings, so use `STR$` to convert a number to a string first.

```fasterbasic
n = 3
msg$ = "There are " + STR$(n) + " items"
```

## Comparing

The comparison operators compare strings character by character, by code, and so are case-sensitive. Compare `UCASE$(a$) = UCASE$(b$)` to ignore case. See [comparisons](03-expressions.md#comparisons).

## Parts of a string

The functions [LEFT$](../library/03-string-functions.md#left), [RIGHT$](../library/03-string-functions.md#right) and [MID$](../library/03-string-functions.md#mid) return parts of a string. Positions count from 1.

```fasterbasic
s$ = "FasterBASIC"
PRINT LEFT$(s$, 6)          ' Faster
PRINT RIGHT$(s$, 5)         ' BASIC
PRINT MID$(s$, 7, 2)        ' BA
```

### Slices

```
name$(start TO count)
name$(TO count)
name$(start TO)
```

A string variable followed by a bracketed range with `TO` is a **slice**. In this compiler a slice is compiled as a call of `MID$`, so `s$(a TO b)` is `MID$(s$, a, b)`, which is the `b` characters starting at position `a`. `s$(TO n)` is therefore the first `n` characters, and `s$(a TO)` is the rest of the string from position `a`.

```fasterbasic
s$ = "FasterBASIC"
PRINT s$(TO 6)              ' Faster
PRINT s$(7 TO)              ' BASIC
PRINT s$(2 TO 3)            ' ast: three characters from position 2
```

Errors: `Expected TO in slice`, `Expected ')' after slice range`.

See also: [MID$](../library/03-string-functions.md#mid), [LEFT$](../library/03-string-functions.md#left).

### Assigning to part of a string

```
MID$(name$, start [, length]) = text
name$(start TO count) = text
```

`MID$` on the left of an assignment overwrites characters from position `start`. It replaces at most `length` characters, and never more than `text` contains, so the string keeps its length. `name$` can be a variable, an array element or a field.

A slice on the left replaces the characters that the same slice would return, and the new text can be longer or shorter than the text it replaces. Here `name$` must be a variable. `count` can be omitted, as when a slice is read.

Neither form changes the string if `start` is beyond its end.

```fasterbasic
s$ = "Hello world"
MID$(s$, 1) = "J"
PRINT s$                    ' Jello world
s$(7 TO 5) = "everyone"
PRINT s$                    ' Jello everyone
```

Errors: `Expected ',' after the variable of MID$`, `Expected '=' in slice assignment`.

See also: [MID$](../library/03-string-functions.md#mid), [INSERT$](../library/03-string-functions.md#insert), [DELETE$](../library/03-string-functions.md#delete).

## Strings and numbers

A string is not converted to a number when assigned to a numeric variable, nor a number to a string. The conversion functions are [VAL](../library/04-conversion-and-bits.md#val), [STR$](../library/04-conversion-and-bits.md#str), [CHR$](../library/04-conversion-and-bits.md#chr) and [ASC](../library/04-conversion-and-bits.md#asc).

```fasterbasic
a$ = "42"
n = VAL(a$) + 1             ' 43
b$ = STR$(n)                ' "43"
```

## See also

- [String functions](../library/03-string-functions.md)
- [Conversion and bit functions](../library/04-conversion-and-bits.md)
- [Characters and text encoding](../appendix/06-character-set.md)
