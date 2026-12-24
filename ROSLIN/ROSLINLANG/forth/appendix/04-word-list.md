# Word list

This appendix lists every word of Forth, in alphabetical order, ignoring a leading `(`, `.`, `[` or `\`. Each word links to its entry.

The words whose names are in brackets, such as `(lit)`, are internal to the system. They may change, and only the four that programs use, `(gc)`, `(local)`, `(swi)` and `(swi#)`, are listed. [The Declaritive library](#the-declaritive-library) has a separate table at the end.

## The words of Forth

| Word | Stack effect | Chapter |
|---|---|---|
| [`(`](../language/01-lexical-rules.md#-paren) | `( text)` | [Lexical rules](../language/01-lexical-rules.md) |
| [`.`](../library/06-numbers-in-and-out.md#-dot) | `. ( n -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`.(`](../library/05-strings-and-characters.md#-dot-paren) | `.( text) ( -- )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`[`](../language/03-interpreting-and-compiling.md#-left-bracket) | `[ ( -- )` | [Interpreting and compiling](../language/03-interpreting-and-compiling.md) |
| [`\`](../language/01-lexical-rules.md#-backslash) | `\ text` | [Lexical rules](../language/01-lexical-rules.md) |
| [`!`](../library/04-memory.md#-store) | `! ( x addr -- )` | [Memory and data space](../library/04-memory.md) |
| [`!$`](../library/12-managed-data.md#-string-store) | `!$ ( $ handle -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`!heapptr`](../library/12-managed-data.md#heapptr-1) | `!heapptr ( x handle -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`."`](../library/05-strings-and-characters.md#-dot-quote) | `." text" ( -- )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`#`](../library/06-numbers-in-and-out.md#-number-sign) | `# ( ud -- ud' )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`#>`](../library/06-numbers-in-and-out.md#-number-sign-greater) | `#> ( ud -- c-addr u )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`#s`](../library/06-numbers-in-and-out.md#s-1) | `#s ( ud -- 0 0 )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`#source`](../library/11-compiling-and-word-lists.md#source-2) | `#source ( -- addr )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`$+`](../library/12-managed-data.md#-string-plus) | `$+ ( $a $b -- $c )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$=`](../library/12-managed-data.md#-string-equals) | `$= ( $a $b -- flag )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$>addr`](../library/12-managed-data.md#addr) | `$>addr ( $ -- c-addr u )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$>f`](../library/12-managed-data.md#f-1) | `$>f ( $ -- true \| false ) ( F: -- r \| )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$>n`](../library/12-managed-data.md#n-1) | `$>n ( $ -- n true \| false )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$c@`](../library/12-managed-data.md#c) | `$c@ ( $ i -- codepoint )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$ci=`](../library/12-managed-data.md#ci) | `$ci= ( $a $b -- flag )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$clen`](../library/12-managed-data.md#clen) | `$clen ( $ -- u )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$cmp`](../library/12-managed-data.md#cmp) | `$cmp ( $a $b -- n )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$contains?`](../library/12-managed-data.md#contains) | `$contains? ( $needle $haystack -- flag )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$ends?`](../library/12-managed-data.md#ends) | `$ends? ( $suffix $s -- flag )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$find`](../library/12-managed-data.md#find) | `$find ( $needle $haystack -- i \| -1 )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$hash`](../library/12-managed-data.md#hash) | `$hash ( $ -- u )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$len`](../library/12-managed-data.md#len) | `$len ( $ -- u )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$lower`](../library/12-managed-data.md#lower) | `$lower ( $ -- $s )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$ltrim`](../library/12-managed-data.md#ltrim) | `$ltrim ( $ -- $s )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$repeat`](../library/12-managed-data.md#repeat) | `$repeat ( $ n -- $s )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$replace`](../library/12-managed-data.md#replace) | `$replace ( $needle $replacement $s -- $s' )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$rfind`](../library/12-managed-data.md#rfind) | `$rfind ( $needle $haystack -- i \| -1 )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$rtrim`](../library/12-managed-data.md#rtrim) | `$rtrim ( $ -- $s )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$slice`](../library/12-managed-data.md#slice) | `$slice ( $ start end -- $s )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$split`](../library/12-managed-data.md#split) | `$split ( $sep $s -- $1 ... $n n )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$starts?`](../library/12-managed-data.md#starts) | `$starts? ( $prefix $s -- flag )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$trim`](../library/12-managed-data.md#trim) | `$trim ( $ -- $s )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$upper`](../library/12-managed-data.md#upper) | `$upper ( $ -- $s )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$valid?`](../library/12-managed-data.md#valid) | `$valid? ( $ -- flag )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$validate`](../library/12-managed-data.md#validate) | `$validate ( $ -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`$words`](../library/12-managed-data.md#words) | `$words ( $ -- $1 ... $n n )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`'`](../language/03-interpreting-and-compiling.md#-tick) | `' name ( -- xt )` | [Interpreting and compiling](../language/03-interpreting-and-compiling.md) |
| [`[']`](../language/03-interpreting-and-compiling.md#-bracket-tick) | `['] name ( -- xt )` | [Interpreting and compiling](../language/03-interpreting-and-compiling.md) |
| [`'source`](../library/11-compiling-and-word-lists.md#source-1) | `'source ( -- addr )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`'source-id`](../library/11-compiling-and-word-lists.md#source-id-1) | `'source-id ( -- addr )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`*`](../library/02-arithmetic.md#-star) | `* ( n1 n2 -- n3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`*/`](../library/02-arithmetic.md#-star-slash) | `*/ ( n1 n2 n3 -- n4 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`*/mod`](../library/02-arithmetic.md#mod-2) | `*/mod ( n1 n2 n3 -- rem quot )` | [Arithmetic](../library/02-arithmetic.md) |
| [`+`](../library/02-arithmetic.md#-plus) | `+ ( n1 n2 -- n3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`+!`](../library/02-arithmetic.md#-plus-store) | `+! ( n addr -- )` | [Arithmetic](../library/02-arithmetic.md) |
| [`+cells`](../library/04-memory.md#cells-2) | `+cells ( n addr -- addr' )` | [Memory and data space](../library/04-memory.md) |
| [`+field`](../language/05-defining-words.md#field-1) | `+field name ( u1 u2 -- u3 )` | [Defining words](../language/05-defining-words.md) |
| [`+loop`](../language/04-control-structures.md#loop-1) | `+loop ( n -- )` | [Control structures](../language/04-control-structures.md) |
| [`+place`](../library/05-strings-and-characters.md#place-1) | `+place ( c-addr u dest -- )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`+to`](../language/05-defining-words.md#to-1) | `+to name ( n \| d -- ) ( F: \| r -- )` | [Defining words](../language/05-defining-words.md) |
| [`,`](../library/04-memory.md#-comma) | `, ( x -- )` | [Memory and data space](../library/04-memory.md) |
| [`-`](../library/02-arithmetic.md#-) | `- ( n1 n2 -- n3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`->`](../language/08-objects.md#-) | `-> selector ( i*x obj -- j*x )` | [Objects](../language/08-objects.md) |
| [`-aligned`](../library/04-memory.md#-aligned) | `-aligned ( addr -- a-addr )` | [Memory and data space](../library/04-memory.md) |
| [`-leading`](../library/05-strings-and-characters.md#-leading) | `-leading ( c-addr u -- c-addr' u' )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`-loop`](../language/04-control-structures.md#-loop) | `-loop ( n -- )` | [Control structures](../language/04-control-structures.md) |
| [`-rot`](../library/01-stack-words.md#-rot) | `-rot ( a b c -- c a b )` | [Stack words](../library/01-stack-words.md) |
| [`-scan`](../library/05-strings-and-characters.md#-scan) | `-scan ( c-addr u c -- c-addr' u' )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`-skip`](../library/05-strings-and-characters.md#-skip) | `-skip ( c-addr u c -- c-addr u' )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`-trailing`](../library/05-strings-and-characters.md#-trailing) | `-trailing ( c-addr u -- c-addr u' )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`/`](../library/02-arithmetic.md#-slash) | `/ ( n1 n2 -- n3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`/mod`](../library/02-arithmetic.md#mod-1) | `/mod ( n1 n2 -- rem quot )` | [Arithmetic](../library/02-arithmetic.md) |
| [`/string`](../library/05-strings-and-characters.md#string) | `/string ( c-addr u n -- c-addr+n u-n )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`0<`](../library/03-comparison-and-logic.md#0-2) | `0< ( n -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`0<>`](../library/03-comparison-and-logic.md#0-1) | `0<> ( x -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`0=`](../library/03-comparison-and-logic.md#0) | `0= ( x -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`0>`](../library/03-comparison-and-logic.md#0-3) | `0> ( n -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`0max`](../library/02-arithmetic.md#0max) | `0max ( n -- n' )` | [Arithmetic](../library/02-arithmetic.md) |
| [`1+`](../library/02-arithmetic.md#1) | `1+ ( n -- n+1 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`1+!`](../library/02-arithmetic.md#1-1) | `1+! ( addr -- )` | [Arithmetic](../library/02-arithmetic.md) |
| [`1+c!`](../library/02-arithmetic.md#1c) | `1+c! ( addr -- )` | [Arithmetic](../library/02-arithmetic.md) |
| [`1-`](../library/02-arithmetic.md#1-) | `1- ( n -- n-1 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`1-!`](../library/02-arithmetic.md#1--1) | `1-! ( addr -- )` | [Arithmetic](../library/02-arithmetic.md) |
| [`1-c!`](../library/02-arithmetic.md#1-c) | `1-c! ( addr -- )` | [Arithmetic](../library/02-arithmetic.md) |
| [`10*`](../library/02-arithmetic.md#10) | `10* ( n -- n*10 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`2!`](../library/04-memory.md#2-1) | `2! ( x1 x2 addr -- )` | [Memory and data space](../library/04-memory.md) |
| [`2*`](../library/02-arithmetic.md#2-1) | `2* ( n -- n*2 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`2+`](../library/02-arithmetic.md#2) | `2+ ( n -- n+2 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`2,`](../library/04-memory.md#2-2) | `2, ( x1 x2 -- )` | [Memory and data space](../library/04-memory.md) |
| [`2-`](../library/02-arithmetic.md#2-) | `2- ( n -- n-2 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`2/`](../library/02-arithmetic.md#2-2) | `2/ ( n -- n/2 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`2>r`](../library/01-stack-words.md#2r) | `2>r ( x1 x2 -- ) ( R: -- x1 x2 )` | [Stack words](../library/01-stack-words.md) |
| [`2@`](../library/04-memory.md#2) | `2@ ( addr -- x1 x2 )` | [Memory and data space](../library/04-memory.md) |
| [`2constant`](../language/05-defining-words.md#2constant) | `2constant name ( x1 x2 -- )` | [Defining words](../language/05-defining-words.md) |
| [`2drop`](../library/01-stack-words.md#2drop) | `2drop ( a b -- )` | [Stack words](../library/01-stack-words.md) |
| [`2dup`](../library/01-stack-words.md#2dup) | `2dup ( a b -- a b a b )` | [Stack words](../library/01-stack-words.md) |
| [`2fdup`](../library/07-floating-point.md#2fdup) | `2fdup ( F: r1 r2 -- r1 r2 r1 r2 )` | [Floating point](../library/07-floating-point.md) |
| [`2field:`](../language/05-defining-words.md#2field) | `2field: name ( u1 -- u2 )` | [Defining words](../language/05-defining-words.md) |
| [`2literal`](../library/11-compiling-and-word-lists.md#2literal) | `2literal ( x1 x2 -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`2nip`](../library/01-stack-words.md#2nip) | `2nip ( a b c d -- c d )` | [Stack words](../library/01-stack-words.md) |
| [`2over`](../library/01-stack-words.md#2over) | `2over ( a b c d -- a b c d a b )` | [Stack words](../library/01-stack-words.md) |
| [`2r>`](../library/01-stack-words.md#2r-1) | `2r> ( -- x1 x2 ) ( R: x1 x2 -- )` | [Stack words](../library/01-stack-words.md) |
| [`2r@`](../library/01-stack-words.md#2r-2) | `2r@ ( -- x1 x2 ) ( R: x1 x2 -- x1 x2 )` | [Stack words](../library/01-stack-words.md) |
| [`2rdrop`](../library/01-stack-words.md#2rdrop) | `2rdrop ( -- ) ( R: x1 x2 -- )` | [Stack words](../library/01-stack-words.md) |
| [`2rot`](../library/01-stack-words.md#2rot) | `2rot ( a b c d e f -- c d e f a b )` | [Stack words](../library/01-stack-words.md) |
| [`2swap`](../library/01-stack-words.md#2swap) | `2swap ( a b c d -- c d a b )` | [Stack words](../library/01-stack-words.md) |
| [`2to`](../language/05-defining-words.md#2to) | `2to name ( x1 x2 -- )` | [Defining words](../language/05-defining-words.md) |
| [`2value`](../language/05-defining-words.md#2value) | `2value name ( x1 x2 -- )` | [Defining words](../language/05-defining-words.md) |
| [`2variable`](../language/05-defining-words.md#2variable) | `2variable name ( -- )` | [Defining words](../language/05-defining-words.md) |
| [`3*`](../library/02-arithmetic.md#3) | `3* ( n -- n*3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`32>s`](../riscos/01-swi-calls.md#32s) | `32>s ( u -- n )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`3drop`](../library/01-stack-words.md#3drop) | `3drop ( a b c -- )` | [Stack words](../library/01-stack-words.md) |
| [`3dup`](../library/01-stack-words.md#3dup) | `3dup ( a b c -- a b c a b c )` | [Stack words](../library/01-stack-words.md) |
| [`4drop`](../library/01-stack-words.md#4drop) | `4drop ( a b c d -- )` | [Stack words](../library/01-stack-words.md) |
| [`4dup`](../library/01-stack-words.md#4dup) | `4dup ( a b c d -- a b c d a b c d )` | [Stack words](../library/01-stack-words.md) |
| [`5*`](../library/02-arithmetic.md#5) | `5* ( n -- n*5 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`:`](../language/03-interpreting-and-compiling.md#-colon) | `: name ( -- )` | [Interpreting and compiling](../language/03-interpreting-and-compiling.md) |
| [`:m`](../language/08-objects.md#m) | `:m selector ( -- )` | [Objects](../language/08-objects.md) |
| [`:noname`](../language/03-interpreting-and-compiling.md#noname) | `:noname ( -- xt )` | [Interpreting and compiling](../language/03-interpreting-and-compiling.md) |
| [`;`](../language/03-interpreting-and-compiling.md#-semicolon) | `; ( -- )` | [Interpreting and compiling](../language/03-interpreting-and-compiling.md) |
| [`;m`](../language/08-objects.md#m-1) | `;m ( -- )` | [Objects](../language/08-objects.md) |
| [`<`](../library/03-comparison-and-logic.md#less-than) | `< ( n1 n2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`<#`](../library/06-numbers-in-and-out.md#-less-number-sign) | `<# ( -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`<=`](../library/03-comparison-and-logic.md#-less-or-equal) | `<= ( n1 n2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`<>`](../library/03-comparison-and-logic.md#not-equals) | `<> ( n1 n2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`=`](../library/03-comparison-and-logic.md#-equals) | `= ( n1 n2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`>`](../library/03-comparison-and-logic.md#greater-than) | `> ( n1 n2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`>$`](../library/12-managed-data.md#-to-string) | `>$ ( c-addr u -- $ )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`>=`](../library/03-comparison-and-logic.md#-greater-or-equal) | `>= ( n1 n2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`>body`](../library/10-system-words.md#body) | `>body ( xt -- addr )` | [System words](../library/10-system-words.md) |
| [`>float`](../library/07-floating-point.md#float) | `>float ( c-addr u -- flag ) ( F: -- r \| )` | [Floating point](../library/07-floating-point.md) |
| [`>in`](../library/11-compiling-and-word-lists.md#in) | `>in ( -- addr )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`>name`](../library/10-system-words.md#name) | `>name ( xt -- nt \| 0 )` | [System words](../library/10-system-words.md) |
| [`>number`](../library/06-numbers-in-and-out.md#number) | `>number ( ud c-addr u -- ud' c-addr' u' )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`>r`](../library/01-stack-words.md#r) | `>r ( x -- ) ( R: -- x )` | [Stack words](../library/01-stack-words.md) |
| [`>regs`](../riscos/01-swi-calls.md#regs-1) | `>regs ( x0 ... xk-1 k -- )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`?`](../library/06-numbers-in-and-out.md#-question) | `? ( addr -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`?:`](../library/03-comparison-and-logic.md#-choose) | `?: ( flag a b -- a \| b )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`?do`](../language/04-control-structures.md#do-1) | `?do ( limit start -- )` | [Control structures](../language/04-control-structures.md) |
| [`?dup`](../library/01-stack-words.md#dup-1) | `?dup ( x -- 0 \| x x )` | [Stack words](../library/01-stack-words.md) |
| [`?leave`](../language/04-control-structures.md#leave-1) | `?leave ( flag -- )` | [Control structures](../language/04-control-structures.md) |
| [`?negate`](../library/02-arithmetic.md#negate-1) | `?negate ( n1 n2 -- n3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`?stack`](../library/11-compiling-and-word-lists.md#stack) | `?stack ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`?throw`](../language/07-exceptions-and-errors.md#throw-1) | `?throw ( flag n -- )` | [Errors and exceptions](../language/07-exceptions-and-errors.md) |
| [`@`](../library/04-memory.md#-fetch) | `@ ( addr -- x )` | [Memory and data space](../library/04-memory.md) |
| [`@$`](../library/12-managed-data.md#-string-fetch) | `@$ ( handle -- $ )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`@+!`](../library/02-arithmetic.md#-fetch-plus-store) | `@+! ( n addr -- old )` | [Arithmetic](../library/02-arithmetic.md) |
| [`]`](../language/03-interpreting-and-compiling.md#-right-bracket) | `] ( -- )` | [Interpreting and compiling](../language/03-interpreting-and-compiling.md) |
| [`abort`](../language/07-exceptions-and-errors.md#abort) | `abort ( i*x -- )` | [Errors and exceptions](../language/07-exceptions-and-errors.md) |
| [`abort"`](../language/07-exceptions-and-errors.md#abort-1) | `abort" text" ( flag -- )` | [Errors and exceptions](../language/07-exceptions-and-errors.md) |
| [`abs`](../library/02-arithmetic.md#abs) | `abs ( n -- u )` | [Arithmetic](../library/02-arithmetic.md) |
| [`accept`](../library/09-console-and-time.md#accept) | `accept ( c-addr +n1 -- +n2 )` | [Console and time](../library/09-console-and-time.md) |
| [`action-of`](../language/05-defining-words.md#action-of) | `action-of name ( -- xt )` | [Defining words](../language/05-defining-words.md) |
| [`addr-of`](../language/08-objects.md#addr-of) | `addr-of name ( -- addr )` | [Objects](../language/08-objects.md) |
| [`again`](../language/04-control-structures.md#again) | `again ( -- )` | [Control structures](../language/04-control-structures.md) |
| [`ahead`](../language/04-control-structures.md#ahead) | `ahead ( -- )` | [Control structures](../language/04-control-structures.md) |
| [`alias`](../language/05-defining-words.md#alias) | `alias name ( xt -- )` | [Defining words](../language/05-defining-words.md) |
| [`align`](../library/04-memory.md#align) | `align ( -- )` | [Memory and data space](../library/04-memory.md) |
| [`aligned`](../library/04-memory.md#aligned) | `aligned ( addr -- a-addr )` | [Memory and data space](../library/04-memory.md) |
| [`allocate`](../library/04-memory.md#allocate) | `allocate ( u -- addr ior )` | [Memory and data space](../library/04-memory.md) |
| [`allot`](../library/04-memory.md#allot) | `allot ( n -- )` | [Memory and data space](../library/04-memory.md) |
| [`also`](../library/11-compiling-and-word-lists.md#also) | `also ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`and`](../library/03-comparison-and-logic.md#and) | `and ( x1 x2 -- x3 )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`append`](../library/05-strings-and-characters.md#append) | `append ( c-addr u dest -- )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`arshift`](../library/03-comparison-and-logic.md#arshift) | `arshift ( n u -- n' )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`assert`](../language/07-exceptions-and-errors.md#assert) | `assert ( flag c-addr u -- )` | [Errors and exceptions](../language/07-exceptions-and-errors.md) |
| [`at-xy`](../library/09-console-and-time.md#at-xy) | `at-xy ( col row -- )` | [Console and time](../library/09-console-and-time.md) |
| [`b!`](../library/04-memory.md#b-1) | `b! ( b addr -- )` | [Memory and data space](../library/04-memory.md) |
| [`b@`](../library/04-memory.md#b) | `b@ ( addr -- b )` | [Memory and data space](../library/04-memory.md) |
| [`base`](../library/06-numbers-in-and-out.md#base) | `base ( -- addr )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`base!`](../library/06-numbers-in-and-out.md#base-2) | `base! ( n -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`base@`](../library/06-numbers-in-and-out.md#base-1) | `base@ ( -- n )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`begin`](../language/04-control-structures.md#begin) | `begin ( -- )` | [Control structures](../language/04-control-structures.md) |
| [`begin-structure`](../language/05-defining-words.md#begin-structure) | `begin-structure name ( -- addr 0 )` | [Defining words](../language/05-defining-words.md) |
| [`bin`](../library/08-files.md#bin) | `bin ( fam -- fam )` | [Files](../library/08-files.md) |
| [`bin.`](../library/06-numbers-in-and-out.md#bin) | `bin. ( u -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`binary`](../library/06-numbers-in-and-out.md#binary) | `binary ( -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`bits>f`](../library/07-floating-point.md#bitsf) | `bits>f ( x -- ) ( F: -- r )` | [Floating point](../library/07-floating-point.md) |
| [`bl`](../library/09-console-and-time.md#bl) | `bl ( -- 32 )` | [Console and time](../library/09-console-and-time.md) |
| [`blank`](../library/04-memory.md#blank) | `blank ( addr u -- )` | [Memory and data space](../library/04-memory.md) |
| [`bounds`](../library/04-memory.md#bounds) | `bounds ( addr u -- addr+u addr )` | [Memory and data space](../library/04-memory.md) |
| [`buffer:`](../language/05-defining-words.md#buffer) | `buffer: name ( u -- )` | [Defining words](../language/05-defining-words.md) |
| [`bye`](../language/09-programs-and-files.md#bye) | `bye ( -- )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`c!`](../library/04-memory.md#c-1) | `c! ( c addr -- )` | [Memory and data space](../library/04-memory.md) |
| [`c"`](../library/05-strings-and-characters.md#c) | `c" text" ( -- c-addr )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`c+!`](../library/02-arithmetic.md#c) | `c+! ( c addr -- )` | [Arithmetic](../library/02-arithmetic.md) |
| [`c+place`](../library/05-strings-and-characters.md#cplace) | `c+place ( c dest -- )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`c,`](../library/04-memory.md#c-2) | `c, ( c -- )` | [Memory and data space](../library/04-memory.md) |
| [`c@`](../library/04-memory.md#c) | `c@ ( addr -- c )` | [Memory and data space](../library/04-memory.md) |
| [`case`](../language/04-control-structures.md#case) | `case ( x -- x )` | [Control structures](../language/04-control-structures.md) |
| [`catch`](../language/07-exceptions-and-errors.md#catch) | `catch ( i*x xt -- j*x 0 \| i*x n )` | [Errors and exceptions](../language/07-exceptions-and-errors.md) |
| [`cell`](../library/04-memory.md#cell) | `cell ( -- 8 )` | [Memory and data space](../library/04-memory.md) |
| [`cell+`](../library/04-memory.md#cell-1) | `cell+ ( addr -- addr+8 )` | [Memory and data space](../library/04-memory.md) |
| [`cell-`](../library/04-memory.md#cell-) | `cell- ( addr -- addr-8 )` | [Memory and data space](../library/04-memory.md) |
| [`cells`](../library/04-memory.md#cells) | `cells ( n -- n*8 )` | [Memory and data space](../library/04-memory.md) |
| [`cells+`](../library/04-memory.md#cells-1) | `cells+ ( addr n -- addr' )` | [Memory and data space](../library/04-memory.md) |
| [`cells-`](../library/04-memory.md#cells-) | `cells- ( addr n -- addr' )` | [Memory and data space](../library/04-memory.md) |
| [`cfield:`](../language/05-defining-words.md#cfield) | `cfield: name ( u1 -- u2 )` | [Defining words](../language/05-defining-words.md) |
| [`char`](../library/05-strings-and-characters.md#char) | `char name ( -- c )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`char$`](../library/12-managed-data.md#char) | `char$ ( codepoint -- $ )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`char+`](../library/04-memory.md#char) | `char+ ( addr -- addr+1 )` | [Memory and data space](../library/04-memory.md) |
| [`char-`](../library/04-memory.md#char-) | `char- ( addr -- addr-1 )` | [Memory and data space](../library/04-memory.md) |
| [`[char]`](../library/05-strings-and-characters.md#char-1) | `[char] name ( -- c )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`chars`](../library/04-memory.md#chars) | `chars ( n -- n )` | [Memory and data space](../library/04-memory.md) |
| [`.class`](../language/08-objects.md#class-2) | `.class ( obj -- )` | [Objects](../language/08-objects.md) |
| [`class`](../language/08-objects.md#class) | `class name ( -- )` | [Objects](../language/08-objects.md) |
| [`class-name`](../language/08-objects.md#class-name) | `class-name ( class -- c-addr u )` | [Objects](../language/08-objects.md) |
| [`class-of`](../language/08-objects.md#class-of) | `class-of ( obj -- class \| 0 )` | [Objects](../language/08-objects.md) |
| [`class?`](../language/08-objects.md#class-1) | `class? ( x -- flag )` | [Objects](../language/08-objects.md) |
| [`close-file`](../library/08-files.md#close-file) | `close-file ( fid -- ior )` | [Files](../library/08-files.md) |
| [`cmove`](../library/04-memory.md#cmove) | `cmove ( from to u -- )` | [Memory and data space](../library/04-memory.md) |
| [`cmove>`](../library/04-memory.md#cmove-1) | `cmove> ( from to u -- )` | [Memory and data space](../library/04-memory.md) |
| [`compare`](../library/05-strings-and-characters.md#compare) | `compare ( c-addr1 u1 c-addr2 u2 -- n )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`compile,`](../library/11-compiling-and-word-lists.md#compile-1) | `compile, ( xt -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`compile-name`](../library/11-compiling-and-word-lists.md#compile-name) | `compile-name ( c-addr u -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`[compile]`](../library/11-compiling-and-word-lists.md#compile) | `[compile] name ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`constant`](../language/05-defining-words.md#constant) | `constant name ( x -- )` | [Defining words](../language/05-defining-words.md) |
| [`contains?`](../library/05-strings-and-characters.md#contains) | `contains? ( c-addr1 u1 c-addr2 u2 -- flag )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`count`](../library/05-strings-and-characters.md#count) | `count ( c-addr -- c-addr+1 u )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`count-bits`](../library/03-comparison-and-logic.md#count-bits) | `count-bits ( x -- n )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`cr`](../library/09-console-and-time.md#cr) | `cr ( -- )` | [Console and time](../library/09-console-and-time.md) |
| [`create`](../language/05-defining-words.md#create) | `create name ( -- )` | [Defining words](../language/05-defining-words.md) |
| [`create-file`](../library/08-files.md#create-file) | `create-file ( c-addr u fam -- fid ior )` | [Files](../library/08-files.md) |
| [`cube`](../library/02-arithmetic.md#cube) | `cube ( n -- n*n*n )` | [Arithmetic](../library/02-arithmetic.md) |
| [`d+`](../library/02-arithmetic.md#d) | `d+ ( d1 d2 -- d3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`d+!`](../library/02-arithmetic.md#d-1) | `d+! ( d addr -- )` | [Arithmetic](../library/02-arithmetic.md) |
| [`d-`](../library/02-arithmetic.md#d-) | `d- ( d1 d2 -- d3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`d.`](../library/06-numbers-in-and-out.md#d) | `d. ( d -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`d.r`](../library/06-numbers-in-and-out.md#dr) | `d.r ( d width -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`d0<`](../library/03-comparison-and-logic.md#d0-2) | `d0< ( d -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`d0<=`](../library/03-comparison-and-logic.md#d0-4) | `d0<= ( d -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`d0<>`](../library/03-comparison-and-logic.md#d0-1) | `d0<> ( d -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`d0=`](../library/03-comparison-and-logic.md#d0) | `d0= ( d -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`d0>`](../library/03-comparison-and-logic.md#d0-3) | `d0> ( d -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`d0>=`](../library/03-comparison-and-logic.md#d0-5) | `d0>= ( d -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`d2*`](../library/02-arithmetic.md#d2) | `d2* ( d -- d*2 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`d2/`](../library/02-arithmetic.md#d2-1) | `d2/ ( d -- d/2 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`d<`](../library/03-comparison-and-logic.md#d-2) | `d< ( d1 d2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`d<=`](../library/03-comparison-and-logic.md#d-4) | `d<= ( d1 d2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`d<>`](../library/03-comparison-and-logic.md#d-1) | `d<> ( d1 d2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`d=`](../library/03-comparison-and-logic.md#d) | `d= ( d1 d2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`d>`](../library/03-comparison-and-logic.md#d-3) | `d> ( d1 d2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`d>=`](../library/03-comparison-and-logic.md#d-5) | `d>= ( d1 d2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`d>f`](../library/07-floating-point.md#df) | `d>f ( d -- ) ( F: -- r )` | [Floating point](../library/07-floating-point.md) |
| [`d>s`](../library/02-arithmetic.md#ds) | `d>s ( d -- n )` | [Arithmetic](../library/02-arithmetic.md) |
| [`dabs`](../library/02-arithmetic.md#dabs) | `dabs ( d -- ud )` | [Arithmetic](../library/02-arithmetic.md) |
| [`dec.`](../library/06-numbers-in-and-out.md#dec) | `dec. ( n -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`decimal`](../library/06-numbers-in-and-out.md#decimal) | `decimal ( -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`defer`](../language/05-defining-words.md#defer) | `defer name ( -- )` | [Defining words](../language/05-defining-words.md) |
| [`defer!`](../language/05-defining-words.md#defer-2) | `defer! ( xt2 xt1 -- )` | [Defining words](../language/05-defining-words.md) |
| [`defer@`](../language/05-defining-words.md#defer-1) | `defer@ ( xt1 -- xt2 )` | [Defining words](../language/05-defining-words.md) |
| [`[defined]`](../language/09-programs-and-files.md#defined) | `[defined] name ( -- flag )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`definitions`](../library/11-compiling-and-word-lists.md#definitions) | `definitions ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`delete-file`](../library/08-files.md#delete-file) | `delete-file ( c-addr u -- ior )` | [Files](../library/08-files.md) |
| [`depth`](../library/01-stack-words.md#depth) | `depth ( -- n )` | [Stack words](../library/01-stack-words.md) |
| [`df!`](../library/07-floating-point.md#df-2) | `df! ( addr -- ) ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`df@`](../library/07-floating-point.md#df-1) | `df@ ( addr -- ) ( F: -- r )` | [Floating point](../library/07-floating-point.md) |
| [`dfalign`](../library/07-floating-point.md#dfalign) | `dfalign ( -- )` | [Floating point](../library/07-floating-point.md) |
| [`dfaligned`](../library/07-floating-point.md#dfaligned) | `dfaligned ( addr -- addr' )` | [Floating point](../library/07-floating-point.md) |
| [`dfloat+`](../library/07-floating-point.md#dfloat) | `dfloat+ ( addr -- addr+8 )` | [Floating point](../library/07-floating-point.md) |
| [`dfloats`](../library/07-floating-point.md#dfloats) | `dfloats ( n -- n*8 )` | [Floating point](../library/07-floating-point.md) |
| [`digit`](../library/06-numbers-in-and-out.md#digit) | `digit ( c base -- n true \| c false )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`dmax`](../library/02-arithmetic.md#dmax) | `dmax ( d1 d2 -- d3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`dmin`](../library/02-arithmetic.md#dmin) | `dmin ( d1 d2 -- d3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`dnegate`](../library/02-arithmetic.md#dnegate) | `dnegate ( d -- -d )` | [Arithmetic](../library/02-arithmetic.md) |
| [`do`](../language/04-control-structures.md#do) | `do ( limit start -- )` | [Control structures](../language/04-control-structures.md) |
| [`does>`](../language/05-defining-words.md#does) | `: name ... create ... does> ... ;` | [Defining words](../language/05-defining-words.md) |
| [`drop`](../library/01-stack-words.md#drop) | `drop ( x -- )` | [Stack words](../library/01-stack-words.md) |
| [`du.`](../library/06-numbers-in-and-out.md#du) | `du. ( ud -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`du<`](../library/03-comparison-and-logic.md#du) | `du< ( ud1 ud2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`du<=`](../library/03-comparison-and-logic.md#du-2) | `du<= ( ud1 ud2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`du>`](../library/03-comparison-and-logic.md#du-1) | `du> ( ud1 ud2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`du>=`](../library/03-comparison-and-logic.md#du-3) | `du>= ( ud1 ud2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`dump`](../library/10-system-words.md#dump) | `dump ( addr u -- )` | [System words](../library/10-system-words.md) |
| [`dup`](../library/01-stack-words.md#dup) | `dup ( x -- x x )` | [Stack words](../library/01-stack-words.md) |
| [`dup>r`](../library/01-stack-words.md#dupr) | `dup>r ( x -- x ) ( R: -- x )` | [Stack words](../library/01-stack-words.md) |
| [`else`](../language/04-control-structures.md#else) | `else ( -- )` | [Control structures](../language/04-control-structures.md) |
| [`[else]`](../language/09-programs-and-files.md#else) | `[else] ( -- )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`emit`](../library/09-console-and-time.md#emit) | `emit ( c -- )` | [Console and time](../library/09-console-and-time.md) |
| [`empty$`](../library/12-managed-data.md#empty) | `empty$ ( -- $ )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`end-class`](../language/08-objects.md#end-class) | `end-class ( -- )` | [Objects](../language/08-objects.md) |
| [`end-structure`](../language/05-defining-words.md#end-structure) | `end-structure ( addr u -- )` | [Defining words](../language/05-defining-words.md) |
| [`endcase`](../language/04-control-structures.md#endcase) | `endcase ( x -- )` | [Control structures](../language/04-control-structures.md) |
| [`endof`](../language/04-control-structures.md#endof) | `endof ( -- )` | [Control structures](../language/04-control-structures.md) |
| [`ends-with?`](../library/05-strings-and-characters.md#ends-with) | `ends-with? ( c-addr1 u1 c-addr2 u2 -- flag )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`environment?`](../library/10-system-words.md#environment) | `environment? ( c-addr u -- false )` | [System words](../library/10-system-words.md) |
| [`erase`](../library/04-memory.md#erase) | `erase ( addr u -- )` | [Memory and data space](../library/04-memory.md) |
| [`.error`](../riscos/01-swi-calls.md#error) | `.error ( err -- )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`evaluate`](../library/11-compiling-and-word-lists.md#evaluate) | `evaluate ( i*x c-addr u -- j*x )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`exchange`](../library/04-memory.md#exchange) | `exchange ( addr1 addr2 -- )` | [Memory and data space](../library/04-memory.md) |
| [`execute`](../library/10-system-words.md#execute) | `execute ( i*x xt -- j*x )` | [System words](../library/10-system-words.md) |
| [`execute-parsing`](../library/11-compiling-and-word-lists.md#execute-parsing) | `execute-parsing ( i*x c-addr u xt -- j*x )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`exit`](../language/04-control-structures.md#exit) | `exit ( -- )` | [Control structures](../language/04-control-structures.md) |
| [`f!`](../library/07-floating-point.md#f-12) | `f! ( addr -- ) ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`f*`](../library/07-floating-point.md#f-1) | `f* ( F: r1 r2 -- r3 )` | [Floating point](../library/07-floating-point.md) |
| [`f**`](../library/07-floating-point.md#f-3) | `f** ( F: r1 r2 -- r3 )` | [Floating point](../library/07-floating-point.md) |
| [`f+`](../library/07-floating-point.md#f) | `f+ ( F: r1 r2 -- r3 )` | [Floating point](../library/07-floating-point.md) |
| [`f,`](../library/07-floating-point.md#f-13) | `f, ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`f-`](../library/07-floating-point.md#f-) | `f- ( F: r1 r2 -- r3 )` | [Floating point](../library/07-floating-point.md) |
| [`f.`](../library/07-floating-point.md#f-14) | `f. ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`f/`](../library/07-floating-point.md#f-2) | `f/ ( F: r1 r2 -- r3 )` | [Floating point](../library/07-floating-point.md) |
| [`f0<`](../library/07-floating-point.md#f0-2) | `f0< ( -- flag ) ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`f0<>`](../library/07-floating-point.md#f0-1) | `f0<> ( -- flag ) ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`f0=`](../library/07-floating-point.md#f0) | `f0= ( -- flag ) ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`f0>`](../library/07-floating-point.md#f0-3) | `f0> ( -- flag ) ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`f2*`](../library/07-floating-point.md#f2) | `f2* ( F: r -- r*2 )` | [Floating point](../library/07-floating-point.md) |
| [`f2/`](../library/07-floating-point.md#f2-1) | `f2/ ( F: r -- r/2 )` | [Floating point](../library/07-floating-point.md) |
| [`f<`](../library/07-floating-point.md#f-4) | `f< ( -- flag ) ( F: r1 r2 -- )` | [Floating point](../library/07-floating-point.md) |
| [`f<=`](../library/07-floating-point.md#f-6) | `f<= ( -- flag ) ( F: r1 r2 -- )` | [Floating point](../library/07-floating-point.md) |
| [`f<>`](../library/07-floating-point.md#f-9) | `f<> ( -- flag ) ( F: r1 r2 -- )` | [Floating point](../library/07-floating-point.md) |
| [`f=`](../library/07-floating-point.md#f-8) | `f= ( -- flag ) ( F: r1 r2 -- )` | [Floating point](../library/07-floating-point.md) |
| [`f>`](../library/07-floating-point.md#f-5) | `f> ( -- flag ) ( F: r1 r2 -- )` | [Floating point](../library/07-floating-point.md) |
| [`f>$`](../library/12-managed-data.md#f) | `f>$ ( -- $ ) ( F: r -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`f>=`](../library/07-floating-point.md#f-7) | `f>= ( -- flag ) ( F: r1 r2 -- )` | [Floating point](../library/07-floating-point.md) |
| [`f>bits`](../library/07-floating-point.md#fbits) | `f>bits ( -- x ) ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`f>d`](../library/07-floating-point.md#fd) | `f>d ( -- d ) ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`f>s`](../library/07-floating-point.md#fs) | `f>s ( -- n ) ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`f@`](../library/07-floating-point.md#f-11) | `f@ ( addr -- ) ( F: -- r )` | [Floating point](../library/07-floating-point.md) |
| [`fabs`](../library/07-floating-point.md#fabs) | `fabs ( F: r -- \|r\| )` | [Floating point](../library/07-floating-point.md) |
| [`facos`](../library/07-floating-point.md#facos) | `facos ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`facosh`](../library/07-floating-point.md#facosh) | `facosh ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`falign`](../library/04-memory.md#falign) | `falign ( -- )` | [Memory and data space](../library/04-memory.md) |
| [`faligned`](../library/04-memory.md#faligned) | `faligned ( addr -- a-addr )` | [Memory and data space](../library/04-memory.md) |
| [`falog`](../library/07-floating-point.md#falog) | `falog ( F: r -- 10^r )` | [Floating point](../library/07-floating-point.md) |
| [`false`](../library/03-comparison-and-logic.md#false) | `false ( -- 0 )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`fasin`](../library/07-floating-point.md#fasin) | `fasin ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`fasinh`](../library/07-floating-point.md#fasinh) | `fasinh ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`fatan`](../library/07-floating-point.md#fatan) | `fatan ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`fatan2`](../library/07-floating-point.md#fatan2) | `fatan2 ( F: y x -- r )` | [Floating point](../library/07-floating-point.md) |
| [`fatanh`](../library/07-floating-point.md#fatanh) | `fatanh ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`fconstant`](../library/07-floating-point.md#fconstant) | `fconstant name ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`fcos`](../library/07-floating-point.md#fcos) | `fcos ( F: r -- cos r )` | [Floating point](../library/07-floating-point.md) |
| [`fcosh`](../library/07-floating-point.md#fcosh) | `fcosh ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`fdepth`](../library/07-floating-point.md#fdepth) | `fdepth ( -- n )` | [Floating point](../library/07-floating-point.md) |
| [`fdrop`](../library/07-floating-point.md#fdrop) | `fdrop ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`fdup`](../library/07-floating-point.md#fdup) | `fdup ( F: r -- r r )` | [Floating point](../library/07-floating-point.md) |
| [`fe.`](../library/07-floating-point.md#fe) | `fe. ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`fexp`](../library/07-floating-point.md#fexp) | `fexp ( F: r -- e^r )` | [Floating point](../library/07-floating-point.md) |
| [`fexpm1`](../library/07-floating-point.md#fexpm1) | `fexpm1 ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`ffield:`](../language/05-defining-words.md#ffield) | `ffield: name ( u1 -- u2 )` | [Defining words](../language/05-defining-words.md) |
| [`field:`](../language/05-defining-words.md#field) | `field: name ( u1 -- u2 )` | [Defining words](../language/05-defining-words.md) |
| [`file-position`](../library/08-files.md#file-position) | `file-position ( fid -- ud ior )` | [Files](../library/08-files.md) |
| [`file-size`](../library/08-files.md#file-size) | `file-size ( fid -- ud ior )` | [Files](../library/08-files.md) |
| [`fill`](../library/04-memory.md#fill) | `fill ( addr u c -- )` | [Memory and data space](../library/04-memory.md) |
| [`find`](../library/10-system-words.md#find) | `find ( c-addr -- c-addr 0 \| xt 1 \| xt -1 )` | [System words](../library/10-system-words.md) |
| [`find-name`](../library/10-system-words.md#find-name) | `find-name ( c-addr u -- nt \| 0 )` | [System words](../library/10-system-words.md) |
| [`flit`](../library/07-floating-point.md#flit) | `flit ( x -- ) ( F: -- r )` | [Floating point](../library/07-floating-point.md) |
| [`fliteral`](../library/07-floating-point.md#fliteral) | `fliteral ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`fln`](../library/07-floating-point.md#fln) | `fln ( F: r -- ln r )` | [Floating point](../library/07-floating-point.md) |
| [`flnp1`](../library/07-floating-point.md#flnp1) | `flnp1 ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`float+`](../library/04-memory.md#float) | `float+ ( addr -- addr+8 )` | [Memory and data space](../library/04-memory.md) |
| [`floats`](../library/04-memory.md#floats) | `floats ( n -- n*8 )` | [Memory and data space](../library/04-memory.md) |
| [`flog`](../library/07-floating-point.md#flog) | `flog ( F: r -- log10 r )` | [Floating point](../library/07-floating-point.md) |
| [`floor`](../library/07-floating-point.md#floor) | `floor ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`flush-file`](../library/08-files.md#flush-file) | `flush-file ( fid -- ior )` | [Files](../library/08-files.md) |
| [`fm/mod`](../library/02-arithmetic.md#fmmod) | `fm/mod ( d n -- mod quot )` | [Arithmetic](../library/02-arithmetic.md) |
| [`fmax`](../library/07-floating-point.md#fmax) | `fmax ( F: r1 r2 -- r3 )` | [Floating point](../library/07-floating-point.md) |
| [`fmin`](../library/07-floating-point.md#fmin) | `fmin ( F: r1 r2 -- r3 )` | [Floating point](../library/07-floating-point.md) |
| [`fnegate`](../library/07-floating-point.md#fnegate) | `fnegate ( F: r -- -r )` | [Floating point](../library/07-floating-point.md) |
| [`fnip`](../library/07-floating-point.md#fnip) | `fnip ( F: r1 r2 -- r2 )` | [Floating point](../library/07-floating-point.md) |
| [`forget`](../language/09-programs-and-files.md#forget) | `forget name ( -- )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`forth`](../library/11-compiling-and-word-lists.md#forth) | `forth ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`forth-wordlist`](../library/11-compiling-and-word-lists.md#forth-wordlist) | `forth-wordlist ( -- wid )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`fover`](../library/07-floating-point.md#fover) | `fover ( F: r1 r2 -- r1 r2 r1 )` | [Floating point](../library/07-floating-point.md) |
| [`free`](../library/04-memory.md#free) | `free ( addr -- ior )` | [Memory and data space](../library/04-memory.md) |
| [`frot`](../library/07-floating-point.md#frot) | `frot ( F: r1 r2 r3 -- r2 r3 r1 )` | [Floating point](../library/07-floating-point.md) |
| [`fround`](../library/07-floating-point.md#fround) | `fround ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`fs.`](../library/07-floating-point.md#fs-1) | `fs. ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`fsin`](../library/07-floating-point.md#fsin) | `fsin ( F: r -- sin r )` | [Floating point](../library/07-floating-point.md) |
| [`fsincos`](../library/07-floating-point.md#fsincos) | `fsincos ( F: r -- rsin rcos )` | [Floating point](../library/07-floating-point.md) |
| [`fsinh`](../library/07-floating-point.md#fsinh) | `fsinh ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`fsqrt`](../library/07-floating-point.md#fsqrt) | `fsqrt ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`fswap`](../library/07-floating-point.md#fswap) | `fswap ( F: r1 r2 -- r2 r1 )` | [Floating point](../library/07-floating-point.md) |
| [`ftan`](../library/07-floating-point.md#ftan) | `ftan ( F: r -- tan r )` | [Floating point](../library/07-floating-point.md) |
| [`ftanh`](../library/07-floating-point.md#ftanh) | `ftanh ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`ftrunc`](../library/07-floating-point.md#ftrunc) | `ftrunc ( F: r -- r' )` | [Floating point](../library/07-floating-point.md) |
| [`fvalue`](../library/07-floating-point.md#fvalue) | `fvalue name ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`fvariable`](../library/07-floating-point.md#fvariable) | `fvariable name ( -- )` | [Floating point](../library/07-floating-point.md) |
| [`f~`](../library/07-floating-point.md#f-10) | `f~ ( -- flag ) ( F: r1 r2 r3 -- )` | [Floating point](../library/07-floating-point.md) |
| [`(gc)`](../library/12-managed-data.md#gc) | `(gc) ( -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`gc-cycle`](../library/12-managed-data.md#gc-cycle) | `gc-cycle ( -- n )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`gc-minor`](../library/12-managed-data.md#gc-minor) | `gc-minor ( -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`get-current`](../library/11-compiling-and-word-lists.md#get-current) | `get-current ( -- wid )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`get-order`](../library/11-compiling-and-word-lists.md#get-order) | `get-order ( -- widn ... wid1 n )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`HEAPPTR`](../library/12-managed-data.md#heapptr) | `HEAPPTR name ( -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`here`](../library/04-memory.md#here) | `here ( -- addr )` | [Memory and data space](../library/04-memory.md) |
| [`hex`](../library/06-numbers-in-and-out.md#hex-1) | `hex ( -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`hex.`](../library/06-numbers-in-and-out.md#hex) | `hex. ( u -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`hold`](../library/06-numbers-in-and-out.md#hold) | `hold ( c -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`holds`](../library/06-numbers-in-and-out.md#holds) | `holds ( c-addr u -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`hotfvariable`](../library/07-floating-point.md#hotfvariable) | `hotfvariable name ( -- )` | [Floating point](../library/07-floating-point.md) |
| [`hotvariable`](../language/05-defining-words.md#hotvariable) | `hotvariable name ( -- )` | [Defining words](../language/05-defining-words.md) |
| [`i`](../language/04-control-structures.md#i) | `i ( -- n )` | [Control structures](../language/04-control-structures.md) |
| [`icompare`](../library/05-strings-and-characters.md#icompare) | `icompare ( c-addr1 u1 c-addr2 u2 -- n )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`if`](../language/04-control-structures.md#if) | `if ( flag -- )` | [Control structures](../language/04-control-structures.md) |
| [`[if]`](../language/09-programs-and-files.md#if) | `[if] ( flag -- )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`immediate`](../library/11-compiling-and-word-lists.md#immediate) | `immediate ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`include`](../language/09-programs-and-files.md#include) | `include filename ( -- )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`include-file`](../language/09-programs-and-files.md#include-file) | `include-file ( i*x fid -- j*x )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`included`](../language/09-programs-and-files.md#included) | `included ( i*x c-addr u -- j*x )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`inline`](../library/11-compiling-and-word-lists.md#inline) | `inline ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`interpret`](../library/11-compiling-and-word-lists.md#interpret) | `interpret ( i*x -- j*x )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`invert`](../library/03-comparison-and-logic.md#invert) | `invert ( x -- x' )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`is`](../language/05-defining-words.md#is) | `is name ( xt -- )` | [Defining words](../language/05-defining-words.md) |
| [`is-a?`](../language/08-objects.md#is-a) | `is-a? ( obj class -- flag )` | [Objects](../language/08-objects.md) |
| [`istr=`](../library/05-strings-and-characters.md#istr) | `istr= ( c-addr1 u1 c-addr2 u2 -- flag )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`ivar:`](../language/08-objects.md#ivar) | `ivar: name ( size -- )` | [Objects](../language/08-objects.md) |
| [`j`](../language/04-control-structures.md#j) | `j ( -- n )` | [Control structures](../language/04-control-structures.md) |
| [`k`](../language/04-control-structures.md#k) | `k ( -- n )` | [Control structures](../language/04-control-structures.md) |
| [`key`](../library/09-console-and-time.md#key) | `key ( -- c )` | [Console and time](../library/09-console-and-time.md) |
| [`key?`](../library/09-console-and-time.md#key-1) | `key? ( -- flag )` | [Console and time](../library/09-console-and-time.md) |
| [`L!`](../library/04-memory.md#l-1) | `L! ( u addr -- )` | [Memory and data space](../library/04-memory.md) |
| [`L,`](../library/04-memory.md#l-2) | `L, ( x -- )` | [Memory and data space](../library/04-memory.md) |
| [`L@`](../library/04-memory.md#l) | `L@ ( addr -- u )` | [Memory and data space](../library/04-memory.md) |
| [`largest`](../library/10-system-words.md#largest) | `largest ( addr n -- addr' x )` | [System words](../library/10-system-words.md) |
| [`lastchar`](../library/05-strings-and-characters.md#lastchar) | `lastchar ( c-addr -- c )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`latest`](../library/10-system-words.md#latest) | `latest ( -- nt )` | [System words](../library/10-system-words.md) |
| [`latestxt`](../library/10-system-words.md#latestxt) | `latestxt ( -- xt )` | [System words](../library/10-system-words.md) |
| [`leave`](../language/04-control-structures.md#leave) | `leave ( -- )` | [Control structures](../language/04-control-structures.md) |
| [`lfield:`](../language/05-defining-words.md#lfield) | `lfield: name ( u1 -- u2 )` | [Defining words](../language/05-defining-words.md) |
| [`literal`](../language/03-interpreting-and-compiling.md#literal) | `literal ( x -- )` | [Interpreting and compiling](../language/03-interpreting-and-compiling.md) |
| [`(local)`](../language/06-locals.md#local) | `(local) ( c-addr u -- )` | [Local variables](../language/06-locals.md) |
| [`loop`](../language/04-control-structures.md#loop) | `loop ( -- )` | [Control structures](../language/04-control-structures.md) |
| [`lowc`](../library/05-strings-and-characters.md#lowc) | `lowc ( c -- c' )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`lower`](../library/05-strings-and-characters.md#lower) | `lower ( c-addr u -- )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`lowercase`](../library/05-strings-and-characters.md#lowercase) | `lowercase ( c-addr -- c-addr )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`lsbit`](../library/03-comparison-and-logic.md#lsbit) | `lsbit ( x -- n )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`lshift`](../library/03-comparison-and-logic.md#lshift) | `lshift ( x u -- x' )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`m*`](../library/02-arithmetic.md#m-1) | `m* ( n1 n2 -- d )` | [Arithmetic](../library/02-arithmetic.md) |
| [`m*/`](../library/02-arithmetic.md#m-2) | `m*/ ( d1 n1 n2 -- d2 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`m+`](../library/02-arithmetic.md#m) | `m+ ( d n -- d' )` | [Arithmetic](../library/02-arithmetic.md) |
| [`marker`](../language/09-programs-and-files.md#marker) | `marker name ( -- )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`max`](../library/02-arithmetic.md#max) | `max ( n1 n2 -- n3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`max-char`](../library/10-system-words.md#max-char) | `max-char ( -- 255 )` | [System words](../library/10-system-words.md) |
| [`max-n`](../library/10-system-words.md#max-n) | `max-n ( -- n )` | [System words](../library/10-system-words.md) |
| [`max-u`](../library/10-system-words.md#max-u) | `max-u ( -- u )` | [System words](../library/10-system-words.md) |
| [`min`](../library/02-arithmetic.md#min) | `min ( n1 n2 -- n3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`min-n`](../library/10-system-words.md#min-n) | `min-n ( -- n )` | [System words](../library/10-system-words.md) |
| [`mod`](../library/02-arithmetic.md#mod) | `mod ( n1 n2 -- n3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`move`](../library/04-memory.md#move) | `move ( from to u -- )` | [Memory and data space](../library/04-memory.md) |
| [`ms`](../library/09-console-and-time.md#ms) | `ms ( u -- )` | [Console and time](../library/09-console-and-time.md) |
| [`msbit`](../library/03-comparison-and-logic.md#msbit) | `msbit ( x -- n )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`n>$`](../library/12-managed-data.md#n) | `n>$ ( n -- $ )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`n>r`](../library/01-stack-words.md#nr) | `n>r ( x1 ... xn n -- ) ( R: -- x1 ... xn n )` | [Stack words](../library/01-stack-words.md) |
| [`naligned`](../library/04-memory.md#naligned) | `naligned ( addr n -- a-addr )` | [Memory and data space](../library/04-memory.md) |
| [`name>compile`](../library/10-system-words.md#namecompile) | `name>compile ( nt -- x xt )` | [System words](../library/10-system-words.md) |
| [`name>interpret`](../library/10-system-words.md#nameinterpret) | `name>interpret ( nt -- xt )` | [System words](../library/10-system-words.md) |
| [`name>string`](../library/10-system-words.md#namestring) | `name>string ( nt -- c-addr u )` | [System words](../library/10-system-words.md) |
| [`negate`](../library/02-arithmetic.md#negate) | `negate ( n -- -n )` | [Arithmetic](../library/02-arithmetic.md) |
| [`new`](../language/08-objects.md#new) | `new name ( class -- )` | [Objects](../language/08-objects.md) |
| [`nip`](../library/01-stack-words.md#nip) | `nip ( a b -- b )` | [Stack words](../library/01-stack-words.md) |
| [`noop`](../library/10-system-words.md#noop) | `noop ( -- )` | [System words](../library/10-system-words.md) |
| [`not`](../library/03-comparison-and-logic.md#not) | `not ( x -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`nr>`](../library/01-stack-words.md#nr-1) | `nr> ( -- x1 ... xn n ) ( R: x1 ... xn n -- )` | [Stack words](../library/01-stack-words.md) |
| [`number?`](../library/06-numbers-in-and-out.md#number-1) | `number? ( c-addr u -- n true \| c-addr u false )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`object`](../language/08-objects.md#object) | `object ( -- class )` | [Objects](../language/08-objects.md) |
| [`object?`](../language/08-objects.md#object-1) | `object? ( x -- flag )` | [Objects](../language/08-objects.md) |
| [`oct.`](../library/06-numbers-in-and-out.md#oct) | `oct. ( u -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`octal`](../library/06-numbers-in-and-out.md#octal) | `octal ( -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`of`](../language/04-control-structures.md#of) | `of ( x1 x2 -- \| x1 )` | [Control structures](../language/04-control-structures.md) |
| [`off`](../library/03-comparison-and-logic.md#off) | `off ( addr -- )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`on`](../library/03-comparison-and-logic.md#on) | `on ( addr -- )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`only`](../library/11-compiling-and-word-lists.md#only) | `only ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`open-file`](../library/08-files.md#open-file) | `open-file ( c-addr u fam -- fid ior )` | [Files](../library/08-files.md) |
| [`or`](../library/03-comparison-and-logic.md#or) | `or ( x1 x2 -- x3 )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`order`](../library/11-compiling-and-word-lists.md#order) | `order ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`over`](../library/01-stack-words.md#over) | `over ( a b -- a b a )` | [Stack words](../library/01-stack-words.md) |
| [`pad`](../library/04-memory.md#pad) | `pad ( -- addr )` | [Memory and data space](../library/04-memory.md) |
| [`page`](../library/09-console-and-time.md#page) | `page ( -- )` | [Console and time](../library/09-console-and-time.md) |
| [`parse`](../library/11-compiling-and-word-lists.md#parse) | `parse ( c -- c-addr u )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`parse-name`](../library/11-compiling-and-word-lists.md#parse-name) | `parse-name ( "name" -- c-addr u )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`perform`](../library/10-system-words.md#perform) | `perform ( i*x addr -- j*x )` | [System words](../library/10-system-words.md) |
| [`pick`](../library/01-stack-words.md#pick) | `pick ( xu ... x1 x0 u -- xu ... x1 x0 xu )` | [Stack words](../library/01-stack-words.md) |
| [`place`](../library/05-strings-and-characters.md#place) | `place ( c-addr u dest -- )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`postpone`](../library/11-compiling-and-word-lists.md#postpone) | `postpone name ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`precision`](../library/07-floating-point.md#precision) | `precision ( -- u )` | [Floating point](../library/07-floating-point.md) |
| [`previous`](../library/11-compiling-and-word-lists.md#previous) | `previous ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`q!`](../library/04-memory.md#q-1) | `q! ( x addr -- )` | [Memory and data space](../library/04-memory.md) |
| [`q@`](../library/04-memory.md#q) | `q@ ( addr -- x )` | [Memory and data space](../library/04-memory.md) |
| [`quad`](../library/02-arithmetic.md#quad) | `quad ( n -- n^4 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`quit`](../language/09-programs-and-files.md#quit) | `quit ( -- )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`.r`](../library/06-numbers-in-and-out.md#r) | `.r ( n width -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`r/o`](../library/08-files.md#ro) | `r/o ( -- 1 )` | [Files](../library/08-files.md) |
| [`r/w`](../library/08-files.md#rw) | `r/w ( -- 3 )` | [Files](../library/08-files.md) |
| [`r0`](../riscos/01-swi-calls.md#r0) | `r0 ( -- x )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`r1`](../riscos/01-swi-calls.md#r1) | `r1 ( -- x )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`r2`](../riscos/01-swi-calls.md#r2) | `r2 ( -- x )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`r3`](../riscos/01-swi-calls.md#r3) | `r3 ( -- x )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`r4`](../riscos/01-swi-calls.md#r4) | `r4 ( -- x )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`r5`](../riscos/01-swi-calls.md#r5) | `r5 ( -- x )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`r6`](../riscos/01-swi-calls.md#r6) | `r6 ( -- x )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`r7`](../riscos/01-swi-calls.md#r7) | `r7 ( -- x )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`r8`](../riscos/01-swi-calls.md#r8) | `r8 ( -- x )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`r9`](../riscos/01-swi-calls.md#r9) | `r9 ( -- x )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`r>`](../library/01-stack-words.md#r-1) | `r> ( -- x ) ( R: x -- )` | [Stack words](../library/01-stack-words.md) |
| [`r@`](../library/01-stack-words.md#r-2) | `r@ ( -- x ) ( R: x -- x )` | [Stack words](../library/01-stack-words.md) |
| [`rdrop`](../library/01-stack-words.md#rdrop) | `rdrop ( -- ) ( R: x -- )` | [Stack words](../library/01-stack-words.md) |
| [`read-file`](../library/08-files.md#read-file) | `read-file ( c-addr u1 fid -- u2 ior )` | [Files](../library/08-files.md) |
| [`read-line`](../library/08-files.md#read-line) | `read-line ( c-addr u1 fid -- u2 flag ior )` | [Files](../library/08-files.md) |
| [`recurse`](../language/03-interpreting-and-compiling.md#recurse) | `recurse ( -- )` | [Interpreting and compiling](../language/03-interpreting-and-compiling.md) |
| [`refill`](../library/11-compiling-and-word-lists.md#refill) | `refill ( -- flag )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`regs`](../riscos/01-swi-calls.md#regs) | `regs ( -- addr )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`rename-file`](../library/08-files.md#rename-file) | `rename-file ( c-addr1 u1 c-addr2 u2 -- ior )` | [Files](../library/08-files.md) |
| [`repeat`](../language/04-control-structures.md#repeat) | `repeat ( -- )` | [Control structures](../language/04-control-structures.md) |
| [`replaces`](../library/05-strings-and-characters.md#replaces) | `replaces ( c-addr1 u1 c-addr2 u2 -- )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`reposition-file`](../library/08-files.md#reposition-file) | `reposition-file ( ud fid -- ior )` | [Files](../library/08-files.md) |
| [`represent`](../library/07-floating-point.md#represent) | `represent ( c-addr u -- n flag1 flag2 ) ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`require`](../language/09-programs-and-files.md#require) | `require filename ( -- )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`required`](../language/09-programs-and-files.md#required) | `required ( i*x c-addr u -- j*x )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`resize`](../library/04-memory.md#resize) | `resize ( addr u -- addr' ior )` | [Memory and data space](../library/04-memory.md) |
| [`restore-input`](../library/11-compiling-and-word-lists.md#restore-input) | `restore-input ( x1 ... xn n -- flag )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`roll`](../library/01-stack-words.md#roll) | `roll ( xu xu-1 ... x0 u -- xu-1 ... x0 xu )` | [Stack words](../library/01-stack-words.md) |
| [`rot`](../library/01-stack-words.md#rot) | `rot ( a b c -- b c a )` | [Stack words](../library/01-stack-words.md) |
| [`rshift`](../library/03-comparison-and-logic.md#rshift) | `rshift ( x u -- x' )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`.s`](../library/06-numbers-in-and-out.md#s) | `.s ( -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`s"`](../library/05-strings-and-characters.md#s) | `s" text" ( -- c-addr u )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`S$"`](../library/12-managed-data.md#s) | `S$" text" ( -- $ )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`s-reverse`](../library/01-stack-words.md#s-reverse) | `s-reverse ( x[k-1] ... x1 x0 k -- x0 x1 ... x[k-1] )` | [Stack words](../library/01-stack-words.md) |
| [`s>32`](../riscos/01-swi-calls.md#s32) | `s>32 ( n -- u )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`s>d`](../library/02-arithmetic.md#sd) | `s>d ( n -- d )` | [Arithmetic](../library/02-arithmetic.md) |
| [`s>f`](../library/07-floating-point.md#sf) | `s>f ( n -- ) ( F: -- r )` | [Floating point](../library/07-floating-point.md) |
| [`s\"`](../library/05-strings-and-characters.md#s-1) | `s\" text" ( -- c-addr u )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`save-input`](../library/11-compiling-and-word-lists.md#save-input) | `save-input ( -- x1 ... xn n )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`sb-append$`](../library/12-managed-data.md#sb-append) | `sb-append$ ( $ sb -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`sb-append-c`](../library/12-managed-data.md#sb-append-c) | `sb-append-c ( codepoint sb -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`sb-append-f`](../library/12-managed-data.md#sb-append-f) | `sb-append-f ( sb -- ) ( F: r -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`sb-append-n`](../library/12-managed-data.md#sb-append-n) | `sb-append-n ( n sb -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`sb-capacity`](../library/12-managed-data.md#sb-capacity) | `sb-capacity ( sb -- u )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`sb-clear`](../library/12-managed-data.md#sb-clear) | `sb-clear ( sb -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`sb-len`](../library/12-managed-data.md#sb-len) | `sb-len ( sb -- u )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`sb-new`](../library/12-managed-data.md#sb-new) | `sb-new ( capacity -- sb )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`sb>string`](../library/12-managed-data.md#sbstring) | `sb>string ( sb -- $ )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`sb@`](../library/04-memory.md#sb) | `sb@ ( addr -- n )` | [Memory and data space](../library/04-memory.md) |
| [`scan`](../library/05-strings-and-characters.md#scan) | `scan ( c-addr u c -- c-addr' u' )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`search`](../library/05-strings-and-characters.md#search) | `search ( c-addr1 u1 c-addr2 u2 -- c-addr3 u3 flag )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`search-wordlist`](../library/11-compiling-and-word-lists.md#search-wordlist) | `search-wordlist ( c-addr u wid -- 0 \| xt 1 \| xt -1 )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`see`](../library/10-system-words.md#see) | `see name ( -- )` | [System words](../library/10-system-words.md) |
| [`self`](../language/08-objects.md#self) | `self ( -- obj )` | [Objects](../language/08-objects.md) |
| [`set-current`](../library/11-compiling-and-word-lists.md#set-current) | `set-current ( wid -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`set-order`](../library/11-compiling-and-word-lists.md#set-order) | `set-order ( widn ... wid1 n -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`set-precision`](../library/07-floating-point.md#set-precision) | `set-precision ( u -- )` | [Floating point](../library/07-floating-point.md) |
| [`sf!`](../library/07-floating-point.md#sf-2) | `sf! ( addr -- ) ( F: r -- )` | [Floating point](../library/07-floating-point.md) |
| [`sf@`](../library/07-floating-point.md#sf-1) | `sf@ ( addr -- ) ( F: -- r )` | [Floating point](../library/07-floating-point.md) |
| [`sfalign`](../library/07-floating-point.md#sfalign) | `sfalign ( -- )` | [Floating point](../library/07-floating-point.md) |
| [`sfaligned`](../library/07-floating-point.md#sfaligned) | `sfaligned ( addr -- addr' )` | [Floating point](../library/07-floating-point.md) |
| [`sfloat+`](../library/07-floating-point.md#sfloat) | `sfloat+ ( addr -- addr+4 )` | [Floating point](../library/07-floating-point.md) |
| [`sfloats`](../library/07-floating-point.md#sfloats) | `sfloats ( n -- n*4 )` | [Floating point](../library/07-floating-point.md) |
| [`sign`](../library/06-numbers-in-and-out.md#sign) | `sign ( n -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`sixth`](../library/02-arithmetic.md#sixth) | `sixth ( n -- n^6 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`skip`](../library/05-strings-and-characters.md#skip) | `skip ( c-addr u c -- c-addr' u' )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`sl@`](../library/04-memory.md#sl) | `sl@ ( addr -- n )` | [Memory and data space](../library/04-memory.md) |
| [`slastchar`](../library/05-strings-and-characters.md#slastchar) | `slastchar ( c-addr u -- c )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`sliteral`](../library/11-compiling-and-word-lists.md#sliteral) | `sliteral ( c-addr u -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`sm/rem`](../library/02-arithmetic.md#smrem) | `sm/rem ( d n -- rem quot )` | [Arithmetic](../library/02-arithmetic.md) |
| [`source`](../library/11-compiling-and-word-lists.md#source) | `source ( -- c-addr u )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`source-id`](../library/11-compiling-and-word-lists.md#source-id) | `source-id ( -- 0 \| -1 \| n )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`space`](../library/09-console-and-time.md#space) | `space ( -- )` | [Console and time](../library/09-console-and-time.md) |
| [`spaces`](../library/09-console-and-time.md#spaces) | `spaces ( n -- )` | [Console and time](../library/09-console-and-time.md) |
| [`square`](../library/02-arithmetic.md#square) | `square ( n -- n*n )` | [Arithmetic](../library/02-arithmetic.md) |
| [`starts-with?`](../library/05-strings-and-characters.md#starts-with) | `starts-with? ( c-addr1 u1 c-addr2 u2 -- flag )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`state`](../library/11-compiling-and-word-lists.md#state) | `state ( -- addr )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`str=`](../library/05-strings-and-characters.md#str) | `str= ( c-addr1 u1 c-addr2 u2 -- flag )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`subclass`](../language/08-objects.md#subclass) | `subclass name ( parent -- )` | [Objects](../language/08-objects.md) |
| [`substitute`](../library/05-strings-and-characters.md#substitute) | `substitute ( c-addr1 u1 c-addr2 u2 -- c-addr2 u3 n )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`super`](../language/08-objects.md#super) | `super ( -- )` | [Objects](../language/08-objects.md) |
| [`sw@`](../library/04-memory.md#sw) | `sw@ ( addr -- n )` | [Memory and data space](../library/04-memory.md) |
| [`swap`](../library/01-stack-words.md#swap) | `swap ( a b -- b a )` | [Stack words](../library/01-stack-words.md) |
| [`swi`](../riscos/01-swi-calls.md#swi) | `swi ( n -- )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`swi"`](../riscos/01-swi-calls.md#swi-2) | `swi" name" ( -- n )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`swi#`](../riscos/01-swi-calls.md#swi-3) | `swi# ( c-addr u -- n )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`(swi#)`](../riscos/01-swi-calls.md#swi-4) | `(swi#) ( c-addr u -- n )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`(swi)`](../riscos/01-swi-calls.md#swi-1) | `(swi) ( addr n -- err \| 0 )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`swi-flags`](../riscos/01-swi-calls.md#swi-flags) | `swi-flags ( -- addr )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`synonym`](../language/05-defining-words.md#synonym) | `synonym newname oldname ( -- )` | [Defining words](../language/05-defining-words.md) |
| [`sys`](../riscos/01-swi-calls.md#sys) | `sys ( x0 ... xk-1 k n -- )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`then`](../language/04-control-structures.md#then) | `then ( -- )` | [Control structures](../language/04-control-structures.md) |
| [`[then]`](../language/09-programs-and-files.md#then) | `[then] ( -- )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`third`](../library/01-stack-words.md#third) | `third ( a b c -- a b c a )` | [Stack words](../library/01-stack-words.md) |
| [`throw`](../language/07-exceptions-and-errors.md#throw) | `throw ( k*x n -- k*x \| i*x n )` | [Errors and exceptions](../language/07-exceptions-and-errors.md) |
| [`time&date`](../library/09-console-and-time.md#timedate) | `time&date ( -- sec min hour day month year )` | [Console and time](../library/09-console-and-time.md) |
| [`to`](../language/05-defining-words.md#to) | `to name ( x -- )` | [Defining words](../language/05-defining-words.md) |
| [`tr`](../library/05-strings-and-characters.md#tr) | `tr ( c-addr u table -- )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`traverse-wordlist`](../library/11-compiling-and-word-lists.md#traverse-wordlist) | `traverse-wordlist ( i*x xt wid -- j*x )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`true`](../library/03-comparison-and-logic.md#true) | `true ( -- -1 )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`tuck`](../library/01-stack-words.md#tuck) | `tuck ( a b -- b a b )` | [Stack words](../library/01-stack-words.md) |
| [`type`](../library/09-console-and-time.md#type) | `type ( c-addr u -- )` | [Console and time](../library/09-console-and-time.md) |
| [`u.`](../library/06-numbers-in-and-out.md#u) | `u. ( u -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`u.r`](../library/06-numbers-in-and-out.md#ur) | `u.r ( u width -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`u/mod`](../library/02-arithmetic.md#umod) | `u/mod ( u1 u2 -- urem uquot )` | [Arithmetic](../library/02-arithmetic.md) |
| [`u2/`](../library/02-arithmetic.md#u2) | `u2/ ( u -- u/2 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`u<`](../library/03-comparison-and-logic.md#u) | `u< ( u1 u2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`u<=`](../library/03-comparison-and-logic.md#u-2) | `u<= ( u1 u2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`u>`](../library/03-comparison-and-logic.md#u-1) | `u> ( u1 u2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`u>=`](../library/03-comparison-and-logic.md#u-3) | `u>= ( u1 u2 -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`ud.`](../library/06-numbers-in-and-out.md#ud) | `ud. ( ud -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`ud.r`](../library/06-numbers-in-and-out.md#udr) | `ud.r ( ud width -- )` | [Numbers in and out](../library/06-numbers-in-and-out.md) |
| [`ud/mod`](../library/02-arithmetic.md#udmod) | `ud/mod ( ud u -- urem udquot )` | [Arithmetic](../library/02-arithmetic.md) |
| [`um*`](../library/02-arithmetic.md#um) | `um* ( u1 u2 -- ud )` | [Arithmetic](../library/02-arithmetic.md) |
| [`um/mod`](../library/02-arithmetic.md#ummod) | `um/mod ( ud u -- urem uquot )` | [Arithmetic](../library/02-arithmetic.md) |
| [`umax`](../library/02-arithmetic.md#umax) | `umax ( u1 u2 -- u3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`umin`](../library/02-arithmetic.md#umin) | `umin ( u1 u2 -- u3 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`[undefined]`](../language/09-programs-and-files.md#undefined) | `[undefined] name ( -- flag )` | [Programs and source files](../language/09-programs-and-files.md) |
| [`under+`](../library/02-arithmetic.md#under) | `under+ ( n1 n2 n3 -- n1+n3 n2 )` | [Arithmetic](../library/02-arithmetic.md) |
| [`unescape`](../library/05-strings-and-characters.md#unescape) | `unescape ( c-addr1 u1 c-addr2 -- c-addr2 u2 )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`unless`](../language/04-control-structures.md#unless) | `unless ( flag -- )` | [Control structures](../language/04-control-structures.md) |
| [`unloop`](../language/04-control-structures.md#unloop) | `unloop ( -- )` | [Control structures](../language/04-control-structures.md) |
| [`until`](../language/04-control-structures.md#until) | `until ( flag -- )` | [Control structures](../language/04-control-structures.md) |
| [`unused`](../library/04-memory.md#unused) | `unused ( -- u )` | [Memory and data space](../library/04-memory.md) |
| [`upc`](../library/05-strings-and-characters.md#upc) | `upc ( c -- c' )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`upper`](../library/05-strings-and-characters.md#upper) | `upper ( c-addr u -- )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`uppercase`](../library/05-strings-and-characters.md#uppercase) | `uppercase ( c-addr -- c-addr )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`utime`](../library/09-console-and-time.md#utime) | `utime ( -- ud )` | [Console and time](../library/09-console-and-time.md) |
| [`value`](../language/05-defining-words.md#value) | `value name ( x -- )` | [Defining words](../language/05-defining-words.md) |
| [`variable`](../language/05-defining-words.md#variable) | `variable name ( -- )` | [Defining words](../language/05-defining-words.md) |
| [`vec-alloc-floats!`](../library/12-managed-data.md#vec-alloc-floats) | `vec-alloc-floats! ( n handle -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`vec-alloc-refs!`](../library/12-managed-data.md#vec-alloc-refs) | `vec-alloc-refs! ( n handle -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`vec-f!`](../library/12-managed-data.md#vec-f-1) | `vec-f! ( handle i -- ) ( F: r -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`vec-f@`](../library/12-managed-data.md#vec-f) | `vec-f@ ( handle i -- ) ( F: -- r )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`vec-len`](../library/12-managed-data.md#vec-len) | `vec-len ( handle -- n )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`vec-ref!`](../library/12-managed-data.md#vec-ref-1) | `vec-ref! ( x handle i -- )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`vec-ref@`](../library/12-managed-data.md#vec-ref) | `vec-ref@ ( handle i -- x )` | [Managed strings and vectors](../library/12-managed-data.md) |
| [`vocabulary`](../library/11-compiling-and-word-lists.md#vocabulary) | `vocabulary name ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`w!`](../library/04-memory.md#w-1) | `w! ( u addr -- )` | [Memory and data space](../library/04-memory.md) |
| [`w,`](../library/04-memory.md#w-2) | `w, ( x -- )` | [Memory and data space](../library/04-memory.md) |
| [`w/o`](../library/08-files.md#wo) | `w/o ( -- 2 )` | [Files](../library/08-files.md) |
| [`w@`](../library/04-memory.md#w) | `w@ ( addr -- u )` | [Memory and data space](../library/04-memory.md) |
| [`wfield:`](../language/05-defining-words.md#wfield) | `wfield: name ( u1 -- u2 )` | [Defining words](../language/05-defining-words.md) |
| [`while`](../language/04-control-structures.md#while) | `while ( flag -- )` | [Control structures](../language/04-control-structures.md) |
| [`within`](../library/03-comparison-and-logic.md#within) | `within ( n lo hi -- flag )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`word`](../library/11-compiling-and-word-lists.md#word) | `word ( c -- c-addr )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`wordlist`](../library/11-compiling-and-word-lists.md#wordlist) | `wordlist ( -- wid )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`words`](../library/11-compiling-and-word-lists.md#words) | `words ( -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`words-in`](../library/11-compiling-and-word-lists.md#words-in) | `words-in ( wid -- )` | [Compiling and word lists](../library/11-compiling-and-word-lists.md) |
| [`write-file`](../library/08-files.md#write-file) | `write-file ( c-addr u fid -- ior )` | [Files](../library/08-files.md) |
| [`write-line`](../library/08-files.md#write-line) | `write-line ( c-addr u fid -- ior )` | [Files](../library/08-files.md) |
| [`xor`](../library/03-comparison-and-logic.md#xor) | `xor ( x1 x2 -- x3 )` | [Comparison and logic](../library/03-comparison-and-logic.md) |
| [`xswi`](../riscos/01-swi-calls.md#xswi) | `xswi ( n -- err \| 0 )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`xsys`](../riscos/01-swi-calls.md#xsys) | `xsys ( x0 ... xk-1 k n -- err \| 0 )` | [SWI calls](../riscos/01-swi-calls.md) |
| [`z"`](../library/05-strings-and-characters.md#z) | `z" text" ( -- z-addr )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`zcount`](../library/05-strings-and-characters.md#zcount) | `zcount ( z-addr -- z-addr u )` | [Strings and characters](../library/05-strings-and-characters.md) |
| [`{:`](../language/06-locals.md#-brace-colon) | `{: in1 in2 ... \| more1 more2 ... -- out1 ... :}` | [Local variables](../language/06-locals.md) |

## The Declaritive library

A program must include the file `<Forth$Dir>.Library.Declaritive` to use these words.

| Word | Stack effect | Chapter |
|---|---|---|
| [`decl-closedown`](../riscos/03-declaritive-windows.md#decl-closedown) | `decl-closedown ( -- )` | [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md) |
| [`decl-create`](../riscos/03-declaritive-windows.md#decl-create) | `decl-create ( z-json -- win )` | [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md) |
| [`decl-dispatch`](../riscos/03-declaritive-windows.md#decl-dispatch) | `decl-dispatch ( reason -- kind )` | [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md) |
| [`decl-id`](../riscos/03-declaritive-windows.md#decl-id) | `decl-id ( -- c-addr u )` | [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md) |
| [`decl-init`](../riscos/03-declaritive-windows.md#decl-init) | `decl-init ( z-name -- task )` | [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md) |
| [`decl-poll`](../riscos/03-declaritive-windows.md#decl-poll) | `decl-poll ( -- reason )` | [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md) |
| [`decl-set`](../riscos/03-declaritive-windows.md#decl-set) | `decl-set ( win z-id z-property z-value -- )` | [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md) |
| [`decl-value`](../riscos/03-declaritive-windows.md#decl-value) | `decl-value ( -- c-addr u )` | [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md) |
| [`zappend`](../riscos/03-declaritive-windows.md#zappend) | `zappend ( c-addr u z-buf -- )` | [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md) |
| [`zappend#`](../riscos/03-declaritive-windows.md#zappend-1) | `zappend# ( n z-buf -- )` | [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md) |
| [`zclear`](../riscos/03-declaritive-windows.md#zclear) | `zclear ( z-buf -- )` | [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md) |
| [`zstr`](../riscos/03-declaritive-windows.md#zstr) | `zstr ( z-addr \| 0 -- c-addr u )` | [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md) |
