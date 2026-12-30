# Acorn OLE: specification

Acorn OLE (Object Linking and Embedding) is the RISC OS protocol by which
a document holds a part, such as a chart, a drawing, a photograph or a
sprite, and has another program edit it. The client writes the part to a
scrap file and offers it. A server takes the offer, opens the file, and
says each time it has saved it. The client reads the file back and draws
the part again. Either side ends the session. In ROSLIN the ROSAPPS shell
is both client and server, the engines decide what a part is and read it
back, and RISC OS's own !Draw and !Paint are servers through a small
library in rlib. This document states what each shall do, in EARS
(section 3.1), one behaviour to a requirement.

It sits under [K14, ROSAPPS](../../../ROSLINSPEC/key/K14-rosapps.md), whose
section 8.14 is the design of the shell's part and states the
requirements at a higher level (K14-Rnn).
docs/OLE.md is the longer account: the messages'
blocks, what Acorn's clients do, and what was found and done.
[K09](../../../ROSLINSPEC/key/K09-risc-oslib.md) covers rlib and the staging
of RISC OS's sources, the OLE server's among them. Every
requirement here refines one of K14's, says which, or covers a behaviour
K14 or docs/OLE.md describes without a requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the shell's OLE, as client and as server: the messages, the sessions, the scrap folder, starting a server, writing a part back | `apps/rosapp/rosapp.cpp` (ROSLIN): `ole_kind()` to `ole_message()`, the `oleedit`, `oleshow` and `oleopen` lines, `ole_open()`, `message()`, and the OLE parts of `show_title()`, `delete_doc()`, `close_doc()`, `load()`, `save_doc()`, `doc_event()` and the main loop |
| the OLE server for RISC OS's own programs | `rlib/olesrv.h`, `rlib/olesrv.c` (ROSLIN), built into `rlib.a` by the `Makefile` |
| !Draw and !Paint as servers | the OLE patches in `tools/rlib-stage.py` for !Draw, !Paint's own sources in `apps/paint/src`, and `apps/draw/!Boot,feb`, `apps/paint/!Boot,feb` (ROSLIN) |
| the `OLEServer$Type_XXX` lines of a generated application | `ole_servers()` and `write()` in `tools/rosapp-config.py` (ROSLIN) |
| the engines as clients | `publish-engine/src/` (`chart.rs`, `drawing.rs`, `picture.rs`, `fit.rs`, `images.rs`, `panes.rs`, `main.rs`), `present-engine/src/main.rs`, `scribe-engine/src/main.rs`, under `rosgd/ports/rosapps/` (BOX); and `src/logo/crates/logo-engine/src/main.rs` |
| the paper a drawing or a painting is edited on | `rosgd/ports/rosapps/libs/picture/src/paper.rs` (BOX) |
| a RISC OS file kept in a picture | `rosgd/ports/rosapps/libs/drawing/src/part.rs` (BOX) |
| the servers' declarations | `shell/!Ledger/!Boot,feb`, `shell/!Trace/!Boot,feb`, `shell/!Palette/!Boot,feb`, and `ole_types` in `shell/!Canvas/Canvas.mojo` and `shell/!Code/Code.mojo`, under `rosgd/ports/rosapps/` (BOX) |

BOX is ROSLIN's predecessor. The engines are in its source tree.

Out of scope, each covered elsewhere or to have a specification of its
own: BOX's own shell, `shell/rosapp.mojo`, which ROSLIN does not run and
whose offer still names the client before a `>` (section 9); the engine
link and the shell's other lines ([K14](../../../ROSLINSPEC/key/K14-rosapps.md));
Declaritive's surface, which turns a double click into `dclick`
([K13](../../../ROSLINSPEC/key/K13-declaritive.md)); `*WimpTask` and
`os_start_task()` running `/<App$Dir>` as `*Run`, and the start token's
hand-over ([libriscos/spec/os.md](../../libriscos/spec/os.md)); wimpd's
delivery of messages and recorded messages
([wimpd/spec.md](../../wimpd/spec.md)); runarm32 and runarm26, under which
Ovation Pro and Impression run; the rest of rlib and the staging of
RISC OS's sources ([K09](../../../ROSLINSPEC/key/K09-risc-oslib.md)); and how
the engines draw a chart, an SVG or a sprite.

## 2. Terms

K14 1 and 5.6 name the four messages. This document adds:

| term | meaning |
|---|---|
| a part | a piece of a document that another program edits as a file: a chart's data, a drawing, a picture, a Draw file or a sprite file |
| the client | the program whose document holds the part |
| the server | the program that edits the part |
| a session | one part being edited: its handle, its file, its type and, once one has answered, its server |
| the handle | the word at +52 of an offer that names a session, chosen by the client |
| an offer | a Message_OLEOpenSession |
| the format | the word at +48 of an offer (section 6) |
| the scrap folder | `ROSAppsOLE` in `Wimp$ScrapDir`, or the fall-back of OLE-R26 |
| the scrap file | the file in the scrap folder that holds a session's part |
| the -N name, the -R command | the two parts of `OLEServer$Type_XXX`'s value `-N Name -R command` |
| a write-back | the server saving the part to the client's file and sending FileChanged |
| a part's window | a document of a server shell that edits another program's part |
| an untouched document | a shell's only document, not modified, holding no file, with no path, editing no part |
| the paper | what a drawing or a painting is edited on: an SVG's page, or a PNG's whole picture (docs/OLE.md, "The paper") |
| a kept file | a Draw file or sprite file held inside the PNG of a picture (OLE-R290) |
| an Acorn client | a client that is not a ROSAPPS shell, such as Ovation Pro or Impression |
| olesrv | `rlib/olesrv.c` |
| the shell | `apps/rosapp/rosapp.cpp`, the `!RunImage` of every ROSAPPS application on ROSLIN |
| the engine | the shell's engine for the document in question |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the shell, olesrv, !Draw, !Paint, `tools/rosapp-config.py`,
or the engine a requirement names. "An engine" in section 5.11 means each
of the !Publish, !Present and !Scribe engines; !Logo's has section 5.17.

### 3.2 Numbers and traces

