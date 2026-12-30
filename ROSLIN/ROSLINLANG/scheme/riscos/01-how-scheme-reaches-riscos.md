# How Scheme reaches RISC OS

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. Its applications are Linux processes, and a window server plays the part of the RISC OS window manager, the Wimp. Chez Scheme runs on ROSLIN as a Linux program, the engine, which is not itself a desktop task. Everything it does on the desktop goes through the front end, `!Scheme`'s `!RunImage`, which is a desktop task. This chapter describes that arrangement and what it means for a program.

## The two processes

The front end is a Wimp task. It creates its windows with Declaritive, ROSLIN's widget library, which lays out a window from a JSON description. It starts the engine through ROSAPPS, ROSLIN's engine link, which gives the engine two file descriptors: descriptor 3, a socket for lines of text each way, and descriptor 4, a shared picture into which the engine draws the IDE. The engine writes a new picture only after the last one has been shown. The front end reads the engine's lines whenever the Wimp tells it, through its poll word, that lines have arrived.

```mermaid
sequenceDiagram
    participant U as You
    participant F as Front end
    participant E as Engine
    U->>F: a key, a click, a menu choice
    F->>E: key, char, mouse or menu line
    E->>E: the IDE acts, and Scheme evaluates
    E-->>F: damage, title, status lines
    F-->>U: the window redrawn
    E-->>F: decl or ask lines from Scheme
    F-->>E: answer N TEXT, decl-event lines
```

Inside the engine, the IDE runs on one thread and Chez Scheme on its worker thread, so the editor keeps working while Scheme evaluates. Output reaches the REPL a line at a time, and the picture is redrawn at most ten times a second while Scheme runs.

## The line protocol

Every line is text, with fields separated by spaces, or by tabs where the tables show `\t`. A space inside a field is written `\s`. A line longer than the link can carry, 1024 bytes, is sent as `+ PIECE` lines of at most 900 bytes followed by its last piece. The front end works in Latin-1, RISC OS's character set, and the engine in UTF-8, and the front end converts in both directions.

From the front end to the engine:

| Line | Meaning |
|---|---|
| `key VK MODS` | A key, as a Windows virtual-key code and modifier bits: 1 Shift, 2 Ctrl, 4 Alt, 8 the command key. |
| `char CODE` | A character typed. |
| `mouse OP X Y BUTTON MODS` | The pointer, in pixels from the top left of the picture. |
| `menu OPCODE` | A menu or toolbar command. |
| `open PATH` | A file to open in a new tab, as a Linux path. |
| `saveas PATH` | The save box's answer. |
| `theme light` or `theme dark` | The colours. |
| `paste+ PIECE`, `paste. PIECE` | The clipboard's text, escaped, in pieces. |
| `break` | Stop the evaluation running. |
| `savenext 1` or `savenext 0` | Save the active buffer, or the first buffer that is not saved. |
| `closetab` | Close the active buffer without asking. |
| `savecopy PATH` | Write the active buffer to `PATH` for another program to read. The buffer stays not saved. |
| `keepcopy ID PATH` | Write buffer `ID` to `PATH`, as a copy kept in case of a fault. |
| `recover COPY PATH NAME` | Open the kept copy at `COPY` in a buffer, not saved, for the file `PATH`. |
| `answer N TEXT` | The answer to the engine's question `N`. |
| `decl-event W KIND NAME ID VALUE NUMBER X Y` | An event of one of the program's windows. |

From the engine to the front end:

| Line | Meaning |
|---|---|
| `hello scheme 1` | Sent once, at the start. |
| `title TEXT`, `path PATH` | The active buffer's name and file, `-` for none. |
| `status TEXT` | The toolbar's status. |
| `saveas NAME` | A Save with no file: open the save box. |
| `saved PATH`, `saveerror PATH` | The result of a save. |
| `unsaved N FRONT NAME` | How many buffers are not saved, 1 if the active one is among them, and the name of the first. |
| `closeask` | Ctrl-W on a buffer that is not saved: ask what to do. |
| `savednext ok`, `savednext name`, `savednext stop`, `savednext failed TEXT` | The result of `savenext`: saved, a name is needed, cancelled, or failed. |
| `savedcopy PATH` | The result of `savecopy`. |
| `work\tID\tREV\tPATH\tNAME`, `workgone\tID` | Buffer `ID` has changes not saved, at revision `REV`, or has them no more. |
| `recovered\tID`, `recovered\t0\tTEXT` | The result of `recover`: the new buffer, or the reason that it failed. |
| `clip+ PIECE`, `clip. PIECE` | Text copied, for the RISC OS clipboard. |
| `damage X0 Y0 X1 Y1` | The part of the picture that changed. |
| `decl\t...` | A window request from Scheme, with tab-separated fields. |
| `ask\tN\t...` | A question from Scheme or the IDE, which the front end answers with `answer N TEXT`. |

Scheme reaches this protocol through [`%box-send`](../library/20-roslin-library.md#box-send) and [`%box-ask`](../library/20-roslin-library.md#box-ask). The front end answers four kinds of question. A `decl` question is a window request, which it carries out. It answers a `swi` question with the error `err,0,SWIs from the engine are not on ROSLIN yet`, and a `gp` question with `no game pane: not on ROSLIN yet`. The IDE itself asks a `both` question, when a buffer is saved and another program has changed its file. The front end shows the box that [Saving](../guide/02-the-ide.md#saving) describes, and answers with the number of the button. Any other question receives an empty answer. If no answer arrives within 30 s, [`%box-ask`](../library/20-roslin-library.md#box-ask) returns `#f`.

## What a program can do

| Need | How | Where it works |
|---|---|---|
| Files | Scheme's ports, with Linux paths | Everywhere |
| Windows | The [Declaritive library](04-declaritive-windows.md) | In the IDE |
| Drawing | The [game pane library](05-game-pane.md) | In `!GamePane` and `!GraphTask` |
| System calls | The [riscos library](03-swis.md) | Not on ROSLIN: every SWI returns an error |
| Environment variables | [`getenv`](../library/11-files-and-the-system.md#getenv), [`putenv`](../library/11-files-and-the-system.md#putenv) | Everywhere: these are the Linux process's variables |
| Other programs | [`system`](../library/11-files-and-the-system.md#system), [`process`](../library/11-files-and-the-system.md#process) | Everywhere a Linux shell exists |

RISC OS's own system variables, such as `Wimp$State`, are kept by ROSLIN's RISC OS layer and read with SWIs. The engine cannot read them, because SWIs from the engine are refused, so [`riscos-var`](03-swis.md#riscos-var) returns `#f` for every name.

## The run targets

When a program runs in a task window, in `!GraphTask` or in `!GamePane`, it runs in a second engine started as a plain command, with no front end. [`%box-send`](../library/20-roslin-library.md#box-send) then returns `#f` and [`%box-ask`](../library/20-roslin-library.md#box-ask) returns `#f` immediately, so the Declaritive and riscos libraries report that there is no front end. The environment variable `ROSLIN_TARGET` identifies the pane a program is in, as `gamepane` or `graphtask`, and is not set elsewhere. The game pane library reads it with [`gp-where`](05-game-pane.md#gp-where).
