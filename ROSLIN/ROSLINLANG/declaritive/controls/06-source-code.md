# Source code

`code` is a control for the text of a program. It provides line numbers, words coloured by the language, errors shown under their lines, breakpoints, and a list for completing a word. `!CppIDE`, `!OberonIDE` and the desktop's other program editors are built with it. Each of these features is off until the description asks for it. None of them is part of the text, so none is copied or undone.

```python program checker
import declaritive as ui

PROGRAM = """MODULE Sums;
  (* Adds two numbers *)
  VAR total: INTEGER;
BEGIN
  total := 2 + tow;
  WriteInt(total)
END Sums.
"""

app = ui.App("Checker")
win = app.window(
    ui.row(ui.button(id="check", text="Check", event="check", default=True), ui.text(id="said", text="Click beside a number for a breakpoint", grow=1)),
    ui.code(id="src", event="src", grow=1, width=560, visibleLines=9, size=12, text=PROGRAM,
            lineNumbers=True, margin=True, indents=True, brackets=True, tabWidth=2,
            syntax={"words": {"word": "MODULE VAR BEGIN END", "type": "INTEGER REAL"},
                    "comment": ["(*", "*)"], "nested": True, "strings": "\"'"},
            styles={"word": {"bold": True}, "type": {"colour": "#8A3B12"}, "comment": {"italic": True},
                    "number": {"colour": "#006699"}, "bad": {"background": "#FFD9D2"},
                    "says": {"colour": "#B00000"}}),
    title="Checker", width=760, height=520, scrollbar=False)

stops = set()


@app.on("check")
def check(event):
    win.set("src", "notes", [{"at": "5.16", "to": "5.19", "text": "tow is not declared", "style": "says", "mark": "bad"}])
    win.set("src", "see", "5.1")


@app.on("src.margin")
def margin(event):
    stops.symmetric_difference_update({event.number})
    win.set("src", "marks", [{"line": n, "mark": "break"} for n in sorted(stops)])
    win["said"] = "Stops at: " + ", ".join(map(str, sorted(stops)))


app.run()
```

![A program with a breakpoint and an error shown under its line](../pictures/checker.png)

Lines and columns are counted from 1, so `5.16` is the sixteenth character of the fifth line. Write such a position as a string, because the number 5.10 would become 5.1.

## `code` and `rich-text`

A [rich text](05-rich-text.md) also has everything that this chapter describes. The two have the same properties, events, presses and keys, and the same way of writing a position in the text, so one becomes the other when its `type` is changed. Use `code` for programs, because it remains quick with a file of any length, whereas a rich text of some thousands of lines does not. These are the differences:

| | `code` | `rich-text` |
|---|---|---|
| The letters | a single fixed-width font, Corpus unless `font` names another | any fonts and sizes |
| Styles in the text | only those that `syntax` supplies. `apply`, `remove`, `typing` and the press `style` are refused | any |
| A long line | continues past the edge, with a horizontal scroll bar. With `"wrap": true` it is shown in rows, as a document's lines are, and the text is not changed | wraps |
| The **change** event | the value is empty, and the number is the text's length in characters. Use Get `text` when you want the text | the value is the whole text |

A `code` that is tied to a model has all its text in the event and in the model, as a rich text does, which costs time at each key press in a long file.

Get `lines` returns the number of lines, and `scroll` returns the first line shown, counted from 0. A tab moves to the next stop, and stops are 8 characters apart unless `tabWidth` says otherwise.

## Numbers, indents and brackets

| Property | Meaning |
|---|---|
| `lineNumbers` | each line has its number at the left. A click on a number selects the line |
| `firstLine` | the first line's number, for a part of a file |
| `tabWidth` | how many characters a tab is |
| `indents` | Return starts the next line at the indent of the previous one, and one tab further in after an opening bracket. Tab and Shift-Tab move the selected lines. A closing bracket returns to its line's indent |
| `brackets` | the bracket beside the caret and its partner are highlighted |
| `wrapIndent` | in a `rich-text`, the rest of a long line is shown further in, so that it is not mistaken for a separate line. A `code` ignores this property |

## The language

