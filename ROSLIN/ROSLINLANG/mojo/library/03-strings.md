# Strings

Mojo's text types hold Unicode text encoded as UTF-8. This chapter describes `String`, the owned string type; `StringSlice` and `StaticString`, which are views of text held elsewhere; `Codepoint`, one character; and the ways to format text. RISC OS strings in memory, which are terminated by a control character, are converted by the riscos package. See [riscos.swi strings](../riscos/02-swi.md#memory-and-strings).

## The string types

| Type | Owns its text | Can change | Typical source |
|---|---|---|---|
| `String` | Yes | Yes | `String("...")`, `String(n)`, joining, reading a file |
| `StringSlice` | No, it views another string | No | `s.strip()`, `s.split(",")`, `s[byte=0:5]` |
| `StaticString` | No, the text lasts for the whole program | No | A string literal; struct and function parameters |
| `StringLiteral` | Compile-time only | No | `"..."` in the source |
| `Codepoint` | One character | No | `s.codepoints()`, `Codepoint.ord("A")` |

`StringSlice` is the general view type, also called `StringSpan`, and `StaticString` is a `StringSlice` whose text is static. A view is valid only while the string it views exists, and the compiler prevents a view from outliving its string. To keep the text, make a `String` from it, as in `String(s.strip())`.

Most methods below exist on `String` and on `StringSlice`. Methods that return text return a view where they can, as `strip` and `split` do, and a new `String` where the text changes, as `upper` and `replace` do.

## Lengths

A string has three lengths, and `len(s)` is not defined because it would be ambiguous.

| Length | Method | `"café"` gives |
|---|---|---|
| Bytes of UTF-8 | `s.byte_length()` | 5 |
| Unicode characters (code points) | `s.count_codepoints()` | 4 |
| Characters as the reader sees them (grapheme clusters) | `s.count_graphemes()` | 4 |

RISC OS works in bytes, so a buffer's size, a block's offset and the room for an icon's text are all byte counts. Use `byte_length` for them.

## Making strings

### String

```
String()
String(literal)
String(value)
String(value1, value2, ..., sep="", end="")
String(t"template {expr}")
String(*, capacity: Int)
String(*, from_utf8: Span[Byte]) raises
String(*, from_utf8_lossy: Span[Byte])
String(*, unsafe_from_utf8: Span[Byte])
String(*, unsafe_from_utf8_ptr: pointer)
```

