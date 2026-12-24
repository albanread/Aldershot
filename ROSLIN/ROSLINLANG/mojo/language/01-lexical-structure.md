# Lexical structure

This chapter describes how the compiler reads a Mojo source file: its characters, its lines, its comments, its names, its reserved words and its literals. Later chapters build on these pieces. The [types and values](02-types-and-values.md) chapter describes what each literal becomes, and [expressions and operators](04-expressions-and-operators.md) lists the operators with their precedence.

## Source files

A Mojo source file is a text file whose Linux name ends `.mojo`. In RISC OS terms it is `Name/mojo`, and ROSLIN gives it the file type &A6E, which is called `Mojo`. A file named the RISC OS way, `mojo.Name` or a file of type &A6E without the extension, can be compiled with [`*Mojo`](../guide/02-the-mojo-command.md), which passes the compiler a copy with the correct name.

The compiler reads the file as UTF-8. These rules apply to the bytes of the file:

- The file must not start with a byte-order mark (the bytes &EF &BB &BF). The compiler rejects such a file with `unexpected character` at line 1, column 1.
- Lines end with a line feed (10). A carriage return (13) before the line feed is accepted.
- Characters outside ASCII may appear in comments, in string literals and in docstrings. Names should keep to ASCII letters, digits and the underscore.

One source file is one module. Its name, without `.mojo`, is the name that other files import it by. See [modules and packages](10-modules-and-packages.md).

## Lines and indentation

Mojo groups statements by indentation, as Python does. A statement that opens a block ends with a colon (`:`), and the lines of the block are indented further than that statement. The block ends at the first line that is indented no further than the statement that opened it.

```mojo
def main():
    var total = 0
    for i in range(1, 11):
        if i % 2 == 0:
            total += i
    print(total)
```

These rules govern lines:

