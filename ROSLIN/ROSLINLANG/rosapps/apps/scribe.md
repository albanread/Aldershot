# !Scribe

!Scribe is the word processor, for letters, reports, notes and any other pages of text, with headings, lists, tables and pictures. It reads and writes Word documents (`.docx`), so a document can be exchanged with someone who uses Word, and it exports PDF, Rich Text, OpenDocument, plain text and HTML.

## The first five minutes

1. Double-click `Apps.Office.!Scribe`. Its icon appears on the icon bar and its sample, "The Open Studio Handbook", opens. Scroll through it to see what a document can contain: a header, headings, a quotation, lists and a table.
2. Click Select on !Scribe's icon on the icon bar. A new, empty A4 document opens, with the caret at the top of its page.
3. Type a line, press Return, and type another. The inspector at the foot counts the words, and the properties pane on the right shows the font and the paragraph at the caret.
4. Press Ctrl-A to select all the text, and click the B button on the palette (or press Ctrl-B). The text becomes bold.
5. Press F3, type a name, and drag the icon in the Save as box to a Filer window. The document is saved as a Word file there.

![A new document with two lines typed](../pictures/scribe-03.jpg)

## Common tasks

### Formatting text

- Select the text by dragging over it, or with Shift and the arrow keys.
- Click B, I or U on the palette, or press Ctrl-B, Ctrl-I or Ctrl-U, for bold, italic and underline.
- For other styles of text, use the Text menu: Superscript, Subscript, Capitals, Small letters and Sentence case. Text > Plain text removes the styling.
- For another font, choose it from the Font menu, or type its size in the properties pane's Size field and press Return.
- The fonts window, opened from the "..." beside the Font row of the properties pane, lists the available fonts with the RISC OS fonts first, each name in its own face. A font's styles are listed beside them, and a line of sample text shows the chosen one. Choose a family and a style and click OK, or double-click the family. A font's name can also be typed in the Font row, and Return sets it. A Bold or Italic style sets the pane's Bold and Italic.
- The properties pane's Colour and Highlight fields set the text's colour and the colour behind it. Click `...` beside Colour for the colour picker.

### Paragraphs and headings

- Put the caret in a paragraph and click one of the four alignment buttons on the palette, or use Paragraph > Align left, Centre, Align right or Justify.
- Paragraph > Heading 1, Heading 2 and Heading 3 make the paragraph a heading, and Paragraph > Body text makes it ordinary text again. Style > Apply style lists every style in the document, from Normal and Title to Quote and Caption.
- Paragraph > Single spaced, One and a half and Double spaced set the space between lines. The properties pane's Space before, Space after, Indent and First line fields set the rest, in points and millimetres.
- Click Bullets or Numbers on the palette for a list. The Indent buttons (Paragraph > Indent more and Indent less) move a list item down or up a level.

### Styles of your own

A style is the look of a paragraph, saved under a name: its letters, its spacing, and what is behind it. It is saved in the document, and Word shows it in its own list of styles.

1. Make one paragraph look as you want it, and leave the caret in it.
2. Choose Style > New style... and type a name.
3. Put the caret in another paragraph, and choose the name from Style > Apply style.
4. To change every paragraph that has the style, change one of them and choose the name from Style > Change style.

Style > Copy style remembers how the paragraph at the caret looks, and Style > Paste style applies that look to another, in the same document or another one. Style > Clear style makes the words and the paragraph plain again. Style > Characters lists the document's styles for a few words, such as Emphasis and Strong.

### Colours and gradients behind things

A paragraph, a table's cell and the page can each have one colour or a gradient behind them.

1. Put the caret in the paragraph or the cell. For the page, anywhere will do.
2. In the properties pane, look for Paragraph fill (in the Text part), Cell fill (in the Table part) or Page fill (in the Page part).
3. Choose Flat for one colour, or Linear, Radial, Conical or Diamond for a gradient. Or choose one from Ready made.
4. The strip shows the gradient. Click a marker to choose that colour, drag it to move it, and double-click the strip to add a colour. The rows under the strip change the chosen colour, and the gradient's angle, size and position.

Choose None to remove it. Style > Fill the paragraph, Fill the cell and Fill the page do the same from the menu. Style > Keep the gradient... adds yours to the Ready made list of every application.

Keep the fill pale where there are words on it. Word allows only one colour for each of these, so Word shows the gradient's middle colour. The gradient is still in the file when !Scribe opens it again, unless the colour was changed in Word.

### Tables, pictures and other things put in

