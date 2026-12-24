# Drawings

A `drawing` contains items: lines, boxes, ovals, polygons, text and sprites. Each item is an object with a name. It can be clicked, dragged, moved and recoloured, and Declaritive redraws only the parts that changed. A drawing suits a plan, a board game, a diagram or a map. The Toolbox has no such gadget, so a Toolbox program draws its own picture and works out for itself what was clicked.

```python program board
import declaritive as ui

app = ui.App("Board")
win = app.window("""
{ 'type': 'window', 'id': 'board', 'title': 'Board', 'resizable': false,
  'body': { 'type': 'stack', 'children': [
    { 'type': 'drawing', 'id': 'plan', 'event': 'plan', 'width': 600, 'height': 340, 'background': '#FFFFFF',
      'actions': { 'piece': { 'drag': true, 'help': 'Drag this piece to a place' } },
      'items': [
        { 'id': 'room', 'kind': 'rect', 'x': 40, 'y': 40, 'w': 520, 'h': 260, 'outline': '#000000', 'thickness': 6 },
        { 'id': 'door', 'kind': 'line', 'points': [300, 300, 360, 250], 'outline': '#8A3B12', 'thickness': 4 },
        { 'id': 'table', 'kind': 'oval', 'x': 220, 'y': 110, 'w': 160, 'h': 100, 'fill': '#E8D5B0', 'outline': '#8A3B12', 'tags': ['piece'] },
        { 'id': 'sofa', 'kind': 'rect', 'x': 70, 'y': 70, 'w': 90, 'h': 180, 'fill': '#3D5A80', 'tags': ['piece'] },
        { 'id': 'name', 'kind': 'text', 'x': 420, 'y': 60, 'text': 'Hall', 'size': 16, 'bold': true } ] },
    { 'type': 'text', 'id': 'said', 'text': 'Drag the table or the sofa' } ] } }
""")


@app.on("plan")
def clicked(event):
    win.set("plan", "item:piece", {"thickness": 2, "outline": "#8A3B12"})
    if event.value in ("table", "sofa"):
        win.set("plan", "item:" + event.value, {"thickness": 8, "outline": "#CC0000"})
    win["said"] = "A click on %s at %d,%d" % (event.value or "nothing", event.x, event.y)


@app.on("plan.moved")
def moved(event):
    name, right, down = event.value.split()
    win["said"] = "The %s went %s across and %s down" % (name, right, down)


app.run()
```

![A drawing with two pieces that are dragged](../pictures/board.png)

Positions are in OS units from the drawing's top left corner, increasing down the page. Items are drawn in the order of the list, so the last is on top.

## The drawing's properties

| Property | Default | Meaning |
|---|---|---|
| `items` | none | the items |
| `width`, `height` | 640, 400 | its size |
| `extent` | its size | `[WIDTH, HEIGHT]` of the whole drawing. If that is larger, it scrolls in both directions |
| `background` | white | a colour |
| `actions` | none | what each tag does, as below |

## Items

| `kind` | Its own members |
|---|---|
| `line` | `points`: `[x, y, x, y, ...]` |
| `rect`, `oval` | `x`, `y`, `w`, `h` |
| `polygon` | `points`, with the last joined to the first |
| `text` | `x`, `y`, `text`, `font`, `size`, `bold`, `italic`, `colour`, and `anchor`: `topleft`, `centre` or `topright` |
| `sprite` | `x`, `y` and `sprite`, the name of one in the Wimp's pool |

All may have `fill`, `outline`, `thickness`, `hidden`, `event`, `drag`, `help` and `tags`. With no `fill` an item is an outline, and only the outline can be clicked.

Each item has a unique `id`.

## Tags and actions

A *tag* is a name that several items share. Wherever the program names an item it may name a tag instead, which then means every item that has the tag. `all` means every item. In the example, `item:piece` removes the marks from both pieces.

`actions` sets what the items with a tag do: `event`, `drag` and `help`. An item's own settings take precedence over its tags'.

## Events

| Event | Kind | When | Value |
|---|---|---|---|
| the item's `event`, or else the drawing's | click | a click on an item, or on none | the item's id, or nothing |
| the same with `.moved` | change | an item was dragged and released | `ID ACROSS DOWN` |

A click is tested against the item's shape and not its box, so the corner of an oval's box is not part of the oval. The position is in `x` and `y`, and the number is the mouse button, 4 for SELECT and 1 for ADJUST.

An item that is dragged has already been moved when the event arrives. The program may move it back, or snap it to the nearest square with `moveto`.

## Changing it as the program runs

| Set | To |
|---|---|
| `add` | an item, or a list of them, added on top |
| `remove` | ids or tags, one to a line |
| `item:ID` | some of its members, such as `{"fill": "#FF0000"}` |
| `move` | `ID ACROSS DOWN`, by that amount |
| `moveto` | `ID X Y`, to that position |
| `coords:ID` | its points, or `X Y W H` |
| `raise`, `lower` | `ID`, to the top or the bottom, or `ID OTHER`, immediately above or below that one |
| `tag`, `untag` | `TAG ID` |
| `scroll` | `X Y` |

| Get | Returns |
|---|---|
| `items`, `item:ID` | the items, or one, as JSON |
| `find:TAG` | the ids that have a tag, one to a line |
| `at:X:Y` | the top item at a position |
| `bbox:ID` | the box around an item, or around all that have a tag, as `X Y W H` |
| `count` | how many items there are |

Press with an id clicks the item, and `drag ID ACROSS DOWN` drags it.

A drawing has straight lines only, and nothing in it can be rotated or joined to another item. `!Draft` and `!Trace` make real drawings. For a picture that changes many times a second use a [surface](08-canvases-and-surfaces.md).

## See also

- [Canvases and surfaces](08-canvases-and-surfaces.md)
- [Links and models](../guide/05-links-and-models.md), for changing a drawing's items with no code, as a link can set `plan.item:table`
