# Strings and binaries

Erlang represents text in two forms: a **string**, which is a list of character codes, and a UTF-8 **binary**. The `string` module works on both, and on mixtures of them called **chardata**. The `unicode` module converts between the forms, and the `binary` module works on binaries as bytes. This chapter describes all three.

## Which form to use

| Form | Example | Suits |
|---|---|---|
| String | `"Grüße"` | Short text, building by prepending, pattern matching on characters |
| UTF-8 binary | `<<"Grüße"/utf8>>`, `~"Grüße"` | Text read from files and the network, text kept in memory, text sent between processes |
| Chardata | `["Grüße", <<", ", "world">>]` | Text being built, before it is written out |

A string uses two machine words, 16 bytes, for each character. A binary uses one to four bytes for each, the size of its UTF-8 encoding. Files and sockets opened in binary mode return binaries.

## The string module

The functions of `string` take chardata and return the same kind they were given where they can. They work on **grapheme clusters**, which are what a reader sees as one character, so `"e\x{301}"` (an e and a combining accent) has length 1.

### Length, case and comparison

| Function | Returns |
|---|---|
| `length(S)` | The number of grapheme clusters |
| `is_empty(S)` | Whether the text is empty |
| `uppercase(S)`, `lowercase(S)`, `titlecase(S)` | The text in another case |
| `casefold(S)` | The text folded for comparing without case |
| `equal(A, B)`, `equal(A, B, IgnoreCase)` | Whether the texts are equal |
| `reverse(S)` | The grapheme clusters in reverse, as a list |

### Finding and splitting

| Function | Returns |
|---|---|
| `find(S, Pattern)`, `find(S, Pattern, trailing)` | The rest of `S` from the first, or last, `Pattern`, or `nomatch` |
| `split(S, Sep)`, `split(S, Sep, all)` | `S` split at the first, or every, `Sep` |
| `lexemes(S, Seps)` | The words of `S`, between any of the separators |
| `replace(S, Pattern, New, all)` | `S` with `Pattern` replaced, as chardata |
| `prefix(S, Prefix)` | The rest of `S` after `Prefix`, or `nomatch` |
| `slice(S, Start, Len)` | Part of `S`, from 0 |
| `next_grapheme(S)`, `next_codepoint(S)` | `[First \| Rest]`, or `[]` |

### Trimming and padding

| Function | Returns |
|---|---|
| `trim(S)`, `trim(S, leading)`, `trim(S, trailing)`, `trim(S, both, Chars)` | `S` without white space, or the given characters, at its ends |
| `pad(S, Len)`, `pad(S, Len, leading)`, `pad(S, Len, both, Char)` | `S` padded to `Len` |
| `chomp(S)` | `S` without a trailing line end |

### Converting to numbers

| Function | Returns |
|---|---|
| `to_integer(S)` | `{Integer, Rest}`, or `{error, Reason}` |
| `to_float(S)` | `{Float, Rest}`, or `{error, Reason}` |

```erlang
string:trim(<<"  hello\n">>)                 % <<"hello">>
string:split("a,b,c", ",", all)              % ["a","b","c"]
string:lexemes("one  two three", " ")        % ["one","two","three"]
string:uppercase(~"grüße")                   % <<"GRÜSSE">>
string:to_integer("42 apples")               % {42," apples"}
string:pad("7", 3, leading, $0)              % ["00","7"]
```

`string:pad/4` returns chardata, which `io:format("~s")` and the file functions accept unchanged. `unicode:characters_to_list/1` or `iolist_to_binary/1` flattens it.

## The unicode module

| Function | Returns |
|---|---|
| `characters_to_binary(Data)` | UTF-8 binary from chardata, or `{error, ...}` / `{incomplete, ...}` |
| `characters_to_binary(Data, In, Out)` | The same, between `latin1`, `utf8`, `utf16`, `utf32` |
| `characters_to_list(Data)` | A string from chardata |
| `characters_to_nfc_binary/1`, `characters_to_nfd_list/1`, and the `nfkc`, `nfkd` forms | Text in a Unicode normal form |
| `bom_to_encoding(Bin)` | The encoding a byte-order mark indicates |

OTP 29's `unicode` follows Unicode 17.

```erlang
unicode:characters_to_binary("Grüße")        % <<"Grüße"/utf8>>
unicode:characters_to_list(<<"Grüße"/utf8>>) % [71,114,252,223,101]
```

## The binary module

`binary` treats a binary as bytes, with no regard to characters.

| Function | Returns |
|---|---|
| `split(Bin, Pattern)`, `split(Bin, Pattern, [global])` | The binary split at a byte pattern |
| `replace(Bin, Pattern, New, [global])` | The pattern replaced |
| `match(Bin, Pattern)`, `matches(Bin, Pattern)` | `{Position, Length}` of the first, or every, match |
| `part(Bin, Pos, Len)` | Part of the binary, from 0 |
| `at(Bin, Pos)` | The byte at `Pos` |
| `first(Bin)`, `last(Bin)` | The first and last byte |
| `copy(Bin)`, `copy(Bin, N)` | A separate copy, or N copies joined |
| `encode_hex(Bin)`, `encode_hex(Bin, lowercase)`, `decode_hex(Hex)` | Hexadecimal text, and back |
| `encode_unsigned(N)`, `decode_unsigned(Bin)` | An integer as big-endian bytes, and back |
| `longest_common_prefix(Bins)` | The length the binaries share at their start |
| `bin_to_list(Bin)`, `list_to_bin(List)` | Between binaries and byte lists |
| `compile_pattern(Patterns)` | A pattern to reuse in the functions above |

```erlang
binary:split(<<"a\nb\nc">>, <<"\n">>, [global])   % [<<"a">>,<<"b">>,<<"c">>]
binary:encode_hex(<<255, 1>>)                      % <<"FF01">>
```

## Building text

Text is built faster as an iolist than by joining binaries or lists one at a time, because nothing is copied until it is written or converted:

```erlang
Line = [Name, ": ", integer_to_binary(Count), "\n"],
file:write(Fd, Line),
Whole = iolist_to_binary(Line).
```

`io_lib:format/2` returns formatted text as chardata; see [Input, output and formatting](05-io-and-formatting.md#io_lib).

## Regular expressions

The `re` module matches Perl-compatible regular expressions; see [Other modules](11-other-modules.md#re).

## See also

- [Data types](../language/02-data-types.md#bit-strings-and-binaries)
- [Pattern matching](../language/03-pattern-matching.md#binaries)
