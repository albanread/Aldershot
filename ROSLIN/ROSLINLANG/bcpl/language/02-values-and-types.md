# Values and types

BCPL has one kind of storage, the 64-bit word. Every variable, parameter, vector element and result is one word. What a word means depends on the operators applied to it. However, the compiler keeps track of what each expression probably contains, so that it can choose integer or floating-point instructions, and this chapter describes those kinds of value and how the compiler decides.

## The word

A word is 64 bits. The same word can be read in several ways.

| Interpretation | What the word holds | Made by |
|---|---|---|
| Integer | A signed 64-bit number | Integer constants, integer arithmetic |
| Float | The bits of an IEEE 754 double | Float constants, `FLOAT`, float arithmetic |
| Truth value | 1 for true, 0 for false | `TRUE`, `FALSE`, comparisons, `NOT`, `AND`, `OR` |
| Character | A character's code, 0 to 255 | Character constants, `RDCH`, `s % i` |
| Address | Where something is in memory | `VEC`, `GETVEC`, strings, lists, `@` |
| String | The address of a string's bytes | String constants, `CSTR`, `JOIN` |
| List | The address of a list's first cell, or 0 for an empty list | `LIST`, `APND`, `CONCAT` |
| Pack | Several small numbers in one word | `PAIR`, `QUAD`, `OCT`, `FPAIR` |
| Null | 0 | `?` |

Nothing stops a program from using a word in the wrong way. Adding 1 to a string's address gives the address of its second byte, and adding an integer to the bits of a float gives a meaningless float. Match the operator to the value.

## Integers

Integers are signed 64-bit values, from -9223372036854775808 to 9223372036854775807. Arithmetic wraps round on overflow. Division rounds towards zero, and `REM` returns a remainder with the sign of the dividend, so `-7 / 2` is -3 and `-7 REM 2` is -1. Division by zero is not checked, so do not divide by zero.

## Floating-point numbers

A float is a 64-bit IEEE double. Floating-point constants, the results of `FLOAT` and of the float routines, and the results of the dotted operators `+.`, `-.`, `*.` and `/.` are floats.

A variable holds a float correctly only when the compiler knows that it holds one. It knows when:

- the variable is declared with `FLET`, as in `FLET x = 0.0`;
- the variable's first value is plainly a float, as in `LET x = 2.5` or `LET y = FSQRT(2.0)`;
- a parameter or variable is annotated `AS FLOAT`, as in `LET area(r AS FLOAT) = 3.14159 *. r *. r`.

When an integer meets a dotted operator, the compiler converts it to a float numerically, so `x *. 2` multiplies by 2.0. A word the compiler does not know to be a float is also converted numerically when it meets a dotted operator, which is wrong when the word already holds float bits. Therefore declare float variables and float parameters as floats.

