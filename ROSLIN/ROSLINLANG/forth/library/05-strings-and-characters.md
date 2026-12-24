# Strings and characters

Forth has no string type. A string is a run of bytes in memory, and a program handles it in one of three forms:

- An **address and length**, `( c-addr u )`, on the stack. This is the usual form. `s"` creates one, and `type` prints one.
- A **counted string**, `( c-addr )`, whose first byte holds the length and whose text follows. `c"` creates one, and `count` converts it to an address and length. A counted string holds at most 255 characters.
- A **zero-terminated string**, `( z-addr )`, whose text ends with a byte of 0. RISC OS SWIs accept and return strings in this form. `z"` creates one, and `zcount` measures one.

A character is one byte. The words in this chapter treat text as bytes and do not decode UTF-8. The words that change case work on the ASCII letters `A` to `Z` and `a` to `z` only.

Forth also has managed strings, each one cell on the stack, whose memory is released automatically and whose words understand UTF-8. They are described in [Managed strings and vectors](12-managed-data.md).

## String literals

These words read text from the source that follows them. Each one skips the single space after its name and reads the text up to the closing delimiter, keeping any further spaces. The text ends at the end of the line when there is no closing delimiter before it.

The text is kept in data space permanently, both in a definition and at the prompt, so a string created at the prompt stays in place until a [`marker`](../language/09-programs-and-files.md#marker) removes it. In a definition the text is kept once, when the definition is compiled, and the definition pushes its address and length each time it runs.

### s"

```forth
s" text" ( -- c-addr u )
```

Returns the address and length of `text`.

```forth
s" Hello" type   \ prints Hello
: greet ( -- ) s" Hello, world" type cr ;
```

See also: [`s\"`](#s-1), [`c"`](#c), [`z"`](#z), [`."`](#-dot-quote).

### s\\"

```forth
s\" text" ( -- c-addr u )
```

Returns the address and length of `text`, in which a backslash starts an escape. The escapes are those of the Forth 2012 standard:

| Escape | Byte or bytes |
|---|---|
| `\a` | 7, bell |
| `\b` | 8, backspace |
| `\e` | 27, escape |
| `\f` | 12, form feed |
| `\l` | 10, line feed |
| `\m` | 13 then 10 |
| `\n` | 10, new line |
| `\q` and `\"` | 34, a double quote |
| `\r` | 13, carriage return |
| `\t` | 9, tab |
| `\v` | 11, vertical tab |
| `\z` and `\0` | 0 |
| `\\` | 92, a backslash |
| `\xHH` | the byte with the hexadecimal value `HH` |

```forth
s\" one\ttwo\n" type    \ prints one two — a tab between, a new line after
```

Errors: a backslash followed by any other character throws -24, and text of more than 57,344 bytes throws -18.

See also: [`s"`](#s).

### c"

```forth
c" text" ( -- c-addr )
```

Returns the address of `text` as a counted string. Text of more than 255 characters is truncated to 255.

```forth
c" abc" count type   \ prints abc
```

See also: [`count`](#count), [`s"`](#s).

### z"

```forth
z" text" ( -- z-addr )
```

Returns the address of `text` followed by a byte of 0. Use it to pass a string to a SWI.

```forth
z" Hello from a SWI" 1 swi" OS_Write0" sys    \ needs RISC OS: it calls a SWI
\ prints Hello from a SWI
```

See also: [`zcount`](#zcount), [`sys`](../riscos/01-swi-calls.md#sys).

### ." (dot-quote)

```forth
." text" ( -- )
```

Prints `text`. At the prompt or at the top level of a file it prints immediately. In a definition it compiles the text, which is printed each time the definition runs.

The first blank after the word ends the word, and is not printed. Every blank after it is part of `text`, so `."  = "` prints ` = `, with a blank on each side of the sign. `s"`, `s\"`, `c"`, `z"`, `abort"` and `.(` read their text in the same way.

```forth
: hello ( -- ) ." Hello" cr ;    \ prints nothing
```

See also: [`.(`](#-dot-paren), [`type`](09-console-and-time.md#type).

### .( (dot-paren)

```forth
.( text) ( -- )
```

Prints `text` up to the closing `)` immediately, even inside a definition. Use it for messages while a file loads.

```forth
.( Loading the sieve ...) cr    \ prints Loading the sieve ...
```

See also: [`."`](#-dot-quote).

### char

```forth
char name ( -- c )
```

Returns the code of the first character of the next word in the source. A number in the form `'A'` has the same value, in a definition as well.

```forth
char A .   \ prints 65
```

Errors: no character before the end of the line throws -16.

See also: [`[char]`](#char-1).

### [char]

```forth
[char] name ( -- c )
```

In a definition, compiles the code of the first character of the next word as a literal. It also works at the prompt, where it behaves as `char` does.

```forth
: star ( -- ) [char] * emit ;    \ prints nothing
```

Errors: no character before the end of the line throws -16.

See also: [`char`](#char).

## Counted strings

### count

```forth
count ( c-addr -- c-addr+1 u )
```

Converts a counted string to an address and length.

```forth
create msg 5 c, char H c, char e c, char l c, char l c, char o c,
msg count type    \ prints Hello
```

See also: [`c"`](#c), [`place`](#place).

### place

```forth
place ( c-addr u dest -- )
```

Copies the string `c-addr u` to `dest` as a counted string. A string longer than 255 characters is truncated to 255.

```forth
create name 256 allot
s" Ada" name place  name count type   \ prints Ada
```

See also: [`+place`](#place-1), [`count`](#count).

### +place

```forth
+place ( c-addr u dest -- )
```

Appends the string `c-addr u` to the counted string at `dest`. The result is truncated at 255 characters.

```forth
s" Ada" name place  s"  Lovelace" name +place  name count type   \ prints Ada Lovelace
```

See also: [`append`](#append), [`c+place`](#cplace).

### append

```forth
append ( c-addr u dest -- )
```

The same word as `+place`.

```forth
create name 32 allot
s" RISC" name place  s"  OS" name append  name count type    \ prints RISC OS
```

See also: [`+place`](#place-1).

### c+place

```forth
c+place ( c dest -- )
```

Appends the character `c` to the counted string at `dest`. The length is not checked.

```forth
create name 32 allot
s" Fort" name place  [char] h name c+place  name count type    \ prints Forth
```

See also: [`+place`](#place-1).

### lastchar

```forth
lastchar ( c-addr -- c )
```

Returns the last character of a counted string.

```forth
create name 32 allot
s" Forth" name place  name lastchar emit    \ prints h
```

See also: [`slastchar`](#slastchar).

### uppercase

```forth
uppercase ( c-addr -- c-addr )
```

Changes the letters of a counted string to capitals, in place.

```forth
create name 32 allot
s" forth" name place  name uppercase count type    \ prints FORTH
```

See also: [`upper`](#upper), [`lowercase`](#lowercase).

### lowercase

```forth
lowercase ( c-addr -- c-addr )
```

Changes the letters of a counted string to lower case, in place.

```forth
create name 32 allot
s" FORTH" name place  name lowercase count type    \ prints forth
```

See also: [`lower`](#lower), [`uppercase`](#uppercase).

## Zero-terminated strings

### zcount

```forth
zcount ( z-addr -- z-addr u )
```

Returns the length of a zero-terminated string, not counting the 0. The address is unchanged.

```forth
z" RISC OS" zcount type   \ prints RISC OS
```

See also: [`z"`](#z), [`count`](#count).

## Comparing and searching

### compare

```forth
compare ( c-addr1 u1 c-addr2 u2 -- n )
```

Compares two strings byte by byte. It returns 0 when they are the same, -1 when the first is less, and 1 when the first is greater. When one string is the start of the other, the shorter one is less. Case matters.

```forth
s" abc" s" abd" compare .   \ prints -1
```

See also: [`str=`](#str), [`istr=`](#istr).

### str=

```forth
str= ( c-addr1 u1 c-addr2 u2 -- flag )
```

True when the two strings have the same length and the same bytes.

```forth
s" abc" s" abc" str= .  s" abc" s" abd" str= .    \ prints -1 0
```

See also: [`compare`](#compare), [`istr=`](#istr).

### icompare

```forth
icompare ( c-addr1 u1 c-addr2 u2 -- n )
```

Compares two strings as `compare` does, treating capital and lower-case letters as the same.

```forth
s" ABC" s" abd" icompare .   \ prints -1
```

See also: [`compare`](#compare), [`istr=`](#istr).

### istr=

```forth
istr= ( c-addr1 u1 c-addr2 u2 -- flag )
```

True when the two strings are the same apart from the case of letters.

```forth
s" Quit" s" QUIT" istr= .   \ prints -1
```

See also: [`str=`](#str).

### search

```forth
search ( c-addr1 u1 c-addr2 u2 -- c-addr3 u3 flag )
```

Looks for the string `c-addr2 u2` in the string `c-addr1 u1`. When it is found, `c-addr3 u3` is the rest of the first string from the match onwards, and `flag` is true. When it is not found, the first string is returned unchanged and `flag` is false. An empty search string is always found.

```forth
s" hello" s" ll" search . type   \ prints -1 llo
```

See also: [`contains?`](#contains), [`scan`](#scan).

### contains?

```forth
contains? ( c-addr1 u1 c-addr2 u2 -- flag )
```

True when the second string occurs in the first.

```forth
s" hello world" s" lo w" contains? .    \ prints -1
```

See also: [`search`](#search).

### starts-with?

```forth
starts-with? ( c-addr1 u1 c-addr2 u2 -- flag )
```

True when the first string begins with the second.

```forth
s" OS_Write0" s" OS_" starts-with? .   \ prints -1
```

See also: [`ends-with?`](#ends-with).

### ends-with?

```forth
ends-with? ( c-addr1 u1 c-addr2 u2 -- flag )
```

True when the first string ends with the second.

```forth
s" Hanoi,a74" s" ,a74" ends-with? .    \ prints -1
```

See also: [`starts-with?`](#starts-with).

### scan

```forth
scan ( c-addr u c -- c-addr' u' )
```

Moves along the string to the first byte equal to `c`. The result starts at that byte. When there is no such byte, `u'` is 0.

```forth
s" key=value" [char] = scan type   \ prints =value
```

See also: [`skip`](#skip), [`-scan`](#-scan).

### skip

```forth
skip ( c-addr u c -- c-addr' u' )
```

Moves along the string past every leading byte equal to `c`.

```forth
s"    word" bl skip type   \ prints word
```

See also: [`scan`](#scan), [`-leading`](#-leading).

### -scan

```forth
-scan ( c-addr u c -- c-addr' u' )
```

Returns the part of the string that follows the last byte equal to `c`. When there is no such byte, the string is returned unchanged. Use it to find the last part of a path.

```forth
s" a.b.c" [char] . -scan type   \ prints c
```

See also: [`scan`](#scan).

### -skip

```forth
-skip ( c-addr u c -- c-addr u' )
```

Removes every trailing byte equal to `c` by shortening the length.

```forth
s" 100000" [char] 0 -skip type   \ prints 1
```

See also: [`-trailing`](#-trailing), [`skip`](#skip).

### -trailing

```forth
-trailing ( c-addr u -- c-addr u' )
```

Removes trailing spaces by shortening the length.

```forth
s" text   " -trailing nip .    \ prints 4
```

See also: [`-leading`](#-leading), [`-skip`](#-skip).

### -leading

```forth
-leading ( c-addr u -- c-addr' u' )
```

Removes leading spaces.

```forth
s"    text" -leading type    \ prints text
```

See also: [`-trailing`](#-trailing), [`skip`](#skip).

### /string

```forth
/string ( c-addr u n -- c-addr+n u-n )
```

Removes the first `n` characters of a string. A negative `n` adds characters back at the front.

```forth
s" Forth" 2 /string type   \ prints rth
```

See also: [`slastchar`](#slastchar).

### slastchar

```forth
slastchar ( c-addr u -- c )
```

Returns the last character of a string. The string must not be empty.

```forth
s" Forth" slastchar emit    \ prints h
```

See also: [`lastchar`](#lastchar).

## Changing text

### upc

```forth
upc ( c -- c' )
```

Changes a lower-case letter to a capital. Other bytes are unchanged.

```forth
char q upc emit   \ prints Q
```

See also: [`upper`](#upper).

### lowc

```forth
lowc ( c -- c' )
```

Changes a capital letter to lower case. Other bytes are unchanged.

```forth
char Q lowc emit   \ prints q
```

See also: [`upc`](#upc), [`lower`](#lower).

### upper

```forth
upper ( c-addr u -- )
```

Changes the letters of a string to capitals, in place.

```forth
create buf 10 allot
s" mixed Case" buf swap move  buf 10 upper  buf 10 type    \ prints MIXED CASE
```

See also: [`lower`](#lower), [`uppercase`](#uppercase).

### lower

```forth
lower ( c-addr u -- )
```

Changes the letters of a string to lower case, in place.

```forth
create buf 10 allot
s" MIXED Case" buf swap move  buf 10 lower  buf 10 type    \ prints mixed case
```

See also: [`upper`](#upper), [`lowercase`](#lowercase).

### tr

```forth
tr ( c-addr u table -- )
```

Translates a string in place. Each byte is replaced by the byte at that index in `table`, a block of 256 bytes.

```forth
create dashes 256 allot
: make-table ( -- ) 256 0 do i dashes i + c! loop  [char] _ dashes [char] - + c! ;
make-table
create word$ 20 allot
s" file-name" word$ swap move  word$ 9 dashes tr  word$ 9 type   \ prints file_name
```

The table maps every byte to itself, except `-`, which it maps to `_`.

See also: [`upper`](#upper).

### replaces

```forth
replaces ( c-addr1 u1 c-addr2 u2 -- )
```

Sets the replacement text `c-addr1 u1` for the name `c-addr2 u2`, for later use by `substitute`. Setting a name again changes its text. The case of letters in the name does not matter, and there is no limit to the number of names.

```forth
s" ROSLIN" s" os" replaces    \ prints nothing
```

Errors: a name that contains a `%` throws -78.

See also: [`substitute`](#substitute).

### substitute

```forth
substitute ( c-addr1 u1 c-addr2 u2 -- c-addr2 u3 n )
```

Copies the string `c-addr1 u1` into the buffer `c-addr2 u2`, replacing each `%name%` with the text set for `name` by `replaces`. Two percent signs, `%%`, produce one. A `%name%` with no text set is copied unchanged. The result is the text in the buffer, `c-addr2 u3`, and `n`, the number of replacements made. When the result does not fit in the buffer, `n` is -78 and the buffer holds the part that fits.

```forth
s" ROSLIN" s" os" replaces
create out 100 allot
s" Hello from %os%." out 100 substitute . type   \ prints 1 Hello from ROSLIN.
```

See also: [`unescape`](#unescape), [`replaces`](#replaces).

### unescape

```forth
unescape ( c-addr1 u1 c-addr2 -- c-addr2 u2 )
```

Copies the string `c-addr1 u1` to `c-addr2` with each `%` doubled, so that `substitute` restores the original text. The buffer must hold twice as many bytes as the string.

```forth
create out 100 allot
s" 50% off" out unescape type   \ prints 50%% off
```

See also: [`substitute`](#substitute).
