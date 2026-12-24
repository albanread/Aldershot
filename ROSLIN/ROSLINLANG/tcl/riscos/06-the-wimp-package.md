# The wimp package

The `wimp` package drives the desktop's programs as a person does. It finds windows by their titles, reads the open menu, moves the pointer, clicks, drags and types. It is for automating tasks and for testing programs. Its commands are those of BOX's `wimp` package, version 1.0, except for a window's icons.

```tcl
package require wimp
set w [wimp::find "Notes"]
wimp::click $w -at {100 60}
wimp::type "Hello\n"
wimp::key Ctrl-S
```

## A desktop that may be driven

A program that can press another program's buttons can do anything its user can. The window server therefore obeys this package only when it was started with the option `--control`, which allows it to be driven. A machine set up for automation, or a test rig, starts it in this way. On any other desktop, every command here that reads the windows or moves the pointer fails with the error code `WIMP nocontrol` and the message `the desktop does not let a program drive it (wimpd was not started with --control)`. The package does not change that rule.

`wimp::find` fails immediately on such a desktop, without waiting for its timeout.

## Places and windows

Places are in OS units, RISC OS's screen coordinates, with `y` increasing upwards. A box is `x0 y0 x1 y1`. The `-at` option of [wimp::click](#wimpclick) is different, because it is measured from the window's top left corner, with `y` increasing downwards, as you would read it from a picture of the screen.

A window argument `w` is either a window handle, as eight hexadecimal digits with an optional `&` or `0x` in front, or part of the window's title. Part of a title selects the front-most open window whose title contains it, ignoring case.

## The commands

### wimp::windows

```tcl
wimp::windows ?-task name? ?-title pattern?
```

Returns the open windows, front first, as a list of dicts:

