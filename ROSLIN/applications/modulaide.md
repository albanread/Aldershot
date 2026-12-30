# !ModulaIDE

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!ModulaIDE**

!ModulaIDE is for programs in [Modula-2](modula2.md) that have several modules, classes, or a window. It keeps a project's files together, finds mistakes as you type, shows the tree of your classes, and has a debugger. You draw a program's window with the mouse. The compiler is the one in !Modula2.

![!ModulaIDE: the Aquarium sample, with its class at the right](pictures/modulaide.jpg)

## How to start

1. Open !ModulaIDE from the Languages tab of !Launch.
2. Click MENU and choose `Project > Samples`. A window of pictures opens.
3. Click Aquarium, and then "Open and run". Fish, crabs and jellyfish swim in a window, and the program is yours to read.
4. Click the Classes tab at the right. Each creature is a class, under the one that it inherits.

## Make your own

1. Choose `Project > New project`. Type a name, choose "A program, its output here", and click Make.
2. Press F5. It prints a greeting in Output, at the foot.
3. Choose `Project > New class`. Type a name, choose the class that it extends, if any, and click "Write it".

For an application, choose "An application with a window" in step 1. Ctrl-E then draws the window. Give a button a handler, and press F3: the empty procedure for it is in your program.

## Keys

| Key | What it does |
| --- | --- |
| F5, Escape | run, stop |
| F9 | compile, and run nothing |
| F8, Shift-F8 | the next problem, the one before |
| Ctrl-F8 | Quick fix |
| F1, F4 | what the name at the caret is, where it is declared |
| Shift-F4, F2 | where it is used, rename it everywhere |
| Ctrl-E | draw the window |
| Ctrl-F5, F10, F11 | debug, the next line, into a call |
| Ctrl-F9 | build a program that runs by itself |

## Files

Projects are in `projects.modula2` in Home. Drop a project's folder on the window to open it.

## Advice

- **Forget the imports, and let Quick fix write them.** Type `WriteCard(6, 1)`, put the caret on the name, and press Ctrl-F8.
- **Write the definition module first.** The compiler then says which procedures the implementation lacks, and Ctrl-F8 writes the empty ones.
- **Tick Traced for a class whose objects are passed about.** They are freed by themselves when nothing refers to them. For other classes, each `CREATE` needs its `DESTROY`.
- **Rename with F2.** It changes the name in every module that uses it, in one go.
- **Leave MainLayout alone.** It is made again whenever the window is saved. Your own code goes in Main.
- **Read Savings before you write a form.** It turns what is typed into numbers, and shows them in a table and a chart.

## More

- [The chapter on !ModulaIDE](../ROSLINLANG/modula2/guide/11-modulaide.md) builds a class and a window step by step, in [the Modula-2 book](../ROSLINLANG/modula2/README.md).
- [The article](../languages/Modula-2/README.md) introduces the language.
- [!Glazier](glazier.md) is the window editor on its own.
