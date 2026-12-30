# The IDE

The `!Scheme` window is an integrated development environment (IDE), with a structured editor for Scheme source above and a REPL below. A REPL is a read-evaluate-print loop, in which you type a form, Scheme evaluates it, and the value is shown. This chapter describes the window, its menus and keys, and how the editor and the REPL behave.

## The window

The window has three parts, from top to bottom.

1. The toolbar contains the buttons Run, Eval form, Stop and Clear REPL, and at its right the status, which shows `Chez Scheme` until the engine is ready, then `Ready`, or `Running (Escape stops)` while an evaluation runs.
2. The tab strip shows one tab for each open buffer, and a `+` button that opens a new one. When there are more than 8 buffers, a `»` button lists the rest.
3. The editor fills the upper part and the REPL the lower part. The divider between them can be dragged, from 12 % to 90 % of the height. Double-clicking the divider returns it to 62 %. A line above the divider shows the buffer's name, the caret's line and column, and `not saved` when that is so.

The window's title is `Scheme:` followed by the name of the active buffer, with ` *` after it while the buffer is not saved. The editor and the REPL are drawn by the engine, in the DejaVu fonts of the Scheme tree, and the front end shows the picture.

## The toolbar

| Button | Key | What it does |
|---|---|---|
| Run | Ctrl-R | Evaluates the whole active buffer, form by form. The REPL shows `; run buffer` first. |
| Eval form | Ctrl-Return | Evaluates the selection, or the top-level form around the caret when there is no selection. The REPL shows the form, on one line, after `;`. |
| Stop | Escape | Stops the evaluation that is running. |
| Clear REPL | Ctrl-K | Clears the REPL's transcript. |

## The menus

Press MENU over the window to open its menu.

| Menu | Items |
|---|---|
| File | New buffer (Ctrl-T), Save (F3), Close buffer (Ctrl-W) |
| Edit | Undo (Ctrl-Z), Redo (Ctrl-Y), Cut (Ctrl-X), Copy (Ctrl-C), Paste (Ctrl-V), Select all (Ctrl-A), Find (Ctrl-F), Find next (Ctrl-G), Comment (Ctrl-/) |
| Structure | Forward form (Ctrl-Right), Back a form (Ctrl-Left), Select form (Ctrl-Up), Wrap in ( ) (Ctrl-Shift-W), Splice (Ctrl-Shift-S), Raise (Ctrl-Shift-R), Slurp (Ctrl-Shift-Right), Barf (Ctrl-Shift-Left), Indent (Tab) |
| Eval | Run buffer (Ctrl-R), Eval form (Ctrl-Return), Clear REPL (Ctrl-K), Stop (Escape) |
| Run in | The REPL (Ctrl-R), A task window (the command), GraphTask, GamePane |
| Samples | Primes, Queens, Words |
| View | Editor (Ctrl-E), REPL (Ctrl-L), Bigger text, Smaller text, Light, Dark |
| Quit | Ends `!Scheme` and its engine. |

The Run in items other than The REPL run the saved file of the active buffer somewhere else. [Running programs](03-running-programs.md) describes them. A sample is copied into `Documents.Scheme` in your home directory, and the copy is opened in a new tab, so the original stays as it is. If the copy is there already, it is opened with any changes you have made. Bigger text and Smaller text change the size of the IDE's text by one point at a time, from 12 to 20 points. Light and Dark change the colours, and the choice is remembered.

## Keys

Ctrl with a letter, a digit, `/`, `=` or `-` is the IDE's command key. The editor's structural commands use Ctrl with the arrows and Ctrl-Shift with W, S and R.

### Keys for buffers and focus

| Key | Action |
|---|---|
| Ctrl-T | Opens a new, empty buffer. |
| Ctrl-W | Closes the active buffer. If it is not saved, a box offers Save, Discard and Cancel. The last buffer left stays open. |
| Ctrl-1 to Ctrl-9 | Switches to buffer 1 to 9. |
| Ctrl-S | Saves the active buffer to its file. For a buffer without a file, it opens the save box. |
| F3 | Opens the save box. |
| Ctrl-E | Puts the caret in the editor. |
| Ctrl-L | Puts the caret in the REPL. |
| Ctrl-K | Clears the REPL. |
| Escape | Stops a running evaluation. |

### Editing keys

| Key | Action |
|---|---|
| Arrows, Home, Copy (End), Page Up, Page Down | Move the caret; with Shift, extend the selection. |
| Alt-Left, Alt-Right | Move by a word. |
| Alt-Up, Alt-Down | Move the current line up or down. |
| Alt-Backspace | Deletes the word before the caret. |
| Backspace, Delete | Delete the character before or after the caret. |
| Return | Starts a new line. |
| Tab | Indents the line, or every line of the selection, to Scheme's layout. |
| Ctrl-Z, Ctrl-Y | Undo and redo. Ctrl-Shift-Z is redo too. |
| Ctrl-X, Ctrl-C, Ctrl-V | Cut, copy and paste, through the RISC OS clipboard. |
| Ctrl-A | Selects everything. |
| Ctrl-D | Duplicates the current line. |
| Ctrl-Shift-K | Deletes the current line. |
| Ctrl-/ | Comments or uncomments the line or the selection with `;`. |
| Ctrl-F | Starts a search for the text you then type. |
| Ctrl-G, Ctrl-Shift-G | Find the next or the previous match. |

