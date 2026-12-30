# Documents

`document` shows a page of Markdown for reading, with headings, paragraphs, lists, tables, code, pictures and diagrams. Its links can be followed, and its text can be searched, selected and copied. Use it for a program's help, a report, or any text that is read and not edited. `!Books` is built with it.

```python program reader
import declaritive as ui

PAGE = """# The garden

Work for the *week*, and where it is written down.

## Beds

| Bed | Crop | Water |
|---|---|---|
| North | Beans | daily |
| South | Onions | twice a week |

## Watering

~~~mermaid
flowchart LR
  A[Look] --> B{Dry?}
  B -->|yes| C[Water it]
  B -->|no| D[Leave it]
~~~

See [the beds](#beds), or [the year's plan](plan.md).
"""

app = ui.App("Reader")
win = app.window(
    ui.row(ui.field(id="what", label="Find", event="find", live=True, width=300), ui.text(id="said", text="", grow=1)),
    ui.document(id="page", event="page", grow=1, width=700, visibleLines=16, text=PAGE),
    title="Reader", width=800, height=760, scrollbar=False)


@app.on("find")
def find(event):
    win.set("page", "find", event.value)
    win["said"] = "%d found" % win.number("page", "matches")


@app.on("page.link")
def link(event):
    if event.value.startswith("#"):
        win.set("page", "goto", event.value[1:])
    else:
        win["said"] = "That is " + event.value


app.run()
```

![A page with a table and a diagram](../pictures/reader.png)

## What it is given

| Property | Meaning |
|---|---|
| `text` | the Markdown |
| `file` | the file that contains the Markdown, in place of `text`. It also sets `base` |
| `base` | the directory that the page's pictures are loaded from |
| `size` | the size of the text in points, from 6 to 40 (12). Everything else on the page is scaled in proportion |
| `width`, `height`, `visibleLines` | the size that the control asks for |

The page is laid out again for each width, in lines of no more than about a hundred characters, and the text that was at the top stays there. A long page has its own scroll bar. Set `text` or `file` to show another page.

Its Markdown is CommonMark, with tables, struck-out text and links to headings as on GitHub. HTML is shown as written, except for `<br>` and comments.

A fence marked `mermaid` is drawn as a diagram when it is a flowchart, a sequence or a state diagram. A diagram of another kind is shown as its source, with a line that explains this. A PNG picture is shown. For other kinds of picture a C or C++ program supplies the control with a reader, using `decl_document_pictures`.

## Links

A click on a link sends the event `EVENT.link`. The value is the address as written in the page, and the number is the button. The control opens nothing itself, because the program decides what an address means. There is one exception. When the control has no `event`, a link to a heading of the same page moves to that heading.

Tab and Shift-Tab choose a link, and Return follows it. A press with an address clicks that link, for example `win.press("page", "plan.md")`.

## Going and finding

These are set while the program runs:

| Set | What it does |
|---|---|
| `goto` | moves to a heading by its name, which is its words in lower case with hyphens between them, as a link has it after the `#`. `""` is the top |
| `find` | highlights each occurrence of the phrase, and moves to the first one from the page's current position |
| `marks` | highlights each word that begins with one of those given, and does not move |
| `do` | one of `next` and `previous` (a match found), `top`, `end`, `pageup`, `pagedown`, `copy` and `all` |
| `select` | a position in the text and a length, in bytes, as `"0 10"` |
| `scroll` | the distance from the top in OS units |

These are read:

| Get | What it returns |
|---|---|
| `title` | the first heading |
| `headings` | a line for each: its level, its name and its words, with tabs between |
| `section` | the heading that the top of the visible part is under |
| `links` | the addresses, one to a line |
| `matches`, `match` | how many occurrences of the phrase there are, and which of them is current, counted from 1 |
| `selected` | the selected text |
| `text`, `source` | the text as it is read, and the Markdown |
| `problems` | what could not be interpreted, one line for each with its line number in the page |

Read `problems` when a page that you wrote does not appear as you intended. It identifies an incorrect line of a diagram, and a table row that is too long.

## Its other events

| Event | When |
|---|---|
| `EVENT.click` | a click in the page. Its x and y are the position from the top left of the visible part, and the number is 2 for a double click |
| `EVENT.select` | text has been selected with the pointer. The number is its length in bytes |

## Diagrams changed by hand

With `"edit": true` the user can change a page's flowcharts, state diagrams, sequences, class diagrams and entity relationship diagrams with the pointer and the keys, as in `!Draft`. Boxes are dragged, a line is drawn out from a box's edge, and a double click writes the words. The control changes its own copy of the Markdown and sends these:

| Event | When |
|---|---|
| `EVENT.edit` | a diagram has been changed. Read `source`, and keep it as the program's text |
| `EVENT.choose` | the user has chosen a part of a diagram. The number is how many parts are chosen |
| `EVENT.refused` | the change could not be made. The value is the reason |

## What the user can do

A drag selects text, a double click a word, and a third click a paragraph. Ctrl-A selects all of it and Ctrl-C copies. The arrow keys, Page Up, Page Down, Home, End and the wheel scroll. Any key that the page does not use is passed to the window.

Without `edit` the user cannot change anything in it. For editing text, use [rich text](05-rich-text.md).

## Where it may be

`!Glazier` does not offer a `document` in its list of parts, so a window that contains one is written by hand. RISC OS 5's module does not provide the control.

## See also

- [Rich text](05-rich-text.md), for text with styles that a program sets or the user types
- [Every type and its properties](../reference/02-types-and-properties.md)
