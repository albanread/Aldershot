# Lists and tables

A `list-box` shows one item to a line, and a `table` shows several details of each item, in columns with titles. Both scroll themselves, and one row is chosen. The Toolbox's Scroll List corresponds to the first, and the Toolbox has no equivalent of the second.

## A list

```json part
{ "type": "list-box", "id": "fonts", "label": "Fonts", "value": "Trinity.Medium", "rows": 4, "options": [
  { "value": "Homerton.Medium", "text": "Homerton", "font": "Homerton.Medium" },
  { "value": "Trinity.Medium", "text": "Trinity", "font": "Trinity.Medium" },
  { "value": "Corpus.Medium", "text": "Corpus", "font": "Corpus.Medium" } ] }
```

| Property | Meaning |
|---|---|
| `options` | the rows, as strings or as objects with a `value`, a `text` and, if the row is to be drawn in its own font, a `font` |
| `value` | the row that is chosen |
| `rows` | how many rows high it is (5) |

A click on a row sends a **change**, with the row's value, and its position as the number, counted from 0. The second click of a double click sends a **click** instead, with the same value and number. Both have the list's `event` as their name, so test the kind if the two are to do different things.

Set `options` replaces the list's rows, given as text with one to a line. Set `value` or `selected` (a position) chooses a row and scrolls to it. Get `count` returns the number of rows, and `option:2` returns the text of the third.

## A table

```python program stock
import declaritive as ui

app = ui.App("Stock")
win = app.window("""
{ 'type': 'window', 'id': 'stock', 'title': 'Stock', 'width': 760,
  'body': { 'type': 'stack', 'children': [
    { 'type': 'table', 'id': 'items', 'event': 'item', 'visibleRows': 5, 'grow': 1,
      'columns': [ { 'key': 'name', 'title': 'What', 'grow': 1 },
                   { 'key': 'where', 'title': 'Where', 'width': 180 },
                   { 'key': 'left', 'title': 'Left', 'width': 100, 'align': 'end' } ] },
    { 'type': 'row', 'children': [
      { 'type': 'text', 'id': 'said', 'text': 'Choose a row', 'grow': 1 },
      { 'type': 'button', 'id': 'take', 'text': 'Take one', 'enabled': false } ] } ] } }
""")

stock = {"a1": ("Screws, 25 mm", "Drawer 4", 140), "a2": ("Brass hinges", "Shelf 2", 12),
         "a3": ("Wood glue", "Shelf 1", 3)}


def show():
    win.set("items", "rows", [{"id": id, "name": name, "where": where, "left": str(left)}
                              for id, (name, where, left) in stock.items()])


def say():
    name, where, left = stock[win["items"]]
    win["said"] = "%s: %d left" % (name, left)
    win.set("take", "enabled", left > 0)


@app.on("item")
def item(event):
    say()


@app.on("click")
def take(event):
    name, where, left = stock[win["items"]]
    stock[win["items"]] = (name, where, left - 1)
    show()
    say()


show()
app.run()
```

![A table with three columns](../pictures/stock.png)

| Property | Meaning |
|---|---|
| `columns` | a list of columns |
| `rows` | a list of rows. Each has an `id`, and a member for each column's `key` |
| `value` | the id of the row that is chosen |
| `visibleRows` | how many rows high it is. (`rows` is its contents) |

| A column's key | Meaning |
|---|---|
| `key` | which member of each row it shows |
| `title` | the words at its top |
| `width` | its width. Without one it is as wide as its widest cell |
| `grow` | its share of the remaining space. If no column has one, the last takes it all |
| `align` | `start`, `centre` or `end`, for the title and the cells |

A cell that does not fit its column ends in `...`, and its help shows the whole text.

A click on a row sends a **change** with the row's `id`, and the second click of a double click sends a **click**, as in a list. Setting `rows` again keeps the choice if that row is still present. Get `cell:2,0` returns the text in the third row's first column.

A table's titles cannot be pressed, and it does not sort. For a list that the user sorts, for bars in a column, for several rows chosen at once, or for rows that contain others, use a [tree](04-the-tree.md). A tree with no children looks like a table.

## See also

- [The tree](04-the-tree.md)
- [Tiles and cards](09-tiles-and-cards.md), for items that each have a picture
