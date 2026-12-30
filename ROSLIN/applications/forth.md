# !Forth

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Forth**

In Forth you put numbers on a stack, and use words that take them off and leave their answers. You make new words from old ones until the language fits your problem. !Forth is our own Forth. It keeps to the Forth 2012 standard, and turns each word into machine code as you press Return.

![!Forth: the shell, with the words at the right and the stack at the foot](pictures/forth.jpg)

## How to start

1. Open !Forth from the Languages tab of !Launch. The Forth shell opens. You type at the foot, and the last line shows the stack.
2. Type `2 3 4` and press Return. The stack has three numbers.
3. Type `* + .` and press Return. `*` multiplies the top two, `+` adds the rest, and `.` prints 14.
4. Make two words, then use them.

```forth
: square ( n -- n*n ) dup * ;
: squares ( n -- ) 1+ 1 do i square . loop cr ;
10 squares
```

It prints the squares from 1 to 100. `dup` copies the top number. The brackets hold a note of what a word takes and leaves.

## Run a program that draws

1. Choose `File > Examples > Spiral` from the bar at the top. The program opens above the output.
2. Choose `Run > Run in > GraphTask`. The spiral is drawn in a window of its own.
3. Do the same with Pane, and choose GamePane.

`File > New` opens an empty page for a program of yours.

## Keys

| Key | What it does |
| --- | --- |
| Return | run what you typed |
| Up, Down | what you typed before |
| Tab | complete a word |
| F1 | what the word at the caret takes and leaves |
| F5, Escape | run the page, stop |
| F8 | go to the last error in the page |
| Ctrl-S | save the page |
| Ctrl-F, F3, F4 | find, find the next, replace |

## Files

A double-click on a Forth file runs it in a task window. With Shift, it opens in the shell. Drop one on the output to run it there.

## Advice

- **Watch the last line.** Most mistakes in Forth are a number too many or too few, and the stack is always in view.
- **Write the brackets for every word.** F1 then shows them for your words too.
- **Make each word a line or two long, and try it at once.** That is how Forth programs stay right.
- **Leave spaces round everything.** `2 3+` looks for a word called `3+`.
- **Type `see square` to read a word again, and `edit square` to change it.** Use the new one by running the page.
- **Choose `Run > Reset and run` when old words are in the way.** It begins with a clean Forth.
- **Load the library for windows.** `include <Forth$Dir>.Library.Declaritive` gives you windows with buttons and fields. The examples Calc and ToDo use it.

## More

- [The Forth book](../ROSLINLANG/forth/README.md) has [a first session](../ROSLINLANG/forth/guide/05-tutorial.md), the shell and every word.
- [The article](../languages/Forth/README.md) tells its story.
- [!GraphTask](graphtask.md) shows the drawings, and [!Code](code.md) knows Forth too.
