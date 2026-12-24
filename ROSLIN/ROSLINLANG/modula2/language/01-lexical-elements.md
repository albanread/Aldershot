# Lexical elements

A source file is a sequence of characters that the compiler first divides into tokens: identifiers, reserved words, numbers, character and string literals, operators and delimiters, and pragmas. White space and comments separate tokens and are otherwise ignored. This chapter describes each kind of token.

## Source text

The compiler reads a file as UTF-8 text. White space is the space, the tab, the carriage return and the linefeed. A line ends at a linefeed, and a carriage return before it is ignored.

Modula-2 is case-sensitive. `Count`, `count` and `COUNT` are three different identifiers, and only `BEGIN` in capitals is the reserved word.

## Identifiers

An identifier is a letter or an underscore, followed by any number of letters, digits and underscores. Only the ASCII letters `A` to `Z` and `a` to `z` count as letters.

```
identifier = (letter | "_") { letter | digit | "_" }
```

```modula2
x   Total   lineCount   max_width   _scratch   Vec3
```

An identifier may not be spelled the same as a [reserved word](#reserved-words). There is no limit on its length.

A qualified identifier names something exported by a module. For example, `STextIO.WriteString` is `WriteString` from the module `STextIO`.

## Reserved words

These words are reserved. They cannot be used as identifiers.

```
ABSTRACT   AND        ARRAY      ASM        BAND       BEGIN
BNOT       BOR        BXOR       BY         CASE       CONST
DEFINITION DIV        DO         ELSE       ELSIF      END
EXCEPT     EXIT       EXPORT     FINALLY    FOR        FORWARD
FROM       GENERIC    IF         IMPLEMENTATION         IMPORT
IN         LOOP       MOD        MODULE     NOT        OF
OR         PACKEDSET  POINTER    PROCEDURE  QUALIFIED  RECORD
REM        REPEAT     RETRY      RETURN     SET        SHL
SHR        THEN       TO         TYPE       UNTIL      VAR
WHILE      WITH
```

`GENERIC` is reserved but has no meaning in this implementation. [Reserved words and symbols](../appendix/04-reserved-words.md) lists each word with the chapter that describes it.

### Words with a meaning in context

Some words have a special meaning only in one place, and are ordinary identifiers elsewhere. You may use them as your own names, though it is clearer not to.

| Word | Where it has a meaning |
|---|---|
| `TRACED`, `CLASS`, `INTERFACE` | At the start of a class declaration, and in `CLASS PROCEDURE` |
| `INHERIT`, `IMPLEMENTS`, `REVEAL`, `READONLY` | In a class declaration |
| `OVERRIDE` | Before `PROCEDURE` in a class |
| `GUARD`, `AS` | At the start of a `GUARD` statement |
| `FUNC` | At the start of a statement that calls a function procedure and discards its result |
| `EXTERNAL` | In an external procedure's link name |
| `OUT`, `INOUT` | Before a parameter, as forms of `VAR` |
| `MACRO` | After a procedure heading in a definition module |
| `UNSAFEGUARDED` | Before a module heading |
| `ASSERT` | As a declaration in a declaration part |
| `VALUE`, `BIG`, `BITFIELDS` | Accepted in declarations for compatibility, without effect |
| `__BUILTIN__`, `__INLINE__` | Between `PROCEDURE` and the procedure's name, accepted without effect |

`SELF` is the name of the object in a class's procedures.

## Numbers

Whole numbers are written in decimal, hexadecimal, octal or binary. Real numbers are written in decimal with a decimal point.

| Form | Syntax | Example | Value |
|---|---|---|---|
| Decimal | `digit {digit}` | `1984` | 1984 |
| Hexadecimal | `digit {hexDigit} H` | `0FFH`, `7fffh` | 255, 32767 |
| Octal | `octalDigit {octalDigit} B` | `17B` | 15 |
| Binary | `binaryDigit {binaryDigit} A` | `0101A` | 5 |
| Real | `digit {digit} . {digit} [E [+ \| -] digit {digit}]` | `3.14`, `1.5E-3`, `2.` | 3.14, 0.0015, 2.0 |

Rules for numbers:

- A hexadecimal number must start with a decimal digit, so that it is not taken for an identifier. Write `0FFH`, not `FFH`.
- The hexadecimal digits are `0` to `9` and `A` to `F`, in either case. The suffixes `H`, `B`, `C` and `A` may also be in either case.
- A whole number has 64 bits. A literal larger than `0FFFFFFFFFFFFFFFFH` is an error.
- The integer part of a real number must be decimal. The exponent letter is `E` or `e`.
- A number does not carry a sign. `-5` is the operator `-` applied to `5`.
- `1..10` is the number `1`, the range symbol `..` and the number `10`, not a real number.

## Character literals

A character literal is one character between quotation marks, or a character code in octal followed by `C`:

```modula2
'A'    "x"    0C    12C    177C
```

`0C` is the character with code 0, the string terminator. `12C` is code 10, the linefeed. A single-character string such as `'A'` is a character literal and can also be used where a string is expected.

A suffix `A` or `U` directly after the closing quotation mark makes the literal an `ACHAR` (an 8-bit character) or a `UCHAR` (a 16-bit character): `'A'A`, `'x'U`. Without a suffix the literal is a `CHAR`.

## String literals

A string literal is a sequence of characters between two quotation marks of the same kind, either `'` or `"`. The other kind may appear inside:

```modula2
"Hello"   'It said "yes"'   "can't"   ""
```

A string cannot span lines, and there are no escape sequences, so `\n` is the two characters `\` and `n`. To include a line mark in text, call `WriteLn`, or build the character with `CHR(10)` or `12C`.

The suffix `A` or `U` after the closing quotation mark gives the string the flavour `ACHAR` or `UCHAR`, as for characters.

A string literal can be assigned to an array of characters that is at least as long. If the array is longer, a `0C` follows the string. A string literal can also be passed to an open array parameter `ARRAY OF CHAR`. To compare strings, use [`Strings.Equal`](../library/06-strings-and-conversions.md#stringsequal) and [`Strings.Compare`](../library/06-strings-and-conversions.md#stringscompare).

## Operators and delimiters

| Symbol | Meaning |
|---|---|
| `+` `-` `*` `/` | Arithmetic and set operators |
| `&` | `AND` |
| `~` | `NOT` |
| `=` `#` `<>` `<` `<=` `>` `>=` | Relations. `#` and `<>` both mean not equal. |
| `:=` | Assignment |
| `^` | Pointer dereference |
| `.` | Field selection, qualification and the end of a module |
| `..` | Range |
| `,` `;` `:` | Separators |
| `(` `)` | Grouping, parameters, enumerations |
| `[` `]` | Indexes, subranges, procedure attributes |
| `{` `}` | Set constructors |
| `\|` | Separates the cases of `CASE`, `GUARD` and `EXCEPT`. `!` is accepted as another spelling. |
| `@` | Reserved for compatibility |

## Comments

A comment starts with `(*` and ends with `*)`. Comments nest, so a comment can be used to remove code that itself contains comments:

```modula2
(* This is a comment. (* This one is inside it. *) Still a comment. *)
```

A comment may span any number of lines. A comment that is not closed by the end of the file is reported as the error `unterminated block comment`.

A line comment starts with `//` and runs to the end of the line:

```modula2
x := x + 1;   // the next item
```

## Pragmas

A pragma is text between `<*` and `*>`. It gives the compiler a direction and is not part of the program's meaning. [Conditional compilation and pragmas](02-conditional-compilation.md#pragmas) describes the pragmas that this compiler recognises.

## Compile-time names

Three identifiers are replaced while the program is read:

| Name | Value |
|---|---|
| `__LINE__` | The number of the line it is on, as a whole number |
| `__FILE__` | An empty string |
| `__FUNCTION__` | An empty string |

```modula2
WriteString("reached line "); WriteCard(__LINE__, 1); WriteLn
```

## Lexical errors

| Message | Cause |
|---|---|
| `unterminated block comment` | A `(*` with no matching `*)` |
| `unterminated pragma` | A `<*` with no `*>` |
| `unterminated string literal` | A string not closed on its line |
| `unexpected character 'c'` | A character that is not part of any token, such as `$` or `?` outside a string |
| `numeric literal '...' has hex digits but no 'H', 'B', or 'C' suffix` | A number such as `12AB` |
| `real literal integer part must be decimal` | A number such as `0FF.5` |
| `octal literal '...' contains a non-octal digit` | A number such as `19B` |
| `invalid hex literal '...'` | A hexadecimal number too large for 64 bits |

These errors are reported as `<file>:<line>:<column>: error: <message>`.

## See also

- [Conditional compilation and pragmas](02-conditional-compilation.md)
- [Reserved words and symbols](../appendix/04-reserved-words.md)
- [Character set](../appendix/05-character-set.md)
