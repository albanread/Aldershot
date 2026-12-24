# Declaritive windows

Declaritive is ROSLIN's library for windows that are described rather than built. A program supplies a description of a window as JSON, with its title and a tree of items such as headings, text, buttons, fields, lists and tables. Declaritive creates the window, lays it out in the desktop's style, draws it, and handles the clicks and typing in it. The program is told only of the events that matter to it, by name, such as `press` when a button is pressed. Most of ROSLIN's languages can use Declaritive, through its SWIs or through their own library.

This chapter shows how a program uses it. The book [Declaritive and !Glazier](../../declaritive/README.md) covers the rest: how a window is arranged, every control with an example, and `!Glazier`, with which a window is drawn rather than typed.

## The description

The top of a description is an object of type `window`:

| Key | Meaning |
|---|---|
| `type` | `window`, or `save-as` for a save box |
| `id` | The window's name |
| `title` | The title bar's text |
| `body` | The tree of items in the window |
| `menu` | The window's menu: a list of items, each with an `id` and `text`, and `'-'` for a separator |
| `iconbar` | An icon for the icon bar |
| `toolbar`, `left`, `right`, `bottom` | Panes around the body |
| `tick` | A time in centiseconds between tick events |
| `width`, `height` | Sizes, in OS units |

Each item has a `type`, and an `id` when the program reads or changes it. The containers `stack`, `row`, `grid`, `form`, `tabs` and others contain a list of `children`. The controls include `button`, `checkbox`, `input`, `select`, `slider`, `list-box`, `textarea` and `table`. A button has `text` and an `event`, which is the name under which a press is reported to the program. `default` makes a button the one that Return presses.

```
{'type':'window','id':'counter','title':'Counter','body':{'type':'stack','children':[
  {'type':'heading','id':'count','text':'Not pressed yet'},
  {'type':'button','text':'Press me','event':'press','default':true}]}}
```

Declaritive accepts single quotation marks as well as double ones, which avoids doubling them inside a program's strings. Each language manual's Declaritive chapter lists every item and its keys.

## How a program runs

```mermaid
sequenceDiagram
    participant P as Program
    participant D as Declaritive
    participant W as wimpd
    P->>D: initialise, with the task's name
    D->>W: Wimp_Initialise
    P->>D: create, with the description
    D->>W: the window and its icons
    loop until the task ends
        D->>W: Wimp_Poll
        W-->>D: a Wimp event
        D-->>P: an event of the program's, or none
        P->>D: set, to change an item
    end
```

1. The program becomes a task through Declaritive.
2. It creates each window from its description.
3. It polls, and passes each Wimp event to Declaritive, which does the window's own work and returns an event when one concerns the program. Some libraries provide this loop for the program.
4. It answers its events, and changes items with a set call, which takes an item's id, a property and the new value.
5. It ends when the window is closed, when the desktop asks it to quit, or when it chooses Quit.

## The same window in four languages

Each of these opens the window above. Each press of the button changes the heading to count the presses. Closing the window ends the program.

BBC BASIC calls Declaritive's SWIs:

```basic
DIM blk% 255
spec$ = "{'type':'window','id':'counter','title':'Counter','body':{'type':'stack','children':["
spec$ += "{'type':'heading','id':'count','text':'Not pressed yet'},"
spec$ += "{'type':'button','text':'Press me','event':'press','default':true}]}}"
SYS "Declaritive_Initialise", 1, "Counter" TO task%, mask%, pw%
SYS "Declaritive_Create", 0, spec$ TO win%
next% = 0 : count% = 0
REPEAT
  IF next% THEN
    SYS "Wimp_PollIdle", mask%, blk%, next%, pw% TO reason%
  ELSE
    SYS "Wimp_Poll", mask%, blk%, , pw% TO reason%
  ENDIF
  SYS "Declaritive_Dispatch", reason%, blk% TO kind%, , name$, , , , , mask%, next%
  IF name$ = "press" THEN
    count% += 1
    SYS "Declaritive_Set", win%, "count", "text", "Pressed " + STR$ count% + " times"
  ENDIF
UNTIL kind% = 7 OR kind% = 5
SYS "Declaritive_CloseDown"
END
```

