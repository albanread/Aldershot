# Binary data and encodings

A Tcl string holds characters. Binary data, such as the bytes of a file or of a RISC OS block, is held as a string whose characters are all in the range 0 to 255, one character to each byte. This chapter describes [binary](#binary), which packs and unpacks such data, [encoding](#encoding), which converts between characters and bytes, and [zlib](#zlib), which compresses data.

## The binary command

### binary

```tcl
binary format formatString ?arg ...?
binary scan string formatString ?varName ...?
binary encode format ?options? data
binary decode format ?options? data
```

#### binary format

```tcl
binary format formatString ?arg ...?
```

Returns binary data made from the arguments according to `formatString`. Each field of the format is a type letter, optionally followed by a count, which is a number, or `*` for all the remaining data.

| Type | Field |
|---|---|
| `a` | Bytes of a string, padded with zero bytes to the count |
| `A` | Bytes of a string, padded with spaces |
| `b` `B` | A string of `0` and `1` as bits, low bit first or high bit first in each byte |
| `h` `H` | A string of hexadecimal digits, low nibble first or high nibble first |
| `c` | 8-bit integers |
| `s` `S` `t` | 16-bit integers: little-endian, big-endian, native |
| `i` `I` `n` | 32-bit integers: little-endian, big-endian, native |
| `w` `W` `m` | 64-bit integers: little-endian, big-endian, native |
| `f` `r` `R` | 32-bit floats: native, little-endian, big-endian |
| `d` `q` `Q` | 64-bit floats: native, little-endian, big-endian |
| `x` | Zero bytes, as many as the count |
| `X` | Move back by the count of bytes |
| `@` | Move to the absolute position given by the count |

For the numeric types, the count is the number of values, and the argument is a list when the count is given. Both ROSLIN's processors are little-endian, so the native types are the little-endian ones.

```tcl
binary format i 1                  ;# the bytes 01 00 00 00
binary format a4x2 "OK"            ;# O K and four zero bytes
binary format H* 48656c6c6f        ;# Hello
binary format s3 {1 2 3}           ;# three 16-bit integers
```

Errors: `not enough arguments for all format specifiers`. `bad field specifier "z"`.

See also: [binary](#binary), [binary scan](#binary-scan).

#### binary scan

```tcl
binary scan string formatString ?varName ...?
```

Reads the binary `string` according to `formatString`, which has the same fields as for [binary format](#binary-format), and stores each value in the next variable. It returns the number of variables set. A `u` after a numeric type letter reads the values as unsigned.

```tcl
binary scan [binary format i 300] i n     ;# 1; n is 300
binary scan "\xff" cu b                   ;# 1; b is 255
binary scan $header a4i magic size
```

This is the usual way to read a RISC OS data structure taken from a block with [riscos::block get](../riscos/02-the-riscos-package.md#riscosblock).

See also: [binary](#binary), [binary format](#binary-format), [binary encode](#binary-encode).

#### binary encode

```tcl
binary encode format ?options? data
```

Returns `data` as text in one of these forms:

| Format | Options | Result |
|---|---|---|
| `base64` | `-maxlen length`, `-wrapchar char` | Base 64. With `-maxlen`, lines are limited to that length and joined with `-wrapchar`, a newline by default. |
| `hex` | | Two hexadecimal digits for each byte |
| `uuencode` | `-maxlen length`, `-wrapchar char` | Uuencoded lines, 61 characters long by default |

```tcl
binary encode base64 "Hello"     ;# SGVsbG8=
binary encode hex "Hi"           ;# 4869
```

See also: [binary](#binary), [binary scan](#binary-scan), [binary decode](#binary-decode).

#### binary decode

```tcl
binary decode format ?-strict? data
```

Returns the bytes encoded in `data`. `format` is `base64`, `hex` or `uuencode`. With `-strict`, a character that is not part of the encoding, including white space, is an error. Without it, such characters are skipped.

See also: [binary](#binary), [binary encode](#binary-encode).

## Encodings

An encoding is a rule for converting characters to bytes. Tcl converts automatically at the edges of the program. Channels have an `-encoding`, and file names and environment variables use the system encoding. On ROSLIN the system encoding is UTF-8, as it is for every Linux program, and text passed to RISC OS through the riscos package is UTF-8 too.

### encoding

```tcl
encoding subcommand ?arg ...?
```

#### encoding convertfrom

```tcl
encoding convertfrom ?-profile profile? ?-failindex varName? ?encodingName? data
```

Decodes the bytes in `data` from `encodingName`, by default the system encoding, and returns the characters.

```tcl
encoding convertfrom utf-8 "\xc3\xa9"         ;# é
encoding convertfrom iso8859-1 "\xe9"          ;# é
```

See also: [encoding](#encoding), [encoding convertto](#encoding-convertto).

#### encoding convertto

```tcl
encoding convertto ?-profile profile? ?-failindex varName? ?encodingName? string
```

Encodes `string` into bytes in `encodingName` and returns them.

```tcl
string length [encoding convertto utf-8 "é"]   ;# 2
```

See also: [encoding](#encoding), [encoding convertfrom](#encoding-convertfrom), [encoding dirs](#encoding-dirs).

#### encoding dirs

```tcl
encoding dirs ?directoryList?
```

Sets or returns the directories that are searched for encoding files. On ROSLIN they are in `!Tcl`'s `lib/tcl9.1/encoding`.

See also: [encoding](#encoding), [encoding convertto](#encoding-convertto), [encoding names](#encoding-names).

#### encoding names

```tcl
encoding names
```

Returns the names of the available encodings, such as `utf-8`, `iso8859-1`, `cp1252`, `ascii`, `identity`, `shiftjis` and many more.

See also: [encoding](#encoding), [encoding dirs](#encoding-dirs), [encoding profiles](#encoding-profiles).

#### encoding profiles

```tcl
encoding profiles
```

Returns the names of the encoding profiles: `strict`, `tcl8` and `replace`.

| Profile | When a byte or character cannot be converted |
|---|---|
| `strict` | It is an error. With `-failindex`, the conversion stops instead, and the index of the failure is stored in the variable, or -1 if there was none. |
| `tcl8` | Tcl 8's behaviour: an invalid byte becomes the character with the same code (from UTF-8, a byte that CP1252 defines becomes that CP1252 character), and a character that the encoding lacks becomes the encoding's replacement character, usually `?` |
| `replace` | It is replaced: by U+FFFD when decoding, and by the encoding's replacement character when encoding |

Errors with `strict`: `unexpected byte sequence starting at index 0: '\xFF'`. `unexpected character at index 3: 'U+000100'`. The error code is `TCL ENCODING ILLEGALSEQUENCE` and the index.

See also: [encoding](#encoding), [encoding names](#encoding-names), [encoding system](#encoding-system).

#### encoding system

```tcl
encoding system ?encodingName?
```

Sets or returns the system encoding.

See also: [encoding](#encoding), [encoding profiles](#encoding-profiles), [encoding user](#encoding-user).

#### encoding user

```tcl
encoding user
```

Returns the encoding of the user's locale, as the environment specifies it.

See also: [encoding](#encoding), [encoding system](#encoding-system).

### RISC OS text and Latin-1

Older RISC OS files are often in Latin-1 (ISO 8859-1), and their text may contain characters from 128 to 255 that are not valid UTF-8. Read such a file with the right encoding:

```tcl
set f [open $path r]
fconfigure $f -encoding iso8859-1
set text [read $f]
close $f
```

See [Characters and encodings](../appendix/05-characters.md).

## Compression

### zlib

```tcl
zlib subcommand ?arg ...?
```

Compresses and decompresses data with the zlib library, and computes checksums.

| Subcommand | Result |
|---|---|
| `adler32 data ?start?` | The Adler-32 checksum of the bytes |
| `crc32 data ?start?` | The CRC-32 checksum of the bytes |
| `compress data ?level?` | The data in zlib format. `level` is from 0 to 9. |
| `decompress data ?bufferSize?` | The data decompressed from zlib format |
| `deflate data ?level?` | The data as a raw deflate stream |
| `inflate data ?bufferSize?` | The data decompressed from a raw deflate stream |
| `gzip data ?-level level? ?-header dict?` | The data in gzip format. The header dictionary may contain `comment`, `crc`, `filename`, `os`, `time` and `type`. |
| `gunzip data ?-headerVar varName?` | The data decompressed from gzip format, with its header stored in the variable |
| `push mode channel ?options?` | Pushes a transformation onto a channel. `mode` is `compress`, `decompress`, `deflate`, `inflate`, `gzip` or `gunzip`. The options are `-dictionary`, `-header`, `-level` and `-limit`. |
| `stream mode ?options?` | Creates a streaming command for data that arrives in pieces |

A stream command, created by `zlib stream`, has the subcommands `add`, `checksum`, `close`, `eof`, `finalize`, `flush`, `fullflush`, `get`, `header`, `put` and `reset`.

```tcl
set packed [zlib gzip $text -level 9]
set text2 [zlib gunzip $packed]

set in [open archive.gz rb]
zlib push gunzip $in
set contents [read $in]
close $in
```

Errors: zlib's own messages, such as `invalid stored block lengths`, for data that is not in the expected format.

See also: [binary](#binary), [chan push](07-channels.md#chan-push), [zipfs](06-files.md#zipfs).

## See also

- [Strings](01-strings.md)
- [Channels](07-channels.md)
- [SWIs and memory](../riscos/04-swis-and-memory.md)
