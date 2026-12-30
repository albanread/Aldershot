# Windows

A Dylan program creates its windows with Declaritive, ROSLIN's library for them. A window is described by text in JSON, which gives its contents and their layout. The program defines what happens, with methods on the window's class.

## A window

```dylan window
Module: hello

define library hello
  use dylan;
  use declaritive;
end library;

define constant $spec =
  "{'type':'window','id':'hello','title':'Hello from Dylan','body':"
  "{'type':'stack','children':["
  "{'type':'text','id':'message','text':'Type a name and press Greet'},"
  "{'type':'field','id':'name','value':'ROSLIN'},"
  "{'type':'button','id':'greet','text':'Greet','event':'greet','default':true}]}}";

define class <hello-window> (<dk-window>) end class;

define method handle-event (w :: <hello-window>, e :: <dk-click-event>) => ()
  if (e.event-name = "greet")
    let name = control-text(control(w, "name", class: <dk-text-field>));
    control-text(control(w, "message")) := concatenate("Hello, ", name, "!");
  else
    next-method();
  end if;
end method;

define function main () => ()
  dk-start("Hello");
  make(<hello-window>, spec: $spec);
  run-desktop();
end function main;
```

![The window after a click](../pictures/hello-window.jpg)

1. `use declaritive;` in the definition of the library provides the functions of this chapter.
2. The description names each part that the program will need, with an `id`. JSON has double quotes around its strings, but in a description they may be single quotes, which are easier to write in a Dylan string.
3. The window's class is a subclass of `<dk-window>`. It can have its own slots, for whatever belongs to the window.
4. A method on `handle-event` for the class of window and the class of event is called when the event happens.
5. `dk-start` gives the program's name to the desktop. `make` creates the window and opens it. `run-desktop` waits for events, and returns when the last window is closed or the program quits.

## Descriptions

A description consists of parts, each with a `type`. These are the most used:

| Type | Is |
|---|---|
| `window` | the window, with a `title` and a `body` |
| `stack`, `row`, `grid` | its `children`, below one another, beside one another, or in columns |
| `form` | children with a `label` each |
| `text`, `heading` | a `text` |
| `field` | a line to type in, with a `value` |
| `textarea` | several lines to type in |
| `button` | a button with a `text` |
| `checkbox` | a box to tick, with a `text`, and `checked` |
| `select` | one of its `options` |
| `list-box`, `table`, `tree` | a list to choose from |
| `progress`, `slider` | a `value` between `min` and `max` |
| `canvas` | a drawing |

A window may have a `menu`, and an `iconbar` with a picture and a menu. With `'open':false` it is created but not yet opened.

The description may be in a file of layouts (type Glazier, &A8B) instead of in the program. `make(<dk-window>, file: "<MyApp$Dir>.Layout")` reads it. If the file has several windows, `layout:` names the one required.

Every type and all its properties are described in the C manual: see [Declaritive specs](../../c/riscos/08-declaritive-specs.md). They are the same in all languages.

## Parts of a window

### control

`control(W, ID)` returns a part of the window, found by its `id`. With `class: <dk-text-field>` its text is what is typed in it, not its label.

### control-text

`control-text(C)` is the part's text, and can be set.

### control-property

`control-property(C, NAME)` returns any of its properties as a string, and can be set to a string, as in `control-property(control(w, "bar"), "value") := "50"`.

### window-patch, window-update

`window-patch(W, JSON)` sets many properties at once, as in `{"bar":{"value":"50"},"message":{"text":"Half way"}}`. `window-update(W, SPEC)` gives the window a new description, and keeps what did not change.

### window-open, window-close

`window-open(W)` opens a window that is closed, or brings it to the front. `window-close(W)` closes it.

### json-string

`json-string(S)` returns a string written as JSON requires, with its quotes. Use it for any text that comes from outside the program, since a quote or a new line in it would corrupt the description.

## Events

The window's method is called with an object of one of these classes.

| Class | Happens when |
|---|---|
| `<dk-click-event>` | a button is pressed, or a row is chosen |
| `<dk-change-event>` | a box is ticked, an option is chosen, a field is changed |
| `<dk-submit-event>` | Return is pressed in a field |
| `<dk-menu-event>` | something is chosen from a menu |
| `<dk-key-event>` | a key is pressed: see below |
| `<dk-drop-event>` | a file is dropped on the window. `event-value` is its name |
| `<dk-close-event>` | the window was closed |
| `<dk-quit-event>` | the program is asked to quit |
| `<dk-event>` | anything. All the others are its subclasses |

| Function | Returns |
|---|---|
| `event-name(E)` | the `event` of the part, or what kind of event it is if the part has none |
| `event-id(E)` | the part's `id` |
| `event-value(E)` | what was typed or chosen, as a string |
| `event-number(E)` | a number, such as that of a key |
| `event-x(E)`, `event-y(E)` | where the mouse was |

For a part that the method does not handle, call `next-method()`. The library's own method then looks for a function that was supplied with `on-event`.

### on-event

`on-event(W, NAME, F)` calls the function with the event when one of that name happens. This is sufficient for small programs, which then need no class and no methods. `"*"` is the name for all other events.

