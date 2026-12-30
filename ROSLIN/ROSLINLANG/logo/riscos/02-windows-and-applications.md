# Windows and applications

A Logo program can be a desktop application. It has windows, with buttons, fields and lists, and procedures that handle their events. The windows are drawn in `!Glazier`, and `!LogoIDE` is the place to write such a program. The turtle is not used.

These words work when Logo is run by itself (`*Logo file`, an application's `!Run`, or `!LogoIDE`), on ROSLIN's desktop. In `!Logo`'s own window, and in Logo on another computer, they report that windows need the desktop.

## A first window

```logo not
? desktop "Hello
? make "win makewindow "|{"type": "window", "id": "main", "title": "Hello", "body": [{"type": "text", "id": "msg", "text": "Press the button"}, {"type": "button", "text": "Greet", "event": "greet"}]}|
? when "greet [setcontrol :win "msg [Hello there]]
? eventloop
```

`desktop` makes the program a task with the given name. `makewindow` creates a window from its Declaritive description, and opens it. `when` sets what an event does, which here is the button's event, `greet`. `eventloop` waits for events and runs what `when` set for each, until the window is closed.

A window drawn in `!Glazier` is stored in a file of layouts, and `loadwindow` opens it:

```logo not
? make "win loadwindow "Layout
? make "box (loadwindow "Layout "settings)
```

The second form takes the window called `settings` from a file that contains several.

## Its controls

| | |
|---|---|
| `control win "id` | the control's value: what is typed in a field, `1` or `0` for a box that is ticked, the item chosen |
| `setcontrol win "id value` | sets it |
| `property win "id "prop` | any of its properties: `text`, `enabled`, `hidden`, ... |
| `setproperty win "id "prop value` | sets one |

A value that looks like a number is a number, so `control :win "count` can be used in arithmetic. A list is given as its words separated by spaces, as `print` shows it.

## Its events

| | |
|---|---|
| `when "name [instructions]` | sets what an event does |
| `eventloop` | runs what `when` set, for each event in turn |
| `stopevents` | ends `eventloop` after this event |
| `stay` | in the instructions of `when "quit` or `when "close`: `eventloop` continues |
| `event` | the event: `[kind name id value number window x y]` |
| `nextevent` | one event by hand, or `[]` |

An event's name is the control's `event`, if it has one. Otherwise `when` is looked up by the event's kind: `click`, `change`, `submit`, `menu`, `close`, `iconbar`, `quit`, `drop`, `tick`, `key`, `canvas`, `pointer`, `resize`, `save`, `paste`, `model`. `when "*` handles every event that nothing else handles.

`eventloop` ends at Quit, or when the last window is closed and there is no icon on the icon bar. A program with unsaved work calls `stay` in its `when "quit` instructions, asks the user, and calls `stopevents` if the answer is to leave. [Work that is not saved](../../declaritive/guide/06-menus-save-boxes-and-files.md#work-that-is-not-saved) describes this in full.

An error in a handler is printed and shown in the desktop's error box, and `eventloop` continues, so one fault does not lose the user's work.

## An application

An application is a directory whose name starts with `!`:

```
!Hello
  !Boot       its icon
  !Run        runs Main
  !Sprites    the icon
  !Help
  Main        the program
  Layout      its windows
  MainLayout  made by !Glazier from Layout
```

`!Run` has one line that matters: `Run <Logo$Dir>.!RunImage -run <Obey$Dir>.Main -`. Double-clicking the directory runs it.

`Main` begins by loading `MainLayout`, has a procedure for each event, and ends by starting the application:

```logo not
use "MainLayout

to main.greet
main.set "msg sentence [Hello,] main.get "name
end

desktop "Hello
main.open
eventloop
```

The procedures come before the lines that start the application, because Logo runs a file's lines as it reads them, and `eventloop` calls procedures that must already be defined.

| | |
|---|---|
| `programdir` | the directory of the program being run |
| `use "name` | loads the file of that name in `programdir` |
| `report text` | shows the text in the desktop's error box |

`!Glazier` rewrites `MainLayout` whenever the window is changed. `main.open` loads the window and connects each event to its procedure, `main.get "id` returns a control's value and `main.set "id value` sets it. A procedure for a new event is added to `Main`, after the last `end`, and nothing already there is changed.

## Checking a program

`*Logo --check file ...` reads the files' procedures and runs nothing. Each fault is reported on a line, `file:line: error: what`, and a word used as a procedure when none exists is reported as `file:line: warning: I don't know how to word`. `!LogoIDE`'s Check (F9) runs this check.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn rather than typed
