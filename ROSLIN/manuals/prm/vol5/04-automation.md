# Automation

## Introduction and Overview

A script can reach a ROSAPPS document that is open on the desktop. It can list the documents, send a line to a document's engine as its shell would, receive the engine's answers, receive the lines the shell sends it, and read the engine's latest report of the document's state.

On BOX the ROSApps module holds every application's sessions, so its SWIs reach any of them. On ROSLIN a session lives in its shell's own process (see the chapter *ROSAPPS applications*). Each ROSAPPS shell therefore listens on its own Unix stream socket, its *automation socket*, and a script connects to it. Tcl's `rosapps` package does this for a Tcl script, and answers BOX's `ROSApps_*` SWIs over the socket, so that BOX's scripts run unchanged.

The names, the rule for who may connect and the line formats are defined in `libriscos/riscos_automate.h`. The shell's side is `apps/rosapp/automate.inc`. The Tcl side is `apps/tcl/roshost.cpp`.

## Technical details

### Where the sockets are

The sockets of one desktop are in one directory:

```
<wimpd's socket>.auto/<pid>.sock
```

The wimpd socket is the value of `ROSLIN_WIMPD`, or `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`) when it is unset or empty. `<pid>` is the shell's process id in decimal. Only the shells of this desktop are found there.

A socket's name must fit `sockaddr_un`, which is 104 bytes on macOS. `AUTOMATE_PATH_MAX` (100) is the longest name used, and a shell whose name would be longer has no automation socket.

### Who may connect

All the desktop's programs have the same rights, and anything outside the desktop is kept out:

- the directory is created with mode 0700, and both shell and script refuse it if it is not owned by the effective user, is a link, or is open to group or others;
- each socket has mode 0600;
- the shell asks the socket for its peer's user (`SO_PEERCRED` on Linux, `getpeereid()` on macOS) and accepts only a process of its own effective user;
- a cell has its own root and cannot see the directory, so an engine in a cell, or the browser, cannot reach it;
- a shell accepts at most 8 scripts at a time;
- while the screen is locked (`$ROSLIN_LOCK_STATE` reports `state locked`) a shell answers every line with `error the screen is locked`, and sends no tapped or recorded lines.

### The lines

Every line ends with a newline, and a trailing carriage return is removed. A request is one line from the script, and has one answer, except `list`, whose answer is several lines ended by `end`. A script that sends 1 MB without a newline is disconnected.

Documents are numbered `K` within their shell. While a script taps or records a document, `tap` and `rec` lines can arrive at any time, including between a request and its answer. A script must therefore set them aside while it waits for an answer.

A request for a document that does not exist is answered `error no such document`, or `none` for `last`. A request word the shell does not know is answered `error not a request`.

The shell never waits for a script. If a script does not read for about 200 ms, the line being sent to it is abandoned and the script is disconnected.

### Session numbers in Tcl

Tcl's `rosapps` package gives each document it reaches through a shell a session number from &1000 upwards. A number, once given, always refers to the same document. Numbers below &1000 are sessions of the script's own process, which are engines it started with no window. The two kinds cannot be confused.

## The lines

### `list`

**Syntax**

```
list
```

**Answer**

One line for each document, then `end`:

```
doc K WINDOW STATE APP
```
`K` is the document's number in the shell, `WINDOW` its Wimp window handle, `STATE` 1 (the engine is running) or 2 (it has ended), and `APP` the application's name.

**Use**

Lists the shell's documents.

**Example**

```
list
doc 1 1342177537 1 Scribe
doc 2 1342177793 1 Scribe
end
```

### `command`

**Syntax**

```
command K LINE
```

**Answer**

`ok`, or `error TEXT`.

**Use**

Sends `LINE` to document `K`'s engine as if from its shell. The line is not recorded, so a script that records the document does not see its own commands. The answer `ok` means only that the line was sent. Tap the document to receive the engine's reply.

**Example**

```
command 1 action rs_bold
ok
```

### `tap`

**Syntax**

```
tap K 1
tap K 2
```

**Answer**

`ok`, or `error TEXT`.

**Use**

`tap K 1` starts copying the engine's lines to the script, and `tap K 2` stops it. While the tap is on, each line the shell receives from document `K`'s engine is sent to the script as:

```
tap K LINE
```

**Example**

```
tap 1 1
ok
tap 1 modified 1
tap 1 damage 0 240 1588 300
```

### `record`

**Syntax**

```
record K 1
record K 2
```

**Answer**

`ok`, or `error TEXT`.

**Use**

`record K 1` starts copying the lines sent to the engine, and `record K 2` stops it. While recording is on, each line the program sends to document `K`'s engine is sent to the script as:

