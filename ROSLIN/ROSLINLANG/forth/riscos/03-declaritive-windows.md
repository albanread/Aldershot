# Desktop windows with Declaritive

Declaritive is a ROSLIN module that creates desktop windows from a description in JSON. A program describes a window, its fields and its buttons as a JSON text, passes it to Declaritive, and then waits for events: a click, a change to a field, a tick of a clock, or the window being closed. Declaritive draws the window and handles the keyboard and the mouse itself.

A Forth program reaches Declaritive through its SWIs, `Declaritive_Initialise`, `Declaritive_Create` and the others. The file `!Forth.Library.Declaritive` wraps them in a few words. Load it with:

```forth
\ needs !Forth: Library.Declaritive is a file of the application
\ needs RISC OS: the library calls a SWI as it loads
include <Forth$Dir>.Library.Declaritive
\ prints nothing
```

```mermaid
sequenceDiagram
    participant F as Forth program
    participant D as Declaritive
    participant W as The Wimp
    F->>D: decl-init: become a Wimp task
    F->>D: decl-create with the JSON
    loop until done
        F->>W: decl-poll
        W-->>F: a Wimp event
        F->>D: decl-dispatch
        D-->>F: kind, id and value
    end
    F->>D: decl-closedown
```

## Running a desktop program

A program that opens windows must run as its own Wimp task, which is a program that the desktop knows by name and sends events to. Run it with the `*WimpTask` command, from a task window or another command line:

```text
*WimpTask Forth <Forth$Dir>.Examples.Greeter
```

The program runs until it calls `decl-closedown` and ends.

## A first window

```forth
\ needs !Forth: Library.Declaritive is a file of the application
\ needs RISC OS: the library calls a SWI as it loads
include <Forth$Dir>.Library.Declaritive
0 value win
0 value done
: spec z" {'type':'window','id':'hello','title':'Hello','body':{'type':'form','children':[{'type':'text','id':'msg','text':'Hello from Forth'},{'type':'button','id':'ok','text':'OK'}]}}" ;
: event ( kind -- ) dup 1 = if s" ok" decl-id compare 0= if 1 to done then then  dup 5 = swap 7 = or if 1 to done then ;
: main ( -- ) z" Hello" decl-init drop  spec decl-create to win
  begin decl-poll decl-dispatch event done until  decl-closedown ;
main
```

The JSON may use single quotes, which saves escaping double quotes inside a Forth string. The widget types that the examples use are `window`, `form`, `stack`, `row`, `text`, `input`, `button`, `list-box` and `spacer`. The full set of widgets and their properties is in ROSLIN's description of the Declaritive module.

## The library's words

### decl-init

```forth
decl-init ( z-name -- task )
```

Makes the program a Wimp task called `z-name`, with Declaritive's poll mask, and returns the task handle. Call it once, before any other Declaritive word.

```forth
\ needs RISC OS, with Library.Declaritive included: it calls a SWI
z" Greeter" decl-init drop
```

