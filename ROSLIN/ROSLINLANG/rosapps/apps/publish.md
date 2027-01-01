# !Publish

!Publish lays out pages for newsletters, flyers, posters, booklets and books. A document is a set of pages with frames on them. A text frame contains text, which can continue from one frame into others, a picture frame contains a picture, and boxes, ovals and lines are shapes. It saves its own documents, and exports PDF, a PDF booklet, EPUB, a web page, IDML, PowerPoint, Ovation Pro and Impression, the text alone, and a page as a picture.

## The first five minutes

1. Double-click `Apps.Office.!Publish`. A new A4 document opens, with its margins drawn in pink.
2. Choose the text tool (T on the palette) and drag out a frame on the page. The caret appears in the frame. Type a heading, press Return and type a paragraph.
3. Choose Text > Sample text. The rest of the frame is filled with made-up words after what you typed, so that you can see how a full page will look.
4. Choose the picture frame tool (the third on the palette), drag out a frame, and drag a JPEG from a Filer window into it.
5. Press F3 and drag the Save as box's icon to a Filer window to save the layout.

![!Publish with a new document](../pictures/publish-01.jpg)

## Common tasks

### Text frames

- With the text tool, drag to make a text frame, or click in a frame's text to put the caret there.
- The arrow keys move the caret. Home and End move to the start and the end of its line, and Ctrl-Home and Ctrl-End to the start and the end of the text, whichever frames it is in. Shift with any of them selects as the caret moves.
- A red **+** at the foot of a frame means that its text does not all fit. Make the frame larger, or continue the text in another frame, as the next section shows.
- Frame > Make text frame converts a shape into a text frame.
- Text > Column break and Page break move the text after the caret to the next column or the next frame.

### Text in several frames

A long text can continue from one frame into another, on the same page or a later one. The frames are then linked: if you add words to the first, the text moves on through the others.

To try it:

1. Choose the text tool, drag out a small frame at the top left of the page, and type or paste a few paragraphs into it. When the frame is full, a red **+** appears at its foot.
2. Click the **+**. A banner across the top of the pages asks where the text is to continue.
3. Drag out a second frame beside the first. The text continues in it. The two frames are numbered 1 and 2, with an arrow from one to the other.
4. If there is still a **+**, click it, and this time just click on an empty part of the page. A frame is made there for you, as wide as the last one, reaching down to the margin or to the next thing on the page.
5. Press F8. The text window opens beside the pages with all of the text in one column. Type a sentence in the middle, and see it move the text on through the frames.
6. Press Escape to put the text window away.

Other things you can do:

- To continue in a frame you have already drawn, click the **+** and then the empty frame. Or choose the frames with the arrow, the first with SELECT and the others with ADJUST, in the order the text is to take, and choose Frame > Link text frames.
- To stop the text at a frame, choose it and use Frame > Unlink text frame. No words are lost: those that no longer have a frame wait after the **+**.
- The Frame part of the properties pane says which of the linked frames is chosen and how many words do not fit, and has buttons to continue, to unlink and to open the text window.
- The **+**, the numbers and the arrows are never printed. The toolbar's Guides button hides them with the other guides.

### The text window

Text in narrow columns or on several pages is easier to read and edit in one piece. Click in it, or choose one of its frames, and press F8 or choose Text > Text window. A window opens beside the pages with the whole text in one column at a comfortable size, including any words that do not fit in the frames.

- There is only one text. What you type in either window appears in both at once.
- The numbers down the left side show where each frame begins. They are the same as the numbers on the pages.
- Words tinted red do not fit in the frames. The line at the foot of the window says how many there are, and its Continue... button lets you click where they are to go.
- Click in a different text on the pages, and the text window shows that one instead.
- The keys and the Text, Font and Styles menus work as they do on the pages. Styles you have applied are named down the left side.
- A dashed line shows a column, frame or page break, and an orange box a page number or other marker.
- Find, Replace and Check spelling keep to this text when you use them here. From the pages they go through the whole document.
- Undo takes back typing a word at a time, here and on the pages.
- F8, Escape or the window's close icon puts it away.

### Formatting text

