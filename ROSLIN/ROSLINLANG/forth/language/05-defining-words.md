# Defining words

A defining word creates a new word. `:` is one, and this chapter covers the others, which create words that hold data: variables, constants, values, deferred words, structures, and your own kinds of word made with `create` and `does>`.

Each defining word reads the name of the new word from the source after it, when it runs. A definition that uses one is therefore itself a defining word. In a stack comment the name is shown as `"name"`, and the behaviour of the new word is shown on a second line.

## Variables

### variable

```forth
variable name ( -- )
name ( -- addr )
```

Defines a variable: a word that returns the address of one cell of data space. The cell starts as 0. Use `@` and `!` to read and write it.

```forth
variable hits
hits @ 1+ hits !
hits @ .   \ prints 1
```

In a definition the compiler folds the variable's address into the code, so `hits @` costs one load instruction.

See also: [`2variable`](#2variable), [`fvariable`](../library/07-floating-point.md#fvariable), [`value`](#value).

### 2variable

```forth
2variable name ( -- )
name ( -- addr )
```

Defines a variable of two cells, both 0, for a double number or a pair. Use `2@` and `2!`.

```forth
2variable span
3 4 span 2!  span 2@ . .   \ prints 4 3
```

See also: [`variable`](#variable).

### hotvariable

```forth
hotvariable name ( -- )
name ( -- addr )
```

Another name for `variable`, for programs that were written with it.

```forth
hotvariable hits2
2 hits2 !  hits2 @ .    \ prints 2
```

See also: [`variable`](#variable).

## Constants and values

### constant

```forth
constant name ( x -- )
name ( -- x )
```

Defines a constant: a word that returns `x`.

```forth
1000 constant ms-per-second
5 ms-per-second * .   \ prints 5000
```

See also: [`2constant`](#2constant), [`value`](#value).

### 2constant

```forth
2constant name ( x1 x2 -- )
name ( -- x1 x2 )
```

Defines a constant of two cells.

```forth
1 2 2constant one-two
one-two . .   \ prints 2 1
```

See also: [`2literal`](../library/11-compiling-and-word-lists.md#2literal), [`constant`](#constant).

### value

```forth
value name ( x -- )
name ( -- x )
```

Defines a value: a word that returns a number, which `to` can change. A value reads like a constant and changes like a variable.

```forth
0 value score
10 to score  score .   \ prints 10
```

See also: [`to`](#to), [`+to`](#to-1).

### to

```forth
to name ( x -- )
```

Stores `x` in the value `name`. For a value of two cells it takes a pair, and for a float value or a float local it takes a float. Inside a definition it also stores in a local variable or an instance variable of that name, and a local takes precedence. It works at the prompt and in a definition.

```forth
0 value best
: consider ( n -- ) dup best > if to best else drop then ;
3 consider 9 consider 4 consider best .   \ prints 9
```

Errors: a name that is not a value, a local, an instance variable or a deferred word throws -32, `invalid name argument`.

See also: [`value`](#value), [`+to`](#to-1).

### +to

```forth
+to name ( n | d -- ) ( F: | r -- )
```

Adds `n` to the value `name`, or to the local or instance variable of that name. For a float value or a float local it adds a float from the float stack, and for a value of two cells it adds a double number.

```forth
0 value total
5 +to total  7 +to total  total .   \ prints 12
: sum-to ( n -- n ) {: n | sum :} n 1+ 1 ?do i +to sum loop sum ;
4 sum-to .   \ prints 10
5. 2value big  7. +to big  big d.   \ prints 12
1.5e fvalue level  2.5e +to level  level f.   \ prints 4.
```

Errors: a name that is not a value, a local or an instance variable throws -32. So does a deferred word.

See also: [`to`](#to).

### 2value

```forth
2value name ( x1 x2 -- )
name ( -- x1 x2 )
```

Defines a value of two cells, which `to` can change.

```forth
10 20 2value corner
corner . .   \ prints 20 10
```

See also: [`2to`](#2to).

### 2to

```forth
2to name ( x1 x2 -- )
```

Stores a pair in the two-cell value `name`. It is the same as `to`, and can be used to show that a pair is meant.

```forth
30 40 2to corner  corner . .   \ prints 40 30
50 60 to corner  corner . .   \ prints 60 50
```

Errors: as for `to`.

See also: [`2value`](#2value), [`to`](#to).

## Deferred words

A deferred word is a word whose action is set later. It lets a word call another that is not yet written, or change what a word does while the program runs.

### defer

```forth
defer name ( -- )
name ( i*x -- j*x )
```

Defines a deferred word. Until `is` sets its action, running it throws -21, `unsupported operation`.

```forth
defer greet
: english ." Hello" ;  : french ." Bonjour" ;
' english is greet  greet   \ prints Hello
' french is greet   greet   \ prints Bonjour
```

See also: [`is`](#is), [`noop`](../library/10-system-words.md#noop).

### is

```forth
is name ( xt -- )
```

Sets the action of the deferred word `name` to `xt`. It works at the prompt and in a definition.

```forth
: use-french ( -- ) ['] french is greet ;    \ prints nothing
```

Errors: as for `to`.

See also: [`defer`](#defer).

### defer@

```forth
defer@ ( xt1 -- xt2 )
```

Returns the action of the deferred word whose execution token is `xt1`.

```forth
defer colour
: red ( -- ) ." red" ;
' red is colour
' colour defer@ execute    \ prints red
```

Errors: a word that has no data throws -31.

See also: [`defer!`](#defer-2), [`action-of`](#action-of).

### defer!

```forth
defer! ( xt2 xt1 -- )
```

Sets the action of the deferred word whose execution token is `xt1` to `xt2`.

```forth
defer colour
: blue ( -- ) ." blue" ;
' blue ' colour defer!  colour    \ prints blue
```

Errors: as for `defer@`.

See also: [`defer@`](#defer-1), [`is`](#is).

### action-of

```forth
action-of name ( -- xt )
```

Returns the action of the deferred word `name`. It works at the prompt and in a definition.

```forth
defer shape
: round ( -- ) ." round" ;
' round is shape
action-of shape execute    \ prints round
```

See also: [`defer@`](#defer-1), [`is`](#is).

### synonym

```forth
synonym newname oldname ( -- )
```

Makes `newname` another name for the existing word `oldname`. The new name is immediate when the old one is.

```forth
synonym plus +
2 3 plus .   \ prints 5
```

Errors: an unknown `oldname` reports `undefined word: NAME`.

See also: [`:`](03-interpreting-and-compiling.md#-colon).

### alias

```forth
alias name ( xt -- )
```

Gives the name `name` to the word whose execution token is `xt`.

```forth
:noname ( n -- n*3 ) 3 * ; alias triple
5 triple .    \ prints 15
```

See also: [`synonym`](#synonym), [`:noname`](03-interpreting-and-compiling.md#noname).

## Data in data space

### create

```forth
create name ( -- )
name ( -- addr )
```

Moves `here` up to a multiple of 8, and defines a word that returns that address, without reserving any space. Follow it with `allot`, `,` or `c,` to lay down the data.

```forth
create squares 1 , 4 , 9 , 16 ,
squares 2 cells + @ .   \ prints 9
create buffer 80 allot
```

In a colon definition `create` makes that definition your own defining word, as [`does>`](#does) describes.

See also: [`allot`](../library/04-memory.md#allot), [`does>`](#does), [`here`](../library/04-memory.md#here).

### buffer:

```forth
buffer: name ( u -- )
name ( -- addr )
```

Defines a word that returns the address of `u` bytes of data space. The bytes are not cleared.

```forth
256 buffer: line
s" some text" line swap move  line 9 type    \ prints some text
```

See also: [`create`](#create), [`allot`](../library/04-memory.md#allot).

### does>

```forth
: name ... create ... does> ... ;
```

Used in a defining word after `create`. The words before `does>` run when the defining word defines a new word, and lay down its data. The words after `does>` are the behaviour of every word defined that way, and they run with the address of the word's data on the stack.

```forth
: array ( n "name" -- ) create cells allot  does> ( i -- addr ) swap cells + ;
10 array squares
49 7 squares !  7 squares @ .   \ prints 49

: counter ( "name" -- ) create 0 ,  does> ( -- n ) 1 over +! @ ;
counter visits
visits . visits .   \ prints 1 2
```

`2constant`, `value`, `defer` and the structure words of Forth are themselves defined this way.

A defining word is an ordinary word. It can have strings, local variables and control structures on both sides of `does>`, and other definitions can call it:

```forth
: named ( n "name" -- ) create , does> @ ." [value " dup . ." ] " ;
: two-names ( "name" "name" -- ) 1 named 2 named ;
two-names one two
one two + .   \ prints [value 1 ] [value 2 ] 3
```

See also: [`create`](#create).

## Structures

A structure gives names to the offsets of the fields of a record. Each field word adds its offset to an address.

```forth
begin-structure point
  field: p.x
  field: p.y
  cfield: p.tag
end-structure

create origin point allot
5 origin p.x !  7 origin p.y !
origin p.y @ .   \ prints 7
point .          \ prints 17
```

`point` returns the size of a point in bytes, which is two cells and one byte. The fields of a cell are aligned, but the structure's size is not.

### begin-structure

```forth
begin-structure name ( -- addr 0 )
name ( -- u )
```

Starts a structure called `name`. `name` returns the size of the structure once `end-structure` has set it. The two cells it leaves are used by the field words and by `end-structure`.

```forth
begin-structure point
  field: point.x
  field: point.y
end-structure
point .    \ prints 16
```

A program can build a structure from other structures with [`+field`](#field-1).

See also: [`end-structure`](#end-structure), [`field:`](#field).

### end-structure

```forth
end-structure ( addr u -- )
```

Ends a structure and stores its size.

```forth
begin-structure rect
  2field: rect.origin
  2field: rect.size
end-structure
rect .    \ prints 32
```

See also: [`begin-structure`](#begin-structure).

### field:

```forth
field: name ( u1 -- u2 )
name ( addr -- addr' )
```

Adds a field of one cell, aligned to 8 bytes.

```forth
begin-structure point
  field: point.x
  field: point.y
end-structure
create p point allot
3 p point.x !  4 p point.y !  p point.y @ .    \ prints 4
```

See also: [`cfield:`](#cfield), [`2field:`](#2field).

### cfield:

```forth
cfield: name ( u1 -- u2 )
name ( addr -- addr' )
```

Adds a field of one byte.

```forth
begin-structure entry
  cfield: entry.flag
  field: entry.value
end-structure
0 entry.flag .  0 entry.value .  entry .    \ prints 0 8 16
```

See also: [`field:`](#field).

### 2field:

```forth
2field: name ( u1 -- u2 )
name ( addr -- addr' )
```

Adds a field of two cells, aligned to 8 bytes.

```forth
begin-structure span
  2field: span.range
end-structure
create s span allot
10 20 s span.range 2!  s span.range 2@ . .    \ prints 20 10
```

See also: [`field:`](#field).

### wfield:

```forth
wfield: name ( u1 -- u2 )
name ( addr -- addr' )
```

Adds a field of 16 bits, aligned to 2 bytes. Use `w@` and `w!` on it.

```forth
begin-structure pair16
  wfield: p.low
  wfield: p.high
end-structure
pair16 .    \ prints 4
```

See also: [`lfield:`](#lfield), [`w@`](../library/04-memory.md#w).

### lfield:

```forth
lfield: name ( u1 -- u2 )
name ( addr -- addr' )
```

Adds a field of 32 bits, aligned to 4 bytes. RISC OS blocks are made of such fields. Use `L@` and `L!` on it.

```forth
begin-structure wimp-box
  lfield: box.x0  lfield: box.y0  lfield: box.x1  lfield: box.y1
end-structure
wimp-box .  0 box.x1 .    \ prints 16 8
```

See also: [`wfield:`](#wfield), [`L@`](../library/04-memory.md#l).

### ffield:

```forth
ffield: name ( u1 -- u2 )
name ( addr -- addr' )
```

Adds a field of one float, aligned to 8 bytes. Use `f@` and `f!` on it.

```forth
begin-structure reading
  field: r.time
  ffield: r.value
end-structure
create r1 reading allot
2.5e r1 r.value f!  r1 r.value f@ f.    \ prints 2.5
```

See also: [`field:`](#field), [`f@`](../library/07-floating-point.md#f-11).

### +field

```forth
+field name ( u1 u2 -- u3 )
name ( addr -- addr+u1 )
```

Adds a field of `u2` bytes at the offset `u1`, and returns the offset of the next field, `u1 + u2`. It does not align. The other field words are built on it, and it can hold a structure or an array.

```forth
begin-structure person
  field: person.age
  20 +field person.name
end-structure
person .  0 person.name .    \ prints 28 8
```

See also: [`field:`](#field), [`begin-structure`](#begin-structure).
