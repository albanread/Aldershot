# !Draft

!Draft is for documents written in Markdown: notes, instructions, reports and the like, with headings, lists, tables, pictures and links, and diagrams drawn from a few lines of text. You write on the left, and the finished page appears on the right a moment later. The document is a text file, so it can be read and changed anywhere. !Draft exports a web page, a Draw file, the text and the page as a sprite, and it prints.

## The first five minutes

1. Double-click `Apps.Office.!Draft`, and click its icon on the icon bar. An empty document opens, with a few faint words of help on its page.
2. Type `# Minutes` and press Return twice. The page shows a heading.
3. Type a sentence, double-click one of its words and click the toolbar's **B**. The word is bold on the page, and has `**` round it in the text. Click **B** again to make it plain.
4. Click the toolbar's flowchart button. A small diagram is inserted, with the caret in its first box. Type that box's words, press Tab, and type the second's.
5. Press F3 and save the document. It is a Markdown file, whose name ends `.md`, and a double-click opens it here again.

![!Draft's Markdown and its page side by side](../pictures/draft-02.jpg)

## Common tasks

### Writing in Markdown

| Type this | To get |
| --- | --- |
| `# Title`, `## Section`, `### Part` | headings of three sizes |
| `**bold**`, `*italic*`, `` `code` `` | bold, italic and code |
| `- item` (or `* item`) | a bulleted list |
| `1. item` | a numbered list |
| `> quoted` | a quotation |
| `[words](address)` | a link |
| `![words](picture)` | a picture |
| three backticks on a line before and after | a block of code |
| `---` on a line of its own | a rule across the page |
| `[[pagebreak]]` on a line of its own | a new sheet when it is printed |
| lines of `\| a \| b \|` | a table |

The toolbar's buttons and the Insert menu do each of these, so you do not need to remember them. A button acts on the selected words, or on the line the caret is on, and pressing it again removes the mark. The heading button cycles through the sizes: largest, smaller, smaller still, and back to a paragraph.

In a list, Return begins the next item, and Return on an empty item ends the list. In a table, Tab moves to the next cell, and adds a row after the last one.

### Diagrams

A block of code marked `mermaid` is drawn as a diagram. Insert > Diagram has one of each kind to start from: Flowchart, Sequence, State, Class, ER (entity relationship), Gantt, Pie, Mindmap, Timeline, Git graph and Journey. Choose one, then change its words. Mermaid's other kinds, such as C4 and architecture diagrams, are drawn too. A flowchart, for example, consists of boxes and arrows:

```
flowchart LR
    Write[Write it] --> See[See it]
    See --> Share[Share it]
```

While a line is unfinished, the page keeps the last correct picture, and shows under it which line it does not understand.

### Changing a diagram on the page

A flowchart, a state diagram, a sequence, a class diagram or an entity relationship diagram can be edited on the page. Each change is written to the text on the left, and is one step for Undo.

| Do this | To |
| --- | --- |
| click a box or a line | select it. Shift or ADJUST with the click adds another, and a drag from an empty place selects all the boxes it touches |
| drag a box | move it, with any others selected. Escape while you drag puts it back |
| drag from a box's edge to another box | join them. If you let go on an empty place, a new box is created there and joined |
| double-click a box or a line | edit its words. Return keeps them and Escape discards them |
| double-click an empty place | add a box there |
| Delete | delete the selection, and the lines to any deleted box |
| the arrow keys | move the selection a little, or further with Shift |

In a sequence the pointer works differently, as described below. The other four kinds have all of these.

Moving the first box gives every box in that diagram its own position, stored in the text in lines that begin `%% @node`. Mermaid ignores those lines. Automatic layout removes them, and the diagram is laid out automatically again.

Click MENU on the diagram for the other operations. The menu offers what can be done to a diagram of that kind. For a flowchart, these are the boxes' shape, the line's kind and ends, the colours, a named group, and Automatic layout. The window's own menu has the same entries under Diagram. Box... opens a window with the words, the shape and the colours of the selection, which stays open while you select other boxes.

![A box of a flowchart chosen on the page, with the Box window](../pictures/draft-03.jpg)

If a change cannot be made, nothing is changed, and the page explains why under the diagram. When the text contains an error, the page shows the diagram as it was before, and names the line. Correct the text, and the diagram can be edited again.

**A state diagram.** The menu adds a state, a choice or a fork, and draws a line from the start to the selected state, or from it to the end. States have only one shape, and the lines between them only one kind.

**A sequence.**

| Do this | To |
| --- | --- |
| drag a name to the left or right | move that person among the others. The Left and Right keys move them one place |
| drag a message or a note up or down | move it, including into and out of a loop. The Up and Down keys move it one place |
| drag from the line under one name to another's | draw a message at that height. If you let go at the same line, they send it to themselves |
| double-click a message, a note, a name or a loop's heading | edit its words |
| double-click an empty place | add a person |

Message, in the menu, sets a solid or a dashed line and its ends, and Turn round reverses the message's direction.

**Classes and entities.** Each is a box with lines of words in it.

| Do this | To |
| --- | --- |
| click a line in the box | select it. Delete removes it, and the Up and Down keys move it |
| double-click a line in the box, or the name | edit it, for example `+int age`, `+eat()`, or between entities `string name PK` |
| press Shift-Return after its words | add another under it |
| double-click the end of a line between two classes | edit the label there, such as `1` or `0..*` |

Members in the menu, or Attributes for an entity, adds a line to the box. For a line between two classes, Relation sets its meaning, shown with the classes' own names: "Dog is a kind of Animal", "Dog has Animal". Between two entities the menu sets how many of each there are: one, none or one, one or more, none or more. Group puts classes in a namespace, whose name is one word.

### Colours for the boxes

With a box or a group selected, Diagram > Style offers a fill and an outline, and Plain to remove them. Gradient... opens a window for giving it a gradient. Choose a ready-made one, or the kind and direction. Drag the markers under the strip, double-click in the strip to add another, and click a colour for the selected marker. No gradient removes it.

These are lines in the diagram's text, and can be typed there too:

```
flowchart LR
    Write[Write it] --> See[See it]
    style Write fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef Late fill:#fee2e2,stroke:#dc2626
    class See Late
```

`style` applies to one box, `classDef` defines a named style, and `class` applies it to boxes. These are Mermaid's own, and other programs that draw Mermaid diagrams understand them. A gradient is our own addition, in a line that begins `%% @node`, so another program shows the box in one colour, the gradient's middle.

### Pictures

Drag a PNG, JPEG, SVG, Draw file or sprite from a directory display onto the document. It is inserted at the caret. A picture is kept as a link to its file, which should stay beside the document.

### What the window shows

- **Source**, **Both** and **Page**, at the right of the toolbar and in the Show menu. With both shown, drag the bar between them. Each side scrolls independently, and the page follows the caret.
- Click a word on the page, and the caret moves to its place in the source.
- Show > Page colours makes the page light, dark or crimson, or makes it follow the desktop. The page is always printed black on white.
- Show > Go to lists the headings, and takes you to the one you choose.

### Finding and replacing

Ctrl-F opens Find and replace. Return finds the next match, and Ctrl-G finds the next when the window is closed. Replace all is one step for Undo.

### Sending it out

Export, in the menu, creates a web page, with its diagrams and pictures in the same file; a Draw file, with the pages one above another; a sprite; or the words alone, as text. Each opens a save box. The document itself is unchanged. Print prints the page on the printer chosen in !Printers.

## The menu

| Item | What it has |
| --- | --- |
| Save, Save as..., Export, Print, New, Close | the document |
| Edit | Undo, Redo; Cut, Copy, Paste, Delete, Select all; Find..., Find next |
| Insert | Heading, Bold, Italic, Code; Bullets, Numbers, Quote; Table, Link..., Rule, Page break, Code block; Diagram |
| Diagram | what the diagram's kind has. For a flowchart: Shape, Line, Words, Style; Group, Ungroup; Add a box, Delete, Automatic layout; Box... |
| Show | Source, Both, Page; Page colours; Go to |

## Keys

| Key | What it does |
| --- | --- |
| F3, Shift-F3 | save, save under another name |
| Ctrl-Z, Ctrl-Y (F8, F9) | undo, redo |
| Ctrl-B, Ctrl-K | bold, code |
| Ctrl-F, Ctrl-G | find, find the next |
| Ctrl-N, Ctrl-F2, Ctrl-P | a new document, close this one, print |

## Files

| Type | Opened | Saved or exported |
| --- | --- | --- |
| Markdown (&A8C), or a name that ends `.md` | yes, by a double-click or a drop | saved: !Draft's own type |
| Text (&FFF) | dropped on !Draft's icon | Export > Text... |
| PNG, JPEG, SVG, DrawFile, Sprite | dropped on a document: inserted as a picture | |
| DrawFile (&AFF) | | Export > Draw file... |
| HTML (&FAF) | | Export > Web page... |
| Sprite (&FF9) | | Export > Sprite... |

## Tips

- A colour you give a box is the same on the light, dark and crimson pages. A plain box changes with the page.
- A Markdown file is plain text, so !Draft's documents can also be opened in !Edit or !Code, and kept in Git.
- !Draft writes a copy of a document that is not saved about once a minute. If a fault or a power cut stops it, it shows you that work at its next start. Open brings it back, and Later keeps the copy for another time. Your own file stays as you last saved it until you save.
- If another program changes the file while it is open here, !Draft tells you when you save, and asks before it overwrites the file.
- A script can read, change and export an open document. See *rosapps* in the Tcl book.
