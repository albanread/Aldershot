# !PageTurner

!PageTurner reads electronic books, a page at a time. It opens books in EPUB format, versions 2 and 3, which is the format supplied by Project Gutenberg, many libraries and many shops. It keeps your books on a shelf, and remembers your place in each.

## The first five minutes

1. Open `Home.Documents.Samples.Books` and double-click Lamp. It is a short story of ours. Beside it are Introduction, a book about ROSLIN for newcomers, and Landing, a longer science-fiction story with pictures from our films.
2. Click SELECT on the page to turn it, and ADJUST to turn back. The wheel, Space and Page Down do the same.
3. Click the small blue number on the first page of the story. The note it refers to is shown at the foot of the page. Click again to hide it.
4. Press Ctrl-+ twice. The text becomes larger, and the pages are divided again to fit.
5. Close the window, and click !PageTurner's icon on the icon bar. The story is on the shelf. Double-click its cover, and it opens where you left it.

![A book open at a chapter, with its contents at the side](../pictures/pageturner-01.jpg)

## Common tasks

### Reading a book of your own

Double-click a file whose name ends in `.epub`, or drop it on the icon bar icon or the shelf. The book stays where it is on the disc, because the shelf only remembers it.

If you move or rename the file, open it once from its new place. It is then recognised, with your place and your bookmarks.

### Finding your way

The list at the side has three tabs:

- **Contents** shows the book's own contents. Click a line to go there, and press Backspace to return.
- **Marks** lists your bookmarks. Ctrl-B adds one at the page you are reading, and Ctrl-B at a page that has one removes it.
- **Found** lists the places where the words you looked for were found.

F5 hides the list, which leaves room for two pages side by side in a wide window.

### Finding words

Press F4, type the words and press Return. The whole book is searched, ignoring case and accents. F3 goes to the next place and Shift-F3 to the previous one. The first 500 places are listed.

### Making the page comfortable

Choose Choices from the menu. The font, the size, the space between lines, the margins, one page or two, and the paper apply to every book. Each takes effect as soon as you choose it. On White a book keeps its own colours. Cream, Grey and Night replace them with yours.

### Reading in the dark

Press F6, or click the button with a moon. The page, including its pictures, is shaded to the colour of lamplight. Press F6 again to restore it.

Choices has a slider, Warmth, which sets how deep the shade is, and Over the whole screen, which shades everything on the screen and not only the page. The light is then the same as !Display's, so you can also turn it off there, and it stays on when you leave !PageTurner.

### Copying a passage

Drag over the words, and press Ctrl-C. They are copied to the clipboard, ready to paste into any other window.

### Listening to a book

Choose Speak > All to have the book read aloud from its beginning. To begin at a sentence on the page, press Menu over it and choose Speak > From here. The sentence that you hear is shaded in yellow, the pages turn with the voice, and after a chapter comes the next. Escape stops the reading.

If you turn to another page meanwhile, you stay there and the voice reads on. Turn back to its page and it takes you along again. Numbers of notes are not read out. For more, see [Listening to a document](../guide/01-working-with-the-applications.md#listening-to-a-document).

### Taking a book off the shelf

Click its cover, press MENU, and choose Take off the shelf. Your place and your bookmarks in it are forgotten. The file is not touched.

## Keys

| Key | What it does |
|---|---|
| Page Down, Space, Right, Down | the next page |
| Page Up, Shift-Space, Left, Up | the previous page |
| Ctrl-Page Down, Ctrl-Page Up | the next chapter, the previous one |
| Home, End | the chapter's beginning, its end |
| Ctrl-Home, Ctrl-End | the book's beginning, its end |
| Backspace | back from a link or a line of the contents |
| F3, Shift-F3 | the next place found, the previous one |
| F4, Ctrl-F | find |
| F5 | the list at the side, shown or hidden |
| Ctrl-B | a bookmark here, or none |
| Ctrl-C | copy the selected words |
| Ctrl-+, Ctrl-- | larger text, smaller text |
| Ctrl-F2 | close the book |
| Escape | stops the reading, if the book is being read aloud |

## When something is wrong

**It says the book is copy-protected.** The shop that sold it has locked it, and only the shop's own program can open it. !PageTurner does not try to.

**The pages do not look as they were drawn.** Picture books and comics are often made with every page at one fixed size. !PageTurner shows their words and pictures as running text, and tells you when it opens one.

**Something is missing from a page.** Programs, sound, films and the book's own fonts are omitted, and mathematics is shown as plain letters.

**Some letters are empty boxes.** ROSLIN has no font with those characters. These are usually Chinese, Japanese or Korean.

**It says that something in the book could not be shown, and closes it.** Each book is read by its own small program, confined so that it can reach neither the network nor your files. That program failed, and only that book is affected. Your place is kept.
