# Links and models

In many windows one control depends on another. A slider is shaded while its option is off, a number beside the slider shows its position, and two pages show the same choice. A program can do this work in its handlers, with an event and a Set for each. With links and models, the window's description states the dependency and the program has nothing to do.

## A link

Each link is one line of the window's `links`, and has the form: when this changes, set that.

```json window sound
{ "type": "window", "id": "sound", "title": "Sound", "resizable": false,
  "links": [
    { "when": "soundon", "set": "volume.enabled" },
    { "when": "volume", "set": "shows.text", "to": "{}%" },
    { "when": "kind", "set": "what.text", "to": { "beep": "A plain beep", "bell": "A small bell", "*": "No sound" } },
    { "when": "reset!click", "press": "quiet" } ],
  "body": { "type": "form", "children": [
    { "type": "checkbox", "id": "soundon", "text": "Sound", "checked": true },
    { "type": "row", "label": "Volume", "children": [
      { "type": "slider", "id": "volume", "value": 40, "grow": 1 },
      { "type": "text", "id": "shows", "text": "40%", "width": 80 } ] },
    { "type": "select", "id": "kind", "label": "Error sound", "value": "beep", "options": [
      { "value": "beep", "text": "Beep" }, { "value": "bell", "text": "Bell" }, { "value": "none", "text": "None" } ] },
    { "type": "text", "id": "what", "text": "A plain beep", "span": true },
    { "type": "row", "children": [
      { "type": "spacer" }, { "type": "button", "id": "quiet", "text": "Quiet", "event": "quiet" },
      { "type": "button", "id": "reset", "text": "Reset" } ] } ] } }
```

![A window whose links do the work](../pictures/sound.png)

The four links state that the slider can be used while the option is on, that the text beside it shows its value with a `%`, that the line under the choice explains it, and that Reset does what Quiet does.

### What a link may say

| Key | Meaning |
|---|---|
| `when` | what is watched: a node's id (its value), `ID.PROPERTY`, `ID!EVENT` for something that happens, such as `reset!click`, or `@MODEL` |
| `is`, `isnot` | the link applies only when the new value is this, or is not this |
| `set` | what is set: an id (its value), `ID.PROPERTY`, `.title` for the window's own title, or `WINDOW:ID.PROPERTY` in another of the program's windows |
| `press` | a node to press, instead of `set` |
| `report` | the name of an event to send to the program, instead of `set`. It is a click event |
| `to` | the value to set, from the table below. Without it, the watched value itself is used |
| `quiet` | `true` means that the program receives no event for the change that the link made |
| `help` | a note of its purpose, shown where links are listed |

| `to` | Gives |
|---|---|
| nothing | the value |
| `"!"` | its opposite, for a value that is `1` or `0` |
| `"Volume {}"` | the text, with the value in place of `{}` |
| `{ "a": "First", "*": "Other" }` | the entry for the value, and `*` for any other |
| any other text | that text |

A link follows a change however it is made: by the user, by the program's Set, by a script, or by another link. A Set to the existing value does not count as a change. In one chain each link is used at most once, so two sliders may each set the other.

A link from a control waits for the first change, so give each control the state that it should have when the window opens, such as `"text": "40%"` above. A link from a [model](#a-model) that sets something is followed once when the window is created, and so it holds from the start.

### The program's side

When a link changes a control, the program receives the change event that the user's action would have caused, after the event that started it, with `linked` set. A program that saves choices as they change needs no special case for this. A program that must distinguish the two checks `event.linked`.

## A model

A model is a named value that belongs to the window. Every control that has `"model": NAME` shows that value, and changes it. If the same choice appears on two pages, or a list and a menu's dialogue show the same thing, a model ties them together:

```python program units
import declaritive as ui

app = ui.App("Units")
win = app.window("""
{ 'type': 'window', 'id': 'units', 'title': 'Units', 'resizable': false,
  'models': { 'unit': 'km' },
  'links': [ { 'when': '@unit', 'set': 'shown.text', 'to': { 'km': 'Distances are in kilometres', 'mi': 'Distances are in miles' } } ],
  'body': { 'type': 'stack', 'children': [
    { 'type': 'select', 'id': 'choice', 'label': 'Units', 'model': 'unit',
      'options': [ { 'value': 'km', 'text': 'Kilometres' }, { 'value': 'mi', 'text': 'Miles' } ] },
    { 'type': 'radio-group', 'id': 'buttons', 'model': 'unit', 'orientation': 'horizontal',
      'options': [ { 'value': 'km', 'text': 'Kilometres' }, { 'value': 'mi', 'text': 'Miles' } ] },
    { 'type': 'text', 'id': 'shown', 'text': 'Distances are in kilometres' } ] } }
""")


@app.on("unit")
def unit(event):
    print("The unit is now", event.value)


app.run()
```

![Two controls with one model](../pictures/units.png)

- `models` gives each model its initial value. A control that names a model that does not exist is rejected.
- The program receives one **model** event for a change, with the model's name as both its name and its id. The controls send no change events themselves.
- The program reads the model with `win.model("unit")` and sets it with `win.model_set("unit", "mi")`. All the controls follow.
- A link watches a model as `@unit`.
- A model whose name starts with `task.` is shared by all the program's windows. Its initial value is taken from the first window to declare it.

A model's value is always the value of the controls tied to it. For a rich text that is the whole of its text, and for a tree it is the id of the selected row, or the ids, one to a line, if several rows can be selected.

## When to use which

Use a link when one control's state follows from another's. Use a model when two things show one value. Use the program for anything that has to be calculated, or that comes from outside the window. A link cannot do arithmetic, and a chain of more than eight links is stopped and reported.

In `!Glazier` a link is made in words, by choosing from menus. See [Menus, links and models](../glazier/04-menus-links-and-models.md).

On RISC OS 5 the module reads and checks links and models, but does not yet carry them out. A program that is also meant to run there therefore needs handlers to do the same work.

## See also

- [Events](04-events.md)
- [The calls in each language](../reference/01-the-calls-in-each-language.md), for the calls that read and set a model
