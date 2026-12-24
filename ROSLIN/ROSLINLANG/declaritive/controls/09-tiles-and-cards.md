# Tiles and cards

Both arrange pictures and words in as many columns as fit the width, and rearrange them when the width changes. `tiles` is one control that contains many small items, each a picture with a name, and scrolls itself. `cards` is a container for a few large items, each with its own text and controls. The Toolbox has neither.

## Tiles

`!Launch` is built with this control.

```python program drawer
import declaritive as ui

app = ui.App("Drawer")
win = app.window("""
{ 'type': 'window', 'id': 'drawer', 'title': 'Drawer', 'width': 720, 'height': 420, 'scrollbar': false,
  'body': { 'type': 'stack', 'children': [
    { 'type': 'tiles', 'id': 'things', 'event': 'thing', 'grow': 1, 'columns': 3, 'visibleRows': 2,
      'tileWidth': 190, 'pictureSize': 68, 'drag': true, 'items': [
        { 'heading': 'Papers' },
        { 'id': 'letters', 'sprite': 'file_fff', 'text': 'Letters', 'help': 'Plain text' },
        { 'id': 'plans', 'sprite': 'file_aff', 'text': 'Plans' },
        { 'heading': 'The rest' },
        { 'id': 'photos', 'sprite': 'file_ff9', 'text': 'Photographs' },
        { 'id': 'old', 'sprite': 'directory', 'text': 'Old things' } ] },
    { 'type': 'text', 'id': 'said', 'text': 'Click on a thing, or use the arrow keys' } ] } }
""")


@app.on("thing")
def thing(event):
    if event.kind == "click":
        twice = event.number & 256
        win["said"] = ("%s is opened" if twice else "%s is chosen") % event.value


@app.on("thing.moved")
def moved(event):
    win["said"] = "%s goes to place %d" % (event.value, event.number)


app.run()
```

![Tiles in two groups](../pictures/drawer.png)

| Property | Default | Meaning |
|---|---|---|
| `items` | none | the tiles, in order |
| `tileWidth` | 190 | the minimum width of one. The columns share the space |
| `pictureSize` | 0 | the picture's longer side, in OS units. 0 means its own size |
| `noteLines` | 0 | how many lines of its `note` each tile shows. The picture is then at the left, with the name in bold beside it |
| `columns`, `visibleRows` | 4, 3 | the size that the control asks for |
| `drag` | false | tiles can be dragged |
| `scrolls` | false | when it is alone in a window's body, it scrolls with the window's own bar |

An item has an `id`, a `sprite`, a `text` and a `help`. With `noteLines` it can also have a `note`, a few words that are wrapped to the tile, and a `badge`, the name of a second sprite that is drawn small at the top right. `!Code`'s New from sample is an example, with a `tileWidth` of 720, a `pictureSize` of 96 and two lines. An item that is only `{"heading": "Papers"}` is a title that occupies a whole row.

| Event | Kind | When | Value and number |
|---|---|---|---|
| its own | click | a click, when the button is released, or Return | the id. The number is the button, with 256 added for the second click of a double click |
| its own | change | the arrow keys chose another tile | the id |
| `EVENT.moved` | change | a tile was dragged and released in the control | the id, and how many tiles would be before it |
| `EVENT.dropped` | change | it was released somewhere else | the id, and the window there. The position is in `x` and `y` |

The control moves nothing itself. A program that lets its user arrange the tiles sets `items` again in the new order. Set `value` chooses a tile and scrolls to it.

## Cards

```json window courses
{ "type": "window", "id": "courses", "title": "Courses", "width": 760, "height": 440,
  "body": { "type": "cards", "tileWidth": 320, "children": [
    { "type": "tile", "id": "basic", "sprite": "file_ffb", "title": "BBC BASIC", "event": "course",
      "text": "Six short lessons, from a first program to a game.", "children": [
        { "type": "badge", "id": "done", "text": "4 of 6 done" } ] },
    { "type": "tile", "id": "python", "sprite": "file_a73", "title": "Python", "event": "course", "checked": true,
      "text": "Windows, files and the network. You need to have written a program before.", "children": [
        { "type": "button", "id": "start", "text": "Start", "event": "start" } ] } ] } }
```

![Two cards, side by side](../pictures/courses.png)

`cards` has two properties of its own: `tileWidth`, the minimum width of one, and `gap` (16). Its children are `tile` nodes:

| Property of a tile | Meaning |
|---|---|
| `sprite` | the picture across its top |
| `title` | in the heading font |
| `text` | wrapped to the tile's width |
| `children` | other nodes, under the text |
| `value` | what a click sends. Without one it is the `id` |
| `checked` | it is shown as chosen |

A click anywhere on the tile, except on one of its children, sends a **click**. The next tile takes the place of a tile that is `hidden`. The row is as tall as its tallest tile.

The children may be any controls, including sliders, progress bars, lists and the picture widgets.

The cards are nodes of the window, so they are created once and scroll with it. Use `tiles` for a list that may be long or that changes.

## See also

- [Picture widgets](11-picture-widgets.md#a-choice-of-pictures), for a choice among large pictures
