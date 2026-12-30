# Controls

Controls are created in a window's `Build`, from the top down. Those that a program writes to or reads are kept in fields of the window.

## Where they go

Controls are placed one below another unless stated otherwise. Each of these contains the controls up to its `End`.

| | |
|---|---|
| `Row` | beside each other |
| `Column` | one below another, inside a Row |
| `Form` | one below another, with the labels in a separate column |
| `Grid(columns)` | in that many columns |
| `Group(title)` | in a frame with a title |
| `Pages`, and in it `Page(title)` | one page at a time, with a tab for each. Each `Page` has an `End`, and so has `Pages` |
| `PagesOf()` | the same, and returns a Choice that selects the page shown |
| `Toolbar` | along the top of the window |
| `LeftPane`, `RightPane`, `Foot` | outside the window, at its sides and foot, and they move with it. If the screen has no room there, they overlap the window's edge. For something at the side inside the window, use a Row or a Split |
| `Split(id, sizes)` | beside each other, with a bar between each two that the user drags. `sizes` is the width of each part in OS units, and 0 for the one that takes what is left, as in `w.Split("main", "[340, 0, 540]")`. The window opens next time with the widths that the user left |
| `Part(id)` | one below another, as a part of a Split with a name, which `ShowPane` shows and hides |

`Space` is a gap that grows, so that whatever follows it in a Row is at the far end. `Divider` is a gap or a line.

## Text to be read

| | |
|---|---|
| `Words(text)` | words that never change |
| `Heading(text)` | larger words |
| `Label(text)` | returns a `Label`, which the program can change |

`Label` has `Put(s)`, `PutInt(n)` and `PutReal(x, places)`.

## Buttons

| | |
|---|---|
| `Button(text, command)` | sends the command when it is pressed |
| `DefaultButton(text, command)` | the same, and Return also presses it |
| `Tool(sprite, help, command)` | with a picture, for a toolbar, such as `"rs_new"`, `"rs_save"`, `"rs_undo"` |

## What the user sets

| In `Build` | Returns | |
|---|---|---|
| `Field(label, width)` | `Field` | about `width` characters are visible in it |
| `Option(text, on)` | `Option` | on or off |
| `Choice(label, options)` | `Choice` | one of several, in a pop-up menu, as in `"Small\|Medium\|Large"`. The first is chosen initially |
| `Radio(label, options)` | `Choice` | the same, with a button for each |
| `List(label, options)` | `Choice` | the same, in a list, where none is chosen at first |
| `Slider(label, least, most, value)` | `Slider` | a number that the user drags |
| `Number(label, least, most, value)` | `Slider` | a number in a field, with arrows |
| `Progress(least, most, value)` | `Slider` | a bar that the program moves |

| | |
|---|---|
| `Field` | `Put(s)`, `Get(s)`, `PutInt(n)`, `GetInt(n, ok)`, `PutReal(x, places)`, `GetReal(x, ok)`, and `Focus`, which gives it the caret |
| `Option` | `Put(on)`, `On()` |
| `Choice` | `Put(s)`, `Get(s)`, `Index()` from 0, or -1 for none, and `SetOptions(options)` |
| `Slider` | `Put(n)`, `Value()`, which is never outside its limits |

Text returned by `Get` is truncated if it is longer than the array that receives it. `GetInt` and `GetReal` report in `ok` whether there is a number.

## Table

`Table("Name|Size", rows)` has a column for each title, and shows that many rows. Rows and columns are numbered from 0.

| | |
|---|---|
| `Rows()` | the number of rows |
| `Add()` | adds a row at the end, and returns its number |
| `Delete(row)`, `Swap(a, b)`, `Clear` | |
| `Put(row, column, s)`, `PutInt`, `PutReal(row, column, x, places)` | |
| `Get(row, column, s)`, `Int(row, column)`, `Real(row, column)` | |
| `Chosen()` | the row that is chosen, or -1 |
| `Choose(row)` | |
| `SetTitles("Name\|Size")` | sets other titles for the same columns |

A column is as wide as the widest text in it, and a wide column makes the window wider. Double-clicking on a row calls the window's `Activated`.

## Tree

`Tree(rows)` has rows nested within other rows. Each has a name, which the user does not see, and a text.

