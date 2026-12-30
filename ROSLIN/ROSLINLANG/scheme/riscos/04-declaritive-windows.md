# Declaritive windows

A Scheme program in the `!Scheme` IDE can open its own RISC OS windows, with buttons, text, input fields and other controls, and handle their events in Scheme. The windows are created by Declaritive, ROSLIN's widget library, which lays out a window from a description written as JSON. The `declaritive` module lets Scheme write those descriptions as Scheme data. Load it with `(load-module 'declaritive)`, which also loads the [`json` module](../library/21-json.md).

## How it works

The window belongs to the `!Scheme` task, not to the engine. When the program calls [`decl-window`](#decl-window), the module sends the description to the front end, which creates the window and replies with its handle, a number. When something happens in the window, the front end sends a `decl-event` line to the engine. The engine calls the window's handler with the event, between evaluations.

```mermaid
sequenceDiagram
    participant S as Scheme program
    participant F as Front end
    participant W as The window
    S->>F: decl create, with the JSON
    F->>W: made and opened
    F-->>S: the handle
    W->>F: a button is clicked
    F->>S: decl-event: the handler runs
    S->>F: decl set: change a node
    F->>W: redrawn
```

Two consequences follow. First, windows work only in the IDE, and with no front end [`decl-window`](#decl-window) raises `no front end: Scheme windows need !Scheme`. Second, a handler runs only when no evaluation is running, so the window's events wait while a long computation runs.

A handler's output appears in the REPL, and its value is not shown. An error in a handler is shown in the REPL and does not close the window.

## Describing a window

A window is a tree of nodes. Each node has a `type` and properties. [`node`](#node) builds one as an association list, and vectors and other lists in property values become JSON arrays. These are the node types the demonstration uses. Declaritive's own specification lists every type and property.

| Type | Common properties |
|---|---|
| `window` | `id`, `title`, `width`, `height`, `body`, `menu`, `open`, `resizable`, `closable` |
| `stack`, `row` | `children`, `padding`, `gap`, `align` |
| `heading`, `text` | `id`, `text` |
| `input` | `id`, `label`, `value` |
| `button` | `id`, `text`, `default`, `cancel` |

```scheme
(load-module 'declaritive)

(define w #f)

(define (greet)
  (let ([name (decl-get w "name" "value")])
    (decl-set w "msg" "text"
      (format "Hello, ~a." (if (string=? name "") "world" name)))))

(set! w
  (decl-window
    (node "window" 'title "Greeter" 'width 400
          'body (node "stack" 'padding 12
                      'children (list (node "input" 'id "name" 'label "Your name" 'value "")
                                      (node "text" 'id "msg" 'text "Type a name.")
                                      (node "button" 'id "go" 'text "Greet" 'default #t))))
    (lambda (ev)
      (cond [(or (equal? (event-id ev) "go") (eq? (event-kind ev) 'submit)) (greet)]
            [(eq? (event-kind ev) 'close) (decl-delete w)]))))
```

The demonstration `demos/decl-hello.ss` in the Scheme tree is a fuller example.

## Events

An event is an association list with the keys `window`, `kind`, `name`, `id`, `value`, `number`, `x` and `y`. `kind` is a symbol, and the others are strings or numbers, depending on the kind. A `click` has the button's id. A `change` has the input's id and new text as `value`. A `submit` comes from Return in an input. A `close` is sent when the window's close icon is clicked. The front end closes the window first, and the handler may delete it. A `menu` event has the menu item's id in `name`.

## Making windows

### `node`

```scheme
(node type key value ...)
```

`node` builds a Declaritive node as Scheme data, which is an association list whose first entry is `(type . type)`, followed by each key and value given. Declaritive is ROSLIN's widget library, in which a window is described as a tree of nodes, such as `window`, `stack`, `row`, `text`, `heading`, `input` and `button`, each with properties such as `id`, `text`, `title` and `children`. The data is written as JSON when the window is created.

Returns an association list.

```scheme
(node "button" 'id "go" 'text "Greet" 'default #t)
; => ((type . "button") (id . "go") (text . "Greet") (default . #t))
```

Errors: An odd number of property arguments raises `Exception in node: a property without a value`.

See also: [`decl-window`](#decl-window), [`json->string`](../library/21-json.md#json-string).

### `decl-window`

```scheme
(decl-window spec)
(decl-window spec handler)
```

`decl-window` asks the `!Scheme` window's task to create a Declaritive window from `spec`, and returns its handle, a number. `spec` is JSON text, or Scheme data that `json->string` can write, most simply built with `node`. When `handler` is given, it is called with each event of the window, an association list.

The window belongs to the `!Scheme` task, which draws it and sends its events to the engine. Handlers are run by the engine between evaluations, so a window does not respond while a long evaluation runs.

Returns a window handle, a number.

```scheme
(load-module 'declaritive)
(define w (decl-window (node "window" 'title "Hi" 'body (node "text" 'id "t" 'text "Hello"))
                       (lambda (ev) (when (eq? (event-kind ev) 'close) (decl-delete w)))))
```

Errors: With no front end it raises `Exception in decl-window: no front end: Scheme windows need !Scheme`. When Declaritive refuses the spec, the error has its message.

See also: [`node`](#node), [`decl-on`](#decl-on), [`decl-set`](#decl-set), [`event-kind`](#event-kind).

### `decl-load`

```scheme
(decl-load file)
(decl-load file handler)
(decl-load file id handler)
```

`decl-load` creates a window from a file of layouts (type Glazier, &A8B), and returns its handle as `decl-window` does. `file` is a RISC OS file name, such as `<App$Dir>.Windows`, not a Linux path. `id`, a string, names the window wanted in the file. Without it, the file's only window, or its first, is used.

Returns a window handle, a number.

Errors: When the file or the window cannot be found, or Declaritive refuses it, the error has Declaritive's message. With no front end it raises `Exception in decl-load: no front end: Scheme windows need !Scheme`.

See also: [`decl-window`](#decl-window).

### `decl-model-set`

```scheme
(decl-model-set window name value)
(decl-model window name)
```

`decl-model-set` sets a model of the window by its name, and `decl-model` returns its value, a string, or `#f` with no front end. The value of every item bound to the model is set to the model's new value. The event of a model that changes has the kind `model`, with the model's name as `name` and `id`, and its value as `value`.

### `decl-on`

```scheme
(decl-on window handler)
```

`decl-on` sets, or replaces, the event handler of a window created with `decl-window`.

Returns an unspecified value.

```scheme
(decl-on w (lambda (ev) (printf "~a~%" (event-kind ev))))
```

See also: [`decl-window`](#decl-window).

### `decl-delete`

```scheme
(decl-delete window)
```

`decl-delete` deletes a window and forgets its handler.

Returns an unspecified value.

```scheme
(decl-delete w)
```

See also: [`decl-close`](#decl-close).

## Changing windows

### `decl-set`

```scheme
(decl-set window id property value)
```

`decl-set` sets a property of the node with the given `id` in the window, or of the window itself when `id` is `""`. A string, number, boolean or symbol is sent as text, with a boolean as `1` or `0`. Other data, such as a table's rows, is sent as JSON.

Returns an unspecified value.

```scheme
(decl-set w "t" "text" "Changed")
(decl-set w "" "title" "New title")
```

See also: [`decl-get`](#decl-get), [`decl-window`](#decl-window).

### `decl-get`

```scheme
(decl-get window id property)
```

`decl-get` returns a property of a node in the window, as a string. An input's typed text is its `value`. It returns `""` when there is no such node or property.

Returns a string, or `#f` with no front end.

```scheme
(decl-get w "name" "value")
```

See also: [`decl-set`](#decl-set).

### `decl-open`

```scheme
(decl-open window)
```

`decl-open` opens, or brings to the front, a window created with `decl-window`.

Returns an unspecified value.

```scheme
(decl-open w)
```

See also: [`decl-close`](#decl-close).

### `decl-close`

```scheme
(decl-close window)
```

`decl-close` closes a window without deleting it, so that `decl-open` can show it again.

Returns an unspecified value.

```scheme
(decl-close w)
```

See also: [`decl-open`](#decl-open), [`decl-delete`](#decl-delete).

## Reading events

### `event-kind`

```scheme
(event-kind event)
```

`event-kind` returns the kind of a window event, a symbol: `click`, `change`, `submit`, `menu`, `close`, `iconbar`, `quit`, `drop`, `tick`, `key`, `canvas`, `pointer`, `resize`, `save`, `paste` or `model`.

Returns a symbol.

```scheme
(eq? (event-kind ev) 'click)
```

See also: [`event-ref`](#event-ref).

### `event-id`

```scheme
(event-id event)
```

`event-id` returns the `id` of the node an event is about, as a string, such as the id of the button clicked.

Returns a string.

```scheme
(equal? (event-id ev) "go")
```

See also: [`event-ref`](#event-ref).

### `event-value`

```scheme
(event-value event)
```

`event-value` returns the value an event carries, as a string, for example the new text of an input for `change`.

Returns a string.

```scheme
(event-value ev)
```

See also: [`event-ref`](#event-ref).

### `event-window`

```scheme
(event-window event)
```

`event-window` returns the handle of the window an event came from.

Returns a number.

```scheme
(decl-delete (event-window ev))
```

See also: [`event-ref`](#event-ref).

### `event-ref`

```scheme
(event-ref event key)
```

`event-ref` returns the field `key` of a window event, or `#f`. An event is an association list with the keys `window`, `kind`, `name`, `id`, `value`, `number`, `x` and `y`.

Returns the field's value, or `#f`.

```scheme
(event-ref ev 'number)
```

See also: [`event-kind`](#event-kind), [`event-id`](#event-id), [`event-value`](#event-value), [`event-window`](#event-window).

## Internal procedures and variables

#### `%decl-dispatch`

```scheme
(%decl-dispatch window kind name id value number x y)
```

`%decl-dispatch` is called by the engine for each event of a program's window, with the fields of the `decl-event` line. It turns `kind`, a number, into its symbol, builds the event's association list and calls the window's handler, if there is one. The handler's output is shown and its value is not.

Returns the handler's value.

```scheme
(%decl-dispatch w 1 "" "go" "" 0 0 0)   ; as if button go was clicked
```

See also: [`decl-window`](#decl-window), [`decl-kinds`](#decl-kinds).

#### `decl-handlers`

```scheme
decl-handlers
```

`decl-handlers` is a variable that holds the `eqv?` hashtable from window handles to their handlers.

```scheme
(hashtable-size decl-handlers)
```

See also: [`decl-on`](#decl-on).

#### `decl-kinds`

```scheme
decl-kinds
```

`decl-kinds` is a variable that holds the vector of event-kind symbols, indexed by the kind numbers that Declaritive uses: 1 `click`, 2 `change`, 3 `submit`, 4 `menu`, 5 `close`, 6 `iconbar`, 7 `quit`, 8 `drop`, 9 `tick`, 10 `key`, 11 `canvas`, 12 `pointer`, 13 `resize`, 14 `save`, 15 `paste` and 16 `model`. Index 0 holds `#f`.

```scheme
(vector-ref decl-kinds 1)            ; => click
```

See also: [`event-kind`](#event-kind).

#### `decl-escape`

```scheme
(decl-escape string)
```

`decl-escape` returns `string` with backslash, newline, carriage return and tab written as `\\`, `\n`, `\r` and `\t`, so that it fits in one field of a protocol line.

Returns a string.

```scheme
(decl-escape "a\tb")                 ; => "a\\tb"
```

See also: [`decl-line`](#decl-line).

#### `decl-field`

```scheme
(decl-field obj)
```

`decl-field` returns the text of one protocol field: a string as itself, a symbol's name, a number in decimal, a boolean as `1` or `0`, and anything else as `display` writes it.

Returns a string.

```scheme
(decl-field #t)                      ; => "1"
```

See also: [`decl-line`](#decl-line).

#### `decl-line`

```scheme
(decl-line field ...)
```

`decl-line` joins its fields, each made with `decl-field` and escaped with `decl-escape`, with tabs between them, into one line of the protocol.

Returns a string.

```scheme
(decl-line "decl" "open" 3)          ; => "decl\topen\t3"
```

See also: [`%box-send`](../library/20-roslin-library.md#box-send).

#### `decl-json`

```scheme
(decl-json spec)
```

`decl-json` returns `spec` itself when it is a string, and otherwise the JSON text that `json->string` writes for it.

Returns a string.

```scheme
(decl-json (node "text" 'text "hi")) ; => "{\"type\":\"text\",\"text\":\"hi\"}"
```

See also: [`json->string`](../library/21-json.md#json-string), [`decl-window`](#decl-window).

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn rather than typed
