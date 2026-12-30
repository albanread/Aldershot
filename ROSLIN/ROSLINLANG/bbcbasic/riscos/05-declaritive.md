# Declaritive

Declaritive is ROSLIN's library for windows that are described rather than built. A program writes a description of a window, its title, its buttons, fields, lists and other controls, as a JSON text, and Declaritive creates the window, lays it out, draws it and handles the user's clicks and typing. The program is then told by name about the events that matter, such as "the Greet button was pressed". A BBC BASIC program uses Declaritive through its SWIs, and needs no library. This chapter describes the SWIs, the description, the events and the poll loop.

## A first window

```basic
REM > Hello
DIM blk% 255
spec$ = "{'type':'window','id':'hello','title':'Hello','body':{'type':'stack','children':["
spec$ += "{'type':'text','id':'msg','text':'Press the button'},"
spec$ += "{'type':'button','text':'Greet','event':'greet','default':true}]}}"
SYS "Declaritive_Initialise", 1, "Hello" TO task%, mask%, pw%
SYS "Declaritive_Create", 0, spec$ TO win%
next% = 0 : count% = 0
REPEAT
  IF next% THEN
    SYS "Wimp_PollIdle", mask%, blk%, next%, pw% TO reason%
  ELSE
    SYS "Wimp_Poll", mask%, blk%, , pw% TO reason%
  ENDIF
  SYS "Declaritive_Dispatch", reason%, blk% TO kind%, , name$, , , , , mask%, next%
  IF name$ = "greet" THEN
    count% += 1
    SYS "Declaritive_Set", win%, "msg", "text", "Pressed " + STR$ count% + " times"
  ENDIF
UNTIL kind% = 7 OR kind% = 5
SYS "Declaritive_CloseDown"
END
```

The program:

1. becomes a desktop task with `Declaritive_Initialise`;
2. creates the window from its description with `Declaritive_Create`;
3. polls the window manager, and passes every event to `Declaritive_Dispatch`, which handles the window's own work and reports the rest;
4. reacts to the events it cares about, here by changing the text of the item whose id is `msg`;
5. ends when the window is closed (kind 5) or the desktop asks the task to quit (kind 7).

