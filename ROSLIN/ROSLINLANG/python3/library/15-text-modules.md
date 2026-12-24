# Text processing modules

This chapter describes the library modules most used for working with text: `string`, `re` (regular expressions), `textwrap`, `json` and `csv`.

## string

The `string` module defines constants of character sets, and two classes for templates and formatting.

### string constants

| Name | Value |
|---|---|
| `string.ascii_letters` | `ascii_lowercase` followed by `ascii_uppercase` |
| `string.ascii_lowercase` | `'abcdefghijklmnopqrstuvwxyz'` |
| `string.ascii_uppercase` | `'ABCDEFGHIJKLMNOPQRSTUVWXYZ'` |
| `string.digits` | `'0123456789'` |
| `string.hexdigits` | `'0123456789abcdefABCDEF'` |
| `string.octdigits` | `'01234567'` |
| `string.punctuation` | The ASCII punctuation characters: ``!"#$%&'()*+,-./:;<=>?@[\]^_`{\|}~`` |
| `string.whitespace` | Space, tab, line feed, carriage return, form feed and vertical tab |
| `string.printable` | The digits, letters, punctuation and whitespace |

```python
import string
print("".join(c for c in "a1!b2?" if c in string.ascii_letters))    # ab
```

#### string.ascii_letters

```python
string.ascii_letters
```

A string constant: `ascii_lowercase` followed by `ascii_uppercase`.

```python
import string
print(repr(string.ascii_letters))
```

#### string.ascii_lowercase

```python
string.ascii_lowercase
```

A string constant: `'abcdefghijklmnopqrstuvwxyz'`.

```python
import string
print(repr(string.ascii_lowercase))
```

#### string.ascii_uppercase

```python
string.ascii_uppercase
```

A string constant: `'ABCDEFGHIJKLMNOPQRSTUVWXYZ'`.

```python
import string
print(repr(string.ascii_uppercase))
```

#### string.digits

```python
string.digits
```

A string constant: `'0123456789'`.

```python
import string
print(repr(string.digits))
```

#### string.hexdigits

```python
string.hexdigits
```

A string constant: `'0123456789abcdefABCDEF'`.

```python
import string
print(repr(string.hexdigits))
```

#### string.octdigits

```python
string.octdigits
```

A string constant: `'01234567'`.

```python
import string
print(repr(string.octdigits))
```

#### string.punctuation

```python
string.punctuation
```

A string constant: the 32 ASCII punctuation characters.

```python
import string
print(repr(string.punctuation))
```

#### string.whitespace

```python
string.whitespace
```

A string constant containing the ASCII white space characters: space, tab, line feed, carriage return, vertical tab and form feed.

```python
import string
print(repr(string.whitespace))
```

#### string.printable

```python
string.printable
```

A string constant: `digits`, `ascii_letters`, `punctuation` and `whitespace`, joined.

```python
import string
print(repr(string.printable))
```

#### string.capwords

```python
string.capwords(s, sep=None)
```

Splits the string into words with `str.split(sep)`, capitalises each word, and joins them with `sep`, or a space. Unlike `str.title()`, it does not start a new word after an apostrophe.

```python
import string
print(string.capwords("they're in the  game pane"))    # They're In The Game Pane
```

#### string.Template

```python
string.Template(template)
```

A simple template, in which `$name` or `${name}` marks a place for a value and `$$` produces a dollar sign. It is suitable for text that users write, because it cannot run expressions.

| Method | Result |
|---|---|
| `substitute(mapping={}, /, **kwds)` | The text with every placeholder filled. A missing name raises `KeyError`. |
| `safe_substitute(mapping={}, /, **kwds)` | The same, but leaves missing placeholders unchanged |
| `get_identifiers()` | A list of the names used |
| `is_valid()` | Whether the template is well formed |

```python
from string import Template
t = Template("Dear $name, you owe $$${amount}.")
print(t.substitute(name="Ann", amount="5.00"))    # Dear Ann, you owe $5.00.
```

#### string.Formatter

```python
string.Formatter()
```

The class that implements `str.format()`. A subclass can change how fields are looked up or converted. Its method `format(format_string, /, *args, **kwargs)` formats as `str.format()` does.