- Insert > Table inserts a table at the caret, and the palette's table button does the same.
- Insert > Page break (or the palette's page break button) starts a new page.
- Insert > Today's date, Page number, Dash, Ellipsis and Copyright sign insert those at the caret.
- To insert a picture, drag a PNG, JPEG, TIFF, GIF or BMP file from a Filer window onto the page.
- Insert > Chart, Painting and Drawing insert a chart, a painting or a drawing at the caret.

### Headers and footers

Click in the area above the page's text (or below it) to edit the header (or the footer). Double-click there in a document that has none to create one. Press Escape to return to the text.

### Finding and replacing words

1. Press Ctrl-F, choose Text > Find..., or click the palette's Find button. Type the words and click OK.
2. Text > Find again finds the next occurrence.
3. Text > Replace all... asks for the words and their replacement, and changes every occurrence.

### Checking spelling

Choose Text > Check spelling..., or click the palette's spelling button. F7 does the same. The check starts at the caret, goes to the end of the document and on from the top. Each word that is not in the dictionary is shown in a box with suggestions. Choose one and click Change. Ignore leaves the word as it is, Ignore all leaves it everywhere in the document, and Learn adds it to the dictionary. Unknown words are underlined in red as you type. Text > Word count reports how many words the document has.

### Hearing what you wrote

Choose Speak > All to have the document read aloud, or Speak > From here to begin at the sentence with the caret. A word left out or written twice is easier to hear than to see. The sentence that you hear is shaded in yellow, and Escape stops the reading. If you change the document meanwhile, the voice reads on from the text as it was, and the shading goes.

Speak > Selection reads what you have selected. For more, see [Listening to a document](../guide/01-working-with-the-applications.md#listening-to-a-document).

### Page size and margins

The Page menu sets the paper (A4, A5 or Letter), Portrait or Landscape, and Normal, Narrow or Wide margins. The properties pane's Page part shows the page's settings.

### Sending a document to someone

Save it (it is a Word file), or choose File > Export PDF... for a document to be read but not changed.

## The window

- **The palette** has the selection tool, the hand (drag the page to move it) and the magnifier (Select to zoom in, Adjust to zoom out), then the action buttons: Bold, Italic, Underline; the four alignments; Bullets, Numbers, Outdent and Indent; Table and Page break; Find and Check spelling.
- **The properties pane** has up to six parts. Text: Font, Size, Bold, Italic, Underline, Strike out, Colour and Highlight, then the paragraph's Style, Align, Line spacing, Space before, Space after, Indent and First line, Bullets and Numbers, and the Paragraph fill. Page: the paper, its margins, the Page fill, and what can be inserted. Table, when the caret is in one: its style and borders, this cell and its Cell fill, and its rows and columns. Find: the words to find and their replacement. Picture and Chart are shown when a picture or a chart is selected.
- **The inspector** shows the page containing the caret and the number of pages, the number of words, the font and style at the caret, and the caret's position on the page.

## The menus

| Menu | Items |
| --- | --- |
| Text | Bold, Italic, Underline; Superscript, Subscript; Capitals, Small letters, Sentence case; Plain text; Find..., Find again, Replace all...; Check spelling..., Word count |
| Paragraph | Align left, Centre, Align right, Justify; Indent more, Indent less; Single spaced, One and a half, Double spaced; Bullets, Numbers; Body text, Heading 1, Heading 2, Heading 3 |
| Insert | Page break, Table, Chart, Painting, Drawing; Today's date, Page number; Dash, Ellipsis, Copyright sign |
| Page | A4, A5, Letter; Portrait, Landscape; Normal margins, Narrow margins, Wide margins |
| Font | the fonts !Scribe has, among them Caladea, Carlito, DejaVu, Inter, Liberation and Source Sans and Serif |
| Speak | Selection, From here, All, Stop |
| Style | Apply style, with the document's own styles and yours; New style..., Change style, Delete style; Copy style, Paste style; Clear style, Keep the gradient...; Characters, Table; Fill the paragraph, Fill the cell, Fill the page |

## Files

| Type | Opened | Saved or exported |
| --- | --- | --- |
| MSWordX (&A7E), `.docx` | yes | saved: !Scribe's own type |
| MSWord (&AE6), `.doc` | yes | |
| PNG, JPEG, TIFF, GIF, BMP | dropped onto the page: inserted where you drop it | |
| PDF (&ADF) | | File > Export PDF... |
| RTF (&C32) | | File > Export Rich Text... |
| ODT (&A81) | | File > Export OpenDocument... |
| Text (&FFF) | | File > Export plain text... |
| HTML (&FAF) | | File > Export HTML... |

## Tips

- `Documents.Samples.ROSLIN.GettingStarted` is a !Scribe document about the desktop, Home and Choices. It is a good one to read, and to try the menus on.
- Shift with Ctrl and the arrow keys selects a word at a time.
- A paragraph's style is the quickest way to keep a long document tidy. Give every heading Heading 1 or Heading 2, rather than making it bold and larger by hand.
- The sample document is a good place to see what a style looks like before using it. Put the caret in a paragraph of the sample and look at the properties pane.
- To start a document with the margins and paper you use most, save an empty document with them, and open it each time instead of New.