A requirement is numbered `OLE-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K14 requirement it refines, or "K14 n.n" for the section
that describes the behaviour. The trace is "OLE.md" and a section of it
where docs/OLE.md describes the behaviour more fully than K14 and K09.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R01 | each application runs as a separate Linux process: client and server are two tasks |
| HLD-R04 | a fault in one program ends that program and no other |
| HLD-R06 | a task that stops reading delays no other task's events |
| HLD-R13 | system variables are held in wimpd: `OLEServer$Type_XXX` and `<Name>$Dir` are the same for every task |
| HLD-R15 | RISC OS's !Draw and !Paint run in 32-bit-clean processes |
| HLD-R17 | an engine owns its document; the shell owns the windows and speaks the protocol |
| HLD-R26 | a file's type is carried in its Linux name: the scrap file's `,xxx` |
| HLD-R28 | every suite is named in `tests/suites.tab` |

## 5. Requirements

### 5.1 The messages

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R01 | U | The shell and olesrv shall number the messages as OSLib does: Message_OLEFileChanged &80E1E, Message_OLEOpenSession &80E21, Message_OLEOpenSessionAck &80E22 and Message_OLECloseSession &80E23. | K14 5.6 |
| OLE-R02 | U | An offer shall hold at +20 16 bytes naming the server wanted, at +36 the client's window, at +40 and +44 a point, at +48 the format, at +52 the handle, at +56 the file type and at +60 the file's name, ended by a zero byte. | OLE.md, the table |
| OLE-R03 | U | The format shall be read as 0 for a new session's file, 1 for the same offer made again once the client has started the server, and 2 for a session already open whose window is to come forward, with no file. | OLE.md, the table |
| OLE-R04 | U | An OpenSessionAck shall be the offer's block, returned to its sender as an ordinary message with its action changed and `your_ref` set to the offer's `my_ref`. | K14 8.14 |
| OLE-R05 | U | A FileChanged shall hold at +20 its flags (1: the file's contents changed; 0: the part is now in the file named), at +24 the handle and at +28 a file's name ended by a zero byte, and its size shall be 28 bytes and the name with its terminator, rounded up to a multiple of 4. | OLE.md, the table |
| OLE-R06 | U | A CloseSession shall be 28 bytes, with 0 at +20 and the handle at +24. | OLE.md, the table |
| OLE-R07 | U | No OLE message the shell or olesrv sends shall be longer than 256 bytes; a file's name too long for its block shall be cut to fit, with its terminator. | K14 5.6 |
| OLE-R08 | U | The shell shall take every OpenSession, OpenSessionAck, FileChanged and CloseSession before Declaritive sees it, and use it up whether or not one of its documents wanted it. | K14 5.6 |
| OLE-R09 | U | The shell shall give an OpenSessionAck, a FileChanged or a CloseSession to the first of its documents that takes it, and to no other. | K14 5.6 |

### 5.2 The client: a session begun

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R20 | E | When an engine sends `oleedit TYPE\|KIND\|PROG`, the shell shall begin a session of its document for the file type that `TYPE` gives in hexadecimal, for the program `PROG` names, or for none when `PROG` is missing or empty. | K14 8.14 |
| OLE-R21 | X | If `TYPE` is empty, then the shell shall ignore the `oleedit` line. | K14 8.14 |
| OLE-R22 | U | The shell shall not use `KIND`. | K14 5.3 |
| OLE-R23 | U | The shell shall make a session's handle from the low byte of its task handle, in the top byte, and the low 24 bits of the time in centiseconds. | K14 8.14 |
| OLE-R24 | U | No two sessions that the shell holds at once shall have the same handle or the same scrap file. | K14 8.14 |
| OLE-R25 | U | The shell shall name a session's scrap file, in the scrap folder, the application's name followed by the low 24 bits of the handle in decimal. | K14 8.14 |
| OLE-R26 | U | The scrap folder shall be `ROSAppsOLE` in the Linux path that `Wimp$ScrapDir` gives, or, when that is unset, in `Scrap` in `$ROSLIN_HOME`, else in `$HOME`, else in `/tmp`. | K14 8.14 |
| OLE-R27 | U | Each time it uses the scrap folder, the shell shall make it and every folder above it that is missing, with mode 0755. | K14 8.14 |
| OLE-R28 | E | When it has begun a session, the shell shall send the engine `olewrite H PATH`, with the handle and the scrap file's Linux path. | K14 8.14 |
| OLE-R29 | E | When an engine sends `oleopen H` for a session of its document, the shell shall give the scrap file the session's type, carried in its name, and keep the new name as the session's file. | K14 8.14, K14-R17 |
| OLE-R30 | E | When an engine sends `oleopen H` for a session of its document, the shell shall record the time and offer the session (section 5.3). | K14 8.14 |
| OLE-R31 | X | If `oleopen` or `oleshow` names no session of the engine's document, then the shell shall ignore it. | K14 8.14 |
| OLE-R32 | S | While a session's file has not been written (no `oleopen` has come), the shell shall neither offer it nor start a server for it. | K14 8.14 |

### 5.3 The client: offering a session and starting a server

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R40 | U | The 16 bytes at +20 of the shell's offer shall hold the program the engine asked for, else the -N name of `OLEServer$Type_XXX` for the session's type, else nothing, cut to 15 characters. | OLE.md, Programs we did not build 1 |
| OLE-R41 | U | The shell's offer shall give the document's window at +36, and at +40 and +44 the point 64 OS units right of the left of its visible area and 64 below its top. | K14 8.14 |
| OLE-R42 | U | The shell's offer shall have format 0, the session's handle and type, and the scrap file's RISC OS name, or its Linux path when there is no RISC OS name for it. | OLE.md, Programs we did not build 1 |
| OLE-R43 | U | The shell's size for an offer shall be 60 bytes and the name with its terminator, rounded up to a multiple of 4, and at most 256. | OLE.md, the table |
| OLE-R44 | U | An offer made to find a server shall be broadcast as a recorded message. | K14 8.14 |
| OLE-R45 | S | While no server has taken a session, the shell shall offer it again, at a null event, whenever 2 s have passed since its last offer. | K14 8.14, K14 13 |
| OLE-R46 | E | When the first offer again of a session falls due, the shell shall start a server for it, once for the session, and then offer it. | K14 8.14 |
| OLE-R47 | U | The shell shall read `OLEServer$Type_XXX`, with `XXX` the type in three upper-case hexadecimal digits, as a -N name and a -R command when it starts `-N ` and holds ` -R `, as a -N name alone when it starts `-N ` and does not, and as a command alone otherwise. | K14 8.14 |
| OLE-R48 | U | When the engine asked for no program, or for the program that the type's -N name names (case aside), the shell shall start the server by obeying the -R command. | K14 8.14 |
| OLE-R49 | U | When the engine asked for a program that is not the type's -N name, the shell shall start the server by `Filer_Run` and the value of `<Prog>$Dir`. | K14 8.14 |
| OLE-R50 | X | If a program was asked for, is not the type's -N name, and `<Prog>$Dir` is unset, then the shell shall report "!Prog is not known. Open the directory it is in, and try again." and drop the session. | K14 8.14 |
| OLE-R51 | X | If no program was asked for and the type has no command, then the shell shall report "No program is known to edit this data. Run one that opens files of type XXX, and try again." and drop the session. | K14 8.14 |
| OLE-R52 | X | If the command that starts the server fails, then the shell shall write `rosapp: COMMAND: ERROR` to its standard error and go on offering the session. | K14 10 |
| OLE-R53 | X | If no server has taken a session 3 minutes after its first offer, then the shell shall report "The program to edit the data did not start." and drop the session. | K14 8.14, K14 13 |
| OLE-R54 | U | Each report of this section shall be the Wimp's error box titled `Message from <Name>`. | K14 10 |
| OLE-R55 | E | When an engine sends `oleshow H` for a session that a server has taken, the shell shall send the offer again to that server alone, as an ordinary message, so that its window comes forward. | K14 8.14 |
| OLE-R56 | S | While no server has taken a session, the shell shall ignore `oleshow` for it. | K14 8.14 |

### 5.4 The client: a session held

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R60 | E | When an OpenSessionAck comes whose handle (+52) is a session of a document that no server has taken, the shell shall record the ack's sender as the session's server. | K14 5.6 |
| OLE-R61 | X | If a session has a server already, then the shell shall not take a later OpenSessionAck for it. | K14 5.6 |
| OLE-R62 | U | The shell shall take a FileChanged or a CloseSession for a session of its own only from that session's server. | K14 8.14 |
| OLE-R63 | E | When the server sends FileChanged with flags 1, the shell shall send the engine `oleread H PATH` with the scrap file's Linux path, whatever file the message names. | OLE.md, Programs we did not build 6 |
| OLE-R64 | E | When the server sends FileChanged with other flags, the shell shall send the engine `oleread H PATH` with the Linux path of the file named at +28, found with its type suffix. | OLE.md, the table |
| OLE-R65 | E | When the server sends FileChanged naming another file than the session's, with flags 0, the shell shall take that file as the session's file from then on. | OLE.md, the table |
| OLE-R66 | E | When the server sends CloseSession, the shell shall drop the session. | K14 8.14 |
| OLE-R67 | U | To drop a session, the shell shall send the engine `oleclosed H`, delete the session's file and forget the session. | K14 8.14 |

### 5.5 The server: answering an offer

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R80 | U | The shell shall consider an offer only for a type in its `types` or its `ole_types`. | K14 8.14 |
| OLE-R81 | U | The shell shall answer an offer only for a type it can give back: its save type, or the type of one of its exports. | K14 8.14 |
| OLE-R82 | U | The shell shall read the name of the server wanted as the 16 bytes at +20 up to the first zero byte, and, when they hold a `>`, as the text after it, with the client's name before it. | OLE.md, Programs we did not build 1 |
| OLE-R83 | U | When the name of the server wanted is empty, the shell shall take the -N name of `OLEServer$Type_XXX` for the offer's type in its place. | K14 8.14 |
| OLE-R84 | X | If the name of the server wanted is not the application's name, case aside, then the shell shall not answer. | K14 8.14 |
| OLE-R85 | E | When an offer is for a session that one of its documents edits already, the same sender and handle, the shell shall bring that document's window to the front when it is open, and do nothing else, whatever the format. | OLE.md, Programs we did not build 1 |
| OLE-R86 | X | If an offer for a session the shell does not hold has format 2 or above, a size of 60 bytes or less, or no file name, then the shell shall not answer it. | OLE.md, Programs we did not build 1 |
| OLE-R87 | U | The shell shall take an offer of format 1 as a new session, as it takes format 0. | OLE.md, Programs we did not build 1 |
| OLE-R88 | E | When it takes an offer, the shell shall send its sender an OpenSessionAck before it opens the file. | K14 8.14 |
| OLE-R89 | X | If the OpenSessionAck cannot be sent, then the shell shall not take the session. | K14 8.14 |
| OLE-R90 | U | The shell shall find the client's file by expanding the name at +60 to its canonical form, its variables expanded, and then finding the file with its type suffix. | OLE.md, Programs we did not build 6 |
| OLE-R91 | U | The shell shall open the client's file in its untouched document when it has one, and in a new document otherwise. | K14 8.14 |
| OLE-R92 | E | When it opens the client's file, the shell shall send the engine `open PATH` with its Linux path, record the client's task, the handle, the file and the type, and clear the document's path, so that a save does not go to a file of its own. | K14 8.14 |
| OLE-R93 | U | A part's window shall be titled `<Kind> from <client>`, with ` *` after it while the document is modified, whatever title the engine gives. | K14 8.14 |
| OLE-R94 | U | The kind shall be Data for &DFE, Drawing for &AAD, &AFF and &D94, Picture for &B60, &C85 and &FF9, and Part for any other type. | K14 8.14 |
| OLE-R95 | U | The client shall be named by its task's name from the Task Manager, else by the text before a `>` in the offer, else as "another program". | OLE.md, Programs we did not build 1 |
| OLE-R96 | U | A document shall edit the part of at most one client at a time. | K14 8.14 |
| OLE-R97 | S | While a document edits a part, the shell shall not open a file double-clicked or dropped on its icon in that document. | K14 8.14 |
| OLE-R98 | X | If an offer comes from the shell's own task, then the shell shall not answer it. | K14 8.14 |

### 5.6 The server: giving the part back

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R100 | E | When the engine of a part's window sends `modified 1`, or the user clicks, chooses from a menu, types, presses or drags in the page, or changes or submits a field in that window, the shell shall set the write-back due 0.8 s later, replacing any earlier time. | K14 8.14, K14 13 |
| OLE-R101 | E | When a write-back falls due, at a null event, the shell shall write the part back. | K14 8.14 |
| OLE-R102 | E | When the user saves a part's window (the toolbar's Save, Ctrl-S, File > Save), the shell shall write the part back at once, and shall not open a save box. | OLE.md, What was missing 3 |
| OLE-R103 | E | When the user closes a part's window while it is modified, the shell shall write the part back first. | OLE.md, What was missing 3 |
| OLE-R104 | U | To write a part back, the shell shall send the engine `save PATH` when the client's type is its save type, and otherwise `export EXT PATH` for the first of its exports of that type, with the client's file's Linux path. | K14 8.14 |
| OLE-R105 | U | The shell shall wait up to 10 s for `saved` or `error`, keeping the engine's other lines for later. | K14 8.14, K14 13 |
| OLE-R106 | X | If the engine answers `error TEXT`, then the shell shall report the text and send no FileChanged. | K14 10 |
| OLE-R107 | X | If the engine says neither within 10 s, or ends, then the shell shall send no FileChanged and leave the document modified. | K14 8.14 |
| OLE-R108 | E | When the engine says `saved`, the shell shall give the client's file the client's type, carried in its name, if it lacks it, and keep the new name. | K14-R17 |
| OLE-R109 | E | When the engine says `saved`, the shell shall send the client a FileChanged with flags 1, the handle and the file's RISC OS name, or its Linux path when there is none. | K14 8.14 |
| OLE-R110 | E | When it has sent the FileChanged, the shell shall mark the document not modified, because the client holds the data. | K14 8.14 |

### 5.7 Ending a session

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R120 | E | When the client sends CloseSession for a document's part, the shell shall forget the session, mark the document not modified and delete it, with no question and no CloseSession sent back. | K14 8.14 |
| OLE-R121 | U | The shell shall take a CloseSession for a document's part only from its client and with its handle (+24). | K14 8.14 |
| OLE-R122 | E | When a document is deleted, the shell shall send CloseSession to the server of each of its sessions that a server has taken. | K14 8.14 |
| OLE-R123 | E | When a document is deleted, the shell shall delete the file of each of its sessions, taken or not. | K14 8.14 |
| OLE-R124 | E | When a document that edits a part is deleted, the shell shall send its client CloseSession. | K14 8.14 |
| OLE-R125 | E | When the user closes a part's window and its write-back succeeds, the shell shall close it with no question. | OLE.md, What was missing 3 |
| OLE-R126 | X | If the user closes a part's window and its write-back fails, then the shell shall ask whether to discard the changes, as for any modified document. | K14 8.8 |
| OLE-R127 | E | When the shell quits on Message_Quit, it shall delete every document, and so end every session as OLE-R122 to OLE-R124 say. | K14 8.8 |
| OLE-R128 | X | If a server shell cannot open the client's file after acknowledging its offer, then it shall end the session with CloseSession. | K14 8.14 |

### 5.8 olesrv: the server for RISC OS's programs

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R140 | X | If an offer's type differs in its low 12 bits from the program's, then `olesrv_open()` shall return 0. | OLE.md, Programs we did not build 2 |
| OLE-R141 | U | `olesrv_open()` shall read the server wanted as the 16 bytes at +20, or the text after a `>` in them, and, when that is empty, as the -N name of `OLEServer$Type_XXX` up to ` -R `. | OLE.md, Programs we did not build 2 |
| OLE-R142 | X | If the server wanted is not the program's name, case aside, then `olesrv_open()` shall return 0. | OLE.md, Programs we did not build 2 |
| OLE-R143 | E | When an offer is for a session it holds, the same sender and handle, `olesrv_open()` shall give that session's document and return 2, and shall send no ack. | OLE.md, Programs we did not build 2 |
| OLE-R144 | X | If an offer for a session it does not hold has format 2 or above, a size of 60 bytes or less, or no file name, then `olesrv_open()` shall return 0. | OLE.md, Programs we did not build 2 |
| OLE-R145 | E | When it takes an offer, `olesrv_open()` shall send its sender an OpenSessionAck, and return 0 if that cannot be sent. | OLE.md, Programs we did not build 2 |
| OLE-R146 | E | When it takes an offer, `olesrv_open()` shall give the file's name, cut to the caller's buffer and expanded by OS_FSControl 37 when that gives a name, and return 1. | OLE.md, Programs we did not build 6 |
| OLE-R147 | U | `olesrv_open()` shall keep the offer it took until `olesrv_bind()`, which uses it when given no message. | olesrv.h |
| OLE-R148 | E | When `olesrv_bind()` is called, olesrv shall record the document, the client's task, the handle, the type and the file's expanded name, of up to 211 characters. | olesrv.h |
| OLE-R149 | U | olesrv shall hold up to 16 sessions at once. | olesrv.h |
| OLE-R150 | X | If olesrv holds 16 sessions, then `olesrv_open()` shall not acknowledge a new offer. | olesrv.h |
| OLE-R151 | U | `olesrv_bind()` shall give the title `<Kind> from <client>`, with the kind Drawing for &AFF, Sprites for &FF9 and Data otherwise, and the client named by TaskManager_TaskNameFromHandle, else by the text before a `>`, else as "another program". | olesrv.h |
| OLE-R152 | E | When `olesrv_saved()` is told of a save to the session's file, compared without case and with `/` and `.` taken as equal, olesrv shall send the client FileChanged with flags 1, the handle and the session's file name. | OLE.md, Programs we did not build 2 |
| OLE-R153 | X | If the save was to another file, or the document has no session, then `olesrv_saved()` shall send nothing. | olesrv.h |
| OLE-R154 | E | When `olesrv_closed()` is called for a document with a session, olesrv shall send the client CloseSession and forget the session. | OLE.md, Programs we did not build 2 |
| OLE-R155 | E | When `olesrv_message()` is given a CloseSession, olesrv shall forget the first session of that sender whose handle is the message's, or any of the sender's when the handle is -1, and give its document, else 0. | olesrv.h |
| OLE-R156 | X | If `olesrv_message()` is given another message, then it shall return 0. | olesrv.h |
| OLE-R157 | U | `olesrv_file()` shall give a document's session file, or 0 when it has none. | olesrv.h |
| OLE-R158 | U | Every FileChanged olesrv sends shall name the client's file in its expanded form, as the server found it. | OLE.md, Programs we did not build 6 |

### 5.9 !Draw and !Paint

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R170 | U | `tools/rlib-stage.py` for !Draw, and `apps/paint/src` for !Paint, shall add OpenSession and CloseSession to the messages they ask the Wimp for. | OLE.md, Programs we did not build 2 |
| OLE-R171 | U | Each OLE patch shall be applied only where its text is found exactly once, and the staging shall stop if any is not applied. | K09 |
| OLE-R172 | E | When !Draw takes an offer (`olesrv_open()` with `Draw` and &AFF gives 1), it shall load the file as a file named on its command line, at the origin, and bind the session to the diagram when it loads. | OLE.md, Programs we did not build 2 |
| OLE-R173 | E | When an offer is for a diagram !Draw holds (2), !Draw shall bring the diagram's window to the front. | OLE.md, Programs we did not build 2 |
| OLE-R174 | E | When !Paint takes an offer (`Paint` and &FF9), it shall open a new window, load the file into it, bind the session, check the window's place, and open the sprite's own window when the file holds one sprite of a known mode. | OLE.md, Programs we did not build 2 |
| OLE-R175 | X | If !Paint cannot load the client's file, then it shall delete the window. | OLE.md, Programs we did not build 2 |
| OLE-R176 | E | When an offer is for a window !Paint holds (2), !Paint shall bring that window to the front. | OLE.md, Programs we did not build 2 |
| OLE-R177 | E | When a client sends CloseSession, !Draw and !Paint shall close the session's window if it is not modified, and leave it open, with no session, if it is. | OLE.md, Programs we did not build 2 |
| OLE-R178 | E | When !Draw disposes of a diagram or !Paint deletes a file window, it shall call `olesrv_closed()`. | OLE.md, Programs we did not build 2 |
| OLE-R179 | E | When !Draw saves a diagram to a file, or !Paint saves a sprite file, it shall call `olesrv_saved()` with that file's name. | OLE.md, Programs we did not build 2 |
| OLE-R180 | U | `rlib.a` shall hold `olesrv.c`, built with rlib's flags for each target. | K09 |
| OLE-R181 | U | !Draw's `!Boot` shall set `OLEServer$Type_AFF -N Draw -R /<Draw$BootDir>`, and !Paint's `OLEServer$Type_FF9 -N Paint -R /<Paint$BootDir>`. | OLE.md, Programs we did not build 2 |

### 5.10 Declaring a ROSAPPS server

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R190 | U | `tools/rosapp-config.py` shall copy every line of the application's own `!Boot,feb` in BOX that holds `OLEServer$`, stripped, into the generated `!Boot` and `!Run`, after the run types. | K14 8.20 |
| OLE-R191 | X | If such a line is not exactly `Set OLEServer$Type_XXX -N <Name> -R /<<Name>$Dir>`, with `XXX` three upper-case hexadecimal digits and `<Name>` the application's name, then `tools/rosapp-config.py` shall fail with `rosapp-config: BOOT: an OLEServer line not of the form expected: LINE` and status 1. | K14 8.20, K14 10 |
| OLE-R192 | U | An application with no `!Boot,feb` of its own in BOX shall have no `OLEServer$` lines. | K14 8.20 |
| OLE-R193 | U | BOX's `!Boot` files shall name !Ledger for &DFE (CSV), !Trace for &AAD (SVG), and !Palette for &B60 (PNG) and &C85 (JPEG). | OLE.md, What BOX has |
| OLE-R194 | O | Where an application lists a type in `ole_types` that `OLEServer$Type_XXX` gives to another program (!Canvas, &B60) or to none (!Code, &A72), it shall edit that type for others only when an offer names it. | K14 8.14 |

### 5.11 The engines as clients

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R200 | U | An engine shall have at most one session for a part: asked to edit a part that has one, it shall send `oleshow H` and not `oleedit`. | K14 8.14 |
| OLE-R201 | U | An engine shall ask for a chart's data as `oleedit DFE\|Chart data`, a drawing as `oleedit AAD\|Drawing`, and a photograph or a painting as `oleedit B60\|Picture\|Palette` or `\|Canvas`. | OLE.md, What BOX has |
| OLE-R202 | E | When the shell sends `olewrite H PATH` after an `oleedit`, the engine shall write the part asked about to the path, record the session for that part, and send `oleopen H`. | K14 8.14 |
| OLE-R203 | U | An engine shall write a chart's data as CSV, a drawing as its SVG, and any other picture as PNG, converted when it is not one, with a drawing or a painting on the paper of section 5.16. | OLE.md, What BOX has |
| OLE-R204 | X | If the part cannot be read or written, then the engine shall send `error TEXT` and shall not record the session. | K14 8.14 |
| OLE-R205 | X | If `olewrite` comes when no part was asked about, then the engine shall ignore it. | K14 8.14 |
| OLE-R206 | E | When the shell sends `oleread H PATH` for a session, the engine shall read the file and put the part it holds into the document. | K14 8.14 |
| OLE-R207 | X | If the file read back is the same as the part, cannot be read, is empty, is no picture where one is wanted, or is CSV with no series, then the engine shall leave the part as it is. | K14 8.14 |
| OLE-R208 | X | If `oleread` names no session of the engine's, then the engine shall ignore it. | K14 8.14 |
| OLE-R209 | E | When the shell sends `oleclosed H`, the engine shall forget the session. | K14 8.14 |
| OLE-R210 | E | When the user double-clicks, without Shift, a chart, drawing or picture that the first click selected alone, the engine shall do what the part's Edit row does. | OLE.md, What was missing 2 |
| OLE-R211 | U | A double click with Shift held shall be the engine's own, as before. | OLE.md, What was missing 2 |
| OLE-R212 | E | When the user edits a picture in the other of !Palette and !Canvas, the engine shall remember the new editor and forget the picture's session, leaving the other program's window to itself. | OLE.md, What BOX has |
| OLE-R213 | E | When the user inserts a drawing or a painting, the engine shall put a blank one in and open it at once in !Trace or !Canvas. | OLE.md, What BOX has |

### 5.12 !Publish

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R220 | U | !Publish shall remember a picture's editor in its frame's script label, `rosapps-picture Canvas` for a painting, with its paper's colour and paper after it when they are known, and take any other picture that keeps no file as a photograph edited in !Palette. | OLE.md, What BOX has |
| OLE-R221 | U | The properties pane shall offer Edit data for a chart, "Line art: edited in Trace" and Edit drawing for a drawing, "A photograph: edited in Palette" or "A painting: edited in Canvas" with Edit picture and Edit in Canvas or Edit in Palette for a picture, and "A Draw file: edited in Draw" or "A sprite: edited in Paint" with Edit picture for a kept file. | OLE.md, What BOX has |
| OLE-R222 | E | When the palette's Drawing button is clicked, !Publish shall put a blank SVG drawing in the empty picture frame selected, of its size, or else, 120 by 80 mm and no larger than the margins, at the top left of the margins of the page in view, and open it in !Trace. | OLE.md, What BOX has |
| OLE-R223 | E | When Insert Painting is chosen, !Publish shall put a blank PNG in the empty picture frame selected, of its shape and 800 to 4000 pixels on its long side, or else one of 1200 by 800 pixels, 120 mm wide or the margins' width, on the page in view, and open it in !Canvas. | OLE.md, What BOX has |
| OLE-R224 | E | When a drawing or a picture is read back, !Publish shall place it in its frame as OLE-R299 to OLE-R301 say. | OLE.md, What BOX has |
| OLE-R225 | E | When a chart's data are read back and differ, !Publish shall draw the chart again in its frame. | OLE.md, What BOX has |
| OLE-R226 | E | When a file whose name ends `,aff` or `,ff9` is dropped or placed, !Publish shall place the PNG that keeps it, in place of the file. | OLE.md, Programs we did not build 4 |
| OLE-R227 | X | If such a file cannot be read or drawn, then !Publish shall send `error TEXT` and place nothing. | OLE.md, Programs we did not build 4 |
| OLE-R228 | E | When a picture that keeps a file is edited, !Publish shall ask for it as `oleedit AFF\|Drawing` or `oleedit FF9\|Picture`, naming no program, and write the kept file as it is. | OLE.md, Programs we did not build 4 |
| OLE-R229 | E | When a kept file is read back and differs, !Publish shall make its picture again from it, keeping the new file. | OLE.md, Programs we did not build 4 |
| OLE-R230 | X | If the file read back cannot be drawn, then !Publish shall send `error TEXT` and leave the picture as it was. | OLE.md, Programs we did not build 4 |

### 5.13 !Present

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R250 | U | !Present shall take a picture whose name starts `Painting` as a painting, edited in !Canvas, a picture that holds an SVG in its PNG as a drawing, edited in !Trace, and any other as a photograph, edited in !Palette. | OLE.md, What BOX has |
| OLE-R251 | E | When a picture is edited in the other of !Palette and !Canvas, !Present shall rename it `Painting <id>` or `Picture <id>`. | OLE.md, What BOX has |
| OLE-R252 | E | When Insert > Drawing is chosen, !Present shall put a blank drawing of 120 by 80 mm, a PNG at 150 dpi that holds its SVG, in the middle of the slide, name it `Drawing <id>` and open it in !Trace. | OLE.md, What BOX has |
| OLE-R253 | E | When Insert > Painting is chosen, !Present shall put a blank PNG of 1200 by 800 pixels on the slide, name it `Painting <id>` and open it in !Canvas. | OLE.md, What BOX has |
| OLE-R254 | U | !Present shall remember each session's slide, and go to that slide before it writes or reads the part. | K14 8.14 |
| OLE-R255 | E | When a drawing's SVG is read back and differs, !Present shall draw it as a new PNG at 150 dpi that holds it, in the picture's place. | OLE.md, What BOX has |
| OLE-R256 | E | When a chart's data are read back and differ, !Present shall set the chart's data. | OLE.md, What BOX has |
| OLE-R257 | S | While a slide show is on, !Present shall take a double click as its own. | OLE.md, What was missing 2 |
| OLE-R258 | X | If Edit data is chosen when one chart is not selected alone, then !Present shall send `error Select a chart first.` | K14 8.14 |

### 5.14 !Scribe

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R270 | U | !Scribe shall find a chart's session at the chart's place, or, when the text before it has changed, at the chart whose data are those last sent or taken back. | OLE.md, What BOX has |
| OLE-R271 | U | !Scribe shall find a picture's session at its place, or else at the picture with its media key. | OLE.md, What BOX has |
| OLE-R272 | U | !Scribe shall remember which pictures are paintings by their media keys, while the document is open. | OLE.md, What BOX has |
| OLE-R273 | E | When the user double-clicks a chart, !Scribe shall show the Chart pane and edit its data; a picture, it shall edit it in !Trace if it holds an SVG, in !Canvas if it is a painting, and in !Palette otherwise. | OLE.md, What was missing 2 |
| OLE-R274 | E | When Insert drawing or Insert painting is chosen, !Scribe shall put a blank drawing (a PNG at 150 dpi holding its SVG) or a blank 1200 by 800 PNG at the caret, 120 mm wide, select it and open it in !Trace or !Canvas. | OLE.md, What BOX has |
| OLE-R275 | E | When a part read back changes the document, !Scribe shall select the part for the change and put the user's selection back after it. | K14 8.14 |
| OLE-R276 | X | If Edit data, Edit picture or Edit drawing is chosen with no chart, picture or drawing selected, then !Scribe shall send `error Select a chart first.`, `Select a picture first.` or `Select a drawing first.` | K14 8.14 |

### 5.15 A RISC OS file kept in a picture

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R290 | U | `part::picture()` shall give a PNG that shows a Draw file or a sprite file and holds it in an iTXt chunk with the keyword `rosapps-part` and the text `xxx BASE64`: the type in three lower-case hexadecimal digits, a space, and the file in base 64. | OLE.md, Programs we did not build 4 |
| OLE-R291 | U | `part::picture()` shall draw a Draw file through SVG at 200 dpi, and a sprite file from its pixels at its own resolution. | OLE.md, Programs we did not build 4 |
| OLE-R292 | X | If the type is neither &AFF nor &FF9, or the file cannot be drawn, then `part::picture()` shall fail with "This kind of file cannot be kept in a picture.", "The Draw file could not be drawn." or "The sprite could not be drawn." | OLE.md, Programs we did not build 4 |
| OLE-R293 | U | `part::in_png()` shall give the type and the bytes kept, only for &AFF or &FF9 and bytes that are not empty, and none otherwise. | OLE.md, Programs we did not build 4 |
| OLE-R294 | U | The file `part::in_png()` gives shall be the file `part::picture()` was given, byte for byte. | OLE.md, Programs we did not build 4 |
| OLE-R295 | U | `part::type_of_name()` shall give &AFF for a name ending `,aff` and &FF9 for one ending `,ff9`, case aside, and none otherwise. | OLE.md, Programs we did not build 4 |
| OLE-R296 | U | `part::editor()` shall name Draw for &AFF and Paint otherwise, as their -N names. | OLE.md, Programs we did not build 4 |

### 5.16 The paper

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R297 | U | An engine shall write a drawing for its editor with the `width`, `height` and `viewBox` of its frame, in points, and with all of the drawing in the file, the part outside the page too. | OLE.md, The paper |
| OLE-R298 | U | An engine shall write a painting for its editor on paper of its frame's shape, made larger where the painting goes over the frame's edge, with no painted pixel left out and the size of a pixel in a `ROSLIN mm a pixel` text chunk. | OLE.md, The paper |
| OLE-R299 | E | When a drawing or a painting is read back into a frame with no choice of fit in force, !Publish shall put its paper where it lay when it went to the editor. | OLE.md, The paper |
| OLE-R300 | E | When a part is read back into a frame with a choice of fit in force, !Publish shall use the choice again, on what is drawn and not on the blank edge of its paper. | OLE.md, The paper |
| OLE-R301 | E | When a photograph or a kept file's picture is read back, !Publish shall put it where the old one was if it is the same size, and otherwise fit it into the frame in proportion. | OLE.md, The paper |
| OLE-R302 | X | If the user has cut a picture's edges off in !Present, then !Present shall write it without new paper. | OLE.md, The paper |

### 5.17 !Logo

| id | pat. | requirement | trace |
|---|---|---|---|
| OLE-R303 | E | When Workspace > Edit all in !Code is chosen, !Logo's engine shall send `oleedit A72\|Procedures\|Code`, or `oleshow H` when it has a session, and write the workspace to the file as Logo's text. | K14 8.14 |
| OLE-R304 | E | When !Code has saved the file, !Logo's engine shall define the procedures it holds, once no program is running. | K14 8.14 |

## 6. Interfaces

| interface | where |
|---|---|
| the four messages, their blocks and the format | section 5.1, docs/OLE.md's table, K14 5.6 |
| the engine's lines `oleedit TYPE\|KIND\|PROG`, `oleshow H`, `oleopen H` | K14 5.3, section 5.2 |
| the shell's lines `olewrite H PATH`, `oleread H PATH`, `oleclosed H` | K14 5.3, section 5.4 |
| `OLEServer$Type_XXX`: `-N Name -R command` | sections 5.3, 5.10 |
| `<Name>$Dir`, `Wimp$ScrapDir`, `ROSLIN_HOME`, `HOME` | sections 5.2, 5.3 |
| `olesrv_open()`, `olesrv_bind()`, `olesrv_saved()`, `olesrv_closed()`, `olesrv_message()`, `olesrv_file()` | `rlib/olesrv.h`, section 5.8 |
| the PNG chunks `rosapps-part` and `ROSLIN mm a pixel` | sections 5.15, 5.16 |
| the limits: 2 s, 3 minutes, 0.8 s, 10 s, 16 sessions in olesrv, 256 bytes a message | K14 13, sections 5.3, 5.6, 5.8 |

The shell's sequence as client and server is K14 8.14's diagram. An Acorn
client's differs only in its first field, the server's -N name, and in
that it may offer again with format 1 once it has started the server, and
bring a session forward with format 2.

## 7. Verification

The suites are rows of `tests/suites.tab` (HLD-R28, K14-R24); each is a
part of `tests/rosappstest.cpp`.

| suite | requirements |
|---|---|
| `rosapps-ole` (`try_ole()`): !Present's Insert > Painting starts !Canvas by name; "Picture from Present"; a stroke written back; !Present's quitting closes !Canvas's window | OLE-R20, OLE-R25, OLE-R26, OLE-R29, OLE-R30, OLE-R44 to OLE-R46, OLE-R49, OLE-R60, OLE-R80, OLE-R82, OLE-R84, OLE-R88, OLE-R91 to OLE-R95, OLE-R100, OLE-R101, OLE-R104, OLE-R109, OLE-R110, OLE-R120, OLE-R122, OLE-R127, OLE-R194, OLE-R201, OLE-R202, OLE-R253 |
| `rosapps-oleparts` (`tests/rosappstest_ole.inc`): !Publish's chart in !Ledger, its drawing in !Trace, a photograph in !Palette, and !Present's and !Scribe's charts in !Ledger, each by a double click, edited, saved by the toolbar, closed by the close icon, the frame compared | OLE-R40, OLE-R47, OLE-R48, OLE-R63, OLE-R102, OLE-R104 (export), OLE-R108 to OLE-R110, OLE-R125, OLE-R193, OLE-R201 to OLE-R203, OLE-R206, OLE-R210, OLE-R213, OLE-R222, OLE-R224, OLE-R225, OLE-R256, OLE-R273 |
| `rosapps-oleforeign` (`tests/rosappstest_oleforeign.inc`): a Draw file and a sprite dropped on !Publish, edited in !Draw and !Paint, saved by F3 and Return, closed by the close icon, the frame drawn again | OLE-R40, OLE-R42, OLE-R48, OLE-R63, OLE-R141, OLE-R145, OLE-R146, OLE-R148, OLE-R152, OLE-R154, OLE-R170, OLE-R172, OLE-R174, OLE-R178, OLE-R179, OLE-R181, OLE-R226, OLE-R228, OLE-R229, OLE-R290, OLE-R293 |
| `rosapps-olefit` (`tests/rosappstest_olefit.inc`): a drawing and a painting begun in an empty frame, and a photograph, a Draw file and a sprite dropped on it, each placed by every choice and measured on the screen, the choice kept through a resize and the editor's save | OLE-R222, OLE-R223, OLE-R226, OLE-R297 to OLE-R300 |
| `ports-ole-ovation` (private): Ovation Pro's Draw picture in !Draw and its JPEG in !Palette | OLE-R82, OLE-R87, OLE-R90, OLE-R95, OLE-R104 (JPEG export), OLE-R109, OLE-R146, OLE-R158, OLE-R193 |
| `ports-ole-impression` (private, manual): Impression's sprite in !Paint and its JPEG in !Palette | OLE-R141, OLE-R152, OLE-R154 |
| BOX's `cargo test` of `libs/drawing` and `libs/picture` (not ROSLIN suites) | OLE-R290, OLE-R293 to OLE-R295, OLE-R297, OLE-R298 |
| `cargo test` of `logo-engine` (`tests/shell.rs`; not a ROSLIN suite) | OLE-R303, OLE-R304 |

The suites `ports-ole-ovation` and `ports-ole-impression` need
`ROSLIN_PRIVATE` and are run only when named; `rosapps-oleforeign` and
the private ones run only in the boxes, where !Draw and !Paint can run.
Ovation Pro and Impression are not distributed with ROSLIN.

Tests we want:

- `oleshow` with a session open in each kind of server: the same window
  comes forward and no second one opens (OLE-R55, OLE-R85, OLE-R143,
  OLE-R173, OLE-R176);
- CloseSession from the client to !Draw and !Paint with the window
  modified and not (OLE-R177);
- a program that never answers: the 3-minute report and the session
  dropped (OLE-R53, OLE-R67);
- a named program with no `$Dir`, and a type with no server (OLE-R50,
  OLE-R51);
- FileChanged with flags 0 naming a new file, then a later FileChanged
  with flags 1 (OLE-R64, OLE-R65);
- an offer of a type the server opens but cannot save or export
  (OLE-R81);
- two `oleedit` lines in one centisecond (OLE-R24);
- a server that cannot open the file it acknowledged (OLE-R128);
- 17 sessions at once in !Draw (OLE-R149, OLE-R150);
- an engine that answers a write-back with `error`, or not within 10 s
  (OLE-R106, OLE-R107, OLE-R126);
- a CSV with no series read back into !Present (OLE-R207);
- !Present's `olewrite` failing, then Edit data again (OLE-R204);
- a write-back after a menu choice that changes nothing (OLE-R100, and
  section 9);
- `tools/rosapp-config.py` given a malformed `OLEServer` line (OLE-R191);
- the scrap folder with `Wimp$ScrapDir` unset (OLE-R26).

## 8. Where the code does not yet keep a requirement

Paths in BOX are under `rosgd/ports/rosapps/`. Each entry was checked by
reading the code; worst first.

| requirement | what the code does |
|---|---|
| OLE-R126 | A part's window whose write-back fails is closed with no question, and its changes are lost. `close_doc()` calls `ask_unsaved()` (ROSLIN `apps/rosapp/rosapp.cpp`:4484), which writes the part back (`ole_flush()`, :4455) and then counts what is not saved; `doc_unsaved()` gives 0 for any document that edits a part (:4385), whether or not the write-back worked, so `unsaved_ask()` goes straight to the end (ROSLIN `libriscos/unsaved.c`:84, 85) and the document is deleted. An engine that answers `error` has its text reported first; one that says nothing within 10 s, and a type that cannot be given back (OLE-R81), give no sign. Quit is the same (`ask_quit()`, :5832 to 5836). Medium. Confirmed in the code. |
| OLE-R204 | !Present records a session before it writes the part: in `ole_line()` the `olewrite` arm pushes `(handle, slide, id)` (BOX `present-engine/src/main.rs`:2262 to 2264) and only then reads the part and writes the file. When the shape is gone (`ole_chart()` gives None, :2265), the picture cannot be read (:2271, 2272), or the write fails (:2276, 2290), the session stays recorded but no `oleopen` is sent. Every later Edit data, Edit picture or double click on that part finds it (:2149, 2181, 2192) and sends `oleshow H`, which the shell ignores for a session no server has (ROSLIN `apps/rosapp/rosapp.cpp`:3933): the part cannot be edited again until the document is closed. !Publish and !Scribe record the session only after the write (BOX `publish-engine/src/chart.rs`:377 to 381; `scribe-engine/src/main.rs`:1773 to 1777, 1848 to 1852). Medium. Confirmed in the code. |
| OLE-R128 | Both servers acknowledge before they open the file, and neither ends the session when the open fails. The shell sends the ack (ROSLIN `apps/rosapp/rosapp.cpp`:6013) and returns if `new_doc()` fails (:6023, 6024). olesrv acknowledges in `olesrv_open()` (ROSLIN `rlib/olesrv.c`:101); !Draw binds only when `draw_file_loadfile()` gives a diagram (ROSLIN `tools/rlib-stage.py`:146, 147), and !Paint, when `Load_File()` fails, deletes the window (ROSLIN `apps/paint/src/Main.c`:3039), whose `olesrv_closed()` (:1318) finds no session (`rlib/olesrv.c`:177, 178). The client is left with a session it takes as held: a ROSAPPS client never offers it again and never gives it up (`apps/rosapp/rosapp.cpp`:3320), and Ovation Pro waits. A double click sends `oleshow`, which offers it again (format 0) and so tries the open a second time. Low to medium. Confirmed in the code. |
| OLE-R65 | On FileChanged with flags 0 the shell reads the file named (ROSLIN `apps/rosapp/rosapp.cpp`:3372) but keeps the old file as the session's (`OleOut::file` is not changed). A later FileChanged with flags 1 sends `oleread` of the old file (:3371), and dropping the session deletes the old file, not the new (:3182). None of our servers sends flags 0; an Acorn server that moves the part would have its later changes read from the stale file. Low. Confirmed in the code. |
| OLE-R81 | The shell answers for any type in `types` or `ole_types` (ROSLIN `apps/rosapp/rosapp.cpp`:5982 to 5984). `ole_send_back()` returns at once, with no report and no FileChanged, when the type is neither the save type nor an export's (:3276), and the document stays modified, so the user's edits never reach the client, and closing the window loses them with no question (OLE-R126). Reached only when an offer names the program for such a type, or `OLEServer$Type_XXX` does: none of BOX's `!Boot` files does today. Low. Confirmed in the code. |
| OLE-R24 | The handle is the task's low byte and the time in centiseconds (ROSLIN `apps/rosapp/rosapp.cpp`:3222), and the scrap file is named from the handle (:3224). Two `oleedit` lines handled in the same centisecond, by one document or two of the same shell, get the same handle and the same file; `ole_index()` finds only the first (:3186 to 3191), so the second session's `oleopen`, ack and FileChanged go to the first. No engine sends two at once today: needs a run to confirm that it can happen. Low. |
| OLE-R150 | `olesrv_open()` acknowledges an offer (ROSLIN `rlib/olesrv.c`:101) before `olesrv_bind()` looks for room, and `olesrv_bind()` returns with nothing recorded when 16 sessions are held (:127, 128). The 17th client's part opens in !Draw or !Paint, but its saves send no FileChanged and its window's closing sends no CloseSession. Low: it needs 16 parts open in one program. Confirmed in the code. |
| OLE-R207 | !Present does not look whether a CSV read back has a series (BOX `present-engine/src/main.rs`:2318 to 2332), as !Publish (`publish-engine/src/chart.rs`:412) and !Scribe (`scribe-engine/src/main.rs`:1861) do: a sheet saved empty leaves the chart with no data, until Undo. Low. Confirmed in the code. |

## 9. Known limitations

- An unchanged document can be written back: a click or a menu choice in
  a part's window makes a write-back due (OLE-R100), because the engine
  says `modified 1` only once while it stays modified. The client then
  reads the file again; our engines leave an unchanged part as it is
  (OLE-R207).
- A write-back blocks the shell for up to 10 s while it waits for `saved`
  (OLE-R105). A `saved` that comes later, or after a `saveheld`, is not
  told to the client (OLE-R107).
- `oleshow` sends format 0 with the file, not format 2 (OLE-R55). Our
  servers find the session first (OLE-R85, OLE-R143); a server that keyed
  on the format alone could open a second window.
- A session whose file the engine never writes is kept, unoffered, until
  the document closes (OLE-R32).
- An engine asks for one part at a time: a second `oleedit` before the
  first `olewrite` replaces the part asked about (OLE-R202).
- A server or client that ends without CloseSession is not noticed: the
  shell does not watch Message_TaskCloseDown, and messages to the gone
  task are lost.
- Any task may answer an offer first and become its server; a server may
  name any file in FileChanged with flags 0, and the engine reads it
  (OLE-R60, OLE-R64). Every task belongs to the one desktop user.
- !Draw's and !Paint's windows show the client's file name, not the title
  `olesrv_bind()` gives (OLE-R151), which neither program uses.
- A CloseSession from a client that olesrv finds with handle -1 forgets
  only the first of that client's sessions (OLE-R155).
- !Scribe forgets which pictures are paintings when the document closes
  (OLE-R272); !Publish and !Present keep it in the document.
- An engine in a cell cannot write the scrap folder; no OLE client asks
  for a cell today.
- Ovation Pro ends the -R command at the first `-` or space, so a server
  in a folder whose path holds either cannot be started by it.
- BOX's own shell, `rosapp.mojo`, still offers `<client>>PROG` and starts
  a named program by `<PROG$Dir>`; ROSLIN's shell answers both forms
  (OLE-R82).

## 10. Related documents

- [K14](../../../ROSLINSPEC/key/K14-rosapps.md): ROSAPPS, the shell and the engine link.
- docs/OLE.md: Acorn OLE in ROSAPPS, at length.
- [K09](../../../ROSLINSPEC/key/K09-risc-oslib.md): RISC_OSLib and RISC OS's own programs.
- [K13](../../../ROSLINSPEC/key/K13-declaritive.md): Declaritive, which reports the double click.
- [K04](../../../ROSLINSPEC/key/K04-libriscos-os.md) and [libriscos/spec/os.md](../../libriscos/spec/os.md): `*WimpTask`, `os_start_task()` and the start token.
- [K20](../../../ROSLINSPEC/key/K20-build-test.md): the build and the suites.
- [M14](../../../ROSLINSPEC/minor/M14-runarm32.md) and [M19](../../../ROSLINSPEC/minor/M19-runarm26.md): runarm32 and runarm26, under which the Acorn clients run.
- [wimpd/spec.md](../../wimpd/spec.md): message delivery and system variables.
