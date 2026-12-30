# Windows in BASIC

ROSBAS has a second language, which is BBC BASIC with added words for windows, controls and events. A program written in it creates desktop windows without `SYS`, and everything else in it is BBC BASIC as this manual describes it. The first line turns the words on:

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

The easiest way to make such a program is `!WimpBASIC`, in `Apps.Languages`. Its *New project* creates an application, F5 compiles and runs it, and ^E draws its window. Ctrl-F7, or the last button of its toolbar, hides Problems, Output and Debug at the foot when you want the room for the program, and shows them again. Its debugger works as [the BASIC editor's](06-the-editor.md#the-debugger) does: click in the margin for a breakpoint, press Ctrl-F5, and step with F10 and F11. Its `!Help` guides you through the first one.

You can also compile a program with [`*RosBas`](05-compiling-with-rosbas.md). The interpreter does not have these words, and stops at the first one with an error.

The program runs from the top. `WINDOW` to `ENDWINDOW` creates a window and opens it. `EVENTS` waits, and calls the program's procedure when an event occurs. It returns when the last window has closed or the program is to quit.

## What a window holds

The first string of a control is its *id*, by which the program refers to it. `TEXT`, `HEADING` and `BUTTON` may be given a single string.

| Statement | Makes |
|---|---|
| `TEXT [id$,] text$`, `HEADING [id$,] text$` | a line of text, or a heading |
| `BUTTON [id$,] text$ [DEFAULT] [PROCname]` | a button. Return presses the one that is `DEFAULT` |
| `FIELD id$, label$ [, value$] [PROCname]` | a field to type in |
| `NUMBER id$, label$, value, low, high [STEP step] [PROCname]` | a number with arrows |
| `SLIDER id$, label$, value, low, high [STEP step] [PROCname]` | a slider |
| `TICKBOX id$, text$, ticked [PROCname]` | a tick box |
| `RADIO id$, label$, options$() [PROCname]` | radio buttons, one for each element of the array |
| `CHOICE id$, label$, options$() [PROCname]` | the same choice, from a pop-up list |
| `LISTBOX id$, label$, items$() [, rows] [PROCname]` | a list that scrolls |
| `TEXTAREA id$ [, rows] [PROCname]` | editable text of many lines |
| `PROGRESS id$, label$, value` | a bar, from 0 to 100 |
| `DIVIDER`, `SPACER` | a line, or space that grows |

An empty element of an array is omitted from a list.

These statements arrange the controls between them, and may be nested:

| Statements | Arrange |
|---|---|
| `ROW` to `ENDROW` | side by side. `ROW RIGHT` places them at the right |
| `COLUMN` to `ENDCOLUMN` | one under another, as a window does |
| `FORM` to `ENDFORM` | with the labels in their own column |
| `GROUP title$` to `ENDGROUP` | in a box with a title |
| `TABS id$ [PROCname]`, `SHEET title$`, `ENDTABS` | in sheets, one of which is shown at a time |

## Reading and setting

The contents of a control are written like an element of an array, with the id as the subscript:

| Property | Is |
|---|---|
| `TEXT$("id")` | what the control shows, or what was typed or chosen in it |
| `VALUE("id")` | the same as a number |
| `TICKED("id")` | `TRUE` or `FALSE`, of a tick box |
| `ENABLED("id")`, `VISIBLE("id")` | `TRUE` or `FALSE`. Set them to `FALSE` to shade or hide the control |
| `ITEMS$("id") = a$()` | a new list, which can only be set |
| `LENGTH("id")` | how many characters the text has, which can only be read |
| `PART$("id", first, count)` | some of those characters, as `MID$` returns, which can only be read |
| `TITLE$("window")` | a window's title |
| `UNSAVED("window")` | whether the window has unsaved work |

`TEXT$`, `TITLE$` and `VALUE` accept `+=`, and `VALUE` accepts `-=`. If two windows have a control with the same id, the window whose event is being handled takes precedence. `TEXT$("name", "order")` is the control `name` of the window `order`.

## Text longer than a string

A string in BASIC holds at most 255 characters. A `TEXTAREA` holds as much as is typed in it. When the text is too long for a string, `TEXT$` returns the first 255 characters without an error, so use `LENGTH` to check whether that was all:

```basic
REM {DIALECT WIMP}
WINDOW "notes", "Notes"
  TEXTAREA "doc", 10
  TEXT "count", ""
  BUTTON "Count the lines" PROCcount
ENDWINDOW
EVENTS
END

DEF PROCcount
LOCAL i%, j%, lines%, part$
IF LENGTH("doc") <= 255 THEN TEXT$("count") = "It fits in a string" : ENDPROC
FOR i% = 1 TO LENGTH("doc") STEP 255
  part$ = PART$("doc", i%, 255)
  FOR j% = 1 TO LEN(part$)
    IF MID$(part$, j%, 1) = CHR$ 10 THEN lines% += 1
  NEXT
NEXT
TEXT$("count") = STR$ lines% + " line ends"
ENDPROC
```

`TEXT$("doc") += more$` appends to a text of any length without losing any of it. `TEXT$("doc") = TEXT$("doc") + more$` does not, because it keeps only what passed through the string.

## Events

A control's `PROCname` is called with no parameters when a button is clicked, or when any other control changes. A field and a text area change with each letter typed. In the procedure, `EVENT$("item")` is the control's id, `EVENT$("window")` is its window's id and `EVENT$("value")` is the new value, so one procedure can serve many controls.

| Statement | Calls the procedure when |
|---|---|
| `ON CLICK id$ PROCname` | the control is clicked, or Return is pressed in the field |
| `ON CHANGE id$ PROCname` | the control changes |
| `ON CLOSE window$ PROCname` | the user closes the window |
| `ON CLOSE TASK PROCname` | Quit is chosen, or the desktop asks the program to quit |

`OPEN WINDOW id$` and `CLOSE WINDOW id$` open and close a window that has been created. `MESSAGE text$` shows a box and waits for it to be read. `ASK(text$)` shows one with two buttons, and returns `FALSE` for Cancel.

A close or a quit happens when the procedure returns. `CANCEL EVENT` in the procedure prevents it:

```basic
REM {DIALECT WIMP}
WINDOW "main", "Notes"
  TEXTAREA "doc", 10 PROCchanged
ENDWINDOW
ON CLOSE "main" PROCleave
ON CLOSE TASK PROCleave
EVENTS
END

DEF PROCchanged
UNSAVED("main") = TRUE
ENDPROC

DEF PROCleave
IF UNSAVED("main") THEN IF NOT ASK("Lose what you typed?") THEN CANCEL EVENT
ENDPROC
```

While `UNSAVED` is `TRUE` the desktop asks before it shuts down. When it is `FALSE` the program is only informed, and `CANCEL EVENT` has no effect. If an error stops the procedure, the window opens again or the program continues.

## Menus and the icon bar

`MENU` to `ENDMENU`, inside a window, defines the menu that the Menu button opens over it. `ICONBAR sprite$` to `ENDICONBAR`, outside any window and after `TASK`, places an icon on the icon bar, with its own menu. A program with an icon continues to run when its windows are closed.

```basic
REM {DIALECT WIMP}
TASK "Lamp"
ICONBAR "!help" PROCshow
  ITEM "quit", "Quit"
ENDICONBAR
WINDOW "about", "About Lamp" CLOSED
  TEXT "An example"
ENDWINDOW
WINDOW "lamp", "Lamp"
  HEADING "state", "Off"
  MENU
    ITEM "about", "About" OPENS "about"
    ITEM "on", "On" PROCswitch
    SUBMENU "Colour"
      ITEM "Red" PROCcolour
      ITEM "Green" PROCcolour
    ENDSUBMENU
  ENDMENU
ENDWINDOW
EVENTS
END

DEF PROCshow
OPEN WINDOW "lamp"
ENDPROC

DEF PROCswitch
TICKED("on") = NOT TICKED("on")
IF TICKED("on") THEN TEXT$("state") = "On" ELSE TEXT$("state") = "Off"
ENDPROC

DEF PROCcolour
TEXT$("state") = EVENT$("item")
ENDPROC
```

| Statement | Makes |
|---|---|
| `ITEM id$ [, text$] [PROCname]` | an item. With one string, the string is also its id |
| `ITEM id$ [, text$] OPENS window$` | an item that leads to another window |
| `SUBMENU [id$,] text$` to `ENDSUBMENU` | an item that leads to more items |
| `SEPARATOR` | a dotted line |
| `ICONBAR sprite$ [, text$] [PROCname]` | the icon. Its procedure is called when it is clicked |

The item whose id is `quit` ends the program, and the procedure of `ON CLOSE TASK` is called first. `TICKED`, `ENABLED`, `VISIBLE` and `TEXT$` read and set an item as they do a control. `CLOSED` after a window's title creates the window without opening it.

## Files

A program saves through the desktop's save box and loads files that are dropped on it:

```basic
REM {DIALECT WIMP}
TASK "Pad"
WINDOW "main", "Pad"
  TEXTAREA "doc", 15 PROCchanged
  MENU
    ITEM "save", "Save" OPENS "saveas"
  ENDMENU
ENDWINDOW
SAVEBOX "saveas", "TextFile", &FFF PROCsave
ON DROP "main" PROCload
EVENTS
END

DEF PROCchanged
UNSAVED("main") = TRUE
ENDPROC

DEF PROCsave
SAVE TEXT EVENT$("file"), "doc"
IF EVENT("safe") THEN PROCnamed
ENDPROC

DEF PROCload
IF EVENT("type") <> &FFF THEN MESSAGE "That is not a text file" : ENDPROC
IF UNSAVED("main") THEN IF NOT ASK("Lose what you typed?") THEN ENDPROC
LOAD TEXT EVENT$("file"), "doc"
UNSAVED("main") = FALSE
IF EVENT("safe") THEN PROCnamed
ENDPROC

DEF PROCnamed
UNSAVED("main") = FALSE
TITLE$("main") = EVENT$("file")
TEXT$("saveas") = EVENT$("file")
ENDPROC
```

`SAVEBOX id$, file$, type PROCname` creates the save box. The user drags its icon to a directory or to another program, or types a full name, and the procedure is called to write the file. When the procedure returns, the box closes and the other program is informed that the file is ready. After `CANCEL EVENT` it is not informed, and the box stays open. `TEXT$` of the box is the file name shown in it.

`ON DROP window$ PROCname` calls the procedure when a file is dropped on the window, and `ON DROP ICONBAR PROCname` when it is dropped on the program's icon.

In both procedures:

| | Is |
|---|---|
| `EVENT$("file")` | the file's name |
| `EVENT("type")` | its type |
| `EVENT("safe")` | `TRUE` if the file stays where it is. It is `FALSE` when the text is sent directly to another program or comes from one. The file is then deleted afterwards, so its name should not be kept, and the user's work is not yet saved |

`LOAD TEXT file$, id$` loads a whole file into a `TEXTAREA`, and `SAVE TEXT file$, id$` writes the whole text to a file, whatever its length. Files in Latin-1 and in UTF-8 are both read. A file that was UTF-8 is written as UTF-8 again. Files of other kinds are read and written with `OPENIN` and `OPENOUT`, as in any program.

## Drawing in a window

`CANVAS id$, width, height PROCname` creates an area that the program draws. Its procedure uses the ordinary graphics statements. The origin is at the area's bottom left, and the sizes are in OS units.

```basic
REM {DIALECT WIMP}
TASK "Dots"
DIM x%(99), y%(99)
n% = 0
WINDOW "main", "Dots"
  CANVAS "page", 600, 400 PROCpage
  BUTTON "Clear" PROCclear
ENDWINDOW
ON CLICK "page" PROCadd
ON DRAG "page" PROCadd
EVENTS
END

DEF PROCpage
LOCAL i%
GCOL 0, 0, 255
IF n% = 0 THEN ENDPROC
FOR i% = 0 TO n% - 1
  CIRCLE FILL x%(i%), y%(i%), 8
NEXT
ENDPROC

DEF PROCadd
IF n% > 99 THEN ENDPROC
x%(n%) = EVENT("x") : y%(n%) = EVENT("y") : n% += 1
REDRAW "page"
ENDPROC

DEF PROCclear
n% = 0
REDRAW "page"
ENDPROC
```

The procedure is called when the window is made, and again after `REDRAW id$`. It draws the whole picture each time, on white. The desktop keeps the picture and shows it whenever the window is uncovered, so the program is not called for that.

`ON CLICK` calls its procedure when the pointer is pressed on the area. `ON DRAG` calls its own as the pointer moves with a button held, and once more when the button is released. `EVENT("x")` and `EVENT("y")` are the pointer's position, and `EVENT("button")` is 4 for SELECT, 1 for ADJUST and 0 when they are released.

## Time and keys

```basic
REM {DIALECT WIMP}
TASK "Clock"
WINDOW "clock", "Clock"
  HEADING "time", TIME$
ENDWINDOW
ON TIME 100 PROCtick
ON KEY ASC "q" PROCquit
EVENTS
END

DEF PROCtick
TEXT$("time") = MID$(TIME$, 17)
ENDPROC

DEF PROCquit
QUIT
ENDPROC
```

`ON TIME n PROCname` calls the procedure every `n` centiseconds, until `ON TIME OFF`. There is one timer. Times that pass while another procedure runs are missed.

`ON KEY code PROCname` calls the procedure when the key is pressed in one of the program's windows. The code is the character's code, 13 for Return, or the Wimp's number for a function key, for example &181 for F1. A field takes the letters typed in it and Return. `EVENT("key")` is the code, so one procedure can serve many keys. A key with no procedure is passed on to the desktop.

A procedure that runs for a long time should call `POLL` from time to time. It handles the waiting events and returns, so the windows stay responsive.

## A window from !GraphTask

A program that only draws, or that moves, can have a GraphTask window instead of its own windows:

```basic
REM {DIALECT WIMP}
GRAPHTASK "Ball"
x = 100 : y = 900 : dx = 8 : dy = 0
REPEAT
  CLG
  GCOL 11
  CIRCLE FILL x, y, 40
  dy -= 1 : x += dx : y += dy
  IF y < 40 THEN y = 40 : dy = -dy
  IF x < 40 OR x > 1240 THEN dx = -dx
  FRAME
UNTIL FALSE
```

`GRAPHTASK title$` comes first. When the program is not in a GraphTask window, it starts again in one. `FRAME` shows the picture that has been drawn, waits for the next fiftieth of a second, and lets the program draw the next picture out of sight. Such a program has no `EVENTS`, and reads the keyboard with `GET` and `INKEY`.

## Windows drawn in !Glazier

`LOAD WINDOW "Layout", "expenses"` creates the window `expenses` from the file `Layout`, which `!Glazier` saved beside the program. Without the second string, the file's first window is used. The compiler includes the window in the program, so the program does not need the file, and must be compiled again when the layout changes. An event that `!Glazier` calls `add` calls `PROCexpenses_add`, if the program has it, and the event `quit` calls `PROCexpenses_quit`. The compiler warns of an event with no procedure.

A field in a layout has an event for each key only if "Says each key typed" is ticked for it in `!Glazier`. Without that, Return in the field is its only event, and `ON CHANGE` is not called as the user types. The compiler warns of a field that has a procedure but not the tick. If Return is what you intend, put `"live": false` in the field, and no warning is given.

A surface in a layout is drawn by the program. `ON DRAW "chart" PROCchart`, after `LOAD WINDOW`, makes the surface `chart` behave as a `CANVAS`: `PROCchart` draws it, `REDRAW "chart"` redraws it, and `ON CLICK` and `ON DRAG` can be used with it. Its size is set in the layout. If it grows with the window, the procedure is called for each new size.

## Errors

`ON ERROR` works as in any program. An unhandled error is shown in a box, with its line, and ends the program.

## See also

- [Compiling with ROSBAS](05-compiling-with-rosbas.md), for the compiler's commands and rules.
- [Arranging a window](../../declaritive/guide/02-arranging-a-window.md), in the Declaritive manual, for how rows, columns and forms share out a window's room.
- [Procedures and functions](../language/07-procedures-and-functions.md)
