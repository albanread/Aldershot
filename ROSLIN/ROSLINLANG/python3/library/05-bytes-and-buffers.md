# Bytes and buffers

Binary data, such as the contents of a sprite file or a network packet, is held in `bytes`, `bytearray` and `memoryview` objects. `bytes` is immutable, `bytearray` is its mutable counterpart, and `memoryview` provides access to the memory of another object without copying it. This chapter describes the three types and their methods.

## bytes

### bytes

```python
bytes()
bytes(length)
bytes(iterable_of_ints)
bytes(string, encoding, errors="strict")
bytes(buffer)
```

Creates an immutable sequence of bytes, each an integer from 0 to 255.

| Argument | Result |
|---|---|
| none | An empty `bytes` |
| an integer `n` | `n` zero bytes |
| an iterable of integers | Those bytes |
| a string and an encoding | The string encoded, as `str.encode()` does |
| an object with the buffer interface | A copy of its bytes |

```python
print(bytes(3), bytes([65, 66, 10]), bytes("£1", "utf-8"))   # b'\x00\x00\x00' b'AB\n' b'\xc2\xa31'
```

Indexing a `bytes` object returns an integer, but slicing returns `bytes`:

```python
data = b"GIF89a"
print(data[0], data[:3], list(data[3:]))    # 71 b'GIF' [56, 57, 97]
```

The display of a `bytes` object shows printable ASCII bytes as characters and every other byte as `\xhh`.

Errors: `ValueError: bytes must be in range(0, 256)`. `TypeError: string argument without an encoding`.

