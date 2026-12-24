# Menus, links and models

## A menu

Click the window, at the top of the tree, and tick **A menu**. The menu starts with one item, which is chosen.

![A window's menu in the tree, and an item's properties](../pictures/glazier-menu.png)

| An item's property | What it is |
|---|---|
| Name | The item's `id`. A link and the program refer to it by this |
| Text | What the menu shows |
| Key | A key shown at the item's right, such as `^K` or `F3`. The menu only shows the key. The program carries out the key's action when it receives a key event |
| Ticked at first, Can be chosen | Its state when the window opens |
| Opens the window | The `id` of a window that the item leads to, such as a save box |
| Handler | The procedure that it calls. Give a button the same handler and both do the same thing |

The buttons below add a new item, a line across the menu, and a submenu. Drag an item in the tree to move it.

## An icon on the icon bar

Tick **An icon on the icon bar**, which is also one of the window's properties. The icon has a picture, optional text under it, a handler for a click, and its own menu containing Quit. For an application that opens its window only when the icon is clicked, also untick the window's **Opens at once**.

## A link

A link changes one control when another changes, with no code in the program. [Links and models](../guide/05-links-and-models.md) describes everything that links can do. In `!Glazier`:

1. Choose the control that the link is *from*, or a button that it is to act on.
2. Click **New link**, at the end of its properties.
3. Set when the link applies, and what it then does. The first line of the properties states the whole link in words as you work.

| Heading | Property | Choices |
|---|---|---|
| When | This | Any control with a name, or a model |
| | Does this | Changes its value; Is clicked; Can be used, or not; Is hidden or shown |
| | Only if it | Always; Is this; Is not this |
| Then | Do this | Set something; Press something; Tell the program |
| | Of this | The control to set, or the window |
| | Set its | Value; Can be used; Hidden; Label; Least; Most; Choices |
| | To | The same value; The opposite; These words; One for each value |

For *Can be used* and *Hidden*, **To** is a yes or no instead: *Yes while it is on*, *Yes while it is off*, *Yes unless it is empty*, *Yes while it is empty*, *Yes*, *No*, or *One for each value*.

With *These words*, `{}` in the words stands for the value, so `{}%` gives `40%`. With *One for each value* there is a table of values, and `*` stands for all values that are not in it.

Some links that are often wanted:

| To have | When | Then |
|---|---|---|
| A field used only while an option is on | the option changes its value | set the field's Can be used, *Yes while it is on* |
| A slider's value shown beside it | the slider changes its value | set the text's Value, to *These words*: `{}%` |
| OK used only when a name is typed | a model that the field shares | set OK's Can be used, *Yes unless it is empty* |

A link appears in the tree under *Links*, and in the properties of both items that it joins. Click **Change** there to go to it. If you rename a control, the links to it follow.

## A model

A model is a named value. Every control that shares it shows the same value, and the program can read and set it by name.

Set **Shares its value as** to *A new model* in one control's properties, and choose the model by name in the others'. The model appears in the tree under *Models*, where you can give it a better name and its **Value at first**.

When a link must be correct from the start, make it depend on a model and not on the control itself. A link from a model is followed when the window opens, whereas a link from a control waits for the user.

| Control | What its model holds |
|---|---|
| Field, number, slider, choice, radio buttons | the value |
| Option | `1` or `0` |
| List | the line chosen, or nothing |
| Table, tree | the id of the chosen row, or nothing. For a row with no id of its own, its number, counted from 0 |

## See also

- [Links and models](../guide/05-links-and-models.md)
- [Menus, save boxes and files](../guide/06-menus-save-boxes-and-files.md)
