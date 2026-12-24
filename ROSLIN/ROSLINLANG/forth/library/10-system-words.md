# System words

This chapter covers execution tokens, the dictionary, the limits of numbers, and the tools that look inside the Forth. The words that a program uses to extend the compiler, to read its own input and to make word lists are in [Compiling and word lists](11-compiling-and-word-lists.md). The defining words, the compiler's words and the control structures are in the [language reference](../language/03-interpreting-and-compiling.md).

## Execution tokens

An execution token, `xt`, is a number that stands for a word. On Forth it is the address of the word's machine code, which is below 2 GB. `'` and `[']` return a word's execution token, `:noname` returns the token of a new nameless word, and `execute` runs a token. A table of tokens forms a jump table or a menu of actions.

```forth
: hello ." hello" ;  : bye-bye ." goodbye" ;
create actions ' hello , ' bye-bye ,
: act ( n -- ) cells actions + @ execute ;
1 act   \ prints goodbye
```

### execute

```forth
execute ( i*x xt -- j*x )
```

Runs the word whose execution token is `xt`. The stack effect is that of the word.

```forth
' dup 5 swap execute * .    \ prints 25
```

Errors: an `xt` that is not the address of code ends the run with a fault.

See also: [`perform`](#perform), [`'`](../language/03-interpreting-and-compiling.md#-tick), [`:noname`](../language/03-interpreting-and-compiling.md#noname), [`catch`](../language/07-exceptions-and-errors.md#catch).

### perform

```forth
perform ( i*x addr -- j*x )
```

Runs the execution token stored at `addr`. It is equivalent to `@ execute`.

```forth
variable handler  ' cr handler !
handler perform    \ prints nothing — a new line, which is what cr writes
```

See also: [`execute`](#execute).

### noop

```forth
noop ( -- )
```

Does nothing. It is useful as a default action in a table of execution tokens.

```forth
' noop execute 7 .    \ prints 7
```

See also: [`defer`](../language/05-defining-words.md#defer).

## The dictionary

The dictionary holds an entry for each word: its name, its execution token, and whether it is immediate. A name token, `nt`, stands for an entry. These words search the dictionary while a program runs. They find the words of the word lists in the [search order](11-compiling-and-word-lists.md#word-lists).

### find-name

```forth
find-name ( c-addr u -- nt | 0 )
```

Looks for the word named `c-addr u`, ignoring case. It returns the word's name token, or 0 when there is no such word.

```forth
s" dup" find-name name>string type    \ prints dup
s" no-such-word" find-name .    \ prints 0
```

See also: [`name>interpret`](#nameinterpret), [`find`](#find), [`[defined]`](../language/09-programs-and-files.md#defined).

### find

```forth
find ( c-addr -- c-addr 0 | xt 1 | xt -1 )
```

Looks for the word whose name is the counted string at `c-addr`. It returns the word's execution token and 1 for an immediate word or -1 for any other. When there is no such word, it leaves `c-addr` and returns 0.

```forth
c" over" find . drop  c" if" find . drop    \ prints -1 1
```

See also: [`find-name`](#find-name), [`search-wordlist`](11-compiling-and-word-lists.md#search-wordlist).

### name>interpret

```forth
name>interpret ( nt -- xt )
```

Returns the execution token of the word whose name token is `nt`.

```forth
5 s" negate" find-name name>interpret execute .    \ prints -5
```

Errors: a number that is not a name token throws -9.

See also: [`find-name`](#find-name), [`>name`](#name).

### name>compile

```forth
name>compile ( nt -- x xt )
```

Returns the compiler's action for a word. Running `xt` with `x` on the stack compiles the word, or runs it if it is immediate.

```forth
: [add] ( -- ) s" +" find-name name>compile execute ; immediate
: sum ( a b -- n ) [add] ;
2 3 sum .    \ prints 5
```

See also: [`name>interpret`](#nameinterpret), [`compile,`](11-compiling-and-word-lists.md#compile-1).

### name>string

```forth
name>string ( nt -- c-addr u )
```

Returns the name of a word, as it was written when the word was defined. The text is in a buffer that the next `name>string` or `word` reuses.

```forth
: Shout ( -- ) ;
latest name>string type    \ prints Shout
```

See also: [`find-name`](#find-name), [`>name`](#name).

### >name

```forth
>name ( xt -- nt | 0 )
```

Returns the name token of the newest word whose execution token is `xt`, or 0 when no word has it, as for a `:noname` definition.

```forth
' dup >name name>string type    \ prints dup
```

See also: [`name>string`](#namestring), [`name>interpret`](#nameinterpret).

### >body

```forth
>body ( xt -- addr )
```

Returns the address of the data of a word defined by `create`, or by a defining word built on it.

```forth
create table 1 , 2 , 3 ,
' table >body @ .    \ prints 1
```

Errors: a word that was not defined that way throws -31.

See also: [`create`](../language/05-defining-words.md#create), [`does>`](../language/05-defining-words.md#does).

### latest

```forth
latest ( -- nt )
```

Returns the name token of the newest word.

```forth
: newest ( -- ) ;
latest name>string type    \ prints newest
```

See also: [`latestxt`](#latestxt).

### latestxt

```forth
latestxt ( -- xt )
```

Returns the execution token of the newest word.

```forth
: hello ( -- ) ." hi" ;
latestxt execute    \ prints hi
```

See also: [`latest`](#latest), [`immediate`](11-compiling-and-word-lists.md#immediate).

## Number limits

### max-n

```forth
max-n ( -- n )
```

The largest signed single number, 9223372036854775807.

```forth
max-n 1+ min-n = .    \ prints -1
```

See also: [`min-n`](#min-n), [`max-u`](#max-u).

### min-n

```forth
min-n ( -- n )
```

The smallest signed single number, -9223372036854775808.

```forth
min-n .    \ prints -9223372036854775808
```

See also: [`max-n`](#max-n).

### max-u

```forth
max-u ( -- u )
```

The largest unsigned single number. Every bit is set, so `.` prints it as -1 and `u.` as 18446744073709551615.

```forth
max-u -1 = .    \ prints -1
```

See also: [`max-n`](#max-n).

### max-char

```forth
max-char ( -- 255 )
```

The largest character code.

```forth
max-char .    \ prints 255
```

See also: [`bl`](09-console-and-time.md#bl).

### environment?

```forth
environment? ( c-addr u -- false )
```

Asks about a property of the system by name. ROSLIN's Forth recognises no queries, so it always returns false, which the standard allows. Use `[defined]` to ask whether a word exists, and `max-n` and the words above for the limits.

```forth
s" MAX-N" environment? .    \ prints 0
```

See also: [`[defined]`](../language/09-programs-and-files.md#defined).

## The tools

These words show a programmer what is in the Forth. `words` and `words-in` list the words of a [word list](11-compiling-and-word-lists.md#word-lists), `.s` shows the [stack](06-numbers-in-and-out.md#s), and `?` prints a [cell](06-numbers-in-and-out.md#-question).

### see

```forth
see name ( -- )
```

Prints what the Forth knows about `name`: its stack comment, whether it is immediate, where its code is, and, for a word short enough to be copied into the words that use it, the steps it is made of.

```forth
: double ( n -- n*2 ) 2* ;
see double    \ prints double ( n -- n*2 ) code at <address> *#(2)
```

The Forth shell has its own `see`, which shows the source of a word that it was given. See [The Forth shell](../guide/03-the-forth-shell.md#the-shells-commands).

Errors: an unknown name reports `undefined word: NAME`.

See also: [`dump`](#dump), [`words`](11-compiling-and-word-lists.md#words).

### dump

```forth
dump ( addr u -- )
```

Prints `u` bytes from `addr`, sixteen to a line. Each line shows the address and the bytes in hexadecimal, then the bytes as characters, with a point for each byte that is not printable.

```forth
s" ABC" dump    \ prints <address> 41 42 43 ABC
```

See also: [`see`](#see), [`.s`](06-numbers-in-and-out.md#s).

### largest

```forth
largest ( addr n -- addr' x )
```

Searches `n` cells from `addr` and returns the address and value of the largest, as signed numbers. When several are equal, the first is chosen. When every cell is 0 or less, or `n` is 0, it returns `addr` and 0.

```forth
create scores 3 , 9 , 4 ,
scores 3 largest . scores - .   \ prints 9 8
```

See also: [`max`](02-arithmetic.md#max).