| Form | Makes |
|---|---|
| `String()` | An empty string |
| `String("text")` | A string from a literal, without copying it until it is changed |
| `String(value)` | The text of any `Writable` value: `String(42)` is `"42"`, `String(2.5)` is `"2.5"` |
| `String(a, b, ..., sep=", ")` | The text of several values, with `sep` between them and `end` after |
| `String(t"...")` | The text of a [template string](../language/01-lexical-structure.md#template-strings) |
| `String(capacity=n)` | An empty string with room for `n` bytes |
| `String(from_utf8=bytes)` | A string from bytes, raising an error if they are not valid UTF-8 |
| `String(from_utf8_lossy=bytes)` | A string from bytes, with invalid sequences replaced by U+FFFD |
| `String(unsafe_from_utf8=bytes)` | A string from bytes, which must already be valid UTF-8 |
| `String(unsafe_from_utf8_ptr=p)` | A string from a C string: the bytes at `p` up to a zero byte |

The riscos package builds strings from memory with `String(unsafe_from_utf8=Span[Byte, MutUntrackedOrigin](unsafe_ptr=p, length=n))`. Its [`get_string`](../riscos/02-swi.md#get_string) and [`string_at`](../riscos/02-swi.md#string_at) do this for a program.

```mojo
def main():
    var a = String("Hello")
    var b = String(42)
    var c = String("x=", 3, " y=", 4.5)
    var d = String(1, 2, 3, sep=", ")
    var width = 640
    var e = String(t"width {width}")
    print(a, b, c, d, e)
```

## Joining and changing

### `String.__add__`

```
a + b
a += b
```

`+` joins two strings into a new one. `+=` appends to a string in place, which is quicker in a loop.

See also: [`String.__mul__`](#string__mul__).

### `String.__mul__`

```
s * n
```

The string repeated `n` times.

See also: [`String.__add__`](#string__add__), [String.join](#stringjoin).

### String.join

```
separator.join(elements) -> String
```

The elements of a list, written as text, with the separator between them.

```mojo
def main():
    var parts: List[String] = ["HostFS", "Host", "$"]
    print(String(".").join(parts))      # HostFS.Host.$
    var nums: List[Int] = [1, 2, 3]
    print(String(", ").join(nums))      # 1, 2, 3
```

See also: [`String.__mul__`](#string__mul__), [String.write](#stringwrite).

### String.write

```
s.write(value1, value2, ...)
```

Appends values to the end of the string, as `print` would write them. A `String` is a `Writer`, so a struct's `write_to` can write into one.

See also: [String.join](#stringjoin), [String.append](#stringappend).

### String.append

```
s.append(codepoint: Codepoint)
```

Adds one character to the end.

See also: [String.write](#stringwrite), [String.replace](#stringreplace).

### String.replace

```
s.replace(old, new) -> String
```

A copy with every occurrence of `old` replaced by `new`.

See also: [String.append](#stringappend), [String.upper](#stringupper).

### String.upper

```
s.upper() -> String
```

A copy in upper case.

See also: [String.replace](#stringreplace), [String.lower](#stringlower).

### String.lower

```
s.lower() -> String
```

A copy in lower case.

See also: [String.upper](#stringupper), [String.ascii_ljust](#stringascii_ljust).

### String.ascii_ljust

```
s.ascii_ljust(width: Int, fillchar=" ") -> String
```

The string with `fillchar` added on the right to make it `width` bytes long. A string already that long is returned unchanged. [`riscos.text.pad_right`](../riscos/10-workers-text-and-maths.md#pad_right) does the same.

See also: [String.lower](#stringlower), [String.ascii_rjust](#stringascii_rjust).

### String.ascii_rjust

```
s.ascii_rjust(width: Int, fillchar=" ") -> String
```

The string with `fillchar` added on the left. [`riscos.text.pad_left`](../riscos/10-workers-text-and-maths.md#pad_left) does the same.

See also: [String.ascii_ljust](#stringascii_ljust), [String.ascii_center](#stringascii_center).

### String.ascii_center

```
s.ascii_center(width: Int, fillchar=" ") -> String
```

The string with `fillchar` added on both sides.

See also: [String.ascii_rjust](#stringascii_rjust), [String.resize](#stringresize).

### String.resize

```
s.resize(length: Int, fill_byte: UInt8 = 0)
```

Makes the string `length` bytes long, truncating it or padding it with `fill_byte`.

See also: [String.ascii_center](#stringascii_center), [String.reserve](#stringreserve).

### String.reserve

```
s.reserve(capacity: Int)
```

Reserves room for at least `capacity` bytes, so that the string need not be moved when text is added.

See also: [String.resize](#stringresize), [String.capacity](#stringcapacity).

### String.capacity

```
s.capacity() -> Int
```

The number of bytes the string can hold before it must grow.

See also: [String.reserve](#stringreserve).

## Searching and testing

### String.find

```
s.find(sub, start: Int = 0) -> Int
```

The byte offset of the first occurrence of `sub` at or after `start`, or -1 if there is none.

See also: [String.rfind](#stringrfind).

### String.rfind

```
s.rfind(sub, start: Int = 0) -> Int
```

The byte offset of the last occurrence of `sub`, or -1.

See also: [String.find](#stringfind), [String.count](#stringcount).

### String.count

```
s.count(sub) -> Int
```

The number of occurrences of `sub` that do not overlap.

See also: [String.rfind](#stringrfind), [String.startswith](#stringstartswith).

### String.startswith

```
s.startswith(prefix, start: Int = 0, end: Int = -1) -> Bool
```

Whether the string, or the part from `start` to `end`, begins with `prefix`.

See also: [String.count](#stringcount), [String.endswith](#stringendswith).

### String.endswith

```
s.endswith(suffix, start: Int = 0, end: Int = -1) -> Bool
```

Whether it ends with `suffix`.

See also: [String.startswith](#stringstartswith), [`String.__contains__`](#string__contains__).

### `String.__contains__`

```
sub in s
```

Whether `sub` occurs in the string.

See also: [String.endswith](#stringendswith), [String.isspace](#stringisspace).

### String.isspace

```
s.isspace() -> Bool
```

Whether every character is white space, and there is at least one.

See also: [`String.__contains__`](#string__contains__), [String.isupper](#stringisupper).

### String.isupper

```
s.isupper() -> Bool
```

Whether every cased character is upper case, and there is at least one.

See also: [String.isspace](#stringisspace), [String.islower](#stringislower).

### String.islower

```
s.islower() -> Bool
```

Whether every cased character is lower case, and there is at least one.

See also: [String.isupper](#stringisupper), [String.is_ascii_digit](#stringis_ascii_digit).

### String.is_ascii_digit

```
s.is_ascii_digit() -> Bool
```

Whether every character is a digit 0 to 9.

See also: [String.islower](#stringislower), [String.is_ascii_printable](#stringis_ascii_printable).

### String.is_ascii_printable

```
s.is_ascii_printable() -> Bool
```

Whether every character is printable ASCII.

```mojo
def main():
    var s = String("Hello, World")
    print(s.find("World"), s.rfind("o"), s.count("l"))     # 7 8 3
    print(s.startswith("Hell"), s.endswith("d"), "lo" in s)
    print(String("123").is_ascii_digit())
```

See also: [String.is_ascii_digit](#stringis_ascii_digit).

## Splitting and trimming

### String.split

```
s.split(sep) -> List[StringSlice]
s.split(sep, maxsplit: Int) -> List[StringSlice]
s.split() -> List[StringSlice]
```

The parts of the string between occurrences of `sep`. With no separator, the string is split at runs of white space, and empty parts are omitted. With `maxsplit`, at most that many splits are made. The parts are views of the string.

See also: [String.splitlines](#stringsplitlines).

### String.splitlines

```
s.splitlines(keepends: Bool = False) -> List[StringSlice]
```

The lines of the string. A line ends at a line feed, a carriage return, or a carriage return and line feed together. With `keepends`, the line ends are kept.

See also: [String.split](#stringsplit), [String.strip](#stringstrip).

### String.strip

```
s.strip() -> StringSlice
s.strip(chars) -> StringSlice
```

A view without white space, or without the given characters, at either end. White space here is ASCII white space only: space, tab, line feed, carriage return, vertical tab, form feed and the bytes &1C to &1E.

See also: [String.splitlines](#stringsplitlines), [String.lstrip](#stringlstrip).

### String.lstrip

```
s.lstrip() -> StringSlice
s.lstrip(chars) -> StringSlice
```

The same at the start only.

See also: [String.strip](#stringstrip), [String.rstrip](#stringrstrip).

### String.rstrip

```
s.rstrip() -> StringSlice
s.rstrip(chars) -> StringSlice
```

The same at the end only.

See also: [String.lstrip](#stringlstrip), [String.removeprefix](#stringremoveprefix).

### String.removeprefix

```
s.removeprefix(prefix) -> StringSlice
```

A view without `prefix` at the start, if it is present.

See also: [String.rstrip](#stringrstrip), [String.removesuffix](#stringremovesuffix).

### String.removesuffix

```
s.removesuffix(suffix) -> StringSlice
```

A view without `suffix` at the end, if it is present.

```mojo
def main():
    var line = String("  Name, Size , Type  ")
    for part in line.split(","):
        print("[" + String(part.strip()) + "]")
    var text = String("one\ntwo\r\nthree")
    print(len(text.splitlines()))                # 3
    print(String("file_fff").removeprefix("file_"))
```

See also: [String.removeprefix](#stringremoveprefix).

## Characters and bytes

### String.codepoints

```
s.codepoints()
```

The string's characters as `Codepoint` values, for a `for` loop.

See also: [String.codepoint_slices](#stringcodepoint_slices).

### String.codepoint_slices

```
s.codepoint_slices()
```

The string's characters, each as a one-character view.

See also: [String.codepoints](#stringcodepoints), [String.graphemes](#stringgraphemes).

### String.graphemes

```
s.graphemes()
```

The string's grapheme clusters. A grapheme cluster is what a reader sees as one character, and may be several code points, such as a letter with a separately written accent. A `for` loop over a `String` itself yields these.

See also: [String.codepoint_slices](#stringcodepoint_slices), [String.bytes](#stringbytes).

### String.bytes

```
s.bytes()
```

The string's bytes, as `UInt8` values.

See also: [String.graphemes](#stringgraphemes), [String.as_bytes](#stringas_bytes).

### String.as_bytes

```
s.as_bytes() -> Span[Byte]
```

A view of the string's bytes, which can be indexed and has a length. The riscos package reads strings this way, with `var b = name.as_bytes()` and then `b[i]`.

See also: [String.bytes](#stringbytes), [String.unsafe_ptr](#stringunsafe_ptr).

### String.unsafe_ptr

```
s.unsafe_ptr() -> Pointer[Byte]
```

A pointer to the string's bytes, which are not followed by a zero byte. To pass a string to RISC OS, use [`copy_string`](../riscos/02-swi.md#copy_string) or [`Regs.set_string`](../riscos/02-swi.md#regsset_string), which add the zero.

See also: [String.as_bytes](#stringas_bytes), [String.as_c_string_slice](#stringas_c_string_slice).

### String.as_c_string_slice

```
s.as_c_string_slice()
```

A view of the string followed by a zero byte, for a C function that takes `const char *`. The method takes `mut self`, because it may need to add the zero.

See also: [String.unsafe_ptr](#stringunsafe_ptr), [Slicing](#slicing).

### Slicing

```
s[byte=start:end]
s[byte=i]
s[codepoint=start:end]
s[codepoint=i]
s[grapheme=i]
```

A view of part of the string, selected by position in bytes, characters or grapheme clusters. The keyword states which is meant. A plain `s[i]` or `s[a:b]` is an error, whose message lists these forms. Byte slices are the fastest, and are what the riscos package uses. A byte slice must not split a character.

```mojo
def main():
    var s = String("café au lait")
    print(String(s[byte=0:3]))           # caf
    print(String(s[codepoint=0:4]))      # café
    for c in s.codepoints():
        print(Int(c), end=" ")
    print()
    var b = s.as_bytes()
    print(len(b), b[0])                  # 13 99
```

See also: [String.as_c_string_slice](#stringas_c_string_slice).

## Codepoint

### Codepoint

```
Codepoint.ord(s) -> Codepoint
Codepoint.from_u32(n: UInt32) -> Optional[Codepoint]
```

One Unicode character. `Codepoint.ord("A")` is the character A, and `Codepoint.from_u32(65)` creates it from a number, and returns `None` for a number that is not a character. `Int(c)` returns a codepoint's number.

| Method | Returns |
|---|---|
| `c.to_u32()` | The number, as `UInt32` |
| `c.utf8_byte_length()` | How many bytes UTF-8 needs for it, 1 to 4 |
| `c.is_ascii()` | Whether it is ASCII |
| `c.is_ascii_digit()`, `is_ascii_upper()`, `is_ascii_lower()`, `is_ascii_printable()` | Tests on ASCII characters |
| `c.is_posix_space()`, `is_python_space()` | Whether it is white space by POSIX's or Python's rules |

## Comparing

`==` and `!=` compare two strings' text. `<`, `<=`, `>` and `>=` compare them byte by byte, so upper-case letters come before lower-case. A `String` compares equal to a `StringSlice` or literal with the same text.

## Conversions

| To | From a string `s` |
|---|---|
| `Int` | `Int(s)`, or `atol(s, base)`. Both raise an error if `s` is not a number |
| `Float64` | `Float64(s)`, or `atof(s)`. Both raise an error if `s` is not a number |
| A RISC OS number | [`riscos.text.to_int`](../riscos/10-workers-text-and-maths.md#to_int), which reads `&FF` and `0xFF`, and returns 0 if there is no number |

| From | To a string |
|---|---|
| Any `Writable` value | `String(value)` |
| A number in hexadecimal | `hex(n)`, or [`riscos.text.hex`](../riscos/10-workers-text-and-maths.md#hex) for `&FF` |
| A number with fixed decimals | [`riscos.text.fixed`](../riscos/10-workers-text-and-maths.md#fixed) |
| A character number | `chr(n)` |

## Formatting

### String.format

```
template.format(value1, value2, ...) raises -> String
```

Fills in a template. Each `{}` in the template is replaced by the next value, and `{0}`, `{1}` and so on by the value at that position. It raises an error if the template and the values do not match.

```mojo
def main() raises:
    print(String("{} of {}").format(3, "four"))       # 3 of four
    print(String("{0}-{1}-{0}").format("a", "b"))     # a-b-a
```

### Template strings

`t"..."` strings are described in [lexical structure](../language/01-lexical-structure.md#template-strings). They are checked when the program is compiled, and cannot fail at run time.

### Writing a struct as text

A struct is converted to text through the `Writable` trait. Its `write_to` method writes into a `Writer`, which may be standard output for `print` or a `String` for `String(x)`. See [Writable](07-traits.md#writable).

## Strings and RISC OS

A RISC OS string is a sequence of bytes in memory, terminated by any control character (a byte below 32), often a zero or a carriage return. Its encoding is the machine's alphabet, which on ROSLIN is UTF-8 by default. The riscos package converts in both directions:

| Direction | Function |
|---|---|
| Mojo string to memory, with a zero after it | [`copy_string`](../riscos/02-swi.md#copy_string), [`put_string`](../riscos/02-swi.md#put_string), [`Regs.set_string`](../riscos/02-swi.md#regsset_string), [`Buffer.set_string`](../riscos/02-swi.md#bufferset_string) |
| Memory to Mojo string, up to a control character | [`get_string`](../riscos/02-swi.md#get_string), [`Regs.string`](../riscos/02-swi.md#regsstring), [`Buffer.string`](../riscos/02-swi.md#bufferstring) |
| Memory to Mojo string, of a given length | [`string_at`](../riscos/02-swi.md#string_at) |
| A string cut to fit a buffer without splitting a character | [`desktop.text_cut`](../riscos/07-desktop-applications.md#text_cut) |

See also [the character set](../appendix/05-character-set.md).

## See also

- [Types and values](../language/02-types-and-values.md#strings)
- [Built-in functions: text](01-built-in-functions.md#text-and-characters)
- [riscos.text](../riscos/10-workers-text-and-maths.md#text)
