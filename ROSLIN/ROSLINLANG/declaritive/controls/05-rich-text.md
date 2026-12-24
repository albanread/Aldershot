# Rich text

A `rich-text` contains text in many styles that the user types, in the desktop's outline fonts. It wraps and scrolls, and supports the clipboard and undo. Programs use it for notes, as an editor, and as a read-only page of results. The Toolbox's Text Area has one font and one colour for all its text, and no undo. For the text of a program use [`code`](06-source-code.md), which has the same properties and remains quick with a long file.

## An editor with styles

```python program notes
import declaritive as ui

app = ui.App("Notes")
win = app.window("""
{ 'type': 'window', 'id': 'notes', 'title': 'Notes', 'width': 720, 'height': 420, 'scrollbar': false,
  'body': { 'type': 'stack', 'children': [
    { 'type': 'row', 'children': [
      { 'type': 'button', 'id': 'bold', 'text': 'Bold', 'event': 'style' },
      { 'type': 'button', 'id': 'mark', 'text': 'Mark', 'event': 'style' },
      { 'type': 'button', 'id': 'undo', 'text': 'Undo', 'event': 'undo' },
      { 'type': 'spacer' }, { 'type': 'text', 'id': 'count', 'text': '', 'width': 200 } ] },
    { 'type': 'rich-text', 'id': 'doc', 'event': 'typed', 'grow': 1, 'width': 500, 'visibleLines': 6,
      'font': 'Trinity', 'size': 14,
      'styles': { 'title': { 'size': 20, 'bold': true, 'spaceAfter': 12 },
                  'bold': { 'bold': true },
                  'mark': { 'background': '#FFF2A8' } },
      'content': [ { 'text': 'Things to find out\\n', 'styles': ['title'] },
                   { 'text': 'Select some words, and press ' }, { 'text': 'Bold', 'styles': ['bold'] },
                   { 'text': ' or ' }, { 'text': 'Mark', 'styles': ['mark'] }, { 'text': '.\\n' } ] } ] } }
""")


def count():
    win["count"] = "%d words" % len(win["doc"].split())


@app.on("style")
def style(event):
    win.press("doc", "style " + event.id)


@app.on("undo")
def undo(event):
    win.press("doc", "undo")
    count()


@app.on("typed")
def typed(event):
    count()


count()
app.run()
```

![Rich text in three styles](../pictures/notes.png)

## Styles

A style has a name that the program chooses. It specifies only what it changes, so a character can have several at once. For example, `bold` over `title` is the title's size in bold.

| In a style | Meaning |
|---|---|
| `font`, `size` | a font's family (`Homerton`, `Trinity`, `Corpus`) or full name, and a size in points |
| `bold`, `italic`, `underline` | true or false |
| `colour`, `background` | `#RRGGBB` |
| `align` | `left`, `centre` or `right`, for the paragraph |
| `indent`, `spaceAfter` | in OS units, for the paragraph |

A paragraph is laid out according to the styles of its first character.

## The control's properties

| Property | Default | Meaning |
|---|---|---|
| `text` | none | its initial contents, in one style |
| `content` | none | alternatively, that text as runs, each with its `text` and a list of `styles` |
| `styles` | none | the styles, by name |
| `font`, `size` | `Homerton`, 12 | the font of text with no style |
| `visibleLines` | 8 | how many lines high it asks to be |
| `width` | 640 | how wide it asks to be. Give a small value in a window that is to be made narrow |
| `readOnly` | false | the user may only select and copy |
| `undo` | 200 | how many changes are kept for undoing |
| `selectEvents` | false | the program is told when the selection or the caret moves |

## Places in the text

A *position* is a count of characters from the start. 0 is before the first character. These names may also be used for a position:

- `start` and `end`, for the ends of the text
- `caret`, and `anchor` for the other end of the selection
- a line and a column, as `5.7`, each counted from 1
- the name of a *mark* that the program has set

A mark stays between the same two characters as the text around it is changed, so a program uses one to keep a position.

## What the program sets

| Set | To |
|---|---|
| `text`, `content` | the whole text, plain or in runs |
| `insert` | `POSITION TEXT`, or `{"at": 5, "text": "word", "styles": ["bold"]}` |
| `delete` | `FROM TO` |
| `replace` | `{"from": 5, "to": 9, "text": "word"}` |
| `apply`, `remove` | `STYLE FROM TO`: a style applied to, or removed from, some text |
| `style:NAME` | how a style looks |
| `mark:NAME` | a position, or nothing to remove the mark |
| `caret` | a position |
| `selection` | `FROM TO` |
| `typing` | the styles that the next characters typed will have |
| `see` | a position to bring into view |
| `modified` | `0`, when the text has been saved |

| Get | Returns |
|---|---|
| `text`, `content` | the whole text |
| `length`, `lines` | the number of characters, and of lines as shown |
| `range:FROM:TO` | the text between two positions |
| `styles:POSITION` | the styles there, one to a line |
| `selection`, `selected` | its position, and its text |
| `caret`, `place:caret` | its position, as a count, and as a line and a column |
| `modified`, `canundo`, `canredo` | `1` or `0` |

This adds a line to the end of a log, in red, and shows it:

```python more
win.set("log", "insert", {"at": "end", "text": "It could not be read\n", "styles": ["bad"]})
win.set("log", "see", "end")
```

A Set may be undone like a change that the user made.

Press performs the same actions as the user's keys: `undo`, `redo`, `cut`, `copy`, `paste`, `all`, and `style NAME`. The last applies a style to the selection, or removes it if the whole selection already has it. A language with no Press sets `do` to the same words.

## Events

| Event | When | Value |
|---|---|---|
| its own (**change**) | the user changed the text | the whole text |
| `EVENT.select` | the caret or the selection moved, with `selectEvents` | `FROM TO` |

A model may be tied to a rich text, and then contains all its text.

## Keys and the pointer

The arrows, Home, End, Page Up and Page Down move the caret. With Ctrl, Left and Right move by a word. With Shift, they all select. Ctrl-A selects all the text, Ctrl-X, Ctrl-C and Ctrl-V cut, copy and paste, Ctrl-Z undoes and Ctrl-Y redoes. A double click selects a word and a triple click a paragraph. ADJUST moves the nearer end of the selection.

Every other key is passed to the window, so the program can use F3.

The text cannot contain pictures or tables. A `textarea` is simpler, and suits a few lines of plain text that are only displayed.

## See also

- [Source code](06-source-code.md)
- [Menus, save boxes and files](../guide/06-menus-save-boxes-and-files.md), for an editor that saves
