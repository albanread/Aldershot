# Lexical structure

This chapter describes how the compiler reads the text of a program: lines and statements, comments, names, keywords, numbers, strings and the symbols between them.

## Lines and statements

A program is a sequence of lines. Each line holds one or more statements, separated by colons.

```fasterbasic
a = 1 : b = 2 : PRINT a + b
```

A statement ends at the end of its line or at a colon. Anything else after it gives the error `Expected the end of the statement`, so `PRINT 1 2` is an error. An empty statement, as between two colons, does nothing. There is no way to continue a statement on the next line, except inside a triple-quoted string. Blank lines are ignored. Spaces and tabs between symbols are ignored, and a carriage return is treated as a space, so files with carriage return and line feed line ends compile as well.

Block statements such as `IF ... END IF`, `FOR ... NEXT` and `SUB ... END SUB` span several lines. Each of their parts starts a new line, as the [control flow chapter](04-control-flow.md) describes.

### Line numbers

A line may start with a line number, as in older BASICs. Line numbers are optional, and a program may mix numbered and unnumbered lines.

```fasterbasic
10 PRINT "Counting"
20 FOR i = 1 TO 3 : PRINT i : NEXT
30 GOTO 50
40 PRINT "never printed"
50 END
```

A line number is a target for `GOTO`, `GOSUB`, `ON ... GOTO`, `RESTORE` and the short form `IF ... THEN 100`. Lines without a number are numbered automatically, from 1000 in steps of 10, and a program cannot refer to these numbers.

A line number is a whole number from 0 to 2147483647. Any other gives the error `1E20 cannot be a line number: a line number is a whole number from 0 to 2147483647`, which names it.

