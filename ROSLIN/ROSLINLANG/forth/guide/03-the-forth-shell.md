# The Forth shell

The Forth shell is a desktop window in which to try Forth and to write programs. You type Forth into it, the Forth compiles and runs it immediately, and the window shows the output and the data stack. It also has an editor, the program pane, in which a Forth file can be opened, edited, saved and run. It is the program `!Forth.bin.forthshell`, and it opens when you double-click `!Forth`.

The shell is a Wimp task called `Forth`, with an icon on the icon bar. The Forth runs inside it, so the shell and the Forth share one process and one session, and every word you define stays defined until you start the Forth again or leave the shell.

## The window

The window is called `Forth shell`. Along its top is a bar with four titles, `File`, `Edit`, `Run` and `Help`. Click one to open its menu. The right of the bar shows `F5 runs   Esc stops`. Under the bar are these parts:

```mermaid
flowchart TB
    subgraph W["Forth shell"]
      direction TB
      B["Bar: File, Edit, Run, Help"]
      P["Program pane: the file being edited, with line numbers"]
      O["Output: what was typed and what the Forth printed"]
      E["Entry: the Forth you are typing"]
      S["Status line: the stack and the base"]
    end
```

- **The program pane** is under the bar while a file is open in it, and takes about three fifths of the lines under the bar. It shows the file's text, with its line numbers in a gutter at the left. [Editing a file](#editing-a-file) explains how to open a file there and lists its keys.
- **The output** is under the program pane, or under the bar when no file is open. It keeps a record of each entry you ran, followed on the same line by what the Forth printed, and ` ok`, or ` compiled` while a definition is open. Errors are shown in a different colour. The output keeps the last 1000 lines and wraps long lines at the window's width. Scroll it with the scroll bar, the mouse wheel, or Page Up and Page Down.
- **The entry**, under the output, is where you type. It can hold many lines, up to 65,536 characters, and shows some of them at a time.
- **The status line**, at the foot, shows the data stack, from the bottom to the top, and the number base, such as `Stack <3> 1 2 3     base 10`. It shows up to 16 items, with `...` before them when there are more. In base 16 the items are shown in hexadecimal. While a program runs, the status line reports that instead, or reports that the program is waiting for a key or a line. While Find, Replace or Go to line asks its question, the status line shows the question.

Keys are sent to the entry or to the program pane, and a click in either gives it the keys. When a file is opened, the pane has them.

When the shell starts, the output shows a banner:

```text
Forth, the optimizing Forth, on ROSLIN: compiled as you type.
Drop a Forth file here to include it, on the entry to edit it.
help NAME (or F1): what a word does.  see NAME: its source.  words.
```

## Typing and running

Type Forth into the entry and press Return. When the entry is complete, and the caret is on its last line, Return runs it. When something is still open at the end of the entry, Return starts a new line instead, indented like the line before it, or by two spaces. These count as open:

- a colon definition, a method or a `:noname` without its `;` or `;m`;
- a `(` comment without its `)`, or a string without its closing `"`;
- an `[if]` without its `[then]`;
- a class or a structure without its `end-class` or `end-structure`.

Shift-Return and Ctrl-Return run the entry whether it is complete or not. F5 runs the entry in the same way when nothing is in the program pane. When a file is open there, F5 runs the file's text instead.

```text
: square ( n -- n*n )
  dup * ;
```

typed as two lines, is run when Return is pressed after the `;`.

The shell passes an entry to the Forth a line at a time, as if you had typed each line at the prompt. A line that leaves a comment or a string open is joined to the next. A line that leaves `[if]`, or the locals between `{:` and `:}`, open is run together with the lines that close it. All of these may therefore run over several lines.

In the output, each line is followed by what it printed:

```text
6 7 * . 42  ok
```

When a line of an entry has an error, the shell reports which line it was. Up recalls the entry with the caret on that line. When the error is in a file that the line included, the message names the file and its line, and Ctrl-E (or F8) opens the file in the program pane at that line.

### The keys of the entry

These are the keys of the entry, while it has them:

| Key | What it does |
|---|---|
| Return | Runs the entry when it is complete; otherwise starts a new, indented line |
| Shift-Return, Ctrl-Return | Runs the entry as it stands |
| F5 | Runs the text in the program pane when a file is open there; otherwise runs the entry |
| Up | Moves to the line above; on the first line, recalls the previous entry |
| Down | Moves to the line below; on the last line, recalls the next entry |
| Left, Right | Move the caret |
| Ctrl-Left, Ctrl-Right | Move the caret by a word |
| Home | Moves to the start of the line |
| Copy (End) | Moves to the end of the line |
| Ctrl-Up, Ctrl-Down | Move to the start or the end of the entry |
| Page Up, Page Down | Move through a long entry; otherwise scroll the output |
| Backspace, Delete | Delete the character before the caret |
| Tab, Ctrl-I | Completes the word before the caret from the words the shell knows; with nothing typed, inserts two spaces |
| Escape | Clears the entry; Up recalls it |
| Ctrl-U | Clears the entry |
| Ctrl-Z | Undoes the last change to the entry |
| Ctrl-E, F8 | Opens the file of the last error in the program pane, at its line |
| Ctrl-S | Saves the file in the program pane |
| Ctrl-N, Ctrl-O | New and Open, as in File's menu |
| Ctrl-Q | Quits the shell, as File's menu does |
| F1 | Shows the help of the word at the caret |

