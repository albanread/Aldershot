# Control structures

Control structures choose between paths and repeat code. They compile branches into a definition, so they belong inside a colon definition. Forth also accepts them at the prompt and at the top level of a file, as [Interpreting and compiling](03-interpreting-and-compiling.md#control-structures-outside-a-definition) describes.

A control structure must be closed in the definition that opens it. A word such as `then` without its `if` is reported when the definition is compiled, as `control structure mismatch: then without if`.

```mermaid
flowchart LR
    A["flag on the stack"] --> B{"if"}
    B -->|"true"| C["words after if"]
    B -->|"false"| D["words after else"]
    C --> E["then"]
    D --> E
```

## Conditionals

### if

```forth
if ( flag -- )
```

Takes a flag. When it is true (not zero), the words after `if` run. When it is false, they are skipped, up to the matching `else` or `then`.

```forth
: .sign ( n -- )
  dup 0< if ." negative" else dup 0= if ." zero" else ." positive" then then drop ;
-5 .sign   \ prints negative
```

When a comparison such as `<` or `=` comes just before `if`, the compiler joins the two into one compare-and-branch, so no flag is produced.

See also: [`else`](#else), [`then`](#then), [`unless`](#unless).

### else

```forth
else ( -- )
```

Starts the words that run when the flag of `if` was false.

```forth
: .sign ( n -- ) 0< if ." negative" else ." not negative" then ;
-3 .sign    \ prints negative
```

See also: [`if`](#if).

### then

```forth
then ( -- )
```

Ends an `if` structure. The words after `then` run on both paths.

```forth
: .even ( n -- ) 2 mod 0= if ." even" then ;
4 .even    \ prints even
```

See also: [`if`](#if).

### unless

```forth
unless ( flag -- )
```

The opposite of `if`. The words after `unless` run when the flag is false. It is closed by `then`, with an optional `else`.

```forth
: check ( n -- ) 0> unless ." not positive" then ;    \ prints nothing
```

See also: [`if`](#if).

## Loops with a condition

```mermaid
flowchart TD
    B["begin"] --> W["words"]
    W --> T{"until: flag true?"}
    T -->|"no"| B
    T -->|"yes"| X["after until"]
```

### begin

```forth
begin ( -- )
```

Marks the start of a loop, which is closed by `until`, by `while` and `repeat`, or by `again`.

```forth
: countdown ( n -- ) begin dup . 1- dup 0= until drop ;
3 countdown   \ prints 3 2 1
```

See also: [`until`](#until), [`while`](#while).

### until

```forth
until ( flag -- )
```

Ends a `begin` loop. It takes a flag. When the flag is false the loop runs again, and when it is true the loop ends.

```forth
: countdown ( n -- ) begin dup . 1- dup 0= until drop ;
3 countdown    \ prints 3 2 1
```

See also: [`begin`](#begin).

### while

```forth
while ( flag -- )
```

In a `begin ... while ... repeat` loop, takes a flag. When it is true, the words between `while` and `repeat` run and the loop starts again. When it is false, the loop ends and the program continues after `repeat`.

```forth
: digits ( u -- n ) 0 swap begin dup while 10 / swap 1+ swap repeat drop ;
12345 digits .   \ prints 5
```

See also: [`repeat`](#repeat), [`begin`](#begin).

### repeat

```forth
repeat ( -- )
```

Ends a `begin ... while` loop by jumping back to `begin`.

```forth
: halves ( n -- ) begin dup while dup . 2/ repeat drop ;
20 halves    \ prints 20 10 5 2 1
```

See also: [`while`](#while).

### again

```forth
again ( -- )
```

Ends a `begin` loop that repeats for ever. Something inside the loop must leave it, with `exit` or `throw`.

```forth
: first-multiple ( n -- m ) 100 begin 2dup swap mod 0= if nip exit then 1+ again ;
7 first-multiple .    \ prints 105
```

See also: [`begin`](#begin), [`until`](#until), [`exit`](#exit).

## Counted loops

A `do` loop runs with an index that counts from a start value up to a limit. The index and the limit are kept on the return stack while the loop runs.

```forth
: table ( -- ) 11 1 do i . i i * . cr loop ;    \ prints nothing
```

### do

```forth
do ( limit start -- )
```

Starts a counted loop. The body runs first with the index equal to `start`. `do` does not test the index before the first pass. When `start` equals `limit`, the index must pass through every cell value before it meets the limit again, which in practice never ends. Use `?do` when the two may be equal.

```forth
: stars ( n -- ) 0 do [char] * emit loop ;
5 stars   \ prints *****
```

See also: [`?do`](#do-1), [`loop`](#loop), [`i`](#i).

### ?do

```forth
?do ( limit start -- )
```

Starts a counted loop that is skipped when `start` equals `limit`.

```forth
: stars ( n -- ) 0 ?do [char] * emit loop ;
3 stars 0 stars   \ prints ***
```

See also: [`do`](#do).

### loop

```forth
loop ( -- )
```

Adds 1 to the index. When the index reaches the limit, the loop ends; otherwise the body runs again.

```forth
: stars ( n -- ) 0 do [char] * emit loop ;
5 stars    \ prints *****
```

See also: [`+loop`](#loop-1).

### +loop

```forth
+loop ( n -- )
```

Adds `n` to the index. The loop ends when the index crosses the boundary between `limit - 1` and `limit`, in either direction, so a negative `n` counts down and includes the limit.

```forth
: evens ( -- ) 10 0 do i . 2 +loop ;
evens   \ prints 0 2 4 6 8
: down ( -- ) 0 3 do i . -1 +loop ;
down    \ prints 3 2 1 0
```

See also: [`loop`](#loop).

### -loop

```forth
-loop ( n -- )
```

Ends a `do` loop that counts down, by subtracting `n` from the index.

```forth
: down ( -- ) 0 10 do i . 3 -loop ;
down    \ prints 10 7 4 1
```

See also: [`+loop`](#loop-1).

### i

```forth
i ( -- n )
```

Returns the index of the innermost `do` loop. It can be used only in the loop's own definition, and not while the definition has its own values on the return stack.

```forth
: evens ( -- ) 10 0 do i . 2 +loop ;
evens    \ prints 0 2 4 6 8
```

See also: [`j`](#j).

### j

```forth
j ( -- n )
```

Returns the index of the loop that encloses the innermost one.

```forth
: grid ( -- ) 3 0 do 3 0 do j . i . 2 spaces loop cr loop ;    \ prints nothing
```

See also: [`i`](#i).

### k

```forth
k ( -- n )
```

Returns the index of the third loop out, which is the one that encloses the loop of `j`.

```forth
: cube-corners ( -- ) 2 0 do 2 0 do 2 0 do k j i + + . loop loop loop ;
cube-corners    \ prints 0 1 1 2 1 2 2 3
```

See also: [`j`](#j), [`i`](#i).

### leave

```forth
leave ( -- )
```

Ends the innermost `do` loop immediately. The program continues after its `loop` or `+loop`.

```forth
: upto ( n -- ) 100 0 do dup i = if leave then i . loop drop ;
3 upto   \ prints 0 1 2
```

See also: [`unloop`](#unloop), [`?leave`](#leave-1).

### ?leave

```forth
?leave ( flag -- )
```

Ends the innermost `do` loop when `flag` is true.

```forth
: first-big ( -- ) 100 0 do i . i 3 > ?leave loop ;
first-big    \ prints 0 1 2 3 4
```

See also: [`leave`](#leave).

### unloop

```forth
unloop ( -- )
```

Removes the values of the innermost `do` loop from the return stack. Use it before `exit` inside a loop, once for each loop being left.

```forth
: index-of ( c-addr u c -- i | -1 )
  -rot 0 ?do 2dup i + c@ = if 2drop i unloop exit then loop 2drop -1 ;
s" hello" [char] l index-of .   \ prints 2
```

See also: [`exit`](#exit), [`leave`](#leave).

## Leaving a definition

### exit

```forth
exit ( -- )
```

Returns from the current definition immediately. Inside a `do` loop, `unloop` must come first. A definition with local variables closes its frame as it returns.

```forth
: safe/ ( a b -- q ) dup 0= if 2drop 0 exit then / ;    \ prints nothing
```

See also: [`unloop`](#unloop), [`recurse`](03-interpreting-and-compiling.md#recurse).

## Choosing by value

```forth
: .day ( n -- )
  case
    0 of ." Sunday" endof
    6 of ." Saturday" endof
    ." a weekday"
  endcase ;    \ prints nothing
```

### case

```forth
case ( x -- x )
```

Starts a choice on the value `x`, which stays on the stack while the `of` clauses test it.

```forth
: .day ( n -- )
  case
    0 of ." Sunday" endof
    6 of ." Saturday" endof
    ." a weekday"
  endcase ;
6 .day    \ prints Saturday
```

See also: [`of`](#of), [`endcase`](#endcase).

### of

```forth
of ( x1 x2 -- | x1 )
```

Compares `x1`, the value of the `case`, with `x2`. When they are equal, it drops both, runs the words up to `endof`, and then continues after `endcase`. When they differ, it drops `x2` and continues after `endof`.

```forth
: .yes-no ( c -- )
  case
    [char] y of ." yes" endof
    [char] n of ." no" endof
    ." unknown"
  endcase ;
char n .yes-no    \ prints no
```

See also: [`endof`](#endof).

### endof

```forth
endof ( -- )
```

Ends an `of` clause.

```forth
: .digit ( n -- ) case 1 of ." one" endof 2 of ." two" endof ." many" endcase ;
2 .digit    \ prints two
```

See also: [`of`](#of).

### endcase

```forth
endcase ( x -- )
```

Ends a `case` structure. When no `of` clause matched, the words before `endcase` run with `x` still on the stack, and then `endcase` drops it. Those default words must leave `x` where it was.

```forth
: .digit ( n -- ) case 1 of ." one" endof 2 of ." two" endof ." many" endcase ;
9 .digit    \ prints many
```

See also: [`case`](#case).

## Building control structures

The control words are immediate, so a program can define new ones with [`postpone`](../library/11-compiling-and-word-lists.md#postpone). `?leave` and `-loop` are defined that way.

### ahead

```forth
ahead ( -- )
```

Always jumps forward to the matching `then`. It is intended for building control structures, and on its own it only skips text.

```forth
: skip-it ( -- ) ahead ." never printed" then ." done" ;
skip-it    \ prints done
```

See also: [`then`](#then), [`postpone`](../library/11-compiling-and-word-lists.md#postpone).
