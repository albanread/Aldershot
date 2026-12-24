# A first session

This chapter is a walk-through for a reader who has not used Forth before. It uses the Forth shell, so that you can see the stack change as you go, but every step works the same at the `*Forth` prompt in a task window. Type each example into the entry and press Return.

## 1. Start the shell

Double-click `!Forth` in the Filer. The Forth shell opens with its banner, and its status line shows `Stack <0>     base 10`, which means that the stack is empty and numbers are decimal.

## 2. Numbers and the stack

Type three numbers:

```forth
2 3 4    \ prints nothing — the status line shows the stack
```

The status line shows `Stack <3> 2 3 4`. Each number was pushed on the data stack, and `4` is on top. Now type:

```forth
\ continues the example before
*    \ prints nothing
```

The status line shows `Stack <2> 2 12`. The word `*` took the top two numbers, 3 and 4, and pushed their product. Add the last two and print the result with `.`, which takes a number off the stack and prints it:

```forth
\ continues the example before
+ .    \ prints 14
```

The output shows `14`, and the stack is empty again. This is how Forth works throughout: words take their operands from the stack and leave their results there, so `2 3 4 * + .` means 2 + 3 × 4, printed.

## 3. Rearranging the stack

A few words move items on the stack. Try each one and watch the status line:

```forth
5 dup      \ 5 5      dup copies the top item
drop       \ 5        drop removes it
7 swap     \ 7 5      swap exchanges the top two
over       \ 7 5 7    over copies the second item
2drop drop \ empty
\ prints nothing
```

The text after `\` is a comment, which Forth ignores. [Stack words](../library/01-stack-words.md) lists the rest.

## 4. Defining words

A colon definition makes a new word from existing ones. Type:

```forth
: square ( n -- n*n ) dup * ;    \ prints nothing — " ok" is the shell's
```

The output shows ` ok`, and `square` is now a word of the Forth, and the shell's command `words` lists it first. The part in brackets is a stack comment, which states that `square` takes a number and leaves its square. Forth ignores it, but the shell shows it when you press F1 on the word. Use the new word:

```forth
9 square .        \ prints 81
: cube ( n -- n*n*n ) dup square * ;
3 cube .          \ prints 27
```

`square` was compiled to machine code as soon as you pressed Return, and `cube` uses it like any built-in word.

## 5. Decisions and loops

Inside a definition, `if ... else ... then` chooses between two paths according to a flag, and `do ... loop` repeats with a counter:

```forth
: .parity ( n -- ) 2 mod if ." odd" else ." even" then ;
7 .parity          \ prints odd
: squares ( n -- ) 1+ 1 do i square . loop ;
5 squares          \ prints 1 4 9 16 25
```

`."` prints the text up to the next `"`. `i` gives the loop's counter. The loop runs from the second number, 1, up to but not including the first, here 6.

A loop can also be typed at the prompt:

```forth
10 0 do i . loop   \ prints 0 1 2 3 4 5 6 7 8 9
```

## 6. Variables

A variable is a word that returns the address of a cell of memory. `@` fetches the cell, and `!` stores into it:

```forth
variable total
0 total !
: add ( n -- ) total @ + total ! ;
5 add 10 add total @ .   \ prints 15
```

A value reads more simply, and `to` changes it:

```forth
0 value best
42 to best  best .       \ prints 42
```

## 7. Strings

`s"` gives a string as an address and a length, and `type` prints it:

```forth
: greet ( c-addr u -- ) ." Hello, " type ." !" cr ;
s" Forth" greet          \ prints Hello, Forth!
```

## 8. A RISC OS call

Forth reaches RISC OS through SWIs. `sys` takes the register values, how many there are, and the SWI's number, which `swi"` looks up by name:

```forth
\ needs RISC OS: it calls a SWI
: ticks ( -- cs ) 0 swi" OS_ReadMonotonicTime" sys r0 ;
ticks .                  \ a number: the time since start-up, in centiseconds
z" Hello from RISC OS" 1 swi" OS_Write0" sys
\ prints <n> Hello from RISC OS
```

`r0` gives register R0 after the call, and `z"` makes a string that ends with a zero byte, as SWIs need. See [SWI calls](../riscos/01-swi-calls.md).

## 9. Mistakes

Type a word that does not exist:

```forth
5 sqare .    \ prints error: undefined word: sqare — the shell shows " ? undefined word: sqare"
```

The output shows ` ? undefined word: sqare` in the error colour, and the stack is emptied. Your definitions are still there, so type the line again correctly. The same happens when a word needs more numbers than there are. For example, `+` on an empty stack gives ` ? stack underflow`.

A program that reads a bad address is stopped too:

```forth
0 @    \ needs the shell, which stops a program that reads a bad address
```

The output shows `Forth: Forth code stopped with signal 11`, and the shell carries on.

## 10. Keeping your work

Words typed into the shell last until you quit it. To keep a program, write it in a file. Type `edit Squares` to open a new file of that name in the program pane, type the program into it, press Ctrl-S to save it and F5 to run it. Any text editor can be used instead, provided the file is given the type Forth, &A74. A file `Squares` containing

```forth
\ Squares: print the squares up to n
: square ( n -- n*n ) dup * ;
: squares ( n -- ) 1+ 1 do i square . loop cr ;
10 squares    \ prints 1 4 9 16 25 36 49 64 81 100
```

prints the first ten squares when you drop it on the shell's output or double-click it in the Filer.

## Where next

- [The examples](06-examples.md) describes the programs in `!Forth.Examples`, which show more of the language and of RISC OS.
- [Lexical rules](../language/01-lexical-rules.md) and the other chapters of the language reference describe Forth as ROSLIN's Forth provides it.
- The [library reference](../library/01-stack-words.md) lists every word.
