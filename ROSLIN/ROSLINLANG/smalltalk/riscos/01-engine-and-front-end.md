# The engine and the front end

`!Smalltalk` consists of two programs. The front end, `!RunImage`, is a Wimp task. It owns the icon bar icon, the menus, the clipboard, the Save boxes and the error boxes, and it creates Declaritive windows on request. The engine, `.engine/Engine-<arch>`, is the MACVM virtual machine, which compiles the world and runs every line of Smalltalk. The two communicate in lines of text. Everything the user sees in a Smalltalk window is drawn by the engine, either as Declaritive controls that the front end creates for it or as pixels it writes into a shared buffer.

This chapter describes that arrangement and the `Box` class, which is the Smalltalk side of it. A program needs it only to draw in a pane or to use the engine's file services. The rest concerns only the IDE.

```mermaid
flowchart LR
    U["The user"] --> FE["Front end, !RunImage"]
    FE -- "lines, ROSApps_Send" --> BR["ROSApps broker"]
    BR -- "lines on fd 3" --> EN["Engine, MACVM"]
    EN -- "lines" --> BR
    BR -- "lines, ROSApps_Poll" --> FE
    EN -- "pixels on fd 4" --> SL["Pixel buffer, 16 slots"]
    SL --> DC["Declaritive surfaces"]
    FE --> DC
```

## The parts of !Smalltalk

| Path inside `!Smalltalk` | What it is |
|---|---|
| `!Boot` | Sets `Smalltalk$Dir`, the icon sprites, the file type &A71 and the `*Smalltalk` alias |
| `!Run` | Obeys `!Boot`, then runs `!RunImage` with the command's arguments |
| `!RunImage` | The front end, a static Linux program that is a Wimp task on ROSLIN |
| `.engine/Engine-aarch64`, `.engine/Engine-x86_64` | The engine for each processor |
| `bin/stpane` | The pane runner: runs a program in `!GamePane` or `!GraphTask` |
| `world` | The world's sources: `world.list` and the files it names |
| `boxworld` | The BOX layer: `box.list`, `00_shells.mst` to `06_roslin.mst`, and `start.mst` |
| `Examples` | Example programs |
| `Demos` | Short programs that start the world's demonstrations |
| `!Help` | The application's help text |

## How the engine starts

1. The front end opens the engine through the ROSApps broker as a slotted session, which is a session whose pixel buffer is divided into 16 slots, one for each pane.
2. It sends `session S`, with the session number; `layer DIR`, the directory of your changes, followed by `safe` when Shift is held or `-base` is given; and `start ide`, or `start run FILE CLASS ARGUMENTS` for a program.
3. The engine compiles every file that `world/world.list` names, in order, then every file in `boxworld/box.list`, then `boxworld/start.mst`, which sends `BoxStart run`.
4. `BoxStart run` says `hello`, waits for the session and the start line, compiles your changes over the world (see [the world and your changes](../guide/04-your-world.md)), and then runs the IDE or the program.

The engine compiles methods to machine code once they have run 20 times. The environment variable `MACVM_JIT` chooses another policy, and the engine sets `threshold=20` when it is not set.

## When the engine stops

When the IDE's engine stops by itself, because of an error the virtual machine cannot recover from or a stack that runs out, the front end restarts it and shows a notice in the Transcript. Whatever you accepted or filed in is kept, because it is in your layer. After three restarts that each occur within 6000 centiseconds (one minute) of the first, it stops trying and reports `Smalltalk's engine keeps stopping: Restart from the icon bar menu to try again.` A program's engine is not restarted. Instead, the front end reports `The program stopped: Smalltalk's engine ended (perhaps a stack that ran out).` and the task ends.

## Escape

Pressing Escape in any of the engine's windows sends `interrupt` to the engine. The virtual machine notices it at the next backward jump, which every loop makes, sends `boxInterrupt` to `nil`, and that signals an `Error` with the text `Interrupted (Escape)`. A loop that runs for ever therefore stops with that error, and the IDE continues.

## The lines

From the engine to the front end, each line consists of fields separated by tabs, and each field has `\\`, `\n`, `\r` and `\t` escaped. A line longer than 1000 characters is sent as pieces that start `+ `, then the rest.