See also: [Bytes literals](../language/01-lexical-structure.md#bytes-literals), [int.to_bytes](03-numbers.md#intto_bytes).

#### bytes.decode

```python
bytes.decode(encoding="utf-8", errors="strict")
```

Returns the bytes decoded to a string. `errors` is `"strict"` (raise), `"ignore"`, `"replace"` (substitute the replacement character `U+FFFD`), `"backslashreplace"` or `"surrogateescape"`.

```python
print(b"caf\xc3\xa9".decode(), b"caf\xe9".decode("latin-1"), b"\xff".decode("utf-8", "replace"))
# café café �
```

Errors: `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte`.

See also: [str.encode](04-strings.md#strencode).

#### bytes.hex

```python
bytes.hex()
bytes.hex(sep, bytes_per_sep=1)
```

Returns the bytes as a string of two hexadecimal digits for each byte. With `sep`, the string has `sep` between each group of `bytes_per_sep` bytes. A negative `bytes_per_sep` counts the groups from the left.

```python
print(b"\x0a\x73".hex(), b"\xde\xad\xbe\xef".hex(" ", 2))    # 0a73 dead beef
```

#### bytes.fromhex

```python
bytes.fromhex(string)
```

A class method. Returns the bytes that a string of hexadecimal digit pairs represents. Spaces between the pairs are ignored.

```python
print(bytes.fromhex("47 49 46"))     # b'GIF'
```

Errors: `ValueError: non-hexadecimal number found in fromhex() arg at position 1`.

#### bytes.maketrans

```python
bytes.maketrans(from, to)
```

A static method. Returns a 256-byte table, for `translate()`, that maps each byte of `from` to the byte in the same place in `to`.

```python
table = bytes.maketrans(b"\r", b"\n")
print(b"one\rtwo".translate(table))    # b'one\ntwo'
```

#### bytes.translate

```python
bytes.translate(table, /, delete=b"")
```

Returns a copy in which each byte is replaced through `table`, a 256-byte object, after the bytes in `delete` are removed. `table` can be `None` to delete only.

```python
print(b"a-b-c".translate(None, b"-"))    # b'abc'
```

### Methods shared with str

`bytes` and `bytearray` also have these methods, which work like the [str methods](04-strings.md) of the same names, but on bytes and with bytes arguments. The tests and case changes treat only the ASCII letters and digits as such.

| Group | Methods |
|---|---|
| Searching | `count`, `find`, `rfind`, `index`, `rindex`, `startswith`, `endswith` |
| Testing | `isalnum`, `isalpha`, `isascii`, `isdigit`, `islower`, `isspace`, `istitle`, `isupper` |
| Case | `capitalize`, `lower`, `upper`, `swapcase`, `title` |
| Splitting and joining | `split`, `rsplit`, `splitlines`, `partition`, `rpartition`, `join` |
| Trimming and padding | `strip`, `lstrip`, `rstrip`, `removeprefix`, `removesuffix`, `center`, `ljust`, `rjust`, `zfill`, `expandtabs` |
| Replacing | `replace` |

```python
line = b"GP Rect 10 10 100 50 1\r\n"
print(line.rstrip().split())       # [b'GP', b'Rect', b'10', b'10', b'100', b'50', b'1']
print(b",".join([b"a", b"b"]))     # b'a,b'
```

The `%` operator formats bytes too, with the conversions of [printf-style formatting](04-strings.md#printf-style-formatting). `%s` accepts a bytes-like object, and `%b` is the same as `%s`.

```python
print(b"%s=%d" % (b"width", 640))   # b'width=640'
```

Each entry below applies to `bytearray` as well. A `bytearray` method returns a new `bytearray`, even where nothing changes.

#### bytes.count

```python
bytes.count(sub[, start[, end]])
```

Returns the number of times `sub` occurs without overlapping in the bytes, or in the slice `[start:end]`. `sub` can also be an integer from 0 to 255.

```python
print(b"banana".count(b"an"))    # 2
```

See also: [str.count](04-strings.md#strcount)

#### bytes.find

```python
bytes.find(sub[, start[, end]])
```

Returns the lowest index at which `sub` is found, or -1 if it is not found.

```python
print(b"GPRect".find(b"Rect"))    # 2
```

See also: [str.find](04-strings.md#strfind)

#### bytes.rfind

```python
bytes.rfind(sub[, start[, end]])
```

Returns the highest index at which `sub` is found, or -1.

```python
print(b"a.b.c".rfind(b"."))    # 3
```

See also: [str.rfind](04-strings.md#strrfind)

#### bytes.index

```python
bytes.index(sub[, start[, end]])
```

Works as `find()`, but raises `ValueError` when `sub` is not found.

```python
print(b"abc".index(b"c"))    # 2
```

See also: [str.index](04-strings.md#strindex)

#### bytes.rindex

```python
bytes.rindex(sub[, start[, end]])
```

Works as `rfind()`, but raises `ValueError` when `sub` is not found.

```python
print(b"abcabc".rindex(b"a"))    # 3
```

See also: [str.rindex](04-strings.md#strrindex)

#### bytes.startswith

```python
bytes.startswith(prefix[, start[, end]])
```

Returns `True` if the bytes start with `prefix`, which can also be a tuple of prefixes to try.

```python
print(b"\x1b_GP".startswith(b"\x1b_"))    # True
```

See also: [str.startswith](04-strings.md#strstartswith)

#### bytes.endswith

```python
bytes.endswith(suffix[, start[, end]])
```

Returns `True` if the bytes end with `suffix`, which can also be a tuple of suffixes.

```python
print(b"line\r\n".endswith((b"\n", b"\r")))    # True
```

See also: [str.endswith](04-strings.md#strendswith)

#### bytes.isalnum

```python
bytes.isalnum()
```

Returns `True` if there is at least one byte and every byte is an ASCII letter or digit.

```python
print(b"abc123".isalnum())    # True
```

See also: [str.isalnum](04-strings.md#strisalnum)

#### bytes.isalpha

```python
bytes.isalpha()
```

Returns `True` if there is at least one byte and every byte is an ASCII letter.

```python
print(b"abc".isalpha())    # True
```

See also: [str.isalpha](04-strings.md#strisalpha)

#### bytes.isascii

```python
bytes.isascii()
```

Returns `True` if every byte is in the range 0 to 127. For empty bytes it returns `True`.

```python
print(b"caf\xe9".isascii())    # False
```

See also: [str.isascii](04-strings.md#strisascii)

#### bytes.isdigit

```python
bytes.isdigit()
```

Returns `True` if there is at least one byte and every byte is an ASCII digit.

```python
print(b"640".isdigit())    # True
```

See also: [str.isdigit](04-strings.md#strisdigit)

#### bytes.islower

```python
bytes.islower()
```

Returns `True` if there is at least one ASCII lower-case letter and no upper-case letter.

```python
print(b"gp1".islower())    # True
```

See also: [str.islower](04-strings.md#strislower)

#### bytes.isspace

```python
bytes.isspace()
```

Returns `True` if there is at least one byte and every byte is ASCII white space: space, tab, line feed, carriage return, vertical tab or form feed.

```python
print(b" \t\r\n".isspace())    # True
```

See also: [str.isspace](04-strings.md#strisspace)

#### bytes.istitle

```python
bytes.istitle()
```

Returns `True` if the bytes are in title case: each word starts with an upper-case ASCII letter and continues in lower case.

```python
print(b"Hello World".istitle())    # True
```

See also: [str.istitle](04-strings.md#stristitle)

#### bytes.isupper

```python
bytes.isupper()
```

Returns `True` if there is at least one ASCII upper-case letter and no lower-case letter.

```python
print(b"RISC OS".isupper())    # True
```

See also: [str.isupper](04-strings.md#strisupper)

#### bytes.capitalize

```python
bytes.capitalize()
```

Returns a copy with the first byte in upper case and the rest in lower case, for ASCII letters only.

```python
print(b"hELLO".capitalize())    # b'Hello'
```

See also: [str.capitalize](04-strings.md#strcapitalize)

#### bytes.lower

```python
bytes.lower()
```

Returns a copy with the ASCII upper-case letters converted to lower case.

```python
print(b"README".lower())    # b'readme'
```

See also: [str.lower](04-strings.md#strlower)

#### bytes.upper

```python
bytes.upper()
```

Returns a copy with the ASCII lower-case letters converted to upper case.

```python
print(b"ff9".upper())    # b'FF9'
```

See also: [str.upper](04-strings.md#strupper)

#### bytes.swapcase

```python
bytes.swapcase()
```

Returns a copy with the case of each ASCII letter reversed.

```python
print(b"Ab".swapcase())    # b'aB'
```

See also: [str.swapcase](04-strings.md#strswapcase)

#### bytes.title

```python
bytes.title()
```

Returns a copy in which each word starts with an upper-case ASCII letter and continues in lower case.

```python
print(b"risc os".title())    # b'Risc Os'
```

See also: [str.title](04-strings.md#strtitle)

#### bytes.split

```python
bytes.split(sep=None, maxsplit=-1)
```

Returns a list of the pieces between each `sep`. With no `sep`, runs of ASCII white space separate the pieces, and empty pieces are dropped. `maxsplit` limits the number of splits.

```python
print(b"a,b,,c".split(b","))    # [b'a', b'b', b'', b'c']
```

See also: [str.split](04-strings.md#strsplit)

#### bytes.rsplit

```python
bytes.rsplit(sep=None, maxsplit=-1)
```

Works as `split()`, but counts `maxsplit` from the right.

```python
print(b"a.b.c".rsplit(b".", 1))    # [b'a.b', b'c']
```

See also: [str.rsplit](04-strings.md#strrsplit)

#### bytes.splitlines

```python
bytes.splitlines(keepends=False)
```

Returns a list of the lines, split at `\n`, `\r` or `\r\n`. With `keepends` true, the line ends are kept.

```python
print(b"one\r\ntwo\n".splitlines())    # [b'one', b'two']
```

See also: [str.splitlines](04-strings.md#strsplitlines)

#### bytes.partition

```python
bytes.partition(sep)
```

Splits at the first `sep` and returns a 3-tuple: the part before, `sep` itself and the part after. If `sep` is not found, the tuple is the whole bytes and two empty bytes.

```python
print(b"key=value".partition(b"="))    # (b'key', b'=', b'value')
```

See also: [str.partition](04-strings.md#strpartition)

#### bytes.rpartition

```python
bytes.rpartition(sep)
```

Works as `partition()`, but splits at the last `sep`. If `sep` is not found, the tuple is two empty bytes and the whole bytes.

```python
print(b"notes,fff".rpartition(b","))    # (b'notes', b',', b'fff')
```

See also: [str.rpartition](04-strings.md#strrpartition)

#### bytes.join

```python
bytes.join(iterable)
```

Returns the bytes-like objects of `iterable` joined together, with these bytes between each pair. Every item must be bytes-like.

```python
print(b" ".join([b"GPPlot", b"10", b"20"]))    # b'GPPlot 10 20'
```

See also: [str.join](04-strings.md#strjoin)

#### bytes.strip

```python
bytes.strip(bytes=None)
```

Returns a copy with the given bytes removed from both ends. With no argument, ASCII white space is removed.

```python
print(b"  text\r\n".strip())    # b'text'
```

See also: [str.strip](04-strings.md#strstrip)

#### bytes.lstrip

```python
bytes.lstrip(bytes=None)
```

Works as `strip()`, at the start only.

```python
print(b"000640".lstrip(b"0"))    # b'640'
```

See also: [str.lstrip](04-strings.md#strlstrip)

#### bytes.rstrip

```python
bytes.rstrip(bytes=None)
```

Works as `strip()`, at the end only.

```python
print(b"line\r\n".rstrip())    # b'line'
```

See also: [str.rstrip](04-strings.md#strrstrip)

#### bytes.removeprefix

```python
bytes.removeprefix(prefix, /)
```

Returns a copy without `prefix` at its start, if it is there, and otherwise an unchanged copy.

```python
print(b"GPRect".removeprefix(b"GP"))    # b'Rect'
```

See also: [str.removeprefix](04-strings.md#strremoveprefix)

#### bytes.removesuffix

```python
bytes.removesuffix(suffix, /)
```

Returns a copy without `suffix` at its end, if it is there, and otherwise an unchanged copy.

```python
print(b"hello,a73".removesuffix(b",a73"))    # b'hello'
```

See also: [str.removesuffix](04-strings.md#strremovesuffix)

#### bytes.center

```python
bytes.center(width, fillbyte=b' ')
```

Returns the bytes centred in a field of `width` bytes, padded with `fillbyte`.

```python
print(b"ab".center(6, b"*"))    # b'**ab**'
```

See also: [str.center](04-strings.md#strcenter)

#### bytes.ljust

```python
bytes.ljust(width, fillbyte=b' ')
```

Returns the bytes at the left of a field of `width` bytes.

```python
print(b"ab".ljust(4, b"."))    # b'ab..'
```

See also: [str.ljust](04-strings.md#strljust)

#### bytes.rjust

```python
bytes.rjust(width, fillbyte=b' ')
```

Returns the bytes at the right of a field of `width` bytes.

```python
print(b"ab".rjust(4, b"."))    # b'..ab'
```

See also: [str.rjust](04-strings.md#strrjust)

#### bytes.zfill

```python
bytes.zfill(width)
```

Returns a copy padded on the left with ASCII `0` to `width` bytes. A leading sign stays in front.

```python
print(b"-42".zfill(5))    # b'-0042'
```

See also: [str.zfill](04-strings.md#strzfill)

#### bytes.expandtabs

```python
bytes.expandtabs(tabsize=8)
```

Returns a copy in which each tab is replaced by spaces, up to the next multiple of `tabsize` columns.

```python
print(b"a\tb".expandtabs(4))    # b'a   b'
```

See also: [str.expandtabs](04-strings.md#strexpandtabs)

#### bytes.replace

```python
bytes.replace(old, new, count=-1, /)
```

Returns a copy with each `old` replaced by `new`. `count` limits the number of replacements.

```python
print(b"a-b-c".replace(b"-", b"+", 1))    # b'a+b-c'
```

See also: [str.replace](04-strings.md#strreplace)

## bytearray

### bytearray

```python
bytearray()
bytearray(length)
bytearray(iterable_of_ints)
bytearray(string, encoding, errors="strict")
bytearray(buffer)
```

Creates a mutable sequence of bytes, with the same forms of argument as `bytes`. A `bytearray` supports every method of `bytes`, and the operations of a mutable sequence: assignment to an item or a slice, `del`, `+=` and `*=`.

```python
buf = bytearray(b"hello")
buf[0] = ord("H")
buf += b"!"
print(buf, buf.decode())    # bytearray(b'Hello!') Hello!
```

#### bytearray.append

```python
bytearray.append(item, /)
```

Adds one byte, an integer from 0 to 255, at the end.

```python
b = bytearray(); b.append(65); print(b)    # bytearray(b'A')
```

#### bytearray.extend

```python
bytearray.extend(iterable_of_ints, /)
```

Adds the bytes of an iterable of integers, or of a bytes-like object, at the end.

```python
b = bytearray(b"ab"); b.extend(b"cd"); print(b)    # bytearray(b'abcd')
```

#### bytearray.insert

```python
bytearray.insert(index, item, /)
```

Inserts one byte before the index.

```python
b = bytearray(b"ac"); b.insert(1, ord("b")); print(b)    # bytearray(b'abc')
```

#### bytearray.pop

```python
bytearray.pop(index=-1, /)
```

Removes and returns the byte at the index, the last by default.

Errors: `IndexError: pop from empty bytearray`.

#### bytearray.remove

```python
bytearray.remove(value, /)
```

Removes the first byte equal to `value`.

Errors: `ValueError: value not found in bytearray`.

#### bytearray.clear

```python
bytearray.clear()
```

Removes every byte.

#### bytearray.copy

```python
bytearray.copy()
```

Returns a new `bytearray` with the same bytes.

#### bytearray.reverse

```python
bytearray.reverse()
```

Reverses the bytes in place.

```python
b = bytearray(b"abc"); b.reverse(); print(b)    # bytearray(b'cba')
```

#### bytearray.resize

```python
bytearray.resize(size, /)
```

Changes the length to `size` bytes. New bytes are zero, and extra bytes are discarded.

```python
b = bytearray(b"ab"); b.resize(4); print(b)    # bytearray(b'ab\x00\x00')
```

## memoryview

### memoryview

```python
memoryview(object)
```

Returns a view of the memory of an object that has the buffer interface, such as `bytes`, `bytearray`, `array.array` or `mmap.mmap`. The view reads, and for a mutable object writes, the object's memory without copying it. Slicing a view returns another view.

```python
buf = bytearray(b"header:data")
view = memoryview(buf)
part = view[7:]
part[0:4] = b"DATA"
print(buf)                       # bytearray(b'header:DATA')
print(bytes(view[:6]))           # b'header'
```

A view keeps the object alive. Release it with `release()`, or use the view as a context manager, so that a resizable object such as a `bytearray` can change size again.

Errors: `TypeError: memoryview: a bytes-like object is required, not 'str'`.

#### memoryview.tobytes

```python
memoryview.tobytes(order="C")
```

Returns a copy of the viewed memory as `bytes`.

#### memoryview.tolist

```python
memoryview.tolist()
```

Returns the viewed items as a list of integers, or of the type its format describes.

```python
print(memoryview(b"AB").tolist())    # [65, 66]
```

#### memoryview.hex

```python
memoryview.hex([sep[, bytes_per_sep]])
```

As `bytes.hex()`, for the viewed memory.

#### memoryview.cast

```python
memoryview.cast(format, shape=None)
```

Returns a new view of the same memory with another item format, a `struct` format letter such as `"B"`, `"H"`, `"I"` or `"i"`, and optionally another shape.

```python
words = memoryview(bytearray(8)).cast("I")
words[1] = 0xA73
print(len(words), words.tolist())    # 2 [0, 2675]
```

#### memoryview.toreadonly

```python
memoryview.toreadonly()
```

Returns a read-only view of the same memory.

#### memoryview.release

```python
memoryview.release()
```

Releases the view. Using it afterwards raises `ValueError: operation forbidden on released memoryview object`.

#### memoryview.count

```python
memoryview.count(value, /)
```

Returns the number of items equal to `value`.

#### memoryview.index

```python
memoryview.index(value, start=0, stop=sys.maxsize, /)
```

Returns the index of the first item equal to `value`.

Errors: `ValueError` if there is none.

### memoryview attributes

| Attribute | Meaning |
|---|---|
| `obj` | The object viewed |
| `nbytes` | The size of the view in bytes |
| `readonly` | Whether the view can be written |
| `format` | The `struct` format of each item, `"B"` for plain bytes |
| `itemsize` | The size of each item in bytes |
| `ndim` | The number of dimensions |
| `shape`, `strides`, `suboffsets` | The layout, as tuples |
| `c_contiguous`, `f_contiguous`, `contiguous` | Whether the memory is one contiguous block, in C or Fortran order |

#### memoryview.obj

```python
view.obj
```

The object that the view shows.

```python
m = memoryview(b'abc')
print(m.obj)    # b'abc'
```

#### memoryview.nbytes

```python
view.nbytes
```

The size of the view in bytes, which is the product of its shape and `itemsize`.

```python
import array
print(memoryview(array.array('i', [1, 2, 3])).nbytes)    # 12
```

#### memoryview.readonly

```python
view.readonly
```

`True` if the view cannot be written, as for a view of `bytes`.

```python
print(memoryview(bytearray(4)).readonly)    # False
```

#### memoryview.format

```python
view.format
```

The `struct` format of each item: `'B'` for plain bytes, `'i'` for C integers, and so on.

```python
print(memoryview(b'x').format)    # B
```

#### memoryview.itemsize

```python
view.itemsize
```

The size of one item in bytes.

```python
print(memoryview(bytes(8)).cast('I').itemsize)    # 4
```

#### memoryview.ndim

```python
view.ndim
```

The number of dimensions of the view, which is 1 for an ordinary buffer.

```python
print(memoryview(bytes(6)).cast('B', (2, 3)).ndim)    # 2
```

#### memoryview.shape

```python
view.shape
```

A tuple of the length of each dimension.

```python
print(memoryview(bytes(6)).cast('B', (2, 3)).shape)    # (2, 3)
```

#### memoryview.strides

```python
view.strides
```

A tuple of the number of bytes from one item to the next in each dimension.

```python
print(memoryview(bytes(6)).cast('B', (2, 3)).strides)    # (3, 1)
```

#### memoryview.suboffsets

```python
view.suboffsets
```

An empty tuple for every buffer that Python's own types create. It is used only by some arrays from extension modules.

```python
print(memoryview(b'ab').suboffsets)    # ()
```

#### memoryview.c_contiguous

```python
view.c_contiguous
```

`True` if the memory is one block in C order, with the last index varying fastest.

```python
print(memoryview(b'ab').c_contiguous)    # True
```

#### memoryview.f_contiguous

```python
view.f_contiguous
```

`True` if the memory is one block in Fortran order, with the first index varying fastest. A one-dimensional block is both.

```python
print(memoryview(b'ab').f_contiguous)    # True
```

#### memoryview.contiguous

```python
view.contiguous
```

`True` if the memory is one block in either order.

```python
print(memoryview(b'abcd')[::2].contiguous)    # False
```

## Bytes-like objects

Many functions accept any **bytes-like object**: an object with the buffer interface, such as `bytes`, `bytearray`, `memoryview`, `array.array` or `mmap.mmap`. Files opened in binary mode, `os.write()`, `zlib.compress()` and `hashlib` are among them.

## Binary data on ROSLIN

RISC OS file formats store numbers as little-endian words of 32 bits. The `struct` module reads and writes such layouts:

```python
import struct

with open("/home/Sprites,ff9", "rb") as f:
    count, first, free = struct.unpack("<3I", f.read(12))
print(count, "sprites")
```

`"<"` means little-endian with no padding, and `"I"` an unsigned 32-bit word. [The module catalogue](10-module-catalogue.md#binary-data) lists `struct`, `array` and the other modules for binary data.

## See also

- [Strings](04-strings.md)
- [File names and file types](../riscos/02-file-names-and-types.md)
- [Character set](../appendix/05-character-set.md)
