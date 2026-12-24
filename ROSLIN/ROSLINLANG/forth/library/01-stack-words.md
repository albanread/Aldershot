# Stack words

These words rearrange the items on the data stack and the return stack. The stack notation used in each entry is explained in [Cells and stacks](../language/02-cells-and-stacks.md#stack-notation).

In a compiled definition the optimizer usually turns these words into register moves, so they cost little or nothing at run time. See [How definitions are compiled](../language/03-interpreting-and-compiling.md#how-definitions-are-compiled).

## Single items

### dup

```forth
dup ( x -- x x )
```

Copies the top item.

```forth
7 dup * .     \ prints 49
```

See also: [`?dup`](#dup-1), [`over`](#over), [`2dup`](#2dup).

### ?dup

```forth
?dup ( x -- 0 | x x )
```

Copies the top item only when it is not zero. It is useful before `if`, so that a non-zero value is kept for the true branch and nothing is left for the false one.

```forth
: .nonzero ( n -- ) ?dup if . then ;
0 .nonzero 5 .nonzero    \ prints 5
```

See also: [`dup`](#dup), [`if`](../language/04-control-structures.md#if).

### drop

```forth
drop ( x -- )
```

Removes the top item.

```forth
1 2 drop .    \ prints 1
```

See also: [`2drop`](#2drop), [`nip`](#nip).

### swap

```forth
swap ( a b -- b a )
```

Exchanges the top two items.

```forth
1 2 swap . .  \ prints 1 2
```

See also: [`rot`](#rot), [`2swap`](#2swap).

### over

```forth
over ( a b -- a b a )
```

Copies the second item to the top.

```forth
3 4 over . . .   \ prints 3 4 3
```

See also: [`dup`](#dup), [`pick`](#pick), [`tuck`](#tuck).

### nip

```forth
nip ( a b -- b )
```

Removes the second item.

```forth
1 2 nip .     \ prints 2
```

See also: [`drop`](#drop), [`2nip`](#2nip).

### tuck

```forth
tuck ( a b -- b a b )
```

Copies the top item under the second item.

```forth
1 2 tuck . . .   \ prints 2 1 2
```

See also: [`over`](#over), [`swap`](#swap).

### rot

```forth
rot ( a b c -- b c a )
```

Moves the third item to the top.

```forth
1 2 3 rot . . .  \ prints 1 3 2
```

See also: [`-rot`](#-rot), [`roll`](#roll).

### -rot

```forth
-rot ( a b c -- c a b )
```

Moves the top item under the next two. It undoes `rot`.

```forth
1 2 3 -rot . . . \ prints 2 1 3
```

See also: [`rot`](#rot).

### pick

```forth
pick ( xu ... x1 x0 u -- xu ... x1 x0 xu )
```

Copies the item `u` places below the top, counting the top as 0. `0 pick` is the same as `dup` and `1 pick` is the same as `over`. When `u` is a literal from 0 to 6 in a definition, the compiler resolves the copy at compile time.

```forth
10 20 30 2 pick .   \ prints 10
```

Errors: an index deeper than the stack reads memory outside the stack, and returns a meaningless value.

See also: [`roll`](#roll), [`third`](#third), [`over`](#over).

### roll

```forth
roll ( xu xu-1 ... x0 u -- xu-1 ... x0 xu )
```

Moves the item `u` places below the top to the top, and closes the gap. `1 roll` is `swap` and `2 roll` is `rot`.

```forth
1 2 3 4 3 roll . . . .  \ prints 1 4 3 2
```

See also: [`pick`](#pick), [`rot`](#rot).

### third

```forth
third ( a b c -- a b c a )
```

Copies the third item to the top. It is the same as `2 pick`.

```forth
1 2 3 third .    \ prints 1
```

See also: [`pick`](#pick).

### depth

```forth
depth ( -- n )
```

Returns the number of items on the data stack before `n` was pushed.

```forth
1 2 3 depth .    \ prints 3
```

See also: [`.s`](06-numbers-in-and-out.md#s), [`fdepth`](07-floating-point.md#fdepth).

## Pairs and groups

A pair is two cells used together, such as a double number or an address and a length.

### 2dup

```forth
2dup ( a b -- a b a b )
```

Copies the top pair.

```forth
s" hi" 2dup type type    \ prints hihi
```

See also: [`dup`](#dup), [`3dup`](#3dup).

### 2drop

```forth
2drop ( a b -- )
```

Removes the top pair.

```forth
1 2 3 2drop .    \ prints 1
```

See also: [`drop`](#drop), [`3drop`](#3drop).

### 2swap

```forth
2swap ( a b c d -- c d a b )
```

Exchanges the top two pairs.

```forth
1 2 3 4 2swap .s    \ prints <4> 3 4 1 2
```

See also: [`swap`](#swap), [`2rot`](#2rot).

### 2over

```forth
2over ( a b c d -- a b c d a b )
```

Copies the second pair to the top.

```forth
1 2 3 4 2over . . . . . .    \ prints 2 1 4 3 2 1
```

See also: [`over`](#over), [`2dup`](#2dup).

### 2nip

```forth
2nip ( a b c d -- c d )
```

Removes the second pair.

```forth
1 2 3 4 2nip . .    \ prints 4 3
```

See also: [`nip`](#nip).

### 2rot

```forth
2rot ( a b c d e f -- c d e f a b )
```

Moves the third pair to the top.

```forth
1 2 3 4 5 6 2rot . . . . . .    \ prints 2 1 6 5 4 3
```

See also: [`rot`](#rot).

### 3dup

```forth
3dup ( a b c -- a b c a b c )
```

Copies the top three items.

```forth
1 2 3 3dup + + + + + .    \ prints 12
```

See also: [`2dup`](#2dup), [`4dup`](#4dup).

### 4dup

```forth
4dup ( a b c d -- a b c d a b c d )
```

Copies the top four items.

```forth
1 2 3 4 4dup . . . . . . . .    \ prints 4 3 2 1 4 3 2 1
```

See also: [`3dup`](#3dup).

### 3drop

```forth
3drop ( a b c -- )
```

Removes the top three items.

```forth
9 1 2 3 3drop .    \ prints 9
```

See also: [`2drop`](#2drop), [`4drop`](#4drop).

### 4drop

```forth
4drop ( a b c d -- )
```

Removes the top four items.

```forth
9 1 2 3 4 4drop .    \ prints 9
```

See also: [`3drop`](#3drop).

### s-reverse

```forth
s-reverse ( x[k-1] ... x1 x0 k -- x0 x1 ... x[k-1] )
```

Reverses the order of the top `k` items and removes `k`.

```forth
1 2 3 3 s-reverse . . .  \ prints 1 2 3
```

Errors: a `k` larger than the depth of the stack moves cells outside the stack.

See also: [`roll`](#roll).

## The return stack

The return stack holds the return addresses of the words that are running, the loop indexes of `do` loops and the frames of `catch`. A definition may use it for temporary values, as long as it removes everything it added before it ends and before it leaves a loop. See [Cells and stacks](../language/02-cells-and-stacks.md#the-return-stack).

The words from `>r` to `2r@` also work at the prompt and at the top level of a file, over as many lines as you like. There they keep up to 64 cells in a separate area, because the interpreter is using the return stack itself:

```forth
1 2 3 >r
+ r> * .    \ prints 9
```

An error empties that area. `n>r`, `nr>`, `dup>r` and `2rdrop` work only in a definition.

### >r

```forth
>r ( x -- ) ( R: -- x )
```

Moves the top data item to the return stack.

```forth
: under-add ( a b c -- a+c b ) >r swap r> + swap ;    \ prints nothing
```

Errors: a definition that ends with an item it left on the return stack returns to the wrong address and faults.

See also: [`r>`](#r-1), [`r@`](#r-2), [`2>r`](#2r).

### r>

```forth
r> ( -- x ) ( R: x -- )
```

Moves the top return-stack item to the data stack.

```forth
: under+ ( a b c -- a+c b ) >r swap r> + swap ;
1 2 10 under+ . .    \ prints 2 11
```

See also: [`>r`](#r), [`rdrop`](#rdrop).

### r@

```forth
r@ ( -- x ) ( R: x -- x )
```

Copies the top return-stack item to the data stack.

```forth
: twice-r ( n -- n*2 ) >r r@ r> + ;
21 twice-r .    \ prints 42
```

See also: [`>r`](#r), [`i`](../language/04-control-structures.md#i).

### rdrop

```forth
rdrop ( -- ) ( R: x -- )
```

Removes the top return-stack item.

```forth
: keep-top ( a b -- b ) swap >r rdrop ;
1 2 keep-top .    \ prints 2
```

See also: [`r>`](#r-1), [`2rdrop`](#2rdrop).

### dup>r

```forth
dup>r ( x -- x ) ( R: -- x )
```

Copies the top data item to the return stack. It is `dup >r` in one word.

```forth
: show-and-keep ( n -- n ) dup>r r> . ;
5 show-and-keep .    \ prints 5 5
```

See also: [`>r`](#r).

### 2>r

```forth
2>r ( x1 x2 -- ) ( R: -- x1 x2 )
```

Moves a pair to the return stack, with `x2` on top.

```forth
: pair-test ( -- ) 1 2 2>r 2r> . . ;
pair-test    \ prints 2 1
```

See also: [`2r>`](#2r-1), [`2r@`](#2r-2).

### 2r>

```forth
2r> ( -- x1 x2 ) ( R: x1 x2 -- )
```

Moves a pair from the return stack.

```forth
: pair-test ( -- ) 3 4 2>r 2r> + . ;
pair-test    \ prints 7
```

See also: [`2>r`](#2r).

### 2r@

```forth
2r@ ( -- x1 x2 ) ( R: x1 x2 -- x1 x2 )
```

Copies the top return-stack pair.

```forth
: pair-test ( -- ) 5 6 2>r 2r@ . . 2r> 2drop ;
pair-test    \ prints 6 5
```

See also: [`2>r`](#2r).

### 2rdrop

```forth
2rdrop ( -- ) ( R: x1 x2 -- )
```

Removes the top return-stack pair.

```forth
: pair-test ( -- ) 7 8 2>r 2rdrop 9 . ;
pair-test    \ prints 9
```

See also: [`rdrop`](#rdrop).

### n>r

```forth
n>r ( x1 ... xn n -- ) ( R: -- x1 ... xn n )
```

Moves `n` items and the count to the return stack.

```forth
: keep3 ( a b c -- a b c ) 3 n>r nr> drop ;
1 2 3 keep3 . . .    \ prints 3 2 1
```

See also: [`nr>`](#nr-1).

### nr>

```forth
nr> ( -- x1 ... xn n ) ( R: x1 ... xn n -- )
```

Moves the items that `n>r` saved back to the data stack.

```forth
: stash ( a b -- a b ) 2 n>r nr> . ;
1 2 stash . .    \ prints 2 2 1
```

See also: [`n>r`](#nr).
