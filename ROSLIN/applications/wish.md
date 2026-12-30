# !Wish

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Wish**

Tk makes windows from Tcl with a line for each part: a button, a field, a list, a drawing. !Wish gives you a console to type those lines at, and the window grows on the desktop as you type. It is a quick way to try an idea for a program.

![!Wish: Tk's demonstrations, with the one of check buttons open](pictures/wish.jpg)

## How to start

1. Open !Wish from the Languages tab of !Launch. Its icon appears on the icon bar.
2. Click the icon with SELECT. The console opens, with a `%` prompt.
3. Type these lines, with Return after each.

```tcl
ttk::entry .name
ttk::button .go -text Greet -command {puts "Hello, [.name get]"}
pack .name .go -padx 10 -pady 6
```

4. After the third line, the window holds a field and a button. Type a name in it and click **Greet**. The greeting is written in the console.
5. Type `wm title . "Greeter"` to change its title while it is open.

To see what Tk can do, press MENU on the icon and choose `Demos`. Each line of the window that opens is a demonstration, with a button that shows its program.

## Make a program of it

1. In [!Edit](edit.md), press MENU on the icon bar icon. Go to `Create`, type `TkScript` in the last entry, and press Return.
2. Type your lines there. In place of `puts`, show the answer in a label of the window.
3. Save it and double-click it. It runs by itself, without !Wish.

A file dropped on !Wish's icon, or on the console, runs there instead. You can then change its window from the prompt.

## Advice

- **Type `destroy .go` to take a part away.** Every part has a name that begins with a dot, and `.` alone is the window.
- **Do not close your window to begin again.** Closing it ends !Wish, and the console goes too. Take the parts away one at a time, as above.
- **Close the console when it is in the way.** That only hides it, and SELECT on the icon brings it back.
- **Choose the `ttk::` parts.** `ttk::button` and `ttk::entry` look like the desktop's own.
- **Press Up for the last line.** Most work here is one line, changed a little and tried again.
- **Copy !TkApp when your script grows.** It is in `Documents.Samples.Examples.Tcl`, in Home, and has a menu, a save box and an icon ready to change.

## More

- [wish, the windowing shell](../ROSLINLANG/tcl/guide/05-wish.md) is the full guide.
- [Tk on ROSLIN](../ROSLINLANG/tcl/tk/01-tk-on-roslin.md) has its parts, events and menus.
- [!Tcl](tcl.md) is the language and its prompt.
- [!Glazier](glazier.md) draws windows with the mouse, for many languages.
