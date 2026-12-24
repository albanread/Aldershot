# Strings and characters

A string is a sequence of bytes, each a Latin-1 character, that ends with a zero byte. A string value is the address of its first byte. This chapter describes how strings are stored, how to read their characters, how to build new strings, and how strings are used with RISC OS.

## How a string is stored

A string occupies one block of memory:

| Part | Size | Contents |
|---|---|---|
| Header | 16 bytes | A mark that identifies a string, the length, a reference count and the block's size |
| Bytes | The length | The characters, one byte each |
| End | 1 byte | A zero byte |

The string's value is the address of the first character, just after the header. A string is therefore also the address of an ordinary zero-terminated string, and can be passed unchanged to a SWI that expects one, such as `OS_Write0`. The header lets `LEN` find the length without counting.

## String constants

A string constant in the program, such as `"Hello*N"`, becomes a string the first time it is used. The same constant produces the same string each time. Constants are never freed. A string's characters cannot be changed. To make a different string, build a new one, or keep the characters in a byte vector.

The characters of a constant are the bytes of the source file, after the escapes are applied. See [strings](01-lexical-elements.md#strings) for the escapes.

## Length

`LEN s` returns the number of bytes in the string `s`, not counting the zero at the end. `LEN ""` is 0. See [LEN](07-vectors-and-memory.md#len).

## Characters of a string

```bcpl
s % i
```

`s % i` returns character `i` of the string `s`, counting from 0, as a number from 0 to 255. When the compiler knows that `s` is a string, an index outside the string returns 0. When it does not know, as for a parameter, `s % i` reads the byte at `s + i` directly, which is the same for an index inside the string.

When the compiler knows that `s` is a string, it refuses an assignment to one of its characters, and `s % i := c` is reported as ``cannot assign to `s % i` on a String``. It also refuses `s ! i`, which would read a word of the string, with ``cannot use `!` / `!#` subscript on a String``. A value that the compiler does not know to be a string, such as a byte vector, may be changed with `%` as usual.

```bcpl
LET START() BE $(
    LET s = "Hello from BCPL"
    FOR i = LEN(s) - 1 TO 0 BY -1 DO WRCH(s % i)
    NEWLINE()
$)
```

## Comparing strings

`=` compares two words, so `a = b` is true only when `a` and `b` are the same string in memory. Two different strings with the same characters are not `=`. Compare the characters instead:

```bcpl
LET same(a, b) = VALOF $(
    LET n = LEN(a)
    IF n ~= LEN(b) RESULTIS FALSE
    FOR i = 0 TO n - 1 DO IF a % i ~= b % i RESULTIS FALSE
    RESULTIS TRUE
$)
```

The declaritive module provides the same routine as [`declaritive_is`](../riscos/04-declaritive.md#declaritive_is).

## Writing strings

- `WRITES(s)` writes a string.
- `WRITEF("... %s ...", s)` writes a string inside formatted text.
- `WRCH(c)` and `WRITEC(c)` write one character.

`WRITES` and `%s` also accept the address of any zero-terminated sequence of bytes, such as a byte buffer in a vector. See [output](../library/01-output.md).

## Making strings at run time

These routines make new strings.

| Routine | Makes |
|---|---|
| [`JOIN(list, separator)`](../library/05-lists-and-strings.md#join) | The strings of a list joined, with the separator between them |
| [`CSTR(address)`](../riscos/01-swi-calls.md#cstr) | A string from the bytes at an address, up to the first control character |
| [`ERRTEXT(error)`](../riscos/01-swi-calls.md#errtext) | The text of a RISC OS error block |
| [`riscos_getenv(name)`](../riscos/02-the-riscos-module.md#riscos_getenv) | A system variable's value |
| [`declaritive_get(w, id, prop)`](../riscos/04-declaritive.md#declaritive_get) | A property of a window's gadget |

### Joining strings

```bcpl
LET greeting = JOIN(LIST("Hello, ", name, "!"), "")
```

`JOIN` with an empty separator concatenates the strings of a list. A string made by any of the routines above and named by a `LET` is freed automatically when the block or procedure that declares it ends, or when the `LET` runs again, such as on the next pass of a loop, unless it is passed on or stored. A loop may therefore make a string on every pass without its memory growing:

```bcpl
FOR i = 1 TO 100000 DO $(
    LET m = ERRTEXT(e)            // freed at the end of each pass
    IF LEN m > longest DO longest := LEN m
$)
```

A string that is returned, stored in a vector, a list or a global, or passed to a procedure of your own is not freed, and it lasts until the program ends.

### From bytes to a string

To build a string a byte at a time, fill a byte buffer and end it with a zero, then make a string from it with `CSTR`:

```bcpl
// number: n as a string of decimal digits
LET number(n) = VALOF $(
    LET buf = VEC 3                   // 32 bytes
    LET i = 31
    LET neg = n < 0
    buf%i := 0
    IF neg DO n := -n
    $( i := i - 1; buf%i := '0' + n REM 10; n := n / 10 $) REPEATUNTIL n = 0
    IF neg DO $( i := i - 1; buf%i := '-' $)
    RESULTIS CSTR(buf + i)
$)

LET START() BE WRITES(JOIN(LIST("The answer is ", number(-42), "*N"), ""))
```

`CSTR` copies the bytes, so the string stays valid after the buffer has been freed. It stops at the first byte below 32, so the string cannot contain control characters.

## Characters

A character is a number from 0 to 255, which is its code in the Latin-1 set. Character constants are written in single quotes, such as `'A'` and `'*N'`. Arithmetic on characters is ordinary integer arithmetic:

```bcpl
LET upper(c) = 'a' <= c & c <= 'z' -> c - 'a' + 'A', c
LET digit_value(c) = c - '0'
```

Text output writes each character as one byte. A character above 255 is written as `?`.

## Strings and RISC OS

A string is the address of a zero-terminated string, so it can be placed directly in a SWI's register:

```bcpl
LET r = VEC 9
r!0 := "Hello from OS_Write0*N"
SYS(#X02, r)                          // OS_Write0
```

A SWI that returns a string returns its address. `CSTR` turns that address into a BCPL string. RISC OS strings often end with a control character, such as a carriage return, rather than a zero, and `CSTR` stops at any control character.

## See also

- [Lexical elements](01-lexical-elements.md#strings)
- [Lists and strings](../library/05-lists-and-strings.md)
- [The character set](../appendix/05-character-set.md)
