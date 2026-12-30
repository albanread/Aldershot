# !Scheme

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Scheme**

Scheme is a small, clear Lisp, made for thinking about programs and long used for teaching them. !Scheme has an editor at the top and a prompt below. The Scheme is Chez Scheme, by its own makers. It compiles what you type to machine code, and its whole numbers can be of any length.

![!Scheme: the eight queens program, and the prompt below](pictures/scheme.jpg)

## How to start

1. Open !Scheme from the Languages tab of !Launch.
2. At the prompt, type `(+ 1 2 3)` and press Return. The answer is 6.
3. Click in the editor, and type this.

```scheme
(define (fact n)
  (if (= n 0)
      1
      (* n (fact (- n 1)))))

(display (fact 30))
(newline)
```

4. Press Ctrl-R. The page runs, and all 33 figures of the answer are shown.
5. Press Ctrl-L for the prompt, and type `(fact 100)`.

The Samples menu has three short programs: Primes, Queens and Words. Queens counts the ways to put eight queens on a chessboard. After it has run, type `(queens 6)` for a smaller board.

## Keys

| Key | What it does |
| --- | --- |
| Ctrl-R | run the page |
| Ctrl-Return | run the form at the caret |
| Escape | stop |
| Ctrl-E, Ctrl-L | go to the editor, go to the prompt |
| Ctrl-Right, Ctrl-Left | move by whole forms |
| Ctrl-Up | select the form round the caret, then the next one out |
| Ctrl-Shift-W | put the form in brackets |
| Tab | set out the line |
| F3 | save |
| Ctrl-T | a new page |
| Ctrl-F, Ctrl-G | find, find the next |

## Files

Programs are `.ss` or `.scm` files, and a double-click opens one here. Copies of the samples are kept in `Documents.Scheme`, in Home. In a task window, `*Scheme` gives a plain prompt.

## Advice

- **Press Tab to check your brackets.** If a line moves to an odd place, a bracket above it is wrong.
- **Use square brackets where they help.** `[` and `(` mean the same. Most people write the clauses of `cond` with square ones.
- **Write a decimal point to get one.** `(/ 1 3)` is the exact fraction 1/3, and `(/ 1.0 3)` is 0.3333333333333333.
- **Do not fear recursion.** A call that is the last thing a procedure does takes no memory, so it can go round for ever. That is how loops are written.
- **Save before you use `Run in`.** GraphTask, GamePane and the task window run the file, and not the page.
- **Click the icon if the window has gone.** Closing it hides it, with your pages as they were. `Quit` ends it, and asks about what is not saved.
- **Load a module for more.** `(load-module 'json)` reads and writes JSON, and `(load-module 'declaritive)` opens windows.

## More

- [The Scheme book](../ROSLINLANG/scheme/README.md) has [a first session](../ROSLINLANG/scheme/guide/04-tutorial.md), [the program](../ROSLINLANG/scheme/guide/02-the-ide.md), the language and a large library.
- [The article](../languages/Scheme/README.md) tells its story.
- [!Lisp](lisp.md) and [!LispIDE](lispide.md) are for Common Lisp, the larger language.
- [The game pane](../ROSLINLANG/scheme/riscos/05-game-pane.md) shows how a Scheme program draws.
