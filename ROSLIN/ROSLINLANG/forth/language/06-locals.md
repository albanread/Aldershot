# Local variables

A local variable is a name for a value that belongs to one call of a definition. Locals let a definition refer to its arguments by name instead of juggling them on the stack. Forth uses the Forth 2012 syntax, `{: ... :}`.

```forth
: hypotenuse ( F: a b -- c ) {: F: a F: b :} a a f* b b f* f+ fsqrt ;
3e 4e hypotenuse f.   \ prints 5.
```

The compiler keeps locals in a frame on the locals stack, and keeps them in processor registers where it can, so they cost little.

## Declaring locals

### {: (brace-colon)

```forth
{: in1 in2 ... | more1 more2 ... -- out1 ... :}
```

Used in a definition, usually at its start. It declares local variables for the rest of the definition:

- The names before `|` are input locals. Each takes its first value from the stack when the definition runs. The last name takes the top item, the one before it takes the next item, and so on.
- The names after `|` are further locals, which start as 0. The `|` part may be omitted.
- The text after `--`, up to `:}`, is a comment. It usually describes what the definition leaves.
- `F:`, or `float`, before a name makes that local a float. An input float local takes its value from the float stack.

`:}` ends the declaration. In a file the declaration may run over several lines.

```forth
: swap-them {: a b -- b a :} b a ;
1 2 swap-them . .   \ prints 1 2

: average {: a b c | sum -- n :} a b + c + to sum  sum 3 / ;
3 4 8 average .   \ prints 5

: scale ( n F: x -- F: x*n ) {: n F: x :} x n s>f f* ;
3 2.5e scale f.   \ prints 7.5
```

A definition may have more than one `{: ... :}`. The names of a later one are added to those already declared, and its input locals take what is on the stack at that point. A definition can have 32 locals in all.

The declaration must be in a colon definition, a `:noname` definition or a method, and outside any control structure. The part of a defining word after `does>` can have its own locals, but cannot use those of the part before it.

Errors: a declaration inside a control structure reports `control structure mismatch: locals inside a control structure`, and too many names report `control structure mismatch: more than 32 locals`. A declaration with no `:}` reports `unexpected end of file`.

See also: [`to`](05-defining-words.md#to), [`+to`](05-defining-words.md#to-1).

## Using locals

The name of a local returns its value. An integer local pushes its value on the data stack, and a float local pushes its value on the float stack. `to name` stores a new value in it, from the data stack or the float stack according to its kind. `+to name` adds to it, from the same stack.

```forth
: countdown {: n -- :} begin n . -1 +to n n 0= until ;
3 countdown   \ prints 3 2 1

: halves-up ( n F: r -- F: r ) {: n F: r :} n 0 ?do 0.5e +to r loop r ;
3 1e halves-up f.   \ prints 2.5
```

A local hides any word with the same name for the rest of its definition, including variables, values and instance variables.

These rules apply:

- Locals can be used only in the definition that declares them, and they exist only while it runs. Each call has its own locals, so a definition that calls itself with `recurse` can use them freely.
- The address of a local cannot be taken.
- Locals are kept on the locals stack, not on the return stack, so `>r`, `r@` and `r>` can be used in the same definition, and a local can be used inside a `do` loop.
- When the definition ends, by `;`, by `exit` or by a `throw`, its frame is closed.

## Making another syntax

### (local)

```forth
(local) ( c-addr u -- )
```

Used while compiling, by a word that declares locals in its own form. Each call supplies the name of one local, and a call with an empty string ends the list. Each local takes its first value from the data stack when the definition runs. The first one named takes the top item, the next one takes the item below it, and so on. This is the opposite order to `{: ... :}`.

```forth
: locals: ( "name ... /" -- )
  begin parse-name 2dup s" /" compare while (local) repeat 2drop  0 0 (local) ; immediate
: less ( a b -- n ) locals: b a /  a b - ;
10 3 less .   \ prints 7
```

Errors: as for `{:`.

See also: [`{:`](#-brace-colon), [`parse-name`](../library/11-compiling-and-word-lists.md#parse-name).
