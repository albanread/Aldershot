# A first window

A program passes Declaritive a description of a window. Declaritive lays the window out, creates it, draws it and answers the Wimp on its behalf. The program is told, by name, about the things that matter to it.

## The description

A description is written in JSON. It is an object for the window, containing a tree of objects that each have a `type`. We call the objects *nodes*. A node that the program reads, sets or receives events from has an `id`.

```json window greeting
{ "type": "window", "id": "greeting", "title": "Greeting",
  "body": { "type": "stack", "children": [
    { "type": "input", "id": "name", "label": "Your name", "value": "World" },
    { "type": "button", "id": "greet", "text": "Greet", "event": "greet", "default": true },
    { "type": "text", "id": "said", "text": "Nothing said yet" } ] } }
```

![The Greeting window](../pictures/greeting.png)

The `stack` places its children one below another. No position or size is given for anything. Declaritive measures the words in the desktop's font and gives each control the size that the Style Guide specifies, so the window is correct in every theme, and it is laid out again if the user changes the font.

To make it easier to write a description in a program's own text, strings may be in single quotes as well as double, and `//` and `/* */` comments are allowed.

## The program

```python program greeter
import declaritive as ui

app = ui.App("Greeter")
win = app.window("""
{ 'type': 'window', 'id': 'greeting', 'title': 'Greeter',
  'body': { 'type': 'stack', 'children': [
    { 'type': 'input', 'id': 'name', 'label': 'Your name', 'value': 'World' },
    { 'type': 'button', 'id': 'greet', 'text': 'Greet', 'event': 'greet', 'default': true },
    { 'type': 'text', 'id': 'said', 'text': 'Nothing said yet' } ] } }
""")


@app.on("greet")
def greet(event):
    win["said"] = "Hello, " + win["name"]


app.run()
```

The steps are the same in every language:

1. Become a task. `App` does this here.
2. Make each window from its description.
3. Wait for events. `app.run()` does this, and calls the function that was supplied for each event's name.
4. In response to an event, read controls (`win["name"]`) and set them (`win["said"] = ...`).
5. End when the window is closed, or when the desktop asks.

The button is named `greet`, and so is its event. An event's name is the node's `event`. A menu item may have the same name, in which case one function handles both. A node with no `event` has its event named after what happened: `click`, `change` or `submit`.

`"default": true` makes Return press the button, and `"cancel": true` would make Escape press it.

## Python's other way

Python has a function for each type, which saves writing the JSON. This is the same window:

```python program greeter-nodes
import declaritive as ui

app = ui.App("Greeter")
win = app.window(
    ui.input(id="name", label="Your name", value="World"),
    ui.button(id="greet", text="Greet", event="greet", default=True),
    ui.text(id="said", text="Nothing said yet"),
    title="Greeter")


@app.on("greet")
def greet(event):
    win["said"] = "Hello, " + win["name"]


app.run()
```

A type with a hyphen is written with an underscore here, so `ui.rich_text` is `rich-text`. Several other languages have a similar facility. The programs in this book use whichever form is shorter.

## Reading and setting

Two calls do most of a program's work, whatever the control is:

- **Set** gives a property of a node a new value: `win.set("said", "text", "Hello")`.
- **Get** reads one: `win.get("name", "value")`.

Values are passed in both directions as text. A check box's `checked` is `1` or `0`. A list of rows is JSON. The short form `win["said"]` refers to the property `value`, which every control that holds a value has.

Declaritive redraws only what changed. If the change needs more room, such as a longer text, the window is laid out again.

With an id of `""`, Set and Get apply to the window itself: `win.set("", "title", "Greeter 2")`.

## A window in a file

The description does not have to be in the program. It can be kept in a file of layouts, of type Glazier (&A8B), from which the program loads it by name:

```python more
win = app.load("<Greeter$Dir>.Layout")
```

`!Glazier` creates and edits such files. See [Menus, save boxes and files](06-menus-save-boxes-and-files.md#windows-in-files) and [What !Glazier is](../glazier/01-what-glazier-is.md).

## When something is wrong

A description that cannot be shown is rejected when the window is created. The error reports what was wrong: the JSON cannot be parsed, two nodes have the same id, or a node has an unknown type. Setting a property that a control does not have is also rejected, and the error names the control. In Python these errors raise the exception `declaritive.Error`.

A property that a type does not recognise is ignored without an error when the window is created. If something you wrote has no effect, check its spelling first.

## See also

- [Arranging a window](02-arranging-a-window.md)
- [Events](04-events.md)
- [The calls in each language](../reference/01-the-calls-in-each-language.md)
