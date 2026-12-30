# !LogoIDE

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!LogoIDE**

!LogoIDE makes desktop programs in Logo: windows with buttons, fields and lists, and a Logo procedure for each thing the user does. You draw the window with the mouse and write the procedures in the same place. For the turtle and for learning the language, use [!Logo](logo.md).

![!LogoIDE: the Converter sample, with its procedures at the right](pictures/logoide.jpg)

## How to start

1. Open !LogoIDE from the Languages tab of !Launch.
2. Press MENU over its window, and choose `Project > New project...`.
3. Type the name `Hello`, keep **An application with a window**, and click **Make**.
4. Press F5. Your program runs: a window with a field and a button. Type a name and click **Greet**.
5. Close its window. In !LogoIDE, find this procedure in the middle.

```logo
to main.greet
  local "who
  make "who main.get "name
  if emptyp :who [main.set "said [Type a name first.] stop]
  main.set "said (sentence [Hello,] word :who "! [This is Hello, in Logo.])
end
```

6. Change some of the words between the brackets, and press F5 again.

`main.get "name` is what is in the field called `name`, and `main.set "said` puts text in the part called `said`.

## Add a button

1. Press Ctrl-E. The window opens in [!Glazier](glazier.md)'s editor.
2. Add a button, and give it the event `hello`.
3. Press F3 there. The procedure `main.hello` is added to your program, empty.
4. Write what it does between its `to` and its `end`, and press F5.

## Keys

| Key | What it does |
| --- | --- |
| F5, Esc | run, stop |
| F9 | check every procedure, and run nothing |
| F8, Shift-F8 | the next problem, the one before |
| F1 | what the word at the caret does |
| F4 | go to the `to` of the procedure at the caret |
| Ctrl-E | draw the window |
| F3 | save every file |
| Ctrl-F, Ctrl-G | find, find the next |
| Ctrl-F7 | hide the tabs at the foot, or show them |

## Files

A project is kept in Home, in `projects.logo`. Its program is an application, `!Hello` here, and a double-click on that in the Filer runs it. `Main` holds your procedures, and `Layout` holds the window.

## Advice

- **Press F9 often.** It finds a misspelt name without running anything. A mistake in a procedure that you seldom use then does not wait for your user to find it.
- **Keep new procedures above the lines that start the program.** Logo reads the file from the top, and `eventloop` at the end waits there until the window closes.
- **Leave `MainLayout` alone.** !Glazier writes it again each time you change the window. Your work belongs in `Main`.
- **Try a procedure in the Listener.** The tab at the foot has Logo's `?`, with your project's procedures in it.
- **Print to see what is going on.** What `print` writes appears in the Output tab while the program runs.
- **Take a sample apart.** `Project > Samples` makes your own copy of Converter or Notes. Notes shows how to keep a list in a file.

## More

- [Windows and applications](../ROSLINLANG/logo/riscos/02-windows-and-applications.md), in the Logo book, has every word for windows and events.
- [The Logo book](../ROSLINLANG/logo/README.md)
- [!WimpBASIC](wimpbasic.md) is for the same kind of program in BASIC.
