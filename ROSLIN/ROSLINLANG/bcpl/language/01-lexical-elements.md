# Lexical elements

This chapter describes how the compiler reads source text: the characters it accepts, comments, names, keywords, numbers, character constants, strings and the symbols. The compiler reads the source as a sequence of tokens, skipping white space and comments between them.

## Source text

A source file is read byte for byte, and each byte is one character of the ISO Latin-1 set, RISC OS's alphabet. A UTF-8 byte-order mark at the very start of a file is skipped.

- Outside strings, character constants and comments, only ASCII characters may appear. Any other byte causes the error ``unexpected character `x` (0xNN)``. The compiler reads the source as Latin-1 and stores each byte from 128 to 255 as two bytes, so for such a byte the message shows the first of them, &C2 or &C3, not the byte in the file.
- Inside strings and comments, any byte may appear, and bytes from 128 to 255 are kept unchanged. See [the character set](../appendix/05-character-set.md).
- Lines end with a line feed. A carriage return is white space.

White space is the space, tab, line feed, carriage return and form feed. It separates tokens and is otherwise ignored. A vertical tab is not white space, and outside a string or comment it causes the unexpected-character error. A new line is not a token, but the grammar allows a statement to end at the end of a line, so new lines usually separate statements. See [statements](05-statements.md#separating-statements).

## Comments

### Line comments

```bcpl
// a comment to the end of the line
```

`//` starts a comment that runs to the end of the line.

### Block comments

```bcpl
/* a comment that may
   cover several lines */
```

`/*` starts a comment that ends at the next `*/`. Block comments do not nest, so the first `*/` ends the comment. A file that ends inside a block comment is reported as ``unterminated /* … */ comment``.

## Names

A name, also called an identifier, starts with a letter or an underscore and continues with letters, digits and underscores. Names are case-sensitive, so `count`, `Count` and `COUNT` are three different names. A dot is never part of a name, because it is an operator.

```bcpl
x   total   line_count   _private   riscos_time
```

The usual style is lower case for your own names. A name that contains an underscore after a library module's name, such as `riscos_cls`, refers to that module's routine. See [modules and GET](11-modules-and-get.md#library-modules).

The built-in routines are written in capitals, such as `WRITES`. Each built-in routine can also be called by the same name in lower case, such as `writes`. The floating-point routines (`FLOAT`, `FIX`, `FSIN` and the others) need their capital names to work correctly, because the compiler recognises their float arguments and results only by those names.

## Keywords

Keywords are reserved words written in capitals. A keyword cannot be used as a name. The same word in lower case is an ordinary name, so `let` is a name and `LET` is a keyword.

```text
LET AND BE VALOF RESULTIS MANIFEST STATIC GLOBAL GLOBALS VEC TABLE OF
IF UNLESS TEST THEN ELSE OR DO WHILE UNTIL REPEAT REPEATWHILE REPEATUNTIL
FOR TO BY SWITCHON INTO CASE DEFAULT ENDCASE GOTO RETURN FINISH BREAK LOOP
TRUE FALSE NOT XOR BAND BOR BXOR BNOT REM EQV NEQV GET
FLET FSTATIC FVEC FTABLE FVALOF FUNCTION ROUTINE
CLASS EXTENDS DECL NEW VIRTUAL FINAL MANAGED PUBLIC PRIVATE PROTECTED
SELF SUPER RETAIN FREEVEC FREELIST USING POOL
FLOAT TRUNC FIX FSQRT ENTIER FOREACH IN LIST MANIFESTLIST
HD TL REST LEN TYPEOF TYPE AS POINTER DEFER BRK
PAIR FPAIR QUAD FQUAD OCT FOCT ASM
```

[Keywords and tokens](../appendix/04-keywords-and-tokens.md) gives each keyword's meaning and the chapter that describes it. Some keywords belong to features that ROSLIN does not provide; [reserved features](13-reserved-features.md) lists them.

## Numbers

### Decimal integers

A sequence of decimal digits is an integer: `0`, `42`, `2000000`. An integer is a signed 64-bit value, so the largest is 9223372036854775807. A larger literal is reported as ``invalid integer `...` ``. A minus sign is not part of the number, so `-5` is the negation operator applied to 5.

### Octal integers

`#` followed by octal digits is an octal integer: `#777` is 511. The digits 8 and 9 cause the error ``digit `8` is not valid in an octal literal``. A `#` that is not followed by a digit or by `X` is not a number: the lexer reads it as a separate symbol, which has no use in an expression, so the parser then reports ``expected expression, got `#` ``.

### Hexadecimal integers

`#X` or `#x` followed by hexadecimal digits is a hexadecimal integer: `#XFF` is 255, and `#x1a` is 26. The digits may be in either case. `#X` with no digit causes the error ``hex number `#X` requires at least one hex digit``.

### Floating-point numbers

A decimal number with a fraction or an exponent is a floating-point number, a 64-bit IEEE double:

```bcpl
3.14   0.5   1e10   6.022e23   2E-3   1.5e+2
```

- The point must have a digit on each side. `3.` is the integer 3 followed by a dot, and `.5` is a dot followed by 5. Write `3.0` and `0.5`.
- The exponent is `e` or `E`, an optional sign and at least one digit.

## Character constants

A character constant is one character between single quotes. Its value is the character's code, a small integer.

```bcpl
'A'    '0'    ' '    '*N'    '**'    '*''
```

A character constant contains exactly one byte, or one escape. `''` gives ``empty character literal `''` ``. More than one character gives ``character literal missing closing `'` ``. A multi-byte UTF-8 character cannot be a character constant for the same reason, and nor can a Latin-1 byte from 128 to 255, which the compiler stores as two bytes. Write such a character as its code, such as 233 for é.

The escapes are these. The letter may be in either case.

| Escape | Value | Character |
|---|---|---|
| `*N` | 10 | New line (line feed) |
| `*T` | 9 | Tab |
| `*S` | 32 | Space |
| `*B` | 8 | Backspace |
| `*P` | 12 | Form feed (new page) |
| `*C` | 13 | Carriage return |
| `*"` | 34 | Double quote |
| `*'` | 39 | Single quote |
| `**` | 42 | Asterisk |

`*` followed by any other character gives that character's code.

## Strings

A string is a sequence of characters between double quotes.

```bcpl
"Hello"    "Line one*NLine two*N"    "Say *"hi*""    "100**"
```

A string uses the same escapes as a character constant, except `*'`, which a string keeps as the two characters `*'`. In a string, `*` followed by any other character keeps both characters. A string that is still open at the end of the file is reported as ``unterminated string literal``. A string must end on the line where it starts: a line break inside it causes ``newline in string literal — close the string before the line break``. To write a long string, join shorter ones with `JOIN`, or write it in several calls.

[Strings and characters](08-strings-and-characters.md) describes what a string is at run time.

## Section brackets

`$(` and `$)` are section brackets. They enclose a block of statements, a `SWITCHON` body, a `MANIFEST` list and the other bracketed lists of the language. `{` and `}` may be used instead. The two pairs differ in one respect, which is that a block in braces frees its short-lived memory at its closing brace. See [blocks](05-statements.md#blocks).

A `$` that is not followed by `(` or `)` is reported as ``stray `$` — expected `$(` or `$)` ``. Classic BCPL allowed a tag after a section bracket, as in `$(loop`. The lexer reads the tag, but the parser does not accept a tagged bracket, so write brackets without tags.

## Symbols

These symbols are tokens. [Expressions and operators](04-expressions.md) describes the operators.

| Symbols | Use |
|---|---|
| `+ - * /` | Integer, and inferred float, arithmetic |
| `+. -. *. /.` and `+# -# *# /#` | Floating-point arithmetic |
| `= ~= < <= > >=` | Comparisons |
| `=. ~=. <. <=. >. >=.` and the `#` forms | Floating-point comparisons |
| `& \|` | Bitwise AND and OR |
| `~` | Bitwise NOT |
| `<< >>` | Shifts |
| `! % .% %%` | Indirection and subscripts |
| `@` | Address of a local variable |
| `->` | Conditional expression |
| `:=` | Assignment |
| `:` | Labels and `CASE` |
| `( ) [ ] , ;` | Grouping, lists and separators |
| `.` | Member access and lane access |
| `?` | The null word |
| `^` | A pointer marker in an `AS` annotation |
| `#` and `\` | Read as tokens, but with no use in an expression |

The float operators take either `.` or `#` as their marker, so `*.` and `*#` are the same token. The lexer always reads the longest token it can, which matters when a hexadecimal number follows an operator. For example, `x*#X10` is read as `x`, `*#`, `X10`. Put a space before the number, as in `x * #X10`.

## See also

- [Keywords and tokens](../appendix/04-keywords-and-tokens.md)
- [The character set](../appendix/05-character-set.md)
- [Messages](../appendix/01-messages.md#lexical-errors)
