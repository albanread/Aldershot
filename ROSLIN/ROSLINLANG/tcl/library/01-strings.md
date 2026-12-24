# Strings

This chapter describes the commands that build, examine and change strings: the [string](#string) ensemble, [append](#append), [format](#format), [scan](#scan), [subst](#subst), [unicode](#unicode) and [tcl::prefix](#tclprefix). Regular expressions are described in [Regular expressions](02-regular-expressions.md), and [split](03-lists.md#split), [join](03-lists.md#join) and [concat](03-lists.md#concat) are described with the list commands.

Character positions count from 0 and accept the index forms `end`, `end-N` and `M+N`. See [Indices](../language/02-values.md#indices).

## The string command

### string

```tcl
string subcommand ?arg ...?
```

An ensemble of string operations. A subcommand may be abbreviated to any unique prefix. Each subcommand is described below.

#### string cat

```tcl
string cat ?string ...?
```

Returns the strings joined together with nothing between them. With no arguments it returns an empty string.

```tcl
string cat "abc" 123 "def"      ;# abc123def
```

See also: [string](#string), [string compare](#string-compare).

#### string compare

```tcl
string compare ?-nocase? ?-length length? string1 string2
```

Compares the strings character by character, by Unicode code point. It returns -1, 0 or 1 as `string1` is less than, equal to or greater than `string2`. `-nocase` ignores case. `-length` compares only the first `length` characters.

```tcl
string compare apple banana     ;# -1
```

See also: [string](#string), [string cat](#string-cat), [string equal](#string-equal).

#### string equal

```tcl
string equal ?-nocase? ?-length length? string1 string2
```

Returns 1 if the strings are equal, otherwise 0. The options are as for [string compare](#string-compare).

See also: [string](#string), [string compare](#string-compare), [string first](#string-first).

#### string first

```tcl
string first needleString haystackString ?startIndex?
```

Returns the index of the first occurrence of `needleString` in `haystackString`, at or after `startIndex`, or -1 if there is none.

```tcl
string first o "hello world"      ;# 4
string first o "hello world" 5    ;# 7
```

See also: [string](#string), [string equal](#string-equal), [string index](#string-index).

#### string index

```tcl
string index string charIndex
```

Returns the character at `charIndex`, or an empty string if the index is outside the string.

See also: [string](#string), [string first](#string-first), [string insert](#string-insert).

#### string insert

```tcl
string insert string index insertString
```

Returns `string` with `insertString` inserted at `index`. With an index counted from the start, the first inserted character ends up at that index. With an index counted from `end`, the last inserted character ends up at that index. Therefore `0` prepends and `end` appends.

```tcl
string insert "hello" 0 ">> "        ;# >> hello
string insert "hello" end "!"        ;# hello!
string insert "hello" 2 "--"         ;# he--llo
```

See also: [string](#string), [string index](#string-index), [string is](#string-is).

#### string is

```tcl
string is class ?-strict? ?-failindex varName? string
```

Returns 1 if every character of `string` belongs to `class`, otherwise 0. An empty string passes every class unless `-strict` is given. With `-failindex`, a failing test stores the index of the first character that failed in `varName`.

| Class | A character, or the whole string, that is |
|---|---|
| `alnum` | A Unicode letter or digit |
| `alpha` | A Unicode letter |
| `ascii` | Below U+0080 |
| `boolean` | A boolean value, as a whole |
| `control` | A Unicode control character |
| `dict` | A well-formed dictionary, as a whole |
| `digit` | A Unicode decimal digit |
| `double` | A floating-point number, as a whole |
| `entier` | An integer of any size, as a whole |
| `false` | A false boolean, as a whole |
| `graph` | A printing character other than space |
| `integer` | An integer of any size, as a whole. The same as `entier`. |
| `list` | A well-formed list, as a whole |
| `lower` | A lower-case letter |
| `print` | A printing character, including space |
| `punct` | A punctuation character |
| `space` | White space |
| `true` | A true boolean, as a whole |
| `upper` | An upper-case letter |
| `wideinteger` | An integer within the 64-bit range, as a whole |
| `wordchar` | A letter, digit or connector punctuation such as `_` |
| `xdigit` | A hexadecimal digit |

```tcl
string is integer -strict "42"     ;# 1
string is integer -strict ""       ;# 0
string is alpha -failindex i "abc1d"   ;# 0, and i is 3
```

See also: [string](#string), [string insert](#string-insert), [string last](#string-last).

#### string last

```tcl
string last needleString haystackString ?lastIndex?
```

Returns the index of the start of the last occurrence of `needleString` that begins at or before `lastIndex`, or -1.

See also: [string](#string), [string is](#string-is), [string length](#string-length).

#### string length

```tcl
string length string
```

Returns the number of characters in `string`.

See also: [string](#string), [string last](#string-last), [string map](#string-map).

#### string map

```tcl
string map ?-nocase? mapping string
```

Replaces substrings. `mapping` is a dictionary-shaped list of `from to` pairs. Tcl scans `string` from left to right. At each position it tries the pairs in order, replaces the first `from` that matches with its `to`, and continues after the replaced text. Replaced text is never scanned again.

```tcl
string map {& &amp; < &lt; > &gt;} "a < b & c"     ;# a &lt; b &amp; c
string map {abc 1 ab 2 a 3} "abcab"                 ;# 12
```

See also: [string](#string), [string length](#string-length), [string match](#string-match).

#### string match

```tcl
string match ?-nocase? pattern string
```

Returns 1 if `string` matches the glob pattern `pattern`, otherwise 0.

| Pattern | Matches |
|---|---|
| `*` | Any run of characters, including none |
| `?` | Any one character |
| `[chars]` | One of the characters. `[a-z]` is a range. |
| `\x` | The character `x` itself |

```tcl
string match *.tcl report.tcl     ;# 1
string match {[A-Z]*} hello       ;# 0
```

Glob patterns are also used by [switch -glob](../language/05-control-flow.md#switch), [lsearch -glob](03-lists.md#lsearch), [glob](06-files.md#glob) and many `names` subcommands. RISC OS wildcards are different. See [riscos::file list](../riscos/02-the-riscos-package.md#riscosfile).

See also: [string](#string), [string map](#string-map), [string range](#string-range).

#### string range

```tcl
string range string first last
```

Returns the characters from `first` to `last` inclusive. Indices beyond the string are clamped to it. If `last` is before `first`, the result is empty.

```tcl
string range "hello world" 6 end    ;# world
```

See also: [string](#string), [string match](#string-match), [string repeat](#string-repeat).

#### string repeat

```tcl
string repeat string count
```

Returns `string` repeated `count` times.

See also: [string](#string), [string range](#string-range), [string replace](#string-replace).

#### string replace

```tcl
string replace string first last ?newString?
```

Returns `string` with the characters from `first` to `last` removed, and `newString` inserted in their place.

```tcl
string replace "hello world" 0 4 "goodbye"    ;# goodbye world
```

See also: [string](#string), [string repeat](#string-repeat), [string reverse](#string-reverse).

#### string reverse

```tcl
string reverse string
```

Returns the characters of `string` in reverse order.

See also: [string](#string), [string replace](#string-replace), [string tolower](#string-tolower).

#### string tolower

```tcl
string tolower string ?first? ?last?
```

Returns `string` with its letters in lower case. With `first`, and optionally `last`, only that range is changed.

See also: [string](#string), [string reverse](#string-reverse), [string totitle](#string-totitle).

#### string totitle

```tcl
string totitle string ?first? ?last?
```

Returns `string` with its first character in title case and the rest in lower case.

See also: [string](#string), [string tolower](#string-tolower), [string toupper](#string-toupper).

#### string toupper

```tcl
string toupper string ?first? ?last?
```

Returns `string` with its letters in upper case.

See also: [string](#string), [string totitle](#string-totitle), [string trim](#string-trim).

#### string trim

```tcl
string trim string ?chars?
```

Returns `string` with every character in `chars` removed from both ends. `chars` defaults to white space.

```tcl
string trim "  padded  "          ;# padded
string trim "--name--" -          ;# name
```

See also: [string](#string), [string toupper](#string-toupper), [string trimleft](#string-trimleft).

#### string trimleft

```tcl
string trimleft string ?chars?
```

As [string trim](#string-trim), at the start only.

See also: [string](#string), [string trim](#string-trim), [string trimright](#string-trimright).

#### string trimright

```tcl
string trimright string ?chars?
```

As [string trim](#string-trim), at the end only.

```tcl
string trimright "line\n" \n      ;# line
```

See also: [string](#string), [string trimleft](#string-trimleft), [string wordend](#string-wordend).

#### string wordend

```tcl
string wordend string charIndex
```

Returns the index just after the end of the word that contains the character at `charIndex`. A word is a run of letters, digits and connector punctuation, or else a single other character.

See also: [string](#string), [string trimright](#string-trimright), [string wordstart](#string-wordstart).

#### string wordstart

```tcl
string wordstart string charIndex
```

Returns the index of the first character of the word that contains the character at `charIndex`.

See also: [string](#string), [string wordend](#string-wordend).

## Building strings

### append

```tcl
append varName ?value ...?
```

Appends each value to the variable `varName`, creating it if needed, and returns the new value. It is faster than `set v $v$x` for a growing string.

```tcl
set s "Hello"
append s ", " "world"     ;# Hello, world
```

On ROSLIN, `Append` with a capital letter is RISC OS's `*Append` command. See [The shell](../riscos/01-the-shell.md#the-rule-for-names-that-clash).

See also: [lappend](03-lists.md#lappend), [string cat](#string-cat).

### format

```tcl
format formatString ?arg ...?
```

Returns a string made from `formatString`, with each conversion specifier replaced by the next argument, formatted. It works as C's `sprintf` does, with the differences listed below.

A specifier has these parts, in order:

1. `%`.
2. An optional position, `N$`, which takes the `N`th argument. Either every specifier has a position or none does.
3. Optional flags: `-` (left-justify), `+` (always a sign), space (a space before a positive number), `0` (pad with zeros), `#` (an alternative form: a `0x` or `0b` prefix, or a decimal point that is always shown).
4. An optional minimum width, or `*` to take it from an argument.
5. An optional precision, `.N`, or `.*`: the digits after the decimal point, the significant digits for `g`, or the most characters of a string.
6. An optional size: `h` (16 bits), `l`, `j` or `q` (64 bits), `z` or `t` (the size of a pointer), `ll` or `L` (no limit). Without one, an integer is truncated to 32 bits.
7. The conversion character.

| Conversion | Output |
|---|---|
| `d`, `i` | A signed decimal integer |
| `u` | An unsigned decimal integer |
| `o` | An unsigned octal integer |
| `x`, `X` | An unsigned hexadecimal integer, in lower or upper case |
| `b` | An unsigned binary integer |
| `c` | The Unicode character whose code is the integer |
| `s` | The string unchanged |
| `f` | A number as `ddd.ddd`, with 6 decimals by default |
| `e`, `E` | A number in scientific notation |
| `g`, `G` | `%e` or `%f`, whichever is shorter, without trailing zeros |
| `a`, `A` | A double in hexadecimal notation, `0x1.yyyp+zz` |
| `p` | The same as `0x%zx` |
| `%` | A `%` sign |

```tcl
format "%-8s|%5.2f|%04d" name 3.14159 42      ;# name    | 3.14|0042
format "%x %#x %b" 255 255 5                   ;# ff 0xff 101
format {%2$s %1$s} world hello                 ;# hello world
format "%c" 0x263A                             ;# ☺
```

Unlike `sprintf`, `format` works with Unicode characters, has no `%n`, takes an integer for `%c`, and ignores the size modifiers for floating-point values. Without `ll`, a large integer is truncated to 32 bits, so use `%lld` or `%Ld` for integers of any size.

Errors: `not enough arguments for all format specifiers`. `bad field specifier "y"`. `expected integer but got "x"`.

See also: [scan](#scan), [binary format](08-binary-and-encodings.md#binary-format).

### scan

```tcl
scan string format ?varName ...?
```

Reads `string` according to `format`, as C's `sscanf` does. With variable names, it stores each converted value in the next variable and returns the number of conversions made, or -1 if the input ran out before the first. Without variable names, it returns a list of the values.

| Conversion | Reads |
|---|---|
| `d` | A decimal integer |
| `o` | An octal integer |
| `x`, `X` | A hexadecimal integer |
| `b` | A binary integer |
| `u` | A decimal integer, stored as unsigned |
| `i` | An integer whose base is given by its prefix |
| `c` | One character, stored as its code. White space is not skipped first. |
| `s` | Characters up to the next white space |
| `e`, `f`, `g`, `E`, `G` | A floating-point number |
| `[chars]` | The longest run of characters in the set. `[^chars]` reads those not in it. |
| `n` | Reads nothing, and stores the number of characters read so far |

A `*` after the `%` reads a value and discards it. A width limits how many characters a conversion reads. The size modifiers are as for [format](#format), and limit the range of an integer.

```tcl
scan "12:34:56" "%d:%d:%d" h m s      ;# 3
scan "width=640" {width=%d}           ;# 640
scan A %c                             ;# 65
```

See also: [format](#format), [regexp](02-regular-expressions.md#regexp), [binary scan](08-binary-and-encodings.md#binary-scan).

### subst

```tcl
subst ?-nobackslashes? ?-nocommands? ?-novariables? string
subst ?-backslashes? ?-commands? ?-variables? string
```

Performs backslash, command and variable substitution on `string`, as Tcl does in a quoted word, and returns the result. The negative options turn one kind of substitution off. The positive options turn on only the kinds named. The two kinds of option cannot be mixed.

```tcl
set name Ada
subst {Hello, $name! [string length $name] letters.}   ;# Hello, Ada! 3 letters.
subst -nocommands {Cost: [not run] $name}              ;# Cost: [not run] Ada
```

A [break](../language/05-control-flow.md#break) inside a substituted command stops the substitution and returns the result so far. A [continue](../language/05-control-flow.md#continue) substitutes an empty string for that command.

See also: [eval](../language/06-procedures.md#eval).

### unicode

```tcl
unicode function ?-profile profile? string
```

Returns `string` in a Unicode normalisation form. Normalisation makes strings that look the same, such as a letter with a combining accent and the same letter precomposed, compare equal.

| Function | Form |
|---|---|
| `tonfc` | Normalisation Form C: composed |
| `tonfd` | Normalisation Form D: decomposed |
| `tonfkc` | Normalisation Form KC: compatibility characters replaced, then composed |
| `tonfkd` | Normalisation Form KD: compatibility characters replaced and decomposed |

`-profile` selects the treatment of an invalid character: `strict` raises an error, and `replace` substitutes U+FFFD.

```tcl
string length [unicode tonfd "é"]     ;# 2
string length [unicode tonfc "é"]    ;# 1
```

See also: [subst](#subst), [scan](#scan).

## Prefixes

### tcl::prefix

```tcl
tcl::prefix all table string
tcl::prefix longest table string
tcl::prefix match ?options? table string
```

Works with lists of words and abbreviations of them, as commands do with their subcommands and options.

| Subcommand | Result |
|---|---|
| `all table string` | Every element of `table` that starts with `string` |
| `longest table string` | The longest common prefix of the elements that start with `string` |
| `match ?options? table string` | The element of `table` that `string` is an exact or unique abbreviation of |

The options of `match` are `-exact` (accept only exact matches), `-message string` (the word used in the error message, by default `option`) and `-error options` (the options of the error raised, or an empty list to return an empty string instead).

```tcl
tcl::prefix match {apple banana cherry} ba       ;# banana
tcl::prefix all {read readable reader} read      ;# read readable reader
```

Errors: `bad option "x": must be apple, banana, or cherry`. `ambiguous option "re": must be ...`.

See also: [string](#string), [lsearch](03-lists.md#lsearch).

## See also

- [Regular expressions](02-regular-expressions.md)
- [Lists](03-lists.md)
- [Binary data and encodings](08-binary-and-encodings.md)