### Structural editing keys

Scheme code is made of s-expressions, which are atoms such as numbers and symbols, and lists in parentheses or square brackets. The structural keys work on whole s-expressions, which keeps the brackets balanced.

| Key | Action |
|---|---|
| Ctrl-Right | Moves past the next s-expression. |
| Ctrl-Left | Moves back over the previous s-expression. |
| Ctrl-Up | Selects the enclosing s-expression. Pressed again, it selects the one around that. |
| Ctrl-Shift-W | Wraps the s-expression at the caret, or the selection, in a new pair of parentheses. |
| Ctrl-Shift-S | Splices: removes the parentheses around the caret, keeping their contents. |
| Ctrl-Shift-R | Raises: replaces the enclosing list with the s-expression at the caret. |
| Ctrl-Shift-Right | Slurps: moves the closing parenthesis of the list at the caret past the next s-expression. |
| Ctrl-Shift-Left | Barfs: moves the closing parenthesis back before the list's last s-expression. |

### The mouse

| Action | Effect |
|---|---|
| Click SELECT | Places the caret, in the editor or the REPL, and gives that pane the focus. |
| Drag SELECT | Selects text. |
| Click ADJUST | Extends the selection to the pointer, as Shift-click does. |
| Double-click | Selects a word. |
| Triple-click | Selects the whole top-level form. |
| Drag the divider | Changes the heights of the editor and the REPL. |

## Work that is not saved

Closing the window hides it and keeps the buffers. A click on the icon bar icon shows it again. Quit, and shutting down the desktop, ask about buffers that are not saved, with Save, Discard and Cancel.

`!Scheme` keeps a copy of each buffer that is changed and not saved. If it stops, or the machine does, it offers them when you next start it. Open puts each in a buffer, not saved, for you to look at. If only Scheme itself stops, which a program can cause, the window stays and offers them at once, and Open starts Scheme again.

## Searching

Ctrl-F starts a search in the editor. The characters you type then form the text to find, and the editor moves to the first match. Return moves to the next match and Shift-Return to the previous one. Backspace deletes the last character typed. Any other key ends the search and then has its usual effect. Escape does not end a search, because in `!Scheme` it always stops evaluation instead.

## The REPL

The REPL's input line starts with the prompt `> `. Type a form and press Return. If the brackets of what you have typed balance, the form is evaluated. Otherwise, Return starts a new line of the same input. Shift-Return always starts a new line. Up, on the first line of the input, and Down, on its last, step through the forms entered earlier.

The REPL shows, in order:

- what the program writes to the current output and error ports, a whole line at a time as it is written;
- the value of the last form, written as [`write`](../library/10-reading-and-writing.md#write) writes it, unless it is the unspecified value, which definitions return;
- a condition, in red, in the words of [`display-condition`](../language/09-errors-and-conditions.md#display-condition), when the evaluation fails.

```scheme
> (define (square x) (* x x))
> (map square '(1 2 3))
(1 4 9)
> (car '())
Exception in car: () is not a pair
```

When Eval form fails, the form in the editor is underlined, so you can see which one it was. The underline is removed by the next evaluation that succeeds.

## Evaluation

Each evaluation reads the forms one at a time and evaluates each in the interaction environment, the REPL's top level. A definition made in one evaluation is visible in the next, whether it came from the editor or the REPL. When a form raises a condition that nothing handles, the rest of the forms are not evaluated, but the engine keeps running.

While Scheme evaluates, the status reads `Running (Escape stops)`, and the editor still accepts keys. Escape or the Stop button stops the evaluation at its next timer tick, and the REPL shows `Interrupted (Escape or Stop)`. A loop such as `(let loop () (loop))` can be stopped this way. Code that disables interrupts, such as a [`critical-section`](../library/14-threads-engines-and-interrupts.md#critical-section), cannot be stopped until it ends.

Calls of [`exit`](../library/11-files-and-the-system.md#exit), [`reset`](../library/11-files-and-the-system.md#reset) and [`break`](../library/14-threads-engines-and-interrupts.md#break) end the evaluation, not the engine. The REPL shows `exit: the engine stays; quit !Scheme to end it`, `reset` or `break`. To end the engine, quit `!Scheme`.

## Saving

If another program changes a file that is open in a buffer, as `!Code` or a script may, the buffer is read again, and the REPL reports this. If you have changed the buffer, Ctrl-S asks first. Keep mine writes your version, Take the file's discards your changes, and Keep both saves your version beside the file, with `-mine` after its name. Cancel writes nothing.

F3, and Ctrl-S on a buffer without a file, open the RISC OS save box. Type a name, or drag the file icon to a Filer window. A name with no file type and no extension is given the type &ED1, as a `,ed1` suffix. When the save succeeds, the REPL shows `; saved` and the path. When it fails, an error box shows `The file could not be saved: the REPL says why.`, and the REPL shows the reason.

Ctrl-S on a buffer that has a file saves it there, without the save box.

## The clipboard

Cut and Copy put the text on the RISC OS clipboard, so other applications can paste it. Paste inserts the text from the RISC OS clipboard. Text passes between the window and the engine as Latin-1 on the RISC OS side and UTF-8 on the engine's side. A character outside Latin-1 that the engine shows reaches RISC OS as `?`.
