# Interpreting and compiling

A Forth program is a set of new words, each defined in terms of words that exist already. The interpreter runs words as it reads them, whereas a colon definition collects words into a new one. This chapter describes the two states of the interpreter, the colon definition, and how Forth turns a definition into machine code.

## The outer interpreter

The outer interpreter reads the input a word at a time, as [Lexical rules](01-lexical-rules.md#how-the-interpreter-reads-a-word) describes. It is always in one of two states:

- **Interpreting.** Each word is run immediately, and each number is pushed.
- **Compiling.** Between `:` and `;`, each word is added to the definition being built, and each number becomes a literal of that definition. Some words act immediately even while compiling: the control structures, the string words, `;` itself and any other word that is immediate.

This diagram shows what the outer interpreter does with each word it reads:

```mermaid
flowchart TD
    R["Read the next word"] --> F{"Is it in the dictionary?"}
    F -->|"yes"| S{"Compiling, and not an immediate word?"}
    S -->|"no"| X["Run the word"]
    S -->|"yes"| C["Add the word to the definition"]
    F -->|"no"| N{"Is it a number?"}
    N -->|"yes"| M{"Compiling?"}
    M -->|"no"| P["Push the number"]
    M -->|"yes"| L["Compile the number as a literal"]
    N -->|"no"| E["Report undefined word"]
    X --> R
    C --> R
    P --> R
    L --> R
```

An immediate word is one that runs even while a definition is being compiled, such as `if` or `;`. A program can define its own with [`immediate`](../library/11-compiling-and-word-lists.md#immediate), as [Compiling and word lists](../library/11-compiling-and-word-lists.md) describes. The interpreter is itself written in Forth, using the words [`parse-name`](../library/11-compiling-and-word-lists.md#parse-name), [`find-name`](../library/10-system-words.md#find-name) and [`compile,`](../library/11-compiling-and-word-lists.md#compile-1), which a program can also use.

At the prompt, after each line, Forth prints ` ok` when it is interpreting and ` compiled` when a definition is still open. A definition can therefore be typed over several lines.

```forth
: greet ( -- )
  ." Hello" cr ;    \ prints nothing
```

In a task window the exchange looks like this, with what you type on the lines that do not start with a space:

```text
: greet ( -- )
 compiled
  ." Hello" cr ;
 ok
greet
Hello
 ok
```

## Colon definitions

### : (colon)

```forth
: name ( -- )
```

Starts a new definition called `name` and switches to compiling. The words up to the matching `;` become its body.

```forth
: cube ( n -- n*n*n ) dup dup * * ;
3 cube .   \ prints 27
```

A new definition with the name of an existing word hides the old one for everything compiled afterwards. Words compiled earlier keep calling the old definition.

Errors: `:` at the end of a line reports `attempt to use zero-length string as a name`.

See also: [`;`](#-semicolon), [`:noname`](#noname).

### ; (semicolon)

```forth
; ( -- )
```

Ends the current definition, makes its name findable, and switches back to interpreting. After `:noname` it leaves the execution token of the definition on the stack.

```forth
: five ( -- n ) 5 ;
five .    \ prints 5
```

Errors: a control structure that is still open reports `control structure mismatch: unbalanced control flow in NAME`, and the definition is discarded.

See also: [`:`](#-colon).

### :noname

```forth
:noname ( -- xt )
```

Starts a definition with no name. The `;` that ends it leaves the new word's execution token on the stack.

```forth
:noname ( n -- ) 2 * . ; constant double-it
5 double-it execute   \ prints 10
```

See also: [`execute`](../library/10-system-words.md#execute), [`defer`](05-defining-words.md#defer).

### recurse

```forth
recurse ( -- )
```

In a definition, compiles a call to the definition itself. It is needed because a definition's own name cannot be found until its `;`.

```forth
: fact ( n -- n! ) dup 2 < if drop 1 exit then dup 1- recurse * ;
10 fact .   \ prints 3628800
```

When `recurse` is the last thing before `;`, the compiler turns the call into a jump, so a deep recursion of that form uses no return-stack space.

See also: [`exit`](04-control-structures.md#exit).

### [ (left-bracket)

```forth
[ ( -- )
```

In a definition, switches to interpreting, so that the words that follow run while the definition is compiled. `]` switches back.

```forth
: seconds-per-day ( -- n ) [ 60 60 * 24 * ] literal ;    \ prints nothing
```

See also: [`]`](#-right-bracket), [`literal`](#literal).

### ] (right-bracket)

```forth
] ( -- )
```

Switches back to compiling after `[`.

```forth
: area ( -- n ) [ 6 7 * ] literal ;
area .    \ prints 42
```

See also: [`[`](#-left-bracket).

### literal

```forth
literal ( x -- )
```

In a definition, takes `x` from the stack and compiles it as a literal, so that the definition pushes `x` when it runs. It is used after `[ ... ]`.

```forth
: seconds/day ( -- n ) [ 60 60 * 24 * ] literal ;
seconds/day .    \ prints 86400
```

Errors: outside a definition it throws -14, `interpreting a compile-only word`.

See also: [`2literal`](../library/11-compiling-and-word-lists.md#2literal), [`fliteral`](../library/07-floating-point.md#fliteral), [`sliteral`](../library/11-compiling-and-word-lists.md#sliteral), [`[`](#-left-bracket).

### ' (tick)

```forth
' name ( -- xt )
```

Returns the execution token of `name`. In a definition it is compiled like any other word, and reads the name when the definition runs. Use `[']` for a name that is in the definition itself.

```forth
: repeated ( n "name" -- ) ' swap 0 ?do dup execute loop drop ;
: star ( -- ) [char] * emit ;
3 repeated star    \ prints ***
```

Errors: an unknown name reports `undefined word: NAME`.

See also: [`[']`](#-bracket-tick), [`execute`](../library/10-system-words.md#execute).

### ['] (bracket-tick)

```forth
['] name ( -- xt )
```

In a definition, compiles the execution token of `name` as a literal. At the prompt it returns the token, as `'` does.

```forth
: run-twice ( xt -- ) dup execute execute ;
: two-lines ( -- ) ['] cr run-twice ;    \ prints nothing
```

See also: [`'`](#-tick).

## Control structures outside a definition

The control structures, such as `if ... then` and `do ... loop`, compile branches, so in a classic Forth they work only inside a definition. Forth on ROSLIN lets you use them at the prompt and at the top level of a file as well:

```forth
5 0 do i . loop    \ prints 0 1 2 3 4
```

The word that opens the outermost structure starts a nameless definition, and the word that closes it ends the definition and runs it. The structure may therefore run over several lines. At the prompt Forth prints ` compiled` after each line until the structure is closed:

```forth
0
begin dup 3 <
while dup . 1+
repeat drop    \ prints 0 1 2
```

The words before the structure have already run when it starts, and left their results on the stack for it to use. The words inside it are compiled first, so a word that the structure's own words are to define cannot be used in it by name.

## How definitions are compiled

Forth on ROSLIN is an optimizing compiler. Each definition is compiled to native machine code for the processor, when its `;` is read. The language and the compiler are the same on both kinds of processor that ROSLIN runs on, 64-bit Arm and x86-64. There is no separate build step, so a definition typed at the prompt runs as machine code immediately. The compiler does the following:

- It turns the words of each straight-line run of the body into a list of tokens, and reduces the list. It folds constants, so that `2 3 +` becomes `5`, removes pairs that cancel, such as `swap swap`, and replaces multiplication by a power of two with a shift.
- It keeps the top items of the data stack in processor registers while it can, so that most stack words become register moves or nothing.
- It copies the reduced tokens of a small definition, with no control structures and at most 16 tokens, into each word that uses it, instead of compiling a call. [`see`](../library/10-system-words.md#see) shows the tokens of such a word.
- It folds the address of a variable or a `create`d buffer into the code as a constant, so that `v @` becomes one load instruction.
- It joins a comparison with the `if`, `while` or `until` that follows it into one compare-and-branch.
- It turns a call at the end of a definition into a jump.

None of this changes what a program means. It does mean that small helper words cost little, and that Forth written in the usual style of many short definitions runs fast.
