# !BeefIDE

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!BeefIDE**

!BeefIDE is where you write, run and mend programs in [Beef](beef.md), a language like C#. It finds mistakes as you type, can put some of them right, has a debugger, and lets you draw a program's window with the mouse. It uses the compiler in !Beef.

![!BeefIDE: a program of shapes, with its classes at the right](pictures/beefide.jpg)

## How to start

1. Open !BeefIDE from the Languages tab of !Launch.
2. Click MENU and choose `Project > New project`. Type the name Demo, choose "A program, its output here", and click Make.
3. Press F5. The program greets you and prints three squares in Output, at the foot.
4. Change `Greet` in `g.Greet("world")` to `Gret`, and stop typing. After a moment the mistake is under its line, and in Problems.
5. Put it right, and press F5 again.

## Make an application with a window

1. Make another project, called Hello, and choose "An application with a window". Press F5 to try it, then close it.
2. Press Ctrl-E. The window opens beside the code, with the parts that you can add.
3. Drag a button in. Give it the name `clear`, the text Clear and, under "What it does", the handler `clear`.
4. Press F3. An empty method, `Clear`, is added to `Main`.
5. Click "Go to the code" and write this between its braces. Then press F5.

```beef
SetValue("name", "");
SetText("said", "Type a name, and press Greet.");
```

## Keys

| Key | What it does |
| --- | --- |
| F5, Escape | run, stop |
| F9 | compile, and run nothing |
| F8, Shift-F8 | the next problem, the one before |
| Ctrl-F8 | Quick fix |
| F1, F4 | what the name at the caret is, where it is declared |
| Ctrl-E | draw the window |
| Ctrl-F5, F10, F11 | debug, the next line, into a call |
| Ctrl-F9 | build a program that runs by itself |
| Ctrl-F7 | hide or show the panes at the foot |

## Files

Projects are in `projects.beef` in Home. Drop a project's folder on the window to open it. An application is a folder such as !Hello, and a double-click runs it.

## Advice

- **Type a dot and wait.** The list that opens is what the object can do. It is the quickest way to learn the library.
- **Use a method before you write it.** Then press Ctrl-F8 on its name. Quick fix writes the empty method, with the types that you used.
- **Leave MainLayout alone.** It is made again each time you save the window. Your own code goes in `Main`.
- **When the guard stops a program, look at the line it marks.** It is where the object was made, not where it was misused. Move the `delete`, or use `scope`.
- **After you rename an event, move your code.** The old method stays, with your work in it, and nothing calls it.

## More

- [The chapter on !BeefIDE](../ROSLINLANG/beef/guide/04-beefide.md) goes through all of this step by step, in [the Beef book](../ROSLINLANG/beef/README.md).
- [!Glazier](glazier.md) is the window editor on its own.
- [!ModulaIDE](modulaide.md) and [!CppIDE](cppide.md) work in the same way, with nearly the same keys.
