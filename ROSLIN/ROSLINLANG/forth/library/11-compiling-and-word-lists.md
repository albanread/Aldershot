# Compiling and word lists

Forth's outer interpreter is written in Forth, and a program can use and extend it as it could any standard Forth. This chapter describes the words that define new compiling words, the words that read the source text, and the words that keep definitions in separate word lists. [Interpreting and compiling](../language/03-interpreting-and-compiling.md) explains how the interpreter works and describes `:`, `;`, `literal` and the other words that every program uses.

## Compiling and immediate words

A word can be made immediate, so that it runs while a definition is being compiled instead of being compiled into it. This is how the control structures and the string words are themselves defined.

### immediate

```forth
immediate ( -- )
```

Makes the newest word immediate.

```forth
: [hello] ( -- ) ." compiling" cr ; immediate
: test [hello] ;   \ prints compiling
```

The text is printed while `test` is compiled. Running `test` prints nothing.

See also: [`postpone`](#postpone), [`state`](#state).

### postpone

```forth
postpone name ( -- )
```

Used in a definition, for a word that will itself compile. When the new word runs, an ordinary word `name` is compiled into the definition that is being compiled at that time, and an immediate word `name` is run.

```forth
: until-zero ( -- ) postpone 0= postpone until ; immediate
: count-down ( n -- ) begin dup . 1- dup until-zero drop ;
3 count-down    \ prints 3 2 1
```

Errors: an unknown name reports `undefined word: NAME`.

See also: [`immediate`](#immediate), [`compile,`](#compile-1), [`literal`](../language/03-interpreting-and-compiling.md#literal).

### [compile]

```forth
[compile] name ( -- )
```

Used in a definition. It compiles `name` even when `name` is immediate, so that `name` runs when the new word runs. `postpone` does the same for an immediate word and is the better choice.

```forth
: my-if ( flag -- ) [compile] if ; immediate
: sign ( n -- ) 0< my-if ." minus" else ." plus" then ;
-1 sign    \ prints minus
```

See also: [`postpone`](#postpone).

### compile,

```forth
compile, ( xt -- )
```

Compiles the word whose execution token is `xt` into the current definition. The compiler treats it like a word that it has read, so a small word is copied in rather than called.

```forth
: [twice] ( -- ) ['] dup compile, ['] + compile, ; immediate
: double ( n -- 2n ) [twice] ;
21 double .    \ prints 42
```

Errors: outside a definition it throws -14.

See also: [`postpone`](#postpone), [`literal`](../language/03-interpreting-and-compiling.md#literal).

### compile-name

```forth
compile-name ( c-addr u -- )
```

Does what the compiler does with the word named `c-addr u`, which is to compile it, or to run it if it is immediate.

```forth
: [op] ( -- ) s" negate" compile-name ; immediate
: minus ( n -- -n ) [op] ;
5 minus .    \ prints -5
```

Errors: an unknown name reports `undefined word: NAME`.

See also: [`compile,`](#compile-1), [`name>compile`](10-system-words.md#namecompile).

### state

```forth
state ( -- addr )
```

Returns the address of the cell that is not 0 while a definition is being compiled. A program may read it, but should change it only with `[` and `]`.

```forth
: .state ( -- ) state @ if ." compiling" else ." interpreting" then ; immediate
.state    \ prints interpreting
: test .state ;    \ prints compiling
```

See also: [`immediate`](#immediate), [`[`](../language/03-interpreting-and-compiling.md#-left-bracket), [`]`](../language/03-interpreting-and-compiling.md#-right-bracket).

### sliteral

```forth
sliteral ( c-addr u -- )
```

Used while compiling. It keeps a copy of the string `c-addr u`, and compiles code that returns the copy's address and length.

```forth
: [greeting] ( -- ) s" hello" postpone sliteral ; immediate
: greet ( -- ) [greeting] type ;
greet    \ prints hello
```

See also: [`literal`](../language/03-interpreting-and-compiling.md#literal), [`s"`](05-strings-and-characters.md#s).

### 2literal

```forth
2literal ( x1 x2 -- )
```

Used while compiling. It takes a pair of cells from the stack and compiles it as a literal.

```forth
: origin ( -- x y ) [ 10 20 ] 2literal ;
origin . .    \ prints 20 10
```

See also: [`literal`](../language/03-interpreting-and-compiling.md#literal), [`fliteral`](07-floating-point.md#fliteral).

### inline

```forth
inline ( -- )
```

Does nothing. Forth copies small definitions into the words that use them without being told. See [How definitions are compiled](../language/03-interpreting-and-compiling.md#how-definitions-are-compiled). The word is provided for programs that use it.

```forth
: double ( n -- 2n ) 2* ; inline
5 double .    \ prints 10
```

See also: [`immediate`](#immediate).

## The input source

The interpreter reads the source one line at a time. A line is a line typed at the prompt, a line of a file, or the string given to `evaluate`. `>in` is the position it has reached in that line. A parsing word, which is one that reads what follows it in the source, uses the words of this section.

### source

```forth
source ( -- c-addr u )
```

Returns the line that the interpreter is reading.

```forth
s" source nip ." evaluate    \ prints 12
```

The string given to `evaluate` has 12 characters.

See also: [`>in`](#in).

### >in

```forth
>in ( -- addr )
```

Returns the address of the cell that holds the position in the line of the next character to be read. A program can change it to skip text or to read text again.

```forth
: skip-rest ( -- ) source nip >in ! ;
5 . skip-rest this text is ignored    \ prints 5
```

See also: [`source`](#source), [`parse`](#parse).

### source-id

```forth
source-id ( -- 0 | -1 | n )
```

Returns 0 while the interpreter reads the prompt, -1 while it reads a string given to `evaluate`, and a number greater than 0 while it reads a file.

```forth
s" source-id ." evaluate    \ prints -1
```

See also: [`evaluate`](#evaluate), [`source`](#source).

### parse

```forth
parse ( c -- c-addr u )
```

Takes the text up to the next character `c`, or to the end of the line when there is none. The `c` is skipped and is not part of the text. Spaces at the start of the text are kept.

```forth
: note ( "text;" -- ) [char] ; parse type ;
note this is printed; 42 .    \ prints this is printed42
```

See also: [`parse-name`](#parse-name), [`word`](#word).

### parse-name

```forth
parse-name ( "name" -- c-addr u )
```

Skips spaces and takes the next word from the line. At the end of the line the length is 0. Tabs and other control characters count as spaces.

```forth
: say ( "word" -- ) parse-name type ;
say Hello    \ prints Hello
```

See also: [`parse`](#parse), [`create`](../language/05-defining-words.md#create).

### word

```forth
word ( c -- c-addr )
```

Skips any characters `c`, takes the text up to the next `c`, and returns it as a counted string of at most 255 characters. The string is in a buffer that the next `word` reuses. `parse-name` and `parse` are simpler to use.

```forth
: quoted ( "text" -- ) [char] " word count type ;
quoted one two"    \ prints one two
```

See also: [`parse`](#parse), [`parse-name`](#parse-name).

### refill

```forth
refill ( -- flag )
```

Moves on to the next line of the file being read, and returns true. It returns false at the end of the file, at the prompt, and in a string given to `evaluate`.

```forth
: skip-line ( -- ) refill drop source nip >in ! ;
skip-line
this whole line is skipped
7 .    \ prints 7
```

See also: [`source`](#source), [`parse`](#parse).

### evaluate

```forth
evaluate ( i*x c-addr u -- j*x )
```

Interprets the string `c-addr u` as Forth source, and then continues with the line that was being read.

```forth
s" 2 3 + ." evaluate   \ prints 5
```

Errors: an error in the string is thrown, like any other.

See also: [`execute-parsing`](#execute-parsing), [`included`](../language/09-programs-and-files.md#included).

### execute-parsing

```forth
execute-parsing ( i*x c-addr u xt -- j*x )
```

Runs `xt` with the string `c-addr u` as its input, so that a parsing word can be given its text from a string.

```forth
s" counter" ' variable execute-parsing
5 counter !  counter @ .    \ prints 5
```

See also: [`evaluate`](#evaluate), [`parse-name`](#parse-name).

### save-input

```forth
save-input ( -- x1 ... xn n )
```

Returns the position that the interpreter has reached in its input, as `n` cells and their number.

```forth
: cells-used ( -- ) save-input dup . 0 ?do drop loop ;
cells-used    \ prints 6
```

See also: [`restore-input`](#restore-input).

### restore-input

```forth
restore-input ( x1 ... xn n -- flag )
```

Restores a position that `save-input` returned. It returns false on success, and true when it cannot. The position must be in the line or the file that is being read.

```forth
: probe ( -- ) save-input restore-input . ;
probe    \ prints 0
```

See also: [`save-input`](#save-input), [`>in`](#in).

### interpret

```forth
interpret ( i*x -- j*x )
```

Interprets the rest of the line. It is the outer interpreter itself, which `evaluate` and `include` run for each string and line. Programs do not usually call it.

```forth
s" 1 2 +" ' interpret execute-parsing .    \ prints 3
```

See also: [`evaluate`](#evaluate).

### ?stack

```forth
?stack ( -- )
```

Throws -4 when the data stack has underflowed, and -45 when the float stack has. The interpreter runs it after each word.

```forth
1 2 + ?stack .    \ prints 3
```

See also: [`depth`](01-stack-words.md#depth), [`fdepth`](07-floating-point.md#fdepth).

### 'source

```forth
'source ( -- addr )
```

Returns the address of the cell that holds the address of the line being read. `source` is built on it, and is the word to use.

```forth
'source @ source drop = .    \ prints -1
```

See also: [`source`](#source).

### #source

```forth
#source ( -- addr )
```

Returns the address of the cell that holds the length of the line being read.

```forth
#source @ source nip = .    \ prints -1
```

See also: [`source`](#source).

### 'source-id

```forth
'source-id ( -- addr )
```

Returns the address of the cell that holds the value `source-id` returns.

```forth
'source-id @ source-id = .    \ prints -1
```

See also: [`source-id`](#source-id).

## Word lists

A word list is a set of words. Each is identified by a number, its word list identifier, `wid`. The **search order** is the list of word lists that the interpreter searches, in turn, to find a word. The **current** word list is the one that receives new definitions. Forth starts with one word list, `forth-wordlist`, which is the whole of the search order and is also the current one.

Word lists keep the helper words of one part of a program out of the way of the rest:

```forth
vocabulary shapes
also shapes definitions
: area ( w h -- n ) * ;
previous definitions
[defined] area .    \ prints 0
also shapes  6 7 area .  previous    \ prints 42
```

### vocabulary

```forth
vocabulary name ( -- )
name ( -- )
```

Creates a new, empty word list and a word `name` that places it in the search order, replacing the first word list there. Write `also` before `name` to keep the word list that was first.

```forth
vocabulary colours
also colours definitions  : red ( -- n ) 1 ;  previous definitions
also colours red . previous    \ prints 1
```

See also: [`wordlist`](#wordlist), [`also`](#also), [`definitions`](#definitions).

### wordlist

```forth
wordlist ( -- wid )
```

Creates a new, empty word list that has no name.

```forth
wordlist constant private
get-current  private set-current  : helper ( -- ) ." helping" ;  set-current
s" helper" private search-wordlist drop execute    \ prints helping
```

See also: [`vocabulary`](#vocabulary), [`set-current`](#set-current), [`search-wordlist`](#search-wordlist).

### forth-wordlist

```forth
forth-wordlist ( -- wid )
```

Returns the word list that holds Forth's own words.

```forth
s" swap" forth-wordlist search-wordlist nip .    \ prints -1
```

See also: [`forth`](#forth), [`wordlist`](#wordlist).

### get-current

```forth
get-current ( -- wid )
```

Returns the word list that receives new definitions.

```forth
get-current forth-wordlist = .    \ prints -1
```

See also: [`set-current`](#set-current).

### set-current

```forth
set-current ( wid -- )
```

Sets the word list that receives new definitions. It does not change the search order.

```forth
wordlist constant my-words
my-words set-current  : hidden ( -- ) ;  forth-wordlist set-current
[defined] hidden .    \ prints 0
```

See also: [`get-current`](#get-current), [`definitions`](#definitions).

### definitions

```forth
definitions ( -- )
```

Makes the first word list in the search order the one that receives new definitions.

```forth
forth definitions  get-current forth-wordlist = .    \ prints -1
```

See also: [`set-current`](#set-current), [`vocabulary`](#vocabulary).

### get-order

```forth
get-order ( -- widn ... wid1 n )
```

Returns the search order as the word lists, with the first one searched on top, and their number.

```forth
get-order .  forth-wordlist = .    \ prints 1 -1
```

See also: [`set-order`](#set-order).

### set-order

```forth
set-order ( widn ... wid1 n -- )
```

Sets the search order. An `n` of -1 sets the minimum, which is `forth-wordlist` alone. An `n` of 0 leaves nothing to search, so that no word can be found, not even the word that would restore it.

```forth
wordlist constant extra
get-order extra swap 1+ set-order  get-order . 2drop    \ prints 2
-1 set-order  get-order . drop    \ prints 1
```

Errors: more than 64 word lists throws -49.

See also: [`get-order`](#get-order), [`only`](#only).

### search-wordlist

```forth
search-wordlist ( c-addr u wid -- 0 | xt 1 | xt -1 )
```

Looks for the word named `c-addr u` in one word list. It returns the word's execution token and 1 for an immediate word or -1 for any other, or 0 when the word is not there.

```forth
s" dup" forth-wordlist search-wordlist . drop    \ prints -1
s" if" forth-wordlist search-wordlist . drop    \ prints 1
```

See also: [`find-name`](10-system-words.md#find-name), [`find`](10-system-words.md#find).

### traverse-wordlist

```forth
traverse-wordlist ( i*x xt wid -- j*x )
```

Runs `xt` for each word of the word list `wid`, the newest first. `xt` receives the word's name token and leaves a flag, which is true to continue and false to stop. Its stack effect is `( i*x nt -- j*x flag )`.

```forth
wordlist constant pets
get-current  pets set-current  : cat ;  : dog ;  set-current
: .word ( nt -- flag ) name>string type space true ;
' .word pets traverse-wordlist    \ prints dog cat
```

See also: [`words-in`](#words-in), [`name>string`](10-system-words.md#namestring).

### only

```forth
only ( -- )
```

Sets the search order to the minimum, `forth-wordlist` alone.

```forth
only forth definitions  get-order . drop    \ prints 1
```

See also: [`also`](#also), [`forth`](#forth).

### also

```forth
also ( -- )
```

Adds a second copy of the first word list at the front of the search order, so that the name of a vocabulary after it replaces only the copy.

```forth
also get-order . 2drop  previous    \ prints 2
```

See also: [`previous`](#previous), [`vocabulary`](#vocabulary).

### previous

```forth
previous ( -- )
```

Removes the first word list from the search order.

```forth
also previous  get-order . drop    \ prints 1
```

See also: [`also`](#also).

### forth

```forth
forth ( -- )
```

Replaces the first word list of the search order with `forth-wordlist`.

```forth
only forth  get-order . drop    \ prints 1
```

See also: [`only`](#only).

### order

```forth
order ( -- )
```

Prints the search order, with the first word list searched on the right, and then the word list that receives new definitions. Each is printed as its number.

```forth
order    \ prints 1 definitions: 1
```

See also: [`get-order`](#get-order), [`get-current`](#get-current).

### words

```forth
words ( -- )
```

Prints the names of the words of the first word list in the search order, the newest first.

```forth
vocabulary pets
also pets definitions  : cat ;  : dog ;  words  previous definitions    \ prints dog cat
```

The Forth shell has its own `words`, which lists them in columns.

See also: [`words-in`](#words-in), [`order`](#order).

### words-in

```forth
words-in ( wid -- )
```

Prints the names of the words of the word list `wid`, the newest first.

```forth
wordlist constant tools
get-current  tools set-current  : saw ;  : plane ;  set-current
tools words-in    \ prints plane saw
```

See also: [`words`](#words), [`traverse-wordlist`](#traverse-wordlist).
