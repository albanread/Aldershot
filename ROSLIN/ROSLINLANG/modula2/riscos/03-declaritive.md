# Declaritive windows

[Declaritive](../glossary.md#d) is ROSLIN's system for creating desktop windows from a description. A program describes a window in JSON, giving its title and a tree of nodes such as forms, rows, fields, buttons and lists. Declaritive builds the window, draws it, handles the pointer and the keyboard, and sends the program simple events, for example that a button was clicked, a field changed or the window was closed. The Modula-2 module `Declaritive`, in `lib.boxdef`, calls the Declaritive SWIs.

## How a Declaritive program runs

1. `Declaritive.Init` makes the program a [Wimp task](../glossary.md#w), a program with a place on the desktop.
2. `Declaritive.Add` builds up the description of a window, piece by piece.
3. `Declaritive.Create` creates the window from the description and returns its handle.
4. The program calls `Declaritive.Poll` in a loop. Each call waits for the next event from the desktop, lets Declaritive handle it, and returns `TRUE` with an event for the program, or `FALSE` if there is nothing for it.
5. The program changes what the window shows with `Declaritive.Set`, and reads fields with `Declaritive.Get`.
6. `Declaritive.CloseDown` ends the task.

```mermaid
sequenceDiagram
    participant P as Program
    participant D as Declaritive
    participant W as Wimp
    P->>D: Init, Add, Create
    D->>W: create the window
    loop until done
        P->>D: Poll
        D->>W: Wimp_Poll
        W-->>D: a mouse click
        D-->>P: TRUE, kind Click, id quit
        P->>D: Set greeting text
    end
    P->>D: CloseDown
```

While the program runs, it must call `Poll` often. The desktop gives each task its turn through `Wimp_Poll`, and a task that does not poll holds up the windows of every other task. Do long work in short pieces between polls, or use the window's `tick` to be called back at intervals.

## A complete program

```modula2
MODULE Greeter;
IMPORT Declaritive;
FROM Declaritive IMPORT Event, Is;
FROM Strings IMPORT Concat;

VAR w: Declaritive.Window; e: Event; done: BOOLEAN; t: ARRAY [0..255] OF CHAR;

BEGIN
  Declaritive.Init("Greeter");
  Declaritive.Add("{'type':'window','id':'greeter','title':'Greeter',");
  Declaritive.Add("'body':{'type':'form','children':[");
  Declaritive.Add("{'type':'input','id':'name','label':'Your name','live':true},");
  Declaritive.Add("{'type':'text','id':'greeting','label':'Greeting','text':'Type your name'},");
  Declaritive.Add("{'type':'row','span':true,'children':[{'type':'spacer'},");
  Declaritive.Add("{'type':'button','id':'quit','text':'Quit'}]}]}}");
  w := Declaritive.Create();
  done := FALSE;
  WHILE NOT done DO
    IF Declaritive.Poll(e) THEN
      CASE e.kind OF
        Declaritive.Click: done := Is(e.id, "quit")
      | Declaritive.Change:
          IF Is(e.id, "name") THEN
            Concat("Hello, ", e.value, t); Concat(t, "!", t);
            Declaritive.Set(w, "greeting", "text", t)
          END
      | Declaritive.Close, Declaritive.Quit: done := TRUE
      ELSE
      END
    END
  END;
  Declaritive.CloseDown
END Greeter.
```

The JSON may use single quotes, which avoids doubling the quotation marks inside a Modula-2 string.

## The description

A description is a JSON object whose `type` is `window`. Its main keys are:

| Key | Meaning |
|---|---|
| `id` | The window's name |
| `title` | The text of the title bar |
| `body` | The tree of nodes inside the window |
| `tick` | An interval in centiseconds. The program receives a `Tick` event each time it passes. |
| `menu`, `menuBar` | A menu for the window |
| `iconbar` | An icon on the icon bar |
| `toolbar`, `left`, `right`, `bottom` | Panes around the body |
| `resizable`, `closable` | Whether the window has a size icon and a close icon |
| `width`, `height`, `padding` | Its size and spacing |
| `keys` | Whether it accepts keys |
| `open` | Whether it opens immediately |

The kinds of node are:

| Group | Node types |
|---|---|
| Containers | `stack`, `row`, `grid`, `form`, `card`, `toolbar`, `tabs`, `properties`, `cards` |
| Furniture | `divider`, `spacer`, `text`, `heading`, `link`, `badge`, `image` |
| Controls | `button`, `checkbox`, `switch`, `option`, `radio-group`, `input`, `number-input`, `slider`, `progress`, `select`, `list-box`, `textarea`, `table`, `tool-button`, `colour`, `tile` |
| Drawn areas | `canvas`, `surface` |
| ROSLIN's own | `picture`, `picture-card`, `picture-grid`, `sections`, `swatches`, `lamp`, `icon-button`, `parts-bar`, `fold`, `sprite-row`, `tree` |

Each node may have an `id`, which events and `Set` and `Get` use to name it. A `form` lays its children out as labelled rows, using each child's `label`. An `input` with `'live':true` sends a `Change` event at each key. A `row` with `'span':true` occupies the whole width, and a `spacer` in it pushes the next nodes to the right.

## Events

`Poll` fills a record of type `Event`. Its `kind` is one of the constants of the module.

| Constant | Value | Meaning |
|---|---|---|
| `Click` | 1 | A button, link, image, tile or list row was activated |
| `Change` | 2 | A control's value changed. `value` contains the new value. |
| `Submit` | 3 | Return was pressed in a field |
| `Menu` | 4 | A menu item was chosen. `name` is the item's id. |
| `Close` | 5 | The window's close icon was clicked |
| `Iconbar` | 6 | The icon bar icon was clicked. `value` is `select` or `adjust`. |
| `Quit` | 7 | The desktop asked the task to quit, or a menu item with the id `quit` was chosen |
| `Drop` | 8 | A file or another task's data was dropped. `value` is the file's name and `number` its type. |
| `Tick` | 9 | The window's tick fell due. `number` is the time in centiseconds. |
| `Key` | 10 | A key in a window that accepts keys. `number` is the key code. |
| `Canvas` | 11 | A click on a canvas, at `x`, `y` |
| `Pointer` | 12 | Pointer activity in a surface |
| `Resize` | 13 | A surface changed size |
| `Save` | 14 | A save box's file is to be written |
| `Paste` | 15 | Pasted text arrived. `number` is its length. |
| `Model` | 16 | A model's value changed. `id` and `name` are the model's name and `value` its new value. |

A model is a named value that controls share. Every node bound to a model by its name follows it, and a link in the description sets one property when another changes. [Declaritive and !Glazier](../../declaritive/README.md) describes both. The program sets and reads a model with [`ModelSet`](#declaritivemodelset) and [`ModelGet`](#declaritivemodelget).

## The Declaritive module

### Declaritive.Window

```
TYPE Window = CARDINAL32;
```

The handle of a window created by `Create`.

### Declaritive.Text

```
TYPE Text = ARRAY [0..255] OF CHAR;
```

The type of the text fields of an event.

### Declaritive.Event

```
TYPE Event = RECORD
  kind: INTEGER;      (* Click .. Model, or 0 *)
  window: Window;
  name: Text;         (* the event's name *)
  id: Text;           (* the node's id *)
  value: Text;        (* a field's text, a choice, a file's name *)
  number: INTEGER;    (* an index, a file type, a key *)
  x, y: INTEGER;      (* a canvas click, a pointer, a new size *)
  flags: CARDINAL     (* Linked, Part *)
END;
```

An event for the program. `value` holds the first 255 characters of the value, and [`Value`](#declaritivevalue) gives all of it. `name` and `id` hold at most 256 characters, and one of exactly 256 characters has no `0C` after it.

`flags` is a sum of two constants. `Linked`, 1, means that a link caused the change and not the user. `Part`, 2, means that the event is about a part of the node, such as a row of a tree that was opened.

### Declaritive.Init

```
PROCEDURE Init (taskName: ARRAY OF CHAR);
```

Starts the Wimp task with the given name, through `Declaritive_Initialise`. Call it once, before any other procedure of the module.

### Declaritive.Add

```
PROCEDURE Add (text: ARRAY OF CHAR);
```

Adds text to the description in hand. The description can hold 65535 characters, and text beyond that is discarded.

### Declaritive.Create

```
PROCEDURE Create (): Window;
```

Creates a window from the description in hand, through `Declaritive_Create`, and empties the description. A description that is not valid raises an exception with Declaritive's error.

### Declaritive.Load

```modula2
PROCEDURE Load (file, id: ARRAY OF CHAR): Window;
```

Creates a window from a file of layouts, through `Declaritive_Load`, and returns its handle. The file has the type Glazier (&A8B), and contains one window's description or several. `id` names the one wanted, and `""` selects the only one, or the first. `file` is a RISC OS name, such as `"<MyApp$Dir>.Layout"`, or a Linux one.

### Declaritive.Set

```
PROCEDURE Set (w: Window; id, prop, value: ARRAY OF CHAR);
```

Sets the property `prop` of the node `id` in window `w` to `value`. The common properties are `text` for text and buttons, `value` for fields, and `options` for lists, whose value has one line for each row in the form `value=text`.

```modula2
Declaritive.Set(w, "answer", "text", "42")
```

`id` and `prop` are limited to 1023 characters each, and `value` to 65535.

### Declaritive.Get

```
PROCEDURE Get (w: Window; id, prop: ARRAY OF CHAR; VAR value: ARRAY OF CHAR);
```

Reads the property `prop` of the node `id` into `value`.

```modula2
Declaritive.Get(w, "a", "value", t);
StrToReal(t, x, res)
```

A value of several lines is returned whole, with its line breaks. A value that is longer than the array is cut to fit.

### Declaritive.GetInt

```
PROCEDURE GetInt (w: Window; id, prop: ARRAY OF CHAR): INTEGER;
```

Reads a property as a whole number. The result is 0 if the property is not a number.

### Declaritive.SetInt

```
PROCEDURE SetInt (w: Window; id, prop: ARRAY OF CHAR; n: INTEGER);
```

Sets a property to a whole number.

### Declaritive.Do

```
PROCEDURE Do (w: Window; id, what: ARRAY OF CHAR);
```

Makes a rich text or a drawing perform one of its actions, such as `undo`, `redo`, `cut`, `copy`, `paste` or `all`.

### Declaritive.ModelSet

```
PROCEDURE ModelSet (w: Window; name, value: ARRAY OF CHAR);
```

Sets the model `name` of window `w`, through `Declaritive_ModelSet`. Every node bound to it follows, and the program receives a `Model` event. With the constant `TaskModels`, 0, for `w`, the model is one that all the program's windows share, and its name begins with `task.`.

### Declaritive.ModelSetQuiet

```
PROCEDURE ModelSetQuiet (w: Window; name, value: ARRAY OF CHAR);
```

Does the same as `ModelSet` without the `Model` event.

### Declaritive.ModelGet

```
PROCEDURE ModelGet (w: Window; name: ARRAY OF CHAR;
                    VAR value: ARRAY OF CHAR);
```

Reads the model `name` of window `w` into `value`, through `Declaritive_ModelGet`.

### Declaritive.Patch

```
PROCEDURE Patch (w: Window);
```

Applies the description in hand to window `w` as a patch, which is a JSON object of changes to many properties at once, through `Declaritive_Patch`. The description is then emptied.

### Declaritive.Update

```
PROCEDURE Update (w: Window);
```

Replaces the whole description of window `w` with the description in hand, through `Declaritive_Update`. The description is then emptied.

### Declaritive.Open

```
PROCEDURE Open (w: Window);
```

Opens the window on the screen.

### Declaritive.CloseWindow

```
PROCEDURE CloseWindow (w: Window);
```

Closes the window. It can be opened again with `Open`.

### Declaritive.Poll

```
PROCEDURE Poll (VAR e: Event): BOOLEAN;
```

Calls `Wimp_Poll`, or `Wimp_PollIdle` when a tick is due, and passes the event to `Declaritive_Dispatch`. Returns `TRUE` with an event for the program in `e`, or `FALSE` with `e.kind` set to 0 when Declaritive handled the event itself.

### Declaritive.Value

```
PROCEDURE Value (VAR s: ARRAY OF CHAR);
```

Copies the whole value of the last event into `s`. `e.value` holds only its first 255 characters.

### Declaritive.Is

```
PROCEDURE Is (a, b: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if the two strings are the same. Use it to compare `e.id` and `e.name` with literals.

```modula2
IF Is(e.id, "quit") THEN done := TRUE END
```

### Declaritive.CloseDown

```
PROCEDURE CloseDown;
```

Ends the task, through `Declaritive_CloseDown`. Its windows close.

### Declaritive event constants

```
CONST Click = 1; Change = 2; Submit = 3; Menu = 4; Close = 5; Iconbar = 6;
      Quit = 7; Drop = 8; Tick = 9; Key = 10; Canvas = 11; Pointer = 12;
      Resize = 13; Save = 14; Paste = 15; Model = 16;
```

The values of `Event.kind`, described in [Events](#events).

## Modules built on Declaritive

`DeclText`, `DeclDraw` and `DeclTree` have the actions of the rich text, the drawing and the tree as procedures. The [Wimp library](../guide/10-applications-and-the-wimp-library.md) has windows, controls and documents as classes, and is the simplest start for a larger application.

## The SWIs

The module calls these SWIs, which a program can also call directly through the `SWI` module.

| SWI | Number |
|---|---|
| `Declaritive_Initialise` | &C0380 |
| `Declaritive_CloseDown` | &C0381 |
| `Declaritive_Create` | &C0382 |
| `Declaritive_Open` | &C0384 |
| `Declaritive_Close` | &C0385 |
| `Declaritive_Dispatch` | &C0386 |
| `Declaritive_Set` | &C0387 |
| `Declaritive_Get` | &C0388 |
| `Declaritive_Update` | &C0389 |
| `Declaritive_Patch` | &C038A |
| `Declaritive_ModelSet` | &C0390 |
| `Declaritive_ModelGet` | &C0391 |
| `Declaritive_Load` | &C0392 |

## Running a Declaritive program

A Declaritive program runs from a double-click or from the IDE like any other. Its task window or output pane stays empty while its window is open. Build for Wimp task writes a bundle that a double-click starts as a desktop program, as [Run targets and bundles](../guide/06-run-targets-and-bundles.md) describes.

The examples `Greeter`, `Calc` and `ToDo` show fields, buttons, a list box and a clock.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn rather than typed
- [SWIs](01-swis.md)
- [A tutorial](../guide/08-tutorial.md#step-4-a-desktop-window)
