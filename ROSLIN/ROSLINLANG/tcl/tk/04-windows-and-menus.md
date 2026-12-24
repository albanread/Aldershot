# Windows and menus

Each Tk toplevel, including the main window `.`, is a desktop window. The `wm` command, Tk's interface to the window manager, is implemented by the port as far as the Wimp allows. RISC OS has no menu bar and no minimise, so a Tk program's menu is opened with the Menu button, and an iconified window becomes an icon on the icon bar. This chapter describes both.

## Toplevels

```tcl
wm title . "Notes"
wm geometry . 480x320+100+80
wm minsize . 240 160
toplevel .tools
wm title .tools "Tools"
wm transient .tools .
```

A toplevel has the theme's title bar, back icon, close icon, toggle-size icon and size icon. Its widgets are drawn by Tk inside it. The desktop keeps Tk's picture of the window, and redraws the window from it when it is moved or uncovered.

A toplevel with no `wm geometry` is opened where the port places it. The first is in the middle of the screen, and each later one is further down and to the right.

| `wm` | On ROSLIN |
|---|---|
| `title` | The title bar's text |
| `geometry` | The window's size and place, in pixels. Reading it returns the window's place as the desktop has it. |
| `minsize`, `maxsize` | A drag of the size icon is limited to them. They take screen distances, such as `75p`, as well as pixels. |
| `resizable 0 0` | No size icon |
| `iconify`, `deiconify` | Closed, with an icon on the icon bar; opened again. See [The icon bar](#the-icon-bar). |
| `withdraw` | Closed, with no icon; `deiconify` opens it again |
| `state` | `normal`, `iconic` or `withdrawn` |
| `transient` | A dialogue box's furniture, a title bar and a close icon. It opens in front of its master, and closes and opens with it. |
| `overrideredirect 1` | No furniture at all, as a tooltip or a combobox's list has |
| `protocol WM_DELETE_WINDOW` | The script run by the close icon. With none, the close icon destroys the toplevel, and destroying `.` ends the program. |
| `attributes -topmost 1` | Keeps the window in front of the program's other windows, not of other programs' |
| `attributes -alpha`, `-fullscreen`, `-zoomed`, `-type` | Stored and returned, with no effect |
| `iconname` | The text under the icon bar icon |
| `stackorder`, and `raise` and `lower` | The desktop's order of windows, read and changed |
| `forget`, `manage` | Not implemented |

`wm`'s other subcommands, such as `aspect`, `group`, `iconposition` and `command`, are stored and returned as on X11, and have no effect.

### Cursors

A widget's `-cursor` is the desktop's pointer where a suitable one exists, and the default pointer otherwise.

| `-cursor` | The pointer |
|---|---|
| `xterm` and its kin | The caret pointer, for text |
| `hand1`, `hand2` | The hand |
| `fleur`, the double arrows | The scrolling pointers |
| `question_arrow` | The confirm pointer |
| `crosshair`, `tcross` | The drop pointer |

## The icon bar

RISC OS's programs keep an icon on the icon bar, and a closed window is reached from there. A Tk program has an icon there while any of its toplevels is iconified:

```tcl
wm iconname . "Notes"
wm iconify .
```

The window closes and an icon appears, with the generic application sprite and, under it, the toplevel's `wm iconname`, or otherwise its title or the program's name. A click on the icon with Select opens every iconified toplevel again, and the icon is removed. `wm state .` reports `iconic` meanwhile, and the toplevel receives `<Unmap>` and then `<Map>`.

### An icon of the program's own: roslin::iconbar

A RISC OS application usually keeps an icon on the icon bar for as long as it runs, with a menu on it. The port's command `roslin::iconbar` provides one for a Tk program:

```text
roslin::iconbar ?-sprite name? ?-text text? ?-command script? ?-menu menu? ?-drop script?
roslin::iconbar delete
```

| Option | What it does |
|---|---|
| `-sprite` | The icon's sprite, by name, from the Wimp's sprite pool, where the application's `!Boot` puts it with `IconSprites`. The default is the generic application sprite. |
| `-text` | Text under the icon; by default none |
| `-command` | The script run by Select or Adjust on the icon |
| `-menu` | A Tk menu, opened by Menu on the icon as a Wimp menu just above the icon bar |
| `-drop` | The script run when a file is dragged onto the icon, with the file's path and its type, three hexadecimal digits, appended as two words |

The program has one such icon. A second call changes it, and `roslin::iconbar delete` removes it. The command returns the icon's number. The icon is removed when the program ends. It is separate from the icon that `wm iconify` creates, which appears and disappears as before.

```tcl
menu .barmenu -title Notes
.barmenu add command -label Info -command show_info
.barmenu add command -label Quit -command exit
roslin::iconbar -sprite !notes -command {wm deiconify .; raise .} \
    -menu .barmenu -drop {apply {{path type} { load $path }}}
```

`!Wish`'s icon is created this way. `roslin::iconbar` is ROSLIN's own, so a program that must run on other Tk systems can test for it with `info commands roslin::iconbar`. `tk systray`, Tk's own icon for a program, is not implemented. See [Differences](../appendix/03-differences.md#from-tk-on-x11).

## Menus

A Tk menu is shown as a Wimp menu, the desktop's own, built from the Tk menu each time it opens.

| A Tk menu entry | In the Wimp menu |
|---|---|
| `command` | An item; choosing it runs the entry's `-command` |
| `cascade` | An item with a submenu, its `-menu` |
| `checkbutton`, `radiobutton` | An item, ticked when it is on |
| `separator` | A dotted line after the item before it |
| `-state disabled` | Shaded |
| `-accelerator` | Shown after the label. It is text only, so the key must also be bound with `bind`. |
| `-label` | The item's text |
| The menu's `-title` | The menu's title, else the program's name, cut to 12 characters |
| Tear-off entries | Omitted. `-tearoff` is accepted and ignored. |
| `-postcommand` | Run as the menu is built, so it may change the entries first |
| `-image`, `-font`, `-foreground`, `-underline`, `-columnbreak` | Ignored, because a menu looks like the desktop's menus |

A choice with Select runs the entry and closes the menu. A choice with Adjust runs the entry and keeps the menu open, rebuilt with its new ticks, so several options can be set in turn. The desktop's menus are not driven by keys, so `-underline` and Alt-letter traversal have no menu to work on.

### The Menu button

There is no menu bar. A toplevel's `-menu`, which on other systems is drawn as a bar across its top, opens when Menu is pressed over the window, with its cascades as the first level. A toplevel with `-menu` keeps its own height, with nothing drawn above its widgets.

```tcl
menu .m -title Notes
.m add cascade -label File -menu .m.file
menu .m.file
.m.file add command -label "Open..." -command open_file
.m.file add command -label "Save..." -accelerator Ctrl-S -command save_file
.m.file add separator
.m.file add command -label Quit -command exit
.m add checkbutton -label "Wrap lines" -variable ::wrap -command {.t configure -wrap [expr {$::wrap ? "word" : "none"}]}
. configure -menu .m
bind . <Control-s> save_file
```

On RISC OS a window's menu is usually short, with its items at the first level. Since a cascade of the bar is the first level here, a program written for ROSLIN can put its commands straight into the `-menu`, as `.m`'s "Wrap lines" is above, and keep cascades for groups of them.

When Menu is pressed over a widget that has its own `<Button-3>` binding, on any of its binding tags except `all`, the press goes to the widget and the window's menu does not open. A pop-up menu created with `tk_popup` opens as a Wimp menu at the given place, and `tk_popup` returns immediately, as on X11:

```tcl
menu .pop
.pop add command -label "Clear" -command {.c delete all}
bind .c <Button-3> {tk_popup .pop %X %Y}
```

## See also

- [Dialogues, the clipboard and drag and drop](05-dialogues.md)
- [Events and bindings](03-events.md)
- [A Tk application](07-tkapp.md)