### string.templatelib

The `string.templatelib` module defines the types of [template string literals](../language/01-lexical-structure.md#template-string-literals):

| Name | What it is |
|---|---|
| `Template` | The value of a t-string. Its `strings` attribute is a tuple of the literal parts, `interpolations` is a tuple of the fields, and `values` is a tuple of the fields' values. Iterating over it yields the non-empty strings and the fields in order. |
| `Interpolation` | One field. Its attributes are `value`, `expression` (the source text), `conversion` (`'r'`, `'s'`, `'a'` or `None`) and `format_spec`. |
| `convert(obj, conversion)` | Applies a conversion as an f-string would |

```python
from string.templatelib import Interpolation
price = 2.5
t = t"Price: {price:.2f}"
for part in t:
    if isinstance(part, Interpolation):
        print(part.expression, part.value, part.format_spec)    # price 2.5 .2f
```

## re

The `re` module finds and changes text using **regular expressions**, which are patterns that describe sets of strings. Write patterns as raw strings, `r"..."`, so that backslashes reach `re` unchanged.

### Pattern syntax

| Pattern | Matches |
|---|---|
| `.` | Any character except a line feed, or any character with `re.DOTALL` |
| `^`, `$` | The start and end of the string, or of each line with `re.MULTILINE` |
| `\A`, `\z`, `\Z` | The start and end of the string only |
| `*`, `+`, `?` | The item before, repeated 0 or more, 1 or more, or 0 or 1 times |
| `{m}`, `{m,n}`, `{m,}` | The item before, repeated exactly `m`, `m` to `n`, or at least `m` times |
| `*?`, `+?`, `??`, `{m,n}?` | The same, matching as few as possible |
| `*+`, `++`, `?+` | The same, never giving back what they matched |
| `[abc]`, `[a-z]`, `[^abc]` | One character from a set, a range, or not in the set |
| `A\|B` | Either `A` or `B` |
| `(...)` | A group, which is captured |
| `(?:...)` | A group that is not captured |
| `(?P<name>...)` | A named group |
| `(?P=name)`, `\1` | What a named or numbered group matched |
| `(?=...)`, `(?!...)` | Followed, or not followed, by the pattern |
| `(?<=...)`, `(?<!...)` | Preceded, or not preceded, by the pattern |
| `(?>...)` | An atomic group, which never gives back what it matched |
| `(?aiLmsux)` | Flags for the whole pattern |
| `\d`, `\D` | A decimal digit, or not |
| `\w`, `\W` | A word character (letter, digit or underscore), or not |
| `\s`, `\S` | Whitespace, or not |
| `\b`, `\B` | A word boundary, or not |
| `\.`, `\\`, `\(` | The character itself |

### Flags

| Flag | Short | Effect |
|---|---|---|
| `re.IGNORECASE` | `re.I` | Matches without regard to case |
| `re.MULTILINE` | `re.M` | `^` and `$` match at each line |
| `re.DOTALL` | `re.S` | `.` matches a line feed too |
| `re.VERBOSE` | `re.X` | Spaces and `#` comments in the pattern are ignored |
| `re.ASCII` | `re.A` | `\w`, `\d`, `\s` and `\b` mean ASCII only |
| `re.UNICODE` | `re.U` | The default for strings |
| `re.LOCALE` | `re.L` | Uses the locale, for bytes patterns only |
| `re.NOFLAG` | | No flags |
| `re.DEBUG` | | Prints the compiled pattern |

Combine flags with `|`.

#### re.IGNORECASE

```python
re.IGNORECASE
re.I
```

A flag. Matches letters without regard to case. `re.I` is its short name. Flags combine with `|`, and can also be written in the pattern, as `(?i)`.

```python
import re
print(re.findall(r"py", "Py py PY", re.I))    # ['Py', 'py', 'PY']
```

#### re.MULTILINE

```python
re.MULTILINE
re.M
```

A flag. Makes `^` and `$` match at the start and end of each line, as well as of the whole string. `re.M` is its short name. Flags combine with `|`, and can also be written in the pattern, as `(?m)`.

```python
import re
print(re.findall(r"^\w+", "one\ntwo", re.M))    # ['one', 'two']
```

#### re.DOTALL

```python
re.DOTALL
re.S
```

A flag. Makes `.` match a line feed as well. `re.S` is its short name. Flags combine with `|`, and can also be written in the pattern, as `(?s)`.

```python
import re
print(bool(re.match(r"a.b", "a\nb", re.S)))    # True
```

#### re.VERBOSE

```python
re.VERBOSE
re.X
```

A flag. Ignores white space in the pattern, outside character classes, and treats `#` as the start of a comment. `re.X` is its short name. Flags combine with `|`, and can also be written in the pattern, as `(?x)`.

```python
import re
num = re.compile(r"""
    \d+      # whole part
    (\.\d+)? # fraction
""", re.X)
print(num.fullmatch("3.14") is not None)    # True
```

#### re.ASCII

```python
re.ASCII
re.A
```

A flag. Makes `\w`, `\W`, `\b`, `\B`, `\d`, `\D`, `\s` and `\S` match ASCII characters only. `re.A` is its short name. Flags combine with `|`, and can also be written in the pattern, as `(?a)`.

```python
import re
print(re.findall(r"\w+", "café", re.A))    # ['caf']
```

#### re.UNICODE

```python
re.UNICODE
re.U
```

A flag. Makes those classes match Unicode characters. It is the default for string patterns, and is kept for compatibility. `re.U` is its short name. Flags combine with `|`, and can also be written in the pattern, as `(?u)`.

```python
import re
print(re.findall(r"\w+", "café"))    # ['café']
```

#### re.LOCALE

```python
re.LOCALE
re.L
```

A flag. Makes `\w`, `\b` and case-insensitive matching follow the current locale. It is allowed only with bytes patterns. `re.L` is its short name. Flags combine with `|`, and can also be written in the pattern, as `(?l)`.

```python
import re
print(re.findall(rb"\w+", b"abc", re.L))    # [b'abc']
```

#### re.NOFLAG

```python
re.NOFLAG
```

The flag value 0, meaning no flags. It is useful as a default.

```python
import re
flags = re.NOFLAG
print(re.search("a", "abc", flags).start())    # 0
```

#### re.RegexFlag

```python
re.RegexFlag
```

The `enum.IntFlag` class whose members are the flags above.

```python
import re
print(re.I | re.M)    # re.IGNORECASE|re.MULTILINE
```

#### re.Pattern

```python
re.Pattern
```

The type of a compiled pattern, which `re.compile()` returns. It has the methods `search()`, `match()`, `fullmatch()`, `findall()`, `finditer()`, `sub()`, `subn()` and `split()`, each taking optional `pos` and `endpos` arguments where the module functions take flags, and the attributes `pattern`, `flags`, `groups` and `groupindex`.

```python
import re
p = re.compile(r"(?P<x>\d+),(?P<y>\d+)")
print(p.groups, p.groupindex)    # 2 {'x': 1, 'y': 2}
```

#### re.error

```python
re.error
```

Another name for `re.PatternError`, kept for older programs.

```python
import re
print(re.error is re.PatternError)    # True
```

#### re.search

```python
re.search(pattern, string, flags=0)
```

Returns a `Match` object for the first place in the string where the pattern matches, or `None`.

```python
import re
m = re.search(r"(\d+)x(\d+)", "MODE 28 is 640x480 pixels")
if m:
    print(m.group(0), int(m[1]) * int(m[2]))    # 640x480 307200
```

#### re.match

```python
re.match(pattern, string, flags=0)
```

Works as `search()`, but matches only at the start of the string.

```python
import re
print(re.match(r"\d", "a1"), re.match(r"\d", "1a"))    # None <re.Match object; span=(0, 1), match='1'>
```

#### re.fullmatch

```python
re.fullmatch(pattern, string, flags=0)
```

Works as `search()`, but only if the pattern matches the whole string.

```python
import re
print(bool(re.fullmatch(r"[0-9a-f]{3}", "a73")))    # True
```

#### re.findall

```python
re.findall(pattern, string, flags=0)
```

Returns a list of every non-overlapping match. With no groups, each item is the matched text. With one group, each is that group's text. With several, each is a tuple of the groups.

```python
import re
print(re.findall(r"\d+", "a1b22c333"))                 # ['1', '22', '333']
print(re.findall(r"(\w+)=(\w+)", "x=1 y=2"))            # [('x', '1'), ('y', '2')]
```

#### re.finditer

```python
re.finditer(pattern, string, flags=0)
```

Returns an iterator of `Match` objects for every non-overlapping match.

```python
import re
for m in re.finditer(r"\b[A-Z]\w*", "Python on RISC OS"):
    print(m.start(), m.group())
```

#### re.sub

```python
re.sub(pattern, repl, string, count=0, flags=0)
```

Returns the string with each match replaced by `repl`. In a string `repl`, `\1` or `\g<name>` stands for a group's text. `repl` can be a function, which receives each `Match` and returns its replacement. `count` limits the number of replacements, and 0 means all.

```python
import re
print(re.sub(r"(\w+)@(\w+)", r"\2 at \1", "user@host"))           # host at user
print(re.sub(r"\d+", lambda m: str(int(m[0]) * 2), "3 apples"))   # 6 apples
```

#### re.subn

```python
re.subn(pattern, repl, string, count=0, flags=0)
```

Works as `sub()`, but returns a tuple of the new string and the number of replacements.

#### re.split

```python
re.split(pattern, string, maxsplit=0, flags=0)
```

Splits the string at each match. If the pattern has groups, their text is kept in the list too.

```python
import re
print(re.split(r"[,;]\s*", "a, b;c"))       # ['a', 'b', 'c']
```

#### re.compile

```python
re.compile(pattern, flags=0)
```

Compiles a pattern to a `Pattern` object, whose methods `search`, `match`, `fullmatch`, `findall`, `finditer`, `sub`, `subn` and `split` work as the functions above, with optional `pos` and `endpos` arguments in place of the pattern. Compiling once is clearer when a pattern is used many times. `re` also keeps recently used patterns compiled.

```python
import re
WORD = re.compile(r"[a-z]+", re.IGNORECASE)
print(WORD.findall("Hello, World"))     # ['Hello', 'World']
print(WORD.pattern, WORD.flags & re.I != 0)
```

#### re.escape

```python
re.escape(pattern)
```

Returns the string with every special character escaped, so that it matches only itself.

```python
import re
print(re.escape("1+1=2?"))    # 1\+1=2\?
```

#### re.purge

```python
re.purge()
```

Clears the cache of compiled patterns.

#### re.Match

A `Match` object describes one match.

| Method or attribute | Result |
|---|---|
| `group(n=0, ...)`, `m[n]` | The text of group `n` (0 is the whole match), or several as a tuple. A name can stand for `n`. |
| `groups(default=None)` | A tuple of every group's text |
| `groupdict(default=None)` | A dictionary of the named groups |
| `start(n=0)`, `end(n=0)`, `span(n=0)` | Where group `n` begins and ends |
| `expand(template)` | The template with `\1` and `\g<name>` filled in |
| `string`, `re`, `pos`, `endpos`, `lastindex`, `lastgroup` | The string searched, the pattern, and details of the match |

```python
import re
m = re.search(r"(?P<key>\w+)=(?P<value>\w+)", "mode=28")
print(m["key"], m.groupdict(), m.span())    # mode {'key': 'mode', 'value': '28'} (0, 7)
```

#### re.PatternError

The exception raised for an invalid pattern. `re.error` is another name for it. Its attributes `msg`, `pattern`, `pos`, `lineno` and `colno` locate the error.

```python
import re
try:
    re.compile("(unclosed")
except re.PatternError as e:
    print(e)          # missing ), unterminated subpattern at position 0
```

## textwrap

#### textwrap.wrap

```python
textwrap.wrap(text, width=70, **kwargs)
```

Splits a paragraph into lines of at most `width` characters, and returns them as a list. Keyword arguments include `initial_indent`, `subsequent_indent`, `break_long_words` and `break_on_hyphens`.

```python
import textwrap
for line in textwrap.wrap("The game pane is a picture of 640 by 360 pixels.", width=20):
    print(line)
```

#### textwrap.fill

```python
textwrap.fill(text, width=70, **kwargs)
```

Works as `wrap()`, but returns one string with the lines joined by line feeds.

```python
import shutil, textwrap
print(textwrap.fill("A long paragraph " * 10, width=shutil.get_terminal_size().columns))
```

#### textwrap.shorten

```python
textwrap.shorten(text, width, *, placeholder=" [...]", **kwargs)
```

Collapses whitespace and truncates the text at a word boundary so that it fits `width`, ending with the placeholder.

```python
import textwrap
print(textwrap.shorten("Hello  world, this is long", width=15))    # Hello [...]
```

#### textwrap.dedent

```python
textwrap.dedent(text)
```

Removes the whitespace that every line of the text starts with. It is useful for triple-quoted strings indented with the code.

```python
import textwrap
usage = textwrap.dedent("""\
    usage: tool FILE
      -v  verbose
    """)
print(usage)
```

#### textwrap.indent

```python
textwrap.indent(text, prefix, predicate=None)
```

Adds `prefix` to the start of each line that is not only whitespace, or of each line for which `predicate(line)` is true.

```python
import textwrap
print(textwrap.indent("one\ntwo", "> "))
```

#### textwrap.TextWrapper

```python
textwrap.TextWrapper(width=70, **kwargs)
```

The class behind `wrap()` and `fill()`. Its keyword arguments are also attributes that can be changed: `width`, `initial_indent`, `subsequent_indent`, `expand_tabs`, `replace_whitespace`, `drop_whitespace`, `fix_sentence_endings`, `break_long_words`, `break_on_hyphens`, `tabsize`, `max_lines` and `placeholder`. Its methods `wrap(text)` and `fill(text)` work as the module's functions.

```python
import textwrap
w = textwrap.TextWrapper(width=20, initial_indent="* ", subsequent_indent="  ")
print(w.fill("A Python program on ROSLIN is an ordinary Linux process."))
```

## json

The `json` module reads and writes JSON, the text format for data that Declaritive windows and many web services use.

| JSON | Python |
|---|---|
| object | `dict` |
| array | `list` (a `tuple` is written as an array too) |
| string | `str` |
| number | `int` or `float` |
| `true`, `false` | `True`, `False` |
| `null` | `None` |

#### json.dumps

```python
json.dumps(obj, *, skipkeys=False, ensure_ascii=True, check_circular=True, allow_nan=True, cls=None, indent=None, separators=None, default=None, sort_keys=False)
```

Returns the JSON text of an object.

| Parameter | Meaning |
|---|---|
| `indent` | Spaces, or a string, to indent nested values by; `None` writes one line |
| `sort_keys` | Writes the keys of each object in sorted order |
| `ensure_ascii` | When true, escapes every character outside ASCII as `\uXXXX` |
| `separators` | A pair `(item_separator, key_separator)`; `(",", ":")` produces the most compact text |
| `default` | A function that converts an object JSON cannot represent |
| `allow_nan` | When false, raises `ValueError` for `nan` and the infinities |
| `skipkeys` | When true, skips keys that are not strings, numbers, booleans or `None` |

```python
import json
data = {"title": "Pane", "size": [640, 360], "visible": True, "parent": None}
print(json.dumps(data))
print(json.dumps(data, indent=2, sort_keys=True))
```

Errors: `TypeError: Object of type set is not JSON serializable`.

#### json.dump

```python
json.dump(obj, fp, **kwargs)
```

Writes the JSON text of an object to a text file.

```python
import json
with open("/home/settings.json", "w", encoding="utf-8") as f:
    json.dump({"volume": 7}, f, indent=2)
```

#### json.loads

```python
json.loads(s, *, cls=None, object_hook=None, parse_float=None, parse_int=None, parse_constant=None, object_pairs_hook=None)
```

Returns the Python value of a JSON text, given as a `str`, `bytes` or `bytearray`. `object_hook` is called with each decoded object and can return a replacement. `parse_float` can, for example, be `decimal.Decimal`.

```python
import json
v = json.loads('{"w": 640, "h": 360, "tags": ["a", "b"]}')
print(v["w"] * v["h"], v["tags"][1])     # 230400 b
```

Errors: `json.JSONDecodeError`, a subclass of `ValueError`, with `msg`, `doc`, `pos`, `lineno` and `colno`, for example `Expecting value: line 1 column 1 (char 0)`.

#### json.load

```python
json.load(fp, **kwargs)
```

Reads a JSON text from a file and returns its value.

```python
import json
with open("/home/settings.json", encoding="utf-8") as f:
    settings = json.load(f)
```

#### json.JSONDecodeError

The exception raised for invalid JSON. See [json.loads](#jsonloads).

#### json.JSONEncoder

```python
json.JSONEncoder(**kwargs)
```

The class behind `dumps()`. A subclass can override `default(o)` to convert more types, and be passed as `cls`.

```python
import json
class SetEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, set):
            return sorted(o)
        return super().default(o)
print(json.dumps({"ids": {3, 1}}, cls=SetEncoder))    # {"ids": [1, 3]}
```

#### json.JSONDecoder

```python
json.JSONDecoder(**kwargs)
```

The class behind `loads()`. Its `raw_decode(s)` method decodes one value from the start of a string and returns it with the index where it ended.

The command `*Python3 -m json FILE` checks and pretty-prints a JSON file, and `-m json.tool` does the same.

## csv

The `csv` module reads and writes comma-separated values, as spreadsheets export them. Open the file with `newline=""`, so that the module handles line ends itself.

#### csv.reader

```python
csv.reader(csvfile, dialect="excel", **fmtparams)
```

Returns an iterator of rows, each a list of strings. Format parameters include `delimiter`, `quotechar`, `skipinitialspace` and `quoting`.

```python
import csv
with open("/home/scores.csv", newline="", encoding="utf-8") as f:
    for row in csv.reader(f):
        print(row)
```

#### csv.writer

```python
csv.writer(csvfile, dialect="excel", **fmtparams)
```

Returns an object whose `writerow(row)` and `writerows(rows)` write rows, quoting values where needed.

```python
import csv
with open("/home/scores.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["name", "score"])
    w.writerows([["Ann", 31], ["Bob, Jr", 25]])
```

#### csv.DictReader

```python
csv.DictReader(f, fieldnames=None, restkey=None, restval=None, dialect="excel", **kwargs)
```

Returns an iterator of rows as dictionaries, keyed by the first row's names or by `fieldnames`.

```python
import csv
with open("/home/scores.csv", newline="") as f:
    for row in csv.DictReader(f):
        print(row["name"], int(row["score"]))
```

#### csv.DictWriter

```python
csv.DictWriter(f, fieldnames, restval="", extrasaction="raise", dialect="excel", **kwargs)
```

Writes rows given as dictionaries. `writeheader()` writes the names as the first row.

```python
import csv
with open("/home/out.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["x", "y"])
    w.writeheader()
    w.writerow({"x": 1, "y": 2})
```

#### csv.Sniffer

```python
csv.Sniffer()
```

Guesses the format of a CSV text. `sniff(sample)` returns a dialect, and `has_header(sample)` guesses whether the first row contains names.

### csv quoting constants

`csv.QUOTE_MINIMAL` (the default), `csv.QUOTE_ALL`, `csv.QUOTE_NONNUMERIC`, `csv.QUOTE_NONE`, `csv.QUOTE_STRINGS` and `csv.QUOTE_NOTNULL` choose which values are quoted. `csv.Error` is the exception for malformed input.

#### csv.Dialect

```python
csv.Dialect
```

The base class of dialects, which are sets of formatting settings. A subclass sets `delimiter`, `quotechar`, `escapechar`, `doublequote`, `skipinitialspace`, `lineterminator`, `quoting` and `strict`.

```python
import csv
class Semi(csv.excel):
    delimiter = ";"
import sys
csv.writer(sys.stdout, Semi).writerow([1, 2])    # 1;2
```

#### csv.excel

```python
csv.excel
```

The default dialect, which is the CSV that spreadsheets write, with commas, double quotes and `\r\n` line ends. It is registered as `"excel"`.

```python
import csv
print(csv.excel.delimiter)    # ,
```

#### csv.excel_tab

```python
csv.excel_tab
```

The same as `excel`, with tabs between the fields. It is registered as `"excel-tab"`.

```python
import csv
print(repr(csv.excel_tab.delimiter))    # '\t'
```

#### csv.unix_dialect

```python
csv.unix_dialect
```

A dialect with `\n` line ends that quotes every field. It is registered as `"unix"`.

```python
import csv, sys
csv.writer(sys.stdout, "unix").writerow(["a", 1])    # "a","1"
```

#### csv.register_dialect

```python
csv.register_dialect(name, dialect=None, **fmtparams)
```

Registers a dialect under `name`, made from a `Dialect` class, from keyword settings, or from both.

```python
import csv
csv.register_dialect("pipes", delimiter="|")
```

#### csv.unregister_dialect

```python
csv.unregister_dialect(name)
```

Removes a registered dialect. It raises `csv.Error` if no dialect has that name.

```python
import csv
csv.register_dialect("pipes", delimiter="|")
csv.unregister_dialect("pipes")
```

#### csv.get_dialect

```python
csv.get_dialect(name)
```

Returns the registered dialect of that name. It raises `csv.Error` if there is none.

```python
import csv
print(csv.get_dialect("excel").quotechar)    # "
```

#### csv.list_dialects

```python
csv.list_dialects()
```

Returns the names of the registered dialects.

```python
import csv
print(sorted(csv.list_dialects()))    # ['excel', 'excel-tab', 'unix']
```

#### csv.field_size_limit

```python
csv.field_size_limit([new_limit])
```

Returns the largest field that the reader accepts, 131072 characters by default, and sets a new limit if one is given.

```python
import csv
print(csv.field_size_limit())    # 131072
```

#### csv.Error

```python
csv.Error
```

The exception for malformed CSV input and for wrong settings.

```python
import csv
try:
    csv.get_dialect("none")
except csv.Error as e:
    print(e)    # unknown dialect
```

#### csv.QUOTE_MINIMAL

```python
csv.QUOTE_MINIMAL
```

A quoting setting, given as `quoting=`. Quotes only the fields that contain the delimiter, the quote character or a line end. It is the default.

```python
import csv, sys
csv.writer(sys.stdout, quoting=csv.QUOTE_MINIMAL).writerow(["a", 1, None])
```

#### csv.QUOTE_ALL

```python
csv.QUOTE_ALL
```

A quoting setting, given as `quoting=`. Quotes every field.

```python
import csv, sys
csv.writer(sys.stdout, quoting=csv.QUOTE_ALL).writerow(["a", 1, None])
```

#### csv.QUOTE_NONNUMERIC

```python
csv.QUOTE_NONNUMERIC
```

A quoting setting, given as `quoting=`. Writes quotes around every field that is not a number. A reader converts each unquoted field to a float.

```python
import csv, sys
csv.writer(sys.stdout, quoting=csv.QUOTE_NONNUMERIC).writerow(["a", 1, None])
```

#### csv.QUOTE_NONE

```python
csv.QUOTE_NONE
```

A quoting setting, given as `quoting=`. Never quotes. The writer escapes special characters with `escapechar`, which must be set.

```python
import csv, sys
csv.writer(sys.stdout, quoting=csv.QUOTE_NONE, escapechar=chr(92)).writerow(["a", 1, None])
```

#### csv.QUOTE_STRINGS

```python
csv.QUOTE_STRINGS
```

A quoting setting, given as `quoting=`. Quotes every string. A reader converts an empty unquoted field to `None`, and each other unquoted field to a float.

```python
import csv, sys
csv.writer(sys.stdout, quoting=csv.QUOTE_STRINGS).writerow(["a", 1, None])
```

#### csv.QUOTE_NOTNULL

```python
csv.QUOTE_NOTNULL
```

A quoting setting, given as `quoting=`. Quotes every field that is not `None`. A reader converts an empty unquoted field to `None`.

```python
import csv, sys
csv.writer(sys.stdout, quoting=csv.QUOTE_NOTNULL).writerow(["a", 1, None])
```

## See also

- [Strings](04-strings.md)
- [The module catalogue](10-module-catalogue.md#text)
