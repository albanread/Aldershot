# !Clipboard

!Clipboard keeps the things you copy, so that you can paste them again later. It keeps text, pictures and files from every application, and a copy remains after the application it came from has closed.

## The first five minutes

1. Open a text file in !Edit. Select a few words and press Ctrl-C. Then select and copy some different words.
2. Click the !Clipboard icon on the icon bar. The Clipboard history window opens. Each thing you copied is a tile, with the newest first.
3. In your document, click where you want the words. Then drag the second tile into the document and let go.
4. The words are pasted there. The clipboard itself has not changed, so Ctrl-V still pastes what you copied last.
5. Now click a tile instead of dragging it. That puts it back on the clipboard, and Ctrl-V pastes it.

![The Clipboard history window, with text, a picture and files as tiles](../pictures/clipboard-01.jpg)

In most applications you can also open the window with Ctrl-Shift-V. Choose a tile with the cursor keys and press Return: the window closes, and you are back where you were typing.

## Common tasks

### Recognising a tile

Text shows its first words, with the icon of its file type. A picture is shown small, with its size. Files show their names. Below that is where the item came from and when you copied it. The tile that Ctrl-V would paste says "On the clipboard now".

### Dragging a tile into a window

Drag the tile and let go over the window:

| Where you let go | What happens |
| --- | --- |
| a field or an editor in most ROSLIN applications | the text goes in at the pointer |
| a page in !Scribe, a file in !Code or !Lem | the text goes in at the pointer |
| a cell in !Ledger | the text goes into that cell |
| a page in !Publish | the text goes in at the pointer, or into a new frame if there is no text there |
| other applications | the application takes it as it takes a file dropped there, often at its caret |
| a directory window | the item is saved there as a file |
| a tile of files | the files are given to the window, as if you had dragged them from their directory |

If the window cannot take it, the bottom of the !Clipboard window says so. The item is then on the clipboard, and you can try Ctrl-V.

### Keeping something you use often

Click the tile with ADJUST. It moves to the top of the window, under Pinned, and stays there after a restart. Click it with ADJUST again to unpin it. !Clipboard keeps the last 50 of the other items, or fewer if they are very large.

### Forgetting things

Choose a tile and press Delete to forget that one. **Clear history** forgets everything that is not pinned. **Clear all** forgets the pinned items too. It asks first, because this cannot be undone.

## Keys and the mouse

| Key or button | What it does |
| --- | --- |
| Ctrl-Shift-V | opens !Clipboard |
| SELECT, or Return | puts the tile back on the clipboard |
| ADJUST | pins the tile, or unpins it |
| cursor keys | move from tile to tile |
| Delete | forgets the tile |
| Escape | closes the window |

## Tips

- A few applications use Ctrl-Shift-V themselves, to paste: !Edit, !Terminal and the Task window. !Browser gives it to the web page, and !Lem has its own keys. Click the icon on the icon bar there.
- A password copied from !Keyring is never shown here and never kept.
- RISC OS's own applications, such as !Edit, do not say when you copy a second time. !Clipboard looks each second while you work in one, so two copies made within a second may give one tile.
- The history is kept when you restart. Only you can read it.