- Select text, then use the palette's B, I and U and its four alignments, or the Text menu: Bold, Italic, Underline, Larger, Smaller, the alignments, Capitals, Small capitals, Superscript, Subscript, Upper case, Lower case, Title case, Sentence case, and Drop capital.
- The Font menu sets the font, and the properties pane's Text part its size, spacing, indents and tab stops.
- The fonts window, opened from the "..." beside the Font row of the properties pane (its Text part), lists the available fonts with the RISC OS fonts first, each name in its own face. A font's styles are listed beside them, and a line of sample text shows the chosen one. Choose a family and a style and click OK, or double-click the family. A font's name can also be typed in the Font row, and Return sets it. Select the text first, because with only the caret the font applies to what you type next.
- Colour, in the Text part of the properties pane, gives text a single colour. Text fill, at the end of that part, offers gradients as well (see Colours and gradients). A gradient on text runs across the whole of the words' frame, not each letter.

### Colours and gradients

A frame's fill, its line, text and the cells of a table can each have no colour, one colour, or a gradient, which is a series of colours that run into each other. Select the frame and look in the properties pane's Frame part, under Fill and Line. For text and for cells look in the Text part, under Text fill and Cell fill. The rows are the same for all of them:

- **Kind** is None, Flat (one colour), or the kind of gradient. A linear gradient runs straight across. A radial one runs out from a point in circles, and a diamond one in diamonds. A conical one runs round a point as a clock's hand does.
- **Ready made** offers gradients to start from. Styles > Keep the gradient... adds one of yours to the list, in this and the other applications that have gradients.
- The strip shows the gradient's colours, with a mark below for each one. Click a mark to choose that colour, and drag it to move it. Double-click the strip, or click Add stop, to add another colour. Remove stop removes the chosen one.
- **Stop colour**, **Stop opacity** and **Stop place** are the chosen colour, how solid it is, and how far along it is. At opacity 0 the page shows through.
- **Reverse** turns the colours round. **Past the ends** sets what appears beyond the last colour when the gradient is shorter than the frame: more of the same colour (Once), the gradient back again (Reflected), or the gradient from its start (Repeated).
- **Angle** turns it, anticlockwise. **Size** makes it longer or shorter. **Across** and **Down** move its middle. **Shape** makes a radial or a diamond one wide or tall, and **Turn** sets how much of the circle a conical one fills. **Fit** resets all of these.

The page changes as you drag a slider. However far you drag, it counts as one step of Undo.

The Gradient tool (the shaded square on the palette, or the G key) sets a gradient on the page. Drag across the selected frame, and the gradient runs from where you press to where you release. Hold Shift to keep it level, upright or at a slant of half a right angle. The gradient's two ends then remain on the frame as round handles, the far end with a dark middle, and either can be dragged. Dragging the middle of a radial, conical or diamond gradient moves the whole gradient. On a straight line, the tool applies the gradient to the line.

### Tables

- Click in some text and choose Text > Insert table.... Type three numbers: the rows, the columns, and how many of the rows are headings. `4 3 1` gives four rows of three, the first being a heading.
- The Tab key moves to the next cell, and in the last cell it adds a new row.
- While the caret is in a table, the properties pane's Text part begins with the table's rows. **Cells** sets what they change: the Cell the caret is in, its Row, its Column, or the whole Table. Then come the style of the table and of the cells, Add row, Add column, Remove row and Remove column, and the cells' colour or gradient. A gradient fills each cell separately.

### Styles

A style is a named look. Apply it to many frames or paragraphs, and when you change the style they all change. There are five kinds: for frames, paragraphs, characters (a few words in a paragraph), table cells and whole tables. The Styles menu works on the kind that suits the selection. Styles for, in that menu, shows the current kind, and chooses another.

- **Apply style** applies a style to the selection. Your own come first, then some ready-made ones: Title, Heading, Body text and Quotation for paragraphs, Tinted panel, White card and Price flash for frames, Striped table for tables, and others. The style rows in the properties pane do the same.
- **New style...** creates one from the selection. Set a paragraph or a frame as you want it first.
- **Change style** makes a style match the selection. Everything with the style changes too, except what you have changed there by hand.
- **Delete style** removes one. Whatever had it keeps its look. **Rename style** gives one another name.
- **Copy style** and **Paste style** copy the look from one object to another, in this document or in another one, without naming it.
- **Clear style** removes the look, leaving a frame with no fill and a thin black line, a paragraph of Basic Paragraph, or a plain cell. **Back to the style** removes only what you changed by hand.
- Styles belong to their document and are saved in it. **Keep for every document** adds one to the Styles menu of all your documents.

