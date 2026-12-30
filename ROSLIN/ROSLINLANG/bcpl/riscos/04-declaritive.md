# Declaritive windows

Declaritive is ROSLIN's widget library. A program describes a window as JSON text: its title, its gadgets and how they are laid out. Declaritive creates the window, draws it in the desktop's style and reports what the user does as events. The `declaritive` library module makes this available to BCPL programs through the Declaritive SWIs, &C0380 to &C0392. A program that uses it becomes a Wimp task, a desktop program with its own windows.

## How a Declaritive program runs

```mermaid
sequenceDiagram
    participant P as BCPL program
    participant D as Declaritive
    participant U as The user
    P->>D: declaritive_init, with the task name
    P->>D: declaritive_add, then declaritive_create
    D->>U: The window is shown
    loop Until the program is done
        P->>D: declaritive_poll
        U->>D: Clicks and types
        D-->>P: An event kind, with ev filled in
        P->>D: declaritive_set, to change a gadget
    end
    P->>D: declaritive_closedown
```

1. `declaritive_init` makes the program a Wimp task.
2. `declaritive_add` collects the window's JSON description, a piece at a time, and `declaritive_create` creates the window from it.
3. The program calls `declaritive_poll` in a loop. Each call waits for the next event and returns its kind.
4. The program responds to events, for example by changing a gadget's text with `declaritive_set`.
5. `declaritive_closedown` ends the task.

The program should call `declaritive_poll` often. While it does other work, its windows are not redrawn.

## An example

This program shows a count and two buttons.

```bcpl
// number: n as a string of decimal digits (n is 0 or more)
LET number(n) = VALOF $(
    LET buf = VEC 3
    LET i = 31
    buf%i := 0
    $( i := i - 1; buf%i := '0' + n REM 10; n := n / 10 $) REPEATUNTIL n = 0
    RESULTIS CSTR(buf + i)
$)

LET START() BE $(
    LET ev = VEC 7
    LET w, count, done = 0, 0, FALSE
    declaritive_init("Counter")
    declaritive_add("{'type':'window','id':'main','title':'Counter',")
    declaritive_add("'body':{'type':'form','children':[")
    declaritive_add("{'type':'text','id':'count','label':'Count','text':'0'},")
    declaritive_add("{'type':'row','children':[")
    declaritive_add("{'type':'button','id':'add','text':'Add one'},")
    declaritive_add("{'type':'button','id':'quit','text':'Quit'}]}]}}")
    w := declaritive_create()
    UNTIL done DO
        SWITCHON declaritive_poll(ev) INTO $(
            CASE 1:                                   // a click
                TEST declaritive_is(ev!3, "add") THEN $(
                    count := count + 1
                    declaritive_set(w, "count", "text", number(count))
                $) ELSE IF declaritive_is(ev!3, "quit") DO done := TRUE
                ENDCASE
            CASE 5: CASE 7:                           // closed, or quit
                done := TRUE
                ENDCASE
            DEFAULT:
                ENDCASE
        $)
    declaritive_closedown()
$)
```

The `Greeter` example in `!BCPL` shows a text field that the program responds to as the user types, and a clock driven by tick events.

## The description

The description is JSON. Declaritive also accepts single quotes around names and strings, which saves writing `*"` in BCPL strings. The examples in this manual use these node types and properties:

| Type | Properties used here | What it is |
|---|---|---|
| `window` | `id`, `title`, `tick`, `body` | A window. `tick` requests a tick event at an interval given in centiseconds. |
| `form` | `children` | Gadgets laid out one under another, with labels |
| `row` | `children`, `span` | Gadgets side by side |
| `text` | `id`, `label`, `text` | A line of text that the program can change |
| `input` | `id`, `label`, `live` | A text field. With `live` true it reports each change. |
| `button` | `id`, `text` | A button |
| `spacer` | None | Space that pushes the following gadgets to the far side of a row |

Declaritive has many more gadgets and properties, which [its own book](../../declaritive/README.md) describes.

## Events

`declaritive_poll` returns the kind of each event and fills in a vector of eight words.

| Kind | Event | Kind | Event |
|---|---|---|---|
| 1 | Click | 9 | Tick |
| 2 | Change | 10 | Key |
| 3 | Submit | 11 | Canvas |
| 4 | Menu | 12 | Pointer |
| 5 | Close | 13 | Resize |
| 6 | Icon bar | 14 | Save |
| 7 | Quit | 15 | Paste |
| 8 | Drop | 16 | Model |

| Word | Contents |
|---|---|
| `ev!0` | The event's kind |
| `ev!1` | The window's handle |
| `ev!2` | The name, a string |
| `ev!3` | The gadget's `id`, a string |
| `ev!4` | The value, a string: for a change, the gadget's new text |
| `ev!5` | A number |
| `ev!6` | An x coordinate |
| `ev!7` | A y coordinate |

