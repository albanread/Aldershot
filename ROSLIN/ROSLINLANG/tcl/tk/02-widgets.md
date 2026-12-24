# Widgets and geometry managers

A Tk window is a tree of widgets. Each widget has a path name that gives its place in the tree. For example, `.` is the main window, `.f` is a widget inside it and `.f.ok` is a widget inside `.f`. A widget is created by a command named after its class, which also creates a command named after the widget, used to change it later. A geometry manager then places it inside its parent. This chapter covers what is particular to ROSLIN. The commands themselves are Tk's, and are described in its manual pages.

## Making a widget

```tcl
ttk::button .ok -text OK -command {puts "OK pressed"}
pack .ok -padx 10 -pady 10
.ok configure -text "Done"            ;# change an option
.ok cget -text                        ;# Done
.ok invoke                            ;# runs its -command
destroy .ok
```

A widget is not shown until a geometry manager places it. Options set when it is created can be changed at any time with `configure`, and read with `cget`. `destroy` removes a widget and everything inside it.

Many widgets can be tied to a global variable, for example a field's text with `-textvariable` or a check button's state with `-variable`. Setting the variable changes the widget, and using the widget changes the variable:

```tcl
set ::name "Ada"
ttk::entry .e -textvariable ::name
ttk::checkbutton .c -text "Send a copy" -variable ::copy
pack .e .c -padx 6 -pady 4
```

## The two families

Tk has two families of widget, and both work on ROSLIN.

| Family | Commands | How it looks on ROSLIN |
|---|---|---|
| Classic | `button`, `label`, `entry`, `text`, `listbox`, `canvas`, `scrollbar`, `checkbutton`, `radiobutton`, `scale`, `spinbox`, `frame`, `labelframe`, `panedwindow`, `menubutton`, `message`, `toplevel` | Tk's own drawing, in the theme's system colours by default. A colour set by the program is kept. |
| Themed, ttk | `ttk::button`, `ttk::label`, `ttk::entry`, `ttk::checkbutton`, `ttk::radiobutton`, `ttk::combobox`, `ttk::spinbox`, `ttk::scrollbar`, `ttk::frame`, `ttk::notebook`, `ttk::progressbar`, `ttk::scale`, `ttk::treeview`, `ttk::separator`, `ttk::sizegrip`, `ttk::panedwindow`, `ttk::labelframe`, `ttk::menubutton` | The theme `roslin`: the desktop's action buttons, writable fields, option and radio icons and scroll bars |

For a program that should look like the desktop's own, ttk is the better choice. See [Fonts and the look](06-fonts-and-look.md) for what each widget looks like.

Some classic widgets differ from Tk on X11:

- A `scrollbar` is the desktop's, as thick as the theme's bars, and its `-width` is ignored.
- A `checkbutton`'s or `radiobutton`'s indicator is the desktop's option or radio icon.
- No widget has a focus ring, because `-highlightthickness` is 0 by default, and the caret shows where typed text is inserted.
- A `button` keeps Tk's relief, in the theme's dialogue colours. A `ttk::button` is the desktop's action button.

## The text widget and the canvas

The `text` widget, the `canvas` and the `listbox` are Tk's own, drawn by Tk, and work as they do elsewhere, with tags, marks, embedded windows and images in a text, and items, tags, scrolling and `postscript` on a canvas. Text is drawn anti-aliased in RISC OS's outline fonts. See [Fonts](06-fonts-and-look.md#fonts). A canvas's text item may be rotated with `-angle`.

```tcl
canvas .c -width 240 -height 120 -background white
.c create oval 10 10 60 60 -fill #3060c0 -outline ""
.c create line 70 35 230 35 -width 3 -dash {6 4}
.c create text 70 80 -anchor w -text "A canvas" -font {Trinity 14}
pack .c
```

`canvas postscript` writes a PostScript file. `tk print` is not implemented. See [Differences](../appendix/03-differences.md#from-tk-on-x11).

## Images

`image create photo` reads PNG, GIF, PPM and SVG files, and `-data` accepts the same formats as base64 text. Photo images may have transparent pixels. Formats that need a binary extension, such as Img's JPEG, are not available, because extensions cannot be loaded.

```tcl
image create photo logo -file [file join $tk_library images logo100.gif]
ttk::label .l -image logo
pack .l
```

## Geometry managers

A geometry manager places a widget's children in it, and sizes the parent to fit them unless told otherwise. Tk's three are unchanged on ROSLIN.

| Command | Places children | Use it for |
|---|---|---|
| `pack` | Along the sides of the parent, in turn | Rows and columns, toolbars, a text area that fills the remaining space |
| `grid` | In rows and columns | Forms: labels and fields that line up |
| `place` | At given coordinates or fractions of the parent | Overlays, and the odd widget in a fixed place |

```tcl
# a form with grid
ttk::label .l1 -text "Name"
ttk::entry .name -width 24
ttk::label .l2 -text "Town"
ttk::entry .town -width 24
grid .l1 .name -sticky e -padx 4 -pady 2
grid .l2 .town -sticky e -padx 4 -pady 2
grid .name .town -sticky we
grid columnconfigure . 1 -weight 1
```

```tcl
# a text area and its scroll bar with pack
ttk::scrollbar .sb -command {.t yview}
text .t -yscrollcommand {.sb set} -wrap word
pack .sb -side right -fill y
pack .t -side left -fill both -expand 1
```

When the window's size icon is dragged, the geometry managers lay the widgets out again, as `-expand`, `-fill`, `-sticky` and `-weight` specify. `wm minsize` and `wm maxsize` limit the drag. See [Windows and menus](04-windows-and-menus.md).

Sizes may be given in pixels or in screen distances such as `75p`, points, and `1c`, centimetres. One pixel is a desktop pixel. On ROSLIN, as on RISC OS, the desktop's coordinates are OS units, two to a pixel, but Tk's numbers, from `winfo` and `wm geometry`, are pixels.

## Finding out about widgets

`winfo` returns information about a widget: its class, its children, whether it is mapped, its size and its place on the screen.

```tcl
winfo class .t                  ;# Text
winfo children .                ;# .sb .t
winfo width .t                  ;# its width in pixels
winfo rootx .t                  ;# its left edge on the screen
```

`winfo id` returns a number that the port uses within the program, not an X window id, and no other program can use it.

## See also

- [Events and bindings](03-events.md)
- [Fonts and the look](06-fonts-and-look.md)
- [Tk on ROSLIN](01-tk-on-roslin.md)
