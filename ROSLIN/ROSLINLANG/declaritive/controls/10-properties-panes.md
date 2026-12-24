# Properties panes

A `properties` node is a pane of rows that shows what the user has chosen and lets them change it, with rows for its name, its size and its colour, and buttons for the actions available. It is usually a window's `right`. In the Toolbox the equivalent is a window full of separate gadgets.

```python program shapes
import json
import declaritive as ui

app = ui.App("Shapes")
win = app.window("""
{ 'type': 'window', 'id': 'shapes', 'title': 'Shapes', 'width': 560, 'height': 400, 'scrollbar': false,
  'right': { 'type': 'properties', 'id': 'props', 'rows': [] },
  'body': { 'type': 'drawing', 'id': 'page', 'event': 'page', 'grow': 1, 'width': 400, 'height': 300, 'background': '#FFFFFF', 'items': [
    { 'id': 'box', 'kind': 'rect', 'x': 60, 'y': 50, 'w': 180, 'h': 120, 'fill': '#E0F0FF', 'outline': '#000000', 'thickness': 4, 'drag': true },
    { 'id': 'disc', 'kind': 'oval', 'x': 280, 'y': 140, 'w': 140, 'h': 140, 'fill': '#FFCC66', 'outline': '#000000', 'thickness': 4, 'drag': true } ] } }
""")
chosen = "box"


def show():
    item = json.loads(win.get("page", "item:" + chosen))
    win.set("props", "rows", [
        {"heading": chosen.capitalize()},
        {"label": "Size", "text": "%d by %d" % (item["w"], item["h"])},
        {"id": "line", "label": "Line", "value": str(item["thickness"])},
        {"id": "fill", "label": "Fill", "colour": item["fill"]},
        {"id": "seen", "label": "Has a line", "checked": "outline" in item},
        {"divider": True},
        {"id": "raise", "button": "To front"}])


@app.on("page")
def page(event):
    global chosen
    if event.value:
        chosen = event.value
        show()


@app.on("*")
def changed(event):
    if event.id == "line" and event.value.isdigit():
        win.set("page", "item:" + chosen, {"thickness": int(event.value)})
    elif event.id == "fill":
        win.set("page", "item:" + chosen, {"fill": event.value})
    elif event.id == "seen":
        win.set("page", "item:" + chosen, {"outline": "#000000" if event.value == "1" else ""})
    elif event.id == "raise":
        win.set("page", "raise", chosen)


show()
app.run()
```

![A drawing with a properties pane beside it](../pictures/shapes.png)

## Rows

The members of a row determine its kind:

| A row with | Is | Its event |
|---|---|---|
| `heading` | a grey band with a title | |
| `label` and `text` | a displayed value | |
| `label` and `value` | a field | **submit**, at Return |
| `label`, `options` and `value` | a choice from a menu | **change** |
| `label` and `checked` | an option button | **change** |
| `label` and `colour` | a colour, with the ColourPicker | **change** |
| `button` | a button. Buttons next to each other share a line | **click** |
| `divider` | a line across | |
| `type` | any node, as elsewhere in a window | its own |

A row's `id` is the name of its event. A row may be `disabled`.

A button row may have a `sprite`, and then shows that picture alone. Give it a `help` that states its name.

Declaritive's own nodes, such as a `slider`, may be placed in a row by their `type`. The [picture widgets](11-picture-widgets.md), the tree, the rich text and the drawing may not.

## Setting the rows

The program sets the whole of `rows` each time that something else is chosen or the values shown have changed. If the new rows are of the same kinds with the same ids, Declaritive only inserts the new values. Nothing flickers, and a field that the user is typing in is left alone. Otherwise it rebuilds the pane.

`"columns": "shared"` on the pane lines up the controls from its top to its foot. Without it, each group between two headings has its own column.

## Its width

A pane with no `width` has a width that suits the desktop's font. The user can drag its edges, and the event `ID.width` tells the program the new width, as in [Bars, panes and splits](../guide/03-bars-panes-and-splits.md#panes-the-user-makes-wider). When its rows are taller than the window the pane has a scroll bar.

`"hidden": true` removes the pane. A tool button with `"shows": "props"` lets the user do so.

## See also

- [Drawings](07-drawings.md)
