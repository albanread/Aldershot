# Bars, panes and splits

A document window has several things round its page: a toolbar along the top, tools at the left, the properties of the selected item at the right, and a line at the foot that shows where you are. In Declaritive each of these is a property of the window, and holds a node of any kind.

```json window sketch
{ "type": "window", "id": "sketch", "title": "Sketch", "width": 640, "height": 440,
  "toolbar": { "type": "toolbar", "children": [
    { "type": "tool-button", "id": "new", "sprite": "rs_new", "event": "new", "help": "This button starts a new sketch." },
    { "type": "tool-button", "id": "save", "sprite": "rs_save", "event": "save", "help": "This button saves the sketch." },
    { "type": "divider" },
    { "type": "tool-button", "id": "grid", "sprite": "rs_grid", "toggle": true, "event": "grid", "help": "This button shows the grid." },
    { "type": "spacer" },
    { "type": "tool-button", "id": "showprops", "sprite": "rs_props", "toggle": true, "pressed": true, "shows": "props" } ] },
  "left": { "type": "stack", "padding": 8, "children": [
    { "type": "tool-button", "id": "select", "sprite": "rs_select", "group": "tools", "pressed": true },
    { "type": "tool-button", "id": "pen", "sprite": "rs_pen", "group": "tools" },
    { "type": "tool-button", "id": "ellipse", "sprite": "rs_ellipse", "group": "tools" } ] },
  "right": { "type": "properties", "id": "props", "rows": [
    { "heading": "Line" },
    { "id": "width", "label": "Width", "value": "1" },
    { "id": "colour", "label": "Colour", "colour": "#1D4F9C" } ] },
  "bottom": { "type": "row", "padding": 8, "children": [ { "type": "text", "id": "where", "grow": 1, "text": "Nothing chosen" } ] },
  "body": { "type": "drawing", "id": "page", "grow": 1, "background": "#FFFFFF", "items": [
    { "id": "one", "kind": "oval", "x": 60, "y": 40, "w": 240, "h": 160, "fill": "#E0F0FF", "outline": "#1D4F9C", "thickness": 4 } ] } }
```

![A window with a toolbar, side panes and a foot](../pictures/sketch.png)

| Property of the window | Where it is |
|---|---|
| `toolbar` | inside the window, across its top. The body starts below it |
| `left`, `right` | against the window's sides, outside its frame |
| `bottom` | along the foot, outside its frame |

The panes follow the window wherever it is moved. Where the screen has no room for a side pane outside the window, the pane folds in over the window's work area. The nodes in a pane belong to the window, so the program refers to them by their ids like any other node, and their events carry the window's handle.

Hiding a pane's node (`hidden`) closes the pane, and showing it opens it again.

## Tool buttons

A `tool-button` is a picture in a button's border, 56 square.

| It has | And is |
|---|---|
| nothing more | a button: **click**, with its id as the value |
| `"toggle": true` | pressed in by one click and released by the next: **change**, `1` or `0` |
| `"group": NAME` | one of a group in which only one button is pressed in at a time: **change**, with the button's id as the value |
| `"shows": ID` with `toggle` | a button that shows and hides a node or a pane by itself |

Give each one a `help`, because a picture does not tell the user its name.

The `sprite` may be any sprite in the Wimp's pool. It can be one of the program's own, or one of a set that Declaritive provides for every program, whose names start with `rs_`. Among them are `rs_new`, `rs_save`, `rs_print`, `rs_cut`, `rs_copy`, `rs_paste`, `rs_undo`, `rs_redo`, `rs_delete`, `rs_zoomin`, `rs_zoomout`, `rs_grid`, `rs_rulers`, `rs_props`, `rs_info`, `rs_play`, and the tools `rs_select`, `rs_pen`, `rs_line`, `rs_rect`, `rs_ellipse`, `rs_text`, `rs_fill` and `rs_eraser`. `!Glazier` shows them all under "Choose a picture...".

In a toolbar, a `divider` is a gap between two groups of buttons.

## Panes the user makes wider

A side pane whose node has `"resizable": true` has edges that can be dragged, and the pointer changes over them. A `properties` pane at a window's side always has them. Dragging the outer edge extends the pane outwards. Dragging the inner edge takes room from the window, or returns it. A pane is never made so narrow that its contents do not fit.

As the edge moves, the program receives **change** events named `ID.width`, with the width as the value. A program that wants the pane to have the same width the next time saves the last of these values, and supplies it as the node's `width`:

```python program paned
import declaritive as ui

app = ui.App("Paned")
win = app.window(
    ui.text(id="said", text="Drag the edge between the pane and the window"),
    title="Paned", width=600, height=300,
    left=ui.stack(ui.text(text="Places"), ui.list_box(id="places", options=["Home", "Documents", "Work"]),
                  id="side", width=260, resizable=True))


@app.on("side.width")
def wider(event):
    win["said"] = "The pane is %s wide" % event.value


app.run()
```

The edges are the pane's margin, 12 wide. A pane that can be resized has a `padding` of at least 12 to allow for them, whatever its node specifies.

## A split

A `split` places its children side by side with a bar between each pair, which the user drags to give one child more room and the next less. It divides the window itself, whereas a side pane is outside the window.

```python program split
import declaritive as ui

app = ui.App("Mail")
win = app.window("""
{ 'type': 'window', 'id': 'mail', 'title': 'Mail', 'width': 900, 'height': 420, 'scrollbar': false,
  'body': { 'type': 'split', 'id': 'parts', 'event': 'parts', 'grow': 1, 'sizes': [260, 0], 'children': [
    { 'type': 'tree', 'id': 'folders', 'width': 200, 'header': false, 'rows': [
      { 'id': 'in', 'text': 'Inbox' }, { 'id': 'sent', 'text': 'Sent' } ] },
    { 'type': 'rich-text', 'id': 'message', 'width': 300, 'grow': 1, 'text': 'Choose a message' } ] } }
""")


@app.on("parts")
def moved(event):
    win["message"] = "The widths are " + event.value


app.run()
```

![A split, with its bar in the middle](../pictures/split.png)

| Property | Meaning |
|---|---|
| `sizes` | the children's widths, one for each. The child that grows takes the remaining room and its entry is ignored, so write 0 |
| `event` | the event sent when a bar is released |

The child with a `grow` (the last, if none has one) absorbs the change when the window is made wider or narrower. No child is made narrower than the width it requests, which is its `width`. A tree or a rich-text with no `width` requests a large one (640 for a rich-text), so give each a small one, as here, or the bar cannot move. The event's value is the widths as a JSON list, such as `[260,598]`, and its number is the bar's number, counted from 0. No event is sent while the bar is moving. You can Set and Get `sizes` at any time.

A split is horizontal only. There is not yet one that places one part above another. On RISC OS 5, where the same description can be used with Declaritive's module, the parts are laid out at their sizes and the bars do not move.

## Scroll bars

Every pane, tree, text and list has a scroll bar only while its contents are larger than the room it has. The two directions are treated separately. A bar appears and disappears as rows are set, as text is typed, and as a window or a pane changes size, and the rest is immediately laid out again to suit. Only the window's own bar is permanent, as [Arranging a window](02-arranging-a-window.md#the-windows-own-size) explains.

The wheel scrolls whatever the pointer is over, and Shift with the wheel scrolls sideways.

## See also

- [Properties panes](../controls/10-properties-panes.md)
- [Panes and bars in !Glazier](../glazier/03-arranging.md#bars-and-panes)