The strings are always present, and empty when they do not apply. Each event's strings are new strings.

## The routines

#### declaritive_init

```bcpl
declaritive_init(name)
```

Makes the program a Wimp task called `name`, with `Declaritive_Initialise` (&C0380). It also allocates a buffer of 65535 bytes for descriptions and a block for `Wimp_Poll`. Call it once, before any other routine of the module.

#### declaritive_add

```bcpl
declaritive_add(text)
```

Adds the string `text` to the end of the description being built. Call it as many times as the description needs. The pieces are joined without separators. The description holds at most 65535 bytes, and text beyond that is discarded.

#### declaritive_create

```bcpl
w := declaritive_create()
```

Creates a window from the description built so far, with `Declaritive_Create` (&C0382), and returns the window's handle. The description is then emptied, ready for the next.

#### declaritive_load

```bcpl
w := declaritive_load(file, id)
```

Creates a window from a file of layouts, with `Declaritive_Load` (&C0392), and returns its handle. The file has the type Glazier (&A8B). `id` names the window wanted in the file, and `""` selects its only window, or its first.

#### declaritive_model_set, declaritive_model_get

```bcpl
declaritive_model_set(w, name, value)
value := declaritive_model_get(w, name)
```

Set and read a [model](../../declaritive/README.md) of window `w` by its name. A model is a named value, and the value of every item bound to it is set to its new value. The program also receives an event of kind 16.

#### declaritive_open

```bcpl
declaritive_open(w)
```

Opens the window `w` on the screen with `Declaritive_Open` (&C0384).

#### declaritive_close

```bcpl
declaritive_close(w)
```

Closes the window `w`, removing it from the screen, with `Declaritive_Close` (&C0385). The window still exists and can be opened again.

#### declaritive_poll

```bcpl
kind := declaritive_poll(ev)
```

Waits for the next event, with `Wimp_Poll` (&400C7), or with `Wimp_PollIdle` (&400E1) when Declaritive has asked to be woken at a given time, for example for ticks. It then passes the event to `Declaritive_Dispatch` (&C0386). If the event is one that the program should see, it fills in the vector `ev`, which must have at least eight words, and returns the kind. Otherwise it returns 0 and leaves `ev` unchanged. Declaritive handles redrawing and the other housekeeping events itself.

| Parameter | Meaning |
|---|---|
| `ev` | A vector of at least eight words: `VEC 7` |

#### declaritive_set

```bcpl
declaritive_set(w, id, property, value)
```

Sets a property of the gadget `id` in window `w`, with `Declaritive_Set` (&C0387). `id`, `property` and `value` are strings.

```bcpl
declaritive_set(w, "greeting", "text", "Hello")
```

#### declaritive_get

```bcpl
s := declaritive_get(w, id, property)
```

Returns the value of a property of the gadget `id` in window `w`, as a string, with `Declaritive_Get` (&C0388).

```bcpl
LET name = declaritive_get(w, "name", "text")
```

#### declaritive_update

```bcpl
declaritive_update(w)
```

Applies the description built so far to window `w` as an update, with `Declaritive_Update` (&C0389), then empties the description.

#### declaritive_patch

```bcpl
declaritive_patch(w)
```

Applies the description built so far to window `w` as a patch, with `Declaritive_Patch` (&C038A), then empties the description.

#### declaritive_is

```bcpl
same := declaritive_is(a, b)
```

Returns `TRUE` when the strings `a` and `b` have the same characters, and `FALSE` otherwise. Use it to test the `id` of an event, because `=` compares the strings' addresses, not their characters.

#### declaritive_closedown

```bcpl
declaritive_closedown()
```

Ends the Wimp task with `Declaritive_CloseDown` (&C0381). Its windows are removed.

### Helper routines

The module uses three helper routines, which a program can also call.

#### declaritive_taken

```bcpl
p := declaritive_taken()
```

Ends the description built so far with a zero byte, empties it for the next one, and returns its address.

#### declaritive_signed

```bcpl
n := declaritive_signed(x)
```

Returns the 32-bit value `x` as a signed number, so a value of &80000000 or more becomes negative.

#### declaritive_word

```bcpl
n := declaritive_word(a, i)
```

Returns 32-bit word `i` of the block at address `a`, read as four bytes, low byte first.

## Errors

Each routine calls its SWI with `SYS`, so an error from Declaritive, such as a description that is not valid JSON, stops the program with Declaritive's message. A program that has not called `declaritive_init` receives an error from the first SWI.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn and not typed
- [SWI calls](01-swi-calls.md)
- [Running programs](../guide/04-running-programs.md#run-targets)
- [Strings and characters](../language/08-strings-and-characters.md)
