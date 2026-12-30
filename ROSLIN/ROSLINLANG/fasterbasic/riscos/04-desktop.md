# Desktop windows with Declaritive

A FasterBASIC program can be a desktop task with its own windows. On ROSLIN the simplest way is to use **Declaritive**, ROSLIN's module for declared windows. The program describes a window in JSON text, and Declaritive creates it, lays it out, draws it and handles the clicks and typing. The program reacts to the events that Declaritive passes back. It calls Declaritive with `SYS`.

## How a Declaritive program runs

```mermaid
sequenceDiagram
    participant P as FasterBASIC program
    participant D as Declaritive
    participant W as The Wimp
    P->>D: Declaritive_Initialise
    P->>D: Declaritive_Create with the JSON spec
    loop until done
        P->>W: Wimp_Poll
        W-->>P: an event
        P->>D: Declaritive_Dispatch
        D-->>P: kind, id, value
        P->>D: Declaritive_Set to change the window
    end
    P->>D: Declaritive_CloseDown
```

1. `Declaritive_Initialise` starts the program as a desktop task.
2. `Declaritive_Create` creates a window from a JSON description, called a **spec**.
3. The program calls `Wimp_Poll` in a loop. The [Wimp](../glossary.md#w) returns the next event.
4. The program passes each event to `Declaritive_Dispatch`. Declaritive deals with what it can, and returns an event **kind** for the program, with the id of the control concerned and a value.
5. The program changes the window with `Declaritive_Set`.
6. When the program has finished, `Declaritive_CloseDown` ends the task.

## An example: Greeter

The `Examples` directory contains `Greeter`, a window with a text field, two lines of text and a Quit button. It greets you by name as you type, and counts the seconds. A slightly shortened version follows.

```fasterbasic
spec$ = "{'type':'window','id':'greeter','title':'FasterBASIC + Declaritive','tick':100,"
spec$ = spec$ + "'body':{'type':'form','children':["
spec$ = spec$ + "{'type':'input','id':'name','label':'Your name','live':true},"
spec$ = spec$ + "{'type':'text','id':'greeting','label':'Greeting','text':'Type your name'},"
spec$ = spec$ + "{'type':'text','id':'clock','label':'Running for','text':''},"
spec$ = spec$ + "{'type':'row','span':true,'children':[{'type':'spacer'},"
spec$ = spec$ + "{'type':'button','id':'quit','text':'Quit'}]}]}}"

SYS "Declaritive_Initialise", 1, "Greeter" TO task%, mask%, pw%
SYS "Declaritive_Create", 0, spec$ TO win%
SYS "OS_ReadMonotonicTime" TO start%
blk = BLOCK(256)
done% = 0
WHILE done% = 0
    SYS "Wimp_Poll", mask%, blk, 0, pw% TO reason%
    SYS "Declaritive_Dispatch", reason%, blk TO kind%, , name$, id$, value$, num%, , mask%
    IF kind% = 1 AND id$ = "quit" THEN done% = 1
    IF kind% = 2 AND id$ = "name" THEN
        SYS "Declaritive_Set", win%, "greeting", "text", "Hello, " + value$ + "!"
    END IF
    IF kind% = 9 THEN
        SYS "OS_ReadMonotonicTime" TO now%
        SYS "Declaritive_Set", win%, "clock", "text", STR$(INT((now% - start%) / 100)) + " seconds"
    END IF
    IF kind% = 5 OR kind% = 7 THEN done% = 1
WEND
SYS "Declaritive_CloseDown"
```

The spec is written with single quotes, which Declaritive accepts in place of JSON's double quotes, so that it fits in FasterBASIC strings.

- `'tick':100` asks for a tick event every 100 centiseconds, which the program uses to update the clock.
- `'live':true` makes the text field send a change event at each key.
- `Declaritive_Dispatch` returns the mask to use for the next `Wimp_Poll` in R7.

To run it, open `Greeter` in the IDE and press F5, or build it for Wimp task and double-click the result.

## The Declaritive SWIs

| SWI | Number | Registers in | Registers out |
|---|---|---|---|
| `Declaritive_Initialise` | &C0380 | R0 flags, R1 the task's name | R0 task handle, R1 0, R2 poll word 0 |
| `Declaritive_CloseDown` | &C0381 | | |
| `Declaritive_Create` | &C0382 | R0 flags, R1 the spec | R0 the window's handle, R1 the Wimp window |
| `Declaritive_Delete` | &C0383 | R0 handle | |
| `Declaritive_Open` | &C0384 | R0 handle, R1 flags | |
| `Declaritive_Close` | &C0385 | R0 handle | |
| `Declaritive_Dispatch` | &C0386 | R0 the Wimp_Poll reason, R1 the poll block | See below |
| `Declaritive_Set` | &C0387 | R0 handle, R1 id, R2 property, R3 value | |
| `Declaritive_Get` | &C0388 | R0 handle, R1 id, R2 property | R0 the value, R1 a number |
| `Declaritive_Update` | &C0389 | R0 handle, R1 a new spec | |
| `Declaritive_Patch` | &C038A | R0 handle, R1 a patch | |
| `Declaritive_Validate` | &C038B | R0 a spec | |
| `Declaritive_Handles` | &C038C | R0 handle, R1 id | R0 the Wimp window, R1 the icon |
| `Declaritive_ModelSet` | &C0390 | R0 handle, R1 a model's name, R2 value, R3 flags (bit 0: no model event) | |
| `Declaritive_ModelGet` | &C0391 | R0 handle, R1 a model's name | R0 the value |
| `Declaritive_Load` | &C0392 | R0 flags, R1 the name of a file of layouts (type Glazier, &A8B), R2 a window's id in it, or an empty string for the only or first | R0 the window's handle, R1 the Wimp window |

### What Declaritive_Dispatch returns

| Register | Meaning | Read it into |
|---|---|---|
| R0 | The event's kind, from the table below | an integer |
| R1 | The address of the result block | an integer, or skip it |
| R2 | The event's name | a string |
| R3 | The id of the control | a string |
| R4 | The event's value: the text typed, a button's text, `1` or `0`, the option chosen | a string |
| R5 | A number: the buttons, the index chosen, a value | an integer |
| R6 | The Declaritive handle of the window | an integer |
| R7 | The mask to pass to the next `Wimp_Poll` | an integer |
| R8 | When to poll again | not available, because `SYS` returns R0 to R7 only |

Because R8 cannot be read, a FasterBASIC program calls `Wimp_Poll` every time, rather than `Wimp_PollIdle`. Tick events still arrive when they are due.

The strings stay valid until the next Declaritive call, so copy them into variables, as `TO name$, id$, value$` does.

### Event kinds

| Kind | Name | Meaning |
|---|---|---|
| -1 | | The event is not Declaritive's; the program may handle it itself. |
| 0 | | Declaritive handled the event; there is nothing for the program. |
| 1 | `click` | A button, link, image, tile or list row was activated. |
| 2 | `change` | A control's value changed. |
| 3 | `submit` | Return was pressed in a field. |
| 4 | the item's id | A menu item was chosen. |
| 5 | `close` | The window's close icon was clicked. |
| 6 | the icon bar event's name | The icon bar icon was clicked. |
| 7 | `quit` | The desktop asked the task to quit, or a menu item with id `quit` was chosen. |
| 8 | `drop` | A file or another task's data arrived. |
| 9 | `tick` | The window's tick became due. |
| 10 | `key` | A key was pressed in a window that takes keys. |
| 11 | `canvas` | A canvas was clicked. |
| 12 | `pointer` | The pointer moved in a surface. |
| 13 | `resize` | A surface changed size. |
| 14 | the save box's event name | A save box's file is to be written. |
| 15 | `paste` | Pasted text arrived. |
| 16 | the model's name | A model has a new value. |

## Writing a spec

A spec is a JSON object of type `window`. Its main keys are:

| Key | Meaning |
|---|---|
| `title` | The window's title. |
| `id` | A name for the window. |
| `body` | The tree of nodes that fills the window. |
| `menu` | The window's menu. |
| `iconbar` | An icon bar icon for the task. |
| `tick` | The interval of tick events, in centiseconds. |
| `width`, `height`, `padding` | The window's size and margins. |
| `resizable`, `closable` | Whether it has a size icon and a close icon. |

Each node has a `type` and, if the program needs to refer to it, an `id`. The node types include:

| Kind | Types |
|---|---|
| Containers | `stack`, `row`, `grid`, `form`, `card`, `toolbar`, `tabs`, `properties`, `cards`, `split` |
| Furniture | `divider`, `spacer`, `text`, `heading`, `link`, `badge`, `image` |
| Controls | `button`, `checkbox`, `radio-group`, `input`, `number-input`, `slider`, `progress`, `select`, `list-box`, `textarea`, `rich-text`, `code`, `table`, `tree`, `tiles`, `tool-button`, `colour`, `tile` |
| Drawn areas | `canvas`, `surface`, `drawing` |

[Types and properties](../../declaritive/reference/02-types-and-properties.md) lists every type with its keys.

`Declaritive_Validate` checks a spec without creating a window, and returns an error for one it cannot read. Call it in its X form while you develop a spec:

```fasterbasic
SYS "XDeclaritive_Validate", spec$ TO e; f%
IF f% BAND 1 THEN PRINT "Bad spec: "; PEEK$(e + 4)
```

## Using the Wimp directly

A program can also call the Wimp's own SWIs, `Wimp_Initialise`, `Wimp_CreateWindow`, `Wimp_Poll` and the rest, through `SYS`, building their parameter blocks with [BLOCK](01-sys.md#block) and `POKEW`. Declaritive is simpler for most programs, because it does the layout and the redrawing.

## Running a desktop program

A desktop program runs as a separate task. In the IDE, F5 runs it with its output in the output pane, which shows what it prints. Build it for **Wimp task** to create a bundle that you can double-click from a Filer window.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn rather than typed
- [SWIs and memory](01-sys.md)
- [Running programs](../guide/03-running-programs.md)
- [Graphics statements](03-graphics.md)
