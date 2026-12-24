# Strings

A string, of type `str`, is an immutable sequence of Unicode characters. This chapter describes the `str` constructor, every string method, the format specification language, and printf-style formatting. String literals are described in [Lexical structure](../language/01-lexical-structure.md#string-literals).

## The str type

### str

```python
str(object="")
str(object=b"", encoding="utf-8", errors="strict")
```

With one argument, returns the text form of the object, from its `__str__` method, or from `__repr__` if it has none. With `encoding` or `errors`, the object must be a bytes-like object, and is decoded as `bytes.decode()` does.

```python
print(str(42), str(3.5), str([1, 2]), str(b"caf\xc3\xa9", "utf-8"))   # 42 3.5 [1, 2] café
```

Errors: `UnicodeDecodeError` for bytes that are not valid in the encoding, unless `errors` specifies otherwise.

See also: [repr](01-built-in-functions.md#repr), [bytes.decode](05-bytes-and-buffers.md#bytesdecode).

### Operations on strings

Strings support every operation of an immutable sequence:

| Operation | Result |
|---|---|
| `s[i]` | The character at index `i`, as a string of length 1 |
| `s[i:j:k]` | A slice |
| `len(s)` | The number of characters |
| `s + t` | The two strings joined |
| `s * n` | `s` repeated `n` times |
| `x in s` | Whether `x` is a substring of `s` |
| `for c in s` | Each character in turn |
| `s == t`, `s < t` | Comparison, character by character, by code point |
| `s % values` | [printf-style formatting](#printf-style-formatting) |

Because strings are immutable, every method that seems to change a string returns a new one.

```python
s = "Hello"
print(s[1:4], s * 2, "ell" in s, s < "World")   # ell HelloHello True True
```

To build a long string from many parts, collect the parts in a list and join them once with `"".join(parts)`.

## Changing case

#### str.capitalize

```python
str.capitalize()
```

Returns a copy with its first character in title case and the rest in lower case.

```python
print("hELLO world".capitalize())    # Hello world
```

#### str.casefold

```python
str.casefold()
```

Returns a case-folded copy, for comparisons that ignore case. It is stronger than `lower()`. For example, German `ß` becomes `ss`.

```python
print("Straße".casefold() == "STRASSE".casefold())    # True
```

#### str.lower

```python
str.lower()
```

Returns a copy with every cased character in lower case.

```python
print("RISC OS".lower())    # risc os
```

#### str.upper

```python
str.upper()
```

Returns a copy with every cased character in upper case.

```python
print("python".upper())     # PYTHON
```

#### str.swapcase

```python
str.swapcase()
```

Returns a copy with upper case changed to lower and lower to upper.

```python
print("Hello".swapcase())   # hELLO
```

#### str.title

```python
str.title()
```

Returns a copy in which each word starts with a capital and continues in lower case. A word is any run of letters, so an apostrophe starts a new word.

```python
print("the game pane".title(), "they're".title())    # The Game Pane They'Re
```

See also: [string.capwords](15-text-modules.md#stringcapwords).

## Searching

#### str.count

```python
str.count(sub[, start[, end]])
```

Returns the number of non-overlapping times `sub` occurs in the string, or in the slice `[start:end]`.

```python
print("banana".count("a"), "banana".count("ana"))    # 3 1
```

#### str.find

```python
str.find(sub[, start[, end]])
```

Returns the lowest index at which `sub` is found, within the slice `[start:end]` if given, or `-1` if it is not found.

```python
print("hello".find("l"), "hello".find("z"))    # 2 -1
```

See also: [str.index](#strindex), [in](../language/03-expressions.md#membership-tests).

#### str.rfind

```python
str.rfind(sub[, start[, end]])
```

As `find()`, but returns the highest index.

```python
print("/home/notes.txt".rfind("/"))     # 5
```

#### str.index

```python
str.index(sub[, start[, end]])
```

As `find()`, but raises `ValueError: substring not found` when `sub` is not found.

```python
print("a=b".index("="))      # 1
```

#### str.rindex

```python
str.rindex(sub[, start[, end]])
```

As `rfind()`, but raises `ValueError` when `sub` is not found.

#### str.startswith

```python
str.startswith(prefix[, start[, end]])
```

Returns `True` if the string starts with `prefix`. `prefix` can be a tuple of strings to try.

```python
print("hello.py".startswith(("hell", "help")))    # True
```

#### str.endswith

```python
str.endswith(suffix[, start[, end]])
```

Returns `True` if the string ends with `suffix`. `suffix` can be a tuple.

```python
print("game,a73".endswith((",a73", ".py")))    # True
```

## Testing characters

Each of these methods returns `True` if the string is not empty and every character passes the test, and `False` otherwise. `isascii()` is the exception, because it is `True` for an empty string.

#### str.isalnum

True if every character is a letter or a digit. For example, `"abc123".isalnum()` is `True`.

```python
print("abc123".isalnum(), "abc 123".isalnum())    # True False
```

#### str.isalpha

True if every character is a letter, in any script.

```python
print("größe".isalpha())     # True
```

#### str.isascii

True if every character is in ASCII, codes 0 to 127, or the string is empty.

```python
print("abc".isascii(), "£".isascii())    # True False
```

#### str.isdecimal

True if every character is a decimal digit, such as `0` to `9`, that `int()` accepts.

```python
print("123".isdecimal(), "½".isdecimal())    # True False
```

#### str.isdigit

True if every character is a digit, including superscripts such as `²`.

```python
print("²".isdigit(), "²".isdecimal())    # True False
```

#### str.isnumeric

True if every character has a numeric value, including fractions such as `½` and Roman numerals.

```python
print("½".isnumeric())     # True
```

#### str.isidentifier

True if the string is a valid name in Python. Keywords count as valid, so test for them with `keyword.iskeyword()`.

```python
print("total_2".isidentifier(), "2total".isidentifier())    # True False
```

#### str.islower

True if every cased character is in lower case, and there is at least one.

```python
print("abc1".islower(), "Abc".islower())    # True False
```

#### str.isupper

True if every cased character is in upper case, and there is at least one.

```python
print("ABC1".isupper())    # True
```

#### str.isprintable

True if every character is printable, or the string is empty. Line ends and tabs are not printable.

```python
print("abc".isprintable(), "a\tb".isprintable())   # True False
```

#### str.isspace

True if every character is whitespace: spaces, tabs, line ends and the Unicode spaces.

```python
print(" \t\n".isspace())    # True
```

#### str.istitle

True if the string is in title case, in which each word starts with a capital followed by lower case.

```python
print("Game Pane".istitle(), "Game pane".istitle())   # True False
```

## Splitting and joining

#### str.split

```python
str.split(sep=None, maxsplit=-1)
```

Returns a list of the parts of the string, split at each `sep`. Without `sep`, it splits at runs of whitespace and drops empty parts and whitespace at the ends. With `sep`, it keeps empty parts. `maxsplit` limits the number of splits, and `-1` means no limit.

```python
print("a  b c".split())               # ['a', 'b', 'c']
print("a,,b".split(","))              # ['a', '', 'b']
print("k=v=w".split("=", 1))          # ['k', 'v=w']
```

Errors: `ValueError: empty separator`.

#### str.rsplit

```python
str.rsplit(sep=None, maxsplit=-1)
```

As `split()`, but with `maxsplit` the splits are made from the right.

```python
print("/home/a/b.txt".rsplit("/", 1))    # ['/home/a', 'b.txt']
```

#### str.splitlines

```python
str.splitlines(keepends=False)
```

Returns a list of the lines of the string, split at every kind of line end: `\n`, `\r`, `\r\n` and the Unicode line separators. With `keepends=True`, the line ends are kept in the lines.

```python
print("one\r\ntwo\nthree".splitlines())    # ['one', 'two', 'three']
```

#### str.partition

```python
str.partition(sep)
```

Splits the string at the first `sep`, and returns a tuple of three strings: the part before, `sep`, and the part after. If `sep` is not found, returns the whole string and two empty strings.

```python
print("key=value".partition("="))    # ('key', '=', 'value')
print("plain".partition("="))        # ('plain', '', '')
```

#### str.rpartition

```python
str.rpartition(sep)
```

As `partition()`, but splits at the last `sep`. If `sep` is not found, returns two empty strings and the whole string.

```python
print("notes.backup.txt".rpartition("."))    # ('notes.backup', '.', 'txt')
```

#### str.join

```python
str.join(iterable)
```

Returns the strings of the iterable joined, with the string itself between each pair.

```python
print(", ".join(["a", "b", "c"]))     # a, b, c
print("".join(str(n) for n in range(5)))    # 01234
```

Errors: `TypeError: sequence item 0: expected str instance, int found` when an item is not a string.

## Trimming and padding

#### str.strip

```python
str.strip(chars=None)
```

Returns a copy with the characters in `chars` removed from both ends. Without `chars`, removes whitespace. `chars` is a set of characters, not a prefix or suffix.

```python
print("  text \n".strip(), "xxhixx".strip("x"))    # text hi
```

#### str.lstrip

```python
str.lstrip(chars=None)
```

As `strip()`, at the start only.

```python
print("007".lstrip("0"))    # 7
```

#### str.rstrip

```python
str.rstrip(chars=None)
```

As `strip()`, at the end only. `line.rstrip("\n")` removes a line end.

```python
print(repr("line\n".rstrip()))    # 'line'
```

#### str.removeprefix

```python
str.removeprefix(prefix)
```

Returns a copy without `prefix` at the start, or the string unchanged if it does not start with it.

```python
print("file_a73".removeprefix("file_"))    # a73
```

#### str.removesuffix

```python
str.removesuffix(suffix)
```

Returns a copy without `suffix` at the end, or the string unchanged.

```python
print("hello,a73".removesuffix(",a73"))    # hello
```

#### str.center

```python
str.center(width, fillchar=" ")
```

Returns the string centred in a field of `width` characters, padded with `fillchar`.

```python
print("[" + "hi".center(6, "*") + "]")    # [**hi**]
```

#### str.ljust

```python
str.ljust(width, fillchar=" ")
```

Returns the string at the left of a field of `width` characters.

```python
print("name".ljust(8) + "|")    # name    |
```

#### str.rjust

```python
str.rjust(width, fillchar=" ")
```

Returns the string at the right of a field of `width` characters.

```python
print("42".rjust(5, "."))    # ...42
```

#### str.zfill

```python
str.zfill(width)
```

Returns the string padded on the left with zeros to `width` characters. A leading sign stays in front.

```python
print("42".zfill(5), "-42".zfill(5))    # 00042 -0042
```

#### str.expandtabs

```python
str.expandtabs(tabsize=8)
```

Returns a copy in which each tab is replaced by spaces up to the next column that is a multiple of `tabsize`.

```python
print("a\tb".expandtabs(4))    # a   b
```

## Replacing and translating

#### str.replace

```python
str.replace(old, new, /, count=-1)
```

Returns a copy in which each occurrence of `old` is replaced by `new`. `count` limits the number of replacements, and `-1` means all.

```python
print("a-b-c".replace("-", "+"), "a-b-c".replace("-", "", count=1))    # a+b+c ab-c
```

#### str.maketrans

```python
str.maketrans(mapping)
str.maketrans(from, to)
str.maketrans(from, to, delete)
```

A static method. Creates a translation table for `translate()`. With one argument, the argument is a dictionary from characters or code points to strings, code points or `None`. With two strings of equal length, it maps each character of `from` to the one in the same place in `to`. A third string lists characters to delete.

```python
table = str.maketrans("abc", "xyz", "!")
print("aabbcc!".translate(table))    # xxyyzz
```

#### str.translate

```python
str.translate(table)
```

Returns a copy in which each character is replaced through `table`, a mapping from code points to strings, code points or `None` (delete). Characters not in the table are kept.

```python
print("hello".translate({ord("l"): "L", ord("o"): None}))    # heLL
```

#### str.encode

```python
str.encode(encoding="utf-8", errors="strict")
```

Returns the string encoded as `bytes`. `errors` is one of `"strict"` (raise `UnicodeEncodeError`), `"ignore"`, `"replace"` (substitute `?`), `"xmlcharrefreplace"`, `"backslashreplace"` or `"namereplace"`.

```python
print("café".encode(), "café".encode("latin-1"), "π".encode("ascii", "replace"))
# b'caf\xc3\xa9' b'caf\xe9' b'?'
```

Errors: `UnicodeEncodeError: 'ascii' codec can't encode character 'π' in position 0: ordinal not in range(128)`. `LookupError: unknown encoding: X`.

See also: [bytes.decode](05-bytes-and-buffers.md#bytesdecode), [Character set](../appendix/05-character-set.md).

## Formatting

#### str.format

```python
str.format(*args, **kwargs)
```

Returns a copy of the string in which each replacement field in braces is replaced by an argument. A field is written `{name!conversion:spec}`, where every part is optional:

| Part | Meaning |
|---|---|
| `name` | A position (`0`, `1`), a keyword, or nothing for the next position. It can be followed by `.attribute` or `[index]`. |
| `!r`, `!s`, `!a` | Convert with `repr()`, `str()` or `ascii()` first |
| `:spec` | A [format specification](#format-specifications) |

`{{` and `}}` produce literal braces.

```python
print("{} + {} = {}".format(2, 3, 5))
print("{0}{1}{0}".format("ab", "-"))           # ab-ab
print("{name:>8}|".format(name="right"))       # '   right|'
print("{p.real}".format(p=3 + 4j))             # 3.0
```

Errors: `IndexError: Replacement index 1 out of range for positional args tuple`. `KeyError` for a missing keyword.

See also: [Formatted string literals](../language/01-lexical-structure.md#formatted-string-literals).

#### str.format_map

```python
str.format_map(mapping)
```

As `format(**mapping)`, but uses the mapping directly, so that a mapping with `__missing__` can supply missing names.

```python
class Default(dict):
    def __missing__(self, key):
        return "?"
print("{a} and {b}".format_map(Default(a=1)))    # 1 and ?
```

### Format specifications

A format specification controls how a value is converted to text, in f-strings, `str.format()` and `format()`. For numbers and strings it has this form, in which every part is optional:

```
[[fill]align][sign]["z"]["#"]["0"][width][grouping]["." precision][type]
```

| Part | Values | Meaning |
|---|---|---|
| `fill` | Any character | The padding character, used with `align` |
| `align` | `<`, `>`, `^`, `=` | Left, right, centre; `=` pads after the sign |
| `sign` | `+`, `-`, space | Show a sign for every number, for negatives only, or a space for positives |
| `z` | | Shows negative zero as `0` after rounding |
| `#` | | Adds the prefix `0b`, `0o` or `0x`, or always shows the decimal point |
| `0` | | Pads numbers with zeros after the sign |
| `width` | A number | The minimum width of the field |
| `grouping` | `,` or `_` | Separates thousands, or groups of four hexadecimal digits with `_` |
| `.precision` | A number | Digits after the point for `f` and `e`, significant digits for `g`, or the maximum length of a string |
| `type` | A letter | The presentation, below |

| Type | For | Presentation |
|---|---|---|
| `s` | Strings | The string. The default for strings. |
| `d` | Integers | Decimal. The default for integers. |
| `b`, `o`, `x`, `X` | Integers | Binary, octal, hexadecimal in lower or upper case |
| `c` | Integers | The character with that code point |
| `n` | Numbers | As `d` or `g`, with the locale's separators |
| `e`, `E` | Numbers | Scientific notation, `1.5e+03` |
| `f`, `F` | Numbers | Fixed point, with 6 digits after the point by default |
| `g`, `G` | Numbers | Fixed or scientific, whichever is shorter. The default for floats is like `g`, with as many digits as needed. |
| `%` | Numbers | Multiplied by 100, in fixed point, with `%` after |

Numbers align right and strings left by default.

```python
print(f"[{'left':<8}][{'right':>8}][{'mid':^8}]")
print(f"[{42:+d}][{42:06d}][{-42:=6d}][{1234567:,}]")
print(f"[{3.14159:.2f}][{1e6:.3e}][{0.000123:g}][{0.25:.0%}]")
print(f"[{255:#x}][{255:#010b}][{65:c}][{'truncate':.3}]")
```

```
[left    ][   right][  mid   ]
[+42][000042][-   42][1,234,567]
[3.14][1.000e+06][0.000123][25%]
[0xff][0b11111111][A][tru]
```

Other types define their own specifications. `datetime` objects, for example, accept `strftime()` codes, as in `f"{now:%H:%M}"`.

## printf-style formatting

### printf-style formatting

```python
format_string % values
```

The `%` operator on a string is an older way to format that is still widely used, for example by the `logging` module. Each conversion in the string starts with `%` and ends with a type letter. `values` is a single value, a tuple of values, or a mapping when the conversions name keys as `%(name)s`.

| Conversion | Meaning |
|---|---|
| `%s`, `%r`, `%a` | `str()`, `repr()`, `ascii()` of the value |
| `%d`, `%i`, `%u` | A decimal integer |
| `%o`, `%x`, `%X` | Octal, hexadecimal |
| `%e`, `%E`, `%f`, `%F`, `%g`, `%G` | Floating point, as in format specifications |
| `%c` | A character, from a string or a code point |
| `%%` | A literal `%` |

Between `%` and the letter, flags (`-` left, `+` sign, space, `0` zeros, `#` alternate form), a width and a precision may appear, as `%-8s` or `%08.3f`.

```python
print("%s has %d items" % ("cart", 3))
print("%-6s|%6.2f|" % ("tea", 2.5))           # tea   |  2.50|
print("%(name)s is %(age)d" % {"name": "Ann", "age": 31})
```

Errors: `TypeError: not all arguments converted during string formatting`, `TypeError: not enough arguments for format string`.

## See also

- [Text processing modules](15-text-modules.md)
- [Bytes and buffers](05-bytes-and-buffers.md)
- [Character set](../appendix/05-character-set.md)