| Key | Value |
|---|---|
| `handle` | The window handle, as eight hexadecimal digits |
| `owner` | The owning task's handle |
| `task` | The owning task's name, with `_` in place of each space |
| `title` | The title |
| `outline` | The visible area, as a box in OS units |
| `parent` | The parent window's handle, or `FFFFFFFF` |
| `menu` | Always 0. The open menu is returned by [wimp::menu](#wimpmenu). |
| `caret` | 1 if the window has the caret |
| `scroll` | The scroll offsets |
| `flags` | The window flags, as eight hexadecimal digits |

`-task` keeps only the windows of the named task, by its name with or without `_` for spaces, ignoring case. `-title` keeps those whose title matches the glob pattern, ignoring case.

```tcl
foreach w [wimp::windows -task Draft] { puts [dict get $w title] }
```

See also: [wimp::find](#wimpfind), [wimp::state](#wimpstate).

### wimp::find

```tcl
wimp::find title ?-timeout ms?
```

Waits until an open window's title contains `title`, and returns its handle. The wait is at most `ms` milliseconds, by default 5000, and the windows are checked every 100 ms.

Errors: `no window's title held "x" within 5000 ms`, with the error code `WIMP nowindow x`.

See also: [wimp::windows](#wimpwindows), [wimp::state](#wimpstate).

### wimp::state

```tcl
wimp::state w
```

Returns a dict of the window's `handle`, `visible` area, `scroll` offsets and `flags`.

Errors: `window w is not open`, with the error code `WIMP nowindow w`. `no open window's title holds "x"`.

See also: [wimp::find](#wimpfind), [wimp::click](#wimpclick).

### wimp::click

```tcl
wimp::click w ?-at {dx dy}? ?-button select|menu|adjust? ?-double? ?-front 0|1?
```

Clicks in the window and returns the place clicked, as `x y`. By default the window is brought to the front first, and the click is made in the centre of its visible area, with Select.

| Option | Meaning |
|---|---|
| `-at {dx dy}` | Click this far from the window's top left, in OS units, `y` downwards |
| `-button b` | `select`, `menu` or `adjust` |
| `-double` | Click twice |
| `-front 0` | Do not bring the window to the front first |

```tcl
wimp::click "Draft" -at {40 20} -double
```

Errors: `wimp::click -icon is not on ROSLIN: ...` and `wimp::click -text is not on ROSLIN: ...`, with the error code `WIMP unsupported`.

See also: [wimp::state](#wimpstate), [wimp::point](#wimppoint).

### wimp::point

```tcl
wimp::point x y
```

Moves the pointer to `x`, `y` on the screen, leaving the held buttons unchanged.

See also: [wimp::click](#wimpclick), [wimp::drag](#wimpdrag).

### wimp::drag

```tcl
wimp::drag {x0 y0} {x1 y1} ?-button b? ?-steps n?
```

Presses the button at the first place, moves the pointer to the second in `n` steps, by default 8, and releases the button.

See also: [wimp::point](#wimppoint), [wimp::key](#wimpkey).

### wimp::key

```tcl
wimp::key key ?key ...?
```

Presses each key in turn. A key is a character, such as `S` or `7`, or one of these names: `Escape`, `Return`, `Enter`, `Tab`, `Backspace`, `Delete`, `Space`, `Print`, `F1` to `F12`, `Insert`, `Home`, `End`, `Copy`, `Left`, `Right`, `Up`, `Down`, `PageUp`, `PageDown`. Modifiers are written in front, joined with `-`: `Shift-`, `Ctrl-` and `Alt-`, in any case. The key `-` itself is written `-`, or `Ctrl--` with a modifier.

```tcl
wimp::key Ctrl-S F3 Shift-Ctrl-F Return
```

With Shift or Ctrl, a function or arrow key's code has &10 or &20 added, as the Wimp reports it, and Ctrl with a letter produces the control character.

Errors: `no key is named "x"`.

See also: [wimp::drag](#wimpdrag), [wimp::type](#wimptype).

### wimp::type

```tcl
wimp::type text
```

Types the text, one character at a time, to wherever the caret is. A newline is typed as Return.

See also: [wimp::key](#wimpkey), [wimp::menu](#wimpmenu).

### wimp::menu

```tcl
wimp::menu
```

Returns the open menu, as a list of its levels, each a list of its items. Each item is a dict with the keys `text`, `box` (the item's box on the screen), `arrow` (the box of its submenu arrow), `ticked`, `shaded` and `submenu`.

```tcl
wimp::click "Notes" -button menu
foreach item [lindex [wimp::menu] 0] { puts [dict get $item text] }
```

See also: [wimp::type](#wimptype), [wimp::choose](#wimpchoose).

### wimp::choose

```tcl
wimp::choose path ?-open?
```

Follows `path`, a list of items' texts, through the open menu. Each item but the last is opened by moving the pointer along it to its submenu arrow, and the last is chosen with Select. With `-open`, the last item's submenu is opened instead. An item is matched by its exact text, ignoring case and surrounding spaces, or otherwise by the start of its text. The command waits up to 3 seconds for each level.

```tcl
wimp::click "Notes" -button menu
wimp::choose {Save Text}
```

Errors: `the menu has no item "x" (it has: a, b, c)`, with the error code `WIMP nomenuitem x`. `the menu item "x" is shaded`. `no menu is open at level N`, with the error code `WIMP nomenu N`.

See also: [wimp::menu](#wimpmenu), [wimp::close](#wimpclose).

### wimp::close

```tcl
wimp::close w
```

Asks the window's owner to close it, as its close icon does.

See also: [wimp::choose](#wimpchoose), [wimp::front](#wimpfront).

### wimp::front

```tcl
wimp::front w
```

Asks the window's owner to bring it to the front.

See also: [wimp::close](#wimpclose), [wimp::picture](#wimppicture).

### wimp::picture

```tcl
wimp::picture w file
```

Brings the window to the front, waits 300 ms, and saves a picture of the whole screen as a PNG file. `file` is a RISC OS name or a Linux path. The window's place in the picture is its `outline`. It returns `file`.

See also: [wimp::front](#wimpfront), [wimp::settle](#wimpsettle).

### wimp::settle

```tcl
wimp::settle ?ms?
```

Pauses the script for `ms` milliseconds, by default the package's pace of 40 ms, with `after`, so that the other programs have time to respond. It does not run Tcl's event loop. The other commands call it after each step.

See also: [wimp::picture](#wimppicture), [wimp::icons](#wimpicons).

### wimp::icons

```tcl
wimp::icons w
```

This command is not available on ROSLIN, where a window's icons belong to its program's own process and the window server does not hold them. It fails with the error code `WIMP unsupported wimp::icons`. A ROSAPPS document is driven through its engine instead, with the [rosapps package](07-rosapps.md).

See also: [wimp::settle](#wimpsettle), [wimp::icon](#wimpicon).

### wimp::icon

```tcl
wimp::icon w text
```

This command is not available on ROSLIN, for the same reason as [wimp::icons](#wimpicons).

See also: [wimp::icons](#wimpicons), [wimp::settle](#wimpsettle).

## Package variables

| Variable | Meaning |
|---|---|
| `wimp::pace` | The milliseconds `settle` waits by default: 40 |
| `wimp::keys` | An array of key names and the Wimp's codes for them |
| `wimp::buttons` | A dict of button names and their bits: `select 4 menu 2 adjust 1` |
| `wimp::held` | The buttons held at present |

## Differences from BOX

- A window's icons are not available, so `wimp::icons`, `wimp::icon`, and `wimp::click -icon` and `-text`, raise errors.
- `outline` is the window's visible area, without its title bar and scroll bars.
- `task` has `_` where the task's name has a space.
- `menu` is always 0.
- `wimp::picture` saves a PNG of the whole screen, not a sprite of the window alone.
- `wimp::key` presses keys by the Wimp's key codes, not by keyboard key numbers.

## See also

- [The riscos package](02-the-riscos-package.md#riscosctl), for `riscos::ctl`
- [Windows](05-windows.md), for a script's own windows
- [ROSAPPS applications](07-rosapps.md)