`syntax` describes the language, and the control colours the text as it is typed. The colours are styles.

| In `syntax` | Meaning | Style |
|---|---|---|
| `words` | an object in which each name is a style, and its value is the words that have that style | that name |
| `comment` | how a comment begins and ends | `comment` |
| `nested` | comments may contain comments | |
| `lineComment` | what begins a comment that ends with its line | `comment` |
| `strings` | the characters that quote a string | `string` |
| `escape` | the character that escapes the next one, in a string | |
| `ignoreCase` | the words may be in any case | |

Numbers have the style `number`. A style that is not defined leaves the text plain.

## Markdown

Set `syntax` to `markdown` and the text is coloured as Markdown, as the reader of a page interprets it. A heading's words and strong words are bold, words in emphasis are italic, code, links, their addresses and struck-through text each have a style, and Markdown's own marks are grey. The styles have fixed names (`heading`, `strong`, `em`, `code`, `link`, `url`, `mark`, `comment`, `punct`, `fence`, `block`), and `styles` in the spec may redefine any of them. A line of a code block has the `block` style, and its `background` extends under the whole line. Set `syntax` to nothing for no colours. With `"wrap": true` a paragraph's rows begin where the paragraph does, and a list item's rows begin under its words.

The keys also follow Markdown, when `indents` is not set:

| Key | What it does |
|---|---|
| Return in a list item | The next line begins with the item's mark, and a number is increased by one. The indent and a quotation's `> ` come before it. In an empty item the mark is removed, and the list ends there |
| Tab in a table's row | Moves to the next cell's first word, and from the last cell of a row to the row below. In the last cell a row is added, with as many cells as the first row has |
| Shift-Tab in a table's row | Moves back to the end of the previous cell's words, and from a row's first cell to the row above. In the table's first cell it does nothing |
| Return in a table's row | The row is never split. The caret moves to the row below or, in the last row, to the line below the table. An empty last row is removed |
| Tab in a diagram | In a line of a fence marked `mermaid`, moves to the next box's words (those in `[ ]`, `( )` or `{ }`), which are selected ready to be overwritten. Shift-Tab moves back |

Each is a single change, and is undone as one. In a fence, with no syntax, and with Ctrl-Tab, the keys have their usual actions.

A program's own change may specify what is selected afterwards. Set `replace` to `{"from": 4, "to": 7, "text": "**two**", "select": "4 11"}` and the words are selected when they are made bold. The selection is part of the change, so Undo and Redo keep it. Without `select` the caret is left where a replace leaves it.

## Notes

A note is text shown under a line, for a compiler's messages. Set `notes` to a list of them. The new list replaces the old one, and nothing else clears it.

| In a note | Meaning |
|---|---|
| `at`, `to` | the text it refers to |
| `text` | what it says |
| `style` | how it looks |
| `mark` | the style of the characters from `at` to `to` |

Notes move with their lines as the text is changed. The caret skips them.

## Marks in the margin

With `"margin": true` there is a column at the left for marks. Set `marks` to a list, each with a `line` and a `mark`:

| `mark` | Shown as |
|---|---|
| `break` | a red spot, for a breakpoint |
| `break-off` | a ring, for a breakpoint that is turned off |
| `here` | a yellow arrow, for where the program has stopped |

A click in the column sends the event `EVENT.margin`, with the line as its number. The control adds no mark there itself, because the program decides. Marks stay with their lines as the text is changed, and Get `marks` returns their current positions.

## A list to finish a word

Set `offer` to a list, and it opens under the caret with its first item chosen:

```python more
win.set("src", "offer", [{"text": "total", "detail": "INTEGER"}, {"text": "tally", "detail": "REAL"}])
```

Up and Down choose an item, and Return, Tab or a click sends `EVENT.offer`, with the item's text as the value and its position as the number. The list then closes, and the program inserts the word. Other keys are still typed into the text while the list is open, so the program can offer fewer items as the word grows. Escape closes the list, and so does a Set of nothing. The list is drawn inside the control, so the control has to be tall enough to show it.

## See also

- [Rich text](05-rich-text.md), for positions in the text, styles, undoing and events
