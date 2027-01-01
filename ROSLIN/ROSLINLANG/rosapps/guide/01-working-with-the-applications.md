# Working with the applications

Most of the applications in this book are ROSAPPS applications. Each one consists of the same shell, which provides its windows, menus, toolbar and dialogue boxes, and its own engine, which holds the document and draws it. The parts described in this chapter are therefore the same in all of them, and their guides describe only what each application adds.

The others are programs of their own, with their own windows, menus and keys: !Draft, !PDF, !PageTurner, !Postbag, !Purlin, !Trammel, !Snazzy, !FlickBook, !Clipboard, !CloseUp, !Daybook, !Contacts, !TimePlanner, !Tango, !Stowage, !Cards and the Task window. Their guides describe them in full.

## Starting an application

Double-click the application in a Filer window, for example `Apps.Office.!Scribe`. `Apps` shows the applications in folders, such as Office, Media and Tools. The application's icon appears on the icon bar, and most applications open a window immediately, showing either a sample document (!Scribe, !Trace, !Present, !Ledger) or a new, empty one.

An application can also be started by double-clicking one of its documents, or by dragging a document to its icon on the icon bar or to one of its windows.

Click Select on the icon for a new document. Each document has its own window, and an application can have many open at once.

## The icon bar menu

Click Menu on the application's icon:

