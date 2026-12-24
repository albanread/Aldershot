# Lexical structure

This chapter describes how Python reads the text of a program: how it splits the text into lines, how indentation forms blocks, and how it forms names, keywords, literals and operators. These units are called tokens.

## Source text

A Python source file is a sequence of Unicode characters, read from a file encoded in UTF-8. Another encoding can be declared, as [Encoding declarations](#encoding-declarations) describes.

A file can end its lines with a line feed (LF, `\n`), a carriage return followed by a line feed (CR LF), or a carriage return alone (CR). All three are read as the end of a line. ROSLIN's editors write LF.

## Lines

### Physical and logical lines

A **physical line** is a line of the file, ended by a line ending. A **logical line** is one statement, or the header of a compound statement. Usually each logical line is one physical line. A logical line can span several physical lines in two ways.

### Explicit line joining

A backslash (`\`) at the end of a physical line, outside a string or a comment, joins the next physical line to it.

```python
total = 1 + 2 + \
        3 + 4
```

Nothing, not even a comment, may follow the backslash on its line.

### Implicit line joining

An expression inside parentheses `()`, square brackets `[]` or braces `{}` can span several physical lines without backslashes. The line ends inside the brackets are ignored, and the continuation lines can be indented in any way.

```python
months = ["Jan", "Feb", "Mar",
          "Apr", "May", "Jun"]
result = some_function(first_argument,
                       second_argument)
```

This is the preferred way to write a long line.

### Blank lines

A line that contains only spaces, tabs, form feeds and possibly a comment is ignored. At the interactive prompt, an entirely empty line ends a compound statement.

## Comments

### Comments

A comment starts with a hash character (`#`) that is not inside a string, and ends at the end of the physical line. Python ignores comments.

```python
# The whole line is a comment.
count = 0   # A comment after a statement.
```

Python has no block comment. A string on its own line is often used to describe a module, class or function, but such a string is a [documentation string](06-functions.md#documentation-strings), not a comment.

### Encoding declarations

If a comment in the first or second line of a file matches the pattern `coding[:=]\s*([-\w.]+)`, it declares the encoding of the file. The usual forms are:

```python
# -*- coding: latin-1 -*-
```

```python
# vim: set fileencoding=iso-8859-15 :
```

Without a declaration the encoding is UTF-8. A file that starts with the UTF-8 byte order mark is UTF-8, and any declaration must then also specify UTF-8.

### The first line

If the first line of a file starts with `#!`, it is a comment like any other. On Linux it names the program that runs the file when the file itself is executed. ROSLIN runs Python files by their file type instead, so the line is not needed.

## Indentation

The spaces and tabs at the start of a logical line are its **indentation**. Python uses indentation to group statements into blocks. A block is a sequence of statements with the same indentation, after a compound statement's header line, which ends with `:`.

```python
for n in range(3):
    square = n * n        # in the for block
    if square > 1:
        print(square)     # in the if block
print("done")             # after both blocks
```

Python compares the indentation of each line with the lines before it:

1. A line indented more than the line before starts a new block. This is allowed only after a header line that ends with `:`.
2. A line indented the same as the line before continues the block.
3. A line indented less ends one or more blocks. Its indentation must equal that of an enclosing block.

A tab moves the column to the next multiple of 8. If a block mixes tabs and spaces so that its meaning depends on the width of a tab, Python raises `TabError`. Use spaces only.

| Mistake | Error |
|---|---|
| A line indented after a line that does not end with `:` | `IndentationError: unexpected indent` |
| No indented line after a header line | `IndentationError: expected an indented block after 'if' statement on line N` |
| A line indented less, to a level that no enclosing block has | `IndentationError: unindent does not match any outer indentation level` |
| Tabs and spaces mixed inconsistently | `TabError: inconsistent use of tabs and spaces in indentation` |

The statement `pass` fills a block that must have a statement but has nothing to do.

## Names

### Identifiers

A name, also called an identifier, is a sequence of letters, digits and underscores (`_`) that does not start with a digit. Letters include those of every Unicode script, so `größe` and `π` are names. Python compares names after converting them to the Unicode normal form NFKC. Case matters: `count`, `Count` and `COUNT` are three different names.

```python
total = 0
_private = 1
größe = 3
x2 = 4
```

There is no limit on the length of a name.

### Keywords

These names are **keywords**. They have a fixed meaning and cannot be used as ordinary names:

```
False      await      else       import     pass
None       break      except     in         raise
True       class      finally    is         return
and        continue   for        lambda     try
as         def        from       nonlocal   while
assert     del        global     not        with
async      elif       if         or         yield
```

The [keyword table](../appendix/04-keywords-and-tokens.md) links each keyword to the place that describes it.

### Soft keywords

The names `match`, `case`, `type` and `_` are **soft keywords**. Each has a special meaning only in one place in the grammar, and is an ordinary name everywhere else:

| Soft keyword | Special meaning |
|---|---|
| `match`, `case` | The [match statement](11-pattern-matching.md) |
| `_` | The wildcard pattern inside a `case` |
| `type` | The [type statement](12-annotations-and-types.md#type), which defines a type alias |

Therefore `match = 3` and `type(x)` are still valid.

### Reserved classes of names

Some patterns of names have a meaning by convention or to the interpreter:

| Pattern | Meaning |
|---|---|
| `_name` | Private to a module by convention. `from module import *` does not import it. |
| `__name__` | A name defined by Python, such as `__init__` or `__name__`. Do not invent new ones. |
| `__name` | Inside a class, a private name. Python changes it to `_ClassName__name` so that subclasses do not clash with it. |
| `_` | At the interactive prompt, the last value printed. By convention, a value that is not needed. |

## Literals

A literal is the written form of a constant value. Python has string, bytes and numeric literals. The values `True`, `False` and `None` are keywords, and `...` is the literal for the `Ellipsis` object.

### String literals

A string literal is text between quotes. Four forms of quotes are allowed:

| Form | Example | Notes |
|---|---|---|
| Single quotes | `'text'` | Cannot contain an unescaped `'` or line end |
| Double quotes | `"text"` | Cannot contain an unescaped `"` or line end |
| Triple single quotes | `'''text'''` | Can span lines and contain `'` and `"` |
| Triple double quotes | `"""text"""` | Can span lines and contain `'` and `"` |

```python
a = 'single'
b = "it's easy"
c = """Line one
Line two"""
```

The value of a string literal is a `str`, a sequence of Unicode characters. [Strings](../library/04-strings.md) describes the type.

### String prefixes

A string literal can start with a prefix of one or two letters, in either case:

| Prefix | Meaning |
|---|---|
| none | An ordinary string, with escape sequences |
| `r` | A raw string, in which backslashes are not escape characters |
| `b` | A bytes literal, whose value is `bytes` |
| `rb`, `br` | A raw bytes literal |
| `f` | A formatted string literal (f-string) |
| `rf`, `fr` | A raw f-string |
| `t` | A template string literal (t-string) |
| `rt`, `tr` | A raw t-string |
| `u` | An ordinary string. It is accepted for compatibility and has no effect. |

```python
path = r"C:\new\table"      # the backslashes stay
data = b"\x00\x01ABC"       # bytes
name = "ROSLIN"
msg = f"Hello, {name}!"     # 'Hello, ROSLIN!'
```

### Escape sequences

In a string or bytes literal without the `r` prefix, a backslash starts an escape sequence:

| Sequence | Meaning |
|---|---|
| `\` followed by a line end | The backslash and the line end are ignored |
| `\\` | A backslash |
| `\'` | A single quote |
| `\"` | A double quote |
| `\a` | Bell, code 7 |
| `\b` | Backspace, code 8 |
| `\f` | Form feed, code 12 |
| `\n` | Line feed, code 10 |
| `\r` | Carriage return, code 13 |
| `\t` | Tab, code 9 |
| `\v` | Vertical tab, code 11 |
| `\ooo` | The character with the octal code `ooo`, one to three digits |
| `\xhh` | The character with the hexadecimal code `hh`, exactly two digits |
| `\N{name}` | The Unicode character with that name, such as `\N{POUND SIGN}`. Strings only. |
| `\uxxxx` | The character with the 16-bit hexadecimal code `xxxx`. Strings only. |
| `\Uxxxxxxxx` | The character with the 32-bit hexadecimal code `xxxxxxxx`. Strings only. |

In a bytes literal, `\ooo` and `\xhh` give a byte value. A backslash followed by any other character is kept unchanged, and Python issues a `SyntaxWarning` such as `"\d" is an invalid escape sequence`. Use a raw string, or `\\`, for a literal backslash.

```python
print("Tab\tand\nnewline")
print("\N{GREEK SMALL LETTER PI} = 3.14159")
print("\xa3" == "\N{POUND SIGN}")     # True
```

### Implicit concatenation

String literals written next to each other, separated only by spaces or line ends, are joined into one literal. This works inside brackets over several lines:

```python
message = ("This is a long message "
           "that is written on "
           "three lines.")
```

Bytes literals can be joined with bytes literals only. An f-string can be joined with ordinary strings.

### Bytes literals

A bytes literal has the prefix `b`. It may contain only ASCII characters, codes 0 to 127, and any other byte must be written with an escape sequence. Its value is an immutable `bytes` object. [Bytes and buffers](../library/05-bytes-and-buffers.md) describes the type.

```python
header = b"GIF89a"
crlf = b"\r\n"
```

### Formatted string literals

A formatted string literal, or f-string, has the prefix `f`. Each part in braces, a **replacement field**, contains an expression that is evaluated when the f-string is evaluated. Its value is converted to text, which replaces the field.

```
f"text {expression[=][!conversion][:format_spec]} text"
```

| Part | Meaning |
|---|---|
| `expression` | Any Python expression. It can use quotes of the same kind as the f-string. |
| `=` | Replaces the field with the expression's text, an `=` sign and the value |
| `!r`, `!s`, `!a` | Converts the value with `repr()`, `str()` or `ascii()` before formatting |
| `:format_spec` | The format, in the [format specification language](../library/04-strings.md#format-specifications). It can itself contain replacement fields. |

`{{` and `}}` produce literal braces.

```python
width = 8
pi = 3.14159265
print(f"{pi:.3f}")             # 3.142
print(f"[{pi:{width}.2f}]")    # [    3.14]
print(f"{pi=:.2f}")            # pi=3.14
print(f"{'quote'!r}")          # 'quote'
print(f"{{braces}}")           # {braces}
```

An f-string can span lines when it uses triple quotes, and its expressions can span lines inside their brackets.

### Template string literals

A template string literal, or t-string, has the prefix `t`. It is written like an f-string, but its value is not a string. It is a `string.templatelib.Template` object, which keeps the literal parts and the evaluated fields separate. A function can then process the parts, for example to escape the values before it joins them.

```python
from string.templatelib import Template, Interpolation

name = "<b>Ann</b>"
t = t"Hello {name}"
print(type(t).__name__)          # Template
print(t.strings)                 # ('Hello ', '')
print(t.interpolations[0].value) # <b>Ann</b>

def html(template):
    out = []
    for part in template:
        if isinstance(part, Interpolation):
            out.append(str(part.value).replace("<", "&lt;"))
        else:
            out.append(part)
    return "".join(out)

print(html(t))                   # Hello &lt;b>Ann&lt;/b>
```

A t-string cannot be joined to an ordinary string by implicit concatenation.

### Integer literals

An integer literal is written in one of four bases:

| Form | Base | Example |
|---|---|---|
| Digits, not starting with 0 unless all are 0 | 10 | `255` |
| `0b` or `0B` followed by binary digits | 2 | `0b11111111` |
| `0o` or `0O` followed by octal digits | 8 | `0o377` |
| `0x` or `0X` followed by hexadecimal digits | 16 | `0xFF` |

A single underscore may separate digits, for readability, as in `1_000_000` and `0xFFFF_FFFF`. The size of an integer is limited only by memory. A decimal literal with a leading zero, such as `0777`, is an error: `leading zeros in decimal integer literals are not permitted`.

The RISC OS notation `&FF` is not Python. Write `0xFF`.

### Floating-point literals

A floating-point literal has a decimal point, an exponent, or both:

```python
3.14    10.    .001    1e100    3.14e-10    0e0    1_000.5
```

The exponent is `e` or `E`, an optional sign, and decimal digits. Its value is a `float`, a 64-bit IEEE 754 number. [Numbers](../library/03-numbers.md) describes the type.

### Imaginary literals

A number followed by `j` or `J` is an imaginary literal. Its value is a `complex` number with a real part of 0.

```python
z = 3 + 4j
print(abs(z))    # 5.0
```

## Operators and delimiters

### Operators

These tokens are operators:

```
+       -       *       **      /       //      %       @
<<      >>      &       |       ^       ~       :=
<       >       <=      >=      ==      !=
```

[Expressions](03-expressions.md) gives the meaning of each, and its [precedence table](03-expressions.md#operator-precedence) shows how they combine.

### Delimiters

These tokens are delimiters:

```
(       )       [       ]       {       }
,       :       !       .       ;       @       =
->      +=      -=      *=      /=      //=     %=
@=      &=      |=      ^=      >>=     <<=     **=
```

A full stop is also part of a floating-point literal, and `...` is the `Ellipsis` literal. The characters `$` and `?`, and a backquote, cannot appear outside strings and comments.

### Whitespace between tokens

Spaces, tabs and form feeds separate tokens. They are needed only where two tokens would otherwise join into one. For example, `if x` needs the space but `x+1` does not.

## See also

- [Expressions](03-expressions.md)
- [Simple statements](04-simple-statements.md)
- [Keywords and tokens](../appendix/04-keywords-and-tokens.md)
- [Character set](../appendix/05-character-set.md)
