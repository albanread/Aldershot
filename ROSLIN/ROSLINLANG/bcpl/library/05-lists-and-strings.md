# Lists and strings

These routines build and join lists, join strings, and change how the compiler treats a value. [Lists](../language/09-lists.md) describes the layout of a list and the operators `HD`, `TL`, `REST`, `LEN` and `FREELIST`.

## Lists

### APND

```bcpl
xs := APND(xs, value)
```

`APND` adds a new cell holding `value` at the end of the list `xs`, and returns the list. When `xs` is the empty list, 0, it returns a new list of one cell, so always assign the result back. `APND` changes the last cell of `xs`, so every list that shares that cell sees the new value too. It walks the whole list to find the end.

| Parameter | Meaning |
|---|---|
| `xs` | A list, or 0 |
| `value` | Any value: an integer, float, string, vector, pack or list |

```bcpl
LET names = LIST()
names := APND(names, "Ada")
names := APND(names, "Basil")
WRITES(JOIN(names, ", ")); NEWLINE()      // Ada, Basil
```

See also: [CONCAT](#concat), [LIST](../language/09-lists.md#list).

### CONCAT

```bcpl
zs := CONCAT(xs, ys)
```

`CONCAT` returns a list of the values of `xs` followed by the values of `ys`. It copies the cells of `xs` and makes the last copy point at `ys`, so the result shares the cells of `ys`. When `xs` is empty it returns `ys` itself. Do not free the result with `FREELIST` while `ys` is still in use, and do not free `ys` while the result is.

```bcpl
LET a = LIST(1, 2)
LET b = LIST(3, 4)
LET c = CONCAT(a, b)              // 1 2 3 4; a is unchanged
```

### HD

### TL

### TAIL

```bcpl
hd(xs)
tl(xs)
TAIL(xs)
```

The keywords `HD` and `TL` are operators that read a cell directly. The run-time system also has routines that do the same but check for the empty list: `hd(xs)` returns the first value, or 0 for the empty list, and `tl(xs)` and `TAIL(xs)` return the rest of the list, or 0. Call `hd` and `tl` in lower case, because the capital forms are the operators.

### JOIN

```bcpl
s := JOIN(list, separator)
```

`JOIN` creates a new string from a list of strings, with the string `separator` between each pair. An empty separator, `""`, joins them end to end. An empty list gives 0, which `WRITES` treats as an empty string, and a list of one string gives a copy of it. Each value in the list must be a string. A 0 in the list counts as an empty string.

A string from `JOIN` is freed automatically when the procedure, or brace block, that holds it ends, unless it was passed on or stored.

```bcpl
LET START() BE $(
    LET who = "world"
    WRITES(JOIN(LIST("Hello, ", who, "!*N"), ""))
    WRITES(JOIN(LIST("a", "b", "c"), " + ")); NEWLINE()   // a + b + c
$)
```

See also: [strings and characters](../language/08-strings-and-characters.md#making-strings-at-run-time), [CSTR](../riscos/01-swi-calls.md#cstr).

### SPLIT

```bcpl
xs := SPLIT(s, delimiter)
```

`SPLIT` is reserved for splitting a string into a list. It is not implemented, and always returns 0, the empty list.

## Casts kept for older programs

`AS_INT`, `AS_FLOAT` and `AS_STRING` come from NewBCPL, where they mark a value as an integer, a float or a string. This compiler removes each call and uses the argument unchanged. No bits change, and the compiler's view of the value's kind does not change either. To make the compiler treat a value as a float, store it in a variable declared with `FLET` or `AS FLOAT`. See [AS annotations](../language/02-values-and-types.md#as-annotations).

### AS_INT

```bcpl
AS_INT(x)
```

`AS_INT(x)` is `x`.

### AS_FLOAT

```bcpl
AS_FLOAT(x)
```

`AS_FLOAT(x)` is `x`.

### AS_STRING

```bcpl
AS_STRING(x)
```

`AS_STRING(x)` is `x`.

## See also

- [Lists](../language/09-lists.md)
- [Strings and characters](../language/08-strings-and-characters.md)
- [Values and types](../language/02-values-and-types.md)