```
rec K LINE
```
This includes the shell's own lines and the clicks and keys that Declaritive sends for the page (through `rosapps_on_send()`), but omits the engine link's own lines (`page`, `shown`, `quit`, `gpu`) and lines sent by `command`.

### `last`

**Syntax**

```
last K KIND
```

**Answer**

`last LINE`, or `none`.

**Use**

`KIND` is `props`, `doc`, `title`, `modified` or `inspect`. The answer is the engine's most recent line of that kind (`rosapps_last()`), or `none` if it has sent none or the document does not exist.

**Example**

```
last 1 title
last title Letter
```

## The calls

`libriscos/riscos_automate.h` is a header of inline functions, so that a shell and a client agree on the names.

### `automate_dir()`

**Prototype**

```
static inline int automate_dir(char *out, size_t n, int make);
```

**On entry**

`out` and `n` give a buffer. `make` is non-zero to create the directory if it does not exist.

**On exit**

Returns 0 with the directory's name in `out` if the directory exists and belongs to this user alone. Otherwise it returns -1, and nothing in the directory may be used.

**Use**

The name is `$ROSLIN_WIMPD.auto`, or `/run/roslin/wimp/sock.auto` (`/tmp/roslin-wimpd.sock.auto` on the Mac). The directory is checked with `lstat()`. It must be a directory, owned by the effective user, with no permission for group or others.

**Related calls**

`automate_socket()`

### `automate_socket()`

**Prototype**

```
static inline int automate_socket(const char *dir, long pid, char *out, size_t n);
```

**On exit**

Returns 0 with `dir/<pid>.sock` in `out`, or -1 if the name does not fit `out` or is `AUTOMATE_PATH_MAX` (100) characters or more.

**Use**

Names the automation socket of the shell whose process is `pid`.

**Related calls**

`automate_dir()`

## The ROSApps SWIs

Tcl's `riscos::swi`, and so BOX's `rosapps` package, can call the ROSApps module's SWIs. On ROSLIN they are answered inside tclsh (`apps/tcl/roshost.cpp`). Open, Send, Poll, Close, Info and LinuxPath act on sessions of tclsh's own process: engines with no window, through `riscos_rosapps.h`. Enumerate, Command, Tap and Record act on documents open in shells, through the automation sockets. Last does either, according to the session's number. Every error is &1E6, with text that names the SWI.

### `ROSApps_Open` (&C0200)

**On entry**

| R0 | Flags (`ROSAPPS_SLOTTED`, `ROSAPPS_SCENE`) |
|---|---|
| R1 | Pointer to the engine's name |

**On exit**

| R0 | Session |
|---|---|
| R1 | 0 |

**Use**

Starts an engine with no window. A RISC OS name is converted to its Linux path first.

**ROSLIN**

On BOX R1 returns a poll word. ROSLIN has none, so call ROSApps_Poll instead.

**Related SWIs**

ROSApps_Close

### `ROSApps_Send` (&C0202)

**On entry**

| R0 | Session |
|---|---|
| R1 | Pointer to the line |

**Use**

Sends a line to the engine.

### `ROSApps_Poll` (&C0203)

**On entry**

| R0 | Session |
|---|---|

**On exit**

| R0 | Pointer to the engine's next line, or 0 |
|---|---|

**Use**

The line remains at that address until ROSApps_Poll is called again. `ended` is returned once when the engine has ended.

### `ROSApps_Close` (&C0204)

**On entry**

| R0 | Session |
|---|---|

**Use**

Sends `quit` and ends the engine.

### `ROSApps_Info` (&C0205)

**On entry**

| R0 | Session |
|---|---|

**On exit**

| R0 | State: 1 running, 2 ended |
|---|---|
| R1 | Page width |
| R2 | Page height |
| R3 | Engine's process id |

### `ROSApps_LinuxPath` (&C0206)

**On entry**

| R0 | Pointer to a RISC OS name |
|---|---|
| R1 | Pointer to a buffer |
| R2 | Size of the buffer |

**Use**

Writes the Linux path of the name into the buffer.

### `ROSApps_Enumerate` (&C0207)

**On entry**

| R0 | 0 to start, or the value returned by the last call |
|---|---|

**On exit**

| R0 | Value for the next call, or -1 when there are no more |
|---|---|
| R1 | Session (&1000 or more) |
| R2 | The document's window |
| R3 | State: 1 running, 2 ended |
| R4 | Pointer to the application's name |

**Use**

Lists the documents open in every shell of the desktop. A call with R0 = 0 connects to the shells found in the automation directory and sends each `list`. A socket whose shell has exited is removed.

### `ROSApps_Command` (&C0208)

**On entry**

| R0 | Session from ROSApps_Enumerate |
|---|---|
| R1 | Pointer to the line |

**Use**

Sends `command K LINE`. An answer other than `ok` is an error.

### `ROSApps_Tap` (&C0209)

