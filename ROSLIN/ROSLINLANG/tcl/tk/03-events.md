# Events and bindings

A Tk program spends its life waiting for events: a click, a key, the pointer moving, a window being shown or resized. `bind` attaches a script to an event in a widget, a class of widgets or every widget. This chapter describes how the desktop's mouse, keys and caret reach Tk on ROSLIN, and how Tk's event loop is joined to the Wimp's.

## bind

```tcl
bind .c <Button-1> {puts "Select at %x,%y"}
bind .c <Double-Button-1> {puts "double click"}
bind .c <B1-Motion> {.c create oval %x %y [expr {%x+2}] [expr {%y+2}]}
bind .e <Return> {submit}
bind . <Control-q> exit
```

The script runs at the global level, with each `%` code replaced first: `%W` the widget, `%x` and `%y` the place in it, `%X` and `%Y` the place on the screen, `%K` the key's name, `%A` its character, `%b` the button. A binding may be on a widget, on a class such as `Entry`, on a toplevel, which takes every event of the widgets inside it, or on `all`. `bindtags` gives the order in which they run. `+` at the start of a script adds it to the existing binding.

`event generate` sends an event to a widget as if it had happened, and `event add` defines a virtual event such as `<<Save>>` by the events that make it.

## The mouse buttons

RISC OS's mouse has three buttons, Select, Menu and Adjust, and Tk has three, numbered 1 to 3.

| RISC OS | Tk | What Tk's widgets do with it |
|---|---|---|
| Select | Button 1 | As on every platform: press, choose, drag |
| Menu | Button 3 | Opens a menu: the widget's own `<Button-3>` binding if it has one, otherwise the window's menu. See [Menus](04-windows-and-menus.md#menus). |
| Adjust | Button 2 | RISC OS's meaning, below |

Adjust, Button 2, has the meaning RISC OS gives it in Tk's widget classes:

| Widget | Adjust does |
|---|---|
| A list box, `ttk::treeview` | Adds or removes the item under the pointer, keeping the rest of the selection |
| A field, a text widget, a spin box, a combobox | Extends the selection to the pointer |
| A scroll bar | Scrolls the opposite way to Select, on an arrow or in the well |
| A button, check button or radio button | The same as Select |
| A menu's item | Chooses it and keeps the menu open |
| A canvas, or a program's own widget | What the program binds to `<Button-2>` |

X's paste of the selection with the middle button is not implemented, because the desktop has one clipboard, used with Ctrl-V.

A press comes with its release, `<ButtonRelease-1>` and the others. A button held and dragged out of the window keeps sending `<B1-Motion>` and the release to the widget where it was pressed, as on X. Tk counts double clicks itself, from the events' times.

`<Enter>`, `<Leave>` and `<Motion>` are sent as the pointer moves over the program's windows. The Wimp has no motion event, so the port reads the pointer every 20 ms while it is over one of the program's windows or a button is held. When the pointer is elsewhere, the program sleeps.

The mouse wheel does not reach Tk. The port sends no `<MouseWheel>` events, so a Tk window is scrolled with its scroll bars and keys.

## Keys

Key presses are sent to the window that has the caret, as keysyms, which are Tk's names for keys.

| Key | Keysym |
|---|---|
| Letters, digits, punctuation | Their own: `a`, `A`, `5`, `comma` |
| Latin-1 characters | Their own; `%A` is the character |
| Return, Escape, BackSpace, Delete, Tab | `Return`, `Escape`, `BackSpace`, `Delete`, `Tab` |
| The cursor keys | `Left`, `Right`, `Up`, `Down` |
| Home, and Copy | `Home`, `End` |
| Page Down, Page Up | `Next`, `Prior` |
| F1 to F12, Print, Insert | `F1` to `F12`, `Print`, `Insert` |
| Shift, Ctrl and Alt held | The modifiers `Shift`, `Control` and `Alt` |

These are the differences from X:

- **No key release.** The Wimp reports only presses. `<KeyRelease>` follows immediately after `<KeyPress>`. A held key repeats as presses, at the keyboard's rate.
- **No press of a modifier alone.** `<KeyPress-Shift_L>` is never sent, because Shift, Ctrl and Alt are seen only with another key.
- **One keyboard layout.** Only the characters of the desktop's keyboard, which are Latin-1, can be typed. There are no dead keys and no input method. Any character can still be pasted and shown, if the font has it.
- **Keys passed on.** A function key that no binding of the focused widget takes, and a key with no keysym, is passed back to the desktop, so the desktop's hot keys work while a Tk window has the caret. F12 and the desktop's own hot keys never reach Tk.

Ctrl-X, Ctrl-C and Ctrl-V are the virtual events `<<Cut>>`, `<<Copy>>` and `<<Paste>>`, which Tk's fields and text widgets handle, and Ctrl-Z is `<<Undo>>`. A program binds the virtual event rather than the key:

```tcl
bind .t <<Paste>> {+ set ::changed 1}
```

## The focus

A Tk toplevel has the keyboard focus while it has the caret. A click in one of its fields or text widgets gives the caret to the window, as in any desktop program, and Tk's own focus then moves between its widgets with `focus .name`, or Tab and Shift-Tab. The caret is not drawn by the Wimp. Instead, Tk's widgets draw their own insertion cursor.

`<FocusIn>` and `<FocusOut>` are sent when the window gains and loses the caret. `focus -force` takes the caret. A program should take it only when its window has just been opened by a click or a key, as RISC OS programs do.

## Window events

| Event | Sent when |
|---|---|
| `<Map>`, `<Unmap>` | A toplevel is opened or closed, iconified or withdrawn, or a widget is placed or removed |
| `<Configure>` | A widget's size or place changes, as when the size icon is dragged |
| `<Expose>` | Part of a widget must be drawn again |
| `<Destroy>` | A widget is destroyed |
| `<Visibility>` | A widget is shown |
| `<<ThemeChanged>>` | The desktop's theme changes. It is sent to every widget. See [Fonts and the look](06-fonts-and-look.md#a-change-of-theme). |

The desktop redraws a Tk window from Tk's own copy of it, so a window that is moved or uncovered is redrawn without Tk being asked. `<Expose>` is sent only when Tk itself must draw.

## The event loop

`wish` runs Tk's event loop after the script's last line. Every wait in Tcl, `vwait`, `update`, `tkwait`, a dialogue's wait and the prompt, is the same loop, and it waits inside the Wimp's poll, as [The one loop](../riscos/10-the-event-loop.md) describes for `tclsh`. Therefore:

- timers created with [after](../language/12-events.md#after) and `fileevent` handlers for channels and sockets run while the windows wait;
- a bound script runs from Tcl's event queue, never inside the Wimp's poll, so it may itself call `update` or open a dialogue;
- a Declaritive window opened in the same `wish` works beside the Tk windows;
- a script that does not return, such as a long loop or a blocking read, freezes every window until it does. Meanwhile the desktop shows its last picture.

```tcl
# a clock that updates once a second, without holding the loop
ttk::label .clock -font {Homerton 24}
pack .clock -padx 20 -pady 10
proc tick {} {
    .clock configure -text [clock format [clock seconds] -format %H:%M:%S]
    after 1000 tick
}
tick
```

## See also

- [Windows and menus](04-windows-and-menus.md)
- [The event loop](../language/12-events.md)
- [The one loop](../riscos/10-the-event-loop.md)
