# !BASIC

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!BASIC**

BBC BASIC, the language of the BBC Micro and of RISC OS, in a window. !BASIC runs the programs you double-click, gives you BASIC's `>` prompt to type at, and has an editor with a debugger. The interpreter is RISC OS 5's own, translated to run on this machine's processor.

![!BASIC: a short program at the prompt, and rings of colour that a line of BASIC drew](pictures/basic.jpg)

## How to start

1. Open !BASIC from the Languages tab of !Launch. A window opens at the `>` prompt.
2. Type `PRINT 6*7` and press Return.
3. Click MENU and choose `Program > New program in the editor`. The program goes at the left, and BASIC's screen is at the right.
4. Type this, and press F5.

```basic
CLS
FOR r% = 400 TO 80 STEP -80
  GCOL r% DIV 2, 0, 255 - r% DIV 2
  CIRCLE FILL 640, 512, r%
NEXT
PRINT "Press a key"
k% = GET
PRINT "You pressed "; CHR$(k%)
```

Five circles appear, red outside and blue inside. Press F3 to save the program, and give it a name.

## Common tasks

| To do this | Do this |
| --- | --- |
| Run a program | Double-click it |
| Edit a program | Hold Shift and double-click it |
| See the examples | Hold Shift and double-click !BASIC in the Filer, and open Examples |
| Go to a procedure | In the editor, MENU > `Procedures`, or hold Ctrl and click on its name |
| Stop at a line | In the editor, click in the margin beside it, and press Ctrl-F5 |

## Keys in the editor

| Key | What it does |
| --- | --- |
| F5, Escape | run, stop |
| F8 | go to the line of the error |
| F6 | the screen alone, the editor alone, or both |
| F10 | run one line, in the debugger |
| F1 | the manual's page on the word at the caret |
| Ctrl-F, Ctrl-G, Ctrl-J | find, find the next, go to a line |

## Files

Programs are BASIC files, in BASIC's own compact form, or BASIC text. The editor opens both and saves each as it was. `File > Save as BASIC text` changes to text, which other editors read.

## Advice

- **Leave out the line numbers.** The editor needs none. It shows them only when a program jumps to a line by its number.
- **Press Escape, then look at the variables.** After a run they are still there. `PRINT total%` at the prompt often finds the fault quicker than reading the program.
- **Read the notes under the lines.** The editor says when a name is used only once. It is usually a spelling mistake.
- **Give a breakpoint a condition.** `Debug > Condition for the breakpoint here`, with `i% = 3`, saves pressing F5 a hundred times.
- **Save results by a full name.** A program outside an application runs from a copy, and files written beside the copy go when its window closes. `"<Prog$Dir>.Results"` puts them beside a program called Prog.
- **Compile it when speed matters.** In [!TaskWin](taskwin.md), `*RosBas Sums -o FastSums` turns the program Sums into one that runs without !BASIC.

## More

- [BBC BASIC on ROSLIN](../ROSLINLANG/bbcbasic/README.md) is the whole language, and [the BASIC editor](../ROSLINLANG/basiceditor/README.md) has a book of its own.
- [The article](../languages/BBCBASIC/README.md) tells where the language came from.
- [!WimpBASIC](wimpbasic.md) makes BASIC programs with windows and buttons.
