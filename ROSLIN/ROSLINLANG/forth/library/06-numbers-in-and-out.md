# Numbers in and out

This chapter covers the words that print numbers, the number base, pictured numeric output, and the words that turn text into numbers. How the interpreter itself reads numbers in source text is described in [Lexical rules](../language/01-lexical-rules.md#numbers).

## Printing numbers

### . (dot)

```forth
. ( n -- )
```

Prints `n` as a signed number in the current base, followed by one space. Digits above 9 are capital letters. The base must be from 2 to 36.

```forth
42 . -7 .       \ prints 42 -7
255 hex . decimal   \ prints FF
```

See also: [`.s`](#s), [`hex.`](#hex), [`base`](#base).

### u.

```forth
u. ( u -- )
```

Prints `u` as an unsigned number, followed by a space.

```forth
-1 u.   \ prints 18446744073709551615
```

See also: [`.`](#-dot), [`u.r`](#ur).

### .r

```forth
.r ( n width -- )
```

Prints `n` right-aligned in a field of `width` characters. A number wider than the field is printed whole, so `0 .r` prints a number with no space after it.

```forth
." [" 42 6 .r ." ]"   \ prints [    42]
```

See also: [`u.r`](#ur), [`d.r`](#dr).

### u.r

```forth
u.r ( u width -- )
```

Prints `u` as an unsigned number, right-aligned in a field of `width` characters.

```forth
." [" 42 6 u.r ." ]"    \ prints [    42]
```

See also: [`.r`](#r).

### d.

```forth
d. ( d -- )
```

Prints a double number followed by a space.

```forth
1000000. d.    \ prints 1000000
```

See also: [`ud.`](#ud), [`d.r`](#dr).

### d.r

```forth
d.r ( d width -- )
```

Prints a double number right-aligned in a field of `width` characters.

```forth
." [" -5. 6 d.r ." ]"    \ prints [    -5]
```

See also: [`d.`](#d).

### ud.

```forth
ud. ( ud -- )
```

Prints an unsigned double number followed by a space.

```forth
-1 0 ud.  18446744073709551616. ud.    \ prints 18446744073709551615 18446744073709551616
```

See also: [`d.`](#d).

### du.

```forth
du. ( ud -- )
```

The same as `ud.`.

```forth
7. du.    \ prints 7
```

See also: [`ud.`](#ud).

### ? (question)

```forth
? ( addr -- )
```

Prints the cell at `addr`. It is the same as `@ .`.

```forth
variable x  5 x !  x ?   \ prints 5
```

See also: [`@`](04-memory.md#-fetch).

### .s

```forth
.s ( -- )
```

Prints the data stack without changing it. It shows the depth in angle brackets, then the items from the bottom to the top, in the current base.

```forth
1 2 3 .s    \ prints <3> 1 2 3
```

The [Forth shell](../guide/03-the-forth-shell.md) shows the stack in the same form in its status line after every run.

See also: [`depth`](01-stack-words.md#depth), [`.`](#-dot).

### hex.

```forth
hex. ( u -- )
```

Prints `u` as an unsigned number in hexadecimal, followed by a space. The base is not changed.

```forth
255 hex.  -1 hex.   \ prints FF FFFFFFFFFFFFFFFF
```

See also: [`dec.`](#dec), [`bin.`](#bin), [`oct.`](#oct).

### dec.

```forth
dec. ( n -- )
```

Prints `n` as a signed number in decimal, followed by a space. The base is not changed.

```forth
hex 1F dec. decimal    \ prints 31
```

See also: [`hex.`](#hex).

### bin.

```forth
bin. ( u -- )
```

Prints `u` as an unsigned number in binary, followed by a space. The base is not changed.

```forth
5 bin.   \ prints 101
```

See also: [`hex.`](#hex).

### oct.

```forth
oct. ( u -- )
```

Prints `u` as an unsigned number in octal, followed by a space. The base is not changed.

```forth
8 oct.  64 oct.    \ prints 10 100
```

See also: [`hex.`](#hex).

### ud.r

```forth
ud.r ( ud width -- )
```

Prints the unsigned double number `ud` right-aligned in a field of `width` characters. A number wider than the field is printed whole.

```forth
." [" 42. 6 ud.r ." ]"   \ prints [    42]
```

See also: [`<#`](#-less-number-sign), [`spaces`](09-console-and-time.md#spaces).

## The number base

The base is the radix in which numbers are printed and in which the interpreter reads numbers without a prefix. Its initial value is 10. Each session has one base, shared by printing and reading.

### base

```forth
base ( -- addr )
```

Returns the address of the cell that holds the base.

```forth
2 base !  1010 .  decimal   \ prints 1010
base @ .                    \ prints 10
```

See also: [`base@`](#base-1), [`decimal`](#decimal), [`hex`](#hex-1).

### base@

```forth
base@ ( -- n )
```

Returns the current base.

```forth
hex base@ decimal .    \ prints 16
```

See also: [`base`](#base), [`base!`](#base-2).

### base!

```forth
base! ( n -- )
```

Sets the base.

```forth
5 2 base! .  decimal    \ prints 101
```

See also: [`base@`](#base-1).

### decimal

```forth
decimal ( -- )
```

Sets the base to 10.

```forth
hex  decimal 255 .    \ prints 255
```

See also: [`hex`](#hex-1).

### hex

```forth
hex ( -- )
```

Sets the base to 16. Until the base is restored, every number in the source is read as hexadecimal, so restore it with `decimal`, or with `#10 base !`, and not with `10 base !`.

```forth
hex FF . decimal   \ prints FF
```

See also: [`decimal`](#decimal), [`octal`](#octal).

### octal

```forth
octal ( -- )
```

Sets the base to 8.

```forth
octal 17 decimal .    \ prints 15
```

See also: [`hex`](#hex-1).

### binary

```forth
binary ( -- )
```

Sets the base to 2.

```forth
binary 1010 decimal .    \ prints 10
```

See also: [`octal`](#octal), [`hex`](#hex-1).

## Pictured numeric output

Pictured numeric output builds the text of a number from right to left in a hold buffer. `<#` starts it, `#` and `#s` add digits, `hold` and `sign` add other characters, and `#>` ends it and returns the text. The number being converted is an unsigned double number on the stack. The hold buffer is 256 bytes long. A conversion that needs more throws -17, `pictured numeric output string overflow`.

```forth
: .money ( cents -- )
  dup abs s>d <# # # [char] . hold #s rot sign #> type ;
-1234 .money   \ prints -12.34
```

### <# (less-number-sign)

```forth
<# ( -- )
```

Starts a pictured numeric conversion by emptying the hold buffer.

```forth
: .money ( n -- ) s>d <# # # [char] . hold #s #> type ;
1234 .money    \ prints 12.34
```

See also: [`#>`](#-number-sign-greater), [`#`](#-number-sign).

### # (number-sign)

```forth
# ( ud -- ud' )
```

Divides `ud` by the base and adds the remainder as one digit to the front of the text.

```forth
: .2 ( n -- ) s>d <# # # #> type ;
7 .2    \ prints 07
```

See also: [`#s`](#s-1), [`ud/mod`](02-arithmetic.md#udmod).

### #s

```forth
#s ( ud -- 0 0 )
```

Adds digits until the number is zero. It always adds at least one digit.

```forth
1234. <# #s #> type   \ prints 1234
```

See also: [`#`](#-number-sign).

### hold

```forth
hold ( c -- )
```

Adds the character `c` to the front of the text.

```forth
: .pct ( n -- ) s>d <# [char] % hold #s #> type ;
50 .pct    \ prints 50%
```

See also: [`sign`](#sign).

### holds

```forth
holds ( c-addr u -- )
```

In pictured numeric output, adds the string `c-addr u` to the front of the text.

```forth
: .file ( n -- ) s>d <# s" .txt" holds #s #> type ;
3 .file    \ prints 3.txt
```

See also: [`hold`](#hold).

### sign

```forth
sign ( n -- )
```

Adds a minus sign to the front of the text when `n` is negative.

```forth
: .signed ( n -- ) dup abs s>d <# #s rot sign #> type ;
-42 .signed    \ prints -42
```

See also: [`hold`](#hold).

### #> (number-sign-greater)

```forth
#> ( ud -- c-addr u )
```

Ends the conversion, drops `ud`, and returns the text. The text is in the hold buffer, which the next `<#` reuses.

```forth
42 s>d <# #s #> nip .    \ prints 2
```

See also: [`<#`](#-less-number-sign), [`type`](09-console-and-time.md#type).

## Reading numbers from text

### digit

```forth
digit ( c base -- n true | c false )
```

Converts one character to its value as a digit in `base`. Capital and lower-case letters count as the digits from 10 upwards. When `c` is not a digit of that base, the character stays on the stack under a false flag.

```forth
char 7 10 digit . .    \ prints -1 7
char z 16 digit . .    \ prints 0 122
```

See also: [`>number`](#number).

### >number

```forth
>number ( ud c-addr u -- ud' c-addr' u' )
```

Converts the digits at the start of a string in the current base and adds them to the unsigned double number `ud`. It stops at the first character that is not a digit, and returns the rest of the string. When `u'` is 0, the whole string was a number.

```forth
0. s" 123x" >number . drop d.   \ prints 1 123
```

See also: [`number?`](#number-1), [`digit`](#digit).

### number?

```forth
number? ( c-addr u -- n true | c-addr u false )
```

Converts a whole string to a single number in the way the interpreter reads one, using the current base, a leading `-` and the prefixes of [Lexical rules](../language/01-lexical-rules.md#integers). When the string is not a number, or is a double number or a float, it is left on the stack under a false flag.

```forth
s" -45" number? . .   \ prints -1 -45
```

See also: [`>number`](#number), [`>float`](07-floating-point.md#float).