```dylan window
Module: tally

define library tally
  use dylan;
  use declaritive;
end library;

define function main () => ()
  dk-start("Tally");
  let w = make(<dk-window>,
               spec: "{'type':'window','id':'tally','title':'Tally','body':{'type':'stack','children':["
                     "{'type':'heading','id':'count','text':'0'},"
                     "{'type':'button','id':'add','text':'Add one'}]}}");
  let count = 0;
  on-event(w, "click",
           method (e)
             count := count + 1;
             control-text(control(w, "count")) := integer-to-string(count);
           end method);
  run-desktop();
end function main;
```

### Keys

A window with `'keys':true` receives the keys that its fields do not use, while it has the caret. `event-number` identifies the key. It is a letter's code, or one of `$key-return`, `$key-escape`, `$key-up`, `$key-down`, `$key-f2`, `$key-f3`, `$key-f5` to `$key-f9`, `$key-ctrl-s` and a few others.

Some keys are meant for other programs. For example, F12 belongs to the desktop. Pass on every key that the program does not use, by calling `next-method()`:

```dylan window
Module: keys

define library keys
  use dylan;
  use declaritive;
end library;

define class <keys-window> (<dk-window>) end class;

define method handle-event (w :: <keys-window>, e :: <dk-key-event>) => ()
  select (e.event-number)
    $key-up => control-text(control(w, "way")) := "up";
    $key-down => control-text(control(w, "way")) := "down";
    $key-escape => quit-desktop();
    otherwise => next-method();
  end select;
end method;

define function main () => ()
  dk-start("Keys");
  make(<keys-window>,
       spec: "{'type':'window','id':'keys','title':'Keys','keys':true,'body':{'type':'stack','children':["
             "{'type':'text','id':'way','text':'Press up or down'},{'type':'field','id':'f'}]}}");
  run-desktop();
end function main;
```

A function supplied with `on-event` calls `pass-key(e.event-number)` instead.

### Doing something from time to time

With `'tick':N` in the description, the window receives an event of kind `$dk-tick` every N hundredths of a second. A method on `<dk-event>` handles it:

```
define method handle-event (w :: <clock-window>, e :: <dk-event>) => ()
  if (e.event-kind = $dk-tick) show-time(w) else next-method() end;
end method;
```

A method must not take long, because nothing in the program's windows works until it returns.

## Quitting

`quit-desktop()` ends `run-desktop` after the event that is being handled. The program also ends when its last window is closed, unless it has an icon on the icon bar.

In a method for `<dk-quit-event>`, `dk-stay()` indicates that the program does not want to quit yet, for example because there is work that is not saved.

### Work that is not saved

`dk-ask-unsaved(NAME, COUNT)` asks the question that every application asks about work that is not saved. NAME is the document's name, and COUNT is how many documents are not saved. It returns `$dk-save`, `$dk-discard` or `$dk-cancel`. Set the window's property `unsaved` to the number of documents that are not saved, so that the desktop's shutdown gives the program a `<dk-quit-event>` too:

```
dk-set(w.window-handle, "", "unsaved", "1");
```

A program can also keep a copy of such work, in case it stops or the machine does, and offer it when it next starts:

| Call | |
|---|---|
| `dk-keep-start(PROGRAM, THING, THINGS)` | begins, once the program has a window. THING and THINGS are what one document and several are called |
| `*kept-back* := method () ... end` | sets the function that opens a document the user wants back |
| `dk-keep-offer()` | offers the copies there are |
| `dk-keep(KEY, NAME, PATH, KIND, HEAD, WINDOW, ID, TEXT)` | the document KEY is changed. PATH is its file, or `""`. Its text is that of the control ID in the window with the handle WINDOW, or TEXT if WINDOW is 0. KIND and HEAD are for the program's own use |
| `dk-keep-drop(KEY)` | the document is saved, or its changes are discarded |
| `dk-kept(PART)` | in the function in `*kept-back*`, a part of the document: `$dk-kept-key`, `$dk-kept-name`, `$dk-kept-path`, `$dk-kept-kind`, `$dk-kept-head`, `$dk-kept-text` or `$dk-kept-file` |
| `dk-kept-is(dk-kept($dk-kept-key), KEY)` | says that the program has opened it, as the document KEY |

## Drawing

A `canvas` draws what its property `commands` describes. This is a list in JSON, in which each command has an `op`, such as `clear`, `line`, `fill` and `text`, with positions in units from the top left. Set the property again to draw something else.

```dylan window
Module: bars

define library bars
  use dylan;
  use declaritive;
end library;

define function bar (height, i)
  format-to-string("{\"op\":\"fill\",\"x\":%d,\"y\":%d,\"w\":30,\"h\":%d,\"colour\":\"#3060C0\"}",
                   10 + i * 40, 110 - height, height)
end function;

define function drawing (heights) => (json :: <string>)
  let bars = map(bar, heights, range(from: 0, below: heights.size));
  concatenate("[{\"op\":\"clear\",\"colour\":\"#FFFFFF\"},", join(bars, ","), "]")
end function;

define function main () => ()
  dk-start("Bars");
  let w = make(<dk-window>,
               spec: "{'type':'window','id':'bars','title':'Bars','body':"
                     "{'type':'canvas','id':'plot','width':220,'height':120,'commands':[]}}");
  control-property(control(w, "plot"), "commands") := drawing(#(30, 80, 55, 100, 20));
  run-desktop();
end function main;
```

The sample Chart does more of this, and finds which bar was clicked.

For a game, which draws 60 times a second, there is [the game pane](06-game-pane.md).

## Testing a program with windows

`press(control(W, ID))` presses a button as the mouse would. The event arrives when the program waits for the next one. In this way a program can test itself, and quit.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn instead of typed