| Line | Meaning |
|---|---|
| `decl create JSON` | Create a Declaritive window from the JSON spec |
| `decl set W ID PROP VALUE` | Set a property of a node in window W |
| `decl update W JSON` | Update window W from a JSON spec |
| `decl open W`, `decl close W`, `decl delete W` | Open, close or delete window W |
| `ask N decl ...` | The same, answered with `answer N TEXT`; `create` answers the window's handle, or `error` and the text |
| `ask N decl load FILE ID` | Create the window ID from a file of layouts, answered as `create` is |
| `ask N both NAME` | Ask the user what to do with the file NAME, which another program has changed. The answer is the number of the button |
| `ask N decl get W ID PROP` | Answered with the value of a property of a node in window W |
| `ask N ...` | Any other question is answered with an empty `answer N` |
| `clip TEXT` | Put the text on the clipboard |
| `paste` | Ask for the clipboard's text, which is returned as `pasted TEXT` |
| `say TEXT` | Show the text in an error box |
| `saved W PATH` | The engine has written the file of Save box W |
| `run WHERE PATH` | Run the file as a program: `wimp`, `graphtask`, `gamepane`, or `file` for the place that the file states |
| `work ID REV PATH NAME KIND` | The text ID is not saved. REV is a number that grows with each change, PATH its file, if it has one, and KIND `workspace` or `appeditor` |
| `workgone ID` | The text ID is saved, or its window is closed |
| `recovered ID [WHY]` | The text of a `recover` line is open as ID, or ID is 0 and WHY says why not |
| `restart` | Start the engine again |
| `quit` | The engine has finished |

The broker itself sends the front end `ended` when the engine's process ends.

From the front end to the engine, each line consists of fields separated by spaces, and a space inside a field is written `\s`.

| Line | Meaning |
|---|---|
| `session S` | The engine's ROSApps session |
| `layer DIR [safe]` | Where your changes are kept |
| `start ide`, `start run FILE CLASS ARGS` | What to run |
| `decl-event W KIND NAME ID VALUE NUMBER X Y [RISCOS-NAME]` | An event in one of the engine's windows. A dropped or saved file is given as a Linux path, with its RISC OS name last |
| `pasted TEXT` | The clipboard's text |
| `tool NAME` | An icon bar menu item: `workspace`, `browser`, `transcript`, `benchmarks`, `changes`, `appeditor` or `runfile`, or `appeditor:PATH` for a file given with `-app` |
| `keepcopy ID PATH` | Write a copy of the text ID, which is not saved, to PATH |
| `recover COPY PATH NAME LEAF KIND` | Open the text of the file COPY, not saved, in the tool KIND. PATH is its own file, if it had one |
| `open PATH` | A file dropped on the icon bar icon, or given with `-edit` |
| `notice TEXT` | Text for the Transcript |
| `interrupt` | Escape was pressed |
| `answer N TEXT` | The answer to an `ask` |
| `quit` | The task is quitting |

The broker adds its own lines: `page W H PPMM100 OFFSET SLOT` when a slot is bound to a surface of W by H pixels, and `shown SLOT` when its last change has been painted. The engine sends the broker `damage X0 Y0 X1 Y1 SLOT` when it has drawn.

## The Box class

### Box

- Superclass: `Object`.
- Class variables: `Pending`, `AskCount`, `Answers`, `Slots`, `Session`.
- Defined in: `00_shells.mst`, `01_box.mst`.

`Box` is the engine's link to the front end and the broker. Its primitives, numbered 900 to 913, send and receive lines and draw into the slots of the pixel buffer. Its Smalltalk methods escape and split lines, wait for answers, and allocate slots.

#### query:

```smalltalk
Box query: aString
```

Asks the engine's own services a question and answers the text of the answer, or `nil` when there is none. The question consists of a verb and its arguments, separated by tab characters. Primitive 912. The services are written in Rust in the engine, and the Browser, the layer and the file commands use them.

```smalltalk
| t |
t := String with: Character tab.
Box query: 'write' , t , '/tmp/note.txt' , t , 'Some text'.    "'ok'"
Box query: 'read' , t , '/tmp/note.txt'                        "'Some text'"
```

| Verb and arguments | Answer |
|---|---|
| `read PATH` | The file's text or, when it cannot be read, a text that starts with a quote, the path and a colon |
| `write PATH TEXT` | `ok`, or the error's text |
| `packages` | The packages of the world, one to a line |
| `classes PACKAGE` | The classes of a package |
| `methods CLASS SIDE` | A class's selectors. SIDE is 0 for the instance side, 1 for the class side |
| `source CLASS SIDE SELECTOR` | A method's source |
| `definition CLASS` | The class's definition as source |
| `implementors SELECTOR` | Each class and side that defines the selector |
| `senders SELECTOR` | Each method that sends the selector |
| `filein TEXT` | Indexes and keeps the text as your changes, and answers `ok` |
| `filein-file PATH TEXT` | Saves the text to the file and indexes its classes as the file's |
| `keep CLASS TEXT`, `reopen CLASS TEXT`, `define TEXT` | Keep an accepted method or definition |
| `owner CLASS` | The file a class was filed in from |
| `layer-open DIR SAFE`, `layer-items`, `layer-text ID`, `layer-took ID` | Open your layer and walk its items |
| `versions CLASS SIDE SELECTOR`, `version CLASS SIDE SELECTOR N`, `shipped CLASS SIDE SELECTOR`, `differences CLASS SIDE SELECTOR N`, `revert CLASS SIDE SELECTOR` | A method's versions |
| `changed CLASS SIDE` | The selectors your layer changes in a class |
| `changes`, `checkpoint NAME`, `checkpoints`, `goback NAME` | Your changes and checkpoints |
| `hold ID TEXT`, `let-go ID`, `take PATH` | Keep a text that is not saved, forget it, or read a copy of one |
| `pending`, `last-write` | The engine's own bookkeeping |

