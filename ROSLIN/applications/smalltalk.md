# !Smalltalk

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Smalltalk**

In Smalltalk everything is an object, and everything happens when one object sends a message to another. The whole system is written in itself, and you can read and change it while it runs. !Smalltalk has a Workspace to try things in, a Browser for every class, and an Inspector that looks inside any object.

![!Smalltalk: the class browser](pictures/smalltalk.jpg)

## How to start

1. Open !Smalltalk from the Languages tab of !Launch. A Workspace opens.
2. On a new line, type `100 factorial` and press Ctrl-P. The number, all 158 digits of it, is put after your text.
3. Type these lines, select all of them, and press Ctrl-P. The answer is `385`.

```smalltalk
| squares |
squares := (1 to: 10) collect: [ :n | n * n ].
squares inject: 0 into: [ :sum :n | sum + n ]
```

4. Press MENU on the icon bar icon, and choose `Examples > Tally`. A window with a counter opens: a small application in Smalltalk.
5. Choose `App editor` from the same menu for an application of your own to change. Click **Save**, then **Run**.

## Read and change the system

1. Choose `Browser` from the icon bar menu.
2. Choose a package, a class and a method. Its source is shown below.
3. Change it and press Ctrl-S. It is compiled at once, and every object of the class uses it.
4. A star marks a method that you have changed. **Versions** shows the earlier ones, and can bring one back.

## Keys

| Key | What it does |
| --- | --- |
| Ctrl-D | do it: run the line, or what is selected |
| Ctrl-P | print it: run it, and put the answer after it |
| Ctrl-G | inspect it: open an Inspector on the answer |
| Ctrl-S | in the Browser, accept the method |
| Escape | stop what is running |
| Ctrl-Z, Ctrl-Y | undo, redo |

## Files

An application is one text file of classes, and a double-click runs it. What you change in the system itself is kept in your Choices, apart from !Smalltalk, so an update of ROSLIN leaves it alone.

## Advice

- **Accept a method before you leave it.** Text typed in the Browser and not accepted is not saved, and Quit does not ask about it.
- **Watch the Transcript.** Errors in what you run go there, with the place they came from.
- **Look for how, not only what.** Choose a method in the Browser and click **Senders**. The list shows who uses it, which is the best manual there is.
- **Make a checkpoint before a large change.** Choose `Your changes` from the icon bar menu and click **Checkpoint**. **Go back** returns to it.
- **Hold down Shift as !Smalltalk starts if you have broken something.** It opens without your changes, and keeps them.
- **Choose `World as shipped` with care.** It puts your changes in a file called `Changes-old`, and a second use replaces that file.

## More

- [The Smalltalk book](../ROSLINLANG/smalltalk/README.md) has the tools, the language and its classes.
- [Smalltalk on ROSLIN](../languages/Smalltalk/README.md) is a short article.
- `Demos`, on the icon bar menu, has Breakout, Life, FreeCell and others.