The `Examples` directory inside `!BASIC` contains this program and others, as [the !BASIC application](../guide/01-the-basic-application.md#the-examples) lists.

## The description

A description is a JSON object. Declaritive accepts single quotation marks as well as double ones, which saves doubling them in BASIC strings. The top object has the type `window`:

| Key | Meaning |
|---|---|
| `type` | `window`, or `save-as` for a save box |
| `id` | The window's name, used to find it |
| `title` | The title bar's text |
| `body` | The tree of items in the window |
| `menu`, `menuBar` | The window's menu, as a list of items with `id` and `text`, and `'-'` for a separator |
| `iconbar` | An icon for the icon bar |
| `toolbar`, `left`, `right`, `bottom` | Panes around the body |
| `tick` | A time in centiseconds between tick events |
| `keys` | `true` to receive key events |
| `resizable`, `closable`, `open` | Window behaviour |
| `width`, `height`, `padding` | Sizes, in OS units |
| `fit` | The window is as tall as its contents |

Each item in the body has a `type`, and usually an `id`, by which the program reads and changes it. The types are:

| Group | Types |
|---|---|
| Containers | `stack`, `row`, `grid`, `form`, `card`, `toolbar`, `tabs`, `properties`, `cards`, `fold`, `split` |
| Text and decoration | `text`, `heading`, `link`, `badge`, `image`, `divider`, `spacer` |
| Controls | `button`, `checkbox`, `switch`, `option`, `radio-group`, `input`, `number-input`, `slider`, `progress`, `select`, `list-box`, `textarea`, `rich-text`, `code`, `table`, `tiles`, `tool-button`, `colour`, `tile` |
| Pictures and lists | `picture`, `picture-card`, `picture-grid`, `sections`, `swatches`, `lamp`, `icon-button`, `parts-bar`, `sprite-row`, `tree` |
| Drawn areas | `canvas`, `surface`, `drawing` |

A container holds a list of `children`. A control has the keys its kind needs, such as `text` and `event` for a button, `label` and `value` for an input, and `options` for a select. [Types and properties](../../declaritive/reference/02-types-and-properties.md) lists every type with its keys.

### Descriptions longer than 255 characters

A BASIC string holds at most 255 characters, and a useful description is usually longer. Build it in a block of memory instead, and pass the block's address, with the text terminated by a zero byte:

```basic
DIM spec% 4096
sp% = spec%
PROCs("{'type':'window','id':'form','title':'Details','body':{'type':'form','children':[")
PROCs("{'type':'input','id':'name','label':'Name'},")
PROCs("{'type':'button','id':'ok','text':'OK'}]}}")
SYS "Declaritive_Create", 0, spec% TO win%
END

DEF PROCs(t$)
$sp% = t$ : sp% += LEN t$ : ?sp% = 0
ENDPROC
```

## Events

`Declaritive_Dispatch` returns the kind of event in R0:

| Kind | Event | What comes with it |
|---|---|---|
| -1 | Not Declaritive's: an event for the program's own windows | The block, unchanged |
| 0 | Handled by Declaritive: nothing for the program to do | |
| 1 | A click on a button or other control | The id, and the item's `event` as the name |
| 2 | A value changed: a field typed in, a box ticked, an option chosen | The id and the new value |
| 3 | Return pressed in a field | The id and the text |
| 4 | A menu choice | The menu item's id |
| 5 | The window was closed | |
| 6 | A click on the icon bar icon | |
| 7 | The desktop asked the task to quit | |
| 8 | Data arrived: a file dropped, or another task's save | The value is the file's name, or the data, and the number is its file type |
| 9 | A tick, at the rate the description's `tick` sets | |
| 10 | A key, when `keys` is true | The number is the key's code |
| 11 to 13 | A canvas event, a pointer event, a resize | |
| 14 | A save from a save box | |
| 15 | A paste | |
| 16 | A model has a new value | The model's name and its value |

## The SWIs

### Declaritive_Initialise

```basic
SYS "Declaritive_Initialise", flags, name$ TO task%, mask%, pollword%
```

Makes the program a desktop task called `name$`. On exit, R0 is the task handle, R1 is 0, the poll mask to use at first, and R2 is the poll word's address, which is 0 on ROSLIN.

See also: [Declaritive_CloseDown](#declaritive_closedown), [Declaritive_Create](#declaritive_create), [Wimp_Initialise](04-wimp-programs.md#wimp_initialise).

### Declaritive_CloseDown

```basic
SYS "Declaritive_CloseDown"
```

Deletes the task's windows and ends the task.

See also: [Declaritive_Initialise](#declaritive_initialise), [Declaritive_Delete](#declaritive_delete).

### Declaritive_Create

```basic
SYS "Declaritive_Create", flags, spec TO handle%, wimp%
```

Creates a window from a description, given as a string or as the address of a zero-terminated text. It returns Declaritive's handle for the window in R0 and the window manager's handle in R1. With bit 0 of `flags` set, the window is created closed even if the description says it is open.

See also: [Declaritive_Open](#declaritive_open), [Declaritive_Delete](#declaritive_delete), [Declaritive_Validate](#declaritive_validate).

### Declaritive_Load

```basic
SYS "Declaritive_Load", flags, file$, id$ TO handle%, wimp%
```

Creates a window from a file of layouts, so that a program need not contain the description. The file has the type Glazier (&A8B). It contains the description of one window, or of several as `{"windows": [...]}`. `id$` is the `id` of the window wanted, and an empty string selects the file's only window, or its first. `file$` is a RISC OS name, such as `"<MyApp$Dir>.Layout"`. The flags and the results are those of `Declaritive_Create`.

See also: [Declaritive_Create](#declaritive_create).

### Declaritive_ModelSet, Declaritive_ModelGet

```basic
SYS "Declaritive_ModelSet", handle%, name$, value$, flags
SYS "Declaritive_ModelGet", handle%, name$ TO value$
```

Set and read a model of the window, by its name. Every item bound to the model changes with it. With bit 0 of `flags` set, the program receives no model event for its own change.

### Declaritive_Delete

```basic
SYS "Declaritive_Delete", handle%
```

Deletes a window.

See also: [Declaritive_Create](#declaritive_create), [Declaritive_Close](#declaritive_close).

### Declaritive_Open

```basic
SYS "Declaritive_Open", handle%, flags
```

Opens a window. Bit 0 of `flags` centres it, bit 1 opens it at the pointer, and bit 2 opens it as a menu.

See also: [Declaritive_Close](#declaritive_close), [Declaritive_Create](#declaritive_create).

### Declaritive_Close

```basic
SYS "Declaritive_Close", handle%
```

Closes a window without deleting it.

See also: [Declaritive_Open](#declaritive_open), [Declaritive_Delete](#declaritive_delete).

### Declaritive_Dispatch

```basic
SYS "Declaritive_Dispatch", reason%, block% TO kind%, result%, name$, id$, value$, number%, window%, mask%, next%
```

Handles the event that the last `Wimp_Poll` returned, with its reason code in R0 and its block in R1. It returns:

| Register | Contains |
|---|---|
| R0 | The kind of event |
| R1 | The address of a result block, described below |
| R2, R3, R4 | The event's name, the item's id and the value, as strings |
| R5 | A number: the item's index or value, or a file type |
| R6 | Declaritive's handle for the window |
| R7 | The mask to pass to the next `Wimp_Poll` |
| R8 | When to poll again: a time for `Wimp_PollIdle`, or 0 to call `Wimp_Poll` |

The result block is ten words: the kind, the window, the addresses of the name, id and value, the number, x, y, the mask and the time to poll again.

See also: [Events](#events), [Wimp_Poll](04-wimp-programs.md#wimp_poll).

### Declaritive_Set

```basic
SYS "Declaritive_Set", handle%, id$, property$, value$
```

Sets a property of the item with the given id, such as its `text`, `value`, `checked` or `enabled`. Values are strings, with `"1"` and `"0"` for true and false.

See also: [Declaritive_Get](#declaritive_get), [Declaritive_Update](#declaritive_update).

### Declaritive_Get

```basic
SYS "Declaritive_Get", handle%, id$, property$ TO value%, number%
```

Reads a property. R0 is the address of the value as a zero-terminated string, and R1 is a number where the property has one.

```basic
SYS "Declaritive_Get", win%, "name", "value" TO a%
name$ = FNzstring(a%)
```

See also: [Declaritive_Set](#declaritive_set).

### Declaritive_Update

```basic
SYS "Declaritive_Update", handle%, spec
```

Replaces the window's contents with a new description.

See also: [Declaritive_Set](#declaritive_set), [Declaritive_Patch](#declaritive_patch).

### Declaritive_Patch

```basic
SYS "Declaritive_Patch", handle%, patch
```

Changes part of the window's description, given as a JSON text.

See also: [Declaritive_Update](#declaritive_update), [Declaritive_Set](#declaritive_set).

### Declaritive_Validate

```basic
SYS "Declaritive_Validate", spec
```

Checks a description without creating a window, and raises an error that describes the first problem. On ROSLIN the description is in R0.

See also: [Declaritive_Create](#declaritive_create).

### Declaritive_Handles

```basic
SYS "Declaritive_Handles", handle%, id$ TO wimp%, icon%
```

Returns the window manager's window and icon handles of an item, for a program that also calls `Wimp_` SWIs on it.

`Declaritive_Press`, `Declaritive_Find` and `Declaritive_Enumerate` are reserved names in BASIC's table. On ROSLIN they fail with error &1E6.

See also: [Declaritive_Create](#declaritive_create).

## Errors

A Declaritive SWI raises an error when its description cannot be read, when a handle or id is not known, or when it is called before `Declaritive_Initialise`. The message describes the problem, for example that `Declaritive_Create` needs the task to be initialised first.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn rather than typed
- [Desktop programs](04-wimp-programs.md), for the window manager's own SWIs.
- [SWIs](02-swis.md), for passing strings and blocks.
- [Memory and indirection](../language/10-memory-and-indirection.md#the-string-operator), for `FNzstring`, which reads the strings Declaritive returns.