Kind 5 means that the window was closed, and kind 7 that the desktop is asking the task to quit.

Lua writes the description as tables, with the `declaritive` module:

```lua
local ui = require "declaritive"

local app = ui.app("Counter")
local count = 0
local win = app:window{ id = "counter", title = "Counter",
  ui.stack{
    ui.heading{ id = "count", text = "Not pressed yet" },
    ui.button{ text = "Press me", event = "press", default = true } } }

app:on("press", function()
  count = count + 1
  win:set("count", "text", "Pressed " .. count .. " times")
end)
app:run()
```

Tcl writes it as a dict, with the `declaritive` package, and binds a script to the button's id:

```tcl
package require declaritive
declaritive::task Counter
set count 0
set w [declaritive::window {
    type window id counter title Counter
    children {
        {type heading id count text "Not pressed yet"}
        {type button id press text "Press me" default true}
    }
}]
declaritive::bind $w press {
    incr ::count
    declaritive::set %W count text "Pressed $::count times"
}
```

When the script's last line has run, Tcl continues to handle the window's events until the task ends.

C uses `declaritive.h`, as the `c-wimp` project of [!Code](../guide/04-projects-in-code.md) does:

```c
#include <stdio.h>

#include "declaritive.h"

static dk_window win;
static int count;

static void pressed(dk_event *ev, void *ctx)
{
    (void)ev, (void)ctx;
    count++;
    dk_setf(win, "count", "text", "Pressed %d time%s", count, count == 1 ? "" : "s");
}

int main(void)
{
    dk_init("Counter");
    win = dk_window_spec(
        "{'type':'window','id':'counter','title':'Counter','body':{'type':'stack','children':["
        "{'type':'heading','id':'count','text':'Not pressed yet'},"
        "{'type':'button','text':'Press me','event':'press','default':true}]}}");
    dk_on("press", pressed, NULL);
    return dk_run();
}
```

Python has the module [declaritive](../../python3/riscos/07-declaritive.md), which is much like Lua's. Python can also open a window with `tkinter`, as [Tk](03-tk.md) shows.

## A description in a file

The description does not need to be in the program. A file of layouts, of type Glazier (&A8B), contains the JSON of one window, or of several as `{"windows": [...]}`, and each language has a call that creates a window from it: `dk_load()` in C, `app:load` in Lua, `app.load` in Python and Mojo, `declaritive::load` in Tcl, `Declaritive_Load` from BASIC. An application keeps the file in its directory, as `<MyApp$Dir>.Layout`. The window can then be changed without changing the program, as long as the items the program uses keep their ids.

`!Glazier` creates such files. You drag the controls to the window, and it also writes the program's files in BBC BASIC, Beef, C++, Lisp, Logo, Modula-2, Oberon, Python or WimpBASIC, with an empty procedure for each event. [A first window in !Glazier](../../declaritive/glazier/02-a-first-window.md) builds a small program from scratch.

## Menus and the icon bar

A window's `menu` key gives it a menu on the Menu button. A choice is reported as an event named by the item's `id`. An item whose id is `quit` ends the task in the libraries that provide the loop for the program. The `iconbar` key gives the task an icon on the icon bar, so that it can close its window and stay running.

## Changing a window

A set call changes one property of one item, such as its text, its value, whether it is shaded, or the rows of a table. Each library also has calls that read an item's value, such as the text typed in a field. Declaritive redraws what changed. A program never draws a Declaritive window's controls itself. It draws its own pictures in a `canvas` or a `surface` item, or gives a `drawing` item shapes that the user can click and drag.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md)
- [The life of a task](01-the-life-of-a-task.md)
- [Tk](03-tk.md)
- The Declaritive chapter of each language's manual, listed in [Targets by language](../languages/01-targets-by-language.md#desktop-applications)