See also: [`decl-create`](#decl-create), [`decl-closedown`](#decl-closedown).

### decl-create

```forth
decl-create ( z-json -- win )
```

Creates and opens a window from the JSON text `z-json`, and returns its handle.

```forth
\ needs RISC OS, with Library.Declaritive included: it calls a SWI
spec decl-create to win
```

Errors: JSON that Declaritive cannot read causes the SWI to fail, so `sys` prints the error and throws -2.

See also: [`decl-set`](#decl-set).

### decl-load

```forth
decl-load ( z-file z-id -- win )
```

Creates a window from a file of layouts (type Glazier, &A8B), and returns its handle. `z-id` is the `id` of the window wanted in the file. An empty string selects its only window, or its first.

```forth
\ needs RISC OS, with Library.Declaritive included: it calls a SWI
z" <MyApp$Dir>.Layout" z" main" decl-load to win
```

See also: [`decl-create`](#decl-create).

### decl-model-set

```forth
decl-model-set ( win z-name z-value -- )
decl-model-get ( win z-name -- c-addr u )
```

Set and read a model of the window, by its name. The value of every item bound to the model is set to the model's new value. A model that changes produces an event of kind 16.

### decl-poll

```forth
decl-poll ( -- reason )
```

Waits for the next Wimp event, and returns its reason code. When a window has a `tick`, it waits only until the next tick is due.

```forth
\ needs RISC OS, with Library.Declaritive included: it calls a SWI
\ the loop of the first window above
begin decl-poll decl-dispatch event done until
```

See also: [`decl-dispatch`](#decl-dispatch).

### decl-dispatch

```forth
decl-dispatch ( reason -- kind )
```

Passes the event to Declaritive, which works out what happened to which widget, and returns the kind of event:

| Kind | Meaning |
|---|---|
| 4294967295 | An event that is not Declaritive's, for the program to handle itself. The SWI returns -1 as a 32-bit value, which `32>s` turns into -1 |
| 0 | Nothing for the program, because Declaritive dealt with the event itself |
| 1 | A button was clicked |
| 2 | The value of a field changed |
| 3 | Return was pressed in a field |
| 4 | A menu entry was chosen |
| 5 | The window's close icon was clicked |
| 6 | The program's icon on the icon bar was clicked |
| 7 | The desktop asked the program to quit |
| 8 | A file was dropped on the window |
| 9 | A tick of the window's clock |
| 10 | A key was pressed that Declaritive did not use |
| 11 to 15 | Events of a canvas widget, the pointer, a resize, a save and a paste |
| 16 | A model changed |
| 17 | A 3D view started, wants its next frame, or stopped |

A program can ignore the kinds it does not need. After `decl-dispatch`, `decl-id` and `decl-value` report which widget the event was for and its value.

```forth
\ needs RISC OS, with Library.Declaritive included: it calls a SWI
: event ( kind -- )
  1 = if s" ok" decl-id compare 0= if 1 to done then then ;
decl-poll decl-dispatch event
```

See also: [`decl-id`](#decl-id), [`decl-value`](#decl-value).

### decl-id

```forth
decl-id ( -- c-addr u )
```

Returns the `id` of the widget of the last event, or an empty string.

```forth
\ needs RISC OS, with Library.Declaritive included: it calls a SWI
: clicked? ( c-addr u -- flag ) decl-id compare 0= ;
\ prints nothing
```

See also: [`decl-dispatch`](#decl-dispatch).

### decl-value

```forth
decl-value ( -- c-addr u )
```

Returns the value of the widget of the last event, such as the text of a field, or an empty string.

```forth
\ needs RISC OS, with Library.Declaritive included: it calls a SWI
: field-changed ( kind -- ) 2 = if decl-value type cr then ;
\ prints nothing
```

See also: [`decl-id`](#decl-id).

### decl-set

```forth
decl-set ( win z-id z-property z-value -- )
```

Sets a property of a widget, for example its `text`, its `value` or a list's `options`.

```forth
\ needs RISC OS, with Library.Declaritive included: it calls a SWI
win z" msg" z" text" z" Goodbye" decl-set
```

See also: [`decl-create`](#decl-create).

### decl-closedown

```forth
decl-closedown ( -- )
```

Closes the program's windows and ends it as a Wimp task.

See also: [`decl-init`](#decl-init).

To read a property, call the SWI `Declaritive_Get` directly. It returns the value as a zero-terminated string in R0:

```forth
\ needs RISC OS, with Library.Declaritive included: it calls a SWI
: field-text ( win z-id -- c-addr u ) z" value" 3 swi" Declaritive_Get" sys r0 zcount ;
\ prints nothing
```

## Building strings

A property's value is a zero-terminated string. The library has three words for building one in a buffer.

### zclear

```forth
zclear ( z-buf -- )
```

Makes the buffer `z-buf` an empty string.

```forth
\ needs Library.Declaritive included: its words are in that file of !Forth
create text-buf 256 allot
text-buf zclear
\ prints nothing
```

See also: [`zappend`](#zappend).

### zappend

```forth
zappend ( c-addr u z-buf -- )
```

Appends the string `c-addr u` to the zero-terminated string in `z-buf`. The buffer must be large enough.

```forth
\ needs Library.Declaritive included: its words are in that file of !Forth
create msg 200 allot
msg zclear s" Hello, " msg zappend s" world" msg zappend
msg zcount type   \ prints Hello, world
```

See also: [`zappend#`](#zappend-1).

### zappend#

```forth
zappend# ( n z-buf -- )
```

Appends the digits of `n`, in the current base, which is normally 10. It writes no sign, so `n` must not be negative, because a negative `n` is treated as a large unsigned double number. To append a negative number, append a `-` with `zappend` and then the number's absolute value.

```forth
\ needs Library.Declaritive included: its words are in that file of !Forth
create buf 40 allot
buf zclear s" Score: " buf zappend 42 buf zappend#
buf zcount type   \ prints Score: 42
```

See also: [`zappend`](#zappend).

## Other words of the library

### zstr

```forth
zstr ( z-addr | 0 -- c-addr u )
```

Returns the address and length of a zero-terminated string, or an empty string when the address is 0.

```forth
\ needs Library.Declaritive included: its words are in that file of !Forth
z" Hello" zstr type    \ prints Hello
```

See also: [`zcount`](../library/05-strings-and-characters.md#zcount).

The library also defines `pollblk`, a 256-byte block for Wimp events, and the variables `decl-mask`, `decl-pw` and `decl-next`, which hold the poll mask, the poll word and the time of the next tick.

## The examples

Three examples in `!Forth.Examples` use Declaritive; see [The examples](../guide/06-examples.md):

- `Greeter` asks for a name, greets it as it is typed, and shows a clock.
- `Calc` is a calculator form with fields, buttons and an answer.
- `ToDo` keeps a list of jobs in a list box, with buttons to add and remove them.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows that are drawn instead of typed