See also: [GOTO](04-control-flow.md#goto), [labels](#labels), [RESTORE](13-data.md).

### Labels

A name followed by a colon at the start of a statement is a **label**. It marks a place that `GOTO` and `GOSUB` can refer to.

```fasterbasic
GOSUB Greet
END

Greet:
    PRINT "Hello"
    RETURN
```

A label's name follows the rules for names below. A label is not a variable. When the program has a `SUB` of the name, `Name :` is a call of it and not a label, so `Hello : PRINT "done"` calls `Hello`. It is a label all the same if a `GOTO`, a `GOSUB` or a `RESTORE` names it. It is best not to give a label the name of a `SUB`.

See also: [GOTO](04-control-flow.md#goto), [GOSUB](04-control-flow.md#gosub).

## Comments

A comment runs from its start to the end of the line. There are two forms:

- an apostrophe, `'`, anywhere outside a string;
- the keyword `REM`, at the start of a statement.

```fasterbasic
' This whole line is a comment
x = 5   ' and so is the rest of this one
REM REM also starts a comment
```

A comment after a colon is part of the same line: `x = 1 : REM set x`.

### REM

```
REM text
```

`REM` makes the rest of the line a comment. It is a statement, so it must start the line, or follow a colon, `THEN` or `ELSE`. `IF x = 1 THEN REM nothing to do` is therefore an `IF` that is complete on its line. An apostrophe is not a statement: after `IF x = 1 THEN ' a comment` the `IF` is a block.

```fasterbasic
REM Work out the area of a circle
r = 2
area = 4 * ATN(1) * r * r   : REM pi times r squared
PRINT area
```

See also: [Comments](#comments).

## Names

A **name** (also called an identifier) names a variable, array, constant, procedure, function, type, class, field, method or label.

- A name starts with a letter or an underscore.
- It continues with letters, digits and underscores.
- A variable's name may end with a [type suffix](02-types-and-variables.md#type-suffixes), one of `% ! # $ @ ^ &`.

```fasterbasic
count = 0
first_name$ = "Ada"
_temp# = 1.5
Row3% = 7
```

Keywords are recognised in any mixture of upper and lower case, so `PRINT`, `print` and `Print` are the same. The names of procedures, functions, types, classes, fields and methods are also matched without regard to case: `show 2` calls `SUB Show`. Variable names are matched as they are written, so use one spelling for each variable, with the same suffix each time.

### Keywords as names

The compiler has a large set of keywords (see the [keyword table](../appendix/05-keywords.md)). Many of them are ordinary words such as `COLOR`, `LIST`, `SIZE` or `TEXT`. A keyword can still be used as a name in these cases:

- A keyword followed immediately by a type suffix is a name: `SINGLE%`, `LEFT$` used as a variable, `EMPTY$`.
- A keyword before an equals sign at the start of a statement is read as a name, so `color = 3` is an assignment. A keyword that begins no statement of the language is read as a name there too.
- Where the language wants a name, a keyword is one: `SUB Add(a, b)`, `FOR line = 1 TO 3`, `LOCAL text$`, `READ data`, `CALL Add(1, 2)`.
- After a dot, any keyword is a member name: `list.APPEND(3)`, `obj.SIZE`.
- In an expression, a keyword the language does not use there is read as a variable or array name. One that is a function, such as `ROW`, is the variable once the program has a variable of that name, to the end of the procedure or function that has it, or of the program.

These words are never names, except after a dot and as the names of fields and methods: `IF THEN ELSE ELSEIF ENDIF FOR TO NEXT WHILE WEND REPEAT UNTIL DO LOOP SELECT CASE OTHERWISE TRY CATCH FINALLY END EXIT RETURN GOTO GOSUB SUB FUNCTION WORKER CALL DIM LET AS PRINT REM ME SUPER NEW NOTHING`, and the words that end a block, such as `ENDSUB`. One of them where a name is wanted gives an error such as `LOOP is a word of the language and cannot be a name`. The operators that are words, such as `AND` and `MOD`, are never names either.

A `FUNCTION` may have the name of a function of the language that is also a keyword, such as `LEFT`. `LEFT(x)` then calls the program's own, and `LEFT$(s$, 2)` is still the language's.

It is still clearer to avoid keywords as names.

```fasterbasic
color$ = "red"           ' a keyword at the start of a statement, read as a name
SIZE% = 3                ' a keyword followed by a suffix
PRINT color$; SIZE%
```

See also: [keyword table](../appendix/05-keywords.md).

### LINE in capitals

The compiler recognises the words `LINE` and `LINE INPUT` only when `LINE` is written in capitals. Write `LINE INPUT` and the graphics statement `LINE` in capitals.

```fasterbasic
LINE INPUT "Your full name: "; full$
LINE 0, 0, 100, 100, 11
```

See also: [LINE INPUT](../library/01-console-io.md#line-input), [LINE](../riscos/03-graphics.md#line).

## Numbers

A number literal is written in one of these forms.

| Form | Example | Value |
|---|---|---|
| Decimal | `42`, `3.14`, `.5` | As written |
| Exponent | `1.5e10`, `2E-3` | A decimal number times a power of ten |
| Hexadecimal with `&H` | `&HFF`, `&h1A` | 255, 26 |
| Hexadecimal with `&` | `&FF`, `&C0FFEE` | 255, 12648430 |
| Hexadecimal with `0x` | `0x10` | 16 |

- The `&` form is used by BBC BASIC and RISC OS documentation for SWI numbers and addresses. It applies only when `&` is not directly after a name, a number, a string or a closing bracket, where `&` is the `LONG` suffix or joins two strings. See [which suffixes are operators too](02-types-and-variables.md#suffixes-that-are-operators-too). Because `B` is a hexadecimal digit, `&B101` is the hexadecimal number &B101, not a binary number.
- A number may carry a type suffix written directly after it, such as `42%` or `3.0#`. The suffix has no effect on the value, except that a whole number above 9007199254740992 with `#` or `!` is a `DOUBLE`.
- A minus sign before a number is the negation operator, not part of the literal.
- A literal whose value is a whole number is an integer, however it is written, so `21.0` is an integer, as `21` is. Any other is a double-precision number.
- A number of digits alone is exact up to 9223372036854775807, the largest integer. A longer one is a double-precision number, as is one above 9007199254740992 that is written with a point or an exponent.
- Hexadecimal digits give the 64 bits of an integer, so `&FFFFFFFF` is 4294967295 and `&FFFFFFFFFFFFFFFF` is -1. More than 64 bits is an error.

An exponent must have digits, so `1e` gives the error `Invalid number: expected digits after exponent`. `&H` and `0x` must be followed by hexadecimal digits.

## Strings

A string literal is text between double quotes on one line.

```fasterbasic
PRINT "Hello, world"
PRINT ""            ' the empty string
```

- A string cannot contain a line end. A string that reaches the end of its line gives the error `Unterminated string literal`.
- A string cannot contain a plain double quote. Use `CHR$(34)` to include one.
- A backslash stops the next character from ending the string, and both characters are kept, so `"a\"b"` is the four characters `a`, `\`, `"`, `b`. No escape sequences are translated, so `"\n"` is a backslash and an `n`.

### Triple-quoted strings

A string that starts with three double quotes runs to the next three double quotes, across lines. Its line ends are kept, and backslashes and single quotes are ordinary characters.

```fasterbasic
s = """first line
second line with a "quoted" word"""
PRINT s
```

A triple-quoted string that is not closed gives the error `Unterminated multi-line string literal (expected closing """)`.

See also: [strings](#strings), [Strings](07-strings.md).

## Symbols

| Symbol | Meaning |
|---|---|
| `+ - * / \ ^` | Arithmetic: add, subtract or negate, multiply, divide, integer divide, power |
| `&` | Join strings (also the `LONG` suffix after a name, and the start of a hexadecimal number) |
| `= <> != < <= > >=` | Comparison; `=` is also assignment |
| `( )` | Grouping, arguments and subscripts |
| `,` | Separates arguments, and `PRINT` items with a tab |
| `;` | Separates `PRINT` items with nothing between |
| `:` | Separates statements; ends a label |
| `.` | Member access: `p.x`, `list.LENGTH()` |
| `?` | Short for `PRINT` |
| `#` | A file number, as in `PRINT #1`; after a name, the `DOUBLE` suffix |
| `% ! # $ @ ^ &` | Type suffixes after a name |

The word operators `AND`, `OR`, `NOT`, `XOR`, `EQV`, `IMP`, `MOD`, `ANDALSO`, `ORELSE`, `BAND`, `BOR`, `BXOR` and `BNOT` are keywords. The [expressions chapter](03-expressions.md) describes every operator.

Any other character outside a string or comment gives the error `Unexpected character`.

## Compiler options

Some BASICs change the compiler's behaviour with a directive at the top of the program. FasterBASIC keeps the keyword but gives it no options.

### OPTION

```
OPTION ...
```

`OPTION` is a keyword, but this compiler accepts no options. Any `OPTION` line gives the error `OPTION directives are no longer supported`. The words that older FasterBASIC programs used after it (`BASE`, `EXPLICIT`, `BITWISE`, `LOGICAL`, `UNICODE`, `ASCII`, `DETECTSTRING`, `ERROR`, `INCLUDE`, `ONCE`, `CANCELLABLE`, `BOUNDS_CHECK`, `FORCE_YIELD`, `SAMM`, `NEON` and `GRAPHICS`) remain keywords.

```fasterbasic
' OPTION BASE 1       would stop the program from compiling
DIM a(10)             ' element 0 exists; use elements 1 to 10
```

See also: [Differences from other BASICs](../appendix/04-differences.md).

## See also

- [Types and variables](02-types-and-variables.md)
- [Expressions and operators](03-expressions.md)
- [Keyword table](../appendix/05-keywords.md)
