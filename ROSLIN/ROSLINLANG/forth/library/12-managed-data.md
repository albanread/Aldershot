# Managed strings and vectors

A managed value is a string, a string builder or a vector whose memory is freed automatically when nothing refers to it any more. A garbage collector, which is the part of Forth that does this, finds the values that are still in use and frees the others.

A managed value on the stack is one cell: the address of a block in the collector's heap, above 4 GB. It does not fit in a 32-bit field, such as one in a Wimp block, so keep it in a cell or in a heap slot. In stack comments a managed string is written `$`, a string builder `sb`, and a heap slot `handle`. Each word checks that a value is of the kind it needs.

The text of a managed string is usually UTF-8. `$len` counts bytes and `$clen` counts characters.

## What is kept

A value is kept while its address is in any of these places:

- the data stack, the return stack or a local variable;
- a cell of data space, such as a variable, a value, a heap slot or an instance variable;
- a block from `allocate`;
- a vector of references that is itself kept.

A value on the stack is therefore safe, and so is one in an ordinary `variable`. The cell must be aligned, at an address that is a multiple of 8, and it must hold the value exactly as the words returned it. A string in a definition, made with `S$"`, is kept permanently.

An address inside a string, such as `$>addr` returns, also keeps the string, and while it does so the string does not move. The same applies to anything that the first three places above point at. A value that only a vector of references keeps may move, and the vector's cell is then updated with its new address.

A cell of a vector of references that holds a plain number is left alone, unless the number is the start of a managed value, in which case it is treated as that value. It then keeps the value, and is changed if the value moves. Keep such a number in data space or on the stack instead.

The collector runs automatically when its heap is full. The heap is 8 MB at first, and afterwards has room for as much again as the collector left alive. The collector treats any cell that looks like a value's address as one, so occasionally a value is kept a little longer than necessary.

## Heap slots and collection

### HEAPPTR

```forth
HEAPPTR name ( -- )
name ( -- handle )
```

Creates a heap slot, which is a cell for a managed value and is initially 0. `name` returns the slot's address. The vector words need one.

```forth
HEAPPTR greeting
S$" hello" greeting !$
greeting @$ $len .   \ prints 5
```