![The icon bar, with !Scribe's icon on the right](../pictures/iconbar.jpg)

| Item | What it does |
| --- | --- |
| Info | the application's name, what it is for, its author and version |
| Help... | opens the application's guide, its chapter of this book, in !Browser |
| New | opens a new document, as Select on the icon does |
| Documents | lists the documents open in this application. Choose one to bring its window to the front |
| Quit | ends the application. If a document has unsaved changes, it asks first |

## The document window

![!Scribe's window, with its sample document](../pictures/scribe-01.jpg)

A document window has these parts. Not every application has all of them, and each guide lists the parts its application has.

- **The toolbar**, along the top: Info, New, Save and Print; Cut, Copy and Paste; Undo and Redo; the rulers, guides and grid; Zoom out, Actual size and Zoom in; and the properties pane's switch. Some applications add their own button at the right (!Present's Show, !Movies' Export).
- **The palette**, down the left: the tools at the top, and below them the action buttons, which act on the document immediately (Bold, Align left, a new slide). Click a tool to choose it. It stays chosen until you choose another.
- **The rulers**, along the top and the left of the page, in millimetres. View > Rulers shows and hides them.
- **The page**, in the middle: the document itself. It is scrolled with the window's scroll bars.
- **The properties pane**, on the right: the settings for the selected item, or for the document when nothing is selected. The buttons along its top choose a part of it. Some buttons are pictures. For example, a bin deletes, and two squares move the item in front or behind. !Help names each. If the pane has more than will fit, it has a scroll bar. Drag its right edge to make it wider or narrower, or its left edge to take the room from the document's window. The pointer becomes a left and right arrow over each edge. The application remembers the width. View > Properties, or the toolbar's last button, shows and hides it.
- **The inspector**, along the foot: what is selected, where the pointer is, and, in some applications, fields for the selection's position and size (X, Y, W and H) and its colour. To change the document, change a field here and press Return.

With !Help running, hold the pointer still over any part of the window, and !Help describes what it is for and what a click does.

## The menus of a document

Click Menu over the page. The first three menus are the same in every application:

| Menu | Items |
| --- | --- |
| File | Save, Save as..., Print, then Export ... for each format the application can write |
| Edit | Undo, Redo, Cut, Copy, Paste, Select all |
| View | Rulers, Guides, Grid, Zoom in, Zoom out, Actual size, Properties. Some applications add their own views at the end |

The application's own menus follow. Items that cannot be used at the moment are shaded, and an item that is on, such as View > Rulers, is ticked.

## Saving a document

1. Press F3, or choose File > Save as..., or click the toolbar's Save button for a document that has never been saved. The Save as box opens.

   ![The Save as box](../pictures/saveas.jpg)

2. Type a name for the document in place of the one shown (Ctrl-U clears it).
3. Drag the file's icon from the box to a Filer window. The document is saved there, and its window's title becomes its name.

Instead of dragging, you can type a full name in the box, which is the directory as a Filer window's title shows it, followed by a full stop and the name. A directory in your Home can be given in short: `Home.Letters.Staff` and `Letters.Staff` both save Staff in the directory Letters. Then click OK or press Return.

Once a document has a name, **Ctrl-S**, File > Save and the toolbar's Save button save it again in the same place, without opening a box. While a document has unsaved changes, its title ends with ` *`.

## Opening, exporting and printing

- **To open** a document, double-click it in a Filer window, or drag it onto the application's icon or one of its windows. Each guide lists the types its application opens. Some applications also open files of other types as a new document (a picture opened in !Trace, for example). Others insert a dropped file into the front document (a picture dropped on a !Scribe page goes into the text where you drop it).
- **To export** a document in another format, choose File > Export, then the format. A Save as box opens for the exported file, which is saved as above. The document itself keeps its own name and type.
- **To print** a document, press Ctrl-P, choose File > Print, or click the toolbar's Print button. It is sent to the printer chosen in !Printers.

## Listening to a document

An application with **Speak** in its menu reads its text aloud. !Scribe, !Books, !PageTurner and !PDF have it.

| Speak > | What it does |
|---|---|
| Selection | reads the text you have selected. It is grey in !PDF, where no text can be selected |
| From here | reads from the caret to the end. On a page that you only read, in !Books, !PageTurner and !PDF, from where you pressed Menu |
| All | reads all of it |
| Stop | stops the reading. Escape does too |

The sentence you hear is shaded, and the window moves to keep it in view. You can go on working while you listen. Closing the window stops the voice, and so does starting to read something else.

The voice is Kanti Tiny, and it speaks English. It is as loud as the desktop's volume, and comes from the same output as other sounds. It runs on your own machine, and what you listen to stays there.

A heading is followed by a longer rest, a table is read a row at a time, and a picture is read by its description. A program in a manual is only named, so that you do not have to listen to it. To hear it, select it and choose Selection.

A book in !PageTurner is read chapter by chapter, and a document in !PDF page by page. The pages turn with the voice. If you turn to another page meanwhile, you stay there and the voice reads on. Turn back to its page and it takes you along again.

## Closing a document

Click the window's close icon. If the document has unsaved changes, a box asks whether to save them, discard them or cancel. Return saves and Escape cancels. Quit and shutting down the desktop ask in the same way, and state how many documents there are.

## Work that was not saved

While a document has unsaved changes, the application keeps a copy of it, and makes the copy again at most once a minute while you work. If the application or the computer stops before you save, the window **Work that was not saved** opens when you next start the application. If only the application's engine stops, it opens at once. It lists each document, with the time of its last change.

- **Open** opens the document that is selected, with your changes in it. When there are several, **Open all** opens them all.
- **Later** closes the window and keeps the copies. They are offered again at the next start.
- **Delete...** deletes the copy that is selected.

Your own file stays as you last saved it until you save the document again.

!DataExplorer and !Antiquity keep no copies. Commit your changes in the one, and save the game in the other. !Movies keeps copies in a way of its own, which [its guide](../apps/movies.md#tips) describes.

## Choices

Each application remembers how its last document was shown: whether the rulers, the guides, the grid and the properties pane were shown, the zoom, and how wide you made the properties pane. A new window opens with the same settings. They are kept in `Choices.<application>` in your Home.

## Keys

These keys belong to the shell and work in every application. Each guide adds its own.

| Key | What it does |
| --- | --- |
| F3 | opens the Save as box |
| Ctrl-S | saves the document again in the same place |
| Ctrl-P | prints the document |
| Ctrl-Z, Ctrl-Y | undo and redo (also the Edit menu and the toolbar) |
| Ctrl-X, Ctrl-C, Ctrl-V | cut, copy and paste, using the desktop's clipboard, so text can be moved between applications. [!Clipboard](../apps/clipboard.md) keeps what you copied, to paste again |
| Ctrl-U | in a field or the Save as box, clears what is typed |
| Escape | stops the reading, if a document is being read aloud; otherwise cancels a box, or stops what the current tool is doing |

## When something goes wrong

- If an application reports that it cannot start its engine, the application's `Engine-x86_64` file (or `Engine-aarch64`) is missing, because the application was not installed completely. Install it again with !Install.
- If Help... reports that the guide could not be opened, either the manuals or !Browser were not installed. The application's own `!Help` file describes what the application does. To read it, Shift-double-click the application in a Filer window to open it as a directory, and double-click `!Help`.