The shell remembers the last 64 entries for Up and Down, and keeps them from one session to the next in `<Choices$Write>.Forth.History`. A shell that finds no `Forth.History` reads `F66.History`, the file's name when the application was called F66.

### Completion and help

Tab completes the word that you have started to type, from the words the shell knows, ignoring case, and adds a space. When several words begin with those letters, it adds as many letters as they share, and when there are none to add it lists the words in the output.

F1 prints the stack comment of the word at the caret in the output, and for a common word what it does, such as `dup  ( x -- x x )  copies the top of the stack`. For a word you defined, the comment is the one written just after its name in the source, and the shell also reports where the word was defined:

```forth
: area ( w h -- a ) * ;    \ prints nothing
```

A word with no comment shows `(no stack comment known)`.

### The words the shell knows

The shell keeps a list of every word the Forth knows: the words you defined first, newest at the top, then the built-in words in alphabetical order. The list is not shown in the window. Tab completes a name from it, as above, and the command `words` prints it in columns in the output, with the number of words.

## The shell's commands

These are commands of the shell, not words of the Forth. Each must be an entry by itself:

| Command | What it does |
|---|---|
| `help NAME` | Prints the stack comment of `NAME` and what it does, as F1 does |
| `see NAME` | Prints the source of a word that the shell was given, and where it was defined. For one of Forth's own words there is no source to show |
| `edit NAME` | Opens the source of a word that the shell was given in the program pane, to be edited and run again |
| `edit FILE` | Opens a Forth file in the program pane, to be edited; a file that does not exist is a new one |
| `words` | Lists every word in columns, the newest first |