**On entry**

| R0 | Session from ROSApps_Enumerate |
|---|---|
| R1 | 1 to start, 2 to stop, 0 to read |

**On exit**

| R0 | With R1 = 0, pointer to the next tapped line, or 0 |
|---|---|

**Use**

Starts or stops a tap with `tap K 1` or `tap K 2`, or reads the next line the tap has received. Stopping discards the lines not yet read.

**Related SWIs**

ROSApps_Record

### `ROSApps_Record` (&C020A)

**On entry**

| R0 | Session from ROSApps_Enumerate |
|---|---|
| R1 | 1 to start, 2 to stop, 0 to read |

**On exit**

| R0 | With R1 = 0, pointer to the next recorded line, or 0 |
|---|---|

**Use**

As ROSApps_Tap, for the lines sent to the engine.

**Related SWIs**

ROSApps_Tap

### `ROSApps_Last` (&C020B)

**On entry**

| R0 | Session |
|---|---|
| R1 | Pointer to a kind: `props`, `doc`, `title`, `modified` or `inspect` |

**On exit**

| R0 | Pointer to the engine's last line of that kind, or 0 |
|---|---|

## Application notes

### The Tcl rosapps package

The `rosapps` package is BOX's, staged into `!Tcl` by `tools/tcl-stage.py`. Its commands are the same on ROSLIN and on BOX.

| Command | What it does |
|---|---|
| `rosapps::open APP ?FILE?` | Opens a session of `APP`'s engine with no window, with `FILE` loaded |
| `rosapps::load S FILE` | Loads another document into the session |
| `rosapps::export S EXT FILE` | Writes the document as `EXT` (`pdf`, `html`, `png` ...) |
| `rosapps::save S FILE` | Saves it in the application's own format |
| `rosapps::do S LINE ?MS?` | Sends a line to the engine and returns its answer |
| `rosapps::facts S` | What the engine reports about the document, as a dict |
| `rosapps::lines S` | Every line the engine has sent |
| `rosapps::close S` | Ends the session, or detaches from an attached document |
| `rosapps::running` | The open documents: session, application, window, state |
| `rosapps::attach APP\|SESSION` | Attaches a session to an open document and taps its engine's answers |
| `rosapps::verbs S` | What the engine's properties pane offers, as a dict |
| `rosapps::press S BUTTON` | Presses a pane's button, as a click does |
| `rosapps::change S NAME VALUE` | Sets a pane's choice, option or field |
| `rosapps::record start S`, `rosapps::record stop S` | What was done in the document meanwhile, as lines of script |

`!Workflows`' Record uses the same calls. It lists the open documents every 150 ms, records each, and prints the stages when the engine creates the stop file.

### An example session

The script below finds the first open `!Scribe` document, makes the selection bold and prints what the engine answered. `rosapps::attach` matches the application's name without regard to case. `rosapps::do` waits up to 2000 ms for the engine's lines and returns those that arrived after its own.

```
package require rosapps
set s [rosapps::attach Scribe]
puts [rosapps::do $s {action rs_bold}]
rosapps::close $s
```

A document's state can also be read without a tap, with `last`, which the package's `rosapps::verbs` uses for the properties pane.

Underneath, tclsh communicates with the shell as the figure shows.

```mermaid
sequenceDiagram
    participant T as Tcl script
    participant S as ROSAPPS shell
    participant E as Engine
    T->>S: list
    S-->>T: doc 1 WINDOW 1 Scribe
    S-->>T: end
    T->>S: tap 1 1
    S-->>T: ok
    T->>S: command 1 action rs_bold
    S->>E: action rs_bold
    S-->>T: ok
    E->>S: pressed rs_bold=1
    S-->>T: tap 1 pressed rs_bold=1
    T->>S: last 1 title
    S-->>T: last title Letter
```

*A script taps a document and sends its engine a line*

### Without Tcl

Any program run by the desktop's user can send these lines. With a shell's process id `P`:

```
char dir[256], name[256];
if (automate_dir(dir, sizeof dir, 0) == 0 &&
    automate_socket(dir, P, name, sizeof name) == 0) {
    /* connect a SOCK_STREAM AF_UNIX socket to name, write "list\n",
       read lines up to "end" */
}
```

### What automation does not reach

The `wimp` package moves the pointer and presses keys through wimpd's control connection, which wimpd obeys only when started with `--control`. On any other desktop each of its commands raises a Tcl error with `errorCode {WIMP nocontrol ...}`. A window's icons are in its task's own process, so `wimp::icons`, `wimp::icon` and `wimp::click -icon/-text` raise errors (`WIMP unsupported`). A ROSAPPS document is driven through its engine instead.

See also: The chapter *Tcl and Tk*; `docs/TCL.md`, section 5.
