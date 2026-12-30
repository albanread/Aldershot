# !Lisp

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Lisp**

Common Lisp lets you build a program while it runs: you change one function, and go on. !Lisp has an editor at the top and a prompt below, joined together. The Lisp is SBCL, a fast compiler by its own makers, and the editor is that of [!Lem](lem.md). For a Lisp with more to click, see [!LispIDE](lispide.md).

![!Lisp: three functions in the editor, and the prompt below](pictures/lisp.jpg)

## How to start

1. Open !Lisp from the Languages tab of !Launch. The first time, it needs a little longer to get ready.
2. At the prompt, `CL-USER>`, type `(+ 1 2)` and press Return.
3. Click in the editor, and type this.

```lisp
(defun greet (name)
  (format t "Hello, ~a!~%" name))

(dolist (who '("Ada" "Grace" "Alan"))
  (greet who))
```

4. Press Ctrl-R. The whole page runs, and three greetings appear below.
5. Change `Hello` to `Good morning`, and press Ctrl-Return with the caret in `greet`. Only that function is changed.
6. Press Ctrl-L for the prompt, and type `(greet "you")`.

## Make a desktop program

1. Choose `File > New application...` and give it a name. You have a program with a window, a field and two buttons.
2. Choose `Application > Run`.
3. When you like it, choose `Application > Deploy to Apps`. It is then among your applications.

The Samples menu has twelve programs to read and change. You always work on a copy.

## Keys

| Key | What it does |
| --- | --- |
| Ctrl-R | run the page |
| Ctrl-Return | run the form at the caret |
| Escape | stop, or leave the debugger |
| Ctrl-E, Ctrl-L | go to the editor, go to the prompt |
| F3 | save |
| Ctrl-Right, Ctrl-Left | move by whole forms |
| Ctrl-Up | select a form |
| Ctrl-Shift-W | put the form in brackets |
| F8, Shift-F8 | the next note of Check, the one before |

## Files

Programs are `.lisp` files. Yours go in `Lisp`, in Home, and `(load "name.lisp")` finds them there. A double-click on one opens it here.

## Advice

- **Do not count brackets.** The editor puts in the closing one with the opening one, and keeps them in pairs. Press Tab to see from the layout whether a form is what you meant.
- **Use Ctrl-Return for a change and Ctrl-R for a fresh start.** The first keeps the data that your program has built up.
- **Read the debugger from the top.** It says what went wrong, then the ways to go on. Escape leaves it.
- **Choose where a program runs.** One that draws needs `Run in > GraphTask` or `Run in > GamePane`.
- **Put your settings in `user.lisp`.** It is in `Choices.Lisp`, in Home, and !Lisp never writes over it.
- **If you know Emacs, say so in `View > Choices`.** You can have its keys.

## More

- [The Lisp book](../ROSLINLANG/lisp/README.md) covers the program, windows and drawing.
- [Objects and windows](../ROSLINLANG/lisp/guide/09-objects-and-windows.md) teaches both from the beginning.
- [The article](../languages/Lisp/README.md) tells the story of Lisp.
- [!Scheme](scheme.md) is Lisp's smaller relation.