Floats are written with [`FWRITE`](../library/01-output.md#fwrite), or with `%f` in [`WRITEF`](../library/01-output.md#writef). They are converted with [`FLOAT`](../library/03-arithmetic.md#float) and [`FIX`](../library/03-arithmetic.md#fix).

## Truth values

`TRUE` is 1 and `FALSE` is 0. Comparisons return 1 or 0. A condition in `IF`, `WHILE` and the other statements is true when it is not zero. The logical operators `NOT`, `AND`, `OR` and `XOR` treat any non-zero word as true and return 1 or 0.

Classic BCPL used -1 for true. Programs that rely on `TRUE` having every bit set need changing. Use `NOT x` rather than `~x` to negate a truth value.

## Characters

A character is a small integer, its code in the Latin-1 set. `'A'` is 65 and `'*N'` is 10. Characters are written with `WRCH` or `WRITEC`. Text uses one byte for each character, and a string's bytes are read with `%`.

## Addresses

An address is a word that holds the location of a byte in memory. On ROSLIN an address is a full 64-bit Linux address. Addresses come from `VEC`, `GETVEC`, strings, lists and `@`. The indirection operators `!` and `%` read and write memory through them. Address arithmetic counts in bytes, so the word after the one at `p` is at `p + 8`, and `p!1` reaches it directly. See [vectors and memory](07-vectors-and-memory.md).

## Strings

A string is the address of a sequence of bytes that ends with a zero byte. A short header in front of the bytes records the length. Because a string is an address, it can be passed directly to a SWI that expects a string. See [strings and characters](08-strings-and-characters.md).

## Lists

A list is the address of its first cell, or 0 for the empty list. Each cell is two words: the value, and the address of the next cell. See [lists](09-lists.md).

## Packs

A pack holds several small numbers in one word: two 32-bit integers (`PAIR`), four 16-bit integers (`QUAD`), eight 8-bit integers (`OCT`) or two 32-bit floats (`FPAIR`). See [packs](10-packs.md).

## The null word

```bcpl
LET p = ?
```

`?` is the null word. Its value is 0. It is used as an initial value that means "nothing yet".

## How the compiler infers kinds

The compiler gives every expression a hint: integer, float, string, list, vector, pack, function or plain word. The hint decides:

- whether `+`, `-`, `*`, `/` and the comparisons use integer or floating-point instructions (floating-point when both operands are floats);
- whether `LEN` counts a string's bytes, a vector's elements or a list's cells;
- whether `s % i` reads a string's character through a checked call or reads a byte directly;
- whether `FOREACH` walks a list or a vector.

When the compiler cannot tell, it treats the value as a plain word, which behaves as an integer. A hint makes a program fail to compile in only a few cases, where a string is used as if it were a vector: `s ! i`, `s !# i`, an assignment to `s % i` when `s` is known to be a string, and `%` on an object. See [strings and characters](08-strings-and-characters.md#characters-of-a-string).

| Expression | Hint |
|---|---|
| Integer, character, `TRUE`, `FALSE` | Integer |
| Floating-point constant | Float |
| String constant, `JOIN(...)` | String |
| `LIST(...)`, `TAIL(...)`, `CONCAT(...)` | List |
| `HD x`, `TL x`, `REST x` | Plain word, because the operators do not pass the list hint on |
| `VEC n`, `TABLE(...)`, `GETVEC(n)` | Vector |
| `FVEC n`, `FTABLE(...)` | Float vector |
| `FLOAT`, `FSQRT`, `FSIN`, `FCOS`, `FTAN`, `FABS`, `FLOG`, `FEXP`, `FRND`, `RND` | Float |
| `FIX`, `LEN`, `RAND`, `RDCH` | Integer |
| A call of your own function | The hint of the function's result |
| A variable | The hint of its first value, or of its annotation |

## AS annotations

### AS

```bcpl
LET name AS Type = expression
LET f(param AS Type, ...) = expression
```

`AS` gives a variable or parameter an explicit hint. It does not change the value, only how the compiler treats it. The types are these, in any case:

| Annotation | Hint |
|---|---|
| `INT`, `INTEGER` | Integer |
| `FLOAT`, `REAL` | Float |
| `STRING` | String |
| `WORD` | Plain word |
| `LIST` | List |
| `PAIR`, `FPAIR`, `QUAD`, `FQUAD`, `OCT`, `FOCT` | The pack of that name |

A type may be preceded by `^` or `POINTER TO`, and followed by `OF` and another type, as in `AS ^LIST OF INTEGER`. The compiler reads these forms but uses only the base type.

```bcpl
LET circle_area(r AS FLOAT) = 3.14159 *. r *. r

LET START() BE $(
    FWRITE(circle_area(2.0))
    NEWLINE()
$)
```

`AS` also appears after a parameter list, as in `LET f(x) AS FLOAT = ...`. That form is read and ignored for ordinary procedures.

## See also

- [Declarations](03-declarations.md)
- [Expressions and operators](04-expressions.md)
- [Arithmetic](../library/03-arithmetic.md)