#### sendFields:

```smalltalk
Box sendFields: anArray
```

Sends one line to the front end, made of the elements' strings, escaped and separated by tabs. Programs seldom need it, but the realizer and the IDE use it.

#### stackText

```smalltalk
Box stackText
```

Answers the Smalltalk stack at the point where it is sent, as text with one frame to a line. An error handler runs where the error was signalled, so a handler can show where an error came from.

```smalltalk
[ nil foo ] on: Error do: [ :e | Transcript show: Box stackText ]
```

Class side of `Box`:

| Message | What it does |
|---|---|
| `ask: fields` | Sends `ask N` and the fields, and waits up to 40 times 250 milliseconds for `answer N TEXT`. Answers the text, or `nil`. Other lines that arrive meanwhile are kept for later. |
| `awaitSession` | Waits up to 20 times 100 milliseconds for the front end's `session S` line and answers the session number. |
| `escape: aString` | Answers the string with backslash, line feed, carriage return and tab escaped as `\\`, `\n`, `\r` and `\t`. Other control characters are dropped. |
| `fieldsOf: aLine` | Answers an `OrderedCollection` of the space-separated fields of a line from the front end, each unescaped. |
| `fontSize: z metric: n` | Answers a metric of the engine's monospaced font at a size in pixels, where 0 is the character width, 1 the line height and 2 the ascent. Primitive 909. |
| `giveBackSlot: k` | Releases a pixel slot for another pane to use. |
| `next: ms` | Answers the next line to handle, which is one kept earlier, or one from the front end within n milliseconds, or `nil`. |
| `nextLine: ms` | Answers the next line from the front end, waiting up to n milliseconds (0 not at all, negative for ever), or `nil`. Primitive 901. |
| `ownerOfSlot: k` | Answers the pane that holds a slot, or `nil`. |
| `pen: z rgb: c back: b` | Sets the font size, the text colour (16rRRGGBB) and the background (-1 for none) for `slot:text:x:y:`. Primitive 911. |
| `pending` | Answers the lines kept while an ask waited. |
| `primSend: aString` | Sends one line to the front end. Primitive 900. |
| `query: s` | Asks the engine's own services a question and answers the text of the answer. Primitive 912. |
| `rgb: r g: g b: b` | Answers the colour 16rRRGGBB. |
| `say: aString` | Asks the front end to show the text in an error box. |
| `sendFields: fields` | Sends fields to the front end, tab-separated and escaped. A line longer than 1000 characters is sent in pieces. |
| `session` | Answers the engine's ROSApps session number. |
| `session: n` | Sets the session number. |
| `slot: k blitX: x y: y w: w h: h bytes: b` | Copies BGRA pixels, 4 bytes each, top row first, into a rectangle of a slot. Primitive 907. |
| `slot: k damageX0: x0 y0: y0 x1: x1 y1: y1` | Tells the broker that a rectangle of a slot has changed, so that it is painted. Primitive 908. |
| `slot: k fillX: x y: y w: w h: h rgb: c` | Fills a rectangle of a slot with a colour, 16rRRGGBB. Primitive 904. |
| `slot: k scrollX: x y: y w: w h: h by: dy` | Moves a band of a slot up or down by n rows. Primitive 906. |
| `slot: k text: s x: x y: y` | Draws UTF-8 text in a slot with the pen, its line's top at y, and answers the advance in pixels. Primitive 905. |
| `slotHeight: k` | Answers a slot's height in pixels, or 0 when it is not bound. Primitive 903. |
| `slots` | Answers the 16 slots, each `nil` or the pane that holds it. |
| `slotWidth: k` | Answers a slot's width in pixels, or 0 when it is not bound. Primitive 902. |
| `stackText` | Answers the Smalltalk stack where it is sent, as text. Primitive 913. |
| `takeSlotFor: anOwner` | Allocates the first free slot, 0 to 15, to an owner and answers it, or `nil` when all 16 are taken. |
| `unescape: aString` | Answers a field from the front end with `\s`, `\n`, `\r`, `\t` and `\\` unescaped. |
| `widthOf: s size: z` | Answers the width in pixels of a string at a font size. Primitive 910. |
