# Lexical rules

Forth source text is a sequence of words separated by spaces. There is almost no other syntax: no operators with precedence, no brackets that group expressions, and no reserved punctuation. This chapter describes how Forth splits text into words and how it reads numbers, comments and strings.

## Words and spaces

A word is any run of characters other than spaces. Spaces, tabs and line ends all separate words, and any number of them count as one. So `2 3 +` is three words, `2+` is one word, and `2 3+` is two words, of which `3+` is not defined.

A word's name may contain any character except a space, so names such as `+!`, `2dup`, `.(`, `?:` and `s"` are ordinary. Each word is looked up in the dictionary by its whole name.

The case of letters does not matter, so `DUP`, `Dup` and `dup` are the same word, and a word defined as `Total` can be used as `total`. This reference writes words in lower case.

## How the interpreter reads a word

The outer interpreter takes the words of the input one at a time and does one of these things with each:

1. Inside a definition, when the word is the name of a local variable, it compiles the local.
2. When the word is in the dictionary, it runs the word, or, inside a definition, compiles it. An immediate word is run in both cases.
3. When the word is a number in the current base, it pushes the number, or compiles it as a literal.
4. When the word is a floating-point number, it pushes the number on the float stack, or compiles it.
5. Otherwise it reports an error, `undefined word: NAME`.

A word may read the text that follows it in the source. The comment words, the string words and the defining words do so. Such a word is called a parsing word.

The dictionary is searched first, so a word named like a number, such as `1+` or `0=`, is found as a word. A definition can even hide a number. For example, after `: 10 20 ;` the word `10` returns 20. Avoid such names.

[Interpreting and compiling](03-interpreting-and-compiling.md) describes the interpreter and the compiler in full.

## Numbers

### Integers

An integer is an optional `-` followed by digits in the current base. The base starts as 10. Digits above 9 are letters, `A` for 10 up to `Z` for 35, in either case. An integer is one cell, a 64-bit number. A number too large for a cell is not an error. Its low 64 bits are kept, so `18446744073709551615` is -1.

A prefix chooses the base for one number:

| Prefix | Base | Example | Value |
|---|---|---|---|
| `#` | 10 | `#10` | 10 |
| `$` | 16 | `$FF` | 255 |
| `%` | 2 | `%1010` | 10 |
| `0x` | 16 | `0x1F` | 31 |
| `0b` | 2 | `0b101` | 5 |
| `0o` | 8 | `0o17` | 15 |

The first three are from the standard, and they work whatever the current base is. The last three, in upper or lower case, work while the base is 10. The minus sign comes after a standard prefix, as in `$-10`, or before any prefix but `#` and `%`, as in `-$10` and `-0x10`.

```forth
$FF . %1010 . -0x10 .   \ prints 255 10 -16
hex 10 #10 . . decimal   \ prints A 10
```

### Double numbers

An integer with a point at its end is a double number, which takes two cells. For example, `1.` and `-12.` are doubles, and so is `$FF.`. The point must be the last character. See [Arithmetic](../library/02-arithmetic.md#double-numbers).

```forth
1. 2. d+ d.    \ prints 3
100000000000000000000. d.    \ prints 100000000000000000000
```

### Floating-point numbers

While the base is 10, a word is read as a floating-point number when it is not an integer and has one of these forms, each with an optional sign:

- digits, perhaps with a point, then `e` or `E`, then an optional exponent, as in `1e`, `2.5e-3` and `6.02E23`;
- digits after a point, as in `1.5` and `.25`.

A trailing `e` or `E` with no exponent means `e0`, so `2e` is 2.0. Infinity and NaN cannot be written.

```forth
1.5e f.  2e f.  1e3 f.  -0.25 f.    \ prints 1.5 2. 1000. -0.25
```

In base 16 there are no floating-point numbers. After `hex`, `1e` is the integer 30, and `1.5` is not a number.

Standard Forth requires the `e`. A program that is to run on other Forths should write `1.5e` and not `1.5`.

### Characters

The code of a character can be written as the character between two `'`, so `'A'` is 65. The character must be one byte, and cannot be a space, for which there is [`bl`](../library/09-console-and-time.md#bl). [`char`](../library/05-strings-and-characters.md#char) and [`[char]`](../library/05-strings-and-characters.md#char-1) do the same with a word.

```forth
'A' . char A .         \ prints 65 65
: star '*' emit ;
star    \ prints *
```

## Comments

### \\ (backslash)

```forth
\ text
```

Ignores the rest of the line. The `\` must be a separate word, followed by a space or the end of the line.

```forth
: square ( n -- n*n ) dup * ;   \ the square of n
\ prints nothing
```

See also: [`(`](#-paren).

### ( (paren)

```forth
( text)
```

Ignores the text up to the next `)`. The `(` must be a separate word. In a file the comment may run over several lines. At the prompt it ends at the end of the line. By convention a comment of this kind immediately after a definition's name shows its stack effect.

```forth
: area ( w h -- a ) * ;    \ prints nothing
```

See also: [`\`](#-backslash).

## Strings

A string word reads the text after it up to a closing character, usually `"`. The single space after the word's own name separates the word from its text and is not part of the text, but any further spaces are. The text ends at the end of the line when there is no closing character before it.

| Word | Closing character | Result |
|---|---|---|
| [`s"`](../library/05-strings-and-characters.md#s) | `"` | an address and length |
| [`s\"`](../library/05-strings-and-characters.md#s-1) | `"`, with backslash escapes | an address and length |
| [`c"`](../library/05-strings-and-characters.md#c) | `"` | a counted string |
| [`z"`](../library/05-strings-and-characters.md#z) | `"` | a zero-terminated string |
| [`."`](../library/05-strings-and-characters.md#-dot-quote) | `"` | prints the text |
| [`.(`](../library/05-strings-and-characters.md#-dot-paren) | `)` | prints the text immediately |
| [`swi"`](../riscos/01-swi-calls.md#swi-2) | `"` | the number of the SWI named |

```forth
s" two  spaces" type   \ prints two  spaces
```

[Strings and characters](../library/05-strings-and-characters.md) describes how strings are kept in memory.

## Lines and files

The interpreter reads its input one line at a time, and a definition may run over many lines, in a file and at the prompt. So may a [control structure](03-interpreting-and-compiling.md#control-structures-outside-a-definition) outside a definition.

The following may run over several lines in a file, but must be on one line at the prompt, where there is no next line to continue on. The [Forth shell](../guide/03-the-forth-shell.md#typing-and-running) joins the lines of an entry, so there they may run over several lines too:

- a `(` comment;
- the locals between `{:` and `:}`;
- a conditional `[if] ... [else] ... [then]`.

The text of a string word always ends with its line.

Lines end with a line feed. A carriage return before it is ignored, so files from other systems can be read.

A file is read as bytes. A byte above 127 is an ordinary character of a name or of a string, so a string contains the same bytes as the file. An `é` is two bytes in a UTF-8 file and one byte in a Latin-1 file. The desktop and the managed strings use UTF-8, so keep source files in UTF-8, and put other bytes into strings with `s\"` and `\x`.