### Pictures

- Drag a picture (PNG, JPEG, GIF, BMP, TIFF, SVG, a Draw file, a sprite or a PDF page) from a Filer window into a picture frame, or onto the page to give it its own frame.
- To draw or paint your own picture, draw a frame with the picture frame tool and, while it is selected, click Drawing or Painting in the palette. !Trace or !Canvas opens with paper of the frame's size. Save there, and the picture appears in the frame, where you drew it. If no empty frame is selected, the button creates a new frame.
- Picture, in the properties pane's Frame part, sets how the picture lies in its frame, and the Frame menu has the same choices:
  - **As drawn** (Picture as drawn) is for a drawing or a painting. Its paper lies on the frame, so that the picture is where you drew it. A new one starts this way.
  - **Fill frame** (Picture fills frame) covers the frame. What does not fit is hidden.
  - **Fit in frame** (Picture fits frame) shows all of it, in the middle. A picture file placed in a frame starts this way.
  - **Stretch to frame** (Stretch picture to frame) makes it the frame's shape.
  - **Centre** (Centre picture) places it in the middle at its own size. Picture scale, under it, sets that size.
  - **Frame to picture** (Frame fits picture) makes the frame the picture's size.
  - **As placed** leaves a photograph where it is. The pane shows it too when you have moved or resized a picture in its frame by hand.
- The choice is kept, so when you change the frame's size, or save the picture in its editor, the picture is placed again. For a drawing or a painting, only what you have drawn is placed, without the blank paper round it. The paper is kept, and returns when you edit the picture or choose As drawn. Until something is drawn there is nothing to place, and the choices are shaded.
- Frame > Text wrap round frame makes the text of other frames run round it, and No text wrap lets it run underneath.

### Pages

- Page > Add page adds one at the end, and Insert after adds one after the current page. The palette's add-page button does the same as Add page.
- Page > Next page and Previous page (Ctrl-PageDown and Ctrl-PageUp), or Go to page..., move between them. The properties pane's Pages part shows a small picture of each page near the current one. Click one to go to it.
- Page > Move to start, Move earlier, Move later and Move to end change a page's position.
- Page > Paper and margins... sets the paper and the margins, and Page numbering... sets how pages are numbered.

### Master pages

Whatever is on a master page appears on every page that uses it, for example a running head, a page number or a logo. Page > Edit master pages shows the masters so that you can change them. Page > New master page creates one, and Apply master page... applies one to the current page. Text > Page number inserts the page's number at the caret, which on a master gives each page its own number.

### Arranging frames

The Frame menu brings a frame to the front or sends it back, groups and ungroups frames, locks them, aligns them with each other, turns and flips them, spaces them out across or down, and gives a frame round corners or a drop shadow. Frame > Delete removes it.

### Finding, replacing and spelling

Use Text > Find... (Ctrl-F), Find again and Replace... (Ctrl-Shift-F), and Text > Check spelling (F7). Used in the text window, they keep to its text. Text > Word count reports how many words, characters and paragraphs the text with the caret has (and the selection, if there is one), and how many of its words do not fit in its frames. With no text chosen, it reports on the whole document.

### Sending it out

- For printing elsewhere, use File > Export PDF.... File > Export PDF booklet... arranges the pages for a folded booklet.
- For an e-book, use Export EPUB... (the text flows) or EPUB fixed pages... (the pages as they are laid out).
- For another layout program, use Export IDML..., Export Ovation Pro... or Export Impression..., and for a slide show, Export PowerPoint....
- For the text alone, use Export text... or text as RTF....
- For the current page as a picture, use page as Draw, ArtWorks, Sprite, PNG or JPEG.

## The window

