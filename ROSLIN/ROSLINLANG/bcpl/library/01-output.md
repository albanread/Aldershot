# Output

These routines write text to the selected output stream. Normally that is the console, which is the task window or the IDE's output pane. After `SELECTOUTPUT` it is a file. See [input and streams](02-input-and-streams.md).

Every routine here returns 0. Each can also be called by its lower-case name, such as `writes` or `writef`.

| Routine | Writes |
|---|---|
| [`WRITES(s)`](#writes) | A string |
| [`WRITEN(n)`](#writen) | An integer in decimal |
| [`WRITEC(c)`](#writec) | One character |
| [`WRCH(c)`](#wrch) | One character |
| [`NEWLINE()`](#newline) | A new line |
| [`WRITEF(format, ...)`](#writef) | Formatted text |
| [`FWRITE(f)`](#fwrite) | A float |

### WRITES

```bcpl
WRITES(s)
```

`WRITES` writes the characters of the string `s`, byte for byte. A string's escapes, such as `*N`, were turned into characters when the program was compiled. `s` may also be the address of any sequence of bytes that ends with a zero byte, such as a buffer in a vector. `WRITES(0)` writes nothing.

| Parameter | Meaning |
|---|---|
| `s` | A string, or the address of zero-terminated bytes |

```bcpl
WRITES("Hello*N")
```

See also: [WRITEF](#writef), [WRCH](#wrch).

### WRITEN

```bcpl
WRITEN(n)
```

`WRITEN` writes the integer `n` in decimal, with a minus sign if it is negative and no spaces.

```bcpl
WRITEN(-42); NEWLINE()            // -42
```

See also: [WRITEF](#writef).

### WRITEC

```bcpl
WRITEC(c)
```

`WRITEC` writes the character whose code is `c`, as one byte. A value outside 0 to 255 is written as `?`.

```bcpl
WRITEC('A'); WRITEC('*N')
```

See also: [WRCH](#wrch).

### WRCH

```bcpl
WRCH(c)
```

`WRCH` writes the character whose code is `c`, as one byte. A value outside 0 to 255 is written as `?`. It is the classic BCPL name for `WRITEC`.

```bcpl
FOR c = 'a' TO 'z' DO WRCH(c)
NEWLINE()
```

See also: [WRITEC](#writec), [RDCH](02-input-and-streams.md#rdch).

### NEWLINE

```bcpl
NEWLINE()
```

`NEWLINE` writes a new-line character, code 10. On the console the cursor moves to the start of the next line.

### WRITEF

```bcpl
WRITEF(format)
WRITEF(format, a1)
WRITEF(format, a1, ..., a7)
```

`WRITEF` writes the string `format`, with each format directive replaced by the next argument. It takes the format and at most seven further arguments. A directive is `%` followed by one character.

| Directive | Writes the next argument as |
|---|---|
| `%d`, `%i`, `%N` | A signed decimal integer |
| `%x` | Hexadecimal, in lower case, without leading zeros |
| `%X` | Hexadecimal, in upper case, as 16 digits with leading zeros |
| `%o` | Octal |
| `%c` | One character, from the argument's low 8 bits |
| `%s` | A string; `(null)` for 0 |
| `%f`, `%F` | A float |
| `%%` | A single `%`, without taking an argument |

- A directive with no argument left is written unchanged, such as `%d`.
- A `%` followed by any other character is written unchanged, and takes no argument.
- There are no field widths or precisions, so `%5d` writes `%5` and then `d`.
- A float argument must be a value the compiler knows to be a float, such as an `FLET` variable. It is passed as its bits and written with `%f`.
- The whole formatted text is written in one piece.

```bcpl
LET START() BE $(
    LET name = "BCPL"
    FLET pi = 3.14159
    WRITEF("%s is %d years old*N", name, 2026 - 1967)
    WRITEF("255 is &%x, or %X*N", 255, 255)
    WRITEF("pi is about %f*N", pi)
    WRITEF("100%% done*N")
$)
```

The output is:

```text
BCPL is 59 years old
255 is &ff, or 00000000000000FF
pi is about 3.14159
100% done
```

`WRITEF` may be written in upper or lower case. Internally the compiler calls a version of `WRITEF` that takes the given number of arguments, from `WRITEF1` for one up to `WRITEF7` for seven. Those names may also be called directly.

#### Errors

More than seven arguments after the format cannot be passed. Split the output across several calls.

See also: [FWRITE](#fwrite), [WRITES](#writes).

### WRITEF1

### WRITEF2

### WRITEF3

### WRITEF4

### WRITEF5

### WRITEF6

### WRITEF7

```bcpl
WRITEF1(format, a1)
WRITEF7(format, a1, a2, a3, a4, a5, a6, a7)
```

`WRITEF1` to `WRITEF7` are `WRITEF` with exactly one to seven arguments after the format. `WRITEF` with N arguments calls `WRITEFN`, so there is no need to use these names.

### FWRITE

```bcpl
FWRITE(f)
```

`FWRITE` writes the float `f` in decimal, in the shortest form that reads back as the same value. A whole number is written without a point, so 2.0 is written `2`. There is never an exponent, so very large and very small numbers are written in full. An infinity is written `inf` or `-inf`, and a NaN is written `NaN`.

| Value | Written |
|---|---|
| `2.5` | `2.5` |
| `2.0` | `2` |
| `0.1 +. 0.2` | `0.30000000000000004` |
| `1.0e21` | `1000000000000000000000` |

```bcpl
FLET x = FSQRT(2.0)
FWRITE(x); NEWLINE()              // 1.4142135623730951
```

The argument must be a value the compiler knows to be a float. See [floating-point numbers](../language/02-values-and-types.md#floating-point-numbers).

See also: [WRITEF](#writef), [FIX](03-arithmetic.md#fix).

## See also

- [Input and streams](02-input-and-streams.md)
- [Strings and characters](../language/08-strings-and-characters.md)
