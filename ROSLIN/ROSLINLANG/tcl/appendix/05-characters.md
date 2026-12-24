# Characters and encodings

Tcl's strings are sequences of Unicode characters. This appendix describes how characters enter and leave Tcl on ROSLIN, the characters that are special in Tcl's syntax, and the ways to write any character in a script.

## Text in and out

| Where | Encoding |
|---|---|
| Scripts read by `tclsh` and by [source](../library/06-files.md#source) | UTF-8, unless `source -encoding` says otherwise |
| Channels: files, pipes, sockets, the standard channels | The system encoding, UTF-8, unless [fconfigure -encoding](../library/07-channels.md#fconfigure) says otherwise |
| File names, the environment, program arguments | UTF-8 |
| `*` command lines and their output, system variables, SWI strings | UTF-8, both ways |
| A line typed at the prompt | UTF-8 where the bytes form a valid sequence; any other byte above 127 is treated as the Latin-1 character with that code, as the Wimp's keys are |
| `gamepane::text` in `!GraphTask` | Latin-1, the RISC OS screen's character set |

The default encoding profile is `strict`, so a byte sequence that is not valid in the channel's encoding is an error when it is read. For older RISC OS text files, which are usually Latin-1, set the encoding to `iso8859-1`, or the profile to `replace` or `tcl8`. See [Encodings](../library/08-binary-and-encodings.md#encodings).

```tcl
set f [open $path r]
fconfigure $f -encoding iso8859-1
```

## Characters special in Tcl

| Character | Meaning | To use it literally |
|---|---|---|
| space, tab | Separate words | Quote or brace the word, or `\ ` |
| newline, `;` | End a command | Quote or brace, or `\n` and `\;` |
| `$` | Variable substitution | `\$`, or braces |
| `[` `]` | Command substitution | `\[` `\]`, or braces |
| `"` | Quotes a word, at its start | `\"`, or braces |
| `{` `}` | Brace a word, at its start | `\{` `\}` |
| `\` | Backslash substitution | `\\` |
| `#` | A comment, where a command starts | `\#`, or quote it |
| `{*}` | Argument expansion, at a word's start | `{\*}` or `"{*}"` |

In RISC OS names, `$` is the root directory and appears in system variable names, so write them in braces in a script, such as `{HostFS::Home.$.Notes}` and `{Obey$Dir}`. See [Dollar signs in a command line](../riscos/01-the-shell.md#dollar-signs-in-a-command-line).

## Writing any character

| Form | Character |
|---|---|
| `\a` `\b` `\f` `\n` `\r` `\t` `\v` | Bell, backspace, form feed, newline, return, tab, vertical tab |
| `\ooo` | Octal, up to `\377` |
| `\xhh` | Hexadecimal, one or two digits |
| `\uhhhh` | Unicode, up to four hexadecimal digits |
| `\Uhhhhhhhh` | Unicode, up to eight hexadecimal digits, up to `\U10FFFF` |
| `[format %c n]` | The character with code `n` |

```tcl
puts "café \U1F600"
scan é %c           ;# 233
```

## Classes

[string is](../library/01-strings.md#string-is) tests characters against Unicode classes, such as `alpha`, `digit`, `space`, `upper` and `wordchar`. Regular expressions have the classes `\w`, `\d` and `\s`, and the bracket classes `[[:alpha:]]` and so on. All of them use Unicode's definitions, so `é` is a letter and `٣` is a digit.

## Normalisation

The same text can be written with different code points. For example, `é` can be one character, U+00E9, or `e` followed by a combining accent, U+0301. [unicode tonfc](../library/01-strings.md#unicode) and the other normalisation forms make such strings compare equal.

## Bytes

Binary data is a string whose characters are all from 0 to 255, one for each byte. Read it from a channel in binary mode, with `rb` or `fconfigure -translation binary`, and convert it with [binary](../library/08-binary-and-encodings.md#binary) and [encoding](../library/08-binary-and-encodings.md#encoding).

## See also

- [Syntax](../language/01-syntax.md)
- [Binary data and encodings](../library/08-binary-and-encodings.md)
