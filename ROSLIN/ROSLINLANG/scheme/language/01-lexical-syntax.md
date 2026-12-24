# Lexical syntax

A Scheme program is text that the reader, the procedure [`read`](../library/10-reading-and-writing.md#read), turns into data: numbers, symbols, strings, lists and the rest. The same text is both a program and a written form of data. This chapter describes how each kind of datum is written. The [data types chapter](02-data-types.md) describes the values themselves.

## Characters and lines

Source text is Unicode. Files are read as UTF-8 by default. In the IDE, text you type arrives in the engine as UTF-8, converted from RISC OS's Latin-1. The [character set appendix](../appendix/05-character-set.md) describes the conversions.

Spaces, tabs, line breaks and form feeds separate tokens. Line breaks have no other meaning, so a form may run over any number of lines.

## Comments

| Form | Meaning |
|---|---|
| `; text` | A comment to the end of the line. |
| `#\| text \|#` | A block comment. Block comments may be nested. |
| `#;datum` | A datum comment, which skips the next whole datum. It is an easy way to disable one form. |

```scheme
(define (area r)
  ;; the area of a circle
  #| this block
     is ignored |#
  (* 3.14159 r r #;(this is ignored too)))
```

## Delimiters

A token ends at white space, at a parenthesis or square bracket, at a double quote, at `;` or at `#`. Parentheses `()` and square brackets `[]` both enclose lists, and must be matched by the same kind. By custom, square brackets mark clauses and bindings:

```scheme
(let ([x 1] [y 2])
  (cond [(> x y) 'x] [else 'y]))
```

## Identifiers

An identifier is a name, written as a sequence of letters, digits and these characters: `! $ % & * / : < = > ? ^ _ ~ + - . @`. It must not start with a character that can start a number. The special identifiers `+`, `-` and `...` are allowed on their own, as is anything starting with `->`. Chez Scheme also accepts names that R6RS does not, such as `1+` and `-1+`.

Identifiers are case-sensitive, so `List` and `list` are different. The directive `#!fold-case` makes the rest of the port fold identifiers to lower case, and `#!no-fold-case` turns that off. The parameter [`case-sensitive`](11-evaluation-and-environments.md#case-sensitive) sets the default.

A symbol can contain any characters if it is written with vertical bars or a backslash escape. For example, `|hello world|` and `hello\x20;world` are both the symbol whose name is `hello world`.

When an identifier is evaluated, it is a variable reference or a keyword. When it is quoted, it is a symbol.

## Booleans

`#t` and `#true` are true, and `#f` and `#false` are false. Only `#f` counts as false in a test.

## Numbers

| Written | Value |
|---|---|
| `42`, `-7`, `+3` | Exact integers, of any size. |
| `1/3`, `-22/7` | Exact ratios. |
| `3.14`, `1e10`, `-0.5`, `.5` | Inexact reals, flonums. |
| `+inf.0`, `-inf.0`, `+nan.0` | Infinities and NaN. |
| `1+2i`, `0.5-1.5i`, `+i` | Complex numbers. |
| `1@1.5707963` | A complex number in polar form: magnitude `@` angle. |
| `#x1F`, `#b1010`, `#o17`, `#d99` | Hexadecimal, binary, octal and decimal. |
| `#36rZZ` | A number in any base from 2 to 36, a Chez Scheme extension. |
| `#e1.5`, `#i3/4` | Forced exact (`3/2`) or inexact (`0.75`). |

The prefixes may be combined, as `#x#e1F`. Letters in hexadecimal and other bases may be upper or lower case.

## Characters

A character is written `#\` followed by the character, or by its name, or by `x` and its hexadecimal scalar value.

| Written | Character |
|---|---|
| `#\a`, `#\A`, `#\(` | The character itself. |
| `#\x41` | U+0041, `A`. |
| `#\space` | Space, U+0020. |
| `#\newline`, `#\linefeed` | Line feed, U+000A. |
| `#\tab` | Tab, U+0009. |
| `#\return` | Carriage return, U+000D. |
| `#\nul` | U+0000. |
| `#\alarm`, `#\bel` | U+0007. |
| `#\backspace` | U+0008. |
| `#\vtab`, `#\vt` | Vertical tab, U+000B. |
| `#\page` | Form feed, U+000C. |
| `#\esc` | Escape, U+001B. |
| `#\delete`, `#\rubout` | Delete, U+007F. |
| `#\nel` | Next line, U+0085. |
| `#\ls` | Line separator, U+2028. |

[`char-name`](../library/05-characters-and-strings.md#char-name) can add further names.

## Strings

A string is written between double quotes. Inside, a backslash starts an escape.

| Escape | Character |
|---|---|
| `\"` | A double quote. |
| `\\` | A backslash. |
| `\n`, `\t`, `\r` | Line feed, tab, carriage return. |
| `\a`, `\b`, `\f`, `\v` | Alarm, backspace, form feed, vertical tab. |
| `\x3BB;` | The character with that hexadecimal scalar value, ended by `;`. |
| `\` then a line break | Skips the line break and the white space around it, so a long string can continue on the next line. |

```scheme
"say \"hi\"\n"
"Greek lambda: \x3BB;"
```

## Lists and pairs

A list is written as its elements in parentheses or brackets: `(1 2 3)`. The empty list is `()`. A pair whose cdr is not a list is written with a dot, as `(a . b)`, and an improper list is written as `(1 2 . 3)`.

## Vectors and other aggregates

| Written | Datum |
|---|---|
| `#(1 2 3)` | A vector. |
| `#3(a)` | A vector of length 3 whose elements are all `a`, because the last element is repeated. This is a Chez Scheme extension. |
| `#vu8(1 2 255)` | A bytevector. |
| `#vfx(1 2 3)` | An fxvector. |
| `#vfl(1.0 2.0)` | An flvector. |
| `#vs(…)` | A stencil vector, as Chez Scheme writes it. |
| `#&obj` | A box containing `obj`. |
| `#[name field ...]` | A record, read through [`record-reader`](07-records.md#record-reader). |
| `#{pretty unique}` | A gensym. |

Vectors and bytevectors must be quoted when evaluated, unless [`self-evaluating-vectors`](11-evaluation-and-environments.md#self-evaluating-vectors) is set.

## Quotation abbreviations

| Written | Read as |
|---|---|
| `'datum` | `(quote datum)` |
| `` `datum `` | `(quasiquote datum)` |
| `,datum` | `(unquote datum)` |
| `,@datum` | `(unquote-splicing datum)` |
| `#'datum` | `(syntax datum)` |
| `` #`datum `` | `(quasisyntax datum)` |
| `#,datum` | `(unsyntax datum)` |
| `#,@datum` | `(unsyntax-splicing datum)` |

## Shared structure

`#n=datum` labels a datum with the number `n`, and `#n#` refers to it again. This writes shared and cyclic structure, as [`write`](../library/10-reading-and-writing.md#write) does when [`print-graph`](../library/10-reading-and-writing.md#print-graph) is set:

```scheme
'#0=(a b . #0#)        ; a cyclic list of a and b
```

## Directives

| Directive | Meaning |
|---|---|
| `#!r6rs` | The rest of the port follows R6RS strictly, and Chez Scheme's extensions to the syntax are errors. |
| `#!chezscheme` | Chez Scheme's extensions are allowed again. This is the default. |
| `#!fold-case`, `#!no-fold-case` | Fold identifiers and character names to lower case, or stop doing so. |
| `#!eof` | The end-of-file object as a datum. |
| `#!bwp` | The broken-weak-pointer object. |
| `#!base-rtd` | The base record-type descriptor. |

A `#!` at the very start of a file followed by a space or `/`, as in `#! /usr/bin/scheme --script`, is skipped as a script header.

## Errors

Text that the reader cannot read raises a `&lexical` condition. In the IDE, the REPL shows it with the reader's message, such as `unexpected close parenthesis` or `unexpected end-of-file reading list`, and the evaluation stops at that point. Forms before it have already run.