| | |
|---|---|
| `Add(parent, name, text, icon)` | adds a row inside the row `parent`, or `""` for none. `icon` is a sprite, or `""` |
| `PutText(name, text)`, `Delete(name)` | |
| `ClearUnder(name)`, `Clear` | remove what is in a row, and everything |
| `Open(name, on)` | shows or hides what is in it |
| `Choose(name)`, `Get(name)` | the row that is chosen, or `""` |

## Tiles

`Tiles(width, picture, columns, rows)` has buttons with a picture and a name, as many in each row as will fit. Each is at least `width` wide. Its picture has the size `picture`, or its natural size with 0, and there is room for that many columns and rows. Tiles are for choosing among many things that each have a picture.

| | |
|---|---|
| `Clear` | removes them all, to start again |
| `Add(name, picture, words, help)` | adds one. `name` is your own, `picture` is a sprite, `words` is the text under it, and `help` is what `!Help` shows |
| `Heading(words)` | a line of words across, before the next tile |
| `Get(name)`, `Choose(name)` | the tile that was clicked last, or that the arrow keys have reached |
| `Focus` | gives them the caret, so that the arrow keys choose one and Return acts as a click |

A click calls the window's `Picked(g, name, button)`. `button` is `Wimp.select` or `Wimp.adjust`, with `Wimp.double` added for the second click of a double click. The user can drag a tile, but nothing is moved until the program moves it. `Shifted(g, name, before)` is called for another position among the tiles, with the number that would be before it, and `Carried(g, name, x, y, window)` is called for a position outside them. `Edited(g)` is called when the arrow keys reach another tile.

If they have an `event` in their layout, such as `"run"`, the commands `run`, `run.moved` and `run.dropped` are sent to `Do` after that. `Get` then returns the tile concerned, and `button`, `before`, `x`, `y` and `window` of the Tiles hold the rest.

## Tabs

`Tabs("One|Two|Three")` is a `Choice` that looks like the tabs of `Pages`, with no pages. It is for a window that shows one thing in many ways. The tabs occupy as many rows as they need. `SetOptions` changes them, and `At(x, y, s)` gives the tab at a position on the screen, where a tile was dropped.

## Text

`Text(lines)` is styled text, which the user can edit, undo, cut and paste. Characters are counted from 0.

| | |
|---|---|
| `Put(s)`, `Get()` | all of it. `Get` returns a pointer to it, so `t.Get()^` is the text. Its type is `Strings.Text`, and it has a `0X` at its end |
| `Load(s)` | as when a file is opened, so there is nothing to undo. The window must be open, as it is in `Read` |
| `Styled()`, `LoadStyled(s, ok)` | the same with its styles, for a file. It is text in one line, which `Files.WriteText` writes and `Files.ReadRest` or a long `ReadLine` reads |
| `Length()`, `Caret()`, `SetCaret(at)`, `Select(from, to)`, `Focus` | |
| `Insert(at, s, style)`, `Delete(from, to)`, `Replace(from, to, s)`, `Apply(style, from, to)` | the styles are `bold`, `italic`, `code` and `title` |
| `Press(what)` | what a key would do: `"undo"`, `"redo"`, `"cut"`, `"copy"`, `"paste"`, `"all"`, and `"style bold"` for what is selected. If that changes the text, `Edited` is called |
| `SetReadOnly(on)` | |

`Source(lines)` is a Text for an Oberon program, with line numbers and colours. `GoTo(line, column)` and `GetPlace(at, line, column)` count from 1. `Note(line, column, toLine, toColumn, words)` shows words under a line, and `ClearNotes` removes them all.

## Drawing and View

[Drawing](03-drawing.md) describes both.

## Every control

| | |
|---|---|
| `Enable(on)` | `FALSE` shades it, and the user cannot use it |
| `Show(on)` | `FALSE` hides it, and frees its space |
| `Help(text)` | what `!Help` shows for it |
| `SetProperty(property, value)`, `Property(property)` | any property that Declaritive, beneath `Wimp`, has for it |

In `Build`, `With(property, json)` sets a property of the control created last, as in `w.With("width", "400")`. `Node(json)` creates any of Declaritive's controls, and `Find(id)` returns it.
