# !LispIDE

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!LispIDE**

In !LispIDE, an answer is a thing that you can pick up. Click it, and you see its parts and what can be done with it. Around that are your files, an editor that shows mistakes under their lines, and twelve programs to change while they run. It uses the Common Lisp in [!Lisp](lisp.md).

![!LispIDE: Conway's game of life in the editor, with the Listener below](pictures/lispide.jpg)

## How to start

1. Open !LispIDE from the Languages tab of !Launch, and wait until the foot of the window says that the Lisp is ready.
2. Click `Samples...` and double-click Reversi. You have a copy of your own, and the game starts. Make a move or two.
3. On the line at the foot, type these two lines, with Return after each.

```lisp
(in-package :reversi)
(setf *white* 'greedy-player)
```

4. Make another move. White now takes as many discs as it can. You have changed the program without stopping it.

## Write your own

1. Choose `New file...` from the File menu and name it.
2. Type a function in it, and press F5. The file is saved, compiled and loaded. Mistakes are shown under their lines.
3. Call the function from the line at the foot.
4. Change the function and press Ctrl-Return in it. Only that one is replaced.

## Look inside an answer

1. Type `(list 1 "two" :three)` at the foot.
2. Click the blue answer. Its three parts are at the right. Click a part to go in, and **Back** to come out.
3. Choose `Use it` to put that same object into the line that you are typing.

## Keys

| Key | What it does |
| --- | --- |
| F5 | save, compile and load the file |
| Ctrl-F5 | run the application |
| Ctrl-Return | run the form at the caret |
| Escape | stop |
| F8, Shift-F8 | the next problem, the one before |
| F4, Shift-F4 | where the name is defined, what calls it |
| F1 | describe the name |
| F6 | select the form round the caret, then the next one out |
| Ctrl-P, Ctrl-N | at the foot, what you typed before |
| F3 | save |

## Files

A project is a folder of Lisp files. The first is `projects.lisp.Scratch`, in Home. Drop a file on the window to open its folder. Copies of the samples are in `Lisp`, in Home.

## Advice

- **Read the line under the window as you type.** It names the arguments of the call that you are in.
- **When there is an error, click one of the ways on.** Click a call in the list to see its variables. Escape gives up.
- **If the Lisp hangs, choose `Restart the Lisp`.** It is on the Lisp menu, and your files stay open. Press F5 again to load them.
- **Look at the package in the prompt.** A name defined in one package is not found from another. `(in-package :cl-user)` takes you back.
- **Try !Pond and !Tortoise after Reversi.** The `!Help` of each sample says what to type while it runs.

## More

- [The chapter on !LispIDE](../ROSLINLANG/lisp/guide/11-lispide.md) has everything about it.
- [Lisp applications](../ROSLINLANG/lisp/guide/08-lisp-applications.md) describes the samples, and how to make a program like them.
- [The Lisp book](../ROSLINLANG/lisp/README.md) and [the article](../languages/Lisp/README.md) are about Lisp itself.
- [!DylanIDE](dylanide.md) works in the same way for Dylan.