See also: [`!$`](#-string-store), [`@$`](#-string-fetch).

### !heapptr

```forth
!heapptr ( x handle -- )
```

Stores any managed value in a heap slot. It is the same as `!`.

```forth
HEAPPTR names
S$" Ada" names !heapptr
names @$ $>addr type    \ prints Ada
```

See also: [`!$`](#-string-store).

### (gc)

```forth
(gc) ( -- )
```

Runs a collection immediately. Programs do not need to call it.

```forth
gc-cycle (gc) gc-cycle swap - .    \ prints 1
```

See also: [`gc-minor`](#gc-minor), [`gc-cycle`](#gc-cycle).

### gc-minor

```forth
gc-minor ( -- )
```

The same as `(gc)`.

```forth
gc-cycle gc-minor gc-cycle swap - .    \ prints 1
```

See also: [`(gc)`](#gc).

### gc-cycle

```forth
gc-cycle ( -- n )
```

Returns the number of collections performed so far.

```forth
gc-cycle .    \ prints <n> — the number of collections so far
```

See also: [`(gc)`](#gc).

## Making and reading strings

### S$"

```forth
S$" text" ( -- $ )
```

Returns a managed string containing `text`. In a definition the string is created once, when the definition is compiled, and kept permanently.

```forth
: title ( -- $ ) S$" Report" ;
title $len .    \ prints 6
```

See also: [`>$`](#-to-string).

### >$ (to-string)

```forth
>$ ( c-addr u -- $ )
```

Creates a managed string from the bytes at `c-addr u`.

```forth
s" plain" >$ $len .   \ prints 5
```

See also: [`$>addr`](#addr).

### $>addr

```forth
$>addr ( $ -- c-addr u )
```

Returns the address and length of a managed string's bytes, for words such as `type`. The address is valid for as long as the string is kept, and a byte of 0 follows the text.

```forth
S$" hello" $>addr type    \ prints hello
```

See also: [`>$`](#-to-string).

### @$ (string-fetch)

```forth
@$ ( handle -- $ )
```

Fetches the string in a heap slot. An empty slot gives 0.

```forth
HEAPPTR last-name
S$" Lovelace" last-name !$
last-name @$ $>addr type    \ prints Lovelace
```

Errors: a slot that holds something other than a string throws -2060.

See also: [`!$`](#-string-store).

### !$ (string-store)

```forth
!$ ( $ handle -- )
```

Stores a string, or 0, in a heap slot.

```forth
HEAPPTR status
S$" ready" status !$
0 status !$  status @$ .    \ prints 0
```

Errors: a value that is not a string throws -2060.

See also: [`@$`](#-string-fetch).

### empty$

```forth
empty$ ( -- $ )
```

Returns an empty managed string.

```forth
empty$ $len .    \ prints 0
```

See also: [`S$"`](#s), [`$len`](#len).

### char$

```forth
char$ ( codepoint -- $ )
```

Creates a string of one character, in UTF-8.

```forth
65 char$ $>addr type    \ prints A
```

Errors: a number that is not a character's code point throws -2063.

See also: [`$c@`](#c), [`sb-append-c`](#sb-append-c).

### n>$

```forth
n>$ ( n -- $ )
```

Returns the decimal text of `n`.

```forth
-42 n>$ $>addr type    \ prints -42
```

See also: [`$>n`](#n-1).

### f>$

```forth
f>$ ( -- $ ) ( F: r -- )
```

Returns the text of a float. It is the text that `f.` prints, except that a whole number has no point, so 3.0 gives `3`.

```forth
2.5e f>$ $>addr type space  3e f>$ $>addr type    \ prints 2.5 3
```

See also: [`$>f`](#f-1).

### $>n

```forth
$>n ( $ -- n true | false )
```

Reads a string as a decimal integer. Spaces around it are ignored.

```forth
S$" 123" $>n drop 1+ .    \ prints 124
S$" 12x" $>n .            \ prints 0
```

See also: [`n>$`](#n).

### $>f

```forth
$>f ( $ -- true | false ) ( F: -- r | )
```

Reads a string as a float, as `>float` does. On success it pushes the float and returns true. Otherwise it returns false. An empty string gives false.

```forth
S$" 0.5" $>f . f.    \ prints -1 0.5
```

See also: [`f>$`](#f).

## Measuring and comparing

### $len

```forth
$len ( $ -- u )
```

Returns the length in bytes.

```forth
S$" café" $len .    \ prints 5
```

See also: [`$clen`](#clen).

### $clen

```forth
$clen ( $ -- u )
```

Returns the length in characters.

```forth
S$" café" $clen .    \ prints 4
```

Errors: text that is not UTF-8 throws -2063.

See also: [`$len`](#len).

### $c@

```forth
$c@ ( $ i -- codepoint )
```

Returns the code point of character `i`, counting from 0.

```forth
S$" Forth" 0 $c@ emit    \ prints F
```

Errors: an index outside the string throws -9, and text that is not UTF-8 throws -2063.

See also: [`$clen`](#clen).

### $= (string-equals)

```forth
$= ( $a $b -- flag )
```

True when two strings hold the same bytes.

```forth
S$" abc" S$" abc" $= .    \ prints -1
```

See also: [`$ci=`](#ci), [`$cmp`](#cmp).

### $ci=

```forth
$ci= ( $a $b -- flag )
```

True when two strings are the same apart from the case of ASCII letters.

```forth
S$" RISC" S$" risc" $ci= .    \ prints -1
```

See also: [`$=`](#-string-equals).

### $cmp

```forth
$cmp ( $a $b -- n )
```

Compares two strings byte by byte, and returns -1, 0 or 1.

```forth
S$" apple" S$" banana" $cmp .    \ prints -1
```

See also: [`compare`](05-strings-and-characters.md#compare).

### $hash

```forth
$hash ( $ -- u )
```

Returns a hash of the string's bytes.

```forth
S$" key" $hash  S$" key" $hash = .    \ prints -1
```

See also: [`$=`](#-string-equals).

### $valid?

```forth
$valid? ( $ -- flag )
```

True when the string is valid UTF-8.

```forth
S$" text" $valid? .    \ prints -1
```

See also: [`$validate`](#validate).

### $validate

```forth
$validate ( $ -- )
```

Throws -2063 when the string is not valid UTF-8.

```forth
S$" text" $validate    \ prints nothing
```

See also: [`$valid?`](#valid).

## Searching

### $find

```forth
$find ( $needle $haystack -- i | -1 )
```

Returns the byte index of the first occurrence of `$needle`, or -1.

```forth
S$" lo" S$" hello" $find .    \ prints 3
S$" xy" S$" hello" $find .    \ prints -1
```

See also: [`$rfind`](#rfind), [`$contains?`](#contains).

### $rfind

```forth
$rfind ( $needle $haystack -- i | -1 )
```

Returns the byte index of the last occurrence of `$needle`, or -1.

```forth
S$" l" S$" hello" $rfind .    \ prints 3
```

See also: [`$find`](#find).

### $contains?

```forth
$contains? ( $needle $haystack -- flag )
```

True when `$needle` occurs in `$haystack`.

```forth
S$" ell" S$" hello" $contains? .    \ prints -1
```

See also: [`$find`](#find).

### $starts?

```forth
$starts? ( $prefix $s -- flag )
```

True when `$s` starts with `$prefix`.

```forth
S$" he" S$" hello" $starts? .    \ prints -1
```

See also: [`$ends?`](#ends).

### $ends?

```forth
$ends? ( $suffix $s -- flag )
```

True when `$s` ends with `$suffix`.

```forth
S$" lo" S$" hello" $ends? .    \ prints -1
```

See also: [`$starts?`](#starts).

## Making new strings

These words leave their operands unchanged and return a new string.

### $+ (string-plus)

```forth
$+ ( $a $b -- $c )
```

Joins two strings.

```forth
S$" ROS" S$" LIN" $+ $>addr type   \ prints ROSLIN
```

Errors: an operand that is not a string throws -2060.

See also: [`sb-append$`](#sb-append).

### $slice

```forth
$slice ( $ start end -- $s )
```

Returns the bytes from index `start` up to, but not including, `end`.

```forth
S$" hello world" 6 11 $slice $>addr type    \ prints world
```

Errors: an index outside the string throws -9.

See also: [`$find`](#find).

### $trim

```forth
$trim ( $ -- $s )
```

Removes white space (spaces, tabs and line ends) at both ends.

```forth
S$"   padded   " $trim $len .    \ prints 6
```

See also: [`$ltrim`](#ltrim), [`$rtrim`](#rtrim).

### $ltrim

```forth
$ltrim ( $ -- $s )
```

Removes white space at the start.

```forth
S$"   left" $ltrim $>addr type    \ prints left
```

See also: [`$trim`](#trim).

### $rtrim

```forth
$rtrim ( $ -- $s )
```

Removes white space at the end.

```forth
S$" right   " $rtrim $len .    \ prints 5
```

See also: [`$trim`](#trim).

### $upper

```forth
$upper ( $ -- $s )
```

Changes letters to upper case, in every alphabet that has them.

```forth
S$" Forth" $upper $>addr type    \ prints FORTH
```

See also: [`$lower`](#lower).

### $lower

```forth
$lower ( $ -- $s )
```

Changes letters to lower case, in every alphabet that has them.

```forth
S$" Forth" $lower $>addr type    \ prints forth
```

See also: [`$upper`](#upper).

### $repeat

```forth
$repeat ( $ n -- $s )
```

Repeats a string `n` times.

```forth
S$" ab" 3 $repeat $>addr type    \ prints ababab
```

See also: [`$+`](#-string-plus).

### $replace

```forth
$replace ( $needle $replacement $s -- $s' )
```

Replaces every occurrence of `$needle` in `$s` with `$replacement`.

```forth
S$" o" S$" 0" S$" foo boo" $replace $>addr type    \ prints f00 b00
```

See also: [`substitute`](05-strings-and-characters.md#substitute).

### $split

```forth
$split ( $sep $s -- $1 ... $n n )
```

Splits `$s` at each occurrence of `$sep`, and returns the parts, with the last one on top, and their number above them.

```forth
S$" ," S$" a,b,c" $split .   \ prints 3
```

See also: [`$words`](#words).

### $words

```forth
$words ( $ -- $1 ... $n n )
```

Splits a string at runs of white space, and returns the words and their number.

```forth
S$" one  two three" $words .    \ prints 3
```

See also: [`$split`](#split).

## String builders

A string builder collects text in a buffer of fixed capacity, then turns it into a string.

### sb-new

```forth
sb-new ( capacity -- sb )
```

Creates a builder that can hold `capacity` bytes.

```forth
64 sb-new value sb
S$" n = " sb sb-append$  42 sb sb-append-n
sb sb>string $>addr type   \ prints n = 42
```

See also: [`sb>string`](#sbstring).

### sb-len

```forth
sb-len ( sb -- u )
```

Returns the number of bytes in the builder.

```forth
32 sb-new value buf
S$" abc" buf sb-append$  buf sb-len .    \ prints 3
```

See also: [`sb-capacity`](#sb-capacity), [`sb-clear`](#sb-clear).

### sb-capacity

```forth
sb-capacity ( sb -- u )
```

Returns the capacity of the builder.

```forth
32 sb-new sb-capacity .    \ prints 32
```

See also: [`sb-new`](#sb-new), [`sb-len`](#sb-len).

### sb-clear

```forth
sb-clear ( sb -- )
```

Empties the builder.

```forth
32 sb-new value buf
S$" abc" buf sb-append$  buf sb-clear  buf sb-len .    \ prints 0
```

See also: [`sb-len`](#sb-len).

### sb-append$

```forth
sb-append$ ( $ sb -- )
```

Appends a string.

```forth
16 sb-new value buf
S$" RISC " buf sb-append$  S$" OS" buf sb-append$
buf sb>string $>addr type    \ prints RISC OS
```

Errors: more text than the capacity throws -2062.

See also: [`sb-append-c`](#sb-append-c), [`sb-append-n`](#sb-append-n), [`sb>string`](#sbstring).

### sb-append-c

```forth
sb-append-c ( codepoint sb -- )
```

Appends one character.

```forth
16 sb-new value buf
char 7 buf sb-append-c  47 buf sb-append-n
buf sb>string $>addr type    \ prints 747
```

See also: [`sb-append$`](#sb-append), [`char$`](#char).

### sb-append-n

```forth
sb-append-n ( n sb -- )
```

Appends the decimal text of `n`.

```forth
16 sb-new value buf
-7 buf sb-append-n  buf sb>string $>addr type    \ prints -7
```

See also: [`n>$`](#n), [`sb-append-f`](#sb-append-f).

### sb-append-f

```forth
sb-append-f ( sb -- ) ( F: r -- )
```

Appends the text of a float.

```forth
16 sb-new value buf
0.25e0 buf sb-append-f  buf sb>string $>addr type    \ prints 0.25
```

See also: [`f>$`](#f), [`sb-append-n`](#sb-append-n).

### sb>string

```forth
sb>string ( sb -- $ )
```

Returns the builder's text as a new string. The builder is not changed, and can still be used.

```forth
32 sb-new value buf
S$" abc" buf sb-append$
buf sb>string $len .    \ prints 3
```

See also: [`sb-new`](#sb-new).

## Vectors

A vector is a managed array of floats or of references, kept in a heap slot. The items start as 0 and are numbered from 0. An index outside the vector throws -9.

### vec-alloc-floats!

```forth
vec-alloc-floats! ( n handle -- )
```

Creates a vector of `n` floats and stores it in the slot `handle`.

```forth
HEAPPTR v
10 v vec-alloc-floats!
2.5e v 3 vec-f!  v 3 vec-f@ f.    \ prints 2.5
```

See also: [`vec-f@`](#vec-f).

### vec-alloc-refs!

```forth
vec-alloc-refs! ( n handle -- )
```

Creates a vector of `n` references and stores it in the slot `handle`. A reference is a managed value, which the vector keeps, or any other cell. A cell that holds a number equal to the start of a managed value is treated as that value. See [What is kept](#what-is-kept).

```forth
HEAPPTR names
3 names vec-alloc-refs!
S$" first" names 0 vec-ref!
names 0 vec-ref@ $>addr type    \ prints first
```

See also: [`vec-ref@`](#vec-ref).

### vec-f@

```forth
vec-f@ ( handle i -- ) ( F: -- r )
```

Fetches float `i`.

```forth
HEAPPTR v  4 v vec-alloc-floats!
1.5e0 v 0 vec-f!  v 0 vec-f@ f.    \ prints 1.5
```

Errors: an empty slot throws -2061, and a vector of references throws -2060.

See also: [`vec-f!`](#vec-f-1).

### vec-f!

```forth
vec-f! ( handle i -- ) ( F: r -- )
```

Stores float `i`.

```forth
HEAPPTR v  4 v vec-alloc-floats!
: count-up ( -- ) v vec-len 0 do i s>f v i vec-f! loop ;
count-up  v 3 vec-f@ f.    \ prints 3.
```

See also: [`vec-f@`](#vec-f).

### vec-ref@

```forth
vec-ref@ ( handle i -- x )
```

Fetches reference `i`.

```forth
HEAPPTR items  2 items vec-alloc-refs!
S$" pen" items 1 vec-ref!
items 1 vec-ref@ $len .    \ prints 3
```

See also: [`vec-ref!`](#vec-ref-1).

### vec-ref!

```forth
vec-ref! ( x handle i -- )
```

Stores reference `i`.

```forth
HEAPPTR items  2 items vec-alloc-refs!
S$" cup" items 0 vec-ref!
items 0 vec-ref@ $>addr type    \ prints cup
```

See also: [`vec-ref@`](#vec-ref).

### vec-len

```forth
vec-len ( handle -- n )
```

Returns the number of items in the vector.

```forth
HEAPPTR v  10 v vec-alloc-floats!
v vec-len .    \ prints 10
```

See also: [`vec-alloc-floats!`](#vec-alloc-floats), [`vec-alloc-refs!`](#vec-alloc-refs).

## Error codes

| Code | Message when it is not caught |
|---|---|
| -2059 | `the heap is full` |
| -2060 | `a managed value of the wrong kind` |
| -2061 | `nothing in the heap slot` |
| -2062 | `the string builder is full` |
| -2063 | `not valid UTF-8` |
