# A first window in !Glazier

This chapter builds a shopping list from scratch: a window, the program's files, and the few lines that make it work. It takes about a quarter of an hour. The program is in Python, but the window would be the same for any language.

When it is finished, an item typed in the field is added to the list when Return is pressed, and *Remove* removes the chosen item.

![The finished program](../pictures/shopping-made.png)

## A new window

1. Double-click `!Glazier`, then click SELECT on its icon on the icon bar. The window being made and the editor open.
2. At the top of the tree, in the middle of the editor, click `window1`. The properties on the right are now the window's.
3. Change **Name** to `shopping` and press Return. The program's files will have this name.
4. Change **Title** to `Shopping` and press Return. The window being made changes as you do so.

Ctrl-U clears a field, so that you can replace its contents. Ctrl-Z undoes any mistake, as far back as when the file was opened.

## A row with a field and a button

The window's body is a *stack*, in which the contents are placed one below another. The field and its button are to be side by side, so the first item in the stack is a *row*.

1. Click **Body** in the tree.
2. Double-click **Row** in the parts on the left. A double click adds a part to the chosen layout, and then chooses the new part.
3. Double-click **Field**. It is added to the row.
4. Double-click **Button**. It is placed after the field, in the same row.

Now set their properties. Click the field, in the window or in the tree, and set:

| Property | To |
|---|---|
| Name | `what` |
| Label | `Buy` |
| Takes spare room | ticked |

Then click the button, and set:

| Property | To |
|---|---|
| Name | `add` |
| Text | `Add` |
| Return presses it | ticked |

The **Name** is the name by which the program refers to a control. The **Handler**, lower down, is the procedure that the button will call, and it has taken the button's name automatically.

## A list

Drag **List** from the parts to the window, and drop it under the row. A bar shows where it will be placed.

![A list dragged to the window, with the bar that shows where it goes](../pictures/glazier-drag.png)

Set:

| Property | To |
|---|---|
| Name | `list` |
| Lines | `Bread, Milk` |
| Takes spare room | ticked |

The two lines are there so that you can see and try the list. The program will remove them when it starts.

Now drag **Button** to the window, under the list, and set:

| Property | To |
|---|---|
| Name | `remove` |
| Text | `Remove` |
| Across | Right |

Make the window larger and smaller. The field and the list take up the spare room, because they were set to, and the buttons stay at the right.

## A button that can be used only when it should be

*Remove* has no meaning until a line of the list is chosen. A *link* expresses this, with no code in the program. The link starts from a *model*, which is a named value:

1. Click the list. At **Shares its value as**, choose **A new model**. `!Glazier` names it `list_value`. Its value is the chosen line, and it is empty while no line is chosen.
2. Click the *Remove* button.
3. Click **New link**, at the end of its properties.

Nothing more is needed, because a link made from a button is assumed to control whether it can be used, and the window has only one model. The properties shown are now the link's. The first line describes it: *remove can be used while list_value is not empty*.

![The link, in the tree and in words](../pictures/glazier-link.png)

## Trying it

Press F3. Type a name for the file, `Layout`, and drag the icon to a directory of its own, such as a new `Shopping` in Home.

Click the green arrow on the toolbar, or press F5. The window is now live, and a second window lists what you do and which handler each action calls. *Remove* is shaded. Click `Bread`, and *Remove* becomes available. Press it.

![Trying the window: the list says that Remove was clicked, and calls remove](../pictures/glazier-try.png)

Nothing is removed, because there is no program yet. Click the arrow again to return to making the window.

The saved file is the window in Declaritive's JSON. You do not need to read it, but this is what it contains:

```json window shopping
{
  "type": "window", "id": "shopping", "title": "Shopping", "width": 600, "height": 400,
  "body": { "type": "stack", "children": [ { "type": "row", "children": [ { "type": "input", "id": "what", "label": "Buy", "grow": 1 }, { "type": "button", "id": "add", "text": "Add", "event": "add", "default": true } ] }, { "type": "list-box", "id": "list", "options": ["Bread", "Milk"], "grow": 1, "model": "list_value" }, { "type": "button", "id": "remove", "text": "Remove", "event": "remove", "align": "end" } ] },
  "models": { "list_value": "" },
  "links": [ { "when": "@list_value", "set": "remove.enabled", "to": { "": "0", "*": "1" } } ]
}
```

## The program's files

Press MENU over the editor and choose **Make files for**, then **Python**. The line at the foot shows `Made shopping_layout.py and shopping.py`, and the files are beside the layout. `shopping_layout.py` loads the window. Do not edit it, because it is written again each time. `shopping.py` is yours:

```python more
# Shopping
import declaritive
from shopping_layout import ShoppingLayout


class Shopping(ShoppingLayout):
    """What the window's events do"""

    def add(self, event):
        pass

    def remove(self, event):
        pass


app = declaritive.App("Shopping")
shopping = Shopping(app)
app.run()
```

Each button has a handler, which does nothing so far. Complete the handlers in `!Code` or any editor:

```python made shopping
# Shopping
import declaritive
from shopping_layout import ShoppingLayout

wanted = []


class Shopping(ShoppingLayout):
    """What the window's events do"""

    def add(self, event):
        if self["what"]:
            wanted.append(self["what"])
        self["what"] = ""
        self.show()

    def remove(self, event):
        wanted.remove(self["list"])
        self.show()

    def show(self):
        self.window.set("list", "options", wanted)
        self["list"] = ""


app = declaritive.App("Shopping")
shopping = Shopping(app)
shopping.show()
app.run()
```

`self["what"]` is the contents of the field, and setting it changes the field. `self.window` is the window itself, with the calls that [The calls in each language](../reference/01-the-calls-in-each-language.md) lists. `show` updates the list after each change, and leaves nothing chosen. The model follows, and so *Remove* is shaded again without any action by the program.

Save the file and double-click it. The shopping list works.

## Going on

Change the window as you like, because the program does not need to know. Add a heading, move *Remove* beside *Add*, or give the window a toolbar. Save, and start the program again.

If you add a button, choose **Make files for** again, or click the last picture but one on the toolbar, which creates the files in the same language as before. `!Glazier` asks first, and then adds an empty handler to `shopping.py`. Everything that you wrote there is kept.

## See also

- [Arranging, in !Glazier](03-arranging.md)
- [Trying a window, and the proof sheet](05-trying-and-the-proof-sheet.md)
- [The program's files](06-the-programs-files.md), for the same in the other languages
