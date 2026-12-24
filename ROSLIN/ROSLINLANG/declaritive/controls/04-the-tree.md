# The tree

A `tree` is a list whose rows may contain other rows, which a small triangle opens and closes. It may have columns. The user can choose one row or many, sort it, and drag rows to another position in it or to another tree. The Toolbox's Tree View has the rows, the icons and dragging out, but it has no columns, bars, sorting by a title, reordering, or rows that are supplied as they are needed.

## A list of things to do

```python program todo
import declaritive as ui

app = ui.App("To do")
win = app.window("""
{ 'type': 'window', 'id': 'todo', 'title': 'To do', 'width': 640, 'height': 420, 'scrollbar': false,
  'body': { 'type': 'stack', 'children': [
    { 'type': 'tree', 'id': 'tasks', 'event': 'tasks', 'grow': 1, 'width': 500, 'visibleRows': 6,
      'drag': true, 'reorder': true,
      'columns': [ { 'key': 'text', 'title': 'Task' },
                   { 'key': 'done', 'title': 'Done', 'width': 200, 'kind': 'bar' } ],
      'rows': [
        { 'id': 'home', 'text': 'Home', 'bold': true, 'open': true, 'children': [
          { 'id': 'gate', 'text': 'Mend the gate', 'done': 0.5 },
          { 'id': 'post', 'text': 'Post the letters', 'done': 1, 'colour': '#2F6B4F' } ] },
        { 'id': 'work', 'text': 'Work', 'bold': true, 'open': true, 'children': [
          { 'id': 'report', 'text': 'Write the report', 'done': 0 } ] } ] },
    { 'type': 'text', 'id': 'said', 'text': 'Double-click a task when it is done, or drag it' } ] } }
""")


@app.on("tasks")
def tasks(event):
    if event.kind == "click":
        win.set("tasks", "update", [{"id": event.value, "done": 1}])
    win["said"] = "%s: %s" % (event.kind, win.get("tasks", "cell:%s:text" % event.value))


@app.on("tasks.move")
def moved(event):
    win["said"] = event.value


app.run()
```

![A tree with a column of bars](../pictures/todo.png)

## The tree's properties

| Property | Default | Meaning |
|---|---|---|
| `rows` | none | the rows at the top, each with its `children` |
| `columns` | one, `text` | the columns, as below |
| `header` | true | the columns' titles are shown |
| `value` | none | the id of the row chosen initially |
| `multiple` | false | several rows may be chosen |
| `visibleRows` | 8 | how many rows high it asks to be |
| `rowHeight`, `indent` | 44, 32 | in OS units |
| `sort` | none | `{"column": KEY, "descending": false}` |
| `menu` | false | Menu over the tree sends an event instead of opening the window's menu |
| `drag` | false | chosen rows can be dragged |
| `reorder` | false | a drop on the tree itself moves them there |
| `into` | false | the middle of any row accepts a drop. Without it only a row with children does |
| `drop` | false | rows from another tree of the program may be dropped on it |

A column has a `key`, a `title`, a `width`, an `align`, and these:

- `"kind": "bar"` draws the cell, which is a number from 0 to 1, as a bar.
- `"sort": true` lets the user click its title to sort by it.

The first column is the tree itself, with the triangles and icons. A column without a `width` shares the space that the others leave.

| A row's member | Meaning |
|---|---|
| `id` | its name. No two rows may have the same name, and a row without one is omitted |
| a member for each column's `key` | the cell. With no `columns` it is `text` |
| `icon` | a sprite before the text |
| `children`, `open` | the rows it contains, and whether they are shown initially |
| `lazy` | it has children that the program supplies when it is opened |
| `bold`, `shaded`, `colour` | how its text looks, and its bar's colour |
| `sort` | `{KEY: NUMBER}`, the value that the column sorts by when the text is written for people, as `12 MB` is |
| `help` | the help for this row |

## Events

A tree whose `event` is `tasks` sends these events. With no `event` the names are the last words alone.

| Event | Kind | When | Value |
|---|---|---|---|
| `tasks` | change | another row is chosen | its id, or nothing |
| `tasks` | click | a row is activated, by a double click on one that has no children or by Return | its id |
| `tasks.open`, `tasks.close` | change | a row is opened or closed | its id |
| `tasks.lazy` | change | a `lazy` row is opened for the first time | its id |
| `tasks.sort` | change | a title is clicked | `KEY asc` or `KEY desc` |
| `tasks.menu` | click | Menu, if the tree has `menu`. The position is in `x` and `y` | the id, or nothing |
| `tasks.move` | change | rows were dragged and dropped on the tree | `IDS > TARGET WHERE` |
| `tasks.drop` | change | rows of another tree were dropped on it | `WINDOW:TREE IDS > TARGET WHERE` |

`WHERE` is `before`, `after` or `into`. If `gate` is dragged below `report`, the value is `gate > report after`. With `reorder` the tree has already moved the rows. Without it, the program decides what the drop means. Rows dropped on another application's window are saved to it as a text file, one row to a line.

All but the first two are [part events](../guide/04-events.md#events-about-part-of-a-control).

## Rows supplied when they are opened

A disc's directories, or a large object in a debugger, would take too long to list at the start. Give such a row `"lazy": true`. The program is asked once, when the user opens the row, and answers by setting `children:` and the row's id:

```python program places
import os
import declaritive as ui

app = ui.App("Places")


def rows(path):
    out = []
    for name in sorted(os.listdir(path)):
        whole = os.path.join(path, name)
        out.append({"id": whole, "text": name, "lazy": os.path.isdir(whole)})
    return out


top = os.path.expanduser("~")
win = app.window(ui.tree(id="files", event="files", rows=rows(top), header=False, grow=1, width=500, visibleRows=10),
                 title="Places", scrollbar=False)


@app.on("files.lazy")
def opened(event):
    win.set("files", "children:" + event.value, rows(event.value))


app.run()
```

## Changing it as the program runs

Set `rows` replaces every row. Rows that were open or chosen remain so, matched by their ids, and the tree keeps its scroll position. For a small change it is quicker to name the rows:

| Set | To |
|---|---|
| `update` | `[{"id": ID, "done": 1}]`: these members of these rows, and no others |
| `add`, `add:ID` | a row or a list of them, at the top level or in a row |
| `remove` | ids, one to a line. Their children are removed too |
| `children:ID` | all of a row's children |
| `open:ID` | `1` or `0` |
| `opened` | the ids of all the rows that are to be open |
| `value`, `selection` | the row, or rows, chosen. They are brought into view |
| `reveal` | a row to bring into view |
| `sort` | `KEY`, `KEY desc`, or nothing for the order given |

| Get | Returns |
|---|---|
| `value`, `selection` | the id chosen, or all of them, one to a line |
| `opened` | the ids of the open rows |
| `count`, `total` | how many rows are shown, and how many there are |
| `cell:ID:KEY` | a cell's text |
| `parent:ID`, `children:ID` | its parent's id, and its children's |

After a `tasks.move`, a program that keeps the order reads it back with `children:` and each row's id.

## Keys

The arrows move the choice, Right opens a row and Left closes it, Return activates a row, and letters typed quickly find a row by its first letters. Ctrl-A chooses all the rows if the tree allows several.

## See also

- [Lists and tables](03-lists-and-tables.md)
- [Links and models](../guide/05-links-and-models.md), because a tree's choice may be a model
