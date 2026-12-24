# Values and types

In Tcl every value is a string. A number, a list, a dictionary and a script are all strings that a command reads in a particular way. This chapter describes the string forms that the built-in commands recognise.

## Strings

A string is a sequence of Unicode characters. Its length is counted in characters, not bytes. Tcl 9 can represent every character from U+0000 to U+10FFFF, including characters outside the Basic Multilingual Plane.

Tcl keeps an internal representation beside the string when it is useful. For example, after `expr` reads `42` as a number, Tcl remembers the number and does not parse the string again. This is invisible to a program, because the value always behaves as its string.

```tcl
set s "naïve café"
puts [string length $s]    ;# 10
```

On ROSLIN, text that passes between Tcl and RISC OS is UTF-8 in both directions. See [Characters and encodings](../appendix/05-characters.md).

## Numbers

A string is a number when its whole text, with optional leading and trailing white space, has one of the forms below.

### Integers

Integers have no fixed size. Tcl moves from machine integers to arbitrary-precision integers when a value grows, so `expr {2**200}` is exact.

| Form | Example | Meaning |
|---|---|---|
| Decimal | `42`, `-7`, `0d42` | Base 10. A leading zero does not make the number octal, so `010` is ten. |
| Hexadecimal | `0x2A`, `0X2a` | Base 16 |
| Octal | `0o52` | Base 8 |
| Binary | `0b101010` | Base 2 |

Underscores may separate digits, so `1_000_000` and `0xFF_FF` are numbers. An underscore may appear only between two digits. It may not start or end the number, or come between the leading `0` and the base letter.

RISC OS writes hexadecimal numbers with a leading `&`, as in `&1E6`. Tcl does not read that form. The [riscos package](../riscos/02-the-riscos-package.md) accepts `&` in its own integer arguments, such as SWI registers.

### Floating-point numbers

A floating-point number is an IEEE 754 double. It has a decimal point, an exponent, or both: `3.14`, `2.`, `.5`, `6e4`, `7.91e+16`. The words `Inf` and `NaN`, in any case, are floating-point values.

The integer and floating-point forms both take an optional leading `+` or `-`.

Tcl converts a double to a string with the shortest text that reads back as the same double. The variable `tcl_precision` can change this. See [Global variables](../library/15-global-variables.md#tcl_precision).

## Booleans

Commands that test a condition accept these strings, in any case:

| True | False |
|---|---|
| `1` and any non-zero number | `0` |
| `true`, and any unique abbreviation such as `t` | `false`, `f` |
| `yes`, `y` | `no`, `n` |
| `on` | `off` |

`expr` returns `1` or `0` for a comparison or a logical operator. [string is boolean](../library/01-strings.md#string-is) tests whether a string is a boolean.

## Lists

A list is a string made of elements separated by white space. An element that contains white space, braces, quotes or a backslash is written in braces, or with backslashes, so that it stays one element.

```tcl
set l {apple {green pear} "red plum"}
llength $l          ;# 3
lindex $l 1         ;# green pear
```

The rules for reading a list are the rules for splitting a command into words, except that there is no substitution. `$` and `[` are ordinary characters, and a newline is white space.

Always build lists with [list](../library/03-lists.md#list), [lappend](../library/03-lists.md#lappend) and the other list commands. They quote each element correctly. Joining strings by hand breaks when an element contains a space or a brace.

```tcl
set name "Ada Lovelace"
set good [list greet $name]     ;# greet {Ada Lovelace}: two elements
set bad  "greet $name"          ;# greet Ada Lovelace: three elements
```

A list is also a valid command. For example, `eval [list puts "a b"]` prints `a b`. This is why `list` is the safe way to build a command for later use.

## Dictionaries

A dictionary is a list with an even number of elements, read as pairs of a key and a value. Keys are unique. A dictionary keeps its keys in the order they were first added.

```tcl
set d {name Ada born 1815}
dict get $d born        ;# 1815
dict set d died 1852
```

See [Dictionaries and arrays](../library/04-dicts-and-arrays.md).

## Scripts and expressions

A script is a string that contains commands, and an expression is a string that `expr` reads. Commands such as [if](05-control-flow.md#if), [proc](06-procedures.md#proc) and [eval](06-procedures.md#eval) take them as arguments. Tcl compiles a script or an expression to bytecode the first time it runs, and keeps the compiled form with the value.

## Indices

Commands that take a position in a string or a list accept these forms of index:

| Form | Meaning |
|---|---|
| `N` | The element or character at position `N`, counting from 0 |
| `end` | The last element or character |
| `end-N` | `N` before the last |
| `end+N` | `N` after the last |
| `M+N`, `M-N` | The sum or difference of two integers |

An index before the start or after the end is allowed by most commands, and refers to nothing. For example, `lindex $l 99` returns an empty string. `lrange` and `string range` clamp their indices to the value.

```tcl
lindex {a b c d} end-1     ;# c
string index "hello" 1+1   ;# l
```

## Null values

Tcl has no separate null value. A missing value is usually represented by the empty string. A dictionary or an array can show that a value is missing by not having the key at all. Test for it with [dict exists](../library/04-dicts-and-arrays.md#dict-exists) or [info exists](../library/11-introspection.md#info-exists).

## Constants

`const` creates a variable whose value cannot change. See [const](03-variables.md#const).

## See also

- [Syntax](01-syntax.md)
- [Expressions](04-expressions.md)
- [Strings](../library/01-strings.md)
- [Lists](../library/03-lists.md)