`see` and `words` are words of the Forth as well, and do the same work in their own way when they are part of a longer line. See [System words](../library/10-system-words.md#the-tools) and [Compiling and word lists](../library/11-compiling-and-word-lists.md#words).

## Editing a file

The program pane is the shell's editor. A file is opened in it in any of these ways:

- type `edit` and its name;
- choose New from File's menu, or press Ctrl-N, which opens an empty pane with no file until Save as gives it one;
- choose Open from File's menu, or press Ctrl-O, which opens a box, `Open a file`. Type a file's name in it and press Return, or click `Open`, or drop the file on the box from a Filer window;
- choose Recent from File's menu, which lists the last eight files opened, the newest first, by their leaf names;
- choose an example from File's menu, as described in [Examples](#examples) below;
- drop the file on the program pane or on the entry, whatever the entry holds;
- press Ctrl-E or F8 after an error in a file, which opens the file at the line that has the error;
- hold Shift down and double-click it in the Filer.

A file named in the Open box or chosen from Recent is found as the Filer would find it, by its RISC OS name or by its path. If it does not exist, the output reports this. A file named in `edit FILE` that does not exist is opened as a new, empty one.

`edit NAME` opens a word's source in the pane without a file.

The window's title names the file, such as `Forth shell: MyWords`, with a `*` at the end while it has changes that are not saved.

### The keys of the program pane

| Key | What it does |
|---|---|
| Left, Right, Up, Down | Move the caret |
| Shift-Left, Shift-Right | Move the caret, selecting from where it was |
| Ctrl-Left, Ctrl-Right | Move the caret by a word |
| Home | Moves to the start of the line |
| Copy (End) | Moves to the end of the line |
| Ctrl-Up, Ctrl-Down | Move to the start or the end of the text |
| Page Up, Page Down | Move the caret a page up or down; with Shift held, a line, selecting |
| Return | Starts a new line, indented like the line above, as far as the caret |
| Shift-Return, Ctrl-Return | Runs the pane's text |
| Backspace, Delete | Delete the character before the caret |
| Forward Delete | Deletes the character at the caret |
| Tab | Inserts two spaces at the caret |
| Ctrl-Z, Ctrl-Y | Undo and redo |
| Ctrl-U | Does nothing in the pane |
| Any other character | Is inserted at the caret, replacing the selection |

A click in the pane moves the caret there. Dragging with Select selects from where it was pressed to where it is released. Adjust extends the selection to where it is clicked. The wheel scrolls the pane while the pointer is over it, and the output elsewhere.

F5, Shift-Return in the pane, and Run in Run's menu run the pane's text, saved or not. A file's text is run as the file's, line by line as `include` would, so anything that may run over several lines in a file may do so here. When it has an error, the output names the line, as `(in line 3 of MyWords)`, and the caret moves to that line. After a fault or Escape the shell does not know the line, and the caret moves to the first.

A word's source opened there by `edit NAME` has no file. It is run as the pane's text, and an error reports which line of the pane it is in. After it has run without an error, the word is defined by that source. To keep it as a file, use Save as to give it a name.

### Saving and closing

Ctrl-S, or Save in File's menu, saves the file. Save as opens a submenu with one writable field, `Name`, holding the file's name, or `Program` for a text with no file. Type a name in it and press Return, and the pane's text is saved under that name as a file of type Forth (&A74), which becomes the pane's file.

Close the file, or Escape while the pane has the keys, closes the file. If its changes are not saved, the desktop's question is asked first, with the choices Discard, Cancel or Save. A text with no file has no Save, so choose Cancel and then use Save as. New, Open, Recent, Examples, another file dropped on the pane, `edit FILE` and Quit ask the same question.

The shell keeps a copy of the pane's text while it is not saved. If the shell stops, or the machine does, it offers the text when you next start it. Open puts it back in the pane, not saved, for you to look at. Later keeps it until the next start, and Delete removes it.

### Examples

File's Examples lists the application's examples, the files in `!Forth.Examples`, by name. When you choose one and the program pane's text is not saved, the desktop's question is asked first, and Cancel leaves everything unchanged. The Forth is then started again, as by Reset, and the example's text is placed in the program pane, with the caret at its start. It is not run. [The examples](06-examples.md) describes what each one does.

An example has no file, so nothing is saved over the application's own copy. F5 runs it. To keep a change you have made to it, use Save as, which offers the example's name. An example is not added to Recent.

## Finding, replacing and going to a line

Find, Replace and Go to line ask in the status line, as the other IDEs of ROSLIN do. Type the answer and press Return. Escape leaves the question, and the status line shows the stack again.

- **Ctrl-F** asks `Find:`. It offers the selection, if it is all on one line, or else what was looked for last. Return looks for it from the caret to the end of the text and then from its start, and selects what it finds. The hint under the entry shows `Found at line 12 (F3: the next)`, or `Not found`.
- **F3**, Find next, looks for the same again.
- **F4** asks `Replace:`, and then `Replace find with:`. Return at the second replaces every occurrence in the pane. This counts as one change, so Ctrl-Z undoes all of it.
- **Ctrl-G** asks `Go to line:`. Return moves the caret to the start of that line, or of the last line if the number is past the end.

With nothing in the program pane, Find looks in the entry and moves its caret to what it finds, and Go to line moves the entry's caret to that line. Replace works only in the program pane.

The other keys type the answer, and Backspace deletes. Go to line takes digits only. Starting a run, or closing the pane, ends a question.

## Cutting, copying and pasting

The program pane uses the desktop's clipboard, so text can be moved between it and other applications.

- **Ctrl-A**, Select all, selects the whole text.
- **Ctrl-C**, Copy, copies the selection to the clipboard.
- **Ctrl-X**, Cut, copies the selection to the clipboard and then deletes it.
- **Ctrl-V**, Paste, inserts the clipboard's text at the caret, replacing the selection. Its line ends become the pane's.

The hint under the entry reports what was done, for example `Copied 12 characters to the desktop's clipboard`. With nothing selected, Cut and Copy report that instead.

## While a program runs

While an entry runs, the desktop keeps working, because the shell lets other tasks run while the program prints, waits with `ms`, or reads the keyboard.

- **`key`** waits for a key typed in the shell's window. The status line shows `The program is waiting for a key (Escape stops it)`. Keys typed while a program runs are kept, up to 31, for `key` to read.
- **`accept`** takes a line typed in the entry. The status line shows `The program is waiting for a line: type it and press Return (Escape stops it)`. The line appears in the output when you press Return.
- **Escape** stops the running word the next time it prints, waits or reads. The shell prints `Escape`, empties the stacks, and is ready for the next entry. A word that loops without printing, waiting or reading cannot be stopped this way, so avoid such loops in the shell.

The shell is a text window and a desktop task already. A program that draws, or that opens its own windows, must be run elsewhere, with Run in.

## Running the entry elsewhere

Run in, in Run's menu, runs the program in the program pane, or in the entry when nothing is in the pane, in another place:

| Item | Runs it in |
|---|---|
| GraphTask | `!GraphTask`, which shows VDU graphics |
| GamePane | `!GamePane`, for a program that uses the game pane |
| A task window | A separate task window, which is also the place for a program that opens desktop windows |

A file in the pane is run from its file when it is saved. Otherwise the pane's text, or the entry, is written to a separate file for this.

See [Running programs](04-running-programs.md).

## Files

Drag a Forth file from the Filer onto the shell:

- dropped on the **program pane** or on the **entry**, it is opened in the program pane, whatever the entry holds;
- dropped anywhere else on the window, or on the **icon bar icon**, it is run, as if you had typed `include` and its name.

A file that is dropped is run whole, as `include` would run it. When it has an error, the shell prints the number of the line, and Ctrl-E opens the file there. After a fault or Escape the line is not known, and the shell reports line 1.

A file dropped while a program runs is not included, and the shell reports this.

## The menus

Four menus open from the bar at the window's top. Click a title, or press Menu on the window to open File's. The icon bar icon's menu, `Forth`, has the four as submenus.

File's menu:

| Item | What it does |
|---|---|
| New Ctrl-N | An empty program pane, with no file |
| Open... Ctrl-O | The Open box: a file's name, or a file dropped on it |
| Recent | The last eight files opened, the newest first |
| Examples | The application's examples; choosing one starts the Forth again and opens it in the program pane |
| Save Ctrl-S | Saves the file in the program pane |
| Save as | Saves the pane's text under a name you type |
| Close the file | Closes the file in the program pane |
| Quit Ctrl-Q | Stops any running word and ends the shell |

Edit's menu:

| Item | What it does |
|---|---|
| Undo Ctrl-Z | Undoes the last change in the entry, or in the program pane when it has the keys |
| Redo Ctrl-Y | Repeats, in the program pane, the change that Undo undid |
| Cut Ctrl-X | Copies the pane's selection to the clipboard, then deletes it |
| Copy Ctrl-C | Copies the pane's selection to the clipboard |
| Paste Ctrl-V | Inserts the clipboard's text at the caret in the pane |
| Select all Ctrl-A | Selects all the pane's text |
| Clear the entry Ctrl-U | Empties the entry |
| Clear the output | Empties the output |
| Find... Ctrl-F | Asks in the status line what to find |
| Find next F3 | Finds it again |
| Replace... F4 | Asks what to find and what to replace it with |
| Go to line... Ctrl-G | Asks for a line's number |

Run's menu:

| Item | What it does |
|---|---|
| Run F5 | Runs the text in the program pane, or the entry when nothing is in the pane |
| Stop Esc | Stops the running word |
| Reset | Starts a new Forth with only the built-in words and prints the banner again |
| Reset and run | Starts the Forth again, then runs the pane's text |
| Run in | Runs the program in GraphTask, the game pane or a task window |
| Next error F8 | Opens the file of the last error at its line |

Help's menu:

| Item | What it does |
|---|---|
| Help on word F1 | Prints the help of the word at the caret |
| Keys | Prints the shell's keys in the output |
| Manual | Opens this manual |
| About | A box about the shell |

An item that cannot be used at the moment is shaded: Save when the pane's text has no file, Cut and Copy when nothing is selected, Reset and Reset and run while a program runs, Stop when none does. Clicking Select on the icon bar icon brings the window to the front, and opens it again if it was closed.

## Starting again

`bye` in the shell does not end the shell. It starts a new Forth, with only the built-in words, and prints `bye: the Forth is started again`. Use it, or Reset in Run's menu, to remove everything you have defined. Reset and run does that and then runs the pane's text. To end the shell, choose Quit from File's menu, or press Ctrl-Q.

## Starting the shell with a file

The shell can be started with a file to include, or with a file to edit:

```text
*Run <Forth$Dir>.bin.forthshell MyWords
*Run <Forth$Dir>.bin.forthshell -edit MyWords
```

Double-clicking `!Forth` runs `!Forth.!Run`, which starts the shell with any file name passed to it.

## The shell's test record

When the system variable `Forth$Dump` holds a Linux path, the shell writes its state to that file after each run: a `BAR` line giving the bar's position, a `STATUS` line, a `WORDS` line with the number of words and the newest, a `FILE` line for the file in the program pane, the place of the caret in the entry and in the pane, the pane's selection and its place in the window, the hint, the entry and the pane's text, then `OUTPUT` and the output's lines. ROSLIN's tests use it, and it is not needed for normal use.

## Limits

| Item | Limit |
|---|---|
| Output | 1000 lines of up to 400 characters |
| Entry | 65,536 characters |
| Program pane | No limit set by the shell |
| Changes undone in the entry | 40 |
| History | 64 entries |
| Recent files | 8 |
| Examples listed | 32, in alphabetical order |
| Keys kept for `key` | 31 |
| Stack items shown | 16 |
| Words the shell keeps | 16,384 bytes of built-in names |
| Window | 104 columns by 30 lines when it opens, smaller on a small screen |