- **The palette** has the arrow (choose, move and size frames), the text tool, the picture frame, the box, the oval, the line, the Gradient tool, the hand and the magnifier; then Bold, Italic, Underline, the four alignments, To front and To back, Add page, and buttons that insert a chart, a drawing and a painting. When no text is being typed, a letter selects a tool: V the arrow, T text, P picture, R box, E oval, L line, G gradient.
- **The rulers** measure from the corner of the current page, in millimetres. The margins, columns, guides and the frames' edges are drawn in their own colours, and the toolbar's Guides button hides them.
- **The properties pane** has four parts: Frame (the selected frame), Text (the text at the caret: font, size, colour, spacing, indents and tabs, and the table the caret is in), Pages (the pages near the current one) and Layout (the page's columns and guides).
- **The inspector** shows which page is current, what is selected, and its position and size in millimetres. Type in its four fields and press Return to move or resize the selection.

## The menus

The menus show their keys at the right: `^` is Ctrl and `⇧` is Shift.

| Menu | Items |
| --- | --- |
| Page | Add page, Insert after, Delete page, Duplicate page; Move to start, Move earlier, Move later, Move to end; Go to page..., Next page, Previous page; Paper and margins...; New master page, Edit master pages, Apply master page..., Page numbering... |
| Frame | Bring to front, Bring forward, Send backward, Send to back; Group, Ungroup; Lock, Unlock all; the picture's fit; the alignments; Turn left, Turn right, Flip across, Flip down; Space out across, Space out down; Text wrap round frame, No text wrap; Link text frames, Unlink text frame; Round corners, Square corners, Drop shadow, No drop shadow; Make text frame, Delete |
| Text | Bold, Italic, Underline; Larger, Smaller; the alignments; Capitals, Small capitals, Superscript, Subscript; Upper case, Lower case, Title case, Sentence case; Drop capital; Page number, New line, Column break, Page break; Sample text; Find..., Find again, Replace..., Check spelling, Word count; Insert table...; Text window (F8) |
| Font | the fonts !Publish has |
| Styles | Apply style, New style..., Change style, Delete style; Copy style, Paste style; Clear style, Keep the gradient...; Styles for, Rename style, Keep for every document, Back to the style |

## Files

| Type | Opened | Saved or exported |
| --- | --- | --- |
| Publish (&A9B), `.designcraft` | yes | saved: !Publish's own type |
| Archive (&A91): IDML | dropped on the icon bar icon | Export IDML..., EPUB..., EPUB fixed pages... |
| PNG, JPEG, GIF, BMP, TIFF, SVG, Sprite, DrawFile, PDF | dropped: into a picture frame or onto the page | page as PNG, JPEG, Sprite, Draw |
| PDF (&ADF) | | Export PDF..., PDF booklet... |
| HTML (&FAF) | | Export Web page... |
| PowerPtX (&A80) | | Export PowerPoint... |
| Ovation Pro (&B25), which Ovation Pro calls DDL | yes | Export Ovation Pro... |
| Impression (&BC5) | yes | Export Impression... |
| Text (&FFF), RTF (&C32) | | Export text..., text as RTF... |
| ArtWorks (&D94) | | Export page as ArtWorks... |

Ovation Pro's own documents (&B27) cannot be opened. Save the document from Ovation Pro as DDL, and open that. The guides to Ovation Pro and Impression Style say what is kept when a document moves between the programs.

### What becomes of gradients in an export

| Export | Gradients |
| --- | --- |
| PDF, PDF booklet, EPUB fixed pages, a page as a picture | as they are on the page |
| IDML | linear and radial ones as they are; conical becomes linear and diamond radial, and Reflected and Repeated are written out as more colours. !Publish keeps the whole gradient in the file too, and restores it when it opens the file |
| PowerPoint | linear and radial ones, on text too; PowerPoint has no conical or diamond ones like ours, so they become its nearest kind, and a message reports this |
| EPUB, web page | these contain the words, not the frames, so text with a gradient is in one colour, the mean of the gradient's colours |
| Ovation Pro, Impression | one colour for each gradient, the mean of its colours; a message reports this. In Impression a shape on its own keeps its gradient, as a picture |

## Tips

- `Documents.Samples.ROSLIN.WhatsNew` is a two-page newsletter made in !Publish, to see how frames, stories and styles are used.
- Text > Sample text is a quick way to lay out a page before the real words are ready. The words go in after the paragraph with the caret, or at the end of the text if the frame is selected, and fill the space that is left. What you have typed stays, and one Undo takes the sample away.
- Turn the guides off (the toolbar's Guides button) to see the page as it will print.
- Keep the look of a document in its styles and master pages, so that a change to a style or a master changes every page at once.
- The pointer does not change with the tool, so look at the palette to see which tool is selected.