- Use four spaces for each level. The standard library and the riscos package both do. Tabs are accepted, but every line of one block must have the same indentation.
- A blank line, or a line that contains only a comment, does not end a block.
- A line may be continued in two ways. Inside parentheses `()`, square brackets `[]` or braces `{}`, a line break does not end the statement. A backslash (`\`) as the last character of a line joins it to the next line.
- A semicolon (`;`) separates two short statements on one line.
- A block that has nothing to do contains the statement [`pass`](05-statements.md#pass).

```mojo
def main():
    var area = (1280 * 960
                + 640 * 480)
    var long_name = "first part " + \
        "second part"
    var a = 1; var b = 2
    print(area, long_name, a + b)
```

## Comments

A comment starts with `#` and runs to the end of the line. The compiler ignores it. A `#` inside a string literal is part of the string, not a comment.

```mojo
# The width of the screen in OS units
comptime WIDTH = 1280    # mode 28 is 640 pixels across, two OS units each
```

## Docstrings

A docstring is a string literal that is the first statement of a module, a function, a struct, a trait or a field. It documents the thing it belongs to. The compiler keeps docstrings for its `mojo doc` command and the language server, which shows them in [!Code](../guide/03-code-ide.md). Docstrings are usually written with triple double quotes.

```mojo
"""Shapes: graphics as BBC BASIC draws them, from Mojo."""


def area(width: Int, height: Int) -> Int:
    """The area of a rectangle, in square OS units."""
    return width * height
```

The riscos package documents every function and field this way, and each docstring names the SWI that the function calls.

## Names

A name (an identifier) names a variable, a function, a struct, a trait, a field, a module or a parameter. These rules apply to names:

- A name starts with a letter or an underscore, and continues with letters, digits and underscores.
- Upper and lower case are different, so `total`, `Total` and `TOTAL` are three names.
- A reserved word cannot be a name. The table in the next section lists them.
- A name that starts with one underscore is private by convention. The standard library and the riscos package use such names for helpers that a program should not call, for example `riscos.desktop._w`. The compiler does not enforce this.
- A name that starts and ends with two underscores names a special method, such as `__init__` or `__add__`. The [structs and traits](07-structs-and-traits.md#special-methods) chapter lists them.

The standard library and the riscos package follow these conventions:

| Kind of name | Style | Examples |
|---|---|---|
| Variable, function, method, module | lower case with underscores | `read_dir`, `monotonic_time`, `riscos.colour_trans` |
| Struct, trait | capitalised words | `SpriteArea`, `WimpApp`, `List` |
| Compile-time constant | upper case with underscores | `TYPE_TEXT`, `OS_File`, `MAX_ITER` |

A constant that holds a SWI number is named after the SWI, as in `comptime OS_File = 0x08`.

## Reserved words

The words in this table have a special meaning in the language and cannot be used as names. The [keyword table](../appendix/04-keyword-table.md) gives each word's chapter.

| Group | Words |
|---|---|
| Declarations | `def`, `struct`, `trait`, `comptime`, `var`, `let` |
| Control flow | `if`, `elif`, `else`, `for`, `while`, `in`, `break`, `continue`, `pass`, `return` |
| Errors | `raise`, `try`, `except`, `finally`, `assert` |
| Modules and context | `from`, `import`, `as`, `with` |
| Operators | `and`, `or`, `not`, `is`, `lambda` |
| References | `ref` |
| Values | `True`, `False`, `None` |
| Kept from older Mojo | `fn`, `alias` |
| Reserved without a use on ROSLIN | `async`, `await`, `class`, `match`, `case`, `del`, `global`, `nonlocal`, `yield` |

Some words have a meaning only in one place, and are ordinary names elsewhere. A program may use them as variable names, as `riscos.files` does with `out`:

| Word | Its meaning, where it has one |
|---|---|
| `mut`, `out`, `deinit`, `imm`, `read` | [Argument conventions](06-functions.md#argument-conventions), before an argument's name |
| `raises` | After a function's argument list: see [errors](09-errors.md#raises) |
| `capturing`, `thin` | [Function effects](06-functions.md#function-effects), after an argument list |

Three words remain from older forms of the language:

- `fn` remains reserved, but does not define a function. The compiler stops with `'fn' has been removed; use 'def' instead`. Because it is reserved, `var fn = ...` is also an error.
- `alias` still declares a compile-time constant, with the warning `'alias' is deprecated; use 'comptime'`.
- `read` still works as an argument convention, with the warning `'read' is deprecated; use 'imm'`.

`class` belongs to this compiler's support for COM on Windows, where `class A(ISomeInterface):` declares a COM class. It has no use in a ROSLIN program. The other words in the last row of the first table are reserved so that the Python statements they start are reported as errors. See [statements that are not in this language](05-statements.md#statements-that-are-not-in-this-language).

`Self` names the struct being defined, inside a struct or trait, and cannot be used elsewhere. `self` is not reserved, but by convention it is always the name of a method's first argument. See [structs and traits](07-structs-and-traits.md).

A name in backquotes is a name even when it is a reserved word. For example, ``var `def` = 3`` declares a variable called `def`. This is rarely needed.

## Literals

A literal writes a value directly in the source.

### Integer literals

An integer literal is a sequence of digits. A prefix chooses another base:

| Form | Base | Example | Value |
|---|---|---|---|
| digits | 10 | `255` | 255 |
| `0x` or `0X`, then hexadecimal digits | 16 | `0xFF` | 255 |
| `0o` or `0O`, then octal digits | 8 | `0o377` | 255 |
| `0b` or `0B`, then binary digits | 2 | `0b11111111` | 255 |

An underscore may separate digits for readability: `1_000_000` is one million. The hexadecimal digits may be written in either case.

RISC OS writes hexadecimal numbers with `&` in front, as in `&A6E`. Mojo does not, so write `0xA6E` in a program. The [`riscos.text.hex`](../riscos/10-workers-text-and-maths.md#hex) function writes a number the RISC OS way, and [`riscos.text.to_int`](../riscos/10-workers-text-and-maths.md#to_int) reads one.

An integer literal has the type `IntLiteral` while the program is compiled. Its value is exact, however large. It becomes an `Int`, an `Int32`, a `UInt8` or another integer type when it is used, and the compiler reports a literal that does not fit the type it becomes. See [integer literals and their types](02-types-and-values.md#literal-types).

### Floating-point literals

A floating-point literal has a decimal point, an exponent, or both: `2.0`, `.5`, `1.5e3`, `6.02E23`, `1e-6`. It has the type `FloatLiteral` while the program is compiled, and becomes a `Float64` by default.

### String literals

A string literal is text between quotes. These forms exist:

| Form | Example | Notes |
|---|---|---|
| Double quotes | `"Hello"` | The usual form |
| Single quotes | `'Hello'` | The same as double quotes. Useful for text that contains `"` |
| Triple double quotes | `"""Many lines"""` | May run over several lines. Used for docstrings |
| Triple single quotes | `'''Many lines'''` | The same as triple double quotes |
| Raw | `r"C:\path"` | Backslashes are not escapes |
| Template | `t"x is {x}"` | Contains the values of expressions in braces. See [template strings](#template-strings) |

Two string literals side by side, with only spaces or line breaks between them, are joined into one. This lets a long string be written over several lines inside parentheses, as the Declaritive examples do with their window specifications:

```mojo
comptime SPEC = (
    "{'type':'window','title':'Hello',"
    "'body':{'type':'text','text':'Hi'}}"
)
```

A string literal has the type `StringLiteral` while the program is compiled. It becomes a `String` or a `StaticString` where one is required. See [strings](02-types-and-values.md#strings) and the [strings chapter](../library/03-strings.md).

### Escape sequences

Inside a string literal that is not raw, a backslash starts an escape sequence:

| Escape | Character |
|---|---|
| `\n` | Line feed (10) |
| `\r` | Carriage return (13) |
| `\t` | Tab (9) |
| `\0` | The zero byte (0) |
| `\\` | A backslash |
| `\'` | A single quote |
| `\"` | A double quote |
| `\xHH` | The character with the hexadecimal code HH |
| `\uHHHH` | The Unicode character with the hexadecimal code HHHH |

RISC OS text output needs a carriage return as well as a line feed at the end of a line when it is sent through the VDU drivers. The riscos examples write `"\r\n"` when they call `os.write0`. The `print` function writes only `\n`, which a task window shows as a new line.

### Template strings

A template string starts with `t` before the opening quote. Each part between braces is an expression, and its value is written into the string when the template is converted to a `String`:

```mojo
def main():
    var width = 640
    var height = 480
    var s = String(t"The screen is {width} by {height} pixels")
    print(s)
```

The `f"..."` form of Python is not part of this language. The compiler reports it as an error. Use a template string, [`String.format`](../library/03-strings.md#stringformat) or `print` with several arguments.

### Collection literals

Square brackets make a list literal, and braces make a dictionary or set literal. These are described with their types in the [collections chapter](../library/04-collections.md#list-literals).

```mojo
def main() raises:
    var primes: List[Int] = [2, 3, 5, 7]
    var ages: Dict[String, Int] = {"Ada": 36, "Alan": 41}
    print(len(primes), ages["Ada"])
```

## Operators and delimiters

These character sequences are operators or delimiters. Their meanings and precedence are in [expressions and operators](04-expressions-and-operators.md).

| Kind | Tokens |
|---|---|
| Arithmetic | `+` `-` `*` `/` `//` `%` `**` `@` |
| Bitwise | `&` `\|` `^` `~` `<<` `>>` |
| Comparison | `==` `!=` `<` `<=` `>` `>=` |
| Assignment | `=` `+=` `-=` `*=` `/=` `//=` `%=` `**=` `&=` `\|=` `^=` `<<=` `>>=` `:=` |
| Ownership | `^` after a name (transfer) |
| Delimiters | `(` `)` `[` `]` `{` `}` `,` `:` `.` `;` `->` `@` (decorator) |

The caret (`^`) has two meanings. Between two values it is the bitwise exclusive or. After a name, with nothing following, it moves the value out of the name. See [transfer](08-ownership-and-lifetimes.md#transfer).

## See also

- [Types and values](02-types-and-values.md)
- [Variables and constants](03-variables-and-constants.md)
- [Keyword table](../appendix/04-keyword-table.md)
- [Character set](../appendix/05-character-set.md)
