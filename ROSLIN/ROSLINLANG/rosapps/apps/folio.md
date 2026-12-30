# !Folio

!Folio reads and changes PDF documents. It shows a PDF's pages, finds words in them and copies their text, and lets you add notes, highlighting, ink and text, fill in forms, remove things permanently (redaction), and add, remove, rotate and reorder pages. A picture or a text file dropped on it becomes a new PDF.

## The first five minutes

1. Double-click a PDF in a Filer window, for example `Documents.Samples.Documents.WalkPDF`. !Folio starts and shows it.
2. Scroll down through it, or use the properties pane's Previous and Next, or type a page number in Go to page and press Return.
3. Type a word in the pane's Words field (under Find) and press Return. The first match is shown.
4. Choose the highlight tool on the palette and drag over a line of text to highlight it.
5. Press F3 and save the document under a new name, so that the original is unchanged.

When started on its own (`Apps.Office.!Folio`), !Folio opens an empty page.

![!Folio with an empty document](../pictures/folio-01.jpg)

## Common tasks

### Reading and copying text

With the first tool, Read, click a link to follow it, or drag over text to select it. Ctrl-C copies the selected text, which can then be pasted into another application. Edit > Select all selects the page's text. File > Export text... writes the whole document's text to a file.

### Marking up a document

- **Note**: click on the page to add a note there, and type its text in the properties pane.
- **Highlight**: drag over text to highlight it, underline it or strike it out. The properties pane chooses which.
- **Ink**: draw on the page by hand.
- **Shapes**: drag to draw a rectangle, an oval, a line or an arrow.
- **Add text**: click where the text should go, and type it.

To change or remove a mark later, choose the Edit tool, click the mark on the page, and change it in the properties pane, or press Delete.

The pane shows how the mark is drawn: its colour, the width of its line (0 is no line) and its opacity, which lets the page show through the whole of it.

### Filling a shape with a gradient

A rectangle or an oval can be filled. With the Shapes tool, the pane's Fill part applies to the next shape you draw. With the Edit tool, it applies to the selected shape.

1. Draw a rectangle round some words with the Shapes tool.
2. In the pane's Fill part, choose Linear beside Kind. Radial spreads out from a point, Conical sweeps round it, and Diamond is square to it. Flat is one colour.
3. Choose a Ready made gradient, or click a marker under the strip and change its Stop colour, Stop opacity and Stop place. Add stop adds another colour.
4. Drag Angle, Size, Across and Down to place it. The page follows the slider, and the whole drag is one step to undo.
5. Reduce the Opacity so that the words show through.

The gradient moves and stretches with its shape. Other PDF readers show it as !Folio does, and !Folio can change it again when the document is next opened.

### Behind the page

With nothing selected, the pane has a Background part, with the same kinds of fill for all the paper behind the words. In a document of several pages, Put it on sets whether a change applies to This page or Every page. None removes the background. Choose pale colours if the page is to be read.

### Styles

A style is a named appearance. For a comment it is its colour, opacity, line and fill, and for text it is its font, size, colour, and whether it is bold or italic. The Style menu shows the styles for the selection, and they are the same in every document.

- Apply style applies one to the selection, or to the current tool for what it makes next. Yellow wash, Question and Look here are supplied with !Folio, with Heading and Small print for text.
- New style... creates a style of your own from the selection.
- Change style updates one of your styles to match the selection. The other shapes and lines in the document that looked exactly as it did change with it, and so does text that you added.
- Copy style and Paste style copy an appearance from one item to another.
- Clear style restores it to how it was first made. Keep the gradient... adds its gradient to the ready-made ones, for every application.
- Fill, Line and Page background are shortcuts to the pane's rows.

### Filling in a form

With the Read tool, click a form's field and type in it. Save the document when you have finished.

### Taking things out for good

1. Choose the Redact tool and drag over each item to be removed: words, a picture or part of a page. Each is marked, but nothing has been removed yet.
2. Choose Document > Apply redactions. What was marked is removed from the document, the text under it as well as its picture. Document > Clear redactions removes the marks without applying them.
3. Save the document under a new name, and keep the first copy somewhere safe or delete it.

### Pages

The Pages menu works on the page in view:

- Insert page adds an empty page after it, Copy page copies it, and Delete page removes it.
- Move up and Move down change its position.
- Rotate right and Rotate left turn it by a quarter turn, and Rotate all turns every page.

Pages > Find... and Find again find words, as the pane's Find does.

### Page numbers and a watermark

Document > Add page numbers numbers every page. Document > Add a watermark... asks for words, such as `DRAFT` or `COPY`, and places them across every page.

### Making a PDF from a picture or a text

Drop a PNG, JPEG, TIFF, GIF, BMP or a text file on !Folio's icon on the icon bar. It is converted to a PDF in a new window, ready to save.

### The document's own details

The properties pane's Document part holds the PDF's Title, Author and Subject, which a PDF reader shows. Type them and press Return.

## The window

- **The palette** has the tools Read, Edit, Add text, Note, Highlight, Ink, Shapes and Redact, then the hand and the magnifier.
- **The properties pane** has Read (what the current tool does), Find (the words to find), the page (Page 1 of N, Go to page, its size, Previous and Next), Background (what is behind the page) and Document (Title, Author, Subject). With the Edit tool and something selected, it shows that item's settings.
- **The inspector** shows the page in view and how many there are, and the position and size of the selection.

## The menus

| Menu | Items |
| --- | --- |
| Pages | Insert page, Delete page, Copy page; Move up, Move down; Rotate right, Rotate left, Rotate all; Find..., Find again |
| Document | Add page numbers, Add a watermark...; Apply redactions, Clear redactions |
| Style | Apply style, New style..., Change style, Delete style; Copy style, Paste style; Clear style, Keep the gradient...; Fill, Line, Page background |

## Files

| Type | Opened | Saved or exported |
| --- | --- | --- |
| PDF (&ADF) | yes | saved: !Folio's own type |
| PNG, JPEG, TIFF, GIF, BMP | converted to a PDF | |
| Text (&FFF) | converted to a PDF | File > Export text... |
| Sprite (&FF9) | | File > Export page as sprite... |

## Tips

- Save a changed PDF under a new name, so that the one you were sent is unchanged.
- A highlight, a note or a drawing in ink is a mark on the page and can be removed again. A redaction, once applied, cannot, because what it covered has been removed from the file.
- A PDF that is only pictures of pages, as a scanner makes, has no text to find or copy.
