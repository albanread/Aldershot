# !WimpBASIC

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!WimpBASIC**

!WimpBASIC makes desktop applications in BBC BASIC. The language has extra words for windows, buttons, menus and files, so a small program needs neither `SYS` nor a poll loop. You draw a window with the mouse or write it in BASIC, and the result is an application that you can double-click.

![!WimpBASIC: the Rain sample, a chart drawn in a window](pictures/wimpbasic.jpg)

## How to start

1. Open !WimpBASIC from the Languages tab of !Launch.
2. Click MENU and choose `Project > New project`. Type the name Hello, choose "A window written in BASIC", and click Make.
3. Replace the program in the middle with this one.

```basic
REM {DIALECT WIMP}
TASK "Greeting"
WINDOW "hello", "Hello"
  FIELD "name", "Your name"
  TEXT "message", "Type a name and press Return"
  BUTTON "Greet" DEFAULT PROCgreet
ENDWINDOW
EVENTS
END

DEF PROCgreet
TEXT$("message") = "Hello " + TEXT$("name")
ENDPROC
```

4. Press F5. It is saved, compiled and run. Type a name in its window and click Greet.
5. Close its window, or press Escape in !WimpBASIC, to stop it.

## Drawing the window instead

1. Make a project with "A window drawn in !Glazier".
2. Press Ctrl-E. The window opens with its parts and their properties beside it.
3. Drag a button in. Under "What it does", type a name for its event in Handler, such as `clear`.
4. Press F3. An empty procedure for the event, `PROCmain_clear`, is added to your program.
5. Click "Go to the code", and write what the button does.

## Keys

| Key | What it does |
| --- | --- |
| F5, Escape | run, stop |
| F9, F8 | check without running, go to the next problem |
| Ctrl-E | draw the window |
| F4 | go to the procedure named at the caret |
| F1 | the manual, at the word at the caret |
| Ctrl-F5, F10, F11 | debug, the next line, into a procedure |
| Shift-F9 | the value of the variable at the caret, while debugging |
| Ctrl-F7 | hide or show the panes at the foot |

## Files

Projects are in `projects.wimpbasic` in Home. The finished application is there too, in its project, and it runs without !WimpBASIC.

## Advice

- **Begin from a sample.** `Project > Samples` makes a copy of Converter (a form), Jotter (a text editor with a save box) or Rain (a chart that you can click). One of them is usually near to what you want.
- **Keep the first line.** `REM {DIALECT WIMP}` turns on the words for windows. Without it, the compiler does not know `WINDOW` and the rest.
- **Read a control by its id.** `TEXT$("name")` is what a field holds, and `VALUE("count")` the same as a number. You can set both.
- **Use `LENGTH` before you read a long text.** A BASIC string holds 255 characters. `PART$` reads a longer text in pieces.
- **Rename an event in the drawn window, not in the program.** The procedure and every call of it then follow.
- **Build again for the other processor.** An application made on an Intel machine runs on Intel machines, and one made on Arm runs on Arm.

## More

- [Windows in BASIC](../ROSLINLANG/bbcbasic/guide/07-windows-in-basic.md) lists every control, event and menu word.
- [!BASIC](basic.md) is the place for programs that draw, print and use the `>` prompt.
- [!Glazier](glazier.md) draws windows for the other languages.
